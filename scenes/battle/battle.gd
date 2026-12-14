extends Node2D
## 測試戰鬥（佔位）：畫出邏輯格、角色和目前行動角色能走到的範圍。
## 按確認鍵換下一個角色行動，按取消鍵（Esc）回城鎮。
## 還沒有攻擊、傷害和敵方 AI，這些等數值與規則決定後再做。

const Grid := preload("res://src/battle/battle_grid.gd")
const Unit := preload("res://src/battle/battle_unit.gd")
const Order := preload("res://src/battle/turn_order.gd")
const TOWN_SCENE := "res://scenes/town/town.tscn"
const CELL_SIZE := 16
const GRID_ORIGIN := Vector2(224, 112)

var _grid: Grid
var _units: Array = []
var _order: Array = []
var _turn_index := 0

@onready var _label: Label = $TurnLabel


func _ready() -> void:
	_grid = Grid.new(Vector2i(12, 8))
	for cell in [Vector2i(5, 2), Vector2i(5, 3), Vector2i(6, 5)]:
		_grid.set_blocked(cell)
	_units = [
		Unit.new("hero", Unit.Team.PLAYER, Vector2i(1, 3), 12, 4),
		Unit.new("fisher", Unit.Team.PLAYER, Vector2i(1, 5), 8, 3),
		Unit.new("wokou_a", Unit.Team.ENEMY, Vector2i(10, 2), 10, 4),
		Unit.new("wokou_b", Unit.Team.ENEMY, Vector2i(10, 5), 7, 3),
	]
	_order = Order.sort_units(_units)
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept"):
		_turn_index = (_turn_index + 1) % _order.size()
		_refresh()
	elif event.is_action_pressed("ui_cancel"):
		get_tree().change_scene_to_file(TOWN_SCENE)


func _refresh() -> void:
	var active: Unit = _order[_turn_index]
	_label.text = "Turn: %s (shenfa %d)   Enter: next   Esc: back" % [active.id, active.shenfa]
	queue_redraw()


func _draw() -> void:
	var active: Unit = _order[_turn_index]
	var occupied: Dictionary = {}
	for unit: Unit in _units:
		if unit != active:
			occupied[unit.cell] = true
	var reachable: Array[Vector2i] = _grid.reachable_cells(active.cell, active.move_range, occupied)

	for y in _grid.size.y:
		for x in _grid.size.x:
			var cell := Vector2i(x, y)
			var fill := Color("3a3a3a")
			if not _grid.is_walkable(cell):
				fill = Color("151515")
			elif reachable.has(cell):
				fill = Color("35607a")
			draw_rect(_cell_rect(cell), fill)
			draw_rect(_cell_rect(cell), Color("555555"), false)

	for unit: Unit in _units:
		var color: Color = Color("d9b44a") if unit.team == Unit.Team.PLAYER else Color("b04a4a")
		if unit == active:
			color = color.lightened(0.4)
		draw_rect(_cell_rect(unit.cell).grow(-3), color)


func _cell_rect(cell: Vector2i) -> Rect2:
	return Rect2(GRID_ORIGIN + Vector2(cell) * CELL_SIZE, Vector2(CELL_SIZE, CELL_SIZE))
