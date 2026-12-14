extends Node2D
## 測試戰鬥：漁港倭寇上岸（佔位色塊）。
## 輪到我方：方向鍵移動游標、Enter 走到藍色格；走完後方向鍵選相鄰敵人、Enter 攻擊，Esc 不攻擊直接結束。
## 敵方自動行動。敵方全倒算勝利，我方全倒算失敗，結束後回漁港。
## 規則見 ADR 0003（行動順序）與 ADR 0005（命中與傷害）。

const Grid := preload("res://src/battle/battle_grid.gd")
const Unit := preload("res://src/battle/battle_unit.gd")
const Order := preload("res://src/battle/turn_order.gd")
const Rules := preload("res://src/battle/combat_rules.gd")
const AI := preload("res://src/battle/battle_ai.gd")
const TOWN_SCENE := "res://scenes/town/town.tscn"
const CELL_SIZE := 16
const GRID_ORIGIN := Vector2(224, 112)
const ENEMY_DELAY := 0.4  # 敵方每個動作之間停多久（秒），讓玩家看得到
const DIRECTIONS := {
	"ui_left": Vector2i.LEFT,
	"ui_right": Vector2i.RIGHT,
	"ui_up": Vector2i.UP,
	"ui_down": Vector2i.DOWN,
}

enum Phase { MOVE, ACT, ENEMY, OVER }

var rng := RandomNumberGenerator.new()
var _grid: Grid
var _units: Array = []
var _order: Array = []
var _turn_index := -1
var _phase := Phase.ENEMY
var _cursor := Vector2i.ZERO
var _reachable: Array[Vector2i] = []
var _log: Array[String] = []

@onready var _label: Label = $TurnLabel
@onready var _log_label: Label = $LogLabel


func _ready() -> void:
	rng.randomize()
	_grid = Grid.new(Vector2i(12, 8))
	for cell in [Vector2i(5, 2), Vector2i(5, 3), Vector2i(6, 5)]:
		_grid.set_blocked(cell)
	#                id         team              cell             身法 移動 氣血 攻擊 防禦
	_units = [
		Unit.new("hero", Unit.Team.PLAYER, Vector2i(1, 3), 12, 4, 30, 9, 3),
		Unit.new("fisher", Unit.Team.PLAYER, Vector2i(1, 5), 8, 3, 22, 6, 2),
		Unit.new("wokou_a", Unit.Team.ENEMY, Vector2i(10, 2), 10, 4, 18, 7, 2),
		Unit.new("wokou_b", Unit.Team.ENEMY, Vector2i(10, 5), 7, 3, 20, 6, 3),
	]
	_units[0].max_hp = Game.state.hero_max_hp  # 主角帶著城鎮裡的氣血進場（奪舍反噬會扣）
	_units[0].hp = Game.state.hero_hp
	_order = Order.sort_units(_units)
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
	unit.cell = plan["move_to"]
	_refresh()
	if plan["target"] != null:
		await get_tree().create_timer(ENEMY_DELAY).timeout
		_attack(unit, plan["target"])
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
			_active().cell = _cursor
			_phase = Phase.ACT
			var targets := _adjacent_enemies()
			_cursor = targets[0].cell if not targets.is_empty() else _active().cell
			_refresh()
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
				_attack(_active(), target)
				_next_turn()
		elif event.is_action_pressed("ui_cancel"):
			_add_log("%s waits" % _active().id)
			_next_turn()


func _attack(attacker: Unit, defender: Unit) -> void:
	var chance := Rules.hit_chance(attacker, defender)
	var result := Rules.resolve_attack(attacker, defender, rng)
	if result["hit"]:
		var line := "%s hits %s for %d (%d%%)" % [attacker.id, defender.id, result["damage"], chance]
		if not defender.is_alive():
			line += ", %s falls" % defender.id
		_add_log(line)
	else:
		_add_log("%s misses %s (%d%%)" % [attacker.id, defender.id, chance])
	_refresh()


func _finish(result: String) -> void:
	_phase = Phase.OVER
	if result == "victory":
		Game.state.set_flag("harbor_raid_won", true)
		Game.state.hero_hp = maxi(1, _units[0].hp)  # 主角倒下但隊伍打贏，留 1 點
		_label.text = "Victory! Enter: back to harbor"
	else:
		Game.state.set_flag("raid_started", false)  # 輸了可以再找小六重打
		Game.state.hero_hp = Game.state.hero_max_hp  # 暫定：被漁家救回、休養好了
		_label.text = "Defeat... Enter: back to harbor"
	queue_redraw()


func _input(event: InputEvent) -> void:
	if _phase == Phase.OVER and event.is_action_pressed("ui_accept"):
		get_tree().change_scene_to_file.call_deferred(TOWN_SCENE)


func _adjacent_enemies() -> Array:
	return _units.filter(func(u: Unit) -> bool:
		return u.is_alive() and u.team != _active().team and Grid.distance(u.cell, _active().cell) == 1)


func _enemy_at(cell: Vector2i) -> Unit:
	for unit: Unit in _units:
		if unit.is_alive() and unit.team != _active().team and unit.cell == cell:
			return unit
	return null


func _add_log(line: String) -> void:
	_log.append(line)
	if _log.size() > 4:
		_log.pop_front()
	_log_label.text = "\n".join(_log)


func _refresh() -> void:
	if _phase != Phase.OVER:
		var unit := _active()
		var hint := ""
		match _phase:
			Phase.MOVE:
				hint = "Arrows: cursor  Enter: move"
			Phase.ACT:
				hint = "Arrows: target  Enter: attack  Esc: wait"
			Phase.ENEMY:
				hint = "Enemy turn"
		_label.text = "%s  HP %d/%d   %s" % [unit.id, unit.hp, unit.max_hp, hint]
	queue_redraw()


func _draw() -> void:
	for y in _grid.size.y:
		for x in _grid.size.x:
			var cell := Vector2i(x, y)
			var fill := Color("3a3a3a")
			if not _grid.is_walkable(cell):
				fill = Color("151515")
			elif _phase == Phase.MOVE and _reachable.has(cell):
				fill = Color("35607a")
			draw_rect(_cell_rect(cell), fill)
			draw_rect(_cell_rect(cell), Color("555555"), false)

	for unit: Unit in _units:
		if not unit.is_alive():
			continue
		var color: Color = Color("d9b44a") if unit.team == Unit.Team.PLAYER else Color("b04a4a")
		if _phase != Phase.OVER and unit == _active():
			color = color.lightened(0.4)
		var rect := _cell_rect(unit.cell).grow(-3)
		draw_rect(rect, color)
		# 頭頂的氣血條
		var ratio := float(unit.hp) / unit.max_hp
		draw_rect(Rect2(rect.position + Vector2(0, -3), Vector2(rect.size.x * ratio, 2)), Color("7fd17f"))

	if _phase == Phase.MOVE or _phase == Phase.ACT:
		draw_rect(_cell_rect(_cursor), Color.WHITE, false, 1.0)


func _cell_rect(cell: Vector2i) -> Rect2:
	return Rect2(GRID_ORIGIN + Vector2(cell) * CELL_SIZE, Vector2(CELL_SIZE, CELL_SIZE))
