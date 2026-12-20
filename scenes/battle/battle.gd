extends Node2D
## 戰鬥場景。要打哪一場由 GameState 記的待打戰鬥決定，資料在 data/battles（ADR 0007）。
## 輪到我方：方向鍵移動游標、Enter 走到藍色格；走完後方向鍵選相鄰敵人、Enter 攻擊，Esc 不攻擊直接結束。
## 敵方自動行動。敵方全倒算勝利，我方全倒算失敗，結束後回漁港。
## 規則見 ADR 0003（行動順序）與 ADR 0005（命中與傷害）；畫面見 ADR 0008。
## 邏輯以格子為準，走路、出招、受傷的動畫只是表演，播的時候不收按鍵（Phase.BUSY）。

const Grid := preload("res://src/battle/battle_grid.gd")
const Unit := preload("res://src/battle/battle_unit.gd")
const Order := preload("res://src/battle/turn_order.gd")
const Rules := preload("res://src/battle/combat_rules.gd")
const AI := preload("res://src/battle/battle_ai.gd")
const Setup := preload("res://src/battle/battle_setup.gd")
const Pal := preload("res://src/art/palette.gd")
const Art := preload("res://src/art/art_library.gd")
const Screen := preload("res://src/core/screen.gd")
const Drawer := preload("res://src/art/actor_drawer.gd")
const BattlePainter := preload("res://src/art/battle_painter.gd")
const DEFAULT_BATTLE := "harbor_raid"
const TOWN_SCENE := "res://scenes/town/town.tscn"
const CELL_SIZE := Screen.CELL
## 棋盤依大小在畫面上置中（_ready 算），但上緣至少留 GRID_TOP 給標題。
const GRID_TOP := 56
const ENEMY_DELAY := 0.35  # 敵方每個動作之間停多久（秒），讓玩家看得到
const STEP_TIME := 0.09  # 走一格的動畫時間
const BANNER_TIME := 1.4
const DIRECTIONS := {
	"ui_left": Vector2i.LEFT,
	"ui_right": Vector2i.RIGHT,
	"ui_up": Vector2i.UP,
	"ui_down": Vector2i.DOWN,
}

enum Phase { MOVE, ACT, ENEMY, OVER, BUSY }

var rng := RandomNumberGenerator.new()
var _grid: Grid
var _units: Array = []
var _order: Array = []
var _turn_index := -1
var _phase := Phase.BUSY
var _cursor := Vector2i.ZERO
var _reachable: Array[Vector2i] = []
var _on_victory: Dictionary = {}
var _on_defeat: Dictionary = {}
var _background: Texture2D
var _grid_origin := Vector2(0, GRID_TOP)
var _shake_offset := Vector2.ZERO  # 這一幀畫面震動的位移，畫角色翻轉時要保留

## 只給畫面用的狀態
var _pos: Dictionary = {}  # Unit -> 畫素位置（格子左上角）
var _offset: Dictionary = {}  # Unit -> 出招前衝、閃避的位移
var _facing: Dictionary = {}  # Unit -> 面向
var _flash: Dictionary = {}  # Unit -> 受傷閃紅剩幾秒
var _alpha: Dictionary = {}  # Unit -> 透明度（倒下時淡出）
var _popups: Array = []  # 飄出來的傷害數字
var _shake := 0.0
var _battle_id := ""
var _time := 0.0

@onready var _hud = $Hud


