# AGENTS.md：給接手這個專案的 AI 看的交接文件

這份文件是給任何接手的 AI（Claude、Codex、Cursor、Copilot 等）看的入口。**開工前先從頭讀完；收工前一定要更新「現況」「下一步」和最後的「交接紀錄」。**

專案主人（下面稱「使用者」）會在不同 AI 之間輪流交棒，所以這份文件要永遠反映**最新的狀態**。只要你改變了狀態，就要同步改這份文件：合併了分支、定了一件事、做完或開始一項工作、發現新問題，都算。

最後更新：2026-12-22（台灣時間）

---

## 1. 這是什麼專案

《燈下歸》（repo 代號 `yishui`，易水）是一款**唐風架空王朝的 2D 像素武俠 RPG**，也是使用者的**作品集專案**。

- **目標水準**：做到「可以直接上架」的品質，對標《大俠立志傳》《逸劍風雲決》的形式和氣氛，但要走出自己的風格。
- **世界**：架空的大昭王朝。美術以唐代為主（圓領袍、幞頭、蹀躞帶、環首橫刀、鴟尾屋頂），制度可以混用兩朝。機構都用虛構名稱，例如燭司（類似錦衣衛）、火長、鏡院、易水樓、海寇。名稱以 `docs/design/06 名稱表.md` 為準。
- **類型**：劇情導向的半開放世界 RPG，格子回合制戰鬥（時間軸行動順序）。
- **引擎**：Godot 4.7（使用者電腦上是 4.7.2 標準版）＋ GDScript。警告一律當錯誤處理，所以未使用的變數、型別不明確等都會讓腳本載入失敗。
- **畫面規格**：960×540；2D 版每格 32 像素；角色 64×96，城鎮裡縮放 0.75。
- **目前範圍**：只做「漁港開場」（白沙澳）的試玩版，加上正在設計的「序章（皇城篇）」。後面的章節要跟使用者一步一步設計，不要自己先做。

## 2. 先讀什麼（照順序）

> 注意：**`main` 分支幾乎是空的**，只有最早的 README 和舊企劃。可以玩的程式和現行設計文件都在 **`release/opening-v1`**，新工作從那裡開分支（見第 3 節）。

1. 這份 `AGENTS.md`。
2. `release/opening-v1` 上的 `README.md`：專案介紹、怎麼玩、專案結構。
3. `release/opening-v1` 上的 `CHANGELOG.md`：每一版做了什麼、自己做的決定、可能有問題的地方。這是使用者實際會讀的進度紀錄。各分支自己的 CHANGELOG 會多出那條分支的版本。
4. `docs/design/README.md` 與 01 到 11：現行設計。
   - 01 定案摘要（18 個決定）
   - 07 世界觀與劇情
   - 08 漁港開場設計書（地圖、逐句對話、戰鬥、美術清單）
   - 09 系統與數值（戰鬥公式、武學、AI、資料格式）
   - 11 白沙澳場景重新設計與 `11_程式回覆.md`
5. `docs/art/`：
   - `風格樣板.md`：60 色色盤、Godot 氣氛效果、樣板量測值。在 `art/round2` 分支，`release/opening-v1` 上還沒有。
   - `房子分層規格.md`
   - `美術重畫清單_第三輪.md`
6. `docs/adr/`：程式架構決策；`CONTEXT.md`：用詞表。
   - 序章的設計文件編號：`12 序章地圖`（分支 `design/prologue-maps`）、`13 序章武學`（分支 `prologue/martial`）、`14 HD-2D 原型評估`（分支 `hd2d/prototype`）。新文件從 15 開始編。
7. 劇情正本在 `story/`（文字劇本，用工具轉成 `data/events/*.json`，不要手改 JSON）。

### 只在 claude.ai 上的文件

下面這些是使用者在 claude.ai 的文件，只有使用者本人登入才看得到。其他 AI 打不開時，請使用者把內容貼給你。

