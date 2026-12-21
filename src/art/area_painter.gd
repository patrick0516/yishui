extends RefCounted
## 程式畫的地圖佔位美術（ADR 0016）：照 data/maps 的版面圖畫地面，房子、樹、物件另外畫，
## 好和人物一起依 y 排序（站在屋後的人會被屋頂擋住）。正式圖素（設計書第 7 節的 32 像素地塊與建築）
## 進來後，地面改用 assets/backgrounds/<區域id>.png，房子與物件改用各自的圖，這裡只在缺圖時用。
##
## 地面一次畫成一張圖（ground_image）；房子、樹、物件每幀用 CanvasItem 的畫線函式畫（draw_* 函式）。

const Pal := preload("res://src/art/palette.gd")
const Area := preload("res://src/town/area_data.gd")
const Art := preload("res://src/art/art_library.gd")
const RenderSettings := preload("res://src/art/render_settings.gd")

const WATER := "~"
const LAND := ".,\"=:v"
const FLOOR_WOOD := Color8(150, 112, 74)
const FLOOR_WOOD_DARK := Color8(128, 94, 62)
const BACK_WALL := Color8(176, 156, 120)
const BEAM := Color8(84, 58, 38)
const THATCH := Color8(158, 128, 76)
const THATCH_DARK := Color8(122, 96, 56)
const HILL := Color8(112, 124, 84)
const HILL_DARK := Color8(92, 102, 70)
const ROCK := Color8(96, 98, 100)
const ROCK_LIGHT := Color8(132, 134, 132)
const DOCK_STONE := Color8(150, 148, 138)
const DOCK_STONE_DARK := Color8(118, 116, 108)


## 地面圖：每格 cell 像素。同一張地圖、同樣大小只算一次（交界要逐像素算，第一次比較慢），之後直接拿快取。
static var _ground_cache: Dictionary = {}


static func ground_image(data: Dictionary, cell: int) -> Image:
	var key := hash([data.get("rows", []), data.get("buildings", []), data.get("indoor", false), cell])
	if not _ground_cache.has(key):
		_ground_cache[key] = _make_ground(data, cell)
	return _ground_cache[key]


static func _make_ground(data: Dictionary, cell: int) -> Image:
	data = _ground_rows(data)
	var size := Area.size_of(data)
	var image := Image.create(size.x * cell, size.y * cell, false, Image.FORMAT_RGBA8)
	var indoor: bool = data.get("indoor", false)
	var rng := RandomNumberGenerator.new()
	var covered := {}  # 被房子蓋住的格子（地面畫草，房子另外畫）
	for building: Dictionary in data.get("buildings", []):
		var r: Array = building["rect"]
		for by in range(int(r[1]), int(r[1]) + int(r[3])):
			for bx in range(int(r[0]), int(r[0]) + int(r[2])):
				covered[Vector2i(bx, by)] = true
	for y in size.y:
		for x in size.x:
			var here := Vector2i(x, y)
			rng.seed = hash(here) ^ 0x5bd1
			var mark := _terrain(data, here)
			var origin := here * cell
			if _paint_tile(image, data, here, mark, origin, cell, rng, indoor, covered):
				if not indoor and mark == ",":
					_sand_overlay(image, data, here, origin, cell, rng)
				continue
			if indoor:
				_paint_indoor(image, data, here, mark, origin, cell, rng)
			elif mark == "#" and not covered.has(here):
				_paint_wall(image, data, here, origin, cell)
			else:
				_paint_outdoor(image, data, here, mark, origin, cell, rng)
	if not indoor:
		_blend(image, data, covered, cell)
	return image


## 物件寫 covers_ground（籬笆、望潮石）：那幾格雖然擋路（# 或 %），畫地面時當成別的地面（true 是草，也可以寫地面字元，例如 "," 沙），
## 不畫土牆或礁石，正式圖透明的地方才不會露出一塊方的；交界、濕沙也照換過的地面算。只影響畫地面，擋不擋路照原本的地圖。
static func _ground_rows(data: Dictionary) -> Dictionary:
	var swaps := {}
	for object: Dictionary in data.get("objects", []):
		var ground: Variant = object.get("covers_ground", false)
		if ground is String or ground == true:
			for c: Variant in object["cells"]:
				swaps[Vector2i(int(c[0]), int(c[1]))] = ground if ground is String else "\""
	if swaps.is_empty():
		return data
	var copy := data.duplicate()
	var rows: Array = (data["rows"] as Array).duplicate()
	for at: Vector2i in swaps:
		var row: String = rows[at.y]
		if row[at.x] in "#%":
			rows[at.y] = row.substr(0, at.x) + String(swaps[at]) + row.substr(at.x + 1)
	copy["rows"] = rows
	return copy


## 地面字元對應的圖塊名（data/art/tiles.json）。
static var _tile_names: Dictionary = {}


static func _tile_table() -> Dictionary:
	if _tile_names.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/art/tiles.json"))
		_tile_names = parsed if parsed is Dictionary else {"outdoor": {}, "indoor": {}}
	return _tile_names


## 有正式圖塊就貼圖塊（同一種地面隨機挑變化格），沙地、小路照舊在交界補一道柔邊；沒有圖回傳 false。
static func _paint_tile(image: Image, data: Dictionary, here: Vector2i, mark: String, origin: Vector2i, cell: int,
		rng: RandomNumberGenerator, indoor: bool, covered: Dictionary) -> bool:
	var table: Dictionary = _tile_table().get("indoor" if indoor else "outdoor", {})
	var key := mark
	if not indoor and mark == "#" and covered.has(here):
		key = "\""   # 房子底下畫草
	var tile_name := String(table.get(key, ""))
	if not indoor and mark == "~" and _water_depth(data, here) >= 3.0 and table.has("~deep"):
		tile_name = String(table["~deep"])
	if tile_name.is_empty():
		return false
	var variants := Art.tile_variants(tile_name, cell)
	if variants.is_empty():
		return false
	var one: Image = variants[rng.randi_range(0, variants.size() - 1)]
	image.blit_rect(one, Rect2i(Vector2i.ZERO, one.get_size()), origin)
	return true


## 地面交界（漁港開場設計書 7.4 的轉角組）：每四格交會的點上看四個角各是什麼地面，
## 照 data/art/tiles.json 的 blend.order，排在後面的地面蓋到前面的地面上（草蓋過泥路、泥路蓋過沙、沙蓋過水）。
## 有 assets/tiles/<名字>_edges.png 就貼那一格（圖裡透明的地方露出下一層，所以凸角可以畫成圓的）；沒有就用程式算一條不規則的邊，邊上的顏色從旁邊那格同種地面借，
## 所以不管地面是正式圖塊還是程式畫的，交界都不會是一條直的格子線。碼頭石、土牆、礁石不參加，邊保持俐落。
static func _blend(image: Image, data: Dictionary, covered: Dictionary, cell: int) -> void:
	var order: Array = _tile_table().get("blend", {}).get("order", [])
	if order.is_empty():
		return
	var size := Area.size_of(data)
	var prio := {}   # 格子 -> 排序（-1 表示不參加）
	var keys := {}
	for y in size.y:
		for x in size.x:
			var here := Vector2i(x, y)
			var key := blend_key(data, here, covered)
			keys[here] = key
			prio[here] = order.find(key)
	var source: Image = image.duplicate()
	_prepare_noise(image.get_width(), image.get_height())
	var half := cell / 2
	for cy in size.y + 1:
		for cx in size.x + 1:
			var corner := Vector2i(cx, cy)
			var cells: Array = []
			var ranks: Array = []
			for d: Vector2i in CORNER_CELLS:
				var c: Vector2i = (corner + d).clamp(Vector2i.ZERO, size - Vector2i.ONE)
				cells.append(c)
				ranks.append(int(prio[c]))
			for layer: Array in blend_layers(ranks):
				var rank: int = layer[0]
				var bits: int = layer[1]
				var tile_name := String(order[rank])
				var from: Vector2i = cells[ranks.find(rank)]
				var art := Art.tile_edges(tile_name, cell)
				var edge := String(_tile_table()["blend"].get("edge", {}).get(tile_name, ""))
				# 往下一層：四角裡比這層低、最接近這層的那種地面（轉角被削圓時用它的顏色）
				var below := -1
				for r: int in ranks:
					if r >= 0 and r < rank and r > below:
						below = r
				var low_cell: Vector2i = cells[ranks.find(below)]
				var low_water := String(keys[low_cell]).begins_with("water")
				for q in 4:
					if ranks[q] < 0 or ranks[q] > rank:
						continue   # 不參加的地面，或更上層的地面，不動
					var mine := int(ranks[q]) == rank
					var q_origin := corner * cell - Vector2i(half, half) + Vector2i((q % 2) * half, (q / 2) * half)
					if art.is_empty():
						# 內插值在這一角四個頂點之間，離交界夠遠的一角整塊不會變，直接跳過
						var u0 := (q % 2) * 0.5
						var v0 := (q / 2) * 0.5
						var lo := 1.0
						var hi := 0.0
						for corner_uv: Vector2 in [Vector2(u0, v0), Vector2(u0 + 0.5, v0), Vector2(u0, v0 + 0.5), Vector2(u0 + 0.5, v0 + 0.5)]:
							var b := blend_value(bits, corner_uv.x, corner_uv.y)
							lo = minf(lo, b)
							hi = maxf(hi, b)
						if mine and lo - BLEND_NOISE >= BLEND_EDGE + 0.07:
							continue
						if not mine and hi + BLEND_NOISE < BLEND_EDGE - 0.07:
							continue
					for py in half:
						for px in half:
							var at := q_origin + Vector2i(px, py)
							if at.x < 0 or at.y < 0 or at.x >= image.get_width() or at.y >= image.get_height():
								continue
							var local := at - corner * cell + Vector2i(half, half)
							if not art.is_empty():
								# 交界圖：這層自己那幾角，透明的地方露出下一層；別的角疊在原本的地面上
								var c: Color = (art[bits] as Image).get_pixel(local.x, local.y)
								var under: Color = source.get_pixel(at.x + (low_cell.x - cells[q].x) * cell, at.y + (low_cell.y - cells[q].y) * cell) \
									if mine else image.get_pixel(at.x, at.y)
								image.set_pixel(at.x, at.y, under.blend(c))
								continue
							var value := blend_value(bits, (local.x + 0.5) / cell, (local.y + 0.5) / cell) + BLEND_NOISE * _noise(at)
							if value >= BLEND_EDGE:
								var c: Color = image.get_pixel(at.x, at.y) if mine else \
									source.get_pixel(at.x + (from.x - cells[q].x) * cell, at.y + (from.y - cells[q].y) * cell)
								if edge == "dark" and value < BLEND_EDGE + 0.07:
									c = c.darkened(0.22)
								image.set_pixel(at.x, at.y, c)
								continue
							var c: Color = image.get_pixel(at.x, at.y)
							if mine:   # 這層自己的凸角被削圓，露出下一層
								c = source.get_pixel(at.x + (low_cell.x - cells[q].x) * cell, at.y + (low_cell.y - cells[q].y) * cell)
							if edge == "foam" and low_water and value >= BLEND_EDGE - 0.07:
								c = c.lerp(Pal.FOAM, 0.65)
							image.set_pixel(at.x, at.y, c)


