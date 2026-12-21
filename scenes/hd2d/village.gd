extends Node3D
## HD-2D 原型：白沙澳村中心（docs/design/14 HD-2D 原型評估.md）。
## 3D 地形＋程式灰模房子＋像素紙片（人物、樹、擺件），斜俯視窄角鏡頭＋景深＝移軸感，真實光影、體積霧、燈籠點光源、調色表。
## 地面、房子占地、擺件位置都直接讀白沙澳 2D 地圖（data/maps/harbor.json），兩版位置一致，方便對照。
##
## 命令列（Godot 的 -- 後面）：
##   preset=dusk|dawn|night   時段（data/art/hd2d.json）
##   shot=<資料夾>             依序拍 SHOTS 裡的鏡頭存 PNG 後結束
##   tour=1                    自動走一圈（錄影用，配 --write-movie）
##   fps=1                     每秒在終端機印一次 FPS

const Area := preload("res://src/town/area_data.gd")
const GroundField := preload("res://src/art/ground_field.gd")
const Actor3D := preload("res://src/hd2d/actor3d.gd")
const HouseBuilder := preload("res://src/hd2d/house_builder.gd")
const Foliage := preload("res://src/hd2d/foliage.gd")
const PIXEL_CARD := preload("res://shaders/hd2d/pixel_card.gdshader")
const GROUND_SHADER := preload("res://shaders/hd2d/ground.gdshader")
const SEA_SHADER := preload("res://shaders/hd2d/sea.gdshader")
const SEA_Y := -0.75 * 37.65 / 32.0  # 海面在走路地面下 0.75 公尺（桌機碼頭、船、礁石照這個高度畫）
const LIGHTING := "res://data/art/hd2d.json"
const PROPS := "res://assets/sprites/props/"
const ACTORS := "res://assets/hd2d/actors/"

## 鏡頭：俯角 46 度、垂直視角 20 度（窄角，透視感弱，像移軸模型）。
## 距離算成「焦點那一層 1 單位 = 畫面 60 像素（1080p）」：人物站高約畫面 9–10%（參考影片的比例）。
## 像素放大不是整數倍，紙片用 shaders/hd2d/pixel_card.gdshader 的銳利雙線性取樣，邊緣不閃。
const PITCH := 33.0
## 鏡頭固定轉 25 度斜看（協調者轉定案；桌機模型照這個角度做）：看得到房子正面和東側（右）牆；紙片人物、擺件跟著轉，永遠正對鏡頭。
const YAW := 25.0
## 桌機 3D 素材（docs/art/3D場景素材紀錄.md）：1 公尺 = 37.65 像素，我們 1 單位 = 32 像素。
const M_TO_UNIT := 37.65 / 32.0
## 擺放：[模型 id, 位置（格座標，中心）, y, 只在哪個時段（空字串=都放）, 轉角（度）]。
## 位置照桌機 art/ai_round2/compose_village.py 的 village()（照地圖格子擺的全村圖），y = -0.75 是海面（漁船吃水線），
## 陳老漢家坐在 0.51 高的土坡上。網寮照協調者決定往東移 1 格。
const PLACE := [
	# 協調者第二輪：小物加密（參考的密度）、碼頭補漁具填滿空處
	["creel_a", Vector2(21.2, 15.4), 0.0, "", 20.0],
	["crate_a", Vector2(20.6, 15.2), 0.0, "", -8.0],
	["rope_coil", Vector2(33.4, 16.0), 0.0, "", 0.0],
	["creel_b", Vector2(33.8, 19.6), 0.0, "", 40.0],
	["stone_lamp", Vector2(25.2, 15.6), 0.0, "", 0.0],
	["bush_a", Vector2(22.2, 14.9), 0.0, "", 30.0],
	["bush_b", Vector2(34.2, 20.8), 0.0, "", 80.0],
	["grass_b", Vector2(25.8, 21.0), 0.0, "", 10.0],
	["grass_c", Vector2(31.0, 21.2), 0.0, "", 200.0],
	["crate_b", Vector2(30.6, 15.3), 0.0, "", 15.0],
	["net_rack_c", Vector2(51.0, 20.6), 0.0, "", 30.0],
	["fish_rack", Vector2(49.4, 21.2), 0.0, "dusk", 10.0],
	["fish_rack", Vector2(47.6, 21.4), 0.0, "dusk", -6.0],
	["net_rack_a", Vector2(48.8, 16.6), 0.0, "", 6.0],
	["creel_c", Vector2(52.6, 20.6), 0.0, "", 60.0],
	["crate_a", Vector2(51.9, 17.3), 0.0, "", 30.0],
	["grass_b", Vector2(49.0, 23.4), 0.0, "", 0.0],
	["grass_b", Vector2(50.5, 24.6), 0.0, "", 90.0],
	["grass_b", Vector2(46.0, 23.0), 0.0, "", 40.0],
	["reef_d", Vector2(52.6, 23.0), -0.1, "", 40.0],
	["reef_b", Vector2(50.6, 26.2), -0.12, "", -20.0],
	["bamboo_c", Vector2(44.6, 21.8), 0.0, "", 10.0],
	["tide_rock", Vector2(56.0, 5.0), 0.0, "", 0.0],
	["village_gate", Vector2(3.5, 21.5), 0.0, "", 90.0],
	["reef_b", Vector2(47.5, 32.4), -0.10, "", 8.0],
	["reef_d", Vector2(49.6, 33.4), -0.06, "", 30.0],
	["reef_a", Vector2(57.6, 31.0), -0.75, "", -12.0],
	["reef_c", Vector2(59.0, 32.8), -0.75, "", 20.0],
	["reef_d", Vector2(56.2, 33.0), -0.75, "", 60.0],
	["reef_e", Vector2(62.6, 5.0), -0.75, "", 15.0],
	["reef_d", Vector2(60.8, 8.2), -0.75, "", 0.0],
	["reef_c", Vector2(62.0, 10.6), -0.75, "", 100.0],
	["shop", Vector2(16.5, 13.0), 0.0, "", 0.0],
	["chen", Vector2(37.5, 13.0), 0.0, "", 0.0],
	["net_shed", Vector2(47.0, 12.0), 0.0, "", 0.0],
	["zheng", Vector2(23.5, 25.0), 0.0, "dawn", 0.0],
	["zheng_lit", Vector2(23.5, 25.0), 0.0, "dusk", 0.0],
	["zhou", Vector2(34.5, 24.5), 0.0, "", 0.0],
	["shrine", Vector2(12.5, 24.5), 0.0, "", 0.0],
	["wang", Vector2(5.5, 16.0), 0.0, "", 0.0],
	["shop_stall", Vector2(17.5, 15.8), 0.0, "", 0.0],
	["banyan", Vector2(28.0, 13.9), 0.0, "", 0.0],
	["well", Vector2(31.5, 18.5), 0.0, "", 0.0],
	["stone_pier", Vector2(55.0, 19.0), 0.0, "", 0.0],
	["wood_jetty", Vector2(58.0, 28.0), 0.0, "", 0.0],
	["lamp_post_lit", Vector2(61.5, 18.5), 0.0, "dusk", 0.0],
	["lamp_post", Vector2(61.5, 18.5), 0.0, "dawn", 0.0],
	["fishing_boat_a", Vector2(56.5, 23.5), -0.75, "", 0.0],
	["fishing_boat_b", Vector2(57.5, 15.4), -0.75, "", 0.0],
	["stone_steps_b", Vector2(37.5, 15.59), -0.001, "", 0.0],
	["laundry", Vector2(38.0, 26.8), 0.0, "", 3.0],
	["crutch_rack", Vector2(36.5, 15.9), 0.0, "", 0.0],
	["net_rack_a", Vector2(43.5, 15.7), 0.0, "", 4.0],
	["net_rack_b", Vector2(45.5, 16.1), 0.0, "", -5.0],
	["net_rack_c", Vector2(47.5, 15.6), 0.0, "", 0.0],
	["float_pile", Vector2(51.8, 13.5), 0.0, "", 30.0],
	["creel_b", Vector2(54.1, 18.5), 0.0, "", 10.0],
	["rope_coil", Vector2(55.5, 19.3), 0.0, "", 0.0],
	["lamp_oil", Vector2(60.3, 18.5), 0.0, "", 0.0],
	["creel_c", Vector2(54.3, 28.7), 0.0, "", 20.0],
	["stone_lamp", Vector2(12.1, 28.3), 0.0, "", 0.0],
	["stone_lamp", Vector2(14.9, 28.3), 0.0, "", 0.0],
	["crate_b", Vector2(46.7, 20.7), 0.0, "", 10.0],
	["crate_a", Vector2(20.1, 16.1), 0.0, "", 12.0],
	["creel_a", Vector2(7.5, 20.5), 0.0, "", 0.0],
	["tree_pine_windswept", Vector2(52.9, 30.9), 0.0, "", 0.0],
	["tree_pine", Vector2(41.5, 7.5), 0.0, "", 10.0],
		["tree_chinaberry", Vector2(19.5, 7.5), 0.0, "", 0.0],
	["tree_chinaberry", Vector2(10.5, 8.5), 0.0, "", 60.0],
	["tree_tallow", Vector2(32.1, 6.5), 0.0, "", 40.0],
	["tree_tallow", Vector2(2.5, 11.5), 0.0, "", 0.0],
	["tree_chinaberry", Vector2(1.5, 26.5), 0.0, "", 90.0],
	["tree_chinaberry", Vector2(39.3, 23.1), 0.0, "", 20.0],
	["fish_rack", Vector2(22.5, 28.5), 0.0, "dawn", 0.0],
	["fish_rack_empty", Vector2(22.5, 28.5), 0.0, "dusk", 0.0],
	["bamboo_b", Vector2(1.0, 33.6), 0.0, "", -8.0],
	["bamboo_a", Vector2(4.1, 34.03), 0.0, "", -4.0],
	["bush_a", Vector2(7.2, 33.16), 0.0, "", 15.0],
	["bush_b", Vector2(10.3, 33.61), 0.0, "", -3.0],
	["bush_a", Vector2(13.4, 34.03), 0.0, "", -11.0],
	["bush_b", Vector2(16.5, 33.16), 0.0, "", -9.0],
	["bush_a", Vector2(19.6, 33.62), 0.0, "", 7.0],
	["bush_b", Vector2(22.7, 34.02), 0.0, "", -14.0],
	["bush_a", Vector2(25.8, 33.16), 0.0, "", -13.0],
	["bamboo_a", Vector2(28.9, 33.63), 0.0, "", -11.0],
	["bamboo_b", Vector2(32.0, 34.02), 0.0, "", -8.0],
	["bamboo_c", Vector2(35.1, 33.15), 0.0, "", 10.0],
	["bamboo_b", Vector2(38.2, 33.63), 0.0, "", 1.0],
	["bamboo_a", Vector2(3.0, 6.0), 0.0, "", 107.0],
	["bamboo_b", Vector2(6.0, 7.4), 0.0, "", 0.0],
	["bamboo_c", Vector2(0.6, 8.6), 0.0, "", 205.0],
	["bamboo_a", Vector2(23.0, 6.4), 0.0, "", 328.0],
	["bamboo_b", Vector2(25.4, 7.6), 0.0, "", 0.0],
	["bamboo_c", Vector2(36.0, 7.6), 0.0, "", 15.0],
	["bamboo_a", Vector2(38.2, 9.0), 0.0, "", 235.0],
	["bamboo_b", Vector2(9.4, 13.0), 0.0, "", 0.0],
	["bamboo_c", Vector2(10.4, 11.2), 0.0, "", 249.0],
	["bamboo_a", Vector2(39.6, 25.0), 0.0, "", 232.0],
	["bamboo_b", Vector2(7.6, 24.0), 0.0, "", 0.0],
	["bamboo_c", Vector2(18.2, 25.6), 0.0, "", 199.0],
	["fence_a", Vector2(43.0, 9.5), 0.0, "", 0.0],
	["fence_b", Vector2(45.0, 9.5), 0.0, "", 0.0],
	["fence_a", Vector2(47.0, 9.5), 0.0, "", 0.0],
	["fence_gap", Vector2(49.0, 9.5), 0.0, "", 0.0],
	["fence_a", Vector2(9.5, 29.6), 0.0, "", 0.0],
	["fence_b", Vector2(12.0, 29.7), 0.0, "", 0.0],
	["fence_a", Vector2(17.0, 30.5), 0.0, "", 0.0],
	["fence_b", Vector2(19.6, 30.6), 0.0, "", 0.0],
	["fence_a", Vector2(27.0, 30.6), 0.0, "", 0.0],
	["fence_b", Vector2(29.6, 30.5), 0.0, "", 0.0],
	["fence_a", Vector2(18.6, 27.0), 0.0, "", 90.0],
	["fence_b", Vector2(1.2, 18.4), 0.0, "", 0.0],
]
## 地圖物件裡已經有模型的，不再放 2D 紙片。
const COVERED := ["laundry_zhou", "fence_41", "clam_basket", "banyan", "banyan_roots", "well", "shop_stall", "net_rack_1", "net_rack_2", "net_rack_3", "lamp_post", "fishing_boat_a", "fishing_boat_b", "fish_rack_zheng", "shrine_lamp", "buoys", "fence_41", "peddler_load", "mending_rack", "mooring_stone", "oar_zheng"]
## 有正式模型以後，2D 版疊在它旁邊的紙片擺件不再放（模型裡已經有）。
const COVERED_BY_MODEL := COVERED + ["shop_jars_big", "shop_jars_small", "shop_plant", "shop_plant_front", "shop_scale", "banyan_roots_layer", "root_stones"]
const FOV := 20.0
const UNIT_PX := 72.0
const SPEED := 5.2  # 格／秒（2D 版約 6，3D 看起來比較快，略慢一點）
const RADIUS := 0.28

