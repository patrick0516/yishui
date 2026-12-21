# 美術清單：漁港開場

> 來源：《燈下歸》漁港開場設計書第 7 節（地圖場景組，2026-12-20）。這份是給桌機照著生圖的工作清單：**P0 先做**，每項保留用途、成品尺寸、張數或格數、提示詞要點、優先序和對應檔名。設計書的原文以設計書為準；這裡加上的只有「對應檔名」和交付方式。

## 交付方式

- 生好、修好的成品推到 `art/round2` 分支的 `art/delivery/` 底下，路徑照下表「對應檔名」（例如 `art/delivery/sprites/actors/fisher_wife.png`）。程式接進遊戲時放到 `assets/` 的同一個相對路徑。
- 原始大圖、提示詞、種子照舊記在 `art/ai_round2/generation_log.txt`（或新開的同類紀錄）。每張成品都要查得到是哪個模型生的（FLUX.1 dev，非商用授權）。
- 角色 id 和遊戲的 `data/speakers.json` 一致；新角色的 id 是這份清單新定的。

## 共用規格（設計書 7.1）

| 類別 | 成品尺寸 | 生圖尺寸（FLUX） | 規格 |
| --- | --- | --- | --- |
| 角色行走、戰鬥圖 | 每格 64×96，透明背景，腳底中心對齊格子底部中央 | 832×1216 定裝稿，一張畫正面、側面、背面 | 照定案混合流程：最近鄰縮到 64×96 → 限定全遊戲色盤（40 色）減色 → 手修輪廓、臉、手。頭身比約 1:4，頭約 22 像素高；外輪廓 1 像素深色線 |
| 立繪 | 512×768，透明背景，半身 | 832×1216 | 不像素化，保留繪畫感；同一角色所有表情用同一張底圖改臉（用圖片編輯或局部重繪），不要每張重生 |
| 對話頭像 | 128×128 | 從立繪裁切 | 沒有立繪的角色才另外生 |
| 地面圖塊 | 每格 32×32，**四邊可無縫拼接**；每種地面至少 4 個變化格 | 1024×1024 一整張材質，再切 32 格 | FLUX 提示要寫 seamless tileable，生成後用「位移一半再修接縫」檢查；地面之間的交界（沙與水、泥與草）各做一組 16 格的轉角組（Godot terrain 用） |
| 建築與大物件 | 依清單尺寸，**單獨去背**的 PNG | 1024×1024 單件、正面略俯視（3/4 視角）、純白背景 | 每件只畫一個物件；底部留一條 2 像素的地面接觸陰影；屋頂與牆分兩層輸出，方便主角走到屋後時屋頂變半透明 |
| 遠景分層 | 每層 960×540，橫向可循環（左右兩端接得上） | 1344×768 再縮 | 依遠到近分 4 層：天空、遠海與外島、中景霧、近景前景；天空做 5 個時段版本，其他層用光影層換色，不重畫 |
| 插圖（CG） | 960×540 | 1344×768 再縮 | 像素化程度比角色低一點（縮到 480×270 再整數倍放大回 960×540），保留氛圍 |
| 道具圖示 | 32×32，透明背景 | 1024×1024 單件 | 縮圖後必須在 32×32 認得出來，形狀要大、要簡單 |

**全遊戲色盤**：40 色，以墨青、霜白、褪金、海灰藍、漁網褐、燈火橙為骨幹，整體低彩度；敦煌壁畫的石青、石綠只當點綴。燭司公服的暗紅、海寇紅頭巾、引潮燈的橙是畫面上僅有的高彩度色，要留給它們。

### 角色動畫圖的檔案格式

沿用桌機 `sprite_build.py` 的格式（主角現在用的 `hero.png` + `hero.json`）：一張 PNG 放所有格，旁邊同名 `.json` 寫 `frame_width`、`frame_height`、`hframes`、`vframes`、`pivot`（腳底）和 `animations`。動畫名稱請用：

| 動畫名稱 | 內容 |
| --- | --- |
| `idle_down`、`idle_up`、`idle_side` | 待機（呼吸）2 格；`side` 只畫朝右，朝左程式會翻轉 |
| `walk_down`、`walk_up`、`walk_side` | 行走 4 格 |
| `battle_idle`、`attack`、`hit`、`down` | 戰鬥：只畫朝右；待機 2、攻擊 4、受擊 2、倒地 3 |
| 其他（例如 `hang_lamp`、`throw_shuttle`、`skill_jianzhu`） | 劇情與招式的特殊動作，名稱用英文小寫加底線，在 json 裡寫清楚格數與 fps |

目前主角的 `idle`、`walk`（只有側面）程式也認得；做好四方向後換成上面的名稱即可。

**一段動畫用不同的格子大小**（程式 PR #29 起支援）：例如真正躺平的倒地，可以畫成 96×64。在那一段動畫裡加：

```json
"down": {
  "image": "hero_wide.png",
  "frame_width": 96, "frame_height": 64,
  "frames": [0, 1, 2], "fps": 6, "loop": false,
  "pivot": {"x": 40, "y": 60}
}
```

- `image`：放在另一張圖（同一個資料夾）；不寫就是角色本身那張，這時可以用 `origin: [x, y]` 指定這一段從哪個像素開始排
- `frame_width`、`frame_height`：這一段每格多大
- `hframes`：一排幾格；不寫就排成一排
- `pivot`：腳底在這一段格子裡的位置；不寫放在底邊中間。程式把它對到一般格子的腳底
- 請畫成頭朝右（和側面圖一樣），朝左時程式翻
- `loop: false` 的動作程式從開始時間算，播完停在最後一格，不用再把最後一格重複墊長

## 共用提示詞開頭（設計書 7.2）

FLUX.1 dev 不吃負面提示詞，所以全部用正面寫法。每張圖都是「共用開頭 + 單件描述」。角色的單件描述以劇情組文件第 3 節的英文段為準，原文照貼；下面只補那份沒有的角色與物件。

```
[立繪] half-body character portrait for a Chinese wuxia RPG, fictional dynasty inspired by Tang dynasty clothing, refined painterly illustration, soft side light from the left, muted cool colors with low saturation, calm composition, plain warm parchment background, single character, facing three-quarter to the right,

[角色定裝] full-body character design sheet for a 2D pixel art RPG, Tang dynasty inspired fictional wuxia setting, front view, side view and back view of the same character side by side, standing neutral pose, clear readable silhouette, flat colors with simple two-tone shading, thick clean outline, plain white background, feet visible,

[地面圖塊] seamless tileable top-down texture for a 2D pixel art RPG, three-quarter overhead view, soft even daylight, muted low saturation colors, no objects, uniform detail across the whole image,

[建築與物件] single isolated object for a 2D pixel art RPG, Tang dynasty inspired Chinese coastal fishing village, three-quarter overhead view from the front, soft daylight from the upper left, muted low saturation colors, clean outline, plain white background, centered, whole object visible,

[遠景] wide 2D game background layer, Tang dynasty inspired Chinese coastal landscape, side view, soft atmospheric perspective, muted cool colors, painterly with simple shapes, empty foreground,

[插圖] cinematic 2D game illustration, Tang dynasty inspired fictional wuxia world, painterly pixel-friendly shapes, strong single light source, muted colors with one warm accent of lantern light,

[道具圖示] single game item icon, centered, bold simple shape, flat colors with one highlight, thick outline, plain white background,
```

