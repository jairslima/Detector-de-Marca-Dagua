from __future__ import annotations

import hashlib

from app.service import verify_text


def test_pending_detector_is_honest_and_hashes_input() -> None:
    text = "Marcador privado de teste 7d436db2"
    result = verify_text(text)
    assert result["status"] == "unsupported"
    assert result["score"] is None
    assert result["details"]["content_persisted"] is False
    assert result["input_hash_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert text not in str(result)


def test_disclaimer_does_not_claim_authorship() -> None:
    result = verify_text("Texto suficiente para testar o aviso.")
    assert "não constitui, isoladamente, prova de autoria" in result["disclaimer"]
    assert "IA escreveu este texto" not in result["disclaimer"]
