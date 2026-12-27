# Changelog

Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/),
версионирование — [SemVer](https://semver.org/lang/ru/).

## [Unreleased]

### Добавлено

- `docs/TZ.md` — техническое задание (v0.1): требования, архитектура, интерфейсы,
  план работ, критерии приёмки, риски.
- `README.md` — краткое описание проекта, установка, примеры запуска.
- `.pre-commit-config.yaml` — ruff + базовые проверки файлов.
- `examples/input.txt` и `scripts/demo.sh` — пример данных и демонстрация всех
  команд CLI с кодами возврата.
- `scripts/webdemo.py` — демо-витрина в браузере (stdlib, без зависимостей),
  вызывающая `cs5345.core.run_text`; тесты в `tests/test_webdemo.py`.
- `docs/index.html` — статическая витрина (JS-порт `run_text`) для публикации
  без сервера: открывается как файл или через raw.githack.
- `START.bat`, `START-WEB.bat`, `start.sh` — лаунчеры в один щелчок и пошаговая
  инструкция `КАК-ЗАПУСТИТЬ.md`.

## [0.1.0] — 2026-12-27

### Добавлено

- Каркас пакета `cs5345` (`src`-layout): `cli.py`, `config.py`, `core.py`,
  `errors.py`, `models.py`.
- CLI-команды `run`, `config`, `version` с флагами `--input`, `--output`,
  `--dry-run`, `--json`, `--verbose`, `--quiet`, `--config`, `--encoding`,
  `--max-items`, `--strict`.
- Конфигурация через `[tool.cs5345]` в `pyproject.toml` с приоритетом
  «флаги CLI > файл > значения по умолчанию».
- Единые коды возврата: 0 — успех, 1 — конфигурация/внутренняя ошибка,
  2 — ошибка использования, 3 — ошибка входных данных.
- 44 теста (unit + CLI), покрытие 93 %.
- CI на GitHub Actions: ruff, mypy --strict, pytest, smoke-тест CLI,
  матрица Python 3.11–3.13.
