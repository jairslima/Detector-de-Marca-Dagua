from __future__ import annotations

import pytest

PRIVACY_VARIABLES = ("CONFIDENTIAL_MODE", "ALLOW_EXTERNAL_PROVIDERS", "LOG_TEXT_CONTENT", "RAW_TEXT_RETENTION_SECONDS")


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """Chave de assinatura descartável e nenhum envio externo herdado do ambiente."""
    monkeypatch.setenv("AIWM_KEY_DIR", str(tmp_path_factory.mktemp("key")))
    for name in PRIVACY_VARIABLES:
        monkeypatch.delenv(name, raising=False)
