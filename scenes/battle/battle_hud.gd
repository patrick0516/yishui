extends CanvasLayer
## 戰鬥介面（docs/design/09 第 6 節的版位，ADR 0017）：
## 上方時間軸（接下來 8 次輪到誰）、左邊目前角色、右邊招式選單或出招預估、下方戰鬥紀錄、中間橫幅與提示。
## 只負責畫，戰鬥邏輯在 battle.gd 和 src/combat/。

const Pal := preload("res://src/art/palette.gd")
const Art := preload("res://src/art/art_library.gd")
const Screen := preload("res://src/core/screen.gd")
const SIDE := 180
const LOG_LINES := 3

var _canvas := Control.new()
var _portrait := TextureRect.new()
var timeline: Array = []          # [{name, team}]
var active: Fighter = null
var active_name := ""
var menu: Array = []              # [{label, sub, enabled}]
var menu_index := 0
var menu_title := ""
var preview_lines: Array = []
var threat_on := false            # 敵人範圍小按鈕開著
var show_threat_button := true
var preview_cards: Array = []     # 選目標時的招式預覽卡（battle.gd 的 _show_preview）
var hint := ""
var _log: Array = []
var _banner_title := ""
var _banner_image := ""   # 開戰標題、勝敗字的書法圖（assets/ui/<名字>.png），沒有圖就寫字
var _banner_sub := ""
var _story_lines: Array = []


func _ready() -> void:
	layer = 5
	_canvas.size = Vector2(Screen.SIZE)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_draw_all)
	add_child(_canvas)
	# 頭像用 TextureRect：直接在 _draw 裡畫匯入的圖，在相容渲染器上會變成白框
	_portrait.position = Vector2(16, 68)
	_portrait.size = Vector2(48, 48)
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	add_child(_portrait)


var _time := 0.0


## 氣滿時燭火要動，所以只在那時每幀重畫。
func _process(delta: float) -> void:
	_time += delta
	if active != null and active.team == "player" and active.qi >= 100:
		_canvas.queue_redraw()


func refresh() -> void:
	_portrait.visible = active != null
	if active != null:
		_portrait.texture = Art.portrait(active.actor_id)
	_canvas.queue_redraw()


func add_log(line: String) -> void:
	_log.append(line)
	while _log.size() > LOG_LINES:
		_log.pop_front()
	refresh()


func show_banner(t: String, sub: String, image := "") -> void:
	_banner_title = t
	_banner_image = image
	_banner_sub = sub
	refresh()


func hide_banner() -> void:
	_banner_title = ""
	_banner_sub = ""
	refresh()


## 棋盤上每個人身體佔的畫面範圍（battle.gd 每幀更新），提示框要避開。
var unit_rects: Array = []


## 劇情或教學的提示框：平常在棋盤上方中間，會蓋到人時改放到下方（記錄框上面）。
func show_story(lines: Array) -> void:
	_story_lines = lines.duplicate()
	refresh()


func hide_story() -> void:
	_story_lines.clear()
	refresh()


func _font() -> Font:
	return Game.ui_font()


## 面板底框：有 assets/ui/battle_panel.png（九宮格，四邊 12 像素）就用圖。
func _panel(r: Rect2, image := "battle_panel") -> void:
	if Art.draw_nine(_canvas, image, r, 12):
		return
	_canvas.draw_rect(r, Color(Pal.INK, 0.82))
	_canvas.draw_rect(r, Color(Pal.GOLD, 0.55), false, 1.0)


func _text(pos: Vector2, s: String, size: int = 16, color: Color = Pal.PAPER, width: float = -1.0) -> void:
	_canvas.draw_string(_font(), pos.round(), s, HORIZONTAL_ALIGNMENT_LEFT, width, size, color)


func _draw_all() -> void:
	_draw_timeline()
	_draw_active()
	_draw_menu()
	_draw_cards()
	_draw_threat_button()
	_draw_log()
	if not _story_lines.is_empty():
		_draw_story()
	if _banner_title != "":
		_draw_banner()


