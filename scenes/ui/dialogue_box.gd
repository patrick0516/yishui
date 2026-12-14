extends CanvasLayer
## 對話框：把 EventRunner 給的台詞和選項畫出來，接收玩家按鍵。
## 用法：play(event)，結束時發出 finished(battle_id)；battle_id 空字串代表沒有要開戰。
## 按確認鍵看下一句；有選項時用上下鍵選、確認鍵決定。

signal finished(battle_id: String)

const Runner := preload("res://src/events/event_runner.gd")

var _runner: Runner = Runner.new()
var _choice_index := 0
var _panel: Panel
var _speaker: Label
var _text: Label
var _choices: Label


func _ready() -> void:
	layer = 10
	_panel = Panel.new()
	_panel.position = Vector2(16, 250)
	_panel.size = Vector2(608, 98)
	add_child(_panel)
	_speaker = Label.new()
	_speaker.position = Vector2(10, 4)
	_speaker.add_theme_color_override("font_color", Color("e8c170"))
	_panel.add_child(_speaker)
	_text = Label.new()
	_text.position = Vector2(10, 22)
	_text.size = Vector2(588, 40)
	_text.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	_panel.add_child(_text)
	_choices = Label.new()
	_choices.position = Vector2(10, 22)
	_panel.add_child(_choices)
	hide()


func is_playing() -> bool:
	return visible


func play(event: Dictionary) -> void:
	_runner.start(event, Game.state)
	show()
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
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
		else:
			return
	elif event.is_action_pressed("ui_accept"):
		_runner.advance()
	else:
		return
	get_viewport().set_input_as_handled()
	_refresh()


func _refresh() -> void:
	if _runner.is_finished():
		hide()
		finished.emit(_runner.battle_requested)
		return
	var step := _runner.current_step()
	if step.has("say"):
		_speaker.text = Game.speaker_name(step["say"])
		_text.text = step["text"]
		_text.show()
		_choices.hide()
		_choice_index = 0
	else:
		_speaker.text = ""
		_text.hide()
		var lines: Array[String] = []
		var options := _runner.visible_options()
		for i in options.size():
			var marker := "▶ " if i == _choice_index else "　 "
			lines.append(marker + str(options[i]["text"]))
		_choices.text = "\n".join(lines)
		_choices.show()
