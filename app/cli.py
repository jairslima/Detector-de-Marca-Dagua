"""Linha de comando do AI Text Provenance Auditor by Jair Lima."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from app import PRODUCT_NAME
from app.audit.chain import EXTERNAL_PROVIDERS, audit
from app.audit.pdf import render_pdf
from app.audit.sign import MAX_REPORT_BYTES, local_fingerprint, serialize, verify_report
from app.audit.timestamp import TimestampError, add_timestamp
from app.capabilities import CAPABILITIES
from app.ingest.extract import from_file, from_text
from app.service import verify_text


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="aiwm", description=PRODUCT_NAME)
    commands = root.add_subparsers(dest="command", required=True)

    check = commands.add_parser("verificar", help="Audita um arquivo ou texto e assina o relatório")
    check.add_argument("arquivo", nargs="?", type=Path, help="TXT, MD, DOCX, PDF, imagem, áudio ou vídeo")
    check.add_argument("--texto")
    check.add_argument(
        "--externo", action="append", default=[], choices=EXTERNAL_PROVIDERS,
        help="ENVIA o texto a este provedor (exige também as variáveis de liberação)",
    )
    check.add_argument("--json", type=Path, dest="json_path", help="grava o relatório assinado")
    check.add_argument("--pdf", type=Path, dest="pdf_path", help="grava o relatório em PDF")
    check.add_argument("--carimbo", action="store_true", help="carimbo de tempo de terceiro (envia só um hash)")

    report = commands.add_parser("verificar-relatorio", help="Confere hash e assinatura de um relatório")
    report.add_argument("relatorio", type=Path)
    report.add_argument("--impressao-digital", help="chave esperada (padrão: a desta instalação)")

    commands.add_parser("chave", help="Mostra a impressão digital da chave desta instalação")
    commands.add_parser("capacidades", aliases=["capabilities"], help="Lista o status de cada provedor")

    serve = commands.add_parser("servir", help="Sobe a API só em 127.0.0.1")
    serve.add_argument("--porta", type=int, default=8000)

    legacy = commands.add_parser("verify", help="Comando antigo (0.1.0): só o laboratório SynthID")
    source = legacy.add_mutually_exclusive_group(required=True)
    source.add_argument("--text")
    source.add_argument("--file", type=Path)
    return root


def _print(value: object, stream=None) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2), file=stream or sys.stdout)


def _check(args: argparse.Namespace) -> int:
    if (args.arquivo is None) == (args.texto is None):
        raise ValueError("Informe um arquivo ou --texto (apenas um)")
    outputs = [p for p in (args.json_path, args.pdf_path) if p]
    if args.arquivo and any(p.resolve() == args.arquivo.resolve() for p in outputs):
        raise ValueError("A saída não pode sobrescrever o arquivo analisado")
    document = from_text(args.texto) if args.texto is not None else from_file(args.arquivo)
    report = audit(document, tuple(args.externo))
    code = 0
    if args.carimbo:
        try:
            report = add_timestamp(report)
        except TimestampError as error:
            _print({"aviso": f"relatório gerado SEM carimbo: {error}"}, sys.stderr)
            code = 3
    if args.json_path:
        args.json_path.write_bytes(serialize(report))
    if args.pdf_path:
        args.pdf_path.write_bytes(render_pdf(report))
    if not outputs:
        sys.stdout.write(serialize(report).decode("utf-8"))
        return code
    _print(
        {
            "conclusao": report["conclusion"]["headline"],
            "observacoes": report["conclusion"]["notes"],
            "detectores": {d["detector_id"]: d["status"] for d in report["detectors"]},
            "arquivos": [str(p) for p in outputs],
        }
    )
    return code


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    try:
        if args.command in ("capacidades", "capabilities"):
            _print(CAPABILITIES)
            return 0
        if args.command == "verificar":
            return _check(args)
        if args.command == "chave":
            print(local_fingerprint())
            return 0
        if args.command == "verificar-relatorio":
            with args.relatorio.open("rb") as stream:
                data = stream.read(MAX_REPORT_BYTES + 1)
            outcome = verify_report(data, args.impressao_digital)
            _print({"resultado": "OK" if outcome["valid"] else "FALHA", **outcome})
            return 0 if outcome["valid"] else 1
        if args.command == "servir":
            import uvicorn

            from app.api.main import app

            uvicorn.run(app, host="127.0.0.1", port=args.porta)
            return 0
        text = args.text if args.text is not None else args.file.read_text(encoding="utf-8")
        _print(verify_text(text))
        return 0
    except (OSError, ValueError, KeyError) as error:
        _print({"error": str(error)}, sys.stderr)
        return 2
