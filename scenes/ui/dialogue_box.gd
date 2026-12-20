extends CanvasLayer
## 對話框：把 EventRunner 給的台詞和選項畫出來，接收玩家按鍵。
## 用法：play(event)，結束時發出 finished(battle_id)；battle_id 空字串代表沒有要開戰。
## 台詞一個字一個字出來，按確認鍵先把整句顯示完，再按一次看下一句。
## 有選項時用上下鍵選、確認鍵決定。外觀來自 assets/ui/theme.tres（ADR 0008）。

signal finished(battle_id: String)

const Runner := preload("res://src/events/event_runner.gd")
const Art := preload("res://src/art/art_library.gd")
const Screen := preload("res://src/core/screen.gd")
const ARROW := preload("res://assets/ui/next_arrow.png")
const CHARS_PER_SECOND := 36.0
## 對話框在畫面下方，左右各留 24 像素（960×540，ADR 0010）。
const BOX_RECT := Rect2(24, Screen.SIZE.y - 148, Screen.SIZE.x - 48, 136)
const PORTRAIT_SIZE := 104
## 有半身立繪的人說話時，立繪放在對話框左上方（ADR 0013）。
const BUST_SIZE := Vector2(240, 308)

var _runner: Runner = Runner.new()
var _choice_index := 0
var _shown_chars := 0.0
var _time := 0.0

var _root: Control
var _panel: PanelContainer
var _portrait_frame: PanelContainer
var _portrait: TextureRect
var _bust_frame: PanelContainer
var _bust: TextureRect
var _name_tag: PanelContainer
var _speaker: Label
var _text: Label
var _choices: VBoxContainer
var _arrow: TextureRect


func _ready() -> void:
	layer = 10
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)

	_panel = PanelContainer.new()
	_panel.theme_type_variation = &"PaperPanel"
	_panel.position = BOX_RECT.position
	_panel.size = BOX_RECT.size
	_bust_frame = PanelContainer.new()
	_bust_frame.theme_type_variation = &"PortraitFrame"
	_root.add_child(_bust_frame)
	_bust = TextureRect.new()
	_bust.custom_minimum_size = BUST_SIZE
	_bust.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_bust.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bust_frame.add_child(_bust)
	_bust_frame.hide()
	_root.add_child(_panel)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_panel.add_child(row)

	_portrait_frame = PanelContainer.new()
	_portrait_frame.theme_type_variation = &"PortraitFrame"
	_portrait_frame.custom_minimum_size = Vector2(PORTRAIT_SIZE, PORTRAIT_SIZE)
	_portrait_frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(_portrait_frame)
	_portrait = TextureRect.new()
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_portrait_frame.add_child(_portrait)

	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(column)
	_text = Label.new()
	_text.theme_type_variation = &"InkText"
	_text.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_text.custom_minimum_size = Vector2(0, 80)
	_text.add_theme_font_size_override("font_size", Screen.DIALOGUE_FONT)
	column.add_child(_text)
	_choices = VBoxContainer.new()
	_choices.add_theme_constant_override("separation", 1)
	column.add_child(_choices)

	_name_tag = PanelContainer.new()
	_name_tag.theme_type_variation = &"NameTag"
	_root.add_child(_name_tag)
	_speaker = Label.new()
	_name_tag.add_child(_speaker)

	_arrow = TextureRect.new()
	_arrow.texture = ARROW
	_root.add_child(_arrow)
	_root.hide()


func is_playing() -> bool:
	return _root.visible


## 這句台詞是不是已經全部顯示出來（錄影腳本和測試會用到）。
func is_line_complete() -> bool:
	return _text.visible_characters < 0 or _text.visible_characters >= _text.get_total_character_count()


func play(event: Dictionary) -> void:
	_runner.start(event, GameState.data)
	_root.show()
	_refresh()


func _process(delta: float) -> void:
	if not _root.visible:
		return
	_time += delta
	if not is_line_complete():
		_shown_chars += delta * CHARS_PER_SECOND
		_text.visible_characters = int(_shown_chars)
	var waiting := _text.visible and is_line_complete()
	_arrow.visible = waiting
	if waiting:
		_arrow.position = BOX_RECT.end - Vector2(32, 22 - roundf(sin(_time * 6.0)))


func _unhandled_input(event: InputEvent) -> void:
	if not _root.visible:
		return
	var step := _runner.current_step()
	if step.has("choice"):
		var count: int = _runner.visible_options().size()
		if event.is_action_pressed("ui_up"):
			_choice_index = (_choice_index - 1 + count) % count
		elif event.is_action_pressed("ui_down"):
			_choice_index = (_choice_index + 1) % count
		elif event.is_action_pressed("ui_accept"):
			_runner.choose(_choice_index)
			_choice_index = 0
		else:
			return
	elif event.is_action_pressed("ui_accept"):
		if is_line_complete():
			_runner.advance()
		else:
			_text.visible_characters = -1
			get_viewport().set_input_as_handled()
			return
	else:
		return
	get_viewport().set_input_as_handled()
	_refresh()


func _refresh() -> void:
	if _runner.is_finished():
		_root.hide()
		finished.emit(_runner.battle_requested)
		return
	var step := _runner.current_step()
	if step.has("say"):
		_show_line(step["say"], step["text"])
	else:
		_show_choices()


func _show_line(speaker_id: String, line: String) -> void:
	var bust: Texture2D = Art.bust(speaker_id)
	_bust_frame.visible = bust != null
	if bust != null:
		_bust.texture = bust
		_bust_frame.reset_size()
		_bust_frame.position = Vector2(BOX_RECT.position.x + 8, BOX_RECT.position.y - _bust_frame.size.y + 12)
	var face: Texture2D = null if bust != null else Art.portrait(speaker_id)
	_portrait_frame.visible = face != null
	_portrait.texture = face
	var narrator := speaker_id == "narrator"
	_name_tag.visible = not narrator
	_speaker.text = Story.speaker_name(speaker_id)
	_name_tag.reset_size()
	_name_tag.position = BOX_RECT.position + Vector2(PORTRAIT_SIZE + 28 if face != null else 16, -11)
	_text.text = line
	_text.visible_characters = 0
	_shown_chars = 0.0
	_text.show()
	_choices.hide()
	_clear_choices()


func _show_choices() -> void:
	_portrait_frame.hide()
	_bust_frame.hide()
	_name_tag.hide()
	_text.hide()
	_clear_choices()
	var options := _runner.visible_options()
	_choice_index = clampi(_choice_index, 0, options.size() - 1)
	for i in options.size():
		var option_row := PanelContainer.new()
		option_row.theme_type_variation = &"ChoiceRow"
		if i != _choice_index:
			var plain := StyleBoxEmpty.new()
			plain.content_margin_left = 8
			plain.content_margin_top = 1
			plain.content_margin_bottom = 1
			option_row.add_theme_stylebox_override("panel", plain)
		var label := Label.new()
		label.theme_type_variation = &"InkText"
		label.add_theme_font_size_override("font_size", Screen.DIALOGUE_FONT)
		label.text = ("▶ " if i == _choice_index else "　 ") + str(options[i]["text"])
		option_row.add_child(label)
		_choices.add_child(option_row)
	_choices.show()


func _clear_choices() -> void:
	for child in _choices.get_children():
		_choices.remove_child(child)
		child.queue_free()
