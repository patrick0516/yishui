# 架構決策紀錄（ADR）

每份 ADR 記一個架構決定：當時的背景、選了什麼、為什麼、代價是什麼。
狀態分成「提案中」「已接受」「已取代」。已接受的 ADR 不直接改寫，要改就寫一份新的 ADR 取代它。

| 編號 | 標題 | 狀態 |
| --- | --- | --- |
| [0001](0001-godot-4-gdscript.md) | 引擎用 Godot 4，程式語言用 GDScript | 已接受 |
| [0002](0002-battle-grid-separate-from-tilemap.md) | 戰鬥邏輯格與地圖畫面分離 | 已接受 |
| [0003](0003-turn-order-by-shenfa.md) | 行動順序依身法個別排序 | 已被 0017 取代 |
| [0004](0004-event-data-format.md) | 劇情事件與對話的資料格式（JSON） | 已接受 |
| [0005](0005-hit-and-damage.md) | 攻擊的命中與傷害：比例式減傷＋命中機率 | 已被 0017 取代 |
| [0006](0006-minimal-possession.md) | 最小版奪舍：限時步數與反噬 | 已接受（數值暫定） |
| [0007](0007-battle-data-and-story-branches.md) | 戰鬥資料檔、劇情分支旗標與有條件的選項 | 提案中 |
| [0008](0008-placeholder-art-pipeline.md) | 美術先用程式畫的佔位圖＋可替換的介面素材 | 提案中 |
| [0009](0009-three-layer-architecture.md) | 三層程式架構：畫面層、管理者層、資料層 | 提案中 |
| [0010](0010-resolution-and-art-slots.md) | 畫面 960×540、每格 32 像素，正式美術用固定位置與可調尺寸載入 | 提案中（格子與角色尺寸由 0013 取代） |
| [0011](0011-story-script-format.md) | 劇本格式：用文字寫劇情，工具轉成事件 JSON | 提案中 |
| [0012](0012-lighting-layer.md) | 光影與環境層：Godot 2D 光源、近景霧與環境小動畫 | 提案中 |
| [0013](0013-actor-64x96-and-48px-cells.md) | 角色 64×96、地圖格改 48 像素，接上第二輪唐風美術 | 提案中（地圖格由 0016 改回 32） |
| [0014](0014-side-view-animation-sheets.md) | 側面動畫圖：照桌機的 sheet 格式播待機與走路，朝左時翻轉 | 提案中 |
| [0015](0015-script-directions-and-triggers.md) | 劇本加上表情、演出、單句條件與三種新觸發（調查、回到本體、戰鬥勝利） | 提案中 |
| [0016](0016-area-maps-from-design.md) | 地圖照設計書的版面圖做成資料（data/maps），格子改回 32 像素 | 提案中 |
| [0017](0017-timeline-combat-rules.md) | 戰鬥改成時間軸，公式與數值照系統設計書放進 JSON（src/combat） | 提案中 |
| [0018](0018-staging-directions.md) | 劇本演出加上鏡頭、慢動作、人物動作、遠景與音效字幕 | 提案中 |
