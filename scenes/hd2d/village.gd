extends Node3D
## HD-2D 原型：白沙澳村中心（docs/design/12 HD-2D 原型評估.md）。
## 3D 地形＋程式灰模房子＋像素紙片（人物、樹、擺件），斜俯視窄角鏡頭＋景深＝移軸感，真實光影、體積霧、燈籠點光源、調色表。
## 地面、房子占地、擺件位置都直接讀白沙澳 2D 地圖（data/maps/harbor.json），兩版位置一致，方便對照。
##
## 命令列（Godot 的 -- 後面）：
##   preset=dusk|dawn|night   時段（data/art/hd2d.json）
##   shot=<資料夾>             依序拍 SHOTS 裡的鏡頭存 PNG 後結束
##   tour=1                    自動走一圈（錄影用，配 --write-movie）
##   fps=1                     每秒在終端機印一次 FPS

const Area := preload("res://src/town/area_data.gd")
const GroundField := preload("res://src/art/ground_field.gd")
const Actor3D := preload("res://src/hd2d/actor3d.gd")
const HouseBuilder := preload("res://src/hd2d/house_builder.gd")
const GROUND_SHADER := preload("res://shaders/hd2d_ground.gdshader")
const LIGHTING := "res://data/art/hd2d.json"
const PROPS := "res://assets/sprites/props/"
const ACTORS := "res://assets/hd2d/actors/"

## 鏡頭：俯角 38 度、垂直視角 20 度（窄角，透視感弱，像移軸模型）。
## 距離算成「焦點那一層 1 單位 = 畫面 64 像素（1080p）」，像素紙片的一個像素正好是畫面上 2×2 像素。
const PITCH := 38.0
const FOV := 20.0
const UNIT_PX := 64.0
const SPEED := 5.2  # 格／秒（2D 版約 6，3D 看起來比較快，略慢一點）
const RADIUS := 0.28

const NPCS := [
	{"id": "fisher_wife", "pos": Vector2(24.5, 19.4), "face": "down"},
	{"id": "old_fisher", "pos": Vector2(31.0, 15.6), "face": "down"},
	{"id": "lookout", "pos": Vector2(33.4, 18.9), "face": "side", "left": true},
]

## 截圖鏡頭：名字、焦點（格）、主角站位、主角面向
const SHOTS := [
	{"name": "01_村中心", "focus": Vector2(27.5, 16.2), "hero": Vector2(27.6, 18.4), "face": Vector2(0, 1)},
	{"name": "02_雜貨鋪", "focus": Vector2(19.0, 16.5), "hero": Vector2(18.6, 17.8), "face": Vector2(-1, 0)},
	{"name": "03_陳家", "focus": Vector2(36.0, 16.0), "hero": Vector2(37.2, 16.4), "face": Vector2(0, -1)},
	{"name": "04_榕樹下近景", "focus": Vector2(28.5, 16.6), "hero": Vector2(27.2, 16.6), "face": Vector2(1, 0), "dist": 0.7},
	{"name": "05_對話", "focus": Vector2(25.5, 18.0), "hero": Vector2(25.9, 19.5), "face": Vector2(-1, 0), "talk": true},
]

var preset_id := "dusk"
var _area: Dictionary
var _map
var _hero: Actor3D
var _npcs := {}  # id -> Actor3D
var _hero_pos := Vector2(27.6, 18.0)
var _cam: Camera3D
var _cam_focus := Vector2(27.6, 16.4)
var _cam_dist_scale := 1.0
var _sun: DirectionalLight3D
var _env: Environment
var _lanterns: Array[OmniLight3D] = []
var _ground_mat: ShaderMaterial
var _sway: Array = []  # [Sprite3D, base_rot, amp, period]
var _time := 0.0
var _args := {}
var _tour_t := -1.0
var _fps_t := 0.0
@onready var _dialogue = $DialogueBox


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		var kv := a.split("=", true, 1)
		_args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	preset_id = _args.get("preset", "dusk")
	# 3D 用視窗解析度畫（1080p），介面照 960×540 放大兩倍；離開這個場景時還原
	get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	GameState.set_flag("woke_up", true)
	_area = Area.load_area("harbor")
	_map = Area.build_map(_area)
	_build_ground()
	_build_houses()
	_build_props()
	_build_trees()
	_build_actors()
	_build_camera()
	_apply_preset(preset_id)
	_dialogue.finished.connect(func(_b: String) -> void: pass)
	if _args.has("tour"):
		_tour_t = 0.0
	if _args.has("shot"):
		_run_shots.call_deferred(_args["shot"])


