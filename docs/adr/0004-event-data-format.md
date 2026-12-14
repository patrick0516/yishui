# 0004 劇情事件與對話的資料格式

- 狀態：已接受（2026-12-14 製作人選 JSON）

## 背景

企劃決定第一版自己設計最小的事件格式，不用現成對話外掛（企劃第 10 節 D6），先驗證「事件、對話、條件」能運作，格式穩定後再做編輯器工具。

考慮過的選項：

- **A. JSON 檔**：純文字、git diff 清楚、AI 好寫好讀、和引擎無關；代價是沒有型別檢查，要自己寫格式驗證。
- **B. Godot 自訂 Resource（`.tres`）**：有型別、能在編輯器檢視器裡改；代價是 diff 難讀、和 Godot 綁死。

## 決定

用 A。每個事件一個檔，放在 `data/events/*.json`。遊戲啟動時由 `EventLibrary` 全部讀進來，`EventValidator` 檢查格式，有錯就在主控台報錯並跳過那個事件；測試 `test_real_event_files_are_valid` 會檢查所有正式事件檔。

## 格式（第一版）

```json
{
  "id": "lookout_raid",
  "trigger": { "type": "talk", "npc": "lookout" },
  "priority": 10,
  "conditions": [ { "flag": "woke_up", "equals": true } ],
  "steps": [
    { "say": "lookout", "text": "台詞" },
    { "choice": [ { "text": "選項", "goto": "fight" } ] },
    { "label": "fight" },
    { "set_flag": "raid_started", "value": true },
    { "start_battle": "harbor_raid" }
  ]
}
```

- `trigger`：`enter_area`（帶 `area`）或 `talk`（帶 `npc`）。
- `priority`：選填數字，預設 0。同一個觸發有好幾個事件時，priority 大的先比對，再依 id 字母順序；第一個條件成立的事件會執行。
- `conditions`：選填。每條是「旗標等於某值」，全部成立才執行。沒設過的旗標當作 `false`。
- 每一步剛好一個動作：
  - `say`：說話者 id（名稱在 `data/speakers.json`）＋ `text`。
  - `choice`：選項陣列，每個選項跳到一個標籤。
  - `label`：標記位置，本身不做事。
  - `goto`：跳到標籤。
  - `set_flag`：設定旗標，`value` 可以是布林、數字或文字。
  - `start_battle`：結束事件，請場景開啟指定戰鬥。
  - `end`：提早結束事件。

## 刻意先不做（之後需要再開 ADR 或修改這份）

- 條件只有「等於」，沒有大於小於、好感度比較、且／或組合。
- 分支用標籤＋goto，不用巢狀結構。內容變多、不好讀時再考慮。
- 沒有事件編輯器；格式穩定後再評估改 Resource 或做轉換工具。
- `start_battle` 的戰鬥 id 目前還沒被戰鬥場景使用（只有一場測試戰鬥）。