## 交會點四周的四格（左上、右上、左下、右下），順序對應交界組的位元 1、2、4、8。
const CORNER_CELLS := [Vector2i(-1, -1), Vector2i(0, -1), Vector2i(-1, 0), Vector2i(0, 0)]
const BLEND_EDGE := 0.36    # 小於 0.5：上層地面會往下層多蓋幾個像素；只有一角是上層時，那一角會被削圓
const BLEND_NOISE := 0.13


## 這格參加交界時算哪一種地面（圖塊名）；不參加回傳空字串。
static func blend_key(data: Dictionary, here: Vector2i, covered: Dictionary) -> String:
	var table: Dictionary = _tile_table().get("outdoor", {})
	var mark := _terrain(data, here)
	if mark == "#" and covered.has(here):
		mark = "\""
	if mark == "~" and _water_depth(data, here) >= 3.0 and not Art.tile_variants(String(table.get("~deep", "")), 32).is_empty():
		return String(table["~deep"])   # 深水有正式圖才和淺水分開；程式畫的海本來就有漸層
	return String(table.get(mark, ""))


## 四個角的地面排序 -> 要畫的層：[[排序, 位元]]，從下往上。只有一種地面時不用畫。
static func blend_layers(ranks: Array) -> Array:
	var kinds: Array = []
	for r: int in ranks:
		if r >= 0 and not kinds.has(r):
			kinds.append(r)
	kinds.sort()
	var out: Array = []
	for i in range(1, kinds.size()):
		var bits := 0
		for q in 4:
			if int(ranks[q]) >= int(kinds[i]):
				bits |= 1 << q
		out.append([kinds[i], bits])
	return out


## 交界組裡 (u, v) 這一點有多「像」上層地面：四個角的位元做雙線性內插，0 到 1。
static func blend_value(bits: int, u: float, v: float) -> float:
	var nw := float(bits & 1)
	var ne := float((bits >> 1) & 1)
	var sw := float((bits >> 2) & 1)
	var se := float((bits >> 3) & 1)
	return lerpf(lerpf(nw, ne, u), lerpf(sw, se, u), v)


## 平滑的雜訊（約 -1 到 1），用絕對像素座標，相鄰兩個交界格接得起來。
## 大波紋 14 像素一格、加一點 3 像素的細碎：大波紋的坡度比交界本身緩，邊只會彎、不會在草地裡圍出一小圈。
## 格點的亂數在 _blend 開頭先算好放進 _lattice（逐像素算雜湊太慢）。
const NOISE_SCALES := [14, 3]
const NOISE_WEIGHTS := [0.8, 0.2]
static var _lattice: Array = []   # 每個尺度一個 [寬, PackedFloat32Array]


static func _prepare_noise(width: int, height: int) -> void:
	_lattice = []
	for k in NOISE_SCALES.size():
		var scale: int = NOISE_SCALES[k]
		var w := width / scale + 3
		var h := height / scale + 3
		var values := PackedFloat32Array()
		values.resize(w * h)
		for y in h:
			for x in w:
				values[y * w + x] = _hash01(x + k * 7919, y + k * 104729)
		_lattice.append([w, values])


static func _noise(at: Vector2i) -> float:
	var total := 0.0
	for k in NOISE_SCALES.size():
		var scale: float = NOISE_SCALES[k]
		var w: int = _lattice[k][0]
		var values: PackedFloat32Array = _lattice[k][1]
		var gx := maxf(at.x, 0) / scale
		var gy := maxf(at.y, 0) / scale
		var ix := int(gx)
		var iy := int(gy)
		var fx := smoothstep(0.0, 1.0, gx - ix)
		var fy := smoothstep(0.0, 1.0, gy - iy)
		var i := iy * w + ix
		var top := lerpf(values[i], values[i + 1], fx)
		var bottom := lerpf(values[i + w], values[i + w + 1], fx)
		total += (lerpf(top, bottom, fy) * 2.0 - 1.0) * float(NOISE_WEIGHTS[k])
	return total


static func _hash01(x: int, y: int) -> float:
	return float(posmod(hash(Vector2i(x, y)), 1000)) / 999.0


## 物件、門、人物站位底下是什麼地面：看四周最多的地面字元。
static func _terrain(data: Dictionary, here: Vector2i) -> String:
	var mark := Area.char_at(data, here)
	if mark in LAND + WATER + "#%^":
		return mark
	if mark == "T":
		return "\""
	var counts := {}
	for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		var near := Area.char_at(data, here + d)
		if near in LAND + WATER:
			counts[near] = counts.get(near, 0) + 1
	var best := "."
	var best_count := 0
	for key: String in counts:
		if counts[key] > best_count:
			best = key
			best_count = counts[key]
	return best