func _exit_tree() -> void:
	get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT


# ---------- 地面 ----------

func _build_ground() -> void:
	var size := Area.size_of(_area)
	var field := ImageTexture.create_from_image(GroundField.build(_area))
	_ground_mat = ShaderMaterial.new()
	_ground_mat.shader = GROUND_SHADER
	_ground_mat.set_shader_parameter("field_near", field)
	_ground_mat.set_shader_parameter("field_lin", field)
	_ground_mat.set_shader_parameter("map_px", Vector2(size) * 32.0)
	_ground_mat.set_shader_parameter("cell", 32.0)
	var plane := PlaneMesh.new()
	var extra := Vector2(40, 30)
	plane.size = Vector2(size) + extra * 2.0
	plane.subdivide_width = 8
	plane.subdivide_depth = 8
	var mi := MeshInstance3D.new()
	mi.mesh = plane
	mi.position = Vector3(size.x / 2.0, 0.0, size.y / 2.0)
	mi.material_override = _ground_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


# ---------- 房子 ----------

func _build_houses() -> void:
	for b: Dictionary in _area.get("buildings", []):
		if not ResourceLoader.exists("res://assets/sprites/buildings/%s_wall.png" % b["id"]):
			continue
		add_child(HouseBuilder.build(b["id"], b["rect"]))


# ---------- 擺件、大榕樹（像素紙片） ----------

func _card(tex: Texture2D, pos: Vector3, shadow := true) -> Sprite3D:
	var s := Sprite3D.new()
	s.texture = tex
	s.pixel_size = 1.0 / 32.0
	s.centered = true
	s.offset = Vector2(0.0, tex.get_height() / 2.0)
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	s.shaded = true
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.scale = Vector3(1.0, 1.0 / cos(deg_to_rad(PITCH)), 1.0)
	s.position = pos
	add_child(s)
	return s


func _build_props() -> void:
	for o: Dictionary in _area.get("objects", []):
		if o.get("hidden", false) or o.has("when") or o.get("behind", false):
			continue
		var art: String = o.get("art", o["id"])
		var path := PROPS + art + ".png"
		if not ResourceLoader.exists(path):
			continue
		var cells: Array = o["cells"]
		var c0: Array = cells[0]
		var c1: Array = cells[cells.size() - 1]
		var off: Array = o.get("offset", [0, 0])
		var x := (float(c0[0]) + float(c1[0])) / 2.0 + 0.5 + float(off[0]) / 32.0
		var z := float(c1[1]) + 1.0 + float(off[1]) / 32.0
		var lift := float(o.get("lift", 0)) / 32.0
		# 2D 的 lift 是畫面上往上抬；3D 裡是往上（樹上的布條、燈籠掛在樹冠下）。
		# 樹上的東西放到樹幹前面一點，免得被樹冠紙片吃掉。
		var hung := lift > 0.0
		var pos := Vector3(x, lift * cos(deg_to_rad(PITCH)) * 1.0, z + (0.35 if hung else 0.0))
		if art == "banyan_roots":
			pos.z += 0.05
		var s := _card(load(path), pos, not hung)
		if o.has("sway"):
			var sw: Dictionary = o["sway"]
			_sway.append([s, float(sw.get("amp", 2)) * 0.004, float(sw.get("period", 3.0))])
		if art == "v_lantern":
			var l := OmniLight3D.new()
			l.position = pos + Vector3(0, 0.5, 0.2)
			l.shadow_enabled = false
			add_child(l)
			_lanterns.append(l)
			s.modulate = Color(1.4, 1.2, 1.0)


## 地圖上的 T 是樹；北邊地圖外再補一片樹林，讓畫面上緣有景深。
func _build_trees() -> void:
	var tex: Texture2D = load(PROPS + "tree.png")
	var rows: Array = _area["rows"]
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261222
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			if row[x] == "T":
				var t := _card(tex, Vector3(x + 0.5, 0.0, y + 0.9))
				var k := rng.randf_range(1.1, 1.5)
				t.scale *= k
	# 北邊樹林：地圖第 0–7 列的草地撒稀一點，地圖外撒密一點
	for i in 260:
		var x := rng.randf_range(-12.0, 76.0)
		var z := rng.randf_range(-14.0, 7.5)
		if z > 0.0:
			var cell := Vector2i(int(x), int(z))
			if x < 0 or x >= rows[0].length() or z >= rows.size():
				continue
			var ch: String = rows[cell.y][cell.x]
			if ch != "\"" or rng.randf() > 0.45:
				continue
			if absf(x - 29.0) < 2.5:
				continue  # 後山小徑留空
		var t := _card(tex, Vector3(x, 0.0, z))
		var k := rng.randf_range(1.2, 2.3) * (1.0 + maxf(0.0, -z) * 0.04)
		t.scale *= k
		t.flip_h = rng.randf() < 0.5
		t.modulate = Color(1, 1, 1).darkened(rng.randf_range(0.0, 0.12))


