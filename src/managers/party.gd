extends Node
## 管理者層：Party（autoload）。隊伍目前只有「主角＋最多一個同伴」，同伴 id 記在旗標 party_ally（劇情事件會設它）。
## 之後加多名同伴、站位時都改這裡，畫面只問 Party。

signal changed(ally_id: String)

const ALLY_FLAG := "party_ally"


func _ready() -> void:
	_connect_state()
	GameState.state_replaced.connect(_on_state_replaced)


## 同伴的角色 id；沒有同伴回傳空字串。
func ally_id() -> String:
	var value: Variant = GameState.get_flag(ALLY_FLAG, "")
	return value if value is String else ""


func ally_name() -> String:
	var id := ally_id()
	return "" if id.is_empty() else Story.speaker_name(id)


func _connect_state() -> void:
	GameState.data.flag_changed.connect(_on_flag_changed)


func _on_state_replaced() -> void:
	_connect_state()
	changed.emit(ally_id())


func _on_flag_changed(flag_name: String, _value: Variant) -> void:
	if flag_name == ALLY_FLAG:
		changed.emit(ally_id())