static func _paint_outdoor(image: Image, data: Dictionary, here: Vector2i, mark: String, origin: Vector2i, cell: int, rng: RandomNumberGenerator) -> void:
	match mark:
		"\"", "#":
			_toned_fill(image, origin, cell, [Pal.GRASS_DARK.lerp(Pal.GRASS, 0.45), Pal.GRASS, Pal.GRASS.lightened(0.07)], 0x1c3)
			for i in 6:
				var p := origin + Vector2i(rng.randi_range(1, cell - 3), rng.randi_range(2, cell - 2))
				image.fill_rect(Rect2i(p, Vector2i(1, 2)), Pal.GRASS_DARK if i % 3 else Pal.LEAF)
			# 草叢：一小撮 V 字草葉，深色葉身、亮色葉尖
			for i in rng.randi_range(0, 2):
				var tuft := origin + Vector2i(rng.randi_range(3, cell - 7), rng.randi_range(5, cell - 3))
				for blade in 3:
					var bx := tuft.x + blade * 2
					var tall := 3 if blade == 1 else 2
					image.fill_rect(Rect2i(bx, tuft.y - tall, 1, tall), Pal.LEAF_DARK)
					image.set_pixel(bx, tuft.y - tall, Pal.LEAF)
			if rng.randf() < 0.10:
				var f := origin + Vector2i(rng.randi_range(4, cell - 8), rng.randi_range(4, cell - 8))
				image.set_pixel(f.x, f.y + 1, Pal.LEAF_DARK)
				image.fill_rect(Rect2i(f, Vector2i(2, 1)), Pal.GOLD if rng.randf() < 0.6 else Color8(232, 226, 210))
		".":
			_toned_fill(image, origin, cell, [Pal.PATH.darkened(0.06), Pal.PATH, Pal.PATH.lightened(0.05)], 0x2d7)
			for i in 5:
				var p := origin + Vector2i(rng.randi_range(1, cell - 4), rng.randi_range(1, cell - 4))
				image.fill_rect(Rect2i(p, Vector2i(rng.randi_range(2, 3), 2)), Pal.SAND_DARK if i % 2 else Pal.SHADOW)
			# 小石子：亮的上緣、暗的下緣
			if rng.randf() < 0.35:
				var stone := origin + Vector2i(rng.randi_range(2, cell - 5), rng.randi_range(2, cell - 5))
				image.fill_rect(Rect2i(stone, Vector2i(3, 2)), Pal.PATH.lightened(0.18))
				image.fill_rect(Rect2i(stone + Vector2i(0, 2), Vector2i(3, 1)), Pal.PATH.darkened(0.25))
		",":
			var shore := _shore_distance(data, here)
			if shore == 1:
				# 潮水打得到的濕沙：顏色深一點、偏一點海的顏色，表面有亮的水光
				var wet := Pal.SAND_DARK.lerp(Pal.SEA, 0.18)
				_toned_fill(image, origin, cell, [wet.darkened(0.06), wet, wet.lightened(0.05)], 0x3a7)
				for i in 3:
					var g := origin + Vector2i(rng.randi_range(2, cell - 8), rng.randi_range(2, cell - 3))
					image.fill_rect(Rect2i(g, Vector2i(rng.randi_range(3, 6), 1)), wet.lightened(0.22))
			else:
				_toned_fill(image, origin, cell, [Pal.SAND.lerp(Pal.SAND_DARK, 0.45), Pal.SAND, Pal.SAND.lerp(Pal.SAND_LIGHT, 0.5)], 0x3a1)
			if shore == 2:
				# 潮線：上次漲潮留下的一道碎海草和小貝殼，彎彎的
				var base_y := origin.y + cell / 2 + int(sin(here.x * 1.3) * 3.0)
				for k in range(0, cell, 2):
					var yy := base_y + int(sin((origin.x + k) * 0.35) * 2.0)
					if rng.randf() < 0.7:
						image.set_pixel(origin.x + k, yy, Color8(92, 96, 64) if rng.randf() < 0.6 else Pal.SAND_DARK.darkened(0.25))
			if shore > 1 and rng.randf() < 0.14:
				_sand_litter(image, origin, cell, rng)
			# 小石子和腳印般的淺坑，讓大片沙地不會太平
			for i in 2:
				if rng.randf() < 0.5:
					var pb := origin + Vector2i(rng.randi_range(2, cell - 5), rng.randi_range(2, cell - 4))
					image.fill_rect(Rect2i(pb, Vector2i(2, 2)), Pal.SAND_DARK.darkened(0.15))
					image.set_pixelv(pb, Pal.SAND_LIGHT)
			if rng.randf() < 0.12:
				var dent := origin + Vector2i(rng.randi_range(3, cell - 9), rng.randi_range(3, cell - 6))
				image.fill_rect(Rect2i(dent, Vector2i(4, 3)), Pal.SAND.lerp(Pal.SAND_DARK, 0.6))
				image.fill_rect(Rect2i(dent + Vector2i(5, 2), Vector2i(4, 3)), Pal.SAND.lerp(Pal.SAND_DARK, 0.6))
			# 被風吹出的細沙紋：一兩條斷續的淺色短橫線，下緣一條暗線
			if rng.randf() < 0.55:
				var ry := origin.y + rng.randi_range(4, cell - 5)
				var rx := origin.x + rng.randi_range(0, cell / 3)
				var length := rng.randi_range(cell / 3, cell / 2)
				image.fill_rect(Rect2i(rx, ry, length, 1), Pal.SAND_LIGHT)
				image.fill_rect(Rect2i(rx + 2, ry + 1, length - 3, 1), Pal.SAND_DARK)
			# 碎貝殼
			if rng.randf() < 0.18:
				var shell := origin + Vector2i(rng.randi_range(3, cell - 6), rng.randi_range(3, cell - 5))
				image.fill_rect(Rect2i(shell, Vector2i(3, 2)), Color8(236, 228, 214))
				image.set_pixel(shell.x + 1, shell.y + 2, Pal.SAND_DARK)
			for i in 8:
				var p := origin + Vector2i(rng.randi_range(0, cell - 2), rng.randi_range(0, cell - 2))
				image.fill_rect(Rect2i(p, Vector2i(1, 1)), Pal.SAND_LIGHT if i % 2 else Pal.SAND_DARK)
		"=":
			_fill(image, origin, cell, DOCK_STONE)
			var half := cell / 2
			# 每塊石板深淺略有不同，像一塊塊鋪上去的
			for q in 4:
				var qx := (q % 2) * half + (half / 2 if here.y % 2 and q < 2 else 0)
				var qy := (q / 2) * half
				var v := _hash01(here.x * 4 + q, here.y * 7)
				var tint := DOCK_STONE.darkened(0.07) if v < 0.33 else (DOCK_STONE.lightened(0.05) if v > 0.7 else DOCK_STONE)
				image.fill_rect(Rect2i(origin + Vector2i(qx % cell, qy), Vector2i(mini(half, cell - qx % cell), half)), tint)
			image.fill_rect(Rect2i(origin + Vector2i(0, half - 1), Vector2i(cell, 1)), DOCK_STONE_DARK)
			var shift := half if here.y % 2 else 0
			image.fill_rect(Rect2i(origin + Vector2i(shift, 0), Vector2i(1, half)), DOCK_STONE_DARK)
			image.fill_rect(Rect2i(origin + Vector2i((shift + half) % cell, half), Vector2i(1, half)), DOCK_STONE_DARK)
			image.fill_rect(Rect2i(origin + Vector2i(0, cell - 1), Vector2i(cell, 1)), DOCK_STONE_DARK)
		":":
			_paint_plaza(image, here, origin, cell, rng)
		"v":
			_paint_crops(image, here, origin, cell, rng)
		"~":
			# 深淺照離岸距離，在格子之間內插，海面才不會一格一格的
			var block := cell / 4
			for by in 4:
				for bx in 4:
					var fx := (bx + 0.5) / 4.0 - 0.5
					var fy := (by + 0.5) / 4.0 - 0.5
					var nx := here + Vector2i(signi(int(signf(fx))), 0)
					var ny := here + Vector2i(0, signi(int(signf(fy))))
					var d0 := _water_depth(data, here)
					var dx := _water_depth(data, nx) if Area.char_at(data, nx) == "~" else 0.0
					var dy := _water_depth(data, ny) if Area.char_at(data, ny) == "~" else 0.0
					var depth := d0 + (dx - d0) * absf(fx) + (dy - d0) * absf(fy)
					var t := clampf(depth / 6.0, 0.0, 1.0)
					image.fill_rect(Rect2i(origin + Vector2i(bx * block, by * block), Vector2i(block, block)), Pal.SEA_LIGHT.lerp(Pal.SEA.darkened(0.25), t))
		"%":
			var under := Pal.SEA if _near(data, here, WATER) else Pal.SAND
			_fill(image, origin, cell, under)
			_blob(image, origin, cell, ROCK, ROCK_LIGHT, rng)
		"^":
			_fill(image, origin, cell, HILL)
			for i in 4:
				var p := origin + Vector2i(rng.randi_range(0, cell - 10), rng.randi_range(0, cell - 3))
				image.fill_rect(Rect2i(p, Vector2i(rng.randi_range(6, 10), 2)), HILL_DARK)
		_:
			_fill(image, origin, cell, Pal.PATH)


## 村中心的石板地（設計稿 11 第 4 節 B）：大小不一的暖灰石板，縫裡長草，跟碼頭整齊的條石分開。
static func _paint_plaza(image: Image, here: Vector2i, origin: Vector2i, cell: int, rng: RandomNumberGenerator) -> void:
	var base := Color8(160, 152, 134)
	var joint := Color8(112, 104, 88)
	_fill(image, origin, cell, joint)
	# 每格切成兩到三塊不規則的石板：用格子座標算切線，相鄰格子的縫才接得起來
	var split_x := cell / 2 + int((_hash01(here.x, here.y * 3) - 0.5) * cell * 0.4)
	var split_y := cell / 2 + int((_hash01(here.x * 5, here.y) - 0.5) * cell * 0.4)
	var pieces := [Rect2i(1, 1, split_x - 2, split_y - 2), Rect2i(split_x, 1, cell - split_x - 1, split_y - 2),
			Rect2i(1, split_y, cell - 2, cell - split_y - 1)]
	if _hash01(here.x * 7, here.y * 11) > 0.5:
		pieces = [Rect2i(1, 1, cell - 2, split_y - 2), Rect2i(1, split_y, split_x - 2, cell - split_y - 1),
				Rect2i(split_x, split_y, cell - split_x - 1, cell - split_y - 1)]
	for i in pieces.size():
		var r: Rect2i = pieces[i]
		if r.size.x <= 0 or r.size.y <= 0:
			continue
		var v := _hash01(here.x * 13 + i, here.y * 17 + i)
		var tint := base.darkened(0.08) if v < 0.3 else (base.lightened(0.06) if v > 0.75 else base)
		image.fill_rect(Rect2i(origin + r.position, r.size), tint)
		image.fill_rect(Rect2i(origin + r.position, Vector2i(r.size.x, 1)), tint.lightened(0.1))
		image.fill_rect(Rect2i(origin + Vector2i(r.position.x, r.end.y - 1), Vector2i(r.size.x, 1)), tint.darkened(0.12))
	# 縫裡的草
	for i in rng.randi_range(0, 3):
		var p := origin + Vector2i(rng.randi_range(0, cell - 2), split_y - 1 if i % 2 else rng.randi_range(0, cell - 2))
		image.fill_rect(Rect2i(p, Vector2i(2, 1)), Pal.GRASS_DARK)


## 菜畦（設計稿 11 第 4 節 M）：一壟一壟的土，上面一排菜；可以走。
static func _paint_crops(image: Image, here: Vector2i, origin: Vector2i, cell: int, rng: RandomNumberGenerator) -> void:
	var soil := Color8(112, 86, 60)
	_fill(image, origin, cell, soil)
	var rows := 3
	var pitch := cell / rows
	for r in rows:
		var y := origin.y + r * pitch
		image.fill_rect(Rect2i(origin.x, y + pitch - 3, cell, 2), soil.darkened(0.2))
		image.fill_rect(Rect2i(origin.x, y, cell, 1), soil.lightened(0.1))
		for k in range(1, cell, 5):
			var x := origin.x + k + (r % 2) * 2
			var leaf := Pal.LEAF if _hash01(here.x * 3 + k, here.y * 5 + r) > 0.4 else Pal.GRASS
			image.fill_rect(Rect2i(x, y + 2, 3, 3), Pal.LEAF_DARK)
			image.fill_rect(Rect2i(x, y + 1, 2, 2), leaf)


static func _paint_indoor(image: Image, data: Dictionary, here: Vector2i, mark: String, origin: Vector2i, cell: int, rng: RandomNumberGenerator) -> void:
	if Area.char_at(data, here) == "#":
		var size := Area.size_of(data)
		if here.y <= 1 and here.x > 0 and here.x < size.x - 1:
			# 後牆：上面一排是樑，下面一排是土牆
			_fill(image, origin, cell, BEAM if here.y == 0 else BACK_WALL)
			if here.y == 1:
				image.fill_rect(Rect2i(origin + Vector2i(0, cell - 4), Vector2i(cell, 4)), BEAM)
				if here.x % 4 == 0:
					image.fill_rect(Rect2i(origin, Vector2i(4, cell)), BEAM)
		else:
			_fill(image, origin, cell, Pal.INK.lightened(0.12))
		return
	_fill(image, origin, cell, FLOOR_WOOD)
	image.fill_rect(Rect2i(origin + Vector2i(0, cell - 1), Vector2i(cell, 1)), FLOOR_WOOD_DARK)
	var seam := (here.x * 7 + here.y * 3) % cell
	image.fill_rect(Rect2i(origin + Vector2i(seam, 0), Vector2i(1, cell - 1)), FLOOR_WOOD_DARK)
	if rng.randf() < 0.3:
		image.fill_rect(Rect2i(origin + Vector2i(rng.randi_range(2, cell - 6), rng.randi_range(2, cell - 4)), Vector2i(3, 1)), FLOOR_WOOD_DARK)


