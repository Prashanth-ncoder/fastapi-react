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


@pytest.mark.parametrize("length", [199, 200])
def test_post_accepts_up_to_200(length):
    r = client.post("/todo", json={"id": "3", "item": "a" * length})
    assert r.status_code == 200
    assert api.todos[-1] == {"id": "3", "item": "a" * length}


def test_post_rejects_201_and_adds_nothing():
    before = copy.deepcopy(api.todos)
    r = client.post("/todo", json={"id": "3", "item": "a" * 201})
    assert r.status_code == 422
    assert api.todos == before


@pytest.mark.parametrize("length", [199, 200])
def test_put_accepts_up_to_200(length):
    r = client.put("/todo/1", json={"item": "b" * length})
    assert r.status_code == 200
    assert api.todos[0]["item"] == "b" * length


def test_put_rejects_201_and_keeps_text():
    r = client.put("/todo/1", json={"item": "b" * 201})
    assert r.status_code == 422
    assert api.todos[0]["item"] == "Read a book."


def test_put_without_item_is_422():
    assert client.put("/todo/1", json={}).status_code == 422


def test_get_leaves_existing_todos_unchanged():
    r = client.get("/todo")
    assert r.json()["data"] == [
        {"id": "1", "item": "Read a book."},
        {"id": "2", "item": "Cycle around town."},
    ]
