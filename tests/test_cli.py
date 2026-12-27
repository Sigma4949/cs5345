"""Тесты CLI: коды возврата, разделение stdout/stderr, JSON-вывод."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from cs5345 import __version__, cli


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        cli.main(["--version"])

    assert exc_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_version_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["version"]) == 0

    out = capsys.readouterr().out
    assert f"cs5345 {__version__}" in out
    assert "Python" in out


def test_version_command_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["version", "--json"]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "ok"
    assert payload["version"] == __version__


def test_run_requires_input(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        cli.main(["run"])

    assert exc_info.value.code == 2
    assert "--input" in capsys.readouterr().err


def test_unknown_flag_is_usage_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "a\n")

    with pytest.raises(SystemExit) as exc_info:
        cli.main(["run", "--input", str(source), "--nope"])

    assert exc_info.value.code == 2
    assert "--nope" in capsys.readouterr().err


def test_missing_input_file_returns_code_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["run", "--input", str(tmp_path / "missing.txt")]) == 3

    captured = capsys.readouterr()
    assert "input file not found" in captured.err
    assert "Traceback" not in captured.err
    assert captured.out == ""


def test_missing_input_file_json_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["run", "--input", str(tmp_path / "missing.txt"), "--json"]) == 3

    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "error"
    assert payload["code"] == 3


def test_run_prints_records(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "alpha\nbeta\n")

    assert cli.main(["run", "--input", str(source)]) == 0
    assert capsys.readouterr().out == "alpha\nbeta\n"


def test_run_json_output(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "alpha\nbeta\n")

    assert cli.main(["run", "--input", str(source), "--json"]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "ok"
    assert payload["version"] == __version__
    assert [item["raw"] for item in payload["result"]["items"]] == ["alpha", "beta"]
    assert payload["result"]["warnings"] == []


def test_run_writes_output_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "alpha\n")
    target = tmp_path / "out.txt"

    assert cli.main(["run", "--input", str(source), "--output", str(target)]) == 0

    assert capsys.readouterr().out == ""
    assert target.read_text(encoding="utf-8") == "alpha\n"


def test_dry_run_writes_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "alpha\n")
    target = tmp_path / "out.txt"

    exit_code = cli.main(
        ["run", "--input", str(source), "--output", str(target), "--dry-run", "--json"]
    )

    assert exit_code == 0
    assert not target.exists()
    payload = json.loads(capsys.readouterr().out)
    assert payload["result"]["items"][0]["raw"] == "alpha"


def test_max_items_truncates_and_warns(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "a\nb\nc\n")

    assert cli.main(["run", "--input", str(source), "--max-items", "1"]) == 0

    captured = capsys.readouterr()
    assert captured.out == "a\n"
    assert "truncated 2 record(s)" in captured.err


def test_strict_mode_returns_code_3(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "")

    assert cli.main(["run", "--input", str(source), "--strict", "--json"]) == 3

    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "error"
    assert payload["code"] == 3


def test_invalid_max_items_is_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = _write(tmp_path / "input.txt", "a\n")

    assert cli.main(["run", "--input", str(source), "--max-items", "0"]) == 2
    assert "positive integer" in capsys.readouterr().err


def test_config_command_defaults(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["config"]) == 0

    out = capsys.readouterr().out
    assert "encoding = utf-8" in out
    assert "max_items = 1000" in out
    assert "strict = false" in out


def test_config_command_reads_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "config.toml"
    target.write_text("[tool.cs5345]\nmax_items = 5\nstrict = true\n")

    assert cli.main(["config", "--config", str(target), "--json"]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["result"] == {"encoding": "utf-8", "max_items": 5, "strict": True}


def test_config_cli_flags_override_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "config.toml"
    target.write_text("[tool.cs5345]\nmax_items = 5\n")

    assert cli.main(["config", "--config", str(target), "--max-items", "9"]) == 0
    assert "max_items = 9" in capsys.readouterr().out


def test_invalid_config_returns_code_1(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "config.toml"
    target.write_text("[tool.cs5345\nmax_items = 3\n")

    assert cli.main(["config", "--config", str(target)]) == 1
    assert "invalid TOML" in capsys.readouterr().err


def test_global_flag_before_subcommand(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path / "input.txt", "alpha\n")

    assert cli.main(["--json", "run", "--input", str(source)]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "ok"
