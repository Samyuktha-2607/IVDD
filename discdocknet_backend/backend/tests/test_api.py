from fastapi.testclient import TestClient

from discdocknet.api import app


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert "Docking scores are model-dependent estimates" in response.json()["disclaimer"]
