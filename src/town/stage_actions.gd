class_name StageActions
extends RefCounted
## 劇本「動作」指令的演出（ADR 0018）：丟、接、跳開、蹭、揮手、倒地、持刀……
## 還沒有正式動作圖，所以用位移、旋轉、閃色和頭上的小符號代替；有了動作圖以後，
## 在 start() 記下的動作 id 換成播那一段動畫即可，劇本不用改。

## 每個動作播多久（秒，受慢動作影響）。
const DURATION := {
	"throw": 0.6, "hand": 0.5, "catch": 0.35, "hop_away": 0.45, "nuzzle": 0.9, "wave": 0.8, "blow": 0.9,
	"turn": 0.15, "turn_away": 0.15, "look": 0.7, "look_up": 0.45, "look_down": 0.45, "freeze": 0.8,
	"limp": 1.0, "fall": 0.6, "support": 0.6, "block": 0.5, "sit": 0.3, "busy": 1.2, "draw_blade": 0.8,
}
## 做完以後留著的位移或姿勢（到事件結束才還原）。
const PERSIST := ["hop_away", "nuzzle", "fall", "support", "block", "sit", "draw_blade"]

var acts: Dictionary = {}       # id -> {action, t0, dur, dir, dist}
var held: Dictionary = {}       # id -> {offset, pose}


func start(id: String, action: String, from_pos: Vector2, target_pos: Variant, now: float) -> float:
	var dir := Vector2.RIGHT
	var dist := Vector2.ZERO
	if target_pos is Vector2:
		dist = (target_pos as Vector2) - from_pos
		if dist.length() > 0.1:
			dir = dist.normalized()
	var dur: float = DURATION.get(action, 0.5)
	acts[id] = {"action": action, "t0": now, "dur": dur, "dir": dir, "dist": dist}
	return dur


func clear() -> void:
	acts.clear()
	held.clear()


func _progress(id: String, now: float) -> float:
	var a: Dictionary = acts[id]
	return clampf((now - float(a["t0"])) / float(a["dur"]), 0.0, 1.0)


## 這個人現在要畫在原位加多少位移。
func offset(id: String, now: float, cell: float) -> Vector2:
	var base: Vector2 = held.get(id, {}).get("offset", Vector2.ZERO)
	if not acts.has(id):
		return base
	var a: Dictionary = acts[id]
	var t := _progress(id, now)
	var dir: Vector2 = a["dir"]
	var out := Vector2.ZERO
	match a["action"]:
		"throw":
			out = dir * 8.0 * sin(PI * t)
		"hand":
			out = dir * 12.0 * sin(PI * t)
		"catch":
			out = Vector2(0, -5.0 * sin(PI * t))
		"hop_away":
			out = -dir * cell * 1.5 * t + Vector2(0, -16.0 * sin(PI * t))
		"nuzzle":
			var reach: Vector2 = a["dist"] - dir * cell * 0.6
			out = reach * minf(1.0, t * 1.6) + Vector2(3.0 * sin(t * 20.0), 0)
		"wave", "blow":
			out = Vector2(0, -3.0 * absf(sin(t * TAU * 2.0)))
		"look_up":
			out = Vector2(0, -3.0 * sin(PI * t))
		"look_down":
			out = Vector2(0, 3.0 * sin(PI * t))
		"limp":
			out = Vector2(2.0 * sin(t * TAU * 1.5), -4.0 * absf(sin(t * TAU * 1.5)))
		"support":
			out = dir * 14.0 * t
		"block":
			out = dir * 10.0 * t
		"sit":
			out = Vector2(0, 10.0 * t)
		"busy":
			out = Vector2(2.0 * sin(t * TAU * 6.0), 0)
	if t >= 1.0 and PERSIST.has(a["action"]):
		var h: Dictionary = held.get(id, {"offset": Vector2.ZERO, "pose": ""})
		h["offset"] = base + out
		if a["action"] == "fall":
			h["pose"] = "fall"
		h["action"] = a["action"]
		h["t0"] = a["t0"]
		held[id] = h
		acts.erase(id)
		return h["offset"]
	if t >= 1.0:
		acts.erase(id)
		return base
	return base + out


## 這個人現在在做的動作（做完留著的也算）：{action, t0}；沒有回傳空字典。給有動作圖的人播對應的那段動畫。
func current(id: String) -> Dictionary:
	if acts.has(id):
		return {"action": acts[id]["action"], "t0": acts[id]["t0"]}
	var h: Dictionary = held.get(id, {})
	if h.has("action"):
		return {"action": h["action"], "t0": h["t0"]}
	return {}


## 有動作圖時，這些動作的位移、旋轉由圖自己表現（坐下、忙、跛行、倒地），不再另外移動或轉。
const DRAWN_BY_ART := ["sit", "busy", "limp", "fall"]


## 倒地的人轉 90 度。
func rotation(id: String, now: float) -> float:
	if held.get(id, {}).get("pose", "") == "fall":
		return -PI / 2.0
	if acts.has(id) and acts[id]["action"] == "fall":
		return -PI / 2.0 * _progress(id, now)
	return 0.0


func tint(id: String, now: float) -> Color:
	if held.get(id, {}).get("pose", "") == "fall":
		return Color(0.75, 0.75, 0.8)
	if not acts.has(id):
		return Color.WHITE
	match acts[id]["action"]:
		"catch", "draw_blade":
			var t := _progress(id, now)
			return Color.WHITE.lerp(Color(1.6, 1.5, 1.2), sin(PI * t))
		"freeze":
			return Color(0.85, 0.85, 0.95)
	return Color.WHITE


## 頭上的小符號：看、停住是「……」，吹是「♪」，持刀是一道刀光。
func mark(id: String, now: float) -> String:
	if not acts.has(id):
		return ""
	match acts[id]["action"]:
		"look", "freeze":
			return "……"
		"blow":
			return "♪"
		"draw_blade":
			return "鏘"
	return ""


## 丟、遞的東西在空中的位置；沒有回傳 null。
func flying(id: String, now: float, from_pos: Vector2) -> Variant:
	if not acts.has(id) or not acts[id]["action"] in ["throw", "hand"]:
		return null
	var a: Dictionary = acts[id]
	var t := _progress(id, now)
	var share := 1.0 if a["action"] == "throw" else 0.6
	var p := from_pos + (a["dist"] as Vector2) * t * share
	return p + Vector2(0, -24.0 * sin(PI * t))
