extends RefCounted

const Validator := preload("res://src/events/event_validator.gd")
const Runner := preload("res://src/events/event_runner.gd")
const Library := preload("res://src/events/event_library.gd")
const State := preload("res://src/core/game_state.gd")


func _sample() -> Dictionary:
	return {
		"id": "sample",
		"trigger": {"type": "talk", "npc": "a"},
		"steps": [
			{"say": "a", "text": "一"},
			{"choice": [{"text": "左", "goto": "left"}, {"text": "右", "goto": "right"}]},
			{"label": "left"},
			{"set_flag": "went_left", "value": true},
			{"goto": "done"},
			{"label": "right"},
			{"say": "a", "text": "右邊"},
			{"label": "done"},
		],
	}


func test_valid_event_has_no_errors() -> String:
	var errors := Validator.validate(_sample())
	if not errors.is_empty():
		return "不該有錯誤：%s" % [errors]
	return ""


func test_missing_label_is_reported() -> String:
	var event := _sample()
	event["steps"].append({"goto": "nowhere"})
	var errors := Validator.validate(event)
	if errors.size() != 1 or not errors[0].contains("nowhere"):
		return "應回報找不到標籤 nowhere，實際：%s" % [errors]
	return ""


func test_step_with_two_actions_is_reported() -> String:
	var event := _sample()
	event["steps"].append({"say": "a", "text": "x", "goto": "done"})
	if Validator.validate(event).is_empty():
		return "一步有兩個動作應該要報錯"
	return ""


func test_bad_trigger_is_reported() -> String:
	var event := _sample()
	event["trigger"] = {"type": "talk"}
	if Validator.validate(event).is_empty():
		return "talk 觸發缺 npc 應該要報錯"
	return ""


func test_runner_follows_choice_and_sets_flag() -> String:
	var state := State.new()
	var runner := Runner.new()
	runner.start(_sample(), state)
	if runner.current_step().get("text") != "一":
		return "第一步應該是台詞「一」"
	runner.advance()
	if not runner.current_step().has("choice"):
		return "第二步應該是選項"
	runner.choose(0)
	if not runner.is_finished():
		return "選左之後應該跑完自動步驟並結束"
	if state.get_flag("went_left") != true:
		return "選左應該設定旗標 went_left"
	return ""


func test_runner_other_branch_skips_flag() -> String:
	var state := State.new()
	var runner := Runner.new()
	runner.start(_sample(), state)
	runner.advance()
	runner.choose(1)
	if runner.current_step().get("text") != "右邊":
		return "選右應該看到「右邊」"
	runner.advance()
	if not runner.is_finished() or state.get_flag("went_left") != false:
		return "選右應該結束且不設旗標"
	return ""


func test_runner_stops_at_battle() -> String:
	var runner := Runner.new()
	runner.start({"steps": [{"start_battle": "raid"}, {"say": "a", "text": "不該到這"}]}, State.new())
	if not runner.is_finished() or runner.battle_requested != "raid":
		return "遇到 start_battle 應該結束並記下戰鬥 id"
	return ""


func test_runner_survives_goto_loop() -> String:
	var runner := Runner.new()
	runner.start({"steps": [{"label": "a"}, {"goto": "a"}]}, State.new())
	if not runner.is_finished():
		return "goto 無窮迴圈應該被擋下並結束"
	return ""


func test_conditions_compare_flags() -> String:
	var state := State.new()
	var event := {"conditions": [{"flag": "woke_up", "equals": false}]}
	if not Library.conditions_met(event, state):
		return "沒設過的旗標應該當作 false"
	state.set_flag("woke_up", true)
	if Library.conditions_met(event, state):
		return "旗標變 true 後條件不該成立"
	state.set_flag("coins", 3.0)
	if not Library.conditions_met({"conditions": [{"flag": "coins", "equals": 3}]}, state):
		return "數字旗標應該能比較"
	return ""


func test_find_event_prefers_priority() -> String:
	var low := {"id": "a_low", "trigger": {"type": "talk", "npc": "x"}}
	var high := {"id": "b_high", "priority": 10, "trigger": {"type": "talk", "npc": "x"}}
	var events := [low, high]
	events.sort_custom(Library._goes_before)
	var found := Library.find_event(events, "talk", "x", State.new())
	if found.get("id") != "b_high":
		return "priority 高的事件應該先被選中"
	return ""


func test_real_event_files_are_valid() -> String:
	var loaded := Library.load_dir("res://data/events")
	if not loaded["errors"].is_empty():
		return "data/events 有格式錯誤：%s" % [loaded["errors"]]
	if loaded["events"].is_empty():
		return "data/events 應該至少有一個事件"
	return ""


func _gated_choice_event() -> Dictionary:
	return {
		"id": "gated",
		"trigger": {"type": "talk", "npc": "a"},
		"steps": [
			{"choice": [
				{"text": "一般", "goto": "plain"},
				{"text": "知道內情才有", "goto": "secret", "conditions": [{"flag": "knows", "equals": true}]},
			]},
			{"label": "secret"},
			{"set_flag": "told", "value": true},
			{"label": "plain"},
		],
	}


func test_hidden_option_is_not_shown_or_chosen() -> String:
	var state := State.new()
	var runner := Runner.new()
	runner.start(_gated_choice_event(), state)
	if runner.visible_options().size() != 1:
		return "條件不成立時應只看得到 1 個選項"
	runner.choose(1)  # 看不到的選項不能選
	if runner.is_finished():
		return "選了看不到的選項，事件不該往下走"
	runner.choose(0)
	if not runner.is_finished() or state.get_flag("told"):
		return "選一般選項應該直接結束且不設 told"
	return ""


func test_shown_option_can_be_chosen() -> String:
	var state := State.new()
	state.set_flag("knows", true)
	var runner := Runner.new()
	runner.start(_gated_choice_event(), state)
	if runner.visible_options().size() != 2:
		return "條件成立時應看得到 2 個選項"
	runner.choose(1)
	if not state.get_flag("told"):
		return "選了第二個選項應該設 told"
	return ""


func test_choice_with_only_gated_options_is_reported() -> String:
	var event := _gated_choice_event()
	event["steps"][0]["choice"].pop_front()
	if Validator.validate(event).is_empty():
		return "選項全部帶條件應該要報錯"
	return ""


func test_conditions_compare_text_against_unset_flag() -> String:
	var event := {"conditions": [{"flag": "branch", "equals": "truth"}]}
	var state := State.new()
	if Library.conditions_met(event, state):
		return "沒設過的旗標不該等於文字"
	state.set_flag("branch", "hide")
	if Library.conditions_met(event, state):
		return "hide 不該等於 truth"
	state.set_flag("branch", "truth")
	if not Library.conditions_met(event, state):
		return "truth 應該成立"
	return ""
