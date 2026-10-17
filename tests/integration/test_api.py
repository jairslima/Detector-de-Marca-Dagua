from __future__ import annotations

from fastapi.testclient import TestClient

from app.api.main import app


client = TestClient(app)


def test_health_endpoints() -> None:
    assert client.get("/liveness").json() == {"status": "ok"}
    readiness = client.get("/readiness").json()
    assert readiness["status"] == "ready"
    assert readiness["synthid_profile_configured"] is False


def test_verify_endpoint_preserves_scope() -> None:
    marker = "Marcador HTTP privado 1bf03e21"
    response = client.post("/v1/verify/text", json={"text": marker})
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "unsupported"
    assert payload["confidential_mode"] is True
    assert marker not in response.text


def test_empty_text_is_rejected_without_echo() -> None:
    response = client.post("/v1/verify/text", json={"text": ""})
    assert response.status_code == 422
