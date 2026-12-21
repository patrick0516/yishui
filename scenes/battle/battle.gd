extends Node2D
## 戰鬥場景（ADR 0017）。規則在 src/combat/，這裡只管輸入和演出：
## 每次規則引擎寫進 events 的事情，照順序做成動畫、飄字和戰鬥紀錄。
## 要打哪一場由 GameState 記的待打戰鬥決定，資料在 data/battles。

signal player_done(recovery: float)

const Pal := preload("res://src/art/palette.gd")
const Art := preload("res://src/art/art_library.gd")
const Screen := preload("res://src/core/screen.gd")
const Drawer := preload("res://src/art/actor_drawer.gd")
const BoardPainter := preload("res://src/art/battle_board_painter.gd")
const AreaPainter := preload("res://src/art/area_painter.gd")
const Area := preload("res://src/town/area_data.gd")
const Outcome := preload("res://src/combat/battle_outcome.gd")
const GroundField := preload("res://src/art/ground_field.gd")
const GROUND_SHADER := preload("res://shaders/ground.gdshader")
const ACTOR_SIZE := Vector2(64, 96)      # 戰鬥中所有人一律 64×96，腳底踩在格子底邊（美術換圖時不用再改）
const FOOT_LIFT := 6.0
const DEFAULT_BATTLE := "harbor_raid"
const TOWN_SCENE := "res://scenes/town/town.tscn"
const CELL := 48                    # 戰鬥棋盤一格 48 像素（docs/design/09 第 6 節）
const STEP_TIME := 0.09
const ENEMY_DELAY := 0.3
const DIRECTIONS := {"ui_right": Vector2i.RIGHT, "ui_left": Vector2i.LEFT, "ui_down": Vector2i.DOWN, "ui_up": Vector2i.UP}

enum Phase { BUSY, MOVE, MENU, TARGET, BLINK, FACING, OVER }

var combat := Combat.new()
var ai: CombatAI
var phase := Phase.BUSY
var battle_id := ""
var _test_level := false   # 序章測試關（戰鬥資料寫 test_level）：打完回標題，不算經驗
var _rout_said := false
const TITLE_SCENE := "res://scenes/title/title.tscn"
const BOARD_LEFT_MIN := 190.0   # 左邊人物欄、提示欄的右緣
var texts: Dictionary = {}
var origin := Vector2.ZERO
var active: Fighter = null
var cursor := Vector2i.ZERO
# 敵人威脅範圍（協調者 12/21 定的玩法）：指著或點敵人看那個人的範圍，按住 Tab 或按左下的小按鈕看全部敵人
var _threat_hover := ""      # 滑鼠指著（或走位游標停在）的敵人
var _threat_pinned := ""     # 點過的敵人，再點一次取消
var _threat_key := false     # 按住 Tab
var _threat_toggle := false  # 滑鼠按了小按鈕
var _threat_cache := {}
var _threat_cache_key := 0
var reach: Dictionary = {}
var start_cell := Vector2i.ZERO
var menu_actions: Array = []        # 與 hud.menu 同順序：{kind, id}
var strikes: Array = []
var strike_index := 0
var chosen_skill := ""
var blink_cells: Array = []
var pending_recovery := 0.0
var party_record: Dictionary = {}
var seed_value := 0
var retry_count := 0
var _event_index := 0
var _pos: Dictionary = {}           # 角色 id → 畫素位置（格子左上角）
var _offset: Dictionary = {}
var _alpha: Dictionary = {}
var _flash: Dictionary = {}
var _shown_hp: Dictionary = {}
var _popups: Array = []
var _effects: Array = []  # 播放中的戰鬥特效：{id, pos（畫面上的中心）, t, flip}
var _pose: Dictionary = {}  # 角色 id -> 正在播的特殊動作（attack、hit），有動作圖才看得到
var _walking: Dictionary = {}  # 角色 id -> 這一步往哪個方向走
var _shake := 0.0
var _time := 0.0
var _background: Texture2D
var _map_ground: Texture2D
var _map_scale := 1.0
var _map_offset := Vector2.ZERO
var _ground_layer: ColorRect = null   # 白沙澳的地面用跟城鎮一樣的 shader 畫（CHANGELOG 0.31.0）
var _map_props: Array = []
var _overlay: Texture2D
var _hostage_cell := Vector2i(-1, -1)
var _tutorial_step := 0

@onready var hud = $Hud


func _ready() -> void:
	Game.set_mood("battle")
	battle_id = GameState.pending_battle_or(DEFAULT_BATTLE)
	var data := DataLibrary.battle(battle_id)
	if data.is_empty():
		push_error("找不到戰鬥 %s" % battle_id)
		Game.go_to(TOWN_SCENE)
		return
	texts = data.get("texts", {})
	_test_level = bool(data.get("test_level", false))
	# 這場的音樂寫在戰鬥資料的 music（夜襲用緊張的曲子），環境音照戰鬥的光線
	Sound.play_music(String(data.get("music", "battle")))
	Sound.play_ambience("harbor_night" if String(data.get("lighting", "")) == "night" else "harbor_day")
	party_record = GameState.get_flag("combat_party", {})
	var extra: Array = []
	var tone: String = String(GameState.get_flag("inner_tone", ""))
	var bandage: Dictionary = DataLibrary.progression().get("bandage_traits", {})
	if bandage.has(tone):
		extra.append(bandage[tone])
	# 同一場的種子存起來：讀檔或重打時亂數一樣（docs/design/09 第 3.4 節）
	var seed_flag := "battle_seed_" + battle_id
	seed_value = int(GameState.get_flag(seed_flag, 0))
	if seed_value == 0:
		seed_value = randi() % 1000000 + 1
		GameState.set_flag(seed_flag, seed_value)
	retry_count = int(GameState.get_flag("battle_retry_" + battle_id, 0))
	combat.setup(data, CombatProgress.overrides(party_record, extra), GameState.data.flags, seed_value,
		String(GameState.get_flag("difficulty", "normal")))
	_bring_bag_items()
	ai = CombatAI.new(combat)
	origin = Vector2(roundf((Screen.SIZE.x - combat.board.size.x * CELL) / 2.0), 76)
	# 比 12 格寬的棋盤（序章韋宅 16 格）：置中會被左邊的人物欄蓋住，改成貼著人物欄右邊放
	if origin.x < BOARD_LEFT_MIN and BOARD_LEFT_MIN + combat.board.size.x * CELL <= Screen.SIZE.x:
		origin.x = BOARD_LEFT_MIN
	_setup_backdrop(data)
	for f: Fighter in combat.fighters:
		_track(f)
	_event_index = combat.events.size()
	hud.show_banner(data.get("title", "交手"), texts.get("intro", ""), "battle_title_" + battle_id)
	await get_tree().create_timer(1.4).timeout
	hud.hide_banner()
	_loop()


## 棋盤畫在白沙澳的真實地圖上（data/battles 的 map）：地面照地圖畫成每格 48 像素，
## 棋盤外的房子、樹、物件照畫，棋盤內只疊上這場戰鬥的障礙與船板。沒有 map 時用獨立的棋盤背景。
func _setup_backdrop(data: Dictionary) -> void:
	var art := Art.background("battle_" + battle_id)
	if art:
		_background = art
		return
	var m: Dictionary = data.get("map", {})
	if m.is_empty():
		_background = BoardPainter.paint(combat.board, Vector2i(Screen.SIZE), Vector2i(origin), CELL)
		return
	var area := Area.load_area(m["area"])
	var map_origin := Vector2(m["origin"][0], m["origin"][1])
	_map_offset = origin - map_origin * CELL
	_map_ground = Art.background(m["area"])
	if _map_ground:
		_map_scale = float(CELL) / float(Screen.CELL)
	elif _use_shader_ground(area):
		_map_ground = ImageTexture.create_from_image(Image.create(1, 1, false, Image.FORMAT_RGBA8))
		_add_ground_layer(area)
	else:
		_map_ground = ImageTexture.create_from_image(AreaPainter.ground_image(area, CELL))
	var board_rect := Rect2(map_origin * CELL, Vector2(combat.board.size) * CELL)
	for prop: Dictionary in AreaPainter.props(area, CELL):
		# 跟城鎮一樣照劇情條件：還沒出現的船、還沒倒的燈柱不畫；換樣子的物件先挑好圖
		if prop.has("when") and not Story.conditions_hold(prop["when"]):
			continue
		for v: Dictionary in prop.get("art_variants", []):
			if Story.conditions_hold(v.get("when", [])):
				prop["art"] = v["art"]
				break
		if not (prop["rect"] as Rect2).intersects(board_rect):
			_map_props.append(prop)
	_map_props.sort_custom(func(a, b): return a["sort_y"] < b["sort_y"])
	_overlay = BoardPainter.paint_overlay(combat.board, CELL)
	_background = _overlay


func _use_shader_ground(area: Dictionary) -> bool:
	return bool(AreaPainter._tile_table().get("shader_ground", false)) and not area.get("indoor", false)


