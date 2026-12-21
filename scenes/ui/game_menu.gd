class_name GameMenu
extends CanvasLayer
## 遊戲選單（Esc）：背包、人物、存檔、讀檔、難度、回標題。
## 左右換分頁、上下選、Enter 確定、Esc 關掉；滑鼠點分頁或點一列（點同一列第二下等於 Enter）。
## 錢、物品、好感、標籤都從旗標讀（ADR 0019），存讀檔走 SaveSystem。

signal closed

const Pal := preload("res://src/art/palette.gd")
const Screen := preload("res://src/core/screen.gd")
const Art := preload("res://src/art/art_library.gd")
const TITLE_SCENE := "res://scenes/title/title.tscn"
const TOWN_TABS := ["bag", "people", "save", "load", "difficulty", "title"]
const BATTLE_TABS := ["difficulty", "load", "title"]
const TAB_NAMES := {"bag": "背包", "people": "人物", "save": "存檔", "load": "讀檔", "difficulty": "難度", "title": "回標題"}
const KIND_NAMES := {"consumable": "藥物", "equipment": "兵器", "story": "劇情", "collection": "收藏", "gift": "禮物", "material": "雜物"}
const DIFFICULTIES := [
	{"id": "easy", "name": "江湖新秀", "desc": "敵人下手輕一些（傷害 ×0.85），也不會刻意繞到你背後。想看故事就選這個。"},
	{"id": "normal", "name": "行走江湖", "desc": "照設計的難度。沈鐸會集中打你、會兩面夾你，多數人第一次打得過。"},
	{"id": "hard", "name": "武林高手", "desc": "敵人傷害 ×1.2。每一步都要想站位和收招。"},
]
const PEOPLE := ["fisher_wife", "old_fisher", "lookout", "xiaoqi", "old_wang", "he_siniang", "a_you", "zhou_sao", "cat"]
const PANEL := Rect2(100, 50, 760, 440)
const TAB_H := 34
const ROW_H := 30
const PEOPLE_LIST_W := 400.0

var tabs: Array = TOWN_TABS
var tab := 0
var index := 0
var rows: Array = []        # 這一頁的列：{text, right, enabled, action, ...}
var detail := ""            # 右邊或下面的說明
var message := ""
var confirming := ""        # 等第二次 Enter 確認的動作（覆蓋存檔、回標題）
var _canvas := Control.new()


func open(tab_list: Array = TOWN_TABS, start_tab := "") -> void:
	layer = 30
	tabs = tab_list
	tab = maxi(0, tabs.find(start_tab))
	_canvas.size = Vector2(Screen.SIZE)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_draw_menu)
	add_child(_canvas)
	_build()


func current_tab() -> String:
	return tabs[tab]


# ---------------------------------------------------------------- 每一頁的內容

func _build() -> void:
	rows.clear()
	detail = ""
	match current_tab():
		"bag":
			_build_bag()
		"people":
			_build_people()
		"save":
			_build_slots(true)
		"load":
			_build_slots(false)
		"difficulty":
			_build_difficulty()
		"title":
			rows.append({"text": "回到標題畫面", "right": "", "enabled": true, "action": "title"})
			detail = "沒存檔的進度會不見。按兩下 Enter 確定。"
	index = clampi(index, 0, maxi(0, rows.size() - 1))
	if current_tab() != "bag" and not rows.is_empty() and not rows[index]["enabled"]:
		for i in rows.size():
			if rows[i]["enabled"]:
				index = i
				break
	_update_detail()
	_canvas.queue_redraw()


func _build_bag() -> void:
	var items := StateChanges.inventory(GameState.data)
	for entry: Dictionary in items:
		var it := DataLibrary.item(entry["id"])
		Art.item_icon(entry["id"])  # 先載入，不要在繪製途中載圖
		rows.append({"text": String(it.get("name", entry["id"])), "right": "×%d" % entry["count"],
			"enabled": it.get("town_use", false), "action": "use", "item": entry["id"],
			"kind": KIND_NAMES.get(it.get("kind", ""), ""), "desc": String(it.get("desc", ""))})
	if rows.is_empty():
		detail = "身上什麼都沒有。"


