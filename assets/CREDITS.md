# 素材來源與授權

| 素材 | 位置 | 作者 | 授權 |
| --- | --- | --- | --- |
| Fusion Pixel Font 12px 比例字（繁體中文），v2024.05.12 | `assets/fonts/fusion-pixel-12px-proportional-tc.ttf` | TakWolf 等 | SIL Open Font License 1.1，全文見 `assets/fonts/OFL.txt` |

字型取自 npm 套件 `@fontsource/fusion-pixel-12px-proportional-tc` 5.3.1，由 woff 轉成 ttf，字形未改動。依 OFL 規定，若要裁字或修改，必須改用不含「Fusion Pixel」的名稱。

## AI 生成美術（第二輪唐風，2026-12-21）

| 遊戲裡的檔案 | 來自 | 怎麼處理 |
| --- | --- | --- |
| `assets/sprites/actors/hero.png` | `sprite_side_64x96.png` | 排成四列走路圖：向左翻轉，朝下、朝上沿用側面，走路幀加 2 像素起伏 |
| `assets/busts/hero.png` | `portrait_01_cold.png` | 縮成 240×308 |
| `assets/portraits/hero.png` | `portrait_01_cold.png` | 裁臉、縮成 208×208 |
| `assets/cg/harbor_dusk.png` | `harbor_01_dusk.png` | 縮成 960×540 |

原檔、提示詞、種子和每張的生成鏈在 `art/round2` 分支（commit 10a3369）的 `art/ai_round2/README.md` 與 `generation_log.txt`。
模型是 **FLUX.1 dev**（fp8，ComfyUI 本機生成），採**非商用授權**。第一版先用它把畫面做到最好；要發行前會再確認授權，必要時換掉。

其餘介面框、角色、頭像、地圖都是本專案自己畫的（`tools/art/make_ui.py`、`src/art/`），隨專案授權。