## 插圖總表：遊戲已經在用的 22 張（2026-12-21 更新）

劇本（`story/`）已經寫好要在哪一句出現哪張插圖，下面每張都還缺圖。遊戲讀 `assets/cg/<檔名>.png`，交件放 `art/delivery/cg/<檔名>.png`，程式那邊搬進 `assets/`。缺圖時遊戲會顯示深色底和「缺插圖」提示。

**規格**（所有插圖相同）：

- 960×540 PNG，不透明。用 1344×768 生，縮到 960×540。
- 像素化比角色輕：先縮到 480×270，再用最近鄰放大回 960×540（設計書 7.1）。
- 畫面重點放中間偏上：下方約 150 像素會被對話框蓋住（對話框高 136、離底 12）。
- 會疊在一起連續出現的（例如序章四張、掛燈前後），色調要接得上。

| 檔名 | 第幾幕 | 在劇本哪裡出現 | 備註 |
| --- | --- | --- | --- |
| `prologue_1_lanterns` | 序、夢二 | 序章開頭（停 2 秒）；夢二一閃 | 孩子視角的燈海 |
| `prologue_2_shoulders` | 序、隱瞞結尾 | 「坐穩了」；小船上一閃 | 只看到幞頭後腦與肩膀 |
| `prologue_3_fire` | 序、一、四 | 「燭司拿人」；大郎的燈閃一下；掛燈時閃一下 | 會被當閃回用，0.5 秒也要看得懂 |
| `prologue_4_hand` | 序 | 「從今天起，你叫燼」 | 戴玉扳指的手 |
| `act1_wake` | 一 | 醒來第一個畫面（停 2 秒） | |
| `act1_patch` | 一 | 「床邊疊著一件深青袍子」（停 1.5 秒） | 袍子是褪色深青，袖口粗麻線補丁 |
| `cat_closeup_1` | 二 | 花奴蹭腿（停 1 秒） | 黃色眼睛 |
| `cat_closeup_2` | 二 | 「花奴盯著你，眼神不像貓」 | 眼睛轉成黑褐 |
| `act3_mirror` | 三 | 斗笠人收紙條（停 1 秒） | 貓的低視角 |
| `act3_blade` | 三 | 陳家床底 | |
| `act3_roof_boats` | 三 | 屋簷看外島（停 2 秒） | |
| `act3_interrogation` | 三 | 第一次回本體的閃回（1.5 秒） | 紅黑色調 |
| `act4_hang_lamp` | 四 | 掛燈，手在抖 | 前後會插一張 `prologue_3_fire` |
| `act4_lamp_sea` | 五 | 夜襲後燈落海（停 3 秒） | |
| `act5_bandage` | 五 | 灶邊包紮，整段對話都在這張上 | 很暗，只有灶火 |
| `act5_token` | 五 | 「令牌上刻著一個篆字：照」 | |
| `act5_underwater` | 五 | 夢二「活下去」 | 不要出現臉 |
| `act6_riders` | 六 | 第二天清晨霧中騎馬（停 2 秒） | 三人：沈鐸、褚六、馬平 |
| `end_jade` | 結尾 | 說實話、隱瞞兩條路的玉珮 | |
| `end_truth_fleet` | 結尾 | 說實話：船隊回港（停 2 秒） | |
| `end_hide_boat` | 結尾 | 隱瞞：夜裡小船，整段對話在這張上 | |
| `end_fight_caves` | 結尾 | 動手：翁山石窟 | |

**再加 9 張遠景**（2026-12-21，程式線把劇本 38 處演出做進遊戲時新增；規格同上。遊戲用「遠景」播：淡入、慢慢放大 6%、淡出，所以四邊留一點餘裕。缺圖時現在是黑底字卡）：

| 檔名 | 第幾幕 | 畫什麼 | 備註 |
| --- | --- | --- | --- |
| `prologue_lanterns_burn` | 序 | 燈市上方的燈籠一盞一盞燒起來，人群騷動 | 接在 `prologue_2_shoulders` 後面，色調從暖轉紅 |
| `prologue_water_reflect` | 序 | 燈火化成水面的反光 | 接著白閃進第一幕，偏冷 |
| `act4_birds` | 四 | 遠處海面，海鳥一起飛散 | 黃昏，竹哨一長一短 |
| `act4_boat_hits_lamp` | 五 | 吳三的船撞翻碼頭燈柱 | 夜，接在 `act4_lamp_sea` 前 |
| `end_lamp_lookback` | 結尾 | 碼頭盡頭的引潮燈下，主角回頭看一眼 | 三條結尾共用的收尾鏡頭；主角穿開場的深青補丁袍 |
| `end_hide_rope` | 結尾 | 小船上，陳老漢解下斷繩細看 | 夜，接 `end_hide_boat` |
| `end_fight_pack` | 結尾 | 黎明前的鄭家，小六偷偷收拾包袱 | 很暗 |
| `end_fight_knife` | 結尾 | 阿蘭嫂從牆上取下鄭海的魚刀，塞給小六 | 同一個房間 |
| `end_fight_lamp` | 結尾 | 阿蘭嫂在扶起的燈柱上點引潮燈，遠處一點綠燈離岸 | 黎明前 |

**持刀待機圖**：第四幕「握刀那一刻站姿整個改變」，遊戲會記旗標 `pose_hero = blade`。需要主角持刀待機的側面動畫（同 `hero_sheet_64x96` 的規格，待機 4 格），檔名 `hero_blade_sheet_64x96.png`；沒有圖之前用閃光代替。

**立繪的表情檔名**：劇本寫「表情：阿蘭嫂＝笑」時，遊戲找 `assets/busts/<人物id>_<英文>.png`（例如 `fisher_wife_smile.png`），中英對照在 repo 的 `data/art/expressions.json`：笑 smile、擔心 worried、生氣 angry、強忍 holding_back、平靜 calm、皺眉 frown、冷峻 cold、痛苦 pain、極淡的笑 faint_smile、興奮 excited、害怕 scared、崇拜 admiring、倔強 stubborn、嚴肅 stern、震動 shaken、溫和 gentle、狐疑 suspicious、震驚 shocked、殺氣 menacing、獰笑 sneer、不耐 impatient、驚 startled。用中文後綴（`fisher_wife_笑.png`）也讀得到。找不到表情圖時用 `<人物id>.png`。

