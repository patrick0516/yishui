extends RefCounted

const Unit := preload("res://src/battle/battle_unit.gd")
const Grid := preload("res://src/battle/battle_grid.gd")
const Rules := preload("res://src/battle/combat_rules.gd")
const AI := preload("res://src/battle/battle_ai.gd")


func _unit(id: String, team: int, cell: Vector2i, shenfa := 10, attack := 10, defense := 0, hp := 20) -> Unit:
	return Unit.new(id, team, cell, shenfa, 3, hp, attack, defense)


func test_damage_is_proportional_to_defense() -> String:
	var a := _unit("a", Unit.Team.PLAYER, Vector2i.ZERO, 10, 10)
	if Rules.damage(a, _unit("d0", Unit.Team.ENEMY, Vector2i.ZERO, 10, 1, 0)) != 10:
		return "防禦 0 應該全額傷害 10"
	if Rules.damage(a, _unit("d10", Unit.Team.ENEMY, Vector2i.ZERO, 10, 1, 10)) != 5:
		return "防禦 10 應該剩一半 5"
	if Rules.damage(_unit("weak", Unit.Team.PLAYER, Vector2i.ZERO, 10, 1), _unit("tank", Unit.Team.ENEMY, Vector2i.ZERO, 10, 1, 99)) != 1:
		return "傷害最少是 1"
	return ""


func test_hit_chance_depends_on_shenfa_and_is_clamped() -> String:
	var mid := _unit("m", Unit.Team.PLAYER, Vector2i.ZERO, 10)
	if Rules.hit_chance(mid, _unit("e", Unit.Team.ENEMY, Vector2i.ZERO, 10)) != 85:
		return "身法相同命中率應為 85"
	if Rules.hit_chance(mid, _unit("e", Unit.Team.ENEMY, Vector2i.ZERO, 8)) != 91:
		return "身法高 2 點命中率應為 91"
	if Rules.hit_chance(mid, _unit("e", Unit.Team.ENEMY, Vector2i.ZERO, 0)) != 95:
		return "命中率上限 95"
	if Rules.hit_chance(mid, _unit("e", Unit.Team.ENEMY, Vector2i.ZERO, 40)) != 30:
		return "命中率下限 30"
	return ""


func test_resolve_attack_hits_and_misses_with_fixed_seed() -> String:
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	var hits := 0
	for i in 200:
		var a := _unit("a", Unit.Team.PLAYER, Vector2i.ZERO, 10, 4)
		var d := _unit("d", Unit.Team.ENEMY, Vector2i.ZERO, 10, 1, 0, 100)
		var result := Rules.resolve_attack(a, d, rng)
		if result["hit"]:
			hits += 1
			if d.hp != 96:
				return "命中應扣 4 點氣血"
		elif d.hp != 100:
			return "沒命中不該扣血"
	if hits < 150 or hits > 190:
		return "85%% 命中率跑 200 次，命中次數 %d 不合理" % hits
	return ""


func test_damage_does_not_go_below_zero_hp() -> String:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var a := _unit("a", Unit.Team.PLAYER, Vector2i.ZERO, 50, 50)
	var d := _unit("d", Unit.Team.ENEMY, Vector2i.ZERO, 0, 1, 0, 5)
	var result := {"hit": false}
	for i in 20:  # 命中率 95%，最多試 20 次一定會打中
		result = Rules.resolve_attack(a, d, rng)
		if result["hit"]:
			break
	if not result["hit"] or d.hp != 0 or result["damage"] != 5 or d.is_alive():
		return "致命一擊應把氣血扣到 0 並回報實際扣的 5"
	return ""


func test_outcome() -> String:
	var p := _unit("p", Unit.Team.PLAYER, Vector2i.ZERO)
	var e := _unit("e", Unit.Team.ENEMY, Vector2i.ONE)
	if Rules.outcome([p, e]) != "":
		return "雙方都活著時還沒結束"
	e.hp = 0
	if Rules.outcome([p, e]) != "victory":
		return "敵方全倒應該勝利"
	e.hp = 1
	p.hp = 0
	if Rules.outcome([p, e]) != "defeat":
		return "我方全倒應該失敗"
	return ""


func test_ai_moves_next_to_target_and_attacks() -> String:
	var grid := Grid.new(Vector2i(8, 3))
	var enemy := _unit("e", Unit.Team.ENEMY, Vector2i(6, 1))
	var player := _unit("p", Unit.Team.PLAYER, Vector2i(3, 1))
	var plan := AI.plan(enemy, [enemy, player], grid)
	if plan["target"] != player or plan["move_to"] != Vector2i(4, 1):
		return "應該走到 (4,1) 並攻擊，實際 %s" % [plan]
	return ""


func test_ai_approaches_when_out_of_reach() -> String:
	var grid := Grid.new(Vector2i(12, 1))
	var enemy := _unit("e", Unit.Team.ENEMY, Vector2i(11, 0))
	var player := _unit("p", Unit.Team.PLAYER, Vector2i(0, 0))
	var plan := AI.plan(enemy, [enemy, player], grid)
	if plan["target"] != null or plan["move_to"] != Vector2i(8, 0):
		return "走不到時應該往前走 3 格到 (8,0)，實際 %s" % [plan]
	return ""


func test_ai_ignores_fallen_units() -> String:
	var grid := Grid.new(Vector2i(8, 3))
	var enemy := _unit("e", Unit.Team.ENEMY, Vector2i(5, 1))
	var fallen := _unit("f", Unit.Team.PLAYER, Vector2i(4, 1))
	fallen.hp = 0
	var player := _unit("p", Unit.Team.PLAYER, Vector2i(1, 1))
	var plan := AI.plan(enemy, [enemy, fallen, player], grid)
	if plan["target"] != player:
		return "倒下的角色不該被當成目標"
	return ""
