extends Node2D
## 城鎮場景：讀 data/maps 的地圖資料（ADR 0016），主角走動、和人說話、調查物件、進門換地圖、奪舍花奴。
## 方向鍵移動（按住會一直走），確認鍵（Enter／空白）和面前的人說話或調查面前的東西。
## 覺醒後面對花奴按 Q 附身，附身中再按 Q 回本體（規則見 ADR 0006）；附身的貓能鑽「C」格的縫到別張地圖。
## 960×540、每格 32 像素、角色 64×96 腳踩一格（漁港開場設計書第 0 節）；地圖比畫面大時鏡頭跟著捲動，
## 比畫面小（室內）時置中。畫面是程式畫的佔位美術（AreaPainter），正式圖進 assets/ 就換上。

const TownMap := preload("res://src/town/town_map.gd")
const Possession := preload("res://src/town/possession.gd")
const Area := preload("res://src/town/area_data.gd")
const Pal := preload("res://src/art/palette.gd")
const Painter := preload("res://src/art/area_painter.gd")
const Art := preload("res://src/art/art_library.gd")
const Lighting := preload("res://scenes/town/town_lighting.gd")
const Drawer := preload("res://src/art/actor_drawer.gd")
const RenderSettings := preload("res://src/art/render_settings.gd")
const REFLECT_SHADER := preload("res://shaders/reflection.gdshader")
const GroundField := preload("res://src/art/ground_field.gd")
const GROUND_SHADER := preload("res://shaders/ground.gdshader")
const Screen := preload("res://src/core/screen.gd")
const BATTLE_SCENE := "res://scenes/battle/battle.tscn"
const CELL_SIZE := Screen.CELL
const CAT_ID := "cat"
const HERO_ID := "hero"
## 新局從序章的夢開始；看過夢（或讀舊存檔）從鄭家開始。
const DREAM_AREA := "dream_market"
const FIRST_AREA := "house_zheng"
const DEFAULT_TIME := "dawn"
const MOVE_TIME := 0.16  # 走一格要幾秒
const MOVES := {
	"ui_left": Vector2i.LEFT,
	"ui_right": Vector2i.RIGHT,
	"ui_up": Vector2i.UP,
	"ui_down": Vector2i.DOWN,
}
const OVERRUN_EVENT := {
	"steps": [
		{"say": "narrator", "text": "貓的身子忽然一沉，你被硬生生甩回自己的軀殼。胸口一陣翻湧，嘴裡全是血腥味。"},
	],
}

var _area_id := ""
var _area: Dictionary = {}
var _map: TownMap
var _possession: Possession = Possession.new()
var _player_cell := Vector2i.ZERO
var _cat_cell := Vector2i.ZERO
var _facing := Vector2i.DOWN
var _npc_facing: Dictionary = {}  # NPC id -> 面向
var _slides: Dictionary = {}  # 演出「走到」時人正在路上：id -> {from, to（像素）, t0, seconds}
var _riding: Dictionary = {}  # 演出「騎馬」：騎在馬上的人 id -> true（畫 <id>_ride 的動畫圖）
var _horses: Array = []  # 演出「下馬」後拴在一旁的馬：[{id（馬的動畫圖）, cell, side}]；換地圖、換時段就清掉
var _water: Dictionary = {}  # 會動的水面：圖塊名字 -> [格子]（AreaPainter.water_frame_cells）
var _lit_lanterns: Array = []  # 現在亮著的燈籠（_active_lanterns 的結果），換時段時比對要不要重建光影層
var _npc_overrides: Dictionary = {}  # 演出搬動過的人：id -> 格子，或 null（離開）；換地圖、換時段就清掉
var _ground: Texture2D
var _ground_is_art := false
var _ground_layer: ColorRect = null
var _shadow_layer: Node2D = null   # 地上的影子那一層（不吃光）
var _reflect_layer: Node2D = null  # 水面倒影那一層（地面之上、影子之下）   # 室外地面用 shader 畫時的那一層（畫在 Town 自己的 _draw 底下）
var _props: Array = []
var _camera: Camera2D
var _lighting: Lighting
var _hero_side := 1  # 主角最後朝左（-1）或朝右（1）；側面圖朝上、朝下時沿用
var _cat_side := -1
var _time := 0.0
var _returning_from_cat := false  # 附身被強制甩回本體，那段旁白播完要接「回到本體」的劇情
var _area_changed_in_event := false  # 劇情中「換場」過，劇情結束後要跑新地圖的進入劇情
var _shake_left := 0.0
var _busy := false  # 正在換地圖
var _stage := StageActions.new()  # 劇本「動作」的演出狀態
var _barks := Barks.new()  # 走過村民身邊時頭上的短句
var _path: Array = []  # 滑鼠點地走路：還要走的方向
var _path_goal := Vector2i(-1, -1)  # 點的那一格（畫目的地記號）
var _path_then := Vector2i(-1, -1)  # 走到後要面向並交談／調查的格子
var _cam_active := false  # 劇本「鏡頭」接管時，鏡頭不跟著主角
var _cam_pos := Vector2.ZERO
var _cam_zoom := 1.0
var _actor_scale := Art.town_actor_scale()

## 畫面上的位置（畫素）。邏輯格子一變，這裡在 MOVE_TIME 內追上去。
var _player_pos := Vector2.ZERO
var _cat_pos := Vector2.ZERO
var _move_from := Vector2.ZERO
var _move_to := Vector2.ZERO
var _move_t := 1.0
var _step_count := 0
var _queued := Vector2i.ZERO

@onready var _dialogue = $DialogueBox
@onready var _hud = $Hud


func _ready() -> void:
	var state := GameState.data
	if state.town_area.is_empty():
		state.town_area = FIRST_AREA if GameState.get_flag("prologue_seen") else DREAM_AREA
		state.hero_area = state.town_area
	if state.hero_area.is_empty():
		state.hero_area = state.town_area
	_possession.resume(state)
	_camera = Camera2D.new()
	add_child(_camera)
	_camera.make_current()
	_dialogue.finished.connect(_on_dialogue_finished)
	_dialogue.director = self
	_enter(state.town_area, state.town_cat_cell if _possession.active else state.town_player_cell)
	var won := GameState.take_battle_won()
	if not won.is_empty() and not Story.find_event("battle_won", won).is_empty():
		_try_event("battle_won", won)
	else:
		_try_event("enter_area", _area_id)
	_refresh()


## 現在的時段（光影、人的站位都看它）。
func time_of_day() -> String:
	return str(GameState.get_flag("time_of_day", DEFAULT_TIME))


## 換到某張地圖。cell 是被控制的角色（主角或附身的貓）要站的格子；NO_CELL 用地圖的出生點。
func _enter(area_id: String, cell: Vector2i, facing := Vector2i.ZERO) -> void:
	var state := GameState.data
	_area_id = area_id
	_area = Area.load_area(area_id)
	# 室內這一版不動（家具還是舊比例），人物縮放只用在室外（設計稿 11 第 0 節）
	_actor_scale = 1.0 if _area.get("indoor", false) else Art.town_actor_scale()
	state.town_area = area_id
	_map = Area.build_map(_area)
	_npc_overrides.clear()
	_clear_stage_riders()
	_water = Painter.water_frame_cells(_area)
	_barks.clear()
	var start := cell if cell != state.NO_CELL else Area.cell(_area.get("spawn", [1, 1]))
	if _possession.active:
		_cat_cell = start
		state.cat_area = area_id
		state.town_cat_cell = start
		_player_cell = state.town_player_cell
	else:
		_player_cell = start
		state.hero_area = area_id
		state.town_player_cell = start
	if facing != Vector2i.ZERO:
		_facing = facing
	_place_npcs()
	_player_pos = _cell_pos(_player_cell)
	_cat_pos = _cell_pos(_cat_cell)
	_move_t = 1.0
	_ground = Art.background(area_id)
	_ground_is_art = _ground != null
	_setup_ground_layer()
	if not _ground_is_art and _ground_layer == null:
		_ground = ImageTexture.create_from_image(Painter.ground_image(_area, CELL_SIZE))
	_props = Painter.props(_area, CELL_SIZE)
	_setup_camera()
	_setup_lighting()
	Game.set_mood("possess" if _possession.active else "day")
	_refresh()


