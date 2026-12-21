extends RefCounted
## 讀取 data/events 裡的事件 JSON 檔，並依觸發方式找出該執行的事件（ADR 0004）。

const Validator := preload("res://src/events/event_validator.gd")
const State := preload("res://src/core/game_state.gd")


## 讀取資料夾裡所有 .json 檔。每個檔案放一個事件。
## 回傳 {"events": 通過檢查的事件陣列, "errors": 錯誤訊息陣列}。
static func load_dir(dir_path: String) -> Dictionary:
	var events: Array = []
	var errors: Array[String] = []
	var dir := DirAccess.open(dir_path)
	if dir == null:
		errors.append("打不開事件資料夾：%s" % dir_path)
		return {"events": events, "errors": errors}
	var files := Array(dir.get_files())
	files.sort()
	var seen_ids: Dictionary = {}
	for file_name: String in files:
		if file_name.get_extension() != "json":
			continue
		var path := dir_path.path_join(file_name)
		var json := JSON.new()
		if json.parse(FileAccess.get_file_as_string(path)) != OK:
			errors.append("%s 第 %d 行 JSON 格式錯誤：%s" % [path, json.get_error_line(), json.get_error_message()])
			continue
		var problems := Validator.validate(json.data)
		if not problems.is_empty():
			for problem in problems:
				errors.append("%s：%s" % [path, problem])
			continue
		if seen_ids.has(json.data["id"]):
			errors.append("%s：事件 id %s 重複" % [path, json.data["id"]])
			continue
		seen_ids[json.data["id"]] = true
		events.append(json.data)
	events.sort_custom(_goes_before)
	return {"events": events, "errors": errors}


## priority 大的先比對；同 priority 依 id 字母順序，讓結果固定。
static func _goes_before(a: Dictionary, b: Dictionary) -> bool:
	var pa: float = a.get("priority", 0)
	var pb: float = b.get("priority", 0)
	if pa != pb:
		return pa > pb
	return a["id"] < b["id"]


## 條件全部成立才回傳 true。沒設過的旗標當作 false。
static func conditions_met(event: Dictionary, state: State) -> bool:
	return conditions_hold(event.get("conditions", []), state)


## 一組條件（事件的 conditions 或選項的 conditions）是否全部成立。
static func conditions_hold(conditions: Array, state: State) -> bool:
	for condition: Dictionary in conditions:
		if condition.has("op"):
			if not _compare(state.get_flag(condition["flag"], 0 if condition["value"] is float or condition["value"] is int else false), condition["op"], condition["value"]):
				return false
		elif not _same(state.get_flag(condition["flag"]), condition["equals"]):
			return false
	return true


## 有運算子的條件（ADR 0019）。數字比大小；不是數字時只支援 !=。
static func _compare(a: Variant, op: String, b: Variant) -> bool:
	if op == "!=":
		return not _same(a, b)
	if not ((a is int or a is float) and (b is int or b is float)):
		return false
	match op:
		">=": return a >= b
		"<=": return a <= b
		">": return a > b
		"<": return a < b
	return false


## 旗標可能是布林、文字或數字；型別不同就當作不相等（GDScript 直接比會報錯）。
static func _same(a: Variant, b: Variant) -> bool:
	if (a is int or a is float) and (b is int or b is float):
		return a == b
	return typeof(a) == typeof(b) and a == b


## 依觸發方式找第一個條件成立的事件（priority 大的優先）。找不到回傳空的 Dictionary。
## trigger_type 見 Validator.TRIGGER_KEYS，key 是區域、NPC、物件或戰鬥 id（回到本體不用 key）。
static func find_event(events: Array, trigger_type: String, key: String, state: State) -> Dictionary:
	var key_field: String = Validator.TRIGGER_KEYS.get(trigger_type, "")
	for event: Dictionary in events:
		var trigger: Dictionary = event["trigger"]
		if trigger["type"] != trigger_type:
			continue
		if (key_field.is_empty() or trigger[key_field] == key) and conditions_met(event, state):
			return event
	return {}
