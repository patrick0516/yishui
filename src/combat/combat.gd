class_name Combat
extends RefCounted
## 一場戰鬥的規則：時間軸、行動、狀態結算、劇情觸發、勝敗（ADR 0017）。
## 不碰畫面；每件事寫進 events，戰鬥場景照順序演出。

var battle: Dictionary = {}
var board := CombatBoard.new()
var fighters: Array = []
var rng := RandomNumberGenerator.new()
var difficulty: String = "normal"
var flags: Dictionary = {}           # 劇情旗標（warned_villagers 之類）
var events: Array = []
var result: String = ""              # "" 還在打、"victory"、"defeat"
var total_actions: int = 0
var hostage: Dictionary = {}
var _fired_triggers: Dictionary = {}
var _spawned_waves: Dictionary = {}
var _phase2_done: Dictionary = {}
var _bal: Dictionary = {}
var _seal_steps_done: int = 0           # 封燈（序章青雀號）已經封了幾步
var _enemies_seen: int = 0              # 上過場的敵人數（給「天下第一」潰逃算比例）


## party：角色 id → 覆寫（level、arts、items…）；沒寫的照 data/actors。
func setup(battle_data: Dictionary, party: Dictionary = {}, story_flags: Dictionary = {}, seed: int = 0, diff: String = "normal") -> void:
	_bal = DataLibrary.balance()
	battle = battle_data
	flags = story_flags.duplicate()
	difficulty = diff
	rng.seed = seed
	board.load_from(battle)
	fighters.clear()
	for u: Dictionary in battle.get("units", []):
		if _unit_allowed(u):
			_add_unit(u, party, 4)
	var items: Dictionary = battle.get("items", {})
	for f: Fighter in fighters:
		if items.has(f.actor_id) and not party.get(f.actor_id, {}).has("items"):
			f.items = items[f.actor_id].duplicate()
		var locked_by: Dictionary = battle.get("locked_skills", {})
		var locked: Array = locked_by.get(f.id, locked_by.get(f.actor_id, []))   # 照單位 id 或角色 id
		for s: String in locked:
			f.locked_skills[s] = true
	# 開戰時絕招已經集滿（序章韋宅教學）
	var start_qi: Dictionary = battle.get("start_qi", {})
	for id: String in start_qi:
		var who := find(id)
		if who:
			who.qi = int(start_qi[id])
	# 被偷襲：沒有先發制人時，敵人先手
	var ambush: Dictionary = battle.get("ambush", {})
	if not ambush.is_empty() and not flags.get(String(ambush.get("unless_flag", "")), false):
		for f: Fighter in living("enemy"):
			f.ct += float(_bal["action_gate"])
	_emit({"type": "start", "battle": battle.get("id", "")})
	_fear_aura(living("enemy"))


func _add_unit(u: Dictionary, party: Dictionary, start_mult: int) -> Fighter:
	var over: Dictionary = party.get(u["actor"], {}).duplicate(true)
	var items_over: Variant = over.get("items", null)
	over.erase("items")
	var f := Fighter.from_actor(u["actor"], over)
	f.id = u.get("id", u["actor"])
	f.team = u.get("team", f.team)
	f.cell = board.nearest_free(Vector2i(u["cell"][0], u["cell"][1]), fighters)
	f.facing = _facing_from(u.get("facing", "left" if f.team == "enemy" else "right"))
	if f.team == "enemy":
		_enemies_seen += 1
	if u.get("hold", false):
		f.actor["hold"] = true   # 守在原地（屋簷上的弩手）
	if items_over != null:
		f.items = (items_over as Dictionary).duplicate()
	if over.has("hp"):
		f.hp = int(over["hp"])
	if over.has("mp"):
		f.mp = int(over["mp"])
	var sc: Dictionary = _bal["start_ct"]
	f.ct = f.speed() * start_mult + (rng.randi_range(0, int(sc["random_max"])) if start_mult == int(sc["speed_mult"]) else 0)
	fighters.append(f)
	return f


