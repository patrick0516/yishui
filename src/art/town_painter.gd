extends RefCounted
## 把漁港的邏輯格畫成一張背景圖（佔位美術，ADR 0008）。
## 只畫不會動的東西：地面、小路、房子、網寮、籬笆、樹、碼頭。海浪另外每幀畫。

const Pal := preload("res://src/art/palette.gd")

var cell := 16


## layout 的欄位（都是格子座標）：
## size、sea_top、houses（Rect2i 陣列）、shed（Rect2i）、yard（Rect2i，籬笆圍住的院子含籬笆）、
## fence（Vector2i 陣列）、crawl（Vector2i）、trees（Vector2i 陣列）、dock（Rect2i）、path（Vector2i 陣列）
func paint(layout: Dictionary, seed_value: int = 7) -> ImageTexture:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var size: Vector2i = layout["size"] * cell
	var img := Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
	img.fill(Pal.SAND)
	for i in size.x * size.y / 25:
		var c := Pal.SAND_DARK if rng.randf() < 0.5 else Pal.SAND_LIGHT
		img.set_pixel(rng.randi_range(0, size.x - 1), rng.randi_range(0, size.y - 1), c)
	for i in 70:
		_paint_tuft(img, Vector2i(rng.randi_range(0, size.x - 8), rng.randi_range(0, layout["sea_top"] * cell - 20)), rng)
	for i in 40:
		var p := Vector2i(rng.randi_range(0, size.x - 3), rng.randi_range(0, layout["sea_top"] * cell - 4))
		img.fill_rect(Rect2i(p, Vector2i(2, 1)), Pal.STONE)
		img.set_pixel(p.x, p.y + 1, Pal.STONE_DARK)
	var yard: Rect2i = layout["yard"]
	_dither_rect(img, _px(yard), Pal.GRASS, Pal.GRASS_DARK, 0.35, rng)
	for p: Vector2i in layout["path"]:
		_dither_rect(img, _px(Rect2i(p, Vector2i.ONE)), Pal.PATH, Pal.SAND_DARK, 0.25, rng)
	var dock: Rect2i = layout["dock"]
	_paint_dock(img, _px(dock))
	for f: Vector2i in layout["fence"]:
		_paint_fence(img, f, layout["fence"])
	_paint_gap(img, layout["crawl"])
	for house: Rect2i in layout["houses"]:
		_paint_house(img, _px(house))
	_paint_shed(img, _px(layout["shed"]), rng)
	for prop: Dictionary in layout.get("props", []):
		match prop["kind"]:
			"barrel":
				_paint_barrel(img, prop["cell"] * cell)
			"crate":
				_paint_crate(img, prop["cell"] * cell)
			"rack":
				_paint_rack(img, prop["cell"] * cell)
			"well":
				_paint_well(img, prop["cell"] * cell)
	for t: Vector2i in layout["trees"]:
		_paint_tree(img, t * cell)
	return ImageTexture.create_from_image(img)


## 房子兩扇窗的中心（佔位圖的像素座標）；光影層用它在窗上點燈（ADR 0012）。
static func window_centers(house_px: Rect2i) -> Array[Vector2]:
	var x := house_px.position.x
	var y := house_px.position.y
	var w := house_px.size.x
	return [Vector2(x + 17, y + 31), Vector2(x + w - 17, y + 31)]


func _px(r: Rect2i) -> Rect2i:
	return Rect2i(r.position * cell, r.size * cell)


func _dither_rect(img: Image, r: Rect2i, base: Color, alt: Color, ratio: float, rng: RandomNumberGenerator) -> void:
	img.fill_rect(r, base)
	for i in r.size.x * r.size.y / 6:
		if rng.randf() < ratio:
			img.set_pixel(r.position.x + rng.randi_range(0, r.size.x - 1), r.position.y + rng.randi_range(0, r.size.y - 1), alt)


func _paint_house(img: Image, r: Rect2i) -> void:
	var x := r.position.x
	var y := r.position.y
	var w := r.size.x
	var h := r.size.y
	img.fill_rect(Rect2i(x + 2, y + h, w, 3), Pal.SHADOW)
	img.fill_rect(Rect2i(x, y + 20, w, h - 20), Pal.WALL)
	for yy in range(y + 20, y + h, 8):
		img.fill_rect(Rect2i(x, yy, w, 1), Pal.WALL_DARK)
	img.fill_rect(Rect2i(x, y + 20, 3, h - 20), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(x + w - 3, y + 20, 3, h - 20), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(x, y + h - 2, w, 2), Pal.WOOD_DARK)
	# 門
	var door_x := x + w / 2 - 7
	img.fill_rect(Rect2i(door_x, y + h - 20, 14, 20), Pal.WOOD)
	img.fill_rect(Rect2i(door_x + 6, y + h - 20, 2, 20), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(door_x - 1, y + h - 21, 16, 1), Pal.INK)
	# 窗櫺
	for wx in [x + 10, x + w - 24]:  # 改位置要一起改 window_centers()
		img.fill_rect(Rect2i(wx, y + 26, 14, 10), Pal.WOOD_DARK)
		for i in range(0, 14, 3):
			img.fill_rect(Rect2i(wx + i, y + 26, 1, 10), Pal.WOOD)
	# 屋瓦與飛簷
	_paint_roof(img, Rect2i(x - 6, y, w + 12, 20))
	# 屋脊
	img.fill_rect(Rect2i(x + w / 2 - 14, y - 3, 28, 3), Pal.INK)


