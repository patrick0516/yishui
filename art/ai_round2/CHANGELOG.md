# art/ai_round2 CHANGELOG（美術決策與待辦，給程式組看）

## 2026-12-22 全盛正裝改得更有身分感（等審）

- 第 6 批的 `hero_prime` 和白沙澳版一樣是深藍，金線也看不出來，玩家分不出「這是全盛的天下第一」。改了四處：
  - 袍色改深緋（唐制高階官服色）。
  - 金線團紋放大成 5 px 的金色菱形團花，中心亮金，散在袍身和下擺。
  - 蹀躞帶的金銙改亮金，加了幾點高光。
  - 加一件及膝黑披風，金邊下擺；背面加燭司的金色燭火紋。側視時披風的開合跟著步幅變：走路會擺，出招時張得更開。正視只在肩側露邊，背視蓋住後背。
- 夜行裝 `hero_night` 沒動。
- 動了的檔：`hero_prime.png`、`hero_prime_wide.png`，萬燈特寫 `fx_wandeng_closeup.png`（剪影多了披風）。`hero_prime.json`、格數、格號、招式特效都沒變。其他人物和特效重新產生後逐檔比對，一模一樣。
- 檢查：壞格 0；Godot 4.7.2 匯入 0 錯誤，118 個動畫全部載入。
- 對照：`out/people/batch6_prime_compare.png`，上排改前、下排改後，同一組格子（站、走四格、攻擊、兩招、背視）。`batch6_actions.png`、`batch6_anim.gif` 也換成新版。

## 2026-12-22 人物第 6 批：序章全盛裴照（燭司使／易水樓）與招式特效（等審）

- 序章要讓玩家操作裴照最強的時候。**招式名稱、數值都是暫定**，動作先做。設計書目前的序章只有燈市夢境，還沒有皇城篇，也還沒有這些招式的描述；燭司使、易水樓、封燈（09「封燈餘毒」）是照設定集做的。
- 兩套新外觀，身材比例和白沙澳版一樣（48×80，站高 64 px）：
  - `hero_prime`：燭司使兼易水樓樓主的正裝。黑幞頭、深色圓領袍（金線下擺、暗團花）、蹀躞帶（金銙、垂帶、小刀、火石袋）、環首橫刀。
  - `hero_night`：易水樓夜行裝。黑頭巾蒙面、交領短打、綁腿，刀斜背在背上。
  - 都有 idle、walk、attack、hit、down、battle_idle，正側背三向，格式和其他戰鬥角色一樣：`out/actors/hero_prime(.png/.json/_wide.png)`、`hero_night(...)`。
- 八個招式在 `_wide.png`，動畫名 `skill_<招>_<side|down|up>`，不帶方向的等於側視。`frames` 裡重複的格號是停拍，每秒 12 拍：

| 招式 | 動畫名 | 外觀 | 拍數（秒） | 打中（秒） | 說明 |
|---|---|---|---|---|---|
| 挑燈・連 | `skill_tiaodeng_lian` | 全盛 | 12（1.00） | 0.08、0.33、0.58 | 三記上挑，刀尖各帶一點燈芯火 |
| 剪燭・三式 | `skill_jianzhu_san` | 全盛 | 11（0.92） | 0.25、0.33、0.42 | 剪燭三連，三道橫線疊成「三」 |
| 燭照 | `skill_zhuzhao` | 全盛 | 11（0.92） | 0.33 | 直刺，刀尖點起一團燭火 |
| 無燈 | `skill_wudeng` | 全盛 | 9（0.75） | 0.33 | 身形化霧消失（空格），再從落點一刀 |
| 橫刀・斷江 | `skill_duanjiang` | 全盛 | 16（1.33） | 0.42、1.00 | 斷浪的金色加強版，第二刀把江水劈開 |
| 萬燈俱滅 | `skill_wandeng` | 全盛 | 18（1.50） | 0.67 | 大招：四周燈火齊亮，一刀橫過，萬燈齊滅 |
| 易水・寒 | `skill_yishui_han` | 夜行 | 8（0.67） | 0.17 | 寒風起，一刀霜白，白點飄落 |
| 易水・一去 | `skill_yishui_yiqu` | 夜行 | 10（0.83） | 0.42 | 一閃而過，人已在身後 |

- 特效都是獨立圖層，在 `out/fx/prime/`，只有全透明和不透明兩種像素，用法寫在 `out/fx/prime/prime_fx.json`：
  - 招式特效 `fx_<招>`：每列一個方向（側、正、背），每欄對應人物的一格，`animations` 的格號已經照人物停拍排好，和人物同拍播放。腳底對準人物腳底（一般 224×128，腳底 (112,119)；萬燈 320×176；一去 224×200）。背視 `depth: behind`，畫在人物後面。`contact_seconds` 是打中的時間。
  - 無燈、一去有位移，萬燈有場景燈的配合，寫在各自的 `note`。
  - `fx_wandeng_closeup`：萬燈俱滅的特寫橫幅，480×180、6 格，放在畫面中間、整數倍放大到畫面寬。人物是金邊黑剪影。
  - `fx_seal`（封燈）：招式被封時，頭上一盞小油燈的火搖晃、熄滅、冒煙，32×48、8 格。
  - `fx_fear`（恐懼）：敵人肩旁的發抖線和冷汗，48×48、4 格循環。抖動 ±1 px 和後退一步請程式做。
  - `fx_jianzhu_blade_smoke`、`fx_hengdao_blade_smoke`、`fx_hengdao_spray_smoke`：白沙澳殘招的灰煙版，形狀和第 5 批一樣、缺幾塊，大小、格號、腳底都照原本的。