static func _facing_from(name_: String) -> Vector2i:
	match name_:
		"left": return Vector2i.LEFT
		"up": return Vector2i.UP
		"down": return Vector2i.DOWN
	return Vector2i.RIGHT


## 單位的 if_flag／unless_flag（skip_if_flag 是舊寫法，等於 unless_flag）：照劇情旗標決定這個人上不上場。
func _unit_allowed(u: Dictionary) -> bool:
	if u.has("if_flag") and not flags.get(String(u["if_flag"]), false):
		return false
	for key in ["unless_flag", "skip_if_flag"]:
		if u.has(key) and flags.get(String(u[key]), false):
			return false
	return true


## 燭心訣（全本）十成：開戰（和每一波援兵上場）時，敵人全體畏懼。
func _fear_aura(targets: Array) -> void:
	for p: Fighter in living("player"):
		if float(p.stats.get("fear_aura", 0.0)) <= 0.0:
			continue
		for t: Fighter in targets:
			if t.team != p.team and not t.has_status("fear"):
				_apply_status(t, "fear", p)
		return


func _emit(e: Dictionary) -> void:
	events.append(e)


func enemy_dmg() -> float:
	return float(_bal["difficulty"][difficulty]["enemy_dmg"])


func ctx() -> Dictionary:
	return {"board": board, "fighters": fighters, "enemy_dmg": enemy_dmg()}


func find(id: String) -> Fighter:
	for f: Fighter in fighters:
		if f.id == id:
			return f
	return null


func living(team: String = "") -> Array:
	var out: Array = []
	for f: Fighter in fighters:
		if f.alive() and (team == "" or f.team == team):
			out.append(f)
	return out


func foes_of(f: Fighter) -> Array:
	return living("enemy" if f.team == "player" else "player")


# ---------------------------------------------------------------- 時間軸

## 推進時間軸，回傳下一個輪到的人（已扣 1000）。
func next_actor() -> Fighter:
	var gate := float(_bal["action_gate"])
	var alive_list := living()
	if alive_list.is_empty():
		return null
	while true:
		var best: Fighter = null
		for f: Fighter in alive_list:
			if f.ct >= gate and (best == null or f.ct > best.ct):
				best = f
		if best != null:
			best.ct -= gate
			return best
		for f: Fighter in alive_list:
			f.ct += f.speed()
	return null


## 接下來 n 次輪到誰，照目前數值推算，不擲骰。
func preview_order(n: int = 8) -> Array:
	var gate := float(_bal["action_gate"])
	var sim := {}
	var alive_list := living()
	for f: Fighter in alive_list:
		sim[f] = f.ct
	var out: Array = []
	var guard := 0
	while out.size() < n and not alive_list.is_empty() and guard < 10000:
		guard += 1
		var best: Fighter = null
		for f: Fighter in alive_list:
			if sim[f] >= gate and (best == null or sim[f] > sim[best]):
				best = f
		if best != null:
			sim[best] -= gate
			out.append(best)
		else:
			for f: Fighter in alive_list:
				sim[f] += f.speed()
	return out


# ---------------------------------------------------------------- 回合開始

