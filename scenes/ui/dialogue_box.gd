extends CanvasLayer
## 對話框：把 EventRunner 給的台詞和選項畫出來，接收玩家按鍵。
## 用法：play(event)，結束時發出 finished(battle_id)；battle_id 空字串代表沒有要開戰。
## 台詞一個字一個字出來，按確認鍵先把整句顯示完，再按一次看下一句。
## 有選項時用上下鍵選、確認鍵決定。外觀來自 assets/ui/theme.tres（ADR 0008）。
##
## 演出步驟（ADR 0015）：畫面層級的演出（黑畫面、淡黑、白閃、插圖、字卡、提示、等待）由這裡自己做；
## 跟場景有關的（時段、晃動、人物出現／走動／轉向、音效）交給 director：場景把自己設成 director，
## 實作 perform_direction(step)（可以 await）。沒有 director 或它不會的就跳過，劇情照樣走。

signal finished(battle_id: String)
signal _card_dismissed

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

## 做場景演出的物件（通常是場景自己），要有 perform_direction(step) 方法。
var director: Object = null

var _runner: Runner = Runner.new()
var _performing := false  # 正在做演出，玩家按鍵先不理（字卡除外）
var _waiting_card := false
var _cg: TextureRect  # 劇情插圖，蓋滿畫面，在對話框下面
var _veil: ColorRect  # 黑畫面、淡黑、白閃用的整片顏色
var _card: Label  # 字卡文字
var _toast: Label  # 「獲得斷繩」這類提示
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
	# 立繪是去背的半身像（設計書 7.x：透明背景），直接站在畫面上、下半身藏在對話框後面，不另外加底框
	_bust_frame.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	_root.add_child(_bust_frame)
	_bust = TextureRect.new()
	_bust.custom_minimum_size = BUST_SIZE
	_bust.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_bust.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	# 立繪是手繪大圖（512×768）縮到框裡，用平滑縮放；遊戲其他地方是像素圖，照舊不平滑
	_bust.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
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
	_build_stage()
	_root.hide()


## 插圖（最底）、整片顏色和字卡（最上）、提示條。
func _build_stage() -> void:
	_cg = TextureRect.new()
	_cg.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_cg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_cg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cg.pivot_offset = Vector2(Screen.SIZE) / 2.0
	_cg.hide()
	_root.add_child(_cg)
	_root.move_child(_cg, 0)
	_veil = ColorRect.new()
	_veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	_veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_veil.color = Color(0, 0, 0, 0)
	_root.add_child(_veil)
	_root.move_child(_veil, 1)
	_card = Label.new()
	_card.set_anchors_preset(Control.PRESET_FULL_RECT)
	_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_card.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_card.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	_card.add_theme_font_size_override("font_size", Screen.DIALOGUE_FONT + 4)
	_card.add_theme_color_override("font_color", Color(0.93, 0.89, 0.8))
	_card.hide()
	_root.add_child(_card)
	_toast = Label.new()
	_toast.theme_type_variation = &"InkText"
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast.add_theme_font_size_override("font_size", Screen.DIALOGUE_FONT - 2)
	_toast.add_theme_color_override("font_color", Color(0.98, 0.93, 0.78))
	_toast.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	_toast.add_theme_constant_override("shadow_offset_y", 2)
	_toast.position = Vector2(0, 40)
	_toast.size = Vector2(Screen.SIZE.x, 40)
	_toast.modulate.a = 0.0
	_root.add_child(_toast)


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
		var before := _text.visible_characters
		_shown_chars += delta * CHARS_PER_SECOND
		_text.visible_characters = int(_shown_chars)
		# 打字音：每出一個字輕輕一聲，標點和空白不出聲；太密的會被 Sound 自己跳過
		if _text.visible_characters > before and before >= 0:
			var ch := _text.text.substr(mini(before, _text.text.length() - 1), 1)
			if not ch in " 　，。、！？…「」『』：；（）—,.!?":
				Sound.sfx("type", 0.1, 0.06)
	var waiting := _text.visible and is_line_complete()
	_arrow.visible = waiting
	if waiting:
		_arrow.position = BOX_RECT.end - Vector2(32, 22 - roundf(sin(_time * 6.0)))


