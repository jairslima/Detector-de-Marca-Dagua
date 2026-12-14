"""Provedores cujo detector de produção ainda não está acessível.

Cada entrada aparece em todo relatório para deixar claro o que NÃO foi verificado.
Quando houver acesso, substituir a entrada por um adaptador próprio.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.detectors.base import DetectionResult, Detector


@dataclass(frozen=True)
class Provider:
    detector_id: str
    provider: str
    status: str
    reason: str


RESTRICTED = (
    Provider("anthropic-claude", "anthropic", "access_required", "API de detecção em private preview; exige autorização"),
    Provider("openai-production", "openai", "access_required", "detector de produção exige aprovação separada"),
    Provider("microsoft-text", "microsoft", "access_required", "verificação textual limitada a organizações verificadas"),
    Provider("google-gemini", "google", "waiting_provider", "não há detector público para texto do Gemini"),
)


class RestrictedDetector(Detector):
    detector_version = "0-sem-acesso"

    def __init__(self, info: Provider) -> None:
        self.info = info
        self.detector_id = info.detector_id

    def detect(self, text: str) -> DetectionResult:
        return DetectionResult(
            detector_id=self.detector_id,
            detector_version=self.detector_version,
            status=self.info.status,  # type: ignore[arg-type]
            score=None,
            scope="detector de produção do provedor",
            provider=self.info.provider,
            evidence_level="A",
            details={"reason": self.info.reason, "consulted": False},
        )
