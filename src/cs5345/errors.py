"""Типизированные исключения проекта.

Каждое исключение знает свой код возврата (см. docs/TZ.md, раздел 9.1).
"""

from __future__ import annotations

__all__ = ["ConfigError", "Cs5345Error", "InputError", "UsageError"]


class Cs5345Error(Exception):
    """База для всех ошибок библиотеки. Код возврата по умолчанию — 1."""

    exit_code: int = 1


class ConfigError(Cs5345Error):
    """Ошибка конфигурации: файл не найден, некорректный TOML или значение."""

    exit_code = 1


class UsageError(Cs5345Error):
    """Ошибка использования CLI: несовместимые или недостающие аргументы."""

    exit_code = 2


class InputError(Cs5345Error):
    """Ошибка входных данных: файл недоступен, неверная кодировка, strict-режим."""

    exit_code = 3