func _unhandled_input(event: InputEvent) -> void:
	if not _root.visible:
		return
	if _waiting_card and event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_card_dismissed.emit()
		return
	if _performing:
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
		_finish()
		return
	var step := _runner.current_step()
	if step.has("direct"):
		_perform(step)
	elif step.has("say"):
		_show_line(step["say"], step["text"])
	else:
		_show_choices()


## 現在是不是在等玩家按鍵看字卡（錄影腳本會用到）。
func is_waiting_card() -> bool:
	return _waiting_card


func _finish() -> void:
	if _performing:
		return
	if _veil.color.a > 0.0 or _cg.visible:
		_performing = true
		_hide_box()
		_card.hide()
		var tween := create_tween().set_parallel()
		tween.tween_property(_veil, "color:a", 0.0, 0.4)
		tween.tween_property(_cg, "modulate:a", 0.0, 0.4)
		await tween.finished
		_cg.hide()
		_performing = false
	Engine.time_scale = 1.0
	_cg.scale = Vector2.ONE
	_cg.position = Vector2.ZERO
	if director != null and director.has_method("end_directions"):
		director.end_directions()
	_root.hide()
	finished.emit(_runner.battle_requested)


func _hide_box() -> void:
	_panel.hide()
	_name_tag.hide()
	_bust_frame.hide()
	_arrow.hide()
	_text.hide()


## 做一個演出步驟，做完往下走。
func _perform(step: Dictionary) -> void:
	_performing = true
	_hide_box()
	var seconds: float = step.get("seconds", 0.0)
	match step["direct"]:
		"black":
			_veil.color = Color(0, 0, 0, 1)
			await _wait(seconds)
		"fade":
			var tween := create_tween()
			if _veil.color.a < 1.0:
				_veil.color = Color(0, 0, 0, _veil.color.a)
				tween.tween_property(_veil, "color:a", 1.0, seconds * 0.5)
			tween.tween_property(_veil, "color:a", 0.0, seconds * 0.5)
			await tween.finished
		"flash":
			_veil.color = Color(1, 1, 1, 1)
			await create_tween().tween_property(_veil, "color:a", 0.0, seconds).finished
			_veil.color = Color(0, 0, 0, 0)
		"cg":
			await _show_cg(step["id"])
			await _wait(seconds)
		"cg_off":
			await create_tween().tween_property(_cg, "modulate:a", 0.0, 0.3).finished
			_cg.hide()
		"card":
			if _veil.color.a < 1.0:
				_veil.color = Color(0, 0, 0, _veil.color.a)
				await create_tween().tween_property(_veil, "color:a", 1.0, 0.4).finished
			_card.text = step["text"]
			_card.modulate.a = 0.0
			_card.show()
			await create_tween().tween_property(_card, "modulate:a", 1.0, 0.5).finished
			_waiting_card = true
			await _card_dismissed
			_waiting_card = false
			_card.hide()
		"toast":
			_toast.text = step["text"]
			var tween := create_tween()
			tween.tween_property(_toast, "modulate:a", 1.0, 0.2)
			tween.tween_interval(1.6)
			tween.tween_property(_toast, "modulate:a", 0.0, 0.4)
		"wait":
			await _wait(seconds)
		"sound":
			# 劇本裡的音效（data/audio/audio.json 的 sfx）；字幕照舊顯示，沒有聲音檔時字幕就是唯一的提示（ADR 0018）
			Sound.sfx(String(step.get("id", "")), 0.0)
			if step.has("caption"):
				_show_toast("（%s）" % step["caption"])
		"slowmo":
			# 慢動作不擋住後面的步驟：時間變慢，真實時間過了 seconds 秒再恢復
			Engine.time_scale = float(step.get("scale", 0.3))
			get_tree().create_timer(seconds, true, false, true).timeout.connect(func() -> void: Engine.time_scale = 1.0)
		"camera" when _cg.visible or step.get("on", "") == "cg":
			await _camera_on_cg(step)
		"vista":
			await _vista(step)
		_:
			if director != null and director.has_method("perform_direction"):
				await director.perform_direction(step)
	_performing = false
	_runner.advance()
	_refresh()


