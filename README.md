# yishui

一款以劇情與角色關係為核心、具宋風架空世界與中式美學底蘊的 2D 像素開放式 RPG。玩家能在朝堂、江湖、軍方、民間與外國勢力之間選擇道路，並以自己的選擇改變人物命運與天下局勢。

目前在原型階段：已有可開啟的專案骨架與戰鬥規則的第一批程式，還沒有可玩內容。

## 想給劇情建議？

歡迎到本專案的 [Discussions 討論區](../../discussions) 留言！無論是世界觀、角色、劇情走向或玩法上的想法都可以，會在討論區一併收集與回覆，不需要另外開 Issue。

## 專案架構

```
yishui/
├── project.godot         # Godot 4.7 專案設定（960×540、每格 32 像素、Compatibility 渲染器）
├── CONTEXT.md            # 領域詞彙表
├── src/core/             # 遊戲狀態資料（GameStateData）與畫面用的全域單例 Game
├── src/managers/         # 管理者層 autoload：GameState、Story、Party、WorldClock、SaveSystem（ADR 0009）
├── src/events/           # 劇情事件：讀取、格式檢查、逐步執行（ADR 0004）
├── src/town/             # 城鎮探索邏輯地圖、奪舍規則
├── src/battle/           # 戰鬥純邏輯：邏輯格、角色數值、行動順序、命中與傷害、敵方 AI
├── src/art/              # 色盤與程式畫的佔位美術：角色、頭像、漁港背景、戰鬥棋盤（ADR 0008）
├── scenes/town/          # 漁港城鎮：走動動畫、和 NPC 對話、奪舍貓、海浪與燈籠
├── scenes/ui/            # 對話框（打字機效果、頭像、名牌）與狀態列
├── scenes/battle/        # 戰鬥場景與介面：移動、出招動畫、傷害數字、敵方自動行動、勝負
├── assets/fonts/         # 像素中文字型 Fusion Pixel（SIL OFL 1.1，授權檔在同目錄）
├── assets/ui/            # 介面框九宮格圖與主題 theme.tres
├── assets/shaders/       # 畫面氣氛（暗角與色調）
├── assets/sprites/       # 正式角色走路圖放這裡（格式見該目錄 README.md，ADR 0010）
├── data/art/             # 美術尺寸設定 sprites.json（角色 32×48，可改）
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
    └── archive/          # 封存的舊企劃（宋風／Unity，已過時）
```

引擎已確定使用 **Godot 4 + GDScript**（見 [ADR 0001](docs/adr/0001-godot-4-gdscript.md)）。舊企劃裡寫 Unity 的部分是舊決定，已封存在 `docs/archive/`。

## 執行

在自己電腦上開：

1. 到 Godot 官網 <https://godotengine.org/download> 下載 Godot 4.7（標準版，不要 .NET 版），解壓縮就能用，不用安裝。
2. 下載這個專案：GitHub 頁面上按 Code → Download ZIP（要看還沒合併的版本，先切到 `skeleton/first-playable` 分支），解壓縮。
3. 打開 Godot，按 Import，選專案資料夾裡的 `project.godot`，再按 Import & Edit。
4. 進到編輯器後按 F5（或右上角的播放鍵）開始玩。

用 Godot 4.7 開啟專案後按 F5。開場會先播主角在漁家醒來的對話（Enter 看下一句，上下鍵選選項）。之後用方向鍵走動，面對 NPC 按 Enter 說話；醒來後去碼頭找望海的小六，會觸發海寇上岸、進入戰鬥。

戰鬥中輪到我方時，方向鍵移動游標、Enter 走到藍色格；走完後方向鍵選相鄰的敵人、Enter 攻擊，Esc 不攻擊直接結束。敵方會自動行動。打贏或打輸後按 Enter 回漁港；打贏後再和小六、陳老漢說話會有後續對話。

打退海寇後，碼頭會出現一個燭司的火長（暗衛機構的小頭目）來查人。可以說實話、隱瞞或動手，三條路會帶來不同的同伴和結尾；之前用貓偷聽過斗笠人的話，隱瞞時會多一個選項。做法見 [ADR 0007](docs/adr/0007-battle-data-and-story-branches.md)。和陳老漢說話會看到結尾，第一個可玩版本到此結束。

漁港東邊的花貓說過一次話後，面對牠按 Q 可以奪舍、改操控貓，鑽過網寮後面的籬笆縫去偷聽院子裡的人；再按 Q 回到本體。附身最多走 20 步，走滿會被彈回並扣主角氣血，規則見 [ADR 0006](docs/adr/0006-minimal-possession.md)。命中與傷害規則見 [ADR 0005](docs/adr/0005-hit-and-damage.md)。

劇情文字是佔位內容，之後依企劃改寫。角色、地圖、頭像是程式畫的佔位美術，介面、字型、色調與動畫則是照成品的方向做的；分工與之後怎麼換掉見 [ADR 0008](docs/adr/0008-placeholder-art-pipeline.md)。素材來源與授權列在 [assets/CREDITS.md](assets/CREDITS.md)。

## 測試

```
godot --headless --path . --import
godot --headless --path . -s res://tests/run_tests.gd
```

第一行讓 Godot 先建立專案快取，第二行執行 `tests/` 裡的所有測試，全部通過時結束碼為 0。

## 遊戲企劃文件

現行設計在 [`docs/design/`](docs/design/)：定案摘要、製作順序、主角與美術方向、系統與程式架構、劇情主線、名稱表，從 [README](docs/design/README.md) 開始看。2026-09 的宋風、Unity 版企劃已移到 [`docs/archive/`](docs/archive/)，只留著查歷史。

這些文件會隨企劃討論持續更新，內容以「已確認」與「待決定」區分目前的確定程度。
