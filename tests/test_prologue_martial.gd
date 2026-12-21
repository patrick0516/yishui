extends RefCounted
## 序章全盛武學（prologue/martial）：全盛期約白沙澳開場三倍、殘招對得上、封燈封完剩下白沙澳那套、
## 畏懼與潰逃、無燈、斃命、雷七一成血停手。三場戰鬥的手感數字看 tools/combat/simulate_prologue.gd。


func _combat(id: String, flags: Dictionary = {}, seed_: int = 1) -> Combat:
	var c := Combat.new()
	c.setup(DataLibrary.battle(id), {}, flags, seed_, "normal")
	return c


func test_prime_is_about_three_times_opening() -> String:
	var prime := Fighter.from_actor("hero_prime")
	var opening := Fighter.from_actor("hero")
	var hp_ratio := float(prime.max_hp()) / opening.max_hp()
	var atk_ratio := prime.outer_attack("blade") / opening.outer_attack("blade")
	if hp_ratio < 2.7 or hp_ratio > 3.3:
		return "全盛期氣血是開場的 %.2f 倍，應在 2.7 到 3.3 之間" % hp_ratio
	if atk_ratio < 2.7 or atk_ratio > 3.3:
		return "全盛期外功攻擊是開場的 %.2f 倍，應在 2.7 到 3.3 之間" % atk_ratio
	return ""


func test_minions_fall_in_one_move() -> String:
	var prime := Fighter.from_actor("hero_prime")
	for id: String in ["wei_guard_blade", "wei_guard_staff", "wei_crossbow"]:
		var t := Fighter.from_actor(id)
		t.cell = Vector2i(5, 5)
		var p := CombatFormulas.preview(prime, t, "tiaodeng_lian", Vector2i(4, 5), {})
		if p["damage"] < t.max_hp():
			return "挑燈・連的第一刀（%.0f）砍不倒 %s（%d）" % [p["damage"], id, t.max_hp()]
	return ""


func test_every_full_move_seals_to_a_remnant() -> String:
	var full: Dictionary = DataLibrary.art("zhumen_dao_full")
	for sk: Dictionary in full["skills"]:
		var to := String(sk.get("sealed_to", ""))
		if to == "" or DataLibrary.skill(to).is_empty():
			return "全本招式 %s 沒有對到存在的殘招" % sk["id"]
		if DataLibrary.skill(to).get("art", "") != "zhumen_dao":
			return "%s 的殘招 %s 不在燭門刀法（殘）裡" % [sk["id"], to]
	if DataLibrary.skill("duanlang").is_empty():
		return "橫刀・斷浪沒有資料"
	return ""


func test_seals_end_with_opening_moves() -> String:
	var c := _combat("pro_qingque")
	var hero := c.find("hero")
	for i in 12:
		hero.actions = i + 1
		c._seal_step(hero)
	if c.seal_steps_done() != 7:
		return "封燈應該封七步，封了 %d 步" % c.seal_steps_done()
	var opening: Array = DataLibrary.actor("hero")["skills"]
	for s: String in opening:
		if not hero.skills.has(s):
			return "封完之後少了白沙澳的 %s" % s
	for s: String in hero.skills:
		if not opening.has(s) and s != "duanlang":
			return "封完之後還留著 %s" % s
	if hero.arts.has("zhuxin_jue_full") or int(hero.arts.get("zhuxin_jue", 0)) != 2:
		return "燭心訣應該換回殘篇 2 成"
	if hero.max_mp() >= Fighter.from_actor("hero_prime").max_mp():
		return "內力上限應該掉下來"
	return ""


func test_wine_half_seals_every_other_action() -> String:
	var c := _combat("pro_qingque", {"wine_half": true})
	var hero := c.find("hero")
	for i in 6:
		hero.actions = i + 1
		c._seal_step(hero)
	if c.seal_steps_done() != 3:
		return "倒了半壺，前六次行動應該只封三步（第 2、4、6 次），封了 %d 步" % c.seal_steps_done()
	return ""


func test_fear_aura_at_start() -> String:
	var c := _combat("pro_wei_manor")
	for f: Fighter in c.living("enemy"):
		if not f.has_status("fear"):
			return "%s 開戰時應該畏懼" % f.id
	var g := c.find("guard_1")
	var hero := c.find("hero")
	var calm := CombatFormulas.preview(g, hero, "pidao", hero.cell + Vector2i(1, 0), c.ctx())
	g.statuses.erase("fear")
	var normal := CombatFormulas.preview(g, hero, "pidao", hero.cell + Vector2i(1, 0), c.ctx())
	if calm["hit"] >= normal["hit"]:
		return "畏懼應該降低命中"
	return ""


func test_rout_after_half_fall() -> String:
	var c := _combat("pro_wei_manor")
	var hero := c.find("hero")
	if c._rout_active(hero):
		return "還沒倒半數就開始逃"
	for id: String in ["guard_1", "guard_2", "guard_3"]:
		c.find(id).hp = 0
	if not c._rout_active(hero):
		return "倒了一半應該開始潰逃"
	var c3 := _combat("pro_qingque")
	for f: Fighter in c3.living("enemy"):
		f.hp = 0
	if c3._rout_active(c3.find("hero")):
		return "青雀號設了 no_rout，不該潰逃"
	return ""


