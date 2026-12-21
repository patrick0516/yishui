class_name CombatFormulas
extends RefCounted
## 傷害、命中、格擋、暴擊（ADR 0017，docs/design/09 第 3.4 節）。
## preview() 不擲骰，給 AI、畫面上的預估和測試；roll() 用同一份預估擲骰。


## 一招打一個人的預估。ctx：board、fighters、difficulty、enemy_dmg。
static func preview(att: Fighter, def: Fighter, skill_id: String, from_cell: Vector2i, ctx: Dictionary) -> Dictionary:
	var bal: Dictionary = DataLibrary.balance()
	var sk: Dictionary = Fighter.skill_data(skill_id)
	var board: CombatBoard = ctx.get("board")
	var art_id: String = sk.get("art", "")
	var inner := float(sk.get("inner", 0.0))
	var cheng := att.skill_cheng(skill_id) if skill_id != "unarmed" else 1
	var weapon_kind: String = sk.get("weapon", "blade")
	if att.weapon_broken():
		weapon_kind = "unarmed"

	var a_outer := att.outer_attack(weapon_kind)
	var a_inner := float(att.stats["inner_attack"])
	var attack := (a_outer * (1.0 - inner) + a_inner * inner) * att.attack_mult()
	var defense := def.outer_defense() * (1.0 - inner) + float(def.stats["inner_defense"]) * inner

	var side := CombatBoard.side_of(from_cell, def)
	var facing: Dictionary = bal["facing"][side]
	var dmg_k := float(bal["damage"]["defense_k"])
	var dmg := attack * float(sk.get("power", 1.0)) * (1.0 + float(bal["damage"]["cheng_bonus"]) * (cheng - 1)) \
		* dmg_k / (dmg_k + defense) * float(facing["dmg"])

	# 招式寫明的特殊加成
	var special := 1.0
	var bonus_vs: Dictionary = sk.get("bonus_vs_status", {})
	for st: String in bonus_vs:
		if def.has_status(st):
			special *= float(bonus_vs[st])
	var flanked := false
	if art_id != "":
		var passive: Dictionary = DataLibrary.art(art_id).get("passive", {})
		if passive.has("flank_bonus") and is_flanked(att, def, from_cell, ctx.get("fighters", [])):
			special *= float(passive["flank_bonus"])
			flanked = true
	dmg *= special
	var cls: Dictionary = bal["enemy_class"].get(att.klass, {})
	dmg *= float(cls.get("dmg", 1.0))
	if att.team == "enemy":
		dmg *= float(ctx.get("enemy_dmg", 1.0))

	# 命中
	var trait_ctx := {"art": art_id, "ignore_traits": att.flags.get("ignores_traits", [])}
	var eva := float(def.stats["evasion"]) * float(facing["eva"]) + def.status_evasion_bonus() \
		+ def.trait_value("evasion_add", trait_ctx)
	if board and board.shallow(def.cell):
		eva += float(bal["hit"]["shallow_evasion"])
	var hit := 100.0
	if not (sk.get("hit") is String and sk["hit"] == "sure"):
		var acc := float(att.stats["accuracy"]) + cheng + att.accuracy_bonus()
		hit = float(sk.get("hit", 90)) + float(bal["hit"]["k"]) * (acc - eva)
		if board and sk.get("shape", "") == "ranged" and not board.lit(def.cell):
			hit -= float(bal["hit"]["dark_ranged_penalty"])
		hit = clampf(hit, float(bal["hit"]["min"]), float(bal["hit"]["max"]))

	# 格擋與暴擊
	var block := 0.0
	if not def.weapon_broken():
		block = (float(def.stats["block"]) + def.status_block_bonus() + def.trait_value("block_add", trait_ctx)) \
			* float(facing["block"])
	var crit := float(att.stats["crit"]) + float(sk.get("crit_bonus", 0))
	if att.has_status("wudeng_crit") and skill_id != "unarmed":
		crit = 100.0   # 無燈之後的下一刀必定暴擊
	return {
		"damage": dmg, "hit": hit, "block": clampf(block, 0.0, 100.0), "crit": clampf(crit, 0.0, 100.0),
		"side": side, "flanked": flanked, "attack": attack, "defense": defense,
	}


## 期望傷害 E（docs/design/09 第 4.5 節）。
static func expected(p: Dictionary) -> float:
	return float(p["damage"]) * float(p["hit"]) / 100.0 * (1.0 + float(p["crit"]) / 100.0 * 0.5 - float(p["block"]) / 100.0 * 0.5)


## 擲骰：先命中，命中後判格擋，沒格擋才判暴擊。回傳 {result, damage}。
static func roll(p: Dictionary, rng: RandomNumberGenerator, force_hit: bool = false) -> Dictionary:
	var bal: Dictionary = DataLibrary.balance()["damage"]
	if not force_hit and rng.randf() * 100.0 >= float(p["hit"]):
		return {"result": "miss", "damage": 0}
	var v: Array = bal["variance"]
	var dmg := float(p["damage"]) * rng.randf_range(float(v[0]), float(v[1]))
	var result := "hit"
	if rng.randf() * 100.0 < float(p["block"]):
		dmg *= float(bal["block_mult"])
		result = "block"
	elif rng.randf() * 100.0 < float(p["crit"]):
		dmg *= float(bal["crit_mult"])
		result = "crit"
	return {"result": result, "damage": maxi(int(bal["min"]), roundi(dmg))}


## 合圍：攻擊者對面（隔著目標）站著攻擊者的同伴。
static func is_flanked(att: Fighter, def: Fighter, from_cell: Vector2i, fighters: Array) -> bool:
	var opposite := def.cell * 2 - from_cell
	for o: Fighter in fighters:
		if o != att and o.alive() and o.team == att.team and o.cell == opposite:
			return true
	return false


## 狀態實際上身的機率 = 寫的機率 × (1 − 抗性)。
static func status_chance(effect: Dictionary, target: Fighter, side: String) -> float:
	var chance := float(effect.get("chance", 0))
	var by_class: Dictionary = effect.get("chance_vs", {})
	if by_class.has(target.klass):
		chance = float(by_class[target.klass])
	if side == "back":
		chance += float(effect.get("back_bonus", 0))
	return clampf(chance * (1.0 - float(target.stats["resist"]) / 100.0), 0.0, 100.0)
