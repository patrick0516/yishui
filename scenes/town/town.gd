extends Node2D
## 漁港城鎮：可走動的主角、可對話的 NPC、奪舍貓。
## 方向鍵移動（按住會一直走），確認鍵（Enter／空白）和面前的 NPC 說話。
## 和花貓說過話後，面對牠按 Q 奪舍、改操控貓；附身中再按 Q 解除（規則見 ADR 0006）。
## 畫面目前是程式畫的佔位美術（ADR 0008）；邏輯仍以格子為準，畫面只是把格子補成平滑移動。
## 960×540、每格 48 像素（ADR 0010、0013）：地圖比畫面大，鏡頭跟著主角（或附身的貓）捲動。
## 角色圖和背景向 ArtLibrary 要，正式圖放進 assets/ 就會換上；佔位圖是 16 像素畫的，放大三倍畫。

const TownMap := preload("res://src/town/town_map.gd")
const Possession := preload("res://src/town/possession.gd")
const Pal := preload("res://src/art/palette.gd")
const TownPainter := preload("res://src/art/town_painter.gd")
const Art := preload("res://src/art/art_library.gd")
const Lighting := preload("res://scenes/town/town_lighting.gd")
const Drawer := preload("res://src/art/actor_drawer.gd")
## 漁港的光影預設（data/art/lighting.json）。第一版的故事發生在傍晚。
const LIGHTING_PRESET := "dusk"
const CgLayer := preload("res://scenes/ui/cg_layer.gd")
## 第一次進漁港（還沒醒來）先播開場插圖。
const INTRO_CG := "harbor_dusk"
const INTRO_TITLE := "燈下歸"
const INTRO_CAPTION := "明州　白沙澳　黃昏"
const BATTLE_SCENE := "res://scenes/battle/battle.tscn"
const AREA_ID := "harbor"
const Screen := preload("res://src/core/screen.gd")
const CELL_SIZE := Screen.CELL
## 佔位美術（背景、海、燈籠）原本是照每格 16 像素畫的，畫的時候放大 PLACEHOLDER_SCALE 倍。
const PLACEHOLDER_CELL := 16
const PLACEHOLDER_SCALE := CELL_SIZE / PLACEHOLDER_CELL
const MAP_SIZE := Vector2i(40, 22)
const SEA_TOP := 16  # 這一列以下是海
const START_CELL := Vector2i(6, 6)
const CAT_ID := "cat"
const CAT_START := Vector2i(30, 10)
const MOVE_TIME := 0.14  # 走一格要幾秒
const HOUSES := [Rect2i(3, 2, 7, 4), Rect2i(14, 2, 6, 4)]  # 漁家（主角醒來的屋子）、鄰居
const SHED := Rect2i(26, 3, 8, 5)  # 網寮
const YARD := Rect2i(34, 1, 6, 9)  # 網寮後面用籬笆圍起來的院子（含籬笆）
const CRAWL := Vector2i(34, 8)  # 籬笆上只有貓鑽得過的縫
const DOCK := Rect2i(22, SEA_TOP, 4, 4)  # 碼頭伸進海裡，可以走
const TREES := [Vector2i(1, 9), Vector2i(12, 7), Vector2i(1, 13), Vector2i(31, 13), Vector2i(38, 12), Vector2i(20, 6)]
## 擋路的小擺設：酒桶、木箱、曬魚架（兩格寬）、水井。
const PROPS := [
	{"kind": "barrel", "cell": Vector2i(25, 6)},
	{"kind": "barrel", "cell": Vector2i(25, 7)},
	{"kind": "crate", "cell": Vector2i(26, 8)},
	{"kind": "rack", "cell": Vector2i(8, 12), "width": 2},
	{"kind": "rack", "cell": Vector2i(13, 13), "width": 2},
	{"kind": "well", "cell": Vector2i(11, 4)},
	{"kind": "crate", "cell": Vector2i(21, 15)},
	{"kind": "barrel", "cell": Vector2i(27, 15)},
]
## 掛燈籠的位置（佔位美術的 16 像素座標），在屋簷兩角和碼頭口。
const LANTERNS := [Vector2(52, 52), Vector2(156, 52), Vector2(228, 52), Vector2(316, 52), Vector2(350, 238), Vector2(417, 238)]
## 只在某些旗標成立時才出現的 NPC。打退海寇後燭司的火長來查人，事情了結就離開。
const CONDITIONAL_NPCS := {
	"xiaoqi": {
		"cell": Vector2i(22, 14),
		"conditions": [
			{"flag": "harbor_raid_won", "equals": true},
			{"flag": "xiaoqi_resolved", "equals": false},
		],
	},
}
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

