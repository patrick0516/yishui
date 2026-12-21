class_name FishFlip
extends CanvasLayer
## 村務「翻魚乾」（漁港開場設計書 5.1，ADR 0019）：6 條魚乾，每條上面標一個方向，
## 照順序按對的方向鍵翻面；按錯魚乾掉到地上，按 Enter 撿起來才能繼續。Esc 放棄。
## 結束時發出 finished(won)。

signal finished(won: bool)

const Pal := preload("res://src/art/palette.gd")
const Screen := preload("res://src/core/screen.gd")
const Art := preload("res://src/art/art_library.gd")
const ARROWS := {"ui_up": "↑", "ui_down": "↓", "ui_left": "←", "ui_right": "→"}
const COUNT := 6

var need: Array = []
var flipped := 0
var dropped := false
var _canvas := Control.new()
var _rng := RandomNumberGenerator.new()


func start(seed_value: int = 0) -> void:
	layer = 20
	_rng.seed = seed_value if seed_value != 0 else randi()
	var keys := ARROWS.keys()
	for i in COUNT:
		need.append(keys[_rng.randi_range(0, keys.size() - 1)])
	_canvas.size = Vector2(Screen.SIZE)
	_canvas.draw.connect(_draw_game)
	add_child(_canvas)


## 照現在要的方向按（給測試和錄影用）。
func expected_action() -> String:
	return "ui_accept" if dropped else need[flipped]


func _input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	get_viewport().set_input_as_handled()
	for action: String in ["ui_cancel", "ui_accept", "ui_up", "ui_down", "ui_left", "ui_right"]:
		if event.is_action_pressed(action):
			_press(action)
			return


## 處理一個按鍵（_input 和測試都走這裡）。
func _press(action: String) -> void:
	if action == "ui_cancel":
		_end(false)
		return
	if dropped:
		if action == "ui_accept":
			dropped = false
	elif ARROWS.has(action):
		if action == need[flipped]:
			flipped += 1
			if flipped >= COUNT:
				_canvas.queue_redraw()
				if is_inside_tree():
					await get_tree().create_timer(0.5).timeout
				_end(true)
				return
		else:
			dropped = true
	_canvas.queue_redraw()


func _end(won: bool) -> void:
	finished.emit(won)
	queue_free()


func _draw_game() -> void:
	var font := Game.ui_font()
	var r := Rect2(Screen.SIZE.x / 2.0 - 300, 110, 600, 250)
	_canvas.draw_rect(Rect2(Vector2.ZERO, Vector2(Screen.SIZE)), Color(0, 0, 0, 0.35))
	if not Art.draw_panel(_canvas, r):
		_canvas.draw_rect(r, Color(Pal.INK, 0.92))
		_canvas.draw_rect(r, Color(Pal.GOLD, 0.7), false, 1.0)
	_canvas.draw_string(font, r.position + Vector2(16, 30), "翻魚乾", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Pal.GOLD)
	_canvas.draw_string(font, r.position + Vector2(110, 30), "照箭頭按方向鍵，一條一條翻面", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Pal.PAPER_DARK)
	# 竹架：兩根橫竿，魚乾一條一條掛在下面
	var pole_y := r.position.y + 78
	for k in 2:
		var py := pole_y + k * 4
		_canvas.draw_line(Vector2(r.position.x + 24, py), Vector2(r.end.x - 24, py), Pal.WOOD.lightened(0.35 - k * 0.2), 3.0)
	for k in 7:
		var kx := r.position.x + 24 + k * (r.size.x - 48) / 6.0
		_canvas.draw_line(Vector2(kx, pole_y - 3), Vector2(kx, pole_y + 7), Pal.WOOD_DARK, 2.0)
	for i in COUNT:
		var cx := r.position.x + 75 + i * 90
		var top := pole_y + 8
		var is_drop := dropped and i == flipped
		if is_drop:
			top += 78
		else:
			_canvas.draw_line(Vector2(cx, pole_y + 4), Vector2(cx, top + 2), Pal.PAPER_DARK.darkened(0.3), 1.0)
		_draw_fish(Vector2(cx, top), i < flipped, i == flipped and not dropped, is_drop)
		if i >= flipped and not is_drop:
			var col: Color = Pal.GOLD if i == flipped else Color(Pal.PAPER_DARK, 0.55)
			_canvas.draw_string(font, Vector2(cx - 9, r.position.y + 62), ARROWS[need[i]], HORIZONTAL_ALIGNMENT_LEFT, -1, 22, col)
	_canvas.draw_string(font, Vector2(r.position.x + 16, r.end.y - 44), "翻了 %d／%d" % [flipped, COUNT], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Pal.PAPER_DARK)
	var tip := "掉到地上了！按 Enter 撿起來。" if dropped else "Esc 不做了"
	_canvas.draw_string(font, Vector2(r.position.x + 16, r.end.y - 18), tip, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Pal.GOLD if dropped else Pal.PAPER_DARK)


