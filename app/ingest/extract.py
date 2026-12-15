"""Ingestão segura de texto, TXT, MD, DOCX e PDF, com hashes da cadeia de custódia.

Nada é gravado em disco: o arquivo é lido para a memória e descartado.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import io
from pathlib import Path
import re
import zipfile

from app.ingest.normalize import normalize
from app.isolate import IsolatedError, run_isolated

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024
MAX_ZIP_ENTRIES = 5000
MAX_PDF_PAGES = 1000
MAX_CHARACTERS = 500_000
SUPPORTED_SUFFIXES = {".txt": "text", ".md": "markdown", ".docx": "docx", ".pdf": "pdf"}
# Arquivos sem texto: só Content Credentials (e, no áudio, a marca d'água da Mistral).
MEDIA_TYPES = {
    ".jpg": ("image", "image/jpeg"),
    ".jpeg": ("image", "image/jpeg"),
    ".png": ("image", "image/png"),
    ".webp": ("image", "image/webp"),
    ".gif": ("image", "image/gif"),
    ".tif": ("image", "image/tiff"),
    ".tiff": ("image", "image/tiff"),
    ".avif": ("image", "image/avif"),
    ".heic": ("image", "image/heic"),
    ".mp3": ("audio", "audio/mpeg"),
    ".wav": ("audio", "audio/wav"),
    ".flac": ("audio", "audio/flac"),
    ".m4a": ("audio", "audio/mp4"),
    ".mp4": ("video", "video/mp4"),
    ".mov": ("video", "video/quicktime"),
}
MAX_MEDIA_BYTES = 100 * 1024 * 1024
PDF_TIMEOUT_SECONDS = 90.0


class IngestError(ValueError):
    """Entrada recusada ou ilegível."""


def sha256(data: bytes | str) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


@dataclass(frozen=True)
class Document:
    kind: str
    name: str | None
    data: bytes
    extracted: str
    normalized: str
    encoding: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    notes: tuple[str, ...] = ()
    mime: str | None = None

    @property
    def is_media(self) -> bool:
        return self.kind in ("image", "audio", "video")

    def describe(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "file_name": self.name,
            "size_bytes": len(self.data),
            "sha256_original": sha256(self.data),
            "sha256_extracted": None if self.is_media else sha256(self.extracted),
            "sha256_normalized": None if self.is_media else sha256(self.normalized),
            "characters": len(self.normalized),
            "words": len(self.normalized.split()),
            "encoding": self.encoding,
            "extraction_notes": list(self.notes),
        }


def _build(kind: str, name: str | None, data: bytes, extracted: str, **extra) -> Document:
    if len(extracted) > MAX_CHARACTERS:
        raise IngestError(f"Texto excede o limite de {MAX_CHARACTERS} caracteres")
    normalized = normalize(extracted)
    if not normalized.strip():
        raise IngestError("Nenhum texto encontrado na entrada")
    return Document(kind, name, data, extracted, normalized, **extra)


def from_text(text: str) -> Document:
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError as error:
        raise IngestError("Texto com codificação inválida") from error
    return _build("pasted_text", None, data, text, encoding="utf-8")


def _decode(data: bytes) -> tuple[str, str]:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        candidates: tuple[str, ...] = ("utf-16",)
    else:
        candidates = ("utf-8-sig", "cp1252")
    for encoding in candidates:
        try:
            text = data.decode(encoding)
        except UnicodeDecodeError:
            continue
        if "\x00" not in text:
            return text, encoding
    raise IngestError("Arquivo não parece ser texto")


def _docx(data: bytes) -> tuple[str, dict[str, str]]:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ZIP_ENTRIES or sum(e.file_size for e in entries) > MAX_UNCOMPRESSED_BYTES:
                raise IngestError("DOCX recusado: conteúdo descompactado grande demais")
            app_xml = archive.read("docProps/app.xml") if "docProps/app.xml" in archive.namelist() else b""
    except (zipfile.BadZipFile, OSError) as error:
        raise IngestError("DOCX inválido") from error
    try:
        from docx import Document as Docx

        docx = Docx(io.BytesIO(data))
        # Percorre o XML do corpo para incluir tabelas e caixas de texto na ordem do documento.
        lines = [
            "".join(node.text or "" for node in paragraph.iter("{*}t"))
            for paragraph in docx.element.body.iter("{*}p")
        ]
    except Exception as error:  # python-docx levanta vários tipos para XML quebrado
        raise IngestError("DOCX inválido") from error
    metadata = {}
    match = re.search(rb"<Application>([^<]{1,200})</Application>", app_xml)
    if match:
        metadata["application"] = match.group(1).decode("utf-8", "replace")
    return "\n".join(lines), metadata


def join_wrapped_lines(text: str) -> str:
    """Religa as linhas que a diagramação do PDF quebrou no meio do parágrafo.

    Uma linha quase tão longa quanto as maiores, ou seguida de minúscula, continua na seguinte.
    """
    lines = [line.rstrip() for line in text.split("\n")]
    lengths = sorted(len(line) for line in lines if line)
    if not lengths:
        return text
    full = 0.75 * lengths[int(0.9 * (len(lengths) - 1))]
    joined = [lines[0]]
    previous = lines[0]
    for line in lines[1:]:
        if previous and line and (len(previous) >= full or line.lstrip()[:1].islower()):
            joined[-1] += " " + line.lstrip()
        else:
            joined.append(line)
        previous = line
    return "\n".join(joined)


def _pdf_worker(data: bytes) -> tuple[str, dict[str, str], tuple[str, ...]]:
    from pypdf import PdfReader

    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted and not reader.decrypt(""):
            raise IngestError("PDF protegido por senha")
        if len(reader.pages) > MAX_PDF_PAGES:
            raise IngestError(f"PDF excede {MAX_PDF_PAGES} páginas")
        pages: list[str] = []
        total = 0
        for page in reader.pages:
            text = page.extract_text() or ""
            total += len(text)
            if total > MAX_CHARACTERS:
                raise IngestError(f"Texto excede o limite de {MAX_CHARACTERS} caracteres")
            pages.append(join_wrapped_lines(text))
        info = reader.metadata or {}
        metadata = {
            label: str(info[key])[:200]
            for key, label in (("/Producer", "producer"), ("/Creator", "creator"))
            if info.get(key)
        }
    except IngestError:
        raise
    except Exception as error:
        raise IngestError("PDF inválido ou ilegível") from error
    notes = (
        f"{len(pages)} página(s); linhas quebradas pela diagramação foram religadas por heurística, "
        "e a extração de PDF ainda pode enfraquecer o sinal estatístico",
    )
    return "\n".join(pages), metadata, notes


def _pdf(data: bytes) -> tuple[str, dict[str, str], tuple[str, ...]]:
    try:
        return run_isolated(_pdf_worker, (data,), PDF_TIMEOUT_SECONDS)
    except IsolatedError as error:
        raise IngestError(str(error) if error.name in ("IngestError", "Timeout", "Crash") else "PDF inválido ou ilegível") from None


def from_bytes(data: bytes, name: str) -> Document:
    suffix = Path(name).suffix.lower()
    if suffix in MEDIA_TYPES:
        kind, mime = MEDIA_TYPES[suffix]
        if not data or len(data) > MAX_MEDIA_BYTES:
            raise IngestError("Arquivo vazio ou acima do limite de 100 MB")
        return Document(kind, Path(name).name, data, "", "", mime=mime)
    kind = SUPPORTED_SUFFIXES.get(suffix)
    if kind is None:
        raise IngestError(f"Formato não suportado: {suffix or 'sem extensão'}")
    if len(data) > MAX_FILE_BYTES:
        raise IngestError("Arquivo excede o limite de 20 MB")
    name = Path(name).name
    if kind == "docx":
        text, metadata = _docx(data)
        return _build(kind, name, data, text, metadata=metadata, notes=("cabeçalhos, rodapés e notas não extraídos",))
    if kind == "pdf":
        text, metadata, notes = _pdf(data)
        return _build(kind, name, data, text, metadata=metadata, notes=notes)
    text, encoding = _decode(data)
    return _build(kind, name, data, text, encoding=encoding)


def from_file(path: str | Path) -> Document:
    path = Path(path)
    if not path.is_file():
        raise IngestError("Arquivo não encontrado")
    limit = MAX_MEDIA_BYTES if path.suffix.lower() in MEDIA_TYPES else MAX_FILE_BYTES
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    return from_bytes(data, path.name)
