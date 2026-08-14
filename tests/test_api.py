import hashlib

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthcheck() -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_security_headers() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert "default-src 'none'" in response.headers["content-security-policy"]
    assert response.headers["cache-control"] == "no-store"


def test_hash_endpoint() -> None:
    value = "devsecops"
    response = client.post("/v1/hash", json={"text": value})
    assert response.status_code == 200
    assert response.json() == {
        "algorithm": "sha256",
        "digest": hashlib.sha256(value.encode()).hexdigest(),
    }


def test_hash_rejects_empty_input() -> None:
    response = client.post("/v1/hash", json={"text": ""})
    assert response.status_code == 422


def test_hash_rejects_oversized_input() -> None:
    response = client.post("/v1/hash", json={"text": "A" * 1025})
    assert response.status_code == 422