## 人物：桌機人物第 1–4 批（art/round2 d293dcb），48×80 一格、站高 64 px。
const NPCS := [
	{"id": "fisher_wife", "pos": Vector2(24.6, 17.6), "face": "side"},
	{"id": "he_siniang", "pos": Vector2(19.4, 16.9), "face": "down"},
	{"id": "a_you", "pos": Vector2(23.6, 19.3), "face": "side"},
	{"id": "old_wang", "pos": Vector2(6.6, 19.6), "face": "down"},
	{"id": "zhou_sao", "pos": Vector2(35.6, 27.2), "face": "side", "left": true},
	{"id": "peddler", "pos": Vector2(44.6, 16.8), "face": "down"},
	{"id": "old_fisher", "pos": Vector2(57.6, 18.7), "face": "side"},
	{"id": "lookout", "pos": Vector2(33.4, 18.9), "face": "side", "left": true},
]

## 截圖鏡頭：名字、焦點（格）、主角站位、主角面向
const SHOTS := [
	{"name": "01_村中心", "focus": Vector2(27.5, 16.2), "hero": Vector2(27.6, 18.4), "face": Vector2(0, 1)},
	{"name": "02_雜貨鋪", "focus": Vector2(18.5, 15.6), "hero": Vector2(18.6, 17.8), "face": Vector2(-1, 0)},
	{"name": "03_陳家", "focus": Vector2(36.0, 16.0), "hero": Vector2(37.2, 16.4), "face": Vector2(0, -1)},
	{"name": "04_榕樹下近景", "focus": Vector2(28.5, 16.4), "hero": Vector2(27.4, 17.0), "face": Vector2(1, 0), "dist": 0.8},
	{"name": "06_碼頭", "focus": Vector2(53.6, 18.0), "hero": Vector2(53.4, 18.9), "face": Vector2(1, 0)},
	{"name": "07_村中心到碼頭", "focus": Vector2(41.0, 18.0), "hero": Vector2(36.5, 18.4), "face": Vector2(1, 0), "dist": 1.7},
	{"name": "08_祠堂與鄭家", "focus": Vector2(17.5, 25.5), "hero": Vector2(17.5, 27.6), "face": Vector2(0, -1)},
	{"name": "09_對照_格子28_17", "focus": Vector2(28.0, 15.5), "hero": Vector2(28.5, 17.5), "face": Vector2(0, 1)},
	{"name": "11_鄭家正面", "focus": Vector2(23.5, 26.3), "hero": Vector2(25.6, 28.3), "face": Vector2(0, -1)},
	{"name": "12_周嫂家正面", "focus": Vector2(34.5, 25.6), "hero": Vector2(35.8, 27.3), "face": Vector2(0, -1)},
	{"name": "10_人物一覽", "focus": Vector2(27.0, 16.6), "hero": Vector2(21.0, 17.6), "face": Vector2(1, 0), "dist": 0.75},
	{"name": "05_對話", "focus": Vector2(26.0, 16.6), "hero": Vector2(26.0, 17.7), "face": Vector2(-1, 0), "talk": true},
]

