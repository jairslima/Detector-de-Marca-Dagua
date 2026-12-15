"""Carimbo de tempo de terceiro (RFC 3161) sobre a assinatura do relatório.

Usa a autoridade pública do Sigstore. Só o hash da assinatura sai do computador.
Não é carimbo ICP-Brasil: prova, perante terceiro, que o relatório já existia naquele instante.
"""

from __future__ import annotations

import base64
from datetime import timezone
from pathlib import Path

import httpx
import rfc3161_client as tsp
from cryptography import x509

TSA_NAME = "sigstore.dev"
TSA_URL = "https://timestamp.sigstore.dev/api/v1/timestamp"
CHAIN_FILE = Path(__file__).resolve().parents[2] / "config" / "sigstore_tsa.crt"
MAX_TOKEN_BYTES = 64 * 1024


class TimestampError(Exception):
    """Carimbo não obtido ou inválido."""


def _verifier() -> "tsp.Verifier":
    chain = x509.load_pem_x509_certificates(CHAIN_FILE.read_bytes())
    return tsp.VerifierBuilder(tsa_certificate=chain[0], intermediates=chain[1:-1], roots=[chain[-1]]).build()


def check_token(token: bytes, signature: bytes) -> str:
    """Confere o carimbo contra a assinatura e devolve o instante em UTC."""
    if len(token) > MAX_TOKEN_BYTES:
        raise TimestampError("carimbo grande demais")
    try:
        response = tsp.decode_timestamp_response(token)
        _verifier().verify_message(response, signature)
        return response.tst_info.gen_time.astimezone(timezone.utc).isoformat(timespec="seconds")
    except (ValueError, tsp.VerificationError, OSError) as error:
        raise TimestampError(f"carimbo inválido ({type(error).__name__})") from None


def add_timestamp(report: dict, transport: httpx.BaseTransport | None = None) -> dict:
    """Devolve o relatório com ``integrity.timestamp``; o conteúdo assinado não muda."""
    signature = base64.b64decode(report["integrity"]["signature"])
    request = tsp.TimestampRequestBuilder().data(signature).build()
    try:
        with httpx.Client(timeout=40, transport=transport) as client:
            answer = client.post(
                TSA_URL, content=request.as_bytes(), headers={"Content-Type": "application/timestamp-query"}
            )
    except httpx.HTTPError as error:
        raise TimestampError(f"autoridade de carimbo inacessível ({type(error).__name__})") from None
    if answer.status_code not in (200, 201):
        raise TimestampError(f"autoridade de carimbo respondeu HTTP {answer.status_code}")
    stamped = {
        "authority": TSA_NAME,
        "url": TSA_URL,
        "time": check_token(answer.content, signature),
        "token": base64.b64encode(answer.content).decode("ascii"),
    }
    return {**report, "integrity": {**report["integrity"], "timestamp": stamped}}
