extends Node2D
## 漁港城鎮（佔位）。之後會換成 TileMapLayer 地圖、可走動的主角和 NPC。
## 目前只畫底色；按確認鍵（Enter／空白）進入測試戰鬥。

const BATTLE_SCENE := "res://scenes/battle/battle.tscn"
const VIEW_SIZE := Vector2(640, 360)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, VIEW_SIZE), Color("2b4a5e"))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept"):
		get_tree().change_scene_to_file(BATTLE_SCENE)
