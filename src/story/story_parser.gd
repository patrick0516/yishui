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
##
## 漁港開場設計書 3.10 加的寫法（ADR 0015）：
##   觸發：調查 stove_zheng ／ 觸發：回到本體 ／ 觸發：戰鬥勝利 harbor_raid
##   表情：阿蘭嫂＝笑            （之後這個人的立繪換成這張臉，到事件結束）
##   演出：淡黑 0.5              （畫面演出；指令表見 DIRECTIONS，認不得的指令留作備註，轉換時列出來）
##   阿蘭嫂：去吧。 ｜ 若 asked_identity = 是   （任何一行步驟後面加「｜ 若 條件」，條件不成立就略過這行）

const NARRATOR := "旁白"
const EVENT_HEADER := "# 事件"
## 觸發方式：劇本裡的字 -> JSON 的 trigger.type。後面要接什麼（區域、人物、物件、戰鬥）見 _header()。
const TRIGGERS := {"進入": "enter_area", "對話": "talk", "調查": "inspect", "回到本體": "return_body", "戰鬥勝利": "battle_won"}
## 演出指令：劇本裡的第一個詞 -> JSON 的 direct 種類。參數寫在後面，用空白隔開。
##   黑畫面 [秒]、淡黑 [秒]、白閃、晃動 [秒]、等待 秒、插圖 <插圖id> [秒]、收插圖、字卡 <文字>、
##   提示 <文字>、時段 <清晨|白天|黃昏|夜|第二天清晨>、音效 <音效id>、
##   出現 <人物> x,y、離開 <人物>、走到 <人物> x,y（x,y 都可以換成地圖的命名錨點，例如「碼頭根」「碼頭根-1,0」）、面向 <人物> <上|下|左|右>、換場 <地圖id> [x,y]、回復、
##   鏡頭 <推近|拉遠|平移|回來> [人物|x,y|插圖|dx,dy] [秒]、慢動作 秒 [倍率]、動作 <人物> <動作> [對象人物]、
##   遠景 <插圖id> [秒] [沒有圖時顯示的字]、音效 <音效id> [字幕]（音效素材進來前，字幕當替代）
##   看海 [秒] [漁網]（整個畫面換成天空、遠海、外島、海霧分層慢慢飄的海景，時段跟著現在；寫「漁網」近景換成掛著漁網的那張）
##   騎馬 <人物>、下馬 <人物> [馬拴在哪格 x,y]（騎在馬上時「走到」用騎馬的圖、跑得比較快、不等他到就接下一行）
const DIRECTIONS := {
	"黑畫面": "black", "淡黑": "fade", "白閃": "flash", "晃動": "shake", "等待": "wait",
	"插圖": "cg", "收插圖": "cg_off", "字卡": "card", "提示": "toast", "時段": "time", "音效": "sound",
	"出現": "appear", "離開": "leave", "走到": "walk", "面向": "face", "換場": "area", "回復": "heal",
	"鏡頭": "camera", "慢動作": "slowmo", "動作": "act", "遠景": "vista", "商店": "shop", "小遊戲": "minigame", "看海": "seaview",
	"騎馬": "ride", "下馬": "dismount",
}
## 鏡頭的動作。
const CAMERA_MODES := {"推近": "push", "拉遠": "pull", "平移": "pan", "回來": "reset", "全景": "overview"}
## 小遊戲：劇本的詞 -> id（ADR 0019）。結果寫進旗標 minigame_<id>（"won" 或 "quit"）。
const MINIGAMES := {"翻魚乾": "fish_flip"}
## 人物動作：劇本的詞 -> 程式的動作 id（ADR 0018）。沒有正式動作圖時用位移、翻轉、小符號代替。
const ACTIONS := {
	"丟": "throw", "遞": "hand", "接": "catch", "跳開": "hop_away", "蹭": "nuzzle", "揮手": "wave", "吹": "blow",
	"轉身": "turn", "背對": "turn_away", "看": "look", "抬頭": "look_up", "低頭": "look_down", "停住": "freeze",
	"一拐一拐": "limp", "倒地": "fall", "扶": "support", "擋": "block", "坐": "sit", "忙": "busy", "持刀": "draw_blade",
}
## 各指令沒寫秒數時用多久。
const DEFAULT_SECONDS := {"black": 1.0, "fade": 0.5, "flash": 0.25, "shake": 0.4, "wait": 1.0, "camera": 1.0, "slowmo": 0.5, "vista": 2.0, "seaview": 4.0}
## 時段的中文名 -> 光影預設 id（data/art/lighting.json）。
const TIMES := {"清晨": "dawn", "白天": "day", "黃昏": "dusk", "夜": "night", "深夜": "night", "第二天清晨": "dawn2"}
const FACINGS := {"上": "up", "下": "down", "左": "left", "右": "right"}


