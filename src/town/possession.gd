extends RefCounted
## 奪舍（最小版，ADR 0006）：主角把意識附到動物身上，改操控牠。
## 附身只能走固定步數；自己解除沒有代價，步數用完會被彈回本體並扣氣血。
## 只管規則，不管畫面。

const State := preload("res://src/core/game_state.gd")

const MAX_STEPS := 20  ## 一次附身最多走幾步
const OVERRUN_HP_COST := 6  ## 步數用完被彈回時扣的氣血
const MIN_HP_AFTER_COST := 1  ## 奪舍的反噬不會讓主角死掉

var active := false
var steps_left := 0


func start(state: State) -> void:
	active = true
	steps_left = MAX_STEPS
	state.set_flag("possessing", true)


## 附身中走了一步。回傳 true 代表步數用完、被強制彈回（已扣氣血）。
func take_step(state: State) -> bool:
	if not active:
		return false
	steps_left -= 1
	if steps_left > 0:
		return false
	_end(state)
	state.hero_hp = maxi(MIN_HP_AFTER_COST, state.hero_hp - OVERRUN_HP_COST)
	return true


## 自己解除附身，沒有代價。
func release(state: State) -> void:
	if active:
		_end(state)


func _end(state: State) -> void:
	active = false
	steps_left = 0
	state.set_flag("possessing", false)