## 這張地圖上該站哪些人：照地圖資料的作息（時段、旗標），再套上演出搬動過的位置。
func _place_npcs() -> void:
	for c: Vector2i in _map.npc_cells().keys():
		_map.remove_npc(c)
	var state := GameState.data
	for npc: Dictionary in Area.npcs_for(_area, time_of_day(), Story.conditions_hold):
		if npc["id"] == CAT_ID and (_possession.active or not state.cat_area.is_empty()):
			continue
		if _npc_overrides.has(npc["id"]) or _occupied(npc["cell"]):
			continue
		_map.place_npc(npc["id"], npc["cell"])
	for npc_id: String in _npc_overrides:
		var cell: Variant = _npc_overrides[npc_id]
		if cell != null:
			_map.place_npc(npc_id, cell)
	# 附身過的貓留在附身結束的地方（同一張地圖才放）；被附身中的貓由玩家控制，不算 NPC
	if not _possession.active and state.cat_area == _area_id and _map.npc_at(state.town_cat_cell).is_empty():
		_map.place_npc(CAT_ID, state.town_cat_cell)
	var cat_cell: Variant = _map.cell_of_npc(CAT_ID)
	if cat_cell != null:
		_cat_cell = cat_cell
		_cat_pos = _cell_pos(_cat_cell)


func _occupied(cell: Vector2i) -> bool:
	return _hero_here() and cell == _player_cell


## 主角本體在不在現在這張地圖（附身的貓跑到別張地圖時不在）。
func _hero_here() -> bool:
	return GameState.data.hero_area == _area_id and not _area.get("cutscene", false)


func _setup_camera() -> void:
	var map_px := Vector2(Area.size_of(_area) * CELL_SIZE)
	var margin := (Screen.SIZE - map_px).max(Vector2.ZERO) / 2.0
	_camera.limit_left = int(-margin.x)
	_camera.limit_top = int(-margin.y)
	_camera.limit_right = int(map_px.x + margin.x)
	_camera.limit_bottom = int(map_px.y + margin.y)
	_update_camera()
	_camera.reset_smoothing()


func _update_camera() -> void:
	var focus := _cat_pos if _possession.active else _player_pos
	_camera.position = (focus + Vector2(CELL_SIZE, CELL_SIZE) / 2.0).round()
	if _cam_active:
		_camera.position = _cam_pos.round()
	_camera.zoom = Vector2(_cam_zoom, _cam_zoom)
	if _shake_left > 0.0:
		_camera.offset = Vector2(randf_range(-6, 6), randf_range(-4, 4)).round()
	else:
		_camera.offset = Vector2.ZERO


## 光影層：燈籠、窗光、整體色調。每換一張地圖重建一次。
func _setup_lighting() -> void:
	if _lighting != null:
		_lighting.queue_free()
	var lanterns: Array = []
	var sea_lanterns: Array = []
	_lit_lanterns = _active_lanterns()
	for entry: Dictionary in _lit_lanterns:
		var cell: Vector2i = entry["cell"]
		var world := Vector2(cell * CELL_SIZE) + Vector2(CELL_SIZE / 2.0, CELL_SIZE * 0.3)
		lanterns.append(world)
		# 倒影：燈底下往下找最近的一格海，倒影畫在那格（海岸線是照格子看，不是一條水平線）
		for down in range(1, 5):
			if Area.char_at(_area, cell + Vector2i(0, down)) == "~":
				sea_lanterns.append(Vector2(world.x, (cell.y + down) * CELL_SIZE + CELL_SIZE * 0.8))
				break
	var windows: Array = []
	for prop: Dictionary in _props:
		if prop["kind"] == "building":
			windows.append_array(Painter.window_centers(prop, CELL_SIZE))
	var map_px := Vector2(Area.size_of(_area) * CELL_SIZE)
	var bird_line := float(_area.get("bird_line", -100))   # 海鳥飛過的高度（格）
	_lighting = Lighting.new()
	add_child(_lighting)
	light_mask = (1 if RenderSettings.on("point_light_shading") else 0) | Lighting.MASK_SUN   # 房子、物件、人吃太陽光；地面那層只吃燈籠（見 town_lighting.gd）
	_lighting.setup(lanterns, sea_lanterns, windows, map_px, bird_line * CELL_SIZE, CELL_SIZE / 32.0)
	_lighting.apply(time_of_day())
	_lighting.set_fog_visible(not _area.get("indoor", false))
	_update_sound(time_of_day())


func _unhandled_input(event: InputEvent) -> void:
	if _busy or _dialogue.is_playing() or Game.is_changing_scene or _area.get("cutscene", false):
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		click_cell(Vector2i((get_global_mouse_position() / CELL_SIZE).floor()))
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
		open_menu()
		return
	for action: String in MOVES:
		if event.is_action_pressed(action) and not event.is_echo():
			_stop_path()
			if _is_moving():
				_queued = MOVES[action]
			else:
				_move(MOVES[action])
			return
	if event.is_action_pressed("ui_accept"):
		_interact_front()
	elif event.is_action_pressed("ui_cancel") and not _is_moving():
		open_menu()
	elif event.is_action_pressed("possess"):
		if _possession.active:
			_release()
		elif _hero_here() and _map.npc_at(_player_cell + _facing) == CAT_ID and GameState.get_flag("possession_awakened") \
				and not GameState.get_flag("carrying_clams", false):
			_possess()


## 面前有人就交談、有東西就調查（Enter 和滑鼠點都走這裡）。
func _interact_front() -> void:
	var front := _controlled_cell() + _facing
	var npc := _map.npc_at(front)
	if not npc.is_empty():
		_npc_facing[npc] = -_facing  # 被搭話的人轉過來面對你
		_try_event("talk", npc)
	elif not _map.object_at(front).is_empty():
		_try_event("inspect", _map.object_at(front))


## 滑鼠點了地圖上一格：點空地就走過去；點人或東西就走到旁邊、轉過去、交談或調查。
func click_cell(cell: Vector2i) -> void:
	if not _map.in_bounds(cell):
		return
	_stop_path()
	var me := _controlled_cell()
	var small := _possession.active
	var avoid: Array = [_player_cell] if _possession.active and _hero_here() else []
	var target_thing := not _map.npc_at(cell).is_empty() or not _map.object_at(cell).is_empty()
	if target_thing:
		var best: Array = []
		var found := false
		for dir: Vector2i in [Vector2i.DOWN, Vector2i.UP, Vector2i.LEFT, Vector2i.RIGHT]:
			var beside := cell + dir
			if beside == me:
				best = []
				found = true
				break
			var p := _map.path(me, beside, small, avoid)
			if not p.is_empty() and (not found or p.size() < best.size()):
				best = p
				found = true
		if not found:
			return
		_path = best
		_path_then = cell
		_path_goal = cell
	else:
		_path = _map.path(me, cell, small, avoid)
		if _path.is_empty():
			return
		_path_goal = cell
	if not _is_moving():
		_continue_walking()


func _stop_path() -> void:
	_path.clear()
	_path_goal = Vector2i(-1, -1)
	_path_then = Vector2i(-1, -1)


## 存檔前把現在站的位置寫回狀態（平常只有換地圖、開戰時才寫）。
func sync_to_state() -> void:
	var state := GameState.data
	if _hero_here():
		state.town_player_cell = _player_cell
	if _possession.active:
		state.town_cat_cell = _cat_cell


## Esc 打開選單：背包、人物、存檔、讀檔、難度、回標題。
func open_menu() -> void:
	sync_to_state()
	var menu := GameMenu.new()
	add_child(menu)
	menu.open(GameMenu.TOWN_TABS)
	_busy = true
	await menu.closed
	_busy = false
	_refresh()


func _process(delta: float) -> void:
	_time += delta
	if _ground_layer != null:
		var gmat := _ground_layer.material as ShaderMaterial
		gmat.set_shader_parameter("anim_time", _time)
		if _lighting != null:
			var g: Dictionary = _lighting.glint()
			gmat.set_shader_parameter("glint_k", g["k"])
			gmat.set_shader_parameter("glint_color", Vector3(g["color"].r, g["color"].g, g["color"].b))
			var view_left := (get_viewport().get_canvas_transform().affine_inverse() * Vector2.ZERO).x
			gmat.set_shader_parameter("glint_x", view_left + Screen.SIZE.x * 0.68)
	if _reflect_layer != null:
		(_reflect_layer.material as ShaderMaterial).set_shader_parameter("anim_time", _time)
		_reflect_layer.queue_redraw()
	_shake_left = maxf(0.0, _shake_left - delta)
	if _is_moving():
		# 搬蛤蜊筐時走得慢一半（村務，設計書 5.1）
		var slow := 2.0 if GameState.get_flag("carrying_clams", false) and not _possession.active else 1.0
		_move_t = minf(1.0, _move_t + delta / (MOVE_TIME * slow))
		var pos := _move_from.lerp(_move_to, _move_t)
		if _possession.active:
			_cat_pos = pos
		else:
			_player_pos = pos
		if not _is_moving():
			_arrived()
	_update_camera()
	queue_redraw()
	if _shadow_layer != null:
		_shadow_layer.queue_redraw()


