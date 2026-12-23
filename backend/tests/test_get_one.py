import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.api import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_get_existing_todo():
    response = client.get("/todo/1")
    assert response.status_code == 200
    assert response.json() == {"data": {"id": "1", "item": "Read a book."}}


def test_get_unknown_todo():
    response = client.get("/todo/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo with id 999 not found"}


def test_get_non_integer_id():
    assert client.get("/todo/abc").status_code == 422