func _paint_roof(img: Image, r: Rect2i) -> void:
	img.fill_rect(r, Pal.ROOF)
	for i in range(0, r.size.x, 4):
		img.fill_rect(Rect2i(r.position.x + i, r.position.y, 1, r.size.y), Pal.ROOF_MID)
	for j in range(4, r.size.y, 5):
		img.fill_rect(Rect2i(r.position.x, r.position.y + j, r.size.x, 1), Pal.ROOF_MID)
	img.fill_rect(Rect2i(r.position.x, r.position.y, r.size.x, 1), Pal.ROOF_LIGHT)
	img.fill_rect(Rect2i(r.position.x, r.end.y - 1, r.size.x, 1), Pal.INK)
	for k in 4:
		_safe_px(img, r.position.x - k, r.end.y - 1 - k, Pal.INK)
		_safe_px(img, r.position.x - k, r.end.y - 2 - k, Pal.ROOF_LIGHT)
		_safe_px(img, r.end.x - 1 + k, r.end.y - 1 - k, Pal.INK)
		_safe_px(img, r.end.x - 1 + k, r.end.y - 2 - k, Pal.ROOF_LIGHT)


func _paint_shed(img: Image, r: Rect2i, rng: RandomNumberGenerator) -> void:
	# 網寮：屋頂加柱子，底下掛著曬的漁網
	img.fill_rect(Rect2i(r.position.x + 2, r.end.y, r.size.x, 3), Pal.SHADOW)
	for px in [r.position.x + 2, r.position.x + r.size.x / 2, r.end.x - 5]:
		img.fill_rect(Rect2i(px, r.position.y + 18, 3, r.size.y - 18), Pal.WOOD_DARK)
	for yy in range(r.position.y + 24, r.end.y - 4, 3):
		for xx in range(r.position.x + 6, r.end.x - 6, 3):
			if rng.randf() < 0.9:
				_safe_px(img, xx, yy, Color8(120, 110, 90))
	img.fill_rect(Rect2i(r.position.x + 4, r.position.y + 22, r.size.x - 8, 1), Pal.WOOD_DARK)
	_paint_roof(img, Rect2i(r.position.x - 4, r.position.y, r.size.x + 8, 18))


func _paint_fence(img: Image, c: Vector2i, all_cells: Array) -> void:
	var r := Rect2i(c * cell, Vector2i(cell, cell))
	var horizontal := all_cells.has(c + Vector2i.LEFT) or all_cells.has(c + Vector2i.RIGHT)
	if horizontal:
		for i in range(0, cell, 4):
			img.fill_rect(Rect2i(r.position.x + i, r.position.y + 2, 3, 12), Pal.WOOD)
			img.fill_rect(Rect2i(r.position.x + i, r.position.y + 2, 1, 12), Pal.WOOD_DARK)
		img.fill_rect(Rect2i(r.position.x, r.position.y + 6, cell, 2), Pal.WOOD_DARK)
	else:
		img.fill_rect(Rect2i(r.position.x + 5, r.position.y, 6, cell), Pal.WOOD)
		img.fill_rect(Rect2i(r.position.x + 5, r.position.y, 1, cell), Pal.WOOD_DARK)
		for j in range(0, cell, 4):
			img.fill_rect(Rect2i(r.position.x + 5, r.position.y + j, 6, 1), Pal.WOOD_DARK)


func _paint_gap(img: Image, c: Vector2i) -> void:
	# 籬笆縫：上下兩截木樁，中間一道貓鑽得過的縫
	var r := Rect2i(c * cell, Vector2i(cell, cell))
	img.fill_rect(Rect2i(r.position.x + 5, r.position.y, 6, 4), Pal.WOOD)
	img.fill_rect(Rect2i(r.position.x + 5, r.position.y + 12, 6, 4), Pal.WOOD)
	img.fill_rect(Rect2i(r.position.x + 5, r.position.y + 4, 6, 1), Pal.WOOD_DARK)


func _paint_dock(img: Image, r: Rect2i) -> void:
	img.fill_rect(r, Pal.WOOD)
	for yy in range(r.position.y, r.end.y, 6):
		img.fill_rect(Rect2i(r.position.x, yy, r.size.x, 1), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(r.position.x, r.position.y, 2, r.size.y), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(r.end.x - 2, r.position.y, 2, r.size.y), Pal.WOOD_DARK)


