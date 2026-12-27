"""Версия должна совпадать во всех местах, где она указана."""

from __future__ import annotations

import tomllib
from pathlib import Path

from cs5345 import __version__

ROOT = Path(__file__).resolve().parents[1]


def test_version_matches_pyproject() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert data["project"]["version"] == __version__


def test_version_matches_static_demo_page() -> None:
    page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")

    assert f'const VERSION = "{__version__}";' in page


def test_version_is_semver_like() -> None:
    parts = __version__.split(".")

    assert len(parts) == 3
    assert all(part.isdigit() for part in parts)


def test_changelog_has_section_for_current_version() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

    assert f"## [{__version__}]" in changelog
