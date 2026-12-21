# 0009 三層程式架構：畫面層、管理者層、資料層

- 狀態：提案中
- 日期：2026-12-20
- 依據：《燈下歸》定案方案 v1 第 15 題（使用者 2026-12-20 選「全部照建議」）

## 背景

第一版只有兩個全域腳本：`Game`（轉場、色調、字型，同時也存遊戲狀態、事件、說話者、城鎮位置、待打戰鬥）和 `GameState`（旗標、主角氣血）。
接下來要加武學養成、江湖關係、節點大地圖、日曆和存檔；如果每個場景繼續直接改 `Game.state`，系統之間會互相直接呼叫，改一處壞一片。

## 決定

分三層：

1. **畫面層**：`scenes/`。只管顯示和輸入。要改狀態時呼叫管理者的函式；想知道變化就接訊號（signal）。
2. **管理者層**：`src/managers/`，每個都是 autoload（全域單例，遊戲開著就一直在）。
   - `GameState`：持有這一局的狀態 `data`（`src/core/game_state.gd`），提供 `set_flags`、`set_hero_hp`、`heal_hero`、`request_battle` 等操作。讀檔或新局時整份換掉並發出 `state_replaced`。
   - `Story`：讀進全部劇情事件與說話者名單，依觸發方式找事件。（定案文件寫的是「EventRunner」；因為 `EventRunner` 這個名字已經是「一步一步跑一個事件」的規則類別，管理者改叫 `Story`，兩者分工不變。）
   - `Party`：同伴是誰（目前仍記在旗標 `party_ally`，劇情 JSON 不用改）。
   - `WorldClock`：日曆的第幾天與推進入口（第 13 題），第一版還沒有花時間的動作。
   - `SaveSystem`：把 `GameState.data` 轉成 JSON 存進 `user://saves/`；存檔畫面是製作順序第 7 步。
   - `Game`：只剩跨場景的畫面工作（淡入淡出、氣氛層、共用字型）。
3. **資料層**：`data/` 的 JSON（劇情事件、戰鬥、說話者），以及讀它們的類別（`EventLibrary`、`BattleSetup`）。

規則：

- `GameState.data` 是唯一的真實資料。存檔就是 `to_dict()` 轉 JSON，讀檔就是 `from_dict()`。
- 畫面不直接改資料，只呼叫管理者。規則類別（`EventRunner`、`Possession`、`BattleSetup`、`CombatRules`）照舊直接收 `data`，這樣測試不用開遊戲就能跑。
- `data` 改旗標時發出 `flag_changed`，改主角氣血時發出 `hero_hp_changed`。
- 每個管理者的邏輯都要有自動測試；畫面靠錄影和試玩驗收。

## 代價

- 多了五個 autoload，載入順序要固定：`GameState` → `Story` → `Party` → `WorldClock` → `SaveSystem` → `Game`（`Party` 會用到前兩個）。
- autoload 名稱 `GameState` 和舊的 `class_name GameState` 衝突，所以資料類別拿掉了 `class_name`，各處改用 `preload` 取得。

## 這次沒有改的

- 遊戲行為不變：完整路線（醒來、老漢、奪舍偷聽、擋倭寇、查人三選一、結局）用自動操作跑過一次，旗標結果和改之前相同。
