from __future__ import annotations

from app.detectors.restricted import RESTRICTED

CAPABILITIES = (
    {
        "provider": "mistral",
        "detector_id": "mistral-official-api",
        "status": "ready",
        "evidence_level": "A",
        "scope": "watermark de texto da Mistral (envio externo, com consentimento)",
    },
    {
        "provider": "mistral",
        "detector_id": "mistral-audio-watermark",
        "status": "ready",
        "evidence_level": "A",
        "scope": "watermark de áudio da Mistral (envio externo, com consentimento)",
    },
    {
        "provider": "c2pa",
        "detector_id": "c2pa-local",
        "status": "ready",
        "evidence_level": "B",
        "scope": "Content Credentials em PDF, DOCX, imagem, áudio e vídeo (local)",
    },
    {
        "provider": "google",
        "detector_id": "google-synthid-local",
        "status": "configuration_required",
        "evidence_level": "C",
        "scope": "known local watermark configuration",
    },
    {
        "provider": "local",
        "detector_id": "file-metadata",
        "status": "ready",
        "evidence_level": "D",
        "scope": "programa declarado nos metadados (indício)",
    },
    {
        "provider": "local",
        "detector_id": "unicode-indicators",
        "status": "ready",
        "evidence_level": "E",
        "scope": "caracteres invisíveis e homóglifos (indício)",
    },
    *(
        {
            "provider": info.provider,
            "detector_id": info.detector_id,
            "status": info.status,
            "evidence_level": "A",
            "scope": info.reason,
        }
        for info in RESTRICTED
    ),
)
