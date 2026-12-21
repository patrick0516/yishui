extends Node
## 管理者層：SaveSystem（autoload）。存檔就是把 GameState.data 轉成 JSON 寫進 user://saves/（ADR 0009）。
## 第 0 格是自動存檔（開戰前存），1～3 格給玩家手動存。

const AUTO_SLOT := 0
const SLOTS := [1, 2, 3]
const TIME_NAMES := {"dawn": "清晨", "day": "白天", "dusk": "黃昏", "night": "夜", "dawn2": "第二天清晨"}
const DIFFICULTY_NAMES := {"easy": "江湖新秀", "normal": "行走江湖", "hard": "武林高手"}

const Data := preload("res://src/core/game_state.gd")
const Area := preload("res://src/town/area_data.gd")
const TOWN_SCENE := "res://scenes/town/town.tscn"
const BATTLE_SCENE := "res://scenes/battle/battle.tscn"
const SAVE_DIR := "user://saves"


func slot_path(slot: int) -> String:
	return SAVE_DIR.path_join("slot_%d.json" % slot)


func has_slot(slot: int) -> bool:
	return FileAccess.file_exists(slot_path(slot))


func save_slot(slot: int) -> Error:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)
	GameState.data.set_flag("_saved_at", Time.get_datetime_string_from_system(false, true))
	return write_file(slot_path(slot), GameState.data)


## 開戰前自動存一份（設計書 09 第 3.8 節：輸了回到開戰前）。
func autosave() -> void:
	save_slot(AUTO_SLOT)


## 存檔格的摘要：{exists, place, time, level, money, saved_at, difficulty}，給存讀檔畫面用。
func slot_summary(slot: int) -> Dictionary:
	if not has_slot(slot):
		return {"exists": false}
	var state := read_file(slot_path(slot))
	if state == null:
		return {"exists": false, "broken": true}
	return summary_of(state)


static func summary_of(state: Data) -> Dictionary:
	var area_id := state.town_area if not state.town_area.is_empty() else "house_zheng"
	var place := String(Area.load_area(area_id).get("name", area_id))
	if not state.pending_battle.is_empty():
		place += "・開戰前"
	var party: Dictionary = state.get_flag("combat_party", {})
	var hero: Dictionary = party.get("hero", {})
	return {
		"exists": true,
		"place": place,
		"time": TIME_NAMES.get(String(state.get_flag("time_of_day", "dawn")), ""),
		"level": int(hero.get("level", 1)),
		"money": int(state.get_flag("money", 0)),
		"saved_at": String(state.get_flag("_saved_at", "")),
		"difficulty": DIFFICULTY_NAMES.get(String(state.get_flag("difficulty", "normal")), ""),
	}


## 最近存的那一格（標題畫面的「繼續」）；都沒有就 -1。
func latest_slot() -> int:
	var best := -1
	var best_time := ""
	for slot: int in [AUTO_SLOT] + SLOTS:
		var info := slot_summary(slot)
		if info.get("exists", false) and String(info["saved_at"]) >= best_time:
			best = slot
			best_time = info["saved_at"]
	return best


## 讀檔後進到對的場景：存在開戰前就直接開打，不然回城鎮。
func load_and_enter(slot: int) -> Error:
	var err := load_slot(slot)
	if err != OK:
		return err
	Game.go_to(BATTLE_SCENE if not GameState.data.pending_battle.is_empty() else TOWN_SCENE)
	return OK


func load_slot(slot: int) -> Error:
	var loaded := read_file(slot_path(slot))
	if loaded == null:
		return ERR_FILE_CORRUPT
	GameState.replace(loaded)
	return OK


static func encode(state: Data) -> String:
	return JSON.stringify(state.to_dict(), "\t")


## 讀不懂回傳 null。
static func decode(text: String) -> Data:
	var parsed: Variant = JSON.parse_string(text)
	if not parsed is Dictionary:
		return null
	return Data.from_dict(parsed) as Data


static func write_file(path: String, state: Data) -> Error:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(encode(state))
	return OK


static func read_file(path: String) -> Data:
	if not FileAccess.file_exists(path):
		return null
	return decode(FileAccess.get_file_as_string(path))
