"""Normalização versionada do texto antes da detecção."""

from __future__ import annotations

import re
import unicodedata

NORMALIZATION_VERSION = "nfc-whitespace-1"


def normalize(text: str) -> str:
    """NFC, fim de linha LF, sem espaço no fim das linhas, no máximo uma linha em branco.

    Caracteres invisíveis são preservados de propósito: eles fazem parte da evidência.
    """
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))
    text = "\n".join(line.rstrip(" \t") for line in text.split("\n"))
    return re.sub(r"\n{3,}", "\n\n", text).strip("\n ")