func _is_moving() -> bool:
	return _move_t < 1.0


## 走完一格：踩到門或貓洞就換地圖；否則有排隊的方向就走那邊，按住方向鍵就繼續走。
func _arrived() -> void:
	var here := _controlled_cell()
	if not _possession.active and not _dialogue.is_playing():
		_barks.on_step(here, _map.npc_cells(), _time, Story.conditions_hold)
	var link := Area.crawl_at(_area, here) if _possession.active else Area.door_at(_area, here)
	if not link.is_empty() and not _dialogue.is_playing():
		_go_through(link)
		return
	if _possession.active:
		var listened := Area.listen_at(_area, here)
		if not listened.is_empty() and _map.cell_of_npc(listened) != null:
			_try_event("talk", listened)
			if _dialogue.is_playing():
				_queued = Vector2i.ZERO
				return
	_continue_walking()


func _continue_walking() -> void:
	if _dialogue.is_playing() or Game.is_changing_scene or _busy:
		_queued = Vector2i.ZERO
		_stop_path()
		return
	var next := _queued
	_queued = Vector2i.ZERO
	if next == Vector2i.ZERO:
		for action: String in MOVES:
			if Input.is_action_pressed(action):
				next = MOVES[action]
				break
	if next != Vector2i.ZERO:
		_stop_path()
		_move(next)
		return
	if not _path.is_empty():
		var before := _controlled_cell()
		_move(_path.pop_front())
		if _controlled_cell() == before:
			_stop_path()  # 路上被人擋住了
		return
	if _path_then.x >= 0:
		var d := _path_then - _controlled_cell()
		if absi(d.x) + absi(d.y) == 1:
			_facing = d
			if d.x != 0:
				if _possession.active:
					_cat_side = d.x
				else:
					_hero_side = d.x
			_stop_path()
			_interact_front()
			return
	_stop_path()


## 穿過門（主角）或鑽過縫（附身的貓）到另一張地圖，進去後跑那張地圖的「進入」劇情。
func _go_through(link: Dictionary) -> void:
	_busy = true
	_queued = Vector2i.ZERO
	_stop_path()
	Sound.sfx("door")
	await Game.fade_to(1.0, 0.25)
	var facing: Vector2i = Area.FACINGS.get(link.get("facing", ""), _facing)
	_enter(link["to"], Area.cell(link["at"]), facing)
	await Game.fade_to(0.0, 0.25)
	_busy = false
	_try_event("enter_area", _area_id)


func _controlled_cell() -> Vector2i:
	return _cat_cell if _possession.active else _player_cell


func _move(direction: Vector2i) -> void:
	_facing = direction
	if direction.x != 0:
		if _possession.active:
			_cat_side = direction.x
		else:
			_hero_side = direction.x
	var from_cell := _controlled_cell()
	if _possession.active:
		var target := _cat_cell + direction
		if not (_hero_here() and target == _player_cell) and _map.npc_at(target).is_empty() and _map.can_enter(target, true):
			_cat_cell = target
			GameState.data.town_cat_cell = target
			GameState.set_flag("cat_high", _is_high(target))
			_start_tween(from_cell, target)
			if _possession.take_step(GameState.data):
				_overrun()
	else:
		var target := _player_cell + direction
		if _map.can_enter(target):
			_player_cell = target
			GameState.data.town_player_cell = target
			_start_tween(from_cell, target)
	_refresh()


## 貓站在高處（木箱、屋簷）：劇本用旗標 cat_high 判斷偷聽成不成立（設計書 1.4）。
func _is_high(cell: Vector2i) -> bool:
	for c: Variant in _area.get("high_cells", []):
		if Area.cell(c) == cell:
			return true
	return false


func _start_tween(from_cell: Vector2i, to_cell: Vector2i) -> void:
	_move_from = _cell_pos(from_cell)
	_move_to = _cell_pos(to_cell)
	_move_t = 0.0
	_step_count += 1


func _possess() -> void:
	_map.remove_npc(_cat_cell)
	_possession.start(GameState.data)
	GameState.data.cat_area = _area_id
	GameState.data.town_cat_cell = _cat_cell
	_facing = _npc_facing.get(CAT_ID, _facing)
	Game.set_mood("possess")
	Sound.sfx("possess", 0.0)
	_refresh()


func _release() -> void:
	_possession.release(GameState.data)
	await _back_to_body()
	_try_event("return_body", "")


## 步數用完被甩回本體：先回本體，播反噬旁白，旁白結束再接「回到本體」的劇情。
func _overrun() -> void:
	_queued = Vector2i.ZERO
	await _back_to_body()
	_returning_from_cat = true
	_dialogue.play(OVERRUN_EVENT)


## 附身結束：鏡頭回到主角。貓在只有貓能去的地方、或主角走不到牠身邊，就讓牠回作息的位置，之後還能再附身。
func _back_to_body() -> void:
	var state := GameState.data
	_move_t = 1.0
	_npc_facing[CAT_ID] = _facing
	var stranded: bool = _area.get("cat_only", false) or _map.is_crawl(_cat_cell) or state.hero_area != _area_id \
			or not _map.can_reach_beside(_player_cell, _cat_cell)
	if stranded:
		state.cat_area = ""
		state.town_cat_cell = state.NO_CELL
	_facing = Vector2i.DOWN
	GameState.set_flag("cat_high", false)
	if state.hero_area != _area_id:
		_busy = true
		await Game.fade_to(1.0, 0.25)
		_enter(state.hero_area, state.town_player_cell)
		await Game.fade_to(0.0, 0.25)
		_busy = false
	else:
		_place_npcs()
	Game.set_mood("day")
	_refresh()


## 劇本演出裡跟場景有關的部分（DialogueBox 交過來的，ADR 0015）。
func perform_direction(step: Dictionary) -> void:
	match step["direct"]:
		"time":
			_npc_overrides.clear()
			_clear_stage_riders()
			GameState.data.cat_area = ""
			if _active_lanterns() != _lit_lanterns:
				_setup_lighting()   # 換時段後要亮的燈不一樣（例如落海的引潮燈只在那一夜）
			_lighting.apply(step["value"])
			_update_sound(String(step["value"]))
			_place_npcs()
			await get_tree().create_timer(0.3).timeout
		"shake":
			_shake_left = step["seconds"]
			await get_tree().create_timer(step["seconds"]).timeout
		"appear", "walk":
			var target := Vector2i(int(step["cell"][0]), int(step["cell"][1]))
			if step["actor"] == HERO_ID:
				_player_cell = target
				_player_pos = _cell_pos(target)
				GameState.data.town_player_cell = target
			else:
				var from: Variant = _actor_pixel(step["actor"])
				_npc_overrides[step["actor"]] = target
				_place_npcs()
				if step["direct"] == "walk" and from != null:
					_start_slide(step["actor"], from, _cell_pos(target))
			if step["direct"] == "walk":
				# 騎馬的人一起出發：不等他走到，下一行馬上接著跑（通常是下一個騎手和鏡頭平移）
				await get_tree().create_timer(0.15 if _riding.has(step["actor"]) else MOVE_TIME * 2).timeout
		"ride":
			_riding[step["actor"]] = true
		"dismount":
			_riding.erase(step["actor"])
			var cell: Variant = _map.cell_of_npc(step["actor"])
			if cell is Vector2i:
				var at: Vector2i = Area.cell(step["horse"]) if step.has("horse") else (cell as Vector2i) + Vector2i.LEFT
				_horses.append({"id": _horse_of(step["actor"]), "cell": at, "side": 1 if _facing_of(step["actor"]).x >= 0 else -1})
		"leave":
			_npc_overrides[step["actor"]] = null
			_place_npcs()
		"face":
			var facing: Vector2i = Area.FACINGS[step["facing"]]
			if step["actor"] == HERO_ID:
				_facing = facing
				_hero_side = facing.x if facing.x != 0 else _hero_side
			else:
				_npc_facing[step["actor"]] = facing
		"area":
			await Game.fade_to(1.0, 0.3)
			if _possession.active:
				_possession.release(GameState.data)
			var cell: Vector2i = GameState.data.NO_CELL
			if step.has("cell"):
				cell = Vector2i(int(step["cell"][0]), int(step["cell"][1]))
			GameState.data.hero_area = step["area"]
			_enter(step["area"], cell)
			_area_changed_in_event = true
			await Game.fade_to(0.0, 0.3)
		"heal":
			GameState.heal_hero()
		"sound":
			pass  # 音效由對話框播（Sound.sfx），字幕也在那裡
		"camera":
			await _direct_camera(step)
		"shop":
			var panel := ShopPanel.new()
			add_child(panel)
			panel.open(step["id"])
			await panel.closed
		"seaview":
			var view := SeaView.new()
			add_child(view)
			await view.play(float(step["seconds"]), time_of_day(), String(step.get("foreground", "")))
		"minigame":
			var game := FishFlip.new()
			add_child(game)
			game.start()
			var won: bool = await game.finished
			GameState.set_flag("minigame_" + String(step["id"]), "won" if won else "quit")
		"act":
			await _direct_act(step)
	_refresh()