## 輪到時的結算：持續傷害 → 狀態次數 → 冷卻 → 回內力 → 氣。
## 回傳 false 表示這次輪到沒有行動（倒下、眩暈、撤退或劇情佔住）。
func begin_turn(f: Fighter) -> bool:
	f.actions += 1
	total_actions += 1
	_emit({"type": "turn", "actor": f.id})
	# 到下次輪到就解除的狀態
	for st: String in f.statuses.keys():
		if DataLibrary.status(st).get("until", "") == "next_turn":
			f.statuses.erase(st)
	if board.fires.has(f.cell):
		_apply_status(f, "burn", null)
	for st: String in ["bleed", "burn"]:
		if f.has_status(st):
			var sd: Dictionary = DataLibrary.status(st)
			var loss := maxi(int(sd["dot_min"]), roundi(f.max_hp() * float(sd["dot_ratio"])))
			f.hp -= loss
			_emit({"type": "dot", "actor": f.id, "status": st, "damage": loss})
			if f.hp <= 0:
				_on_down(f, null)
				return false
	var stunned := f.has_status("stun")
	for st: String in f.statuses.keys():
		var left: int = f.statuses[st]
		if left > 0:
			left -= 1
			if left <= 0:
				f.statuses.erase(st)
				_emit({"type": "status_end", "actor": f.id, "status": st})
			else:
				f.statuses[st] = left
	for s: String in f.cooldowns.keys():
		f.cooldowns[s] = maxi(0, int(f.cooldowns[s]) - 1)
	f.mp = mini(f.max_mp(), f.mp + int(f.stats["mp_regen"]))
	_gain_qi(f, int(_bal["qi"]["turn"]))
	_tick_fires(f)
	_seal_step(f)
	# 畏懼：小兵可能嚇得這一回合不敢出手；倒下一半以後有機率轉身逃走（「天下第一」）
	if f.team == "enemy" and f.has_status("fear"):
		if _rout_active(f) and rng.randf() * 100.0 < _rout_chance(f):
			f.retreated = true
			_emit({"type": "flee", "actor": f.id})
			_check_end()
			return false
		var skip: Dictionary = DataLibrary.status("fear").get("skip_chance", {})
		if rng.randf() * 100.0 < float(skip.get(f.klass, 0)):
			_emit({"type": "cower", "actor": f.id})
			f.ct += float(_bal["recovery"]["wait"])
			return false
	# 撤退（吳三）
	var retreat: Dictionary = f.actor.get("retreat", {})
	if not retreat.is_empty() and f.hp_ratio() <= float(retreat["hp_ratio"]):
		f.retreated = true
		_emit({"type": "retreat", "actor": f.id, "event": retreat.get("event", "")})
		_check_end()
		return false
	if stunned:
		_emit({"type": "stunned", "actor": f.id})
		return false
	if f.flags.get("holding_hostage", false):
		_emit({"type": "hold_hostage", "actor": f.id})
		f.ct += float(_bal["recovery"]["wait"])
		return false
	return true


func _gain_qi(f: Fighter, amount: int) -> void:
	var q: Dictionary = _bal["qi"]
	if q.get("player_only", true) and f.team != "player":
		return
	f.qi = mini(int(q["max"]), f.qi + amount)


func _tick_fires(f: Fighter) -> void:
	for c: Vector2i in board.fires.keys():
		if board.fires[c]["owner"] == f.id:
			board.fires[c]["left"] -= 1
			if board.fires[c]["left"] <= 0:
				board.fires.erase(c)
				_emit({"type": "fire_out", "cell": c})


# ---------------------------------------------------------------- 行動

func move_to(f: Fighter, cell: Vector2i) -> void:
	if cell == f.cell:
		return
	var from := f.cell
	f.cell = cell
	_emit({"type": "move", "actor": f.id, "from": from, "to": cell})
	if board.fires.has(cell):
		_apply_status(f, "burn", null)


func face(f: Fighter, dir: Vector2i) -> void:
	if dir != Vector2i.ZERO:
		f.facing = dir


func face_nearest_foe(f: Fighter) -> void:
	var best: Fighter = null
	for o: Fighter in foes_of(f):
		if best == null or CombatBoard.manhattan(o.cell, f.cell) < CombatBoard.manhattan(best.cell, f.cell):
			best = o
	if best:
		face(f, CombatBoard.step_toward(f.cell, best.cell))


