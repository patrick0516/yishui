extends RefCounted
## 戰鬥棋盤的佔位背景（ADR 0017）：照 data/battles 的地形字元圖畫出沙土路、石板、淺水、船板與障礙。
## 有正式戰鬥背景（assets/backgrounds/battle_<戰鬥id>.png）時由場景改用正式圖。

const Pal := preload("res://src/art/palette.gd")
const Art := preload("res://src/art/art_library.gd")


static func paint(board: CombatBoard, screen: Vector2i, origin: Vector2i, cell: int, seed_value: int = 5) -> ImageTexture:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var img := Image.create(screen.x, screen.y, false, Image.FORMAT_RGBA8)
	img.fill(Pal.PATH.darkened(0.35))
	# 棋盤右邊是海
	var sea_x := origin.x + board.size.x * cell
	img.fill_rect(Rect2i(sea_x - cell * 2, 0, screen.x - sea_x + cell * 2, screen.y), Pal.SEA)
	for i in 160:
		img.fill_rect(Rect2i(rng.randi_range(sea_x - cell * 2, screen.x - 12), rng.randi_range(0, screen.y - 2), rng.randi_range(4, 12), 1), Pal.SEA_LIGHT)
	for y in board.size.y:
		for x in board.size.x:
			var c := Vector2i(x, y)
			var r := Rect2i(origin + c * cell, Vector2i(cell, cell))
			_tile(img, rng, r, board.tiles.get(c, "stone"), (x + y) % 2 == 0)
	# 格線
	for y in board.size.y + 1:
		img.fill_rect(Rect2i(origin.x, origin.y + y * cell, board.size.x * cell, 1), Color(Pal.INK, 0.25))
	for x in board.size.x + 1:
		img.fill_rect(Rect2i(origin.x + x * cell, origin.y, 1, board.size.y * cell), Color(Pal.INK, 0.25))
	return ImageTexture.create_from_image(img)


static func _speckle(img: Image, rng: RandomNumberGenerator, r: Rect2i, color: Color, n: int) -> void:
	for i in n:
		img.set_pixel(r.position.x + rng.randi_range(1, r.size.x - 2), r.position.y + rng.randi_range(1, r.size.y - 2), color)


static func _tile(img: Image, rng: RandomNumberGenerator, r: Rect2i, tile: String, even: bool) -> void:
	match tile:
		"dirt":
			img.fill_rect(r, Pal.PATH)
			_speckle(img, rng, r, Pal.SHADOW, 14)
			_speckle(img, rng, r, Pal.SAND, 8)
		"shallow":
			img.fill_rect(r, Pal.SEA_LIGHT)
			for i in 4:
				img.fill_rect(Rect2i(r.position.x + rng.randi_range(2, r.size.x - 14), r.position.y + rng.randi_range(3, r.size.y - 3), 10, 1), Pal.FOAM)
		"deck":
			img.fill_rect(r, Pal.WOOD)
			for k in range(0, r.size.y, 8):
				img.fill_rect(Rect2i(r.position.x, r.position.y + k, r.size.x, 1), Pal.WOOD_DARK)
		_:
			img.fill_rect(r, Pal.STONE if even else Pal.STONE.lightened(0.06))
			img.fill_rect(Rect2i(r.position.x, r.end.y - 2, r.size.x, 2), Pal.STONE_DARK)
			_speckle(img, rng, r, Pal.STONE_DARK, 6)
	var inner := r.grow(-6)
	match tile:
		"net_rack":
			img.fill_rect(Rect2i(inner.position.x, inner.position.y, 3, inner.size.y), Pal.WOOD_DARK)
			img.fill_rect(Rect2i(inner.end.x - 3, inner.position.y, 3, inner.size.y), Pal.WOOD_DARK)
			for k in range(inner.position.y + 4, inner.end.y, 5):
				img.fill_rect(Rect2i(inner.position.x + 3, k, inner.size.x - 6, 1), Pal.PAPER_DARK.darkened(0.2))
			for k in range(inner.position.x + 6, inner.end.x - 3, 5):
				img.fill_rect(Rect2i(k, inner.position.y + 2, 1, inner.size.y - 4), Pal.PAPER_DARK.darkened(0.2))
		"basket_pile":
			for k in 3:
				var b := Rect2i(inner.position.x + k * 10, inner.position.y + 10 - (k % 2) * 8, 14, 16)
				img.fill_rect(b, Pal.WOOD.lightened(0.15))
				img.fill_rect(Rect2i(b.position.x, b.position.y, b.size.x, 2), Pal.WOOD_DARK)
		"lamp_post", "tether_post":
			img.fill_rect(Rect2i(r.get_center().x - 3, inner.position.y, 6, inner.size.y), Pal.WOOD_DARK)
			if tile == "lamp_post":
				img.fill_rect(Rect2i(r.get_center().x - 6, inner.position.y, 12, 10), Pal.CINNABAR)
				img.fill_rect(Rect2i(r.get_center().x - 4, inner.position.y + 2, 8, 6), Pal.GOLD)
		"fallen_post":
			img.fill_rect(Rect2i(inner.position.x, r.get_center().y - 4, inner.size.x, 8), Pal.WOOD_DARK)
			img.fill_rect(Rect2i(inner.position.x, r.get_center().y - 4, inner.size.x, 2), Pal.WOOD)
		_:
			_prologue_obstacle(img, r, tile)


