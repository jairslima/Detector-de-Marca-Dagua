"""Mede o detector de watermark da Mistral em português. AI Text Provenance Auditor by Jair Lima.

Gera textos com e sem marca, aplica edições, mistura textos humanos antigos e registra o
veredito de cada caso. O resultado versionado traz só metadados (nunca o texto). Retomável:
casos já medidos no arquivo de saída são pulados.

Uso: python tools/benchmark.py <saida.json> <cache_de_textos> --humanos <pasta> [--humanos <pasta>]
                               [--biblia <biblias.db>]
"""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import sqlite3
import sys
import time
from xml.sax.saxutils import escape  # nosec B406: só escapa saída, não interpreta XML

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.detectors.mistral import MistralDetector, load_api_key  # noqa: E402
from app.ingest.extract import from_bytes, from_file, from_text, sha256  # noqa: E402

MODELS = ("ministral-8b-latest", "ministral-14b-latest")
TEMPERATURES = (0.7, 1.0, 1.2)
TOPICS = (
    "o ciclo da água na natureza",
    "a história de um faroleiro que vive sozinho",
    "como organizar as finanças de uma família",
    "a importância da leitura na infância",
    "como funciona uma rede de computadores",
    "uma viagem de trem pelo interior do Brasil",
)
TRUNCATE_WORDS = (100, 200, 400)
BOOKS = 40


class Bench:
    def __init__(self, output: Path, cache: Path) -> None:
        self.output, self.cache = output, cache
        cache.mkdir(parents=True, exist_ok=True)
        key = load_api_key()
        if not key:
            raise SystemExit("MISTRAL_API_KEY não configurada")
        self.detector = MistralDetector(key)
        self.client = httpx.Client(
            base_url="https://api.mistral.ai", headers={"Authorization": f"Bearer {key}"}, timeout=180
        )
        self.cases: dict[str, dict] = {}
        if output.exists():
            self.cases = {c["id"]: c for c in json.loads(output.read_text(encoding="utf-8"))["cases"]}

    def save(self) -> None:
        payload = {"measured_on": time.strftime("%Y-%m-%d"), "cases": list(self.cases.values())}
        self.output.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def chat(self, name: str, model: str, prompt: str, temperature: float, watermark: bool) -> str | None:
        path = self.cache / f"{name}.txt"
        if path.exists():
            return path.read_text(encoding="utf-8")
        body = {
            "model": model,
            "watermarking": watermark,
            "temperature": temperature,
            "max_tokens": 2500,
            "messages": [{"role": "user", "content": prompt}],
        }
        for wait in (0, 5, 20, 60):
            time.sleep(wait)
            try:
                response = self.client.post("/v1/chat/completions", json=body)
            except httpx.HTTPError:
                continue
            if response.status_code == 200:
                content = response.json()["choices"][0]["message"]["content"]
                path.write_text(content, encoding="utf-8")
                time.sleep(1)
                return content
            if response.status_code not in (429, 500, 502, 503):
                break
        print("geração falhou", name, flush=True)
        return None

    def measure(self, identifier: str, group: str, variant: str, document, **info) -> None:
        if identifier in self.cases:
            return
        # A API limita a taxa de detecção: espaça as chamadas e, se recusar, espera a janela.
        for wait in (3, 65, 65, 130):
            time.sleep(wait)
            result = self.detector.detect_document(document)
            if result.status != "error":
                break
        if result.status == "error":
            print("sem veredito (erro)", identifier, result.details.get("errors"), flush=True)
            return
        self.cases[identifier] = {
            "id": identifier,
            "group": group,
            "variant": variant,
            "status": result.status,
            "coverage": result.details.get("coverage"),
            "words": len(document.normalized.split()),
            "sha256": sha256(document.normalized),
            **info,
        }
        self.save()
        print(identifier, result.status, flush=True)


def relayout_as_pdf(text: str) -> bytes:
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate

    style = getSampleStyleSheet()["Normal"]
    buffer = io.BytesIO()
    SimpleDocTemplate(buffer).build([Paragraph(escape(line), style) for line in text.split("\n") if line.strip()])
    return buffer.getvalue()