## 出招：attacker 已經站在 cell（呼叫前先 move_to）。strike 來自 board.strikes()。
## 回傳收招值（加到 ct）。
func attack(f: Fighter, skill_id: String, strike: Dictionary) -> float:
	var sk: Dictionary = Fighter.skill_data(skill_id)
	var forced := f.forced_skill != "" and skill_id == f.forced_skill
	if sk.get("shape", "") in ["dash", "pierce"]:
		move_to(f, strike["land"])
	face(f, strike["dir"] if strike["dir"] != Vector2i.ZERO else CombatBoard.step_toward(f.cell, strike["targets"][0].cell))
	f.mp = maxi(0, f.mp - int(sk.get("mp", 0)))
	f.cooldowns[skill_id] = int(sk.get("cooldown", 0))
	if int(sk.get("qi", 0)) > 0:
		f.qi = 0
	_emit({"type": "skill", "actor": f.id, "skill": skill_id, "targets": strike["targets"].map(func(t): return t.id),
		"ultimate": sk.get("ultimate", false)})
	var from_cell := f.cell
	if sk.get("shape", "") == "pierce":
		from_cell = strike["land"] - strike["dir"] * (strike["targets"].size() + 1)   # 一路從正面砍過去
	for t: Fighter in strike["targets"]:
		for i in int(sk.get("hits", 1)):
			if t.alive():
				_hit(f, t, skill_id, from_cell, forced)
	if f.statuses.has("wudeng_crit"):
		f.statuses.erase("wudeng_crit")
	if sk.get("pull", 0) and strike["targets"].size() == 1 and strike["targets"][0].alive():
		_pull(f, strike["targets"][0])
	if sk.get("fire_cell", false):
		board.fires[strike["aim"]] = {"owner": f.id, "left": int(_bal["fire_cell_actions"])}
		_emit({"type": "fire", "cell": strike["aim"]})
	if forced:
		f.forced_skill = ""
		_free_hostage()
	_check_end()
	return float(_bal["recovery"][sk.get("speed", "mid")])


func _hit(f: Fighter, t: Fighter, skill_id: String, from_cell: Vector2i, forced: bool) -> void:
	var sk: Dictionary = Fighter.skill_data(skill_id)
	var p := CombatFormulas.preview(f, t, skill_id, from_cell, ctx())
	var r := CombatFormulas.roll(p, rng, forced)
	if r["result"] == "miss":
		_emit({"type": "miss", "actor": f.id, "target": t.id, "skill": skill_id})
		return
	# 斃命（易水・寒）：不是首領、血量已在一半以下的，一刀斃命
	var ex: Dictionary = sk.get("execute", {})
	if not ex.is_empty() and t.hp_ratio() <= float(ex.get("hp_ratio_max", 0.0)) and not (ex.get("not_class", []) as Array).has(t.klass):
		r["damage"] = maxi(int(r["damage"]), t.hp)
		r["result"] = "execute"
	# 會認輸的對手（雷七）：這一刀不會砍死，留一口氣讓玩家選收手或殺
	if t.actor.has("yield_at") and t.hp - int(r["damage"]) <= 0:
		r["damage"] = maxi(0, t.hp - 1)
	t.hp -= int(r["damage"])
	_emit({"type": "damage", "actor": f.id, "target": t.id, "skill": skill_id, "amount": r["damage"],
		"result": r["result"], "side": p["side"], "flanked": p["flanked"]})
	_gain_qi(f, int(_bal["qi"]["hit"]))
	_gain_qi(t, int(_bal["qi"]["hurt"]))
	if t.hp <= 0:
		if int(sk.get("kill_mp", 0)) > 0 and f.alive():
			f.mp = mini(f.max_mp(), f.mp + int(sk["kill_mp"]))
		_on_down(t, f)
		return
	for e: Dictionary in sk.get("effects", []):
		var st: String = e["status"]
		if e.get("when", "") == "back" and p["side"] != "back":
			continue
		if st == "broken_weapon" and (t.weapon_type == "unarmed" or t.weapon_broken()):
			continue
		var chance := 100.0 if forced else CombatFormulas.status_chance(e, t, p["side"])
		if rng.randf() * 100.0 < chance:
			if st == "knockback":
				_knockback(f, t, from_cell, int(r["damage"]))
				if not t.alive():
					return
			else:
				_apply_status(t, st, f)
				if e.has("then"):
					_apply_status(t, String(e["then"]), f)   # 剪燭・三式：兵器被削斷的這回合不能出手
	if forced:
		_apply_status(t, "stun", f)
	_check_phase2(t)


func _apply_status(t: Fighter, st: String, _by: Fighter) -> void:
	var sd: Dictionary = DataLibrary.status(st)
	t.statuses[st] = int(sd.get("duration", 1)) if not sd.has("until") else 0
	_emit({"type": "status", "actor": t.id, "status": st})


