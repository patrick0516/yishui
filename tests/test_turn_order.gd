extends RefCounted

const Unit := preload("res://src/battle/battle_unit.gd")
const Order := preload("res://src/battle/turn_order.gd")


func test_higher_shenfa_goes_first() -> String:
	var slow := Unit.new("slow", Unit.Team.PLAYER, Vector2i.ZERO, 5, 3)
	var fast := Unit.new("fast", Unit.Team.ENEMY, Vector2i.ZERO, 9, 3)
	var order := Order.sort_units([slow, fast])
	if order[0] != fast:
		return "身法高的應該先動"
	return ""


func test_tie_broken_by_id() -> String:
	var b := Unit.new("b", Unit.Team.PLAYER, Vector2i.ZERO, 7, 3)
	var a := Unit.new("a", Unit.Team.ENEMY, Vector2i.ZERO, 7, 3)
	var order := Order.sort_units([b, a])
	if order[0] != a:
		return "同身法時應依 id 字母順序"
	return ""


func test_original_array_unchanged() -> String:
	var slow := Unit.new("slow", Unit.Team.PLAYER, Vector2i.ZERO, 5, 3)
	var fast := Unit.new("fast", Unit.Team.ENEMY, Vector2i.ZERO, 9, 3)
	var units := [slow, fast]
	Order.sort_units(units)
	if units[0] != slow:
		return "排序不應改動傳入的陣列"
	return ""
