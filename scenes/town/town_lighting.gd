extends Node2D
## 漁港的光影與環境層（定案第 8 題「光影層先做」，ADR 0012）。只是表演，不影響任何規則。
## - 整體色調：CanvasModulate 把世界壓暗成傍晚。
## - 燈籠與窗戶：PointLight2D 打出暖光，燈籠光會輕輕閃；碼頭的燈籠在水面上有倒影。
## - 近景霧：Parallax2D 的捲動比地圖快，鏡頭一動就有前後層次。
## - 環境小動畫：海鳥飛過海面、燈籠旁飄起的火星。
## 預設值在 data/art/lighting.json，可以直接改數字調整。

const PRESETS_PATH := "res://data/art/lighting.json"
const LIGHT_TEXTURE_SIZE := 256
const FOG_SIZE := 512

var _lanterns: Array[PointLight2D] = []
var _reflections: Array[PointLight2D] = []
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


static func load_presets() -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PRESETS_PATH))
	return parsed if parsed is Dictionary else {}


## lanterns、windows 是世界座標；sea_top 是海岸線的 y；map_size 是地圖像素大小。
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
		var reflection := _add_light(glow, Vector2(p.x, sea_top + 26 * radius_scale))
		reflection.scale = Vector2(0.35, 1.0)
		_reflections.append(reflection)
	for p: Vector2 in windows:
		_windows.append(_add_light(glow, p))
	_add_fog()


## 室內不要近景霧。
func set_fog_visible(shown: bool) -> void:
	_fog.visible = shown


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
	queue_redraw()


func _update_sparks(delta: float) -> void:
	if float(_preset["lantern_energy"]) > 0.0 and _rng.randf() < delta * 2.5 and not _lanterns.is_empty():
		var from: Vector2 = _lanterns[_rng.randi_range(0, _lanterns.size() - 1)].position
		_sparks.append({"pos": from + Vector2(_rng.randf_range(-4, 4), 6), "life": 0.0, "drift": _rng.randf_range(-6, 6)})
	for spark: Dictionary in _sparks:
		spark["life"] += delta
		spark["pos"] += Vector2(spark["drift"] * delta, -14.0 * delta)
	_sparks = _sparks.filter(func(s: Dictionary) -> bool: return s["life"] < 1.6)


func _draw() -> void:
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


func _add_light(texture: Texture2D, pos: Vector2) -> PointLight2D:
	var light := PointLight2D.new()
	light.texture = texture
	light.position = pos
	light.blend_mode = Light2D.BLEND_MODE_ADD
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


static func _color(rgb: Array) -> Color:
	return Color(float(rgb[0]), float(rgb[1]), float(rgb[2]))
