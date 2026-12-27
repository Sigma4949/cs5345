"""Unit-тесты прикладной логики."""

from __future__ import annotations

from pathlib import Path

import pytest

from cs5345.core import run, run_text
from cs5345.errors import InputError
from cs5345.models import Item, Options, Result


def test_run_text_returns_items_with_indexes() -> None:
    result = run_text("alpha\nbeta\n", Options())

    assert result.items == [Item(index=0, raw="alpha"), Item(index=1, raw="beta")]
    assert result.warnings == []


def test_run_text_skips_blank_lines() -> None:
    result = run_text("a\n\n   \nb\n", Options())

    assert [item.raw for item in result.items] == ["a", "b"]


def test_run_text_empty_input_adds_warning() -> None:
    result = run_text("   \n\n", Options())

    assert result.items == []
    assert result.warnings == ["empty input: no records to process"]


def test_run_text_truncates_to_max_items() -> None:
    result = run_text("\n".join(str(i) for i in range(5)), Options(max_items=2))

    assert len(result.items) == 2
    assert result.warnings == ["truncated 3 record(s) to max_items=2"]


def test_run_text_strict_turns_warning_into_error() -> None:
    with pytest.raises(InputError, match="strict mode"):
        run_text("", Options(strict=True))


def test_run_reads_file_and_measures_time(tmp_path: Path) -> None:
    source = tmp_path / "input.txt"
    source.write_text("one\ntwo\n", encoding="utf-8")

    result = run(source, Options())

    assert [item.raw for item in result.items] == ["one", "two"]
    assert result.elapsed_ms >= 0.0


def test_run_missing_file_raises_input_error(tmp_path: Path) -> None:
    with pytest.raises(InputError, match="input file not found"):
        run(tmp_path / "missing.txt", Options())


def test_run_directory_raises_input_error(tmp_path: Path) -> None:
    with pytest.raises(InputError, match="is a directory"):
        run(tmp_path, Options())


def test_run_invalid_encoding_raises_input_error(tmp_path: Path) -> None:
    source = tmp_path / "binary.txt"
    source.write_bytes(b"\xff\xfe\x00\x01")

    with pytest.raises(InputError, match="cannot decode"):
        run(source, Options())


def test_result_to_dict_is_json_ready() -> None:
    result = Result(items=[Item(index=0, raw="x")], warnings=["w"], elapsed_ms=1.5)

    assert result.to_dict() == {
        "items": [{"index": 0, "raw": "x"}],
        "warnings": ["w"],
        "elapsed_ms": 1.5,
    }


def test_options_to_dict_is_json_ready() -> None:
    assert Options().to_dict() == {"encoding": "utf-8", "max_items": 1000, "strict": False}
