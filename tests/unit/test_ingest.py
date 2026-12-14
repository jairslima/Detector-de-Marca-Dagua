from __future__ import annotations

import io
import zipfile

import pytest

from app.ingest import extract
from app.ingest.extract import IngestError, from_bytes, from_file, from_text
from app.ingest.segment import segment
from tests.helpers import docx_bytes, pdf_bytes


def test_normalization_keeps_invisible_characters_and_hashes_each_stage() -> None:
    document = from_text("Café \r\n\r\n\r\n\r\nfim​  ")
    assert document.normalized == "Café\n\nfim​"
    description = document.describe()
    assert len({description[k] for k in ("sha256_original", "sha256_normalized")}) == 2


def test_docx_includes_tables_and_pdf_extracts_text() -> None:
    docx = from_bytes(docx_bytes("Primeiro parágrafo", cell="dentro da tabela"), "a.DOCX")
    assert "Primeiro parágrafo" in docx.normalized and "dentro da tabela" in docx.normalized
    assert "Texto do arquivo" in from_bytes(pdf_bytes("Texto do arquivo"), "b.pdf").normalized


def test_legacy_encoding_is_recorded(tmp_path) -> None:
    path = tmp_path / "antigo.txt"
    path.write_bytes("ação".encode("cp1252"))
    document = from_file(path)
    assert document.normalized == "ação" and document.encoding == "cp1252"


@pytest.mark.parametrize(
    ("data", "name"),
    [(b"x", "a.exe"), (b"", "a.txt"), (b"\x00\x01\x02", "a.txt"), (b"nada", "a.docx"), (b"nada", "a.pdf")],
)
def test_bad_inputs_are_rejected(data: bytes, name: str) -> None:
    with pytest.raises(IngestError):
        from_bytes(data, name)


def test_size_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(extract, "MAX_FILE_BYTES", 10)
    with pytest.raises(IngestError, match="limite"):
        from_bytes(b"x" * 11, "a.txt")
    monkeypatch.setattr(extract, "MAX_CHARACTERS", 5)
    with pytest.raises(IngestError, match="limite"):
        from_text("123456")


def test_docx_decompression_bomb_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(extract, "MAX_UNCOMPRESSED_BYTES", 1000)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", "0" * 100_000)
    with pytest.raises(IngestError, match="grande demais"):
        from_bytes(buffer.getvalue(), "bomba.docx")


def test_segments_are_bounded_and_lose_nothing() -> None:
    text = "\n".join(f"parágrafo {i} " + "palavra " * 200 for i in range(20))
    pieces = segment(text)
    assert len(pieces) > 1
    assert all(len(p) <= 6000 + 1200 for p in pieces)
    assert " ".join(" ".join(pieces).split()) == " ".join(text.split())
