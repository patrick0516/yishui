extends Node2D
## 漁港城鎮（佔位畫面）：色塊地圖、可走動的主角、可對話的 NPC、奪舍貓。
## 方向鍵移動，確認鍵（Enter／空白）和面前的 NPC 說話。
## 和花貓說過話後，面對牠按 Q 奪舍、改操控貓；附身中再按 Q 解除（規則見 ADR 0006）。
## 之後會換成 TileMapLayer 地圖和正式美術。

const TownMap := preload("res://src/town/town_map.gd")
const Possession := preload("res://src/town/possession.gd")
const Library := preload("res://src/events/event_library.gd")
const BATTLE_SCENE := "res://scenes/battle/battle.tscn"
const AREA_ID := "harbor"
const CELL_SIZE := 16
const MAP_SIZE := Vector2i(40, 22)
const SEA_TOP := 16  # 這一列以下是海
const START_CELL := Vector2i(6, 6)
const CAT_ID := "cat"
const CAT_START := Vector2i(30, 10)
const NPC_COLORS := {
	"old_fisher": Color("c9a66b"),
	"cat": Color("d98c3f"),
	"lookout": Color("7fb069"),
	"stranger": Color("8a5fa8"),
	"xiaoqi": Color("b03a3a"),
}
## 只在某些旗標成立時才出現的 NPC。打退倭寇後錦衣衛小旗來查人，事情了結就離開。
const CONDITIONAL_NPCS := {
	"xiaoqi": {
		"cell": Vector2i(22, 14),
		"conditions": [
			{"flag": "harbor_raid_won", "equals": true},
			{"flag": "xiaoqi_resolved", "equals": false},
		],
	},
}
const MOVES := {
	"ui_left": Vector2i.LEFT,
	"ui_right": Vector2i.RIGHT,
	"ui_up": Vector2i.UP,
	"ui_down": Vector2i.DOWN,
}
const OVERRUN_EVENT := {
	"steps": [
		{"say": "narrator", "text": "貓的身子忽然一沉，你被硬生生甩回自己的軀殼。胸口一陣翻湧，嘴裡全是血腥味。"},
	],
}

var _map: TownMap
var _possession: Possession = Possession.new()
var _player_cell := START_CELL
var _cat_cell := CAT_START
var _facing := Vector2i.DOWN

@onready var _dialogue = $DialogueBox
@onready var _hint: Label = $Hint


func _ready() -> void:
	_map = TownMap.new(MAP_SIZE)
	_map.block_rect(Rect2i(0, SEA_TOP, MAP_SIZE.x, MAP_SIZE.y - SEA_TOP))  # 海
	_map.unblock_rect(Rect2i(22, SEA_TOP, 4, 4))  # 碼頭伸進海裡，可以走
	_map.block_rect(Rect2i(3, 2, 7, 4))  # 漁家（主角醒來的屋子）
	_map.block_rect(Rect2i(14, 2, 6, 4))  # 鄰居
	_map.block_rect(Rect2i(26, 3, 8, 5))  # 網寮
	# 網寮後面用籬笆圍起來的院子，只有一道貓鑽得過的縫
	_map.block_rect(Rect2i(34, 1, 6, 1))
	_map.block_rect(Rect2i(34, 9, 6, 1))
	_map.block_rect(Rect2i(34, 2, 1, 7))
	_map.set_crawl(Vector2i(34, 8))
	_map.place_npc("old_fisher", Vector2i(21, 12))
	_map.place_npc("lookout", Vector2i(24, 19))
	_map.place_npc("stranger", Vector2i(37, 5))
	if Game.town_player_cell != Vector2i(-1, -1):
		_player_cell = Game.town_player_cell
	if Game.town_cat_cell != Vector2i(-1, -1):
		_cat_cell = Game.town_cat_cell
	_map.place_npc(CAT_ID, _cat_cell)
	_sync_conditional_npcs()
	_dialogue.finished.connect(_on_dialogue_finished)
	_try_event("enter_area", AREA_ID)
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if _dialogue.is_playing():
		return
	for action: String in MOVES:
		if event.is_action_pressed(action, true):
			_move(MOVES[action])
			return
	if event.is_action_pressed("ui_accept"):
		var npc := _map.npc_at(_controlled_cell() + _facing)
		if not npc.is_empty():
			_try_event("talk", npc)
	elif event.is_action_pressed("possess"):
		if _possession.active:
			_release()
		elif _map.npc_at(_player_cell + _facing) == CAT_ID and Game.state.get_flag("possession_awakened"):
			_possess()


func _controlled_cell() -> Vector2i:
	return _cat_cell if _possession.active else _player_cell


func _move(direction: Vector2i) -> void:
	_facing = direction
	if _possession.active:
		var target := _cat_cell + direction
		if target != _player_cell and _map.can_enter(target, true):
			_cat_cell = target
			if _possession.take_step(Game.state):
				_put_cat_back()
				_dialogue.play(OVERRUN_EVENT)
	else:
		var target := _player_cell + direction
		if _map.can_enter(target):
			_player_cell = target
	_refresh()