## 戰鬥地圖的地面跟城鎮一樣用 shaders/ground.gdshader 畫（每格 48，所以整塊放大 1.5 倍），畫在戰鬥畫面底下。
func _add_ground_layer(area: Dictionary) -> void:
	var map_px := Vector2(Area.size_of(area) * Screen.CELL)
	var ink := ColorRect.new()
	ink.color = Color(0.06, 0.06, 0.07)
	ink.size = Vector2(Screen.SIZE)
	ink.show_behind_parent = true
	ink.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ink)
	_ground_layer = ColorRect.new()
	_ground_layer.position = _map_offset
	_ground_layer.size = map_px * float(CELL) / float(Screen.CELL)
	_ground_layer.show_behind_parent = true
	_ground_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var field := ImageTexture.create_from_image(GroundField.build(area))
	var mat := ShaderMaterial.new()
	mat.shader = GROUND_SHADER
	mat.set_shader_parameter("field_near", field)
	mat.set_shader_parameter("field_lin", field)
	mat.set_shader_parameter("map_px", map_px)
	mat.set_shader_parameter("cell", float(Screen.CELL))
	_ground_layer.material = mat
	add_child(_ground_layer)


func _track(f: Fighter) -> void:
	_pos[f.id] = _cell_pos(f.cell)
	_offset[f.id] = Vector2.ZERO
	_alpha[f.id] = 1.0
	_shown_hp[f.id] = f.hp


func _name(f: Fighter) -> String:
	# 戰鬥時主角顯示「無名」（hero.json 的 display_name；本名裴照到結尾才點破）
	return String(f.actor.get("display_name", f.name))


# ---------------------------------------------------------------- 主迴圈

func _loop() -> void:
	while combat.result == "":
		var f := combat.next_actor()
		if f == null:
			break
		active = f
		_update_hud()
		var can_act := combat.begin_turn(f)
		await _play_events()
		if not can_act:
			if combat.result == "" and f.alive():
				combat.end_turn(f, 0.0)
				await _play_events()
			continue
		var recovery: float
		if f.team == "player":
			_show_tutorial()
			recovery = await _player_turn(f)
		else:
			await get_tree().create_timer(ENEMY_DELAY).timeout
			recovery = ai.play_enemy(f)
			await _play_events()
		combat.end_turn(f, recovery)
		await _play_events()
	_finish()


func _update_hud() -> void:
	hud.timeline = combat.preview_order(8).map(func(f): return {"name": _name(f), "team": f.team, "actor": String(f.actor.get("art", f.actor_id)), "boss": f.klass == "boss"})
	hud.active = active
	hud.active_name = _name(active) if active else ""
	hud.refresh()


func _show_tutorial() -> void:
	var lines: Array = texts.get("tutorial", [])
	if _tutorial_step < lines.size() and active.id == "hero":
		hud.show_story([lines[_tutorial_step]])
		_tutorial_step += 1
	else:
		hud.hide_story()


# ---------------------------------------------------------------- 我方回合

func _player_turn(f: Fighter) -> float:
	start_cell = f.cell
	_enter_move()
	var recovery: float = await player_done
	hud.hide_story()
	return recovery


func _enter_move() -> void:
	phase = Phase.MOVE
	reach = combat.board.reachable(active, combat.fighters)
	reach[active.cell] = 0
	cursor = active.cell
	hud.menu = []
	hud.preview_lines = []
	hud.preview_cards = []
	hud.hint = "方向鍵或滑鼠選格子\nEnter 或左鍵 走過去\n（原地也可以）"
	_update_hud()


func _enter_menu() -> void:
	phase = Phase.MENU
	hud.menu = []
	menu_actions = []
	var context := {"adjacent_enemy": combat.board.adjacent_enemy(active, active.cell, combat.fighters)}
	var skill_list: Array = ["unarmed"] if active.weapon_broken() and active.forced_skill == "" else active.skills
	for s: String in skill_list:
		var sk: Dictionary = Fighter.skill_data(s)
		var ok := active.can_use(s, context)
		var reason := ""
		if ok and sk.get("shape", "") != "self" and _strikes_for(s).is_empty():
			ok = false
			reason = "打不到"
		var sub := reason
		if sub == "":
			if int(active.cooldowns.get(s, 0)) > 0:
				sub = "冷卻 %d" % active.cooldowns[s]
			elif int(sk.get("qi", 0)) > 0:
				sub = "氣 %d" % sk["qi"]
			elif int(sk.get("mp", 0)) > 0:
				sub = "內力 %d" % sk["mp"]
		hud.menu.append({"label": sk.get("name", s), "sub": sub, "enabled": ok, "icon": "skills/" + s})
		menu_actions.append({"kind": "skill", "id": s})
	var forced := active.forced_skill != ""
	var potions := int(active.items.get("jinchuang_yao", 0))
	var commands := [
		{"label": "金創藥", "sub": "×%d" % potions, "enabled": potions > 0, "kind": "item", "id": "jinchuang_yao"},
		{"label": "守勢", "sub": "", "enabled": not combat.board.shallow(active.cell), "kind": "guard"},
		{"label": "運功", "sub": "", "enabled": true, "kind": "meditate"},
		{"label": "待機", "sub": "", "enabled": true, "kind": "wait"},
	]
	# 挾持時只亮剪燭；走不到挾持的人身邊時仍可待機，下次再出手
	if forced:
		commands = commands.slice(3)
	if true:
		for c: Dictionary in commands:
			hud.menu.append({"label": c["label"], "sub": c["sub"], "enabled": c["enabled"], "icon": "actions/" + String(c["kind"])})
			menu_actions.append(c)
	hud.menu_index = 0
	for i in hud.menu.size():
		if hud.menu[i]["enabled"]:
			hud.menu_index = i
			break
	hud.menu_title = "剪燭！" if forced else "要做什麼"
	hud.preview_lines = []
	hud.preview_cards = []
	hud.hint = "上下或滑鼠選\nEnter 或左鍵 確定\nEsc 或右鍵 重走"
	_update_hud()


func _strikes_for(s: String) -> Array:
	var list := combat.board.strikes(active, active.cell, s, combat.fighters)
	if active.forced_skill != "" and combat.hostage.has("taker"):
		list = list.filter(func(st): return st["targets"][0].id == combat.hostage["taker"])
	return list


func _enter_target(s: String) -> void:
	chosen_skill = s
	strikes = _strikes_for(s)
	strike_index = 0
	phase = Phase.TARGET
	hud.hint = "方向鍵或滑鼠換目標\nEnter 或左鍵 出招\nEsc 或右鍵 返回"
	_show_preview()


const EFFECT_NAMES := {"knockback": "擊退"}   # 不在 statuses.json 裡的效果


func _show_preview() -> void:
	var st: Dictionary = strikes[strike_index]
	var cards: Array = []
	var from_cell: Vector2i = st["land"]
	var sk := Fighter.skill_data(chosen_skill)
	var avoid: Array = [Rect2(_cell_pos(from_cell) + Vector2(0, -CELL), Vector2(CELL, CELL * 2))]
	for f: Fighter in combat.fighters:
		if f.alive() and f != active:
			avoid.append(Rect2(_cell_pos(f.cell) + Vector2(0, -CELL), Vector2(CELL, CELL * 2)))
	for t: Fighter in st["targets"]:
		var p := CombatFormulas.preview(active, t, chosen_skill, from_cell, combat.ctx())
		var d := float(p["damage"])
		var effects: Array = []
		for e: Dictionary in sk.get("effects", []):
			if e.get("when", "") == "back" and p["side"] != "back":
				continue
			var status_id := String(e["status"])
			effects.append({"name": String(DataLibrary.status(status_id).get("name", EFFECT_NAMES.get(status_id, status_id))),
				"chance": roundi(CombatFormulas.status_chance(e, t, p["side"]))})
		cards.append({"skill": chosen_skill, "skill_name": String(sk.get("name", chosen_skill)),
			"target": _name(t), "side": p["side"], "flanked": p["flanked"],
			"low": roundi(d * 0.95), "high": roundi(d * 1.05), "hit": roundi(p["hit"]),
			"crit": roundi(p["crit"]), "block": roundi(p["block"]), "effects": effects,
			"anchor": _cell_pos(t.cell), "avoid": avoid})
	hud.menu_title = String(sk.get("name", chosen_skill))
	hud.menu = []
	hud.preview_lines = []
	hud.preview_cards = cards
	_update_hud()


func _enter_facing(recovery: float) -> void:
	pending_recovery = recovery
	if not active.alive() or combat.result != "":
		player_done.emit(recovery)
		return
	phase = Phase.FACING
	hud.menu = []
	hud.preview_lines = []
	hud.preview_cards = []
	hud.hint = "方向鍵或點一邊定面向\nEnter 結束\n（背對敵人會被背擊）"
	_update_hud()