- 第 5 批以前的人物圖、動作資料和 `out/fx/` 原檔重新產生後逐檔比對，跟分支上的一模一樣。
- 檢查：壞格 0（無燈、萬燈、一去的消失格和半透明格是故意的，不算）；Godot 4.7.2 匯入 0 錯誤，118 個動畫全部載入。
- 預覽：`out/people/batch6_actions.png`（服裝、八招三向、封燈、恐懼、特寫、灰煙版）、`batch6_anim.gif`（八招側視）。
- 產生方式：`people_prime.py`（姿勢、特效）、`people_heads4.py`（幞頭、蒙面頭）、`people_prime_sheets.py`（輸出），預覽圖用 `people_prime_skills.py`。

## 2026-12-22 房子的牆改成唐風民居（等審）

- HD-2D 試拍時看到白牆配深色木框像歐洲半木構屋。原因是山牆中段的水平枋和貫穿上下的中柱交成十字，加上屋簷下的深色博風板，從 25° 斜角看都變成斜線。
- 改了 `shop`（雜貨鋪）、`zheng` 和 `zheng_lit`（鄭家）、`zhou`（周嫂家）：
  - 山牆中段的枋拿掉，中柱只留在牆頂以上的三角山尖。
  - 雜貨鋪和鄭家拿掉博風板。
  - 四面都有石砌牆裙：雜貨鋪 0.82 m，鄭家原本就有 0.88 m，周嫂家 0.42 m（不蓋到孩子的塗鴉）。
  - 雜貨鋪的窗拿掉兩根橫條，改成直欞窗。
- 牆面：雜貨鋪、鄭家是白灰牆，周嫂家是黃泥牆。屋頂黛瓦和茅草沒動。檔名、大小、原點沒變，直接換檔。
- 陳老漢家（船板牆）、王婆家、祠堂（磚牆）沒有這種牆，沒改。網寮和村口牌坊的斜撐在架子和門柱上，不是房子的牆，也沒改。
- 對照圖：`assets/models/compare_tang_walls.png`，同一個 25° 斜角，上排改前、下排改後。

## 2026-12-22 人物第 5 批：裴照「剪燭」「橫刀・斷浪」與特效圖層（等審）

- `hero_wide.png` 後面加兩招，正側背三向：`skill_jianzhu_*`（6 格）、`skill_hengdao_*`（8 格）；不帶方向的 `skill_jianzhu`、`skill_hengdao` 等於側視。原有 33 格和動作資料逐格比對沒變。
- `frames` 裡重複的格號是停拍，不是錯誤：剪燭 10 拍（0.83 秒，第 0.333 秒打中）、斷浪 13 拍（1.08 秒，第 0.583 秒打中），每秒 12 拍。
- 剪燭：刀歸鞘、閉眼沉身、橫切一線、垂刀。照設計書 09「橫切的霜白細線，一閃即逝」。
- 橫刀・斷浪：雙手立刀、拖刀沉身、橫掃一大圈、壓刀。設計書 08 只有暫名和「4 格」，沒有招式描述，也還沒有招式資料；動作和浪形刀光是照招名設計的。
- 特效獨立在 `out/fx/`，圖裡沒有人物，只有全透明和不透明兩種像素。用法在 `out/fx/fx.json`：
  - `fx_jianzhu_blade`、`fx_hengdao_blade`、`fx_hengdao_spray`：160×112，腳底 (80,103)，和人物同腳底、同像素大小、同拍播放。`depth: behind`（背視）放在人物後面。
  - `fx_jianzhu_spark`（48×48）、`fx_hengdao_spark`（64×64）：火星，中心對準被打的人，從 `start_seconds` 開始播。`offset_from_feet` 只是側視、相距一步時的參考位置。
- 兵器斷成兩截的 `vfx_weapon_break` 沿用遊戲現有的圖，這批沒有重畫。
- `wu_san`（吳三）：鷂鷹刺青改成大的展翅剪影，右肩皮甲縮小讓手臂露出來。檔名、格數、動作資料沒變。
- 已決定：褚六保留藍灰；吳三背面攻擊錦衫遮手臂可以接受。
- 預覽：`out/people/batch5_actions.png`、`batch5_anim.gif`。

## 2026-12-22 人物第 4 批：弓手、吳三、褚六、馬平，沈鐸與叉手修正（已通過）

- 新增 `pirate_bow`、`wu_san`、`zhu_liu`、`ma_ping`：待機、走路在 `<id>.png`（48×80），攻擊、受傷、倒地在 `<id>_wide.png`（96×80）。`ma_ping` 多一段 `battle_idle`。格式和第 3 批相同。
- `xiaoqi`（沈鐸）重畫：硬翅官帽加銅火焰帽徽、鐵護肩、長袍、紅穗官刀；背面有暗紅火焰紋、紅中縫、銅扣。攻擊是拔刀橫斬、單手背在身後，受傷用刀格擋，倒地先單膝拄刀。檔名、格數、動作名都沒變，直接換檔。
- `pirate_fork`（叉手）：受傷和倒地閉眼；正面刺擊改成轉身、叉子斜向下刺。檔名和格數沒變。
- 吳三身高約 69 px，比手下高一截，刀扛在肩上，所以待機圖會高到第 3 列左右，頭上的名字或血條請往上讓。
- 弓手攻擊第 2 格拉滿、第 3 格放箭；箭放出去後圖上就沒有箭，飛行的箭由程式畫。
- 裴照、刀手和六位村民的圖逐檔比對，完全沒變。
- 預覽：`out/models/preview_cast.png`（17 人同場）、`out/people/batch4_actions.png`、`batch4_anim.gif`。`batch3_actions.png` 裡的沈鐸和叉手是舊版。