var _map: TownMap
var _possession: Possession = Possession.new()
var _player_cell := START_CELL
var _cat_cell := CAT_START
var _facing := Vector2i.DOWN
var _npc_facing: Dictionary = {}  # NPC id -> 面向
var _background: Texture2D
var _background_is_art := false  # true：正式背景圖，原尺寸畫；false：佔位圖，放大畫
var _camera: Camera2D
var _lighting: Lighting
var _intro_playing := false
var _hero_side := 1  # 主角最後朝左（-1）或朝右（1）；側面圖朝上、朝下時沿用
var _cat_side := -1
var _time := 0.0
var _returning_from_cat := false  # 附身被強制甩回本體，那段旁白播完要接「回到本體」的劇情
var _shake_left := 0.0  # 演出「晃動」還剩幾秒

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
	_map = build_map()
	_map.place_npc("old_fisher", Vector2i(21, 12))
	_map.place_npc("lookout", Vector2i(24, 19))
	_map.place_npc("stranger", Vector2i(37, 5))
	var state := GameState.data
	if state.town_player_cell != state.NO_CELL:
		_player_cell = state.town_player_cell
	if state.town_cat_cell != state.NO_CELL:
		_cat_cell = state.town_cat_cell
	_map.place_npc(CAT_ID, _cat_cell)
	_sync_conditional_npcs()
	_npc_facing = {"lookout": Vector2i.UP, "stranger": Vector2i.LEFT, CAT_ID: Vector2i.LEFT}
	_player_pos = _cell_pos(_player_cell)
	_cat_pos = _cell_pos(_cat_cell)
	_background = Art.background(AREA_ID)
	_background_is_art = _background != null
	if not _background_is_art:
		_background = TownPainter.new().paint(_layout())
	_setup_camera()
	_setup_lighting()
	_dialogue.finished.connect(_on_dialogue_finished)
	_dialogue.director = self
	Game.set_mood("day")
	_refresh()
	await _play_intro()
	var won := GameState.take_battle_won()
	if not won.is_empty() and not Story.find_event("battle_won", won).is_empty():
		_try_event("battle_won", won)
	else:
		_try_event("enter_area", AREA_ID)
	_refresh()


func _play_intro() -> void:
	var texture := Art.cg(INTRO_CG)
	if texture == null or GameState.get_flag("woke_up"):
		return
	_intro_playing = true
	_hud.set_keys_visible(false)
	var cg := CgLayer.new()
	add_child(cg)
	await cg.play(texture, INTRO_TITLE, INTRO_CAPTION)
	cg.queue_free()
	_intro_playing = false
	_hud.set_keys_visible(true)


## 光影層：燈籠位置、窗戶位置換算成世界座標。
func _setup_lighting() -> void:
	var lanterns: Array = []
	var sea_lanterns: Array = []
	for p: Vector2 in LANTERNS:
		var world := (p + Vector2(0, 4)) * PLACEHOLDER_SCALE
		lanterns.append(world)
		if p.y > SEA_TOP * PLACEHOLDER_CELL - 32:
			sea_lanterns.append(world)
	var windows: Array = []
	for house: Rect2i in HOUSES:
		var px := Rect2i(house.position * PLACEHOLDER_CELL, house.size * PLACEHOLDER_CELL)
		for p: Vector2 in TownPainter.window_centers(px):
			windows.append(p * PLACEHOLDER_SCALE)
	_lighting = Lighting.new()
	add_child(_lighting)
	_lighting.setup(lanterns, sea_lanterns, windows, Vector2(MAP_SIZE * CELL_SIZE), SEA_TOP * CELL_SIZE, CELL_SIZE / 32.0)
	_lighting.apply(str(GameState.get_flag("time_of_day", LIGHTING_PRESET)))


## 鏡頭只在地圖範圍內移動，地圖邊緣不會露出黑邊。
func _setup_camera() -> void:
	_camera = Camera2D.new()
	_camera.limit_left = 0
	_camera.limit_top = 0
	_camera.limit_right = MAP_SIZE.x * CELL_SIZE
	_camera.limit_bottom = MAP_SIZE.y * CELL_SIZE
	add_child(_camera)
	_camera.make_current()
	_update_camera()
	_camera.reset_smoothing()


