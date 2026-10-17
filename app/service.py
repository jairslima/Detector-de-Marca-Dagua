from __future__ import annotations

import hashlib

from app.config import Settings
from app.detectors.pending import PendingSynthIDDetector
from app.detectors.registry import DetectorRegistry
from app.reporting import disclaimer


def default_registry() -> DetectorRegistry:
    registry = DetectorRegistry()
    registry.register(PendingSynthIDDetector())
    return registry


def verify_text(text: str, detector_id: str = "google-synthid-local") -> dict[str, object]:
    settings = Settings.from_environment()
    result = default_registry().get(detector_id).detect(text)
    payload = result.to_dict()
    payload.update(
        {
            "input_hash_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "confidential_mode": settings.confidential_mode,
            "disclaimer": disclaimer(),
        }
    )
    return payload
