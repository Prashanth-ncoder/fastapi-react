import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "todos.json"


def get_path() -> Path:
    return Path(os.environ.get("TODOS_FILE") or DEFAULT_PATH)


def load_todos() -> list:
    path = get_path()
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except OSError as exc:
        logger.warning("Could not read todos file %s: %s", path, exc)
        return []
    if not text.strip():
        return []
    try:
        data = json.loads(text)
    except ValueError as exc:
        logger.warning("Todos file %s is corrupt, starting empty: %s", path, exc)
        return []
    if not isinstance(data, list):
        logger.warning("Todos file %s does not hold a list, starting empty", path)
        return []
    return data


def save_todos(todos: list) -> None:
    path = get_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(todos), encoding="utf-8")
    os.replace(tmp, path)