**人物 id**（角色圖、頭像、立繪檔名都用這個；海寇是 pirate_blade 刀手、pirate_fork 叉手、pirate_bow 弓手）：hero（裴燼）、fisher_wife（阿蘭嫂）、old_fisher（陳老漢）、lookout（小六）、cat（花奴）、stranger（斗笠人）、peddler（鹽販，同一個人挑擔時）、xiaoqi（沈鐸）、zhu_liu（褚六）、ma_ping（馬平）、wu_san（吳三）、he_siniang（何四娘）、a_you（阿柚）、old_wang（王婆）、zhou_sao（周嫂）。

## 現況與這一批新增（2026-12-21，程式線 PR #18–#22）

### 遊戲裡已經是正式圖的

第三輪第 1 批（2794610，程式 PR #30 接上）之後：19 張角色動作圖（重畫，待機 4 格，倒地 96×64 躺平圖 `<人物id>_wide.png`）、7 棟房子 `assets/sprites/buildings/<id>.png` 和屋頂／牆分開的 `<id>_roof.png`、`<id>_wall.png`、部分物件（井、攤子、網架、魚架、槳）、hero／fisher_wife／old_fisher／lookout／stranger 的立繪和頭像、標題畫面背景 `assets/cg/harbor_dusk.png`。地面、樹、石頭、戰鬥地圖物件、特效、插圖、介面、其他人的立繪頭像還是程式畫的替代圖，清單照下面 P0–P2。

### 這一批程式已經接好、放進去就會換上的圖

放在 repo 的 `assets/` 底下（交付時照舊放 `art/delivery/` 的同一個相對路徑），用 Godot 打開專案匯入一次就會換掉程式畫的替代圖，不用改程式。

| 用在哪 | 路徑 | 尺寸 | 說明 |
| --- | --- | --- | --- |
| 遊戲選單、何四娘的店、翻魚乾的底框 | `ui/panel_menu.png` | 96×96，九宮格 | 四個角各 24×24 不拉伸，中間和四邊會拉長；深墨底、細金邊、四角唐草紋，半透明 92% |
| 村民頭上的冒泡框 | `ui/bark_bubble.png` | 24×24，九宮格 | 四邊各 6 像素不拉伸；米白紙色、1 像素墨線，尾巴程式另外畫 |
| 標題字 | `ui/title_logo.png` | 480×160，去背 | 書法「燈下歸」，褪金色，筆畫外圍 3 像素深墨描邊；畫面上放在 (240,40) |
| 翻魚乾小遊戲：還沒翻的魚 | `sprites/props/fish_flip_fresh.png` | 32×64，去背 | 頭朝上掛著的整條魚乾，魚肚白那一面 |
| 翻魚乾小遊戲：翻好的魚 | `sprites/props/fish_flip_dried.png` | 32×64，去背 | 同一條魚，曬過的金褐色那一面 |
| 背包和商店的道具圖示 | `icons/items/<物品 id>.png` | 32×32，去背 | 畫面上縮成 24×24 顯示；檔名用遊戲的物品 id（下表），取代上面 P1「道具圖示」那一節的英文名 |

道具圖示要的 20 個（物品 id → 名稱）：`broken_rope` 斷繩（回燈結）、`dried_fish` 魚乾、`zhao_token` 銅令牌（篆書「照」）、`family_jade` 家紋玉珮（燭火銜環）、`shen_tag` 沈鐸的銅腰牌、`bamboo_whistle` 竹哨、`jinchuang_yao` 金創藥、`tung_oil` 桐油、`hemp_cord` 麻繩、`lamp_oil` 燈油、`new_sandals` 新草鞋、`faded_charm` 褪色香囊、`rusty_trident` 銹魚叉、`drift_letter` 漂流瓶的信、`drawing_haisheng` 阿柚的畫、`song_baisha` 白沙澳漁歌（一張寫著歌詞的紙）、`pirate_saber` 海寇彎刀、`fishing_fork` 漁叉、`pirate_bow` 海寇短弓、`old_ring_blade` 舊環首橫刀。

### 這一批讓優先序變了的

- **何四娘、王婆、周嫂、阿柚**（P2 角色）：現在第一天走過她們身邊會冒泡、何四娘的店可以買賣、阿柚有支線，玩家會一直看到她們。四人目前都是同一個白衣村民的替代圖，建議提前到 P1，先做行走圖和頭像。
- **海寇刀手、叉手、弓手，吳三，燭司的褚六、馬平**：戰鬥裡也還是同一個白衣替代圖，看不出誰是誰。行走圖已在 P1 清單，建議跟在 P0 後面先做。

### 第三輪第 1 批放進遊戲後：還要修的地方（PR #30）

照影響大小排。遊戲截圖在專案資料夾 `yishui/screenshots/美術第三輪第1批/`。

| 問題 | 哪些圖 | 建議 |
| --- | --- | --- |
| 房子和人的比例不對：人站到門口頭快碰到屋簷，門比人矮 | 7 棟房子 | 房子整體放大約 1.4 倍，門高至少是人的 1.3 倍 |
| 房子筆觸比人物細碎、沒有深色外框，像兩套畫風 | 7 棟房子 | 降採樣後用人物同一個色盤減色，外輪廓加一圈深色 |
| 房子底下沒有接地陰影 | 7 棟房子 | 牆腳加 2 到 4 像素柔和陰影（畫在 wall 圖裡） |
| 屋頂是明清南方燕尾、高翹簷，不像唐代 | 7 棟房子 | 屋脊平、兩端鴟尾、簷口緩；漁村可用草頂或板瓦 |
| 網架像在晾布 | net_rack_1..3 | 看得到網眼、浮球、下垂弧度，偏褐綠 |
| 祠堂底座多一團碎石陰影 | shrine | 清掉 |
| 陳老漢立繪是長白鬍子，劇本是短灰白鬍渣 | busts/old_fisher | 改短鬍渣 |
| 斗笠沒壓到鼻樑 | busts/stranger | 壓低到鼻樑 |
| 地面、樹、石頭還是程式畫的，跟新房子放一起最突兀 | 地面圖塊、樹、石頭 | 下一批優先 |
| 戰鬥地圖物件（船、木箱、漁網堆）還是程式畫的 | 戰鬥一、二 | 跟村子物件同一批 |
| 躺平倒地圖倒在別人旁邊會蓋到隔壁腳下 | 會打架的人 | 可接受；要更乾淨就把人往中間收 8 像素 |