## speakers 是 data/speakers.json 的內容（id -> 顯示名稱）。
## 回傳 {"events": 事件陣列, "errors": 錯誤訊息陣列, "notes": 還沒變成指令的演出備註}。
## 有錯時 events 仍會盡量給出能轉的部分。notes 不算錯，只是提醒哪些演出遊戲還不會做。
static func parse(text: String, speakers: Dictionary, source := "劇本") -> Dictionary:
	var names := {NARRATOR: "narrator"}
	for id: String in speakers:
		names[id] = id
		if not str(speakers[id]).is_empty():
			names[str(speakers[id])] = id
	var events: Array = []
	var errors: Array[String] = []
	var notes: Array[String] = []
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
			continue
		if head.size() == 2 and head[0] == "選項":
			steps.append({"choice": []})
			in_choice = true
			continue
		var cut := _cut_condition(line)
		line = cut[0]
		var step := _step(line, names, where, errors, notes)
		if step.is_empty():
			continue
		if not (cut[1] as String).is_empty():
			step["conditions"] = _conditions(cut[1], where, errors)
		steps.append(step)
	for ev: Dictionary in events:
		if (ev["steps"] as Array).is_empty():
			errors.append("%s：事件 %s 沒有任何步驟" % [source, ev["id"]])
		for step: Dictionary in ev["steps"]:
			if step.has("choice") and (step["choice"] as Array).is_empty():
				errors.append("%s：事件 %s 有「選項：」但下面沒有選項" % [source, ev["id"]])
	return {"events": events, "errors": errors, "notes": notes}


## 一行步驟（標籤、選項以外）轉成一個步驟；看不懂就記錯誤、回傳空的。
static func _step(line: String, names: Dictionary, where: String, errors: Array[String], notes: Array[String]) -> Dictionary:
	var head := _split_colon(line)
	if line.begins_with("設定 ") or line.begins_with("設定　"):
		var parts := _split_equals(line.substr(3))
		if parts.size() != 2:
			errors.append(where + "設定要寫成「設定 旗標 = 值」")
			return {}
		return {"set_flag": parts[0], "value": value_of(parts[1])}
	if line.begins_with("跳到 ") or line.begins_with("跳到　"):
		return {"goto": line.substr(3).strip_edges()}
	if line.begins_with("開戰 ") or line.begins_with("開戰　"):
		return {"start_battle": line.substr(3).strip_edges()}
	if line == "結束":
		return {"end": true}
	var change := _change(line, names, where, errors)
	if change.has("_bad"):
		return {}
	if not change.is_empty():
		return change
	if (head.size() == 2 and head[0] == "表情") or line.begins_with("表情 ") or line.begins_with("表情　"):
		var pair := _split_equals(head[1] if head.size() == 2 else line.substr(3))
		if pair.size() != 2 or pair[1].is_empty():
			errors.append(where + "表情要寫成「表情：人物＝表情」")
			return {}
		if not names.has(pair[0]):
			errors.append(where + "不認得表情的人物「%s」" % pair[0])
			return {}
		return {"expression": names[pair[0]], "face": pair[1]}
	if (head.size() == 2 and head[0] == "演出") or line.begins_with("演出 ") or line.begins_with("演出　"):
		return _direction(head[1] if head.size() == 2 else line.substr(3).strip_edges(), names, where, errors, notes)
	if head.size() == 2:
		if not names.has(head[0]):
			errors.append(where + "不認得說話者「%s」（要寫 data/speakers.json 裡的名字或 id，旁白寫「旁白」）" % head[0])
			return {}
		return {"say": names[head[0]], "text": head[1]}
	errors.append(where + "看不懂這行：%s" % line)
	return {}


