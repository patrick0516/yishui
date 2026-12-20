extends Node
## 管理者層：SaveSystem（autoload）。存檔就是把 GameState.data 轉成 JSON 寫進 user://saves/（ADR 0009）。
## 存檔畫面是製作順序第 7 步，這裡先放好讀寫和格式。

const Data := preload("res://src/core/game_state.gd")
const SAVE_DIR := "user://saves"


func slot_path(slot: int) -> String:
	return SAVE_DIR.path_join("slot_%d.json" % slot)


func has_slot(slot: int) -> bool:
	return FileAccess.file_exists(slot_path(slot))


func save_slot(slot: int) -> Error:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)
	return write_file(slot_path(slot), GameState.data)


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
