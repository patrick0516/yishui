extends RefCounted

const Grid := preload("res://src/battle/battle_grid.gd")


func test_in_bounds() -> String:
	var grid := Grid.new(Vector2i(4, 3))
	if not grid.in_bounds(Vector2i(0, 0)) or not grid.in_bounds(Vector2i(3, 2)):
		return "角落格子應該在範圍內"
	if grid.in_bounds(Vector2i(4, 0)) or grid.in_bounds(Vector2i(0, -1)):
		return "超出邊界的格子不應在範圍內"
	return ""


func test_blocked_cell_is_not_walkable() -> String:
	var grid := Grid.new(Vector2i(4, 3))
	grid.set_blocked(Vector2i(1, 1))
	if grid.is_walkable(Vector2i(1, 1)):
		return "被擋住的格子不該能走"
	grid.set_blocked(Vector2i(1, 1), false)
	if not grid.is_walkable(Vector2i(1, 1)):
		return "解除阻擋後應該能走"
	return ""


func test_distance_is_manhattan() -> String:
	var d := Grid.distance(Vector2i(0, 0), Vector2i(3, -2))
	if d != 5:
		return "距離應為 5，實際 %d" % d
	return ""


func test_reachable_on_open_grid() -> String:
	var grid := Grid.new(Vector2i(5, 5))
	var cells := grid.reachable_cells(Vector2i(2, 2), 1)
	if cells.size() != 5:
		return "空地上移動 1 格應有 5 格可到（含原地），實際 %d" % cells.size()
	return ""


func test_reachable_walks_around_walls() -> String:
	# 牆擋在正前方，必須繞路：
	# . . .
	# S # T
	# . . .
	var grid := Grid.new(Vector2i(3, 3))
	grid.set_blocked(Vector2i(1, 1))
	if grid.reachable_cells(Vector2i(0, 1), 2).has(Vector2i(2, 1)):
		return "繞牆需要 4 步，移動 2 不該到得了"
	if not grid.reachable_cells(Vector2i(0, 1), 4).has(Vector2i(2, 1)):
		return "移動 4 應該能繞過牆到達"
	return ""


func test_occupied_cells_block_movement() -> String:
	var grid := Grid.new(Vector2i(3, 1))
	var occupied := {Vector2i(1, 0): true}
	if grid.reachable_cells(Vector2i(0, 0), 2, occupied).has(Vector2i(2, 0)):
		return "不能穿過其他角色"
	return ""
