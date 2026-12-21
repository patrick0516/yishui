extends SceneTree
## 序章三場戰鬥的數值模擬（prologue/martial）：全盛期的裴照交給電腦打，看手感數字有沒有對到設計。
## 用法（repo 根目錄）：godot --headless --path . -s res://tools/combat/simulate_prologue.gd -- [場數] [wei|lei|qingque]
## 印出：
## - 韋宅：勝率、剩血、護院有幾成是一招就倒、潰逃幾人、絕招有沒有放。
## - 雷七：收手（一成血以下停住）幾成、不小心打死幾成、裴照砍了幾刀才把雷七打到一成以下。
## - 青雀號：分「一般／倒半壺／先發制人／寒鴉同行」四種，倒下幾成、平均封到第幾步、撐了幾次行動、封滿七步的比例。

const BATTLES := ["pro_wei_manor", "pro_lei_qi", "pro_qingque"]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var n := int(args[0]) if args.size() > 0 else 200
	var only := String(args[1]) if args.size() > 1 else ""
	if only == "" or only == "wei":
		print(wei_manor(n))
	if only == "" or only == "lei":
		print(lei_qi(n))
	if only != "" and only != "qingque":
		quit(0)
		return
	for preset: Dictionary in [{}, {"wine_half": true}, {"preempt": true}, {"hanya_along": true}]:
		print(qingque(n, preset))
	quit(0)


static func _run(id: String, seed_: int, flags: Dictionary = {}) -> Combat:
	var c := Combat.new()
	c.setup(DataLibrary.battle(id), {}, flags, seed_, "normal")
	c.run_auto(400)
	return c


static func wei_manor(n: int) -> String:
	var wins := 0
	var hp := 0.0
	var one_hit := 0
	var downs := 0
	var fled := 0
	var ult := 0
	var acts := 0.0
	var used := {}
	for i in n:
		var c := _run("pro_wei_manor", i)
		var seen := {}
		for e: Dictionary in c.events:
			if e["type"] == "skill" and e["actor"] == "hero":
				seen[e["skill"]] = true
		for s: String in seen:
			used[s] = int(used.get(s, 0)) + 1
		if c.result == "victory":
			wins += 1
		var h := c.find("hero")
		hp += float(maxi(h.hp, 0)) / h.max_hp()
		acts += h.actions
		var hits_on := {}
		var used_ult := false
		for e: Dictionary in c.events:
			if e["type"] == "damage" and e["actor"] == "hero":
				hits_on[e["target"]] = int(hits_on.get(e["target"], 0)) + 1
			if e["type"] == "skill" and e["actor"] == "hero" and e.get("ultimate", false):
				used_ult = true
			if e["type"] == "down" and e["by"] == "hero":
				downs += 1
				if int(hits_on.get(e["actor"], 0)) == 1:
					one_hit += 1
			if e["type"] == "flee":
				fled += 1
		ult += int(used_ult)
	var parts: Array = []
	for s: String in used:
		parts.append("%s %.0f%%" % [Fighter.skill_data(s).get("name", s), used[s] * 100.0 / n])
	return "韋宅　勝率 %.0f%%　裴照剩血 %.0f%%　裴照行動 %.1f　一刀倒 %.0f%%　平均潰逃 %.1f 人　放了絕招 %.0f%%\n　　用到的招式（幾成的場次）：%s" % [
		wins * 100.0 / n, hp * 100.0 / n, acts / n, one_hit * 100.0 / maxi(1, downs), float(fled) / n, ult * 100.0 / n, "、".join(parts)]


static func lei_qi(n: int) -> String:
	var spared := 0
	var killed := 0
	var lost := 0
	var cuts := 0.0
	var hp := 0.0
	for i in n:
		var c := _run("pro_lei_qi", i)
		var lei := c.find("leiqi")
		if c.result == "victory":
			if lei.hp > 0:
				spared += 1
			else:
				killed += 1
		elif c.result != "victory":
			lost += 1
		var h := c.find("hero")
		hp += float(maxi(h.hp, 0)) / h.max_hp()
		var k := 0
		for e: Dictionary in c.events:
			if e["type"] == "damage" and e["actor"] == "hero" and e["target"] == "leiqi":
				k += 1
		cuts += k
	return "雷七　收手 %.0f%%　打死 %.0f%%　沒打完 %.0f%%　砍雷七 %.1f 刀　裴照剩血 %.0f%%" % [
		spared * 100.0 / n, killed * 100.0 / n, lost * 100.0 / n, cuts / n, hp * 100.0 / n]


static func qingque(n: int, flags: Dictionary) -> String:
	var down := 0
	var seals := 0.0
	var full := 0
	var acts := 0.0
	var wave1_clear := 0.0
	var hp := 0.0
	for i in n:
		var c := _run("pro_qingque", i, flags)
		var h := c.find("hero")
		if h.hp <= 0:
			down += 1
		seals += c.seal_steps_done()
		if c.seal_steps_done() >= 7:
			full += 1
		acts += h.actions
		hp += float(maxi(h.hp, 0)) / h.max_hp()
		var w1 := 0
		for e: Dictionary in c.events:
			if e["type"] == "down" and String(e["actor"]).begins_with("neiban_") and int(String(e["actor"]).substr(7)) <= 4:
				w1 += 1
		wave1_clear += w1
	var tag := "一般" if flags.is_empty() else ",".join(flags.keys())
	return "青雀號（%s）　倒下 %.0f%%　封到第 %.1f 步　封滿七步 %.0f%%　撐了 %.1f 次行動　第一波倒 %.1f/4　最後剩血 %.0f%%" % [
		tag, down * 100.0 / n, seals / n, full * 100.0 / n, acts / n, wave1_clear / n, hp * 100.0 / n]