## 2026-12-22 人物第 3 批：裴照動作、村民、海寇、沈鐸（已通過）

- 圖在 `out/actors/`。`<id>.png` 是 48×80 格；`<id>_wide.png` 是 96×80 格，腳底中心在 (48,79)，給攻擊、受傷、倒地、持刀待機用。JSON 每段動作自己寫明用哪張圖，寫法和遊戲現有的 `image` 欄位相同。
- 裴照：第 2 批的 0–23 格一格都沒動，新增 `carry_idle`、`carry_walk`（三向）、`kneel`（側、正），寬圖有 `attack`、`hit`、`down`、`battle_idle`（三向）。
- 村民待機和走路三向：`zhou_sao`、`old_wang`、`he_siniang`、`a_you`、`peddler`、`stranger`。斗笠人多一段 `squat_side`（蹲著看紙條）。
- 敵人待機、走路、攻擊、受傷、倒地三向：`pirate_blade`、`pirate_fork`、`xiaoqi`（多一段 `battle_idle`，平時刀在鞘裡）。
- 動作名後面加 `_side`、`_down`、`_up`；沒加的等於側面。`fall` 等於 `down`。側面只畫朝右，朝左用鏡射。
- 預覽：`out/models/preview_cast.png`（25 度同場）、`out/people/batch3_actions.png`（動作一覽）、`batch3_anim.gif`。
- 已決定：扛筐取代扛人；鄭大郎不畫；火長就是沈鐸；鹽販和斗笠人刻意相似，保留。
- 重出圖請跑 `people_sheets.py`；單跑 `people_anim.py` 會把裴照的新動作蓋掉。

## 2026-12-22 HD-2D 第四批：地面貼圖、礁石、村口牌樓、望潮石（已通過）

- 地面貼圖 14 張在 `assets/textures/ground/`，礁石 5 種、`tide_rock`、`village_gate` 在 `assets/models/`。用法、擺放座標在 `docs/art/3D場景素材紀錄.md`。
- 預覽 `preview_ground.png`、`preview_ground_close.png`、`preview_map.png`（全村更新，網寮已東移 1 格）。
- **網寮東移要注意**：旁邊的沙灘只剩 1 格寬，浮標堆若跟著移會堵住往望潮石的路。已決定補一欄沙灘 (x＝52、y＝9 到 15)，浮標堆照全村圖擺。
- 牌樓在地圖上要轉 90 度。望潮石不要旋轉，頂面 y＝4.30。海面和地形網格由原型那邊做。

## 2026-12-22 HD-2D 第三批：陳老漢家、周嫂家、王婆家、竹叢、樹、鄭家點燈版（已通過）

- 15 個新 glb 在 `assets/models/<id>/`，預覽 `preview_houses.png`、`preview_houses_close.png`、`preview_map.png`（全村照地圖格子擺）。清單與擺放注意在 `docs/art/3D場景素材紀錄.md`。
- 鄭家點燈：把 `zheng` 換成 `zheng_lit`，位置不變。前兩批的檔案都沒有改。
- 走到周嫂家屋後會被屋頂擋住，需要跟榕樹一樣做半透明。
- 祠堂正前方的南側邊界用矮灌木，不要用高竹。

## 2026-12-22 HD-2D 第二批：祠堂、鄭家、網寮、碼頭棧橋、兩艘漁船、燈柱、小物（已通過）

- 32 個 glb 在 `assets/models/<id>/`，同場預覽 `assets/models/preview_harbor.png`、`preview_harbor_close.png`。清單、擺放高度、注意事項在 `docs/art/3D場景素材紀錄.md`。
- 鏡頭固定轉 25 度、俯視 35 度。海面高度請放 y＝−0.75。
- 第一批四件重新匯出：修正方木條和圓管的面內外翻轉，造型尺寸不變，請換新檔。
- 榕樹遮人時的半透明由程式處理。地面和海面這批沒做。

## 2026-12-22 改做 HD-2D：村中心四件 3D 素材（已通過）

- 像素人物放進 3D 場景。`assets/models/` 有 `shop`、`banyan`、`well`、`shop_stall` 的 glb 和預覽圖，規格、工具與試跑紀錄在 `docs/art/3D場景素材紀錄.md`。
- 前一則「立體房子樣板」（2D 斜俯視）停止，不再往下做。人物第 1、2 批照用。

## 2026-12-22 立體房子樣板：雜貨鋪一棟（等確認角度，其他房子先不畫）

- 斜俯視：正面平行畫面，深度往右上退（每棟固定 46 px 右、54 px 上），看得到屋頂、正面、右側山牆。光從左上，山牆在暗面。
- `out/houses/shop.png`、`shop_roof.png`、`shop_wall.png`：同一張畫布 288×195，沿用 `<id>_roof`／`<id>_wall` 分層和原本 9×4 格占地，不用改程式就能換。實測走到屋後會被屋頂蓋住並半透明。
- `shop_shadow.png`：投在地上的影子，獨立一層（畫布往右多 60 px）。**遊戲目前不會讀這張**，要接才會出現。
- 目前的腳下陰影是照整張圖寬畫的，右邊側牆底下那塊三角形空地也會有一條淡影，接影子時一起處理。
- `shop_ingame_front/behind/side.png`：0.31.0 暫存副本實拍，人物用第 2 批新圖，站位為拍照用。
- 程式：`house3d.py`（角度的數字都在檔頭，其他房子共用）。

