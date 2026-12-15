"""Verificação local de Content Credentials (C2PA), evidência B."""

from __future__ import annotations

import io
import json

from app.detectors.base import DetectionResult, Detector
from app.ingest.extract import Document, sha256
from app.isolate import run_isolated

MIME = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
# Valores IPTC de digitalSourceType que declaram geração por modelo.
AI_SOURCE_TYPES = ("trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia")
TIMEOUT_SECONDS = 30.0


def read_manifest(mime: str, data: bytes) -> dict | None:
    """Roda no processo filho."""
    from c2pa import Context, Reader

    # O arquivo analisado não pode fazer o programa acessar a rede: um manifesto remoto
    # ou um endereço OCSP escrito nele avisaria um terceiro de que foi analisado.
    with Context.from_dict({"verify": {"remote_manifest_fetch": False, "ocsp_fetch": False}}) as context:
        reader = Reader.try_create(mime, io.BytesIO(data), context=context)
        if reader is None:
            return None
        with reader:
            return json.loads(reader.json())


class C2PADetector(Detector):
    detector_id = "c2pa-local"
    provider = "c2pa"

    @property
    def detector_version(self) -> str:  # type: ignore[override]
        try:
            from importlib.metadata import version

            return f"c2pa-python/{version('c2pa-python')}"
        except Exception:
            return "c2pa-python"

    def _result(self, status: str, details: dict) -> DetectionResult:
        return DetectionResult(
            detector_id=self.detector_id,
            detector_version=self.detector_version,
            status=status,  # type: ignore[arg-type]
            score=None,
            scope="Content Credentials embutidas no arquivo",
            provider=self.provider,
            evidence_level="B",
            details=details,
        )

    def detect(self, text: str) -> DetectionResult:
        return self._result("unsupported", {"reason": "texto puro não carrega manifesto C2PA"})

    def _read(self, document: Document) -> dict | None:
        mime = document.mime or MIME[document.kind]
        return run_isolated(read_manifest, (mime, document.data), TIMEOUT_SECONDS)

    def detect_document(self, document: Document) -> DetectionResult:
        if document.mime is None and document.kind not in MIME:
            return self.detect(document.normalized)
        try:
            store = self._read(document)
        except Exception as error:  # biblioteca nativa: qualquer falha vira resultado, não queda
            if "remote" in str(error).lower():
                return self._result("uncertain", {"reason": "o arquivo aponta manifesto remoto, que não é buscado"})
            if getattr(error, "name", "") in ("Timeout", "Crash"):
                return self._result("error", {"reason": str(error)})
            return self._result("error", {"reason": f"manifesto ilegível ({getattr(error, 'name', type(error).__name__)})"})
        if store is None:
            return self._result("not_detected", {"reason": "arquivo sem manifesto C2PA"})
        serialized = json.dumps(store, sort_keys=True, ensure_ascii=False)
        active = (store.get("manifests") or {}).get(store.get("active_manifest"), {})
        validation = str(store.get("validation_state") or "desconhecido")
        declares_ai = any(marker in serialized for marker in AI_SOURCE_TYPES)
        details = {
            "validation_state": validation,
            "claim_generator": str(active.get("claim_generator") or "")[:120] or None,
            "issuer": str((active.get("signature_info") or {}).get("issuer") or "")[:120] or None,
            "declares_ai_generation": declares_ai,
            # "Valid" só diz que o arquivo confere com a assinatura; qualquer um pode assinar.
            "signer_trusted": validation.lower() == "trusted",
            "manifest_sha256": sha256(serialized),
        }
        if validation.lower() not in ("valid", "trusted"):
            return self._result("uncertain", {**details, "reason": "manifesto não passou na validação"})
        if declares_ai:
            return self._result("detected", details)
        return self._result("not_detected", {**details, "reason": "manifesto válido sem declaração de IA"})
