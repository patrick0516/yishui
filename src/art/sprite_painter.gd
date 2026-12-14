extends RefCounted
## 用程式畫的角色小圖（16×24），在正式美術或素材包到位前先頂著（ADR 0008）。
## 每種外觀 × 面向 × 走路影格各畫一次就快取起來。

const Pal := preload("res://src/art/palette.gd")
const SIZE := Vector2i(16, 24)

## 每個角色的外觀：袍子顏色、腰帶、帽子種類（none / straw / official / topknot / bun）。
const LOOKS := {
	"hero": {"robe": Color8(230, 224, 210), "sash": Pal.INK, "hat": "bun"},
	"old_fisher": {"robe": Color8(140, 120, 90), "sash": Pal.WOOD_DARK, "hat": "straw"},
	"lookout": {"robe": Color8(90, 120, 140), "sash": Pal.INK, "hat": "bun"},
	"stranger": {"robe": Color8(70, 62, 78), "sash": Pal.INK, "hat": "straw_dark"},
	"xiaoqi": {"robe": Pal.CINNABAR, "sash": Pal.GOLD, "hat": "official"},
	"xiaowei": {"robe": Color8(120, 60, 48), "sash": Pal.INK, "hat": "official"},
	"wokou_a": {"robe": Color8(96, 104, 112), "sash": Pal.CINNABAR, "hat": "topknot"},
	"wokou_b": {"robe": Color8(110, 92, 80), "sash": Pal.CINNABAR, "hat": "topknot"},
	"fisher_wife": {"robe": Color8(170, 110, 100), "sash": Pal.INK, "hat": "bun"},
}

static var _cache: Dictionary = {}


## facing 是 Vector2i.DOWN / UP / LEFT / RIGHT；frame 0 站著，1、2 是走路的兩步。
static func person(look_id: String, facing: Vector2i, frame: int) -> ImageTexture:
	var key := "%s|%s|%d" % [look_id, facing, frame]
	if _cache.has(key):
		return _cache[key]
	var look: Dictionary = LOOKS.get(look_id, LOOKS["hero"])
	var img := Image.create(SIZE.x, SIZE.y, false, Image.FORMAT_RGBA8)
	var robe: Color = look["robe"]
	var robe_dark := robe.darkened(0.25)
	# 腳（走路時左右交替）
	var left_y := 21 - (1 if frame == 1 else 0)
	var right_y := 21 - (1 if frame == 2 else 0)
	_fill(img, 4, left_y, 3, 2, Pal.INK)
	_fill(img, 9, right_y, 3, 2, Pal.INK)
	# 袍子：上窄下寬
	_fill(img, 4, 9, 8, 6, robe)
	_fill(img, 3, 15, 10, 6, robe)
	_fill(img, 3, 20, 10, 1, robe_dark)
	if facing == Vector2i.LEFT or facing == Vector2i.RIGHT:
		_fill(img, 7 if facing == Vector2i.LEFT else 8, 9, 1, 12, robe_dark)  # 衣襟
	elif facing == Vector2i.DOWN:
		for i in 5:
			img.set_pixel(6 + i, 9 + i, robe_dark)  # 交領
	_fill(img, 4, 14, 8, 2, look["sash"])
	# 手臂（走路時前後擺）
	var swing := 0 if frame == 0 else (1 if frame == 1 else -1)
	_fill(img, 2, 10 + swing, 2, 5, robe_dark)
	_fill(img, 12, 10 - swing, 2, 5, robe_dark)
	_fill(img, 2, 15 + swing, 2, 1, Pal.SKIN)
	_fill(img, 12, 15 - swing, 2, 1, Pal.SKIN)
	# 頭
	_fill(img, 4, 2, 8, 7, Pal.SKIN)
	_fill(img, 4, 1, 8, 3, Pal.HAIR)
	if facing == Vector2i.UP:
		_fill(img, 4, 1, 8, 7, Pal.HAIR)
	elif facing == Vector2i.DOWN:
		img.set_pixel(6, 5, Pal.INK)
		img.set_pixel(9, 5, Pal.INK)
	elif facing == Vector2i.LEFT:
		_fill(img, 9, 2, 3, 5, Pal.HAIR)
		img.set_pixel(5, 5, Pal.INK)
	else:
		_fill(img, 4, 2, 3, 5, Pal.HAIR)
		img.set_pixel(10, 5, Pal.INK)
	_paint_hat(img, look["hat"])
	var tex := ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


static func cat(facing: Vector2i, frame: int) -> ImageTexture:
	var key := "cat|%s|%d" % [facing, frame]
	if _cache.has(key):
		return _cache[key]
	var img := Image.create(16, 16, false, Image.FORMAT_RGBA8)
	var fur := Color8(208, 136, 62)
	var dark := fur.darkened(0.3)
	var flip := facing == Vector2i.LEFT
	var body := Image.create(16, 16, false, Image.FORMAT_RGBA8)
	_fill(body, 3, 9, 9, 4, fur)
	_fill(body, 4, 10, 2, 1, dark)
	_fill(body, 8, 10, 2, 1, dark)
	_fill(body, 10, 6, 5, 5, fur)
	body.set_pixel(10, 5, fur)
	body.set_pixel(14, 5, fur)
	body.set_pixel(13, 8, Pal.INK)
	_fill(body, 3 + (1 if frame == 1 else 0), 13, 1, 2, dark)
	_fill(body, 10 - (1 if frame == 1 else 0), 13, 1, 2, dark)
	_fill(body, 1, 7, 2, 1, fur)
	_fill(body, 0, 5, 1, 2, fur)
	if flip:
		body.flip_x()
	img.blit_rect(body, Rect2i(0, 0, 16, 16), Vector2i.ZERO)
	var tex := ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


