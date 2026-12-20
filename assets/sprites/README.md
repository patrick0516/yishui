# 正式角色圖放這裡（ADR 0010）

- 走路圖：`actors/<角色 id>.png`，例如 `actors/hero.png`。角色 id 和 `data/speakers.json` 一樣。
- 一張圖四列：由上到下是 **下、左、右、上** 四個面向；每列由左到右是 **站立、走路 1、走路 2、走路 3**。
- 每一格的大小看 `data/art/sprites.json` 的 `actor_frame_size`（目前 32×48）；動物用 `animal_frame_size`；個別角色可在 `actors` 裡另外指定。
- 頭像：`../portraits/<角色 id>.png`；場景背景：`../backgrounds/<區域 id>.png`（例如 `harbor.png`，大小 = 地圖格數 × 32）。
- 放進去以後用 Godot 打開專案一次讓它匯入。找不到圖的角色會繼續用程式畫的佔位圖。
