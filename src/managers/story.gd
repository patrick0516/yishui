extends Node
## 管理者層：Story（autoload）。讀進全部劇情事件和說話者名單（資料層 data/events、data/speakers.json），
## 依觸發方式找出該跑的事件（ADR 0004、0009）。一步一步跑事件的是 EventRunner，畫面是 DialogueBox。

const Library := preload("res://src/events/event_library.gd")
const EVENTS_DIR := "res://data/events"
const SPEAKERS_PATH := "res://data/speakers.json"

var events: Array = []
var speakers: Dictionary = {}  # 說話者 id -> 顯示名稱


func _ready() -> void:
	reload()


func reload() -> void:
	var loaded: Dictionary = Library.load_dir(EVENTS_DIR)
	events = loaded["events"]
	for error: String in loaded["errors"]:
		push_error(error)
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SPEAKERS_PATH))
	if parsed is Dictionary:
		speakers = parsed
	else:
		speakers = {}
		push_error("讀不到說話者名單：%s" % SPEAKERS_PATH)


func speaker_name(speaker_id: String) -> String:
	return speakers.get(speaker_id, speaker_id)


## trigger_type 是 "enter_area" 或 "talk"。找不到回傳空的 Dictionary。
func find_event(trigger_type: String, key: String) -> Dictionary:
	return Library.find_event(events, trigger_type, key, GameState.data)


func conditions_hold(conditions: Array) -> bool:
	return Library.conditions_hold(conditions, GameState.data)