## 劇本的「鏡頭」：推近（到人物或格子）、拉遠、平移（幾格）、回來。事件結束時自動回到主角身上。
func _direct_camera(step: Dictionary) -> void:
	var seconds: float = step.get("seconds", 1.0)
	var from_pos := _camera.position if _cam_active else _camera.get_screen_center_position()
	var from_zoom := _cam_zoom
	var to_pos := from_pos
	var to_zoom := from_zoom
	var target: Variant = null
	if step.has("actor"):
		target = _actor_pixel(step["actor"])
	elif step.has("cell"):
		target = _cell_pos(Vector2i(int(step["cell"][0]), int(step["cell"][1])))
	match step["mode"]:
		"push":
			to_zoom = 1.6
			if target is Vector2:
				to_pos = target + Vector2(CELL_SIZE / 2.0, -CELL_SIZE * 0.5)
		"pull":
			to_zoom = 0.75
			if target is Vector2:
				to_pos = target
		"pan":
			var cells: Array = step.get("cell", [0, 0])
			to_pos = from_pos + Vector2(cells[0], cells[1]) * CELL_SIZE
		"reset":
			var focus := _cat_pos if _possession.active else _player_pos
			to_pos = focus + Vector2(CELL_SIZE, CELL_SIZE) / 2.0
			to_zoom = 1.0
		"overview":
			# 整張地圖的遠景（彩蛋 E2：坐在舢板上看海）
			var map_px := Vector2(Area.size_of(_area) * CELL_SIZE)
			to_pos = map_px / 2.0
			to_zoom = minf(Screen.SIZE.x / map_px.x, Screen.SIZE.y / map_px.y)
			_camera.limit_left = -100000
			_camera.limit_top = -100000
			_camera.limit_right = 100000
			_camera.limit_bottom = 100000
	_cam_active = true
	_cam_pos = from_pos
	var tween := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_method(func(t: float) -> void:
		_cam_pos = from_pos.lerp(to_pos, t)
		_cam_zoom = lerpf(from_zoom, to_zoom, t), 0.0, 1.0, seconds)
	await tween.finished
	if step["mode"] == "reset":
		_cam_active = false


## 劇本的「動作」：人不在這張地圖上就略過。
func _direct_act(step: Dictionary) -> void:
	var actor_id: String = step["actor"]
	var pos: Variant = _actor_pixel(actor_id)
	if pos == null:
		return
	var target: Variant = _actor_pixel(step["target"]) if step.has("target") else null
	var action: String = step["action"]
	if target is Vector2 and action in ["look", "turn_away", "block", "throw", "hand", "support", "nuzzle"]:
		var d: Vector2 = (target as Vector2) - (pos as Vector2)
		var face := Vector2i(signi(roundi(d.x)), 0) if absf(d.x) >= absf(d.y) else Vector2i(0, signi(roundi(d.y)))
		if action == "turn_away":
			face = -face
		_set_facing(actor_id, face)
	elif action == "turn":
		_set_facing(actor_id, -_facing_of(actor_id))
	if action == "draw_blade" and actor_id == HERO_ID:
		GameState.set_flag("pose_hero", "blade")
	var seconds := _stage.start(actor_id, action, pos, target, _time)
	await get_tree().create_timer(seconds).timeout


## 劇本事件結束：鏡頭回到主角、演出位移與姿勢還原（對話框呼叫）。
func end_directions() -> void:
	_stage.clear()
	_cam_active = false
	_cam_zoom = 1.0
	_setup_camera()


func _actor_pixel(actor_id: String) -> Variant:
	if actor_id == HERO_ID:
		return _player_pos if _hero_here() else null
	if actor_id == CAT_ID and _possession.active:
		return _cat_pos
	var cell: Variant = _map.cell_of_npc(actor_id)
	return _npc_pos(actor_id, cell) if cell is Vector2i else null


## 人在畫面上的位置：正在「走到」的路上就照時間內插，不然就是站的那格。
func _npc_pos(npc_id: String, cell: Vector2i) -> Vector2:
	if not _slides.has(npc_id):
		return _cell_pos(cell)
	var slide: Dictionary = _slides[npc_id]
	var k := clampf((_time - float(slide["t0"])) / float(slide["seconds"]), 0.0, 1.0)
	if k >= 1.0:
		_slides.erase(npc_id)
		return _cell_pos(cell)
	return (slide["from"] as Vector2).lerp(slide["to"], k)


## 騎馬的每格比走路快（設計書 3.8：從霧裡騎馬進村）。
const RIDE_TIME := 0.1


func _start_slide(npc_id: String, from: Vector2, to: Vector2) -> void:
	var cells := from.distance_to(to) / CELL_SIZE
	if cells < 0.5:
		return
	_slides[npc_id] = {"from": from, "to": to, "t0": _time, "seconds": cells * (RIDE_TIME if _riding.has(npc_id) else MOVE_TIME)}
	if absf(to.x - from.x) >= absf(to.y - from.y):
		_npc_facing[npc_id] = Vector2i(signi(int(signf(to.x - from.x))), 0)
	else:
		_npc_facing[npc_id] = Vector2i(0, signi(int(signf(to.y - from.y))))


func _clear_stage_riders() -> void:
	_slides.clear()
	_riding.clear()
	_horses.clear()


## 騎馬圖是哪匹馬：看 <id>_ride.json 的來源寫「on horse_xxx.png」；找不到用棕馬。
func _horse_of(actor_id: String) -> String:
	var source := String(Art.anim_info(actor_id + "_ride").get("_source", ""))
	var re := RegEx.create_from_string("(horse_[a-z]+)\\.png")
	var found := re.search(source)
	return found.get_string(1) if found != null else "horse_brown"


## 有自己格子大小的動畫圖（騎馬 96×128、馬 96×96）畫在一格上的位置：腳底對齊格子底邊、左右置中。
func _sheet_rect(sheet_id: String) -> Rect2:
	var info := Art.anim_info(sheet_id)
	var size := Vector2(float(info.get("frame_width", 64)), float(info.get("frame_height", 96)))
	return Rect2(Vector2((CELL_SIZE - size.x) / 2.0, CELL_SIZE - size.y), size)


func _facing_of(actor_id: String) -> Vector2i:
	if actor_id == HERO_ID:
		return _facing if _facing.x != 0 else Vector2i(_hero_side, 0)
	var f: Vector2i = _npc_facing.get(actor_id, Vector2i.DOWN)
	return f if f.x != 0 else Vector2i.LEFT


func _set_facing(actor_id: String, face: Vector2i) -> void:
	if actor_id == HERO_ID:
		_facing = face
		_hero_side = face.x if face.x != 0 else _hero_side
	elif actor_id == CAT_ID and _possession.active:
		_cat_side = face.x if face.x != 0 else _cat_side
	else:
		_npc_facing[actor_id] = face


func _try_event(trigger_type: String, key: String) -> void:
	var event := Story.find_event(trigger_type, key)
	if not event.is_empty():
		_area_changed_in_event = false
		_dialogue.play(event)
		_hud.set_keys_visible(false)