- 《燈下歸》定案方案 v1（18 題全部採用建議）：https://claude.ai/artifact/RejrP2thdrrj4TgkAA3oGr
- 世界觀與劇情設計：https://claude.ai/artifact/5CfxdLSVVUJN7DxJFKuAoj
- 系統設計：https://claude.ai/artifact/Akysi5YrZa8bfSUfTgTptK
- 場景美術方向：https://claude.ai/artifact/T3jvYkzde3eNdHXPEanSx4
- 漁港文本第三版（等使用者審）：https://claude.ai/artifact/UpRa72kkwjZiJkJqHSUs6p
- 序章大綱討論稿：https://claude.ai/artifact/RjUQsWyqfwVzafFSy48VwR
- 序章分場細綱與關鍵台詞（草稿，內含〔全盛武學〕節）：https://claude.ai/artifact/E58AFrKPeD2zHAsk844CuY

舊的宋風、Unity 版企劃封存在 `docs/archive/` 和 `main` 的 `docs/game-design/`，**大多已經作廢**，兩邊不同時以 `docs/design/` 為準。例外是 `docs/game-design/08 朝堂勢力與主角前史.md`：序章（皇城篇）的人物關係（安平王、郡主、皇城司、聽雨樓改名易水樓）還參考它。

## 3. 分支地圖

| 分支 | 狀態 | 說明 |
| --- | --- | --- |
| `main` | 幾乎空的 | 最早的 README 和舊企劃，加上這份 AGENTS.md。**還沒有任何開發分支合併進來。** |
| `release/opening-v1` | **目前的主線（0.32.0）**，PR #31，未合併 | 白沙澳開場完整可玩：三條結局、兩場戰鬥、選單存檔、Windows 匯出設定。內容等於 PR #2–#30 全部疊起來。新工作從這裡開分支。 |
| `render/2d-lighting` | 做完（0.33.0），**保留備用、不再開發** | 2D 渲染升級：法線貼圖與太陽光、影子獨立一層、水面倒影、黃昏水面反光、3D LUT、細泛光、空氣透視、17 個效果開關（`data/art/render.json`）、效能量測工具。使用者 2026-12-22 定案走 HD-2D，這條留著備用。 |
| `hd2d/prototype` | 原型做完，已推上 GitHub（36845cc 起），不再改 | HD-2D 原型：村中心到碼頭可以走、可以對話（`scenes/hd2d/village.tscn`），碼頭棋盤戰鬥試跑（`scenes/hd2d/battle_trial.tscn`），光影組在 `data/art/hd2d.json`（dusk、dawn、night），說明在 `docs/design/14 HD-2D 原型評估.md`，白沙澳搬遷計畫在 `docs/design/15 白沙澳搬進 HD-2D 計畫.md`。正式搬遷預定另開 `hd2d/baishaao`（等協調者看過計畫）。 |
| `art/round2` | 美術線，持續更新 | 使用者 Windows 電腦上的美術 AI 推的分支：AI 生成的 2D 圖、人物動作圖、HD-2D 用的 3D 模型（`assets/models/<id>/`）、生成紀錄。 |
| `prologue/martial` | 數值第三版（0.34.2），未合併 | 序章（皇城篇）全盛期武學、「畏懼」「封燈」等新規則、三場測試關（可以在現有戰鬥畫面打：`godot --path . -- --battle=pro_wei_manor`，Windows 用 `tools/windows/run_prologue_test.bat`）和模擬工具，設計整理在 `docs/design/13 序章武學.md`。從 `release/opening-v1` 開出，不要把它的改動放回 `release/opening-v1`。 |
| `text/v3` | 做好，等使用者審（0.35.0） | 漁港文本第三版接進遊戲（`story/00` 到 `07` 換上、重轉事件），程式沒改。使用者看過劇本、沒有要改的就直接合進 `release/opening-v1`。 |
| `design/prologue-maps` | 等使用者審 | 序章六張地圖配置稿 `docs/design/12 序章地圖.md`，預覽圖在 `docs/design/assets/12_*`。 |
| `tang/01-…` 到 `tang/28-…`、`skeleton/first-playable` | 已併進 `release/opening-v1` | PR #2–#30，一層疊一層的舊開發分支，只當歷史紀錄，不要再在上面開發。 |

