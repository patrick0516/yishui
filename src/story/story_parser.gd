extends RefCounted
## 劇本格式（定案第 14 題、ADR 0011）：把像寫劇本一樣的文字轉成劇情事件（ADR 0004 的 JSON 結構）。
## 只做轉換和報錯，不管畫面。格式說明在 story/README.md。
##
## 一個檔案可以有好幾個事件，每個事件從「# 事件 <id>」開始：
##   # 事件 harbor_wake_up
##   觸發：進入 harbor          （或「觸發：對話 陳老漢」，可以寫名字或 id）
##   條件：woke_up = 否          （好幾個用逗號隔開）
##   優先：10                    （可省略）
##   旁白：鹹腥的海風……          （說話者：台詞）
##   選項：
##   - 我是誰？ -> ask_identity
##   - 告訴他 -> tell ｜ 若 overheard_stranger = 是
##   【ask_identity】             （標籤）
##   設定 woke_up = 是 ／ 跳到 after ／ 開戰 harbor_raid ／ 結束
## 「//」開頭是註解。值寫「是／否」是真假，寫數字是數字，其他是文字；要文字「是」就加引號 "是"。

const NARRATOR := "旁白"
const EVENT_HEADER := "# 事件"


## speakers 是 data/speakers.json 的內容（id -> 顯示名稱）。
## 回傳 {"events": 事件陣列, "errors": 錯誤訊息陣列}。有錯時 events 仍會盡量給出能轉的部分。
static func parse(text: String, speakers: Dictionary, source := "劇本") -> Dictionary:
	var names := {NARRATOR: "narrator"}
	for id: String in speakers:
		names[id] = id
		if not str(speakers[id]).is_empty():
			names[str(speakers[id])] = id
	var events: Array = []
	var errors: Array[String] = []
	var event: Dictionary = {}
	var in_choice := false
	var lines := text.replace("\r\n", "\n").split("\n")
	for i in lines.size():
		var line := lines[i].strip_edges()
		var where := "%s 第 %d 行：" % [source, i + 1]
		if line.is_empty() or line.begins_with("//"):
			continue
		if line.begins_with(EVENT_HEADER):
			var id := line.substr(EVENT_HEADER.length()).strip_edges()
			if id.is_empty():
				errors.append(where + "「# 事件」後面要寫事件 id")
			event = {"id": id, "trigger": {}, "steps": []}
			events.append(event)
			in_choice = false
			continue
		if event.is_empty():
			errors.append(where + "這行前面還沒有「# 事件 <id>」")
			continue
		var steps: Array = event["steps"]
		if in_choice and (line.begins_with("-") or line.begins_with("・")):
			var option := _option(line.substr(1).strip_edges(), where, errors)
			if not option.is_empty():
				steps[-1]["choice"].append(option)
			continue
		in_choice = false
		var head := _split_colon(line)
		if steps.is_empty() and head.size() == 2 and _header(event, head[0], head[1], names, where, errors):
			continue
		if line.begins_with("【") and line.ends_with("】"):
			steps.append({"label": line.substr(1, line.length() - 2).strip_edges()})
		elif head.size() == 2 and head[0] == "選項":
			steps.append({"choice": []})
			in_choice = true
		elif line.begins_with("設定 ") or line.begins_with("設定　"):
			var parts := _split_equals(line.substr(3))
			if parts.size() != 2:
				errors.append(where + "設定要寫成「設定 旗標 = 值」")
			else:
				steps.append({"set_flag": parts[0], "value": value_of(parts[1])})
		elif line.begins_with("跳到 ") or line.begins_with("跳到　"):
			steps.append({"goto": line.substr(3).strip_edges()})
		elif line.begins_with("開戰 ") or line.begins_with("開戰　"):
			steps.append({"start_battle": line.substr(3).strip_edges()})
		elif line == "結束":
			steps.append({"end": true})
		elif head.size() == 2:
			if not names.has(head[0]):
				errors.append(where + "不認得說話者「%s」（要寫 data/speakers.json 裡的名字或 id，旁白寫「旁白」）" % head[0])
			else:
				steps.append({"say": names[head[0]], "text": head[1]})
		else:
			errors.append(where + "看不懂這行：%s" % line)
	for ev: Dictionary in events:
		if (ev["steps"] as Array).is_empty():
			errors.append("%s：事件 %s 沒有任何步驟" % [source, ev["id"]])
		for step: Dictionary in ev["steps"]:
			if step.has("choice") and (step["choice"] as Array).is_empty():
				errors.append("%s：事件 %s 有「選項：」但下面沒有選項" % [source, ev["id"]])
	return {"events": events, "errors": errors}


## 「是／否」→ 真假；數字 → 數字；加引號 → 文字；其他照原樣當文字。
static func value_of(raw: String) -> Variant:
	var text := raw.strip_edges()
	if text in ["是", "true"]:
		return true
	if text in ["否", "false"]:
		return false
	if text.length() >= 2 and ((text.begins_with("\"") and text.ends_with("\"")) or (text.begins_with("「") and text.ends_with("」"))):
		return text.substr(1, text.length() - 2)
	if text.is_valid_float():
		return text.to_float()
	return text


