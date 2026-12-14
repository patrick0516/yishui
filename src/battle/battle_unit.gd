class_name BattleUnit
extends RefCounted
## 戰鬥中的一個角色（草稿）。
## 目前只放第一版需要的欄位：位置、身法、移動力。
## 生命、內力、招式等數值設計，等你在 ADR 裡決定後再加。

enum Team { PLAYER, ENEMY }

var id: String
var team: Team
var cell: Vector2i
var shenfa: int  ## 身法：數值越高越先行動（企劃第 10 節 D2）
var move_range: int  ## 一回合最多走幾格


func _init(p_id: String, p_team: Team, p_cell: Vector2i, p_shenfa: int, p_move_range: int) -> void:
	id = p_id
	team = p_team
	cell = p_cell
	shenfa = p_shenfa
	move_range = p_move_range
