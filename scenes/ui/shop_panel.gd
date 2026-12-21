class_name ShopPanel
extends CanvasLayer
## 何四娘的攤子（漁港開場設計書 5.4，ADR 0019）：上下選、Enter 買或賣、Esc 離開。
## 錢和物品都在旗標裡（StateChanges）。劇本寫「演出：商店 he_siniang」打開，關掉時發出 closed。

signal closed

const Pal := preload("res://src/art/palette.gd")
const Screen := preload("res://src/core/screen.gd")
const Art := preload("res://src/art/art_library.gd")
const ROW_H := 26

var shop: Dictionary = {}
var rows: Array = []        # [{kind: buy/sell/leave, item, price}]
var index := 0
var message := ""
var _canvas := Control.new()


func open(shop_id: String) -> void:
	layer = 20
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/shops.json"))
	shop = all.get(shop_id, {})
	_canvas.size = Vector2(Screen.SIZE)
	_canvas.draw.connect(_draw_panel)
	add_child(_canvas)
	_build_rows()


func _price(base: int) -> int:
	if shop.has("discount_flag") and GameState.get_flag(shop["discount_flag"], false):
		return maxi(1, floori(base * float(shop.get("discount", 1.0))))
	return base


func _build_rows() -> void:
	rows.clear()
	for g: Dictionary in shop.get("goods", []):
		rows.append({"kind": "buy", "item": g["item"], "price": _price(int(g["price"]))})
	for item: String in shop.get("buys", []):
		var sell := int(DataLibrary.item(item).get("sell", 0))
		if sell > 0:
			rows.append({"kind": "sell", "item": item, "price": sell})
	rows.append({"kind": "leave"})
	index = clampi(index, 0, rows.size() - 1)
	_canvas.queue_redraw()


func _input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed("ui_up"):
		index = posmod(index - 1, rows.size())
	elif event.is_action_pressed("ui_down"):
		index = posmod(index + 1, rows.size())
	elif event.is_action_pressed("ui_accept"):
		_pick(rows[index])
	elif event.is_action_pressed("ui_cancel"):
		_close()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var i := _row_at(event.position)
		if i >= 0:
			if i == index:
				_pick(rows[index])
			index = i
	_canvas.queue_redraw()


func _row_at(pos: Vector2) -> int:
	var r := _panel_rect()
	var i := floori((pos.y - r.position.y - 56) / ROW_H)
	return i if r.has_point(pos) and i >= 0 and i < rows.size() else -1


func _pick(row: Dictionary) -> void:
	var state := GameState.data
	match row["kind"]:
		"leave":
			_close()
		"buy":
			var money := int(state.get_flag("money", 0))
			if money < int(row["price"]):
				message = "錢不夠。"
				return
			state.set_flag("money", money - int(row["price"]))
			StateChanges.add_item(state, row["item"], 1)
			message = "買了%s。" % DataLibrary.item(row["item"]).get("name", row["item"])
			if row["item"] == "new_sandals":
				message = "何四娘：「這雙配你那身袍子，一樣不搭。」"
		"sell":
			if StateChanges.item_count(state, row["item"]) <= 0:
				message = "身上沒有%s。" % DataLibrary.item(row["item"]).get("name", row["item"])
				return
			StateChanges.add_item(state, row["item"], -1)
			state.set_flag("money", int(state.get_flag("money", 0)) + int(row["price"]))
			message = "賣了一條，得 %d 文。" % row["price"]


func _close() -> void:
	closed.emit()
	queue_free()


func _panel_rect() -> Rect2:
	return Rect2(Screen.SIZE.x / 2.0 - 220, 70, 440, 56 + rows.size() * ROW_H + 60)


func _draw_panel() -> void:
	var font := Game.ui_font()
	var r := _panel_rect()
	_canvas.draw_rect(Rect2(Vector2.ZERO, Vector2(Screen.SIZE)), Color(0, 0, 0, 0.35))
	if not Art.draw_panel(_canvas, r):
		_canvas.draw_rect(r, Color(Pal.INK, 0.92))
		_canvas.draw_rect(r, Color(Pal.GOLD, 0.7), false, 1.0)
	_canvas.draw_string(font, r.position + Vector2(16, 30), shop.get("name", "店"), HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Pal.GOLD)
	var money_text := "身上 %d 文" % int(GameState.get_flag("money", 0))
	_canvas.draw_string(font, Vector2(r.end.x - 130, r.position.y + 30), money_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Pal.PAPER)
	for i in rows.size():
		var row: Dictionary = rows[i]
		var y := r.position.y + 56 + i * ROW_H
		if i == index:
			_canvas.draw_rect(Rect2(r.position.x + 8, y, r.size.x - 16, ROW_H - 2), Color(Pal.GOLD, 0.25))
		var label := "離開"
		var right := ""
		if row["kind"] != "leave":
			var item := DataLibrary.item(row["item"])
			label = ("買　" if row["kind"] == "buy" else "賣　") + String(item.get("name", row["item"]))
			right = "%d 文" % row["price"]
			if row["kind"] == "sell":
				right += "（有 %d）" % StateChanges.item_count(GameState.data, row["item"])
		var text_x := 20.0
		if row["kind"] != "leave":
			var icon := Art.item_icon(row["item"])
			if icon != null:
				_canvas.draw_texture_rect(icon, Rect2(r.position.x + 14, y + 1, 22, 22), false)
				text_x = 42.0
		_canvas.draw_string(font, Vector2(r.position.x + text_x, y + 19), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Pal.PAPER)
		_canvas.draw_string(font, Vector2(r.end.x - 150, y + 19), right, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Pal.PAPER_DARK)
	var desc := ""
	if rows[index]["kind"] != "leave":
		desc = String(DataLibrary.item(rows[index]["item"]).get("desc", ""))
	_canvas.draw_string(font, Vector2(r.position.x + 16, r.end.y - 34), desc, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 32, 13, Pal.PAPER_DARK)
	_canvas.draw_string(font, Vector2(r.position.x + 16, r.end.y - 12), message, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 32, 14, Pal.GOLD)
