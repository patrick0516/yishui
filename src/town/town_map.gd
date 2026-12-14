extends RefCounted
## 城鎮探索用的邏輯地圖：哪些格子能走、哪格站著哪個 NPC。
## 只管規則，畫面由城鎮場景畫（之後換成 TileMapLayer，見 ADR 0002）。

var size: Vector2i
var _blocked: Dictionary = {}  # Vector2i -> true
var _npcs: Dictionary = {}  # Vector2i -> NPC id


func _init(map_size: Vector2i) -> void:
	size = map_size


func in_bounds(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < size.x and cell.y < size.y


func block_rect(rect: Rect2i) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			_blocked[Vector2i(x, y)] = true


func unblock_rect(rect: Rect2i) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			_blocked.erase(Vector2i(x, y))


func is_blocked(cell: Vector2i) -> bool:
	return _blocked.has(cell)


func place_npc(npc_id: String, cell: Vector2i) -> void:
	_npcs[cell] = npc_id


func npc_at(cell: Vector2i) -> String:
	return _npcs.get(cell, "")


func npc_cells() -> Dictionary:
	return _npcs


## 能走進去：在地圖內、不是障礙、沒有 NPC 站著。
func can_enter(cell: Vector2i) -> bool:
	return in_bounds(cell) and not _blocked.has(cell) and not _npcs.has(cell)
