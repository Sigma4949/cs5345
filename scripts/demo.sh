#!/usr/bin/env bash
# Демонстрация работы CLI cs5345. Запуск из корня репозитория:
#   bash scripts/demo.sh
# Установка пакета не требуется: используется PYTHONPATH=src.
set -u

cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH="${PYTHONPATH:-}:src"
PY="${PYTHON:-python3}"

run() {
  printf '\n\033[1m$ cs5345 %s\033[0m\n' "$*"
  "$PY" -m cs5345 "$@"
  printf '\033[2m[код возврата: %s]\033[0m\n' "$?"
}

printf '\033[1m=== cs5345: демонстрация CLI ===\033[0m\n'

run version
run config
run run --input examples/input.txt
run run --input examples/input.txt --json
run run --input examples/input.txt --max-items 2
run run --input examples/input.txt --output /tmp/cs5345-demo.txt
printf '\n\033[1m$ cat /tmp/cs5345-demo.txt\033[0m\n'
cat /tmp/cs5345-demo.txt 2>/dev/null
run run --input examples/missing.txt
run run --input examples/input.txt --max-items 0
run run --input examples/input.txt --dry-run --json

printf '\n\033[1mГотово. Справка: cs5345 run --help\033[0m\n'