## 一條魚乾，頭朝上掛著。曬過的一面（翻好的）是深一點的金褐色，還沒翻的是淡的魚肚白。
func _draw_fish(top: Vector2, done: bool, current: bool, on_ground: bool) -> void:
	# 有美術圖就用圖：assets/sprites/props/fish_flip_fresh.png（還沒翻）和 fish_flip_dried.png（翻好），各 32×64、頭朝上
	var tex := Art.prop_image("fish_flip_dried" if done else "fish_flip_fresh")
	if tex != null:
		var rect := Rect2(top + Vector2(-16, 0), Vector2(32, 64))
		if on_ground:
			_canvas.draw_set_transform(top + Vector2(0, 33), PI / 2.0)
			_canvas.draw_texture_rect(tex, Rect2(Vector2(-16, -32), Vector2(32, 64)), false, Color(0.85, 0.85, 0.85))
			_canvas.draw_set_transform(Vector2.ZERO)
		else:
			_canvas.draw_texture_rect(tex, rect, false)
		if current:
			_canvas.draw_rect(rect.grow(2), Pal.GOLD, false, 1.5)
		return
	var belly: Color = Color8(196, 150, 92) if done else Color8(226, 214, 184)
	var back: Color = belly.darkened(0.28)
	if on_ground:
		belly = belly.darkened(0.15)
		back = back.darkened(0.15)
	var body := PackedVector2Array()
	for k in 16:
		var t := float(k) / 15.0 * PI
		body.append(top + Vector2(-sin(t) * 11.0, 6 + t / PI * 54.0))
	for k in 16:
		var t := PI - float(k) / 15.0 * PI
		body.append(top + Vector2(sin(t) * 13.0, 6 + t / PI * 54.0))
	if on_ground:
		var c := top + Vector2(0, 33)
		for k in body.size():
			var d := body[k] - c
			body[k] = c + Vector2(d.y, -d.x * 0.9)
	_canvas.draw_colored_polygon(body, belly)
	var tail_base := top + (Vector2(25, 33) if on_ground else Vector2(0, 58))
	var tail := PackedVector2Array([tail_base, tail_base + (Vector2(14, -9) if on_ground else Vector2(-9, 14)), tail_base + (Vector2(14, 9) if on_ground else Vector2(9, 14))])
	_canvas.draw_colored_polygon(tail, back)
	for k in 4:
		var a := body[3 + k * 3]
		var b := body[body.size() - 4 - k * 3]
		_canvas.draw_line(a.lerp(b, 0.15), a.lerp(b, 0.85), Color(back, 0.55), 1.0)
	var eye := top + (Vector2(-21, 36) if on_ground else Vector2(-3, 12))
	_canvas.draw_circle(eye, 1.6, Pal.INK)
	_canvas.draw_polyline(body + PackedVector2Array([body[0]]), back.darkened(0.2), 1.0)
	if current:
		_canvas.draw_polyline(body + PackedVector2Array([body[0]]), Pal.GOLD, 1.5)
