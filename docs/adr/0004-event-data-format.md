# 0004 劇情事件與對話的資料格式

- 狀態：提案中，等製作人決定

## 背景

企劃決定第一版自己設計最小的事件格式，不用現成對話外掛（企劃第 10 節 D6），先驗證「事件、對話、條件」能運作，格式穩定後再做編輯器工具。

## 選項

**A. JSON 檔（`data/events/*.json`）**

- 好處：純文字、git diff 清楚、AI 好寫好讀、和引擎無關。
- 代價：沒有型別檢查，要自己寫載入時的格式驗證；在 Godot 編輯器裡不能直接用檢視器編輯。

**B. Godot 自訂 Resource（`.tres`）**

- 好處：有型別，可以在 Godot 編輯器檢視器裡直接編輯，之後做編輯器外掛比較順。
- 代價：檔案格式比較雜，diff 不好讀；和 Godot 綁死。

## 提案

先用 A：第一版內容量小，好讀好改最重要；載入時做格式驗證並寫成測試。等格式穩定、內容變多，再評估改用 B 或做轉換工具。

一個事件的最小結構草稿（只是討論用）：

```json
{
  "id": "harbor_wake_up",
  "trigger": { "type": "enter_area", "area": "harbor" },
  "conditions": [ { "flag": "harbor_raid_done", "equals": false } ],
  "steps": [
    { "say": "fisher_wife", "text": "你醒了？昨晚浪大，是我家那口子把你撈上來的。" },
    { "choice": [
      { "text": "我是誰？", "goto": "ask_identity" },
      { "text": "（沉默）", "goto": "silent" }
    ] },
    { "set_flag": "met_fisher_family", "value": true }
  ]
}
```

## 待決定

- 選 A 還是 B。
- 條件與旗標（flag）要多複雜：只有布林值，還是要支援數字、好感度比較。
- 分支用 `goto` 標籤，還是巢狀結構。
