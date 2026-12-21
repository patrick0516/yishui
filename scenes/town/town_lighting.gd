extends Node2D
## 漁港的光影與環境層（定案第 8 題「光影層先做」，ADR 0012）。只是表演，不影響任何規則。
## - 整體色調：CanvasModulate 把世界壓暗成傍晚。
## - 燈籠與窗戶：PointLight2D 打出暖光，燈籠光會輕輕閃；碼頭的燈籠在水面上有倒影。
## - 近景霧：Parallax2D 的捲動比地圖快，鏡頭一動就有前後層次。
## - 環境小動畫：海鳥飛過海面、燈籠旁飄起的火星。
## 預設值在 data/art/lighting.json，可以直接改數字調整。

const PRESETS_PATH := "res://data/art/lighting.json"
const POST_SHADER := preload("res://shaders/scene_post.gdshader")
const RenderSettings := preload("res://src/art/render_settings.gd")
## 光照遮罩：1 是地面和一般東西，2 是有法線貼圖、要吃太陽光的房子物件人（城鎮本體 light_mask = 3）。
const MASK_SUN := 2
const Screen := preload("res://src/core/screen.gd")
const FG_BRANCH := "res://assets/sprites/fg/fg_branch.png"
const FG_REED := "res://assets/sprites/fg/fg_reed.png"
const LIGHT_TEXTURE_SIZE := 256
const FOG_SIZE := 512

var _lanterns: Array[PointLight2D] = []
var _reflections: Array[PointLight2D] = []
var _fog_wanted := true
var _glint := 0.0
var _glint_color := Color(1.0, 0.86, 0.6)
var _windows: Array[PointLight2D] = []
var _modulate: CanvasModulate
var _fog: Sprite2D
var _preset: Dictionary = {}
var _time := 0.0
var _map_size := Vector2.ZERO
var _sea_top := 0.0
var _radius_scale := 1.0  # 光的半徑是照每格 32 像素調的，格子變大就跟著放大
var _sparks: Array = []  # 火星：{"pos", "life", "drift"}
var _rng := RandomNumberGenerator.new()
var _post_layer: CanvasLayer
var _post: ColorRect
var _fg_root: Control
var _fg_lag := Vector2.ZERO   # 前景跟鏡頭慢半拍，看起來比地面近（視差）
var _view := Rect2()
var _night := false
var _sun: DirectionalLight2D


static func load_presets() -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PRESETS_PATH))
	return parsed if parsed is Dictionary else {}


## lanterns、windows 是世界座標；sea_lanterns 是燈在海面上的倒影位置；sea_top 是海鳥飛過的 y；map_size 是地圖像素大小。
func setup(lanterns: Array, sea_lanterns: Array, windows: Array, map_size: Vector2, sea_top: float, radius_scale := 1.0) -> void:
	_rng.seed = 11
	_radius_scale = radius_scale
	_map_size = map_size
	_sea_top = sea_top
	_modulate = CanvasModulate.new()
	add_child(_modulate)
	var glow := _radial_texture()
	for p: Vector2 in lanterns:
		_lanterns.append(_add_light(glow, p))
	for p: Vector2 in sea_lanterns:
		var reflection := _add_light(glow, p)
		reflection.scale = Vector2(0.35, 1.0)
		_reflections.append(reflection)
	for p: Vector2 in windows:
		_windows.append(_add_light(glow, p))
	_add_fog()
	_add_post()
	_add_sun()


## 室內不要近景霧。
func set_fog_visible(shown: bool) -> void:
	_fog_wanted = shown
	_fog.visible = shown and RenderSettings.on("fog")
	_post_layer.visible = shown


## 長影子的參數（照時段）：{len, alpha, color}，給城鎮畫影子。
func shadow_params() -> Dictionary:
	return _preset.get("shadow", {"len": 0.0, "alpha": 0.0, "color": [0, 0, 0]})


