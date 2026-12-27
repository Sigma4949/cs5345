# cs5345

Учебный проект на Python: консольная утилита `cs5345` с выделенной библиотечной
частью, тестами, статическим анализом и CI.

> **Статус:** v0.2.0. Готов каркас (этап M0 по ТЗ) и минимальная прикладная логика
> чтения/нормализации входного файла. Прикладная задача подставляется в слой
> `core` — см. допущение A-1 в [docs/TZ.md](docs/TZ.md).

## Запуск в один клик

1. Скачайте архив: https://github.com/Sigma4949/cs5345/archive/refs/heads/arena/1c2da56f-cs5345.zip
2. Распакуйте.
3. **Windows** — двойной щелчок по `START.bat`. **macOS/Linux** — `bash start.sh`.
   Витрина в браузере: `START-WEB.bat` или `bash start.sh web`.
   Совсем без Python: двойной щелчок по `docs/index.html`.

Подробная пошаговая инструкция (включая «Python не установлен») —
[КАК-ЗАПУСТИТЬ.md](КАК-ЗАПУСТИТЬ.md).

## Быстрые ссылки

| Что | Где |
| --- | --- |
| Код программы | `src/cs5345/` (ветка `arena/1c2da56f-cs5345`) |
| ТЗ | `docs/TZ.md` |
| Открыть витрину в браузере | https://cdn.jsdelivr.net/gh/Sigma4949/cs5345@v0.2.0/docs/index.html |
| Витрина (файл) | `docs/index.html` — открывается локально двойным щелчком |
| Витрина с живым Python-бэкендом | `python3 scripts/webdemo.py` → http://localhost:8000 |
| Как запустить (по шагам) | `КАК-ЗАПУСТИТЬ.md` |
| Лаунчеры | `START.bat`, `START-WEB.bat` (Windows), `start.sh` (macOS/Linux) |

Статическая витрина повторяет поведение `core.run_text` на JavaScript и не требует
Python; живая вызывает настоящий код из `src/cs5345`.

## Что внутри

| Слой | Файл | Ответственность |
| --- | --- | --- |
| CLI | `src/cs5345/cli.py` | аргументы, вывод, коды возврата |
| Конфигурация | `src/cs5345/config.py` | TOML `[tool.cs5345]`, валидация, приоритеты |
| Логика | `src/cs5345/core.py` | обработка входных данных, без print/argparse |
| Модели | `src/cs5345/models.py` | `Options`, `Item`, `Result` |
| Ошибки | `src/cs5345/errors.py` | типизированные исключения с кодами возврата |

## Требования

- Python 3.11+ (проверяется в CI на 3.11, 3.12, 3.13)
- Linux, macOS или Windows

## Скачать

| Что | Ссылка |
| --- | --- |
| Последний релиз | https://github.com/Sigma4949/cs5345/releases/latest |
| Релиз v0.2.0 (страница) | https://github.com/Sigma4949/cs5345/releases/tag/v0.2.0 |
| Архив ZIP (тег v0.2.0) | https://github.com/Sigma4949/cs5345/archive/refs/tags/v0.2.0.zip |
| Архив TAR.GZ (тег v0.2.0) | https://github.com/Sigma4949/cs5345/archive/refs/tags/v0.2.0.tar.gz |
| Ветка разработки (ZIP) | https://github.com/Sigma4949/cs5345/archive/refs/heads/arena/1c2da56f-cs5345.zip |

Или через git:

```bash
git clone https://github.com/Sigma4949/cs5345.git
cd cs5345
git checkout arena/1c2da56f-cs5345
```

## Установка

```bash
cd cs5345                          # папка из архива или клона
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cs5345 version                     # проверка: видно версию и Python
```

Без установки (из корня проекта):

```bash
PYTHONPATH=src python3 -m cs5345 run --input examples/input.txt
```

## Быстрый старт

```bash
cs5345 version
cs5345 config
printf 'alpha\nbeta\n' > input.txt
cs5345 run --input input.txt
cs5345 run --input input.txt --json
cs5345 run --input input.txt --output result.txt
cs5345 run --input input.txt --dry-run --json
cs5345 run --help
```

То же самое без установки пакета:

```bash
PYTHONPATH=src python -m cs5345 run --input input.txt
```

### Демонстрация всех возможностей

```bash
bash scripts/demo.sh
```

Скрипт последовательно запускает `version`, `config`, `run` (обычный вывод, `--json`,
`--max-items`, `--output`, `--dry-run`) и показывает коды возврата на ошибках.
Тестовые данные — `examples/input.txt`.

### Демо в браузере

```bash
python3 scripts/webdemo.py     # затем откройте http://localhost:8000
```

Одностраничная витрина на стандартной библиотеке (без зависимостей): вставляет текст,
жмёт «Запустить» и показывает результат той же функции `cs5345.core.run_text`.
Это демонстрация, а не часть поставки (см. п. 2.3 ТЗ).

### Команды и флаги

| Команда | Назначение |
| --- | --- |
| `cs5345 run --input PATH` | обработать входной файл |
| `cs5345 config` | показать действующую конфигурацию |
| `cs5345 version` | версия пакета и интерпретатора |

Общие флаги: `-v/--verbose`, `-q/--quiet`, `--json`, `--config PATH`,
`--version`.
Флаги `run`: `--input`, `--output`, `--dry-run`, `--encoding`, `--max-items`,
`--strict`.

### Коды возврата

| Код | Значение |
| --- | --- |
| 0 | успех |
| 1 | ошибка конфигурации или внутренняя ошибка |
| 2 | ошибка использования CLI (аргументы) |
| 3 | ошибка входных данных (файл, кодировка, strict-режим) |

`stdout` содержит только результат (или JSON при `--json`), диагностика и
предупреждения идут в `stderr` — утилиту можно безопасно использовать в скриптах.

## Конфигурация

Секция `[tool.cs5345]` в `pyproject.toml` или файл, переданный через `--config`:

```toml
[tool.cs5345]
encoding = "utf-8"
max_items = 1000
strict = false
```

Приоритет: флаги CLI > файл конфигурации > значения по умолчанию.
Неизвестные ключи игнорируются с предупреждением, некорректный TOML — код `1`.

## Проверки

```bash
pytest --cov=cs5345 --cov-report=term-missing   # тесты + покрытие
ruff check .                                    # линтер
ruff format --check .                           # форматирование
mypy                                            # типы (strict)
pre-commit install && pre-commit run --all-files
```

CI (`.github/workflows/ci.yml`) прогоняет те же шаги на Python 3.11–3.13 и
smoke-тест CLI.

## Документация

- [docs/TZ.md](docs/TZ.md) — техническое задание: требования, архитектура,
  интерфейсы, план работ, критерии приёмки, риски.
- [CHANGELOG.md](CHANGELOG.md) — история изменений.

## Структура

```
.
├── docs/TZ.md
├── src/cs5345/{cli,config,core,errors,models}.py
├── tests/{test_cli,test_config,test_core}.py
├── examples/input.txt
├── scripts/demo.sh
├── scripts/webdemo.py
├── .github/workflows/ci.yml
├── .pre-commit-config.yaml
├── pyproject.toml
├── CHANGELOG.md
└── README.md
```