## 物品、錢、好感、標籤、經驗、累加旗標（ADR 0019）。不是這幾種開頭就回傳空的、不記錯。
##   獲得 魚乾 2 ／ 失去 桐油 ／ 錢 +10 ／ 好感 阿蘭嫂 +1 ／ 標籤 阿蘭嫂 託付 ／ 經驗 10 ／ 加 well_count
const CHANGE_WORDS := ["獲得", "失去", "錢", "好感", "標籤", "經驗", "加"]


static func _change(line: String, names: Dictionary, where: String, errors: Array[String]) -> Dictionary:
	var words := line.replace("　", " ").split(" ", false)
	if words.size() < 2 or not CHANGE_WORDS.has(words[0]):
		return {}
	var bad := func(msg: String) -> Dictionary:
		errors.append(where + msg)
		return {"_bad": true}
	match words[0]:
		"獲得", "失去":
			var item := item_id(words[1])
			if item.is_empty():
				return bad.call("「%s」不是 data/items.json 裡的物品" % words[1])
			var n := int(words[2]) if words.size() > 2 and words[2].is_valid_int() else 1
			return {"change": "item", "item": item, "amount": n if words[0] == "獲得" else -n}
		"錢":
			if not words[1].is_valid_int():
				return bad.call("錢要寫成「錢 +10」或「錢 -5」")
			return {"change": "money", "amount": int(words[1])}
		"好感":
			if words.size() < 3 or not names.has(words[1]) or not words[2].is_valid_int():
				return bad.call("好感要寫成「好感 人物 +1」")
			return {"change": "favor", "actor": names[words[1]], "amount": int(words[2])}
		"標籤":
			if words.size() < 3 or not names.has(words[1]):
				return bad.call("標籤要寫成「標籤 人物 文字」")
			return {"change": "tag", "actor": names[words[1]], "text": words[2]}
		"經驗":
			if not words[1].is_valid_int():
				return bad.call("經驗要寫數字")
			return {"change": "exp", "amount": int(words[1])}
		"加":
			var n := int(words[2]) if words.size() > 2 and words[2].is_valid_int() else 1
			return {"change": "add", "flag": words[1], "amount": n}
	return {}


static func _change_text(step: Dictionary, speakers: Dictionary) -> String:
	match step["change"]:
		"item":
			var n: int = int(step["amount"])
			return "%s %s %d" % ["獲得" if n > 0 else "失去", item_name(step["item"]), absi(n)]
		"money":
			return "錢 %+d" % int(step["amount"])
		"favor":
			return "好感 %s %+d" % [_speaker_label(step["actor"], speakers), int(step["amount"])]
		"tag":
			return "標籤 %s %s" % [_speaker_label(step["actor"], speakers), step["text"]]
		"exp":
			return "經驗 %d" % int(step["amount"])
		"add":
			return "加 %s %d" % [step["flag"], int(step["amount"])]
	return ""


## 物品的中文名或 id → id（data/items.json）。
static func item_id(name: String) -> String:
	var items: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/items.json"))
	if items.has(name):
		return name
	for id: String in items:
		if id != "_說明" and items[id] is Dictionary and items[id].get("name", "") == name:
			return id
	return ""


static func item_name(id: String) -> String:
	var items: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/items.json"))
	return String(items.get(id, {}).get("name", id))


