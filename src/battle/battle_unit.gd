class_name BattleUnit
extends RefCounted
## 戰鬥中的一個角色。數值規則見 ADR 0005。

enum Team { PLAYER, ENEMY }

var id: String
var team: Team
var cell: Vector2i
var shenfa: int  ## 身法：越高越先行動（ADR 0003），也影響命中與閃避（ADR 0005）
var move_range: int  ## 一回合最多走幾格
var max_hp: int  ## 氣血上限
var hp: int  ## 目前氣血，0 代表倒下
var attack: int  ## 攻擊
var defense: int  ## 防禦：依比例減少受到的傷害


func _init(p_id: String, p_team: Team, p_cell: Vector2i, p_shenfa: int, p_move_range: int,
		p_max_hp: int = 20, p_attack: int = 6, p_defense: int = 2) -> void:
	id = p_id
	team = p_team
	cell = p_cell
	shenfa = p_shenfa
	move_range = p_move_range
	max_hp = p_max_hp
	hp = p_max_hp
	attack = p_attack
	defense = p_defense


func is_alive() -> bool:
	return hp > 0