## 2026-12-22 人物重畫第 2 批：裴照、阿蘭嫂、陳老漢、小六的待機與走路（等審，先不要接進遊戲）

- `out/actors/<id>.png` + `.json`：格子 48×80、一排 8 格、共 3 排。`idle_side`、`idle_down`、`idle_up`、`walk_side`、`walk_down`、`walk_up` 各 4 格（待機每秒 3 格、走路每秒 8 格）。側面只畫朝右，朝左翻轉（ADR 0014）。
- 這份 json **只有待機和走路**。舊圖的 `carry_walk`、`battle_idle`、`attack`、`kneel` 等動作還沒重畫，直接蓋掉舊檔會讓那些動作消失，接圖前要先決定怎麼並存。
- 第 1 批修正：陳老漢改成裹頭布（包住髮髻、額前打結、布尾垂在側邊）；小六重心放一腳、手插腰、另一手拿哨子；裴照衣服改手排像素，臉和身高不變。
- 裴照的刀改成固定掛左腰：正面、背面、側面的刀鞘位置一致。
- 陳老漢左腳瘸：左腳落地那格身體往下沉 1 px，竹篙跟著左腳一起往前。
- 圖：`batch2_anim.gif`（六組動作循環）、`batch2_stand.png`、`batch2_walk.png`、`batch2_ingame.png`（0.31.0 暫存副本實拍，站位為拍照用）。
- 程式：`people_anim.py`（姿勢）、`people_brush.py`（畫法）、`people_heads.py`（頭）。

## 2026-12-22 人物重畫第 1 批：阿蘭嫂、陳老漢、小六正面站姿（等審，先不要接進遊戲）

- `out/people/<id>.png`，格子 48×80，腳底貼齊格子最下一列、左右置中：`hero`（已確認）、`fisher_wife` 高 64、`old_fisher` 高 60（駝背；竹篙另算）、`lookout` 高 53。
- 目前只有正面站姿一格，四方向待機與走路是第 2 批。
- `batch1_ingame.png` 是把四張圖放進 0.31.0（f8849fe）的暫存副本，在新地圖拍的遊戲畫面；為了拍照把人都排到村中心，不是劇情站位。
- 程式接圖時：`sprites.json` 的 `town_actor_scale` 改 1、這幾個角色加 `frame_size: [48, 80]`。還沒重畫的人物仍是 64×96，縮放需要能依角色分開設定。

## 2026-12-21 村中心樣板第 2 版：裴照 64 px、氣根榕樹、整塊地面（等確認比例，人物先不批量）

- 主角改名**裴照**。站高 64 px（畫面 11.9%），約 3.3 頭身；兩款參考遊戲的量測數字和截圖來源在 `docs/art/風格樣板.md`。
- 大榕樹重畫（成簾氣根、落地成柱，氣根獨立一層可擺動）；遠景改雜木林；地面整塊畫、石板逐塊完整；擺件一件只出現一次。
- `out/style/` 第 1 版的舊素材（方格地面、松樹、灌木、漁網架等）已移除，`layout.json` 改成樣板畫面座標。
- **要先決定**：文件 11 的房子占地寬和門高 96 px 互相衝突，見風格樣板第五節。

## 2026-12-21 場景風格樣板：白沙澳大榕樹 960×540（等確認，先不要接進遊戲）

- 規格與 Godot 效果清單：`docs/art/風格樣板.md`；合成圖 `out/style/scene_dusk.png`、`scene_dawn.png`（不是實機截圖）。
- 新素材都在 `out/style/`，60 色固定色盤，擺放座標 `layout.json`。沒有覆蓋任何舊素材。
- 確認前不擴到其他場景；第三輪其餘重畫（立繪、表情、插圖、房子）暫停。

## 2026-12-21 第三輪・第 6 批：照 PR #30 回饋重做 7 棟房子＋全部物件＋網架＋戰鬥障礙物

**對應程式組「第三輪第 1 批放進遊戲後」的表**
| 問題 | 這批怎麼處理 |
| --- | --- |
| 房子和人比例不對、門比人矮 | 遊戲把房子縮到占地寬，所以不能整張放大；改成「屋簷以下的牆面單獨拉高」（`scene_finish.py` 的 `WALL_STRETCH` 1.6，商店 2.2、陳家 2.0、網寮 2.2、周家 1.4），每棟門高約為人（96px 格裡約 86px）的 1.3 倍。比對圖 `art/ai_round2/preview/buildings_scale.png`。若程式之後願意讓房子超出占地往上畫，也可以改回原比例再整體放大。 |
| 房子筆觸細碎、沒有深色外框 | 外圈 1px 墨色描邊＋最外一圈像素壓暗（`inner_rim`），色盤同人物。試過再減色（中位切割＋眾數濾波）反而髒，沒採用。 |
| 房子底下沒有接地陰影 | 牆腳 4 列柔和陰影，畫在 wall 圖裡（整張圖也有）。 |
| 屋頂是明清燕尾翹簷 | FLUX 重生（`scene_gen2.py` 的 `b2_`）：平屋脊、兩端鴟尾、厚柱、門高約房高一半。FLUX 還是會把簷角往上捲一點，已挑捲得最少的；網寮是草頂。 |
| 網架像晾布 | 重生後 FLUX 仍畫成布，所以把布的部分換成看得穿的菱形網眼（褐綠網線、網眼透明），網下緣綁軟木浮子（`meshify`）。 |
| 祠堂底座碎石陰影 | 新祠堂連石台與台階一起保留，地上的沙地與陰影清掉。 |
| 陳老漢長白鬍子 | 重生為短白鬍（`u2_old_fisher` 7412）。FLUX 一直不肯畫「只有鬍渣」，這張是最短的。 |
| 斗笠沒壓到鼻樑 | 兩輪 FLUX 都不肯把臉遮住，還在試「低頭讓帽沿遮住眼睛」的版本（`u4_stranger`），下一批交。 |
| 地面、樹、石頭 | 地面第 2、4 批已交；樹 `sprites/props/tree.png` 這批換成 FLUX 版；石頭在 `tiles/rock.png`。 |
| 戰鬥地圖物件 | 新增 `sprites/props/battle_net_rack.png`、`battle_basket_pile.png`、`battle_tether_post.png`、`battle_fallen_post.png`、`battle_lamp_post.png`，以及船板 `tiles/deck.png`。`battle_board_painter.gd` 目前是程式畫，需要程式加個讀圖的掛勾（建議同 `prop_image` 底部置中）。 |

