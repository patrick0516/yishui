extends RefCounted
## 檢查一個事件（從 JSON 讀出的 Dictionary）格式對不對（ADR 0004）。
## 回傳錯誤訊息清單；空清單代表沒問題。只檢查結構，不檢查劇情合不合理。

## 觸發種類 -> 要配的欄位（空字串代表不用配：回到本體只有一種）。
const TRIGGER_KEYS := {"enter_area": "area", "talk": "npc", "inspect": "object", "battle_won": "battle", "return_body": ""}
const STEP_ACTIONS := ["say", "choice", "set_flag", "goto", "label", "start_battle", "end", "expression", "direct", "change"]
const CHANGE_FIELDS := {"item": ["item", "amount"], "money": ["amount"], "favor": ["actor", "amount"], "tag": ["actor", "text"], "exp": ["amount"], "add": ["flag", "amount"]}
## 演出種類 -> 一定要有的欄位（ADR 0015）。note 是還沒變成指令的演出備註，遊戲跳過。
const DIRECTION_FIELDS := {
	"black": ["seconds"], "fade": ["seconds"], "flash": ["seconds"], "shake": ["seconds"], "wait": ["seconds"],
	"cg": ["id"], "cg_off": [], "card": ["text"], "toast": ["text"], "time": ["value"], "sound": ["id"],
	"appear": ["actor", "cell"], "leave": ["actor"], "walk": ["actor", "cell"], "face": ["actor", "facing"],
	"area": ["area"], "heal": [], "note": ["text"],
	"camera": ["mode", "seconds"], "slowmo": ["seconds", "scale"], "act": ["actor", "action"], "vista": ["id", "seconds"],
	"shop": ["id"], "minigame": ["id"], "seaview": ["seconds"],
	"ride": ["actor"], "dismount": ["actor"],
}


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
		elif TRIGGER_KEYS[trigger_type] != "" and not trigger.get(TRIGGER_KEYS[trigger_type]) is String:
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
		if step.has("conditions"):
			if actions[0] in ["label", "choice"]:
				errors.append(where + "%s 不能帶 conditions（選項的條件寫在各選項上）" % actions[0])
			else:
				_check_conditions(step["conditions"], where, errors)
		match actions[0]:
			"expression":
				if not step["expression"] is String or not step.get("face") is String or (step["face"] as String).is_empty():
					errors.append(where + "expression 要有人物 id 和 face")
			"direct":
				var kind: Variant = step["direct"]
				if not DIRECTION_FIELDS.has(kind):
					errors.append(where + "direct 只能是 %s" % ", ".join(DIRECTION_FIELDS.keys()))
				else:
					for field: String in DIRECTION_FIELDS[kind]:
						if not step.has(field):
							errors.append(where + "演出 %s 缺少 %s" % [kind, field])
					if step.has("cell") and not (step["cell"] is Array and (step["cell"] as Array).size() == 2):
						errors.append(where + "cell 要是 [x, y]")
			"change":
				if not CHANGE_FIELDS.has(step["change"]):
					errors.append(where + "change 只能是 %s" % ", ".join(CHANGE_FIELDS.keys()))
				else:
					for field: String in CHANGE_FIELDS[step["change"]]:
						if not step.has(field):
							errors.append(where + "變化 %s 缺少 %s" % [step["change"], field])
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
		if not condition is Dictionary or not condition.get("flag") is String \
				or not (condition.has("equals") or (condition.get("op") in ["!=", ">=", "<=", ">", "<"] and condition.has("value"))):
			errors.append(prefix + "每個條件都要有 flag（文字）和 equals，或 op 與 value")
