from __future__ import annotations

import pytest

from app.detectors.pending import PendingSynthIDDetector
from app.detectors.registry import DetectorRegistry


def test_registry_prevents_duplicate_detector() -> None:
    registry = DetectorRegistry()
    registry.register(PendingSynthIDDetector())
    with pytest.raises(ValueError, match="ja registrado"):
        registry.register(PendingSynthIDDetector())


def test_registry_lists_detectors_in_order() -> None:
    registry = DetectorRegistry()
    registry.register(PendingSynthIDDetector())
    assert registry.list_ids() == ("google-synthid-local",)
