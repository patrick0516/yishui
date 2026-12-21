extends Node2D
## 標題畫面：新的江湖（先選難度）、繼續（最近的存檔）、讀取進度、離開。
## 背景是黃昏的白沙澳插圖，壓暗後飄著幾盞往上升的燈。鍵盤和滑鼠都能選。

const Pal := preload("res://src/art/palette.gd")
const Screen := preload("res://src/core/screen.gd")
const Art := preload("res://src/art/art_library.gd")
const TOWN_SCENE := "res://scenes/town/town.tscn"
const BACKDROP := "res://assets/cg/harbor_dusk.png"
const MENU_TOP := 300.0
const ROW_H := 34

var mode := "main"          # main：主選單；difficulty：新遊戲選難度
var index := 0
var rows: Array = []
var _time := 0.0
var _backdrop: Texture2D
var _lanterns: Array = []
var _busy := false


static var _battle_arg_used := false   # 只在第一次進標題時用，打完回標題不會又開一次


func _ready() -> void:
	# 直接開一場戰鬥（序章測試關）：godot --path . -- --battle=pro_wei_manor
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--battle=") and not _battle_arg_used:
			_battle_arg_used = true
			GameState.data.pending_battle = arg.substr(9)
			Game.go_to.call_deferred("res://scenes/battle/battle.tscn")
			return
	Game.set_mood("day")
	Sound.play_music("title")
	Sound.play_ambience("")
	if ResourceLoader.exists(BACKDROP):
		_backdrop = load(BACKDROP)
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	for i in 14:
		_lanterns.append({"x": rng.randf_range(40, Screen.SIZE.x - 40), "y": rng.randf_range(0, Screen.SIZE.y),
			"speed": rng.randf_range(6, 14), "size": rng.randf_range(3, 6), "phase": rng.randf() * TAU})
	_build()


func _build() -> void:
	rows.clear()
	if mode == "main":
		var latest := SaveSystem.latest_slot()
		rows = [
			{"text": "新的江湖", "action": "new", "enabled": true},
			{"text": "繼續", "action": "continue", "enabled": latest >= 0, "slot": latest},
			{"text": "讀取進度", "action": "load", "enabled": latest >= 0},
			{"text": "離開", "action": "quit", "enabled": true},
		]
	else:
		for d: Dictionary in GameMenu.DIFFICULTIES:
			rows.append({"text": d["name"], "action": "start", "id": d["id"], "desc": d["desc"], "enabled": true})
		index = 1
	index = clampi(index, 0, rows.size() - 1)
	while not rows[index]["enabled"]:
		index = (index + 1) % rows.size()


func _process(delta: float) -> void:
	_time += delta
	for l: Dictionary in _lanterns:
		l["y"] -= l["speed"] * delta
		if l["y"] < -10:
			l["y"] = Screen.SIZE.y + 10
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if _busy or Game.is_changing_scene or get_node_or_null("GameMenu") != null:
		return
	if event is InputEventMouseMotion:
		var i := _row_at(event.position)
		if i >= 0 and rows[i]["enabled"]:
			index = i
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var i := _row_at(event.position)
		if i >= 0 and rows[i]["enabled"]:
			index = i
			activate()
		return
	if not event.is_pressed() or event.is_echo():
		return
	if event.is_action_pressed("ui_up"):
		_step(-1)
	elif event.is_action_pressed("ui_down"):
		_step(1)
	elif event.is_action_pressed("ui_accept"):
		activate()
	elif event.is_action_pressed("ui_cancel") and mode == "difficulty":
		mode = "main"
		index = 0
		_build()


func _step(d: int) -> void:
	for _i in rows.size():
		index = posmod(index + d, rows.size())
		if rows[index]["enabled"]:
			return


func activate() -> void:
	var row: Dictionary = rows[index]
	match row["action"]:
		"new":
			mode = "difficulty"
			_build()
		"start":
			start_new(row["id"])
		"continue":
			_busy = true
			if SaveSystem.load_and_enter(row["slot"]) != OK:
				_busy = false
		"load":
			var menu := GameMenu.new()
			menu.name = "GameMenu"
			add_child(menu)
			menu.open(["load"])
			await menu.closed
			_build()
		"quit":
			get_tree().quit()