func _unhandled_input(event: InputEvent) -> void:
	if phase == Phase.OVER:
		if get_node_or_null("GameMenu") != null:
			return
		if event.is_action_pressed("ui_accept"):
			_leave()
		elif event.is_action_pressed("ui_cancel") and combat.result != "victory":
			# 輸了可以先調難度或讀檔再打（docs/design/09 第 3.8 節）
			var menu := GameMenu.new()
			menu.name = "GameMenu"
			add_child(menu)
			menu.open(GameMenu.BATTLE_TABS, "difficulty")
		return
	if event is InputEventKey and event.keycode == KEY_TAB and not event.echo:
		_threat_key = event.pressed
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and hud.threat_button_at(event.position):
		_threat_toggle = not _threat_toggle
		hud.threat_on = _threat_toggle
		hud.refresh()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseMotion:
		var over := _fighter_at(Vector2i(((event.position - origin) / CELL).floor()))
		_threat_hover = over.id if over != null and over.team == "enemy" else ""
	if phase == Phase.BUSY:
		return
	if event is InputEventMouse:
		_mouse(event)
		return
	if not event.is_pressed():
		return
	var dir := Vector2i.ZERO
	for action: String in DIRECTIONS:
		if event.is_action_pressed(action, true):
			dir = DIRECTIONS[action]
	var accept := event.is_action_pressed("ui_accept")
	var cancel := event.is_action_pressed("ui_cancel")
	match phase:
		Phase.MOVE:
			if dir != Vector2i.ZERO and combat.board.in_bounds(cursor + dir):
				cursor += dir
				var over := _fighter_at(cursor)
				_threat_hover = over.id if over != null and over.team == "enemy" else ""
			elif accept and reach.has(cursor):
				_confirm_move()
		Phase.MENU:
			if dir.y != 0 and not hud.menu.is_empty():
				hud.menu_index = posmod(hud.menu_index + dir.y, hud.menu.size())
				hud.refresh()
			elif accept and hud.menu[hud.menu_index]["enabled"]:
				_choose(menu_actions[hud.menu_index])
			elif cancel and active.cell != start_cell:
				_undo_move()
		Phase.TARGET:
			if dir != Vector2i.ZERO:
				strike_index = posmod(strike_index + (1 if dir.x + dir.y > 0 else -1), strikes.size())
				_show_preview()
			elif accept:
				_do_attack()
			elif cancel:
				_enter_menu()
		Phase.BLINK:
			if dir != Vector2i.ZERO:
				var i := blink_cells.find(cursor)
				cursor = blink_cells[posmod(i + (1 if dir.x + dir.y > 0 else -1), blink_cells.size())]
			elif accept:
				_do_blink()
			elif cancel:
				_enter_menu()
		Phase.FACING:
			if dir != Vector2i.ZERO:
				active.facing = dir
			elif accept:
				phase = Phase.BUSY
				player_done.emit(pending_recovery)
	get_viewport().set_input_as_handled()


## 滑鼠：移過去時游標跟著、選單跟著、目標跟著；左鍵等於 Enter，右鍵等於取消。
func _mouse(event: InputEventMouse) -> void:
	var cell := Vector2i(((event.position - origin) / CELL).floor())
	var on_board := combat.board.in_bounds(cell)
	var row: int = hud.menu_row_at(event.position)
	if event is InputEventMouseMotion:
		match phase:
			Phase.MOVE:
				if on_board:
					cursor = cell
			Phase.BLINK:
				if blink_cells.has(cell):
					cursor = cell
			Phase.MENU:
				if row >= 0 and row != hud.menu_index:
					hud.menu_index = row
					hud.refresh()
			Phase.TARGET:
				var i := _strike_with(cell)
				if i >= 0 and i != strike_index:
					strike_index = i
					_show_preview()
		return
	if not (event is InputEventMouseButton and event.pressed):
		return
	get_viewport().set_input_as_handled()
	if event.button_index == MOUSE_BUTTON_RIGHT:
		match phase:
			Phase.MENU:
				if active.cell != start_cell:
					_undo_move()
			Phase.TARGET, Phase.BLINK:
				_enter_menu()
		return
	if event.button_index != MOUSE_BUTTON_LEFT:
		return
	var clicked := _fighter_at(cell)
	if phase in [Phase.MOVE, Phase.MENU] and clicked != null and clicked.team == "enemy" and row < 0:
		_threat_pinned = "" if _threat_pinned == clicked.id else clicked.id
		return
	match phase:
		Phase.MOVE:
			if reach.has(cell):
				cursor = cell
				_confirm_move()
		Phase.MENU:
			if row >= 0 and hud.menu[row]["enabled"]:
				hud.menu_index = row
				_choose(menu_actions[row])
		Phase.TARGET:
			var i := _strike_with(cell)
			if i >= 0:
				strike_index = i
				_do_attack()
		Phase.BLINK:
			if blink_cells.has(cell):
				cursor = cell
				_do_blink()
		Phase.FACING:
			if on_board and cell != active.cell:
				var d := cell - active.cell
				active.facing = Vector2i(signi(d.x), 0) if absi(d.x) >= absi(d.y) else Vector2i(0, signi(d.y))
				phase = Phase.BUSY
				player_done.emit(pending_recovery)


## 哪一個出招選項打得到這一格（點敵人或點範圍裡的格子都算）。
func _strike_with(cell: Vector2i) -> int:
	for i in strikes.size():
		for t: Fighter in strikes[i]["targets"]:
			if t.cell == cell:
				return i
	for i in strikes.size():
		if strikes[i].get("aim", Vector2i(-99, -99)) == cell:
			return i
	return -1


func _confirm_move() -> void:
	phase = Phase.BUSY
	combat.move_to(active, cursor)
	await _play_events()
	_enter_menu()


func _undo_move() -> void:
	active.cell = start_cell
	_pos[active.id] = _cell_pos(start_cell)
	_enter_move()


func _choose(action: Dictionary) -> void:
	match action["kind"]:
		"skill":
			var s: String = action["id"]
			if Fighter.skill_data(s).get("shape", "") == "self":
				_enter_blink(s)
			else:
				_enter_target(s)
		"item":
			phase = Phase.BUSY
			var r := combat.use_item(active, action["id"])
			await _play_events()
			_enter_facing(r)
		"guard":
			phase = Phase.BUSY
			var r := combat.guard(active)
			await _play_events()
			_enter_facing(r)
		"meditate":
			phase = Phase.BUSY
			var r := combat.meditate(active)
			await _play_events()
			_enter_facing(r)
		"wait":
			phase = Phase.BUSY
			var r := combat.wait(active)
			await _play_events()
			_enter_facing(r)


func _do_attack() -> void:
	phase = Phase.BUSY
	hud.preview_lines = []
	hud.preview_cards = []
	var r := combat.attack(active, chosen_skill, strikes[strike_index])
	await _play_events()
	_enter_facing(r)


func _enter_blink(s: String) -> void:
	chosen_skill = s
	var n := int(Fighter.skill_data(s).get("blink", 0))
	blink_cells = [active.cell]
	for y in range(-n, n + 1):
		for x in range(-n, n + 1):
			var c := active.cell + Vector2i(x, y)
			if absi(x) + absi(y) <= n and c != active.cell and combat.board.free_cell(c, combat.fighters):
				blink_cells.append(c)
	cursor = active.cell
	phase = Phase.BLINK
	hud.menu = []
	hud.preview_lines = ["閃避 +30，不會被背擊", "可以瞬移到 %d 格內" % n]
	hud.hint = "方向鍵或滑鼠選位置\nEnter 或左鍵 確定\nEsc 或右鍵 返回"
	_update_hud()


func _do_blink() -> void:
	phase = Phase.BUSY
	var r := combat.self_skill(active, chosen_skill, cursor)
	await _play_events()
	_enter_facing(r)


# ---------------------------------------------------------------- 演出

func _play_events() -> void:
	while _event_index < combat.events.size():
		var e: Dictionary = combat.events[_event_index]
		_event_index += 1
		await _play(e)
	_update_hud()


func _actor(id: String) -> Fighter:
	return combat.find(id)


## 在某個角色身上（或兩人之間）播一個特效；assets/vfx 沒有那張圖就什麼都不做。
func _vfx(vfx_id: String, at_id: String, toward := Vector2.ZERO) -> void:
	if vfx_id.is_empty() or Art.vfx_image(vfx_id) == null or not _pos.has(at_id):
		return
	var center: Vector2 = _pos[at_id] + Vector2(CELL / 2.0, CELL / 2.0 - 16)
	_effects.append({"id": vfx_id, "pos": center + toward * CELL * 0.5, "t": 0.0, "flip": toward.x < 0})


func _vfx_for_skill(skill_id: String) -> String:
	return String(Art.vfx_table().get("skills", {}).get(skill_id, ""))


func _vfx_for_event(kind: String) -> String:
	return String(Art.vfx_table().get("events", {}).get(kind, ""))


## 角色擺一個特殊動作一小段時間（動作圖裡有才看得到）。
func _set_pose(id: String, pose: String, seconds: float) -> void:
	_pose[id] = {"name": pose, "left": seconds, "t0": _time}


