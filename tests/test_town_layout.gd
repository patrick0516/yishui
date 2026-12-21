extends RefCounted
## 地圖資料（data/maps，ADR 0016）照設計書拼得對：版面整齊、人站在空地上、走得到、物件面得到、門和貓洞接得起來。

const Area := preload("res://src/town/area_data.gd")
const AREAS := ["harbor", "house_zheng", "chen_house", "net_yard", "dream_market"]
const DIRS := [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]


func _reach(map: Variant, from: Vector2i, small: bool) -> Dictionary:
	var reached := {from: true}
	var queue: Array[Vector2i] = [from]
	while not queue.is_empty():
		var cell: Vector2i = queue.pop_front()
		for d: Vector2i in DIRS:
			var next := cell + d
			if not reached.has(next) and map.can_enter(next, small):
				reached[next] = true
				queue.append(next)
	return reached


func _beside(reached: Dictionary, cell: Vector2i) -> bool:
	for d: Vector2i in DIRS:
		if reached.has(cell + d):
			return true
	return false


func test_rows_are_rectangular() -> String:
	for id: String in AREAS:
		var data := Area.load_area(id)
		if data.is_empty():
			return "讀不到地圖 %s" % id
		var width := Area.size_of(data).x
		for row: String in data["rows"]:
			if row.length() != width:
				return "%s 有一排寬 %d，應該是 %d" % [id, row.length(), width]
	return ""


func test_design_sizes() -> String:
	var sizes := {"harbor": Vector2i(64, 34), "house_zheng": Vector2i(14, 9), "chen_house": Vector2i(10, 7), "net_yard": Vector2i(16, 10)}
	for id: String in sizes:
		if Area.size_of(Area.load_area(id)) != sizes[id]:
			return "%s 應是 %s（設計書第 1 節）" % [id, sizes[id]]
	return ""


func test_people_reachable_and_objects_facable() -> String:
	for id: String in ["harbor", "house_zheng"]:
		var data := Area.load_area(id)
		var map = Area.build_map(data)
		var start := Area.cell(data["spawn"])
		if map.is_blocked(start):
			return "%s 的出生點被擋住" % id
		var reached := _reach(map, start, false)
		for npc: Dictionary in data["npcs"]:
			var cell := Area.cell(npc["cell"])
			if map.is_blocked(cell):
				return "%s：%s 站的 %s 被擋住" % [id, npc["id"], cell]
			if not _beside(reached, cell) and not npc["id"] in ["lookout"]:
				return "%s：主角走不到 %s（%s）旁邊" % [id, npc["id"], cell]
		for object: Dictionary in data["objects"]:
			if object["id"] in ["banyan_roots", "kitten_nest"]:
				continue  # 只有花奴到得了（設計書 1.1）
			if object.get("scenery", false):
				continue  # 海上的船、外島：只是畫面，不能調查
			var ok := false
			for c: Variant in object["cells"]:
				if _beside(reached, Area.cell(c)) or reached.has(Area.cell(c)):
					ok = true
			if not ok:
				return "%s：物件 %s 主角面不到" % [id, object["id"]]
	return ""


func test_lookout_rock_reachable() -> String:
	var data := Area.load_area("harbor")
	var reached := _reach(Area.build_map(data), Area.cell(data["spawn"]), false)
	if not _beside(reached, Vector2i(56, 2)):
		return "望潮石頂的小六走不到"
	return ""


func test_doors_connect_both_ways() -> String:
	for id: String in AREAS:
		var data := Area.load_area(id)
		for link: Dictionary in data["doors"] + data["crawls"]:
			var target := Area.load_area(link["to"])
			if target.is_empty():
				return "%s 的門通到不存在的地圖 %s" % [id, link["to"]]
			var at := Area.cell(link["at"])
			var map = Area.build_map(target)
			if not map.can_enter(at, true):
				return "%s 通到 %s 的 %s，那格站不了" % [id, link["to"], at]
	return ""


func test_cat_reaches_stranger_but_hero_does_not() -> String:
	var harbor := Area.load_area("harbor")
	var map = Area.build_map(harbor)
	var hero := _reach(map, Area.cell(harbor["spawn"]), false)
	if hero.has(Vector2i(49, 9)) or hero.has(Vector2i(40, 14)):
		return "主角不該鑽得過網寮的籬笆縫或陳家狗洞"
	var cat := _reach(map, Vector2i(50, 12), true)
	if not cat.has(Vector2i(49, 9)) or not cat.has(Vector2i(40, 14)):
		return "花奴到不了籬笆縫或陳家狗洞"
	var yard := Area.load_area("net_yard")
	var inside := _reach(Area.build_map(yard), Vector2i(14, 5), true)
	if not inside.has(Vector2i(13, 3)) or not _beside(inside, Vector2i(8, 5)):
		return "花奴在後院到不了木箱高處或斗笠人旁邊"
	var chen := Area.load_area("chen_house")
	if not _beside(_reach(Area.build_map(chen), Vector2i(8, 5), true), Vector2i(1, 4)):
		return "花奴到不了陳家床底"
	return ""


## 劇本走位用的命名錨點（設計稿 11 第 9 節）：每個都在地圖裡、主角從出生點走得到。
func test_anchors_walkable() -> String:
	var data := Area.load_area("harbor")
	var anchors: Dictionary = data.get("anchors", {})
	if anchors.size() < 16:
		return "白沙澳的錨點少於 16 個"
	var reached := _reach(Area.build_map(data), Area.cell(data["spawn"]), false)
	for key: String in anchors:
		if not reached.has(Area.cell(anchors[key])):
			return "錨點「%s」%s 主角走不到" % [key, anchors[key]]
	return ""


## 兩場戰鬥的棋盤畫在白沙澳地圖上：棋盤寫海的格子地圖上也要是海，寫陸地的地圖上不能是海、牆或礁石。
func test_battle_boards_match_map() -> String:
	var data := Area.load_area("harbor")
	for battle_id: String in ["harbor_raid", "xiaoqi_fight"]:
		var b: Dictionary = DataLibrary.battle(battle_id)
		var origin := Area.cell(b["map"]["origin"])
		var legend: Dictionary = b["legend"]
		var terrain: Array = b["terrain"]
		for y in terrain.size():
			var row := String(terrain[y])
			for x in row.length():
				var entry: Variant = legend.get(row[x], "stone")
				var tile := String(entry if entry is String else entry.get("tile", "stone"))
				var mark := Area.char_at(data, origin + Vector2i(x, y))
				if tile == "shallow" and mark != "~":
					return "%s 棋盤 (%d,%d) 是海，地圖上是「%s」" % [battle_id, x, y, mark]
				if tile != "shallow" and mark in "~#%^T":
					return "%s 棋盤 (%d,%d) 是陸地，地圖上是「%s」" % [battle_id, x, y, mark]
	return ""