func _paint_tree(img: Image, p: Vector2i) -> void:
	# 樹冠往上長出半格，樹幹落在自己那一格
	img.fill_rect(Rect2i(p.x + 1, p.y + 13, 15, 3), Pal.SHADOW)
	img.fill_rect(Rect2i(p.x + 7, p.y + 6, 3, 9), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(p.x + 7, p.y + 6, 1, 9), Pal.WOOD)
	_disc(img, p + Vector2i(8, 1), 9, Pal.LEAF_DARK)
	_disc(img, p + Vector2i(4, 3), 5, Pal.LEAF_DARK)
	_disc(img, p + Vector2i(12, 3), 5, Pal.LEAF_DARK)
	_disc(img, p + Vector2i(7, -1), 6, Pal.LEAF)
	_disc(img, p + Vector2i(12, 1), 3, Pal.LEAF)
	_disc(img, p + Vector2i(5, -3), 2, Pal.LEAF.lightened(0.2))
	_disc(img, p + Vector2i(10, -5), 1, Pal.LEAF.lightened(0.2))


func _paint_tuft(img: Image, p: Vector2i, rng: RandomNumberGenerator) -> void:
	var c := Pal.GRASS if rng.randf() < 0.6 else Pal.GRASS_DARK
	for i in 4:
		var h := rng.randi_range(2, 4)
		for j in h:
			_safe_px(img, p.x + i * 2 + (1 if j == h - 1 and i % 2 == 0 else 0), p.y + 4 - j, c)


func _paint_barrel(img: Image, p: Vector2i) -> void:
	img.fill_rect(Rect2i(p.x + 2, p.y + 13, 13, 3), Pal.SHADOW)
	img.fill_rect(Rect2i(p.x + 3, p.y + 2, 10, 12), Pal.WOOD)
	img.fill_rect(Rect2i(p.x + 2, p.y + 4, 12, 8), Pal.WOOD)
	img.fill_rect(Rect2i(p.x + 2, p.y + 4, 12, 1), Pal.INK)
	img.fill_rect(Rect2i(p.x + 2, p.y + 11, 12, 1), Pal.INK)
	img.fill_rect(Rect2i(p.x + 4, p.y + 2, 8, 2), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(p.x + 5, p.y + 5, 1, 6), Pal.WOOD.lightened(0.2))


func _paint_crate(img: Image, p: Vector2i) -> void:
	img.fill_rect(Rect2i(p.x + 2, p.y + 13, 14, 3), Pal.SHADOW)
	img.fill_rect(Rect2i(p.x + 1, p.y + 3, 14, 12), Pal.WOOD)
	img.fill_rect(Rect2i(p.x + 1, p.y + 3, 14, 3), Pal.WOOD.lightened(0.15))
	for r in [Rect2i(p.x + 1, p.y + 3, 14, 1), Rect2i(p.x + 1, p.y + 14, 14, 1), Rect2i(p.x + 1, p.y + 3, 1, 12), Rect2i(p.x + 14, p.y + 3, 1, 12)]:
		img.fill_rect(r, Pal.WOOD_DARK)
	for i in 11:
		_safe_px(img, p.x + 2 + i, p.y + 6 + i * 8 / 11, Pal.WOOD_DARK)


func _paint_rack(img: Image, p: Vector2i) -> void:
	# 曬魚架：兩根柱子一根橫竿，掛著一排魚乾（佔兩格寬）
	img.fill_rect(Rect2i(p.x + 2, p.y + 13, 28, 3), Pal.SHADOW)
	img.fill_rect(Rect2i(p.x + 2, p.y, 2, 15), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(p.x + 28, p.y, 2, 15), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(p.x + 1, p.y + 1, 30, 1), Pal.WOOD)
	for i in 6:
		var x := p.x + 6 + i * 4
		img.fill_rect(Rect2i(x, p.y + 2, 2, 6), Color8(176, 168, 150))
		img.fill_rect(Rect2i(x, p.y + 8, 2, 1), Color8(130, 120, 104))


func _paint_well(img: Image, p: Vector2i) -> void:
	img.fill_rect(Rect2i(p.x + 1, p.y + 13, 16, 3), Pal.SHADOW)
	img.fill_rect(Rect2i(p.x + 1, p.y + 6, 14, 9), Pal.STONE)
	img.fill_rect(Rect2i(p.x + 3, p.y + 6, 10, 3), Pal.INK)
	for x in range(p.x + 1, p.x + 15, 4):
		img.fill_rect(Rect2i(x, p.y + 10, 1, 5), Pal.STONE_DARK)
	img.fill_rect(Rect2i(p.x + 1, p.y + 9, 14, 1), Pal.STONE_DARK)
	img.fill_rect(Rect2i(p.x + 1, p.y - 2, 2, 8), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(p.x + 13, p.y - 2, 2, 8), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(p.x, p.y - 3, 16, 2), Pal.ROOF)


func _disc(img: Image, center: Vector2i, radius: int, c: Color) -> void:
	for y in range(-radius, radius + 1):
		for x in range(-radius, radius + 1):
			if x * x + y * y <= radius * radius:
				_safe_px(img, center.x + x, center.y + y, c)


func _safe_px(img: Image, x: int, y: int, c: Color) -> void:
	if x >= 0 and y >= 0 and x < img.get_width() and y < img.get_height():
		img.set_pixel(x, y, c)
