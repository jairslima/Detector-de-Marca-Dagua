from __future__ import annotations

from app.detectors.base import DetectionResult, Detector


class PendingSynthIDDetector(Detector):
    detector_id = "google-synthid-local"
    detector_version = "0.1.0-pending-profile"

    def detect(self, text: str) -> DetectionResult:
        if not text.strip():
            raise ValueError("O texto nao pode estar vazio")
        return DetectionResult(
            detector_id=self.detector_id,
            detector_version=self.detector_version,
            status="unsupported",
            score=None,
            scope="known local watermark configuration",
            provider="google",
            details={
                "reason": "watermark_profile_not_configured",
                "input_characters": len(text),
                "content_persisted": False,
            },
        )
