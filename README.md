# 燈下歸

**唐風架空王朝的 2D 像素武俠 RPG。** 大昭王朝清晏二十一年秋，前燭司使裴燼在明州海邊的漁村白沙澳醒來，失去了記憶；漁村的人叫他「海生」。他要在江湖、朝堂與救命恩人之間，一點一點想起自己做過什麼。

- 類型：劇情導向的半開放世界 RPG，格子回合制戰鬥，參考《大俠立志傳》《逸劍風雲決》的形式，走自己的風格
- 世界：架空王朝，美術以唐代為主（圓領袍、幞頭、橫刀、鴟尾），制度兩朝混搭
- 引擎：Godot 4.7 + GDScript（見 [ADR 0001](docs/adr/0001-godot-4-gdscript.md)）
- 專案名 `yishui`（易水）是 repo 代號，遊戲名是《燈下歸》

![開場：黃昏的漁港](docs/screenshots/intro_cg.png)

| 主角說話時的立繪 | 格子回合制戰鬥 |
| --- | --- |
| ![對話立繪](docs/screenshots/dialogue_bust.png) | ![戰鬥](docs/screenshots/battle.png) |

| 傍晚的漁港 | 附身花貓偷聽 |
| --- | --- |
| ![漁港](docs/screenshots/harbor_dusk.png) | ![附身花貓](docs/screenshots/possess_cat.png) |

> 主角的走路圖、立繪和開場插圖是第二輪唐風美術；其他角色和可行走的漁港地圖還是程式畫的佔位圖。

## 目前進度

第一個可玩版本：東海漁港一章。

- 醒來、和漁村的人說話、覺醒「奪舍」附身花貓去偷聽
- 擋下海寇登岸的格子回合制戰鬥
- 燭司火長來查人：說實話、隱瞞、動手三條路，三種同伴與結尾
- 960×540 畫面、地圖捲動、傍晚光影、燈籠與窗光、近景霧
- 唐風主角：64×96 像素待機與走路動畫、對話立繪；開場漁港插圖
- 用像寫劇本的文字寫劇情（[`story/`](story/)），工具轉成遊戲資料
- 68 個自動測試

接下來（照 [製作順序](docs/design/02%20製作順序.md)）：其他角色與漁港地圖的正式美術 → 招式化戰鬥 → 武學修練 → 江湖關係 → 節點大地圖與日曆 → 存檔。

最新的內容在還沒合併的 PR 分支上：`main` ← `skeleton/first-playable`（#2）← `tang/01-three-layers`（#3）← … 一路疊上去，**最新的是最上層的 `tang/09-world-and-hero-anim`**。

## 在自己電腦上玩

1. 到 Godot 官網 <https://godotengine.org/download> 下載 **Godot 4.7 標準版**（不要 .NET 版），解壓縮就能用。
2. 下載這個專案：GitHub 頁面上先切到最新的分支（見上方），再按 Code → Download ZIP，解壓縮。
3. 打開 Godot，按 Import，選專案資料夾裡的 `project.godot`，再按 Import & Edit。
4. 進到編輯器後按 F5（或右上角的播放鍵）。

### 操作

| 按鍵 | 作用 |
| --- | --- |
| 方向鍵 | 走動（按住連走）；戰鬥中移動游標、選目標 |
| Enter／空白 | 和面前的人說話、看下一句、確定 |
| 上下鍵 | 選對話選項 |
| Q | 面對花貓時附身；附身中回到本體 |
| Esc | 戰鬥中不攻擊、結束這一回合 |

用 Godot 4.7 開啟專案後按 F5。開場會先播主角在漁家醒來的對話（Enter 看下一句，上下鍵選選項）。之後用方向鍵走動，面對 NPC 按 Enter 說話；醒來後去碼頭找望海的小六，會觸發海寇上岸、進入戰鬥。

戰鬥中輪到我方時，方向鍵移動游標、Enter 走到藍色格；走完後方向鍵選相鄰的敵人、Enter 攻擊，Esc 不攻擊直接結束。敵方會自動行動。打贏或打輸後按 Enter 回漁港；打贏後再和小六、陳老漢說話會有後續對話。