# ---------- 人物 ----------

func _make_actor(id: String) -> Actor3D:
	var a := Actor3D.new()
	a.setup(ACTORS + id + ".png", ACTORS + id + ".json", PITCH)
	add_child(a)
	return a


func _build_actors() -> void:
	_hero = _make_actor("hero")
	for n: Dictionary in NPCS:
		var a := _make_actor(n["id"])
		var p: Vector2 = n["pos"]
		a.position = Vector3(p.x, 0.0, p.y)
		a.facing = n["face"]
		a.face_left = n.get("left", false)
		_npcs[n["id"]] = a
	_place_hero(_hero_pos)


func _place_hero(p: Vector2) -> void:
	_hero_pos = p
	_hero.position = Vector3(p.x, 0.0, p.y)


func _can_stand(p: Vector2) -> bool:
	for d: Vector2 in [Vector2(-RADIUS, 0), Vector2(RADIUS, 0), Vector2(0, -RADIUS * 0.6), Vector2(0, RADIUS * 0.4)]:
		var q := p + d
		if _map.is_blocked(Vector2i(floori(q.x), floori(q.y))):
			return false
	for id: String in _npcs:
		var a: Node3D = _npcs[id]
		if Vector2(a.position.x, a.position.z).distance_to(p) < 0.62:
			return false
	return true


func _move_hero(dir: Vector2, delta: float) -> void:
	_hero.set_motion(dir)
	if dir == Vector2.ZERO:
		return
	var step := dir.normalized() * SPEED * delta
	var p := _hero_pos
	# 分軸走，貼著牆可以滑
	if _can_stand(p + Vector2(step.x, 0)):
		p.x += step.x
	if _can_stand(p + Vector2(0, step.y)):
		p.y += step.y
	_place_hero(p)


func _talk() -> void:
	var face := Vector2(-1 if _hero.face_left else 1, 0) if _hero.facing == "side" else (Vector2(0, 1) if _hero.facing == "down" else Vector2(0, -1))
	var best := ""
	var best_d := 1.8
	for id: String in _npcs:
		var a: Node3D = _npcs[id]
		var to := Vector2(a.position.x, a.position.z) - _hero_pos
		var d := to.length()
		if d < best_d and to.normalized().dot(face) > 0.3:
			best = id
			best_d = d
	if best.is_empty():
		return
	var npc: Actor3D = _npcs[best]
	npc.face_toward(_hero_pos - Vector2(npc.position.x, npc.position.z))
	var event := Story.find_event("talk", best)
	if event.is_empty():
		event = {"id": "hd2d_hello", "steps": [{"say": best, "text": "……"}, {"end": true}]}
	_dialogue.play(event)


func _unhandled_input(event: InputEvent) -> void:
	if _dialogue.is_playing():
		return
	if event.is_action_pressed("ui_accept"):
		_talk()


# ---------- 鏡頭 ----------

func _build_camera() -> void:
	_cam = Camera3D.new()
	_cam.fov = FOV
	_cam.near = 2.0
	_cam.far = 200.0
	var attrs := CameraAttributesPractical.new()
	attrs.dof_blur_far_enabled = true
	attrs.dof_blur_near_enabled = true
	attrs.dof_blur_amount = 0.09
	_cam.attributes = attrs
	add_child(_cam)
	_update_camera(true)


func _cam_distance() -> float:
	var h := float(get_window().size.y)
	var units := h / UNIT_PX
	return units / (2.0 * tan(deg_to_rad(FOV / 2.0))) * _cam_dist_scale


