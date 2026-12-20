extends SceneTree
## 把 story/ 裡的劇本（.txt）轉成 data/events/ 的事件 JSON（ADR 0011）。
## 在 repo 根目錄執行：
##   godot --headless --path . -s res://tools/story/story_to_json.gd
## 有錯就列出「哪個檔第幾行」並且不寫任何檔；全部沒問題才寫。

const Parser := preload("res://src/story/story_parser.gd")
const Validator := preload("res://src/events/event_validator.gd")
const STORY_DIR := "res://story"
const EVENTS_DIR := "res://data/events"
const SPEAKERS_PATH := "res://data/speakers.json"


func _initialize() -> void:
	var result := convert_dir(STORY_DIR, _speakers())
	for error: String in result["errors"]:
		printerr(error)
	if not result["errors"].is_empty():
		printerr("有 %d 個錯誤，沒有寫任何檔案。" % result["errors"].size())
		quit(1)
		return
	var written: Dictionary = {}
	for event: Dictionary in result["events"]:
		var path := EVENTS_DIR.path_join(event["id"] + ".json")
		var file := FileAccess.open(path, FileAccess.WRITE)
		file.store_string(JSON.stringify(_ordered(event), "\t", false) + "\n")
		written[event["id"] + ".json"] = true
	print("寫好 %d 個事件到 %s" % [written.size(), EVENTS_DIR])
	if not result["notes"].is_empty():
		print("還沒做成指令的演出 %d 行（遊戲會跳過，不算錯）：" % result["notes"].size())
		for note: String in result["notes"]:
			print("  " + note)
	for name: String in DirAccess.get_files_at(EVENTS_DIR):
		if name.get_extension() == "json" and not written.has(name):
			print("提醒：%s 不是劇本產生的（劇本裡沒有這個事件 id）。如果事件改名了，舊檔要自己刪。" % name)
	quit(0)


## 讀整個資料夾的劇本，回傳 {"events", "errors", "notes"}；也檢查格式和 id 重複。測試會直接用這個函式。
static func convert_dir(dir_path: String, speakers: Dictionary) -> Dictionary:
	var events: Array = []
	var errors: Array[String] = []
	var notes: Array[String] = []
	var seen: Dictionary = {}
	var files := Array(DirAccess.get_files_at(dir_path))
	files.sort()
	for file_name: String in files:
		if file_name.get_extension() != "txt":
			continue
		var path := dir_path.path_join(file_name)
		var parsed := Parser.parse(FileAccess.get_file_as_string(path), speakers, file_name)
		errors.append_array(parsed["errors"])
		notes.append_array(parsed["notes"])
		for event: Dictionary in parsed["events"]:
			for problem in Validator.validate(event):
				errors.append("%s：%s" % [file_name, problem])
			if seen.has(event["id"]):
				errors.append("%s：事件 id %s 和 %s 重複" % [file_name, event["id"], seen[event["id"]]])
			seen[event["id"]] = file_name
			events.append(event)
	return {"events": events, "errors": errors, "notes": notes}


## 欄位依 id、trigger、priority、conditions、steps 排，檔案比較好讀；整數的 priority 寫成整數。
static func _ordered(event: Dictionary) -> Dictionary:
	var out := {"id": event["id"], "trigger": event["trigger"]}
	if event.has("priority"):
		var priority: float = event["priority"]
		out["priority"] = int(priority) if priority == floorf(priority) else priority
	if event.has("conditions"):
		out["conditions"] = event["conditions"]
	out["steps"] = event["steps"]
	return out


static func _speakers() -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SPEAKERS_PATH))
	return parsed if parsed is Dictionary else {}
