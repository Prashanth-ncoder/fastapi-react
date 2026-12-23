from fastapi.testclient import TestClient

from app.api import app, todos

client = TestClient(app)


def test_health_returns_status_and_count():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "todos": len(todos)}


def test_health_does_not_change_data():
    before = [dict(t) for t in todos]
    client.get("/health")
    client.get("/health")
    assert todos == before
