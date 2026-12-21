extends RefCounted
## 新戰鬥規則（ADR 0017）：數值照 docs/design/09 第 1、3 節的例子對。


func _near(a: float, b: float, tol: float = 0.05) -> bool:
	return absf(a - b) <= tol


func test_hero_lv1_derived_values() -> String:
	var h := Fighter.from_actor("hero")
	if h.max_hp() != 138:
		return "裴照 Lv1 氣血應為 138，得到 %d" % h.max_hp()
	if h.max_mp() != 82:
		return "裴照 Lv1 內力應為 82（含燭心訣 2 成），得到 %d" % h.max_mp()
	if not _near(h.speed(), 84):
		return "裴照速度應為 84，得到 %s" % h.speed()
	if h.move_points() != 4:
		return "裴照移動應為 4"
	if not _near(h.outer_attack("blade"), 32.8):
		return "裴照外功攻擊（刀）應為 32.8，得到 %s" % h.outer_attack("blade")
	if int(h.stats["mp_regen"]) != 6:
		return "裴照每次輪到回內力應為 6（3 + 燭心訣 3）"
	return ""


func test_enemy_table_values() -> String:
	var expect := {"pirate_blade": [55, 72, 3], "pirate_fork": [64, 68, 3], "wu_san": [187, 76, 4],
		"zhu_liu": [82, 76, 4], "ma_ping": [113, 68, 3], "old_fisher": [168, 64, 3]}
	for id: String in expect:
		var f := Fighter.from_actor(id)
		var e: Array = expect[id]
		if f.max_hp() != e[0] or not _near(f.speed(), e[1]) or f.move_points() != e[2]:
			return "%s 應為 氣血 %d、速度 %d、移動 %d，得到 %d、%s、%d" % [id, e[0], e[1], e[2], f.max_hp(), f.speed(), f.move_points()]
	return ""


## 設計書 3.5 的範例：裴照 Lv1 用挑燈正面砍海寇刀手。
func test_design_example_tiaodeng() -> String:
	var h := Fighter.from_actor("hero")
	var d := Fighter.from_actor("pirate_blade")
	h.cell = Vector2i(2, 2)
	d.cell = Vector2i(3, 2)
	d.facing = Vector2i.LEFT
	var board := CombatBoard.new()
	board.load_from(DataLibrary.battle("xiaoqi_fight"))
	var p := CombatFormulas.preview(h, d, "tiaodeng", h.cell, {"board": board, "fighters": [h, d], "enemy_dmg": 1.0})
	if not _near(p["attack"], 29.84):
		return "攻擊值應為 29.84，得到 %s" % p["attack"]
	if not _near(p["defense"], 10.8):
		return "防禦值應為 10.8，得到 %s" % p["defense"]
	if not _near(p["damage"], 32.9, 0.1):
		return "傷害應約 32.9，得到 %s" % p["damage"]
	if not _near(p["hit"], 94.1, 0.1):
		return "命中應約 94%%，得到 %s" % p["hit"]
	if not _near(p["block"], 7.7) or not _near(p["crit"], 18.9):
		return "格擋 7.7%%、暴擊 18.9%%，得到 %s、%s" % [p["block"], p["crit"]]
	h.cell = Vector2i(4, 2)
	var back := CombatFormulas.preview(h, d, "tiaodeng", h.cell, {"board": board, "fighters": [h, d], "enemy_dmg": 1.0})
	if back["side"] != "back" or not _near(back["damage"], 42.7, 0.1):
		return "背擊應約 42.7，得到 %s %s" % [back["side"], back["damage"]]
	return ""


## 速度 84 對 72：同一段時間動 7 次對 6 次。
func test_timeline_seven_to_six() -> String:
	var c := Combat.new()
	c.setup({"terrain": ["....", "...."], "legend": {}, "units": []}, {}, {}, 1)
	var h := Fighter.from_actor("hero")
	var e := Fighter.from_actor("pirate_blade")
	h.ct = 0
	e.ct = 0
	c.fighters = [h, e]
	var count := {h: 0, e: 0}
	for i in 13:
		count[c.next_actor()] += 1
	if count[h] != 7 or count[e] != 6:
		return "13 次裡裴照應動 7 次、刀手 6 次，得到 %d、%d" % [count[h], count[e]]
	return ""


func test_zone_of_control_stops_movement() -> String:
	var c := Combat.new()
	c.setup({"terrain": ["........", "........", "........"], "legend": {}, "units": [
		{"actor": "hero", "team": "player", "cell": [0, 1]},
		{"actor": "pirate_blade", "team": "enemy", "cell": [3, 1]}]}, {}, {}, 1)
	var h := c.find("hero")
	var reach := c.board.reachable(h, c.fighters)
	if not reach.has(Vector2i(2, 1)):
		return "應能走進刀手的控制區 (2,1)"
	if reach.has(Vector2i(4, 1)) or reach.has(Vector2i(3, 0)) and int(reach[Vector2i(3, 0)]) < 4:
		return "進入控制區後不能再走"
	return ""