func _on_dialogue_finished(battle_id: String) -> void:
	_place_npcs()
	_hud.set_keys_visible(true)
	_refresh()
	if not battle_id.is_empty():
		GameState.data.town_area = _area_id
		GameState.request_battle(battle_id, _player_cell, _cat_cell)
		SaveSystem.autosave()
		Game.go_to(BATTLE_SCENE)
		return
	if _returning_from_cat:
		_returning_from_cat = false
		_try_event("return_body", "")
	elif _area_changed_in_event:
		_area_changed_in_event = false
		_try_event("enter_area", _area_id)


## 音樂和環境音跟著地方和時段換（data/audio/audio.json）：白天、黃昏各一首村子的曲子，
## 夜裡只留夜風和海浪，第二天清晨燭司來了換成緊張的曲子；屋裡只有屋內的環境音。夢裡的燈市用標題曲。
func _update_sound(when: String) -> void:
	if _area_id == DREAM_AREA:
		Sound.play_music("title")
		Sound.play_ambience("")
		return
	var music := {"day": "village_day", "dawn": "village_day", "dusk": "village_dusk", "night": "", "dawn2": "dawn_tension"}
	Sound.play_music(String(music.get(when, "village_day")))
	if _area.get("indoor", false):
		Sound.play_ambience("indoor")
	else:
		Sound.play_ambience("harbor_night" if when == "night" else "harbor_day")


func _refresh() -> void:
	if _hud == null:
		return
	var ally := Party.ally_name()
	var hint := "方向鍵／滑鼠 走動　Enter 交談／調查　Esc 選單"
	var steps := -1
	if _possession.active:
		hint = "方向鍵／滑鼠 走動　Q 回本體"
		steps = _possession.steps_left
	elif GameState.get_flag("possession_awakened"):
		hint += "　Q 附身（面對花奴）"
	_hud.show_status(GameState.data.hero_hp, GameState.data.hero_max_hp, ally, hint, steps)
	_hud.visible = not _area.get("cutscene", false)


func _draw() -> void:
	var map_px := Vector2(Area.size_of(_area) * CELL_SIZE)
	if _ground_layer == null:
		draw_rect(Rect2(-Screen.SIZE, map_px + Screen.SIZE * 2.0), Pal.INK)
	if _area.get("cutscene", false):
		return
	if _ground_layer == null:
		draw_texture(_ground, Vector2.ZERO)
		_draw_water_frames()
		if not _ground_is_art:
			_draw_waves()
	# 房子、樹、物件和人一起照腳的位置由上往下畫，站在下面的擋住上面的
	var items := _scene_items()
	if _shadow_layer == null:
		_draw_ground_shadows(self, items)
	var focus := _cat_pos if _possession.active else _player_pos
	for item: Dictionary in items:
		if item.has("prop"):
			Painter.draw_prop(self, item["prop"], CELL_SIZE, _time, _prop_art(item["prop"]), _roof_alpha(item["prop"], focus))
		elif item.has("horse"):
			_draw_horse(item["horse"], item["pos"])
		else:
			_draw_actor(item["actor"])
	_draw_lanterns()
	_draw_path_goal()
	_draw_stage_marks()
	_draw_barks()
	_draw_name_tag()


## 人物左上的受光邊：室外、有太陽的時段才有（夜裡、室內沒有）。
func _rim_color() -> Color:
	if _ground_layer == null or time_of_day() == "night":
		return Color(0, 0, 0, 0)
	return Color(1.0, 0.86, 0.58, 0.45)


## 樹影裡的光斑（樣板第四節第 4 項）：樹冠影子中間幾塊會慢慢晃的亮斑，像陽光從葉縫漏下來。
func _draw_leaf_light(canvas: CanvasItem, prop: Dictionary, length: float) -> void:
	if not prop.has("sway") or String(prop["sway"].get("mode", "crown")) != "crown":
		return
	var rect: Rect2 = prop["rect"]
	var foot := Vector2(rect.get_center().x, rect.end.y)
	var shear := Vector2(0.78, 0.22) * length
	for i in 9:
		var height := 120.0 + fposmod(i * 37.0, 150.0)
		var spread := (fposmod(i * 0.618, 1.0) - 0.5) * 220.0
		var wobble := Vector2(sin(_time * TAU / 4.0 + i) * 3.0, cos(_time * TAU / 4.0 + i * 1.7) * 2.0).round()
		var at := foot + shear * height + Vector2(spread, fposmod(i * 13.0, 30.0) - 15.0) + wobble
		var r := 5.0 + fposmod(i * 3.3, 6.0)
		canvas.draw_set_transform(at, 0.0, Vector2(1.0, 0.55))
		canvas.draw_circle(Vector2.ZERO, r, Color(1.0, 0.92, 0.66, 0.1))
		canvas.draw_circle(Vector2.ZERO, r * 0.55, Color(1.0, 0.94, 0.7, 0.12))
	canvas.draw_set_transform(Vector2.ZERO)


## 長影子：照時段的長度和濃淡（data/art/lighting.json 的 shadow），先全部畫在地上，再畫房子、物件、人。
func _draw_long_shadows(canvas: CanvasItem, items: Array) -> void:
	# 分層房子自己的地基陰影：每個時段、室內外都畫
	for item: Dictionary in items:
		if item.has("prop") and item["prop"]["kind"] == "building":
			Painter.draw_building_base_shadow(canvas, item["prop"])
			if RenderSettings.on("wall_ao") and _ground_layer != null:
				Painter.draw_wall_ao(canvas, item["prop"])
	if _lighting == null or _area.get("indoor", false) or _ground_layer == null or not RenderSettings.on("long_shadows"):
		return
	var params: Dictionary = _lighting.shadow_params()
	var length := float(params.get("len", 0.0))
	var rgb: Array = params.get("color", [0, 0, 0])
	var color := Color(float(rgb[0]) * 0.3, float(rgb[1]) * 0.3, float(rgb[2]) * 0.3, float(params.get("alpha", 0.0)))
	if length <= 0.0 or color.a <= 0.0:
		return
	for item: Dictionary in items:
		if item.has("prop"):
			Painter.draw_prop_shadow(canvas, item["prop"], CELL_SIZE, _prop_art(item["prop"]), length, color)
			_draw_leaf_light(canvas, item["prop"], length)
		elif item.has("actor"):
			var foot: Vector2 = item["actor"]["pos"] + Vector2(CELL_SIZE / 2.0, CELL_SIZE - 2)
			Painter.draw_figure_shadow(canvas, foot, _shown_rect(item["actor"]["id"]).size.y * 0.85, length, color)


## 室外、沒有整張背景圖的地圖，地面改用 shader 畫（shaders/ground.gdshader）：不見格子、交界不規則、海會動。
## data/art/tiles.json 的 shader_ground 關掉就回到舊的圖塊地面。
func _setup_ground_layer() -> void:
	if _ground_layer != null:
		(_ground_layer.get_meta("ink") as Node).queue_free()
		(_ground_layer.get_meta("shadows") as Node).queue_free()
		_shadow_layer = null
		if _ground_layer.has_meta("reflect"):
			(_ground_layer.get_meta("reflect") as Node).queue_free()
		_reflect_layer = null
		_ground_layer.queue_free()
		_ground_layer = null
	var table: Dictionary = Painter._tile_table()
	if _ground_is_art or _area.get("indoor", false) or _area.get("cutscene", false) or not table.get("shader_ground", false):
		return
	var map_px := Vector2(Area.size_of(_area) * CELL_SIZE)
	var ink := ColorRect.new()
	ink.color = Pal.INK
	ink.position = -Screen.SIZE
	ink.size = map_px + Screen.SIZE * 2.0
	ink.show_behind_parent = true
	ink.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ink)
	_ground_layer = ColorRect.new()
	_ground_layer.size = map_px
	_ground_layer.show_behind_parent = true
	_ground_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var field := ImageTexture.create_from_image(GroundField.build(_area))
	var mat := ShaderMaterial.new()
	mat.shader = GROUND_SHADER
	mat.set_shader_parameter("field_near", field)
	mat.set_shader_parameter("field_lin", field)
	mat.set_shader_parameter("map_px", map_px)
	mat.set_shader_parameter("cell", float(CELL_SIZE))
	_ground_layer.material = mat
	add_child(_ground_layer)
	_ground_layer.set_meta("ink", ink)
	if RenderSettings.on("reflections"):
		_reflect_layer = Node2D.new()
		_reflect_layer.show_behind_parent = true
		_reflect_layer.light_mask = 1   # 只吃燈籠，不吃太陽
		var rmat := ShaderMaterial.new()
		rmat.shader = REFLECT_SHADER
		rmat.set_shader_parameter("field_lin", field)
		rmat.set_shader_parameter("map_px", map_px)
		_reflect_layer.material = rmat
		_reflect_layer.draw.connect(_on_reflect_layer_draw)
		add_child(_reflect_layer)
		_ground_layer.set_meta("reflect", _reflect_layer)
	_shadow_layer = Node2D.new()
	_shadow_layer.show_behind_parent = true
	_shadow_layer.light_mask = 0
	_shadow_layer.draw.connect(_on_shadow_layer_draw)
	add_child(_shadow_layer)
	_ground_layer.set_meta("shadows", _shadow_layer)


