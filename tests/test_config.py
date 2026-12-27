"""Unit-тесты загрузки конфигурации."""

from __future__ import annotations

from pathlib import Path

import pytest

from cs5345 import config
from cs5345.config import load_config
from cs5345.errors import ConfigError


def test_load_config_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="config file not found"):
        load_config(tmp_path / "nope.toml")


def test_load_config_reads_known_keys(tmp_path: Path) -> None:
    target = tmp_path / "config.toml"
    target.write_text('[tool.cs5345]\nencoding = "cp1251"\nmax_items = 7\nstrict = true\n')

    assert load_config(target) == {"encoding": "cp1251", "max_items": 7, "strict": True}


def test_load_config_without_section_returns_empty(tmp_path: Path) -> None:
    target = tmp_path / "config.toml"
    target.write_text("[tool.ruff]\nline-length = 100\n")

    assert load_config(target) == {}


def test_load_config_ignores_unknown_keys(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(config.logger, "propagate", True)
    target = tmp_path / "config.toml"
    target.write_text("[tool.cs5345]\nmystery = 1\nmax_items = 3\n")

    values = load_config(target)

    assert values == {"max_items": 3}
    assert "unknown config key ignored: mystery" in caplog.text


def test_load_config_invalid_toml(tmp_path: Path) -> None:
    target = tmp_path / "config.toml"
    target.write_text("[tool.cs5345\nmax_items = 3\n")

    with pytest.raises(ConfigError, match="invalid TOML"):
        load_config(target)


def test_load_config_section_must_be_table(tmp_path: Path) -> None:
    target = tmp_path / "config.toml"
    target.write_text("[tool]\ncs5345 = 5\n")

    with pytest.raises(ConfigError, match="must be a table"):
        load_config(target)


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ('encoding = ""\n', "'encoding' must be a non-empty string"),
        ("encoding = 42\n", "'encoding' must be a non-empty string"),
        ("max_items = 0\n", "'max_items' must be a positive integer"),
        ("max_items = true\n", "'max_items' must be a positive integer"),
        ('max_items = "10"\n', "'max_items' must be a positive integer"),
        ('strict = "yes"\n', "'strict' must be a boolean"),
    ],
)
def test_load_config_validates_values(tmp_path: Path, body: str, message: str) -> None:
    target = tmp_path / "config.toml"
    target.write_text(f"[tool.cs5345]\n{body}")

    with pytest.raises(ConfigError, match=message):
        load_config(target)


def test_load_config_without_pyproject_in_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    assert load_config() == {}


def test_load_config_picks_up_pyproject_in_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "pyproject.toml").write_text("[tool.cs5345]\nmax_items = 11\n")
    monkeypatch.chdir(tmp_path)

    assert load_config() == {"max_items": 11}
