class_name CombatAI
extends RefCounted
## 敵人 AI（docs/design/09 第 4.5 節）和模擬用的我方「簡單貪婪打法」（第 3.9 節）。
## 列出「走到哪一格 × 用哪一招 × 打哪些人」，每組打分選最高；同分時走最少步 → 打氣血低的 → id。
## 結果不含亂數。

var combat: Combat


func _init(c: Combat) -> void:
	combat = c


# ---------------------------------------------------------------- 共用

## 回傳 [{cell, steps, skill, strike}]
func options(f: Fighter) -> Array:
	var out: Array = []
	var reach := combat.board.reachable(f, combat.fighters)
	var cells: Array = reach.keys()
	cells.append(f.cell)
	for cell: Vector2i in cells:
		var context := {"adjacent_enemy": combat.board.adjacent_enemy(f, cell, combat.fighters)}
		for s: String in f.usable_skills(context):
			if Fighter.skill_data(s).get("shape", "") == "self":
				continue
			for strike: Dictionary in _strikes_from(f, cell, s):
				if f.forced_skill != "" and combat.hostage.has("taker") and strike["targets"][0].id != combat.hostage["taker"]:
					continue
				out.append({"cell": cell, "steps": int(reach.get(cell, 0)), "skill": s, "strike": strike})
	return out


## 招式範圍要以出招時的位置算，所以暫時把人放到那一格。
func _strikes_from(f: Fighter, cell: Vector2i, s: String) -> Array:
	var keep := f.cell
	f.cell = cell
	var list := combat.board.strikes(f, cell, s, combat.fighters)
	f.cell = keep
	return list


func _preview(f: Fighter, t: Fighter, s: String, from_cell: Vector2i) -> Dictionary:
	var keep := f.cell
	f.cell = from_cell
	var p := CombatFormulas.preview(f, t, s, from_cell, combat.ctx())
	f.cell = keep
	return p


func _execute(f: Fighter, o: Dictionary) -> float:
	combat.move_to(f, o["cell"])
	return combat.attack(f, o["skill"], o["strike"])


func _approach(f: Fighter, target: Fighter, leash: Callable = Callable()) -> float:
	var reach := combat.board.reachable(f, combat.fighters)
	reach[f.cell] = 0
	var dist := combat.board.distance_map(target.cell)
	var threat := _threat_fn(f)
	var best: Vector2i = f.cell
	var key: Array = []
	for c: Vector2i in reach:
		# 護衛走不進範圍時先往被護衛的人靠，再朝目標
		var outside := 0 if not leash.is_valid() else int(leash.call(c))
		var k := [outside, int(dist.get(c, 999)), threat.call(c), int(reach[c]), c.y, c.x]
		if key.is_empty() or k < key:
			key = k
			best = c
	combat.move_to(f, best)
	combat.face(f, CombatBoard.step_toward(f.cell, target.cell))
	return combat.wait(f) if best == f.cell else float(DataLibrary.balance()["recovery"]["move_only"])


## 受威脅 R 的原料：對手下一輪大概能打到這格的期望傷害總和。
func _threat_fn(f: Fighter) -> Callable:
	var foes := combat.foes_of(f)
	var info: Array = []
	for o: Fighter in foes:
		var reach := combat.board.reachable(o, combat.fighters)
		reach[o.cell] = 0
		var best_e := 0.0
		var max_range := 1
		for s: String in o.usable_skills({}):
			var sk: Dictionary = Fighter.skill_data(s)
			var shape: String = sk.get("shape", "single")
			var rng_: int = int({"single": 1, "line2": 2, "row3": 2, "around8": 2, "ranged": 5, "dash": 4}.get(shape, 1))
			max_range = maxi(max_range, rng_)
			var keep := f.facing
			f.facing = CombatBoard.step_toward(f.cell, o.cell)
			var p := CombatFormulas.preview(o, f, s, f.cell + f.facing, combat.ctx())
			f.facing = keep
			best_e = maxf(best_e, CombatFormulas.expected(p))
		info.append({"cells": reach.keys(), "range": max_range, "e": best_e})
	return func(c: Vector2i) -> float:
		var total := 0.0
		for i: Dictionary in info:
			for r: Vector2i in i["cells"]:
				if CombatBoard.manhattan(r, c) <= int(i["range"]):
					total += float(i["e"])
					break
		return total


