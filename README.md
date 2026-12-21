# 燈下歸

**唐風架空王朝的 2D 像素武俠 RPG。** 大昭王朝清晏二十一年秋，前燭司使裴燼在明州海邊的漁村白沙澳醒來，失去了記憶；漁村的人叫他「海生」。他要在江湖、朝堂與救命恩人之間，一點一點想起自己做過什麼。

- 類型：劇情導向的半開放世界 RPG，格子回合制戰鬥，參考《大俠立志傳》《逸劍風雲決》的形式，走自己的風格
- 世界：架空王朝，美術以唐代為主（圓領袍、幞頭、橫刀、鴟尾），制度兩朝混搭
- 引擎：Godot 4.7 + GDScript（見 [ADR 0001](docs/adr/0001-godot-4-gdscript.md)）
- 專案名 `yishui`（易水）是 repo 代號，遊戲名是《燈下歸》

![白沙澳：第三輪美術的房子和角色](docs/screenshots/art_batch2_village.png)

| 對話立繪 | 格子回合制戰鬥 |
| --- | --- |
| ![對話立繪](docs/screenshots/dialogue_bust.png) | ![戰鬥](docs/screenshots/art_batch1_battle.png) |

| 招式預覽卡 | 敵人威脅範圍 |
| --- | --- |
| ![招式預覽卡](docs/screenshots/battle_skill_card.png) | ![威脅範圍](docs/screenshots/battle_threat.png) |

| 標題畫面 | 附身花奴潛進網寮後院 |
| --- | --- |
| ![標題](docs/screenshots/title.png) | ![附身花奴](docs/screenshots/possess_cat.png) |

## 目前進度：白沙澳開場第一個完整版本

可以玩的版本在 **`release/opening-v1`** 分支（一個 PR，內容等於 PR #2–#30 全部疊起來）。範圍只有漁港開場，目標是做到《大俠立志傳》上架的水準；離那個水準還差什麼，寫在 [CHANGELOG.md](CHANGELOG.md) 每一版的「可能有問題的地方」。

做好的：

- **劇情**：序章的夢（燈市）→ 鄭家醒來、取名海生 → 白沙澳自由探索 → 附身花奴潛進網寮後院偷聽 → 黃昏掛引潮燈 → 海寇夜襲（戰鬥一）→ 灶邊包紮、令牌 → 夢二 → 第二天清晨燭司火長沈鐸查人（戰鬥二或躲藏）→ 三條結尾。約 30 到 45 分鐘。
- **村子**：四張地圖（白沙澳 71×37、鄭家、陳老漢家、網寮後院）、五個時段的光、村民照時段換位置、約 50 件可調查的東西、7 個隱藏要素、村務小事和支線、走過時頭上冒的閒聊、何四娘的鋪子。
- **戰鬥**：時間軸行動順序、招式與武學、面向與背擊、合圍、挾持與援兵、戰後經驗。介面有路徑箭頭、招式預覽卡、範圍覆蓋、小血條、氣條燭火、敵人威脅範圍。
- **系統**：標題畫面、遊戲選單、三種難度、自動存檔和三個存檔欄、滑鼠和鍵盤都能玩。
- **美術**：角色動作圖、房子、地面圖塊、場景零件、立繪與表情、劇情插圖、道具圖示、介面和特效都已換成美術第三輪的正式圖；還要重畫的項目和原因記在 CHANGELOG。
- 126 個自動測試；三條結尾（動手、說實話、隱瞞）都可以用 `tools/autoplay/run_route.sh` 自動從頭玩到章末，也能故意先輸一場檢查重打。

## 怎麼玩

### 方法一：直接開 .exe（Windows）