**交付**
- `sprites/buildings/<id>.png` ×7、`buildings/<名>_roof.png`／`_wall.png` ×7（屋簷切線改成自動偵測）。
- `sprites/props/<物件 id>.png`：地圖上全部 46 個物件都有圖了（含 tree、salt_crates、broken_boat、chen_* 室內物件、翻魚乾 32×64 兩張）。燈柱類改成照高度縮（約 150px），不再被寬度撐到快 300px。
- `buildings/<名>.png` 場景大件：燈柱三態、引潮燈兩態、榕樹、漁船兩艘、村口牌坊、潮汐岩、海寇船兩艘、走私大船、小島、倒樹、網架、魚架、舢舨等。
- `tiles/dock_stone.png` 調柔（石面只用三個中間色）。
- `busts/old_fisher.png`、`portraits/old_fisher.png` 換新。

**Godot 實測**：港口四處截圖 `art/ai_round2/preview/harbor_b6_*.png`；測試 111 項仍只有 hero.json 排法那 1 項（第 1 批說明過）。
**已知**：fish_rack_empty 的 FLUX 圖還是掛著魚；海寇船 b 的帆有一角斷開；村口牌坊中間是一塊白布匾。

## 2026-12-21 第三輪・第 5 批：戰鬥與選單介面皮膚

**交付（路徑同 `assets/`）**
- `ui/panel_menu.png`（卷軸邊框，九宮格 96）、`ui/bark_bubble.png`（24）、`ui/battle_panel.png`（48）、`ui/battle_timeline.png`、`ui/skill_card.png`。
- `ui/battle_face_player/enemy/boss.png`（36 頭像框）、`ui/faces/<id>.png`（32，從角色圖頭部裁出，給行動順序列用）。
- `ui/digits.png`（192×48：16 個字 `0123456789+-暴擋閃失` × 白／暗金／霜藍 3 列）、`ui/digits_crit.png`（256×60）。美術清單寫 144 寬，但程式的 `DIGIT_ORDER` 有 16 個字，所以照程式做 16 格。
- `ui/battle_title_harbor_raid.png`、`ui/battle_title_xiaoqi_fight.png`（480×96 墨跡底＋毛筆感字）、`ui/battle_victory.png`、`ui/battle_defeat.png`、`ui/title_logo.png`。
- `ui/battle/`：游標（4 格）、路徑頭尾直彎、移動／攻擊／範圍／威脅覆蓋格、面向箭頭、腳下圈（我方／敵方／行動中）、血條底與三色條、氣格（空／滿／燭）、「敵人範圍 Tab」按鈕（開／關）。
- `icons/skills/<20 招>.png`（32，墨圓＋依兵器配色的外圈＋招式圖案）、`icons/actions/{item,guard,meditate,wait}.png`（24）。
- 地磚：rock、hill 改用更小的縮放，一塊石頭能完整落在一格裡，不再被格線切成方塊。

**做法**：介面全部程式畫（`ui.py`），字用遊戲本身的 Fusion Pixel 12px（OFL）。毛筆字是把像素字放大、模糊、加雜訊與墨邊仿出來的，不是真的書法；正式版若要真書法字，需要另外的書法字型或手寫。
**Godot 實測**：預設戰鬥截圖 `art/ai_round2/preview/battle_ingame.png`，面板、順序列頭像、血／內力／氣條、敵人範圍按鈕都有吃到新圖。

## 2026-12-21 第三輪・第 4 批：戰鬥特效 28 條＋狀態圖示 8 個＋地磚補完

**交付**
- `vfx/<id>.png`：一排動畫格（格數、格子大小照美術清單）：vfx_arrow vfx_block vfx_chayu vfx_crit vfx_dianzhang vfx_fanjiang_dash vfx_fanjiang_hit vfx_fanlang vfx_fire_arrow vfx_fire_tile vfx_heal vfx_hengsao vfx_hit vfx_jianzhu_cut vfx_jiebu vfx_jinyu_aura vfx_jinyu_hit vfx_knockback vfx_luandao vfx_retreat vfx_tiaodeng vfx_tuocha vfx_weapon_break vfx_xunye vfx_yandeng vfx_zhaodan vfx_zhumie_flame vfx_zhumie_slash。
- `icons/status/<id>.png`（16×16、墨色描邊）：bleed、broken_weapon、burn、exposed、guard、slow、stun、yandeng。
- `tiles/floor_wood.png`（木板 8px 一條、錯開接縫、木紋、釘頭）、`tiles/wall_inner.png`（灰泥牆）。
- 地面交界組重做：上一版交界太規則，遊戲測試 `test_blend_hides_grid_seam` 判定「草和泥路的交界還是一條直線」。改成兩層雜訊（幾 px 的起伏＋小凸塊），雜訊在格子邊界歸零，所以相鄰交界格一定接得上；再清掉孤立的小點。現在 111 項只剩 hero.json 排法那一項（見第 1 批）。

