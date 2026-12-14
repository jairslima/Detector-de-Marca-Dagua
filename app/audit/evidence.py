"""Agrega resultados por nível de evidência e redige a conclusão com linguagem permitida."""

from __future__ import annotations

from app.detectors.base import DetectionResult

NO_MARK = "Nenhuma marca verificável encontrada. Isto não prova autoria humana."

PROVIDER_NAMES = {"mistral": "Mistral", "c2pa": "C2PA", "local": "local"}

LEVELS = {
    "A": "Detector oficial do provedor",
    "B": "Prova criptográfica (C2PA)",
    "C": "Detector compatível com configuração conhecida",
    "D": "Metadado ou classificador independente",
    "E": "Heurística",
}


def conclude(results: list[DetectionResult]) -> dict[str, object]:
    headlines: list[str] = []
    notes: list[str] = []
    for result in results:
        if result.status != "detected":
            continue
        name = PROVIDER_NAMES.get(result.provider, result.provider)
        if result.detector_id == "mistral-official-api":
            line = f"Evidência A: marca d'água oficial {name} detectada"
            if result.details.get("coverage") == "partial":
                marked = result.details.get("marked_segments", [])
                total = len(result.details.get("segments", []))
                line += f" em parte do documento ({len(marked)} de {total} segmentos)"
            headlines.append(line + ".")
        elif result.evidence_level == "B":
            headlines.append(
                f"Evidência B: credencial de conteúdo válida declarando uso de IA ({result.detector_id})."
            )
        else:
            headlines.append(f"Evidência {result.evidence_level}: marca detectada por {result.detector_id}.")

    official = next((r for r in results if r.detector_id == "mistral-official-api"), None)
    if official is None or official.status == "not_run":
        notes.append("O detector oficial da Mistral não foi consultado.")
    elif official.status == "uncertain":
        notes.append(f"Detector da Mistral sem veredito: {official.details.get('reason') or 'indefinido'}.")
    elif official.status in ("error", "access_required"):
        notes.append("O detector oficial da Mistral não respondeu; a verificação está incompleta.")

    indicators = [
        r.detector_id for r in results if r.evidence_level in ("D", "E") and r.status == "uncertain"
    ]
    if indicators:
        notes.append(f"Indícios que não são prova (níveis D e E): {', '.join(indicators)}.")
    missing = [r.provider for r in results if r.status in ("access_required", "waiting_provider")]
    if missing:
        notes.append(f"Sem acesso ao detector de: {', '.join(sorted(set(missing)))}.")

    detected_levels = sorted({r.evidence_level for r in results if r.status == "detected"})
    return {
        "mark_found": bool(headlines),
        "strongest_level": detected_levels[0] if detected_levels else None,
        "headline": " ".join(headlines) if headlines else NO_MARK,
        "notes": notes,
        "levels": LEVELS,
    }
