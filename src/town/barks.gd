class_name Barks
extends RefCounted
## 冒泡（漁港開場設計書 2.3）：主角走過村民身邊，對方頭上冒一句短句，不打斷走路。
## 句子在 data/barks.json；這裡只管誰該冒、冒哪句、冒多久。畫在城鎮場景裡。

var radius := 2
var show_seconds := 3.5
var cooldown_seconds := 20.0
var lines: Array = []
var bubbles: Dictionary = {}   # npc id -> {text, start}
var _last: Dictionary = {}     # npc id -> 上次冒泡的時間
var _times: Dictionary = {}    # 第幾條 -> 冒過幾次


func _init(data: Dictionary = {}) -> void:
	if data.is_empty():
		data = JSON.parse_string(FileAccess.get_file_as_string("res://data/barks.json"))
	radius = int(data.get("radius", radius))
	show_seconds = float(data.get("show_seconds", show_seconds))
	cooldown_seconds = float(data.get("cooldown_seconds", cooldown_seconds))
	lines = data.get("lines", [])


## 主角走到 hero_cell。npcs：格子 -> NPC id；holds：檢查條件的函式（Story.conditions_hold）。
## 回傳這次新冒的 NPC id。
func on_step(hero_cell: Vector2i, npcs: Dictionary, now: float, holds: Callable) -> Array:
	var out: Array = []
	for cell: Vector2i in npcs:
		var npc_id: String = npcs[cell]
		var d: Vector2i = (cell - hero_cell).abs()
		if d.x + d.y > radius or d.x + d.y == 0:
			continue
		if now - float(_last.get(npc_id, -INF)) < cooldown_seconds:
			continue
		var text := line_for(npc_id, holds)
		if text.is_empty():
			continue
		_last[npc_id] = now
		bubbles[npc_id] = {"text": text, "start": now}
		out.append(npc_id)
	return out


## 這個人現在該說哪句（會記次數）；沒有就空字串。
func line_for(npc_id: String, holds: Callable) -> String:
	for i in lines.size():
		var entry: Dictionary = lines[i]
		if entry["npc"] != npc_id or not holds.call(entry.get("when", [])):
			continue
		var n := int(_times.get(i, 0))
		_times[i] = n + 1
		if entry.has("again") and n % 2 == 1:
			return entry["again"]
		return entry["first"]
	return ""


## 現在要畫的泡泡：npc id -> {text, alpha}。過時的順便清掉。
func visible(now: float) -> Dictionary:
	var out := {}
	for npc_id: String in bubbles.keys():
		var t := now - float(bubbles[npc_id]["start"])
		if t > show_seconds:
			bubbles.erase(npc_id)
			continue
		var alpha := minf(1.0, t / 0.2) * minf(1.0, (show_seconds - t) / 0.4)
		out[npc_id] = {"text": bubbles[npc_id]["text"], "alpha": alpha}
	return out


## 開始說話、換地圖時把泡泡收掉。
func clear() -> void:
	bubbles.clear()
