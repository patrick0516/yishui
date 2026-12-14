# yishui

一款以劇情與角色關係為核心、具宋風架空世界與中式美學底蘊的 2D 像素開放式 RPG。玩家能在朝堂、江湖、軍方、民間與外國勢力之間選擇道路，並以自己的選擇改變人物命運與天下局勢。

目前在原型階段：已有可開啟的專案骨架與戰鬥規則的第一批程式，還沒有可玩內容。

## 想給劇情建議？

歡迎到本專案的 [Discussions 討論區](../../discussions) 留言！無論是世界觀、角色、劇情走向或玩法上的想法都可以，會在討論區一併收集與回覆，不需要另外開 Issue。

## 專案架構

```
yishui/
├── project.godot         # Godot 4.7 專案設定（640×360、Compatibility 渲染器）
├── CONTEXT.md            # 領域詞彙表
├── src/core/             # 遊戲狀態（劇情旗標）與全域單例 Game
├── src/events/           # 劇情事件：讀取、格式檢查、逐步執行（ADR 0004）
├── src/town/             # 城鎮探索邏輯地圖
├── src/battle/           # 戰鬥純邏輯：邏輯格、角色數值、行動順序、命中與傷害、敵方 AI
├── scenes/town/          # 漁港城鎮（色塊佔位）：走動、和 NPC 對話
├── scenes/ui/            # 對話框
├── scenes/battle/        # 戰鬥場景（色塊佔位）：移動、攻擊、敵方自動行動、勝負
├── data/events/          # 劇情事件 JSON，一個事件一個檔
├── data/speakers.json    # 說話者 id 對應顯示名稱
├── tests/                # 單元測試與最小測試執行器
└── docs/
    ├── adr/              # 架構決策紀錄
    └── game-design/      # 遊戲企劃文件（舊版，宋風／Unity，待更新）
```

引擎已確定使用 **Godot 4 + GDScript**（見 [ADR 0001](docs/adr/0001-godot-4-gdscript.md)）。`docs/game-design/` 裡寫 Unity 的部分是舊決定，尚未更新。

## 執行

用 Godot 4.7 開啟專案後按 F5。開場會先播主角在漁家醒來的對話（Enter 看下一句，上下鍵選選項）。之後用方向鍵走動，面對 NPC 按 Enter 說話；醒來後去碼頭找望海的小六，會觸發倭寇上岸、進入戰鬥。

戰鬥中輪到我方時，方向鍵移動游標、Enter 走到藍色格；走完後方向鍵選相鄰的敵人、Enter 攻擊，Esc 不攻擊直接結束。敵方會自動行動。打贏或打輸後按 Enter 回漁港；打贏後再和小六、陳老漢說話會有後續對話。命中與傷害規則見 [ADR 0005](docs/adr/0005-hit-and-damage.md)。

劇情文字是佔位內容，之後依企劃改寫。中文字目前靠作業系統的字型顯示，正式字型還沒選。

## 測試

```
godot --headless --path . --import
godot --headless --path . -s res://tests/run_tests.gd
```

第一行讓 Godot 先建立專案快取，第二行執行 `tests/` 裡的所有測試，全部通過時結束碼為 0。

## 遊戲企劃文件

[`docs/game-design/`](docs/game-design/) 資料夾保存目前所有已討論與確認的遊戲企劃內容，包含遊戲願景、世界觀、故事與角色、朝堂勢力、核心玩法與玩家道路等主題頁，以及一份記錄各項決策時間點與原因的 `決策紀錄.md`。建議依照 [`00 專案狀態.md`](docs/game-design/00%20專案狀態.md) 列出的閱讀順序開始看。

這些文件會隨企劃討論持續更新，內容以「已確認」與「待決定」區分目前的確定程度。