func _update_camera() -> void:
	var focus := _cat_pos if _possession.active else _player_pos
	_camera.position = (focus + Vector2(CELL_SIZE, CELL_SIZE) / 2.0).round()
	if _shake_left > 0.0:
		_camera.offset = Vector2(randf_range(-6, 6), randf_range(-4, 4)).round()
	else:
		_camera.offset = Vector2.ZERO


## 地形：海、房子、網寮、籬笆、樹和擺設都擋路；碼頭可以走；籬笆縫只有貓過得去。
## 寫成靜態函式，測試可以直接檢查每個 NPC 都走得到。
static func build_map() -> TownMap:
	var map := TownMap.new(MAP_SIZE)
	map.block_rect(Rect2i(0, SEA_TOP, MAP_SIZE.x, MAP_SIZE.y - SEA_TOP))  # 海
	map.unblock_rect(DOCK)
	for house: Rect2i in HOUSES:
		map.block_rect(house)
	map.block_rect(SHED)
	map.block_rect(Rect2i(YARD.position, Vector2i(YARD.size.x, 1)))  # 上排籬笆
	map.block_rect(Rect2i(YARD.position.x, YARD.end.y - 1, YARD.size.x, 1))  # 下排籬笆
	map.block_rect(Rect2i(YARD.position.x, YARD.position.y + 1, 1, YARD.size.y - 2))  # 左排籬笆
	map.set_crawl(CRAWL)
	for tree: Vector2i in TREES:
		map.block_rect(Rect2i(tree, Vector2i.ONE))
	for prop: Dictionary in PROPS:
		map.block_rect(Rect2i(prop["cell"], Vector2i(prop.get("width", 1), 1)))
	return map


func _layout() -> Dictionary:
	var fence: Array = []
	for cell in _cells_in(YARD):
		var on_edge := cell.y == YARD.position.y or cell.y == YARD.end.y - 1 or cell.x == YARD.position.x
		if on_edge and cell != CRAWL:
			fence.append(cell)
	var path: Array = []
	for y in range(6, 11):
		path.append(Vector2i(6, y))
	for y in range(6, 10):
		path.append(Vector2i(17, y))
	for x in range(6, 24):
		path.append(Vector2i(x, 10))
	for y in range(10, SEA_TOP):
		path.append(Vector2i(23, y))
		path.append(Vector2i(24, y))
	return {
		"size": MAP_SIZE, "houses": HOUSES, "shed": SHED, "yard": YARD, "fence": fence,
		"crawl": CRAWL, "trees": TREES, "dock": DOCK, "path": path, "props": PROPS, "sea_top": SEA_TOP,
	}


func _cells_in(rect: Rect2i) -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			cells.append(Vector2i(x, y))
	return cells


func _unhandled_input(event: InputEvent) -> void:
	if _intro_playing or _dialogue.is_playing() or Game.is_changing_scene:
		return
	for action: String in MOVES:
		if event.is_action_pressed(action) and not event.is_echo():
			if _is_moving():
				_queued = MOVES[action]
			else:
				_move(MOVES[action])
			return
	if event.is_action_pressed("ui_accept"):
		var front := _controlled_cell() + _facing
		var npc := _map.npc_at(front)
		if not npc.is_empty():
			_npc_facing[npc] = -_facing  # 被搭話的人轉過來面對你
			_try_event("talk", npc)
		elif not _map.object_at(front).is_empty():
			_try_event("inspect", _map.object_at(front))
	elif event.is_action_pressed("possess"):
		if _possession.active:
			_release()
		elif _map.npc_at(_player_cell + _facing) == CAT_ID and GameState.get_flag("possession_awakened"):
			_possess()


func _process(delta: float) -> void:
	_time += delta
	_shake_left = maxf(0.0, _shake_left - delta)
	if _is_moving():
		_move_t = minf(1.0, _move_t + delta / MOVE_TIME)
		var pos := _move_from.lerp(_move_to, _move_t)
		if _possession.active:
			_cat_pos = pos
		else:
			_player_pos = pos
		if not _is_moving():
			_continue_walking()
	_update_camera()
	queue_redraw()


func _is_moving() -> bool:
	return _move_t < 1.0


