# STRIKE ARENA 2 — Unity версия (настоящий проект Unity 2022.3 LTS)

## Как собрать Windows .exe в Unity
1. Установи Unity Hub + Unity 2022.3 LTS (с модулем Windows Build Support).
2. Unity Hub → Add → выбери папку `UnityProject`.
3. Открой проект. В меню: **Strike Arena → 1. Создать сцену** (создаст Assets/Scenes/Main.unity).
4. В меню: **Strike Arena → 2. Собрать Windows .exe** → готовая игра появится в `UnityProject/Builds/StrikeArena2.exe`.

Вся игра (карта в стиле Dust, игрок, оружие AK-47/USP-S/AWP, боты, HUD, раунды) генерируется кодом из `Assets/Scripts/Bootstrap.cs` — поэтому проект не требует ручной сборки сцены, префабов и платных ассетов.

Управление: WASD, Shift бег, Ctrl присед, Space прыжок, ЛКМ огонь, R перезарядка, 1/2 оружие, B магазин.