func _update_camera(snap: bool, delta := 0.0) -> void:
	var target := _hero_pos + Vector2(0, -1.4)
	target.x = clampf(target.x, 16.0, 44.0)
	target.y = clampf(target.y, 13.0, 24.0)
	if snap:
		_cam_focus = target
	else:
		_cam_focus = _cam_focus.lerp(target, 1.0 - exp(-delta * 4.0))
	var d := _cam_distance()
	var pr := deg_to_rad(PITCH)
	var focus3 := Vector3(_cam_focus.x, 0.8, _cam_focus.y)
	_cam.position = focus3 + Vector3(0.0, sin(pr) * d, cos(pr) * d)
	_cam.rotation = Vector3(-pr, 0.0, 0.0)
	var attrs := _cam.attributes as CameraAttributesPractical
	# 移軸：焦點那一層清楚，畫面上半（遠）和最下緣（近）糊開
	attrs.dof_blur_far_distance = d + 5.0
	attrs.dof_blur_far_transition = 12.0
	attrs.dof_blur_near_distance = d - 6.5
	attrs.dof_blur_near_transition = 3.5


# ---------- 光影 ----------

func _apply_preset(id: String) -> void:
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LIGHTING))
	var p: Dictionary = all[id]
	if _sun == null:
		_sun = DirectionalLight3D.new()
		_sun.shadow_enabled = true
		_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		_sun.directional_shadow_max_distance = 90.0
		add_child(_sun)
	var sun: Dictionary = p["sun"]
	_sun.rotation_degrees = Vector3(float(sun["pitch"]), float(sun["yaw"]), 0.0)
	_sun.light_color = _col(sun["color"])
	_sun.light_energy = float(sun["energy"])
	_sun.shadow_blur = float(sun.get("shadow_blur", 1.0))
	_sun.light_volumetric_fog_energy = 1.6
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = _col(p["sky"])
	var amb: Dictionary = p["ambient"]
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = _col(amb["color"])
	env.ambient_light_energy = float(amb["energy"])
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.0
	var fog: Dictionary = p["fog"]
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = _col(fog["color"])
	env.fog_density = float(fog["density"])
	env.fog_aerial_perspective = float(fog["aerial"])
	env.fog_sky_affect = 1.0
	env.fog_height = 1.5
	env.fog_height_density = 0.0
	if not _args.has("novol"):
		env.volumetric_fog_enabled = true
		env.volumetric_fog_density = float(fog["volumetric_density"])
		env.volumetric_fog_albedo = _col(fog["volumetric_albedo"])
		env.volumetric_fog_length = 70.0
		env.volumetric_fog_anisotropy = 0.55
		env.volumetric_fog_ambient_inject = 0.2
		env.volumetric_fog_sky_affect = 0.0
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.ssao_intensity = 1.6
	var glow: Dictionary = p["glow"]
	env.glow_enabled = true
	env.glow_intensity = float(glow["intensity"])
	env.glow_bloom = float(glow["bloom"])
	env.glow_hdr_threshold = float(glow["threshold"])
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.adjustment_enabled = true
	env.adjustment_color_correction = _grade_lut(p["grade"])
	if _env == null:
		var we := WorldEnvironment.new()
		we.name = "WorldEnvironment"
		add_child(we)
	_env = env
	($WorldEnvironment as WorldEnvironment).environment = env
	var lan: Dictionary = p["lantern"]
	for l in _lanterns:
		l.light_color = _col(lan["color"])
		l.light_energy = float(lan["energy"])
		l.set_meta("base", l.light_energy)
		l.omni_range = float(lan["range"])
		l.light_volumetric_fog_energy = 2.0


func _col(a: Array) -> Color:
	return Color(float(a[0]), float(a[1]), float(a[2]))


## 調色表：跟 2D 版 shaders/scene_post.gdshader 的 grade() 同一組算法，做成 17³ 的 3D 查色表。
func _grade_lut(g: Dictionary) -> ImageTexture3D:
	var n := 17
	var lo := Vector3(g["lo"][0], g["lo"][1], g["lo"][2]) / 255.0
	var hi := Vector3(g["hi"][0], g["hi"][1], g["hi"][2]) / 255.0
	var sat := float(g.get("sat", 1.0))
	var expo := float(g.get("exp", 1.0))
	var imgs: Array[Image] = []
	for b in n:
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		for gi in n:
			for r in n:
				var x := Vector3(r, gi, b) / float(n - 1)
				var l := x.dot(Vector3(0.299, 0.587, 0.114))
				x = Vector3(l, l, l) + (x - Vector3(l, l, l)) * sat
				x = x * 0.95 * expo
				var out := Vector3()
				for k in 3:
					var v := clampf(x[k], 0.0, 1.0)
					v = v * v * (3.0 - 2.0 * v) * 0.5 + v * 0.5
					out[k] = lo[k] * 0.35 + v * (hi[k] - lo[k] * 0.35)
				img.set_pixel(r, gi, Color(out.x, out.y, out.z))
		imgs.append(img)
	var tex := ImageTexture3D.new()
	tex.create(Image.FORMAT_RGB8, n, n, n, false, imgs)
	return tex


