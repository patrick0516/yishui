extends RefCounted
## 漁港開場設計書 3.10 要的劇本寫法（ADR 0015）：表情、演出、單句條件、調查／回到本體／戰鬥勝利觸發。

const Parser := preload("res://src/story/story_parser.gd")
const Validator := preload("res://src/events/event_validator.gd")
const Runner := preload("res://src/events/event_runner.gd")
const Library := preload("res://src/events/event_library.gd")
const State := preload("res://src/core/game_state.gd")
const Art := preload("res://src/art/art_library.gd")
const SPEAKERS := {"narrator": "", "hero": "你", "fisher_wife": "阿蘭嫂", "lookout": "小六", "unknown": "？？？"}


func _parse_one(text: String) -> Variant:
	var result := Parser.parse(text, SPEAKERS)
	if not result["errors"].is_empty():
		return "不該有錯：%s" % [result["errors"]]
	if result["events"].size() != 1:
		return "應該剛好一個事件"
	var problems := Validator.validate(JSON.parse_string(JSON.stringify(result["events"][0])))
	if not problems.is_empty():
		return "檢查不過：%s" % [problems]
	return result["events"][0]


func test_new_triggers() -> String:
	var cases := {
		"觸發：調查 stove_zheng": {"type": "inspect", "object": "stove_zheng"},
		"觸發：回到本體": {"type": "return_body"},
		"觸發：戰鬥勝利 harbor_raid": {"type": "battle_won", "battle": "harbor_raid"},
		"觸發：進入 house_zheng": {"type": "enter_area", "area": "house_zheng"},
	}
	for header: String in cases:
		var event: Variant = _parse_one("# 事件 t\n%s\n旁白：嗯。\n" % header)
		if event is String:
			return "%s：%s" % [header, event]
		if event["trigger"] != cases[header]:
			return "%s 轉成 %s" % [header, event["trigger"]]
	return ""


func test_find_event_by_new_triggers() -> String:
	var state := State.new()
	var events := [
		{"id": "a", "trigger": {"type": "inspect", "object": "stove"}, "steps": [{"end": true}]},
		{"id": "b", "trigger": {"type": "return_body"}, "steps": [{"end": true}]},
		{"id": "c", "trigger": {"type": "battle_won", "battle": "harbor_raid"}, "steps": [{"end": true}]},
	]
	if Library.find_event(events, "inspect", "stove", state).get("id") != "a":
		return "找不到調查事件"
	if not Library.find_event(events, "inspect", "bed", state).is_empty():
		return "調查別的物件不該找到"
	if Library.find_event(events, "return_body", "", state).get("id") != "b":
		return "找不到回到本體事件"
	if Library.find_event(events, "battle_won", "harbor_raid", state).get("id") != "c":
		return "找不到戰鬥勝利事件"
	return ""


func test_expression_and_direction_steps() -> String:
	var event: Variant = _parse_one("""# 事件 t
觸發：調查 shrine_zheng
表情：阿蘭嫂＝笑
演出：黑畫面 2秒
演出：插圖 dream_market_01
演出：時段 黃昏
演出：出現 小六 12,5
演出：面向 小六 左
演出：鏡頭推近燈火，配心跳
阿蘭嫂：嗯。
""")
	if event is String:
		return event
	var expected := [
		{"expression": "fisher_wife", "face": "笑"},
		{"direct": "black", "seconds": 2.0},
		{"direct": "cg", "id": "dream_market_01"},
		{"direct": "time", "value": "dusk"},
		{"direct": "appear", "actor": "lookout", "cell": [12, 5]},
		{"direct": "face", "actor": "lookout", "facing": "left"},
		{"direct": "note", "text": "鏡頭推近燈火，配心跳"},
	]
	for i in expected.size():
		if JSON.stringify(event["steps"][i]) != JSON.stringify(expected[i]):
			return "第 %d 步是 %s，應該是 %s" % [i + 1, event["steps"][i], expected[i]]
	return ""


func test_unknown_direction_is_a_note_not_an_error() -> String:
	var result := Parser.parse("# 事件 t\n觸發：進入 harbor\n演出：她轉身去刷鍋\n旁白：嗯。\n", SPEAKERS)
	if not result["errors"].is_empty():
		return "備註不該算錯：%s" % [result["errors"]]
	if result["notes"].size() != 1 or not (result["notes"][0] as String).contains("她轉身去刷鍋"):
		return "備註要列出來：%s" % [result["notes"]]
	return ""


