"""Модели данных: настройки, записи и результат обработки."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

__all__ = ["Item", "Options", "Result"]


@dataclass(frozen=True, slots=True)
class Options:
    """Параметры обработки (см. docs/TZ.md, раздел 10)."""

    encoding: str = "utf-8"
    max_items: int = 1000
    strict: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Вернуть настройки как словарь, пригодный для JSON."""
        return {
            "encoding": self.encoding,
            "max_items": self.max_items,
            "strict": self.strict,
        }


@dataclass(frozen=True, slots=True)
class Item:
    """Одна обработанная запись входа."""

    index: int
    raw: str

    def to_dict(self) -> dict[str, Any]:
        """Вернуть запись как словарь, пригодный для JSON."""
        return {"index": self.index, "raw": self.raw}


@dataclass(slots=True)
class Result:
    """Результат выполнения основной операции."""

    items: list[Item] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    elapsed_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Вернуть результат как словарь, пригодный для JSON."""
        return {
            "items": [item.to_dict() for item in self.items],
            "warnings": list(self.warnings),
            "elapsed_ms": self.elapsed_ms,
        }
