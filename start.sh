#!/usr/bin/env bash
# Запуск программы cs5345 одной командой (macOS / Linux).
#   bash start.sh          — показать версию, настройки и обработать пример
#   bash start.sh web      — поднять витрину в браузере на http://localhost:8000
set -u

cd "$(dirname "$0")" || exit 1

PY="${PYTHON:-python3}"
if ! "$PY" --version >/dev/null 2>&1; then
  printf '\nPython не найден. Установите Python 3.11+ (https://www.python.org/downloads/).\n'
  printf 'Без Python витрина открывается файлом docs/index.html.\n\n'
  exit 1
fi

export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"

if [ "${1:-}" = "web" ]; then
  printf 'Витрина: http://localhost:8000 (Ctrl+C — остановить)\n'
  exec "$PY" scripts/webdemo.py
fi

printf '\n=== cs5345 — учебная программа на Python ===\n'
printf '\n[1/3] Версия:\n'
"$PY" -m cs5345 version
printf '\n[2/3] Настройки:\n'
"$PY" -m cs5345 config
printf '\n[3/3] Обработка файла examples/input.txt:\n'
"$PY" -m cs5345 run --input examples/input.txt
cat <<'EOF'

Готово. Другие варианты:
  bash start.sh web                                   витрина в браузере
  python3 -m cs5345 run --input examples/input.txt --json
  python3 -m cs5345 run --help
EOF
