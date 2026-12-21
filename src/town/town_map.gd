extends RefCounted
## 城鎮探索用的邏輯地圖：哪些格子能走、哪格站著哪個 NPC。
## 只管規則，畫面由城鎮場景畫（之後換成 TileMapLayer，見 ADR 0002）。

var size: Vector2i
var _blocked: Dictionary = {}  # Vector2i -> true
var _npcs: Dictionary = {}  # Vector2i -> NPC id
var _crawl: Dictionary = {}  # Vector2i -> true：籬笆縫、狗洞，只有小動物鑽得過
var _objects: Dictionary = {}  # Vector2i -> 物件 id：面對它按確認鍵會「調查」（劇本「觸發：調查 物件id」）


func _init(map_size: Vector2i) -> void:
	size = map_size


func in_bounds(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < size.x and cell.y < size.y


func block_rect(rect: Rect2i) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			_blocked[Vector2i(x, y)] = true


func unblock_rect(rect: Rect2i) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			_blocked.erase(Vector2i(x, y))


func is_blocked(cell: Vector2i) -> bool:
	return _blocked.has(cell)


## 把一格設成「只有小動物能鑽過」：人走不過去，附身的貓可以。
func set_crawl(cell: Vector2i) -> void:
	_blocked.erase(cell)
	_crawl[cell] = true


func is_crawl(cell: Vector2i) -> bool:
	return _crawl.has(cell)


## 一個可調查的物件可以佔好幾格（例如兩格寬的灶），每格都登記同一個 id。物件不擋路，要擋就另外 block_rect。
func place_object(object_id: String, rect: Rect2i) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			_objects[Vector2i(x, y)] = object_id


func object_at(cell: Vector2i) -> String:
	return _objects.get(cell, "")


## NPC 所在的格子；不在地圖上回傳 null。
func cell_of_npc(npc_id: String) -> Variant:
	for cell: Vector2i in _npcs:
		if _npcs[cell] == npc_id:
			return cell
	return null


func place_npc(npc_id: String, cell: Vector2i) -> void:
	_npcs[cell] = npc_id


func npc_at(cell: Vector2i) -> String:
	return _npcs.get(cell, "")


func npc_cells() -> Dictionary:
	return _npcs


func remove_npc(cell: Vector2i) -> void:
	_npcs.erase(cell)


## 能走進去：在地圖內、不是障礙、沒有 NPC 站著。small 為 true 時（附身的動物）也能鑽過籬笆縫。
func can_enter(cell: Vector2i, small: bool = false) -> bool:
	if not in_bounds(cell) or _blocked.has(cell) or _npcs.has(cell):
		return false
	return small or not _crawl.has(cell)


## 從 origin 用人的腳程（不能鑽籬笆縫）走得到的所有格子。
func walkable_from(origin: Vector2i) -> Dictionary:
	var seen: Dictionary = {origin: true}
	var frontier: Array[Vector2i] = [origin]
	while not frontier.is_empty():
		var current: Vector2i = frontier.pop_front()
		for dir in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var next: Vector2i = current + dir
			if not seen.has(next) and can_enter(next):
				seen[next] = true
				frontier.append(next)
	return seen


## 人能不能走到某格的旁邊（例如走去和貓說話）。
func can_reach_beside(origin: Vector2i, cell: Vector2i) -> bool:
	var walkable := walkable_from(origin)
	for dir in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		if walkable.has(cell + dir):
			return true
	return false


## 從 origin 走到 goal 的最短路（滑鼠點地走路用）：回傳每一步的方向；走不到回傳空的。
## small：貓的腳程（能鑽籬笆縫）；avoid：不能踩的格子（例如附身時主角站的地方）。
func path(origin: Vector2i, goal: Vector2i, small: bool = false, avoid: Array = []) -> Array:
	if origin == goal:
		return []
	var came: Dictionary = {origin: origin}
	var frontier: Array[Vector2i] = [origin]
	while not frontier.is_empty():
		var current: Vector2i = frontier.pop_front()
		if current == goal:
			break
		for dir in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var next: Vector2i = current + dir
			if came.has(next) or avoid.has(next) or not can_enter(next, small):
				continue
			came[next] = current
			frontier.append(next)
	if not came.has(goal):
		return []
	var steps: Array = []
	var at := goal
	while at != origin:
		var prev: Vector2i = came[at]
		steps.push_front(at - prev)
		at = prev
	return steps