func _popup(id: String, text: String, color: Color, rise: float = 0.0) -> void:
	var f := _actor(id)
	if f == null:
		return
	_popups.append({"text": text, "pos": _pos[id] + Vector2(CELL / 2.0, -64 - rise), "t": 0.0, "color": color})


func _play(e: Dictionary) -> void:
	match e["type"]:
		"move":
			await _walk(e["actor"], e["from"], e["to"])
		"skill":
			var f := _actor(e["actor"])
			var sk := Fighter.skill_data(e["skill"])
			_popup(e["actor"], sk.get("name", e["skill"]), Pal.GOLD, 16)
			hud.add_log("%s 使出「%s」" % [_name(f), sk.get("name", e["skill"])])
			if e.get("ultimate", false):
				hud.show_banner(sk.get("name", ""), _name(f))
				await get_tree().create_timer(0.9).timeout
				hud.hide_banner()
			# 有這招自己的出招動畫（例如主角的剪燭）就播它，沒有就播通用的出招
			var actor_art := _art_id(f)
			var swing := "skill_" + String(e["skill"])
			if Art.has_pose(actor_art, swing):
				_set_pose(f.id, swing, maxf(0.45, Art.anim_seconds(actor_art, swing)))
			else:
				_set_pose(f.id, "attack", 0.45)
			Sound.sfx("swing")
			if not e["targets"].is_empty():
				var t := _actor(e["targets"][0])
				var dir := Vector2(t.cell - f.cell).normalized()
				_vfx(_vfx_for_skill(e["skill"]), f.id, dir)
				await _lunge(e["actor"], dir)
			else:
				_vfx(_vfx_for_skill(e["skill"]), f.id)
		"damage":
			var t := _actor(e["target"])
			_shown_hp[t.id] = maxi(0, int(_shown_hp[t.id]) - int(e["amount"]))
			_flash[t.id] = 0.3
			_set_pose(t.id, "hit", 0.3)
			Sound.sfx({"crit": "crit", "block": "block"}.get(e["result"], "hit"))
			_vfx(_vfx_for_event("crit" if e["result"] == "crit" else ("block" if e["result"] == "block" else "hit")), t.id)
			_shake = 0.18 if e["result"] != "crit" else 0.3
			var label := "-%d" % e["amount"]
			if e["result"] == "execute":
				label = "斃命"
			elif e["result"] == "crit":
				label = "暴擊 -%d" % e["amount"]
			elif e["result"] == "block":
				label = "格擋 -%d" % e["amount"]
			_popup(t.id, label, Color8(240, 90, 70) if e["result"] != "block" else Pal.PAPER_DARK)
			if e["side"] == "back":
				_popup(t.id, "背擊", Pal.GOLD, 20)
			hud.add_log("%s 受傷 %d%s" % [_name(t), e["amount"], "（背擊）" if e["side"] == "back" else ""])
			await get_tree().create_timer(0.22).timeout
		"miss":
			Sound.sfx("miss")
			_popup(e["target"], "閃開", Pal.PAPER)
			hud.add_log("%s 閃開了" % _name(_actor(e["target"])))
			await get_tree().create_timer(0.2).timeout
		"status":
			_popup(e["actor"], DataLibrary.status(e["status"]).get("name", e["status"]), Color8(200, 160, 230), 30)
			if e["status"] == "broken_weapon":
				_vfx(_vfx_for_event("weapon_break"), e["actor"])
		"dot":
			_shown_hp[e["actor"]] = maxi(0, int(_shown_hp[e["actor"]]) - int(e["damage"]))
			_flash[e["actor"]] = 0.25
			_popup(e["actor"], "%s -%d" % [DataLibrary.status(e["status"]).get("name", ""), e["damage"]], Color8(220, 110, 90))
			await get_tree().create_timer(0.35).timeout
		"collide":
			_vfx(_vfx_for_event("collide"), e["actor"])
			_shown_hp[e["actor"]] = maxi(0, int(_shown_hp[e["actor"]]) - int(e["amount"]))
			_popup(e["actor"], "撞擊 -%d" % e["amount"], Color8(240, 90, 70), 20)
		"heal", "item":
			var f := _actor(e["actor"])
			_shown_hp[f.id] = f.hp
			_vfx(_vfx_for_event("heal"), f.id)
			Sound.sfx("heal", 0.02)
			_popup(f.id, "+%d" % int(e.get("amount", e.get("heal", 0))), Color8(120, 200, 120))
			if e["type"] == "item":
				hud.add_log("%s 用了金創藥" % _name(f))
			await get_tree().create_timer(0.3).timeout
		"down":
			var f := _actor(e["actor"])
			_set_pose(f.id, "down", 99.0)
			Sound.sfx("fall", 0.03)
			hud.add_log("%s 倒下了" % _name(f))
			await _fade(f.id, 1.0, 0.0)
		"retreat":
			var f := _actor(e["actor"])
			_vfx(_vfx_for_event("retreat"), f.id)
			var lines: Array = texts.get(String(e.get("event", "")), ["%s 退走了。" % _name(f)])
			hud.show_story(lines)
			await _fade(f.id, 1.0, 0.0)
			await get_tree().create_timer(1.2).timeout
			hud.hide_story()
		"stunned":
			_popup(e["actor"], "眩暈", Pal.PAPER_DARK)
			await get_tree().create_timer(0.4).timeout
		"hold_hostage":
			_popup(e["actor"], "挾持中", Pal.PAPER_DARK)
			await get_tree().create_timer(0.3).timeout
		"hostage":
			_hostage_cell = e["cell"]
			hud.show_story(texts.get(String(e.get("text", "alan_hostage")), ["%s被抓住了！" % Story.speaker_name(String(e.get("victim", "")))]))
			await get_tree().create_timer(2.2).timeout
		"hostage_freed":
			_hostage_cell = Vector2i(-1, -1)
			hud.hide_story()
			hud.add_log("%s掙脫，往村裡跑了" % Story.speaker_name(String(e.get("victim", "fisher_wife"))))
		"wave":
			for id: String in e["units"]:
				_track(_actor(id))
				_alpha[id] = 0.0
			hud.show_story(texts.get(String(e["wave"]), ["敵人的援兵到了。"]))
			for id: String in e["units"]:
				_fade(id, 0.0, 1.0)
			await get_tree().create_timer(1.6).timeout
			hud.hide_story()
		"phase2":
			var f := _actor(e["actor"])
			hud.show_story(["%s：「%s」" % [_name(f), e["line"]]])
			hud.add_log("%s 看穿了你的刀路" % _name(f))
			await get_tree().create_timer(1.8).timeout
			hud.hide_story()
		"meditate":
			_popup(e["actor"], "運功", Color8(120, 170, 230))
			await get_tree().create_timer(0.3).timeout
		"fire":
			hud.add_log("火箭落地，地上燒起來了")
		# ---- 序章（prologue/martial）：畏懼、潰逃、封燈、收手、解鎖
		"cower":
			_popup(e["actor"], "不敢上前", Pal.PAPER_DARK)
			await get_tree().create_timer(0.35).timeout
		"flee":
			var f := _actor(e["actor"])
			_popup(f.id, "逃了", Pal.PAPER_DARK)
			hud.add_log("%s 轉身逃了" % _name(f))
			if texts.has("rout") and not _rout_said:
				_rout_said = true
				hud.show_story(texts["rout"])
				await get_tree().create_timer(1.2).timeout
				hud.hide_story()
			await _fade(f.id, 1.0, 0.0)
		"seal":
			var f := _actor(e["actor"])
			_flash[f.id] = 0.6
			_popup(f.id, "封燈", Color8(150, 150, 150), 30)
			hud.show_story(["封燈：%s" % String(e.get("line", ""))])
			hud.add_log("封燈：%s" % String(e.get("line", "")))
			await get_tree().create_timer(1.4).timeout
			hud.hide_story()
		"spare":
			hud.show_story(texts.get("spare_choice", ["%s 撐著刀，站不起來了。" % _name(_actor(e["actor"]))]))
			await get_tree().create_timer(2.0).timeout
			hud.hide_story()
		"unlock":
			var sk := Fighter.skill_data(String(e["skill"]))
			hud.show_story(texts.get("unlock_" + String(e["skill"]), ["「%s」可以用了。" % sk.get("name", e["skill"])]))
			await get_tree().create_timer(1.4).timeout
			hud.hide_story()
		_:
			pass


func _walk(id: String, from: Vector2i, to: Vector2i) -> void:
	var path := _path(from, to)
	var f := _actor(id)
	var prev := from
	for cell: Vector2i in path:
		var a: Vector2 = _pos[id]
		var b := _cell_pos(cell)
		_walking[id] = cell - prev   # 走路時播走路動畫，朝上、朝下用正面、背面那組
		prev = cell
		var tween := create_tween()
		tween.tween_method(func(t: float) -> void: _pos[id] = a.lerp(b, t), 0.0, 1.0, STEP_TIME)
		await tween.finished
	_walking.erase(id)
	_pos[id] = _cell_pos(to)
	if f and f.team == "enemy":
		await get_tree().create_timer(0.08).timeout