## 戶外不屬於房子的「#」：夯土矮牆（籬笆院子、網寮邊）。
static func _paint_wall(image: Image, data: Dictionary, here: Vector2i, origin: Vector2i, cell: int) -> void:
	_fill(image, origin, cell, Pal.WALL_DARK)
	var open_below := Area.char_at(data, here + Vector2i.DOWN) != "#"
	for row in range(4, cell, 8):
		image.fill_rect(Rect2i(origin + Vector2i(0, row), Vector2i(cell, 1)), Pal.SHADOW)
	image.fill_rect(Rect2i(origin, Vector2i(cell, 3)), Pal.WALL)
	if open_below:
		image.fill_rect(Rect2i(origin + Vector2i(0, cell - 4), Vector2i(cell, 4)), Pal.STONE_DARK)


## 大塊明暗：每 4×4 像素一塊，照低頻雜訊分成暗、中、亮三階，看起來是一片片深淺不同的草地或路面，
## 不會一格一格同一個顏色。tones 是 [暗, 中, 亮]；salt 讓草地和路面的花紋不一樣。
static func _toned_fill(image: Image, origin: Vector2i, cell: int, tones: Array, salt: int) -> void:
	const BLOCK := 4
	for by in range(0, cell, BLOCK):
		for bx in range(0, cell, BLOCK):
			var px := origin.x + bx
			var py := origin.y + by
			var v := _macro(px, py, 72, salt) * 0.75 + _hash01(px + salt, py) * 0.25
			var tone: Color = tones[0] if v < 0.36 else (tones[2] if v > 0.64 else tones[1])
			image.fill_rect(Rect2i(px, py, BLOCK, BLOCK), tone)


## 低頻雜訊：scale 像素一格的格點隨機值，雙線性內插，0 到 1。
static func _macro(px: int, py: int, scale: int, salt: int) -> float:
	var gx := float(px) / scale
	var gy := float(py) / scale
	var ix := int(gx)
	var iy := int(gy)
	var fx := smoothstep(0.0, 1.0, gx - ix)
	var fy := smoothstep(0.0, 1.0, gy - iy)
	var top := lerpf(_hash01(ix + salt, iy), _hash01(ix + 1 + salt, iy), fx)
	var bottom := lerpf(_hash01(ix + salt, iy + 1), _hash01(ix + 1 + salt, iy + 1), fx)
	return lerpf(top, bottom, fy)


static func _fill(image: Image, origin: Vector2i, cell: int, color: Color) -> void:
	image.fill_rect(Rect2i(origin, Vector2i(cell, cell)), color)


static func _blob(image: Image, origin: Vector2i, cell: int, color: Color, light: Color, rng: RandomNumberGenerator) -> void:
	# 一格一大一小兩塊礁石，大小、位置、深淺都不一樣，連成一片時才不會像一排一樣的圓球
	var tone := rng.randf_range(-0.08, 0.06)
	var big := Vector2(cell * rng.randf_range(0.35, 0.6), cell * rng.randf_range(0.4, 0.62))
	var small := Vector2(cell * rng.randf_range(0.15, 0.85), cell * rng.randf_range(0.6, 0.85))
	if rng.randf() < 0.7:
		_rock(image, origin, cell, small, cell * rng.randf_range(0.14, 0.22), color.darkened(0.06), light.darkened(0.06), rng)
	_rock(image, origin, cell, big, cell * rng.randf_range(0.3, 0.42), color.lightened(tone) if tone > 0 else color.darkened(-tone), light, rng)


## 一塊礁石：不規則的圓（半徑隨角度起伏），深色外框、左上亮面、右下暗面，泡在水裡的下緣一圈浪花。
static func _rock(image: Image, origin: Vector2i, cell: int, center: Vector2, radius: float, color: Color, light: Color, rng: RandomNumberGenerator) -> void:
	const SIDES := 6
	var bumps: Array = []
	for i in SIDES:
		bumps.append(rng.randf_range(0.74, 1.15))
	var phase := rng.randf() * TAU
	var outline := color.darkened(0.45)
	var shade := color.darkened(0.2)
	var glint := center + Vector2(-radius * 0.3, -radius * 0.38)
	var crack_y := center.y + rng.randf_range(-0.1, 0.25) * radius
	for y in cell:
		for x in cell:
			# 石頭扁一點（縱向壓 1.25 倍），半徑隨角度起伏成不規則的形狀
			var offset := Vector2(x, y) - center
			var squashed := Vector2(offset.x, offset.y * 1.25)
			var seg := fposmod(squashed.angle() + phase, TAU) / (TAU / SIDES)
			var i := int(seg)
			var r := radius * lerpf(float(bumps[i % SIDES]), float(bumps[(i + 1) % SIDES]), seg - i)
			var d := squashed.length()
			if d < r:
				var c := color
				if d > r - 1.5:
					c = outline
				elif offset.y > r * 0.3:
					c = shade
				elif Vector2(x, y).distance_to(glint) < r * 0.42:
					c = light
				elif absf(y - crack_y - offset.x * 0.3) < 0.6 and absf(offset.x) < r * 0.45:
					c = outline.lightened(0.1)
				image.set_pixel(origin.x + x, origin.y + y, c)
			elif d < r + 1.5 and offset.y > 0 and image.get_pixel(origin.x + x, origin.y + y).b > 0.45:
				image.set_pixel(origin.x + x, origin.y + y, Pal.FOAM)


## 沙灘用正式圖塊時，在圖塊上再疊程式的細節：靠海一格蓋一層半透明的濕沙色、再往內一格畫潮線、散落漁家雜物。
static var _wet_layer: Dictionary = {}


static func _sand_overlay(image: Image, data: Dictionary, here: Vector2i, origin: Vector2i, cell: int, rng: RandomNumberGenerator) -> void:
	var shore := _shore_distance(data, here)
	if shore == 1:
		if not _wet_layer.has(cell):
			var wet := Image.create(cell, cell, false, Image.FORMAT_RGBA8)
			wet.fill(Color(Pal.SAND_DARK.lerp(Pal.SEA, 0.35), 0.35))
			_wet_layer[cell] = wet
		var layer: Image = _wet_layer[cell]
		image.blend_rect(layer, Rect2i(Vector2i.ZERO, layer.get_size()), origin)
	elif shore == 2:
		var base_y := origin.y + cell / 2 + int(sin(here.x * 1.3) * 3.0)
		for k in range(0, cell, 2):
			var yy := base_y + int(sin((origin.x + k) * 0.35) * 2.0)
			if rng.randf() < 0.7:
				image.set_pixel(origin.x + k, yy, Color8(92, 96, 64) if rng.randf() < 0.6 else Pal.SAND_DARK.darkened(0.25))
	if shore > 1 and rng.randf() < 0.12:
		_sand_litter(image, origin, cell, rng)


## 離最近的水有幾格（看周圍兩格；超過兩格回傳 3）。
static func _shore_distance(data: Dictionary, here: Vector2i) -> int:
	var best := 3
	for dy in range(-2, 3):
		for dx in range(-2, 3):
			if Area.char_at(data, here + Vector2i(dx, dy)) == WATER:
				best = mini(best, maxi(absi(dx), absi(dy)))
	return best


## 沙灘上散落的漁家雜物（畫在地面上，不擋路）：一圈麻繩、木浮子、斷槳板、一團乾海草。
static func _sand_litter(image: Image, origin: Vector2i, cell: int, rng: RandomNumberGenerator) -> void:
	var at := origin + Vector2i(rng.randi_range(5, cell - 14), rng.randi_range(6, cell - 9))
	if cell >= 40:  # 戰鬥地圖每格 48 像素時畫大一點的
		_sand_litter_big(image, at, rng)
		return
	var rope := Color8(150, 118, 72)
	var rope_dark := Color8(104, 80, 48)
	match rng.randi_range(0, 3):
		0:  # 一圈麻繩
			for a in 14:
				var ang := TAU * a / 14.0
				var p := at + Vector2i(roundi(cos(ang) * 4.0), roundi(sin(ang) * 2.5))
				image.set_pixelv(p, rope if a % 3 else rope_dark)
			image.set_pixelv(at + Vector2i(5, 2), rope_dark)
		1:  # 木浮子
			image.fill_rect(Rect2i(at, Vector2i(5, 3)), Color8(176, 98, 52))
			image.fill_rect(Rect2i(at + Vector2i(0, 2), Vector2i(5, 1)), Color8(120, 64, 36))
			image.fill_rect(Rect2i(at + Vector2i(1, 0), Vector2i(2, 1)), Color8(214, 140, 86))
		2:  # 斷槳板
			image.fill_rect(Rect2i(at, Vector2i(9, 2)), Pal.WOOD)
			image.fill_rect(Rect2i(at + Vector2i(0, 2), Vector2i(9, 1)), Pal.WOOD_DARK)
			image.fill_rect(Rect2i(at + Vector2i(9, -1), Vector2i(3, 4)), Pal.WOOD)
		_:  # 乾海草
			for k in 7:
				image.set_pixelv(at + Vector2i(rng.randi_range(0, 6), rng.randi_range(0, 3)), Color8(84, 92, 56) if k % 2 else Color8(110, 104, 62))


