"""Indícios locais: caracteres invisíveis, mistura de alfabetos e metadados de arquivo.

São indícios (níveis E e D), nunca prova de geração por IA.
"""

from __future__ import annotations

import re
import unicodedata

from app.detectors.base import DetectionResult, Detector
from app.ingest.extract import Document, from_text

ZERO_WIDTH = {0x200B, 0x200C, 0x200D, 0x2060, 0x2062, 0x2063, 0x2064, 0xFEFF, 0x180E}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))
UNUSUAL_SPACES = {0x2009, 0x200A, 0x202F, 0x205F, 0x2007, 0x2008}
AI_TOOLS = re.compile(r"chatgpt|openai|claude|anthropic|gemini|mistral|copilot|deepseek|llama", re.IGNORECASE)


def _is_emoji(char: str) -> bool:
    return unicodedata.category(char) == "So" or ord(char) in (0xFE0F,) or 0x1F3FB <= ord(char) <= 0x1F3FF


def scan_characters(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for index, char in enumerate(text):
        code = ord(char)
        if code == 0x200D and 0 < index < len(text) - 1 and _is_emoji(text[index - 1]) and _is_emoji(text[index + 1]):
            continue
        if code == 0xFEFF and index == 0:
            continue
        if code in ZERO_WIDTH:
            kind = "zero_width"
        elif code in BIDI:
            kind = "bidi_control"
        elif 0xE0000 <= code <= 0xE007F:
            kind = "unicode_tag"
        elif code in UNUSUAL_SPACES:
            kind = "unusual_space"
        else:
            continue
        counts[kind] = counts.get(kind, 0) + 1
    return counts


def mixed_script_words(text: str) -> int:
    """Palavras que misturam letras latinas com cirílicas ou gregas (homóglifos)."""
    total = 0
    for word in re.findall(r"\w+", text):
        scripts = set()
        for char in word:
            if char.isalpha():
                name = unicodedata.name(char, "")
                for script in ("LATIN", "CYRILLIC", "GREEK"):
                    if name.startswith(script):
                        scripts.add(script)
        if "LATIN" in scripts and len(scripts) > 1:
            total += 1
    return total


class UnicodeDetector(Detector):
    detector_id = "unicode-indicators"
    detector_version = "1.0"

    def _result(self, status: str, details: dict) -> DetectionResult:
        return DetectionResult(
            detector_id=self.detector_id,
            detector_version=self.detector_version,
            status=status,  # type: ignore[arg-type]
            score=None,
            scope="caracteres invisíveis e mistura de alfabetos (indício, não é prova)",
            provider="local",
            evidence_level="E",
            details=details,
        )

    def detect(self, text: str) -> DetectionResult:
        return self.detect_document(from_text(text))

    def detect_document(self, document: Document) -> DetectionResult:
        counts = scan_characters(document.extracted)
        mixed = mixed_script_words(document.extracted)
        if mixed:
            counts["mixed_script_words"] = mixed
        return self._result("uncertain" if counts else "not_detected", {"findings": counts})


class MetadataDetector(Detector):
    detector_id = "file-metadata"
    detector_version = "1.0"

    def _result(self, status: str, details: dict) -> DetectionResult:
        return DetectionResult(
            detector_id=self.detector_id,
            detector_version=self.detector_version,
            status=status,  # type: ignore[arg-type]
            score=None,
            scope="programa declarado nos metadados do arquivo (editável por qualquer pessoa)",
            provider="local",
            evidence_level="D",
            details=details,
        )

    def detect(self, text: str) -> DetectionResult:
        return self._result("unsupported", {"reason": "texto puro não tem metadados"})

    def detect_document(self, document: Document) -> DetectionResult:
        if document.kind not in ("pdf", "docx"):
            return self.detect(document.normalized)
        named = {k: v for k, v in document.metadata.items() if AI_TOOLS.search(v)}
        return self._result(
            "uncertain" if named else "not_detected",
            {"metadata": dict(document.metadata), "ai_tool_named": sorted(named)},
        )
