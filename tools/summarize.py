"""Resume a medição em config/reliability.json e benchmarks/README.md.

Uso: python tools/summarize.py   (na raiz do projeto)
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    "full": "Texto completo (cerca de 800 palavras)",
    "first_100_words": "Só as 100 primeiras palavras",
    "first_200_words": "Só as 200 primeiras palavras",
    "first_400_words": "Só as 400 primeiras palavras",
    "pdf_relayout": "Diagramado em PDF e extraído de volta",
    "every_fourth_sentence_removed": "Uma frase em cada quatro removida",
    "paraphrased": "Reescrito por outro pedido ao modelo, sem marca",
    "translated_to_english": "Traduzido para o inglês, sem marca",
    "published_article": "Artigos publicados antes de 2025",
    "bible_passage": "Passagens bíblicas (ACF)",
}


def tally(cases: list[dict]) -> dict[str, int]:
    return {
        "total": len(cases),
        "detected": sum(c["status"] == "detected" for c in cases),
        "uncertain": sum(c["status"] == "uncertain" for c in cases),
    }


def table(title: str, groups: list[tuple[str, list[dict]]]) -> list[str]:
    lines = [f"## {title}", "", "| Caso | Textos | Marca detectada | Sem veredito | Taxa |", "|---|---|---|---|---|"]
    for label, cases in groups:
        if cases:
            count = tally(cases)
            rate = f"{100 * count['detected'] / count['total']:.0f}%"
            lines.append(f"| {label} | {count['total']} | {count['detected']} | {count['uncertain']} | {rate} |")
    return lines + [""]


def main() -> None:
    data = json.loads((ROOT / "benchmarks" / "mistral_ptbr.json").read_text(encoding="utf-8"))
    cases = data["cases"]
    marked = [c for c in cases if c["group"] == "marked"]
    full = [c for c in marked if c["variant"] == "full"]
    clean = [c for c in cases if c["group"] in ("human", "unmarked_ai")]
    reliability = {
        "measured_on": "/".join(reversed(data["measured_on"].split("-"))),
        "models": sorted({c["model"] for c in full}),
        "marked_full": tally(full),
        "unmarked": tally(clean),
    }
    (ROOT / "config" / "reliability.json").write_text(
        json.dumps(reliability, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# Medição do detector de texto da Mistral em português",
        "",
        f"Feita em {reliability['measured_on']} com `tools/benchmark.py`, {len(cases)} casos. "
        f"Modelos: {', '.join(reliability['models'])}, temperaturas 0,7, 1,0 e 1,2. "
        "Não vale para outros modelos ou para o aplicativo Vibe.",
        "",
    ]
    lines += table("Textos com marca, por temperatura (texto completo)",
                   [(f"Temperatura {t}", [c for c in full if c["temperature"] == t]) for t in (0.7, 1.0, 1.2)])
    lines += table("Textos com marca, por modelo (texto completo)",
                   [(m, [c for c in full if c["model"] == m]) for m in reliability["models"]])
    lines += table("Textos com marca, depois de cada alteração",
                   [(LABELS[v], [c for c in marked if c["variant"] == v])
                    for v in ("full", "first_400_words", "first_200_words", "first_100_words", "pdf_relayout",
                              "every_fourth_sentence_removed", "paraphrased", "translated_to_english")])
    lines += table("Textos sem marca (qualquer detecção é falso positivo)",
                   [(LABELS["published_article"], [c for c in clean if c["variant"] == "published_article"]),
                    (LABELS["bible_passage"], [c for c in clean if c["variant"] == "bible_passage"]),
                    ("Gerados pela Mistral sem pedir marca", [c for c in clean if c["group"] == "unmarked_ai"])])
    lines += [
        "## Observações",
        "",
        "- O tamanho pesa muito: abaixo de algumas centenas de palavras, um resultado negativo diz pouco.",
        "- Em PDF, a versão 0.2.0 mantinha as quebras de linha da diagramação e detectava 20 de 36. "
        "A tabela acima mostra o resultado depois de religar as linhas.",
        "- O PDF de teste foi diagramado com fonte sem alguns símbolos (emoji, subscrito), "
        "o que pode subestimar um pouco a taxa em PDF.",
        "- São poucos casos por linha: trate as taxas como ordem de grandeza, não como precisão estatística.",
        "",
    ]
    lines.append("O arquivo `mistral_ptbr.json` guarda só hashes, contagens e vereditos, sem nenhum texto.")
    (ROOT / "benchmarks" / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(reliability, ensure_ascii=False))


if __name__ == "__main__":
    main()