## 戰鬥地圖用的大一點的雜物：漁網一角、翻倒的竹簍、繩圈、斷槳。
static func _sand_litter_big(image: Image, at: Vector2i, rng: RandomNumberGenerator) -> void:
	var rope := Color8(150, 118, 72)
	var rope_dark := Color8(104, 80, 48)
	match rng.randi_range(0, 3):
		0:  # 一角漁網：斜的網格
			for i in 5:
				for j in 9:
					if (i + j) % 2 == 0:
						image.set_pixelv(at + Vector2i(j * 2, i * 2 + (1 if j % 3 == 0 else 0)), Color8(96, 104, 86))
		1:  # 翻倒的竹簍
			image.fill_rect(Rect2i(at, Vector2i(12, 8)), Color8(168, 138, 84))
			for x in range(0, 12, 3):
				image.fill_rect(Rect2i(at + Vector2i(x, 0), Vector2i(1, 8)), Color8(126, 100, 58))
			image.fill_rect(Rect2i(at + Vector2i(12, 1), Vector2i(2, 6)), Color8(80, 64, 40))
			image.fill_rect(Rect2i(at + Vector2i(0, 8), Vector2i(13, 2)), Color(0.1, 0.08, 0.05, 0.35))
		2:  # 繩圈
			for a in 24:
				var ang := TAU * a / 24.0
				for r in [6.0, 4.5]:
					image.set_pixelv(at + Vector2i(7, 4) + Vector2i(roundi(cos(ang) * r), roundi(sin(ang) * r * 0.6)), rope if a % 3 else rope_dark)
		_:  # 斷槳
			image.fill_rect(Rect2i(at, Vector2i(16, 2)), Pal.WOOD)
			image.fill_rect(Rect2i(at + Vector2i(0, 2), Vector2i(16, 1)), Pal.WOOD_DARK)
			image.fill_rect(Rect2i(at + Vector2i(16, -2), Vector2i(5, 7)), Pal.WOOD)
			image.fill_rect(Rect2i(at + Vector2i(16, 4), Vector2i(5, 1)), Pal.WOOD_DARK)


static func _near(data: Dictionary, here: Vector2i, marks: String) -> bool:
	for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		if Area.char_at(data, here + d) in marks:
			return true
	return false


static func _water_depth(data: Dictionary, here: Vector2i) -> float:
	for r in range(1, 7):
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var near := Area.char_at(data, here + d * r)
			if near != "~" and near != "#":
				return r - 1.0
	return 6.0


## 會動的水面：四周八格都是海的格子（靠岸的格子有沙灘交界，不動），照深淺分成淺水、深水兩組。
## 回傳 {圖塊名字: [格子, ...]}；那種水沒有動畫圖（<名字>_frames.png）就不列。
static func water_frame_cells(data: Dictionary) -> Dictionary:
	var table: Dictionary = _tile_table().get("outdoor", {})
	var out := {}
	var size := Area.size_of(data)
	for y in size.y:
		for x in size.x:
			var here := Vector2i(x, y)
			if Area.char_at(data, here) != "~":
				continue
			# 四周八格都要是海、而且深淺跟自己同一種：深淺交界和靠岸的交界有柔邊，蓋上整格會變成一格一格的方塊
			var deep := _water_depth(data, here) >= 3.0 and table.has("~deep")
			var open := true
			for dy in [-1, 0, 1]:
				for dx in [-1, 0, 1]:
					var n := here + Vector2i(dx, dy)
					if n.x < 0 or n.y < 0 or n.x >= size.x or n.y >= size.y:
						continue
					if Area.char_at(data, n) != "~" or (_water_depth(data, n) >= 3.0 and table.has("~deep")) != deep:
						open = false
			if not open:
				continue
			var tile_name := String(table["~deep"] if deep else table.get("~", ""))
			if tile_name.is_empty() or Art.tile_frames(tile_name) == null:
				continue
			if not out.has(tile_name):
				out[tile_name] = []
			out[tile_name].append(here)
	return out


## 地圖上要和人物一起排序的東西：房子、樹、物件。回傳 [{kind, id, rect（像素）, sort_y}]。
static func props(data: Dictionary, cell: int) -> Array:
	var list: Array = []
	for building: Dictionary in data.get("buildings", []):
		var r: Array = building["rect"]
		var rect := Rect2(r[0] * cell, r[1] * cell, r[2] * cell, r[3] * cell)
		list.append({"kind": "building", "id": building["id"], "style": building.get("kind", "house"), "rect": rect, "cell": cell,
				"sort_y": rect.end.y, "doors": _door_columns(data, building)})
	var size := Area.size_of(data)
	for y in size.y:
		for x in size.x:
			if Area.char_at(data, Vector2i(x, y)) == "T":
				var rect := Rect2(x * cell, y * cell, cell, cell)
				list.append({"kind": "tree", "id": "tree", "rect": rect, "sort_y": rect.end.y, "seed": x * 31 + y})
	for object: Dictionary in data.get("objects", []):
		# 隱藏要素不畫；但有 when（劇情到了才出現，例如屋簷上的毽子）的照條件畫
		if object.get("hidden", false) and not object.has("when"):
			continue
		var cells: Array = object["cells"]
		var top_left := Vector2(cells[0][0], cells[0][1])
		var bottom_right := top_left
		for c: Variant in cells:
			top_left = top_left.min(Vector2(c[0], c[1]))
			bottom_right = bottom_right.max(Vector2(c[0], c[1]))
		var rect := Rect2(top_left * cell, (bottom_right - top_left + Vector2.ONE) * cell)
		# offset：照樣板擺件表微調的像素位移（格子太粗，擺件要放在房子門邊、樹下的哪一點）
		if object.has("offset"):
			rect.position += Vector2(float(object["offset"][0]), float(object["offset"][1])) * (float(cell) / 32.0)
		# on_roof：在屋頂上的東西（毽子）要畫在房子後面，排序往下推三格
		var sort_y := rect.end.y - 1 + (cell * 3 if object.get("on_roof", false) else 0)
		# behind：畫在所有人和房子後面（海上的外島、遠處的船），不跟人一起排前後
		if object.get("behind", false):
			sort_y = -100000.0 + rect.end.y
		var prop := {"kind": "object", "id": object["id"], "rect": rect, "sort_y": sort_y}
		# art：這個物件用哪張圖（好幾個物件共用一張、或圖名跟物件 id 不同時）；bob：浮在水上跟著浪上下
		for key: String in ["when", "art_variants", "art", "bob", "art_scale", "lift", "sway"]:
			if object.has(key):
				prop[key] = object[key]
		list.append(prop)
	return list


## 房子底排哪幾格是門（畫成門洞）。
static func _door_columns(data: Dictionary, building: Dictionary) -> Array:
	var r: Array = building["rect"]
	var cols: Array = []
	var bottom := int(r[1]) + int(r[3]) - 1
	for x in range(int(r[0]), int(r[0]) + int(r[2])):
		if Area.char_at(data, Vector2i(x, bottom)) in "+C":
			cols.append(x - int(r[0]))
	return cols


## 房子的窗光位置（世界座標），給光影層。
static func window_centers(prop: Dictionary, cell: int) -> Array:
	var rect: Rect2 = prop["rect"]
	var centers: Array = []
	var wall_y := rect.end.y - cell * 1.0
	var columns := int(rect.size.x / cell)
	for i in columns:
		if i == 0 or i == columns - 1 or i in prop["doors"] or i % 3 != 1:
			continue
		centers.append(Vector2(rect.position.x + (i + 0.5) * cell, wall_y))
	return centers


## art_name：物件要用的圖名（換樣子時才給），沒給就用物件 id。
## 有正式圖就用圖：建築 assets/sprites/buildings/<id>.png（寬度對齊、底邊對齊），
## 樹和物件 assets/sprites/props/<名字>.png（原尺寸、底邊置中）；沒有圖才用程式畫。
## roof_alpha：主角走到房子後面被擋住時，屋頂畫成半透明（要有 <id>_roof.png 和 <id>_wall.png 兩張分層圖）。
static func draw_prop(canvas: CanvasItem, prop: Dictionary, cell: int, time: float, art_name := "", roof_alpha := 1.0) -> void:
	var rect: Rect2 = prop["rect"]
	if prop["kind"] == "building" and _draw_layered_building(canvas, prop, roof_alpha):
		return
	if prop["kind"] == "building":
		var tex := Art.building_image(prop["id"])
		if tex != null:
			var place := building_sprite_rect(prop)
			var roof := Art.building_image(String(prop["id"]) + "_roof")
			var wall := Art.building_image(String(prop["id"]) + "_wall")
			_contact_shadow(canvas, place.position.x, place.end.x, rect.end.y, 4.0)
			if roof_alpha < 1.0 and roof != null and wall != null:
				canvas.draw_texture_rect(wall, place, false)
				canvas.draw_texture_rect(roof, place, false, Color(1, 1, 1, roof_alpha))
			else:
				canvas.draw_texture_rect(tex, place, false)
			return
	else:
		var image_name := art_name if art_name != "" else String(prop.get("art", prop["id"]))
		var tex := Art.prop_image(image_name)
		if tex != null:
			var anim := Art.prop_anim(image_name)
			var size := Vector2(tex.get_size()) if anim.is_empty() else Vector2(anim["frame"])
			size *= float(prop.get("art_scale", 1.0))   # 美術還沒照新尺寸重畫的，先放大頂著（望潮石）
			var lift := 0.0
			if prop.get("bob", false):
				lift = roundf(sin(time * 1.4 + rect.position.x * 0.05) * 1.5)
			else:
				_contact_shadow(canvas, rect.get_center().x - size.x * 0.42, rect.get_center().x + size.x * 0.42, rect.end.y, 2.0)
			var place := Rect2(rect.get_center().x - size.x / 2.0, rect.end.y - size.y + lift - float(prop.get("lift", 0.0)), size.x, size.y)
			if anim.is_empty() and prop.has("sway") and RenderSettings.on("leaf_sway"):
				_draw_swaying(canvas, tex, place, prop["sway"], time, rect.position.x)
			elif anim.is_empty():
				canvas.draw_texture_rect(tex, place, false)
			else:
				var frames: Array = anim["frames"]
				var index := int(frames[int(floorf(time * float(anim["fps"]))) % frames.size()])
				var columns: int = anim["columns"]
				var frame: Vector2i = anim["frame"]
				canvas.draw_texture_rect_region(tex, place, Rect2(Vector2(index % columns, index / columns) * Vector2(frame), Vector2(frame)))
			return
	match prop["kind"]:
		"building":
			_draw_building(canvas, prop, cell)
		"tree":
			_draw_tree(canvas, prop["rect"], prop["seed"], time)
		"object":
			_draw_object(canvas, prop["id"], prop["rect"], cell, time)


