"""Congela os vetores reais da Mistral: confere na API e grava conteúdo e manifesto.

Uso: python tests/golden/mistral/freeze_vectors.py <pasta_com_positivos> <texto_humano>
Os positivos (com_marca_<idioma>.txt + .meta.json) são versionados; o texto humano
fica em private/ (fora do git) e só o hash entra no manifesto.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys

from app.detectors.mistral import MistralDetector, load_api_key
from app.ingest.extract import from_file

HERE = Path(__file__).resolve().parent


def main(source: Path, human: Path) -> int:
    detector = MistralDetector(load_api_key())
    (HERE / "private").mkdir(exist_ok=True)
    cases = [(path, "mistral_generated", path.stem.rsplit("_", 1)[1]) for path in sorted(source.glob("com_marca_*.txt"))]
    cases.append((human, "human", "pt-BR"))
    vectors = []
    for path, kind, language in cases:
        document = from_file(path)
        result = detector.detect_document(document)
        identifier = f"mistral-{'positive' if kind == 'mistral_generated' else 'human'}-{language.lower()}"
        name = f"{identifier}.txt" if kind == "mistral_generated" else f"private/{identifier}.txt"
        (HERE / name).write_bytes(document.normalized.encode("utf-8"))
        provenance = {"kind": kind, "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        if kind == "mistral_generated":
            meta = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
            provenance.update(
                source="API de chat da Mistral com watermarking=true",
                **{k: meta[k] for k in ("requested_model", "temperature", "prompt") if k in meta},
            )
            provenance["license_or_authorization"] = "gerado para este projeto"
        else:
            provenance.update(
                source="artigo do autor do projeto, arquivo anterior a 2025",
                license_or_authorization="autor do projeto; conteúdo não versionado",
            )
        vectors.append(
            {
                "id": identifier,
                "content_path": name,
                "input_hash_sha256": document.describe()["sha256_normalized"],
                "expected_status": "detected" if kind == "mistral_generated" else "not_detected",
                "observed_status": result.status,
                "language": language,
                "words": len(document.normalized.split()),
                "detector_version": detector.detector_version,
                "raw_result_sha256": (result.details.get("whole_text") or {}).get("raw_result_sha256"),
                "provenance": provenance,
            }
        )
        print(identifier, result.status, len(document.normalized.split()), "palavras")
    (HERE / "manifest.json").write_text(
        json.dumps({"manifest_version": "1.0.0", "vectors": vectors}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    bad = [v["id"] for v in vectors if v["observed_status"] != v["expected_status"]]
    print("divergentes:", bad or "nenhum")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), Path(sys.argv[2])))
