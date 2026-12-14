extends RefCounted

const Possession := preload("res://src/town/possession.gd")
const State := preload("res://src/core/game_state.gd")


func test_start_sets_steps_and_flag() -> String:
	var state := State.new()
	var p := Possession.new()
	p.start(state)
	if not p.active or p.steps_left != Possession.MAX_STEPS:
		return "開始附身應有 %d 步" % Possession.MAX_STEPS
	if state.get_flag("possessing") != true:
		return "附身中應設定旗標 possessing"
	return ""


func test_release_is_free() -> String:
	var state := State.new()
	var p := Possession.new()
	p.start(state)
	p.take_step(state)
	p.release(state)
	if p.active or state.get_flag("possessing") != false:
		return "解除後應結束附身並清旗標"
	if state.hero_hp != state.hero_max_hp:
		return "自己解除不該扣氣血"
	return ""


func test_overrun_costs_hp() -> String:
	var state := State.new()
	var p := Possession.new()
	p.start(state)
	for i in Possession.MAX_STEPS - 1:
		if p.take_step(state):
			return "第 %d 步就被彈回，太早了" % (i + 1)
	if not p.take_step(state):
		return "走滿步數應該被彈回"
	if p.active or state.get_flag("possessing") != false:
		return "被彈回後應結束附身"
	if state.hero_hp != state.hero_max_hp - Possession.OVERRUN_HP_COST:
		return "被彈回應扣 %d 點氣血" % Possession.OVERRUN_HP_COST
	return ""


func test_overrun_never_kills() -> String:
	var state := State.new()
	state.hero_hp = 2
	var p := Possession.new()
	p.start(state)
	for i in Possession.MAX_STEPS:
		p.take_step(state)
	if state.hero_hp != Possession.MIN_HP_AFTER_COST:
		return "反噬最多扣到剩 1 點"
	return ""


func test_steps_ignored_when_not_possessing() -> String:
	var state := State.new()
	var p := Possession.new()
	if p.take_step(state) or state.hero_hp != state.hero_max_hp:
		return "沒附身時走路不該有任何效果"
	return ""
