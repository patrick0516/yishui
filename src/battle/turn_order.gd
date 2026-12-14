class_name TurnOrder
extends RefCounted
## 行動順序：每個角色依「身法」個別排序，身法高的先動（企劃第 10 節 D2）。
## 同身法時依 id 的字母順序排，讓同一場戰鬥每次結果都一樣（方便測試和重播）。
## 這個平手規則是暫定細節，見 ADR 0003。

const Unit := preload("res://src/battle/battle_unit.gd")


## units 是 BattleUnit 陣列；回傳排好序的新陣列，不改動原陣列。
static func sort_units(units: Array) -> Array:
	var sorted: Array = units.duplicate()
	sorted.sort_custom(func(a, b): return _goes_before(a, b))
	return sorted


static func _goes_before(a: Unit, b: Unit) -> bool:
	if a.shenfa != b.shenfa:
		return a.shenfa > b.shenfa
	return a.id < b.id
