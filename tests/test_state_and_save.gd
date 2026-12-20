extends RefCounted
## 遊戲狀態（GameStateData）與存檔格式（ADR 0009）。

const Data := preload("res://src/core/game_state.gd")
const Save := preload("res://src/managers/save_system.gd")


func _sample() -> Data:
	var state := Data.new()
	state.set_flag("woke_up", true)
	state.set_flag("branch", "hide")
	state.set_flag("count", 3)
	state.hero_hp = 17
	state.day = 4
	state.town_player_cell = Vector2i(12, 7)
	state.pending_battle = "harbor_raid"
	return state


func test_dict_round_trip_keeps_everything() -> String:
	var back: Data = Data.from_dict(_sample().to_dict())
	if back.get_flag("woke_up") != true or back.get_flag("branch") != "hide" or back.get_flag("count") != 3:
		return "旗標沒有原樣回來：%s" % back.flags
	if back.hero_hp != 17 or back.hero_max_hp != Data.HERO_MAX_HP or back.day != 4:
		return "氣血或天數不對"
	if back.town_player_cell != Vector2i(12, 7) or back.town_cat_cell != Data.NO_CELL:
		return "城鎮位置不對：%s %s" % [back.town_player_cell, back.town_cat_cell]
	if back.pending_battle != "harbor_raid":
		return "待打戰鬥不對"
	return ""


func test_json_round_trip() -> String:
	var back := Save.decode(Save.encode(_sample()))
	if back == null:
		return "讀不回來"
	if back.get_flag("count") != 3.0 or back.town_player_cell != Vector2i(12, 7):
		return "經過 JSON 後內容變了"
	return ""


func test_file_round_trip() -> String:
	var path := "user://test_save_round_trip.json"
	if Save.write_file(path, _sample()) != OK:
		return "寫不進檔案"
	var back := Save.read_file(path)
	DirAccess.remove_absolute(path)
	if back == null or back.hero_hp != 17:
		return "從檔案讀回來不對"
	return ""


func test_bad_text_gives_null() -> String:
	if Save.decode("不是 JSON") != null or Save.decode("[1, 2]") != null:
		return "壞掉的存檔應該讀成 null"
	if Save.read_file("user://沒有這個檔.json") != null:
		return "不存在的檔應該讀成 null"
	return ""


func test_missing_fields_use_defaults() -> String:
	var back: Data = Data.from_dict({"flags": {"a": true}})
	if back.hero_hp != Data.HERO_MAX_HP or back.day != 1 or back.town_player_cell != Data.NO_CELL:
		return "缺的欄位沒有用預設值"
	return ""


func test_changes_send_signals() -> String:
	var state := Data.new()
	var seen: Array = []
	state.flag_changed.connect(func(flag_name: String, value: Variant) -> void: seen.append([flag_name, value]))
	state.hero_hp_changed.connect(func(hp: int, _max_hp: int) -> void: seen.append(["hp", hp]))
	state.set_flag("woke_up", true)
	state.hero_hp = 20
	state.hero_hp = 20  # 沒變就不發
	if seen != [["woke_up", true], ["hp", 20]]:
		return "訊號不對：%s" % [seen]
	return ""
