from fastapi.testclient import TestClient
from app.presentation.main import app


def test_health_check():
    client = TestClient(app)
    response = client.get("/api/v1/system/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0"}
