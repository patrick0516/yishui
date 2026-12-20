extends SceneTree
## 自動對戰模擬：雙方交給電腦打，統計勝率（docs/design/09 第 3.9、4.6 節）。
## 用法（repo 根目錄）：
##   godot --headless --path . -s res://tools/combat/simulate.gd -- [場數] [戰鬥id] [難度]
## 不給參數時兩場戰鬥、三種難度各跑 300 場。

const PRESETS := {
	"harbor_raid": {"party": {}, "flags": {}},
	# 動手路線：夜襲後裴燼約 Lv3、燭門刀法 2 成（設計書第 1 節的經驗預估）
	"xiaoqi_fight": {"party": {"hero": {"level": 3, "arts": {"zhumen_dao": 2, "zhuxin_jue": 2}}}, "flags": {}},
}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var n := int(args[0]) if args.size() > 0 else 300
	var ids: Array = [args[1]] if args.size() > 1 else ["harbor_raid", "xiaoqi_fight"]
	var diffs: Array = [args[2]] if args.size() > 2 else ["easy", "normal", "hard"]
	for id: String in ids:
		for d: String in diffs:
			var r := run(id, d, n)
			print("%s %s 勝率 %.1f%%  平均行動 %.1f  裴燼行動 %.1f  裴燼剩血 %.0f%%" % [id, d, r["win"], r["acts"], r["hero_acts"], r["hero_hp"]])
	quit(0)


static func run(id: String, difficulty: String, n: int, seed_base: int = 0) -> Dictionary:
	var wins := 0
	var acts := 0.0
	var hero_acts := 0.0
	var hero_hp := 0.0
	var preset: Dictionary = PRESETS.get(id, {"party": {}, "flags": {}})
	for i in n:
		var c := Combat.new()
		c.setup(DataLibrary.battle(id), preset["party"], preset["flags"], seed_base + i, difficulty)
		var res := c.run_auto()
		if res == "victory":
			wins += 1
		acts += c.total_actions
		var h := c.find("hero")
		hero_acts += h.actions
		hero_hp += maxf(0, h.hp) / float(h.max_hp())
	return {"win": wins * 100.0 / n, "acts": acts / n, "hero_acts": hero_acts / n, "hero_hp": hero_hp * 100.0 / n}