# ---------------------------------------------------------------- 敵人

func play_enemy(f: Fighter) -> float:
	var prof: Dictionary = DataLibrary.ai_profile(f.ai)
	var bal: Dictionary = DataLibrary.balance()
	var ai_bal: Dictionary = bal["ai"]
	var w_pos := float(prof.get("w_pos", 1.0)) * float(bal["difficulty"][combat.difficulty]["ai_position"])
	var threat := _threat_fn(f) if float(prof.get("w_risk", 0)) > 0 else Callable()
	# 沈鐸這類「進第二階段才集中打」的統領：第一階段打最近的人，沒有集中加成（設計書 4.7）
	if prof.get("focus_after_phase2", false) and not combat.in_phase2(f.id):
		prof = prof.duplicate()
		prof.erase("focus")
		prof.erase("focus_bonus")
		prof.erase("slow_focus_bonus")
		prof["target"] = "nearest"
	var leash := _leash(f, prof)
	var focus := _focus_target(f, prof)
	var best: Dictionary = {}
	var best_key: Array = []
	var hold := bool(f.actor.get("hold", false))   # 守在原地不動的（屋簷上的弩手）：只從原地出手
	for o: Dictionary in options(f):
		if leash.is_valid() and int(leash.call(o["cell"])) > 0:
			continue
		if hold and o["cell"] != f.cell:
			continue
		var from_cell: Vector2i = o["strike"]["land"] if Fighter.skill_data(o["skill"]).get("shape", "") == "dash" else o["cell"]
		var score := 0.0
		var min_hp := 1 << 20
		for t: Fighter in o["strike"]["targets"]:
			var p := _preview(f, t, o["skill"], from_cell)
			var e := CombatFormulas.expected(p)
			score += float(prof.get("w_dmg", 1)) * minf(e, t.hp)
			if e >= float(ai_bal["kill_threshold"]) * t.hp:
				score += float(prof.get("w_kill", 1)) * float(ai_bal["kill_bonus"])
			score += float(prof.get("w_status", 1)) * _status_value(f, t, o["skill"], p["side"])
			var pos := 0.0
			pos += float(ai_bal["position"].get(p["side"], 0))
			if p["flanked"] or CombatFormulas.is_flanked(f, t, from_cell, combat.fighters):
				pos += float(ai_bal["position"]["flank"])
			score += w_pos * pos
			score += _type_bonus(f, prof, t, o, focus)
			min_hp = mini(min_hp, t.hp)
		if combat.board.shallow(o["cell"]):
			score += w_pos * float(ai_bal["position"]["shallow"])
		if threat.is_valid():
			score -= float(prof.get("w_risk", 0)) * threat.call(o["cell"]) / maxf(1.0, f.hp) * float(ai_bal["risk_scale"])
		if prof.has("keep_distance"):
			var near := 99
			for t: Fighter in combat.foes_of(f):
				near = mini(near, CombatBoard.manhattan(t.cell, o["cell"]))
			if near < int(prof["keep_distance"]) and Fighter.skill_data(o["skill"]).get("shape", "") == "ranged":
				score -= 10.0
		var key := [-score, int(o["steps"]), min_hp, String(o["strike"]["targets"][0].id), o["skill"], o["cell"].y, o["cell"].x]
		if best_key.is_empty() or _less(key, best_key):
			best_key = key
			best = o
	if not best.is_empty():
		return _execute(f, best)
	if focus == null or hold:
		return combat.wait(f)
	return _approach(f, focus, leash)


func _less(a: Array, b: Array) -> bool:
	for i in a.size():
		if typeof(a[i]) == TYPE_FLOAT and typeof(b[i]) == TYPE_FLOAT and absf(a[i] - b[i]) < 0.0001:
			continue
		if a[i] == b[i]:
			continue
		return a[i] < b[i]
	return false


func _status_value(f: Fighter, t: Fighter, s: String, side: String) -> float:
	var values: Dictionary = DataLibrary.balance()["ai"]["status_value"]
	var total := 0.0
	for e: Dictionary in Fighter.skill_data(s).get("effects", []):
		var st: String = e["status"]
		if e.get("when", "") == "back" and side != "back":
			continue
		if t.has_status(st):
			continue
		if st == "broken_weapon" and (t.weapon_type == "unarmed" or t.weapon_broken()):
			continue
		total += float(values.get(st, 0)) * CombatFormulas.status_chance(e, t, side) / 100.0
	return total


