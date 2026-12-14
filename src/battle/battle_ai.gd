extends RefCounted
## 最簡單的敵方 AI：走向最近的對手，走得到旁邊就攻擊。
## 只管決定，不管執行；結果交給戰鬥場景照做。

const Grid := preload("res://src/battle/battle_grid.gd")
const Unit := preload("res://src/battle/battle_unit.gd")


## 回傳 {"move_to": 要走到的格子, "target": 要攻擊的角色或 null}。
static func plan(unit: Unit, units: Array, grid: Grid) -> Dictionary:
	var opponents: Array = units.filter(func(u: Unit) -> bool: return u.is_alive() and u.team != unit.team)
	if opponents.is_empty():
		return {"move_to": unit.cell, "target": null}
	var occupied := occupied_cells(units, unit)
	var reachable: Array[Vector2i] = grid.reachable_cells(unit.cell, unit.move_range, occupied)

	# 1. 先找能站到對手旁邊的格子；有好幾個時，選走最少步、再選氣血最低的對手。
	var best: Dictionary = {}
	var best_score := Vector2i(1 << 30, 1 << 30)
	for cell: Vector2i in reachable:
		for target: Unit in opponents:
			if Grid.distance(cell, target.cell) == 1:
				var score := Vector2i(Grid.distance(unit.cell, cell), target.hp)
				if score < best_score:
					best_score = score
					best = {"move_to": cell, "target": target}
	if not best.is_empty():
		return best

	# 2. 走不到旁邊：走到離最近對手最近的格子。
	var nearest: Unit = opponents[0]
	for target: Unit in opponents:
		if Grid.distance(unit.cell, target.cell) < Grid.distance(unit.cell, nearest.cell):
			nearest = target
	var move_to := unit.cell
	for cell: Vector2i in reachable:
		if Grid.distance(cell, nearest.cell) < Grid.distance(move_to, nearest.cell):
			move_to = cell
	return {"move_to": move_to, "target": null}


## 其他還活著的角色站的格子（不能進入也不能穿過）。
static func occupied_cells(units: Array, except: Unit) -> Dictionary:
	var occupied: Dictionary = {}
	for other: Unit in units:
		if other != except and other.is_alive():
			occupied[other.cell] = true
	return occupied