func test_all_data_references_exist() -> String:
	for id: String in ["harbor_raid", "xiaoqi_fight"]:
		var b := DataLibrary.battle(id)
		var units: Array = b["units"].duplicate()
		for w: String in b.get("waves", {}):
			units.append_array(b["waves"][w]["units"])
		for u: Dictionary in units:
			var a := DataLibrary.actor(u["actor"])
			if a.is_empty():
				return "%s 用到不存在的角色 %s" % [id, u["actor"]]
			for s: String in a["skills"]:
				if DataLibrary.skill(s).is_empty():
					return "%s 的招式 %s 不存在" % [u["actor"], s]
			if DataLibrary.ai_profile(a.get("ai", "reckless")).is_empty() and a["class"] != "player":
				return "%s 的 AI 類型不存在" % u["actor"]
			for slot: String in a.get("equip", {}):
				if DataLibrary.item(a["equip"][slot]).is_empty():
					return "%s 的裝備 %s 不存在" % [u["actor"], a["equip"][slot]]
	return ""


## 夜襲：裴照第 2 次行動後挾持發生、剪燭解鎖，而且下一招只能剪燭打挾持的人。
func test_hostage_trigger() -> String:
	var c := Combat.new()
	c.setup(DataLibrary.battle("harbor_raid"), {}, {}, 7)
	var h := c.find("hero")
	if not h.locked_skills.has("jianzhu"):
		return "開戰時剪燭應該鎖住"
	var ai := CombatAI.new(c)
	var guard := 0
	while h.actions < 2 and c.result == "" and guard < 100:
		guard += 1
		var f := c.next_actor()
		if not c.begin_turn(f):
			continue
		c.end_turn(f, ai.play_greedy(f) if f.team == "player" else ai.play_enemy(f))
	if h.locked_skills.has("jianzhu") or h.forced_skill != "jianzhu" or c.hostage.is_empty():
		return "第 2 次行動後應解鎖剪燭並強制下一招"
	for o: Dictionary in ai.options(h):
		if o["skill"] != "jianzhu" or o["strike"]["targets"][0].id != c.hostage["taker"]:
			return "挾持時只能用剪燭打挾持的人"
	if ai.options(h).is_empty():
		return "挾持的人應站在裴照打得到的地方"
	return ""


func test_same_seed_same_result() -> String:
	var a := Combat.new()
	a.setup(DataLibrary.battle("harbor_raid"), {}, {}, 42)
	var b := Combat.new()
	b.setup(DataLibrary.battle("harbor_raid"), {}, {}, 42)
	if a.run_auto() != b.run_auto() or a.total_actions != b.total_actions or a.events.size() != b.events.size():
		return "同一個亂數種子應打出一樣的結果"
	return ""


## 夜襲的預設難度勝率要在設計書目標 90–97% 附近（這裡只跑 60 場，放寬到 80% 以上）。
func test_harbor_raid_win_rate() -> String:
	var sim: GDScript = load("res://tools/combat/simulate.gd")
	var r: Dictionary = sim.run("harbor_raid", "normal", 60, 1000)
	if r["win"] < 80.0:
		return "夜襲預設難度勝率 %.1f%% 太低" % r["win"]
	return ""


## 動手那場（重調後預設約 74%）：每場都打得完，60 場勝率放寬到 55% 以上。
func test_xiaoqi_fight_finishes() -> String:
	for i in 10:
		var c := Combat.new()
		c.setup(DataLibrary.battle("xiaoqi_fight"), {"hero": {"level": 3, "arts": {"zhumen_dao": 2, "zhuxin_jue": 2}}}, {}, i)
		if c.run_auto() == "timeout":
			return "第 %d 場超過行動上限" % i
	var sim: GDScript = load("res://tools/combat/simulate.gd")
	var r: Dictionary = sim.run("xiaoqi_fight", "normal", 60, 2000)
	if r["win"] < 55.0:
		return "動手預設難度勝率 %.1f%% 太低" % r["win"]
	return ""


## 設計書第 1 節的升級表：40、121、232、368、525。
func test_exp_curve_matches_design() -> String:
	var want := [40, 121, 232, 368, 525]
	for i in want.size():
		if CombatProgress.exp_to_next(i + 1) != want[i]:
			return "Lv%d 升級需要 %d，得到 %d" % [i + 1, want[i], CombatProgress.exp_to_next(i + 1)]
	if CombatProgress.art_exp_to_next("zhumen_dao", 1) != 150 or CombatProgress.art_exp_to_next("zhumen_dao", 2) != 424:
		return "燭門刀法 1→2 成要 150、2→3 成要 424"
	return ""


