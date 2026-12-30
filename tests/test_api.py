from fastapi.testclient import TestClient

from api.main import app


client = TestClient(app)


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "running"


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"


def test_satellites_endpoint():

    response = client.get("/satellites")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "not_connected"
    