func _build_people() -> void:
	var state := GameState.data
	var party: Dictionary = state.get_flag("combat_party", {})
	var hero: Dictionary = CombatProgress.record_for(party, "hero")
	var level := int(hero.get("level", 1))
	rows.append({"text": "海生", "right": "第 %d 級　經驗 %d／%d　氣血 %d／%d" % [level, int(hero.get("exp", 0)),
		CombatProgress.exp_to_next(level), state.hero_hp, state.hero_max_hp], "enabled": true, "action": "", "actor": "hero",
		"desc": "身上 %d 文。%s" % [int(state.get_flag("money", 0)), _ally_line()]})
	for actor: String in PEOPLE:
		if not _met(actor):
			continue
		var tags: Array = state.get_flag("tags_" + actor, [])
		var value := StateChanges.favor(state, actor)
		rows.append({"text": String(_speakers().get(actor, actor)), "right": StateChanges.favor_stage(value), "enabled": true, "action": "",
			"actor": actor, "favor": value,
			"desc": ("標籤：" + "、".join(tags)) if not tags.is_empty() else "還沒有標籤。"})
	# 頭像在這裡先載入，人物卡畫的時候才不會在繪製途中載圖（Compatibility 渲染器那一幀會畫成白塊）
	for row: Dictionary in rows:
		if row.has("actor"):
			row["portrait"] = Art.portrait(String(row["actor"]))
	var factions: Dictionary = _relations().get("factions", {})
	for flag: String in factions:
		if state.flags.has(flag):
			rows.append({"text": String(factions[flag]), "right": "聲望 %+d" % int(state.get_flag(flag, 0)), "enabled": true,
				"action": "", "desc": "勢力聲望 −1000 到 1000。"})


func _ally_line() -> String:
	var ally := Party.ally_name()
	return "同伴：%s。" % ally if not ally.is_empty() else "還沒有同伴。"


## 見過面的人才列：說過話、有好感變動或標籤。
func _met(actor: String) -> bool:
	var f := GameState.data.flags
	if f.has("favor_" + actor) or f.has("tags_" + actor):
		return true
	match actor:
		"fisher_wife":
			return f.get("woke_up", false)
		"old_fisher":
			return f.get("met_old_fisher", false)
		"lookout":
			return f.get("met_xiaoliu", false)
		"xiaoqi":
			return f.get("xiaoqi_arrived", false)
		"cat":
			return f.get("possession_awakened", false)
	return f.get("woke_up", false) and actor in ["old_wang", "he_siniang", "a_you", "zhou_sao"] and f.get("lamp_called", false)


func _build_slots(saving: bool) -> void:
	var slots: Array = SaveSystem.SLOTS if saving else [SaveSystem.AUTO_SLOT] + SaveSystem.SLOTS
	for slot: int in slots:
		var info := SaveSystem.slot_summary(slot)
		var text := "自動存檔" if slot == SaveSystem.AUTO_SLOT else "存檔 %d" % slot
		var right := "（空）"
		if info.get("exists", false):
			right = "%s　%s　第 %d 級" % [info["place"], info["time"], info["level"]]
		rows.append({"text": text, "right": right, "enabled": saving or info.get("exists", false),
			"action": "save" if saving else "load", "slot": slot,
			"desc": ("存於 %s　%s　%d 文" % [String(info["saved_at"]).replace("T", " "), info["difficulty"], info["money"]]) if info.get("exists", false) else ""})


func _build_difficulty() -> void:
	var now := String(GameState.get_flag("difficulty", "normal"))
	for d: Dictionary in DIFFICULTIES:
		rows.append({"text": ("● " if d["id"] == now else "　 ") + d["name"], "right": "預設" if d["id"] == "normal" else "",
			"enabled": true, "action": "difficulty", "id": d["id"], "desc": d["desc"]})


func _update_detail() -> void:
	if rows.is_empty():
		return
	var row: Dictionary = rows[index]
	if current_tab() != "title":
		detail = String(row.get("desc", ""))
	if current_tab() == "bag":
		detail = "【%s】%s" % [row["kind"], row["desc"]] + ("　Enter 使用" if row["enabled"] else "")


# ---------------------------------------------------------------- 按鍵與滑鼠

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			_click(event.position)
		get_viewport().set_input_as_handled()
		return
	if not event.is_pressed() or event.is_echo():
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed("ui_cancel"):
		close()
	elif event.is_action_pressed("ui_left"):
		switch_tab(tab - 1)
	elif event.is_action_pressed("ui_right"):
		switch_tab(tab + 1)
	elif event.is_action_pressed("ui_up") and not rows.is_empty():
		_select(posmod(index - 1, rows.size()))
	elif event.is_action_pressed("ui_down") and not rows.is_empty():
		_select(posmod(index + 1, rows.size()))
	elif event.is_action_pressed("ui_accept"):
		activate()


func _click(pos: Vector2) -> void:
	for i in tabs.size():
		if _tab_rect(i).has_point(pos):
			switch_tab(i)
			return
	for i in rows.size():
		if _row_rect(i).has_point(pos):
			if i == index:
				activate()
			else:
				_select(i)
			return
	if not PANEL.has_point(pos):
		close()


