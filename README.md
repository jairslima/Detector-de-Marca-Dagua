# AI Text Provenance Auditor by Jair Lima

[Português](README.pt-BR.md)

Checks text, documents, images and audio for **verifiable technical marks** of AI generation and produces an auditable report (signed JSON and PDF).

It does not judge authorship by writing style and never claims that "AI wrote this". A positive result means a mark was found by the detector named in the report. **The absence of a mark does not prove human authorship.** Every conclusion starts by listing what was verified and what was not.

The interface and reports are in Brazilian Portuguese.

## What is checked

| Level | Check | Status |
|---|---|---|
| A | Mistral official detector, text and audio (sends content out, with consent) | works |
| A | Claude, OpenAI, Microsoft | requires provider access |
| A | Gemini (text) | waiting for the provider |
| B | Content Credentials (C2PA) in PDF, DOCX, images, audio and video | works, local |
| C | SynthID with your own profile | not configured yet |
| D | Software declared in file metadata | indicator only |
| E | Invisible characters and homoglyphs | indicator only |

Inputs: pasted text, TXT, MD, DOCX, PDF (up to 20 MB and 500,000 characters), images, audio and video (up to 100 MB).

No program can currently detect Claude or Gemini text marks without access granted by those providers.

## How reliable is the text detector?

We measured the Mistral detector on Portuguese texts (14 December 2026): it found the mark in 27 of 36 marked texts of about 800 words (5 of 12 at temperature 0.7, 12 of 12 at 1.2), in 9 of 36 when cut to 400 words, and reported no mark in any of 57 unmarked texts. A negative result therefore says little, especially for short texts. Numbers and conditions are in [benchmarks/README.md](benchmarks/README.md); `tools/benchmark.py` reproduces the measurement.

## Download

Windows executables are on the [releases page](https://github.com/jairslima/Detector-de-Marca-Dagua/releases). They are not code-signed, so Windows SmartScreen may warn you. You can also build them from source.

## Usage

Graphical interface: run `AI Text Provenance Auditor by Jair Lima.exe`. Tick the Mistral box only if the content may leave your computer.

Command line (external checks require both variables and the `--externo` option):

```powershell
$env:CONFIDENTIAL_MODE = 'false'
$env:ALLOW_EXTERNAL_PROVIDERS = 'true'
aiwm verificar document.pdf --externo mistral --carimbo --json audit.json --pdf audit.pdf
aiwm verificar-relatorio audit.json
aiwm chave          # fingerprint of your signing key
aiwm capacidades
aiwm servir         # API on 127.0.0.1:8000, no authentication, this computer only
```

The Mistral key is read from `MISTRAL_API_KEY` or from `%USERPROFILE%\.api_keys\credentials.env`.

`--carimbo` adds an RFC 3161 timestamp from the public [Sigstore](https://www.sigstore.dev/) authority. Only a hash of the report signature is sent. It shows a third party that the report already existed at that time.

## Limits you should know

- Watermarks are statistical: false negatives and false positives happen.
- Short texts, low generation temperature, paraphrase, translation and editing weaken the signal.
- Only marks from services hosted by Mistral are recognised.
- A valid C2PA signature from an unknown signer proves the file matches that signature, not who signed it. The report says when the signer is not confirmed.
- The report signature proves it has not changed since it was issued by whoever holds the key. It is not a legal digital certificate. For others to check it, give them your key fingerprint (`aiwm chave`) through a separate channel and use `--impressao-digital`.

## Security

- The analysed content is never stored or logged; the report keeps hashes, counts and the file name.
- Without explicit consent nothing is sent out. The one exception you opt into with `--carimbo` sends only a hash.
- Analysed files cannot make the program access URLs (remote C2PA manifests and OCSP are disabled).
- PDF and C2PA parsing run in a separate process that is killed after a time limit. DOCX files with excessive uncompressed content, oversized files and protected PDFs are refused.
- The private signing key is stored in `%APPDATA%\AIProvenanceAuditor\` without a password. Anyone with access to your Windows account can sign as you.
- The API has no authentication: it listens on 127.0.0.1 only and refuses other origins. Do not expose it as a service.

## Development

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock
.venv\Scripts\python -m pip install -e . --no-deps
.venv\Scripts\python -m pytest            # offline
$env:AIWM_LIVE='1'; .venv\Scripts\python -m pytest   # includes the real APIs
.\build.cmd                               # builds both .exe files in dist\
```

Project continuity notes (Portuguese): `PROJECT.md`. License: MIT.