func test_wudeng_hides_and_next_cut_crits() -> String:
	var c := _combat("pro_wei_manor")
	var hero := c.find("hero")
	c.self_skill(hero, "wudeng", hero.cell)
	var g := c.find("guard_1")
	for s: Dictionary in c.board.strikes(g, hero.cell + Vector2i(-1, 0), "pidao", c.fighters):
		if (s["targets"] as Array).has(hero):
			return "無燈時敵人還選得到他"
	var p := CombatFormulas.preview(hero, g, "tiaodeng_lian", g.cell + Vector2i(-1, 0), c.ctx())
	if p["crit"] < 100.0:
		return "無燈之後的下一刀應該必定暴擊"
	return ""


func test_yishui_han_executes_below_half() -> String:
	var c := _combat("pro_lei_qi")
	var hero := c.find("hero")
	var t := c.find("follower_a")
	t.hp = int(t.max_hp() * 0.45)
	hero.cell = t.cell + Vector2i(-1, 0)
	c._hit(hero, t, "yishui_han", hero.cell, true)
	if t.hp > 0:
		return "一半血以下的跟班應該被易水・寒一刀斃命"
	var lei := c.find("leiqi")
	lei.hp = int(lei.max_hp() * 0.45)
	var before := lei.hp
	c._hit(hero, lei, "yishui_han", lei.cell + Vector2i(-1, 0), true)
	if lei.hp <= 0 and before > 1:
		return "首領不吃斃命，而且雷七這一刀不會被砍死"
	return ""


func test_lei_qi_yields_at_one_tenth() -> String:
	for seed_ in 20:
		var c := _combat("pro_lei_qi", {}, seed_)
		c.run_auto(400)
		var lei := c.find("leiqi")
		if c.result != "victory":
			return "第 %d 場沒打完（%s）" % [seed_, c.result]
		if lei.hp <= 0 or lei.hp_ratio() > 0.1:
			return "雷七應該停在一成血以下、還活著，第 %d 場剩 %d" % [seed_, lei.hp]
	return ""


func test_prologue_battles_load() -> String:
	for id: String in ["pro_wei_manor", "pro_lei_qi", "pro_qingque"]:
		var c := _combat(id)
		if c.find("hero") == null or c.find("hero").actor_id != "hero_prime":
			return "%s 的裴照應該是全盛期（hero_prime）" % id
		if c.living("enemy").is_empty():
			return "%s 沒有敵人" % id
	var q := _combat("pro_qingque", {"hanya_along": true})
	if q.find("hanya") == null:
		return "寒鴉同行時應該上場"
	if _combat("pro_qingque").find("hanya") != null:
		return "寒鴉沒同行時不該上場"
	return ""


func test_wei_manor_teaches_in_order() -> String:
	var c := _combat("pro_wei_manor")
	var hero := c.find("hero")
	if hero.can_use("wandeng"):
		return "韋宅第一波應該鎖住萬燈俱滅"
	for id: String in ["guard_1", "guard_2", "guard_3", "guard_4", "guard_5", "guard_6"]:
		c.find(id).hp = 0
	c._check_triggers(hero)
	if not hero.can_use("wandeng"):
		return "第二波上場時萬燈俱滅應該解開"
	if c.find("elite_1") == null:
		return "第二波應該有護院教頭"
	return ""


func test_elite_guard_takes_two_moves() -> String:
	var prime := Fighter.from_actor("hero_prime")
	var e := Fighter.from_actor("huyuan_elite")
	e.cell = Vector2i(5, 5)
	var best := 0.0
	for s: String in ["tiaodeng_lian", "zhuzhao", "jianzhu_sanshi"]:
		var p := CombatFormulas.preview(prime, e, s, Vector2i(4, 5), {})
		best = maxf(best, float(p["damage"]) * (2.0 if s == "tiaodeng_lian" else 1.0) * (1.3 if s == "zhuzhao" else 1.0))
	if best >= e.max_hp():
		return "護院教頭（%d）應該撐得過一招，最重的一招約 %.0f" % [e.max_hp(), best]
	if best * 2.0 < e.max_hp():
		return "護院教頭（%d）應該撐不過兩招，兩招約 %.0f" % [e.max_hp(), best * 2.0]
	return ""


func test_duanlang_learned_at_cheng_two() -> String:
	var opening := Fighter.from_actor("hero")
	if opening.skills.has("duanlang"):
		return "白沙澳開場（燭門刀法 1 成）不該有斷浪"
	var later := Fighter.from_actor("hero", {"arts": {"zhumen_dao": 2, "zhuxin_jue": 2}})
	if not later.skills.has("duanlang"):
		return "燭門刀法 2 成應該學會斷浪"
	return ""


func test_test_levels_are_marked() -> String:
	for id: String in ["pro_wei_manor", "pro_lei_qi", "pro_qingque"]:
		if not DataLibrary.battle(id).get("test_level", false):
			return "%s 應該標成測試關（打完回標題、不算經驗）" % id
	return ""
