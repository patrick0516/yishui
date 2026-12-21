class_name StateChanges
extends RefCounted
## 劇本的物品、錢、好感、標籤、經驗、累加旗標（ADR 0019）。全部存在旗標裡，存讀檔、條件判斷都不用另外處理：
##   錢 money；物品 item_<物品id>（數量）；好感 favor_<人物id>（沒變過用 data/relations.json 的開場值）；標籤 tags_<人物id>（陣列）；
##   經驗寫進戰鬥成長紀錄 combat_party（只給主角，和打仗共用升級表）。

const State := preload("res://src/core/game_state.gd")


static func apply(step: Dictionary, state: State) -> void:
	var n := int(step.get("amount", 0))
	match step["change"]:
		"item":
			add_item(state, step["item"], n)
		"money":
			state.set_flag("money", maxi(0, int(state.get_flag("money", 0)) + n))
		"favor":
			var actor := String(step["actor"])
			state.set_flag("favor_" + actor, clampi(favor(state, actor) + n, -100, 100))
		"tag":
			var key := "tags_" + String(step["actor"])
			var tags: Array = (state.get_flag(key, []) as Array).duplicate()
			if not tags.has(step["text"]):
				tags.append(step["text"])
			state.set_flag(key, tags)
		"exp":
			var party: Dictionary = (state.get_flag("combat_party", {}) as Dictionary).duplicate(true)
			state.set_flag("combat_party", CombatProgress.add_exp(party, "hero", n))
		"add":
			state.set_flag(step["flag"], int(state.get_flag(step["flag"], 0)) + n)


## 好感：沒變過就是 data/relations.json 的開場值。
static func favor(state: State, actor: String) -> int:
	return int(state.get_flag("favor_" + actor, int(_relations().get("favor_start", {}).get(actor, 0))))


## 好感階段的名字（仇視、冷淡、普通、友善、信任、生死之交）。
static func favor_stage(value: int) -> String:
	for stage: Dictionary in _relations().get("favor_stages", []):
		if value >= int(stage["min"]):
			return stage["name"]
	return ""


## 好感的六個階段（由高到低），給選單畫刻度用。
static func favor_stages() -> Array:
	return _relations().get("favor_stages", [])


static var _relations_cache: Dictionary = {}


static func _relations() -> Dictionary:
	if _relations_cache.is_empty():
		_relations_cache = JSON.parse_string(FileAccess.get_file_as_string("res://data/relations.json"))
	return _relations_cache


static func item_count(state: State, item: String) -> int:
	return int(state.get_flag("item_" + item, 0))


static func add_item(state: State, item: String, n: int) -> void:
	state.set_flag("item_" + item, maxi(0, item_count(state, item) + n))


## 身上所有的物品：[{id, count}]，照 items.json 的順序。
static func inventory(state: State) -> Array:
	var out: Array = []
	for key: String in state.flags:
		if key.begins_with("item_") and int(state.flags[key]) > 0:
			out.append({"id": key.substr(5), "count": int(state.flags[key])})
	return out
