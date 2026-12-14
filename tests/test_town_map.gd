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
