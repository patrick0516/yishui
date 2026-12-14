extends Node2D
## 漁港城鎮（佔位畫面）：色塊地圖、可走動的主角、可對話的 NPC。
## 方向鍵移動，確認鍵（Enter／空白）和面前的 NPC 說話。
## 之後會換成 TileMapLayer 地圖和正式美術。

const TownMap := preload("res://src/town/town_map.gd")
const Library := preload("res://src/events/event_library.gd")
const BATTLE_SCENE := "res://scenes/battle/battle.tscn"
const AREA_ID := "harbor"
const CELL_SIZE := 16
const MAP_SIZE := Vector2i(40, 22)
const SEA_TOP := 16  # 這一列以下是海
const START_CELL := Vector2i(6, 6)
const NPC_COLORS := {
	"old_fisher": Color("c9a66b"),
	"cat": Color("d98c3f"),
	"lookout": Color("7fb069"),
}
const MOVES := {
	"ui_left": Vector2i.LEFT,
	"ui_right": Vector2i.RIGHT,
	"ui_up": Vector2i.UP,
	"ui_down": Vector2i.DOWN,
}

var _map: TownMap
var _player_cell := START_CELL
var _facing := Vector2i.DOWN

@onready var _dialogue = $DialogueBox
@onready var _hint: Label = $Hint


func _ready() -> void:
	_map = TownMap.new(MAP_SIZE)
	_map.block_rect(Rect2i(0, SEA_TOP, MAP_SIZE.x, MAP_SIZE.y - SEA_TOP))  # 海
	_map.block_rect(Rect2i(3, 2, 7, 4))  # 漁家（主角醒來的屋子）
	_map.block_rect(Rect2i(14, 2, 6, 4))  # 鄰居
	_map.block_rect(Rect2i(26, 3, 8, 5))  # 網寮
	_map.unblock_rect(Rect2i(22, SEA_TOP, 4, 4))  # 碼頭伸進海裡，可以走
	_map.place_npc("old_fisher", Vector2i(21, 12))
	_map.place_npc("cat", Vector2i(10, 9))
	_map.place_npc("lookout", Vector2i(24, 19))
	if Game.town_player_cell != Vector2i(-1, -1):
		_player_cell = Game.town_player_cell
	_dialogue.finished.connect(_on_dialogue_finished)
	_hint.text = "Arrows: move   Enter: talk"
	_try_event("enter_area", AREA_ID)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if _dialogue.is_playing():
		return
	for action: String in MOVES:
		if event.is_action_pressed(action, true):
			_facing = MOVES[action]
			var target := _player_cell + _facing
			if _map.can_enter(target):
				_player_cell = target
			queue_redraw()
			return
	if event.is_action_pressed("ui_accept"):
		var npc := _map.npc_at(_player_cell + _facing)
		if not npc.is_empty():
			_try_event("talk", npc)


func _try_event(trigger_type: String, key: String) -> void:
	var event := Library.find_event(Game.events, trigger_type, key, Game.state)
	if not event.is_empty():
		_dialogue.play(event)


func _on_dialogue_finished(battle_id: String) -> void:
	if battle_id.is_empty():
		return
	Game.town_player_cell = _player_cell
	Game.pending_battle = battle_id
	get_tree().change_scene_to_file.call_deferred(BATTLE_SCENE)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, Vector2(MAP_SIZE * CELL_SIZE)), Color("6b6b4f"))  # 沙地
	for y in MAP_SIZE.y:
		for x in MAP_SIZE.x:
			var cell := Vector2i(x, y)
			if _map.is_blocked(cell):
				var color := Color("2b4a5e") if y >= SEA_TOP else Color("4a3a2e")
				draw_rect(_cell_rect(cell), color)
			elif y >= SEA_TOP:
				draw_rect(_cell_rect(cell), Color("8a6d48"))  # 碼頭木板
	var npcs: Dictionary = _map.npc_cells()
	for cell: Vector2i in npcs:
		draw_rect(_cell_rect(cell).grow(-2), NPC_COLORS.get(npcs[cell], Color.WHITE))
	draw_rect(_cell_rect(_player_cell).grow(-2), Color("e0e0e0"))
	var eye := Vector2(_player_cell * CELL_SIZE) + Vector2(CELL_SIZE, CELL_SIZE) / 2 + Vector2(_facing) * 5
	draw_circle(eye, 2, Color("202020"))


func _cell_rect(cell: Vector2i) -> Rect2:
	return Rect2(Vector2(cell * CELL_SIZE), Vector2(CELL_SIZE, CELL_SIZE))