func _possess() -> void:
	_map.remove_npc(_cat_cell)
	_possession.start(Game.state)
	_refresh()


func _release() -> void:
	_possession.release(Game.state)
	_put_cat_back()
	_refresh()


## 附身結束，貓留在原地；如果牠停在主角走不到的地方，就讓牠自己跑回老位置，之後還能再附身。
func _put_cat_back() -> void:
	_facing = Vector2i.DOWN
	if _cat_cell == _player_cell or _map.is_crawl(_cat_cell) or not _map.can_reach_beside(_player_cell, _cat_cell):
		_cat_cell = CAT_START
	_map.place_npc(CAT_ID, _cat_cell)


func _try_event(trigger_type: String, key: String) -> void:
	var event := Library.find_event(Game.events, trigger_type, key, Game.state)
	if not event.is_empty():
		_dialogue.play(event)


func _sync_conditional_npcs() -> void:
	for npc_id: String in CONDITIONAL_NPCS:
		var spec: Dictionary = CONDITIONAL_NPCS[npc_id]
		var shown := Library.conditions_hold(spec["conditions"], Game.state)
		if shown and _map.npc_at(spec["cell"]).is_empty():
			_map.place_npc(npc_id, spec["cell"])
		elif not shown and _map.npc_at(spec["cell"]) == npc_id:
			_map.remove_npc(spec["cell"])


func _on_dialogue_finished(battle_id: String) -> void:
	_sync_conditional_npcs()
	_refresh()
	if battle_id.is_empty():
		return
	Game.town_player_cell = _player_cell
	Game.town_cat_cell = _cat_cell
	Game.pending_battle = battle_id
	get_tree().change_scene_to_file.call_deferred(BATTLE_SCENE)


func _refresh() -> void:
	var hp := "氣血 %d/%d" % [Game.state.hero_hp, Game.state.hero_max_hp]
	var ally: Variant = Game.state.get_flag("party_ally", "")
	if ally is String and not ally.is_empty():
		hp += "   同伴：%s" % Game.speaker_name(ally)
	if _possession.active:
		_hint.text = "%s   貓還能走 %d 步   Q 回本體" % [hp, _possession.steps_left]
	else:
		_hint.text = "%s   方向鍵走動   Enter 交談" % hp
		if Game.state.get_flag("possession_awakened"):
			_hint.text += "   面對貓按 Q 附身"
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, Vector2(MAP_SIZE * CELL_SIZE)), Color("6b6b4f"))  # 沙地
	for y in MAP_SIZE.y:
		for x in MAP_SIZE.x:
			var cell := Vector2i(x, y)
			if _map.is_blocked(cell):
				var color := Color("2b4a5e") if y >= SEA_TOP else Color("4a3a2e")
				draw_rect(_cell_rect(cell), color)
			elif _map.is_crawl(cell):
				draw_rect(_cell_rect(cell), Color("4a3a2e"))
				draw_rect(_cell_rect(cell).grow(-5), Color("6b6b4f"))  # 籬笆上的縫
			elif y >= SEA_TOP:
				draw_rect(_cell_rect(cell), Color("8a6d48"))  # 碼頭木板
	var npcs: Dictionary = _map.npc_cells()
	for cell: Vector2i in npcs:
		_draw_body(cell, NPC_COLORS.get(npcs[cell], Color.WHITE), 2)
		_draw_initial(cell, Game.speaker_name(npcs[cell]))
	if _possession.active:
		_draw_body(_player_cell, Color("e0e0e0").darkened(0.5), 2)  # 失去意識的本體
		_draw_body(_cat_cell, NPC_COLORS[CAT_ID].lightened(0.3), 4)
		_draw_eye(_cat_cell)
	else:
		_draw_body(_player_cell, Color("e0e0e0"), 2)
		_draw_eye(_player_cell)


func _draw_body(cell: Vector2i, color: Color, inset: int) -> void:
	draw_rect(_cell_rect(cell).grow(-inset), color)


## 在色塊上寫名字的第一個字，讓人分得出誰是誰（之後換成正式美術就拿掉）。
func _draw_initial(cell: Vector2i, npc_name: String) -> void:
	var rect := _cell_rect(cell).grow(-2)
	draw_string(ThemeDB.fallback_font, rect.position + Vector2(0, rect.size.y - 1), npc_name.left(1),
			HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, 10, Color("202020"))


func _draw_eye(cell: Vector2i) -> void:
	var eye := Vector2(cell * CELL_SIZE) + Vector2(CELL_SIZE, CELL_SIZE) / 2 + Vector2(_facing) * 4
	draw_circle(eye, 2, Color("202020"))


func _cell_rect(cell: Vector2i) -> Rect2:
	return Rect2(Vector2(cell * CELL_SIZE), Vector2(CELL_SIZE, CELL_SIZE))
