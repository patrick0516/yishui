extends CanvasLayer
## 劇情插圖（CG）：整張畫面蓋上一張圖，配標題與一行說明，淡入、停留、淡出（定案 2.5 第 5 件：重要劇情用插圖演出）。
## 用法：await play(texture, title, caption)。播放中按確認鍵可以提早結束。

signal done

const FADE := 0.8
const HOLD := 3.2

var _root: Control
var _image: TextureRect
var _title: Label
var _caption: Label
var _skip := false


func _ready() -> void:
	layer = 8
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	var back := ColorRect.new()
	back.color = Color(0.06, 0.06, 0.08)
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(back)
	_image = TextureRect.new()
	_image.set_anchors_preset(Control.PRESET_FULL_RECT)
	_image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_root.add_child(_image)
	var shade := ColorRect.new()  # 字底下一條淡淡的暗帶，字在亮天空上也看得清楚
	shade.color = Color(0.04, 0.04, 0.06, 0.45)
	shade.position = Vector2(0, 372)
	shade.size = Vector2(960, 112)
	_root.add_child(shade)
	var box := VBoxContainer.new()
	box.position = Vector2(48, 380)
	_root.add_child(box)
	_title = Label.new()
	_title.add_theme_font_size_override("font_size", 48)
	_title.add_theme_color_override("font_color", Color(0.98, 0.94, 0.84))
	_title.add_theme_color_override("font_outline_color", Color(0.1, 0.08, 0.08))
	_title.add_theme_constant_override("outline_size", 8)
	box.add_child(_title)
	_caption = Label.new()
	_caption.add_theme_font_size_override("font_size", 24)
	_caption.add_theme_color_override("font_color", Color(0.92, 0.86, 0.74))
	_caption.add_theme_color_override("font_outline_color", Color(0.1, 0.08, 0.08))
	_caption.add_theme_constant_override("outline_size", 6)
	box.add_child(_caption)
	_root.modulate.a = 0.0
	_root.hide()


func is_playing() -> bool:
	return _root.visible


func play(texture: Texture2D, title: String, caption: String) -> void:
	_image.texture = texture
	_title.text = title
	_caption.text = caption
	_skip = false
	_root.show()
	var tween := create_tween()
	tween.tween_property(_root, "modulate:a", 1.0, FADE)
	await tween.finished
	var waited := 0.0
	while waited < HOLD and not _skip:
		await get_tree().process_frame
		waited += get_process_delta_time()
	tween = create_tween()
	tween.tween_property(_root, "modulate:a", 0.0, FADE)
	await tween.finished
	_root.hide()
	done.emit()


func _unhandled_input(event: InputEvent) -> void:
	if _root.visible and event.is_action_pressed("ui_accept"):
		_skip = true
		get_viewport().set_input_as_handled()
