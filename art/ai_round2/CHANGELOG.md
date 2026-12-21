# art/ai_round2 CHANGELOG（美術決策與待辦，給程式組看）

## 2026-12-21 主角修正 v2 + 17 角色像素圖

**交付**
- `art/delivery/concept/hero_sheet_open_v2.png`（與 `_2x`）：主角開場定裝 v2——成年臉、窄袖、圓領、灰布幞頭、褪色深青袍帶補丁鹽漬、麻繩腰帶、舊玉牌、布包環首刀、草鞋。
- `art/delivery/busts/hero.png`（512×768 去背）、`art/delivery/portraits/hero.png`（128×128）：配合 v2 的新立繪與頭像。
- `art/delivery/sprites/actors/<id>.png + .json`：hero、fisher_wife、old_fisher、lookout、stranger、peddler、xiaoqi、zhu_liu、ma_ping、wu_san、pirate_blade、pirate_blade_b（刀手第二配色）、pirate_fork、pirate_bow、he_siniang、a_you、old_wang、zhou_sao，加 cat（32×32）。放到遊戲的 `assets/sprites/actors/` 即可。

**決策（我自己定的，有意見再改）**
1. 角色像素圖改用程式分層繪製（`actors.py`），不用 FLUX：AI 生 64×96 小圖每格長得不一樣、無法連貫成動畫；程式畫的同一骨架保證每格一致，改服裝只改 `actor_specs.py` 一行。
2. 每張 json 同時有美術清單的全名（`idle_side/down/up`、`walk_side/down/up`、`battle_idle`、`attack`、`hit`、`down`、特殊動作）與現在遊戲用的 `idle`、`walk`（= side）。側面一律畫面向右，向左請鏡像。
3. 美術清單的「4 方向」改成 side / down / up 三組，左 = 右鏡像（與 PR #25 的讀法一致）。
4. 倒地 `down` 三格：踉蹌 → 跪 → 癱坐。64×96 的格子放不下橫躺的人，所以最後一格是癱坐；另有 `fall`（只一格，停在癱坐）給劇情的「倒地」。
   `down` 已標 `"loop": false`，但現在 `anim_frame_rect` 會循環播放，為此把最後一格重複到約 100 秒；建議程式組之後讀 `loop`、從動作開始時間算格數。
5. 斗笠人（stranger）不挑擔、拿竹杖、短蓑衣、胸前銅鏡反光；挑鹽擔的樣子歸 peddler（美術清單寫「鹽販，同一個人挑擔時」）。兩者同一頂斗笠，看得出是同一人。
6. 舞台動作對應（json 內 alias）：hero `draw_blade`→`blade_idle`、`sit`→`kneel`；old_fisher `limp`→跛行走路、`busy`/`sit`→補網；fisher_wife `busy`/`sit`→包紮坐姿；a_you `busy`→踢毽；cat `sit`、`hop_away`、`nuzzle`、`sleep`、`jump`。
7. 主角特殊動作：`carry_walk`/`carry_idle`（頂蛤蜊筐）、`blade_idle`、`skill_jianzhu`（6）、`skill_hengdao`（4）、`hang_lamp`、`catch_shuttle`、`kneel`。

**Godot 4.7.2 實測（tang/25-threat-zone，臨時工作樹，不 commit 程式）**
- 19 張圖全部載入、側面／戰鬥姿勢／鏡像正常（截圖 `art/delivery/sprites/actors_ingame_check.png`）。
- 內建測試 108 項中 3 項失敗，都是測試「寫死了舊狀態」，需要程式組更新測試：
  - `test_placeholder_used_when_no_art`、`test_round2_hero_art_is_wired`：預期陳老漢還沒有正式圖；現在有了。
  - `test_anim_frames_follow_json`：寫死舊 hero.json 的排法（待機 4 fps、走路 8 格在第 2 列、10 fps）；新 hero 走路是 4 格 8 fps。
  - 不放新圖時 108 項全過。

**已知弱點**
- 正面／背面手臂是直的，沒有擺臂幅度；之後可加。
- 戰鬥長兵器（三叉、弓）出招最遠一格會碰到格子邊。
- 主角 v2 定裝的幞頭仍有點像布帽；側面刀只露一截。