func _knockback(f: Fighter, t: Fighter, from_cell: Vector2i, dealt: int) -> void:
	var d := CombatBoard.step_toward(from_cell, t.cell)
	var n := t.cell + d
	if board.free_cell(n, fighters):
		move_to(t, n)
		_emit({"type": "knockback", "actor": t.id, "to": n})
		return
	var kb: Dictionary = _bal["knockback"]
	var extra := maxi(1, roundi(dealt * float(kb["collide_damage_ratio"])))
	t.hp -= extra
	_emit({"type": "collide", "actor": t.id, "amount": extra})
	if t.hp <= 0:
		_on_down(t, f)
		return
	if rng.randf() * 100.0 < CombatFormulas.status_chance({"chance": kb["collide_stun_chance"]}, t, "front"):
		_apply_status(t, "stun", f)


func _pull(f: Fighter, t: Fighter) -> void:
	var d := CombatBoard.step_toward(t.cell, f.cell)
	var n := t.cell + d
	if n != f.cell and board.free_cell(n, fighters):
		move_to(t, n)
		_emit({"type": "pull", "actor": t.id, "to": n})


func use_item(f: Fighter, item_id: String) -> float:
	var it: Dictionary = DataLibrary.item(item_id)
	if int(f.items.get(item_id, 0)) <= 0 or not it.get("battle", false):
		return 0.0
	f.items[item_id] = int(f.items[item_id]) - 1
	var heal := roundi(f.max_hp() * float(it.get("heal_ratio", 0.0))) + int(it.get("heal", 0))
	f.hp = mini(f.max_hp(), f.hp + heal)
	for st: String in it.get("cure", []):
		f.statuses.erase(st)
	_emit({"type": "item", "actor": f.id, "item": item_id, "heal": heal})
	return float(_bal["recovery"][it.get("recovery", "item")])


func guard(f: Fighter) -> float:
	if board.shallow(f.cell):
		return wait(f)
	_apply_status(f, "guard", f)
	return float(_bal["recovery"]["guard"])


func meditate(f: Fighter) -> float:
	f.mp = mini(f.max_mp(), f.mp + roundi(f.max_mp() * float(_bal["meditate_mp_ratio"])))
	_gain_qi(f, int(_bal["qi"]["meditate"]))
	_emit({"type": "meditate", "actor": f.id})
	return float(_bal["recovery"]["meditate"])


func wait(f: Fighter) -> float:
	_emit({"type": "wait", "actor": f.id})
	return float(_bal["recovery"]["wait"])


## 掩燈：閃避 +30、不會被背擊，並瞬移到 2 格內（不受控制區限制）。
func self_skill(f: Fighter, skill_id: String, dest: Vector2i) -> float:
	var sk: Dictionary = Fighter.skill_data(skill_id)
	f.mp = maxi(0, f.mp - int(sk.get("mp", 0)))
	f.cooldowns[skill_id] = int(sk.get("cooldown", 0))
	_emit({"type": "skill", "actor": f.id, "skill": skill_id, "targets": []})
	if CombatBoard.manhattan(dest, f.cell) <= int(sk.get("blink", 0)) and board.free_cell(dest, fighters):
		move_to(f, dest)
	if sk.has("self_status"):
		_apply_status(f, sk["self_status"], f)
	for st: String in sk.get("self_statuses", []):
		_apply_status(f, st, f)
	return float(_bal["recovery"][sk.get("speed", "mid")])


func end_turn(f: Fighter, recovery: float) -> void:
	f.ct += recovery
	_check_triggers(f)
	_check_end()


# ---------------------------------------------------------------- 倒下、觸發、勝敗

func _on_down(t: Fighter, by: Fighter) -> void:
	t.hp = 0
	_emit({"type": "down", "actor": t.id, "by": by.id if by else ""})
	if by != null and by.alive():
		_gain_qi(by, int(_bal["qi"]["kill"]))
		var heal := roundi(by.max_hp() * float(by.stats.get("kill_heal_ratio", 0.0)))
		if heal > 0:
			by.hp = mini(by.max_hp(), by.hp + heal)
			_emit({"type": "heal", "actor": by.id, "amount": heal})
		var mp_back := int(by.stats.get("kill_mp", 0.0))
		if mp_back > 0:
			by.mp = mini(by.max_mp(), by.mp + mp_back)
	if t.flags.get("holding_hostage", false):
		_free_hostage()
	_check_end()


