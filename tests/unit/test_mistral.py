from __future__ import annotations

import json

import httpx
import pytest

from app.detectors.mistral import MistralDetector, load_api_key
from app.ingest.extract import from_text
from tests.helpers import fake_mistral, verdict


@pytest.mark.parametrize(
    ("value", "status"), [("true", "detected"), ("false", "not_detected"), (None, "uncertain")]
)
def test_api_string_flags_become_statuses(value, status) -> None:
    result = fake_mistral(verdict(value, "Text too short" if value is None else None)).detect("um texto")
    assert result.status == status and result.evidence_level == "A"
    assert len(result.details["whole_text"]["raw_result_sha256"]) == 64


@pytest.mark.parametrize("code", [401, 403, 422])
def test_client_errors_never_echo_the_text(code: int) -> None:
    marker = "segredo-7f3a"
    result = fake_mistral(lambda request: (code, {"detail": marker})).detect(marker)
    assert result.status == "error"
    assert marker not in json.dumps(result.to_dict())


def test_rate_limit_is_retried() -> None:
    calls = []

    def answer(request):
        calls.append(1)
        return (429, {}) if len(calls) < 3 else (200, {"watermarked": "true"})

    assert fake_mistral(answer).detect("texto").status == "detected"
    assert len(calls) == 3


def test_timeout_and_malformed_answer_are_errors() -> None:
    def boom(request):
        raise httpx.ReadTimeout("x")

    detector = MistralDetector("k", transport=httpx.MockTransport(boom), sleep=lambda _: None)
    assert detector.detect("texto").status == "error"
    assert fake_mistral(lambda r: (200, b"<html>")).detect("texto").status == "error"


def test_mark_in_one_segment_is_reported_as_partial() -> None:
    text = "\n".join(("humano " * 700, "MARCADO " * 700, "humano " * 700))

    def answer(request):
        sent = json.loads(request.content)["text"]
        only_marked = "MARCADO" in sent and "humano" not in sent
        return 200, {"watermarked": "true" if only_marked else "false"}

    result = fake_mistral(answer).detect_document(from_text(text))
    assert result.status == "detected"
    assert result.details["coverage"] == "partial" and result.details["marked_segments"] == [2]


def test_without_key_nothing_is_sent() -> None:
    assert MistralDetector(None).detect("texto").status == "access_required"


def test_key_comes_from_environment_or_file(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    path = tmp_path / "credentials.env"
    path.write_text('OUTRA=1\nMISTRAL_API_KEY="do-arquivo"\n', encoding="utf-8")
    monkeypatch.setenv("AIWM_CREDENTIALS_FILE", str(path))
    assert load_api_key() == "do-arquivo"
    monkeypatch.setenv("MISTRAL_API_KEY", "do-ambiente")
    assert load_api_key() == "do-ambiente"


def test_dropped_connection_is_retried_then_reported_as_error() -> None:
    calls = []

    def drop(request):
        calls.append(1)
        raise httpx.ConnectError("x")

    detector = MistralDetector("k", transport=httpx.MockTransport(drop), sleep=lambda _: None)
    assert detector.detect("texto").status == "error"
    assert len(calls) == 4
