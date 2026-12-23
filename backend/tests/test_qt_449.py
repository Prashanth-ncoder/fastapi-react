import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import api  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        api,
        "todos",
        [
            {"id": "1", "item": "Buy Milk"},
            {"id": "2", "item": "Read a book."},
            {"id": "3", "item": "milk the cow"},
        ],
    )
    return TestClient(api.app)


def ids(resp):
    return [t["id"] for t in resp.json()["data"]]


def test_match(client):
    assert ids(client.get("/todo", params={"q": "milk"})) == ["1", "3"]


def test_no_match(client):
    r = client.get("/todo", params={"q": "zzz"})
    assert r.status_code == 200 and r.json()["data"] == []


def test_case_insensitive(client):
    assert ids(client.get("/todo", params={"q": "MILK"})) == ["1", "3"]


def test_spaces_ignored(client):
    assert ids(client.get("/todo", params={"q": "  book  "})) == ["2"]


def test_empty_and_blank_q_return_all(client):
    assert ids(client.get("/todo", params={"q": ""})) == ["1", "2", "3"]
    assert ids(client.get("/todo", params={"q": "   "})) == ["1", "2", "3"]
    assert ids(client.get("/todo")) == ["1", "2", "3"]


def test_q_too_long_422(client):
    assert client.get("/todo", params={"q": "a" * 101}).status_code == 422
    assert client.get("/todo", params={"q": "a" * 100}).status_code == 200