## 「演出：」後面的文字轉成演出步驟。第一個詞是 DIRECTIONS 裡的指令就照參數轉；
## 不是的話整句當備註（遊戲跳過），也記進 notes，轉換工具會列出來提醒還沒做的演出。
static func _direction(text: String, names: Dictionary, where: String, errors: Array[String], notes: Array[String]) -> Dictionary:
	var words := text.replace("　", " ").split(" ", false)
	if words.is_empty():
		errors.append(where + "「演出：」後面要寫指令")
		return {}
	var kind: String = DIRECTIONS.get(words[0], "")
	if kind.is_empty():
		notes.append(where + text)
		return {"direct": "note", "text": text}
	var args := words.slice(1)
	var step := {"direct": kind}
	match kind:
		"black", "fade", "flash", "shake", "wait", "seaview":
			var seconds := _seconds(args[0] if not args.is_empty() else "", DEFAULT_SECONDS[kind])
			if seconds < 0.0:
				errors.append(where + "「%s」後面的秒數要寫數字" % words[0])
				return {}
			step["seconds"] = seconds
			if kind == "seaview" and args.size() > 1:
				if args[1] != "漁網":
					errors.append(where + "看海後面只能接秒數和「漁網」")
					return {}
				step["foreground"] = "net"
		"ride", "dismount":
			if args.is_empty() or not names.has(args[0]):
				errors.append(where + "「%s」後面要寫認得的人物" % words[0])
				return {}
			step["actor"] = names[args[0]]
			if kind == "dismount" and args.size() > 1:
				var at := _cell(args[1])
				if at.is_empty():
					errors.append(where + "下馬後面的馬要寫格子座標，例如 12,5")
					return {}
				step["horse"] = at
		"cg":
			if args.is_empty():
				errors.append(where + "插圖要寫插圖 id（assets/cg 裡的檔名）")
				return {}
			step["id"] = args[0]
			if args.size() > 1:
				step["seconds"] = maxf(0.0, _seconds(args[1], 0.0))
		"card", "toast":
			if args.is_empty():
				errors.append(where + "「%s」後面要寫文字" % words[0])
				return {}
			step["text"] = " ".join(args)
		"time":
			var name := args[0] if not args.is_empty() else ""
			if not TIMES.has(name) and not name in TIMES.values():
				errors.append(where + "時段只能是 %s" % "、".join(TIMES.keys()))
				return {}
			step["value"] = TIMES.get(name, name)
		"sound":
			if args.is_empty():
				errors.append(where + "音效要寫音效 id")
				return {}
			step["id"] = args[0]
			if args.size() > 1:
				step["caption"] = " ".join(args.slice(1))
		"camera":
			var mode: String = CAMERA_MODES.get(args[0] if not args.is_empty() else "", "")
			if mode.is_empty():
				errors.append(where + "鏡頭後面要寫 %s" % "、".join(CAMERA_MODES.keys()))
				return {}
			step["mode"] = mode
			var rest := args.slice(1)
			if not rest.is_empty() and _seconds(rest[-1], -1.0) >= 0.0 and not "," in rest[-1]:
				step["seconds"] = _seconds(rest[-1], 1.0)
				rest = rest.slice(0, rest.size() - 1)
			else:
				step["seconds"] = DEFAULT_SECONDS["camera"]
			if not rest.is_empty():
				var what: String = rest[0]
				if what == "插圖":
					step["on"] = "cg"
				elif names.has(what):
					step["actor"] = names[what]
				else:
					var c := _cell(what)
					if c.is_empty():
						errors.append(where + "鏡頭的對象要是人物、插圖或 x,y")
						return {}
					step["cell"] = c
		"slowmo":
			step["seconds"] = maxf(0.05, _seconds(args[0] if not args.is_empty() else "", DEFAULT_SECONDS["slowmo"]))
			step["scale"] = clampf(_seconds(args[1] if args.size() > 1 else "", 0.3), 0.05, 1.0)
		"act":
			if args.size() < 2 or not names.has(args[0]):
				errors.append(where + "動作要寫成「動作 人物 動作 [對象]」")
				return {}
			if not ACTIONS.has(args[1]):
				errors.append(where + "動作只能是 %s" % "、".join(ACTIONS.keys()))
				return {}
			step["actor"] = names[args[0]]
			step["action"] = ACTIONS[args[1]]
			if args.size() > 2:
				if not names.has(args[2]):
					errors.append(where + "動作的對象「%s」不是認得的人物" % args[2])
					return {}
				step["target"] = names[args[2]]
		"shop":
			if args.is_empty():
				errors.append(where + "商店要寫商店 id（data/shops.json）")
				return {}
			step["id"] = args[0]
		"minigame":
			if args.is_empty() or not MINIGAMES.has(args[0]):
				errors.append(where + "小遊戲只能是 %s" % "、".join(MINIGAMES.keys()))
				return {}
			step["id"] = MINIGAMES[args[0]]
		"vista":
			if args.is_empty():
				errors.append(where + "遠景要寫插圖 id")
				return {}
			step["id"] = args[0]
			var rest := args.slice(1)
			step["seconds"] = DEFAULT_SECONDS["vista"]
			if not rest.is_empty() and _seconds(rest[0], -1.0) >= 0.0:
				step["seconds"] = _seconds(rest[0], 2.0)
				rest = rest.slice(1)
			if not rest.is_empty():
				step["caption"] = " ".join(rest)
		"area":
			if args.is_empty():
				errors.append(where + "換場要寫地圖 id（data/maps 裡的檔名）")
				return {}
			step["area"] = args[0]
			if args.size() > 1:
				var at := _cell(args[1])
				if at.is_empty():
					errors.append(where + "換場的格子座標要寫成 12,5")
					return {}
				step["cell"] = at
		"appear", "leave", "walk", "face":
			if args.is_empty() or not names.has(args[0]):
				errors.append(where + "「%s」後面要寫認得的人物" % words[0])
				return {}
			step["actor"] = names[args[0]]
			if kind in ["appear", "walk"]:
				var cell := _cell(args[1] if args.size() > 1 else "")
				if cell.is_empty():
					errors.append(where + "「%s」要寫格子座標，例如 12,5" % words[0])
					return {}
				step["cell"] = cell
			elif kind == "face":
				if args.size() < 2 or not FACINGS.has(args[1]):
					errors.append(where + "面向要寫上、下、左或右")
					return {}
				step["facing"] = FACINGS[args[1]]
	return step


