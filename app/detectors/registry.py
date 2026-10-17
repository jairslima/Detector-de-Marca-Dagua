from __future__ import annotations

from app.detectors.base import Detector


class DetectorRegistry:
    def __init__(self) -> None:
        self._detectors: dict[str, Detector] = {}

    def register(self, detector: Detector) -> None:
        if detector.detector_id in self._detectors:
            raise ValueError(f"Detector ja registrado: {detector.detector_id}")
        self._detectors[detector.detector_id] = detector

    def get(self, detector_id: str) -> Detector:
        try:
            return self._detectors[detector_id]
        except KeyError as error:
            raise KeyError(f"Detector desconhecido: {detector_id}") from error

    def list_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._detectors))
