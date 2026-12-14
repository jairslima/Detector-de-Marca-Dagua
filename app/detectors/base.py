from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from app.ingest.extract import Document

DetectionStatus = Literal[
    "detected",
    "not_detected",
    "uncertain",
    "unsupported",
    "access_required",
    "waiting_provider",
    "not_run",
    "error",
]

# A: detector oficial do provedor; B: prova criptográfica; C: detector compatível com
# configuração conhecida; D: classificador ou metadado independente; E: heurística.
EvidenceLevel = Literal["A", "B", "C", "D", "E"]


@dataclass(frozen=True, slots=True)
class DetectionResult:
    detector_id: str
    detector_version: str
    status: DetectionStatus
    score: float | None
    scope: str
    details: dict[str, object]
    provider: str = ""
    evidence_level: EvidenceLevel = "C"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class Detector(ABC):
    detector_id: str
    detector_version: str

    @abstractmethod
    def detect(self, text: str) -> DetectionResult:
        """Avalia texto sem persisti-lo."""

    def detect_document(self, document: "Document") -> DetectionResult:
        """Avalia um documento ingerido; detectores de arquivo sobrescrevem."""
        return self.detect(document.normalized)