var preset_id := "dusk"
var _area: Dictionary
var _map
var _hero: Actor3D
var _npcs := {}  # id -> Actor3D
var _hero_pos := Vector2(27.6, 18.0)
var _cam: Camera3D
var _cam_focus := Vector2(27.6, 16.4)
var _cam_dist_scale := 1.0
var _sun: DirectionalLight3D
var _env: Environment
var _lanterns: Array[OmniLight3D] = []
var _ground_mat: ShaderMaterial
var _sea_mat: ShaderMaterial
var _houses: Array[Node3D] = []
var _models := {}  # id -> Node3D（桌機 glb）
var _banyan_fade: Array[BaseMaterial3D] = []
var _banyan_faded := false
var _swayers: Array = []  # [Node3D, 相位, 幅度]：樹、竹子隨風輕擺
var _preset: Dictionary = {}
var _particles: Node3D
var _fade_models: Array = []  # [Node3D, AABB, 材質陣列]：房子模型擋住主角時變網點半透明
var _sway: Array = []  # [Sprite3D, base_rot, amp, period]
var _time := 0.0
var _args := {}
var _tour_t := -1.0
var _fps_t := 0.0
@onready var _dialogue = $DialogueBox


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		var kv := a.split("=", true, 1)
		_args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	preset_id = _args.get("preset", "dusk")
	# 3D 用視窗解析度畫（1080p），介面照 960×540 放大兩倍；離開這個場景時還原
	get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	GameState.set_flag("woke_up", true)
	_area = Area.load_area("harbor")
	_edit_area()
	_map = Area.build_map(_area)
	_build_ground()
	_build_models()
	_register_fades()
	_build_houses()
	_build_props()
	_build_trees()
	_build_actors()
	_build_camera()
	_apply_preset(preset_id)
	_dialogue.finished.connect(func(_b: String) -> void: pass)
	if _args.has("tour"):
		_tour_t = 0.0
	if _args.has("shot"):
		_run_shots.call_deferred(_args["shot"])


func _exit_tree() -> void:
	get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT


# ---------- 地面 ----------

## 協調者的決定：網寮往東 1 格；網寮東邊 x=52、y=9–15 補一欄沙灘（不然往望潮石的路被浮標堆堵住）。
func _edit_area() -> void:
	var rows: Array = _area["rows"].duplicate()
	for y in range(9, 14):
		var r: String = rows[y]
		r = r.substr(0, 42) + "\"" + r.substr(42, 8) + r.substr(51)
		rows[y] = r
	for y in range(9, 16):
		var r: String = rows[y]
		rows[y] = r.substr(0, 52) + "," + r.substr(53)
	_area["rows"] = rows
	for b: Dictionary in _area["buildings"]:
		if b["id"] == "net_shed":
			b["rect"] = [43, 10, 8, 4]


## 地形用的地圖：碼頭、棧橋底下是海；外海的沙灘、礁石照桌機全村圖的判法改成海或沙（compose_village.py）。
func _terrain_area() -> Dictionary:
	var t := _area.duplicate(true)
	var rows: Array = t["rows"]
	for y in rows.size():
		var r: String = rows[y]
		var out := ""
		for x in r.length():
			var q := r[x]
			if q == "%":
				q = "," if (x < 54 and y > 5) or (x < 55 and y > 3 and y < 9) else "~"
			if (x >= 49 and y >= 18 and y <= 19) or (x >= 55 and y >= 27 and y <= 28) or (x > 56 and q == ","):
				q = "~"
			if q == "=":
				q = "~"
			out += q
		rows[y] = out
	return t


# ---------- 地形（高度場）----------

## 一格 = 1 單位；桌機的高度是公尺，1 公尺 = 37.65/32 單位。
## 沙灘從離水線 2.6 公尺起往下斜進海裡（水線在 -0.75 m），陳老漢家的土坡和後山高 0.51 m（模糊過，坡邊是斜的）。
const TERRAIN_MIN := Vector2(-24.0, -18.0)
const TERRAIN_MAX := Vector2(88.0, 52.0)
const TERRAIN_STEP := 0.5
var _field_img: Image
var _high: Image  # 每格一像素的抬高量（單位），已模糊
var _rows_orig: Array


func _field_g(p: Vector2) -> float:
	var q := p - Vector2(0.5, 0.5)
	var w := _field_img.get_width()
	var h := _field_img.get_height()
	var x0 := clampi(floori(q.x), 0, w - 1)
	var y0 := clampi(floori(q.y), 0, h - 1)
	var x1 := clampi(x0 + 1, 0, w - 1)
	var y1 := clampi(y0 + 1, 0, h - 1)
	var fx := clampf(q.x - floorf(q.x), 0.0, 1.0)
	var fy := clampf(q.y - floorf(q.y), 0.0, 1.0)
	var a := lerpf(_field_img.get_pixel(x0, y0).g, _field_img.get_pixel(x1, y0).g, fx)
	var b := lerpf(_field_img.get_pixel(x0, y1).g, _field_img.get_pixel(x1, y1).g, fx)
	return lerpf(a, b, fy)


func _high_at(p: Vector2) -> float:
	var q := p - Vector2(0.5, 0.5)
	var w := _high.get_width()
	var h := _high.get_height()
	var x0 := clampi(floori(q.x), 0, w - 1)
	var y0 := clampi(floori(q.y), 0, h - 1)
	var x1 := clampi(x0 + 1, 0, w - 1)
	var y1 := clampi(y0 + 1, 0, h - 1)
	var fx := clampf(q.x - floorf(q.x), 0.0, 1.0)
	var fy := clampf(q.y - floorf(q.y), 0.0, 1.0)
	return lerpf(lerpf(_high.get_pixel(x0, y0).r, _high.get_pixel(x1, y0).r, fx), lerpf(_high.get_pixel(x0, y1).r, _high.get_pixel(x1, y1).r, fx), fy)


## 某一點的地面高度（單位）。碼頭、棧橋的格子是橋面 0。
func _height_at(p: Vector2, walk := true) -> float:
	if _field_img == null:
		return 0.0
	var c := Vector2i(floori(p.x), floori(p.y))
	if walk and c.y >= 0 and c.y < _rows_orig.size() and c.x >= 0 and c.x < String(_rows_orig[0]).length() and String(_rows_orig[c.y])[c.x] == "=":
		return 0.0
	var d_m := (0.5 - _field_g(p)) * 12.0 * 0.85  # 離水線幾公尺（陸上為正）
	var y_m := 0.0
	var beach := 2.6
	var xs := [-3.0, -0.6, 0.0, beach * 0.55, beach]
	var ys := [-1.9, -1.25, -0.75, -0.22, 0.0]
	if d_m <= xs[0]:
		y_m = ys[0]
	elif d_m >= xs[4]:
		y_m = 0.0
	else:
		for i in 4:
			if d_m <= xs[i + 1]:
				y_m = lerpf(ys[i], ys[i + 1], (d_m - xs[i]) / (xs[i + 1] - xs[i]))
				break
	return y_m * M_TO_UNIT + (_high_at(p) if d_m > beach else 0.0)