**合併規則**：PR #2–#31 都刻意**不合併**，等使用者決定。外部貢獻者的 PR，合併前一定先問使用者。

## 4. 目前已經定案的事

- **主角**：裴照，抄家遺孤，被安平王收養。曾是燭司使，也是易水樓樓主（天下第一）。被封燈（毒）封住武功和記憶。漁港開場時遊戲顯示「無名」，結局才揭露姓名。名字被否決過「燼」「海生」。
- **主角形象**：陰鬱但高貴。深色圓領袍、幞頭、蹀躞帶、環首橫刀；白沙澳時期是深青色。
- **序章的感情線**：預設對象是郡主衛蘅（安平王的女兒），不是長公主。使用者回「好繼續做」，所以照預設往下做，但隨時可以改。序章不演皇帝下令，燭司由宦官和武官共管。
- **美術**：唐風。第一版可以用非商用模型（例如 FLUX.1 dev）求精緻，但每張圖都要記錄用哪個模型生成（見第 7 節）。
- **畫面方向**：
  - **畫面路線：HD-2D（2026-12-22 使用者定案）**。2D 加強版 `render/2d-lighting` 保留備用，不再開發。
  - HD-2D 的鏡頭：水平轉角 25°、俯角 33°、垂直視角 20°。
  - 要做到《逸劍風雲決》等級的氛圍和唐代的雅致。每個場景都要自己設計、實際走一遍、磨細節，不可以複製貼上同一套。
- **人物比例**：之前太大，已改成城鎮縮放 0.75；房子照占地表放大。
- **戰鬥**：時間軸行動順序、面向與背擊、合圍、狀態、氣（絕招）、挾持與援兵；所有數值放在 `data/` 的 JSON，公式常數在 `data/balance.json`。

## 5. 現況與下一步

### 進行中

1. **白沙澳搬進 HD-2D**（使用者 2026-12-22 定案走 HD-2D）：
   - 計畫在 `docs/design/15 白沙澳搬進 HD-2D 計畫.md`（`hd2d/prototype` 分支），**等協調者看過才動手**。
   - 做法：遊戲邏輯不重寫，把城鎮和戰鬥的畫圖拆成畫面介面，另做 3D 版；走路維持一格一格；戰鬥在同一個 3D 場景原地開打；約 8–11 輪。
   - 室內和一部分外景小物要等桌機補模型，清單在計畫第 6 節。
   - 原型的比較圖、短片在使用者專案資料夾 `yishui/screenshots/HD2D原型/第三輪_定稿/` 和 `第三輪_夜修正/`。
2. **序章武學**（`prologue/martial`，數值第二版，見 `docs/design/13 序章武學.md`）：
   - 已做：
     - 三套全盛武學和殘招對照，斷浪在燭門刀法 2 成時學會。
     - 畏懼與潰逃、無燈、斃命、封燈逐回合封招、雷七一成血停手。
     - 三場測試關可以在現有戰鬥畫面打，打完回標題。
     - 韋宅約 7 次行動：第一波鎖絕招，第二波有護院教頭。
   - 模擬工具：`tools/combat/simulate_prologue.gd`。
   - 下一步：正式演出（封燈熄火改名、發抖逃跑動作）照 HD-2D 做；序章地圖做好後把棋盤換成真地圖。
   - 劇情台詞還在等使用者審，先不要接。
3. **序章地圖**：六張地圖的配置稿已經由地圖那條線寫好，檔名 `docs/design/12 序章地圖.md`。
   - 第 9 節是約 75 件 3D 模型的清單。
   - 第 10 節是等 HD-2D 確認的技術項。
   - 在分支 `design/prologue-maps`，見交接紀錄。
4. **序章台詞**：完整版正在寫，寫完先給使用者審，才接進遊戲。
5. **桌機美術**：人物第 3 到 5 批、HD-2D 的 3D 模型、斜俯視唐風房子都在 `art/round2`，還沒全部接進遊戲。

### 等使用者決定

- 漁港文本第三版（已在 `text/v3` 接好，審完就合）。
- 序章劇情：皇城篇放在漁港前面、細綱與台詞。
- 序章地圖配置稿（`docs/design/12 序章地圖.md`）。
- 立體房子樣板的角度。

