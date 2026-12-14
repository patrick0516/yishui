extends RefCounted
## 戰鬥背景（佔位美術，ADR 0008）：上方一條海，沙灘上畫出棋盤格，擋路的格子畫成礁石、木箱或酒桶。

const Pal := preload("res://src/art/palette.gd")


static func paint(screen: Vector2i, grid_size: Vector2i, blocked: Array, origin: Vector2i, cell: int, seed_value: int = 3) -> ImageTexture:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var img := Image.create(screen.x, screen.y, false, Image.FORMAT_RGBA8)
	img.fill(Pal.SAND_DARK)
	for i in screen.x * screen.y / 20:
		img.set_pixel(rng.randi_range(0, screen.x - 1), rng.randi_range(0, screen.y - 1),
				Pal.SAND if rng.randf() < 0.6 else Pal.SHADOW)
	# 上方的海與白浪
	img.fill_rect(Rect2i(0, 0, screen.x, 28), Pal.SEA)
	for i in 30:
		img.fill_rect(Rect2i(rng.randi_range(0, screen.x - 20), rng.randi_range(2, 22), rng.randi_range(6, 18), 1), Pal.SEA_LIGHT)
	for x in range(0, screen.x, 2):
		var y := 27 + int(roundf(sin(x * 0.09) * 1.5))
		img.fill_rect(Rect2i(x, y, 2, 2), Pal.FOAM)
	# 棋盤格：深淺交錯，每格留一道細縫
	for gy in grid_size.y:
		for gx in grid_size.x:
			var r := Rect2i(origin + Vector2i(gx, gy) * cell, Vector2i(cell, cell))
			var base := Pal.SAND if (gx + gy) % 2 == 0 else Pal.SAND_LIGHT
			img.fill_rect(r, base)
			for i in 6:
				img.set_pixel(r.position.x + rng.randi_range(1, cell - 2), r.position.y + rng.randi_range(1, cell - 2), Pal.SAND_DARK)
			img.fill_rect(Rect2i(r.position.x, r.end.y - 1, cell, 1), Pal.SHADOW)
			img.fill_rect(Rect2i(r.end.x - 1, r.position.y, 1, cell), Pal.SHADOW)
	# 外框
	var field := Rect2i(origin, grid_size * cell)
	img.fill_rect(Rect2i(field.position.x - 2, field.position.y - 2, field.size.x + 4, 2), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(field.position.x - 2, field.end.y, field.size.x + 4, 2), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(field.position.x - 2, field.position.y, 2, field.size.y), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(field.end.x, field.position.y, 2, field.size.y), Pal.WOOD_DARK)
	for b: Vector2i in blocked:
		var p := origin + b * cell
		match (b.x * 7 + b.y * 3) % 3:
			0:
				_rock(img, p, cell)
			1:
				_crate(img, p, cell)
			_:
				_barrel(img, p, cell)
	return ImageTexture.create_from_image(img)


static func _rock(img: Image, p: Vector2i, cell: int) -> void:
	img.fill_rect(Rect2i(p.x + 3, p.y + cell - 7, cell - 4, 5), Pal.SHADOW)
	img.fill_rect(Rect2i(p.x + 4, p.y + 10, cell - 8, cell - 15), Pal.STONE)
	img.fill_rect(Rect2i(p.x + 7, p.y + 6, cell - 14, 6), Pal.STONE)
	img.fill_rect(Rect2i(p.x + 8, p.y + 7, 6, 3), Pal.STONE.lightened(0.25))
	img.fill_rect(Rect2i(p.x + 4, p.y + cell - 7, cell - 8, 2), Pal.STONE_DARK)
	img.fill_rect(Rect2i(p.x + cell - 9, p.y + 12, 3, cell - 18), Pal.STONE_DARK)


static func _crate(img: Image, p: Vector2i, cell: int) -> void:
	img.fill_rect(Rect2i(p.x + 4, p.y + cell - 6, cell - 4, 4), Pal.SHADOW)
	var r := Rect2i(p.x + 4, p.y + 6, cell - 8, cell - 10)
	img.fill_rect(r, Pal.WOOD)
	img.fill_rect(Rect2i(r.position, Vector2i(r.size.x, 4)), Pal.WOOD.lightened(0.15))
	for edge in [Rect2i(r.position, Vector2i(r.size.x, 1)), Rect2i(r.position.x, r.end.y - 1, r.size.x, 1),
			Rect2i(r.position, Vector2i(1, r.size.y)), Rect2i(r.end.x - 1, r.position.y, 1, r.size.y)]:
		img.fill_rect(edge, Pal.WOOD_DARK)
	for i in r.size.x - 2:
		img.set_pixel(r.position.x + 1 + i, r.position.y + 4 + i * (r.size.y - 6) / (r.size.x - 2), Pal.WOOD_DARK)


static func _barrel(img: Image, p: Vector2i, cell: int) -> void:
	img.fill_rect(Rect2i(p.x + 6, p.y + cell - 6, cell - 8, 4), Pal.SHADOW)
	img.fill_rect(Rect2i(p.x + 8, p.y + 5, cell - 16, cell - 9), Pal.WOOD)
	img.fill_rect(Rect2i(p.x + 6, p.y + 8, cell - 12, cell - 15), Pal.WOOD)
	img.fill_rect(Rect2i(p.x + 6, p.y + 9, cell - 12, 1), Pal.INK)
	img.fill_rect(Rect2i(p.x + 6, p.y + cell - 9, cell - 12, 1), Pal.INK)
	img.fill_rect(Rect2i(p.x + 9, p.y + 5, cell - 18, 2), Pal.WOOD_DARK)
	img.fill_rect(Rect2i(p.x + 10, p.y + 10, 1, cell - 20), Pal.WOOD.lightened(0.2))