func _type_bonus(f: Fighter, prof: Dictionary, t: Fighter, o: Dictionary, focus: Fighter) -> float:
	var bonus := 0.0
	var sk: Dictionary = Fighter.skill_data(o["skill"])
	if prof.has("low_hp_bonus"):
		bonus += float(prof["low_hp_bonus"]) * (1.0 - t.hp_ratio())
	if prof.has("focus_bonus") and focus != null and t == focus:
		bonus += float(prof["focus_bonus"])
	if prof.has("slow_focus_bonus") and t == focus and not t.has_status("slow"):
		for e: Dictionary in sk.get("effects", []):
			if e["status"] == "slow":
				bonus += float(prof["slow_focus_bonus"])
	if prof.has("pull_into_allies_bonus") and int(sk.get("pull", 0)) > 0:
		var dest := t.cell + CombatBoard.step_toward(t.cell, o["cell"])
		for a: Fighter in combat.living(f.team):
			if a != f and CombatBoard.manhattan(a.cell, dest) == 1:
				bonus += float(prof["pull_into_allies_bonus"])
				break
	if prof.has("fire_cluster_bonus") and sk.get("fire_cell", false):
		for a: Fighter in combat.living(t.team):
			if a != t and CombatBoard.manhattan(a.cell, t.cell) == 1:
				bonus += float(prof["fire_cluster_bonus"])
				break
	if prof.has("lit_target_bonus") and combat.board.dark_rule and combat.board.lit(t.cell):
		bonus += float(prof["lit_target_bonus"])
	if prof.has("ward_attacker_bonus"):
		var ward := combat.find(prof["leash"]["ward"])
		if ward and ward.alive() and CombatBoard.manhattan(ward.cell, t.cell) == 1:
			bonus += float(prof["ward_attacker_bonus"])
	return bonus


func _leash(f: Fighter, prof: Dictionary) -> Callable:
	if not prof.has("leash"):
		return Callable()
	var ward := combat.find(prof["leash"]["ward"])
	if ward == null or not ward.alive():
		return Callable()
	var radius := int(prof["leash"]["radius"])
	# 回傳超出範圍幾格；0 表示在範圍內
	return func(c: Vector2i) -> int:
		return maxi(0, CombatBoard.manhattan(c, ward.cell) - radius)


## 沒有能打的組合時要朝誰走。
func _focus_target(f: Fighter, prof: Dictionary) -> Fighter:
	var foes := combat.foes_of(f)
	if foes.is_empty():
		return null
	var focus_id: String = f.ai_focus if f.ai_focus != "" else String(prof.get("focus", ""))
	if focus_id != "":
		var t := combat.find(focus_id)
		if t and t.alive():
			return t
	match prof.get("target", "nearest"):
		"lowest_hp_ratio":
			foes.sort_custom(func(a, b): return [a.hp_ratio(), a.id] < [b.hp_ratio(), b.id])
			return foes[0]
		"adjacent_to_ward":
			var ward := combat.find(prof["leash"]["ward"])
			if ward and ward.alive():
				foes.sort_custom(func(a, b): return [CombatBoard.manhattan(a.cell, ward.cell), a.id] < [CombatBoard.manhattan(b.cell, ward.cell), b.id])
				return foes[0]
	var dist := combat.board.distance_map(f.cell)
	foes.sort_custom(func(a, b): return [int(dist.get(a.cell, 999)), a.id] < [int(dist.get(b.cell, 999)), b.id])
	return foes[0]


# ---------------------------------------------------------------- 我方簡單貪婪打法

## 打得死人就先打氣血最低的那個；打不死就打氣血最低的目標；氣血低於 40% 吃金創藥；
## 不守勢、不刻意繞背（docs/design/09 第 3.9 節）。
func play_greedy(f: Fighter) -> float:
	var c := greedy_choice(f)
	match c["kind"]:
		"item":
			return combat.use_item(f, c["item"])
		"attack":
			return _execute(f, c["option"])
		"self":
			return combat.self_skill(f, c["skill"], c["cell"])
		"move":
			combat.move_to(f, c["cell"])
			combat.face_nearest_foe(f)
			return combat.wait(f) if c["cell"] == c["from"] else float(DataLibrary.balance()["recovery"]["move_only"])
	return combat.wait(f)


