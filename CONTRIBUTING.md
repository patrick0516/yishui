# 參與《燈下歸》

歡迎回報問題、提建議或發 PR。這份說明怎麼做，以及我們怎麼審。

## 先說清楚的事

- 這是個人作品集專案，方向由專案主人決定。設計文件（[`docs/design/`](docs/design/README.md)）寫的是目前的定案；想改方向，先開 Issue 或到 [Discussions](../../discussions) 討論，再寫程式。
- 所有 PR 都由專案團隊審查後才合併，可能會請你修改，也可能因為和設計方向不合而不收。

## 回報問題（Issue）

- **遊戲錯誤**：用「回報錯誤」範本。寫清楚 Godot 版本、作業系統、你做了哪些步驟、預期看到什麼、實際看到什麼；有截圖或錄影更好。
- **想法或建議**：用「建議」範本；純粹聊劇情或世界觀請到 Discussions。
- 安全或授權疑慮（例如某張圖的來源有問題）也請開 Issue 說明。

## 發 PR

1. Fork 後從**最新的開發分支**拉一個新分支（README「目前進度」寫的最上層分支；合併進 `main` 之前，開發都疊在這些分支上）。
2. 一個 PR 只做一件事；改動大（新系統、改架構）請先開 Issue 討論。
3. 送出前在專案根目錄跑過：
   ```
   godot --headless --path . --import
   godot --headless --path . -s res://tests/run_tests.gd
   ```
   全部測試要通過。改了 `story/` 的劇本，也要跑 `godot --headless --path . -s res://tools/story/story_to_json.gd`。
4. 照 PR 範本填寫：改了什麼（改前／改後）、怎麼驗證、有沒有自己做的決定。畫面有變的請附截圖或錄影。
5. 使用者看得到的改動，請在 `CHANGELOG.md` 的「未發布」段落加一行。

## 程式風格

- **引擎與語言**：Godot 4.7、GDScript，盡量寫型別（`var hp: int`、`-> void`）。縮排用 Tab（見 `.editorconfig`）。
- **三層架構**（[ADR 0009](docs/adr/0009-three-layer-architecture.md)）：
  - 畫面層 `scenes/` 只管顯示和輸入，不直接改遊戲狀態，要改就呼叫管理者。
  - 管理者層 `src/managers/` 集中規則和狀態；遊戲狀態只存在 `GameState.data`。
  - 資料層 `data/`、`story/` 用 JSON 或劇本文字描述內容，數值不要寫死在程式裡。
- **規則要有測試**：純規則（戰鬥公式、事件執行、地圖通行等）放在不依賴畫面的類別裡，並在 `tests/` 加測試。測試檔 `extends RefCounted`，以 `test_` 開頭的函式回傳空字串代表通過。
- **註解與文件用繁體中文**，用詞統一照 [CONTEXT.md](CONTEXT.md)。新增系統時先在 CONTEXT.md 定義用詞。
- **架構決定寫 ADR**：影響多個檔案或之後很難改的決定，在 `docs/adr/` 加一份（背景、決定、代價）。已接受的 ADR 不直接改寫，要改就寫一份新的取代它。
- 劇情事件的 JSON（`data/events/`）由劇本產生，不要手改。

## 美術與素材授權

- 新增任何素材（圖、字型、音效、音樂）都要在 [`assets/CREDITS.md`](assets/CREDITS.md) 寫清楚：來源、作者、授權、怎麼處理過。
- 只收你有權利分享、且授權允許用在本專案的素材。不收來源不明、從其他遊戲擷取或抄襲既有作品角色的圖。
- 專案目前的唐風美術有一部分用 **FLUX.1 dev**（非商用授權）生成，第一版先這樣做，發行前會重新確認授權。你若用 AI 生成素材，請註明模型名稱與授權，並附上提示詞或生成紀錄。
- 正式素材放哪裡、尺寸怎麼定，見 [`assets/sprites/README.md`](assets/sprites/README.md) 與 [ADR 0013](docs/adr/0013-actor-64x96-and-48px-cells.md)。

## 行為準則

對事不對人，討論設計時說明理由。騷擾、歧視或人身攻擊的留言會被刪除。
