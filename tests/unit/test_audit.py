"""Cadeia de auditoria: assinatura, adulteração, privacidade e linguagem."""

from __future__ import annotations

import json
import logging

import pytest

from app.audit.chain import audit
from app.audit.evidence import NO_MARK
from app.audit.pdf import render_pdf
from app.audit.sign import serialize, sign_report, verify_report
from app.cli import main
from app.ingest.extract import from_bytes, from_text
from tests.helpers import fake_mistral, pdf_bytes, verdict

MARKER = "frase-unica-9c41 que nunca pode aparecer no relatório"


def allow_external(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CONFIDENTIAL_MODE", "false")
    monkeypatch.setenv("ALLOW_EXTERNAL_PROVIDERS", "true")


def statuses(report: dict) -> dict[str, str]:
    return {d["detector_id"]: d["status"] for d in report["detectors"]}


def test_report_is_private_and_honest(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    report = audit(from_text(MARKER))
    payload = serialize(report).decode("utf-8")
    assert "frase-unica-9c41" not in payload and "frase-unica-9c41" not in caplog.text
    assert b"frase-unica-9c41" not in render_pdf(report)
    assert report["conclusion"]["finding"] == NO_MARK
    assert report["conclusion"]["headline"].startswith("Verificado: nenhuma marca de provedor. NÃO verificado:")
    assert report["privacy"]["external_providers_consulted"] == []
    assert statuses(report)["mistral-official-api"] == "not_run"
    assert statuses(report)["anthropic-claude"] == "access_required"
    assert statuses(report)["google-gemini"] == "waiting_provider"
    assert "IA escreveu este texto" not in payload


def test_external_call_needs_environment_permission(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list = []
    detector = fake_mistral(verdict("true"), seen)
    report = audit(from_text("texto"), ("mistral",), mistral=detector)
    assert seen == [] and statuses(report)["mistral-official-api"] == "not_run"

    allow_external(monkeypatch)
    report = audit(from_text("texto"), ("mistral",), mistral=detector)
    assert len(seen) == 1 and report["privacy"]["external_providers_consulted"] == ["mistral"]
    assert report["conclusion"]["strongest_level"] == "A"
    assert report["conclusion"]["finding"] == "Evidência A: marca d'água oficial Mistral detectada."
    assert report["conclusion"]["headline"].startswith("Verificado: marca de texto Mistral. NÃO verificado: marca de texto Claude")


def test_interface_consent_respects_explicit_lock(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list = []
    detector = fake_mistral(verdict("false"), seen)
    monkeypatch.setenv("CONFIDENTIAL_MODE", "true")
    audit(from_text("texto"), ("mistral",), require_environment=False, mistral=detector)
    assert seen == []
    monkeypatch.delenv("CONFIDENTIAL_MODE")
    audit(from_text("texto"), ("mistral",), require_environment=False, mistral=detector)
    assert len(seen) == 1


def test_pdf_also_checks_content_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    allow_external(monkeypatch)
    detector = fake_mistral(lambda r: (200, {"watermarked": "false", "metadata_valid": "true"}))
    report = audit(from_bytes(pdf_bytes("x"), "a.pdf"), ("mistral",), mistral=detector)
    assert statuses(report)["mistral-content-credentials"] == "detected"
    assert report["conclusion"]["strongest_level"] == "B"


def test_signature_round_trip_and_every_tamper_fails() -> None:
    data = serialize(audit(from_text("texto para assinar")))
    assert verify_report(data)["valid"]
    position = data.index(b'"words": ') + len(b'"words": ')
    one_byte = data[:position] + b"9" + data[position + 1 :]
    assert len(one_byte) == len(data) and one_byte != data
    assert not verify_report(one_byte)["valid"]
    assert not verify_report(data.replace(b'"words": ', b'"words":  '))["valid"]
    assert not verify_report(data[:-3])["valid"]
    assert not verify_report(b"[]")["valid"]


def test_every_sampled_byte_change_is_caught() -> None:
    data = serialize(audit(from_text("outro texto")))
    for position in range(0, len(data) - 1, 97):
        changed = data[:position] + bytes([data[position] ^ 0x01]) + data[position + 1 :]
        assert not verify_report(changed)["valid"], position


def test_report_resigned_by_another_key_is_rejected(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    mine = audit(from_text("texto"))
    original_directory = __import__("os").environ["AIWM_KEY_DIR"]
    monkeypatch.setenv("AIWM_KEY_DIR", str(tmp_path / "atacante"))
    forged = {k: v for k, v in mine.items() if k != "integrity"}
    forged["conclusion"] = {**forged["conclusion"], "headline": "forjado"}
    forged = serialize(sign_report(forged))
    monkeypatch.setenv("AIWM_KEY_DIR", original_directory)
    assert not verify_report(forged)["valid"]


def test_cli_writes_json_and_pdf_then_verifies(tmp_path, capsys: pytest.CaptureFixture) -> None:
    source = tmp_path / "entrada.pdf"
    source.write_bytes(pdf_bytes("conteudo"))
    out, pdf = tmp_path / "r.json", tmp_path / "r.pdf"
    assert main(["verificar", str(source), "--json", str(out), "--pdf", str(pdf)]) == 0
    assert pdf.read_bytes().startswith(b"%PDF")
    assert json.loads(out.read_text(encoding="utf-8"))["input"]["file_name"] == "entrada.pdf"
    assert main(["verificar-relatorio", str(out)]) == 0
    out.write_bytes(out.read_bytes().replace(b"entrada.pdf", b"entradb.pdf"))
    assert main(["verificar-relatorio", str(out)]) == 1
    assert main(["verificar", str(source), "--json", str(source)]) == 2
    capsys.readouterr()


def test_pdf_escapes_hostile_file_name() -> None:
    report = audit(from_bytes(b"texto", '<img src="C:/Windows/win.ini"> & <b>.txt'))
    assert render_pdf(report).startswith(b"%PDF")


def test_single_inserted_byte_fails_but_full_crlf_passes() -> None:
    data = serialize(audit(from_text("fim de linha")))
    assert verify_report(data.replace(b"\n", b"\r\n"))["valid"]
    assert not verify_report(data.replace(b"\n", b"\r\n", 1))["valid"]
    assert not verify_report(data.replace(b'"words": ', b'"x": "\\ud800", "words": '))["valid"]
