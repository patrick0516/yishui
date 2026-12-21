extends RefCounted
## 一局遊戲的全部狀態（GameStateData）。這是唯一的真實資料：存檔就是把它轉成 JSON，讀檔就是轉回來（ADR 0009）。
## 平常由管理者 GameState（autoload）持有；規則類別（EventRunner、Possession、BattleSetup）直接收這個物件，
## 測試也可以直接 new 一個，不需要開遊戲。
## 旗標值可以是布林、數字或字串（從 JSON 讀進來的數字都是浮點數）。

signal flag_changed(flag_name: String, value: Variant)
signal hero_hp_changed(hp: int, max_hp: int)

const HERO_MAX_HP := 138  ## 裴照 Lv1 的氣血上限（docs/design/09 第 1 節）；升級後由戰鬥寫回
const NO_CELL := Vector2i(-1, -1)
const SAVE_VERSION := 1

var flags: Dictionary = {}  # String -> Variant
var hero_max_hp := HERO_MAX_HP
## 戰鬥和奪舍反噬都會改它；改了會發出 hero_hp_changed。
var hero_hp := HERO_MAX_HP:
	set(value):
		if value == hero_hp:
			return
		hero_hp = value
		hero_hp_changed.emit(hero_hp, hero_max_hp)
## 日曆：第幾天（從 1 開始），由 WorldClock 推進。
var day := 1
## 從戰鬥回城鎮時，主角和貓站回原位；NO_CELL 代表用場景預設位置。
var town_player_cell := NO_CELL
var town_cat_cell := NO_CELL
## 城鎮裡現在看的是哪張地圖（data/maps 的 id）；空字串代表新局，由城鎮決定從哪裡開始（ADR 0016）。
var town_area := ""
## 主角本體在哪張地圖（附身的貓可以跑到別張地圖）。
var hero_area := ""
## 貓被附身後留在哪張地圖、哪一格；空字串代表照地圖資料的作息站位。
var cat_area := ""
## 附身還剩幾步（附身中換地圖要記得）。
var possession_steps := 0
## 事件要求開的戰鬥 id，戰鬥場景讀完就清掉。
var pending_battle := ""
## 剛打贏的戰鬥 id；回到城鎮時用來找「觸發：戰鬥勝利」的劇情，找過就清掉。
var last_battle_won := ""


func get_flag(flag_name: String, default_value: Variant = false) -> Variant:
	return flags.get(flag_name, default_value)


func set_flag(flag_name: String, value: Variant) -> void:
	flags[flag_name] = value
	flag_changed.emit(flag_name, value)


## 轉成可以寫進 JSON 的字典。
func to_dict() -> Dictionary:
	return {
		"version": SAVE_VERSION,
		"flags": flags.duplicate(true),
		"hero_max_hp": hero_max_hp,
		"hero_hp": hero_hp,
		"day": day,
		"town_player_cell": [town_player_cell.x, town_player_cell.y],
		"town_cat_cell": [town_cat_cell.x, town_cat_cell.y],
		"pending_battle": pending_battle,
		"last_battle_won": last_battle_won,
		"town_area": town_area,
		"hero_area": hero_area,
		"cat_area": cat_area,
		"possession_steps": possession_steps,
	}


## 從 to_dict() 的結果建回一個狀態。缺的欄位用預設值。
static func from_dict(data: Dictionary) -> RefCounted:
	var state: RefCounted = load("res://src/core/game_state.gd").new()
	state.flags = (data.get("flags", {}) as Dictionary).duplicate(true)
	state.hero_max_hp = int(data.get("hero_max_hp", HERO_MAX_HP))
	state.hero_hp = int(data.get("hero_hp", state.hero_max_hp))
	state.day = int(data.get("day", 1))
	state.town_player_cell = _cell(data.get("town_player_cell", null))
	state.town_cat_cell = _cell(data.get("town_cat_cell", null))
	state.pending_battle = str(data.get("pending_battle", ""))
	state.last_battle_won = str(data.get("last_battle_won", ""))
	state.town_area = str(data.get("town_area", ""))
	state.hero_area = str(data.get("hero_area", ""))
	state.cat_area = str(data.get("cat_area", ""))
	state.possession_steps = int(data.get("possession_steps", 0))
	return state


static func _cell(value: Variant) -> Vector2i:
	if value is Array and value.size() == 2:
		return Vector2i(int(value[0]), int(value[1]))
	return NO_CELL
