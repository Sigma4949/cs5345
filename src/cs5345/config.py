"""Загрузка и валидация конфигурации.

Источник значений: ``--config PATH`` или ``pyproject.toml`` в текущем каталоге
(секция ``[tool.cs5345]``). Приоритет флагов CLI над файлом обеспечивается
в :mod:`cs5345.cli`.
"""

from __future__ import annotations

import logging
import tomllib
from pathlib import Path
from typing import Any

from .errors import ConfigError

__all__ = ["DEFAULTS", "load_config"]

logger = logging.getLogger("cs5345")

DEFAULTS: dict[str, Any] = {
    "encoding": "utf-8",
    "max_items": 1000,
    "strict": False,
}

_SECTION = "cs5345"


def load_config(path: Path | None = None) -> dict[str, Any]:
    """Прочитать конфигурацию и вернуть только известные и валидные ключи.

    Args:
        path: Явный путь к файлу конфигурации. Если ``None``, используется
            ``pyproject.toml`` из текущего каталога (при его наличии).

    Returns:
        Словарь с ключами из :data:`DEFAULTS` (возможно пустой).

    Raises:
        ConfigError: файл не найден, не читается, содержит некорректный TOML
            или недопустимые значения.
    """
    target = path if path is not None else _default_config_path()
    if target is None:
        return {}
    if not target.exists():
        raise ConfigError(f"config file not found: {target}")

    try:
        raw = tomllib.loads(target.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"invalid TOML in {target}: {exc}") from exc
    except OSError as exc:
        raise ConfigError(f"cannot read config {target}: {exc}") from exc

    section = _extract_section(raw, target)
    if not section:
        return {}

    known: dict[str, Any] = {}
    for key, value in section.items():
        if key not in DEFAULTS:
            logger.warning("unknown config key ignored: %s", key)
            continue
        known[key] = value
    return _validate(known, target)


def _default_config_path() -> Path | None:
    """Вернуть путь к ``pyproject.toml`` в текущем каталоге, если он есть."""
    candidate = Path.cwd() / "pyproject.toml"
    return candidate if candidate.is_file() else None


def _extract_section(raw: dict[str, Any], target: Path) -> dict[str, Any]:
    """Достать секцию ``[tool.cs5345]`` из разобранного TOML."""
    tool = raw.get("tool", {})
    if not isinstance(tool, dict):
        raise ConfigError(f"invalid TOML structure in {target}: 'tool' must be a table")
    section = tool.get(_SECTION, {})
    if not isinstance(section, dict):
        raise ConfigError(f"invalid TOML structure in {target}: 'tool.{_SECTION}' must be a table")
    return section


def _validate(values: dict[str, Any], target: Path) -> dict[str, Any]:
    """Проверить типы и допустимые значения заданных ключей конфигурации.

    Отсутствующие ключи не проверяются: они будут взяты из :data:`DEFAULTS`.
    """
    result = dict(values)

    if "encoding" in result:
        encoding = result["encoding"]
        if not isinstance(encoding, str) or not encoding:
            raise ConfigError(f"{target}: 'encoding' must be a non-empty string")

    if "max_items" in result:
        max_items = result["max_items"]
        if isinstance(max_items, bool) or not isinstance(max_items, int) or max_items <= 0:
            raise ConfigError(f"{target}: 'max_items' must be a positive integer")

    if "strict" in result and not isinstance(result["strict"], bool):
        raise ConfigError(f"{target}: 'strict' must be a boolean")

    return result
