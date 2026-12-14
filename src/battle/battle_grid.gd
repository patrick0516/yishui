class_name BattleGrid
extends RefCounted
## 戰鬥邏輯格：只管格子範圍、能不能走、距離和移動範圍，不管畫面。
## 正方形格、上下左右四方向移動（企劃第 10 節 D3）。
## 畫面由戰鬥場景自己畫；探索地圖的 TileMapLayer 不參與戰鬥規則（ADR 0002）。

const DIRECTIONS := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]

var size: Vector2i
var _blocked: Dictionary = {}  # Vector2i -> true


func _init(grid_size: Vector2i) -> void:
	assert(grid_size.x > 0 and grid_size.y > 0, "格子大小必須是正數")
	size = grid_size


func in_bounds(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < size.x and cell.y < size.y


func set_blocked(cell: Vector2i, blocked: bool = true) -> void:
	if blocked:
		_blocked[cell] = true
	else:
		_blocked.erase(cell)


func is_walkable(cell: Vector2i) -> bool:
	return in_bounds(cell) and not _blocked.has(cell)


## 曼哈頓距離：只能上下左右走時，兩格之間最少要走幾步（不考慮障礙）。
static func distance(a: Vector2i, b: Vector2i) -> int:
	return absi(a.x - b.x) + absi(a.y - b.y)


## 從 origin 出發、最多走 move_range 步能到的所有格子（含 origin）。
## occupied 裡的格子（其他角色站的位置）不能進入也不能穿過。
## 用廣度優先搜尋（BFS），每步成本都是 1。
func reachable_cells(origin: Vector2i, move_range: int, occupied: Dictionary = {}) -> Array[Vector2i]:
	var result: Array[Vector2i] = []
	if not in_bounds(origin) or move_range < 0:
		return result
	var cost: Dictionary = {origin: 0}
	var frontier: Array[Vector2i] = [origin]
	while not frontier.is_empty():
		var current: Vector2i = frontier.pop_front()
		result.append(current)
		var next_cost: int = cost[current] + 1
		if next_cost > move_range:
			continue
		for dir in DIRECTIONS:
			var next: Vector2i = current + dir
			if cost.has(next) or not is_walkable(next) or occupied.has(next):
				continue
			cost[next] = next_cost
			frontier.append(next)
	return result