## 樹葉擺動、氣根晃動（風格樣板第四節第 5 項）：圖切成兩像素高的橫條，各條往左右移整數像素。
## sway：{amp 最大位移像素, period 秒, pivot 不動的分界（0–1，從上算）, mode "crown" 樹冠（分界以上動、越高越多）或 "hang" 垂下的氣根（分界以下動、越低越多）}。
static func _draw_swaying(canvas: CanvasItem, tex: Texture2D, place: Rect2, sway: Dictionary, time: float, phase: float) -> void:
	var amp := float(sway.get("amp", 2.0))
	var period := maxf(0.5, float(sway.get("period", 3.5)))
	var pivot := clampf(float(sway.get("pivot", 0.6)), 0.0, 1.0)
	var hang: bool = String(sway.get("mode", "crown")) == "hang"
	var h := tex.get_height()
	var scale := place.size.y / float(h)
	var wave := sin(time * TAU / period + phase * 0.01)
	var gust := 0.6 + 0.4 * sin(time * TAU / (period * 2.7) + 1.3)
	var row := 0
	while row < h:
		var t := float(row) / float(h)
		var weight := 0.0
		if hang and t > pivot:
			weight = sin(PI * (t - pivot) / maxf(0.01, 1.0 - pivot))   # 中段晃最多，落地的根腳不動
		elif not hang and t < pivot:
			weight = pow(1.0 - t / maxf(0.01, pivot), 1.5)
		var dx := roundf(amp * weight * wave * gust)
		var band := mini(2, h - row)
		canvas.draw_texture_rect_region(tex, Rect2(place.position.x + dx * scale, place.position.y + row * scale, place.size.x, band * scale),
				Rect2(0, row, tex.get_width(), band))
		row += band


## 長影子（風格樣板第四節第 1 項）：把物件的圖壓扁、往右下斜切，畫成地上的影子。光從左上來；
## 高 h 的點落在 (+0.78h, +0.22h)×length。只畫有正式圖的房子和物件；浮在水上的、遠景的不畫。
static func draw_prop_shadow(canvas: CanvasItem, prop: Dictionary, cell: int, art_name: String, length: float, color: Color) -> void:
	if length <= 0.0 or color.a <= 0.0 or prop.get("bob", false) or prop.get("lift", 0.0) > 0.0 or prop.get("sort_y", 0.0) < -1000.0:
		return
	var rect: Rect2 = prop["rect"]
	var tex: Texture2D = null
	var place := Rect2()
	if prop["kind"] == "building":
		var layers := Art.building_layers(prop["id"])
		if not layers.is_empty() and layers.get("merged") != null:
			tex = layers["merged"]
			place = layered_place(layers["layout"], rect, Vector2(tex.get_size()), int(prop.get("cell", 32)))
		else:
			tex = Art.building_image(prop["id"])
			if tex == null:
				return
			place = building_sprite_rect(prop)
	elif prop["kind"] == "object":
		var image_name := art_name if art_name != "" else String(prop.get("art", prop["id"]))
		if image_name == "banyan_roots":
			return   # 氣根層的影子已經畫在大榕樹的影子裡
		tex = Art.prop_image(image_name)
		if tex == null or not Art.prop_anim(image_name).is_empty():
			return
		var size := Vector2(tex.get_size()) * float(prop.get("art_scale", 1.0))
		place = Rect2(rect.get_center().x - size.x / 2.0, rect.end.y - size.y, size.x, size.y)
	else:
		return
	if tex is CanvasTexture:
		tex = (tex as CanvasTexture).diffuse_texture   # 影子不吃法線光照
	var foot := Vector2(place.get_center().x, rect.end.y)
	canvas.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(-0.78 * length, -0.22 * length), foot))
	canvas.draw_texture_rect(tex, Rect2(place.position - foot, place.size), false, color)
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)


## 人物的長影子：用一個直立的橢圓代替身體，跟物件一樣斜切到右下。
static func draw_figure_shadow(canvas: CanvasItem, foot: Vector2, height: float, length: float, color: Color) -> void:
	if length <= 0.0 or color.a <= 0.0:
		return
	var points := PackedVector2Array()
	for i in 16:
		var a := TAU * i / 16.0
		points.append(Vector2(cos(a) * height * 0.2, -height * 0.5 + sin(a) * height * 0.5))
	canvas.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(-0.78 * length, -0.22 * length), foot))
	canvas.draw_colored_polygon(points, color)
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)


## 正式圖底下的接地陰影：從底邊往下、往右下淡出的幾層半透明深色，讓房子和物件不像貼在地上。
## depth 是陰影往下延伸的層數（每層 2 像素）。光從左上來，所以陰影往右偏。
static func _contact_shadow(canvas: CanvasItem, x0: float, x1: float, base_y: float, depth: float) -> void:
	var layers := int(depth)
	for i in layers:
		var grow := float(i) * 2.0
		canvas.draw_rect(Rect2(x0 + 2.0 + grow * 0.5, base_y - 4.0, x1 - x0 + grow, 4.0 + grow), Color(0.02, 0.03, 0.05, 0.13))


## 有正式建築圖時，圖畫在畫面上的範圍：寬度對齊占地，底邊對齊；高度用圖本身的像素高（每格 32 像素時一比一，
## 戰鬥地圖每格 48 時跟著放大），不照寬度等比例縮放。美術是照「人 96 像素高、門約 1.3 倍」畫門和牆的高度，
## 所以高度要保持；占地比圖寬的時候只把房子橫向拉寬（白沙澳占地表放大 1.4 倍，圖還是舊寬度時就是這樣）。
## 沒有圖回傳空的 Rect2。
## 分層房子的圖放在哪裡：圖裡的 base 點（占地左下角）對到占地的左下角（世界座標）。
## 戰鬥每格 48 時整張跟著放大。圖比占地寬（側牆、屋簷伸出去）、比占地高（屋頂）都沒關係。
static func layered_place(layout: Dictionary, rect: Rect2, image_size: Vector2, cell: int) -> Rect2:
	var scale := float(cell) / 32.0
	var base: Array = layout.get("base", [0, image_size.y])
	var corner := Vector2(rect.position.x, rect.end.y)
	return Rect2(corner - Vector2(float(base[0]), float(base[1])) * scale, image_size * scale)


## 分層房子：側牆、正面牆、屋頂照順序疊；人走到屋後被擋住時屋頂半透明（牆照舊不透明，因為人在屋後時牆在他前面）。
## 地基陰影不在這裡畫，在畫所有東西之前跟長影子一起畫（draw_building_base_shadow）。回傳 false 表示這棟沒有分層圖。
static func _draw_layered_building(canvas: CanvasItem, prop: Dictionary, roof_alpha: float) -> bool:
	var layers := Art.building_layers(prop["id"])
	if layers.is_empty():
		return false
	var any: Texture2D = layers.get("merged")
	if any == null:
		return false
	var place := layered_place(layers["layout"], prop["rect"], Vector2(any.get_size()), int(prop.get("cell", 32)))
	for layer: String in ["side", "front"]:
		if layers.get(layer) != null:
			canvas.draw_texture_rect(layers[layer], place, false)
	if layers.get("roof") != null:
		canvas.draw_texture_rect(layers["roof"], place, false, Color(1, 1, 1, roof_alpha))
	return true


## 分層房子的地基陰影（美術畫好的那張），畫在地面上、所有人和物件底下。
static func draw_building_base_shadow(canvas: CanvasItem, prop: Dictionary) -> void:
	var layers := Art.building_layers(prop["id"])
	if layers.is_empty() or layers.get("shadow") == null or layers.get("merged") == null:
		return
	var place := layered_place(layers["layout"], prop["rect"], Vector2(layers["merged"].get_size()), int(prop.get("cell", 32)))
	canvas.draw_texture_rect(layers["shadow"], place, false)


## 屋頂在畫面上佔的範圍（分層房子用屋頂那張實際有畫的範圍；單張圖用整張），判斷人是不是走到屋頂底下被擋住。
static func roof_screen_rect(prop: Dictionary) -> Rect2:
	var layers := Art.building_layers(prop["id"])
	if not layers.is_empty() and layers.get("merged") != null:
		var place := layered_place(layers["layout"], prop["rect"], Vector2(layers["merged"].get_size()), int(prop.get("cell", 32)))
		if layers.has("roof_used"):
			var used: Rect2 = layers["roof_used"]
			var scale := place.size.x / float(layers["merged"].get_width())
			return Rect2(place.position + used.position * scale, used.size * scale)
		return place
	return building_sprite_rect(prop)


static func building_sprite_rect(prop: Dictionary) -> Rect2:
	var tex := Art.building_image(prop["id"])
	if tex == null:
		return Rect2()
	var rect: Rect2 = prop["rect"]
	var scale := float(prop.get("cell", 32)) / 32.0
	# 照新占地畫的圖（寬度跟占地差不到一成五）：原尺寸置中，一個像素都不縮，保持清楚
	if absf(tex.get_width() * scale - rect.size.x) <= rect.size.x * 0.15:
		var size := Vector2(tex.get_size()) * scale
		return Rect2(rect.get_center().x - size.x / 2.0, rect.end.y - size.y, size.x, size.y)
	# 舊圖（寬度跟新占地差很多）：寬度對齊占地、照圖的長寬比算高度，先等比縮放頂著，不壓扁也不拉長
	var h := tex.get_height() * rect.size.x / float(tex.get_width())
	return Rect2(rect.position.x, rect.end.y - h, rect.size.x, h)