## 只看地形的最短路（演出用）；走不到時直接滑過去。
func _path(from: Vector2i, to: Vector2i) -> Array:
	var came := {from: from}
	var q: Array = [from]
	var i := 0
	while i < q.size():
		var c: Vector2i = q[i]
		i += 1
		if c == to:
			break
		for d in CombatBoard.DIRS:
			var n: Vector2i = c + d
			if not came.has(n) and not combat.board.blocked(n):
				came[n] = c
				q.append(n)
	if not came.has(to):
		return [to]
	var path: Array = []
	var c := to
	while c != from:
		path.push_front(c)
		c = came[c]
	return path


func _lunge(id: String, dir: Vector2) -> void:
	var t1 := create_tween()
	t1.tween_method(func(t: float) -> void: _offset[id] = dir * 12.0 * t, 0.0, 1.0, 0.08)
	await t1.finished
	var t2 := create_tween()
	t2.tween_method(func(t: float) -> void: _offset[id] = dir * 12.0 * (1.0 - t), 0.0, 1.0, 0.12)
	await t2.finished


func _fade(id: String, from: float, to: float) -> void:
	var tw := create_tween()
	tw.tween_method(func(t: float) -> void: _alpha[id] = lerpf(from, to, t), 0.0, 1.0, 0.45)
	await tw.finished


# ---------------------------------------------------------------- 背包

## 背包裡能在戰鬥用的藥（何四娘賣的金創藥、撿到的）加到主角身上，排在這場本來發的之後用。
var _bag_items := {}


func _bring_bag_items() -> void:
	var hero := combat.find("hero")
	if hero == null:
		return
	for entry: Dictionary in StateChanges.inventory(GameState.data):
		if DataLibrary.item(entry["id"]).get("battle", false):
			_bag_items[entry["id"]] = int(entry["count"])
			hero.items[entry["id"]] = int(hero.items.get(entry["id"], 0)) + int(entry["count"])


## 打完：背包剩的不會比主角身上剩的多（先用掉本來發的，再用背包的）。
func _return_bag_items() -> void:
	var hero := combat.find("hero")
	for id: String in _bag_items:
		var left: int = int(hero.items.get(id, 0)) if hero != null else 0
		GameState.set_flag("item_" + id, mini(int(_bag_items[id]), left))


# ---------------------------------------------------------------- 結束

func _finish() -> void:
	phase = Phase.OVER
	hud.show_threat_button = false
	active = null
	hud.active = null
	hud.menu = []
	hud.preview_lines = []
	hud.preview_cards = []
	hud.hint = ""
	hud.timeline = []
	hud.hide_story()
	if _test_level:
		# 序章測試關：不算經驗、不動存檔裡的主角，按 Enter 回標題
		GameState.clear_pending_battle()
		hud.show_banner("勝　利" if combat.result == "victory" else "倒　下", "測試關結束　按 Enter 回標題", "battle_victory")
		hud.refresh()
		return
	if combat.result == "victory":
		var res := CombatProgress.apply(combat, party_record)
		GameState.set_flag("combat_party", res["party"])
		GameState.set_flags(combat.outcome_flags())
		_return_bag_items()
		var loot := CombatLoot.roll(combat, seed_value)
		CombatLoot.give(loot, GameState.data)
		res["lines"].append_array(loot["lines"])
		GameState.note_battle_won(battle_id)
		GameState.set_flag("battle_retry_" + battle_id, 0)
		var hero := combat.find("hero")
		if hero:
			# 城鎮顯示的氣血跟戰鬥同一套：上限照升級後的值，剩多少照戰鬥結束時
			var after := Fighter.from_actor("hero", CombatProgress.overrides(res["party"]).get("hero", {}))
			GameState.data.hero_max_hp = after.max_hp()
			GameState.set_hero_hp(maxi(1, hero.hp))
		GameState.clear_pending_battle()
		var lines: Array = res["lines"]
		hud.show_banner("勝　利", "　".join(lines.slice(0, 3)) + "　按 Enter 繼續", "battle_victory")
		for line: String in lines:
			hud.add_log(line)
	else:
		retry_count = Outcome.record_defeat(GameState.data, battle_id)
		hud.show_banner("敗　北", Outcome.defeat_hint(retry_count), "battle_defeat")
	hud.refresh()


func _leave() -> void:
	if _test_level:
		Game.go_to(TITLE_SCENE)
		return
	Game.go_to(Outcome.next_scene(combat.result))


# ---------------------------------------------------------------- 繪圖

func _process(delta: float) -> void:
	_time += delta
	if _ground_layer != null:
		(_ground_layer.material as ShaderMaterial).set_shader_parameter("anim_time", _time)
	_update_unit_rects()
	_shake = maxf(0.0, _shake - delta)
	for id: String in _flash.keys():
		_flash[id] -= delta
		if _flash[id] <= 0.0:
			_flash.erase(id)
	for p: Dictionary in _popups:
		p["t"] += delta
	var fx_fps := float(Art.vfx_table().get("fps", 12))
	for fx: Dictionary in _effects:
		fx["t"] += delta
	_effects = _effects.filter(func(fx): return fx["t"] * fx_fps < _vfx_frames(fx["id"]))
	for id: String in _pose.keys():
		_pose[id]["left"] -= delta
		if _pose[id]["left"] <= 0.0:
			_pose.erase(id)
	_popups = _popups.filter(func(p): return p["t"] < 1.0)
	queue_redraw()


func _cell_pos(c: Vector2i) -> Vector2:
	return origin + Vector2(c) * CELL


func _cell_rect(c: Vector2i) -> Rect2:
	return Rect2(_cell_pos(c), Vector2(CELL, CELL))


func _draw() -> void:
	if _background == null:
		return
	var shake := Vector2.ZERO
	if _shake > 0.0:
		shake = Vector2(randf_range(-2, 2), randf_range(-2, 2)).round()
	draw_set_transform(shake)
	if _map_ground:
		if _ground_layer == null:
			draw_rect(Rect2(Vector2.ZERO, Vector2(Screen.SIZE)), Color(0.06, 0.06, 0.07))
			draw_texture_rect(_map_ground, Rect2(_map_offset, _map_ground.get_size() * _map_scale), false)
		draw_set_transform(shake + _map_offset)
		for prop: Dictionary in _map_props:
			if prop["kind"] == "building":
				AreaPainter.draw_building_base_shadow(self, prop)
		for prop: Dictionary in _map_props:
			AreaPainter.draw_prop(self, prop, CELL, _time)
		draw_set_transform(shake)
		draw_texture(_overlay, origin)
		_draw_grid()
	else:
		draw_texture(_background, Vector2.ZERO)
	_draw_dark()
	for c: Vector2i in combat.board.fires:
		draw_rect(_cell_rect(c).grow(-4), Color(0.95, 0.45, 0.1, 0.45 + 0.15 * sin(_time * 9.0)))
	var pulse := 0.5 + 0.5 * sin(_time * 4.0)
	match phase:
		Phase.MOVE:
			for c: Vector2i in reach:
				_draw_overlay(c, "move", Color(0.34, 0.6, 0.86, 0.34 + 0.08 * pulse), pulse, reach)
		Phase.TARGET:
			var st: Dictionary = strikes[strike_index]
			var now: Array = st["targets"].map(func(t): return t.cell)
			var all_strikes := strike_cells(strikes)
			for c: Vector2i in all_strikes:
				if not now.has(c):
					_draw_overlay(c, "attack", Color(0.85, 0.3, 0.2, 0.22), pulse, all_strikes)
			for c: Vector2i in now:
				_draw_overlay(c, "area", Color(0.92, 0.28, 0.18, 0.4 + 0.15 * pulse), pulse, now)
			if st["land"] != active.cell:
				draw_rect(_cell_rect(st["land"]).grow(-6), Color(Pal.GOLD, 0.35))
		Phase.BLINK:
			for c: Vector2i in blink_cells:
				_draw_overlay(c, "move", Color(0.58, 0.46, 0.86, 0.34), pulse, blink_cells)
	_draw_threat()
	_draw_move_path(shake)
	var drawn: Array = combat.fighters.filter(func(f): return _alpha.get(f.id, 0.0) > 0.0)
	drawn.sort_custom(func(a, b): return _pos[a.id].y < _pos[b.id].y)
	for f: Fighter in drawn:
		_draw_fighter(f, shake)
	if _hostage_cell.x >= 0:
		var p := _cell_pos(_hostage_cell) + Vector2(CELL * 0.7, -36)
		draw_string(Game.ui_font(), p, "阿蘭嫂", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Pal.PAPER)
	if phase == Phase.FACING:
		_draw_facing_choices(pulse, shake)
	if phase in [Phase.MOVE, Phase.BLINK]:
		_draw_cursor(_cell_rect(cursor), 1.0 + pulse * 1.5)
	elif phase == Phase.TARGET:
		# 目標會被 64×96 的人蓋住，所以框線畫在人的上面
		for t: Fighter in strikes[strike_index]["targets"]:
			var body := Rect2(_pos[t.id] + Vector2((CELL - ACTOR_SIZE.x) / 2.0 + 6, CELL - ACTOR_SIZE.y - FOOT_LIFT), ACTOR_SIZE - Vector2(12, -FOOT_LIFT))
			draw_rect(body, Color(0.95, 0.3, 0.2, 0.55 + 0.3 * pulse), false, 2.0)
	for fx: Dictionary in _effects:
		_draw_vfx(fx)
	for p: Dictionary in _popups:
		_draw_popup(p)
	draw_set_transform(Vector2.ZERO)


