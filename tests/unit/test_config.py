from __future__ import annotations

import pytest

from app.config import Settings


PRIVACY_VARIABLES = (
    "CONFIDENTIAL_MODE",
    "RAW_TEXT_RETENTION_SECONDS",
    "LOG_TEXT_CONTENT",
    "ALLOW_EXTERNAL_PROVIDERS",
    "VERIFICATION_METADATA_RETENTION_DAYS",
    "AUDIT_EVIDENCE_RETENTION_DAYS",
    "TEMP_BUFFER_MAX_SECONDS",
)


def clear_privacy_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in PRIVACY_VARIABLES:
        monkeypatch.delenv(name, raising=False)


def test_defaults_are_zero_retention(monkeypatch: pytest.MonkeyPatch) -> None:
    clear_privacy_environment(monkeypatch)
    settings = Settings.from_environment()
    assert settings.confidential_mode is True
    assert settings.raw_text_retention_seconds == 0
    assert settings.log_text_content is False
    assert settings.allow_external_providers is False
    assert settings.verification_metadata_retention_days == 0


def test_confidential_mode_rejects_external_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    clear_privacy_environment(monkeypatch)
    monkeypatch.setenv("CONFIDENTIAL_MODE", "true")
    monkeypatch.setenv("ALLOW_EXTERNAL_PROVIDERS", "true")
    with pytest.raises(ValueError, match="CONFIDENTIAL_MODE"):
        Settings.from_environment()


def test_negative_retention_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    clear_privacy_environment(monkeypatch)
    monkeypatch.setenv("RAW_TEXT_RETENTION_SECONDS", "-1")
    with pytest.raises(ValueError, match="nao pode ser negativo"):
        Settings.from_environment()