## 序章模擬用（sim_greedy = multi）：打不到人時，有瞬移的自身招（無燈）就閃到目標背後那一側。
func _blink_toward(f: Fighter, tgt: Fighter) -> Dictionary:
	if combat.battle.get("sim_greedy", "") != "multi":
		return {}
	for s: String in f.usable_skills():
		var sk: Dictionary = Fighter.skill_data(s)
		var reach := int(sk.get("blink", 0))
		if sk.get("shape", "") != "self" or reach < 3:
			continue
		var best := Vector2i(-1, -1)
		var key: Array = []
		for dx in range(-reach, reach + 1):
			for dy in range(-reach, reach + 1):
				var c := f.cell + Vector2i(dx, dy)
				if absi(dx) + absi(dy) > reach or not combat.board.free_cell(c, combat.fighters):
					continue
				var behind := 0 if c == tgt.cell - tgt.facing else 1
				var k := [CombatBoard.manhattan(c, tgt.cell), behind, c.y, c.x]
				if key.is_empty() or k < key:
					key = k
					best = c
		if best.x >= 0 and CombatBoard.manhattan(best, tgt.cell) < CombatBoard.manhattan(f.cell, tgt.cell):
			return {"kind": "self", "skill": s, "cell": best}
	return {}


## 貪婪打法要做什麼，不執行：{kind: item|attack|move|wait, ...}。自動試打的工具也用它。
func greedy_choice(f: Fighter) -> Dictionary:
	if f.hp < 0.4 * f.max_hp() and int(f.items.get("jinchuang_yao", 0)) > 0 and f.forced_skill == "":
		return {"kind": "item", "item": "jinchuang_yao"}
	var opts: Array = []
	for o: Dictionary in options(f):
		var from_cell: Vector2i = o["strike"]["land"] if Fighter.skill_data(o["skill"]).get("shape", "") == "dash" else o["cell"]
		var total := 0.0
		var kills: Array = []
		var min_hp := 1 << 20
		for t: Fighter in o["strike"]["targets"]:
			var p := _preview(f, t, o["skill"], from_cell)
			total += minf(p["damage"], t.hp) * p["hit"] / 100.0
			if p["damage"] >= t.hp:
				kills.append(t.hp)
			min_hp = mini(min_hp, t.hp)
		o["total"] = total
		o["kills"] = kills
		o["min_hp"] = min_hp
		opts.append(o)
	if opts.is_empty():
		var foes := combat.foes_of(f)
		if foes.is_empty():
			return {"kind": "wait"}
		foes.sort_custom(func(a, b): return [CombatBoard.manhattan(a.cell, f.cell), a.id] < [CombatBoard.manhattan(b.cell, f.cell), b.id])
		var tgt: Fighter = foes[0]
		var blink := _blink_toward(f, tgt)
		if not blink.is_empty():
			return blink
		var reach := combat.board.reachable(f, combat.fighters)
		reach[f.cell] = 0
		var best: Vector2i = f.cell
		var key: Array = []
		for c: Vector2i in reach:
			var k := [CombatBoard.manhattan(c, tgt.cell), int(reach[c]), c.y, c.x]
			if key.is_empty() or k < key:
				key = k
				best = c
		return {"kind": "move", "cell": best, "from": f.cell}
	var chosen: Dictionary = {}
	var ck: Array = []
	for o: Dictionary in opts:
		var k: Array
		if combat.battle.get("sim_greedy", "") == "multi":
			# 序章用：一招能倒幾個優先，再看總傷害（全盛期的範圍招才會被選到）
			k = [0 if not o["kills"].is_empty() else 1, -o["kills"].size(), -o["total"], int(o["steps"])]
		elif not o["kills"].is_empty():
			k = [0, o["kills"].min(), -o["total"], int(o["steps"])]
		else:
			k = [1, o["min_hp"], -o["total"], int(o["steps"])]
		if ck.is_empty() or k < ck:
			ck = k
			chosen = o
	return {"kind": "attack", "option": chosen}
