extends RefCounted
## 攻擊的命中與傷害規則（ADR 0005）：比例式減傷＋命中機率。
## 只管算數，不管畫面；亂數產生器由呼叫的人傳進來，測試時可以固定種子。

const Unit := preload("res://src/battle/battle_unit.gd")

## 防禦減傷的比例常數：防禦等於這個值時，傷害剩一半。
const DEFENSE_SCALE := 10.0
const BASE_HIT := 85  ## 雙方身法相同時的命中率（%）
const HIT_PER_SHENFA := 3  ## 攻方身法每比守方高 1 點，命中率加幾 %
const MIN_HIT := 30
const MAX_HIT := 95


## 打中時的傷害：攻擊 × 10 ÷ (10 + 防禦)，四捨五入，最少 1。
static func damage(attacker: Unit, defender: Unit) -> int:
	var raw := attacker.attack * DEFENSE_SCALE / (DEFENSE_SCALE + defender.defense)
	return maxi(1, roundi(raw))


## 命中率（%）：85 + (攻方身法 − 守方身法) × 3，限制在 30 到 95 之間。
static func hit_chance(attacker: Unit, defender: Unit) -> int:
	return clampi(BASE_HIT + (attacker.shenfa - defender.shenfa) * HIT_PER_SHENFA, MIN_HIT, MAX_HIT)


## 進行一次攻擊並扣血。回傳 {"hit": 是否命中, "damage": 實際扣的血}。
static func resolve_attack(attacker: Unit, defender: Unit, rng: RandomNumberGenerator) -> Dictionary:
	var roll := rng.randi_range(1, 100)
	if roll > hit_chance(attacker, defender):
		return {"hit": false, "damage": 0}
	var amount := mini(damage(attacker, defender), defender.hp)
	defender.hp -= amount
	return {"hit": true, "damage": amount}


## 戰鬥結果："victory"（敵方全倒）、"defeat"（我方全倒）或 ""（還沒結束）。
static func outcome(units: Array) -> String:
	var players_alive := units.any(func(u: Unit) -> bool: return u.team == Unit.Team.PLAYER and u.is_alive())
	var enemies_alive := units.any(func(u: Unit) -> bool: return u.team == Unit.Team.ENEMY and u.is_alive())
	if not enemies_alive:
		return "victory"
	if not players_alive:
		return "defeat"
	return ""