## 走完一格：有排隊的方向就走那邊，否則按住方向鍵就繼續走。
func _continue_walking() -> void:
	if _dialogue.is_playing() or Game.is_changing_scene:
		_queued = Vector2i.ZERO
		return
	var next := _queued
	_queued = Vector2i.ZERO
	if next == Vector2i.ZERO:
		for action: String in MOVES:
			if Input.is_action_pressed(action):
				next = MOVES[action]
				break
	if next != Vector2i.ZERO:
		_move(next)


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
		if target != _player_cell and _map.can_enter(target, true):
			_cat_cell = target
			_start_tween(from_cell, target)
			if _possession.take_step(GameState.data):
				_put_cat_back()
				_returning_from_cat = true
				_dialogue.play(OVERRUN_EVENT)
	else:
		var target := _player_cell + direction
		if _map.can_enter(target):
			_player_cell = target
			_start_tween(from_cell, target)
	_refresh()


func _start_tween(from_cell: Vector2i, to_cell: Vector2i) -> void:
	_move_from = _cell_pos(from_cell)
	_move_to = _cell_pos(to_cell)
	_move_t = 0.0
	_step_count += 1


func _possess() -> void:
	_map.remove_npc(_cat_cell)
	_possession.start(GameState.data)
	Game.set_mood("possess")
	_refresh()


func _release() -> void:
	_possession.release(GameState.data)
	_put_cat_back()
	_refresh()
	_try_event("return_body", "")


## 附身結束，貓留在原地；如果牠停在主角走不到的地方，就讓牠自己跑回老位置，之後還能再附身。
func _put_cat_back() -> void:
	_npc_facing[CAT_ID] = _facing
	_facing = Vector2i.DOWN
	_move_t = 1.0
	if _cat_cell == _player_cell or _map.is_crawl(_cat_cell) or not _map.can_reach_beside(_player_cell, _cat_cell):
		_cat_cell = CAT_START
	_cat_pos = _cell_pos(_cat_cell)
	_map.place_npc(CAT_ID, _cat_cell)
	Game.set_mood("day")


## 劇本演出裡跟場景有關的部分（DialogueBox 交過來的，ADR 0015）。
func perform_direction(step: Dictionary) -> void:
	match step["direct"]:
		"time":
			if _lighting != null:
				_lighting.apply(step["value"])
			await get_tree().create_timer(0.3).timeout
		"shake":
			_shake_left = step["seconds"]
			await get_tree().create_timer(step["seconds"]).timeout
		"appear":
			_map.place_npc(step["actor"], Vector2i(step["cell"][0], step["cell"][1]))
		"leave":
			var cell: Variant = _map.cell_of_npc(step["actor"])
			if cell != null:
				_map.remove_npc(cell)
		"walk":
			var cell: Variant = _map.cell_of_npc(step["actor"])
			if cell != null:
				_map.remove_npc(cell)
			_map.place_npc(step["actor"], Vector2i(step["cell"][0], step["cell"][1]))
			await get_tree().create_timer(MOVE_TIME * 2).timeout
		"face":
			_npc_facing[step["actor"]] = {"up": Vector2i.UP, "down": Vector2i.DOWN, "left": Vector2i.LEFT, "right": Vector2i.RIGHT}[step["facing"]]
		"sound":
			pass  # 音效素材還沒進來（設計書第 6 節）；有了以後由 Game 播
	_refresh()


func _try_event(trigger_type: String, key: String) -> void:
	var event := Story.find_event(trigger_type, key)
	if not event.is_empty():
		_dialogue.play(event)
		_hud.set_keys_visible(false)


func _sync_conditional_npcs() -> void:
	for npc_id: String in CONDITIONAL_NPCS:
		var spec: Dictionary = CONDITIONAL_NPCS[npc_id]
		var shown := Story.conditions_hold(spec["conditions"])
		if shown and _map.npc_at(spec["cell"]).is_empty():
			_map.place_npc(npc_id, spec["cell"])
		elif not shown and _map.npc_at(spec["cell"]) == npc_id:
			_map.remove_npc(spec["cell"])


func _on_dialogue_finished(battle_id: String) -> void:
	_sync_conditional_npcs()
	_hud.set_keys_visible(true)
	_refresh()
	if _returning_from_cat and battle_id.is_empty():
		_returning_from_cat = false
		_try_event("return_body", "")
		return
	if battle_id.is_empty():
		return
	GameState.request_battle(battle_id, _player_cell, _cat_cell)
	Game.go_to(BATTLE_SCENE)


func _refresh() -> void:
	var ally := Party.ally_name()
	var hint := "方向鍵 走動　Enter 交談"
	var steps := -1
	if _possession.active:
		hint = "方向鍵 走動　Q 回本體"
		steps = _possession.steps_left
	elif GameState.get_flag("possession_awakened"):
		hint += "　Q 附身（面對貓）"
	_hud.show_status(GameState.data.hero_hp, GameState.data.hero_max_hp, ally, hint, steps)


