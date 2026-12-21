# 正式角色圖放這裡（ADR 0010）

- 走路圖：`actors/<角色 id>.png`，例如 `actors/hero.png`。角色 id 和 `data/speakers.json` 一樣。
- 一張圖四列：由上到下是 **下、左、右、上** 四個面向；每列由左到右是 **站立、走路 1、走路 2、走路 3**。
- 每一格的大小看 `data/art/sprites.json` 的 `actor_frame_size`（目前 64×96）；動物用 `animal_frame_size`（48×48）；個別角色可在 `actors` 裡另外指定。
- 頭像：`../portraits/<角色 id>.png`；對話立繪：`../busts/<角色 id>.png`；劇情插圖：`../cg/<id>.png`；場景背景：`../backgrounds/<區域 id>.png`（例如 `harbor.png`，大小 = 地圖格數 × 48）。
- **側面動畫圖**（ADR 0014）：走路圖旁邊放同名 `.json`（例如 `actors/hero.json`，桌機 `sprite_build.py` 的格式：`frame_width`、`frame_height`、`hframes`、`animations.idle／walk` 的格號與 fps）。有 .json 時改用這種格式：只畫朝右，朝左時左右翻轉，待機和走路依 fps 播放。
- 放進去以後用 Godot 打開專案一次讓它匯入。找不到圖的角色會繼續用程式畫的佔位圖。