func in_phase2(id: String) -> bool:
	return _phase2_done.has(id)


func _check_phase2(t: Fighter) -> void:
	var p2: Dictionary = t.actor.get("phase2", {})
	if p2.is_empty() or _phase2_done.has(t.id) or t.hp_ratio() >= float(p2["hp_ratio"]):
		return
	_phase2_done[t.id] = true
	var ignores: Array = t.flags.get("ignores_traits", [])
	ignores.append(p2.get("disable_trait", ""))
	t.flags["ignores_traits"] = ignores
	_emit({"type": "phase2", "actor": t.id, "line": p2.get("line", "")})


func _check_triggers(acted: Fighter) -> void:
	var list: Array = battle.get("triggers", [])
	for i in list.size():
		if _fired_triggers.has(i):
			continue
		var w: Dictionary = list[i]["when"]
		var ok := false
		if w.has("actor_actions"):
			var who := find(String(w["actor_actions"][0]))
			ok = who != null and who == acted and who.actions >= int(w["actor_actions"][1])
		elif w.has("hp_below"):
			var who2 := find(String(w["hp_below"][0]))
			ok = who2 != null and who2.hp_ratio() <= float(w["hp_below"][1])
		elif w.has("defeated_all"):
			ok = true
			for id: String in w["defeated_all"]:
				var u := find(id)
				if u != null and u.alive():
					ok = false
		# after_wave：那一波還沒上場就不算（defeated_all 裡還沒上場的人會被當成已經倒下）
		if ok and w.has("after_wave") and not _spawned_waves.has(String(w["after_wave"])):
			ok = false
		if ok:
			_fired_triggers[i] = true
			for step: Dictionary in list[i]["do"]:
				_do(step)


func _do(step: Dictionary) -> void:
	# if_flag／unless_flag：照劇情旗標決定這一步做不做（例如有提醒村人躲進祠堂，被抓的就不是阿蘭嫂）
	if step.has("if_flag") and not flags.get(String(step["if_flag"]), false):
		return
	if step.has("unless_flag") and flags.get(String(step["unless_flag"]), false):
		return
	if step.has("event"):
		_emit({"type": "story", "event": step["event"]})
	if step.has("set_flag"):
		flags[step["set_flag"]] = true
		var hero := find("hero")
		if hero and step["set_flag"] == "jianzhu_awakened":
			hero.locked_skills.erase("jianzhu")
	if step.has("hostage"):
		_take_hostage(step["hostage"])
	if step.has("force_next_skill"):
		var who := find(String(step["force_next_skill"][0]))
		if who and hostage.has("taker"):
			who.forced_skill = step["force_next_skill"][1]
	if step.has("spawn_wave"):
		_spawn_wave(step["spawn_wave"])
	if step.has("unlock_skill"):
		var who := find(String(step["unlock_skill"][0]))
		if who:
			who.locked_skills.erase(String(step["unlock_skill"][1]))
			_emit({"type": "unlock", "actor": who.id, "skill": String(step["unlock_skill"][1])})