func _draw() -> void:
	if _background_is_art:
		draw_texture(_background, Vector2.ZERO)
	else:
		draw_texture_rect(_background, Rect2(Vector2.ZERO, _background.get_size() * PLACEHOLDER_SCALE), false)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * PLACEHOLDER_SCALE)
		_draw_sea()
		draw_set_transform(Vector2.ZERO)
	# 人和貓照腳的位置由上往下畫，下面的人會擋住上面的人
	var actors: Array = []
	var npcs: Dictionary = _map.npc_cells()
	for cell: Vector2i in npcs:
		var npc_id: String = npcs[cell]
		var pos := _cat_pos if npc_id == CAT_ID else _cell_pos(cell)
		actors.append({"id": npc_id, "pos": pos, "facing": _npc_facing.get(npc_id, Vector2i.DOWN), "frame": 0})
	var walking_frame := 0
	if _is_moving():
		walking_frame = 1 + _step_count % 2
	if _possession.active:
		actors.append({"id": "hero", "pos": _player_pos, "facing": Vector2i.DOWN, "frame": 0, "dim": true, "side": _hero_side})
		actors.append({"id": CAT_ID, "pos": _cat_pos, "facing": _facing, "frame": walking_frame, "spirit": true, "side": _cat_side})
	else:
		actors.append({"id": "hero", "pos": _player_pos, "facing": _facing, "frame": walking_frame, "side": _hero_side})
	actors.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["pos"].y < b["pos"].y)
	for actor: Dictionary in actors:
		_draw_shadow(actor["pos"])
	for actor: Dictionary in actors:
		_draw_actor(actor)
	if not _background_is_art:
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * PLACEHOLDER_SCALE)
		_draw_lanterns()
		draw_set_transform(Vector2.ZERO)
	_draw_name_tag()


func _draw_sea() -> void:
	var top := float(SEA_TOP * PLACEHOLDER_CELL)
	var areas := [
		Rect2(0, top, DOCK.position.x * PLACEHOLDER_CELL, 104),
		Rect2(DOCK.end.x * PLACEHOLDER_CELL, top, (MAP_SIZE.x - DOCK.end.x) * PLACEHOLDER_CELL, 104),
		Rect2(DOCK.position.x * PLACEHOLDER_CELL, DOCK.end.y * PLACEHOLDER_CELL, DOCK.size.x * PLACEHOLDER_CELL, 40),
	]
	for area: Rect2 in areas:
		draw_rect(area, Pal.SEA)
	# 一道道往岸邊推的浪紋
	for row in 6:
		var y := top + 8 + row * 15
		var speed := 6.0 + row * 2.0
		for i in 9:
			var x := fposmod(i * 83.0 + row * 37.0 + _time * speed, 700.0) - 40.0
			var wave := Rect2(x, y + sin(_time * 1.3 + i) * 1.5, 14 + (i % 3) * 6, 1)
			if not _in_dock(wave.position):
				draw_rect(wave, Pal.SEA_LIGHT)
	# 碼頭邊的木樁
	for post_x in [DOCK.position.x * PLACEHOLDER_CELL + 2, DOCK.end.x * PLACEHOLDER_CELL - 5]:
		draw_rect(Rect2(post_x, DOCK.end.y * PLACEHOLDER_CELL, 3, 10), Pal.WOOD_DARK)
	# 岸邊的白浪，隨潮水進退
	var tide := sin(_time * 0.9) * 2.0
	for x in range(0, MAP_SIZE.x * PLACEHOLDER_CELL, 2):
		if x >= DOCK.position.x * PLACEHOLDER_CELL and x < DOCK.end.x * PLACEHOLDER_CELL:
			continue
		var y := top + 1.0 + tide + sin(x * 0.11 + _time * 2.0) * 1.0
		draw_rect(Rect2(x, y, 2, 2), Pal.FOAM)
	# 停在碼頭邊的小舢板，跟著浪上下
	var boat := Vector2(17 * PLACEHOLDER_CELL, 18 * PLACEHOLDER_CELL + sin(_time * 1.6) * 1.5)
	draw_colored_polygon(PackedVector2Array([boat, boat + Vector2(44, 0), boat + Vector2(38, 8), boat + Vector2(6, 8)]), Pal.WOOD)
	draw_rect(Rect2(boat + Vector2(4, 0), Vector2(36, 2)), Pal.WOOD_DARK)
	draw_rect(Rect2(boat + Vector2(14, -10), Vector2(16, 10)), Pal.STONE)
	draw_rect(Rect2(boat + Vector2(14, -11), Vector2(16, 2)), Pal.ROOF)


