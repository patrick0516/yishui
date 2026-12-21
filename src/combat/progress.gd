class_name CombatProgress
extends RefCounted
## 戰後成長：經驗、升級、武學升成（docs/design/09 第 1、2 節）。
## 隊伍紀錄是一個字典，存在 GameState 的旗標 combat_party 裡：
##   {角色id: {level, exp, arts: {武學: 成}, art_exp: {武學: 經驗}, traits: [...]}}
## 這裡只算數字，不碰 GameState，方便測試。


## 升到下一級需要的經驗 = round(40 × 目前等級^1.6)。
static func exp_to_next(level: int) -> int:
	var c: Dictionary = DataLibrary.progression()["exp_curve"]
	return roundi(float(c["base"]) * pow(level, float(c["power"])))


## 從 n 成升到 n+1 成需要 品階基準 × n^1.5。
static func art_exp_to_next(art_id: String, cheng: int) -> int:
	var prog: Dictionary = DataLibrary.progression()
	var tier: String = DataLibrary.art(art_id).get("tier", "basic")
	return roundi(float(prog["tier_base"][tier]) * pow(cheng, float(prog["cheng_power"])))


## 角色的成長紀錄沒有時，用 data/actors 的開場值。
static func record_for(party: Dictionary, actor_id: String) -> Dictionary:
	if party.has(actor_id):
		return party[actor_id]
	var a := DataLibrary.actor(actor_id)
	var arts := {}
	for k: String in a.get("arts", {}):
		arts[k] = int(a["arts"][k])
	return {"level": int(a.get("level", 1)), "exp": 0, "arts": arts,
		"art_exp": {}, "traits": a.get("traits", []).duplicate()}


## 給 Combat.setup 用的覆寫：等級、武學成數、特質。
static func overrides(party: Dictionary, extra_traits: Array = []) -> Dictionary:
	var out := {}
	for id: String in party:
		var r: Dictionary = party[id]
		out[id] = {"level": int(r["level"]), "arts": r["arts"].duplicate(), "traits": r.get("traits", []).duplicate()}
	if not extra_traits.is_empty():
		if not out.has("hero"):
			out["hero"] = {"traits": record_for(party, "hero")["traits"].duplicate()}
		for t: String in extra_traits:
			if not out["hero"]["traits"].has(t):
				out["hero"]["traits"].append(t)
	return out


## 戰鬥以外拿到的經驗（村務、小支線），照同一張升級表。回傳新的紀錄。
static func add_exp(party: Dictionary, actor_id: String, amount: int) -> Dictionary:
	var out := party.duplicate(true)
	var r: Dictionary = record_for(out, actor_id).duplicate(true)
	r["exp"] = int(r["exp"]) + amount
	while int(r["exp"]) >= exp_to_next(int(r["level"])):
		r["exp"] = int(r["exp"]) - exp_to_next(int(r["level"]))
		r["level"] = int(r["level"]) + 1
	out[actor_id] = r
	return out


## 一場打完後更新紀錄，回傳 {party, lines}；lines 是要顯示給玩家看的句子。
static func apply(combat: Combat, party: Dictionary) -> Dictionary:
	var prog: Dictionary = DataLibrary.progression()
	var new_party := party.duplicate(true)
	var lines: Array = []
	var gained := combat.exp_reward()
	var uses := _skill_uses(combat)
	for f: Fighter in combat.fighters:
		if f.team != "player":
			continue
		var r: Dictionary = record_for(new_party, f.actor_id).duplicate(true)
		var got := gained if f.alive() else roundi(gained * float(prog["downed_exp_ratio"]))
		if got > 0:
			r["exp"] = int(r["exp"]) + got
			lines.append("%s 得到 %d 點經驗" % [_label(f), got])
			while int(r["exp"]) >= exp_to_next(int(r["level"])):
				r["exp"] = int(r["exp"]) - exp_to_next(int(r["level"]))
				r["level"] = int(r["level"]) + 1
				lines.append("%s 升到 %d 級" % [_label(f), r["level"]])
		_train_arts(f, r, uses.get(f.id, {}), lines)
		new_party[f.actor_id] = r
	return {"party": new_party, "lines": lines, "exp": gained}


static func _skill_uses(combat: Combat) -> Dictionary:
	var out := {}
	for e: Dictionary in combat.events:
		if e["type"] != "skill" or e["skill"] == "unarmed":
			continue
		var art_id: String = DataLibrary.skill(e["skill"]).get("art", "")
		if art_id == "":
			continue
		if not out.has(e["actor"]):
			out[e["actor"]] = {}
		out[e["actor"]][art_id] = int(out[e["actor"]].get(art_id, 0)) + 1
	return out


## 每用一次招式，該武學得 10 × (0.6 + 悟性 ÷ 40)；封燈餘毒讓燭門刀法、燭心訣停在 3 成，多的經驗先存著。
static func _train_arts(f: Fighter, r: Dictionary, uses: Dictionary, lines: Array) -> void:
	var se: Dictionary = DataLibrary.progression()["skill_exp"]
	var wuxing: float = float(f.stats["attrs"]["wuxing"])
	var per_use := float(se["per_use"]) * (float(se["wuxing_base"]) + wuxing / float(se["wuxing_div"]))
	for art_id: String in uses:
		var mult := 1.0
		for t: String in r.get("traits", []):
			mult *= float(DataLibrary.trait_data(t).get("art_exp_mult", {}).get(DataLibrary.art(art_id).get("category", ""), 1.0))
		var art_exp: Dictionary = r["art_exp"]
		art_exp[art_id] = float(art_exp.get(art_id, 0.0)) + per_use * int(uses[art_id]) * mult
		var cap := _art_cap(art_id, r)
		var cheng: int = int(r["arts"].get(art_id, 1))
		while cheng < cap and float(art_exp[art_id]) >= art_exp_to_next(art_id, cheng):
			art_exp[art_id] = float(art_exp[art_id]) - art_exp_to_next(art_id, cheng)
			cheng += 1
			lines.append("%s 的%s練到 %d 成" % [_label(f), DataLibrary.art(art_id).get("name", art_id), cheng])
		r["arts"][art_id] = cheng


static func _art_cap(art_id: String, r: Dictionary) -> int:
	var art := DataLibrary.art(art_id)
	var cap := int(art.get("max_cheng", 10))
	var by_trait: Dictionary = art.get("cap_by_trait", {})
	for t: String in by_trait:
		if r.get("traits", []).has(t):
			cap = mini(cap, int(by_trait[t]))
	return cap


static func _label(f: Fighter) -> String:
	return String(f.actor.get("display_name", f.name))