## 開新局：清掉狀態、記下難度，從夢裡的燈市開始。
func start_new(difficulty: String) -> void:
	_busy = true
	GameState.new_game()
	GameState.set_flag("difficulty", difficulty)
	Game.go_to(TOWN_SCENE)


func _row_rect(i: int) -> Rect2:
	return Rect2(Screen.SIZE.x / 2.0 - 110, MENU_TOP + i * ROW_H, 220, ROW_H - 4)


func _row_at(pos: Vector2) -> int:
	for i in rows.size():
		if _row_rect(i).has_point(pos):
			return i
	return -1


func _draw() -> void:
	var font := Game.ui_font()
	var full := Rect2(Vector2.ZERO, Vector2(Screen.SIZE))
	if _backdrop != null:
		# 插圖慢慢往右飄一點點，像鏡頭在呼吸
		var drift := sin(_time * 0.08) * 12.0
		draw_texture_rect(_backdrop, full.grow(16).grow_individual(drift, 0, -drift, 0), false)
	draw_rect(full, Color(Pal.INK, 0.55))
	for l: Dictionary in _lanterns:
		var p := Vector2(l["x"] + sin(_time * 0.7 + l["phase"]) * 6.0, l["y"])
		var glow := 0.75 + 0.25 * sin(_time * 3.0 + l["phase"])
		draw_circle(p, l["size"] * 3.0, Color(1.0, 0.55, 0.25, 0.08 * glow))
		draw_rect(Rect2(p - Vector2(l["size"] / 2.0, l["size"] * 0.7), Vector2(l["size"], l["size"] * 1.4)), Color(0.95, 0.45, 0.25, 0.85 * glow))
	# 有書法標題圖（assets/ui/title_logo.png，480×160，去背）就用圖，沒有就用字型寫
	var logo := Art.ui_image("title_logo")
	if logo != null:
		draw_texture_rect(logo, Rect2(Screen.SIZE.x / 2.0 - 240, 40, 480, 160), false)
	else:
		var title := "燈下歸"
		var tw := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x
		var tp := Vector2(Screen.SIZE.x / 2.0 - tw / 2.0, 170)
		draw_string_outline(font, tp, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 64, 6, Color(Pal.INK, 0.9))
		draw_string(font, tp, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 64, Pal.GOLD)
	var sub := "第一章　白沙澳"
	var sw := font.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
	draw_string(font, Vector2(Screen.SIZE.x / 2.0 - sw / 2.0, 210), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Pal.PAPER_DARK)
	if mode == "difficulty":
		var head := "選一個難度（之後可以在選單裡改）"
		var hw := font.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
		draw_string(font, Vector2(Screen.SIZE.x / 2.0 - hw / 2.0, MENU_TOP - 16), head, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Pal.PAPER_DARK)
	for i in rows.size():
		var r := _row_rect(i)
		var row: Dictionary = rows[i]
		if i == index:
			draw_rect(r, Color(Pal.INK, 0.75))
			draw_rect(r, Color(Pal.GOLD, 0.7), false, 1.0)
		var color: Color = Pal.GOLD if i == index else (Pal.PAPER if row["enabled"] else Color(Pal.PAPER_DARK, 0.4))
		var w := font.get_string_size(row["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		draw_string_outline(font, Vector2(r.get_center().x - w / 2.0, r.position.y + 22), row["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, 4, Color(Pal.INK, 0.8))
		draw_string(font, Vector2(r.get_center().x - w / 2.0, r.position.y + 22), row["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, color)
	if mode == "difficulty":
		var desc: String = rows[index]["desc"]
		var box := Rect2(Screen.SIZE.x / 2.0 - 260, MENU_TOP + rows.size() * ROW_H + 10, 520, 50)
		draw_rect(box, Color(Pal.INK, 0.75))
		draw_multiline_string(font, box.position + Vector2(10, 20), desc, HORIZONTAL_ALIGNMENT_LEFT, box.size.x - 20, 14, 2, Pal.PAPER)
	var hint := "↑↓ 選　Enter 確定" + ("　Esc 返回" if mode == "difficulty" else "")
	var hw2 := font.get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
	draw_string(font, Vector2(Screen.SIZE.x / 2.0 - hw2 / 2.0, Screen.SIZE.y - 18), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Pal.PAPER_DARK)