static func _draw_building(canvas: CanvasItem, prop: Dictionary, cell: int) -> void:
	var rect: Rect2 = prop["rect"]
	var style: String = prop["style"]
	var thatch := style in ["shed", "hut"]
	var wall_h := cell * 1.6 if style != "shed" else cell * 1.2
	var wall := Rect2(rect.position.x, rect.end.y - wall_h, rect.size.x, wall_h)
	var roof := Rect2(rect.position.x - 6, rect.position.y - cell * 0.5, rect.size.x + 12, rect.size.y + cell * 0.5 - wall_h + 6)
	# 牆
	var wall_color := Pal.WALL if style != "shed" else Pal.WOOD
	canvas.draw_rect(wall, wall_color)
	canvas.draw_rect(Rect2(wall.position.x, wall.end.y - 6, wall.size.x, 6), Pal.STONE_DARK)
	var post := Pal.CINNABAR if style == "shrine" else Pal.WOOD_DARK
	var columns := int(rect.size.x / cell)
	for i in columns + 1:
		if i % 2 == 0 or i == columns:
			canvas.draw_rect(Rect2(wall.position.x + i * cell - (4 if i == columns else 0), wall.position.y, 4, wall.size.y), post)
	# 門洞與窗（直欞窗：一排直的木條）
	for i: int in prop["doors"]:
		canvas.draw_rect(Rect2(wall.position.x + i * cell + 2, wall.end.y - cell * 1.15, cell - 4, cell * 1.15), Pal.INK)
		canvas.draw_rect(Rect2(wall.position.x + i * cell + 2, wall.end.y - cell * 1.15, cell - 4, 3), Pal.WOOD_DARK)
	if style != "shed":
		for i in columns:
			if i == 0 or i == columns - 1 or i in prop["doors"] or i % 3 != 1:
				continue
			var win := Rect2(wall.position.x + i * cell + 6, wall.position.y + 10, cell - 12, cell * 0.55)
			canvas.draw_rect(win, Pal.INK.lightened(0.1))
			for b in range(int(win.position.x) + 3, int(win.end.x), 4):
				canvas.draw_rect(Rect2(b, win.position.y, 2, win.size.y), Pal.WOOD)
	else:
		# 網寮前面敞開，掛著漁網
		for i in range(1, columns - 1):
			if i in prop["doors"]:
				continue
			var net := Rect2(wall.position.x + i * cell + 3, wall.position.y + 6, cell - 6, wall.size.y - 14)
			for k in range(0, int(net.size.x), 5):
				canvas.draw_line(net.position + Vector2(k, 0), net.position + Vector2(k + 6, net.size.y), Pal.SAND_DARK, 1.0)
	# 屋頂
	var roof_color := THATCH if thatch else Pal.ROOF
	var roof_dark := THATCH_DARK if thatch else Pal.ROOF_MID
	canvas.draw_rect(roof, roof_color)
	var step := 6 if thatch else 5
	for x in range(int(roof.position.x), int(roof.end.x), step):
		canvas.draw_line(Vector2(x, roof.position.y + 6), Vector2(x, roof.end.y - 2), roof_dark, 2.0 if not thatch else 1.0)
	canvas.draw_rect(Rect2(roof.position.x, roof.end.y - 5, roof.size.x, 5), Pal.ROOF_LIGHT if not thatch else THATCH_DARK)
	# 屋脊；瓦頂兩端翹起（鴟尾）
	var ridge := Rect2(roof.position.x + 10, roof.position.y, roof.size.x - 20, 7)
	canvas.draw_rect(ridge, Pal.INK if not thatch else THATCH_DARK)
	if not thatch:
		for end_x in [ridge.position.x, ridge.end.x]:
			var dir := -1.0 if end_x == ridge.position.x else 1.0
			canvas.draw_colored_polygon(PackedVector2Array([
				Vector2(end_x, ridge.position.y + 7), Vector2(end_x + dir * 10, ridge.position.y - 8),
				Vector2(end_x + dir * 4, ridge.position.y + 7)]), Pal.INK)
		if style == "house":
			# 壓瓦的石頭（設計書：屋頂壓石頭防風）
			for k in 3:
				var sx := roof.position.x + roof.size.x * (0.25 + k * 0.25)
				canvas.draw_circle(Vector2(sx, roof.position.y + roof.size.y * 0.45), 4.0, Pal.STONE)


static func _ellipse(canvas: CanvasItem, center: Vector2, radius: Vector2, color: Color) -> void:
	var points := PackedVector2Array()
	for i in 20:
		var a := TAU * i / 20.0
		points.append(center + Vector2(cos(a) * radius.x, sin(a) * radius.y))
	canvas.draw_colored_polygon(points, color)


static func _draw_tree(canvas: CanvasItem, rect: Rect2, seed_value: int, time: float) -> void:
	var foot := Vector2(rect.get_center().x, rect.end.y - 4)
	# 樹冠投在地上的影子（光從左上來，影子往右下）
	_ellipse(canvas, foot + Vector2(8, 2), Vector2(26, 7), Color(0.02, 0.03, 0.05, 0.22))
	canvas.draw_rect(Rect2(foot.x - 4, foot.y - 30, 8, 30), Pal.WOOD_DARK)
	canvas.draw_rect(Rect2(foot.x - 4, foot.y - 30, 3, 30), Pal.WOOD_DARK.lightened(0.15))
	var sway := sin(time * 0.8 + seed_value) * 1.5
	var crown := foot + Vector2(sway, -50)
	canvas.draw_circle(crown + Vector2(0, 6), 28.0, Color(0.1, 0.14, 0.08))
	canvas.draw_circle(crown + Vector2(0, 6), 26.0, Pal.LEAF_DARK)
	canvas.draw_circle(crown + Vector2(-12, 0), 17.0, Pal.LEAF)
	canvas.draw_circle(crown + Vector2(11, -6), 16.0, Pal.LEAF)
	canvas.draw_circle(crown + Vector2(2, -14), 13.0, Pal.LEAF.lightened(0.1))


