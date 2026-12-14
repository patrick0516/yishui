extends RefCounted
## 檢查一個事件（從 JSON 讀出的 Dictionary）格式對不對（ADR 0004）。
## 回傳錯誤訊息清單；空清單代表沒問題。只檢查結構，不檢查劇情合不合理。

const TRIGGER_KEYS := {"enter_area": "area", "talk": "npc"}
const STEP_ACTIONS := ["say", "choice", "set_flag", "goto", "label", "start_battle", "end"]


static func validate(event: Variant) -> PackedStringArray:
	var errors := PackedStringArray()
	if not event is Dictionary:
		errors.append("事件必須是 JSON 物件")
		return errors
	var id: Variant = event.get("id")
	if not id is String or (id as String).is_empty():
		errors.append("缺少 id，或 id 不是文字")
		id = "?"
	var prefix := "事件 %s：" % id

	var trigger: Variant = event.get("trigger")
	if not trigger is Dictionary:
		errors.append(prefix + "缺少 trigger")
	else:
		var trigger_type: Variant = trigger.get("type")
		if not TRIGGER_KEYS.has(trigger_type):
			errors.append(prefix + "trigger.type 只能是 %s" % ", ".join(TRIGGER_KEYS.keys()))
		elif not trigger.get(TRIGGER_KEYS[trigger_type]) is String:
			errors.append(prefix + "trigger 缺少文字欄位 %s" % TRIGGER_KEYS[trigger_type])

	if event.has("priority") and not (event["priority"] is float or event["priority"] is int):
		errors.append(prefix + "priority 必須是數字")

	_check_conditions(event.get("conditions", []), prefix, errors)

	var steps: Variant = event.get("steps")
	if not steps is Array or (steps as Array).is_empty():
		errors.append(prefix + "steps 必須是非空陣列")
		return errors

	var labels: Dictionary = {}
	var gotos: Array[String] = []
	for i in (steps as Array).size():
		var step: Variant = steps[i]
		var where := prefix + "第 %d 步：" % (i + 1)
		if not step is Dictionary:
			errors.append(where + "必須是 JSON 物件")
			continue
		var actions: Array = STEP_ACTIONS.filter(func(key: String) -> bool: return step.has(key))
		if actions.size() != 1:
			errors.append(where + "要剛好有一個動作（%s）" % ", ".join(STEP_ACTIONS))
			continue
		match actions[0]:
			"say":
				if not step["say"] is String or not step.get("text") is String:
					errors.append(where + "say 要有說話者 id 和 text")
			"choice":
				var options: Variant = step["choice"]
				if not options is Array or (options as Array).is_empty():
					errors.append(where + "choice 必須是非空陣列")
				else:
					var always_shown := false
					for option: Variant in options:
						if not option is Dictionary or not option.get("text") is String or not option.get("goto") is String:
							errors.append(where + "每個選項都要有 text 和 goto")
							continue
						gotos.append(option["goto"])
						if option.has("conditions"):
							_check_conditions(option["conditions"], where + "選項「%s」" % option["text"], errors)
						else:
							always_shown = true
					if not always_shown:
						errors.append(where + "至少要有一個選項不帶 conditions，免得一個都看不到")
			"set_flag":
				if not step["set_flag"] is String or not step.has("value"):
					errors.append(where + "set_flag 要有旗標名稱和 value")
			"goto":
				if not step["goto"] is String:
					errors.append(where + "goto 必須是標籤名稱")
				else:
					gotos.append(step["goto"])
			"label":
				if not step["label"] is String:
					errors.append(where + "label 必須是文字")
				elif labels.has(step["label"]):
					errors.append(where + "標籤 %s 重複" % step["label"])
				else:
					labels[step["label"]] = true
			"start_battle":
				if not step["start_battle"] is String:
					errors.append(where + "start_battle 必須是戰鬥 id")
			"end":
				pass
	for target in gotos:
		if not labels.has(target):
			errors.append(prefix + "找不到標籤 %s" % target)
	return errors


static func _check_conditions(conditions: Variant, prefix: String, errors: PackedStringArray) -> void:
	if not conditions is Array:
		errors.append(prefix + "conditions 必須是陣列")
		return
	for condition: Variant in conditions:
		if not condition is Dictionary or not condition.get("flag") is String or not condition.has("equals"):
			errors.append(prefix + "每個條件都要有 flag（文字）和 equals")