### 第二批接好的（PR #23）：地圖物件、戰鬥特效、狀態圖示、特殊動作

| 用在哪 | 路徑 | 尺寸 |
| --- | --- | --- |
| 建築（7 棟：zheng、shop、shrine、chen、net_shed、zhou、wang） | `sprites/buildings/<建築id>.png` | 寬度＝建築佔的格數×32，高度隨意（底邊對齊、屋頂可以高出去） |
| 樹 | `sprites/props/tree.png` | 原尺寸，底邊置中在那一格 |
| 地圖物件 | `sprites/props/<物件id>.png` | 原尺寸，底邊置中；物件 id 照地圖資料（例如 well、clam_basket、leaky_sampan、fish_rack_zheng、net_rack_1、shrine_lamp） |
| 修好的舢板 | `sprites/props/leaky_sampan_fixed.png` | 原尺寸 |
| 屋簷上的毽子 | `sprites/props/shuttlecock.png` | 約 16×16 |
| 草叢裡的三隻小貓 | `sprites/props/kitten_nest.png` | 約 32×24 |
| 主角扛蛤蜊筐 | 主角動畫圖 `sprites/actors/hero.png` 裡加 `carry_walk`、`carry_idle` 兩段動畫 | 64×96 |
| 戰鬥動作 | 每個角色動畫圖裡加 `battle_idle`、`attack`、`hit`、`down` | 64×96 |
| 戰鬥特效 28 組 | `vfx/<id>.png`，橫排精靈表、從左到右播、每秒 12 格 | 見下 |
| 狀態圖示 8 個 | `icons/status/<狀態id>.png` | 16×16 |

特效（id 尺寸×幀數）：`vfx_tiaodeng` 96×96×5格、`vfx_jianzhu_cut` 96×96×5格、`vfx_weapon_break` 48×48×6格、`vfx_yandeng` 64×96×5格、`vfx_jinyu_aura` 64×96×6格、`vfx_jinyu_hit` 96×96×6格、`vfx_zhumie_flame` 64×96×8格、`vfx_zhumie_slash` 144×96×8格、`vfx_fanlang` 72×72×4格、`vfx_luandao` 144×48×6格、`vfx_chayu` 96×48×4格、`vfx_tuocha` 96×48×4格、`vfx_arrow` 32×8×1格、`vfx_fire_arrow` 32×12×4格、`vfx_fire_tile` 48×48×6格、`vfx_fanjiang_dash` 64×32×5格、`vfx_fanjiang_hit` 96×64×6格、`vfx_xunye` 96×96×5格、`vfx_jiebu` 48×48×5格、`vfx_zhaodan` 144×48×5格、`vfx_dianzhang` 96×48×4格、`vfx_hengsao` 144×144×6格、`vfx_hit` 32×32×4格、`vfx_crit` 64×64×5格、`vfx_block` 48×48×4格、`vfx_knockback` 48×48×4格、`vfx_heal` 64×96×6格、`vfx_retreat` 64×64×6格。

狀態圖示 8 個：bleed 流血（血滴）、burn 燒傷（火苗）、exposed 破綻（裂開的盾）、slow 減速（腳鐐）、broken_weapon 斷兵（斷刀）、stun 眩暈（金星）、guard 守勢（盾）、yandeng 掩燈（半熄的燈）。

注意：如果做了整張地圖背景 `backgrounds/harbor.png`，背景裡不要畫毽子、小貓和舢板，這三樣會照劇情另外畫上去。

### 第三批接好的（PR #24）：戰鬥介面底圖、看海遠景分層、地面圖塊

| 用在哪 | 路徑 | 尺寸 |
| --- | --- | --- |
| 戰鬥面板底框 | `ui/battle_panel.png` | 九宮格，四邊 12 像素不拉伸（建議 48×48） |
| 戰鬥時間軸底框 | `ui/battle_timeline.png` | 九宮格，四邊 12 像素（畫面上拉成 560×44） |
| 時間軸小頭像 | `ui/faces/<人物id>.png` | 32×32；9 人：hero、old_fisher、pirate_blade、pirate_fork、pirate_bow、wu_san、xiaoqi、zhu_liu、ma_ping |
| 頭像框 | `ui/battle_face_player.png`、`battle_face_enemy.png`、`battle_face_boss.png` | 36×36（我方墨青、敵方朱、首領暗金） |
| 招式圖示 | `icons/skills/<招式id>.png` | 32×32；20 個：tiaodeng、jianzhu、jinyu、yandeng、zhumie、fanjiang、dianzhang、hengsao、chenggao、saotang、xunye、jiebu、zhaodan、fanlang、luandao、chayu、tuocha、fangjian、huojian、unarmed |
| 行動圖示 | `icons/actions/<item / guard / meditate / wait>.png` | 24×24 |
| 傷害數字 | `ui/digits.png` | 每字 12×16，一排 12 字 `0123456789+-暴擋閃失`（缺的字留空），三列：白、暗金、霜藍 → 整張 144×48 |
| 暴擊數字 | `ui/digits_crit.png` | 每字 16×20，同樣 12 字 × 3 列 → 192×60 |
| 開戰標題 | `ui/battle_title_harbor_raid.png`「白沙澳夜襲」、`ui/battle_title_xiaoqi_fight.png`「刀指燭司」 | 480×96，書法字、墨痕底 |
| 勝敗字 | `ui/battle_victory.png`「勝」、`ui/battle_defeat.png`「敗」 | 192×192，配墨點濺開 |
| 看海：天空 | `backgrounds/layers/sky_dawn.png`、`sky_day.png`、`sky_dusk.png`、`sky_night.png`、`sky_dawn2.png` | 960×540，左右接得上 |
| 看海：遠海與外島 | `backgrounds/layers/far.png` | 960×540，上半透明（露出天空） |
| 看海：海霧 | `backgrounds/layers/mist.png`（薄霧）、`mist_thick.png`（第二天清晨濃霧） | 960×540，透明底 |
| 看海：近景前景 | `backgrounds/layers/near.png` | 960×540，透明底（竹葉框或漁網框） |
| 地面圖塊 | `tiles/<名字>.png` | 一排 32×32 的變化格，每種至少 4 格（寬 128）、四邊無縫：grass、path、sand、dock_stone、water_shallow、water_deep、rock、hill、earth_wall；室內 floor_wood、wall_inner |

地面交界的轉角組（每種交界 16 格）程式還沒接，圖塊之間會看得到格子邊。

### 第四批接好的（PR #25）：地面交界、戰鬥游標、路徑箭頭、招式預覽卡

