"""Hash e assinatura Ed25519 do relatório, e verificação posterior.

A chave privada fica fora do repositório, em %APPDATA%\\AIProvenanceAuditor.
A assinatura prova que o relatório não mudou desde que foi emitido por quem detém
a chave; para isso o verificador compara a impressão digital com a da sua instalação.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from app.audit.timestamp import TimestampError, check_token

MAX_REPORT_BYTES = 10 * 1024 * 1024
KEY_FILE = "signing_key.pem"


def key_directory() -> Path:
    override = os.getenv("AIWM_KEY_DIR")
    if override:
        return Path(override)
    return Path(os.getenv("APPDATA") or Path.home() / ".config") / "AIProvenanceAuditor"


def load_or_create_key() -> Ed25519PrivateKey:
    path = key_directory() / KEY_FILE
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        pem = Ed25519PrivateKey.generate().private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
        try:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass  # outra execução criou primeiro
        else:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(pem)
    key = serialization.load_pem_private_key(path.read_bytes(), password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError("A chave de assinatura não é Ed25519")
    return key


def fingerprint(public_raw: bytes) -> str:
    return hashlib.sha256(public_raw).hexdigest()


def _public_raw(key: Ed25519PublicKey) -> bytes:
    return key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def local_fingerprint() -> str:
    return fingerprint(_public_raw(load_or_create_key().public_key()))


def _canonical(body: dict) -> bytes:
    return json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def serialize(report: dict) -> bytes:
    """Forma única gravada em disco; a verificação exige os mesmos bytes."""
    return (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def sign_report(body: dict) -> dict:
    key = load_or_create_key()
    public = _public_raw(key.public_key())
    canonical = _canonical(body)
    return {
        **body,
        "integrity": {
            "report_sha256": hashlib.sha256(canonical).hexdigest(),
            "signature_algorithm": "Ed25519",
            "public_key": base64.b64encode(public).decode("ascii"),
            "key_fingerprint_sha256": fingerprint(public),
            "signature": base64.b64encode(key.sign(canonical)).decode("ascii"),
        },
    }


def _fail(reason: str) -> dict[str, object]:
    return {"valid": False, "reason": reason}


def verify_report(data: bytes, expected_fingerprint: str | None = None) -> dict[str, object]:
    if len(data) > MAX_REPORT_BYTES:
        return _fail("relatório grande demais")
    try:
        report = json.loads(data.decode("utf-8"))
        integrity = report.pop("integrity")
        public = base64.b64decode(integrity["public_key"], validate=True)
        signature = base64.b64decode(integrity["signature"], validate=True)
        declared_hash = integrity["report_sha256"]
        declared_print = integrity["key_fingerprint_sha256"]
    except (UnicodeDecodeError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return _fail("arquivo ilegível ou sem bloco de integridade")

    try:
        expected_bytes = serialize({**report, "integrity": integrity})
        canonical = _canonical(report)
    except (UnicodeEncodeError, TypeError, ValueError, RecursionError):
        return _fail("conteúdo inválido no relatório")
    # Aceita o arquivo como gravado ou inteiro convertido para CRLF (git, e-mail no Windows).
    if data not in (expected_bytes, expected_bytes.replace(b"\n", b"\r\n")):
        return _fail("os bytes do arquivo foram alterados")
    if hashlib.sha256(canonical).hexdigest() != declared_hash:
        return _fail("o hash do relatório não confere")
    if fingerprint(public) != declared_print or integrity.get("signature_algorithm") != "Ed25519":
        return _fail("bloco de integridade inconsistente")
    try:
        Ed25519PublicKey.from_public_bytes(public).verify(signature, canonical)
    except (InvalidSignature, ValueError):
        return _fail("assinatura inválida")

    stamped_at = None
    stamp = integrity.get("timestamp")
    if stamp is not None:
        try:
            stamped_at = check_token(base64.b64decode(stamp["token"], validate=True), signature)
        except TimestampError as error:
            return _fail(str(error))
        except (ValueError, KeyError, TypeError):
            return _fail("carimbo de tempo ilegível")
        if stamped_at != stamp.get("time"):
            return _fail("o horário do carimbo foi alterado")

    expected = (expected_fingerprint or local_fingerprint()).lower().strip()
    if declared_print != expected:
        return {
            "valid": False,
            "reason": "assinatura íntegra, mas de uma chave diferente da esperada",
            "key_fingerprint_sha256": declared_print,
            "timestamp": stamped_at,
        }
    return {
        "valid": True,
        "reason": "íntegro e assinado pela chave esperada",
        "key_fingerprint_sha256": declared_print,
        "timestamp": stamped_at,
    }