### 還沒開始

- 序章地圖實際做進遊戲：長寧坊巷與韋宅、安平王府、東宮角門、官道驛站、明州渡口、青雀號（畫面已定 HD-2D，等序章劇情審完）。
- 序章台詞接進遊戲（要等使用者審完）。
- 音樂換成有授權的真實樂器錄音。現在是程式合成的古琴、簫、琵琶，替換步驟寫在 `assets/audio/CREDITS.md`。
- 在使用者 Windows 電腦上量 FPS（`tools/bench/run_bench.sh`，在 `render/2d-lighting`）。

## 6. 使用者的工作規則

- **小事自己決定**，並記進 `CHANGELOG.md`，每一版固定寫三段：**做了什麼**、**自己做的決定**、**可能有問題的地方**。使用者會讀這份。
- **大事和劇情先給使用者看**，例如方向改變、新系統、劇情內容、名稱定案。劇情改完要先給使用者審，才能接進遊戲。
- **迭代到接近完成才交出去看**，不要改一兩次就交半成品。自己先跟樣板對照、量數字、挑毛病。
- **不要 Ctrl-C／Ctrl-V 場景**：每個場景都要自己設計、實際走一遍、磨細節。
- **外部 PR 合併前一定先問使用者。** 自己開的 PR 也不要自己合併。
- 不要動別人正在負責的分支，例如 `art/round2` 和別的 AI 正在做的分支。要改先協調，或另開分支。
- 對使用者用**繁體中文**，用台灣慣用說法。程式碼註解、CHANGELOG、PR 說明也用繁體中文。

## 7. 美術資產的來源與授權紀錄

- AI 生成的圖要記錄**模型、提示詞、種子、生成鏈**。範例見 `art/round2` 的 `art/ai_round2/generation_log.txt` 和 `art/ai_round2/README.md`。
  - 目前主要用 ComfyUI ＋ FLUX.1 dev fp8（非商用授權）在使用者電腦上本機生成。
  - 要上架前，非商用模型生成的圖要換掉或重新確認授權。
- 3D 模型目前是 Python 腳本建模加像素貼圖，紀錄在 `art/round2` 的 `docs/art/3D場景素材紀錄.md`。不用 TRELLIS；Hunyuan3D 的授權排除歐盟、英國、韓國，所以也不用。
- 第三方素材（字型、音效、音樂）記在 `assets/CREDITS.md` 和 `assets/audio/CREDITS.md`。字型是 Fusion Pixel（SIL OFL 1.1）。
- kenney.nl、opengameart.org 在雲端環境下載不到（代理會擋），需要的話請使用者在自己電腦下載。

## 8. 怎麼跑、怎麼測、怎麼截圖

在 `release/opening-v1`（或從它開出的分支）的專案根目錄執行：

```
# 第一次或換了資源後先匯入
godot --headless --path . --import

# 全部單元測試（目前 131 項）
godot --headless --path . -s res://tests/run_tests.gd

# 改了 story/ 的劇本後，轉成事件 JSON
godot --headless --path . -s res://tools/story/story_to_json.gd

# 三條結局自動從頭玩到章末（印出 ROUTE_OK <結局>）
ROUTE=fight tools/autoplay/run_route.sh /tmp/route_fight
ROUTE=hide  tools/autoplay/run_route.sh /tmp/route_hide
ROUTE=truth tools/autoplay/run_route.sh /tmp/route_truth
#   加 FORCE_DEFEAT=1 會故意先輸一場，檢查重打；加 TOUR=1 會多走一圈村子

# 戰鬥自動對戰模擬（勝率）：[場數] [戰鬥 id] [難度]
godot --headless --path . -s res://tools/combat/simulate.gd -- 300
```

