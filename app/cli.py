from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from app.capabilities import CAPABILITIES
from app.service import verify_text


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="aiwm", description="AI Text Watermark Detector by Jair Lima")
    commands = root.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify", help="Verifica um texto localmente")
    source = verify.add_mutually_exclusive_group(required=True)
    source.add_argument("--text")
    source.add_argument("--file", type=Path)
    commands.add_parser("capabilities", help="Lista capacidades conhecidas")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "capabilities":
        print(json.dumps(CAPABILITIES, ensure_ascii=False, indent=2))
        return 0
    try:
        text = args.text if args.text is not None else args.file.read_text(encoding="utf-8")
        print(json.dumps(verify_text(text), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2
