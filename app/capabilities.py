from __future__ import annotations

CAPABILITIES = (
    {
        "provider": "google",
        "detector_id": "google-synthid-local",
        "status": "configuration_required",
        "scope": "known local watermark configuration",
    },
    {
        "provider": "anthropic",
        "detector_id": None,
        "status": "waiting_for_public_spec",
        "scope": "text watermark verification",
    },
    {
        "provider": "openai",
        "detector_id": None,
        "status": "waiting_for_public_spec",
        "scope": "text watermark verification",
    },
)
