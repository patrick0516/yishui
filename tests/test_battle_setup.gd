extends RefCounted
## 戰鬥資料檔的讀取與檢查（ADR 0007）。

const Setup := preload("res://src/battle/battle_setup.gd")
const Unit := preload("res://src/battle/battle_unit.gd")
const State := preload("res://src/core/game_state.gd")


func _sample() -> Dictionary:
	return {
		"id": "sample",
		"size": [6, 4],
		"blocked": [[2, 1]],
		"units": [
			{"id": "hero", "team": "player", "cell": [0, 0], "shenfa": 10, "move": 3, "hp": 30, "attack": 8, "defense": 2},
			{"id": "bandit", "team": "enemy", "cell": [5, 3], "shenfa": 7, "move": 3, "hp": 12, "attack": 5, "defense": 1},
		],
		"on_victory": {"won": true},
	}


func test_builds_grid_and_units() -> String:
	var setup := Setup.build(_sample(), State.new())
	if not setup["errors"].is_empty():
		return "不該有錯：%s" % [setup["errors"]]
	if setup["grid"].is_walkable(Vector2i(2, 1)):
		return "(2,1) 應該擋住"
	if setup["units"].size() != 2 or setup["units"][1].team != Unit.Team.ENEMY:
		return "角色沒建好"
	if setup["on_victory"] != {"won": true} or setup["on_defeat"] != {}:
		return "勝敗旗標不對"
	return ""


func test_hero_hp_comes_from_state() -> String:
	var state := State.new()
	state.hero_hp = 11
	var hero: Unit = Setup.build(_sample(), state)["units"][0]
	if hero.hp != 11 or hero.max_hp != state.hero_max_hp:
		return "主角氣血應該是 11/%d，實際 %d/%d" % [state.hero_max_hp, hero.hp, hero.max_hp]
	return ""


func test_missing_side_is_reported() -> String:
	var data := _sample()
	data["units"].pop_back()
	if Setup.validate(data).is_empty():
		return "只有一方應該報錯"
	return ""


func test_missing_field_and_bad_team_are_reported() -> String:
	var data := _sample()
	data["units"][1].erase("attack")
	data["units"][0]["team"] = "neutral"
	if Setup.validate(data).size() < 2:
		return "缺欄位和錯的 team 都要報"
	return ""


func test_real_battle_files_are_valid() -> String:
	var dir := DirAccess.open(Setup.BATTLES_DIR)
	for file_name: String in dir.get_files():
		if file_name.get_extension() != "json":
			continue
		var setup := Setup.load_battle(file_name.get_basename(), State.new())
		if not setup["errors"].is_empty():
			return "%s：%s" % [file_name, setup["errors"]]
	return ""


func test_title_is_optional() -> String:
	var data := _sample()
	if Setup.build(data, State.new())["title"] != "":
		return "沒寫 title 時應該是空字串"
	data["title"] = "漁港　倭寇登岸"
	if Setup.build(data, State.new())["title"] != "漁港　倭寇登岸":
		return "title 沒讀進來"
	return ""
