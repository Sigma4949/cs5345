"""Интерфейс командной строки.

Слой отвечает только за разбор аргументов, форматирование вывода и коды
возврата. Прикладная логика живёт в :mod:`cs5345.core`.
"""

from __future__ import annotations

import argparse
import json
import logging
import platform
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from . import __version__
from .config import DEFAULTS, load_config
from .core import run as run_core
from .errors import Cs5345Error, UsageError
from .models import Options, Result

__all__ = ["build_parser", "main"]

logger = logging.getLogger("cs5345")

EXIT_OK = 0
EXIT_INTERNAL = 1


def build_parser() -> argparse.ArgumentParser:
    """Собрать парсер аргументов со всеми командами (см. docs/TZ.md, раздел 6.2)."""
    common = argparse.ArgumentParser(add_help=False)
    # default=SUPPRESS: значение не затирается, если флаг задан до подкоманды.
    common.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        default=argparse.SUPPRESS,
        help="подробный вывод диагностики в stderr",
    )
    common.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        default=argparse.SUPPRESS,
        help="подавить информационные сообщения",
    )
    common.add_argument(
        "--json",
        action="store_true",
        default=argparse.SUPPRESS,
        help="машинно-читаемый вывод в stdout",
    )
    common.add_argument(
        "--config",
        type=Path,
        default=argparse.SUPPRESS,
        metavar="PATH",
        help="путь к TOML-файлу конфигурации",
    )

    parser = argparse.ArgumentParser(
        prog="cs5345",
        description="Учебный проект cs5345: консольная утилита на Python.",
        parents=[common],
    )
    parser.add_argument("--version", action="version", version=f"cs5345 {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    run_parser = subparsers.add_parser(
        "run",
        parents=[common],
        help="обработать входной файл",
        description="Обработать входной файл и вывести результат.",
    )
    run_parser.add_argument(
        "--input", type=Path, required=True, metavar="PATH", help="входной файл"
    )
    run_parser.add_argument(
        "--output", type=Path, default=None, metavar="PATH", help="записать результат в файл"
    )
    run_parser.add_argument(
        "--dry-run", action="store_true", help="только разбор и проверки, без записи"
    )
    run_parser.add_argument("--encoding", default=None, help="кодировка входа (по умолчанию utf-8)")
    run_parser.add_argument(
        "--max-items", type=int, default=None, metavar="N", help="лимит обрабатываемых записей"
    )
    run_parser.add_argument(
        "--strict",
        action="store_true",
        default=None,
        help="превращать предупреждения в ошибку (код 3)",
    )
    run_parser.set_defaults(handler=_cmd_run)

    config_parser = subparsers.add_parser(
        "config",
        parents=[common],
        help="показать действующую конфигурацию",
        description="Показать конфигурацию с учётом файла и флагов CLI.",
    )
    config_parser.add_argument("--encoding", default=None, help="переопределить кодировку входа")
    config_parser.add_argument(
        "--max-items", type=int, default=None, metavar="N", help="переопределить лимит записей"
    )
    config_parser.add_argument(
        "--strict",
        action="store_true",
        default=None,
        help="переопределить strict-режим",
    )
    config_parser.set_defaults(handler=_cmd_config)

    version_parser = subparsers.add_parser(
        "version",
        parents=[common],
        help="показать версию",
        description="Показать версию пакета и интерпретатора.",
    )
    version_parser.set_defaults(handler=_cmd_version)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входа CLI. Возвращает код возврата процесса."""
    parser = build_parser()
    args = parser.parse_args(argv)
    _configure_logging(verbose=_flag(args, "verbose"), quiet=_flag(args, "quiet"))

    try:
        return int(args.handler(args))
    except Cs5345Error as exc:
        _report_error(exc, json_mode=_flag(args, "json"))
        return exc.exit_code
    except BrokenPipeError:  # pragma: no cover - поведение ОС
        return EXIT_INTERNAL


def _configure_logging(*, verbose: bool, quiet: bool) -> None:
    """Настроить логгер пакета: всё в stderr, stdout остаётся чистым."""
    if verbose:
        level = logging.DEBUG
    elif quiet:
        level = logging.ERROR
    else:
        level = logging.INFO

    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))

    logger.handlers.clear()
    logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False


def _flag(args: argparse.Namespace, name: str) -> bool:
    """Прочитать булев флаг с учётом ``argparse.SUPPRESS``."""
    return bool(getattr(args, name, False))


def _resolve_options(args: argparse.Namespace) -> Options:
    """Собрать настройки: значения по умолчанию < файл < флаги CLI."""
    config_path = getattr(args, "config", None)
    file_values = load_config(Path(config_path) if config_path is not None else None)
    values: dict[str, Any] = {**DEFAULTS, **file_values}

    encoding = getattr(args, "encoding", None)
    if encoding is not None:
        values["encoding"] = encoding

    max_items = getattr(args, "max_items", None)
    if max_items is not None:
        if max_items <= 0:
            raise UsageError("--max-items must be a positive integer")
        values["max_items"] = max_items

    strict = getattr(args, "strict", None)
    if strict is not None:
        values["strict"] = strict

    return Options(
        encoding=str(values["encoding"]),
        max_items=int(values["max_items"]),
        strict=bool(values["strict"]),
    )


def _cmd_run(args: argparse.Namespace) -> int:
    """Команда ``run``: обработать входной файл."""
    options = _resolve_options(args)
    result = run_core(Path(args.input), options)

    for warning in result.warnings:
        logger.warning(warning)

    json_mode = _flag(args, "json")
    text = _render(result, json_mode=json_mode)

    if args.dry_run:
        logger.info("dry-run: %d record(s) parsed, nothing written", len(result.items))
        if json_mode:
            print(text)
        return EXIT_OK

    if args.output is not None:
        try:
            Path(args.output).write_text(text + "\n", encoding="utf-8")
        except OSError as exc:
            raise Cs5345Error(f"cannot write {args.output}: {exc}") from exc
        logger.info("written %d record(s) to %s", len(result.items), args.output)
        return EXIT_OK

    print(text)
    return EXIT_OK


def _cmd_config(args: argparse.Namespace) -> int:
    """Команда ``config``: показать действующие настройки."""
    options = _resolve_options(args)
    if _flag(args, "json"):
        print(_dump({"status": "ok", "version": __version__, "result": options.to_dict()}))
        return EXIT_OK

    for key, value in options.to_dict().items():
        print(f"{key} = {_format_value(value)}")
    return EXIT_OK


def _cmd_version(args: argparse.Namespace) -> int:
    """Команда ``version``: версия пакета и интерпретатора."""
    version_info = f"cs5345 {__version__} (Python {platform.python_version()})"
    if _flag(args, "json"):
        print(
            _dump(
                {
                    "status": "ok",
                    "version": __version__,
                    "python": platform.python_version(),
                }
            )
        )
        return EXIT_OK
    print(version_info)
    return EXIT_OK


def _render(result: Result, *, json_mode: bool) -> str:
    """Представить результат в выбранном формате."""
    if json_mode:
        return _dump({"status": "ok", "version": __version__, "result": result.to_dict()})
    return "\n".join(item.raw for item in result.items)


def _dump(payload: dict[str, Any]) -> str:
    """Сериализовать словарь в JSON (UTF-8, без ASCII-эскейпинга)."""
    return json.dumps(payload, ensure_ascii=False, indent=2)


def _format_value(value: Any) -> str:
    """Отформатировать значение конфигурации для человекочитаемого вывода."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _report_error(exc: Cs5345Error, *, json_mode: bool) -> None:
    """Сообщить об ошибке: текст в stderr, при ``--json`` — JSON в stdout."""
    logger.error("%s", exc)
    if json_mode:
        print(_dump({"status": "error", "code": exc.exit_code, "message": str(exc)}))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
