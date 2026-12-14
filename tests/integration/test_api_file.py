from __future__ import annotations

from fastapi.testclient import TestClient

from app.api.main import app

client = TestClient(app)


def test_file_endpoint_returns_signed_report_without_content() -> None:
    response = client.post("/v1/verify/file", files={"file": ("a.txt", b"marcador-api-55e1")})
    assert response.status_code == 200
    assert response.json()["integrity"]["signature_algorithm"] == "Ed25519"
    assert "marcador-api-55e1" not in response.text


def test_external_is_blocked_by_default() -> None:
    response = client.post("/v1/verify/file", files={"file": ("a.txt", b"x y")}, data={"external": "mistral"})
    assert response.json()["privacy"]["external_providers_consulted"] == []


def test_foreign_origin_and_host_are_rejected() -> None:
    files = {"file": ("a.txt", b"x")}
    assert client.post("/v1/verify/file", files=files, headers={"Origin": "https://evil.example"}).status_code == 403
    assert client.get("/liveness", headers={"Host": "evil.example"}).status_code == 400


def test_bad_file_and_unknown_provider() -> None:
    assert client.post("/v1/verify/file", files={"file": ("a.exe", b"x")}).status_code == 400
    response = client.post("/v1/verify/file", files={"file": ("a.txt", b"x")}, data={"external": "outro"})
    assert response.status_code == 400
