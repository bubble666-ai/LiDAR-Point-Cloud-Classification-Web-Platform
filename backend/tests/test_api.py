"""API integration tests using FastAPI's TestClient."""

from fastapi.testclient import TestClient

from backend.src.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
