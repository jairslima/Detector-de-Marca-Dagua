"""Cobertura, isolamento, carimbo de tempo e arquivos de mídia."""

from __future__ import annotations

import io
import os
from pathlib import Path
import time

import httpx
import pytest

from app.audit.chain import audit
from app.audit.pdf import render_pdf
from app.audit.sign import serialize, verify_report
from app.audit.timestamp import TimestampError, add_timestamp, check_token
from app.detectors.c2pa_check import C2PADetector
from app.ingest.extract import from_bytes, from_file, from_text
from app.isolate import IsolatedError, IsolatedTimeout, run_isolated
from tests.helpers import fake_mistral

GOLDEN = Path(__file__).resolve().parents[1] / "golden"
AUDIO = GOLDEN / "c2pa" / "mistral-tts.wav"
TOKEN = GOLDEN / "tsa" / "fixture.tsr"


def statuses(report: dict) -> dict[str, str]:
    return {d["detector_id"]: d["status"] for d in report["detectors"]}


def test_isolated_reader_is_killed_on_timeout_and_reports_errors() -> None:
    started = time.monotonic()
    with pytest.raises(IsolatedTimeout):
        run_isolated(time.sleep, (60,), 2)
    assert time.monotonic() - started < 30
    with pytest.raises(IsolatedError) as failure:
        run_isolated(int, ("x",), 30)
    assert failure.value.name == "ValueError"
    with pytest.raises(IsolatedError) as crash:
        run_isolated(os._exit, (3,), 30)
    assert crash.value.name == "Crash"


def test_real_signed_audio_is_read_and_signer_is_not_assumed_trusted() -> None:
    result = C2PADetector().detect_document(from_file(AUDIO))
    assert result.status == "detected"
    assert result.details["issuer"] == "Mistral AI"
    assert result.details["signer_trusted"] is False
    report = audit(from_file(AUDIO))
    assert "assinante não confirmado" in report["conclusion"]["finding"]
    assert "NÃO verificado: marca de áudio Mistral" in report["conclusion"]["headline"]
    assert report["input"]["sha256_normalized"] is None
    assert "anthropic-claude" not in statuses(report)
    assert render_pdf(report).startswith(b"%PDF")
    assert verify_report(serialize(report))["valid"]


def test_tampered_audio_is_not_reported_as_valid() -> None:
    data = bytearray(AUDIO.read_bytes())
    data[len(data) // 2] ^= 0xFF
    result = C2PADetector().detect_document(from_bytes(bytes(data), "a.wav"))
    assert result.status in ("uncertain", "error")


def test_audio_is_sent_to_mistral_only_with_permission(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list = []
    detector = fake_mistral(lambda r: (200, {"watermarked": "true", "metadata_valid": "true"}), seen)
    report = audit(from_file(AUDIO), ("mistral",), mistral=detector)
    assert seen == []
    monkeypatch.setenv("CONFIDENTIAL_MODE", "false")
    monkeypatch.setenv("ALLOW_EXTERNAL_PROVIDERS", "true")
    report = audit(from_file(AUDIO), ("mistral",), mistral=detector)
    assert len(seen) == 1
    assert statuses(report)["mistral-audio-watermark"] == "detected"
    assert report["conclusion"]["strongest_level"] == "A"


def test_image_without_manifest() -> None:
    png = bytes.fromhex(
        "89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da63fcff1f0003030200ef"
        "a2a75b0000000049454e44ae426082"
    )
    report = audit(from_bytes(png, "p.png"))
    assert statuses(report) == {"c2pa-local": "not_detected"}
    assert "NÃO verificado: marcas d'água de imagem ou vídeo" in report["conclusion"]["headline"]


def test_timestamp_token_is_bound_to_the_message() -> None:
    assert check_token(TOKEN.read_bytes(), b"aiwm-timestamp-fixture").startswith("20")
    with pytest.raises(TimestampError):
        check_token(TOKEN.read_bytes(), b"outra mensagem")


def test_token_from_another_report_is_refused() -> None:
    replay = httpx.MockTransport(lambda request: httpx.Response(200, content=TOKEN.read_bytes()))
    with pytest.raises(TimestampError):
        add_timestamp(audit(from_text("texto")), transport=replay)
    down = httpx.MockTransport(lambda request: httpx.Response(503))
    with pytest.raises(TimestampError, match="503"):
        add_timestamp(audit(from_text("texto")), transport=down)


def test_forged_timestamp_block_fails_verification() -> None:
    import base64

    report = audit(from_text("texto"))
    report["integrity"]["timestamp"] = {
        "authority": "x", "url": "x", "time": "2000-01-01T00:00:00+00:00",
        "token": base64.b64encode(TOKEN.read_bytes()).decode(),
    }
    assert not verify_report(serialize(report))["valid"]


@pytest.mark.skipif(os.getenv("AIWM_LIVE") != "1", reason="usa o carimbador real")
def test_live_timestamp_round_trip() -> None:
    report = add_timestamp(audit(from_text("texto carimbado")))
    outcome = verify_report(serialize(report))
    assert outcome["valid"] and outcome["timestamp"] == report["integrity"]["timestamp"]["time"]
    altered = serialize(report).replace(outcome["timestamp"].encode(), b"2000-01-01T00:00:00+00:00")
    assert not verify_report(altered)["valid"]


def test_api_refuses_media_it_would_otherwise_truncate(monkeypatch: pytest.MonkeyPatch) -> None:
    from fastapi.testclient import TestClient

    from app.api import main as api

    monkeypatch.setattr(api, "MAX_FILE_BYTES", 10)
    client = TestClient(api.app)
    answer = client.post("/v1/verify/file", files={"file": ("a.wav", b"x" * 100, "audio/wav")})
    assert answer.status_code == 413


def test_pdf_layout_line_breaks_are_rejoined_but_short_lines_stay() -> None:
    from app.ingest.extract import join_wrapped_lines

    page = (
        "Título curto\n"
        "Esta é uma linha comprida de um parágrafo diagramado que continua.\n"
        "Outra linha igualmente comprida do mesmo parágrafo sem terminar a\n"
        "frase aqui.\n"
        "- item um\n"
        "- item dois"
    )
    assert join_wrapped_lines(page).split("\n") == [
        "Título curto",
        "Esta é uma linha comprida de um parágrafo diagramado que continua. "
        "Outra linha igualmente comprida do mesmo parágrafo sem terminar a frase aqui.",
        "- item um",
        "- item dois",
    ]
    assert join_wrapped_lines("") == ""
