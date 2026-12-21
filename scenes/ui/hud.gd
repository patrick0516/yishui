extends CanvasLayer
## 城鎮的狀態列：左上角氣血條與同伴，右下角按鍵提示（ADR 0008）。

const Pal := preload("res://src/art/palette.gd")
const BAR_SIZE := Vector2(96, 6)

var _status: PanelContainer
var _hp_label: Label
var _hp_bar: ProgressBar
var _ally: Label
var _keys_panel: PanelContainer
var _keys: Label
var _spirit: Label


func _ready() -> void:
	layer = 5
	_status = PanelContainer.new()
	_status.theme_type_variation = &"InkPanel"
	_status.position = Vector2(12, 12)
	add_child(_status)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	_status.add_child(row)
	var title := Label.new()
	title.text = "氣血"
	title.add_theme_color_override("font_color", Pal.GOLD)
	row.add_child(title)
	_hp_bar = ProgressBar.new()
	_hp_bar.show_percentage = false
	_hp_bar.custom_minimum_size = BAR_SIZE
	_hp_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_hp_bar.add_theme_stylebox_override("background", _flat(Color8(70, 30, 28)))
	_hp_bar.add_theme_stylebox_override("fill", _flat(Pal.CINNABAR))
	row.add_child(_hp_bar)
	_hp_label = Label.new()
	row.add_child(_hp_label)
	_ally = Label.new()
	_ally.add_theme_color_override("font_color", Pal.PAPER_DARK)
	row.add_child(_ally)
	_spirit = Label.new()
	_spirit.add_theme_color_override("font_color", Color8(190, 170, 230))
	row.add_child(_spirit)

	_keys_panel = PanelContainer.new()
	_keys_panel.theme_type_variation = &"InkPanel"
	add_child(_keys_panel)
	_keys = Label.new()
	_keys.add_theme_color_override("font_color", Pal.PAPER_DARK)
	_keys_panel.add_child(_keys)


## hint 是右下角的按鍵說明；spirit_steps 小於 0 代表沒有附身。
func show_status(hp: int, max_hp: int, ally: String, hint: String, spirit_steps: int = -1) -> void:
	_hp_bar.max_value = max_hp
	_hp_bar.value = hp
	_hp_label.text = "%d/%d" % [hp, max_hp]
	_ally.visible = not ally.is_empty()
	_ally.text = "同伴 %s" % ally
	_spirit.visible = spirit_steps >= 0
	_spirit.text = "附身 剩 %d 步" % spirit_steps
	_status.reset_size()
	_keys.text = hint
	_keys_panel.reset_size()
	var viewport := get_viewport().get_visible_rect().size
	_keys_panel.position = viewport - _keys_panel.size - Vector2(12, 12)


## 對話時把右下角提示收起來，免得蓋到對話框。
func set_keys_visible(shown: bool) -> void:
	_keys_panel.visible = shown


func _flat(color: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	return box