func _draw_timeline() -> void:
	if timeline.is_empty():
		return
	var r := Rect2(SIDE + 12, 8, Screen.SIZE.x - SIDE * 2 - 24, 44)
	_panel(r, "battle_timeline" if Art.ui_image("battle_timeline") != null else "battle_panel")
	_text(r.position + Vector2(8, 27), "順序", 14, Pal.GOLD)
	var x := r.position.x + 48
	var w := (r.size.x - 56) / 8.0
	for i in mini(timeline.size(), 8):
		var t: Dictionary = timeline[i]
		var box := Rect2(x + i * w, r.position.y + 6, w - 4, 32)
		var color: Color = Pal.GOLD if t["team"] == "player" else Pal.CINNABAR
		# 有小頭像就畫頭像加框（我方、敵方、首領三種框），沒有就畫名字方塊
		var face := Art.face(String(t.get("actor", "")))
		if face != null:
			var kind := "boss" if t.get("boss", false) else String(t["team"])
			var frame := Art.ui_image("battle_face_" + kind)
			var fr := Rect2(box.position + Vector2((box.size.x - 36) / 2.0, -2), Vector2(36, 36))
			_canvas.draw_texture_rect(face, Rect2(fr.position + Vector2(2, 2), Vector2(32, 32)), false)
			if frame != null:
				_canvas.draw_texture_rect(frame, fr, false)
			else:
				_canvas.draw_rect(fr, Color(color, 0.9), false, 2.0 if i == 0 else 1.0)
			continue
		_canvas.draw_rect(box, Color(color, 0.25 if i > 0 else 0.55))
		_canvas.draw_rect(box, Color(color, 0.9), false, 2.0 if i == 0 else 1.0)
		_text(box.position + Vector2(4, 22), t["name"], 13, Pal.PAPER, box.size.x - 6)


func _draw_active() -> void:
	if active == null:
		return
	var r := Rect2(8, 60, SIDE - 8, 196)
	_panel(r)
	var ring: Color = Pal.GOLD if active.team == "player" else Pal.CINNABAR
	var y := r.position.y + 8
	_text(Vector2(r.position.x + 62, y + 20), active_name, 18, ring, r.size.x - 66)
	_text(Vector2(r.position.x + 62, y + 42), "Lv %d" % active.level, 13, Pal.PAPER_DARK)
	y += 60
	_bar(Vector2(r.position.x + 8, y), "氣血", active.hp, active.max_hp(), Pal.CINNABAR)
	_bar(Vector2(r.position.x + 8, y + 36), "內力", active.mp, active.max_mp(), Color8(70, 120, 170))
	if active.team == "player":
		_qi_bar(Vector2(r.position.x + 8, y + 72), active.qi)
	var sts: Array = []
	for st: String in active.statuses:
		sts.append(DataLibrary.status(st).get("name", st))
	if not sts.is_empty():
		_text(Vector2(r.position.x + 8, r.end.y - 8), "、".join(sts), 13, Pal.PAPER_DARK, r.size.x - 16)
	if hint != "":
		var lines := hint.split("\n")
		var hr := Rect2(8, 264, SIDE - 8, 14 + lines.size() * 20)
		_panel(hr)
		for i in lines.size():
			_text(Vector2(hr.position.x + 8, hr.position.y + 22 + i * 20), lines[i], 14, Pal.PAPER_DARK, hr.size.x - 16)


func _bar(pos: Vector2, label: String, value: int, max_value: int, color: Color) -> void:
	_text(pos + Vector2(0, 14), label, 13, Pal.PAPER_DARK)
	var b := Rect2(pos + Vector2(34, 4), Vector2(SIDE - 58, 10))
	_canvas.draw_rect(b, Color(0.2, 0.15, 0.12))
	_canvas.draw_rect(Rect2(b.position, Vector2(b.size.x * clampf(float(value) / maxf(1, max_value), 0, 1), b.size.y)), color)
	_text(pos + Vector2(34, 30), "%d / %d" % [value, max_value], 11, Pal.PAPER_DARK)