| 用在哪 | 路徑 | 尺寸 |
| --- | --- | --- |
| 地面交界 | `tiles/<名字>_edges.png`：grass、path、sand、water_shallow、hill 各一張（water_deep 在最底層，不用） | 4×4 共 16 格，每格 32×32（整張 128×128）。第 i 格畫這種地面蓋到某幾個角的樣子，i 的位元：左上 1、右上 2、左下 4、右下 8（例如 12 = 下半是這種地面）。格子對齊在四格交會的點上；交界的毛邊可以伸進別的角，其他地方透明，會露出底下的地面，所以凸角請畫成圓的 |
| 戰鬥游標 | `ui/battle/cursor.png` | 4 幀橫排，每幀 48×48（整張 192×48），四角墨點呼吸 |
| 路徑箭頭 | `ui/battle/path_start.png`、`path_straight.png`、`path_turn.png`、`path_head.png` | 各 48×48，程式旋轉。請照這個方向畫：起點朝右出去、直線左右通、轉彎接左邊和下面、箭頭從左邊來尖端朝右 |
| 招式預覽卡底 | `ui/skill_card.png` | 九宮格，四邊 12 像素不拉伸（卡片 220×110） |

地面交界的層次是固定的，由下往上：深水、淺水、沙、泥路、草、山坡。碼頭石、土牆、礁石不做交界，邊保持俐落。沒有交界圖時程式會自己算一條不規則的邊，所以這一組可以等基本圖塊做完再畫。

### 第五批接好的（PR #26）：戰鬥範圍覆蓋、面向箭頭、腳下圈、小血條、氣條燭火

全部放在 `assets/ui/battle/`。

| 用在哪 | 路徑 | 尺寸 |
| --- | --- | --- |
| 可移動範圍（青） | `overlay_move.png` | 48×48，半透明 |
| 這招打得到的格子（朱） | `overlay_attack.png` | 48×48，半透明，比下一張淡 |
| 這一下會打到的格子（暗金） | `overlay_area.png` | 48×48，半透明 |
| 面向箭頭 | `facing_arrow.png` | 24×24，請畫成朝右，程式旋轉 |
| 腳下圈 | `foot_player.png`（我方）、`foot_enemy.png`（敵方）、`foot_active.png`（目前行動者） | 48×24 |
| 腳下小條 | `bar_back.png`（底）、`bar_hp_player.png`、`bar_hp_enemy.png`、`bar_mp.png`（滿格的樣子，照比例切） | 血條 40×4、內力條 40×2 |
| 氣條 | `qi_empty.png`（空）、`qi_full.png`（滿，照比例切） | 120×12 |
| 滿氣燭火 | `qi_candle.png` | 一排 6 幀，每幀建議 16×24（整張 96×24），火焰底部對齊氣條右端 |

### 敵人威脅範圍（PR #27）

| 用在哪 | 路徑 | 尺寸 |
| --- | --- | --- |
| 敵人打得到的格子、全部敵人的範圍 | `ui/battle/overlay_threat.png` | 48×48，朱色斜紋，半透明 |
| 敵人走得到的格子 | `ui/battle/overlay_threat_move.png` | 48×48，淡紅，半透明 |
| 「敵人範圍」小按鈕 | `ui/battle/threat_button.png`（開）、`threat_button_off.png`（關） | 96×28，上面寫「敵人範圍」，旁邊小字 Tab |

### 還沒有接口的

角色面板底圖（280×120）：現在的面板是直式，尺寸不同，要等面板重排。戰鬥介面這一節的其他項目都接好了，之後不再加新接口，先等美術。

## P0：先做（做完能截一張完整的白沙澳黃昏畫面）

### 角色（設計書 7.3）

行走 = 4 方向 × 4 格；待機 = 4 方向 × 2 格（呼吸）；戰鬥 = 只畫面向右的一套，向左用鏡像：待機 2、攻擊 4、受擊 2、倒地 3。每格 64×96（花奴 32×32、馬 96×96）。各角色的英文描述以 `docs/design/07 世界觀與劇情.md` 第 3 節為準，原文照貼。

**角色一致性**：主角先出定裝圖給使用者挑，確認後用挑定的 15–30 張訓練主角 LoRA，再生行走與戰鬥的關鍵姿勢；其他角色先只靠「同一張定裝稿當參考圖」生各方向，不訓練 LoRA。

| 角色 | 立繪 | 行走與待機 | 戰鬥與特殊動作 | 合計格數 | 提示詞要點（接共用開頭） | 對應檔名 |
| --- | --- | --- | --- | --- | --- | --- |
| 裴燼（海生） | 1 底圖 + 5 表情 | 行走 16、待機 8；另一套「持刀待機」4 方向 × 2 | 戰鬥 11；招式「剪燭」6、「橫刀・斷浪」4；掛燈舉手 2、接網梭 2、單膝跪地（奪舍反噬）2 | 59 | 劇情組主角英文段；行走圖加 barefoot in straw sandals，戰鬥一之後版本加 a ring-pommel Tang sword at the left hip。像素重點：袖口淺色補丁、腰間麻繩 | `sprites/actors/hero.png（+ .json）；立繪 busts/hero_<表情>.png；頭像 portraits/hero.png` |
| 阿蘭嫂 | 1 + 4 | 16 + 8 | 掛燈 2、被抓住 2、包紮（坐姿）2 | 30 | 劇情組英文段；像素重點：茜紅頭巾、白圍裙 | `sprites/actors/fisher_wife.png（+ .json）；立繪 busts/fisher_wife_<表情>.png；頭像 portraits/fisher_wife.png` |
| 陳老漢 | 1 + 4 | 跛行 16（左腳拖地）+ 8 | 戰鬥 11、丟網梭 2、丟刀 2、補網（坐姿）2 | 41 | 劇情組英文段；像素重點：竹杖、背上斗笠、左小腿布條 | `sprites/actors/old_fisher.png（+ .json）；立繪 busts/old_fisher_<表情>.png；頭像 portraits/old_fisher.png` |
| 小六 | 1 + 4 | 16 + 8 | 戰鬥 11、吹竹哨 2、跑步 4 方向 × 4（示警） | 53 | 劇情組英文段；像素重點：頭頂兩個小髻、脖子上竹哨 | `sprites/actors/lookout.png（+ .json）；立繪 busts/lookout_<表情>.png；頭像 portraits/lookout.png` |
| 花奴 | 2 張特寫（見 7.7） | 貓行走 4 方向 × 4、待機坐姿 2、睡覺 2、跳躍 4 | 蹭腿 2、眼睛變色特寫 1 | 27（每格 32×32，貓不用 64×96） | 劇情組英文段；定裝稿改用 cat character sheet, front side and back views；像素重點：右耳缺角、黑尾尖 | `sprites/actors/cat.png（+ .json，每格 32×32）；特寫 cg/cat_closeup_1.png、cg/cat_closeup_2.png；頭像 portraits/cat.png` |