func _show_toast(text: String) -> void:
	_toast.text = text
	var tween := create_tween()
	tween.tween_property(_toast, "modulate:a", 1.0, 0.2)
	tween.tween_interval(1.6)
	tween.tween_property(_toast, "modulate:a", 0.0, 0.4)


## 插圖上的鏡頭：推近、拉遠、平移都是縮放和移動插圖本身。
func _camera_on_cg(step: Dictionary) -> void:
	var seconds: float = step.get("seconds", 1.0)
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	match step["mode"]:
		"push":
			tween.tween_property(_cg, "scale", _cg.scale * 1.15, seconds)
		"pull":
			if _cg.scale.x <= 1.0:
				_cg.scale = Vector2(1.18, 1.18)
			tween.tween_property(_cg, "scale", Vector2.ONE, seconds)
		"pan":
			var cells: Array = step.get("cell", [1, 0])
			var dir := Vector2(signf(cells[0]), signf(cells[1]))
			if _cg.scale.x < 1.12:
				_cg.scale = Vector2(1.12, 1.12)
			var reach := Vector2(Screen.SIZE) * (_cg.scale.x - 1.0) / 2.0
			_cg.position = reach * dir
			tween.tween_property(_cg, "position", -reach * dir, seconds)
		_:
			tween.tween_property(_cg, "scale", Vector2.ONE, seconds)
			tween.tween_property(_cg, "position", Vector2.ZERO, seconds)
	await tween.finished


## 遠景：一張插圖慢慢推近幾秒再淡出。沒有圖時用黑底字卡代替，字寫劇本給的說明（替代畫面，ADR 0018）。
func _vista(step: Dictionary) -> void:
	var seconds: float = step.get("seconds", 2.0)
	var texture: Texture2D = Art.cg(step["id"])
	if texture == null:
		await create_tween().tween_property(_veil, "color", Color(0, 0, 0, 1), 0.4).finished
		_card.text = step.get("caption", "")
		_card.modulate.a = 0.0
		_card.show()
		await create_tween().tween_property(_card, "modulate:a", 1.0, 0.4).finished
		await _wait(seconds)
		await create_tween().tween_property(_card, "modulate:a", 0.0, 0.4).finished
		_card.hide()
		await create_tween().tween_property(_veil, "color:a", 0.0, 0.4).finished
		return
	_cg.texture = texture
	_cg.scale = Vector2.ONE
	_cg.position = Vector2.ZERO
	_cg.modulate.a = 0.0
	_cg.show()
	await create_tween().tween_property(_cg, "modulate:a", 1.0, 0.4).finished
	await create_tween().tween_property(_cg, "scale", Vector2(1.06, 1.06), seconds).finished
	await create_tween().tween_property(_cg, "modulate:a", 0.0, 0.4).finished
	_cg.hide()
	_cg.scale = Vector2.ONE


func _wait(seconds: float) -> void:
	if seconds > 0.0:
		await get_tree().create_timer(seconds).timeout


## 插圖淡入；插圖蓋住黑畫面，所以黑畫面在插圖出來後拿掉。沒有正式圖就用深色底寫上插圖 id，缺圖一看就知道。
func _show_cg(cg_id: String) -> void:
	var texture: Texture2D = Art.cg(cg_id)
	if texture == null:
		var image := Image.create(Screen.SIZE.x, Screen.SIZE.y, false, Image.FORMAT_RGB8)
		image.fill(Color(0.1, 0.1, 0.13))
		texture = ImageTexture.create_from_image(image)
		_toast.text = "（缺插圖：%s）" % cg_id
		_toast.modulate.a = 1.0
		create_tween().tween_interval(1.2).finished.connect(func() -> void: _toast.modulate.a = 0.0)
	_cg.texture = texture
	_cg.scale = Vector2.ONE
	_cg.position = Vector2.ZERO
	_cg.modulate.a = 0.0
	_cg.show()
	await create_tween().tween_property(_cg, "modulate:a", 1.0, 0.4).finished
	_veil.color.a = 0.0


func _show_line(speaker_id: String, line: String) -> void:
	_panel.show()
	var bust: Texture2D = Art.bust(speaker_id, _runner.face_of(speaker_id))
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
	_panel.show()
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