## 「0.5」「2秒」→ 秒數；空字串給預設值；看不懂回傳 -1。
static func _seconds(text: String, fallback: float) -> float:
	var t := text.strip_edges().trim_suffix("秒")
	if t.is_empty():
		return fallback
	return t.to_float() if t.is_valid_float() else -1.0


## 「12,5」或「(12,5)」→ [12, 5]；也可以寫地圖上的命名錨點「碼頭根」，或錨點加偏移「碼頭根-1,0」「碼頭根+2,1」
## （錨點在 data/maps/<地圖>.json 的 anchors，名字全部地圖不重複；轉換時就換成格子）。看不懂回傳空陣列。
static func _cell(text: String) -> Array:
	var t := text.replace("（", "").replace("）", "").replace("(", "").replace(")", "").replace("，", ",").strip_edges()
	var anchors := _anchors()
	if anchors.has(t):
		return (anchors[t] as Array).duplicate()
	for i in range(1, t.length()):
		if t[i] in "+-" and anchors.has(t.substr(0, i)):
			var offset := _plain_cell(t.substr(i).trim_prefix("+"))
			if offset.is_empty():
				return []
			var base: Array = anchors[t.substr(0, i)]
			return [int(base[0]) + int(offset[0]), int(base[1]) + int(offset[1])]
	return _plain_cell(t)


static func _plain_cell(t: String) -> Array:
	var parts := t.split(",")
	if parts.size() != 2 or not parts[0].strip_edges().is_valid_int() or not parts[1].strip_edges().is_valid_int():
		return []
	return [parts[0].strip_edges().to_int(), parts[1].strip_edges().to_int()]


static var _anchor_cache: Dictionary = {}
static var _anchors_loaded := false


## 所有地圖的命名錨點：名字 -> [x, y]。
static func _anchors() -> Dictionary:
	if not _anchors_loaded:
		_anchors_loaded = true
		for file in DirAccess.get_files_at("res://data/maps"):
			if not file.ends_with(".json"):
				continue
			var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/" + file))
			if parsed is Dictionary:
				var table: Variant = (parsed as Dictionary).get("anchors", {})
				if table is Dictionary:
					for key: String in table:
						_anchor_cache[key] = [int(table[key][0]), int(table[key][1])]
	return _anchor_cache