### 地面圖塊（設計書 7.4，每格 32×32、四邊可無縫拼接）

| 圖塊組 | 變化格 | 轉角組 | 提示詞要點 | 對應檔名 |
| --- | --- | --- | --- | --- |
| 白沙灘 | 6（含貝殼、海草、腳印各一） | 沙↔淺水 16、沙↔泥地 16 | pale white sand beach with tiny shells and scattered seaweed | `tiles/sand.png（變化格與轉角組放同一張，32 格對齊）` |
| 淺水、深水 | 各 4，每格再做 4 幀水波動畫 | 淺↔深 16 | clear shallow sea water over sand, gentle ripples, grey-blue；deep grey-blue sea, soft wave pattern | `tiles/water_shallow.png、tiles/water_deep.png（各含 4 幀水波）` |
| 泥土路 | 4 | 泥↔草 16 | packed brown earth path with small pebbles and wheel ruts | `tiles/dirt.png（變化格與轉角組放同一張，32 格對齊）` |
| 石板路（村中心與碼頭） | 4 | 石板↔泥 16 | worn grey bluestone paving slabs with moss in the cracks | `tiles/stone_path.png（變化格與轉角組放同一張，32 格對齊）` |
| 草地 | 6（含野花、短草、枯草） | — | short coastal grass with sparse wild flowers, muted green | `tiles/grass.png（變化格與轉角組放同一張，32 格對齊）` |

### 建築與大物件（設計書 7.5，單獨去背）

| 物件 | 成品尺寸（像素） | 張數 | 提示詞要點 | 對應檔名 |
| --- | --- | --- | --- | --- |
| 鄭家（阿蘭嫂家） | 256×224 | 1（屋頂、牆分層） | small three-bay fisherman house, low grey tile roof weighted with stones, plastered walls, wooden door, a bamboo rack of dried fish in front, an old oar leaning under the window | `buildings/zheng_house_roof.png、buildings/zheng_house_wall.png（屋頂、牆分兩層）` |
| 網寮 | 288×224 | 1 | large open-front wooden net shed, fishing nets, floats and baskets hanging from beams, thatch and tile roof | `buildings/net_shed_roof.png、buildings/net_shed_wall.png（屋頂、牆分兩層）` |
| 燈柱 | 64×192 | 3 狀態：空鉤、掛五盞燈、被撞倒 | tall black lacquered wooden pole with five iron hooks at the top, at the end of a stone pier | `buildings/lamp_pole_{empty,lit,fallen}.png` |
| 引潮燈 | 32×48 | 2：亮、熄；另做 4 幀火焰晃動 | small round paper lantern with a bamboo frame, warm orange glow | `buildings/tide_lantern_{lit,off}.png、buildings/tide_lantern_flame.png（4 幀）` |
| 大榕樹 | 128×160 | 1 | big banyan tree with hanging aerial roots, stone bench underneath | `buildings/banyan.png` |
| 漁船 | 160×64 | 2（不同船身） | small wooden fishing boat with an eye painted on the bow, Tang era Chinese style | `buildings/fishing_boat_{a,b}.png` |

### 遠景分層（設計書 7.7，960×540、可橫向循環）

| 層 | 張數 | 提示詞要點 | 對應檔名 |
| --- | --- | --- | --- |
| 天空 | 5：清晨、白天、黃昏、夜、第二天清晨霧 | soft sky gradient over the sea at dawn / noon / sunset / night with stars / thick morning fog | `backgrounds/sky_{dawn,noon,dusk,night,fog}.png` |
| 遠海與外島 | 1 | distant grey-blue sea with two small rocky islands on the horizon | `backgrounds/far_sea.png` |

### 插圖（設計書 7.8，960×540）

| 插圖 | 用在 | 提示詞要點（接插圖開頭） | 對應檔名 |
| --- | --- | --- | --- |
| 燈市一：孩子視角的燈海 | 序 | lantern festival street at night seen from a child’s eye level, crowds of legs, endless red and gold lanterns | `cg/prologue_1_lanterns.png` |
| 燈市二：騎在大人肩上 | 序 | a child riding on a man’s shoulders seen from behind, only the man’s black futou hat and shoulders visible | `cg/prologue_2_shoulders.png` |
| 燈市三：燈籠燒起來、父親回頭 | 序 | lanterns catching fire one by one, a man in the crowd turning back, his face lost in blinding light | `cg/prologue_3_fire.png` |
| 燈市四：戴玉扳指的手 | 序 | close-up of a hand with a jade thumb ring resting on a child’s shoulder, firelight | `cg/prologue_4_hand.png` |
| 醒來 | 第一幕 | a pale young man waking on a bamboo bed in a dim fisherman’s hut, morning light through a window crack | `cg/act1_wake.png` |
| 掛燈的手 | 第四幕 | trembling hands lifting a paper lantern at dusk, the sea behind | `cg/act4_hang_lamp.png` |
| 引潮燈落水 | 第四幕 | a lantern floating and burning on the dark sea, a fallen lantern pole | `cg/act4_lamp_sea.png` |
| 家紋玉珮特寫 | 結尾 | white jade pendant carved with a candle flame holding a ring, one corner chipped | `cg/end_jade.png` |

## P1

### 角色（設計書 7.3）

