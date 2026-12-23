import importlib
import json
import logging
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import storage


@pytest.fixture
def todos_file(tmp_path, monkeypatch):
    path = tmp_path / "todos.json"
    monkeypatch.setenv("TODOS_FILE", str(path))
    return path


def load_app():
    import app.api as api
    return importlib.reload(api)


def test_fresh_start_is_empty(todos_file):
    client = TestClient(load_app().app)
    assert client.get("/todo").json() == {"data": []}


def test_add_update_delete_write_file(todos_file):
    client = TestClient(load_app().app)
    client.post("/todo", json={"id": "1", "item": "a"})
    assert json.loads(todos_file.read_text()) == [{"id": "1", "item": "a"}]
    client.put("/todo/1", json={"item": "b"})
    assert json.loads(todos_file.read_text()) == [{"id": "1", "item": "b"}]
    client.delete("/todo/1")
    assert json.loads(todos_file.read_text()) == []


def test_not_found_does_not_write(todos_file):
    client = TestClient(load_app().app)
    client.put("/todo/9", json={"item": "x"})
    client.delete("/todo/9")
    assert not todos_file.exists()


def test_data_survives_reload(todos_file):
    client = TestClient(load_app().app)
    client.post("/todo", json={"id": "1", "item": "a"})
    client.post("/todo", json={"id": "2", "item": "b"})
    client.put("/todo/1", json={"item": "a2"})
    client.delete("/todo/2")
    client = TestClient(load_app().app)
    assert client.get("/todo").json() == {"data": [{"id": "1", "item": "a2"}]}


@pytest.mark.parametrize("content", ["", "  \n"])
def test_empty_file_is_empty_list(todos_file, content):
    todos_file.write_text(content)
    assert storage.load_todos() == []


@pytest.mark.parametrize("content", ["{not json", '{"a": 1}'])
def test_corrupt_file_warns_and_starts_empty(todos_file, caplog, content):
    todos_file.write_text(content)
    with caplog.at_level(logging.WARNING):
        client = TestClient(load_app().app)
    assert client.get("/todo").json() == {"data": []}
    assert any(r.levelno == logging.WARNING for r in caplog.records)


def test_default_path(monkeypatch):
    monkeypatch.delenv("TODOS_FILE", raising=False)
    assert storage.get_path().name == "todos.json"
    assert storage.get_path().parent.name == "backend"


def test_gitignore_entry():
    root = Path(__file__).resolve().parents[2]
    assert "backend/todos.json" in (root / ".gitignore").read_text().splitlines()
