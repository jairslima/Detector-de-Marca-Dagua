"""Vetores reais. Offline confere os hashes; com AIWM_LIVE=1 consulta a API."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from app.detectors.mistral import MistralDetector, load_api_key
from app.ingest.extract import from_file, sha256

HERE = Path(__file__).resolve().parent / "mistral"
VECTORS = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))["vectors"]


def test_manifest_has_positive_and_negative() -> None:
    assert {v["expected_status"] for v in VECTORS} == {"detected", "not_detected"}


@pytest.mark.parametrize("vector", VECTORS, ids=lambda v: v["id"])
def test_vector(vector: dict) -> None:
    path = HERE / vector["content_path"]
    if not path.exists():
        pytest.skip("conteúdo privado não versionado")
    document = from_file(path)
    assert sha256(document.normalized) == vector["input_hash_sha256"]
    if os.getenv("AIWM_LIVE") == "1":
        assert MistralDetector(load_api_key()).detect_document(document).status == vector["expected_status"]
