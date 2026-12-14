"""Fluxo da interface. O caso com a API real roda só com AIWM_LIVE=1."""

from __future__ import annotations

import os
from pathlib import Path
import time
import tkinter as tk

import pytest

from app import PRODUCT_NAME, gui
from app.audit.sign import serialize, verify_report

GOLDEN = Path(__file__).resolve().parents[1] / "golden" / "mistral" / "mistral-positive-pt-br.txt"


@pytest.fixture
def window():
    try:
        app = gui.AuditorApp()
    except tk.TclError:
        pytest.skip("sem ambiente gráfico")
    app.withdraw()
    yield app
    app.destroy()


def labels(widget) -> list[str]:
    found = []
    for child in widget.winfo_children():
        try:
            found.append(str(child.cget("text")))
        except tk.TclError:
            pass
        found += labels(child)
    return found


def wait(window, seconds: float = 90) -> None:
    deadline = time.monotonic() + seconds
    while str(window.verify_button["state"]) == "disabled":
        assert time.monotonic() < deadline, "verificação não terminou"
        window.update()
        time.sleep(0.05)


def test_authorship_is_visible(window) -> None:
    assert window.title() == PRODUCT_NAME
    assert PRODUCT_NAME in labels(window)


def test_pasted_text_flow(window) -> None:
    assert str(window.pdf_button["state"]) == "disabled"
    window.input.insert("1.0", "um texto qualquer")
    window.verify()
    wait(window)
    assert str(window.pdf_button["state"]) == "normal"
    assert "Isto não prova autoria humana" in window.output.get("1.0", "end")
    assert verify_report(serialize(window.report))["valid"]
    window.clear()
    assert window.report is None


def test_empty_input_shows_error(window) -> None:
    window.verify()
    wait(window)
    assert window.output.get("1.0", "end").startswith("Erro:")


@pytest.mark.skipif(os.getenv("AIWM_LIVE") != "1", reason="usa a API real")
def test_live_positive_and_pdf(window, monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    target = tmp_path / "gui.pdf"
    monkeypatch.setattr(gui.messagebox, "askyesno", lambda *a, **k: True)
    monkeypatch.setattr(gui.filedialog, "asksaveasfilename", lambda **k: str(target))
    window.load_file(GOLDEN)
    window.use_mistral.set(True)
    window.verify()
    wait(window)
    assert "marca d'água oficial Mistral detectada" in window.output.get("1.0", "end")
    window.save_pdf()
    assert target.read_bytes().startswith(b"%PDF")