## 挾持：最近的一名活著的刀手被放到裴照移動範圍外緣旁邊，抓住阿蘭嫂。
func _take_hostage(h: Dictionary) -> void:
	var hero := find("hero")
	var taker: Fighter = null
	for f: Fighter in living("enemy"):
		if f.actor_id == h["taker_actor"] and (taker == null or CombatBoard.manhattan(f.cell, hero.cell) < CombatBoard.manhattan(taker.cell, hero.cell)):
			taker = f
	if taker == null or hero == null:
		_emit({"type": "hostage_skipped"})
		return
	var reach := board.reachable(hero, fighters)
	var far := -1
	for c: Vector2i in reach:
		far = maxi(far, reach[c])
	var spot := Vector2i(-1, -1)
	var keys: Array = reach.keys()
	keys.sort_custom(func(a, b): return [reach[b], a.y, a.x] < [reach[a], b.y, b.x])
	for c: Vector2i in keys:
		for d in CombatBoard.DIRS:
			var n: Vector2i = c + d
			if n != hero.cell and (n == taker.cell or board.free_cell(n, fighters)) and not reach.has(n):
				spot = n
				break
		if spot.x >= 0:
			break
	if spot.x >= 0:
		move_to(taker, spot)
	taker.flags["holding_hostage"] = true
	hostage = {"taker": taker.id, "victim": h.get("victim", "")}
	_emit({"type": "hostage", "taker": taker.id, "victim": hostage["victim"], "cell": taker.cell, "text": String(h.get("text", "alan_hostage"))})


func _free_hostage() -> void:
	if hostage.is_empty():
		return
	var taker := find(hostage["taker"])
	if taker:
		taker.flags.erase("holding_hostage")
	var hero := find("hero")
	if hero:
		hero.forced_skill = ""
	_emit({"type": "hostage_freed", "victim": hostage.get("victim", "")})
	hostage = {}


func _spawn_wave(id: String) -> void:
	if _spawned_waves.has(id):
		return
	_spawned_waves[id] = true
	var w: Dictionary = battle.get("waves", {}).get(id, {})
	for l: Dictionary in w.get("light", []):
		board.lights.append({"cell": Vector2i(l["cell"][0], l["cell"][1]), "radius": int(l["radius"])})
	var spawned: Array = []
	var new_units: Array = []
	for u: Dictionary in w.get("units", []):
		if not _unit_allowed(u):
			continue
		var nf := _add_unit(u, {}, int(_bal.get("wave_start_ct_speed_mult", 2)))
		spawned.append(nf.id)
		new_units.append(nf)
	_emit({"type": "wave", "wave": id, "units": spawned})
	_fear_aura(new_units)


func _check_end() -> void:
	if result != "":
		return
	var d: Dictionary = battle.get("defeat", {})
	if d.has("down"):
		var u := find(d["down"])
		if u == null or u.hp <= 0:
			result = "defeat"
	var v: Dictionary = battle.get("victory", {})
	if result == "" and v.has("retreated"):
		var u := find(v["retreated"])
		if u != null and u.retreated:
			result = "victory"
	if result == "" and v.has("down"):
		var u := find(v["down"])
		if u != null and u.hp <= 0:
			result = "victory"
	# 打到剩一成血就停（雷七：跳出「收手」）
	if result == "" and v.has("hp_below"):
		var u := find(String(v["hp_below"][0]))
		if u != null and u.hp_ratio() <= float(v["hp_below"][1]):
			result = "victory"
			if u.hp > 0:
				_emit({"type": "spare", "actor": u.id})
	# 撐過幾次行動（青雀號）
	if result == "" and v.has("survive_actions"):
		var u := find(String(v["survive_actions"][0]))
		if u != null and u.alive() and u.actions >= int(v["survive_actions"][1]):
			result = "victory"
	if result == "" and living("enemy").is_empty() and _all_waves_spawned():
		result = "victory"
	if result != "":
		_emit({"type": "end", "result": result})


# ---------------------------------------------------------------- 序章：畏懼潰逃、封燈

## 「天下第一」：對手身上有 rout 的特質，而且上過場的敵人已經倒下或逃走一半以上。
func _rout_active(f: Fighter) -> bool:
	if battle.get("no_rout", false) or _enemies_seen <= 0:
		return false
	var has_renown := false
	for p: Fighter in living("player"):
		for t: String in p.traits:
			if DataLibrary.trait_data(t).has("rout_after"):
				has_renown = true
	if not has_renown:
		return false
	var gone := 0
	for o: Fighter in fighters:
		if o.team == "enemy" and not o.alive():
			gone += 1
	return float(gone) / float(_enemies_seen) >= _rout_rule().get("rout_after", 0.5)


