"""Relatório PDF para leitura humana. A prova de integridade é o JSON assinado."""

from __future__ import annotations

import io
import json
from xml.sax.saxutils import escape  # nosec B406: só escapa saída, não interpreta XML

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

STATUS_PT = {
    "detected": "MARCA DETECTADA",
    "not_detected": "não detectada",
    "uncertain": "incerto",
    "unsupported": "não aplicável",
    "access_required": "exige acesso",
    "waiting_provider": "aguardando provedor",
    "not_run": "não consultado",
    "error": "erro",
}


def render_pdf(report: dict) -> bytes:
    styles = getSampleStyleSheet()
    normal, small = styles["Normal"], styles["Normal"].clone("small", fontSize=7.5, leading=9, wordWrap="CJK")
    cell = styles["Normal"].clone("cell", fontSize=8, leading=10)

    def p(value: object, style=normal) -> Paragraph:
        # Todo conteúdo é escapado: nomes de arquivo e respostas não podem virar marcação.
        return Paragraph(escape(str(value)), style)

    def table(rows: list[list[object]], widths: list[float], header: bool = False) -> Table:
        result = Table([[p(v, small if len(str(v)) == 64 else cell) for v in row] for row in rows], colWidths=widths, repeatRows=int(header))
        commands = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP")]
        if header:
            commands.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e9ef")))
        result.setStyle(TableStyle(commands))
        return result

    source, integrity, conclusion = report["input"], report["integrity"], report["conclusion"]
    story = [
        p(report["software"]["name"], styles["Title"]),
        p("Relatório de auditoria de proveniência", styles["Heading2"]),
        p(conclusion["headline"], styles["Heading3"]),
        *[p(note) for note in conclusion["notes"]],
        Spacer(1, 4 * mm),
        p("Identificação", styles["Heading3"]),
        table(
            [
                ["Requisição", report["request_id"]],
                ["Data e hora (UTC)", report["timestamp_utc"]],
                ["Versão do software", report["software"]["version"]],
                ["Arquivo", source["file_name"] or "(texto colado)"],
                ["Caracteres / palavras", f"{source['characters']} / {source['words']}"],
                ["SHA-256 original", source["sha256_original"]],
                ["SHA-256 extraído", source["sha256_extracted"] or "não se aplica"],
                ["SHA-256 normalizado", source["sha256_normalized"] or "não se aplica"],
                ["Normalização", report["processing"]["normalization"]],
                ["Segmentação", f"{report['processing']['segmentation']['version']} ({report['processing']['segmentation']['count']} segmento(s))"],
                ["Provedores externos consultados", ", ".join(report["privacy"]["external_providers_consulted"]) or "nenhum"],
            ],
            [45 * mm, 129 * mm],
        ),
        p("Detectores", styles["Heading3"]),
        table(
            [["Nível", "Detector / versão", "Resultado", "Observação"]]
            + [
                [
                    d["evidence_level"],
                    f"{d['detector_id']} ({d['detector_version']})",
                    STATUS_PT.get(d["status"], d["status"]),
                    d["details"].get("reason") or d["scope"],
                ]
                for d in report["detectors"]
            ],
            [13 * mm, 55 * mm, 30 * mm, 76 * mm],
            header=True,
        ),
    ]
    evidence = []
    for d in report["detectors"]:
        for label in ("whole_text", "file_check"):
            answer = d["details"].get(label)
            if answer:
                evidence.append([d["detector_id"], answer["checked_at"], answer["raw_result_sha256"]])
    if evidence:
        story += [
            p("Respostas dos provedores", styles["Heading3"]),
            table([["Detector", "Consultado em (UTC)", "SHA-256 da resposta"]] + evidence, [45 * mm, 45 * mm, 84 * mm], True),
        ]
    story += [
        p("Níveis de evidência", styles["Heading3"]),
        table([[k, v] for k, v in conclusion["levels"].items()], [13 * mm, 161 * mm]),
        p("Integridade", styles["Heading3"]),
        table(
            [
                ["SHA-256 do relatório", integrity["report_sha256"]],
                ["Assinatura (Ed25519)", integrity["signature"]],
                ["Impressão digital da chave", integrity["key_fingerprint_sha256"]],
                [
                    "Carimbo de tempo (RFC 3161)",
                    f"{integrity['timestamp']['time']} por {integrity['timestamp']['authority']}"
                    if integrity.get("timestamp")
                    else "sem carimbo de terceiro",
                ],
            ],
            [45 * mm, 129 * mm],
        ),
        p("A verificação de integridade é feita sobre o arquivo JSON correspondente.", cell),
        Spacer(1, 4 * mm),
        p(report["disclaimer"]),
    ]
    buffer = io.BytesIO()
    document = SimpleDocTemplate(
        buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
        title=f"Auditoria {report['request_id']}", author=report["software"]["name"],
    )
    document.build(story)
    return buffer.getvalue()