func _ready() -> void:
	rng.randomize()
	Game.set_mood("battle")
	var battle_id := GameState.pending_battle_or(DEFAULT_BATTLE)
	_battle_id = battle_id
	var setup := Setup.load_battle(battle_id, GameState.data)
	if not setup["errors"].is_empty():
		for error: String in setup["errors"]:
			push_error(error)
		Game.go_to(TOWN_SCENE)
		return
	_grid = setup["grid"]
	_units = setup["units"]
	_on_victory = setup["on_victory"]
	_on_defeat = setup["on_defeat"]
	_order = Order.sort_units(_units)
	var blocked: Array = []
	for y in _grid.size.y:
		for x in _grid.size.x:
			if not _grid.is_walkable(Vector2i(x, y)):
				blocked.append(Vector2i(x, y))
	_grid_origin = Vector2(roundf((Screen.SIZE.x - _grid.size.x * CELL_SIZE) / 2.0),
			maxf(GRID_TOP, roundf((Screen.SIZE.y - _grid.size.y * CELL_SIZE) / 2.0) - 16))
	_background = BattlePainter.paint(Vector2i(Screen.SIZE), _grid.size, blocked, Vector2i(_grid_origin), CELL_SIZE)
	for unit: Unit in _units:
		_pos[unit] = _cell_pos(unit.cell)
		_offset[unit] = Vector2.ZERO
		_facing[unit] = Vector2i.RIGHT if unit.team == Unit.Team.PLAYER else Vector2i.LEFT
		_alpha[unit] = 1.0
	_hud.set_title(setup["title"])
	_hud.show_units(_order, null, _name)
	_hud.show_banner(setup["title"] if not setup["title"].is_empty() else "交手", "敵方全倒即勝")
	await get_tree().create_timer(BANNER_TIME).timeout
	_hud.hide_banner()
	_next_turn()


func _active() -> Unit:
	return _order[_turn_index]


func _next_turn() -> void:
	var result := Rules.outcome(_units)
	if not result.is_empty():
		_finish(result)
		return
	_turn_index = (_turn_index + 1) % _order.size()
	if not _active().is_alive():
		_next_turn()
		return
	if _active().team == Unit.Team.PLAYER:
		_phase = Phase.MOVE
		_reachable = _grid.reachable_cells(_active().cell, _active().move_range, AI.occupied_cells(_units, _active()))
		_cursor = _active().cell
		_refresh()
	else:
		_phase = Phase.ENEMY
		_refresh()
		_run_enemy_turn()


func _run_enemy_turn() -> void:
	var unit := _active()
	var plan := AI.plan(unit, _units, _grid)
	await get_tree().create_timer(ENEMY_DELAY).timeout
	await _walk(unit, plan["move_to"])
	if plan["target"] != null:
		await get_tree().create_timer(ENEMY_DELAY * 0.5).timeout
		await _attack(unit, plan["target"])
	_next_turn()


func _unhandled_input(event: InputEvent) -> void:
	if _phase == Phase.MOVE:
		for action: String in DIRECTIONS:
			if event.is_action_pressed(action, true):
				var next: Vector2i = _cursor + DIRECTIONS[action]
				if _grid.in_bounds(next):
					_cursor = next
				_refresh()
				return
		if event.is_action_pressed("ui_accept") and _reachable.has(_cursor):
			_confirm_move(_cursor)
	elif _phase == Phase.ACT:
		for action: String in DIRECTIONS:
			if event.is_action_pressed(action):
				var target := _enemy_at(_active().cell + DIRECTIONS[action])
				if target != null:
					_cursor = target.cell
				_refresh()
				return
		if event.is_action_pressed("ui_accept"):
			var target := _enemy_at(_cursor)
			if target != null and Grid.distance(_active().cell, target.cell) == 1:
				_confirm_attack(target)
		elif event.is_action_pressed("ui_cancel"):
			_add_log("%s 按兵不動" % _name(_active()))
			_next_turn()


func _confirm_move(destination: Vector2i) -> void:
	_phase = Phase.BUSY
	_refresh()
	await _walk(_active(), destination)
	_phase = Phase.ACT
	var targets := _adjacent_enemies()
	_cursor = targets[0].cell if not targets.is_empty() else _active().cell
	_refresh()


func _confirm_attack(target: Unit) -> void:
	_phase = Phase.BUSY
	_refresh()
	await _attack(_active(), target)
	_next_turn()