func _vfx_frames(vfx_id: String) -> int:
	return int(Art.vfx_table().get("effects", {}).get(vfx_id, {}).get("frames", 1))


## 特效：橫排精靈表照時間取一格，中心對在位置上，朝左的招式左右翻。
func _draw_vfx(fx: Dictionary) -> void:
	var info: Dictionary = Art.vfx_table().get("effects", {}).get(fx["id"], {})
	var tex := Art.vfx_image(fx["id"])
	if tex == null or info.is_empty():
		return
	var size := Vector2(info["size"][0], info["size"][1])
	var frame := mini(int(fx["t"] * float(Art.vfx_table().get("fps", 12))), int(info["frames"]) - 1)
	var src := Rect2(Vector2(frame * size.x, 0), size)
	var dst := Rect2(fx["pos"] - size / 2.0, size)
	if fx["flip"]:
		dst = Rect2(dst.position.x + size.x, dst.position.y, -size.x, size.y)
	draw_texture_rect_region(tex, dst, src)


## 棋盤格線：半透明細線，範圍色塊只在走位、選目標時出現。
func _draw_grid() -> void:
	var size := Vector2(combat.board.size) * CELL
	var c := Color(1, 1, 1, 0.1)
	for y in combat.board.size.y + 1:
		draw_line(origin + Vector2(0, y * CELL), origin + Vector2(size.x, y * CELL), c, 1.0)
	for x in combat.board.size.x + 1:
		draw_line(origin + Vector2(x * CELL, 0), origin + Vector2(x * CELL, size.y), c, 1.0)


## 夜襲有亮暗規則：亮處以外蓋一層暗色。
func _draw_dark() -> void:
	match String(combat.battle.get("lighting", "")):
		"night":
			draw_rect(Rect2(Vector2.ZERO, Vector2(Screen.SIZE)), Color(0.05, 0.07, 0.16, 0.3))
		"dawn2", "dawn":
			draw_rect(Rect2(Vector2.ZERO, Vector2(Screen.SIZE)), Color(0.75, 0.6, 0.55, 0.12))
	if not combat.board.dark_rule:
		return
	# 暗處蓋暗色；緊貼亮處的那一圈蓋淡一點，亮暗交界不會是一條硬邊（規則上的亮處不變）
	for y in combat.board.size.y:
		for x in combat.board.size.x:
			var c := Vector2i(x, y)
			if combat.board.lit(c):
				continue
			var edge := false
			for d: Vector2i in [Vector2i(-1, -1), Vector2i(0, -1), Vector2i(1, -1), Vector2i(-1, 0), Vector2i(1, 0), Vector2i(-1, 1), Vector2i(0, 1), Vector2i(1, 1)]:
				var n := c + d
				if combat.board.in_bounds(n) and combat.board.lit(n):
					edge = true
					break
			draw_rect(_cell_rect(c), Color(0.04, 0.05, 0.12, 0.34 if edge else 0.5))
	# 燈的暖光：一層層淡淡的圓，中心最亮，跟著火光微微跳動
	for l: Dictionary in combat.board.lights:
		var center := _cell_pos(l["cell"]) + Vector2(CELL, CELL) / 2.0
		var reach := (float(l["radius"]) + 0.6) * CELL
		var flicker := 1.0 + 0.03 * sin(_time * 3.0)
		for k in 5:
			draw_circle(center, reach * flicker * (1.0 - k * 0.18), Color(1.0, 0.75, 0.4, 0.035))
		draw_circle(center, 10.0 + 2.0 * sin(_time * 3.0), Color(1.0, 0.8, 0.4, 0.25))


func _draw_fighter(f: Fighter, shake: Vector2) -> void:
	var base: Vector2 = _pos[f.id] + _offset[f.id]
	var alpha: float = _alpha[f.id]
	var ring: Color = Pal.GOLD if f.team == "player" else Pal.CINNABAR
	var foot := base + Vector2(CELL / 2.0, CELL - 8)
	# 腳下圈（09 第 6.5 節，48×24）：我方、敵方、目前行動者三張圖，沒有圖就畫橢圓
	var ring_art := Art.ui_image("battle/" + foot_ring_name(f.team, f == active and phase != Phase.OVER))
	if ring_art != null:
		draw_texture_rect(ring_art, Rect2(foot - Vector2(CELL / 2.0, CELL / 4.0), Vector2(CELL, CELL / 2.0)), false, Color(1, 1, 1, alpha))
	else:
		draw_set_transform(shake + foot, 0.0, Vector2(1.0, 0.4))
		draw_circle(Vector2.ZERO, CELL * 0.4, Color(0.1, 0.08, 0.06, 0.3 * alpha))
		draw_arc(Vector2.ZERO, CELL * 0.4, 0.0, TAU, 24, Color(ring, 0.9 * alpha), 2.0)
		draw_set_transform(shake)
	# 面向小箭頭：有 facing_arrow.png 就用圖（朝右，程式旋轉，畫小一點），沒有就畫三角形
	var tip := foot + Vector2(f.facing) * CELL * 0.46
	var arrow_art := Art.ui_image("battle/facing_arrow")
	if arrow_art != null:
		draw_set_transform(shake + tip - Vector2(f.facing) * 5, Vector2(f.facing).angle())
		draw_texture_rect(arrow_art, Rect2(-6, -6, 12, 12), false, Color(1, 1, 1, alpha))
		draw_set_transform(shake)
	else:
		draw_colored_polygon(PackedVector2Array([tip, tip - Vector2(f.facing) * 6 + Vector2(f.facing.y, f.facing.x) * 4,
			tip - Vector2(f.facing) * 6 - Vector2(f.facing.y, f.facing.x) * 4]), Color(ring, alpha))
	var side := 1 if f.facing.x > 0 else (-1 if f.facing.x < 0 else (1 if f.team == "player" else -1))
	var tint := Color(1, 1, 1, alpha)
	if _flash.has(f.id) and int(_flash[f.id] * 20.0) % 2 == 0:
		tint = Color(1.0, 0.35, 0.3, alpha)
	var rect := Rect2(base + Vector2((CELL - ACTOR_SIZE.x) / 2.0, CELL - ACTOR_SIZE.y - FOOT_LIFT), ACTOR_SIZE)
	rect.position = rect.position.round()
	var face := f.facing if f.facing.x != 0 else Vector2i(side, 0)
	var pose: String = _pose[f.id]["name"] if _pose.has(f.id) else "battle_idle"
	var pose_time: float = _time - float(_pose[f.id]["t0"]) if _pose.has(f.id) else -1.0
	var moving := false
	if _walking.has(f.id) and not _pose.has(f.id):
		var step: Vector2i = _walking[f.id]
		moving = true
		pose = ""
		face = step
		if step.x != 0:
			side = step.x
	Drawer.draw(self, _art_id(f), rect, face, side, 0, moving, _time, tint, shake, pose, pose_time)
	# 小血條 40×4、內力條 40×2（09 第 6.5 節），腳下，有圖就照九宮格拉長
	var bar := Rect2(base + Vector2(4, CELL - 4), Vector2(CELL - 8, 4))
	_draw_mini_bar(bar, float(_shown_hp.get(f.id, f.hp)) / f.max_hp(), "bar_hp_" + f.team, Color(ring, alpha), alpha)
	if f.max_mp() > 0:
		var mp_bar := Rect2(bar.position + Vector2(0, 5), Vector2(bar.size.x, 2))
		_draw_mini_bar(mp_bar, float(f.mp) / f.max_mp(), "bar_mp", Color(Color8(70, 120, 170), alpha), alpha)
	_draw_status_icons(f, bar, alpha)
	if f == active and phase != Phase.OVER:
		var arrow := base + Vector2(CELL / 2.0, rect.position.y - base.y - 4 + sin(_time * 6.0) * 2.0)
		draw_colored_polygon(PackedVector2Array([arrow + Vector2(-5, -6), arrow + Vector2(5, -6), arrow]), Pal.GOLD)


