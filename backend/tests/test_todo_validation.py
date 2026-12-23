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


def test_post_valid_item_stored():
    r = client.post("/todo", json={"item": "Buy milk"})
    assert r.status_code == 200
    assert api.todos[-1] == {"id": "3", "item": "Buy milk"}


@pytest.mark.parametrize("body", [{}, {"item": ""}, {"item": "   "}, {"item": "x" * 201}])
def test_post_invalid_rejected(body):
    before = copy.deepcopy(api.todos)
    assert client.post("/todo", json=body).status_code == 422
    assert api.todos == before


def test_post_limits_after_strip():
    assert client.post("/todo", json={"item": "  " + "x" * 200 + "  "}).status_code == 200
    assert api.todos[-1]["item"] == "x" * 200


def test_put_without_item_422():
    assert client.put("/todo/1", json={}).status_code == 422


@pytest.mark.parametrize("item", ["", "  ", "x" * 201])
def test_put_invalid_leaves_unchanged(item):
    assert client.put("/todo/1", json={"item": item}).status_code == 422
    assert api.todos[0]["item"] == "Read a book."


def test_put_valid_updates():
    assert client.put("/todo/1", json={"item": " New "}).status_code == 200
    assert api.todos[0]["item"] == "New"


def test_post_from_web_page_gets_unique_id():
    client.post("/todo", json={"id": "1", "item": "From UI"})
    ids = [t["id"] for t in client.get("/todo").json()["data"]]
    assert len(ids) == len(set(ids)) == 3