## 氣條（09 第 6.5 節，120×12）：assets/ui/battle/qi_empty.png 是空的樣子、qi_full.png 是滿的樣子（照比例切），
## 滿 100 時在右端點起燭火 qi_candle.png（一排 6 幀，一秒 8 幀）。沒有圖就畫色塊，滿了畫一朵會晃的小火。
func _qi_bar(pos: Vector2, value: int) -> void:
	_text(pos + Vector2(0, 14), "氣", 13, Pal.PAPER_DARK)
	var b := Rect2(pos + Vector2(34, 3), Vector2(120, 12))
	var ratio := clampf(value / 100.0, 0.0, 1.0)
	var empty := Art.ui_image("battle/qi_empty")
	var full := Art.ui_image("battle/qi_full")
	if empty != null:
		_canvas.draw_texture_rect(empty, b, false)
	else:
		_canvas.draw_rect(b, Color(0.2, 0.15, 0.12))
	if ratio > 0.0:
		var filled := Rect2(b.position, Vector2(b.size.x * ratio, b.size.y))
		if full != null:
			_canvas.draw_texture_rect_region(full, filled, Rect2(0, 0, full.get_width() * ratio, full.get_height()))
		else:
			_canvas.draw_rect(filled, Pal.GOLD)
	if value >= 100:
		var candle := Art.ui_image("battle/qi_candle")
		var tip := Vector2(b.end.x - 6, b.position.y)
		if candle != null:
			var w := candle.get_width() / 6.0
			var frame := int(_time * 8.0) % 6
			_canvas.draw_texture_rect_region(candle, Rect2(tip - Vector2(w / 2.0, candle.get_height()), Vector2(w, candle.get_height())),
				Rect2(frame * w, 0, w, candle.get_height()))
		else:
			var sway := sin(_time * 9.0) * 1.5
			var h := 11.0 + sin(_time * 13.0) * 1.5
			_canvas.draw_colored_polygon(PackedVector2Array([tip + Vector2(-4, 0), tip + Vector2(sway, -h), tip + Vector2(4, 0)]), Color(0.95, 0.55, 0.15))
			_canvas.draw_colored_polygon(PackedVector2Array([tip + Vector2(-2, 0), tip + Vector2(sway * 0.6, -h * 0.6), tip + Vector2(2, 0)]), Color(1.0, 0.9, 0.55))
	_text(pos + Vector2(34, 30), "%d / 100" % value, 11, Pal.PAPER_DARK)


## 左下角的「敵人範圍」小按鈕：滑鼠點一下開、再點一下關（鍵盤是按住 Tab）。
## 有 assets/ui/battle/threat_button.png（開）和 threat_button_off.png（關）就用圖，96×28。
const THREAT_BUTTON := Rect2(8, 484, 96, 28)


func threat_button_at(pos: Vector2) -> bool:
	return show_threat_button and THREAT_BUTTON.has_point(pos)


func _draw_threat_button() -> void:
	if not show_threat_button:
		return
	var art := Art.ui_image("battle/threat_button" if threat_on else "battle/threat_button_off")
	if art != null:
		_canvas.draw_texture_rect(art, THREAT_BUTTON, false)
		return
	_canvas.draw_rect(THREAT_BUTTON, Color(Pal.CINNABAR, 0.85) if threat_on else Color(Pal.INK, 0.8))
	_canvas.draw_rect(THREAT_BUTTON, Color(Pal.GOLD, 0.8), false, 1.0)
	_text(THREAT_BUTTON.position + Vector2(8, 19), "敵人範圍", 13, Pal.PAPER)
	_text(THREAT_BUTTON.position + Vector2(66, 19), "Tab", 11, Pal.PAPER_DARK)


## 滑鼠在選單的第幾列；不在選單上回傳 -1（和 _draw_menu 用同一套位置）。
func menu_row_at(pos: Vector2) -> int:
	if menu.is_empty():
		return -1
	var x := Screen.SIZE.x - SIDE
	for i in menu.size():
		if Rect2(x + 4, 60 + 34 + i * 24, SIDE - 16, 22).has_point(pos):
			return i
	return -1


func _draw_menu() -> void:
	if menu.is_empty() and preview_lines.is_empty():
		return
	var x := Screen.SIZE.x - SIDE
	var h := 36 + menu.size() * 24 + (preview_lines.size() * 20 + 12 if not preview_lines.is_empty() else 0)
	var r := Rect2(x, 60, SIDE - 8, h)
	_panel(r)
	_text(r.position + Vector2(10, 24), menu_title, 15, Pal.GOLD, r.size.x - 20)
	var y := r.position.y + 34
	for i in menu.size():
		var m: Dictionary = menu[i]
		var color: Color = Pal.PAPER if m.get("enabled", true) else Color(Pal.PAPER_DARK, 0.45)
		if i == menu_index:
			_canvas.draw_rect(Rect2(r.position.x + 4, y, r.size.x - 8, 22), Color(Pal.GOLD, 0.25))
		var text_x := 12.0
		var icon: Texture2D = Art.icon(String(m["icon"])) if m.has("icon") else null
		if icon != null:
			_canvas.draw_texture_rect(icon, Rect2(r.position.x + 8, y + 1, 20, 20), false, Color(1, 1, 1, color.a))
			text_x = 32.0
		_text(Vector2(r.position.x + text_x, y + 17), m["label"], 15, color)
		if m.get("sub", "") != "":
			_text(Vector2(r.end.x - 56, y + 17), m["sub"], 12, Color(color, 0.8))
		y += 24
	if not preview_lines.is_empty():
		y += 6
		for line: String in preview_lines:
			_text(Vector2(r.position.x + 10, y + 16), line, 13, Pal.PAPER_DARK, r.size.x - 16)
			y += 20


