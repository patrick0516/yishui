extends Node
## 管理者層：GameState（autoload）。持有目前這一局的狀態 data（src/core/game_state.gd），
## 畫面要改狀態都透過這裡的函式，不直接改 data（ADR 0009）。
## 想知道狀態變化的畫面，接 data 的 flag_changed / hero_hp_changed，或這裡的 state_replaced。

## 讀檔或重開新局，整個 data 被換掉時發出。接了 data 訊號的人要重接。
signal state_replaced

const Data := preload("res://src/core/game_state.gd")

var data: Data = Data.new()


func get_flag(flag_name: String, default_value: Variant = false) -> Variant:
	return data.get_flag(flag_name, default_value)


func set_flag(flag_name: String, value: Variant) -> void:
	data.set_flag(flag_name, value)


func set_flags(values: Dictionary) -> void:
	for flag_name: String in values:
		data.set_flag(flag_name, values[flag_name])


func set_hero_hp(hp: int) -> void:
	data.hero_hp = clampi(hp, 0, data.hero_max_hp)


func heal_hero() -> void:
	data.hero_hp = data.hero_max_hp


## 要進戰鬥前，記住城鎮裡主角和貓的位置，並記下要打哪一場（在哪張地圖由城鎮自己記在 town_area）。
func request_battle(battle_id: String, player_cell: Vector2i, cat_cell: Vector2i) -> void:
	data.town_player_cell = player_cell
	data.town_cat_cell = cat_cell
	data.pending_battle = battle_id


## 戰鬥場景拿走要打的戰鬥 id（沒有就給 fallback）。
func pending_battle_or(fallback: String) -> String:
	return data.pending_battle if not data.pending_battle.is_empty() else fallback


func clear_pending_battle() -> void:
	data.pending_battle = ""


## 戰鬥打贏時記下來（ADR 0015）。
func note_battle_won(battle_id: String) -> void:
	data.last_battle_won = battle_id


## 城鎮拿走「剛打贏哪一場」，拿了就清掉，劇情只跑一次。
func take_battle_won() -> String:
	var battle_id := data.last_battle_won
	data.last_battle_won = ""
	return battle_id


## 換成另一份狀態（讀檔、新局）。
func replace(new_data: Data) -> void:
	data = new_data
	state_replaced.emit()


func new_game() -> void:
	replace(Data.new())
