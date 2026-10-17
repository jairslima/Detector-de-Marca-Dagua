from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from typing import Literal

DetectionStatus = Literal["detected", "not_detected", "uncertain", "unsupported"]


@dataclass(frozen=True, slots=True)
class DetectionResult:
    detector_id: str
    detector_version: str
    status: DetectionStatus
    score: float | None
    scope: str
    details: dict[str, object]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class Detector(ABC):
    detector_id: str
    detector_version: str

    @abstractmethod
    def detect(self, text: str) -> DetectionResult:
        """Avalia texto sem persisti-lo."""