func switch_tab(i: int) -> void:
	tab = posmod(i, tabs.size())
	index = 0
	message = ""
	confirming = ""
	_build()


func _select(i: int) -> void:
	index = i
	confirming = ""
	_update_detail()
	_canvas.queue_redraw()


## 對選中的那一列按 Enter。
func activate() -> void:
	if rows.is_empty():
		return
	var row: Dictionary = rows[index]
	if not row["enabled"]:
		return
	match row["action"]:
		"use":
			message = use_item(row["item"])
			_build()
		"save":
			var key := "save%d" % row["slot"]
			if SaveSystem.has_slot(row["slot"]) and confirming != key:
				confirming = key
				message = "這格已經有存檔，再按一次 Enter 蓋過去。"
			else:
				var err := SaveSystem.save_slot(row["slot"])
				message = "存好了。" if err == OK else "存檔失敗（%s）。" % error_string(err)
				confirming = ""
				_build()
		"load":
			if SaveSystem.load_and_enter(row["slot"]) == OK:
				_end()
			else:
				message = "這個存檔讀不出來。"
		"difficulty":
			GameState.set_flag("difficulty", row["id"])
			message = "難度改成%s。打仗時才看得出差別。" % row["text"].substr(2)
			_build()
		"title":
			if confirming != "title":
				confirming = "title"
				message = "再按一次 Enter 回標題。"
			else:
				Game.go_to(TITLE_SCENE)
				_end()
	_canvas.queue_redraw()


## 在城鎮用東西：魚乾回固定氣血，金創藥回氣血上限的比例。回傳要顯示的話。
static func use_item(item_id: String) -> String:
	var state := GameState.data
	var it := DataLibrary.item(item_id)
	if StateChanges.item_count(state, item_id) <= 0:
		return ""
	if state.hero_hp >= state.hero_max_hp:
		return "氣血是滿的，先收著。"
	var heal := int(it.get("heal", 0))
	if it.has("heal_ratio"):
		heal = roundi(state.hero_max_hp * float(it["heal_ratio"]))
	var before := state.hero_hp
	state.hero_hp = mini(state.hero_max_hp, state.hero_hp + heal)
	StateChanges.add_item(state, item_id, -1)
	return "吃了%s，氣血回了 %d。" % [it.get("name", item_id), state.hero_hp - before]


func close() -> void:
	closed.emit()
	queue_free()


func _end() -> void:
	closed.emit()
	queue_free()


static func _speakers() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/speakers.json"))


static func _relations() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/relations.json"))


# ---------------------------------------------------------------- 畫面

func _tab_rect(i: int) -> Rect2:
	var w := (PANEL.size.x - 32) / tabs.size()
	return Rect2(PANEL.position.x + 16 + i * w, PANEL.position.y + 14, w - 6, TAB_H - 6)


func _row_rect(i: int) -> Rect2:
	var width := PANEL.size.x - 48
	if current_tab() == "people":
		width = PEOPLE_LIST_W  # 右邊留給人物卡
	return Rect2(PANEL.position.x + 24, PANEL.position.y + 64 + i * ROW_H, width, ROW_H - 4)


