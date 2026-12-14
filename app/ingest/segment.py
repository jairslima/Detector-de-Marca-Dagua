"""Divisão de textos longos em segmentos por parágrafo."""

from __future__ import annotations

SEGMENTATION_VERSION = "paragraph-1200-6000-1"
MIN_SEGMENT = 1200
MAX_SEGMENT = 6000


def _split_long(paragraph: str, maximum: int) -> list[str]:
    pieces = []
    while len(paragraph) > maximum:
        cut = paragraph.rfind(" ", 0, maximum)
        cut = cut if cut > maximum // 2 else maximum
        pieces.append(paragraph[:cut].strip())
        paragraph = paragraph[cut:].strip()
    if paragraph:
        pieces.append(paragraph)
    return pieces


def segment(text: str, minimum: int = MIN_SEGMENT, maximum: int = MAX_SEGMENT) -> list[str]:
    """Agrupa parágrafos em blocos de até ``maximum``; o resto curto junta-se ao anterior."""
    segments: list[str] = []
    current = ""
    for paragraph in text.split("\n"):
        for piece in _split_long(paragraph, maximum):
            if current and len(current) + len(piece) + 1 > maximum:
                segments.append(current)
                current = piece
            else:
                current = f"{current}\n{piece}" if current else piece
    if current:
        if segments and len(current) < minimum:
            segments[-1] = f"{segments[-1]}\n{current}"
        else:
            segments.append(current)
    return segments