## 水面動畫：每 0.55 秒換一格、前後兩格交叉淡化，只畫鏡頭看得到的格子。
const WATER_FRAME_TIME := 0.55


func _draw_water_frames() -> void:
	if _water.is_empty():
		return
	var view := Rect2(_camera.get_screen_center_position() - Screen.SIZE / 2.0 / _cam_zoom, Screen.SIZE / _cam_zoom).grow(CELL_SIZE)
	var step := _time / WATER_FRAME_TIME
	for tile_name: String in _water:
		var tex := Art.tile_frames(tile_name)
		var columns := maxi(1, int(tex.get_width() / 32))
		var rows := maxi(1, int(tex.get_height() / 32))
		var f0 := int(floorf(step)) % rows
		var f1 := (f0 + 1) % rows
		var blend := step - floorf(step)
		for cell: Vector2i in _water[tile_name]:
			var dest := Rect2(Vector2(cell * CELL_SIZE), Vector2(CELL_SIZE, CELL_SIZE))
			if not view.intersects(dest):
				continue
			var v := (cell.x * 7 + cell.y * 13) % columns
			draw_texture_rect_region(tex, dest, Rect2(v * 32, f0 * 32, 32, 32))
			draw_texture_rect_region(tex, dest, Rect2(v * 32, f1 * 32, 32, 32), Color(1, 1, 1, blend))


## 海面上一道道浪光，只畫鏡頭看得到的格子。
func _draw_waves() -> void:
	var view := Rect2(_camera.get_screen_center_position() - Screen.SIZE / 2.0, Screen.SIZE)
	var from := Vector2i((view.position / CELL_SIZE).floor()).max(Vector2i.ZERO)
	var to := Vector2i((view.end / CELL_SIZE).ceil()).min(Area.size_of(_area))
	for y in range(from.y, to.y):
		for x in range(from.x, to.x):
			if Area.char_at(_area, Vector2i(x, y)) != "~":
				continue
			var shine := sin(_time * 1.2 + x * 0.9 + y * 1.7)
			if shine < 0.55:
				continue
			var p := Vector2(x * CELL_SIZE + fposmod(x * 13.0 + _time * 6.0, CELL_SIZE - 12), y * CELL_SIZE + 10 + (x * 7 + y * 5) % 14)
			draw_rect(Rect2(p.round(), Vector2(10, 2)), Color(Pal.FOAM, (shine - 0.55) * 1.6))


func _draw_shadow(canvas: CanvasItem, pos: Vector2) -> void:
	var foot := pos + Vector2(CELL_SIZE / 2.0, CELL_SIZE - 3)
	canvas.draw_set_transform(foot, 0.0, Vector2(1.0, 0.4) * _actor_scale)
	canvas.draw_circle(Vector2.ZERO, CELL_SIZE * 0.6, Color(0.1, 0.08, 0.06, 0.32))
	canvas.draw_circle(Vector2.ZERO, CELL_SIZE * 0.36, Color(0.1, 0.08, 0.06, 0.22))
	canvas.draw_set_transform(Vector2.ZERO)


## 地上的影子：地基陰影、牆腳暗帶、長影子、人和物件腳下的接觸陰影。室外有 shader 地面時畫在單獨一層（_shadow_layer）：
## 那一層不吃光（燈籠、太陽都不會把影子照亮），而且一定在地面之上、所有東西之下。
func _draw_ground_shadows(canvas: CanvasItem, items: Array) -> void:
	_draw_long_shadows(canvas, items)
	for item: Dictionary in items:
		if item.has("actor"):
			_draw_shadow(canvas, item["actor"]["pos"])
		elif item.has("horse"):
			_draw_shadow(canvas, item["pos"])
		elif item.has("prop") and RenderSettings.on("contact_shadows") and item["prop"]["kind"] == "object":
			Painter.draw_object_contact(canvas, item["prop"], CELL_SIZE)


## 水面倒影：岸邊（腳往下四格內有海）的房子、物件、船，以腳底那條線為軸上下翻過來畫；
## 只有落在海上的部分會顯示（reflection.gdshader 看海岸距離場）。
func _on_reflect_layer_draw() -> void:
	for item: Dictionary in _scene_items():
		if not item.has("prop"):
			continue
		var prop: Dictionary = item["prop"]
		if prop.get("sort_y", 0.0) < -1000.0 or not _near_water(prop["rect"]):
			continue
		var tex: Texture2D = null
		var place := Rect2()
		var region := Rect2()
		if prop["kind"] == "building":
			var layers := Art.building_layers(prop["id"])
			if not layers.is_empty() and layers.get("merged") != null:
				tex = layers["merged"]
				place = Painter.layered_place(layers["layout"], prop["rect"], Vector2(tex.get_size()), CELL_SIZE)
			else:
				tex = Art.building_image(prop["id"])
				place = Painter.building_sprite_rect(prop) if tex != null else Rect2()
		elif prop["kind"] == "object":
			var image_name := _prop_art(prop)
			if image_name == "":
				image_name = String(prop.get("art", prop["id"]))
			tex = Art.prop_image(image_name)
			if tex != null:
				var anim := Art.prop_anim(image_name)
				var size := (Vector2(tex.get_size()) if anim.is_empty() else Vector2(anim["frame"])) * float(prop.get("art_scale", 1.0))
				var rect: Rect2 = prop["rect"]
				place = Rect2(rect.get_center().x - size.x / 2.0, rect.end.y - size.y - float(prop.get("lift", 0.0)), size.x, size.y)
				if not anim.is_empty():
					var frame: Vector2i = anim["frame"]
					region = Rect2(Vector2.ZERO, Vector2(frame))   # 倒影用第一格就好
		if tex == null:
			continue
		if tex is CanvasTexture:
			tex = (tex as CanvasTexture).diffuse_texture
		var axis := place.end.y
		if prop.get("bob", false) or float(prop.get("lift", 0.0)) > 0.0:
			axis -= 7.0   # 船身吃水：倒影從船身靠下的地方往下翻
		# 上下翻：畫一個四邊形，上緣（貼著水線）放圖的底邊，下緣放圖的頂邊。不用負的尺寸，負尺寸在 Godot 4 會被剔掉不畫。
		var tsize := Vector2(tex.get_size())
		var src := region if region.size != Vector2.ZERO else Rect2(Vector2.ZERO, tsize)
		var u0 := src.position.x / tsize.x
		var u1 := src.end.x / tsize.x
		var v0 := src.position.y / tsize.y
		var v1 := src.end.y / tsize.y
		var x0 := place.position.x
		var x1 := place.end.x
		var y1 := axis + place.size.y
		_reflect_layer.draw_polygon(
				PackedVector2Array([Vector2(x0, axis), Vector2(x1, axis), Vector2(x1, y1), Vector2(x0, y1)]),
				PackedColorArray([Color.WHITE]),
				PackedVector2Array([Vector2(u0, v1), Vector2(u1, v1), Vector2(u1, v0), Vector2(u0, v0)]), tex)


func _near_water(rect: Rect2) -> bool:
	var row := int(rect.end.y / CELL_SIZE) - 1
	for col in range(int(rect.position.x / CELL_SIZE), int(ceil(rect.end.x / CELL_SIZE))):
		for down in range(0, 5):
			if Area.char_at(_area, Vector2i(col, row + down)) == "~":
				return true
	return false


func _on_shadow_layer_draw() -> void:
	_draw_ground_shadows(_shadow_layer, _scene_items())