func _build_ground() -> void:
	_rows_orig = _area["rows"]
	var tarea := _terrain_area()
	var size := Area.size_of(_area)
	_field_img = GroundField.build(tarea)
	var field := ImageTexture.create_from_image(_field_img)
	# 抬高量：陳老漢家土坡（桌機擺法 x 33–41.6、y 8–15.35）和後山 ^ 格，0.51 m；做兩次 3×3 平均，坡邊變斜
	var hi := Image.create(size.x, size.y, false, Image.FORMAT_RF)
	var rows: Array = _area["rows"]
	for y in size.y:
		for x in size.x:
			var v := 0.0
			if String(rows[y])[x] == "^" or (x >= 33 and x <= 41 and y >= 8 and y <= 14):
				v = 0.51 * M_TO_UNIT
			hi.set_pixel(x, y, Color(v, 0, 0))
	for k in 2:
		var src := hi.duplicate() as Image
		for y in size.y:
			for x in size.x:
				var sum := 0.0
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						sum += src.get_pixel(clampi(x + dx, 0, size.x - 1), clampi(y + dy, 0, size.y - 1)).r
				hi.set_pixel(x, y, Color(sum / 9.0, 0, 0))
	_high = hi
	_ground_mat = ShaderMaterial.new()
	_ground_mat.shader = GROUND_SHADER
	_ground_mat.set_shader_parameter("field_near", field)
	_ground_mat.set_shader_parameter("field_lin", field)
	_ground_mat.set_shader_parameter("map_px", Vector2(size) * 32.0)
	_ground_mat.set_shader_parameter("cell", 32.0)
	_ground_mat.set_shader_parameter("ground_tex", _ground_array())
	# 地形網格：每 0.5 格一個點
	var nx := int((TERRAIN_MAX.x - TERRAIN_MIN.x) / TERRAIN_STEP) + 1
	var nz := int((TERRAIN_MAX.y - TERRAIN_MIN.y) / TERRAIN_STEP) + 1
	var verts := PackedVector3Array()
	verts.resize(nx * nz)
	for j in nz:
		for i in nx:
			var p := TERRAIN_MIN + Vector2(i, j) * TERRAIN_STEP
			verts[j * nx + i] = Vector3(p.x, _height_at(p, false), p.y)
	var idx := PackedInt32Array()
	for j in nz - 1:
		for i in nx - 1:
			var a := j * nx + i
			idx.append_array([a, a + 1, a + nx + 1, a, a + nx + 1, a + nx])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in verts:
		st.add_vertex(v)
	for k in idx:
		st.add_index(k)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _ground_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(mi)
	# 海面
	_sea_mat = ShaderMaterial.new()
	_sea_mat.shader = SEA_SHADER
	_sea_mat.set_shader_parameter("field_lin", field)
	_sea_mat.set_shader_parameter("map_px", Vector2(size) * 32.0)
	var sea := MeshInstance3D.new()
	var sp := PlaneMesh.new()
	sp.size = TERRAIN_MAX - TERRAIN_MIN
	sea.mesh = sp
	sea.position = Vector3((TERRAIN_MIN.x + TERRAIN_MAX.x) / 2.0, SEA_Y, (TERRAIN_MIN.y + TERRAIN_MAX.y) / 2.0)
	sea.material_override = _sea_mat
	sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sea)


const GROUND_LAYERS := ["grass_a", "grass_b", "grass_c", "path_a", "path_b", "path_rut", "slab_a", "slab_b", "slab_c", "sand_a", "sand_b", "sand_c", "wet_sand_a", "wet_sand_b"]


func _ground_array() -> Texture2DArray:
	var imgs: Array[Image] = []
	for n: String in GROUND_LAYERS:
		var img := (load("res://assets/textures/ground/%s.png" % n) as Texture2D).get_image()
		img.decompress()
		img.convert(Image.FORMAT_RGBA8)
		imgs.append(img)
	var arr := Texture2DArray.new()
	arr.create_from_images(imgs)
	return arr


## 岸壁：陸地格子挨著海或碼頭的那一邊，垂直往下補一片石壁（地面在海上挖空以後才不會像紙片浮著）。
func _build_shore(size: Vector2i) -> void:
	var rows: Array = _area["rows"]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wet := func(x: int, y: int) -> bool:
		if x < 0 or y < 0 or x >= size.x or y >= size.y:
			return false
		var ch := String(rows[y])[x]
		return ch == "~" or ch == "=" or ch == "%"
	var inset := 0.04
	var bottom := SEA_Y - 0.9
	for y in size.y:
		for x in size.x:
			if wet.call(x, y):
				continue
			# 四個方向：[鄰格偏移, 邊的兩個端點]
			var sides := [
				[Vector2i(1, 0), Vector2(x + 1 - inset, y), Vector2(x + 1 - inset, y + 1)],
				[Vector2i(-1, 0), Vector2(x + inset, y + 1), Vector2(x + inset, y)],
				[Vector2i(0, 1), Vector2(x + 1, y + 1 - inset), Vector2(x, y + 1 - inset)],
				[Vector2i(0, -1), Vector2(x, y + inset), Vector2(x + 1, y + inset)],
			]
			for sd: Array in sides:
				var d: Vector2i = sd[0]
				if not wet.call(x + d.x, y + d.y):
					continue
				var a: Vector2 = sd[1]
				var b: Vector2 = sd[2]
				var v := [Vector3(a.x, 0.0, a.y), Vector3(b.x, 0.0, b.y), Vector3(b.x, bottom, b.y), Vector3(a.x, bottom, a.y)]
				for k in [0, 1, 2, 0, 2, 3]:
					st.set_uv(Vector2(0.0, (v[k] as Vector3).y))
					st.add_vertex(v[k])
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.albedo_color = Color8(78, 76, 70)
	m.roughness = 0.9
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = m
	add_child(mi)


# ---------- 房子 ----------

func _build_models() -> void:
	for entry: Array in PLACE:
		var id: String = entry[0]
		var when: String = entry[3]
		# "dusk" 的擺設（點燈的燈柱、亮窗的鄭家）晚上也用；"dawn" 的是白天版
		var lit := preset_id.begins_with("dusk") or preset_id.begins_with("night")
		if (when == "dusk" and not lit) or (when == "dawn" and lit):
			continue
		var path := "res://assets/models/%s/%s.glb" % [id, id]
		if not ResourceLoader.exists(path):
			continue
		var node := _instance_model(path)
		var p: Vector2 = entry[1]
		var y0 := float(entry[2])
		node.position = Vector3(p.x, y0 * M_TO_UNIT + (_height_at(p) if y0 >= 0.0 else 0.0), p.y)
		if entry.size() > 4:
			node.rotation_degrees.y = float(entry[4])
		add_child(node)
		_models[id] = node
		if id.begins_with("reef") or id == "tide_rock" or id == "stone_pier" or id == "wood_jetty":
			_add_foam(p, 3.2 if id.begins_with("reef") else (9.0 if id == "tide_rock" else 4.0))
		if id.begins_with("bamboo") or id.begins_with("tree_"):
			_swayers.append([node, randf() * TAU, 0.022 if id.begins_with("bamboo") else 0.012])
		if id.ends_with("_lit"):
			_models[id.trim_suffix("_lit")] = node
		if id == "banyan":
			for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
				for i in mi.mesh.get_surface_count():
					var bm := mi.get_surface_override_material(i) as BaseMaterial3D
					if bm != null and bm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
						_banyan_fade.append(bm)  # 只有葉子（透明裁切的材質）變淡，樹幹不變
		# 模型裡的自發光節點（燈籠、石燈）補一盞真的點光源
		for g: Node in node.find_children("glow*", "", true, false):
			if g is Node3D:
				var l := OmniLight3D.new()
				l.shadow_enabled = false
				g.add_child(l)
				_lanterns.append(l)


## 礁石、望潮石、碼頭腳下一圈白浪花：海面上一片圓形漸淡的白，透明度隨時間一進一退。
var _foams: Array[MeshInstance3D] = []


