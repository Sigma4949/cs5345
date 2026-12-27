# STRIKE ARENA 2 — Unity версия (настоящий проект Unity 2022.3 LTS)

## Как собрать Windows .exe в Unity
1. Установи Unity Hub + Unity 2022.3 LTS (с модулем Windows Build Support).
2. Unity Hub → Add → выбери папку `UnityProject`.
3. Открой проект. В меню: **Strike Arena → 1. Создать сцену** (создаст Assets/Scenes/Main.unity).
4. В меню: **Strike Arena → 2. Собрать Windows .exe** → готовая игра появится в `UnityProject/Builds/StrikeArena2.exe`.

Вся игра (карта в стиле Dust, игрок, оружие AK-47/USP-S/AWP, боты, HUD, раунды) генерируется кодом из `Assets/Scripts/Bootstrap.cs` — поэтому проект не требует ручной сборки сцены, префабов и платных ассетов.

Управление: WASD, Shift бег, Ctrl присед, Space прыжок, ЛКМ огонь, R перезарядка, 1/2 оружие, B магазин (AWP $4750), **E (держать 3 сек на жёлтом круге A-плента) — установить C4**.

Новое: C4 с 40-сек таймером/бипами/взрывом (боты после установки ломятся на игрока), синтезированные звуки выстрелов/хитов/взрыва (`SoundManager.cs`, без файлов), модели оружия AK-47/USP-S/AWP из примитивов (`WeaponViewmodel.cs`).
Мультиплеер: пока нет — нужен пакет Netcode for GameObjects и отдельная сетевая архитектура, это следующий шаг.
