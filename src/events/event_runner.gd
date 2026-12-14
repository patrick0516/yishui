extends RefCounted
## 一步一步執行一個事件（ADR 0004）。只管邏輯，不管畫面：
## 畫面向它要「現在要顯示的步驟」，玩家按鍵或選擇後再呼叫 advance() / choose()。
##
## 需要玩家看見的步驟：say（一句台詞）、choice（選項）。
## 自動執行的步驟：set_flag、goto、label（只是標記）、end。
## start_battle 會讓事件停下並記住要開哪場戰鬥，由場景負責切換。

const State := preload("res://src/core/game_state.gd")
const Library := preload("res://src/events/event_library.gd")
const MAX_AUTO_STEPS := 1000  # 防止 goto 互跳造成無窮迴圈

var battle_requested := ""

var _steps: Array = []
var _labels: Dictionary = {}  # 標籤 -> 步驟索引
var _index := 0
var _state: State
var _finished := true


func start(event: Dictionary, state: State) -> void:
	_steps = event.get("steps", [])
	_state = state
	_labels.clear()
	for i in _steps.size():
		if _steps[i].has("label"):
			_labels[_steps[i]["label"]] = i
	_index = 0
	_finished = false
	battle_requested = ""
	_run_automatic_steps()


func is_finished() -> bool:
	return _finished


## 目前要顯示的步驟（say 或 choice）；事件結束時回傳空的 Dictionary。
func current_step() -> Dictionary:
	if _finished:
		return {}
	return _steps[_index]


## 看完一句台詞，往下走。
func advance() -> void:
	if _finished or not _steps[_index].has("say"):
		return
	_index += 1
	_run_automatic_steps()


## 目前選項中玩家看得到的那些（帶 conditions 的選項，條件不成立就藏起來）。
func visible_options() -> Array:
	if _finished or not _steps[_index].has("choice"):
		return []
	return _steps[_index]["choice"].filter(
			func(option: Dictionary) -> bool: return Library.conditions_hold(option.get("conditions", []), _state))


## 選看得到的第 option_index 個選項（從 0 開始），跳到它的標籤。
func choose(option_index: int) -> void:
	if _finished or not _steps[_index].has("choice"):
		return
	var options := visible_options()
	if option_index < 0 or option_index >= options.size():
		return
	_index = _labels[options[option_index]["goto"]]
	_run_automatic_steps()


func _run_automatic_steps() -> void:
	for _guard in MAX_AUTO_STEPS:
		if _index >= _steps.size():
			_finished = true
			return
		var step: Dictionary = _steps[_index]
		if step.has("say") or step.has("choice"):
			return
		if step.has("set_flag"):
			_state.set_flag(step["set_flag"], step["value"])
			_index += 1
		elif step.has("goto"):
			_index = _labels[step["goto"]]
		elif step.has("label"):
			_index += 1
		elif step.has("start_battle"):
			battle_requested = step["start_battle"]
			_finished = true
			return
		elif step.has("end"):
			_finished = true
			return
		else:
			_index += 1
	push_error("事件自動步驟超過 %d 步，可能有 goto 無窮迴圈" % MAX_AUTO_STEPS)
	_finished = true