## 序章測試關的暫時障礙（廊柱、火盆、桅杆、貨箱、井欄）：只畫個形狀看得出擋路，正式的等序章地圖和美術。
static func _prologue_obstacle(img: Image, r: Rect2i, tile: String) -> void:
	var inner := r.grow(-6)
	var cx := r.get_center().x
	match tile:
		"pillar":
			img.fill_rect(Rect2i(cx - 7, inner.position.y, 14, inner.size.y), Pal.CINNABAR.darkened(0.2))
			img.fill_rect(Rect2i(cx - 9, inner.end.y - 6, 18, 6), Pal.STONE_DARK)
		"mast":
			img.fill_rect(Rect2i(cx - 5, inner.position.y, 10, inner.size.y), Pal.WOOD_DARK)
			img.fill_rect(Rect2i(cx - 6, inner.position.y + 2, 12, 9), Color8(70, 120, 120))
		"brazier":
			img.fill_rect(Rect2i(inner.position.x + 6, inner.end.y - 14, inner.size.x - 12, 12), Pal.STONE_DARK)
			img.fill_rect(Rect2i(inner.position.x + 9, inner.end.y - 20, inner.size.x - 18, 7), Pal.GOLD)
		"cargo", "well_stone":
			var col := Pal.WOOD if tile == "cargo" else Pal.STONE_DARK
			img.fill_rect(Rect2i(inner.position.x + 2, inner.position.y + 8, inner.size.x - 4, inner.size.y - 8), col)
			img.fill_rect(Rect2i(inner.position.x + 2, inner.position.y + 8, inner.size.x - 4, 3), col.darkened(0.3))