func test_bad_directions_are_errors() -> String:
	for line in ["演出：時段 中午", "演出：出現 路人甲 1,1", "演出：走到 小六 東邊", "演出：淡黑 很久", "表情：阿蘭嫂", "演出：面向 小六 斜"]:
		var result := Parser.parse("# 事件 t\n觸發：進入 harbor\n%s\n" % line, SPEAKERS)
		if result["errors"].is_empty():
			return "「%s」應該報錯" % line
	return ""


func test_conditional_line() -> String:
	var event: Variant = _parse_one("""# 事件 t
觸發：進入 harbor
阿蘭嫂：去吧，自己當心。 ｜ 若 asked_identity = 是
阿蘭嫂：去吧。 | 若 asked_identity = 否
跳到 x ｜ 若 branch = hide
旁白：沒跳。
【x】
旁白：完。
""")
	if event is String:
		return event
	var state := State.new()
	var runner := Runner.new()
	runner.start(event, state)
	if runner.current_step().get("text") != "去吧。":
		return "沒取名時應該跳過第一句，現在是 %s" % [runner.current_step()]
	runner.advance()
	if runner.current_step().get("text") != "沒跳。":
		return "branch 沒設不該跳，現在是 %s" % [runner.current_step()]
	state.set_flag("asked_identity", true)
	state.set_flag("branch", "hide")
	runner.start(event, state)
	if runner.current_step().get("text") != "去吧，自己當心。":
		return "取名後第一句要出現"
	runner.advance()
	if runner.current_step().get("text") != "完。":
		return "條件成立應該跳到 x，現在是 %s" % [runner.current_step()]
	return ""


func test_runner_keeps_faces_and_stops_at_directions() -> String:
	var event: Variant = _parse_one("""# 事件 t
觸發：進入 harbor
表情：阿蘭嫂＝擔心
演出：她看著你
演出：淡黑 0.5
阿蘭嫂：嗯。
演出：時段 夜
""")
	if event is String:
		return event
	var state := State.new()
	var runner := Runner.new()
	runner.start(event, state)
	if runner.face_of("fisher_wife") != "擔心":
		return "表情要記下來"
	if runner.current_step().get("direct") != "fade":
		return "備註要跳過、停在淡黑，現在是 %s" % [runner.current_step()]
	runner.advance()
	if not runner.current_step().has("say"):
		return "淡黑做完要到台詞"
	runner.advance()
	if runner.current_step().get("direct") != "time" or state.get_flag("time_of_day") != "night":
		return "時段要停下給畫面做，也要記進旗標"
	runner.advance()
	if not runner.is_finished():
		return "應該結束"
	runner.start(event, state)
	if runner.faces.size() != 1:
		return "重新開始時表情要重設"
	return ""


func test_format_round_trip_with_new_steps() -> String:
	var text := """# 事件 t
觸發：戰鬥勝利 harbor_raid
條件：bandaged = 否

表情：你＝痛苦
演出：白閃 0.25
演出：插圖 lamp_burning 3
演出：字卡 清晏二十一年秋。
演出：提示 獲得「斷繩」
演出：走到 小六 3,4
演出：離開 小六
演出：時段 第二天清晨
演出：音效 whistle
演出：收插圖
演出：船慢慢靠岸
？？？：坐穩了。 ｜ 若 prologue_seen = 否
結束
"""
	var first := Parser.parse(text, SPEAKERS)
	if not first["errors"].is_empty():
		return "不該有錯：%s" % [first["errors"]]
	var again := Parser.parse(Parser.format(first["events"][0], SPEAKERS), SPEAKERS)
	if not again["errors"].is_empty():
		return "轉回劇本再轉有錯：%s" % [again["errors"]]
	if JSON.stringify(first["events"][0]) != JSON.stringify(again["events"][0]):
		return "轉回劇本再轉不一樣：\n%s\n%s" % [first["events"][0], again["events"][0]]
	return ""


