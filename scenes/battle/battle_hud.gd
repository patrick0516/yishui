extends CanvasLayer
## 戰鬥畫面的介面（ADR 0008）：左邊行動順序、右邊目前角色、下面戰鬥紀錄、中間的開場與結果橫幅。
## 只負責顯示，戰鬥邏輯在 battle.gd。

const Unit := preload("res://src/battle/battle_unit.gd")
const Pal := preload("res://src/art/palette.gd")
const Art := preload("res://src/art/art_library.gd")
const Screen := preload("res://src/core/screen.gd")
const SIDE_WIDTH := 148  # 左右兩欄的寬度
const LOG_LINES := 3

var _order_rows: VBoxContainer
var _title: Label
var _title_panel: PanelContainer
var _portrait: TextureRect
var _name: Label
var _hp_text: Label
var _hp_bar: ProgressBar
var _stats: Label
var _hint: Label
var _log: Label
var _log_lines: Array[String] = []
var _banner: PanelContainer
var _banner_title: Label
var _banner_sub: Label


func _ready() -> void:
	layer = 5
	_title_panel = _panel(Vector2(0, 12), Vector2(0, 0))
	_title = Label.new()
	_title.add_theme_color_override("font_color", Pal.GOLD)
	_title_panel.add_child(_title)

	var order_panel := _panel(Vector2(12, 56), Vector2(SIDE_WIDTH, 0))
	var order_box := VBoxContainer.new()
	order_box.add_theme_constant_override("separation", 2)
	order_panel.add_child(order_box)
	var order_title := Label.new()
	order_title.text = "行動順序"
	order_title.add_theme_color_override("font_color", Pal.GOLD)
	order_box.add_child(order_title)
	_order_rows = VBoxContainer.new()
	_order_rows.add_theme_constant_override("separation", 1)
	order_box.add_child(_order_rows)

	var info_panel := _panel(Vector2(Screen.SIZE.x - SIDE_WIDTH - 12, 56), Vector2(SIDE_WIDTH, 0))
	var info := VBoxContainer.new()
	info.add_theme_constant_override("separation", 3)
	info_panel.add_child(info)
	var frame := PanelContainer.new()
	frame.theme_type_variation = &"PortraitFrame"
	frame.custom_minimum_size = Vector2(72, 72)
	frame.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	info.add_child(frame)
	_portrait = TextureRect.new()
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	frame.add_child(_portrait)
	_name = Label.new()
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	info.add_child(_name)
	_hp_bar = _bar(Vector2(SIDE_WIDTH - 16, 5))
	info.add_child(_hp_bar)
	_hp_text = Label.new()
	_hp_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	info.add_child(_hp_text)
	_stats = Label.new()
	_stats.add_theme_color_override("font_color", Pal.PAPER_DARK)
	info.add_child(_stats)
	_hint = Label.new()
	_hint.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	_hint.custom_minimum_size = Vector2(SIDE_WIDTH - 16, 0)
	_hint.add_theme_color_override("font_color", Pal.GOLD)
	info.add_child(_hint)

	var log_panel := _panel(Vector2(roundf((Screen.SIZE.x - 480) / 2.0), Screen.SIZE.y - 76), Vector2(480, 0))
	_log = Label.new()
	_log.add_theme_color_override("font_color", Pal.PAPER_DARK)
	log_panel.add_child(_log)

	_banner = PanelContainer.new()
	_banner.theme_type_variation = &"PaperPanel"
	add_child(_banner)
	var banner_box := VBoxContainer.new()
	banner_box.alignment = BoxContainer.ALIGNMENT_CENTER
	_banner.add_child(banner_box)
	_banner_title = Label.new()
	_banner_title.theme_type_variation = &"InkText"
	_banner_title.add_theme_font_size_override("font_size", 24)
	_banner_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_box.add_child(_banner_title)
	_banner_sub = Label.new()
	_banner_sub.theme_type_variation = &"InkText"
	_banner_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_box.add_child(_banner_sub)
	_banner.hide()


func set_title(text: String) -> void:
	_title.text = text
	_title_panel.reset_size()
	_title_panel.position.x = roundf((Screen.SIZE.x - _title_panel.size.x) / 2.0)
	_title_panel.visible = not text.is_empty()


func show_units(order: Array, active: Unit, names: Callable) -> void:
	for child in _order_rows.get_children():
		_order_rows.remove_child(child)
		child.queue_free()
	for unit: Unit in order:
		var row := VBoxContainer.new()
		row.add_theme_constant_override("separation", 0)
		var label := Label.new()
		var marker := "▶" if unit == active else "　"
		label.text = marker + names.call(unit)
		var color := Pal.PAPER if unit.team == Unit.Team.PLAYER else Color8(232, 150, 130)
		if not unit.is_alive():
			label.text += " 倒下"
			color = Pal.STONE
		elif unit == active:
			color = Pal.GOLD
		label.add_theme_color_override("font_color", color)
		row.add_child(label)
		var bar := _bar(Vector2(SIDE_WIDTH - 24, 3))
		bar.max_value = unit.max_hp
		bar.value = unit.hp
		bar.size_flags_horizontal = Control.SIZE_SHRINK_END
		row.add_child(bar)
		_order_rows.add_child(row)


func show_active(unit: Unit, unit_name: String, hint: String) -> void:
	_portrait.texture = Art.portrait(unit.id)
	_name.text = unit_name
	_name.add_theme_color_override("font_color", Pal.GOLD if unit.team == Unit.Team.PLAYER else Color8(232, 150, 130))
	_hp_bar.max_value = unit.max_hp
	_hp_bar.value = unit.hp
	_hp_text.text = "氣血 %d/%d" % [unit.hp, unit.max_hp]
	_stats.text = "攻 %d　防 %d\n身法 %d　走 %d" % [unit.attack, unit.defense, unit.shenfa, unit.move_range]
	_hint.text = hint


func add_log(line: String) -> void:
	_log_lines.append(line)
	while _log_lines.size() > LOG_LINES:
		_log_lines.pop_front()
	_log.text = "\n".join(_log_lines)


func show_banner(title: String, subtitle: String) -> void:
	_banner_title.text = title
	_banner_sub.text = subtitle
	_banner_sub.visible = not subtitle.is_empty()
	_banner.custom_minimum_size = Vector2(240, 0)
	_banner.show()
	_banner.reset_size()
	_banner.position = ((Screen.SIZE - _banner.size) / 2.0).round() - Vector2(0, 20)


func hide_banner() -> void:
	_banner.hide()


func _panel(pos: Vector2, min_size: Vector2) -> PanelContainer:
	var panel := PanelContainer.new()
	panel.theme_type_variation = &"InkPanel"
	panel.position = pos
	panel.custom_minimum_size = min_size
	add_child(panel)
	return panel


func _bar(bar_size: Vector2) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = bar_size
	var back := StyleBoxFlat.new()
	back.bg_color = Color8(70, 30, 28)
	var fill := StyleBoxFlat.new()
	fill.bg_color = Pal.CINNABAR
	bar.add_theme_stylebox_override("background", back)
	bar.add_theme_stylebox_override("fill", fill)
	return bar