## 畫在真實地圖上時用的疊圖：只畫船板與障礙（漁網架、魚簍、燈柱、倒下的木樁），其他格透明。
static func paint_overlay(board: CombatBoard, cell: int, seed_value: int = 5) -> ImageTexture:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var img := Image.create(board.size.x * cell, board.size.y * cell, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in board.size.y:
		for x in board.size.x:
			var tile: String = board.tiles.get(Vector2i(x, y), "stone")
			var r := Rect2i(Vector2i(x, y) * cell, Vector2i(cell, cell))
			if tile == "deck":
				if not _blit_deck(img, r, rng):
					img.fill_rect(r, Pal.WOOD)
					for k in range(0, r.size.y, 8):
						img.fill_rect(Rect2i(r.position.x, r.position.y + k, r.size.x, 1), Pal.WOOD_DARK)
			elif tile in ["net_rack", "basket_pile", "lamp_post", "tether_post", "fallen_post"]:
				if not _blit_obstacle(img, r, tile, cell):
					_obstacle(img, r, tile)
	return ImageTexture.create_from_image(img)


## 船板有正式圖塊（assets/tiles/deck.png，一排 32×32 的變化格）就隨機挑一格放大貼上。
static func _blit_deck(img: Image, r: Rect2i, rng: RandomNumberGenerator) -> bool:
	var variants := Art.tile_variants("deck", r.size.x)
	if variants.is_empty():
		return false
	var one: Image = variants[rng.randi_range(0, variants.size() - 1)]
	img.blend_rect(one, Rect2i(Vector2i.ZERO, one.get_size()), r.position)
	return true


## 障礙物有正式圖（assets/sprites/props/battle_<名>.png，照每格 32 像素畫）就照格子大小放大，
## 底邊置中貼在那一格（高的燈柱會往上超出格子），底下先壓一層接地陰影。
static func _blit_obstacle(img: Image, r: Rect2i, tile: String, cell: int) -> bool:
	var tex := Art.prop_image("battle_" + tile)
	if tex == null:
		return false
	var src: Image = tex.get_image()
	if src == null:
		return false
	src = src.duplicate() as Image
	if src.is_compressed():
		src.decompress()
	src.convert(Image.FORMAT_RGBA8)
	var k := float(cell) / 32.0
	src.resize(maxi(1, roundi(src.get_width() * k)), maxi(1, roundi(src.get_height() * k)), Image.INTERPOLATE_NEAREST)
	img.fill_rect(Rect2i(r.position.x + 6, r.end.y - 7, r.size.x - 12, 4), Color(0.05, 0.04, 0.03, 0.3))
	var at := Vector2i(r.get_center().x - src.get_width() / 2, r.end.y - 2 - src.get_height())
	img.blend_rect(src, Rect2i(Vector2i.ZERO, src.get_size()), at)
	return true


static func _obstacle(img: Image, r: Rect2i, tile: String) -> void:
	var inner := r.grow(-6)
	img.fill_rect(Rect2i(r.position.x + 4, r.end.y - 8, r.size.x - 8, 5), Color(0.1, 0.08, 0.06, 0.3))
	match tile:
		"net_rack":
			img.fill_rect(Rect2i(inner.position.x, inner.position.y, 3, inner.size.y), Pal.WOOD_DARK)
			img.fill_rect(Rect2i(inner.end.x - 3, inner.position.y, 3, inner.size.y), Pal.WOOD_DARK)
			for k in range(inner.position.y + 4, inner.end.y, 5):
				img.fill_rect(Rect2i(inner.position.x + 3, k, inner.size.x - 6, 1), Pal.PAPER_DARK.darkened(0.2))
			for k in range(inner.position.x + 6, inner.end.x - 3, 5):
				img.fill_rect(Rect2i(k, inner.position.y + 2, 1, inner.size.y - 4), Pal.PAPER_DARK.darkened(0.2))
		"basket_pile":
			for k in 3:
				var b := Rect2i(inner.position.x + k * 10, inner.position.y + 10 - (k % 2) * 8, 14, 16)
				img.fill_rect(b, Pal.WOOD.lightened(0.15))
				img.fill_rect(Rect2i(b.position.x, b.position.y, b.size.x, 2), Pal.WOOD_DARK)
		"lamp_post", "tether_post":
			img.fill_rect(Rect2i(r.get_center().x - 3, inner.position.y, 6, inner.size.y), Pal.WOOD_DARK)
			if tile == "lamp_post":
				img.fill_rect(Rect2i(r.get_center().x - 6, inner.position.y, 12, 10), Pal.CINNABAR)
				img.fill_rect(Rect2i(r.get_center().x - 4, inner.position.y + 2, 8, 6), Pal.GOLD)
		"fallen_post":
			img.fill_rect(Rect2i(inner.position.x, r.get_center().y - 4, inner.size.x, 8), Pal.WOOD_DARK)
			img.fill_rect(Rect2i(inner.position.x, r.get_center().y - 4, inner.size.x, 2), Pal.WOOD)