func test_validator_checks_direction_fields() -> String:
	var event := {"id": "t", "trigger": {"type": "return_body"}, "steps": [{"direct": "walk", "actor": "a"}]}
	if Validator.validate(event).is_empty():
		return "走到少了 cell 要報錯"
	event["steps"] = [{"direct": "dance"}]
	if Validator.validate(event).is_empty():
		return "不認得的演出要報錯"
	event["steps"] = [{"label": "x", "conditions": []}]
	if Validator.validate(event).is_empty():
		return "標籤不能帶條件"
	return ""


func test_bust_falls_back_from_face() -> String:
	if Art.expression_suffix("強忍") != "holding_back":
		return "表情名要對到檔名後綴"
	if Art.expression_suffix("沒這個表情") != "沒這個表情":
		return "表上沒有的照原樣"
	# 用一個一定沒有圖的表情驗證退回；痛苦現在有圖（busts/hero_pain.png），要拿到那張而不是預設的
	if Art.bust("hero", "沒這個表情") != Art.bust("hero"):
		return "沒有表情圖時要退回預設立繪"
	if ResourceLoader.exists("res://assets/busts/hero_pain.png") and Art.bust("hero", "痛苦") == Art.bust("hero"):
		return "有 hero_pain.png 時，痛苦要用那張"
	return ""


func test_battle_won_is_saved() -> String:
	var state := State.new()
	state.last_battle_won = "harbor_raid"
	var back: State = State.from_dict(JSON.parse_string(JSON.stringify(state.to_dict())))
	if back.last_battle_won != "harbor_raid":
		return "剛打贏哪一場要存進存檔"
	return ""


## ADR 0018：鏡頭、慢動作、動作、遠景、音效字幕。
func test_staging_directions() -> String:
	var ev: Variant = _parse_one("""# 事件 t
觸發：進入 harbor
演出：鏡頭 推近 小六 1.5
演出：鏡頭 平移 插圖 1,0 6
演出：鏡頭 平移 -2,0 2
演出：鏡頭 回來
演出：慢動作 0.6 0.4
演出：動作 阿蘭嫂 丟 你
演出：動作 你 接
演出：遠景 act4_birds 2 海鳥散開
演出：音效 horn 海面傳來號角
""")
	if ev is String:
		return ev
	var s: Array = ev["steps"]
	if s[0]["mode"] != "push" or s[0]["actor"] != "lookout" or not is_equal_approx(s[0]["seconds"], 1.5):
		return "推近小六 1.5 秒：%s" % s[0]
	if s[1]["on"] != "cg" or not is_equal_approx(s[1]["seconds"], 6.0):
		return "插圖平移 6 秒：%s" % s[1]
	if s[2]["cell"] != [-2, 0]:
		return "平移 -2,0：%s" % s[2]
	if s[4]["direct"] != "slowmo" or not is_equal_approx(s[4]["scale"], 0.4):
		return "慢動作倍率 0.4：%s" % s[4]
	if s[5]["action"] != "throw" or s[5]["target"] != "hero":
		return "阿蘭嫂丟給你：%s" % s[5]
	if s[7]["id"] != "act4_birds" or s[7]["caption"] != "海鳥散開":
		return "遠景的替代字：%s" % s[7]
	if s[8]["caption"] != "海面傳來號角":
		return "音效字幕：%s" % s[8]
	var again := Parser.parse(Parser.format(ev, SPEAKERS), SPEAKERS)
	if JSON.stringify(again["events"][0]) != JSON.stringify(ev):
		return "轉回劇本再轉不一樣：%s" % [again["events"][0]]
	for line in ["演出：動作 小六 翻筋斗", "演出：動作 路人 丟", "演出：鏡頭 旋轉", "演出：動作 小六 丟 路人"]:
		if Parser.parse("# 事件 t\n觸發：進入 harbor\n%s\n" % line, SPEAKERS)["errors"].is_empty():
			return "「%s」應該報錯" % line
	return ""


## 劇本裡已經沒有遊戲做不出來的演出備註（38 行都換成指令或替代畫面）。
func test_no_direction_notes_left() -> String:
	var speakers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/speakers.json"))
	for file_name: String in DirAccess.get_files_at("res://story"):
		if not file_name.ends_with(".txt"):
			continue
		var result := Parser.parse(FileAccess.get_file_as_string("res://story/" + file_name), speakers, file_name)
		if not result["notes"].is_empty():
			return "%s 還有備註：%s" % [file_name, result["notes"]]
	return ""
