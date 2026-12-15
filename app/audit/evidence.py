"""Agrega resultados por nível de evidência e redige a conclusão com linguagem permitida."""

from __future__ import annotations

from app.detectors.base import DetectionResult

NO_MARK = "Nenhuma marca verificável encontrada. Isto não prova autoria humana."

LEVELS = {
    "A": "Detector oficial do provedor",
    "B": "Prova criptográfica (C2PA)",
    "C": "Detector compatível com configuração conhecida",
    "D": "Metadado ou classificador independente",
    "E": "Heurística",
}


# Quem precisaria ser consultado para dizer que um texto foi verificado por completo.
TEXT_DETECTORS = (
    ("mistral-official-api", "Mistral"),
    ("anthropic-claude", "Claude"),
    ("openai-production", "OpenAI"),
    ("microsoft-text", "Microsoft"),
    ("google-gemini", "Gemini"),
)
ANSWERED = ("detected", "not_detected", "uncertain")


def coverage(results: list[DetectionResult], media: str | None) -> dict[str, list[str]]:
    by_id = {r.detector_id: r for r in results}
    verified: list[str] = []
    missing: list[str] = []
    if media is None:
        for detector_id, name in TEXT_DETECTORS:
            result = by_id.get(detector_id)
            target = verified if result and result.status in ANSWERED else missing
            target.append(f"marca de texto {name}")
    elif media == "audio":
        result = by_id.get("mistral-audio-watermark")
        (verified if result and result.status in ANSWERED else missing).append("marca de áudio Mistral")
        missing.append("marca de áudio de outros provedores")
    else:
        missing.append("marcas d'água de imagem ou vídeo")
    c2pa = by_id.get("c2pa-local")
    if c2pa and c2pa.status in ANSWERED:
        verified.append("Content Credentials do arquivo (C2PA)")
    return {"verified": verified, "not_verified": missing}


def reliability_note(reliability: dict) -> str:
    marked, clean = reliability["marked_full"], reliability["unmarked"]
    return (
        f"Medição própria do detector de texto da Mistral em {reliability['measured_on']}: detectou "
        f"{marked['detected']} de {marked['total']} textos completos marcados e apontou marca em "
        f"{clean['detected']} de {clean['total']} textos sem marca. Vale para os modelos e condições "
        "testados (ver benchmarks/ no projeto), não como garantia."
    )


def conclude(results: list[DetectionResult], media: str | None = None, reliability: dict | None = None) -> dict[str, object]:
    findings: list[str] = []
    notes: list[str] = []
    for result in results:
        if result.status != "detected":
            continue
        if result.detector_id == "mistral-official-api":
            line = "Evidência A: marca d'água oficial Mistral detectada"
            if result.details.get("coverage") == "partial":
                marked = result.details.get("marked_segments", [])
                total = len(result.details.get("segments", []))
                line += f" em parte do documento ({len(marked)} de {total} segmentos)"
            findings.append(line + ".")
        elif result.detector_id == "mistral-audio-watermark":
            findings.append("Evidência A: marca d'água oficial Mistral detectada no áudio.")
        elif result.detector_id == "c2pa-local" and not result.details.get("signer_trusted"):
            issuer = result.details.get("issuer") or "não informado"
            findings.append(
                f"Evidência B: credencial de conteúdo íntegra declarando uso de IA, de assinante não "
                f"confirmado (emissor declarado: {issuer})."
            )
        elif result.evidence_level == "B":
            findings.append(f"Evidência B: credencial de conteúdo válida declarando uso de IA ({result.detector_id}).")
        else:
            findings.append(f"Evidência {result.evidence_level}: marca detectada por {result.detector_id}.")

    official = next((r for r in results if r.detector_id == "mistral-official-api"), None)
    if media is None:
        if official is None or official.status == "not_run":
            notes.append("O detector oficial da Mistral não foi consultado.")
        elif official.status == "uncertain":
            notes.append(f"Detector da Mistral sem veredito: {official.details.get('reason') or 'indefinido'}.")
        elif official.status in ("error", "access_required"):
            notes.append("O detector oficial da Mistral não respondeu; a verificação está incompleta.")
        measured = bool(reliability and reliability["marked_full"]["total"])
        if measured and official and official.status in ANSWERED:
            notes.append(reliability_note(reliability))

    indicators = [r.detector_id for r in results if r.evidence_level in ("D", "E") and r.status == "uncertain"]
    if indicators:
        notes.append(f"Indícios que não são prova (níveis D e E): {', '.join(indicators)}.")
    failed = [r.detector_id for r in results if r.status == "error"]
    if failed:
        notes.append(f"Verificações que falharam: {', '.join(failed)}.")

    covered = coverage(results, media)
    scope = f"Verificado: {', '.join(covered['verified']) or 'nenhuma marca de provedor'}. "
    if covered["not_verified"]:
        scope += f"NÃO verificado: {', '.join(covered['not_verified'])}. "
    detected_levels = sorted({r.evidence_level for r in results if r.status == "detected"})
    return {
        "mark_found": bool(findings),
        "strongest_level": detected_levels[0] if detected_levels else None,
        "finding": " ".join(findings) if findings else NO_MARK,
        "headline": scope + (" ".join(findings) if findings else NO_MARK),
        "coverage": covered,
        "notes": notes,
        "levels": LEVELS,
    }
