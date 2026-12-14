extends RefCounted
## 讀取 data/battles/<id>.json，建立一場戰鬥的邏輯格和角色（ADR 0007）。
## 主角（id 為 hero）的氣血用 GameState 裡的值，所以城鎮裡受的傷會帶進來。

const Grid := preload("res://src/battle/battle_grid.gd")
const Unit := preload("res://src/battle/battle_unit.gd")
const State := preload("res://src/core/game_state.gd")
const BATTLES_DIR := "res://data/battles"
const HERO_ID := "hero"
const UNIT_FIELDS := ["id", "team", "cell", "shenfa", "move", "hp", "attack", "defense"]


static func load_battle(battle_id: String, state: State) -> Dictionary:
	var path := BATTLES_DIR.path_join(battle_id + ".json")
	if not FileAccess.file_exists(path):
		return {"errors": ["找不到戰鬥資料：%s" % path]}
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return build(data, state)


## 回傳 {"grid", "units", "title", "on_victory", "on_defeat", "errors"}；有錯時只保證 errors 存在。
static func build(data: Variant, state: State) -> Dictionary:
	var errors := validate(data)
	if not errors.is_empty():
		return {"errors": errors}
	var size: Array = data["size"]
	var grid := Grid.new(Vector2i(int(size[0]), int(size[1])))
	for cell: Array in data.get("blocked", []):
		grid.set_blocked(Vector2i(int(cell[0]), int(cell[1])))
	var units: Array = []
	for u: Dictionary in data["units"]:
		var team := Unit.Team.PLAYER if u["team"] == "player" else Unit.Team.ENEMY
		var unit := Unit.new(u["id"], team, Vector2i(int(u["cell"][0]), int(u["cell"][1])),
				int(u["shenfa"]), int(u["move"]), int(u["hp"]), int(u["attack"]), int(u["defense"]))
		if unit.id == HERO_ID:
			unit.max_hp = state.hero_max_hp
			unit.hp = state.hero_hp
		units.append(unit)
	return {
		"grid": grid,
		"units": units,
		"title": str(data.get("title", "")),
		"on_victory": data.get("on_victory", {}),
		"on_defeat": data.get("on_defeat", {}),
		"errors": [],
	}


static func validate(data: Variant) -> Array:
	var errors: Array = []
	if not data is Dictionary:
		return ["戰鬥資料必須是 JSON 物件"]
	var size: Variant = data.get("size")
	if not size is Array or size.size() != 2:
		errors.append("size 必須是 [寬, 高]")
	var units: Variant = data.get("units")
	if not units is Array or units.is_empty():
		errors.append("units 必須是非空陣列")
		return errors
	var has_player := false
	var has_enemy := false
	var ids: Dictionary = {}
	for u: Variant in units:
		if not u is Dictionary:
			errors.append("每個角色必須是 JSON 物件")
			continue
		for field: String in UNIT_FIELDS:
			if not u.has(field):
				errors.append("角色 %s 缺少 %s" % [u.get("id", "?"), field])
		if u.get("team") == "player":
			has_player = true
		elif u.get("team") == "enemy":
			has_enemy = true
		else:
			errors.append("角色 %s 的 team 只能是 player 或 enemy" % u.get("id", "?"))
		if ids.has(u.get("id")):
			errors.append("角色 id %s 重複" % u.get("id"))
		ids[u.get("id")] = true
	if not has_player or not has_enemy:
		errors.append("雙方都至少要有一個角色")
	for key in ["on_victory", "on_defeat"]:
		if data.has(key) and not data[key] is Dictionary:
			errors.append("%s 必須是「旗標: 值」的物件" % key)
	return errors
