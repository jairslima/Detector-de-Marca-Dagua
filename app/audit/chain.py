"""Cadeia de auditoria: ingestão, detectores, conclusão e relatório assinado."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import uuid

from app import PRODUCT_NAME, __version__
from app.audit.evidence import conclude
from app.audit.sign import sign_report
from app.config import Settings
from app.detectors.base import DetectionResult
from app.detectors.c2pa_check import C2PADetector
from app.detectors.mistral import SCOPE as MISTRAL_SCOPE
from app.detectors.mistral import MistralDetector, load_api_key
from app.detectors.pending import PendingSynthIDDetector
from app.detectors.restricted import RESTRICTED, RestrictedDetector
from app.detectors.unicode_meta import MetadataDetector, UnicodeDetector
from app.ingest.extract import Document, sha256
from app.ingest.normalize import NORMALIZATION_VERSION
from app.ingest.segment import SEGMENTATION_VERSION, segment
from app.reporting import disclaimer, reporting_config

AUDIT_VERSION = "1.0"
EXTERNAL_PROVIDERS = ("mistral",)
RELIABILITY_FILE = Path(__file__).resolve().parents[2] / "config" / "reliability.json"


def load_reliability() -> dict | None:
    try:
        return json.loads(RELIABILITY_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def external_block_reason(require_environment: bool) -> str | None:
    """Diz por que o envio externo está bloqueado, ou None quando liberado.

    CLI e API exigem a liberação por variável de ambiente. A interface gráfica usa o
    consentimento a cada execução, mas respeita um bloqueio explícito no ambiente.
    """
    settings = Settings.from_environment()
    if require_environment:
        if settings.confidential_mode or not settings.allow_external_providers:
            return "defina CONFIDENTIAL_MODE=false e ALLOW_EXTERNAL_PROVIDERS=true"
        return None
    for name, blocked in (("CONFIDENTIAL_MODE", settings.confidential_mode), ("ALLOW_EXTERNAL_PROVIDERS", not settings.allow_external_providers)):
        if os.getenv(name) is not None and blocked:
            return f"bloqueado pela variável {name}"
    return None


def _not_run(reason: str) -> DetectionResult:
    return DetectionResult(
        detector_id=MistralDetector.detector_id,
        detector_version=MistralDetector.detector_version,
        status="not_run",
        score=None,
        scope=MISTRAL_SCOPE,
        provider="mistral",
        evidence_level="A",
        details={"reason": reason, "consulted": False},
    )


def audit(
    document: Document,
    external: tuple[str, ...] = (),
    *,
    require_environment: bool = True,
    mistral: MistralDetector | None = None,
) -> dict[str, object]:
    """Executa todos os detectores e devolve o relatório assinado."""
    unknown = set(external) - set(EXTERNAL_PROVIDERS)
    if unknown:
        raise ValueError(f"Provedor externo desconhecido: {', '.join(sorted(unknown))}")

    results: list[DetectionResult] = []
    consulted: list[str] = []
    media = document.kind if document.is_media else None
    sends_text = media is None
    sends_file = document.kind in ("pdf", "audio")
    if "mistral" not in external:
        reason = "consulta externa não solicitada"
    else:
        blocked = external_block_reason(require_environment)
        reason = f"provedores externos desabilitados: {blocked}" if blocked else None
    if reason:
        if sends_text:
            results.append(_not_run(reason))
    else:
        detector = mistral or MistralDetector(load_api_key())
        answers = [detector.detect_document(document)] if sends_text else []
        if sends_file:
            answers += detector.check_file(document)
        results.extend(answers)
        if any(a.status != "access_required" for a in answers):
            consulted.append("mistral")

    results.append(C2PADetector().detect_document(document))
    if media is None:
        for local in (PendingSynthIDDetector(), MetadataDetector(), UnicodeDetector()):
            results.append(local.detect_document(document))
        results.extend(RestrictedDetector(info).detect(document.normalized) for info in RESTRICTED)

    pieces = [] if media else segment(document.normalized)
    report: dict[str, object] = {
        "audit_version": AUDIT_VERSION,
        "request_id": str(uuid.uuid4()),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "software": {"name": PRODUCT_NAME, "version": __version__, "python": platform.python_version()},
        "input": document.describe(),
        "processing": {
            "normalization": NORMALIZATION_VERSION,
            "segmentation": {
                "version": SEGMENTATION_VERSION,
                "count": len(pieces),
                "segments": [
                    {"index": i, "characters": len(p), "sha256": sha256(p)} for i, p in enumerate(pieces, start=1)
                ],
            },
        },
        "privacy": {"external_providers_consulted": consulted, "content_persisted_locally": False},
        "detectors": [r.to_dict() for r in results],
        "conclusion": conclude(results, media, load_reliability()),
        "disclaimer": disclaimer(),
        "disclaimer_version": str(reporting_config()["disclaimer_version"]),
    }
    return sign_report(report)