## 沿著最短路一格一格走過去（只是動畫，終點在呼叫前已經確定合法）。
func _walk(unit: Unit, destination: Vector2i) -> void:
	var path := _path(unit.cell, destination, AI.occupied_cells(_units, unit))
	for cell: Vector2i in path:
		_facing[unit] = cell - unit.cell if cell != unit.cell else _facing[unit]
		var from: Vector2 = _pos[unit]
		var to := _cell_pos(cell)
		var tween := create_tween()
		tween.tween_method(func(t: float) -> void: _pos[unit] = from.lerp(to, t), 0.0, 1.0, STEP_TIME)
		await tween.finished
		unit.cell = cell
	unit.cell = destination
	_pos[unit] = _cell_pos(destination)
	_refresh()


func _path(from: Vector2i, to: Vector2i, occupied: Dictionary) -> Array[Vector2i]:
	var came: Dictionary = {from: from}
	var queue: Array[Vector2i] = [from]
	while not queue.is_empty():
		var cell: Vector2i = queue.pop_front()
		if cell == to:
			break
		for d: Vector2i in DIRECTIONS.values():
			var next := cell + d
			if not came.has(next) and _grid.is_walkable(next) and not occupied.has(next):
				came[next] = cell
				queue.append(next)
	var path: Array[Vector2i] = []
	if not came.has(to):
		return path
	var cell := to
	while cell != from:
		path.push_front(cell)
		cell = came[cell]
	return path


func _attack(attacker: Unit, defender: Unit) -> void:
	var direction := Vector2(defender.cell - attacker.cell)
	_facing[attacker] = defender.cell - attacker.cell
	_facing[defender] = attacker.cell - defender.cell
	var chance := Rules.hit_chance(attacker, defender)
	# 往前一衝
	var lunge := create_tween()
	lunge.tween_method(func(t: float) -> void: _offset[attacker] = direction * 10.0 * t, 0.0, 1.0, 0.08)
	await lunge.finished
	var result := Rules.resolve_attack(attacker, defender, rng)
	var popup_at: Vector2 = _pos[defender] + Vector2(CELL_SIZE / 2.0, -14)
	if result["hit"]:
		_flash[defender] = 0.3
		_shake = 0.2
		_popups.append({"text": "-%d" % result["damage"], "pos": popup_at, "t": 0.0, "color": Color8(240, 90, 70)})
		var line := "%s 打中 %s，傷 %d（命中 %d%%）" % [_name(attacker), _name(defender), result["damage"], chance]
		if not defender.is_alive():
			line += "，%s 倒下" % _name(defender)
		_add_log(line)
	else:
		_popups.append({"text": "閃開", "pos": popup_at, "t": 0.0, "color": Pal.PAPER})
		var dodge := create_tween()
		dodge.tween_method(func(t: float) -> void: _offset[defender] = Vector2(-direction.y, direction.x) * 6.0 * sin(t * PI), 0.0, 1.0, 0.25)
		_add_log("%s 沒打中 %s（命中 %d%%）" % [_name(attacker), _name(defender), chance])
	var back := create_tween()
	back.tween_method(func(t: float) -> void: _offset[attacker] = direction * 10.0 * (1.0 - t), 0.0, 1.0, 0.12)
	await back.finished
	if not defender.is_alive():
		var fade := create_tween()
		fade.tween_method(func(t: float) -> void: _alpha[defender] = 1.0 - t, 0.0, 1.0, 0.45)
		await fade.finished
	else:
		await get_tree().create_timer(0.25).timeout
	_refresh()


func _finish(result: String) -> void:
	_phase = Phase.OVER
	var hero: Unit = _find_unit(Setup.HERO_ID)
	if result == "victory":
		_apply_flags(_on_victory)
		GameState.note_battle_won(_battle_id)
		if hero != null:
			GameState.set_hero_hp(maxi(1, hero.hp))  # 主角倒下但隊伍打贏，留 1 點
		_hud.show_banner("勝　利", "按 Enter 回漁港")
	else:
		_apply_flags(_on_defeat)
		GameState.heal_hero()  # 暫定：被漁家救回、休養好了
		_hud.show_banner("敗　北", "按 Enter 回漁港")
	GameState.clear_pending_battle()
	_refresh()