拿到 `dengxiagui.exe` 後雙擊就能玩，不用裝任何東西。存檔放在 `%APPDATA%\Godot\app_userdata\燈下歸\`。

### 方法二：自己匯出 .exe（Windows，一次性設定）

專案已經附上 Windows 匯出設定（`export_presets.cfg`，名稱 `Windows Desktop`）。

1. 用 **Godot 4.7.2 標準版**（不要 .NET 版）打開專案：Import → 選 `project.godot`。
2. 第一次匯出前要下載匯出範本：選單 **Editor → Manage Export Templates → Download and Install**（版本要跟 Godot 一樣是 4.7.2）。
3. 選單 **Project → Export**，選 `Windows Desktop`，按 **Export Project**，存到 `build/windows/dengxiagui.exe`（`build/` 不會進 git）。

也可以用命令列（範本裝好之後）：

```
Godot_v4.7.2-stable_win64_console.exe --headless --path . --export-release "Windows Desktop" build/windows/dengxiagui.exe
```

### 方法三：在 Godot 編輯器裡玩

1. 到 <https://godotengine.org/download> 下載 **Godot 4.7 標準版**，解壓縮就能用。
2. GitHub 頁面切到 `release/opening-v1` 分支，按 Code → Download ZIP，解壓縮。
3. 打開 Godot，Import 選 `project.godot`，按 Import & Edit，再按 F5。

### 操作

| 鍵盤 | 滑鼠 | 作用 |
| --- | --- | --- |
| 方向鍵 | 點地面 | 走動（按住連走）；戰鬥中移動游標、選招式、換目標、決定面向 |
| Enter／空白 | 左鍵 | 說話、調查、看下一句、確定 |
| 上下鍵 | 點選項 | 選對話選項、選單 |
| Esc | 右鍵 | 打開遊戲選單（存讀檔、難度、回標題）；戰鬥中返回上一步 |
| Q | | 面對花奴時附身；附身中回到本體 |
| Tab（按住） | 戰鬥左下角按鈕 | 戰鬥中看全部敵人的威脅範圍；指著某個敵人只看他的 |

### 怎麼過

新遊戲先播序章的夢，接著在鄭家醒來。去灶邊吃粥就能出門。面對人按 Enter 說話、面對東西按 Enter 調查；頭上冒「？」代表有隱藏的東西。

和陳老漢、小六都說過話後，找網寮前睡覺的三花貓花奴說話會覺醒附身：面對牠按 Q 附身，貓能鑽過網寮東邊的籬笆縫和陳老漢家的狗洞，最多走 20 步。在網寮後院從木箱上靠近斗笠人，聽完回到本體，天就黑了。到碼頭燈柱找阿蘭嫂掛燈，竹哨響了找小六，就會開戰。

戰鬥中輪到我方：選藍色格走過去 → 選招式、金創藥、守勢、運功或待機 → 換目標，預覽卡會顯示傷害、命中、暴擊和從哪一面打 → 決定面向。上方是接下來 8 次輪到誰；背對敵人會被背擊。打輸可以直接再戰。

## 設計文件

現行設計在 [`docs/design/`](docs/design/README.md)：

| 文件 | 內容 |
| --- | --- |
| [01 定案摘要](docs/design/01%20定案摘要.md) | 18 個設計決定一覽 |
| [02 製作順序](docs/design/02%20製作順序.md) | 美術線、程式線怎麼排，目前做到哪 |
| [03 主角與美術方向](docs/design/03%20主角與美術方向.md) | 主角形象、唐風配色、畫面規格、美術流程 |
| [04 系統與程式架構](docs/design/04%20系統與程式架構.md) | 戰鬥、養成、江湖關係、大地圖、日曆、三層架構 |
| [05 劇情主線](docs/design/05%20劇情主線.md) | 主線「抄家遺孤」與第一章漁港 |
| [06 名稱表](docs/design/06%20名稱表.md) | 燭司、鏡院、白沙澳、裴燼等架空名稱 |
| [07 世界觀與劇情](docs/design/07%20世界觀與劇情.md) | 漁港開場的完整設計書：世界觀、九個角色、一個夢加六幕、三條結尾 |
| [08 漁港開場設計書](docs/design/08%20漁港開場設計書.md) | 四張地圖、人物、逐句對話稿、兩場戰鬥、村務支線、聲音、美術清單 |
| [09 系統與數值](docs/design/09%20系統與數值.md) | 屬性、武學招式、時間軸戰鬥與傷害公式、敵人 AI、道具、資料格式 |

程式上的個別決定寫在 [`docs/adr/`](docs/adr/README.md)（架構決策紀錄，ADR），用詞統一在 [CONTEXT.md](CONTEXT.md)。2026-09 的宋風、Unity 版舊企劃封存在 [`docs/archive/`](docs/archive/README.md)。

## 想參與？

- 劇情、世界觀、玩法的想法：到 [Discussions 討論區](../../discussions) 留言。
- 遊戲錯誤或具體建議：開 Issue（有範本）。
- 想發 PR：先看 [CONTRIBUTING.md](CONTRIBUTING.md)。所有 PR 由專案團隊審查後才合併。
- 每次版本做了什麼、開發時自己做的決定、可能有問題的地方，都記在 [CHANGELOG.md](CHANGELOG.md)。

## 專案結構

```
yishui/
├── project.godot         # Godot 4.7 專案設定（960×540、每格 48 像素、Compatibility 渲染器）
├── CONTEXT.md            # 領域詞彙表
├── src/core/             # 遊戲狀態資料（GameStateData）與畫面用的全域單例 Game
├── src/managers/         # 管理者層 autoload：GameState、Story、Party、WorldClock、SaveSystem（ADR 0009）
├── src/events/           # 劇情事件：讀取、格式檢查、逐步執行（ADR 0004）
├── src/town/             # 城鎮探索邏輯地圖、奪舍規則
├── src/combat/           # 戰鬥規則（ADR 0017）：資料讀取、角色數值、棋盤、公式、時間軸、AI、戰後成長
├── src/art/              # 色盤與程式畫的佔位美術：角色、頭像、漁港背景、戰鬥棋盤（ADR 0008）
├── scenes/town/          # 漁港城鎮：走動、鏡頭捲動、和 NPC 對話、奪舍貓、光影與環境層
├── scenes/ui/            # 對話框（打字機效果、頭像、名牌）與狀態列
├── scenes/battle/        # 戰鬥場景與介面：時間軸、招式選單、出招預估、面向、演出、勝負與再戰
├── assets/fonts/         # 像素中文字型 Fusion Pixel（SIL OFL 1.1，授權檔在同目錄）
├── assets/ui/            # 介面框九宮格圖與主題 theme.tres
├── assets/shaders/       # 畫面氣氛（暗角與色調）
├── assets/sprites/       # 正式角色走路圖（格式見該目錄 README.md，ADR 0010、0013）
├── assets/busts/         # 對話立繪；assets/portraits/ 小頭像；assets/cg/ 劇情插圖
├── data/art/             # 美術尺寸 sprites.json、光影預設 lighting.json
├── tools/art/            # 產生介面框圖的腳本
├── story/                # 劇本（劇情正本，像寫劇本一樣的文字，ADR 0011）
├── tools/story/          # 劇本轉 JSON 的工具
├── tools/combat/         # 戰鬥自動對戰模擬，統計勝率
├── data/events/          # 劇情事件 JSON（由劇本轉出來，不要手改）
├── data/battles/         # 兩場戰鬥：棋盤字元圖、雙方、波次與觸發、勝敗、戰鬥中的提示字（ADR 0017）
├── data/actors/、data/martial_arts/ 等  # 角色、武學、狀態、特質、物品、AI 與公式常數（全部數值在 JSON）
├── data/speakers.json    # 說話者 id 對應顯示名稱
├── tests/                # 單元測試與最小測試執行器
└── docs/
    ├── adr/              # 架構決策紀錄
    ├── design/           # 現行設計：定案摘要、製作順序、美術方向、系統、劇情、名稱表
    ├── screenshots/      # README 用的遊戲截圖
    └── archive/          # 封存的舊企劃（宋風／Unity，已過時）