## 把一個事件轉回劇本文字（存成檔或給人看）。speakers 同 parse。
static func format(event: Dictionary, speakers: Dictionary) -> String:
	var out: PackedStringArray = []
	out.append("%s %s" % [EVENT_HEADER, event["id"]])
	var trigger: Dictionary = event["trigger"]
	if trigger["type"] == "enter_area":
		out.append("觸發：進入 %s" % trigger["area"])
	else:
		out.append("觸發：對話 %s" % _speaker_label(trigger["npc"], speakers))
	if not (event.get("conditions", []) as Array).is_empty():
		out.append("條件：%s" % _conditions_text(event["conditions"]))
	if event.has("priority"):
		out.append("優先：%s" % _value_text(event["priority"]))
	out.append("")
	for step: Dictionary in event["steps"]:
		if step.has("say"):
			out.append("%s：%s" % [_speaker_label(step["say"], speakers), step["text"]])
		elif step.has("choice"):
			out.append("選項：")
			for option: Dictionary in step["choice"]:
				var line := "- %s -> %s" % [option["text"], option["goto"]]
				if option.has("conditions"):
					line += " ｜ 若 %s" % _conditions_text(option["conditions"])
				out.append(line)
		elif step.has("label"):
			out.append("")
			out.append("【%s】" % step["label"])
		elif step.has("set_flag"):
			out.append("設定 %s = %s" % [step["set_flag"], _value_text(step["value"])])
		elif step.has("goto"):
			out.append("跳到 %s" % step["goto"])
		elif step.has("start_battle"):
			out.append("開戰 %s" % step["start_battle"])
		elif step.has("end"):
			out.append("結束")
	return "\n".join(out) + "\n"


static func _header(event: Dictionary, key: String, rest: String, names: Dictionary, where: String, errors: Array[String]) -> bool:
	match key:
		"觸發":
			var parts := rest.split(" ", false, 1)
			if parts.size() != 2:
				errors.append(where + "觸發要寫成「觸發：進入 區域id」或「觸發：對話 人物」")
			elif parts[0] == "進入":
				event["trigger"] = {"type": "enter_area", "area": parts[1].strip_edges()}
			elif parts[0] == "對話":
				var who := parts[1].strip_edges()
				event["trigger"] = {"type": "talk", "npc": names.get(who, who)}
			else:
				errors.append(where + "觸發只能是「進入」或「對話」")
			return true
		"條件":
			event["conditions"] = _conditions(rest, where, errors)
			return true
		"優先":
			if not rest.strip_edges().is_valid_float():
				errors.append(where + "優先要寫數字")
			else:
				event["priority"] = rest.strip_edges().to_float()
			return true
	return false


static func _option(text: String, where: String, errors: Array[String]) -> Dictionary:
	var condition_text := ""
	for bar in ["｜", "|"]:
		var at := text.find(bar)
		if at >= 0:
			condition_text = text.substr(at + 1).strip_edges()
			text = text.substr(0, at).strip_edges()
			break
	var arrow := -1
	var arrow_len := 0
	for mark in ["->", "→"]:
		var at := text.rfind(mark)
		if at > arrow:
			arrow = at
			arrow_len = mark.length()
	if arrow < 0:
		errors.append(where + "選項要寫成「- 文字 -> 標籤」")
		return {}
	var option := {"text": text.substr(0, arrow).strip_edges(), "goto": text.substr(arrow + arrow_len).strip_edges()}
	if not condition_text.is_empty():
		if not condition_text.begins_with("若"):
			errors.append(where + "選項的條件要寫成「｜ 若 旗標 = 值」")
		else:
			option["conditions"] = _conditions(condition_text.substr(1), where, errors)
	return option


static func _conditions(text: String, where: String, errors: Array[String]) -> Array:
	var result: Array = []
	for part in text.replace("，", ",").replace("、", ",").split(",", false):
		var pair := _split_equals(part)
		if pair.size() != 2:
			errors.append(where + "條件要寫成「旗標 = 值」：%s" % part.strip_edges())
			continue
		result.append({"flag": pair[0], "equals": value_of(pair[1])})
	return result


static func _split_equals(text: String) -> PackedStringArray:
	var at := text.find("=")
	if at < 0:
		at = text.find("＝")
	if at < 0:
		return PackedStringArray()
	return PackedStringArray([text.substr(0, at).strip_edges(), text.substr(at + 1).strip_edges()])


## 「說話者：台詞」拆成兩段；冒號全形半形都可以。說話者那段不能太長（免得台詞裡的冒號被誤拆）。
static func _split_colon(line: String) -> PackedStringArray:
	var at := -1
	for mark in ["：", ":"]:
		var found := line.find(mark)
		if found >= 0 and (at < 0 or found < at):
			at = found
	if at <= 0 or at > 16:
		return PackedStringArray()
	return PackedStringArray([line.substr(0, at).strip_edges(), line.substr(at + 1).strip_edges()])


static func _speaker_label(id: String, speakers: Dictionary) -> String:
	if id == "narrator":
		return NARRATOR
	var shown: String = str(speakers.get(id, ""))
	return shown if not shown.is_empty() else id


static func _conditions_text(conditions: Array) -> String:
	var parts: PackedStringArray = []
	for c: Dictionary in conditions:
		parts.append("%s = %s" % [c["flag"], _value_text(c["equals"])])
	return "，".join(parts)


static func _value_text(value: Variant) -> String:
	if value is bool:
		return "是" if value else "否"
	if value is float and value == floorf(value):
		return str(int(value))
	if value is String and (value in ["是", "否", "true", "false"] or (value as String).is_valid_float()):
		return "\"%s\"" % value
	return str(value)