## 狀態圖示（docs/design/09 第 6.4 節）：血條右邊並排最多 4 個，16×16。
## 有 assets/icons/status/<狀態id>.png 就用圖，沒有就畫一個小方塊寫狀態名的第一個字。
func _draw_status_icons(f: Fighter, bar: Rect2, alpha: float) -> void:
	if not f.alive():
		return
	var shown := 0
	for st: String in f.statuses.keys():
		if shown >= 4:
			break
		var at := Vector2(bar.position.x + shown * 17, bar.position.y + 9)
		var icon := Art.status_icon(st)
		if icon != null:
			draw_texture_rect(icon, Rect2(at, Vector2(16, 16)), false, Color(1, 1, 1, alpha))
		else:
			var label := String(DataLibrary.status(st).get("name", st)).left(1)
			draw_rect(Rect2(at, Vector2(16, 16)), Color(Pal.INK, 0.85 * alpha))
			draw_rect(Rect2(at, Vector2(16, 16)), Color(Pal.GOLD, 0.8 * alpha), false, 1.0)
			draw_string(Game.ui_font(), at + Vector2(2, 13), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(Pal.PAPER, alpha))
		shown += 1


## 游標（docs/design/09 第 6.5 節）：assets/ui/battle/cursor.png 是一排 48×48 的格子（設計是 4 幀墨點呼吸），
## 一秒換 6 幀；沒有圖就用程式畫四個角。
func _draw_cursor(rect: Rect2, inset: float) -> void:
	var art := Art.ui_image("battle/cursor")
	if art != null:
		var h := float(art.get_height())
		var frames := maxi(1, int(art.get_width() / h))
		var frame := int(_time * 6.0) % frames
		draw_texture_rect_region(art, rect, Rect2(frame * h, 0, h, h))
		return
	var r := rect.grow(-inset + 1.0)
	var arm := 9.0
	var corners := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	var dirs := [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]
	for i in 4:
		var c: Vector2 = corners[i]
		var d: Vector2 = dirs[i]
		draw_line(c, c + Vector2(d.x * arm, 0), Pal.PAPER, 2.0)
		draw_line(c, c + Vector2(0, d.y * arm), Pal.PAPER, 2.0)


## 範圍覆蓋（09 第 6.5 節，48×48）：assets/ui/battle/overlay_<move|attack|area>.png，
## move 可移動（青）、attack 這招打得到的格子（朱）、area 這一下會打到的格子（暗金）。
## 有圖就照原本的明暗呼吸畫上去，沒有圖就畫 fallback 的半透明色塊。
## 沒有圖時：整片淡淡的半透明色，再沿著這片範圍的外緣描一圈亮一點的邊（region 是同一片的所有格子），
## 看起來是一塊範圍，不是一格一格的方塊。
func _draw_overlay(c: Vector2i, kind: String, fallback: Color, pulse: float, region: Variant = null) -> void:
	var art := Art.ui_image("battle/overlay_" + kind)
	var r := _cell_rect(c)
	if art != null:
		# 有正式圖時也淡一點，再描外框：看起來是一塊範圍，不是一片方格
		draw_texture_rect(art, r, false, Color(1, 1, 1, 0.4 + 0.15 * pulse))
	else:
		draw_rect(r, Color(fallback, fallback.a * 0.55))
	if region == null:
		draw_rect(r.grow(-1), Color(fallback, 0.8), false, 1.0)
		return
	var edge := Color(fallback.lightened(0.25), minf(1.0, 0.7 + 0.2 * pulse))
	for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		if (region as Dictionary).has(c + d) if region is Dictionary else (region as Array).has(c + d):
			continue
		var a := r.position + Vector2(maxi(d.x, 0) * r.size.x, maxi(d.y, 0) * r.size.y)
		var b := a + (Vector2(0, r.size.y) if d.x != 0 else Vector2(r.size.x, 0))
		var inward := -Vector2(d) * 1.0
		draw_line(a + inward, b + inward, edge, 2.0)


## 這招所有出手方式打得到的格子（去掉重複）。
static func strike_cells(list: Array) -> Array:
	var out: Array = []
	for st: Dictionary in list:
		for t in st["targets"]:
			if not out.has(t.cell):
				out.append(t.cell)
	return out


static func foot_ring_name(team: String, is_active: bool) -> String:
	if is_active:
		return "foot_active"
	return "foot_player" if team == "player" else "foot_enemy"


## 腳下小條：有 assets/ui/battle/bar_back.png（底）和 <fill>.png（滿格的樣子）就用圖，
## 兩張都當九宮格拉長（左右各留 1 像素）；沒有圖就畫色塊。
func _draw_mini_bar(r: Rect2, ratio: float, fill: String, color: Color, alpha: float) -> void:
	ratio = clampf(ratio, 0.0, 1.0)
	var back := Art.ui_image("battle/bar_back")
	var full := Art.ui_image("battle/" + fill)
	if back != null:
		draw_texture_rect(back, r, false, Color(1, 1, 1, alpha))
	else:
		draw_rect(r, Color(0.27, 0.12, 0.11, alpha))
	if ratio <= 0.0:
		return
	var filled := Rect2(r.position, Vector2(maxf(1.0, r.size.x * ratio), r.size.y))
	if full != null:
		var src := Rect2(Vector2.ZERO, Vector2(full.get_width() * ratio, full.get_height()))
		draw_texture_rect_region(full, filled, src, Color(1, 1, 1, alpha))
	else:
		draw_rect(filled, color)


## 結束行動選面向（09 第 6.5 節，24×24）：角色四邊各一個箭頭，現在的面向亮、其他暗。
## 有 assets/ui/battle/facing_arrow.png（朝右）就旋轉來用，沒有就畫三角形。
func _draw_facing_choices(pulse: float, shake: Vector2) -> void:
	var art := Art.ui_image("battle/facing_arrow")
	# 繞著腳下圈擺（上方那個會壓在腿上，所以畫在人物上面、加墨色描邊）
	var foot: Vector2 = _pos[active.id] + _offset[active.id] + Vector2(CELL / 2.0, CELL - 8)
	for d: Vector2i in CombatBoard.DIRS:
		var on := d == active.facing
		var at: Vector2 = foot + Vector2(d) * Vector2(CELL * 0.5 + 12, CELL * 0.4)
		var tint := Color(1, 1, 1, 0.65 + 0.35 * pulse) if on else Color(1, 1, 1, 0.4)
		if art != null:
			draw_set_transform(shake + at, Vector2(d).angle())
			draw_texture_rect(art, Rect2(-12, -12, 24, 24), false, tint)
			draw_set_transform(shake)
			continue
		var dir := Vector2(d)
		var side := Vector2(-dir.y, dir.x)
		var color := Color(Pal.GOLD, tint.a) if on else Color(Pal.PAPER, tint.a)
		var tri := PackedVector2Array([at + dir * 9, at - dir * 6 + side * 8, at - dir * 6 - side * 8])
		draw_colored_polygon(tri, color)
		tri.append(tri[0])
		draw_polyline(tri, Color(Pal.INK, 0.8), 1.0)


## 畫這個人用哪一套動作圖：同一種敵人有第二配色（例如 pirate_blade_b）時，隔一個用第二配色，
## 一眼分得出兩個刀手。看戰鬥資料裡 id 的最後一個字：blade_a 原色、blade_b 第二配色、blade_c 原色。
func _art_id(f: Fighter) -> String:
	# 角色資料可以寫 art 借別人的圖（序章的全盛裴照先借白沙澳裴照的圖）
	return art_variant(String(f.actor.get("art", f.actor_id)), f.id)


static func art_variant(actor_id: String, fighter_id: String) -> String:
	var alt := actor_id + "_b"
	if fighter_id.is_empty() or not Art.has_anim(alt):
		return actor_id
	var last := fighter_id.unicode_at(fighter_id.length() - 1)
	var order := -1
	if last >= 48 and last <= 57:       # 0-9
		order = last - 48
	elif last >= 97 and last <= 122:    # a-z
		order = last - 97
	return alt if order >= 0 and order % 2 == 1 else actor_id


## 每個看得到的人身體佔的畫面範圍，給提示框避開；位置變了才請 HUD 重畫。
func _update_unit_rects() -> void:
	if combat == null:
		return
	var rects: Array = []
	for f: Fighter in combat.fighters:
		if _alpha.get(f.id, 0.0) > 0.0 and _pos.has(f.id):
			var base: Vector2 = _pos[f.id]
			rects.append(Rect2(base + Vector2((CELL - ACTOR_SIZE.x) / 2.0 + 8, CELL - ACTOR_SIZE.y - FOOT_LIFT), ACTOR_SIZE - Vector2(16, 0)))
	if rects != hud.unit_rects:
		hud.unit_rects = rects
		hud.refresh()


func _fighter_at(c: Vector2i) -> Fighter:
	if combat == null:
		return null
	for f: Fighter in combat.fighters:
		if f.alive() and f.cell == c:
			return f
	return null


## 某個敵人的威脅範圍（快取：所有人的位置、生死沒變就不重算）。
func _threat_for(f: Fighter) -> Dictionary:
	var parts: Array = []
	for o: Fighter in combat.fighters:
		parts.append([o.id, o.cell, o.alive()])
	var key := hash(parts)
	if key != _threat_cache_key:
		_threat_cache = {}
		_threat_cache_key = key
	if not _threat_cache.has(f.id):
		_threat_cache[f.id] = combat.board.threat(f, combat.fighters)
	return _threat_cache[f.id]


