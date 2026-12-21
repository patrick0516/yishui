extends RefCounted
## 把一個角色畫在畫面上（城鎮和戰鬥共用）。有側面動畫圖就播動畫、朝左時左右翻轉；
## 沒有就用四方向走路圖或佔位圖（ADR 0010、0014）。

const Art := preload("res://src/art/art_library.gd")


## rect：角色在畫面上的位置大小（Art.actor_rect 算的）。side：1 朝右、-1 朝左（側面圖用）。
## frame：四方向圖用的幀（0 站立，1 以後走路）。moving、time：側面動畫用。
## canvas_offset：呼叫的人已經用 draw_set_transform 加上的位移（例如戰鬥的畫面震動），畫完會還原成它。
## pose：特殊動作名（carry、attack、hit……），動畫圖裡有才播，沒有就照舊。
## pose_time：這個動作開始後過了幾秒（一次性的動作照它播、播完停在最後一格；-1 表示照 time 循環）。
## canvas_scale：呼叫的人已經用 draw_set_transform 縮放過（城鎮把舊的 64×96 人物縮成新比例），翻面時要保留；
## 不是 1 時圖改用平滑縮放（最近鄰縮小會整排掉像素，臉和衣紋會斷）。
static func draw(canvas: CanvasItem, actor_id: String, rect: Rect2, facing: Vector2i, side: int, frame: int,
		moving: bool, time: float, modulate: Color, canvas_offset := Vector2.ZERO, pose := "", pose_time := -1.0,
		canvas_scale := 1.0, rim := Color(0, 0, 0, 0)) -> void:
	if not Art.has_anim(actor_id):
		var still := Art.actor_frame(actor_id, facing, frame)
		_rim(canvas, still, rect, rim, Vector2(-1, -1) / canvas_scale)
		_put(canvas, still, rect, modulate, canvas_scale)
		return
	var texture := Art.anim_frame(actor_id, moving, time, pose, facing, pose_time)
	var info := Art.anim_info(actor_id)
	var anim := Art.anim_name(info, moving, pose, facing)
	var place := Art.anim_place(info, anim, rect)   # 有自己格子大小的動作（躺平倒地）腳底對齊、往兩邊伸
	if side >= 0 or Art.anim_is_frontal(anim):
		_rim(canvas, texture, place, rim, Vector2(-1, -1) / canvas_scale)
		_put(canvas, texture, place, modulate, canvas_scale)
		return
	# 朝左：以腳底那條直線為軸左右翻
	canvas.draw_set_transform(canvas_offset + Vector2(2.0 * Art.anim_pivot_x(info, rect), 0.0) * canvas_scale, 0.0,
			Vector2(-canvas_scale, canvas_scale))
	_rim(canvas, texture, place, rim, Vector2(1, -1) / canvas_scale)   # 翻面了，往右一格在畫面上是往左
	_put(canvas, texture, place, modulate, canvas_scale)
	canvas.draw_set_transform(canvas_offset, 0.0, Vector2(canvas_scale, canvas_scale))


## 縮放時用平滑取樣：圖集裡的一格要拆成「整張圖包一層平滑濾鏡」再畫那一塊（CanvasTexture 不能包圖集格子）。
static func _put(canvas: CanvasItem, texture: Texture2D, place: Rect2, modulate: Color, canvas_scale: float) -> void:
	if is_equal_approx(canvas_scale, 1.0) or texture == null:
		canvas.draw_texture_rect(texture, place, false, modulate)
		return
	var source := texture
	var region := Rect2(Vector2.ZERO, texture.get_size())
	if texture is AtlasTexture:
		source = (texture as AtlasTexture).atlas
		region = (texture as AtlasTexture).region
	canvas.draw_texture_rect_region(_smooth(source), place, region, modulate)


## 受光邊（樣板第四節第 13 項）：光從左上來，人物左上緣多一道一像素的暖色邊。
## 做法是先在左上偏一像素畫一張同形狀的剪影，再把人物蓋上去，露出來的就是那道邊。
static func _rim(canvas: CanvasItem, texture: Texture2D, place: Rect2, rim: Color, offset: Vector2) -> void:
	if rim.a <= 0.0 or texture == null:
		return
	var source := texture
	var region := Rect2(Vector2.ZERO, texture.get_size())
	if texture is AtlasTexture:
		source = (texture as AtlasTexture).atlas
		region = (texture as AtlasTexture).region
	canvas.draw_texture_rect_region(_silhouette(source), Rect2(place.position + offset, place.size), region, rim)


static var _silhouettes: Dictionary = {}


static func _silhouette(texture: Texture2D) -> Texture2D:
	var key := texture.get_rid()
	if not _silhouettes.has(key):
		var src := texture.get_image()
		if src.is_compressed():
			src.decompress()
		src.convert(Image.FORMAT_RGBA8)
		var white := Image.create(src.get_width(), src.get_height(), false, Image.FORMAT_RGBA8)
		white.fill(Color.WHITE)
		var out := Image.create(src.get_width(), src.get_height(), false, Image.FORMAT_RGBA8)
		out.blit_rect_mask(white, src, Rect2i(Vector2i.ZERO, src.get_size()), Vector2i.ZERO)
		_silhouettes[key] = ImageTexture.create_from_image(out)
	return _silhouettes[key]


static var _smoothed: Dictionary = {}


static func _smooth(texture: Texture2D) -> Texture2D:
	var key := texture.get_rid()
	if not _smoothed.has(key):
		var wrapped := CanvasTexture.new()
		wrapped.diffuse_texture = texture
		wrapped.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		_smoothed[key] = wrapped
	return _smoothed[key]