## 招式預覽卡（docs/design/09 第 6.5 節，220×110）：浮在目標右邊（放不下就放左邊），多個目標往下疊，最多 3 張。
## 有 assets/ui/skill_card.png 就當九宮格底（四邊 12 像素），沒有就用戰鬥面板。
const CARD_SIZE := Vector2(220, 110)
const SIDE_NAMES := {"front": "正面", "side": "側面", "back": "背面"}


func _draw_cards() -> void:
	if preview_cards.is_empty():
		return
	var first: Dictionary = preview_cards[0]
	var anchor: Vector2 = first.get("anchor", Vector2(Screen.SIZE.x / 2.0, 120))
	var shown := mini(preview_cards.size(), 3)
	var total := Vector2(CARD_SIZE.x, shown * (CARD_SIZE.y + 6) - 6)
	var at := card_position(anchor, total, first.get("avoid", []))
	var x := at.x
	var y := at.y
	var total_h := total.y
	for i in shown:
		_draw_card(preview_cards[i], Rect2(Vector2(x, y + i * (CARD_SIZE.y + 6)), CARD_SIZE))
	if preview_cards.size() > shown:
		_text(Vector2(x + 8, y + total_h + 18), "另外還有 %d 人" % (preview_cards.size() - shown), 12, Pal.PAPER_DARK)


## 卡片放哪裡：試目標的右邊、左邊、正中，各配和目標同高、往下、往上三種高度（都擠在棋盤中間，不壓到兩側面板），
## 不蓋到目標，再挑蓋到最少其他人（avoid，每人一個框，第一個是出手的人，算兩倍）的位置。anchor 是目標格子的左上角（48×48），人物圖往上高出 48。
static func card_position(anchor: Vector2, size: Vector2, avoid: Array) -> Vector2:
	var left_bound := float(SIDE + 8)
	var right_bound := Screen.SIZE.x - SIDE - 8.0
	var top_bound := 56.0
	var bottom_bound := Screen.SIZE.y - 76.0
	var target := Rect2(anchor + Vector2(0, -48), Vector2(48, 96))
	var tries: Array = []
	for y: float in [anchor.y - 40, anchor.y + 56, anchor.y - 56 - size.y]:
		for x: float in [anchor.x + 58, anchor.x - 10 - size.x, anchor.x + 24 - size.x / 2.0]:
			tries.append(Vector2(x, y))
	var best := Vector2.ZERO
	var best_hits := 999
	for t: Vector2 in tries:
		var clamped := Vector2(clampf(t.x, left_bound, right_bound - size.x), clampf(t.y, top_bound, bottom_bound - size.y))
		var r := Rect2(clamped, size)
		if r.intersects(target):
			continue
		var hits := 0
		for i in avoid.size():
			if r.intersects(avoid[i]):
				hits += 2 if i == 0 else 1   # 第一個框是出手的人，最不該蓋住
		if hits < best_hits:
			best = clamped
			best_hits = hits
		if hits == 0:
			break
	if best_hits == 999:
		return Vector2(clampf(tries[0].x, left_bound, right_bound - size.x), clampf(tries[0].y, top_bound, bottom_bound - size.y))
	return best


