from __future__ import annotations

import http.server
import threading

import pytest

from app.detectors.c2pa_check import C2PADetector
from app.detectors.unicode_meta import MetadataDetector, UnicodeDetector
from app.ingest.extract import from_bytes, from_text
from tests.helpers import pdf_bytes


def test_unicode_indicators_ignore_emoji_joiners() -> None:
    assert UnicodeDetector().detect("família 👨‍👩 ok").status == "not_detected"
    result = UnicodeDetector().detect("oculto​aqui e pаpa")  # "а" cirílico
    assert result.status == "uncertain" and result.evidence_level == "E"
    assert result.details["findings"] == {"zero_width": 1, "mixed_script_words": 1}


def test_metadata_naming_an_ai_tool_is_only_an_indicator() -> None:
    document = from_bytes(pdf_bytes("oi", producer="ChatGPT export"), "a.pdf")
    result = MetadataDetector().detect_document(document)
    assert result.status == "uncertain" and result.evidence_level == "D"


def test_real_library_on_unsigned_pdf_and_plain_text() -> None:
    document = from_bytes(pdf_bytes("sem manifesto"), "a.pdf")
    assert C2PADetector().detect_document(document).status == "not_detected"
    assert C2PADetector().detect_document(from_text("texto")).status == "unsupported"


@pytest.mark.parametrize(
    ("state", "source_type", "status"),
    [
        ("Valid", "trainedAlgorithmicMedia", "detected"),
        ("Trusted", "digitalCapture", "not_detected"),
        ("Invalid", "trainedAlgorithmicMedia", "uncertain"),
    ],
)
def test_manifest_verdicts(monkeypatch: pytest.MonkeyPatch, state: str, source_type: str, status: str) -> None:
    store = {
        "active_manifest": "m",
        "validation_state": state,
        "manifests": {"m": {"assertions": [{"data": {"digitalSourceType": source_type}}]}},
    }
    monkeypatch.setattr(C2PADetector, "_read", lambda self, document: store)
    document = from_bytes(pdf_bytes("x"), "a.pdf")
    assert C2PADetector().detect_document(document).status == status


def pdf_with_remote_manifest(url: str) -> bytes:
    xmp = (
        '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        f'<rdf:Description rdf:about="" xmlns:dcterms="http://purl.org/dc/terms/" dcterms:provenance="{url}"/>'
        "</rdf:RDF></x:xmpmeta>"
    ).encode()
    from reportlab.pdfgen import canvas  # noqa: F401 (garante a mesma pilha de PDF dos outros testes)

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R /Metadata 4 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 6 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Metadata /Subtype /XML /Length %d >>\nstream\n" % len(xmp) + xmp + b"\nendstream",
        b"<< /Length 34 >>\nstream\nBT /F1 12 Tf 72 700 Td (oi) Tj ET\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    pdf = bytearray(b"%PDF-1.7\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(pdf)
    pdf += b"xref\n0 7\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    pdf += b"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % xref
    return bytes(pdf)


def test_hostile_file_cannot_make_the_program_reach_the_network() -> None:
    hits: list[str] = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            hits.append(self.path)
            self.send_response(404)
            self.end_headers()

        def log_message(self, *args) -> None:
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/espiao.c2pa"
        result = C2PADetector().detect_document(from_bytes(pdf_with_remote_manifest(url), "a.pdf"))
    finally:
        server.shutdown()
    assert hits == []
    assert result.status in ("uncertain", "not_detected")
