# 領域詞彙（CONTEXT）

程式、文件和討論裡統一使用的詞。新增系統時先在這裡定義用詞。

| 詞 | 程式名稱 | 意思 |
| --- | --- | --- |
| 邏輯格 | `BattleGrid` | 戰鬥用的格子規則，只管範圍、通行、距離，不管畫面 |
| 戰鬥角色 | `BattleUnit` | 參與一場戰鬥的角色，帶有位置與戰鬥數值 |
| 身法 | `shenfa` | 角色的速度數值，決定行動順序 |
| 移動力 | `move_range` | 一回合最多能走幾格 |
| 行動順序 | `TurnOrder` | 依身法排出誰先行動 |
| 佔位 | placeholder | 暫時代替正式美術與文字的內容；目前角色、地圖、頭像是程式畫的佔位圖（ADR 0008） |
| 色盤 | palette | 全遊戲共用的顏色表 `src/art/palette.gd`，佔位圖只從這裡取色 |
| 氣氛層 | mood overlay | 蓋在地圖上的暗角與色調，分白天、附身、戰鬥三種 |
| 事件 | event | 一段劇情：觸發方式、條件、依序執行的步驟，一個事件一個 JSON 檔（ADR 0004） |
| 觸發 | `trigger` | 事件在什麼時候被檢查：進入區域（`enter_area`）或和 NPC 說話（`talk`） |
| 旗標 | flag | 記錄劇情進度的值，例如 `woke_up`；存在 `GameState`。可以是真假值或文字（例如 `branch` 記走了哪條路） |
| 分支 | branch | 一個選擇之後劇情分開的路線；目前用旗標 `branch` 記（truth／hide／fight） |
| 同伴 | party ally | 跟著主角的角色；目前用旗標 `party_ally` 記角色 id |
| 戰鬥資料 | battle setup | `data/battles/` 裡描述一場戰鬥的 JSON 檔 |
| 事件執行器 | `EventRunner` | 一步一步跑事件的邏輯，不管畫面 |
| 對話框 | `DialogueBox` | 把台詞和選項畫在畫面上、接收按鍵 |
| 城鎮地圖 | `TownMap` | 探索用的邏輯地圖：能不能走、哪裡有 NPC |
| 氣血 | `hp` / `max_hp` | 角色的生命值，歸零就倒下 |
| 攻擊 | `attack` | 打中時傷害的基礎 |
| 防禦 | `defense` | 依比例減少受到的傷害（ADR 0005） |
| 命中率 | `hit_chance` | 攻擊打中的機率，由雙方身法決定（ADR 0005） |
| 戰鬥規則 | `CombatRules` | 命中、傷害、勝負的計算，不管畫面 |
| 敵方 AI | `BattleAI` | 決定敵方角色要走去哪、打誰 |
| 奪舍 | `Possession` | 主角把意識附到動物身上、改操控牠；附身有步數上限（ADR 0006） |
| 反噬 | overrun | 附身步數用完被彈回本體，扣主角氣血 |
| 籬笆縫 | crawl cell | 只有小動物鑽得過的格子，人走不過去 |
| 主角氣血 | `GameState.data.hero_hp` | 城鎮與戰鬥共用的主角氣血 |
| 遊戲狀態 | `GameState.data` | 一局遊戲的全部狀態，唯一的真實資料；存檔就是把它轉成 JSON（ADR 0009） |
| 管理者 | manager | 管理者層的 autoload：`GameState`、`Story`、`Party`、`WorldClock`、`SaveSystem`；畫面要改狀態都找它們（ADR 0009） |
| 劇情管理者 | `Story` | 讀進全部事件和說話者，依觸發方式找事件 |
| 隊伍 | `Party` | 主角與同伴；目前同伴記在旗標 `party_ally` |
| 日曆 | `WorldClock` | 遊戲內第幾天；移動和休息花天數（還沒接上） |
| 存檔 | `SaveSystem` | 把遊戲狀態寫進 `user://saves/`、讀回來 |
| 畫面規格 | `Screen` | 內部畫布 960×540、每格 48 像素、角色 64×96（ADR 0010、0013） |
| 美術入口 | `ArtLibrary` | 場景向它要角色走路圖、背景、頭像；有正式圖用正式圖，沒有就用佔位圖（ADR 0010） |
| 走路圖 | sprite sheet | 一個角色一張 PNG：四列是下、左、右、上，每列是站立和走路幀 |
| 劇本 | story script | `story/*.txt`，劇情的正本；用 `tools/story/story_to_json.gd` 轉成 `data/events/`（ADR 0011） |
| 燭司 | — | 主角原本所屬的暗衛機構（世襲；以明代錦衣衛為藍本的架空機構）。名稱暫定，可改 |
| 燭司使 | — | 燭司的首領，主角失憶前的身分 |
| 火長 | — | 燭司的小頭目（唐代軍制「十人為火」），沈鐸的官銜 |
| 海寇 | `wokou_*` | 沿海劫掠的賊寇；程式 id 沿用舊名 |
| 明州／餘杭／翁山 | — | 第一版結尾提到的地名（借唐代地名，分別約當寧波、杭州、舟山） |
| 光影層 | `TownLighting` | 漁港的整體色調、燈籠與窗戶的光、近景霧、海鳥與火星（ADR 0012）；數值在 `data/art/lighting.json` |
| 立繪 | bust | 對話時放在對話框左上方的大張半身像，`assets/busts/<角色 id>.png`（ADR 0013） |
| 插圖 | CG | 整個畫面的劇情插圖，`assets/cg/`；開場的漁港全景是第一張 |
