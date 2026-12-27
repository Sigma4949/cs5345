"""Прикладная логика (core). Не зависит от CLI и не пишет в stdout."""

from __future__ import annotations

import time
from pathlib import Path

from .errors import InputError
from .models import Item, Options, Result

__all__ = ["run", "run_text"]


def run(input_path: Path, options: Options) -> Result:
    """Прочитать входной файл и вернуть результат обработки.

    Args:
        input_path: Путь к входному файлу.
        options: Параметры обработки.

    Returns:
        :class:`~cs5345.models.Result` с записями, предупреждениями и временем.

    Raises:
        InputError: файл не найден или недоступен для чтения, некорректная
            кодировка, либо включён ``strict`` и появились предупреждения.
    """
    started = time.perf_counter()
    try:
        text = input_path.read_text(encoding=options.encoding)
    except FileNotFoundError as exc:
        raise InputError(f"input file not found: {input_path}") from exc
    except IsADirectoryError as exc:
        raise InputError(f"input path is a directory: {input_path}") from exc
    except PermissionError as exc:
        raise InputError(f"permission denied: {input_path}") from exc
    except UnicodeDecodeError as exc:
        raise InputError(f"cannot decode {input_path} as {options.encoding}: {exc.reason}") from exc
    except OSError as exc:
        raise InputError(f"cannot read {input_path}: {exc}") from exc

    result = run_text(text, options)
    result.elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
    return result


def run_text(text: str, options: Options) -> Result:
    """Обработать уже прочитанный текст (удобно для тестов и повторного использования).

    Пустые строки и строки из пробелов игнорируются. Если записей больше
    ``max_items``, лишние отбрасываются с предупреждением.
    """
    warnings: list[str] = []
    lines = [line.strip() for line in text.splitlines()]
    records = [line for line in lines if line]

    if not records:
        warnings.append("empty input: no records to process")

    items = [Item(index=index, raw=line) for index, line in enumerate(records)]
    if len(items) > options.max_items:
        dropped = len(items) - options.max_items
        items = items[: options.max_items]
        warnings.append(f"truncated {dropped} record(s) to max_items={options.max_items}")

    if options.strict and warnings:
        raise InputError("strict mode: " + "; ".join(warnings))

    return Result(items=items, warnings=warnings)