## 全部活著的敵人威脅範圍合起來（走得到加打得到）。
func _threat_all() -> Array:
	var cells := {}
	for f: Fighter in combat.fighters:
		if f.alive() and f.team == "enemy":
			var t := _threat_for(f)
			for c: Vector2i in t["move"]:
				cells[c] = true
			for c: Vector2i in t["attack"]:
				cells[c] = true
	return cells.keys()


## 威脅範圍：按住 Tab 或開了小按鈕時，全部敵人的範圍淡淡一層紅；
## 指著或點著某個敵人時，那個人走得到的格子淡紅、走過去打得到的格子畫朱色斜紋。
## 圖：assets/ui/battle/overlay_threat.png（斜紋，打得到的格子和全部敵人用）、overlay_threat_move.png（敵人走得到的格子），48×48。
func _draw_threat() -> void:
	if phase == Phase.OVER or combat == null:
		return
	var hatch := Art.ui_image("battle/overlay_threat")
	var move_art := Art.ui_image("battle/overlay_threat_move")
	if _threat_key or _threat_toggle:
		for c: Vector2i in _threat_all():
			if hatch != null:
				draw_texture_rect(hatch, _cell_rect(c), false, Color(1, 1, 1, 0.55))
			else:
				draw_rect(_cell_rect(c), Color(0.85, 0.18, 0.12, 0.16))
	var who := _threat_pinned if _threat_pinned != "" else _threat_hover
	var f := _actor(who) if who != "" else null
	if f == null or not f.alive():
		return
	var t := _threat_for(f)
	for c: Vector2i in t["move"]:
		if move_art != null:
			draw_texture_rect(move_art, _cell_rect(c), false)
		else:
			draw_rect(_cell_rect(c).grow(-2), Color(0.85, 0.18, 0.12, 0.14))
	for c: Vector2i in t["attack"]:
		if hatch != null:
			draw_texture_rect(hatch, _cell_rect(c), false)
		else:
			_draw_hatch(_cell_rect(c).grow(-2), Color(0.85, 0.18, 0.12, 0.45))


## 程式畫的斜紋：每 8 像素一條左下到右上的線。
func _draw_hatch(r: Rect2, color: Color) -> void:
	var step := 8.0
	var k := 0.0
	while k < r.size.x + r.size.y:
		var a := Vector2(r.position.x + maxf(0.0, k - r.size.y), r.position.y + minf(k, r.size.y))
		var b := Vector2(r.position.x + minf(k, r.size.x), r.position.y + maxf(0.0, k - r.size.x))
		draw_line(a, b, color, 1.5)
		k += step


## 走位時從自己到游標（選目標時到出手的位置）的路線。
func _draw_move_path(shake: Vector2) -> void:
	var to := Vector2i(-1, -1)
	if phase == Phase.MOVE and reach.has(cursor):
		to = cursor
	elif phase == Phase.TARGET and strikes[strike_index]["land"] != active.cell:
		to = strikes[strike_index]["land"]
	if to.x < 0 or to == active.cell:
		return
	var cells: Array = [active.cell]
	cells.append_array(_path(active.cell, to))
	var arts := {}
	for piece: String in PATH_PIECES:
		arts[piece] = Art.ui_image("battle/path_" + piece)
	for p: Dictionary in path_pieces(cells):
		var center := _cell_pos(p["cell"]) + Vector2(CELL, CELL) / 2.0
		var art: Texture2D = arts[p["piece"]]
		if art != null:
			draw_set_transform(shake + center, p["turns"] * PI / 2.0)
			draw_texture_rect(art, Rect2(-Vector2(CELL, CELL) / 2.0, Vector2(CELL, CELL)), false)
			continue
		draw_set_transform(shake)
		_draw_path_fallback(p, center)
	draw_set_transform(shake)


## 沒有路徑圖時：格子中心連一串墨點，最後一格畫箭頭。
func _draw_path_fallback(p: Dictionary, center: Vector2) -> void:
	var color := Color(Pal.PAPER, 0.85)
	for d: Vector2i in p["links"]:
		for i in 3:
			draw_circle(center + Vector2(d) * CELL * (0.12 + 0.16 * i), 2.5, color)
	if p["piece"] == "head":
		var dir := Vector2.RIGHT.rotated(p["turns"] * PI / 2.0)
		var side := Vector2(-dir.y, dir.x)
		draw_colored_polygon(PackedVector2Array([center + dir * 11, center - dir * 7 + side * 9, center - dir * 7 - side * 9]), color)


## 路徑圖（docs/design/09 第 6.5 節，48×48 × 4 張，程式旋轉）：
## start 起點（朝右出去）、straight 直線（左右通）、turn 轉彎（接左邊和下面）、head 箭頭（從左邊來、尖端朝右）。
## cells 第一格是自己站的位置。回傳每格 {cell, piece, turns（順時針轉幾個 90 度）, links（這格往哪幾個方向接）}。
const PATH_PIECES := ["start", "straight", "turn", "head"]


static func path_pieces(cells: Array) -> Array:
	var out: Array = []
	for i in cells.size():
		var c: Vector2i = cells[i]
		var links: Array = []
		if i > 0:
			links.append(Vector2i(cells[i - 1]) - c)
		if i < cells.size() - 1:
			links.append(Vector2i(cells[i + 1]) - c)
		var piece := "straight"
		var turns := 0
		if links.size() == 1 and i == 0:
			piece = "start"
			turns = _turns_of(links[0])
		elif links.size() == 1:
			piece = "head"
			turns = _turns_of(-Vector2i(links[0]))
		elif links.size() == 2 and Vector2i(links[0]) == -Vector2i(links[1]):
			turns = 0 if Vector2i(links[0]).y == 0 else 1
		elif links.size() == 2:
			piece = "turn"
			# 轉彎圖接左邊和下面；順時針轉 k 次後接的兩邊要等於這格的兩邊
			for k in 4:
				var a := _rotate_cw(Vector2i.LEFT, k)
				var b := _rotate_cw(Vector2i.DOWN, k)
				if (a == links[0] and b == links[1]) or (a == links[1] and b == links[0]):
					turns = k
					break
		else:
			continue
		out.append({"cell": c, "piece": piece, "turns": turns, "links": links})
	return out


static func _turns_of(dir: Vector2i) -> int:
	for k in 4:
		if _rotate_cw(Vector2i.RIGHT, k) == dir:
			return k
	return 0


static func _rotate_cw(v: Vector2i, k: int) -> Vector2i:
	var out := v
	for i in k:
		out = Vector2i(-out.y, out.x)
	return out


## 傷害數字字型（docs/design/09 第 6.5 節）：assets/ui/digits.png 每字 12×16、assets/ui/digits_crit.png 每字 16×20，
## 字的順序是 DIGIT_ORDER，三列顏色：白（傷害）、暗金（暴擊）、霜藍（回血、閃開）。有圖就用圖寫數字。
const DIGIT_ORDER := "0123456789+-暴擋閃失"


static func _popup_glyphs(text: String) -> Dictionary:
	var row := 0
	var glyphs := text
	if text.begins_with("暴擊 "):
		row = 1
		glyphs = "暴" + text.substr(3)
	elif text.begins_with("格擋 "):
		glyphs = "擋" + text.substr(3)
	elif text == "閃開":
		row = 2
		glyphs = "閃"
	elif text.begins_with("+"):
		row = 2
	for ch in glyphs:
		if DIGIT_ORDER.find(ch) < 0:
			return {}
	return {"glyphs": glyphs, "row": row, "crit": row == 1}


func _draw_popup_digits(p: Dictionary, pos: Vector2, alpha: float) -> bool:
	var g := _popup_glyphs(String(p["text"]))
	if g.is_empty():
		return false
	var tex := Art.ui_image("digits_crit" if g["crit"] else "digits")
	if tex == null:
		return false
	var size := Vector2(16, 20) if g["crit"] else Vector2(12, 16)
	var glyphs: String = g["glyphs"]
	var x := pos.x - glyphs.length() * size.x / 2.0
	for ch in glyphs:
		var src := Rect2(DIGIT_ORDER.find(ch) * size.x, g["row"] * size.y, size.x, size.y)
		draw_texture_rect_region(tex, Rect2(Vector2(x, pos.y - size.y).round(), size), src, Color(1, 1, 1, alpha))
		x += size.x
	return true


func _draw_popup(p: Dictionary) -> void:
	var font := Game.ui_font()
	var t: float = p["t"]
	var pos: Vector2 = p["pos"] + Vector2(0, -t * 22.0)
	var color: Color = p["color"]
	color.a = clampf(1.6 - t * 1.8, 0.0, 1.0)
	if _draw_popup_digits(p, pos, color.a):
		return
	var text: String = p["text"]
	var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
	var at := (pos - Vector2(width / 2.0, 0)).round()
	draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, 4, Color(Pal.INK, color.a))
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, color)
