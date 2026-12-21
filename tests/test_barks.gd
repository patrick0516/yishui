extends RefCounted
## 冒泡（漁港開場設計書 2.3）：走近才冒、同一人有冷卻、第二次換句、條件不成立不冒。

const Library := preload("res://src/events/event_library.gd")
const State := preload("res://src/core/game_state.gd")


func _barks() -> Barks:
	return Barks.new({"radius": 2, "show_seconds": 3.0, "cooldown_seconds": 10, "lines": [
		{"npc": "fisher_wife", "when": [{"flag": "lamp_called", "equals": false}], "first": "魚再不翻就臭了。", "again": "三天就回。"},
		{"npc": "fisher_wife", "when": [{"flag": "lamp_called", "equals": true}], "first": "燈要掛高。"},
	]})


func test_distance_cooldown_and_again() -> String:
	var state := State.new()
	var holds := func(c: Array) -> bool: return Library.conditions_hold(c, state)
	var b := _barks()
	var npcs := {Vector2i(5, 5): "fisher_wife"}
	if not b.on_step(Vector2i(9, 5), npcs, 0.0, holds).is_empty():
		return "離 4 格不該冒"
	if b.on_step(Vector2i(6, 6), npcs, 0.0, holds) != ["fisher_wife"] or b.bubbles["fisher_wife"]["text"] != "魚再不翻就臭了。":
		return "走到旁邊要冒第一句"
	if not b.on_step(Vector2i(6, 5), npcs, 5.0, holds).is_empty():
		return "冷卻中不該再冒"
	b.on_step(Vector2i(6, 5), npcs, 12.0, holds)
	if b.bubbles["fisher_wife"]["text"] != "三天就回。":
		return "第二次要換括號那句"
	if not b.visible(14.0).has("fisher_wife") or b.visible(15.5).has("fisher_wife"):
		return "冒 3 秒後消失"
	state.set_flag("lamp_called", true)
	b.on_step(Vector2i(6, 5), npcs, 30.0, holds)
	if b.bubbles["fisher_wife"]["text"] != "燈要掛高。":
		return "黃昏換黃昏那句"
	return ""


func test_data_file_lines_parse() -> String:
	var b := Barks.new()
	if b.lines.size() < 7:
		return "設計書 2.3 的冒泡句子至少 7 條"
	var speakers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/speakers.json"))
	for entry: Dictionary in b.lines:
		if not speakers.has(entry["npc"]):
			return "不認得 %s" % entry["npc"]
		for c: Dictionary in entry["when"]:
			if not c.has("flag") or not (c.has("equals") or c.has("op")):
				return "條件格式不對：%s" % [c]
	return ""