```

程式分三層：畫面層（`scenes/`）只管顯示和輸入，管理者層（`src/managers/`）集中規則和狀態，資料層（`data/`、`story/`）用檔案描述內容（[ADR 0009](docs/adr/0009-three-layer-architecture.md)）。

## 開發

```
godot --headless --path . --import
godot --headless --path . -s res://tests/run_tests.gd
godot --headless --path . -s res://tools/story/story_to_json.gd
```

戰鬥平衡（兩場戰鬥、三種難度各跑 N 場自動對戰）：

```bash
godot --headless --path . -s res://tools/combat/simulate.gd -- 2000 xiaoqi_fight
```

第一行建立專案快取；第二行跑全部測試，全過時結束碼為 0；第三行把 `story/` 的劇本轉成 `data/events/`（改了劇本要跑，測試會檢查兩邊一致）。

自動試玩一條路線（回歸測試）：

```
ROUTE=fight tools/autoplay/run_route.sh
ROUTE=hide FORCE_DEFEAT=1 tools/autoplay/run_route.sh
```

`ROUTE` 是 `fight`（動手）、`truth`（說實話）或 `hide`（隱瞞）；`FORCE_DEFEAT=1` 讓每場戰鬥第一次直接判輸，檢查輸了按 Enter 重打接不接得上；`TOUR=1` 先走一遍村務導覽。跑到對的結尾時最後一行是 `ROUTE_OK`，結束碼 0。

Windows 上可以用 `tools\windows\run_tests.bat "<Godot 執行檔路徑>"` 跑測試、`tools\windows\run_game.bat "<Godot 執行檔路徑>"` 直接開遊戲（跑測試建議用檔名有 `_console` 的執行檔，才看得到輸出）。

## 美術與授權

- 主角走路圖、立繪、頭像和開場插圖來自第二輪 AI 美術（[ADR 0013](docs/adr/0013-actor-64x96-and-48px-cells.md)）；其他角色、可行走的地圖是程式畫的佔位圖（[ADR 0008](docs/adr/0008-placeholder-art-pipeline.md)）；介面框、字型、光影是照成品方向做的。
- 唐風正式美術用 ComfyUI + **FLUX.1 dev** 在本機生成，再像素化與手修。FLUX.1 dev 是**非商用授權**的模型，第一版先用它把畫面做到最好；每張圖都記下用了哪個模型和設定，要發行前會再確認授權或換掉。
- 像素中文字型 Fusion Pixel 採 SIL OFL 1.1。所有素材的來源與授權列在 [assets/CREDITS.md](assets/CREDITS.md)。