- **Windows**：`tools/windows/run_game.bat`、`tools/windows/run_tests.bat`。匯出 .exe 見 README「怎麼玩」。
- **截圖**：在 Linux 雲端環境沒有顯示卡時，用 `xvfb-run` 搭配 `--rendering-driver opengl3 --resolution 960x540`，掛一個 autoload 腳本切場景後存 `get_viewport().get_texture().get_image()`。可以參考 `tools/bench/render_bench.gd` 和 `tools/bench/run_bench.sh` 的掛法，那兩個在 `render/2d-lighting`。HD-2D 要用 Vulkan（Forward+），雲端可以用 lavapipe 軟體算圖。
- **錄影**：同樣用 xvfb，加 Godot 的 `--write-movie 檔名.avi`。
- 交給使用者看的截圖和影片放在使用者的專案資料夾 `yishui/screenshots/<主題>/`，對照圖要跟樣板並排。

## 9. 交接規則

- 開工：讀完這份文件，確認你要在哪個分支做事，並跟第 5 節對一下最新狀態。
- 做事中：只要改變了狀態，就更新第 3 到 5 節。
- 收工：在下面「交接紀錄」**最上面**加一行：日期、你是誰（哪個 AI 或工具）、做了什麼（分支和 commit）、下一步。
- 這份文件以 `main` 上的版本為準。各開發分支上的副本可能比較舊，改的時候改 `main`，再同步到你正在用的分支。

## 交接紀錄

（新的寫在最上面）

| 日期 | 誰 | 做了什麼 | 下一步 |
| --- | --- | --- | --- |
| 2026-12-22 | Claude（HD-2D 線） | 使用者定案走 HD-2D。`hd2d/prototype` 推上 GitHub（36845cc：夜戰地面不再像積雪、清晨降綠、箭加粗）。寫白沙澳搬遷計畫 `docs/design/15 白沙澳搬進 HD-2D 計畫.md`，AGENTS.md 記定案。 | 協調者看過計畫、回覆第 7 節三個問題後，開 `hd2d/baishaao` 從步 1（拆畫面介面）做起。 |
| 2026-12-22 | Claude（程式線） | 韋宅弩手守在絕招打不到的屋簷，無燈用到 44%：`prologue/martial` ce93ed9（0.34.2）。漁港文本第三版接進 `text/v3` aa6275c（0.35.0），測試全過、三條路線都通。HD-2D 的 0716f2d 還沒推上 GitHub，等使用者核准。 | 使用者審完文本第三版就把 `text/v3` 合進 `release/opening-v1`；序章戰鬥的正式演出等 2D 或 HD-2D 定案。 |
| 2026-12-22 | Claude（程式線） | 序章測試關第二版：`prologue/martial` 879e912（0.34.1），韋宅拉長、斷浪 2 成學會、三場能在戰鬥畫面打，測試 146 項全過。 | 等 2D 或 HD-2D 定案後做序章戰鬥的正式演出。 |
| 2026-12-22 | Claude（程式線） | 序章武學數值第一版：`prologue/martial` 6030334（0.34.0），測試 142 項全過，白沙澳勝率不變。 | 序章戰鬥接畫面，等 2D 或 HD-2D 定案與序章地圖。 |
| 2026-12-22 | Claude（地圖與場景線） | 序章皇城篇六張地圖配置稿 `docs/design/12 序章地圖.md`（韋宅、安平王府、東宮角門、驛站、明州渡口、青雀號；12×8 棋盤、光源、約 75 件 3D 模型清單），預覽圖與產生器在 `docs/design/assets/12_*`。分支 `design/prologue-maps`（從 `release/opening-v1` 開）0ca52dc。設計文件編號：12 是序章地圖，13 是序章武學，HD-2D 原型評估用 14。 | 等使用者審完序章劇情，再把第 9 節模型清單轉給桌機做；等 HD-2D thread 回覆第 10 節（剖面室內、屋頂可走帶、潛行視線判定、船身搖晃）。 |
| 2026-12-22 | Claude（程式線） | 建立這份 AGENTS.md 與 CLAUDE.md；同步到 `release/opening-v1`、`render/2d-lighting`、`prologue/martial`。2D 渲染升級做完：`render/2d-lighting` f617998（0.33.0）。 | 序章武學數值與三場測試戰鬥（`prologue/martial`）；HD-2D 與 2D 的村中心比較圖。 |
