from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml


@lru_cache(maxsize=1)
def reporting_config() -> dict:
    path = Path(__file__).resolve().parent.parent / "config" / "reporting.yaml"
    with path.open("r", encoding="utf-8") as stream:
        return yaml.safe_load(stream)["reporting"]


def disclaimer() -> str:
    return str(reporting_config()["disclaimer_pt_br"])