func _scene_items() -> Array:
	var items: Array = []
	for prop: Dictionary in _props:
		# 整張地圖有正式背景圖時，房子樹木都畫在圖上了，只補會隨劇情出現、換樣子的物件
		if _ground_is_art and not (prop.has("when") or prop.has("art_variants")):
			continue
		if prop.has("when") and not Story.conditions_hold(prop["when"]):
			continue
		items.append({"prop": prop, "y": prop["sort_y"]})
	var npcs: Dictionary = _map.npc_cells()
	for cell: Vector2i in npcs:
		var npc_id: String = npcs[cell]
		var pos := _npc_pos(npc_id, cell)
		var frame := 1 if _slides.has(npc_id) else 0
		items.append({"actor": {"id": npc_id, "pos": pos, "facing": _npc_facing.get(npc_id, Vector2i.DOWN), "frame": frame}, "y": pos.y + CELL_SIZE})
	for horse: Dictionary in _horses:
		var hpos := _cell_pos(horse["cell"])
		items.append({"horse": horse, "pos": hpos, "y": hpos.y + CELL_SIZE - 1})
	var walking_frame := 1 + _step_count % 2 if _is_moving() else 0
	if _possession.active:
		if _hero_here():
			items.append({"actor": {"id": HERO_ID, "pos": _player_pos, "facing": Vector2i.DOWN, "frame": 0, "dim": true, "side": _hero_side}, "y": _player_pos.y + CELL_SIZE})
		items.append({"actor": {"id": CAT_ID, "pos": _cat_pos, "facing": _facing, "frame": walking_frame, "spirit": true, "side": _cat_side}, "y": _cat_pos.y + CELL_SIZE})
	elif _hero_here():
		items.append({"actor": {"id": HERO_ID, "pos": _player_pos, "facing": _facing, "frame": walking_frame, "side": _hero_side}, "y": _player_pos.y + CELL_SIZE})
	items.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["y"] < b["y"])
	return items



## 城鎮人物縮放（Art.town_actor_scale）：以腳底（格子底邊中間）為中心縮。回傳給 Drawer 的 canvas_offset。
func _begin_scale(cell_pos: Vector2) -> Vector2:
	var foot := cell_pos + Vector2(CELL_SIZE / 2.0, CELL_SIZE)
	var offset := foot * (1.0 - _actor_scale)
	draw_set_transform(offset, 0.0, Vector2(_actor_scale, _actor_scale))
	return offset


## 人物在畫面上實際的大小位置（相對格子左上，縮放過），給頭上的名字、泡泡、符號對位置。
func _shown_rect(actor_id: String) -> Rect2:
	var size := Vector2(Art.actor_size(actor_id)) * _actor_scale
	return Rect2(Vector2((CELL_SIZE - size.x) / 2.0, CELL_SIZE - size.y), size)


## 下馬後拴在旁邊的馬：站著的動畫（甩頭、踏步）。
func _draw_horse(horse: Dictionary, pos: Vector2) -> void:
	var horse_id: String = horse["id"]
	if not Art.has_anim(horse_id):
		return
	var rect := _sheet_rect(horse_id)
	rect.position = (pos + rect.position).round()
	var offset := _begin_scale(pos)
	Drawer.draw(self, horse_id, rect, Vector2i(horse["side"], 0), horse["side"], 0, false, _time + float(horse["cell"].x), Color.WHITE,
			offset, "", -1.0, _actor_scale)
	draw_set_transform(Vector2.ZERO)


## 騎在馬上的人：畫 <id>_ride 的動畫圖（沒有圖就照舊畫人）。
func _draw_rider(actor: Dictionary) -> bool:
	var ride_id := String(actor["id"]) + "_ride"
	if not _riding.has(actor["id"]) or not Art.has_anim(ride_id):
		return false
	var rect := _sheet_rect(ride_id)
	rect.position = (Vector2(actor["pos"]) + rect.position).round()
	var facing: Vector2i = actor["facing"]
	var side: int = facing.x if facing.x != 0 else 1
	var offset := _begin_scale(Vector2(actor["pos"]))
	Drawer.draw(self, ride_id, rect, facing, side, actor["frame"], actor["frame"] > 0, _time, _stage.tint(actor["id"], _time),
			offset, "", -1.0, _actor_scale)
	draw_set_transform(Vector2.ZERO)
	return true


func _draw_actor(actor: Dictionary) -> void:
	if _draw_rider(actor):
		return
	var pos: Vector2 = actor["pos"]
	var bob := 0.0
	if actor["frame"] == 0 and actor["id"] != CAT_ID and not Art.has_anim(actor["id"]):
		bob = roundf(sin(_time * 2.0 + pos.x * 0.1) * 0.5)  # 站著也微微起伏，看起來是活的
	var modulate := Color(0.55, 0.55, 0.62) if actor.get("dim", false) else Color.WHITE
	var actor_id: String = actor["id"]
	# 劇本動作：動作圖裡有這個動作就播圖（倒地、坐下、忙、跛行、持刀……），沒有才用位移和旋轉代替
	var act := _stage.current(actor_id)
	var pose := ""
	var pose_time := -1.0
	if not act.is_empty() and Art.has_pose(actor_id, act["action"]):
		pose = act["action"]
		pose_time = _time - float(act["t0"])
	modulate *= _stage.tint(actor_id, _time)
	var moved := _stage.offset(actor_id, _time, CELL_SIZE)
	if pose == "" or not StageActions.DRAWN_BY_ART.has(pose):
		pos += moved
	var rect := Art.actor_rect(actor_id, CELL_SIZE)
	rect.position = (pos + rect.position + Vector2(0, bob)).round()
	var turn := 0.0 if pose == "fall" else _stage.rotation(actor_id, _time)
	if turn != 0.0:
		# 倒地：以腳底為軸轉過去（沒有倒地圖時的替代）
		var foot := pos + Vector2(CELL_SIZE / 2.0, CELL_SIZE)
		draw_set_transform(foot, turn, Vector2(_actor_scale, _actor_scale))
		Drawer.draw(self, actor_id, Rect2(rect.position - foot, rect.size), Vector2i.RIGHT, 1, 0, false, _time, modulate, foot,
				"", -1.0, _actor_scale)
		draw_set_transform(Vector2.ZERO)
		return
	if actor_id == CAT_ID and actor.get("spirit", false):
		var pulse := 0.25 + 0.15 * sin(_time * 5.0)
		draw_circle(rect.get_center() + Vector2(0, 4), CELL_SIZE * 0.7, Color(0.7, 0.6, 1.0, pulse))
	var facing: Vector2i = actor["facing"]
	var side: int = actor.get("side", facing.x if facing.x != 0 else 1)
	var carrying: bool = actor_id == HERO_ID and not actor.get("dim", false) and GameState.get_flag("carrying_clams", false)
	if pose == "" and carrying:
		pose = "carry"
	var offset := _begin_scale(pos)
	Drawer.draw(self, actor_id, rect, facing, side, actor["frame"], actor["frame"] > 0, _time, modulate, offset,
			pose, pose_time, _actor_scale, _rim_color())
	if carrying and not Art.has_pose(HERO_ID, "carry"):
		_draw_clam_basket(rect, actor["frame"])
	draw_set_transform(Vector2.ZERO)


## 主角（附身時是貓）走到房子後面、身體被屋頂擋住時，屋頂畫成半透明，看得到人在哪。
func _roof_alpha(prop: Dictionary, focus: Vector2) -> float:
	if prop["kind"] != "building":
		return 1.0
	# 人站在地基線後面（比房子靠北）、身體落在屋頂畫面範圍裡，屋頂就半透明（分層房子只有屋頂那張變透明）
	var place := Painter.roof_screen_rect(prop)
	if not place.has_area():
		return 1.0
	var body := focus + Vector2(CELL_SIZE / 2.0, CELL_SIZE * 0.5)
	var fade := float(Art.building_layers(prop["id"]).get("layout", {}).get("roof_fade_alpha", 0.35))
	return fade if place.has_point(body) and focus.y + CELL_SIZE < float(prop["sort_y"]) else 1.0


## 物件換樣子：地圖資料的 art_variants 裡第一個條件成立的圖名（例如修好的舢板），都不成立就用物件 id。
func _prop_art(prop: Dictionary) -> String:
	for v: Dictionary in prop.get("art_variants", []):
		if Story.conditions_hold(v.get("when", [])):
			return v["art"]
	return String(prop.get("art", ""))


