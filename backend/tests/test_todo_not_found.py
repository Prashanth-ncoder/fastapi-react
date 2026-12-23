import copy

import pytest
from fastapi.testclient import TestClient

from app import api

client = TestClient(api.app)


@pytest.fixture(autouse=True)
def reset_todos():
    original = copy.deepcopy(api.todos)
    yield
    api.todos[:] = original


def test_put_unknown_id_returns_404():
    r = client.put("/todo/999", json={"item": "x"})
    assert r.status_code == 404
    assert r.json() == {"detail": "Todo with id 999 not found."}


def test_delete_unknown_id_returns_404():
    r = client.delete("/todo/999")
    assert r.status_code == 404
    assert r.json() == {"detail": "Todo with id 999 not found."}


def test_put_existing_id_returns_200():
    r = client.put("/todo/1", json={"item": "New"})
    assert r.status_code == 200
    assert r.json() == {"data": "Todo with id 1 has been updated."}


def test_delete_existing_id_returns_200():
    r = client.delete("/todo/2")
    assert r.status_code == 200
    assert r.json() == {"data": "Todo with id 2 has been removed."}
