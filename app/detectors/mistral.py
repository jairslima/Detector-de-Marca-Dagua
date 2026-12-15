"""Detector oficial de watermark da Mistral (evidência A) e Content Credentials (evidência B).

Endpoint: POST https://api.mistral.ai/v1/watermarking/detect
A resposta traz ``watermarked`` e ``metadata_valid`` como "true", "false" ou null.
O texto é enviado ao provedor: só é chamado com consentimento explícito.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time
from typing import Callable

import httpx

from app.detectors.base import DetectionResult, Detector
from app.ingest.extract import Document, from_text, sha256
from app.ingest.segment import segment

BASE_URL = "https://api.mistral.ai"
ENDPOINT = "/v1/watermarking/detect"
MAX_SEGMENTS = 40
RETRY_WAITS = (0.0, 2.0, 5.0, 10.0)
SCOPE = "marca d'água de produção da Mistral (API e produtos hospedados pela Mistral)"
CREDENTIALS_SCOPE = "Content Credentials do arquivo assinadas pela Mistral"
LIMITATIONS = (
    "detector estatístico do provedor: há falsos positivos e falsos negativos; "
    "textos curtos, temperatura baixa, paráfrase e tradução enfraquecem o sinal"
)


def load_api_key() -> str | None:
    """Lê MISTRAL_API_KEY do ambiente ou do arquivo local de credenciais."""
    value = os.getenv("MISTRAL_API_KEY")
    if value:
        return value.strip()
    path = Path(os.getenv("AIWM_CREDENTIALS_FILE", Path.home() / ".api_keys" / "credentials.env"))
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    for line in lines:
        if line.startswith("MISTRAL_API_KEY="):
            return line.split("=", 1)[1].strip().strip("\"'") or None
    return None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _flag(value: object) -> bool | None:
    if value is True or value == "true":
        return True
    if value is False or value == "false":
        return False
    return None


class MistralError(Exception):
    """Falha de chamada. A mensagem nunca inclui o corpo, que poderia repetir o texto."""


class MistralDetector(Detector):
    detector_id = "mistral-official-api"
    detector_version = "api-v1/watermarking/detect"
    provider = "mistral"

    def __init__(
        self,
        api_key: str | None,
        transport: httpx.BaseTransport | None = None,
        timeout: float = 60.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._api_key = api_key
        self._transport = transport
        self._timeout = timeout
        self._sleep = sleep

    def _result(self, status: str, details: dict, level: str = "A", detector_id: str | None = None) -> DetectionResult:
        return DetectionResult(
            detector_id=detector_id or self.detector_id,
            detector_version=self.detector_version,
            status=status,  # type: ignore[arg-type]
            score=None,
            scope=CREDENTIALS_SCOPE if level == "B" else SCOPE,
            provider=self.provider,
            evidence_level=level,  # type: ignore[arg-type]
            details={
                "endpoint": BASE_URL + ENDPOINT,
                "threshold": "interno do provedor, não divulgado",
                "limitations": LIMITATIONS,
                **details,
            },
        )

    def _call(self, **request) -> dict[str, object]:
        headers = {"Authorization": f"Bearer {self._api_key}"}
        failure = "falha desconhecida"
        with httpx.Client(base_url=BASE_URL, headers=headers, timeout=self._timeout, transport=self._transport) as client:
            for wait in RETRY_WAITS:
                if wait:
                    self._sleep(wait)
                try:
                    response = client.post(ENDPOINT, **request)
                except httpx.TimeoutException:
                    failure = "tempo esgotado"
                    continue
                except httpx.HTTPError as error:
                    failure = f"erro de rede ({type(error).__name__})"
                    continue
                if response.status_code == 429 or response.status_code >= 500:
                    failure = f"HTTP {response.status_code}"
                    continue
                if response.status_code != 200:
                    raise MistralError(f"HTTP {response.status_code}")
                try:
                    body = response.json()
                    if not isinstance(body, dict) or "watermarked" not in body:
                        raise ValueError
                except (ValueError, json.JSONDecodeError):
                    raise MistralError("resposta fora do formato esperado") from None
                return {
                    "watermarked": _flag(body.get("watermarked")),
                    "watermarked_reason": str(body.get("watermarked_reason") or "")[:200] or None,
                    "metadata_valid": _flag(body.get("metadata_valid")),
                    "metadata_reason": str(body.get("metadata_reason") or "")[:200] or None,
                    "raw_result_sha256": sha256(response.content),
                    "checked_at": _now(),
                }
        raise MistralError(failure)

    def detect(self, text: str) -> DetectionResult:
        return self.detect_document(from_text(text))

    def detect_document(self, document: Document) -> DetectionResult:
        if not self._api_key:
            return self._result("access_required", {"reason": "MISTRAL_API_KEY não configurada"})
        text = document.normalized
        pieces = segment(text)
        errors: list[str] = []
        whole: dict[str, object] | None = None
        try:
            whole = self._call(json={"text": text})
        except MistralError as error:
            errors.append(f"texto completo: {error}")

        segments: list[dict[str, object]] = []
        if len(pieces) > 1:
            for index, piece in enumerate(pieces[:MAX_SEGMENTS], start=1):
                entry: dict[str, object] = {"index": index, "characters": len(piece), "sha256": sha256(piece)}
                try:
                    answer = self._call(json={"text": piece})
                except MistralError as error:
                    entry["error"] = str(error)
                    errors.append(f"segmento {index}: {error}")
                else:
                    entry.update(
                        {k: answer[k] for k in ("watermarked", "watermarked_reason", "raw_result_sha256", "checked_at")}
                    )
                segments.append(entry)

        marked = [s["index"] for s in segments if s.get("watermarked") is True]
        details: dict[str, object] = {"whole_text": whole, "segments": segments}
        if len(pieces) > MAX_SEGMENTS:
            details["segments_not_checked"] = len(pieces) - MAX_SEGMENTS
        if errors:
            details["errors"] = errors
        if whole and whole["watermarked"] is True:
            status = "detected"
            details["coverage"] = "whole_text"
        elif marked:
            status = "detected"
            details["coverage"] = "partial"
            details["marked_segments"] = marked
            details["multiple_testing_note"] = (
                "cada segmento é um teste independente, o que aumenta a chance de falso positivo"
            )
        elif whole is None:
            status = "error"
        elif whole["watermarked"] is False:
            status = "not_detected"
        else:
            status = "uncertain"
            details["reason"] = whole["watermarked_reason"]
        return self._result(status, details)

    def check_file(self, document: Document) -> list[DetectionResult]:
        """Envia PDF ou áudio: Content Credentials (B) e, no áudio, a marca d'água (A)."""
        credentials, watermark = "mistral-content-credentials", "mistral-audio-watermark"
        ids = [credentials] + ([watermark] if document.kind == "audio" else [])
        if not self._api_key:
            return [
                self._result("access_required", {"reason": "MISTRAL_API_KEY não configurada"}, "B", i) for i in ids
            ]
        mime = document.mime or "application/pdf"
        try:
            answer = self._call(files={"file": (document.name or "document.pdf", document.data, mime)})
        except MistralError as error:
            return [self._result("error", {"reason": str(error)}, "B" if i == credentials else "A", i) for i in ids]
        statuses = {True: "detected", False: "uncertain", None: "not_detected"}
        results = [self._result(statuses[answer["metadata_valid"]], {"file_check": answer}, "B", credentials)]
        if document.kind == "audio":
            marks = {True: "detected", False: "not_detected", None: "uncertain"}
            details: dict[str, object] = {"file_check": answer}
            if answer["watermarked"] is None:
                details["reason"] = answer["watermarked_reason"]
            results.append(self._result(marks[answer["watermarked"]], details, "A", watermark))
        return results
