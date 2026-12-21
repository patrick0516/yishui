extends RefCounted
## 城鎮場景的地圖資料（data/maps/<區域id>.json）：照設計書的版面圖，一個字元一格（ADR 0016）。
## 這裡只讀資料、算規則，不管畫面。圖例：
##   # 牆、建築　~ 海　% 礁石　^ 山坡　T 樹幹（這五種不能走）
##   . 泥土石板　, 沙灘　" 草地　= 碼頭棧橋（可以走）
##   o 可調查的物件、+ 門、E 出口（擋路；有登記成門的 + 才走得進去）
##   ! 隱藏要素（可以走，除非物件寫 solid）　C 只有附身的貓走得過　@ 人物站位（地上照可以走）
## 物件（objects）可以寫：solid 擋路、hidden 隱藏要素、when 劇情條件成立才出現、art_variants 照條件換圖、
## art 用哪張圖（assets/sprites/props/<art>.png，不寫就用 id）、bob 浮在水上跟著浪起伏、behind 畫在所有人後面（外島、遠處的船）、
## scenery 只是畫面（不擋路、不能調查、不登記成物件）、covers_ground 那格地面照草畫（籬笆底下不畫土牆）。

const TownMap := preload("res://src/town/town_map.gd")
const DIR := "res://data/maps"
const BLOCKING := "#~%^T"
const SOLID_MARKS := "o+E"
const FACINGS := {"up": Vector2i.UP, "down": Vector2i.DOWN, "left": Vector2i.LEFT, "right": Vector2i.RIGHT}

static var _cache: Dictionary = {}


## 讀一個區域；讀不到回傳空字典。
static func load_area(area_id: String) -> Dictionary:
	if not _cache.has(area_id):
		var path := DIR.path_join(area_id + ".json")
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		_cache[area_id] = parsed if parsed is Dictionary else {}
		if not parsed is Dictionary:
			push_error("讀不到地圖：%s" % path)
	return _cache[area_id]


static func size_of(data: Dictionary) -> Vector2i:
	var rows: Array = data.get("rows", [])
	return Vector2i(str(rows[0]).length() if not rows.is_empty() else 0, rows.size())


static func char_at(data: Dictionary, cell: Vector2i) -> String:
	var rows: Array = data["rows"]
	if cell.y < 0 or cell.y >= rows.size() or cell.x < 0 or cell.x >= str(rows[cell.y]).length():
		return "#"
	return str(rows[cell.y])[cell.x]


static func cell(value: Variant) -> Vector2i:
	return Vector2i(int(value[0]), int(value[1]))


## 依版面圖建出邏輯地圖：哪裡擋路、哪裡只有貓過得去、哪格是什麼物件。
static func build_map(data: Dictionary) -> TownMap:
	var size := size_of(data)
	var map := TownMap.new(size)
	var door_cells := {}
	for door: Dictionary in data.get("doors", []):
		for c: Variant in door["cells"]:
			door_cells[cell(c)] = true
	for y in size.y:
		for x in size.x:
			var here := Vector2i(x, y)
			var mark := char_at(data, here)
			if mark in BLOCKING or (mark in SOLID_MARKS and not door_cells.has(here)):
				map.block_rect(Rect2i(here, Vector2i.ONE))
			elif mark == "C":
				map.set_crawl(here)
	for object: Dictionary in data.get("objects", []):
		if object.get("scenery", false):
			continue  # 只是畫面（海上的船、外島、牌坊），不擋路也不能調查
		for c: Variant in object["cells"]:
			map.place_object(object["id"], Rect2i(cell(c), Vector2i.ONE))
			if object.get("solid", false):
				map.block_rect(Rect2i(cell(c), Vector2i.ONE))
	for c: Variant in data.get("high_cells", []):
		map.set_crawl(cell(c))
	return map


## 這格是不是門（走上去就換地圖）；是的話回傳那筆門的資料。
static func door_at(data: Dictionary, here: Vector2i) -> Dictionary:
	for door: Dictionary in data.get("doors", []):
		for c: Variant in door["cells"]:
			if cell(c) == here:
				return door
	return {}


## 這格是不是只有貓鑽得過、通到別的地圖的縫。
static func crawl_at(data: Dictionary, here: Vector2i) -> Dictionary:
	for crawl: Dictionary in data.get("crawls", []):
		if cell(crawl["cell"]) == here:
			return crawl
	return {}


## 附身的貓站上這格就會「偷聽」某人（自動跑和他的對話事件），例如網寮後院的木箱上（設計書 1.4）。
static func listen_at(data: Dictionary, here: Vector2i) -> String:
	for spot: Dictionary in data.get("listen_spots", []):
		for c: Variant in spot["cells"]:
			if cell(c) == here:
				return spot["npc"]
	return ""


static func object_info(data: Dictionary, object_id: String) -> Dictionary:
	for object: Dictionary in data.get("objects", []):
		if object["id"] == object_id:
			return object
	return {}


## 某個時段、某些旗標下，這張地圖上站著哪些人：[{id, cell}]。同一個人只取第一筆符合的。
## conditions_hold 是 Callable（條件陣列 -> bool），由呼叫的人給（通常是 Story.conditions_hold）。
static func npcs_for(data: Dictionary, time_of_day: String, conditions_hold: Callable) -> Array:
	var placed: Array = []
	var seen := {}
	for npc: Dictionary in data.get("npcs", []):
		if seen.has(npc["id"]):
			continue
		if not (npc.get("times", []) as Array).is_empty() and not time_of_day in npc["times"]:
			continue
		if not conditions_hold.call(npc.get("conditions", [])):
			continue
		seen[npc["id"]] = true
		placed.append({"id": npc["id"], "cell": cell(npc["cell"])})
	return placed