## 物件佔位圖：依 id 的關鍵字畫個像樣的形狀，畫不出來的畫成木箱。
static func _draw_object(canvas: CanvasItem, object_id: String, rect: Rect2, cell: int, time: float) -> void:
	var c := rect.get_center()
	var bottom := rect.end.y
	if object_id.begins_with("door_") or object_id in ["village_gate", "back_path", "chen_door", "yard_back_door", "netshed_roof"]:
		return  # 門和出口畫在房子或地面上
	if object_id == "shuttlecock":
		# 屋簷上的雞毛毽子（支線 S3）
		var p := c + Vector2(0, -cell * 0.55)
		canvas.draw_circle(p + Vector2(0, 4), 3.0, Pal.CINNABAR)
		for k in 3:
			canvas.draw_line(p + Vector2(0, 2), p + Vector2(-4 + k * 4, -7), Pal.PAPER, 2.0)
		return
	if object_id == "kitten_nest":
		# 草叢裡的三隻小貓（支線 S4）：三團毛球，耳朵兩個小三角
		for k in 3:
			var b := Vector2(rect.position.x + 6 + k * 9, bottom - 6 - (k % 2) * 2)
			var fur: Color = [Pal.SAND_DARK, Pal.WOOD, Pal.STONE_DARK][k]
			canvas.draw_circle(b, 5.0, fur)
			canvas.draw_colored_polygon(PackedVector2Array([b + Vector2(-4, -2), b + Vector2(-2, -7), b + Vector2(0, -3)]), fur)
			canvas.draw_colored_polygon(PackedVector2Array([b + Vector2(0, -3), b + Vector2(2, -7), b + Vector2(4, -2)]), fur)
		return
	if object_id == "well":
		canvas.draw_circle(c + Vector2(0, 4), cell * 0.45, Pal.STONE_DARK)
		canvas.draw_circle(c + Vector2(0, 2), cell * 0.3, Pal.SEA.darkened(0.3))
		canvas.draw_rect(Rect2(c.x - 14, c.y - 26, 3, 24), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(c.x + 11, c.y - 26, 3, 24), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(c.x - 15, c.y - 28, 30, 4), Pal.WOOD)
	elif object_id.begins_with("net_rack") or object_id == "mending_rack" or object_id == "fish_rack_zheng":
		canvas.draw_rect(Rect2(rect.position.x + 2, bottom - 40, 3, 40), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(rect.end.x - 5, bottom - 40, 3, 40), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(rect.position.x, bottom - 42, rect.size.x, 3), Pal.WOOD)
		var hang := Rect2(rect.position.x + 4, bottom - 39, rect.size.x - 8, 26)
		if object_id == "fish_rack_zheng":
			for k in range(int(hang.position.x), int(hang.end.x), 7):
				canvas.draw_rect(Rect2(k, hang.position.y, 4, 12), Pal.SAND_DARK)
		else:
			for k in range(0, int(hang.size.x), 4):
				canvas.draw_line(hang.position + Vector2(k, 0), hang.position + Vector2(k, hang.size.y + sin(time + k) * 1.0), Pal.SAND_DARK, 1.0)
			canvas.draw_line(hang.position + Vector2(0, 8), hang.position + Vector2(hang.size.x, 8), Pal.SAND_DARK, 1.0)
	elif object_id == "lamp_post":
		canvas.draw_rect(Rect2(c.x - 3, bottom - 88, 6, 88), Pal.INK)
		for k in 5:
			var hook := Vector2(c.x + (k - 2) * 7, bottom - 84 + abs(k - 2) * 4)
			canvas.draw_line(Vector2(c.x, hook.y - 2), hook, Pal.INK, 2.0)
	elif object_id == "shop_stall":
		canvas.draw_rect(Rect2(rect.position.x - 8, bottom - 22, rect.size.x + 16, 22), Pal.WOOD)
		canvas.draw_rect(Rect2(rect.position.x - 10, bottom - 52, rect.size.x + 20, 10), Color8(70, 96, 140))
		for k in 3:
			canvas.draw_circle(Vector2(rect.position.x - 2 + k * 14, bottom - 26), 5.0, Pal.PAPER_DARK)
	elif object_id in ["leaky_sampan", "broken_boat"]:
		var bob := sin(time * 1.6) * 1.5 if object_id == "leaky_sampan" else 0.0
		var b := Vector2(rect.position.x - 10, bottom - 14 + bob)
		canvas.draw_colored_polygon(PackedVector2Array([b, b + Vector2(rect.size.x + 20, 0), b + Vector2(rect.size.x + 12, 12), b + Vector2(8, 12)]), Pal.WOOD)
		canvas.draw_rect(Rect2(b + Vector2(4, 0), Vector2(rect.size.x + 12, 3)), Pal.WOOD_DARK)
	elif object_id == "buoys":
		for k in 4:
			canvas.draw_circle(c + Vector2((k % 2) * 10 - 5, -6 - k * 6), 6.0, Pal.CINNABAR)
	elif object_id in ["mooring_stone", "knot_post"]:
		# 繫船石：上窄下寬的石墩，左邊受光、右邊背光，腰上纏兩圈麻繩
		_ellipse(canvas, Vector2(c.x + 3, bottom - 2), Vector2(13, 4), Color(0.02, 0.03, 0.05, 0.25))
		var body := PackedVector2Array([Vector2(c.x - 10, bottom - 2), Vector2(c.x - 7, bottom - 22), Vector2(c.x + 7, bottom - 22), Vector2(c.x + 10, bottom - 2)])
		canvas.draw_colored_polygon(body, Pal.STONE)
		canvas.draw_colored_polygon(PackedVector2Array([Vector2(c.x + 2, bottom - 2), Vector2(c.x + 2, bottom - 22), Vector2(c.x + 7, bottom - 22), Vector2(c.x + 10, bottom - 2)]), Pal.STONE_DARK)
		canvas.draw_rect(Rect2(c.x - 7, bottom - 24, 14, 3), Pal.STONE.lightened(0.15))
		canvas.draw_polyline(body + PackedVector2Array([body[0]]), Color(0.12, 0.11, 0.1), 1.0)
		for k in 2:
			var y := bottom - 13 + k * 3
			canvas.draw_line(Vector2(c.x - 9, y), Vector2(c.x + 9, y + 1), Pal.SAND_DARK, 2.0)
			canvas.draw_line(Vector2(c.x - 9, y - 1), Vector2(c.x + 9, y), Pal.SAND_LIGHT, 1.0)
	elif object_id == "oar_zheng":
		canvas.draw_line(Vector2(c.x - 6, bottom - 4), Vector2(c.x + 8, bottom - 52), Pal.WOOD, 3.0)
	elif object_id == "peddler_load":
		canvas.draw_line(Vector2(rect.position.x - 6, bottom - 26), Vector2(rect.end.x + 6, bottom - 26), Pal.WOOD, 2.0)
		for bx in [rect.position.x - 4, rect.end.x - 10]:
			canvas.draw_rect(Rect2(bx, bottom - 20, 14, 18), THATCH)
			canvas.draw_rect(Rect2(bx, bottom - 20, 14, 3), Pal.PAPER)
	elif object_id in ["clam_basket", "salt_basket"]:
		canvas.draw_rect(Rect2(c.x - 11, bottom - 18, 22, 16), THATCH)
		canvas.draw_rect(Rect2(c.x - 12, bottom - 19, 24, 3), THATCH_DARK)
	elif object_id == "laundry_zhou":
		canvas.draw_rect(Rect2(c.x - 18, bottom - 56, 3, 54), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(c.x + 15, bottom - 56, 3, 54), Pal.WOOD_DARK)
		canvas.draw_line(Vector2(c.x - 18, bottom - 54), Vector2(c.x + 18, bottom - 54), Pal.INK, 1.0)
		for k in 3:
			canvas.draw_rect(Rect2(c.x - 14 + k * 10, bottom - 53 + sin(time * 2.0 + k) * 1.0, 8, 12), [Pal.PAPER, Color8(170, 120, 90), Color8(110, 130, 160)][k])
	elif object_id == "lookout_top":
		canvas.draw_rect(Rect2(c.x - 10, c.y + 4, 20, 4), Pal.STONE_DARK)
	elif object_id.begins_with("bed") or object_id == "chen_bed":
		canvas.draw_rect(Rect2(rect.position.x + 2, rect.position.y + 6, rect.size.x - 4, rect.size.y - 8), Pal.WOOD)
		canvas.draw_rect(Rect2(rect.position.x + 6, rect.position.y + 10, rect.size.x - 12, rect.size.y - 18), Pal.PAPER_DARK)
		canvas.draw_rect(Rect2(rect.position.x + 6, rect.position.y + 10, 18, 10), Pal.PAPER)
	elif object_id == "stove_zheng":
		canvas.draw_rect(Rect2(rect.position.x + 2, bottom - 30, rect.size.x - 4, 28), Pal.STONE)
		canvas.draw_circle(Vector2(c.x - 10, bottom - 30), 9.0, Pal.INK)
		canvas.draw_circle(Vector2(c.x + 12, bottom - 30), 7.0, Pal.INK)
		canvas.draw_rect(Rect2(c.x - 6, bottom - 14, 12, 8), Color8(200, 90, 40, 220))
	elif object_id in ["shrine_zheng", "chen_candlestick"]:
		canvas.draw_rect(Rect2(c.x - 10, bottom - 26, 20, 24), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(c.x - 4, bottom - 40, 8, 14), Pal.INK if object_id == "shrine_zheng" else Pal.GOLD)
		if object_id == "shrine_zheng":
			canvas.draw_circle(Vector2(c.x, bottom - 44 + sin(time * 9.0) * 0.6), 2.5, Color8(255, 196, 110))
	elif object_id in ["water_jar", "chen_wine", "rain_barrel"]:
		canvas.draw_circle(Vector2(c.x, bottom - 12), 12.0, Pal.STONE_DARK if object_id != "rain_barrel" else Pal.WOOD)
		canvas.draw_circle(Vector2(c.x, bottom - 18), 8.0, Pal.SEA.darkened(0.2) if object_id != "chen_wine" else Pal.INK)
	elif object_id == "low_table":
		canvas.draw_rect(Rect2(rect.position.x + 2, bottom - 18, rect.size.x - 4, 8), Pal.WOOD)
		canvas.draw_rect(Rect2(rect.position.x + 4, bottom - 10, 3, 8), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(rect.end.x - 7, bottom - 10, 3, 8), Pal.WOOD_DARK)
	elif object_id == "dead_fire":
		canvas.draw_circle(c + Vector2(0, 6), 10.0, Pal.STONE_DARK)
		canvas.draw_circle(c + Vector2(0, 6), 6.0, Pal.INK)
	elif object_id == "fish_knife" or object_id == "chen_crutches":
		canvas.draw_line(Vector2(c.x - 4, bottom - 8), Vector2(c.x + 4, bottom - 34), Pal.WOOD_DARK if object_id == "chen_crutches" else Pal.STONE, 3.0)
	elif object_id == "half_net":
		for k in range(0, 24, 4):
			canvas.draw_line(Vector2(c.x - 12 + k, bottom - 14), Vector2(c.x - 10 + k, bottom - 2), Pal.SAND_DARK, 1.0)
	else:
		# 木箱、衣箱、鹽箱
		canvas.draw_rect(Rect2(rect.position.x + 3, bottom - 24, rect.size.x - 6, 22), Pal.WOOD)
		canvas.draw_rect(Rect2(rect.position.x + 3, bottom - 24, rect.size.x - 6, 3), Pal.WOOD_DARK)
		canvas.draw_rect(Rect2(rect.position.x + 3, bottom - 13, rect.size.x - 6, 2), Pal.WOOD_DARK)


## 接觸陰影（物件）：腳下一圈很淡、邊緣柔的扁圓，寬度跟著圖寬。長影子之外再加這一圈，物件才像真的站在地上。
static func draw_object_contact(canvas: CanvasItem, prop: Dictionary, cell: int) -> void:
	if prop.get("bob", false) or prop.get("lift", 0.0) > 0.0 or prop.get("sort_y", 0.0) < -1000.0:
		return
	var image_name := String(prop.get("art", prop["id"]))
	if image_name == "banyan_roots":
		return
	var tex := Art.prop_image(image_name)
	if tex == null:
		return
	var rect: Rect2 = prop["rect"]
	var w := minf(float(tex.get_width()) * float(prop.get("art_scale", 1.0)), rect.size.x + cell) * 0.42
	var foot := Vector2(rect.get_center().x + 2.0, rect.end.y - 2.0)
	_soft_ellipse(canvas, foot, w, w * 0.28, 0.34)


## 牆腳暗帶（AO）：房子占地底邊貼地的一條深色帶，往下、往外淡出。分層房子跟單張圖都畫。
static func draw_wall_ao(canvas: CanvasItem, prop: Dictionary) -> void:
	var rect: Rect2 = prop["rect"]
	var x0 := rect.position.x + 4.0
	var x1 := rect.end.x - 4.0
	var y := rect.end.y
	for i in 5:
		var g := float(i) * 1.6
		canvas.draw_rect(Rect2(x0 - g, y - 3.0, x1 - x0 + g * 2.0 + 2.0, 3.0 + g * 1.3), Color(0.03, 0.03, 0.05, 0.09))


## 邊緣柔的扁圓：幾層同心、由外往內加深。
static func _soft_ellipse(canvas: CanvasItem, center: Vector2, rx: float, ry: float, alpha: float) -> void:
	canvas.draw_set_transform(center, 0.0, Vector2(1.0, ry / maxf(1.0, rx)))
	for i in 4:
		var k := 1.0 - float(i) * 0.22
		canvas.draw_circle(Vector2.ZERO, rx * k, Color(0.03, 0.03, 0.05, alpha * 0.3))
	canvas.draw_set_transform(Vector2.ZERO)
