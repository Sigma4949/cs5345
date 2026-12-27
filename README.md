# STRIKE ARENA 2 — тактический FPS в духе CS2 (фанатский проект)

Реалистичный шутер на Three.js/WebGL: карта в стиле Dust, раунды, боты, AK-47/USP-S/AWP, магазин (B), отдача, хитмаркеры, тени и ACES-освещение. Не аффилирован с Valve.

## Играть онлайн / локально
```bash
npm install
npm run dev      # http://localhost:5173
```

## Windows .exe
Готовый `StrikeArena2.exe` — в [Releases](https://github.com/Sigma4949/cs5345/releases) и в папке `release/`.
Он самодостаточен: при запуске распаковывает игру во временную папку и открывает её в браузере (WebGL).
Пересобрать .exe: нужна `ziglang` (`pip install ziglang`), затем `npm run build` + скрипт из истории/CI.

Управление: WASD, Shift — бег, Ctrl/C — присед, Space — прыжок, ЛКМ — огонь, R — перезарядка, 1/2 — оружие, B — магазин.