## 夜襲全部打倒是 360 經驗，裴照從 Lv1 升到 Lv3；倒下的同伴拿一半。
func test_raid_rewards_and_level_up() -> String:
	var c := Combat.new()
	c.setup(DataLibrary.battle("harbor_raid"), {}, {}, 3)
	c._spawn_wave("wave2")
	for f: Fighter in c.living("enemy"):
		f.hp = 0
	c.find("old_fisher").hp = 0
	if c.exp_reward() != 360:
		return "夜襲經驗應為 360，得到 %d" % c.exp_reward()
	var res := CombatProgress.apply(c, {})
	var hero: Dictionary = res["party"]["hero"]
	if int(hero["level"]) != 3 or int(hero["exp"]) != 360 - 40 - 121:
		return "裴照應升到 Lv3、剩 199 經驗，得到 Lv%d、%d" % [hero["level"], hero["exp"]]
	if int(res["party"]["old_fisher"]["exp"]) != 180:
		return "倒下的陳老漢應拿一半 180"
	return ""


## 封燈餘毒：燭門刀法最多 3 成，多的經驗存著。
func test_fengdeng_caps_art_at_three() -> String:
	var c := Combat.new()
	c.setup(DataLibrary.battle("harbor_raid"), {}, {}, 3)
	for i in 200:
		c.events.append({"type": "skill", "actor": "hero", "skill": "tiaodeng", "targets": []})
	var res := CombatProgress.apply(c, {})
	var hero: Dictionary = res["party"]["hero"]
	if int(hero["arts"]["zhumen_dao"]) != 3:
		return "燭門刀法應停在 3 成，得到 %d" % hero["arts"]["zhumen_dao"]
	if float(hero["art_exp"]["zhumen_dao"]) <= 0.0:
		return "超過上限的經驗應該存著"
	return ""


## 敵人威脅範圍：招式能打的格子不看有沒有人；範圍 = 走得到 + 走過去打得到。
func test_threat_zone() -> String:
	var board := CombatBoard.new()
	var rows: Array = []
	for y in 10:
		rows.append("..........")
	board.load_from({"terrain": rows, "legend": {}})
	if board.skill_area(Vector2i(4, 4), "fanlang").size() != 4:
		return "單格招式應該打前後左右 4 格"
	if board.skill_area(Vector2i(4, 4), "luandao").size() != 8:
		return "橫掃三格（各方向合起來）應該是周圍 8 格"
	var ranged := board.skill_area(Vector2i(0, 0), "fangjian")
	for c: Vector2i in ranged:
		var dd := absi(c.x) + absi(c.y)
		if dd < 2 or dd > 5 or not board.in_bounds(c):
			return "遠程只到 2 到 5 格、不出界：%s" % str(c)
	var blade := Fighter.from_actor("pirate_blade")
	blade.team = "enemy"
	blade.cell = Vector2i(2, 5)
	var hero := Fighter.from_actor("hero")
	hero.team = "player"
	hero.cell = Vector2i(0, 0)
	var t := board.threat(blade, [blade, hero])
	if not t["move"].has(blade.cell):
		return "原地也算走得到"
	for c: Vector2i in t["attack"]:
		if t["move"].has(c):
			return "打得到的格子不該和走得到的重複"
	var far := Vector2i(2, 5) + Vector2i(blade.move_points() + 1, 0)
	if not board.in_bounds(far):
		return "測試地圖太小，刀手移動力 %d" % blade.move_points()
	if not t["attack"].has(far):
		return "走到最遠再出手，應該打得到再過去一格"
	return ""


## 有提醒村人躲進祠堂（warned_villagers）時，被抓的是折回家的王婆，不是阿蘭嫂；剪燭照樣解鎖。
func test_hostage_victim_follows_warning() -> String:
	for warned: bool in [false, true]:
		var c := Combat.new()
		c.setup(DataLibrary.battle("harbor_raid"), {}, {"warned_villagers": warned}, 7)
		var h := c.find("hero")
		var ai := CombatAI.new(c)
		var guard := 0
		while h.actions < 2 and c.result == "" and guard < 100:
			guard += 1
			var f := c.next_actor()
			if not c.begin_turn(f):
				continue
			c.end_turn(f, ai.play_greedy(f) if f.team == "player" else ai.play_enemy(f))
		var want := "old_wang" if warned else "fisher_wife"
		if c.hostage.get("victim", "") != want:
			return "warned_villagers=%s 時被抓的應是 %s，得到 %s" % [warned, want, c.hostage.get("victim", "")]
		if h.locked_skills.has("jianzhu") or h.forced_skill != "jianzhu":
			return "不管抓到誰，剪燭都要解鎖並強制下一招"
		var texts: Dictionary = DataLibrary.battle("harbor_raid").get("texts", {})
		if warned and not texts.has("wang_hostage"):
			return "王婆被抓要有自己的提示字"
	return ""
