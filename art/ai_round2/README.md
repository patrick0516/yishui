# 第二輪美術（AI 生成，唐風）

生成：ComfyUI + FLUX.1 dev fp8（非商用授權），本機生成。模型、提示詞、種子與每張的生成鏈見 `generation_log.txt`。

**角色規格：** 深青色圓領袍、黑色幞頭、鑲玉皮製蹀躞帶、海水磨損、環首橫刀、黑眼睛，神情冷峻內斂，不兇。

| 檔案 | 內容 |
|---|---|
| `portrait_01_cold.png` / `02_melancholy` / `03_resolve` | 立繪三種表情（01 與 03 是同一張底圖只換臉，當對話差分用） |
| `body_01_side_stand.png` / `02_side_walk` / `03_front` | 全身站姿 / 側面走路 / 正面參考 |
| `harbor_01_dusk.png` / `harbor_02_morning.png` | 唐風漁港背景（黃昏 / 晨霧） |
| `sprite_side_64x96.png` | **採用尺寸**：側面像素圖 64×96，26 色，已去背 |
| `sprite_side_32x48.png` | 對照用 32×48，15 色 |
| `sprite_side_compare.png`、`pixel_source_cutout.png`、`overview.png` | 兩版並排比較、去背原圖、總覽 |

**決定：** 遊戲角色像素尺寸採 64×96（2026-12-21）。

## 第三批：像素主角與動畫、唐風屋頂

| 檔案 | 內容 |
|---|---|
| `sprite_side_64x96_v2.png` | **主角側面站姿（採用版）**。按 AI 側面參考手工分層重畫：幞頭、側臉五官、圓領、窄袖手按刀柄、4 片玉銙、環首橫刀，共 29 色 |
| `hero_sheet_64x96.png` | Godot 用的 spritesheet，每格 64×96，共 8 欄 × 2 列：第 0 列是待機 4 格，第 1 列是走路 8 格 |
| `hero_sheet_64x96.json` | 格子大小、格數、fps、腳底 pivot（錨點）、鏡像說明 |
| `hero_idle_preview.gif`、`hero_walk_preview.gif`、`hero_sheet_preview.png` | 動畫預覽（4 倍放大） |
| `sprite_build.py` | 產生上面這些檔案的腳本，改零件後重跑就會重新輸出整張 sheet |
| `harbor_01_dusk_v2.png`、`harbor_02_morning_v2.png` | 屋頂改成唐風：坡度平緩、出簷深、正脊兩端有鴟吻 |

**Godot 使用方式：**
- 用 AnimatedSprite2D（或 Sprite2D 搭配 `hframes=8`、`vframes=2`）。
- 待機用第 0～3 格，每秒 4 格；走路用第 8～15 格，每秒 10 格。
- 腳底在每格的 (32, 95)：設 `centered=true` 加 `offset=(0,-48)`，節點原點就會落在腳底。
- 只畫了朝右；朝左時設 `flip_h = true`。翻過來後刀會跑到另一側的腰，以 2D 橫向遊戲的慣例可以接受。如果要求刀永遠在左腰，之後要另外畫朝左的格子。

**已知問題：**
- 像素主角：造型偏簡潔，臉只有 1 格眼睛；走路時沒有擺手，因為近側的手一直按著刀。
- 漁港：v2 黃昏圖的天空右上還有極淡的接縫；v2 早晨圖最左上那棟的翹角沒有完全壓平；兩張的遠景小屋頂仍偏明清。
- 舊版 `sprite_side_64x96.png`（自動像素化）只留作對照。