**做法**：特效用程式畫（`vfx.py`，4 倍超取樣再縮、限定特效色盤），因為特效要逐格連貫、對齊格子中心，AI 生圖做不到逐格一致。
**已知**：特效偏乾淨的向量感，沒有像素抖色；之後若要更「手繪」，可以再加一層顆粒與殘影。

## 2026-12-21 第三輪・第 3 批：看海遠景分層 9 張

**交付**：`backgrounds/layers/` 底下 sky_dawn、sky_day、sky_dusk、sky_night、sky_dawn2、far、mist、mist_thick、near（都是 960×540、左右接得上）。另外照美術清單舊檔名在 `backgrounds/` 放一份（sky_noon、sky_fog、far_sea、mist_thin、mist_thick、fg_bamboo…），程式現在讀的是 `layers/`。

**做法**：FLUX 生 1344×768 水墨感海景（每張 2 個 seed 挑 1，見 `picks.json`）→ `layers.py`：
- 天空：整張不透明，左右用「錯開半張的自身」交叉淡化做成可循環。FLUX 在天空圖裡也畫了遠山和海面，留著當底。
- far：只留比海面暗的陸塊（外島、山），天空與大半海面透明，透出天空層的海色。
- mist／mist_thick：用亮度當透明度，顏色統一霧白；濃霧版更不透明。
- near：只留深色前景（竹子、岸邊草）；SeaView 每層都會捲動，所以竹子移離邊界、圖兩端淡出，循環時不會切到竹子。
- 最後縮到 480×270、自適應色盤、再放大 2 倍，讓它和像素畫面同一個顆粒感。

**Godot 實測**：SeaView 白天／黃昏／夜／第二天霧四個時段截圖 `art/ai_round2/preview/seaview_ingame.png`。
**已知**：far 是同一張給所有時段用，夜裡外島偏亮；建議程式依時段給 far 一點 modulate（夜 ×0.45、黃昏偏暖），或之後我再出夜用的 far_night。

## 2026-12-21 第三輪・第 2 批：地面圖塊 9 種＋5 張交界組＋沈鐸、吳三立繪

**交付**
- `tiles/<名>.png`（一排 4 格 32×32，四邊無縫）：grass、path、sand、dock_stone、water_shallow、water_deep、rock、hill、earth_wall。每張旁邊有 `<名>.json` 記來源。
- `tiles/<名>_edges.png`（128×128，4×4 位元組：左上 1、右上 2、左下 4、右下 8）：grass、path、sand、water_shallow、hill。凸角是圓的、帶不規則毛邊；淺水用浪花白邊，其他用 1px 暗邊。
- `tiles/water_shallow_frames.png`、`water_deep_frames.png`：4 幀水波（列 = 幀、欄 = 變化格）。遊戲目前用圖高當格子大小，所以動畫放另一張，**還沒接**。
- `busts/` + `portraits/`：xiaoqi（沈鐸，黑袍、胸前燭紋、短鬚）、wu_san（吳三，紅頭巾、貝殼耳環、鷹紋刺青）。
- floor_wood、wall_inner 的材質還在生，下一批補。

**做法（程式輔助，照老大說的「要有紋理變化，不能平塗」）**
- 底色和質感來自 FLUX 生的材質圖（`raw/t_<名>_s7501.png`）。FLUX 有幾張把材質畫成「一格有框的圖塊」（邊緣深、角落有草叢），所以只取中間（`tiles.py` 的 `CROP`）。
- 縮到 32px 會把細節平均掉，所以：先放大局部對比（`stretch`），再疊兩層平滑雜訊做深淺斑塊（`mottle`），色階改用「中位色往冷暗、往暖亮各 2–3 階」的 6 階加上材質本身的 2–3 個重點色（`ramp_palette`）。
- 最後逐格點上手繪小細節（`add_detail`，會跨邊繞回去所以不破接縫）：草叢、小花、枯草（grass）；小石、裂縫、車轍（path）；小石、貝殼、沙紋（sand）；水光、波紋（水）。
- 碼頭石板與夯土牆用程式排出石塊錯縫／夯土分層，表面再填 FLUX 材質＋雜訊。
- 沙與淺水的 FLUX 材質幾乎是白的，先把中位色移到遊戲裡看得清楚的顏色（`TARGET`）。
- 另外試了一版要求「滿版近拍」的 FLUX 材質（`t2_`），出來太像照片、顆粒太大，沒採用。

**Godot 實測**：港口截圖 `art/ai_round2/preview/tiles_ingame_1.png`、`_2.png`。

## 2026-12-21 第三輪・第 1 批：建築 7 棟＋道具（部分）＋角色修正＋4 張立繪