func _add_foam(p: Vector2, size: float) -> void:
	if _height_at(p, false) > SEA_Y + 0.3:
		return  # 在岸上（沙灘上的礁石）就不放
	var mi := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(size, size * 0.8) * 0.8
	mi.mesh = q
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	# 碎開的一圈：環形範圍裡逐像素隨機留一半，像素顆粒跟其他東西一致
	var img := Image.create(40, 40, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = int(p.x * 13.0 + p.y * 7.0)
	for y in 40:
		for x in 40:
			var r := Vector2(x - 19.5, y - 19.5).length() / 20.0
			var ring := 1.0 - absf(r - 0.62) / 0.16
			var a := 0.0
			if ring > 0.0 and rng.randf() < ring * 0.8:
				a = 0.85
			img.set_pixel(x, y, Color(0.92, 0.95, 0.94, a))
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.albedo_color = Color(1, 1, 1, 0.8)
	mi.material_override = m
	mi.position = Vector3(p.x, SEA_Y + 0.02, p.y)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	_foams.append(mi)


## 桌機 glb：換算比例、最近鄰取樣、投影子。
func _instance_model(path: String) -> Node3D:
	var node: Node3D = (load(path) as PackedScene).instantiate()
	node.scale = Vector3.ONE * M_TO_UNIT
	for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		for i in mi.mesh.get_surface_count():
			var m := mi.get_active_material(i)
			if m is BaseMaterial3D:
				var bm := (m as BaseMaterial3D).duplicate() as BaseMaterial3D
				bm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
				bm.roughness = maxf(bm.roughness, 0.85)
				bm.metallic = 0.0
				mi.set_surface_override_material(i, bm)
	return node


## 房子模型的遮擋範圍：照地圖占地格（網寮往東 1 格），高 5.5。
func _register_fades() -> void:
	for b: Dictionary in _area.get("buildings", []):
		var id: String = b["id"]
		if not _models.has(id):
			continue
		var r: Array = b["rect"]
		var x0 := float(r[0]) + (1.0 if id == "net_shed" else 0.0)
		var base_y := 0.51 if id == "chen" else 0.0
		var box := AABB(Vector3(x0 - 0.3, base_y, float(r[1]) - 0.3), Vector3(float(r[2]) + 0.6, 5.5, float(r[3]) + 0.6))
		var mats: Array[BaseMaterial3D] = []
		for mi: MeshInstance3D in (_models[id] as Node3D).find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var m := mi.get_surface_override_material(i) as BaseMaterial3D
				if m != null:
					m.set_meta("base_transparency", m.transparency)
					mats.append(m)
		_fade_models.append([_models[id], box, mats])


func _build_houses() -> void:
	for b: Dictionary in _area.get("buildings", []):
		if _models.has(b["id"]) or not ResourceLoader.exists("res://assets/sprites/buildings/%s_wall.png" % b["id"]):
			continue
		var h := HouseBuilder.build(b["id"], b["rect"])
		add_child(h)
		_houses.append(h)


# ---------- 陳老漢家的土坡 ----------

## 陳老漢家坐在 0.51 高的土坡上（桌機擺法），坡前正中一組石階。主角在坡上就整個抬高。
const SLOPE := Rect2(33.0, 8.0, 8.6, 7.35)
const SLOPE_H := 0.51
const STAIRS_X := Vector2(36.9, 38.1)


func _build_slope() -> void:
	var top := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = SLOPE.size
	top.mesh = pm
	top.position = Vector3(SLOPE.get_center().x, SLOPE_H, SLOPE.get_center().y)
	top.material_override = _ground_mat
	add_child(top)
	# 坡壁：土色，四面
	var wall := StandardMaterial3D.new()
	wall.albedo_color = Color8(104, 88, 62)
	wall.roughness = 1.0
	var c := SLOPE.get_center()
	for side: Array in [[Vector3(c.x, SLOPE_H / 2.0, SLOPE.end.y), Vector3(SLOPE.size.x, SLOPE_H, 0.05)], [Vector3(SLOPE.position.x, SLOPE_H / 2.0, c.y), Vector3(0.05, SLOPE_H, SLOPE.size.y)], [Vector3(SLOPE.end.x, SLOPE_H / 2.0, c.y), Vector3(0.05, SLOPE_H, SLOPE.size.y)]]:
		var mi := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = side[1]
		mi.mesh = b
		mi.position = side[0]
		mi.material_override = wall
		add_child(mi)


func _on_slope(p: Vector2) -> bool:
	return SLOPE.has_point(p)


# ---------- 擺件、大榕樹（像素紙片） ----------

static func pixel_material(tex: Texture2D, emission := 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = PIXEL_CARD
	m.set_shader_parameter("tex", tex)
	m.set_shader_parameter("emission", emission)
	return m


func _card(tex: Texture2D, pos: Vector3, shadow := true) -> Sprite3D:
	var s := Sprite3D.new()
	s.texture = tex
	s.pixel_size = 1.0 / 32.0
	s.centered = true
	s.offset = Vector2(0.0, tex.get_height() / 2.0)
	s.material_override = pixel_material(tex)
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.scale = Vector3(1.0, 1.0 / cos(deg_to_rad(PITCH)), 1.0)
	s.position = pos
	s.rotation.y = deg_to_rad(YAW)
	add_child(s)
	return s


func _build_props() -> void:
	for o: Dictionary in _area.get("objects", []):
		if o.get("hidden", false) or o.has("when") or o.get("behind", false):
			continue
		var art: String = o.get("art", o["id"])
		if o["id"] in COVERED_BY_MODEL:
			continue
		if art == "banyan":
			var rngb := RandomNumberGenerator.new()
			rngb.seed = 7
			add_child(Foliage.banyan(Vector3(28.5, 0.0, 14.6), rngb))
			continue
		if art == "banyan_roots":
			continue
		var path := PROPS + art + ".png"
		if not ResourceLoader.exists(path):
			continue
		var cells: Array = o["cells"]
		var c0: Array = cells[0]
		var c1: Array = cells[cells.size() - 1]
		var off: Array = o.get("offset", [0, 0])
		var x := (float(c0[0]) + float(c1[0])) / 2.0 + 0.5 + float(off[0]) / 32.0
		var z := float(c1[1]) + 1.0 + float(off[1]) / 32.0
		var lift := float(o.get("lift", 0)) / 32.0
		# 2D 的 lift 是畫面上往上抬；3D 裡是往上（樹上的布條、燈籠掛在樹冠下）。
		# 樹上的東西放到樹幹前面一點，免得被樹冠紙片吃掉。
		var hung := lift > 0.0
		var pos := Vector3(x, lift * 1.2 + _height_at(Vector2(x, z)), z + (0.3 if hung else 0.0))
		var s := _card(load(path), pos, not hung)
		if o.has("sway"):
			var sw: Dictionary = o["sway"]
			_sway.append([s, float(sw.get("amp", 2)) * 0.004, float(sw.get("period", 3.0))])
		if art == "v_lantern":
			var l := OmniLight3D.new()
			l.position = pos + Vector3(0, 0.5, 0.2)
			l.shadow_enabled = false
			add_child(l)
			_lanterns.append(l)
			(s.material_override as ShaderMaterial).set_shader_parameter("emission", 0.6)


## 地圖上的 T 是樹；北邊地圖外再補一片樹林，讓畫面上緣有景深；房子牆腳、路邊補矮叢（參考影片場景很滿）。
func _build_trees() -> void:
	var rows: Array = _area["rows"]
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261222
	var kinds := ["tree_chinaberry", "tree_pine", "tree_chinaberry", "tree_tallow", "tree_pine"]
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			if row[x] == "T":
				_tree(kinds[rng.randi_range(0, kinds.size() - 1)], Vector3(x + 0.5, 0.0, y + 0.5), rng)
	# 北邊地圖外補一片樹林（模型），讓畫面上緣有景深
	for i in 120:
		var x := rng.randf_range(-12.0, 76.0)
		var z := rng.randf_range(-16.0, 0.5)
		_tree(kinds[rng.randi_range(0, kinds.size() - 1)], Vector3(x, 0.0, z), rng, rng.randf_range(1.0, 1.5))
	# 草叢、灌木：草地格子，靠邊的地方密一點；不放在路邊和人站的地方
	for i in 420:
		var cx := rng.randi_range(0, 52)
		var cy := rng.randi_range(4, 33)
		var ch: String = String(rows[cy])[cx]
		if ch != "\"" or _map.is_blocked(Vector2i(cx, cy)) or _near_walk(Vector2i(cx, cy)):
			continue
		var edge := false
		for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var q := Vector2i(clampi(cx + d.x, 0, String(rows[0]).length() - 1), clampi(cy + d.y, 0, rows.size() - 1))
			if not String(rows[q.y])[q.x] in "\"^T":
				edge = true
		if not edge and rng.randf() > 0.4:
			continue
		var pick: String = ["grass_a", "grass_c", "grass_b", "bush_a", "grass_a", "bush_b"][rng.randi_range(0, 2 if not edge else 5)]
		var g := _instance_model("res://assets/models/%s/%s.glb" % [pick, pick])
		var pos := Vector2(cx + rng.randf(), cy + rng.randf())
		g.position = Vector3(pos.x, _height_at(pos), pos.y)
		g.rotation.y = rng.randf_range(0.0, TAU)
		add_child(g)


func _tree(id: String, pos: Vector3, rng: RandomNumberGenerator, k := 1.0) -> void:
	var t := _instance_model("res://assets/models/%s/%s.glb" % [id, id])
	t.position = pos + Vector3(0, _height_at(Vector2(pos.x, pos.z)), 0)
	t.rotation.y = rng.randf_range(0.0, TAU)
	t.scale *= k * rng.randf_range(0.9, 1.15)
	add_child(t)
	_swayers.append([t, rng.randf() * TAU, 0.012])


## 這格旁邊是路、石板地或人物站位：矮叢不要放（免得擋路或擋人）。
func _near_walk(cell: Vector2i) -> bool:
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var c := cell + Vector2i(dx, dy)
			var rows: Array = _area["rows"]
			if c.y < 0 or c.y >= rows.size() or c.x < 0 or c.x >= String(rows[0]).length():
				continue
			var ch: String = String(rows[c.y])[c.x]
			if ch in ".:=,+o@":
				return true
	for n: Dictionary in NPCS:
		if (n["pos"] as Vector2).distance_to(Vector2(cell) + Vector2(0.5, 0.5)) < 1.5:
			return true
	return false


# ---------- 人物 ----------

func _make_actor(id: String) -> Actor3D:
	var a := Actor3D.new()
	a.setup(ACTORS + id + ".png", ACTORS + id + ".json", PITCH)
	a.rotation.y = deg_to_rad(YAW)
	add_child(a)
	return a


func _build_actors() -> void:
	_hero = _make_actor("hero")
	for n: Dictionary in NPCS:
		var a := _make_actor(n["id"])
		var p: Vector2 = n["pos"]
		a.position = Vector3(p.x, _height_at(p), p.y)
		a.facing = n["face"]
		a.face_left = n.get("left", false)
		_npcs[n["id"]] = a
	_place_hero(_hero_pos)
	if _args.has("lineup"):
		_lineup()


## 人物一覽（看大小、動作速度合不合鏡頭）：17 人在村中心排三排，各自播一個動作。
const CAST := ["hero", "fisher_wife", "old_fisher", "lookout", "he_siniang", "a_you", "old_wang", "zhou_sao", "peddler", "stranger", "pirate_blade", "pirate_fork", "pirate_bow", "wu_san", "xiaoqi", "zhu_liu", "ma_ping"]


func _lineup() -> void:
	for id: String in _npcs:
		(_npcs[id] as Node3D).queue_free()
	_npcs.clear()
	var moves := ["idle", "walk", "attack", "battle_idle", "hit"]
	for i in CAST.size():
		var id: String = CAST[i]
		if id == "hero":
			continue
		var a := _make_actor(id)
		var p := Vector2(22.6 + (i % 6) * 1.7, 15.9 + (i / 6) * 1.6)
		a.position = Vector3(p.x, _height_at(p), p.y)
		a.facing = "side" if i % 3 != 1 else "down"
		a.forced = moves[i % moves.size()]
		_npcs[id + "_lineup"] = a


func _place_hero(p: Vector2) -> void:
	_hero_pos = p
	_hero.position = Vector3(p.x, _height_at(p), p.y)


func _can_stand(p: Vector2) -> bool:
	for d: Vector2 in [Vector2(-RADIUS, 0), Vector2(RADIUS, 0), Vector2(0, -RADIUS * 0.6), Vector2(0, RADIUS * 0.4)]:
		var q := p + d
		if _map.is_blocked(Vector2i(floori(q.x), floori(q.y))):
			return false
	for id: String in _npcs:
		var a: Node3D = _npcs[id]
		if Vector2(a.position.x, a.position.z).distance_to(p) < 0.62:
			return false
	return true


func _move_hero(dir: Vector2, delta: float) -> void:
	_hero.set_motion(dir)
	if dir == Vector2.ZERO:
		return
	var step := dir.normalized() * SPEED * delta
	var p := _hero_pos
	# 分軸走，貼著牆可以滑；上下土坡只能走石階
	if _can_stand(p + Vector2(step.x, 0)) and _slope_ok(p, p + Vector2(step.x, 0)):
		p.x += step.x
	if _can_stand(p + Vector2(0, step.y)) and _slope_ok(p, p + Vector2(0, step.y)):
		p.y += step.y
	_place_hero(p)


func _slope_ok(a: Vector2, b: Vector2) -> bool:
	if _on_slope(a) == _on_slope(b):
		return true
	return b.x > STAIRS_X.x and b.x < STAIRS_X.y and absf(b.y - SLOPE.end.y) < 0.6


func _talk() -> void:
	var face := Vector2(-1 if _hero.face_left else 1, 0) if _hero.facing == "side" else (Vector2(0, 1) if _hero.facing == "down" else Vector2(0, -1))
	var best := ""
	var best_d := 1.8
	for id: String in _npcs:
		var a: Node3D = _npcs[id]
		var to := Vector2(a.position.x, a.position.z) - _hero_pos
		var d := to.length()
		if d < best_d and to.normalized().dot(face) > 0.3:
			best = id
			best_d = d
	if best.is_empty():
		return
	var npc: Actor3D = _npcs[best]
	npc.face_toward(_hero_pos - Vector2(npc.position.x, npc.position.z))
	var event := Story.find_event("talk", best)
	if event.is_empty():
		event = {"id": "hd2d_hello", "steps": [{"say": best, "text": "……"}, {"end": true}]}
	_dialogue.play(event)


func _unhandled_input(event: InputEvent) -> void:
	if _dialogue.is_playing():
		return
	if event.is_action_pressed("ui_accept"):
		_talk()


# ---------- 鏡頭 ----------

func _build_camera() -> void:
	_cam = Camera3D.new()
	_cam.fov = FOV
	_cam.near = 2.0
	_cam.far = 200.0
	var attrs := CameraAttributesPractical.new()
	attrs.dof_blur_far_enabled = true
	attrs.dof_blur_near_enabled = true
	attrs.dof_blur_amount = 0.11
	_cam.attributes = attrs
	add_child(_cam)
	_update_camera(true)


func _cam_distance() -> float:
	var h := float(get_window().size.y)
	var units := h / UNIT_PX
	return units / (2.0 * tan(deg_to_rad(FOV / 2.0))) * _cam_dist_scale


func _cam_offset(d: float) -> Vector3:
	var pr := deg_to_rad(PITCH)
	return Vector3(0.0, sin(pr) * d, cos(pr) * d).rotated(Vector3.UP, deg_to_rad(YAW))


func _update_camera(snap: bool, delta := 0.0) -> void:
	var target := _hero_pos + Vector2(0, -1.2)
	target.x = clampf(target.x, 14.0, 58.0)
	target.y = clampf(target.y, 12.0, 27.0)
	if snap:
		_cam_focus = target
	else:
		_cam_focus = _cam_focus.lerp(target, 1.0 - exp(-delta * 4.0))
	var d := _cam_distance()
	var pr := deg_to_rad(PITCH)
	var focus3 := Vector3(_cam_focus.x, 0.8 + _height_at(_cam_focus) * 0.5, _cam_focus.y)
	_cam.position = focus3 + _cam_offset(d)
	_cam.rotation = Vector3(-pr, deg_to_rad(YAW), 0.0)
	_apply_dof(d)


## 移軸：焦點那一層清楚，畫面上半（遠）和最下緣（近）糊開；拉遠的鏡頭清楚的帶子跟著放寬。
func _apply_dof(d: float) -> void:
	var attrs := _cam.attributes as CameraAttributesPractical
	var k := _cam_dist_scale
	var dof: Dictionary = _preset.get("dof", {})
	attrs.dof_blur_amount = float(dof.get("amount", 0.11))
	attrs.dof_blur_far_distance = d + float(dof.get("far", 6.0)) * k
	attrs.dof_blur_far_transition = float(dof.get("far_t", 9.0)) * k
	attrs.dof_blur_near_distance = d - float(dof.get("near", 5.0)) * k * 1.5
	attrs.dof_blur_near_transition = float(dof.get("near_t", 3.0)) * k
	# 遠景潮霧：照離鏡頭的深度，焦點那一層以外才開始變淡（窄角鏡頭的距離差小，用一般的指數霧看不出遠近）
	if _env != null and _preset.has("depth_fog"):
		var f: Dictionary = _preset["depth_fog"]
		_env.fog_mode = Environment.FOG_MODE_DEPTH
		_env.fog_depth_begin = d + float(f["begin"]) * k
		_env.fog_depth_end = d + float(f["end"]) * k
		_env.fog_depth_curve = 1.6
		_env.fog_density = float(f["density"])


# ---------- 光影 ----------

func _apply_preset(id: String) -> void:
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LIGHTING))
	var p: Dictionary = all[id]
	_preset = p
	if _sun == null:
		_sun = DirectionalLight3D.new()
		_sun.shadow_enabled = true
		_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		_sun.directional_shadow_max_distance = 90.0
		add_child(_sun)
	var sun: Dictionary = p["sun"]
	_sun.rotation_degrees = Vector3(float(sun["pitch"]), float(sun["yaw"]), 0.0)
	_sun.light_color = _col(sun["color"])
	_sun.light_energy = float(sun["energy"])
	_sun.shadow_blur = float(sun.get("shadow_blur", 1.0))
	_sun.light_volumetric_fog_energy = 1.6
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = _col(p["sky"])
	var amb: Dictionary = p["ambient"]
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = _col(amb["color"])
	env.ambient_light_energy = float(amb["energy"])
	env.tonemap_mode = Environment.TONE_MAPPER_ACES  # AgX 會把顏色洗淡，ACES 對比和飽和比較像參考
	env.tonemap_exposure = float(p.get("exposure", 1.0))
	var fog: Dictionary = p["fog"]
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = _col(fog["color"])
	env.fog_density = float(fog["density"])
	env.fog_aerial_perspective = float(fog["aerial"])
	env.fog_sky_affect = 1.0
	env.fog_height = 1.5
	env.fog_height_density = 0.0
	if not _args.has("novol"):
		env.volumetric_fog_enabled = true
		env.volumetric_fog_density = float(fog["volumetric_density"])
		env.volumetric_fog_albedo = _col(fog["volumetric_albedo"])
		env.volumetric_fog_length = 70.0
		env.volumetric_fog_anisotropy = 0.55
		env.volumetric_fog_ambient_inject = 0.2
		env.volumetric_fog_sky_affect = 0.0
	env.ssr_enabled = true
	env.ssr_max_steps = 48
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.ssao_intensity = 1.6
	var glow: Dictionary = p["glow"]
	env.glow_enabled = true
	env.glow_intensity = float(glow["intensity"])
	env.glow_bloom = float(glow["bloom"])
	env.glow_hdr_threshold = float(glow["threshold"])
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true
	env.adjustment_color_correction = _grade_lut(p["grade"])
	if _env == null:
		var we := WorldEnvironment.new()
		we.name = "WorldEnvironment"
		add_child(we)
	_env = env
	($WorldEnvironment as WorldEnvironment).environment = env
	_apply_dof(_cam_distance())
	var sun_dir := -_sun.global_transform.basis.z  # 光行進方向
	_sea_mat.set_shader_parameter("sun_dir", -sun_dir.normalized())
	_sea_mat.set_shader_parameter("glint", float(p.get("sea_glint", 0.6)))
	_sea_mat.set_shader_parameter("glint_color", _col(sun["color"]))
	var gr: Dictionary = p.get("ground", {})
	_ground_mat.set_shader_parameter("ground_mul", _col(gr.get("mul", [1, 1, 1])))
	_ground_mat.set_shader_parameter("grass_mul", _col(gr.get("grass", [1, 1, 1])))
	_ground_mat.set_shader_parameter("sand_mul", _col(gr.get("sand", [1, 1, 1])))
	# 草叢、灌木模型跟草地一起調（清晨別太綠）
	var fol := _col(gr.get("foliage", [1, 1, 1]))
	for n: Node in get_children():
		var f := (n as Node3D).scene_file_path if n is Node3D else ""
		if "grass" in f or "bush" in f or "tree_" in f or "banyan" in f or "bamboo" in f:
			for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				for i in mi.mesh.get_surface_count():
					var bm := mi.get_surface_override_material(i) as BaseMaterial3D
					if bm != null:
						bm.albedo_color = Color(fol, bm.albedo_color.a)
	_build_particles(float(p.get("particles", 0.5)))
	var lan: Dictionary = p["lantern"]
	for l in _lanterns:
		l.light_color = _col(lan["color"])
		l.light_energy = float(lan["energy"])
		l.set_meta("base", l.light_energy)
		l.omni_range = float(lan["range"])
		l.light_volumetric_fog_energy = 2.0