func _rout_chance(f: Fighter) -> float:
	var rule := _rout_rule()
	return float(rule.get("flee_chance", {}).get(f.klass, 0))


func _rout_rule() -> Dictionary:
	for p: Fighter in living("player"):
		for t: String in p.traits:
			var td: Dictionary = DataLibrary.trait_data(t)
			if td.has("rout_after"):
				return td
	return {}


## 封燈（battle 的 fengdeng）：從 start 次行動起，每 every 次行動封一步。喝了半壺（every_if_flag）就隔久一點。
## 每一步：replace 把招式換成殘招、remove 整招拿掉、qi_cut 砍氣條、arts 換武學；內力上限、攻擊跟著往下掉。
func _seal_step(f: Fighter) -> void:
	var fd: Dictionary = battle.get("fengdeng", {})
	if fd.is_empty() or f.id != String(fd.get("actor", "hero")):
		return
	var steps: Array = fd.get("steps", [])
	if _seal_steps_done >= steps.size():
		return
	var every := int(fd.get("every", 1))
	var alt: Dictionary = fd.get("every_if_flag", {})
	for flag: String in alt:
		if flags.get(flag, false):
			every = int(alt[flag])
	var start := int(fd.get("start", 2))
	if f.actions < start or (f.actions - start) % every != 0:
		return
	var step: Dictionary = steps[_seal_steps_done]
	_seal_steps_done += 1
	var before: Array = f.skills.duplicate()
	var rep: Dictionary = step.get("replace", {})
	for i in f.skills.size():
		if rep.has(f.skills[i]):
			f.cooldowns.erase(f.skills[i])
			f.skills[i] = rep[f.skills[i]]
	for s: String in step.get("remove", []):
		f.skills.erase(s)
		f.cooldowns.erase(s)
	if step.has("qi_cut"):
		f.qi = roundi(f.qi * (1.0 - float(step["qi_cut"])))
	var arts: Dictionary = step.get("arts", {})
	for a: String in arts.get("remove", []):
		f.arts.erase(a)
	for a: String in arts.get("set", {}):
		f.arts[a] = int(arts["set"][a])
	f.seal_level += 1
	f.mp_cap_cut = minf(0.9, f.mp_cap_cut + float(_bal.get("fengdeng", {}).get("mp_cap_cut_per_seal", 0.0)))
	f.recompute()
	f.hp = mini(f.hp, f.max_hp())
	f.mp = mini(f.mp, f.max_mp())
	_emit({"type": "seal", "actor": f.id, "step": _seal_steps_done, "before": before, "after": f.skills.duplicate(),
		"line": String(step.get("line", ""))})


func seal_steps_done() -> int:
	return _seal_steps_done


func _all_waves_spawned() -> bool:
	for id: String in battle.get("waves", {}):
		if not _spawned_waves.has(id):
			return false
	return true


func outcome_flags() -> Dictionary:
	if result == "victory":
		return battle.get("on_victory", {})
	if result == "defeat":
		return battle.get("on_defeat", {})
	return {}


## 打倒（或逼退）的敵人給的經驗（docs/design/09 第 1 節）。
func exp_reward() -> int:
	var prog: Dictionary = DataLibrary.progression()
	var total := 0.0
	for f: Fighter in fighters:
		if f.team != "enemy" or (f.alive() and not f.retreated):
			continue
		var cls: Dictionary = _bal["enemy_class"].get(f.klass, {})
		total += f.level * float(prog["kill_exp"]["per_level"]) * float(cls.get("exp", 1))
	return roundi(total)


# ---------------------------------------------------------------- 自動對戰

## 雙方都交給電腦打完一場，給模擬工具和測試用。
func run_auto(max_actions: int = 300) -> String:
	var ai := CombatAI.new(self)
	while result == "" and total_actions < max_actions:
		var f := next_actor()
		if f == null:
			break
		if not begin_turn(f):
			if result == "" and f.alive():
				_check_triggers(f)
			continue
		var rec: float
		if f.team == "player":
			rec = ai.play_greedy(f)
		else:
			rec = ai.play_enemy(f)
		end_turn(f, rec)
	return result if result != "" else "timeout"