## 行尾的「｜ 若 條件」切下來：回傳 [前面的文字, 條件文字（沒有就空字串）]。
static func _cut_condition(line: String) -> Array:
	for bar in ["｜", "|"]:
		var at := line.rfind(bar)
		if at > 0 and line.substr(at + 1).strip_edges().begins_with("若"):
			return [line.substr(0, at).strip_edges(), line.substr(at + 1).strip_edges().substr(1)]
	return [line, ""]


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
	match trigger["type"]:
		"enter_area":
			out.append("觸發：進入 %s" % trigger["area"])
		"talk":
			out.append("觸發：對話 %s" % _speaker_label(trigger["npc"], speakers))
		"inspect":
			out.append("觸發：調查 %s" % trigger["object"])
		"battle_won":
			out.append("觸發：戰鬥勝利 %s" % trigger["battle"])
		"return_body":
			out.append("觸發：回到本體")
	if not (event.get("conditions", []) as Array).is_empty():
		out.append("條件：%s" % _conditions_text(event["conditions"]))
	if event.has("priority"):
		out.append("優先：%s" % _value_text(event["priority"]))
	out.append("")
	for step: Dictionary in event["steps"]:
		var line := ""
		if step.has("say"):
			line = "%s：%s" % [_speaker_label(step["say"], speakers), step["text"]]
		elif step.has("choice"):
			out.append("選項：")
			for option: Dictionary in step["choice"]:
				var option_line := "- %s -> %s" % [option["text"], option["goto"]]
				if option.has("conditions"):
					option_line += " ｜ 若 %s" % _conditions_text(option["conditions"])
				out.append(option_line)
			continue
		elif step.has("label"):
			out.append("")
			out.append("【%s】" % step["label"])
			continue
		elif step.has("set_flag"):
			line = "設定 %s = %s" % [step["set_flag"], _value_text(step["value"])]
		elif step.has("goto"):
			line = "跳到 %s" % step["goto"]
		elif step.has("start_battle"):
			line = "開戰 %s" % step["start_battle"]
		elif step.has("end"):
			line = "結束"
		elif step.has("expression"):
			line = "表情：%s＝%s" % [_speaker_label(step["expression"], speakers), step["face"]]
		elif step.has("direct"):
			line = "演出：" + _direction_text(step, speakers)
		elif step.has("change"):
			line = _change_text(step, speakers)
		if step.has("conditions"):
			line += " ｜ 若 %s" % _conditions_text(step["conditions"])
		out.append(line)
	return "\n".join(out) + "\n"


static func _direction_text(step: Dictionary, speakers: Dictionary) -> String:
	var kind: String = step["direct"]
	if kind == "note":
		return step["text"]
	var word: String = DIRECTIONS.find_key(kind)
	match kind:
		"black", "fade", "flash", "shake", "wait":
			return "%s %s" % [word, _value_text(step["seconds"])]
		"seaview":
			return "%s %s" % [word, _value_text(step["seconds"])] + (" 漁網" if step.get("foreground", "") == "net" else "")
		"ride":
			return "%s %s" % [word, _speaker_label(step["actor"], speakers)]
		"dismount":
			return "%s %s" % [word, _speaker_label(step["actor"], speakers)] + (" %d,%d" % [step["horse"][0], step["horse"][1]] if step.has("horse") else "")
		"cg":
			return "%s %s" % [word, step["id"]] + (" %s" % _value_text(step["seconds"]) if step.has("seconds") else "")
		"card", "toast":
			return "%s %s" % [word, step["text"]]
		"time":
			var name: Variant = TIMES.find_key(step["value"])
			return "%s %s" % [word, name if name != null else step["value"]]
		"sound":
			return "%s %s" % [word, step["id"]] + (" %s" % step["caption"] if step.has("caption") else "")
		"camera":
			var target := ""
			if step.get("on", "") == "cg":
				target = " 插圖"
			elif step.has("actor"):
				target = " " + _speaker_label(step["actor"], speakers)
			elif step.has("cell"):
				target = " %d,%d" % [step["cell"][0], step["cell"][1]]
			return "%s %s%s %s" % [word, CAMERA_MODES.find_key(step["mode"]), target, _value_text(step["seconds"])]
		"slowmo":
			return "%s %s %s" % [word, _value_text(step["seconds"]), _value_text(step["scale"])]
		"act":
			return "%s %s %s" % [word, _speaker_label(step["actor"], speakers), ACTIONS.find_key(step["action"])] \
				+ (" " + _speaker_label(step["target"], speakers) if step.has("target") else "")
		"shop":
			return "%s %s" % [word, step["id"]]
		"minigame":
			return "%s %s" % [word, MINIGAMES.find_key(step["id"])]
		"vista":
			return "%s %s %s" % [word, step["id"], _value_text(step["seconds"])] + (" %s" % step["caption"] if step.has("caption") else "")
		"appear", "walk":
			return "%s %s %d,%d" % [word, _speaker_label(step["actor"], speakers), step["cell"][0], step["cell"][1]]
		"leave":
			return "%s %s" % [word, _speaker_label(step["actor"], speakers)]
		"face":
			return "%s %s %s" % [word, _speaker_label(step["actor"], speakers), FACINGS.find_key(step["facing"])]
		"area":
			return "%s %s" % [word, step["area"]] + (" %d,%d" % [step["cell"][0], step["cell"][1]] if step.has("cell") else "")
	return word