**交付（`art/delivery/` 底下，路徑同 `assets/`）**
- `sprites/buildings/<id>.png`：zheng、shop、shrine、chen、net_shed、zhou、wang。FLUX 生圖→去背、去地面與投影→縮到占地寬（格數×32）→貼共用色盤→描邊→2 列接地陰影。底部已切齊（遊戲是底部對齊）。
- `buildings/<名>_roof.png / _wall.png`：同一張圖在屋簷處切兩半（給「主角走到屋後屋頂變半透明」）。另有 well、net_rack_a/b、fish_rack_full/empty。
- `sprites/props/`：well、shop_stall、net_rack_1/2/3、fish_rack_zheng、oar_zheng（其餘道具 FLUX 還在生，下一批補）。
- `sprites/actors/`：19 個角色全部重出，並新增 `<id>_wide.png`（倒地 96×64）。
- `busts/` + `portraits/`：fisher_wife（阿蘭嫂）、old_fisher（陳老漢）、lookout（小六）、stranger（斗笠人）。沈鐸、吳三生圖中。

**角色修正（對應程式組的 7 點回饋）**
1. 正／背面走路：加擺臂（手往前後擺、手掌左右位移）、抬腿 5px、袍擺跟著抬腿那側掀起、身體左右晃；待機改 4 格（正、側都是）。
2. 平塗：每個材質自動做 3–4 階（亮邊、中間調、暗邊、暗面），臉加上眼瞼、瞳孔、眼白反光、頰側陰影、鼻側、下唇陰影。
3. 黑衣三人：沈鐸＝黑衣＋燭紅腰帶與下擺滾邊、硬腳幞頭；褚六＝深藍上衣、黑褲、霜白綁腿、歪幞頭、長棍；馬平＝黑衣外罩棕色鐵釘皮甲、灰色大鬍子（不再整張臉黑掉）。黑色本身也提亮成帶藍的深灰。
4. 倒地：`down`／`fall` 改成 json 的寬格寫法（`<id>_wide.png`、96×64、3 格、loop false、pivot 48,60），最後一格頭朝右整個躺平、武器掉在旁邊；拿掉 100 秒補格。原本 64×96 的站姿倒地改名 `down_stand` 保留。
5. 主角腰帶改成和立繪一樣的三股麻繩＋繩結垂尾。
6. 三叉、弓等出招格：自動往內移，保證不碰格子邊。
7. 其他角色立繪：見上（4 人完成）。

**Godot 4.7.2 實測（tang/27-hint-and-wide-frames，臨時工作樹，不 commit 程式）**
- 港口截圖：`art/ai_round2/preview/harbor_ingame_1.png`、`_2.png`（建築、道具、新角色都在）。
- 測試 111 項，1 項失敗：`test_anim_frames_follow_json` 仍寫死第一批 hero.json 的排法（待機 2 格、走路在第 8 格）；這次待機改 4 格，排法跟著變。請程式組更新測試或改讀 json。`test_wide_frame_animation` 通過。

**決策**
- 建築、道具、立繪、地面材質、遠景都改 FLUX（照老大指示），像素化與調色由 `pixelize.py`／`scene_finish.py` 統一處理；生圖參數逐張記在 `generation_log.txt`。為了趕進度，道具、地磚改成每樣只生 1 張（seed 7201／7301／7501），不滿意再補生。
- 挑選結果記在 `picks.json`（含手動擦除殘影的框）。

**已知弱點**
- 網架（net_rack）FLUX 畫得像晾布／獸皮；fish_rack_empty 仍掛了魚。之後補生。
- 廟（shrine）底座兩側還有一點石塊碎影。
- 陳老漢立繪是長白鬍子，劇本寫短灰鬍渣；斗笠人立繪斗笠沒壓到鼻樑。之後可重生。
- 立繪頭像保留羊皮紙底色當卡片（主角那張同樣做法）。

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

## 第 7 批：NPC 半身像與馬

- `busts/` + `portraits/`：斗笠人 `stranger` 換成低頭、帽緣遮眼的版本；新增 `zhu_liu`、`ma_ping`、`he_siniang`、`a_you`、`old_wang`、`zhou_sao` 六張（FLUX 產生，裁切後用 `defringe.py` 清掉頭髮邊的米色背景殘邊）。
  - 已知問題：`zhu_liu` 衣服是盤扣立領，偏清式，之後重跑成唐式公服。
- `sprites/actors/horse_{brown,black,grey}.png/.json`：96×96 格，程式繪製的像素馬（紅鞍布、轡頭、鬃毛、尾巴；黑馬有白襪）。
  - 動畫：`walk_side/down/up` 各 4 格、`idle_*` 2 格、`snort` 2 格，另有 `walk`/`idle` 別名；pivot (48, 92)。
  - 背高約為主角身高的 0.75 倍。正面和背面比較簡略。

## 第 8 批：道具圖示、騎馬、貓頭像、持刀待機

- `icons/items/<id>.png`：20 個道具圖示，32×32 透明背景。FLUX 生成後去白底，再用 `unshadow()` 從透明區往內吃掉灰色接地陰影；白玉、海寇刀本身是灰白色，跳過這一步。
  - 細長物件（漁叉、三叉、弓）降低 alpha 門檻，避免桿子或弓弦縮到消失。
- `sprites/actors/{xiaoqi,zhu_liu,ma_ping}_ride.png/.json`：騎馬圖，格子 96×128，因為人坐在馬上會比 96 高。
  - 動畫：`ride_side/down/up` 各 4 格、`ride_idle_*` 各 2 格，另有 `ride`/`ride_idle` 別名；pivot (48, 124) 在馬蹄。
  - 每格依紅鞍布自動對位，人會跟著馬上下晃。沈鐸騎黑馬、褚六騎棕馬、馬平騎灰馬。