## 對話框用的半身頭像（32×32，畫面上放大兩倍）。說旁白或沒有外觀的說話者回傳 null。
static func face(look_id: String) -> ImageTexture:
	if look_id == "cat":
		return _cat_face()
	if not LOOKS.has(look_id):
		return null
	var key := "face|" + look_id
	if _cache.has(key):
		return _cache[key]
	var look: Dictionary = LOOKS[look_id]
	var robe: Color = look["robe"]
	var img := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	# 肩膀與交領
	_fill(img, 4, 24, 24, 8, robe)
	_fill(img, 2, 27, 28, 5, robe)
	for i in 6:
		img.set_pixel(13 + i, 24 + i, robe.darkened(0.3))
		img.set_pixel(18 - i, 24 + i, robe.darkened(0.3))
	_fill(img, 4, 30, 24, 2, look["sash"])
	# 脖子與臉
	_fill(img, 13, 21, 6, 4, Pal.SKIN.darkened(0.12))
	_fill(img, 9, 9, 14, 13, Pal.SKIN)
	_fill(img, 10, 22, 12, 1, Pal.SKIN.darkened(0.12))
	_fill(img, 8, 12, 1, 5, Pal.SKIN.darkened(0.1))
	_fill(img, 23, 12, 1, 5, Pal.SKIN.darkened(0.1))
	# 頭髮
	_fill(img, 9, 6, 14, 4, Pal.HAIR)
	_fill(img, 8, 8, 2, 6, Pal.HAIR)
	_fill(img, 22, 8, 2, 6, Pal.HAIR)
	# 眉眼口
	_fill(img, 11, 13, 4, 1, Pal.INK)
	_fill(img, 17, 13, 4, 1, Pal.INK)
	_fill(img, 12, 15, 2, 2, Pal.INK)
	_fill(img, 18, 15, 2, 2, Pal.INK)
	_fill(img, 15, 18, 2, 1, Pal.SKIN.darkened(0.25))
	_fill(img, 14, 20, 4, 1, Color8(150, 90, 80))
	match look["hat"]:
		"straw", "straw_dark":
			var c := Color8(176, 150, 96) if look["hat"] == "straw" else Color8(92, 80, 60)
			_fill(img, 2, 8, 28, 2, c)
			_fill(img, 6, 6, 20, 2, c)
			_fill(img, 10, 3, 12, 3, c)
			_fill(img, 14, 1, 4, 2, c.darkened(0.3))
			_fill(img, 2, 10, 28, 1, c.darkened(0.4))
			if look["hat"] == "straw_dark":
				_fill(img, 9, 11, 14, 4, c.darkened(0.5))  # 斗笠壓得很低，看不見眼睛
		"official":
			_fill(img, 8, 2, 16, 6, Pal.INK)
			_fill(img, 3, 4, 5, 2, Pal.INK)
			_fill(img, 24, 4, 5, 2, Pal.INK)
			_fill(img, 8, 7, 16, 1, Pal.GOLD)
		"topknot":
			_fill(img, 14, 1, 4, 5, Pal.HAIR)
			_fill(img, 9, 6, 14, 3, Pal.SKIN.darkened(0.05))
		"bun":
			_fill(img, 12, 1, 8, 5, Pal.HAIR)
			_fill(img, 15, 2, 2, 1, Pal.WOOD)
	var tex := ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


static func _cat_face() -> ImageTexture:
	if _cache.has("face|cat"):
		return _cache["face|cat"]
	var fur := Color8(208, 136, 62)
	var img := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	_fill(img, 6, 10, 20, 16, fur)
	_fill(img, 4, 14, 24, 10, fur)
	_fill(img, 6, 4, 5, 7, fur)
	_fill(img, 21, 4, 5, 7, fur)
	_fill(img, 8, 6, 2, 4, Color8(230, 160, 150))
	_fill(img, 22, 6, 2, 4, Color8(230, 160, 150))
	_fill(img, 10, 15, 3, 3, Pal.INK)
	_fill(img, 19, 15, 3, 3, Pal.INK)
	_fill(img, 15, 19, 2, 1, Color8(200, 110, 110))
	_fill(img, 10, 20, 12, 5, Color8(240, 220, 190))
	_fill(img, 14, 10, 4, 1, fur.darkened(0.3))
	_fill(img, 13, 12, 6, 1, fur.darkened(0.3))
	_fill(img, 0, 19, 6, 1, Pal.INK)
	_fill(img, 26, 19, 6, 1, Pal.INK)
	_fill(img, 6, 26, 20, 6, fur.darkened(0.1))
	var tex := ImageTexture.create_from_image(img)
	_cache["face|cat"] = tex
	return tex


static func _paint_hat(img: Image, hat: String) -> void:
	match hat:
		"straw", "straw_dark":
			var c := Color8(176, 150, 96) if hat == "straw" else Color8(92, 80, 60)
			_fill(img, 1, 3, 14, 1, c)
			_fill(img, 3, 2, 10, 1, c)
			_fill(img, 5, 1, 6, 1, c)
			_fill(img, 7, 0, 2, 1, c.darkened(0.3))
			_fill(img, 1, 4, 14, 1, c.darkened(0.35))
		"official":
			_fill(img, 3, 0, 10, 3, Pal.INK)
			_fill(img, 1, 1, 2, 1, Pal.INK)
			_fill(img, 13, 1, 2, 1, Pal.INK)
		"topknot":
			_fill(img, 7, 0, 2, 2, Pal.HAIR)
			_fill(img, 5, 2, 6, 1, Color8(232, 196, 160))
		"bun":
			_fill(img, 6, 0, 4, 2, Pal.HAIR)


static func _fill(img: Image, x: int, y: int, w: int, h: int, c: Color) -> void:
	img.fill_rect(Rect2i(x, y, w, h), c)