func _apply_flags(flags: Dictionary) -> void:
	GameState.set_flags(flags)


func _find_unit(unit_id: String) -> Unit:
	for unit: Unit in _units:
		if unit.id == unit_id:
			return unit
	return null


func _input(event: InputEvent) -> void:
	if _phase == Phase.OVER and event.is_action_pressed("ui_accept"):
		Game.go_to(TOWN_SCENE)


func _adjacent_enemies() -> Array:
	return _units.filter(func(u: Unit) -> bool:
		return u.is_alive() and u.team != _active().team and Grid.distance(u.cell, _active().cell) == 1)


func _enemy_at(cell: Vector2i) -> Unit:
	for unit: Unit in _units:
		if unit.is_alive() and unit.team != _active().team and unit.cell == cell:
			return unit
	return null


func _add_log(line: String) -> void:
	_hud.add_log(line)


func _refresh() -> void:
	var active: Unit = _active() if _turn_index >= 0 and _phase != Phase.OVER else null
	_hud.show_units(_order, active, _name)
	if active != null:
		var hint := ""
		match _phase:
			Phase.MOVE:
				hint = "方向鍵選格\nEnter 移動"
			Phase.ACT:
				hint = "方向鍵選目標\nEnter 攻擊\nEsc 不攻擊" if not _adjacent_enemies().is_empty() else "旁邊沒有敵人\nEsc 結束"
			Phase.ENEMY:
				hint = "敵方行動"
		_hud.show_active(active, _name(active), hint)


func _process(delta: float) -> void:
	_time += delta
	_shake = maxf(0.0, _shake - delta)
	for unit: Unit in _flash.keys():
		_flash[unit] -= delta
		if _flash[unit] <= 0.0:
			_flash.erase(unit)
	for popup: Dictionary in _popups:
		popup["t"] += delta
	_popups = _popups.filter(func(p: Dictionary) -> bool: return p["t"] < 0.9)
	queue_redraw()


func _draw() -> void:
	if _background == null:
		return
	var shake := Vector2.ZERO
	if _shake > 0.0:
		shake = Vector2(rng.randf_range(-2, 2), rng.randf_range(-2, 2)).round()
	draw_set_transform(shake)
	_shake_offset = shake
	draw_texture(_background, Vector2.ZERO)
	var pulse := 0.5 + 0.5 * sin(_time * 4.0)
	if _phase == Phase.MOVE:
		for cell: Vector2i in _reachable:
			var r := _cell_rect(cell).grow(-1)
			draw_rect(r, Color(0.28, 0.52, 0.78, 0.30 + 0.10 * pulse))
			draw_rect(r, Color(0.6, 0.8, 1.0, 0.5), false, 1.0)
	elif _phase == Phase.ACT:
		for enemy: Unit in _adjacent_enemies():
			draw_rect(_cell_rect(enemy.cell).grow(-1), Color(0.85, 0.2, 0.15, 0.30 + 0.15 * pulse))

	var drawn := _units.filter(func(u: Unit) -> bool: return _alpha[u] > 0.0)
	drawn.sort_custom(func(a: Unit, b: Unit) -> bool: return _pos[a].y < _pos[b].y)
	for unit: Unit in drawn:
		_draw_unit(unit)
	if _phase == Phase.MOVE or _phase == Phase.ACT:
		_draw_cursor(_cell_rect(_cursor), 1.0 + pulse * 1.5)
	for popup: Dictionary in _popups:
		_draw_popup(popup)
	draw_set_transform(Vector2.ZERO)


