extends Node
## 全域單例（autoload 名稱 Game）：只管畫面上跨場景的東西：換場景的淡入淡出、整體氣氛層、共用字型。
## 遊戲狀態在 GameState，劇情事件在 Story（ADR 0009）。

const MOOD_SHADER := preload("res://assets/shaders/screen_mood.gdshader")
const FADE_TIME := 0.3
## 畫面氣氛：tint 是整體色調（alpha 是濃淡），edge 是暗角強度。
const MOODS := {
	"day": {"tint": Color(1.0, 0.86, 0.62, 0.06), "edge": 0.42},
	"possess": {"tint": Color(0.55, 0.45, 0.85, 0.16), "edge": 0.6},
	"battle": {"tint": Color(0.95, 0.7, 0.55, 0.08), "edge": 0.5},
}

var is_changing_scene := false

var _mood: ColorRect
var _fade: ColorRect


func _ready() -> void:
	_add_key_action("possess", KEY_Q)
	_build_overlays()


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


## 畫面淡到某個不透明度（1 全黑、0 全亮），給同一個場景裡換地圖用（例如進門）。
func fade_to(alpha: float, seconds := FADE_TIME) -> void:
	var tween := create_tween()
	tween.tween_property(_fade, "color:a", alpha, seconds)
	await tween.finished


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