## 人物頁右邊的人物卡：頭像、名字、好感階段（六格刻度）、一兩句介紹、標籤。
func _draw_person_card(font: Font, row: Dictionary) -> void:
	var actor := String(row.get("actor", ""))
	if actor.is_empty():
		return
	var card := Rect2(PANEL.position.x + 24 + PEOPLE_LIST_W + 16, PANEL.position.y + 64, PANEL.size.x - 48 - PEOPLE_LIST_W - 16, 268)
	_canvas.draw_rect(card, Color(Pal.INK.lightened(0.06), 0.9))
	_canvas.draw_rect(card, Color(Pal.GOLD, 0.35), false, 1.0)
	var face := Rect2(card.position + Vector2(12, 12), Vector2(96, 96))
	var tex: Texture2D = row.get("portrait")
	_canvas.draw_rect(face.grow(2), Color(Pal.GOLD, 0.5), false, 1.0)
	if tex != null:
		_canvas.draw_texture_rect(tex, face, false)
	var name_pos := Vector2(face.end.x + 14, face.position.y + 22)
	_canvas.draw_string(font, name_pos, String(row["text"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Pal.GOLD)
	if row.has("favor"):
		var stage := StateChanges.favor_stage(int(row["favor"]))
		_canvas.draw_string(font, name_pos + Vector2(0, 28), "好感：" + stage, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Pal.PAPER)
		# 六個階段的刻度，從仇視到生死之交，亮到目前這一格
		var stages: Array = StateChanges.favor_stages()
		var lit := 0
		for k in stages.size():
			if int(row["favor"]) >= int(stages[k]["min"]):
				lit = stages.size() - k
				break
		for k in stages.size():
			var tick := Rect2(name_pos + Vector2(k * 22, 40), Vector2(18, 6))
			_canvas.draw_rect(tick, Pal.GOLD if k < lit else Color(Pal.PAPER_DARK, 0.3))
	var bio := String(_bios().get(actor, ""))
	var text_box := Rect2(card.position + Vector2(12, 124), Vector2(card.size.x - 24, 100))
	_canvas.draw_multiline_string(font, text_box.position + Vector2(0, 16), bio, HORIZONTAL_ALIGNMENT_LEFT, text_box.size.x, 14, 5, Pal.PAPER)


static var _bio_cache: Dictionary = {}


static func _bios() -> Dictionary:
	if _bio_cache.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/people.json"))
		if parsed is Dictionary:
			_bio_cache = parsed
	return _bio_cache


func _draw_menu() -> void:
	var font := Game.ui_font()
	_canvas.draw_rect(Rect2(Vector2.ZERO, Vector2(Screen.SIZE)), Color(0, 0, 0, 0.45))
	if not Art.draw_panel(_canvas, PANEL):
		_canvas.draw_rect(PANEL, Color(Pal.INK, 0.95))
		_canvas.draw_rect(PANEL, Color(Pal.GOLD, 0.75), false, 1.0)
		_canvas.draw_rect(PANEL.grow(-4), Color(Pal.GOLD, 0.25), false, 1.0)
	for i in tabs.size():
		var r := _tab_rect(i)
		var on := i == tab
		if on:
			_canvas.draw_rect(r, Color(Pal.GOLD, 0.22))
			_canvas.draw_line(r.position + Vector2(0, r.size.y), r.end, Pal.GOLD, 2.0)
		var tab_name: String = TAB_NAMES[tabs[i]]
		var w := font.get_string_size(tab_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		_canvas.draw_string(font, Vector2(r.get_center().x - w / 2.0, r.position.y + 20), tab_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 16,
			Pal.GOLD if on else Pal.PAPER_DARK)
	if current_tab() == "bag":
		_canvas.draw_string(font, Vector2(PANEL.end.x - 140, PANEL.position.y + 58), "身上 %d 文" % int(GameState.get_flag("money", 0)),
			HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Pal.GOLD)
	for i in rows.size():
		var r := _row_rect(i)
		var row: Dictionary = rows[i]
		if i == index:
			_canvas.draw_rect(r, Color(Pal.GOLD, 0.25))
		var color: Color = Pal.PAPER if row["enabled"] or current_tab() == "bag" else Color(Pal.PAPER_DARK, 0.5)
		var text_x := 10.0
		if row.has("item"):
			var icon := Art.item_icon(row["item"])
			if icon != null:
				_canvas.draw_texture_rect(icon, Rect2(r.position + Vector2(6, 1), Vector2(24, 24)), false)
				text_x = 36.0
		_canvas.draw_string(font, r.position + Vector2(text_x, 19), row["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, color)
		if current_tab() == "bag" and row.has("kind"):
			_canvas.draw_string(font, r.position + Vector2(200, 19), row["kind"], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Pal.PAPER_DARK)
		var right_w := font.get_string_size(String(row["right"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
		_canvas.draw_string(font, Vector2(r.end.x - 10 - right_w, r.position.y + 19), String(row["right"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14,
			Pal.PAPER_DARK)
	if current_tab() == "people" and not rows.is_empty():
		_draw_person_card(font, rows[index])
	var box := Rect2(PANEL.position.x + 24, PANEL.end.y - 76, PANEL.size.x - 48, 52)
	_canvas.draw_line(box.position, box.position + Vector2(box.size.x, 0), Color(Pal.GOLD, 0.35), 1.0)
	_canvas.draw_multiline_string(font, box.position + Vector2(4, 22), detail, HORIZONTAL_ALIGNMENT_LEFT, box.size.x - 8, 14, 2, Pal.PAPER_DARK)
	if not message.is_empty():
		_canvas.draw_string(font, Vector2(PANEL.position.x + 28, PANEL.end.y - 12), message, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Pal.GOLD)
	_canvas.draw_string(font, Vector2(PANEL.end.x - 300, PANEL.end.y + 20), "←→ 換頁　↑↓ 選　Enter 確定　Esc 關閉",
		HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Pal.PAPER_DARK)