func _in_dock(point: Vector2) -> bool:
	return Rect2(Vector2(DOCK.position * PLACEHOLDER_CELL), Vector2(DOCK.size * PLACEHOLDER_CELL)).has_point(point)


func _draw_shadow(pos: Vector2) -> void:
	var foot := pos + Vector2(CELL_SIZE / 2.0, CELL_SIZE - 2)
	draw_set_transform(foot, 0.0, Vector2(1.0, 0.4))
	draw_circle(Vector2.ZERO, CELL_SIZE * 0.38, Color(0.1, 0.08, 0.06, 0.28))
	draw_set_transform(Vector2.ZERO)


func _draw_actor(actor: Dictionary) -> void:
	var pos: Vector2 = actor["pos"]
	var bob := 0.0
	if actor["frame"] == 0 and actor["id"] != CAT_ID and not Art.has_anim(actor["id"]):
		bob = roundf(sin(_time * 2.0 + pos.x * 0.1) * 0.5)  # 站著也微微起伏，看起來是活的
	var modulate := Color(0.55, 0.55, 0.62) if actor.get("dim", false) else Color.WHITE
	var actor_id: String = actor["id"]
	var rect := Art.actor_rect(actor_id, CELL_SIZE)
	rect.position = (pos + rect.position + Vector2(0, bob)).round()
	if actor_id == CAT_ID and actor.get("spirit", false):
		var pulse := 0.25 + 0.15 * sin(_time * 5.0)
		draw_circle(rect.get_center() + Vector2(0, 4), CELL_SIZE * 0.56, Color(0.7, 0.6, 1.0, pulse))
	var facing: Vector2i = actor["facing"]
	var side: int = actor.get("side", facing.x if facing.x != 0 else 1)
	Drawer.draw(self, actor_id, rect, facing, side, actor["frame"], actor["frame"] > 0, _time, modulate)


func _draw_lanterns() -> void:
	for i in LANTERNS.size():
		var p: Vector2 = LANTERNS[i]
		var flicker := 0.85 + 0.15 * sin(_time * 7.0 + i * 1.7)
		draw_circle(p + Vector2(0, 4), 14.0, Color(1.0, 0.6, 0.3, 0.08 * flicker))
		draw_circle(p + Vector2(0, 4), 8.0, Color(1.0, 0.65, 0.35, 0.12 * flicker))
		if p.y > SEA_TOP * PLACEHOLDER_CELL - 32:  # 碼頭口的燈籠掛在竹竿上
			draw_rect(Rect2(p + Vector2(-1, -6), Vector2(2, 24)), Pal.WOOD_DARK)
			draw_rect(Rect2(p + Vector2(-1, -6), Vector2(5, 2)), Pal.WOOD_DARK)
		else:
			draw_line(p + Vector2(0, -4), p, Pal.INK, 1.0)
		draw_rect(Rect2(p + Vector2(-3, 0), Vector2(6, 8)), Pal.CINNABAR)
		draw_rect(Rect2(p + Vector2(-2, 1), Vector2(4, 6)), Color8(220, 96, 60))
		draw_rect(Rect2(p + Vector2(-3, 0), Vector2(6, 1)), Pal.INK)
		draw_rect(Rect2(p + Vector2(-3, 7), Vector2(6, 1)), Pal.INK)


## 面對 NPC 時，在他頭上顯示名字，玩家知道按 Enter 會和誰說話。
func _draw_name_tag() -> void:
	if _dialogue.is_playing() or _is_moving():
		return
	var npc_id := _map.npc_at(_controlled_cell() + _facing)
	if npc_id.is_empty():
		return
	var font := Game.ui_font()
	var label := Story.speaker_name(npc_id)
	var width := font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
	var top := Art.actor_rect(npc_id, CELL_SIZE).position.y
	var head := _cell_pos(_controlled_cell() + _facing) + Vector2(CELL_SIZE / 2.0, top - 2)
	var box := Rect2(head - Vector2(width / 2.0 + 4, 14), Vector2(width + 8, 14)).abs()
	box.position = box.position.round()
	draw_rect(box, Color(Pal.INK, 0.85))
	draw_rect(box, Pal.GOLD, false, 1.0)
	draw_string(font, box.position + Vector2(4, 11), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Pal.PAPER)


func _cell_pos(cell: Vector2i) -> Vector2:
	return Vector2(cell * CELL_SIZE)