# ---------- 每格 ----------

func _process(delta: float) -> void:
	_time += delta
	_ground_mat.set_shader_parameter("anim_time", _time)
	for s: Array in _sway:
		(s[0] as Sprite3D).rotation.z = sin(_time * TAU / float(s[2])) * float(s[1])
	for i in _lanterns.size():
		var l := _lanterns[i]
		l.light_energy = float(l.get_meta("base", 1.0)) * (1.0 + (sin(_time * 7.3 + i * 2.1) * 0.5 + sin(_time * 13.1 + i) * 0.3) * 0.04)
	if _tour_t >= 0.0:
		_tour(delta)
	elif not _dialogue.is_playing() and not _args.has("shot"):
		var dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
		_move_hero(dir, delta)
	if not _args.has("shot"):
		_update_camera(false, delta)
	if _args.has("fps"):
		_fps_t += delta
		if _fps_t > 1.0:
			_fps_t = 0.0
			print("FPS ", Engine.get_frames_per_second())


# ---------- 自動走一圈（錄影） ----------

const TOUR := [Vector2(27.6, 18.4), Vector2(21.5, 18.2), Vector2(19.5, 17.4), Vector2(23.0, 17.0), Vector2(26.5, 15.6), Vector2(31.5, 16.6), Vector2(35.5, 16.2), Vector2(37.2, 15.6), Vector2(33.0, 19.2), Vector2(26.0, 19.6)]
var _tour_i := 0
var _tour_talked := false


func _tour(delta: float) -> void:
	if _dialogue.is_playing():
		_hero.set_motion(Vector2.ZERO)
		_tour_t += delta
		if _tour_t > 2.2:
			_tour_t = 0.0
			var e := InputEventAction.new()
			e.action = "ui_accept"
			e.pressed = true
			Input.parse_input_event(e)
		return
	if _tour_i >= TOUR.size():
		if not _tour_talked:
			_tour_talked = true
			_hero.face_toward(Vector2(-1, 0))
			_talk()
			_tour_t = 0.0
			return
		_hero.set_motion(Vector2.ZERO)
		_tour_t += delta
		if _tour_t > 2.5:
			get_tree().quit()
		return
	var goal: Vector2 = TOUR[_tour_i]
	var to := goal - _hero_pos
	if to.length() < 0.15:
		_tour_i += 1
		return
	var before := _hero_pos
	_move_hero(to.normalized(), delta)
	if _hero_pos.distance_to(before) < 0.001:
		_tour_i += 1  # 卡住就跳下一個點


# ---------- 截圖 ----------

func _run_shots(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var only: String = _args.get("only", "")
	for s: Dictionary in SHOTS:
		if not only.is_empty() and not String(s["name"]).begins_with(only):
			continue
		_place_hero(s["hero"])
		_hero.face_toward(s["face"])
		_cam_dist_scale = float(s.get("dist", 1.0))
		_hero_pos = s["hero"]
		_cam_focus = s["focus"]
		var save_focus: Vector2 = s["focus"]
		if s.get("talk", false):
			_talk()
		for i in 40:
			_cam_focus = save_focus
			_hero.position = Vector3(_hero_pos.x, 0, _hero_pos.y)
			var pr := deg_to_rad(PITCH)
			var d := _cam_distance()
			_cam.position = Vector3(save_focus.x, 0.8, save_focus.y) + Vector3(0.0, sin(pr) * d, cos(pr) * d)
			if s.get("talk", false) and i == 20:
				_dialogue.call("_unhandled_input", _fake_accept())  # 讓第一句打完字
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		img.save_png("%s/%s_%s.png" % [dir, s["name"], preset_id])
		print("saved ", s["name"])
		if s.get("talk", false):
			while _dialogue.is_playing():
				_dialogue.call("_unhandled_input", _fake_accept())
				await get_tree().process_frame
				await get_tree().process_frame
	get_tree().quit()


func _fake_accept() -> InputEventAction:
	var e := InputEventAction.new()
	e.action = "ui_accept"
	e.pressed = true
	return e