func apply(preset_id: String) -> void:
	var presets := load_presets()
	_preset = presets.get(preset_id, presets.get("day", {}))
	if _preset.is_empty():
		return
	_modulate.color = _color(_preset["ambient"])
	for light in _lanterns + _reflections:
		light.color = _color(_preset["lantern_color"])
		light.texture_scale = float(_preset["lantern_radius"]) * _radius_scale * 2.0 / LIGHT_TEXTURE_SIZE
	for light in _windows:
		light.color = _color(_preset["window_color"])
		light.energy = float(_preset["window_energy"])
		light.texture_scale = float(_preset["window_radius"]) * _radius_scale * 2.0 / LIGHT_TEXTURE_SIZE
	_fog.modulate = Color(0.86, 0.88, 0.95, float(_preset["fog_alpha"]))
	var post: Dictionary = _preset.get("post", {})
	var mat := _post.material as ShaderMaterial
	mat.set_shader_parameter("sun", _vec3(post.get("sun", [1, 1, 1]), 1.0))
	mat.set_shader_parameter("fog_color", _vec3(post.get("fog", [226, 214, 172]), 255.0))
	mat.set_shader_parameter("fog_k", float(post.get("fog_k", 0.0)) if RenderSettings.on("fog") else 0.0)
	mat.set_shader_parameter("lo", _vec3(post.get("lo", [18, 28, 30]), 255.0))
	mat.set_shader_parameter("hi", _vec3(post.get("hi", [250, 242, 214]), 255.0))
	mat.set_shader_parameter("expo", float(post.get("exp", 1.0)))
	mat.set_shader_parameter("sat", float(post.get("sat", 1.0)))
	mat.set_shader_parameter("rays", float(post.get("rays", 0.0)) if RenderSettings.on("light_rays") else 0.0)
	mat.set_shader_parameter("crush", float(post.get("crush", 1.0)))
	mat.set_shader_parameter("bloom", float(post.get("bloom", 0.0)) if RenderSettings.on("bloom") else 0.0)
	mat.set_shader_parameter("tilt", 1.0 if RenderSettings.on("depth_of_field") else 0.0)
	mat.set_shader_parameter("aerial_k", float(post.get("aerial", 0.0)) if RenderSettings.on("aerial_perspective") else 0.0)
	mat.set_shader_parameter("aerial_color", _vec3(post.get("aerial_color", [196, 212, 222]), 255.0))
	var lut_path := "res://assets/lut/%s.png" % preset_id
	var use_lut := RenderSettings.on("lut") and ResourceLoader.exists(lut_path)
	mat.set_shader_parameter("use_lut", 1.0 if use_lut else 0.0)
	if use_lut:
		mat.set_shader_parameter("lut", load(lut_path))
	_fog.visible = _fog_wanted and RenderSettings.on("fog")
	_fg_root.visible = RenderSettings.on("foreground")
	_glint = float(_preset.get("sun", {}).get("glint", 0.0)) if RenderSettings.on("sun_glint") else 0.0
	_glint_color = _color(_preset.get("sun", {}).get("glint_color", [1.0, 0.86, 0.6]))
	_night = preset_id == "night"
	if _sun != null:
		var sun: Dictionary = _preset.get("sun", {})
		_sun.color = _color(sun.get("color", [1, 1, 1]))
		_sun.energy = float(sun.get("energy", 0.0))
		_sun.height = float(sun.get("height", 0.5))
		_sun.visible = _sun.energy > 0.0


func _process(delta: float) -> void:
	_time += delta
	if _preset.is_empty():
		return
	var energy := float(_preset["lantern_energy"])
	for i in _lanterns.size():
		var flicker := 0.9 + 0.07 * sin(_time * 7.0 + i * 1.7) + 0.03 * sin(_time * 17.0 + i)
		_lanterns[i].energy = energy * flicker
	for i in _reflections.size():
		_reflections[i].energy = energy * 0.45 * (0.8 + 0.2 * sin(_time * 2.3 + i))
	_update_sparks(delta)
	_update_post(delta)
	queue_redraw()


func _update_sparks(delta: float) -> void:
	if float(_preset["lantern_energy"]) > 0.0 and _rng.randf() < delta * 2.5 and not _lanterns.is_empty():
		var from: Vector2 = _lanterns[_rng.randi_range(0, _lanterns.size() - 1)].position
		_sparks.append({"pos": from + Vector2(_rng.randf_range(-4, 4), 6), "life": 0.0, "drift": _rng.randf_range(-6, 6)})
	for spark: Dictionary in _sparks:
		spark["life"] += delta
		spark["pos"] += Vector2(spark["drift"] * delta, -14.0 * delta)
	_sparks = _sparks.filter(func(s: Dictionary) -> bool: return s["life"] < 1.6)


