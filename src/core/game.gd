extends Node
## 全域單例（autoload 名稱 Game）：換場景時保留遊戲狀態和已載入的事件。

const Library := preload("res://src/events/event_library.gd")
const State := preload("res://src/core/game_state.gd")
const EVENTS_DIR := "res://data/events"
const SPEAKERS_PATH := "res://data/speakers.json"
const MOOD_SHADER := preload("res://assets/shaders/screen_mood.gdshader")
const FADE_TIME := 0.3
## 畫面氣氛：tint 是整體色調（alpha 是濃淡），edge 是暗角強度。
const MOODS := {
	"day": {"tint": Color(1.0, 0.86, 0.62, 0.06), "edge": 0.42},
	"possess": {"tint": Color(0.55, 0.45, 0.85, 0.16), "edge": 0.6},
	"battle": {"tint": Color(0.95, 0.7, 0.55, 0.08), "edge": 0.5},
}

var state: State = State.new()
var events: Array = []
var speakers: Dictionary = {}  # 說話者 id -> 顯示名稱
var town_player_cell := Vector2i(-1, -1)  # 從戰鬥回城鎮時，主角站回原位
var town_cat_cell := Vector2i(-1, -1)  # 貓被附身走開後，留在新位置
var pending_battle := ""  # 事件要求開的戰鬥 id，戰鬥場景讀完就清掉
var is_changing_scene := false

var _mood: ColorRect
var _fade: ColorRect


func _ready() -> void:
	_add_key_action("possess", KEY_Q)
	_build_overlays()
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


## 全遊戲共用的像素字型（project 設定裡的主題字型）。Node2D 自己畫字時用它。
func ui_font() -> Font:
	var theme := ThemeDB.get_project_theme()
	return theme.default_font if theme != null and theme.default_font != null else ThemeDB.fallback_font


## 淡出、換場景、再淡入。換場景期間 is_changing_scene 為真，場景可以藉此忽略按鍵。
func go_to(scene_path: String) -> void:
	if is_changing_scene:
		return
	is_changing_scene = true
	var tween := create_tween()
	tween.tween_property(_fade, "color:a", 1.0, FADE_TIME)
	await tween.finished
	get_tree().change_scene_to_file(scene_path)
	await get_tree().process_frame
	await get_tree().process_frame
	tween = create_tween()
	tween.tween_property(_fade, "color:a", 0.0, FADE_TIME)
	await tween.finished
	is_changing_scene = false


func set_mood(mood_id: String) -> void:
	var mood: Dictionary = MOODS.get(mood_id, MOODS["day"])
	var material := _mood.material as ShaderMaterial
	material.set_shader_parameter("tint", mood["tint"])
	material.set_shader_parameter("edge_strength", mood["edge"])


func _build_overlays() -> void:
	var mood_layer := CanvasLayer.new()
	mood_layer.layer = 4  # 在地圖之上、狀態列與對話框之下
	add_child(mood_layer)
	_mood = ColorRect.new()
	_mood.set_anchors_preset(Control.PRESET_FULL_RECT)
	_mood.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var material := ShaderMaterial.new()
	material.shader = MOOD_SHADER
	_mood.material = material
	mood_layer.add_child(_mood)
	set_mood("day")
	var fade_layer := CanvasLayer.new()
	fade_layer.layer = 100
	add_child(fade_layer)
	_fade = ColorRect.new()
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.color = Color(0.133, 0.118, 0.11, 0.0)
	fade_layer.add_child(_fade)


## 在程式裡加按鍵動作，免得手改 project.godot 的輸入設定。
static func _add_key_action(action: String, keycode: Key) -> void:
	if InputMap.has_action(action):
		return
	InputMap.add_action(action)
	var key := InputEventKey.new()
	key.physical_keycode = keycode
	InputMap.action_add_event(action, key)
