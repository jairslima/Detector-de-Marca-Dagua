from __future__ import annotations

import json
from pathlib import Path


def test_golden_manifest_starts_without_fabricated_vectors() -> None:
    manifest = json.loads(Path("tests/golden/manifest.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "awaiting_corpus_generation"
    assert manifest["vectors"] == []
    assert manifest["minimum_counts"]["synthid_positive"] >= 10
    assert manifest["minimum_counts"]["human_negative"] >= 10