## 空氣裡的浮塵（夕陽下亮的小點）和貼著地面、海面飄的薄霧團，跟著鏡頭焦點走。
func _build_particles(amount: float) -> void:
	if _particles != null:
		_particles.queue_free()
	_particles = Node3D.new()
	add_child(_particles)
	if amount <= 0.0:
		return
	var dust := GPUParticles3D.new()
	dust.amount = int(260 * amount)
	dust.lifetime = 9.0
	dust.preprocess = 9.0
	dust.visibility_aabb = AABB(Vector3(-25, -2, -20), Vector3(50, 12, 40))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(22.0, 3.0, 16.0)
	pm.gravity = Vector3(0.0, 0.01, 0.0)
	pm.spread = 180.0
	pm.initial_velocity_min = 0.0
	pm.initial_velocity_max = 0.06
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 0.15
	pm.turbulence_noise_speed = Vector3(0.05, 0.02, 0.05)
	pm.scale_min = 0.6
	pm.scale_max = 1.4
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0))
	fade.add_point(0.2, Color(1, 1, 1, 1))
	fade.add_point(0.8, Color(1, 1, 1, 1))
	fade.set_color(fade.get_point_count() - 1, Color(1, 1, 1, 0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	pm.color_ramp = ramp
	dust.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(0.06, 0.06)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_color = Color(1.0, 0.82, 0.55, 0.7)
	q.material = m
	dust.draw_pass_1 = q
	dust.position = Vector3(0, 2.0, 0)
	_particles.add_child(dust)
	# 薄霧團：大而淡，貼地慢慢飄
	var mist := GPUParticles3D.new()
	mist.amount = int(40 * amount)
	mist.lifetime = 16.0
	mist.preprocess = 16.0
	mist.visibility_aabb = AABB(Vector3(-30, -3, -25), Vector3(60, 8, 50))
	var mm := ParticleProcessMaterial.new()
	mm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	mm.emission_box_extents = Vector3(26.0, 0.3, 6.0)
	mm.gravity = Vector3.ZERO
	mm.direction = Vector3(-1.0, 0.0, 0.2)
	mm.initial_velocity_min = 0.1
	mm.initial_velocity_max = 0.3
	mm.scale_min = 0.8
	mm.scale_max = 1.8
	mm.color_ramp = ramp
	mist.process_material = mm
	var mq := QuadMesh.new()
	mq.size = Vector2(5.0, 2.2)
	var mmat := StandardMaterial3D.new()
	mmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mmat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mmat.vertex_color_use_as_albedo = true
	mmat.albedo_color = Color(0.85, 0.86, 0.9, 0.1)
	var puff := GradientTexture2D.new()  # 圓形漸淡，霧團才不會是一塊方片
	puff.fill = GradientTexture2D.FILL_RADIAL
	puff.fill_from = Vector2(0.5, 0.5)
	puff.fill_to = Vector2(1.0, 0.5)
	var pg := Gradient.new()
	pg.set_color(0, Color(1, 1, 1, 1))
	pg.set_color(1, Color(1, 1, 1, 0))
	puff.gradient = pg
	mmat.albedo_texture = puff
	mmat.proximity_fade_enabled = true
	mmat.proximity_fade_distance = 1.5
	mq.material = mmat
	mist.draw_pass_1 = mq
	mist.position = Vector3(6.0, 0.2, -14.0)  # 只在遠景（畫面上緣、海平面那一帶），近景不放
	_particles.add_child(mist)


func _col(a: Array) -> Color:
	return Color(float(a[0]), float(a[1]), float(a[2]))


## 調色表：跟 2D 版 shaders/scene_post.gdshader 的 grade() 同一組算法，做成 17³ 的 3D 查色表。
func _grade_lut(g: Dictionary) -> ImageTexture3D:
	var n := 17
	var lo := Vector3(g["lo"][0], g["lo"][1], g["lo"][2]) / 255.0
	var hi := Vector3(g["hi"][0], g["hi"][1], g["hi"][2]) / 255.0
	var sat := float(g.get("sat", 1.0))
	var expo := float(g.get("exp", 1.0))
	var imgs: Array[Image] = []
	for b in n:
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		for gi in n:
			for r in n:
				var x := Vector3(r, gi, b) / float(n - 1)
				var l := x.dot(Vector3(0.299, 0.587, 0.114))
				x = Vector3(l, l, l) + (x - Vector3(l, l, l)) * sat
				x = x * 0.95 * expo
				var out := Vector3()
				for k in 3:
					var v := clampf(x[k], 0.0, 1.0)
					v = v * v * (3.0 - 2.0 * v) * 0.5 + v * 0.5
					out[k] = lo[k] * 0.35 + v * (hi[k] - lo[k] * 0.35)
				img.set_pixel(r, gi, Color(out.x, out.y, out.z))
		imgs.append(img)
	var tex := ImageTexture3D.new()
	tex.create(Image.FORMAT_RGB8, n, n, n, false, imgs)
	return tex


# ---------- 每格 ----------

func _process(delta: float) -> void:
	_time += delta
	_ground_mat.set_shader_parameter("anim_time", _time)
	_sea_mat.set_shader_parameter("anim_time", _time)
	_sea_mat.set_shader_parameter("band_origin", Vector2(_cam.global_position.x, _cam.global_position.z))
	if _particles != null:
		_particles.position = Vector3(_cam_focus.x, 0.0, _cam_focus.y)
	for i in _foams.size():
		var fm := _foams[i].material_override as StandardMaterial3D
		fm.albedo_color.a = 0.55 + 0.35 * sin(_time * 1.2 + i * 1.7)
		_foams[i].scale = Vector3.ONE * (1.0 + 0.06 * sin(_time * 1.2 + i * 1.7))
	for w: Array in _swayers:
		var n: Node3D = w[0]
		var ph: float = w[1]
		var amp: float = w[2]
		n.rotation.z = sin(_time * 1.3 + ph) * amp + sin(_time * 3.1 + ph * 2.0) * amp * 0.3
		n.rotation.x = sin(_time * 0.9 + ph * 1.7) * amp * 0.5
	for s: Array in _sway:
		(s[0] as Sprite3D).rotation.z = sin(_time * TAU / float(s[2])) * float(s[1])
	for i in _lanterns.size():
		var l := _lanterns[i]
		l.light_energy = float(l.get_meta("base", 1.0)) * (1.0 + (sin(_time * 7.3 + i * 2.1) * 0.5 + sin(_time * 13.1 + i) * 0.3) * 0.04)
	if _tour_t >= 0.0:
		_tour(delta)
	elif not _dialogue.is_playing() and not _args.has("shot"):
		var dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down").rotated(-deg_to_rad(YAW))
		_move_hero(dir, delta)
	if not _args.has("shot"):
		_update_camera(false, delta)
	_fade_houses()
	if _args.has("fps"):
		_fps_t += delta
		if _fps_t > 1.0:
			_fps_t = 0.0
			print("FPS ", Engine.get_frames_per_second())


## 擋在鏡頭和主角之間的房子變半透明（主角在房子北邊、鏡頭在南邊斜上方）。
func _fade_houses() -> void:
	var head := Vector3(_hero_pos.x, 1.6 + _hero.position.y, _hero_pos.y)
	var feet := Vector3(_hero_pos.x, 0.3, _hero_pos.y)
	for h in _houses:
		var r: Rect2 = h.get_meta("rect")
		var top := float(h.get_meta("height"))
		var box := AABB(Vector3(r.position.x + 1.0, 0.0, r.position.y + 1.0), Vector3(r.size.x - 2.0, top, r.size.y - 2.0 + 1.0))
		var hit := box.intersects_segment(head, _cam.global_position) != null
		HouseBuilder.set_faded(h, hit)
	var fwd := -_cam.global_transform.basis.z
	var focus_depth := (Vector3(_cam_focus.x, 0.0, _cam_focus.y) - _cam.global_position).dot(fwd)
	var vp := get_viewport().get_visible_rect().size
	for f: Array in _fade_models:
		var box: AABB = f[1]
		var target := 1.0
		if _blocks_foreground(box, fwd, focus_depth, vp):
			target = 0.22  # 鏡頭前的前景房子：只留一點邊
		elif box.intersects_segment(head, _cam.global_position) != null:
			target = 0.45
		var node: Node3D = f[0]
		var cur := float(node.get_meta("fade_a", 1.0))
		var a := target if _args.has("shot") else move_toward(cur, target, get_process_delta_time() * 2.5)
		if is_equal_approx(a, cur) and node.has_meta("fade_a"):
			continue
		node.set_meta("fade_a", a)
		for m: BaseMaterial3D in f[2]:
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_HASH if a < 0.999 else int(m.get_meta("base_transparency"))
			m.albedo_color.a = a
	# 榕樹樹冠擋住主角時半透明（樹冠在 2.5 單位以上，主角站在冠下或冠後）
	if _models.has("banyan"):
		var b: Node3D = _models["banyan"]
		var crown := AABB(b.position + Vector3(-4.5, 4.6, -4.5), Vector3(9.0, 6.0, 8.5))
		var under := crown.intersects_segment(head, _cam.global_position) != null
		if under != _banyan_faded:
			_banyan_faded = under
			for m in _banyan_fade:
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_HASH if under else BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.albedo_color.a = 0.4 if under else 1.0


## 房子在主角（鏡頭焦點）前方、投影後蓋住畫面下緣中段一大塊時，算前景遮擋。
func _blocks_foreground(box: AABB, fwd: Vector3, focus_depth: float, vp: Vector2) -> bool:
	var near_depth := INF
	var r := Rect2()
	var first := true
	for i in 8:
		var c := box.get_endpoint(i)
		var d := (c - _cam.global_position).dot(fwd)
		near_depth = minf(near_depth, d)
		if d < 0.1:
			continue
		var sp := _cam.unproject_position(c) / vp
		if first:
			r = Rect2(sp, Vector2.ZERO)
			first = false
		else:
			r = r.expand(sp)
	# 整棟房子（地面上的四個角）都要在焦點前面，中景的房子不算
	var far_depth := -INF
	for c: Vector3 in [box.position, box.position + Vector3(box.size.x, 0, 0), box.position + Vector3(0, 0, box.size.z), box.position + Vector3(box.size.x, 0, box.size.z)]:
		far_depth = maxf(far_depth, (Vector3(c.x, 0.0, c.z) - _cam.global_position).dot(fwd))
	if first or far_depth > focus_depth - 0.5:
		return false
	var zone := Rect2(0.18, 0.62, 0.64, 0.38)
	var hit := r.intersection(zone)
	if _args.has("fadedbg"):
		print("fg ", box, " ", r, " ", hit.get_area() / zone.get_area())
	return hit.get_area() > zone.get_area() * 0.12


# ---------- 自動走一圈（錄影） ----------

const TOUR := [Vector2(27.6, 18.4), Vector2(21.5, 18.2), Vector2(19.5, 17.4), Vector2(23.0, 17.0), Vector2(26.5, 15.6), Vector2(31.5, 16.6), Vector2(35.5, 16.2), Vector2(37.2, 15.6), Vector2(33.0, 18.6), Vector2(40.0, 18.6), Vector2(48.0, 18.8), Vector2(55.0, 18.8), Vector2(56.6, 18.7)]
var _tour_i := 0
var _tour_talked := false


func _tour(delta: float) -> void:
	if _dialogue.is_playing():
		_hero.set_motion(Vector2.ZERO)
		_tour_t += delta
		if _tour_t > 2.2:
			_tour_t = 0.0
			var e := InputEventAction.new()
			e.action = "ui_accept"
			e.pressed = true
			Input.parse_input_event(e)
		return
	if _tour_i >= TOUR.size():
		if not _tour_talked:
			_tour_talked = true
			_hero.face_toward(Vector2(1, 0))
			_talk()
			_tour_t = 0.0
			return
		_hero.set_motion(Vector2.ZERO)
		_tour_t += delta
		if _tour_t > 2.5:
			get_tree().quit()
		return
	var goal: Vector2 = TOUR[_tour_i]
	var to := goal - _hero_pos
	if to.length() < 0.15:
		_tour_i += 1
		return
	var before := _hero_pos
	_move_hero(to.normalized(), delta)
	if _hero_pos.distance_to(before) < 0.001:
		_tour_i += 1  # 卡住就跳下一個點


# ---------- 截圖 ----------

func _run_shots(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var only: String = _args.get("only", "")
	for s: Dictionary in SHOTS:
		if not only.is_empty() and not String(s["name"]).begins_with(only):
			continue
		_place_hero(s["hero"])
		_hero.face_toward(s["face"])
		_cam_dist_scale = float(s.get("dist", 1.0))
		_hero_pos = s["hero"]
		_cam_focus = s["focus"]
		var save_focus: Vector2 = s["focus"]
		if s.get("talk", false):
			_talk()
		for i in 40:
			_cam_focus = save_focus
			_place_hero(_hero_pos)
			var pr := deg_to_rad(PITCH)
			var d := _cam_distance()
			_cam.position = Vector3(save_focus.x, 0.8, save_focus.y) + _cam_offset(d)
			_cam.rotation = Vector3(-pr, deg_to_rad(YAW), 0.0)
			_apply_dof(d)
			if s.get("talk", false) and i == 20:
				_dialogue.call("_unhandled_input", _fake_accept())  # 讓第一句打完字
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		img.save_png("%s/%s_%s.png" % [dir, s["name"], preset_id])
		print("saved ", s["name"])
		if s.get("talk", false):
			while _dialogue.is_playing():
				_dialogue.call("_unhandled_input", _fake_accept())
				await get_tree().process_frame
				await get_tree().process_frame
	get_tree().quit()


func _fake_accept() -> InputEventAction:
	var e := InputEventAction.new()
	e.action = "ui_accept"
	e.pressed = true
	return e
