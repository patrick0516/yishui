extends RefCounted
## 小鎮擺設（樹、酒桶、曬魚架……）不能把路堵死：每個 NPC 都要站在空地上，主角走得到他身邊。

const Town := preload("res://scenes/town/town.gd")
const NPC_CELLS := {
	"old_fisher": Vector2i(21, 12),
	"lookout": Vector2i(24, 19),
	"xiaoqi": Vector2i(22, 14),
	"cat": Vector2i(30, 10),
}
const STRANGER := Vector2i(37, 5)


func test_every_npc_is_reachable_from_start() -> String:
	var map = Town.build_map()
	if map.is_blocked(Town.START_CELL):
		return "主角起點被擋住了"
	for npc_id: String in NPC_CELLS:
		var cell: Vector2i = NPC_CELLS[npc_id]
		if map.is_blocked(cell):
			return "%s 站的格子被擋住了" % npc_id
		if not map.can_reach_beside(Town.START_CELL, cell):
			return "主角走不到 %s 旁邊" % npc_id
	return ""


func test_stranger_only_reachable_through_crawl() -> String:
	var map = Town.build_map()
	if map.can_reach_beside(Town.START_CELL, STRANGER):
		return "主角不該走得進籬笆院子"
	var reached: Dictionary = {}
	var queue: Array[Vector2i] = [Town.CAT_START]
	reached[Town.CAT_START] = true
	while not queue.is_empty():
		var cell: Vector2i = queue.pop_front()
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var next := cell + d
			if not reached.has(next) and map.can_enter(next, true):
				reached[next] = true
				queue.append(next)
	for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		if reached.has(STRANGER + d):
			return ""
	return "貓鑽不進院子，聽不到斗笠人說話"