打退海寇後，碼頭會出現一個燭司的火長（暗衛機構的小頭目）來查人。可以說實話、隱瞞或動手，三條路會帶來不同的同伴和結尾；之前用貓偷聽過斗笠人的話，隱瞞時會多一個選項。做法見 [ADR 0007](docs/adr/0007-battle-data-and-story-branches.md)。和陳老漢說話會看到結尾，第一個可玩版本到此結束。

漁港東邊的花貓說過一次話後，面對牠按 Q 可以奪舍、改操控貓，鑽過網寮後面的籬笆縫去偷聽院子裡的人；再按 Q 回到本體。附身最多走 20 步，走滿會被彈回並扣主角氣血，規則見 [ADR 0006](docs/adr/0006-minimal-possession.md)。命中與傷害規則見 [ADR 0005](docs/adr/0005-hit-and-damage.md)。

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
├── src/battle/           # 戰鬥純邏輯：邏輯格、角色數值、行動順序、命中與傷害、敵方 AI
├── src/art/              # 色盤與程式畫的佔位美術：角色、頭像、漁港背景、戰鬥棋盤（ADR 0008）
├── scenes/town/          # 漁港城鎮：走動、鏡頭捲動、和 NPC 對話、奪舍貓、光影與環境層
├── scenes/ui/            # 對話框（打字機效果、頭像、名牌）與狀態列
├── scenes/battle/        # 戰鬥場景與介面：移動、出招動畫、傷害數字、敵方自動行動、勝負
├── assets/fonts/         # 像素中文字型 Fusion Pixel（SIL OFL 1.1，授權檔在同目錄）
├── assets/ui/            # 介面框九宮格圖與主題 theme.tres
├── assets/shaders/       # 畫面氣氛（暗角與色調）
├── assets/sprites/       # 正式角色走路圖（格式見該目錄 README.md，ADR 0010、0013）
├── assets/busts/         # 對話立繪；assets/portraits/ 小頭像；assets/cg/ 劇情插圖
├── data/art/             # 美術尺寸 sprites.json、光影預設 lighting.json
├── tools/art/            # 產生介面框圖的腳本
├── story/                # 劇本（劇情正本，像寫劇本一樣的文字，ADR 0011）
├── tools/story/          # 劇本轉 JSON 的工具
├── data/events/          # 劇情事件 JSON（由劇本轉出來，不要手改）
├── data/battles/         # 戰鬥設定 JSON：地圖大小、障礙、雙方角色、勝敗後的旗標（ADR 0007）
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

第一行建立專案快取；第二行跑全部測試，全過時結束碼為 0；第三行把 `story/` 的劇本轉成 `data/events/`（改了劇本要跑，測試會檢查兩邊一致）。

Windows 上可以用 `tools\windows\run_tests.bat "<Godot 執行檔路徑>"` 跑測試、`tools\windows\run_game.bat "<Godot 執行檔路徑>"` 直接開遊戲（跑測試建議用檔名有 `_console` 的執行檔，才看得到輸出）。

## 美術與授權

- 主角走路圖、立繪、頭像和開場插圖來自第二輪 AI 美術（[ADR 0013](docs/adr/0013-actor-64x96-and-48px-cells.md)）；其他角色、可行走的地圖是程式畫的佔位圖（[ADR 0008](docs/adr/0008-placeholder-art-pipeline.md)）；介面框、字型、光影是照成品方向做的。
- 唐風正式美術用 ComfyUI + **FLUX.1 dev** 在本機生成，再像素化與手修。FLUX.1 dev 是**非商用授權**的模型，第一版先用它把畫面做到最好；每張圖都記下用了哪個模型和設定，要發行前會再確認授權或換掉。
- 像素中文字型 Fusion Pixel 採 SIL OFL 1.1。所有素材的來源與授權列在 [assets/CREDITS.md](assets/CREDITS.md)。
