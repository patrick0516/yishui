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

**決定：** 遊戲角色像素尺寸採 64×96（2026-12-21）。目前是自動像素化的結果，臉部和腰帶還需要手工修。

**已知問題：** 屋頂翹角偏明清風格；側面腰帶上的玉片看起來偏「貼上去」；刀柄纏繩略帶日本刀的感覺。
