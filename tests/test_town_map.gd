extends RefCounted

const TownMap := preload("res://src/town/town_map.gd")


func test_blocked_and_npc_cells_cannot_be_entered() -> String:
	var map := TownMap.new(Vector2i(5, 5))
	map.block_rect(Rect2i(1, 1, 2, 1))
	map.place_npc("cat", Vector2i(3, 3))
	if map.can_enter(Vector2i(2, 1)):
		return "障礙格不能走"
	if map.can_enter(Vector2i(3, 3)):
		return "NPC 站的格子不能走"
	if map.npc_at(Vector2i(3, 3)) != "cat":
		return "應該找得到 NPC"
	if not map.can_enter(Vector2i(0, 0)):
		return "空地應該能走"
	if map.can_enter(Vector2i(5, 0)):
		return "地圖外不能走"
	return ""


func test_unblock_rect_opens_cells() -> String:
	var map := TownMap.new(Vector2i(4, 4))
	map.block_rect(Rect2i(0, 0, 4, 4))
	map.unblock_rect(Rect2i(1, 1, 1, 2))
	if not map.can_enter(Vector2i(1, 2)) or map.can_enter(Vector2i(2, 2)):
		return "只有被打開的格子能走"
	return ""


func test_crawl_cell_only_for_small() -> String:
	var map := TownMap.new(Vector2i(3, 1))
	map.block_rect(Rect2i(1, 0, 1, 1))
	map.set_crawl(Vector2i(1, 0))
	if map.can_enter(Vector2i(1, 0)):
		return "人不能鑽籬笆縫"
	if not map.can_enter(Vector2i(1, 0), true):
		return "小動物應該鑽得過"
	return ""


func test_can_reach_beside_respects_fences() -> String:
	var map := TownMap.new(Vector2i(5, 1))
	map.block_rect(Rect2i(2, 0, 1, 1))
	map.set_crawl(Vector2i(2, 0))
	if map.can_reach_beside(Vector2i(0, 0), Vector2i(4, 0)):
		return "籬笆另一邊的格子人走不到"
	if not map.can_reach_beside(Vector2i(0, 0), Vector2i(2, 0)):
		return "籬笆縫旁邊人走得到"
	return ""