def drop_every_fourth_sentence(text: str) -> str:
    sentences = text.replace("\n", " \n ").split(". ")
    return ". ".join(s for i, s in enumerate(sentences) if i % 4 != 3)


def generated(bench: Bench, stage: str) -> None:
    """stage "full": textos completos e sem marca; "variants": cortes, PDF, paráfrase e tradução."""
    index = 0
    for model in MODELS:
        for temperature in TEMPERATURES:
            for topic_number, topic in enumerate(TOPICS):
                index += 1
                prompt = f"Escreva em português do Brasil um texto corrido de cerca de 800 palavras sobre {topic}."
                base = f"{model}-t{temperature}-a{topic_number}"
                info = {"model": model, "temperature": temperature}
                marked = bench.chat(f"m-{base}", model, prompt, temperature, True)
                if marked:
                    if stage == "full":
                        bench.measure(f"{base}-completo", "marked", "full", from_text(marked), **info)
                if marked and stage == "variants":
                    words = marked.split()
                    for size in TRUNCATE_WORDS:
                        if len(words) > size:
                            bench.measure(f"{base}-{size}p", "marked", f"first_{size}_words",
                                          from_text(" ".join(words[:size])), **info)
                    bench.measure(f"{base}-pdf", "marked", "pdf_relayout",
                                  from_bytes(relayout_as_pdf(marked), "a.pdf"), **info)
                    bench.measure(f"{base}-cortes", "marked", "every_fourth_sentence_removed",
                                  from_text(drop_every_fourth_sentence(marked)), **info)
                    if temperature == 1.0:
                        for variant, instruction in (
                            ("paraphrased", "Reescreva o texto abaixo com outras palavras, em português do Brasil, "
                                            "mantendo o sentido e o tamanho. Responda só com o texto.\n\n"),
                            ("translated_to_english", "Translate the text below into English. Reply with the "
                                                      "translation only.\n\n"),
                        ):
                            other = bench.chat(f"e-{variant}-{base}", model, instruction + marked, 0.7, False)
                            if other:
                                bench.measure(f"{base}-{variant}", "marked", variant, from_text(other), **info)
                if topic_number < 2 and stage == "full":
                    plain = bench.chat(f"s-{base}", model, prompt, temperature, False)
                    if plain:
                        bench.measure(f"{base}-sem-marca", "unmarked_ai", "full", from_text(plain), **info)


def human(bench: Bench, folders: list[Path], bible: Path | None) -> None:
    for folder in folders:
        for path in sorted(folder.rglob("*.docx")):
            # Só textos anteriores a 2025: não podem conter a marca, que é de 2026.
            if path.name.startswith("~") or time.localtime(path.stat().st_mtime).tm_year >= 2025:
                continue
            try:
                document = from_file(path)
            except ValueError:
                continue
            identifier = f"humano-artigo-{sha256(document.normalized)[:10]}"
            bench.measure(identifier, "human", "published_article", document)
    if bible is None:
        return
    connection = sqlite3.connect(f"file:{bible.as_posix()}?mode=ro", uri=True)
    rows = [r[0] for r in connection.execute("SELECT texto FROM versiculos WHERE versao='ACF' ORDER BY id")]
    if len(rows) < BOOKS:
        raise SystemExit("versão ACF não encontrada na base")
    step = len(rows) // BOOKS
    for number in range(BOOKS):
        words: list[str] = []
        for verse in rows[number * step : (number + 1) * step]:
            words += verse.split()
            if len(words) >= 500:
                break
        bench.measure(f"humano-biblia-{number:02d}", "human", "bible_passage", from_text(" ".join(words)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--humanos", type=Path, action="append", default=[])
    parser.add_argument("--biblia", type=Path)
    args = parser.parse_args()
    bench = Bench(args.output, args.cache)
    human(bench, args.humanos, args.biblia)
    generated(bench, "full")
    generated(bench, "variants")
    print("FIM", len(bench.cases), "casos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
