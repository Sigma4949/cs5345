"""Демонстрационный веб-интерфейс к CLI-логике cs5345.

Запуск (без установки пакета):

    python3 scripts/webdemo.py            # http://0.0.0.0:8000

Страница — одна, статика встроена; запросы идут на ``/api/run`` и вызывают
:func:`cs5345.core.run_text`, то есть тот же код, что и CLI. Это витрина,
а не часть поставки: см. docs/TZ.md, раздел 2.3.
"""

from __future__ import annotations

import json
import sys
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from cs5345 import __version__  # noqa: E402
from cs5345.core import run_text  # noqa: E402
from cs5345.errors import Cs5345Error  # noqa: E402
from cs5345.models import Options  # noqa: E402

HOST = "0.0.0.0"
PORT = 8000

INDEX_HTML = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>cs5345 — демо CLI в браузере</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font: 15px/1.5 ui-sans-serif, system-ui, "Segoe UI", Roboto, sans-serif;
         background: #0f1216; color: #e6edf3; }
  header { padding: 20px 24px; border-bottom: 1px solid #222a33; }
  h1 { margin: 0 0 4px; font-size: 20px; }
  header p { margin: 0; color: #8b98a5; font-size: 13px; }
  main { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; padding: 20px 24px 40px;
         max-width: 1180px; margin: 0 auto; }
  @media (max-width: 860px) { main { grid-template-columns: 1fr; } }
  fieldset { border: 1px solid #222a33; border-radius: 10px; padding: 14px; margin: 0; }
  legend { padding: 0 6px; color: #8b98a5; font-size: 13px; }
  textarea, pre { width: 100%; font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace; }
  textarea { min-height: 320px; resize: vertical; background: #0b0e12; color: #e6edf3;
             border: 1px solid #222a33; border-radius: 8px; padding: 10px; }
  pre { margin: 0; min-height: 320px; max-height: 520px; overflow: auto; background: #0b0e12;
        border: 1px solid #222a33; border-radius: 8px; padding: 10px; white-space: pre-wrap;
        word-break: break-word; }
  .row { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-top: 12px; }
  label { color: #b9c4d0; font-size: 13px; display: inline-flex; gap: 6px; align-items: center; }
  input[type=number] { width: 90px; background: #0b0e12; color: #e6edf3; border: 1px solid #222a33;
                       border-radius: 6px; padding: 5px 8px; }
  input[type=checkbox] { accent-color: #3fb950; }
  button { border: 1px solid #2f81f7; background: #1f6feb; color: #fff; font-size: 14px;
           padding: 8px 16px; border-radius: 8px; cursor: pointer; }
  button.ghost { background: transparent; color: #b9c4d0; border-color: #30363d; }
  button:hover { filter: brightness(1.1); }
  .meta { margin-top: 10px; font-size: 12px; color: #8b98a5; }
  .ok { color: #3fb950; } .warn { color: #d29922; } .err { color: #f85149; }
</style>
</head>
<body>
<header>
  <h1>cs5345 — демонстрация CLI в браузере</h1>
  <p>Этот интерфейс вызывает ту же функцию <code>cs5345.core.run_text</code>, что и команда
     <code>cs5345 run</code>. Версия <span id="ver">…</span>.</p>
</header>
<main>
  <section>
    <fieldset>
      <legend>Входные данные (как файл для <code>--input</code>)</legend>
      <textarea id="input">alpha
beta
gamma

delta</textarea>
      <div class="row">
        <label>max-items <input id="maxItems" type="number" value="1000" min="1"></label>
        <label><input id="strict" type="checkbox"> strict (предупреждения → ошибка)</label>
      </div>
      <div class="row">
        <button id="run">Запустить</button>
        <button id="jsonBtn" class="ghost">JSON: вкл</button>
        <button id="fill" class="ghost">Пример</button>
      </div>
      <div class="meta">Пустые строки игнорируются; строка «alpha» = запись.</div>
    </fieldset>
  </section>
  <section>
    <fieldset>
      <legend>Результат</legend>
      <pre id="out">Нажмите «Запустить».</pre>
      <div class="meta" id="status"></div>
    </fieldset>
  </section>
</main>
<script>
let jsonMode = true;
const out = document.getElementById("out");
const statusEl = document.getElementById("status");
const jsonBtn = document.getElementById("jsonBtn");

jsonBtn.onclick = () => {
  jsonMode = !jsonMode;
  jsonBtn.textContent = "JSON: " + (jsonMode ? "вкл" : "выкл");
};

document.getElementById("fill").onclick = () => {
  document.getElementById("input").value = "alpha\\nbeta\\ngamma\\n\\ndelta";
};

async function run() {
  statusEl.textContent = "выполняется…";
  statusEl.className = "meta";
  const body = {
    text: document.getElementById("input").value,
    max_items: Number(document.getElementById("maxItems").value || 1000),
    strict: document.getElementById("strict").checked
  };
  try {
    const resp = await fetch("api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const data = await resp.json();
    if (data.status === "ok") {
      const r = data.result;
      if (jsonMode) {
        out.textContent = JSON.stringify(data, null, 2);
      } else {
        out.textContent = r.items.map(i => i.raw).join("\\n") || "(пусто)";
      }
      const w = r.warnings.length;
      statusEl.className = "meta " + (w ? "warn" : "ok");
      statusEl.textContent = `ок: ${r.items.length} записей, предупреждений: ${w}, ` +
        `${r.elapsed_ms} мс`;
    } else {
      out.textContent = JSON.stringify(data, null, 2);
      statusEl.className = "meta err";
      statusEl.textContent = `ошибка ${data.code}: ${data.message}`;
    }
  } catch (e) {
    statusEl.className = "meta err";
    statusEl.textContent = "сеть: " + e;
  }
}

document.getElementById("run").onclick = run;
fetch("api/version").then(r => r.json()).then(d => {
  document.getElementById("ver").textContent = d.version;
});
</script>
</body>
</html>
"""


def _parse_request(raw: bytes) -> tuple[str, Options]:
    """Разобрать тело запроса ``/api/run`` в текст и настройки.

    Raises:
        ValueError: тело не является корректным JSON-объектом с ожидаемыми полями.
    """
    try:
        payload = json.loads(raw or b"{}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("payload must be a JSON object")

    text = payload.get("text", "")
    if not isinstance(text, str):
        raise ValueError("field 'text' must be a string")

    max_items = payload.get("max_items", 1000)
    if isinstance(max_items, bool) or not isinstance(max_items, int) or max_items <= 0:
        raise ValueError("field 'max_items' must be a positive integer")

    strict = payload.get("strict", False)
    if not isinstance(strict, bool):
        raise ValueError("field 'strict' must be a boolean")

    return text, Options(max_items=max_items, strict=strict)


class Handler(BaseHTTPRequestHandler):
    """Минимальный роутер: страница, версия и запуск обработки."""

    server_version = "cs5345-demo"

    def do_GET(self) -> None:
        if self.path in {"/", "/index.html"}:
            self._send(HTTPStatus.OK, INDEX_HTML, "text/html; charset=utf-8")
        elif self.path == "/api/version":
            self._send_json({"status": "ok", "version": __version__})
        elif self.path == "/favicon.ico":
            self._send(HTTPStatus.NO_CONTENT, "", "text/plain; charset=utf-8")
        else:
            self._send_json({"status": "error", "code": 404, "message": "not found"}, 404)

    def do_POST(self) -> None:
        if self.path != "/api/run":
            self._send_json({"status": "error", "code": 404, "message": "not found"}, 404)
            return

        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"

        try:
            text, options = _parse_request(raw)
        except ValueError as exc:
            self._fail(400, str(exc))
            return

        started = time.perf_counter()
        try:
            result = run_text(text, options)
        except Cs5345Error as exc:
            self._send_json({"status": "error", "code": exc.exit_code, "message": str(exc)}, 400)
            return

        elapsed = round((time.perf_counter() - started) * 1000, 3)
        self._send_json(
            {
                "status": "ok",
                "version": __version__,
                "result": {
                    "items": [item.to_dict() for item in result.items],
                    "warnings": result.warnings,
                    "elapsed_ms": elapsed,
                },
            }
        )

    def log_message(self, format: str, *args: Any) -> None:
        sys.stderr.write("webdemo: " + format % args + "\n")

    def _fail(self, code: int, message: str) -> None:
        self._send_json({"status": "error", "code": code, "message": message}, code)

    def _send_json(self, payload: dict[str, Any], code: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False)
        self._send(code, body, "application/json; charset=utf-8")

    def _send(self, code: int, body: str, content_type: str) -> None:
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if data:
            self.wfile.write(data)


def main() -> int:
    """Запустить демо-сервер до прерывания (Ctrl+C)."""
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"cs5345 web demo: http://{HOST}:{PORT} (Ctrl+C для остановки)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nостановлено", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
