extends RefCounted
## 劇本格式轉事件（ADR 0011）。

const Parser := preload("res://src/story/story_parser.gd")
const Converter := preload("res://tools/story/story_to_json.gd")
const Library := preload("res://src/events/event_library.gd")
const SPEAKERS := {"narrator": "", "hero": "你", "fisher_wife": "阿蘭嫂", "lookout": "小六"}


func _normal(value: Variant) -> Variant:
	return JSON.parse_string(JSON.stringify(value))


func test_basic_event() -> String:
	var text := """
// 註解不算
# 事件 demo
觸發：對話 小六
條件：woke_up = 是，branch = hide
優先：5

旁白：海風很大。
阿蘭嫂：你醒了？
選項：
- 我是誰？ -> who
- 說出秘密 -> tell ｜ 若 overheard = 是
【who】
你：……
設定 woke_up = 是
設定 count = 3
跳到 end
【tell】
開戰 raid
【end】
結束
"""
	var result := Parser.parse(text, SPEAKERS)
	if not result["errors"].is_empty():
		return "不該有錯：%s" % [result["errors"]]
	var expected := {
		"id": "demo",
		"trigger": {"type": "talk", "npc": "lookout"},
		"conditions": [{"flag": "woke_up", "equals": true}, {"flag": "branch", "equals": "hide"}],
		"priority": 5,
		"steps": [
			{"say": "narrator", "text": "海風很大。"},
			{"say": "fisher_wife", "text": "你醒了？"},
			{"choice": [
				{"text": "我是誰？", "goto": "who"},
				{"text": "說出秘密", "goto": "tell", "conditions": [{"flag": "overheard", "equals": true}]},
			]},
			{"label": "who"},
			{"say": "hero", "text": "……"},
			{"set_flag": "woke_up", "value": true},
			{"set_flag": "count", "value": 3},
			{"goto": "end"},
			{"label": "tell"},
			{"start_battle": "raid"},
			{"label": "end"},
			{"end": true},
		],
	}
	if _normal(result["events"][0]) != _normal(expected):
		return "轉出來不對：%s" % JSON.stringify(result["events"][0])
	return ""


func test_errors_name_the_line() -> String:
	var result := Parser.parse("# 事件 x\n觸發：對話 小六\n路人：你好\n亂寫一通\n", SPEAKERS, "測試.txt")
	var errors: Array = result["errors"]
	if errors.size() != 3 or not "沒有任何步驟" in errors[2]:
		return "應該有三個錯（兩行看不懂、事件沒有步驟），拿到 %s" % [errors]
	if not errors[0].begins_with("測試.txt 第 3 行") or not "路人" in errors[0]:
		return "不認得的說話者要指出第幾行：%s" % errors[0]
	if not errors[1].begins_with("測試.txt 第 4 行"):
		return "看不懂的行要指出第幾行：%s" % errors[1]
	return ""


func test_values() -> String:
	if Parser.value_of("是") != true or Parser.value_of("否") != false:
		return "是／否要變成真假"
	if Parser.value_of("\"是\"") != "是" or Parser.value_of("「否」") != "否":
		return "加引號要當文字"
	if Parser.value_of("12") != 12.0 or Parser.value_of("hide") != "hide":
		return "數字和文字不對"
	return ""


## 劇本是劇情的正本：story/ 轉出來的內容要和 data/events/ 一模一樣，免得改了劇本忘了轉。
func test_story_files_match_event_json() -> String:
	var speakers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/speakers.json"))
	var converted := Converter.convert_dir("res://story", speakers)
	if not converted["errors"].is_empty():
		return "劇本有錯：%s" % [converted["errors"]]
	var loaded := Library.load_dir("res://data/events")
	var by_id: Dictionary = {}
	for event: Dictionary in loaded["events"]:
		by_id[event["id"]] = event
	if converted["events"].size() != by_id.size():
		return "劇本有 %d 個事件，data/events 有 %d 個" % [converted["events"].size(), by_id.size()]
	for event: Dictionary in converted["events"]:
		if not by_id.has(event["id"]):
			return "data/events 少了 %s，請執行 tools/story/story_to_json.gd" % event["id"]
		if _normal(event) != _normal(by_id[event["id"]]):
			return "%s 的劇本和 JSON 不一樣，請執行 tools/story/story_to_json.gd" % event["id"]
	return ""


func test_format_then_parse_gives_same_event() -> String:
	var speakers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/speakers.json"))
	for event: Dictionary in Library.load_dir("res://data/events")["events"]:
		var back := Parser.parse(Parser.format(event, speakers), speakers)
		if not back["errors"].is_empty() or _normal(back["events"][0]) != _normal(event):
			return "%s 轉成劇本再轉回來不一樣" % event["id"]
	return ""
