extends Node
## 全域單例（autoload 名稱 Game）：換場景時保留遊戲狀態和已載入的事件。

const Library := preload("res://src/events/event_library.gd")
const State := preload("res://src/core/game_state.gd")
const EVENTS_DIR := "res://data/events"
const SPEAKERS_PATH := "res://data/speakers.json"

var state: State = State.new()
var events: Array = []
var speakers: Dictionary = {}  # 說話者 id -> 顯示名稱
var town_player_cell := Vector2i(-1, -1)  # 從戰鬥回城鎮時，主角站回原位
var town_cat_cell := Vector2i(-1, -1)  # 貓被附身走開後，留在新位置
var pending_battle := ""  # 事件要求開的戰鬥 id（戰鬥場景目前還沒讀它）


func _ready() -> void:
	_add_key_action("possess", KEY_Q)
	var loaded: Dictionary = Library.load_dir(EVENTS_DIR)
	events = loaded["events"]
	for error: String in loaded["errors"]:
		push_error(error)
	var speakers_text := FileAccess.get_file_as_string(SPEAKERS_PATH)
	var parsed: Variant = JSON.parse_string(speakers_text)
	if parsed is Dictionary:
		speakers = parsed
	else:
		push_error("讀不到說話者名單：%s" % SPEAKERS_PATH)


func speaker_name(speaker_id: String) -> String:
	return speakers.get(speaker_id, speaker_id)


## 在程式裡加按鍵動作，免得手改 project.godot 的輸入設定。
static func _add_key_action(action: String, keycode: Key) -> void:
	if InputMap.has_action(action):
		return
	InputMap.add_action(action)
	var key := InputEventKey.new()
	key.physical_keycode = keycode
	InputMap.action_add_event(action, key)