func _draw_card(c: Dictionary, r: Rect2) -> void:
	if not Art.draw_nine(_canvas, "skill_card", r, 12):
		_panel(r)
	var icon := Art.icon("skills/" + String(c.get("skill", "")))
	var icon_rect := Rect2(r.position + Vector2(10, 10), Vector2(32, 32))
	if icon != null:
		_canvas.draw_texture_rect(icon, icon_rect, false)
	else:
		_canvas.draw_rect(icon_rect, Color(Pal.INK, 0.9))
		_canvas.draw_rect(icon_rect, Color(Pal.GOLD, 0.8), false, 1.0)
		_text(icon_rect.position + Vector2(8, 23), String(c.get("skill_name", "")).left(1), 16, Pal.GOLD)
	var side := String(c.get("side", "front"))
	var side_color: Color = Pal.CINNABAR if side == "back" else (Pal.GOLD if side == "side" else Pal.PAPER_DARK)
	_text(r.position + Vector2(50, 24), String(c.get("target", "")), 15, Pal.PAPER, 100)
	_text(r.position + Vector2(r.size.x - 62, 24), SIDE_NAMES.get(side, side) + ("・合圍" if c.get("flanked", false) else ""), 12, side_color, 56)
	_text(r.position + Vector2(50, 42), String(c.get("skill_name", "")), 12, Pal.PAPER_DARK, 160)
	_text(r.position + Vector2(12, 66), "傷害 %d–%d" % [c.get("low", 0), c.get("high", 0)], 16, Pal.GOLD)
	_text(r.position + Vector2(130, 66), "命中 %d%%" % c.get("hit", 0), 14, Pal.PAPER)
	_text(r.position + Vector2(12, 86), "暴擊 %d%%　被擋 %d%%" % [c.get("crit", 0), c.get("block", 0)], 13, Pal.PAPER_DARK)
	var effects: Array = c.get("effects", [])
	if not effects.is_empty():
		var parts: Array = []
		for e: Dictionary in effects:
			parts.append("%s %d%%" % [e["name"], e["chance"]])
		_text(r.position + Vector2(12, 104), "　".join(parts), 12, Pal.CINNABAR.lightened(0.3), r.size.x - 20)


func _draw_log() -> void:
	if _log.is_empty():
		return
	var r := Rect2(SIDE + 12, Screen.SIZE.y - 70, Screen.SIZE.x - SIDE * 2 - 24, 62)
	_panel(r)
	for i in _log.size():
		_text(Vector2(r.position.x + 10, r.position.y + 19 + i * 19), _log[i], 14, Pal.PAPER, r.size.x - 20)


func _draw_story() -> void:
	var w := 560.0
	var r := story_rect(_story_lines.size(), w, unit_rects)
	_panel(r)
	for i in _story_lines.size():
		_text(Vector2(r.position.x + 14, r.position.y + 28 + i * 24), _story_lines[i], 16, Pal.PAPER, w - 28)


## 提示框放哪：先試上方（y 60），再試下方（記錄框上面），挑蓋到最少人的那個，一樣多就放上方。
static func story_rect(line_count: int, width: float, avoid: Array) -> Rect2:
	var h := 16.0 + line_count * 24.0
	var x := (Screen.SIZE.x - width) / 2.0
	var tries := [Rect2(x, 60, width, h), Rect2(x, Screen.SIZE.y - 76 - h, width, h)]
	var best: Rect2 = tries[0]
	var best_hits := 1 << 20
	for r: Rect2 in tries:
		var hits := 0
		for a: Rect2 in avoid:
			if r.intersects(a):
				hits += 1
		if hits < best_hits:
			best = r
			best_hits = hits
	return best


func _draw_banner() -> void:
	var r := Rect2(0, Screen.SIZE.y / 2.0 - 54, Screen.SIZE.x, 96)
	var f := _font()
	var art := Art.ui_image(_banner_image) if _banner_image != "" else null
	if art != null:
		# 書法圖：開戰標題 480×96、勝敗字 192×192，置中，副標寫在下面
		var size := Vector2(art.get_size())
		var at := Vector2((Screen.SIZE.x - size.x) / 2.0, Screen.SIZE.y / 2.0 - size.y / 2.0 - 16)
		_canvas.draw_rect(Rect2(0, at.y - 8, Screen.SIZE.x, size.y + 48), Color(Pal.INK, 0.6))
		_canvas.draw_texture_rect(art, Rect2(at, size), false)
		var sw0 := f.get_string_size(_banner_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		_canvas.draw_string(f, Vector2((Screen.SIZE.x - sw0) / 2.0, at.y + size.y + 28).round(), _banner_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Pal.PAPER)
		return
	_canvas.draw_rect(r, Color(Pal.INK, 0.8))
	var tw := f.get_string_size(_banner_title, HORIZONTAL_ALIGNMENT_LEFT, -1, 40).x
	_canvas.draw_string(f, Vector2((Screen.SIZE.x - tw) / 2.0, r.position.y + 50).round(), _banner_title, HORIZONTAL_ALIGNMENT_LEFT, -1, 40, Pal.GOLD)
	var sw := f.get_string_size(_banner_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	_canvas.draw_string(f, Vector2((Screen.SIZE.x - sw) / 2.0, r.position.y + 80).round(), _banner_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Pal.PAPER)