static func _header(event: Dictionary, key: String, rest: String, names: Dictionary, where: String, errors: Array[String]) -> bool:
	match key:
		"觸發":
			var parts := rest.strip_edges().replace("　", " ").split(" ", false, 1)
			var kind: String = TRIGGERS.get(parts[0] if not parts.is_empty() else "", "")
			if kind.is_empty():
				errors.append(where + "觸發只能是 %s" % "、".join(TRIGGERS.keys()))
			elif kind == "return_body":
				event["trigger"] = {"type": kind}
			elif parts.size() != 2:
				errors.append(where + "「觸發：%s」後面要寫%s" % [parts[0], {"enter_area": "區域 id", "talk": "人物", "inspect": "物件 id", "battle_won": "戰鬥 id"}[kind]])
			else:
				var target := parts[1].strip_edges()
				match kind:
					"enter_area":
						event["trigger"] = {"type": kind, "area": target}
					"talk":
						event["trigger"] = {"type": kind, "npc": names.get(target, target)}
					"inspect":
						event["trigger"] = {"type": kind, "object": target}
					"battle_won":
						event["trigger"] = {"type": kind, "battle": target}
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


## 條件：「旗標 = 值」，也可以用 != >= <= > <（ADR 0019）。
## 簡寫：「有 桐油」＝ item_tung_oil >= 1；「沒有 桐油」＝ item_tung_oil < 1；「錢 >= 5」的「錢」是 money。
const OPERATORS := [["!=", "!="], ["≠", "!="], [">=", ">="], ["≥", ">="], ["<=", "<="], ["≤", "<="], [">", ">"], ["<", "<"]]


static func _conditions(text: String, where: String, errors: Array[String]) -> Array:
	var result: Array = []
	for raw in text.replace("，", ",").replace("、", ",").split(",", false):
		var part := raw.strip_edges()
		if part.begins_with("有 ") or part.begins_with("沒有 "):
			var have := part.begins_with("有 ")
			var item := item_id(part.substr(2 if have else 3).strip_edges())
			if item.is_empty():
				errors.append(where + "條件裡的物品不認得：%s" % part)
				continue
			result.append({"flag": "item_" + item, "op": ">=" if have else "<", "value": 1})
			continue
		var found := false
		for op: Array in OPERATORS:
			var at := part.find(op[0])
			if at > 0:
				var flag := part.substr(0, at).strip_edges()
				result.append({"flag": "money" if flag == "錢" else flag, "op": op[1], "value": value_of(part.substr(at + op[0].length()).strip_edges())})
				found = true
				break
		if found:
			continue
		var pair := _split_equals(part)
		if pair.size() != 2:
			errors.append(where + "條件要寫成「旗標 = 值」：%s" % part)
			continue
		result.append({"flag": "money" if pair[0] == "錢" else pair[0], "equals": value_of(pair[1])})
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
		if c.has("op"):
			parts.append("%s %s %s" % [c["flag"], c["op"], _value_text(c["value"])])
		else:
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
