"""Smoke tests for QT-435: requirements file and the API start-up.

Run from backend/ with the requirements installed: pytest tests
"""
import json
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent


def _requirements():
    lines = (BACKEND / "requirements.txt").read_text().splitlines()
    return [x.strip() for x in lines if x.strip() and not x.startswith("#")]


def test_requirements_list_fastapi_and_uvicorn_with_version_rules():  # AC-1
    reqs = {}
    for line in _requirements():
        name = line.split("[")[0].split(">")[0].split("=")[0].split("<")[0]
        reqs[name.lower()] = line
    assert {"fastapi", "uvicorn"} <= set(reqs)
    for name in ("fastapi", "uvicorn"):
        assert any(op in reqs[name] for op in (">=", "==", "~=")), reqs[name]


def test_api_starts_and_root_returns_welcome_message():  # AC-2, AC-3
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.api:app", "--port", str(port)],
        cwd=BACKEND, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        body = None
        for _ in range(50):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as r:
                    body = json.loads(r.read())
                break
            except OSError:
                time.sleep(0.2)
        assert body == {"message": "Welcome to your todo list."}
    finally:
        proc.terminate()
        proc.wait(timeout=10)