- `portraits/cat.png`：花奴頭像 128×128，右耳缺角是手補的。
- `sprites/actors/hero_blade_sheet_64x96.png`：持刀待機 4 格，由 `hero.json` 的 `blade_idle` 匯出。遊戲目前讀的是 json 裡的 `blade_idle`，這張是照清單給的獨立檔。

## 第 9 批：表情立繪 23 張

- `busts/<id>_<expr>.png`（512×768）：照清單「同一張底圖只改臉」。`expr.py` 用 FLUX inpaint 只重畫手動框出的臉部橢圓，再羽化貼回原圖，保留原本的去背。
  - 溫和的表情用 denoise 0.62，強烈的表情用 0.78。
  - 表情是照劇本實際用到的（`表情：X＝Y`），每人補到清單規定的數量：
    - hero：pain、faint_smile、cold、calm、frown
    - fisher_wife：holding_back、smile、calm、worried
    - old_fisher：stern、shaken、gentle、calm
    - lookout：scared、excited、admiring、stubborn
    - xiaoqi：shocked、suspicious、menacing、calm
    - stranger：calm
    - wu_san：sneer
  - `stranger_calm` 直接用底圖：重繪版多出耳環，眼睛也露出來，不符合「斗笠壓到鼻樑」的設定。
  - 已知問題：主角、阿蘭嫂、陳老漢、沈鐸的變化比較含蓄，側臉能表現的幅度有限；重繪後的臉比底圖略柔。小六和吳三的差別最明顯。

## 第 10 批：劇情插圖 34 張

- `cg/<name>.png`，960×540 不透明。FLUX 以 1344×768 生成，縮到 480×270、量化成 48 色，再用最近鄰放大 2 倍。
  - 新增 `unbar()`：FLUX 有時會自己畫電影式的上下黑條（7 張有，26–38 px），先裁掉再補回 16:9 的比例。
- 內容：
  - 序章 6 張；
  - 第一幕 2 張、花奴特寫 2 張；
  - 第三幕 4 張、第四幕 4 張、第五幕 3 張；
  - 第六幕騎馬 1 張；
  - 結局 9 張；
  - P2 夢中剪影 3 張 `silhouette_{shoulders,father,hand}`。
- 已知偏差，之後可以重跑：
  - `act6_riders` 畫了 4 騎，劇本是 3 騎；
  - `act4_boat_hits_lamp` 沒畫出撞擊的瞬間；
  - `end_lamp_lookback` 的燈柱偏現代；
  - `prologue_2_shoulders` 的斗笠戴在孩子頭上；
  - `silhouette_hand` 的衣服偏現代。
- Godot 檢查（tang/27 的 worktree，把第 7–10 批的圖放進 assets）：111 項測試，2 項失敗，都是測試寫死了舊狀態，不是圖壞掉：
  - `test_anim_frames_follow_json` 寫死舊版 hero.json，第 1 批後就已知；
  - `test_bust_falls_back_from_face` 假設「hero 沒有痛苦表情圖」，現在 `busts/hero_pain.png` 已經存在。程式那邊把測試換成一個不存在的表情就好。

## 第 11 批：籬笆 4 段與回饋重做

- `buildings/fence_{1,2,3,4}.png`：照清單改成 32×64，底部對齊。
  - 之前 `fence_2` 指到一個沒生成過的 seed，所以和 fence_1 是同一張。現在重新生成：2、3 用 seed 7302/7303，4 是「少兩根竹子的缺口段」。
  - 新增 `unhole()`：封閉框裡的白底，從圖片邊緣灌的去背碰不到，另外清掉。
- `buildings/fish_rack_empty.png`：FLUX 怎麼寫「沒有魚」都會畫魚，所以把 seed 7221 兩柱之間、橫桿以下手動塗白再去背，只留橫桿上的鉤子。這次修改記在 generation_log。
- `buildings/pirate_boat_b.png`：重跑成完整的補丁方帆，修掉帆角破洞。
- `buildings/village_gate.png`：白布匾換成釘在橫梁下的深色木牌。新版橫梁兩端還是略微上翹，有一點鳥居感。
- `busts/zhu_liu.png`、`portraits/zhu_liu.png`：重跑成黑幞頭、黑色唐式袍，沒有盤扣。領口是交領，不是圓領，比之前的清式立領接近設定。

## 第 12 批：清單剩下的兩項

- `backgrounds/fg_net.png`（另存一份 `backgrounds/layers/near_net.png`）：看海畫面的第二種近景框，漁網和浮子從左上垂下，960×540 透明底，左右可以循環。
  - 處理方式和竹葉框相同，只留深色像素。FLUX 在網子下面多畫了礁石和山，所以這張只保留畫面上半部，往下漸隱。
- `buildings/tide_lantern_flame.png/.json`：引潮燈火焰 4 格，每格 32×48，動畫 `flicker`，6 fps。
  - 用亮燈那張當底，每格讓燈內最亮的核心位置和亮度各自小幅變化（`lantern_flame.py`）。
- 對照清單檔名後的狀態：清單裡提到的檔案都已交付。下面這幾個只是命名不同：
  - 清單的 `tiles/dirt`、`pier`、`floor`、`stone_path` 對應遊戲用的 `tiles/path`、`dock_stone`、`floor_wood`、`dock_stone`；
  - 清單的 `icons/<名>` 對應遊戲讀的 `icons/items/<id>`。
- `backgrounds/harbor.png` 整張地圖背景沒做。清單寫的是「如果做了」，遊戲目前用圖塊拼地圖。