func _draw_unit(unit: Unit) -> void:
	var base: Vector2 = _pos[unit] + _offset[unit]
	var alpha: float = _alpha[unit]
	var foot := base + Vector2(CELL_SIZE / 2.0, CELL_SIZE - 5)
	var ring := Pal.GOLD if unit.team == Unit.Team.PLAYER else Pal.CINNABAR
	draw_set_transform(foot, 0.0, Vector2(1.0, 0.4))
	draw_circle(Vector2.ZERO, CELL_SIZE * 0.38, Color(0.1, 0.08, 0.06, 0.3 * alpha))
	draw_arc(Vector2.ZERO, CELL_SIZE * 0.38, 0.0, TAU, 24, Color(ring, 0.9 * alpha), 2.0)
	draw_set_transform(Vector2.ZERO)
	var facing: Vector2i = _facing[unit]
	if facing.x == 0:
		facing = Vector2i.RIGHT if unit.team == Unit.Team.PLAYER else Vector2i.LEFT
	var walking := 0
	if _turn_index >= 0 and unit == _active() and _phase == Phase.BUSY and _offset[unit] == Vector2.ZERO:
		walking = 1 + int(_time * 10.0) % 2
	var tint := Color(1, 1, 1, alpha)
	if _flash.has(unit) and int(_flash[unit] * 20.0) % 2 == 0:
		tint = Color(1.0, 0.35, 0.3, alpha)
	var rect := Art.actor_rect(unit.id, CELL_SIZE)
	rect.position = (base + rect.position + Vector2(0, -2)).round()
	Drawer.draw(self, unit.id, rect, facing, facing.x, walking, walking > 0, _time, tint, _shake_offset)
	# 腳下的小氣血條
	var bar := Rect2(base + Vector2(4, CELL_SIZE - 3), Vector2(CELL_SIZE - 8, 3))
	draw_rect(bar, Color(0.27, 0.12, 0.11, alpha))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * unit.hp / unit.max_hp, 3)), Color(ring, alpha))
	# 輪到誰，頭上就有個上下跳的小箭頭
	if _phase != Phase.OVER and _turn_index >= 0 and unit == _active():
		var tip := base + Vector2(CELL_SIZE / 2.0, Art.actor_rect(unit.id, CELL_SIZE).position.y - 4 + sin(_time * 6.0) * 2.0)
		draw_colored_polygon(PackedVector2Array([tip + Vector2(-4, -5), tip + Vector2(4, -5), tip]), Pal.GOLD)


func _draw_cursor(rect: Rect2, inset: float) -> void:
	var r := rect.grow(-inset + 1.0)
	var arm := 7.0
	var corners := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	var dirs := [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]
	for i in 4:
		var c: Vector2 = corners[i]
		var d: Vector2 = dirs[i]
		draw_line(c, c + Vector2(d.x * arm, 0), Pal.PAPER, 2.0)
		draw_line(c, c + Vector2(0, d.y * arm), Pal.PAPER, 2.0)


func _draw_popup(popup: Dictionary) -> void:
	var font := Game.ui_font()
	var t: float = popup["t"]
	var pos: Vector2 = popup["pos"] + Vector2(0, -t * 22.0)
	var color: Color = popup["color"]
	color.a = clampf(1.6 - t * 1.8, 0.0, 1.0)
	var text: String = popup["text"]
	var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
	var at := (pos - Vector2(width / 2.0, 0)).round()
	draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 4, Color(Pal.INK, color.a))
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, color)


func _name(unit: Unit) -> String:
	var unit_name: String = Story.speaker_name(unit.id)
	return unit_name if not unit_name.is_empty() else unit.id


func _cell_pos(cell: Vector2i) -> Vector2:
	return _grid_origin + Vector2(cell) * CELL_SIZE


func _cell_rect(cell: Vector2i) -> Rect2:
	return Rect2(_cell_pos(cell), Vector2(CELL_SIZE, CELL_SIZE))