## 鏡頭看到的世界範圍，給後製（薄霧跟著地面走）、前景視差、光塵用。
func _update_post(delta: float) -> void:
	var inv := get_viewport().get_canvas_transform().affine_inverse()
	var top_left := inv * Vector2.ZERO
	_view = Rect2(top_left, inv.basis_xform(Vector2(Screen.SIZE)))
	(_post.material as ShaderMaterial).set_shader_parameter("anim_time", _time)
	(_post.material as ShaderMaterial).set_shader_parameter("world_offset", top_left)
	if _fg_lag == Vector2.ZERO:
		_fg_lag = top_left
	_fg_lag = _fg_lag.lerp(top_left, clampf(delta * 1.5, 0.0, 1.0))
	_fg_root.position = ((_fg_lag - top_left) * 0.5).clamp(Vector2(-24, -16), Vector2(24, 16)).round()


## 後製和前景：一層在世界之上、狀態列之下的 CanvasLayer。前景樹枝和芒草先畫，後製再把整個畫面調色、上霧、加光束。
func _add_post() -> void:
	_post_layer = CanvasLayer.new()
	_post_layer.layer = 2
	add_child(_post_layer)
	_fg_root = Control.new()
	_fg_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_post_layer.add_child(_fg_root)
	var shade := Color(0.42, 0.42, 0.36, 0.95)
	if ResourceLoader.exists(FG_BRANCH):
		var branch := TextureRect.new()
		branch.texture = load(FG_BRANCH)
		branch.position = Vector2(-70, -34)
		branch.modulate = shade
		branch.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_fg_root.add_child(branch)
	if ResourceLoader.exists(FG_REED):
		var reed := TextureRect.new()
		reed.texture = load(FG_REED)
		reed.position = Vector2(0, Screen.SIZE.y - 150 + 30)   # 下緣多推 30 像素，只露出穗子，不擋人腳
		reed.modulate = Color(shade, 0.93)
		reed.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_fg_root.add_child(reed)
	_post = ColorRect.new()
	_post.position = Vector2.ZERO
	_post.size = Screen.SIZE
	_post.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = POST_SHADER
	mat.set_shader_parameter("screen_px", Screen.SIZE)
	_post.material = mat
	_post_layer.add_child(_post)


## 水面反光帶（黃昏太陽在左上，海面上一道金色碎光）：強度、顏色，給地面 shader。
func glint() -> Dictionary:
	return {"k": _glint, "color": _glint_color}


func _draw() -> void:
	if not RenderSettings.on("particles"):
		return
	# 光塵（白天、黃昏、清晨）或螢火蟲（夜裡）：在鏡頭看得到的範圍裡慢慢飄
	if _view.size != Vector2.ZERO:
		var count := 60 if not _night else 24
		for i in count:
			var seed_x := fposmod(i * 97.13, 1.0)
			var seed_y := fposmod(i * 57.71 + 0.3, 1.0)
			var drift := Vector2(sin(_time * 0.3 + i) * 10.0 + _time * 3.0, cos(_time * 0.23 + i * 1.3) * 8.0 - _time * 1.5)
			var p := _view.position + Vector2(fposmod(seed_x * _view.size.x + drift.x, _view.size.x), fposmod(seed_y * _view.size.y + drift.y, _view.size.y))
			var twinkle := 0.5 + 0.5 * sin(_time * (1.3 + fposmod(i * 0.37, 1.0)) + i)
			var col := Color(1.0, 0.9, 0.6, 0.22 + 0.4 * twinkle) if not _night else Color(0.75, 1.0, 0.5, 0.25 + 0.65 * twinkle)
			draw_rect(Rect2(p.round(), Vector2.ONE), col)
			draw_rect(Rect2(p.round() - Vector2.ONE, Vector2(3, 3)), Color(col, col.a * 0.25))
		# 落葉：往右下飄，每秒約 12 像素
		if not _night:
			for i in 14:
				var sx := fposmod(i * 0.6180339 + 0.11, 1.0)
				var sy := fposmod(i * 0.414 + 0.5, 1.0)
				var p := _view.position + Vector2(fposmod(sx * _view.size.x + _time * 12.0 + sin(_time + i) * 6.0, _view.size.x), fposmod(sy * _view.size.y + _time * 9.0, _view.size.y))
				var leaf_col: Color = [Color8(214, 190, 96), Color8(150, 160, 74), Color8(196, 140, 66)][i % 3]
				var flip := int(_time * 2.0 + i) % 2 == 0
				draw_rect(Rect2(p.round() + Vector2(0 if flip else 1, 0), Vector2(2, 1)), leaf_col)
				draw_rect(Rect2(p.round() + Vector2(1 if flip else 0, 1), Vector2(2, 1)), leaf_col)

	# 燈籠旁飄起的火星
	for spark: Dictionary in _sparks:
		var a := clampf(1.0 - spark["life"] / 1.6, 0.0, 1.0)
		draw_rect(Rect2(spark["pos"].round(), Vector2(2, 2)), Color(1.0, 0.75, 0.4, a))
	# 海鳥：三隻一群，從右往左飛過海面，翅膀一上一下
	for i in 3:
		var x := _map_size.x + 80.0 - fposmod(_time * 46.0 + i * 37.0, _map_size.x + 260.0)
		var y := _sea_top + 60.0 + i * 18.0 + sin(_time * 1.5 + i) * 6.0
		var flap := 4.0 if int(_time * 6.0 + i) % 2 == 0 else -1.0
		var body := Vector2(x + i * 22.0, y)
		var ink := Color(0.16, 0.15, 0.18, 0.85)
		draw_line(body, body + Vector2(-7, -flap), ink, 2.0)
		draw_line(body, body + Vector2(7, -flap), ink, 2.0)


