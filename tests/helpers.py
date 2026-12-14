from __future__ import annotations

import io
import json

import httpx

from app.detectors.mistral import MistralDetector


def docx_bytes(*paragraphs: str, cell: str | None = None) -> bytes:
    from docx import Document

    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    if cell:
        document.add_table(rows=1, cols=1).rows[0].cells[0].text = cell
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def pdf_bytes(text: str, producer: str | None = None) -> bytes:
    from reportlab.pdfgen import canvas

    buffer = io.BytesIO()
    page = canvas.Canvas(buffer)
    if producer:
        page.setCreator(producer)
    page.drawString(60, 780, text)
    page.save()
    return buffer.getvalue()


def fake_mistral(answer, seen: list | None = None) -> MistralDetector:
    """``answer(request)`` devolve (status_http, corpo) sem tocar na rede."""

    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(request)
        status, body = answer(request)
        return httpx.Response(status, content=body if isinstance(body, bytes) else json.dumps(body).encode())

    return MistralDetector("test-key", transport=httpx.MockTransport(handler), sleep=lambda _: None)


def verdict(value: str | None, reason: str | None = None):
    return lambda request: (200, {"watermarked": value, "watermarked_reason": reason, "metadata_valid": None})
