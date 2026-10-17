from __future__ import annotations

from dataclasses import dataclass
import os


def _boolean(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"Valor booleano invalido para {name}")


def _non_negative_integer(name: str, default: int) -> int:
    value = int(os.getenv(name, str(default)))
    if value < 0:
        raise ValueError(f"{name} nao pode ser negativo")
    return value


@dataclass(frozen=True, slots=True)
class Settings:
    confidential_mode: bool
    raw_text_retention_seconds: int
    log_text_content: bool
    allow_external_providers: bool
    verification_metadata_retention_days: int
    audit_evidence_retention_days: int
    temp_buffer_max_seconds: int

    @classmethod
    def from_environment(cls) -> "Settings":
        confidential = _boolean("CONFIDENTIAL_MODE", True)
        settings = cls(
            confidential_mode=confidential,
            raw_text_retention_seconds=_non_negative_integer("RAW_TEXT_RETENTION_SECONDS", 0),
            log_text_content=_boolean("LOG_TEXT_CONTENT", False),
            allow_external_providers=_boolean("ALLOW_EXTERNAL_PROVIDERS", False),
            verification_metadata_retention_days=_non_negative_integer("VERIFICATION_METADATA_RETENTION_DAYS", 0),
            audit_evidence_retention_days=_non_negative_integer("AUDIT_EVIDENCE_RETENTION_DAYS", 0),
            temp_buffer_max_seconds=_non_negative_integer("TEMP_BUFFER_MAX_SECONDS", 300),
        )
        if confidential and (
            settings.raw_text_retention_seconds != 0
            or settings.log_text_content
            or settings.allow_external_providers
        ):
            raise ValueError("CONFIDENTIAL_MODE exige retencao zero, logs sem texto e provedores externos desabilitados")
        return settings
