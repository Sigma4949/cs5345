"""Тесты демо-сервера: разбор запроса и вызов core-логики."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

from cs5345.errors import InputError


def _load_webdemo() -> ModuleType:
    path = Path(__file__).resolve().parents[1] / "scripts" / "webdemo.py"
    spec = importlib.util.spec_from_file_location("cs5345_webdemo", path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


webdemo = _load_webdemo()


def test_parse_request_defaults() -> None:
    text, options = webdemo._parse_request(b'{"text":"alpha\\nbeta\\n"}')

    assert text == "alpha\nbeta\n"
    assert options.max_items == 1000
    assert options.strict is False


def test_parse_request_overrides() -> None:
    text, options = webdemo._parse_request(b'{"text":"a","max_items":3,"strict":true}')

    assert text == "a"
    assert options.max_items == 3
    assert options.strict is True


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (b"not json", "invalid JSON"),
        (b"[1, 2]", "must be a JSON object"),
        (b'{"text": 5}', "'text' must be a string"),
        (b'{"max_items": 0}', "'max_items' must be a positive integer"),
        (b'{"strict": "yes"}', "'strict' must be a boolean"),
    ],
)
def test_parse_request_rejects_bad_payload(raw: bytes, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        webdemo._parse_request(raw)


def test_webdemo_strict_mode_surfaces_input_error() -> None:
    _, options = webdemo._parse_request(b'{"text":"  ","strict":true}')

    with pytest.raises(InputError, match="strict mode"):
        webdemo.run_text("  ", options)