## 太陽（樣板第四節：光永遠從左上來）：DirectionalLight2D 加法線貼圖，房子、大榕樹、擺件的左上面亮、右下面暗。
## 只照遮罩 2（城鎮本體畫的房子物件人），不照地面（地面整片加亮只會變灰）。顏色、強度、高度照時段（lighting.json 的 sun）。
func _add_sun() -> void:
	if not RenderSettings.on("sun_light"):
		return
	_sun = DirectionalLight2D.new()
	_sun.rotation_degrees = -45.0   # 光往右下照
	_sun.blend_mode = Light2D.BLEND_MODE_ADD
	_sun.range_item_cull_mask = MASK_SUN
	_sun.max_distance = 100000.0
	add_child(_sun)


func _add_light(texture: Texture2D, pos: Vector2) -> PointLight2D:
	var light := PointLight2D.new()
	light.texture = texture
	light.position = pos
	light.blend_mode = Light2D.BLEND_MODE_ADD
	light.height = 24.0   # 燈籠離地一點高，法線貼圖朝燈的那一面才會被照亮
	light.range_item_cull_mask = 1 | (MASK_SUN if RenderSettings.on("point_light_shading") else 0)
	add_child(light)
	return light


func _add_fog() -> void:
	var parallax := Parallax2D.new()
	parallax.scroll_scale = Vector2(1.3, 1.3)
	parallax.repeat_size = Vector2(FOG_SIZE, FOG_SIZE)
	parallax.repeat_times = 4
	parallax.autoscroll = Vector2(9, 3)
	add_child(parallax)
	var noise := FastNoiseLite.new()
	noise.seed = 5
	noise.frequency = 0.006
	noise.fractal_octaves = 3
	var texture := NoiseTexture2D.new()
	texture.width = FOG_SIZE
	texture.height = FOG_SIZE
	texture.seamless = true
	texture.noise = noise
	var ramp := Gradient.new()
	ramp.set_color(0, Color(1, 1, 1, 0))
	ramp.set_color(1, Color(1, 1, 1, 1))
	texture.color_ramp = ramp
	_fog = Sprite2D.new()
	_fog.texture = texture
	_fog.centered = false
	parallax.add_child(_fog)


func _radial_texture() -> GradientTexture2D:
	var gradient := Gradient.new()
	gradient.set_color(0, Color(1, 1, 1, 1))
	gradient.set_color(1, Color(1, 1, 1, 0))
	gradient.add_point(0.45, Color(1, 1, 1, 0.45))
	var texture := GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = LIGHT_TEXTURE_SIZE
	texture.height = LIGHT_TEXTURE_SIZE
	return texture


static func _vec3(values: Array, scale: float) -> Vector3:
	return Vector3(float(values[0]), float(values[1]), float(values[2])) / scale


static func _color(rgb: Array) -> Color:
	return Color(float(rgb[0]), float(rgb[1]), float(rgb[2]))