| 角色 | 立繪 | 行走與待機 | 戰鬥與特殊動作 | 合計格數 | 提示詞要點（接共用開頭） | 對應檔名 |
| --- | --- | --- | --- | --- | --- | --- |
| 斗笠人（鹽販） | 1 + 1 | 挑擔行走 16、蹲坐 2 | 起身離開 3 | 21 | 劇情組英文段；像素重點：斗笠壓到鼻樑、扁擔兩頭鹽簍 | `sprites/actors/stranger.png（+ .json）；立繪 busts/stranger_<表情>.png；頭像 portraits/stranger.png` |
| 沈鐸 | 1 + 4 | 行走 16 + 8；騎馬 4 方向 × 4（馬另畫，見下） | 戰鬥 11、招式「挑燈」4、被打暈倒地 3 | 46 | 劇情組英文段；像素重點：胸前暗紅燭紋、幞頭硬腳 | `sprites/actors/xiaoqi.png（+ .json）；立繪 busts/xiaoqi_<表情>.png；頭像 portraits/xiaoqi.png` |
| 褚六 | 頭像 2 | 16 + 8；騎馬 16 | 戰鬥 11（長棍）、「掃堂」4 | 55 | young hot-tempered constable about twenty, plain black round-collar uniform with no emblem, black futou hat slightly crooked, holding a long wooden staff, impatient expression；像素重點：比沈鐸矮、長棍 | `sprites/actors/zhu_liu.png（+ .json）；頭像 portraits/zhu_liu.png` |
| 馬平 | 頭像 1 | 16 + 8；騎馬 16 | 戰鬥 11、「守」2 | 53 | quiet steady constable around forty, plain black round-collar uniform, full beard, a straight Tang sword held low, calm unreadable face；像素重點：大鬍子、身材壯 | `sprites/actors/ma_ping.png（+ .json）；頭像 portraits/ma_ping.png` |
| 吳三「翻江鷂」 | 1 + 1，頭像 2 | 16 + 8 | 戰鬥 11、「翻江」4、撤退跳船 3 | 42 | 劇情組英文段（鷹紋刺青在右臂）；像素重點：紅頭巾、單邊貝殼耳環 | `sprites/actors/wu_san.png（+ .json）；立繪 busts/wu_san_<表情>.png；頭像 portraits/wu_san.png` |
| 刀手 | — | 16 + 8 | 戰鬥 11、抓人質 2 | 37 | lean sea pirate, bare chest under a torn short vest, red cloth headband, curved sabre, barefoot；做 2 種顏色變體區分甲乙丙 | `sprites/actors/pirate_blade.png（+ .json）` |
| 叉手 | — | 16 + 8 | 戰鬥 11（長叉刺） | 35 | stocky sea pirate with a long fishing trident, red headband, rolled trousers, rope belt | `sprites/actors/pirate_fork.png（+ .json）` |
| 弓手 | — | 16 + 8 | 戰鬥 11（拉弓射箭）、箭 1 | 36 | thin sea pirate with a short bow and a quiver on the back, red headband, salt-stained tunic | `sprites/actors/pirate_bow.png（+ .json）` |
| 馬（三匹共用，換毛色） | — | 4 方向 × 4，每格 96×96 | 打響鼻 2 | 18 | small sturdy brown Chinese horse with a simple Tang saddle and bridle, side view；毛色變體：棕、黑、灰 | `sprites/actors/horse_{brown,black,grey}.png（+ .json，每格 96×96）` |

### 地面圖塊（設計書 7.4，每格 32×32、四邊可無縫拼接）

| 圖塊組 | 變化格 | 轉角組 | 提示詞要點 | 對應檔名 |
| --- | --- | --- | --- | --- |
| 碼頭石面 | 4，加邊緣 8（有繫船樁） | — | long harbor pier of large grey stone blocks, wet dark edges | `tiles/pier.png（變化格與轉角組放同一張，32 格對齊）` |
| 礁石 | 4，邊緣 16 | — | dark wet coastal rocks with barnacles | `tiles/rock.png（變化格與轉角組放同一張，32 格對齊）` |
| 室內木地板、夯土地 | 各 4 | — | dark old wooden floorboards；packed earth floor with straw | `tiles/floor.png（變化格與轉角組放同一張，32 格對齊）` |
| 山坡（地圖北緣） | 4，邊緣 8 | — | grassy hill slope with exposed rock, overhead view | `tiles/hill.png（變化格與轉角組放同一張，32 格對齊）` |

### 建築與大物件（設計書 7.5，單獨去背）

| 物件 | 成品尺寸（像素） | 張數 | 提示詞要點 | 對應檔名 |
| --- | --- | --- | --- | --- |
| 何四娘雜貨鋪 | 224×192 | 1 | small shop house with a cloth awning stall in front, salt jars, straw sandals and rope, a faded blue cloth shop flag | `buildings/shop_roof.png、buildings/shop_wall.png（屋頂、牆分兩層）` |
| 祠堂 | 224×224 | 1 | small brick shrine with upturned roof ridges and owl-tail ridge ends, two stone lanterns at the door | `buildings/shrine_roof.png、buildings/shrine_wall.png（屋頂、牆分兩層）` |
| 陳老漢家 | 192×160 | 1 | lonely small hut, broken nets piled by the door, a bamboo cane hanging on the wall, a dog hole at the corner | `buildings/chen_hut_roof.png、buildings/chen_hut_wall.png（屋頂、牆分兩層）` |
| 周嫂家 | 224×192 | 1 | ordinary fisher house with a laundry pole and children’s clothes | `buildings/zhou_house_roof.png、buildings/zhou_house_wall.png（屋頂、牆分兩層）` |
| 王婆家 | 160×160 | 1 | tiny shabby hut with a seashell wind chime at the door | `buildings/wang_hut_roof.png、buildings/wang_hut_wall.png（屋頂、牆分兩層）` |
| 村口牌樓 | 128×128 | 1 | simple village gate of two wooden posts and one crossbeam with a wooden plaque | `buildings/village_gate.png` |
| 望潮石 | 160×160 | 1 | tall dark coastal rock with carved stone steps up the side and a flat top | `buildings/tide_rock.png` |
| 古井 | 64×64 | 1 | old bluestone well with rope grooves on the rim and a wooden bucket | `buildings/well.png` |
| 曬網架 | 96×96 | 2 | bamboo drying racks covered with brown fishing nets | `buildings/net_rack_{a,b}.png` |
| 曬魚架 | 64×64 | 2：有魚、空 | small bamboo rack with rows of salted fish | `buildings/fish_rack_{full,empty}.png` |
| 海寇船 | 128×64 | 2 | small dark raider boat without lanterns, patched sail | `buildings/pirate_boat_{a,b}.png` |
| 走私船 | 192×96 | 1 | larger smuggler junk with a single green lantern at the stern | `buildings/smuggler_junk.png` |
| 舢板 | 96×48 | 2：漏水、修好 | small sampan rowboat | `buildings/sampan_{leaky,fixed}.png` |
| 外島小礁（遠景用，也可放地圖） | 96×64 | 1 | small rocky islet | `buildings/islet.png` |

### 遠景分層（設計書 7.7，960×540、可橫向循環）

| 層 | 張數 | 提示詞要點 | 對應檔名 |
| --- | --- | --- | --- |
| 中景霧 | 2：薄霧、濃霧 | low drifting sea mist, transparent wisps | `backgrounds/mist_{thin,thick}.png` |
| 近景前景 | 2：竹葉框、漁網框 | out-of-focus bamboo leaves at the top corner；hanging fishing net edge | `backgrounds/fg_{bamboo,net}.png` |

### 插圖（設計書 7.8，960×540）