## 扛蛤蜊筐的替代畫法（主角動畫圖還沒有 carry 動作時）：肩上一個竹筐，走路時跟著晃。
func _draw_clam_basket(rect: Rect2, frame: int) -> void:
	var bob := 1.0 if frame % 2 == 1 else 0.0
	var top := Vector2(rect.get_center().x + 6, rect.position.y + rect.size.y * 0.22 + bob)
	var basket := Rect2(top + Vector2(-10, -12), Vector2(20, 12))
	draw_rect(basket, Pal.WOOD)
	for k in 4:
		draw_line(basket.position + Vector2(2 + k * 5, 0), basket.position + Vector2(2 + k * 5, 12), Pal.WOOD_DARK, 1.0)
	draw_rect(basket, Pal.INK, false, 1.0)
	for k in 3:
		draw_circle(basket.position + Vector2(5 + k * 5, -1), 2.5, Color8(214, 200, 176))


## 動作的小符號（……、♪、鏘）和丟出去的東西。
func _draw_stage_marks() -> void:
	var font := Game.ui_font()
	for actor_id: String in _stage.acts.keys():
		var pos: Variant = _actor_pixel(actor_id)
		if pos == null:
			continue
		var top: Vector2 = pos + Vector2(CELL_SIZE / 2.0, -_shown_rect(actor_id).size.y + CELL_SIZE - 6)
		var text := _stage.mark(actor_id, _time)
		if text != "":
			var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
			draw_string_outline(font, top - Vector2(w / 2.0, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 3, Pal.INK)
			draw_string(font, top - Vector2(w / 2.0, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Pal.PAPER)
		var fly: Variant = _stage.flying(actor_id, _time, pos + Vector2(CELL_SIZE / 2.0, -CELL_SIZE * 0.6))
		if fly is Vector2:
			draw_rect(Rect2(fly - Vector2(4, 3), Vector2(8, 6)), Pal.WOOD)
			draw_rect(Rect2(fly - Vector2(4, 3), Vector2(8, 6)), Pal.INK, false, 1.0)


## 滑鼠點地走路的目的地：一個金色的小菱形，一閃一閃。
func _draw_path_goal() -> void:
	if _path_goal.x < 0 or _path_then.x >= 0:
		return
	var c := _cell_pos(_path_goal) + Vector2(CELL_SIZE / 2.0, CELL_SIZE * 0.75)
	var r := 9.0 + sin(_time * 8.0) * 1.5
	var pts := PackedVector2Array([c + Vector2(0, -r * 0.6), c + Vector2(r, 0), c + Vector2(0, r * 0.6), c + Vector2(-r, 0), c + Vector2(0, -r * 0.6)])
	draw_polyline(pts, Color(Pal.GOLD, 0.9), 2.0)


## 冒泡：白底圓角的對話框加一個小尾巴，太長就斷成兩行；劇情進行中不畫。
func _draw_barks() -> void:
	if _dialogue.is_playing():
		_barks.clear()
		return
	var font := Game.ui_font()
	var shown := _barks.visible(_time)
	for npc_id: String in shown:
		var cell: Variant = _map.cell_of_npc(npc_id)
		if cell == null:
			continue
		var text: String = shown[npc_id]["text"]
		var alpha: float = shown[npc_id]["alpha"]
		var rows: Array = [text]
		if text.length() > 11:
			var cut := text.length() / 2
			rows = [text.substr(0, cut), text.substr(cut)]
		var width := 0.0
		for row: String in rows:
			width = maxf(width, font.get_string_size(row, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x)
		var head := _cell_pos(cell) + Vector2(CELL_SIZE / 2.0, _shown_rect(npc_id).position.y - 8)
		var box := Rect2(head - Vector2(width / 2.0 + 7, 9 + rows.size() * 16 + 6), Vector2(width + 14, rows.size() * 16 + 6))
		box.position = box.position.round()
		draw_colored_polygon(PackedVector2Array([head + Vector2(-5, -10), head + Vector2(5, -10), head + Vector2(0, -3)]), Color(Pal.PAPER, alpha))
		# 有 assets/ui/bark_bubble.png（九宮格，四邊留 6 像素）就用圖，淡入淡出照樣用 alpha
		if not Art.draw_nine(self, "bark_bubble", box, 6, Color(1, 1, 1, alpha)):
			draw_rect(box, Color(Pal.PAPER, alpha))
			draw_rect(box, Color(Pal.INK, alpha * 0.8), false, 1.0)
		for r in rows.size():
			draw_string(font, box.position + Vector2(7, 15 + r * 16), rows[r], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(Pal.INK, alpha))


## 地圖資料裡的燈籠：燈柱、碼頭、屋簷。黃昏以後光影層會讓它們亮起來。
## 地圖資料的燈籠（光影層的暖光位置）：[x, y] 是一直都在的燈籠；{"cell", "when", "glow_only"} 是照劇情才亮的光，
## glow_only 表示燈籠本身由物件的圖畫（例如落海的引潮燈），這裡只給光。回傳 [{cell, glow_only}]。
func _active_lanterns() -> Array:
	var out: Array = []
	for c: Variant in _area.get("lanterns", []):
		if c is Dictionary:
			if Story.conditions_hold(c.get("when", [])):
				out.append({"cell": Area.cell(c["cell"]), "glow_only": bool(c.get("glow_only", false))})
		else:
			out.append({"cell": Area.cell(c), "glow_only": false})
	return out


## 燈柱有正式圖時（燈柱圖自己畫了掛著的燈），燈柱附近的佔位燈籠不再另外畫。
func _lamp_pole_cell() -> Variant:
	if Art.prop_image("lamp_pole_empty") == null:
		return null
	var info := Area.object_info(_area, "lamp_post")
	if info.is_empty():
		return null
	return Area.cell(info["cells"][0])


func _draw_lanterns() -> void:
	var pole: Variant = _lamp_pole_cell()
	for i in _lit_lanterns.size():
		var entry: Dictionary = _lit_lanterns[i]
		var cell: Vector2i = entry["cell"]
		if entry["glow_only"] or (pole != null and (cell - (pole as Vector2i)).length() <= 2.5):
			continue
		var p := Vector2(cell * CELL_SIZE) + Vector2(CELL_SIZE / 2.0, CELL_SIZE * 0.3)
		var flicker := 0.85 + 0.15 * sin(_time * 7.0 + i * 1.7)
		draw_circle(p + Vector2(0, 6), 18.0, Color(1.0, 0.6, 0.3, 0.06 * flicker))
		draw_line(p + Vector2(0, -6), p, Pal.INK, 1.0)
		draw_rect(Rect2(p + Vector2(-5, 0), Vector2(10, 13)), Pal.CINNABAR)
		draw_rect(Rect2(p + Vector2(-3, 2), Vector2(6, 9)), Color8(220, 96, 60))
		draw_rect(Rect2(p + Vector2(-5, 0), Vector2(10, 2)), Pal.INK)
		draw_rect(Rect2(p + Vector2(-5, 11), Vector2(10, 2)), Pal.INK)


## 面對人時在他頭上顯示名字；面對隱藏要素時在自己頭上冒問號（設計書 1.1）。
func _draw_name_tag() -> void:
	if _dialogue.is_playing() or _is_moving() or _busy:
		return
	var front := _controlled_cell() + _facing
	var npc_id := _map.npc_at(front)
	if npc_id.is_empty():
		var object_id := _map.object_at(front)
		if not object_id.is_empty() and Area.object_info(_area, object_id).get("hidden", false):
			var me := CAT_ID if _possession.active else HERO_ID
			var top := _shown_rect(me).position.y
			_draw_bubble(_cell_pos(_controlled_cell()) + Vector2(CELL_SIZE / 2.0, top - 2), "？")
		return
	var top := _shown_rect(npc_id).position.y
	_draw_bubble(_cell_pos(front) + Vector2(CELL_SIZE / 2.0, top - 2), Story.speaker_name(npc_id))


func _draw_bubble(head: Vector2, label: String) -> void:
	var font := Game.ui_font()
	var width := font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
	var box := Rect2(head - Vector2(width / 2.0 + 4, 14), Vector2(width + 8, 14)).abs()
	box.position = box.position.round()
	draw_rect(box, Color(Pal.INK, 0.85))
	draw_rect(box, Pal.GOLD, false, 1.0)
	draw_string(font, box.position + Vector2(4, 11), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Pal.PAPER)


func _cell_pos(cell: Vector2i) -> Vector2:
	return Vector2(cell * CELL_SIZE)