| 插圖 | 用在 | 提示詞要點（接插圖開頭） | 對應檔名 |
| --- | --- | --- | --- |
| 補丁特寫 | 第一幕 | close-up of a dark ink-green sleeve with coarse hemp stitches | `cg/act1_patch.png` |
| 銅鏡反光 | 第三幕 | low cat’s-eye view of a man in a conical hat tucking a note into his collar, a small round bronze mirror glinting | `cg/act3_mirror.png` |
| 床底的刀 | 第三幕 | dark view from under a bed, an oilcloth bundle with a ring-pommel sword hilt | `cg/act3_blade.png` |
| 屋簷看船 | 第三幕 | view from a roof eave over the sea, two dark boats hidden behind an islet | `cg/act3_roof_boats.png` |
| 暗室審問（閃回） | 第三幕 | dark interrogation room, a single oil lamp, red-black tint | `cg/act3_interrogation.png` |
| 灶邊包紮 | 第五幕 | a woman bandaging a young man’s arm by a small stove fire, very dim | `cg/act5_bandage.png` |
| 照字令牌特寫 | 第五幕 | bronze token engraved with one ancient seal-script character | `cg/act5_token.png` |
| 夢二：水下 | 第五幕 | underwater blue light from the surface, bubbles, no faces | `cg/act5_underwater.png` |
| 霧中騎馬 | 第六幕 | three riders emerging from thick morning fog on a beach road | `cg/act6_riders.png` |
| 結尾：船隊回港 | 說實話 | fishing fleet returning at morning, a woman waving on a stone pier | `cg/end_truth_fleet.png` |
| 結尾：夜裡小船 | 隱瞞 | small rowboat leaving at night, a lantern on the pier growing smaller | `cg/end_hide_boat.png` |
| 結尾：石窟 | 動手 | a row of sea caves on an island at dawn, one faint lamp inside | `cg/end_fight_caves.png` |

### 小物件（設計書 7.6，32×32 或 64×64，去背）

P1，一共約 40 件，提示詞都用「建築與物件」開頭加一句描述即可：水缸、灶台（64×64）、竹床（64×64）、矮桌、牌位與小油燈、衣箱、牆上魚刀、補到一半的網、木板床、舊燭台、拐杖架、酒罈、木箱堆（印「鹽」字）、鹽簍、扁擔、破船、雨水桶、熄火的火堆、鹽販擔子、浮標堆、繫船石、魚簍、蛤蜊筐、蒲團、柴堆、晾衣竿、醃魚缸、石燈、桐油罐、竹哨（掉在地上版）、鏽魚叉、香囊、漂流瓶、貝殼、海草、鳥群（4 幀）、炊煙（4 幀）、燃燒中的燈落水（6 幀）。

對應檔名：`props/<英文名>.png`（例如 `props/water_jar.png`、`props/stove.png`）；有動畫的（鳥群、炊煙、燈落水）做成一排格子並附同名 `.json`。

### 道具圖示（設計書 7.9，32×32）

P1，16 個：斷繩（回燈結）、魚乾、照字銅令牌、家紋玉珮、環首橫刀、鏽魚叉、金創藥、桐油、麻繩、燈油、草鞋、大郎的香囊、阿柚的畫、燭司銅腰牌、竹哨、文錢。

對應檔名：`icons/<英文名>.png`（例如 `icons/jade_pendant.png`、`icons/token_zhao.png`）。

## P2

### 角色（設計書 7.3）

| 角色 | 立繪 | 行走與待機 | 戰鬥與特殊動作 | 合計格數 | 提示詞要點（接共用開頭） | 對應檔名 |
| --- | --- | --- | --- | --- | --- | --- |
| 何四娘 | 頭像 2 | 16 + 8 | 撥算盤 2 | 26 | slender shrewd shopkeeper woman in her mid-thirties, madder-red narrow-sleeve short jacket with a long dark grey skirt, hair in a high bun with a wooden hairpin, keys and an abacus pouch at the waist, sharp smile | `sprites/actors/he_siniang.png（+ .json）；頭像 portraits/he_siniang.png` |
| 阿柚 | 頭像 1 | 16 + 8 | 踢毽子 4 | 28 | little girl about eight, two hair buns, apricot yellow short tunic, holding a feather shuttlecock, curious face；行走圖畫成 48×72 再置中放在 64×96 格裡 | `sprites/actors/a_you.png（+ .json）；頭像 portraits/a_you.png` |
| 王婆 | 頭像 1 | 16 + 8 | 坐著挑蛤蜊 2、唱歌 2 | 28 | small old woman around seventy, grey-white jacket and skirt, a patched straw raincoat on the shoulders, a string of seashells on the wrist, cloudy eyes, gentle toothless smile | `sprites/actors/old_wang.png（+ .json）；頭像 portraits/old_wang.png` |
| 周嫂 | 頭像 1 | 16 + 8 | 晾衣 2、掛燈 2 | 28 | brisk fisherwoman around thirty with a baby tied on her back, ochre jacket and skirt, sleeves rolled up, loud cheerful face | `sprites/actors/zhou_sao.png（+ .json）；頭像 portraits/zhou_sao.png` |
| 夢中剪影 | — | — | 年輕陳秋的肩與幞頭後腦、父親回頭的背影、戴玉扳指的手：各 1 張，用在插圖 | 3 | 只畫剪影與局部，不畫臉 | `cg/silhouette_{shoulders,father,hand}.png` |

### 建築與大物件（設計書 7.5，單獨去背）

| 物件 | 成品尺寸（像素） | 張數 | 提示詞要點 | 對應檔名 |
| --- | --- | --- | --- | --- |
| 籬笆、竹柵 | 32×64 × 4 段 | 4 | bamboo fence segments with a small gap | `buildings/fence_{1,2,3,4}.png` |
| 倒樹（後山小徑） | 96×64 | 1 | fallen pine tree across a path | `buildings/fallen_tree.png` |

## 製作順序與份量（設計書 7.10）

1. **P0 主角定裝圖**：先出 3–4 版給你挑（這是定案方案訂的第一個關卡）。
2. **P0 其餘**：阿蘭嫂、陳老漢、小六、花奴的定裝與行走；白沙澳地面圖塊；鄭家、網寮、燈柱、燈、榕樹、漁船；天空與遠海；序的四張插圖、醒來、掛燈、燈落水、玉珮。做完可以截一張完整的白沙澳黃昏畫面。
3. **P1**：其他角色、戰鬥動作、其餘建築與物件、霧與前景、其餘插圖、道具圖示。
4. **P2**：村民、籬笆與倒樹、夢中剪影。

粗估份量（以你的 RTX 5070 跑 FLUX 約 35 秒一張、每件平均挑 4 張中 1 張）：P0 約 60 件、生圖約 2.5 小時；全部約 150 件生圖、約 6 小時。真正花時間的是縮圖後的手修與補中間幀，這部分會比生圖久好幾倍。

