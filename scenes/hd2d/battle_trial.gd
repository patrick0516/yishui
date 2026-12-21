extends "res://scenes/hd2d/village.gd"
## HD-2D 原型：碼頭棋盤戰鬥試跑（docs/design/14 第 3 節的做法實際跑一遍）。
## 不是完整戰鬥：規則層一行沒接，只照白沙澳夜襲（data/battles/harbor_raid.json）的棋盤位置，
## 用一段寫死的流程看 3D 場景裡的棋盤、移動範圍、裴照兩招和特效圖層、弓手放箭、名字血條好不好看。
## 參數：preset=night|dusk，shot=資料夾（在關鍵時刻存圖），movie 照 Godot 的 --write-movie。

const ORIGIN := Vector2i(39, 17)  # 棋盤 (0,0) 在白沙澳地圖哪一格（照 harbor_raid.json）
const GRID := Vector2i(12, 8)
const CELL_PX := 32
const FX := "res://assets/hd2d/fx/"
const ACTOR_LAYER := 2  # 人物、特效放第 2 層，棋盤投影不畫到人身上

## 每個單位：棋盤格、朝向、名字、血量、頭頂高度（像素，吳三刀尖高到圖頂，名字往上讓）
const UNITS := [
	{"id": "hero", "actor": "hero", "cell": Vector2i(2, 3), "left": false, "name": "無名", "hp": 120, "team": "player"},
	{"id": "old_fisher", "actor": "old_fisher", "cell": Vector2i(1, 5), "left": false, "name": "陳老漢", "hp": 60, "team": "player"},
	{"id": "blade_a", "actor": "pirate_blade", "cell": Vector2i(7, 3), "left": true, "name": "海寇刀手", "hp": 40, "team": "enemy"},
	{"id": "blade_b", "actor": "pirate_blade", "cell": Vector2i(8, 5), "left": true, "name": "海寇刀手", "hp": 40, "team": "enemy"},
	{"id": "fork_a", "actor": "pirate_fork", "cell": Vector2i(9, 6), "left": true, "name": "海寇叉手", "hp": 45, "team": "enemy"},
	{"id": "bow", "actor": "pirate_bow", "cell": Vector2i(10, 1), "left": true, "name": "海寇弓手", "hp": 35, "team": "enemy"},
	{"id": "wu_san", "actor": "wu_san", "cell": Vector2i(10, 5), "left": true, "name": "吳三", "hp": 160, "team": "enemy", "head_px": 72},
]

var _units := {}  # id -> {actor, cell, hp, max, ui}
var _grid_img: Image
var _grid_tex: ImageTexture
var _grid_decal: Decal
var _marks := {}  # Vector2i -> Color：要填色的格子
var _cursor := Vector2i(-1, -1)
var _ui: CanvasLayer
var _banner: Label
var _skill_label: Label
var _fx_meta: Dictionary
var _battle_t := 0.0
var _shot_dir := ""
var _font: Font
var _grid_alpha := 0.0
var _blocked := {}  # 戰鬥才擺的障礙格


func _ready() -> void:
	super()
	_shot_dir = str(_args.get("bshot", ""))
	_args["shot"] = ""  # 讓村子那邊不吃方向鍵、不跟主角走鏡頭，鏡頭由這裡管
	for id: String in _npcs:
		(_npcs[id] as Node3D).visible = false
	_hero.visible = false
	_font = load("res://assets/fonts/fusion-pixel-12px-proportional-tc.ttf")
	_fx_meta = JSON.parse_string(FileAccess.get_file_as_string(FX + "fx.json"))["effects"]
	_clear_grid_plants()
	_add_battle_lamp(Vector2(ORIGIN.x + 3.5, ORIGIN.y + 6.5))
	# 夜襲棋盤上的障礙：網架兩格 (5,2)(5,3)、竹簍堆 (6,5)
	_add_prop("net_rack_a", Vector2i(5, 2), 90.0)
	_add_prop("net_rack_b", Vector2i(5, 3), 90.0)
	_add_prop("creel_c", Vector2i(6, 5), 20.0)  # 夜襲棋盤 (3,6) 的燈柱
	if _args.has("probe"):
		for y in GRID.y:
			var row := ""
			for x in GRID.x:
				row += "%5.2f " % _height_at(_cell_center(Vector2i(x, y)))
			print("h ", y, ": ", row)
	_build_grid()
	_build_ui()
	_spawn_units()
	_run.call_deferred()


## 棋盤上的草叢、灌木、竹叢先收起來，格子才看得清楚（真正做的時候改成戰鬥地圖自己決定擺什麼）。
func _clear_grid_plants() -> void:
	var r := Rect2(ORIGIN.x - 0.3, ORIGIN.y - 0.3, GRID.x + 0.6, GRID.y + 0.6)
	for n: Node in get_children():
		if not n is Node3D:
			continue
		var f := (n as Node3D).scene_file_path
		var p := Vector2((n as Node3D).position.x, (n as Node3D).position.z)
		if r.has_point(p) and ("grass" in f or "bush" in f or "bamboo" in f or "crate" in f or "fish_rack" in f):
			(n as Node3D).visible = false


func _add_prop(id: String, c: Vector2i, rot: float) -> void:
	var node := _instance_model("res://assets/models/%s/%s.glb" % [id, id])
	node.position = _cell_pos(c)
	node.rotation.y = deg_to_rad(rot)
	add_child(node)
	_blocked[c] = true


func _add_battle_lamp(p: Vector2) -> void:
	var node := _instance_model("res://assets/models/lamp_post_lit/lamp_post_lit.glb")
	node.position = Vector3(p.x, _height_at(p), p.y)
	add_child(node)
	var lan: Dictionary = _preset["lantern"]
	for g: Node in node.find_children("glow*", "", true, false):
		if g is Node3D:
			var l := OmniLight3D.new()
			l.light_color = _col(lan["color"])
			l.light_energy = float(lan["energy"])
			l.omni_range = float(lan["range"])
			l.set_meta("base", l.light_energy)
			l.light_volumetric_fog_energy = 2.0
			g.add_child(l)
			_lanterns.append(l)


# ---------- 棋盤 ----------

func _cell_center(c: Vector2i) -> Vector2:
	return Vector2(ORIGIN.x + c.x + 0.5, ORIGIN.y + c.y + 0.5)


func _cell_pos(c: Vector2i) -> Vector3:
	var p := _cell_center(c)
	return Vector3(p.x, _height_at(p), p.y)


## 整塊棋盤用一張貼花（Decal）從上往下投在沙地、碼頭和海面上；格線和移動範圍都畫在同一張圖。
func _build_grid() -> void:
	_grid_img = Image.create(GRID.x * CELL_PX, GRID.y * CELL_PX, false, Image.FORMAT_RGBA8)
	_grid_tex = ImageTexture.create_from_image(_grid_img)
	_grid_decal = Decal.new()
	_grid_decal.size = Vector3(GRID.x, 6.0, GRID.y)
	_grid_decal.position = Vector3(ORIGIN.x + GRID.x / 2.0, 0.0, ORIGIN.y + GRID.y / 2.0)
	_grid_decal.texture_albedo = _grid_tex
	_grid_decal.texture_emission = _grid_tex
	_grid_decal.emission_energy = 0.35
	_grid_decal.normal_fade = 0.6  # 直立的樹幹、牆面不要被投出長條
	_grid_decal.albedo_mix = 1.0
	_grid_decal.upper_fade = 0.05
	_grid_decal.lower_fade = 0.05
	_grid_decal.cull_mask = 1
	add_child(_grid_decal)
	_redraw_grid()


func _redraw_grid() -> void:
	_grid_img.fill(Color(0, 0, 0, 0))
	var line := Color(0.92, 0.88, 0.74, 0.32 * _grid_alpha)
	for c: Vector2i in _marks:
		var col: Color = _marks[c]
		col.a *= _grid_alpha
		_grid_img.fill_rect(Rect2i(c.x * CELL_PX + 1, c.y * CELL_PX + 1, CELL_PX - 2, CELL_PX - 2), col)
		# 填色格子的內框亮一點
		var edge := Color(col.r * 1.3, col.g * 1.3, col.b * 1.3, minf(1.0, col.a * 1.8))
		for i in range(2, CELL_PX - 2):
			_grid_img.set_pixel(c.x * CELL_PX + i, c.y * CELL_PX + 2, edge)
			_grid_img.set_pixel(c.x * CELL_PX + i, c.y * CELL_PX + CELL_PX - 3, edge)
			_grid_img.set_pixel(c.x * CELL_PX + 2, c.y * CELL_PX + i, edge)
			_grid_img.set_pixel(c.x * CELL_PX + CELL_PX - 3, c.y * CELL_PX + i, edge)
	# 格線：虛線，每格四角留一點空，不像網子
	for gx in GRID.x + 1:
		for y in GRID.y * CELL_PX:
			if (y % CELL_PX) in [0, 1, CELL_PX - 1] or (y / 2) % 3 == 0:
				continue
			var x := mini(gx * CELL_PX, GRID.x * CELL_PX - 1)
			_grid_img.set_pixel(x, y, line)
	for gy in GRID.y + 1:
		for x in GRID.x * CELL_PX:
			if (x % CELL_PX) in [0, 1, CELL_PX - 1] or (x / 2) % 3 == 0:
				continue
			var y := mini(gy * CELL_PX, GRID.y * CELL_PX - 1)
			_grid_img.set_pixel(x, y, line)
	# 游標：金色四角
	if _cursor.x >= 0:
		var gold := Color(1.0, 0.82, 0.42, _grid_alpha)
		var x0 := _cursor.x * CELL_PX
		var y0 := _cursor.y * CELL_PX
		for i in 9:
			for e: Vector2i in [Vector2i(i, 0), Vector2i(0, i), Vector2i(CELL_PX - 1 - i, 0), Vector2i(CELL_PX - 1, i), Vector2i(i, CELL_PX - 1), Vector2i(0, CELL_PX - 1 - i), Vector2i(CELL_PX - 1 - i, CELL_PX - 1), Vector2i(CELL_PX - 1, CELL_PX - 1 - i)]:
				_grid_img.set_pixel(x0 + e.x, y0 + e.y, gold)
				_grid_img.set_pixel(x0 + clampi(e.x + (1 if e.x == 0 else -1 if e.x == CELL_PX - 1 else 0), 0, CELL_PX - 1), y0 + clampi(e.y + (1 if e.y == 0 else -1 if e.y == CELL_PX - 1 else 0), 0, CELL_PX - 1), gold)
	# 貼花的圖會被打包進貼花圖集，原地 update 不一定會重新打包，所以每次換一張新的
	_grid_tex = ImageTexture.create_from_image(_grid_img)
	_grid_decal.texture_albedo = _grid_tex
	_grid_decal.texture_emission = _grid_tex


func _walkable(c: Vector2i) -> bool:
	if c.x < 0 or c.y < 0 or c.x >= GRID.x or c.y >= GRID.y:
		return false
	var m := ORIGIN + c
	if _map.is_blocked(m) or _blocked.has(c) or c == Vector2i(3, 6):
		return false
	for id: String in _units:
		if _units[id]["cell"] == c and _units[id]["hp"] > 0:
			return false
	return true


## 移動範圍：曼哈頓距離 n 步內、走得到的格子（廣度優先）。
func _reach(from: Vector2i, n: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var seen := {from: 0}
	var q: Array[Vector2i] = [from]
	while not q.is_empty():
		var c: Vector2i = q.pop_front()
		for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var nc := c + d
			if seen.has(nc) or int(seen[c]) >= n or not _walkable(nc):
				continue
			seen[nc] = int(seen[c]) + 1
			out.append(nc)
			q.append(nc)
	return out


# ---------- 人物與頭上的名字血條 ----------

func _spawn_units() -> void:
	for u: Dictionary in UNITS:
		var a := _make_actor(u["actor"])
		a.layers = 1 << (ACTOR_LAYER - 1)
		a.position = _cell_pos(u["cell"])
		a.facing = "side"
		a.face_left = u["left"]
		if a.anim_data["animations"].has("battle_idle_side"):
			a.play("battle_idle")
		var ui := _unit_ui(u)
		_units[u["id"]] = {"actor": a, "cell": u["cell"], "hp": int(u["hp"]), "max": int(u["hp"]), "ui": ui, "head": float(u.get("head_px", 60)), "team": u["team"]}


func _build_ui() -> void:
	_ui = CanvasLayer.new()
	add_child(_ui)
	_banner = _label(16, Color(0.95, 0.9, 0.78))
	_banner.position = Vector2(24, 18)
	_ui.add_child(_banner)
	_skill_label = _label(24, Color(1.0, 0.95, 0.86))
	_skill_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_skill_label.size = Vector2(960, 40)
	_skill_label.position = Vector2(0, 64)
	_skill_label.modulate.a = 0.0
	_ui.add_child(_skill_label)


func _label(size: int, col: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", _font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.05, 0.05, 0.08, 0.9))
	l.add_theme_constant_override("outline_size", 4)
	return l


func _unit_ui(u: Dictionary) -> Control:
	var root := Control.new()
	_ui.add_child(root)
	var name := _label(12, Color(1.0, 0.86, 0.7) if u["team"] == "enemy" else Color(0.85, 0.93, 1.0))
	name.text = u["name"]
	name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name.size = Vector2(80, 14)
	name.position = Vector2(-40, -20)
	root.add_child(name)
	var back := ColorRect.new()
	back.color = Color(0.06, 0.05, 0.07, 0.85)
	back.size = Vector2(30, 4)
	back.position = Vector2(-15, -4)
	root.add_child(back)
	var bar := ColorRect.new()
	bar.name = "Bar"
	bar.color = Color(0.82, 0.25, 0.2) if u["team"] == "enemy" else Color(0.45, 0.78, 0.62)
	bar.size = Vector2(28, 2)
	bar.position = Vector2(-14, -3)
	root.add_child(bar)
	return root


func _place_ui() -> void:
	var vp := get_viewport().get_visible_rect().size
	for id: String in _units:
		var u: Dictionary = _units[id]
		var a: Actor3D = u["actor"]
		var ui: Control = u["ui"]
		ui.visible = int(u["hp"]) > 0 and _grid_alpha > 0.5
		var head := a.global_position + Vector3(0, float(u["head"]) / 32.0 * a.scale.y + 0.1, 0)
		ui.position = _cam.unproject_position(head) * Vector2(960, 540) / vp
		var bar: ColorRect = ui.get_node("Bar")
		bar.size.x = 28.0 * float(u["hp"]) / float(u["max"])


func _damage(id: String, n: int) -> void:
	var u: Dictionary = _units[id]
	u["hp"] = maxi(0, int(u["hp"]) - n)
	var a: Actor3D = u["actor"]
	var l := _label(16, Color(1.0, 0.92, 0.75))
	l.text = str(n)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.size = Vector2(60, 20)
	_ui.add_child(l)
	var vp := get_viewport().get_visible_rect().size
	var start := _cam.unproject_position(a.global_position + Vector3(0, 1.9, 0)) * Vector2(960, 540) / vp - Vector2(30, 10)
	l.position = start
	var tw := create_tween()
	tw.tween_property(l, "position", start + Vector2(0, -22), 0.5).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(0.35)
	tw.tween_property(l, "modulate:a", 0.0, 0.3)
	tw.tween_callback(l.queue_free)


# ---------- 特效 ----------

## 照 fx.json 播一層特效：caster 類和人物同腳底、同像素大小、同拍；target 類的火星中心對準被打的人。
func _play_fx(fx_id: String, caster: Actor3D, target: Actor3D) -> void:
	var meta: Dictionary = _fx_meta[fx_id]
	var anims: Dictionary = meta["animations"]
	var dir := caster.facing
	var spec: Dictionary = anims.get(dir, anims.get("all", anims.get("side")))
	var s := Sprite3D.new()
	s.texture = load(FX + str(meta["image"]))
	s.hframes = int(meta["hframes"])
	s.vframes = int(meta["vframes"])
	s.pixel_size = 1.0 / 32.0
	s.layers = 1 << (ACTOR_LAYER - 1)
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var fw := float(meta["frame_width"])
	var fh := float(meta["frame_height"])
	var pv: Dictionary = meta["pivot"]
	s.offset = Vector2(fw / 2.0 - float(pv["x"]), fh / 2.0 - (fh - 1.0 - float(pv["y"])))
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/hd2d/pixel_card.gdshader")
	m.set_shader_parameter("tex", s.texture)
	m.set_shader_parameter("emission", 1.6 if fx_id.ends_with("spark") else 1.1)
	s.material_override = m
	s.rotation.y = deg_to_rad(YAW)
	s.scale = Vector3(1.0, 1.0 / cos(deg_to_rad(PITCH)), 1.0)
	s.flip_h = caster.face_left and dir == "side"
	# 前後：沿著鏡頭方向往前或往後挪一點，蓋在人物前面或躲到後面
	var toward_cam := (_cam.global_position - caster.global_position).normalized()
	var depth := str(spec.get("depth", "front"))
	var start := float(meta.get("start_seconds", 0.0))
	if str(meta["attach"]) == "target":
		s.offset = Vector2.ZERO
		s.position = target.global_position + Vector3(0, 30.0 / 32.0 * s.scale.y, 0) + toward_cam * 0.35
	else:
		s.position = caster.global_position + toward_cam * (0.08 if depth == "front" else -0.08)
	s.visible = false
	add_child(s)
	var frames: Array = spec["frames"]
	var fps := float(spec["fps"])
	await _wait(start)
	s.visible = true
	for f in frames:
		s.frame = int(f)
		await _wait(1.0 / fps)
	s.queue_free()


# ---------- 流程 ----------

func _wait(sec: float) -> void:
	var t := 0.0
	while t < sec:
		await get_tree().process_frame
		t += get_process_delta_time()


func _snap(name: String) -> void:
	if _shot_dir.is_empty():
		return
	DirAccess.make_dir_recursive_absolute(_shot_dir)
	await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png("%s/%s_%s.png" % [_shot_dir, name, preset_id])
	print("saved ", name)


func _set_grid_alpha(a: float, sec: float) -> void:
	var t := 0.0
	var from := _grid_alpha
	while t < sec:
		await get_tree().process_frame
		t += get_process_delta_time()
		_grid_alpha = lerpf(from, a, minf(1.0, t / sec))
		_redraw_grid()


func _show_skill(text: String) -> void:
	_skill_label.text = text
	var tw := create_tween()
	tw.tween_property(_skill_label, "modulate:a", 1.0, 0.15)
	tw.tween_interval(1.1)
	tw.tween_property(_skill_label, "modulate:a", 0.0, 0.3)


func _walk(id: String, path: Array[Vector2i]) -> void:
	var u: Dictionary = _units[id]
	var a: Actor3D = u["actor"]
	a.play("")
	for c: Vector2i in path:
		var from := a.position
		var to := _cell_pos(c)
		var d := Vector2(to.x - from.x, to.z - from.z)
		a.set_motion(d)
		var t := 0.0
		var dur := 0.24
		while t < dur:
			await get_tree().process_frame
			t += get_process_delta_time()
			a.position = from.lerp(to, minf(1.0, t / dur))
		u["cell"] = c
	a.set_motion(Vector2.ZERO)


func _hit(id: String, n: int, die := false) -> void:
	var a: Actor3D = _units[id]["actor"]
	_damage(id, n)
	if die or int(_units[id]["hp"]) <= 0:
		a.play("down")
	else:
		a.play("hit")
		await _wait(a.anim_length("hit") + 0.15)
		a.play("battle_idle" if a.anim_data["animations"].has("battle_idle_side") else "")


## 弓手放箭：圖上第 3 格放箭後就沒有箭，飛行的箭由這裡畫（一張 18×5 的像素箭，沿拋物線飛）。
func _arrow(from: Actor3D, to: Actor3D) -> void:
	# 20×7 的像素箭：箭桿兩像素粗、三角箭頭、兩側羽毛
	var img := Image.create(20, 7, false, Image.FORMAT_RGBA8)
	var shaft := Color(0.74, 0.56, 0.36)
	var shade := Color(0.5, 0.36, 0.22)
	var tip := Color(0.86, 0.88, 0.9)
	var feather := Color(0.92, 0.88, 0.78)
	for x in range(3, 16):
		img.set_pixel(x, 3, shaft)
		img.set_pixel(x, 4, shade)
	for p: Vector2i in [Vector2i(16, 2), Vector2i(16, 3), Vector2i(16, 4), Vector2i(16, 5), Vector2i(17, 2), Vector2i(17, 3), Vector2i(17, 4), Vector2i(18, 3), Vector2i(18, 4), Vector2i(19, 3)]:
		img.set_pixel(p.x, p.y, tip)
	for p: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(2, 1), Vector2i(2, 2), Vector2i(3, 2), Vector2i(0, 6), Vector2i(1, 6), Vector2i(1, 5), Vector2i(2, 5), Vector2i(3, 5), Vector2i(0, 3), Vector2i(1, 3), Vector2i(2, 3), Vector2i(0, 4), Vector2i(1, 4), Vector2i(2, 4)]:
		img.set_pixel(p.x, p.y, feather)
	var holder := Node3D.new()
	holder.rotation.y = deg_to_rad(YAW)
	add_child(holder)
	var s := Sprite3D.new()
	s.texture = ImageTexture.create_from_image(img)
	s.pixel_size = 1.8 / 32.0
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	s.modulate = Color(1.5, 1.4, 1.25)  # 月光下木色太暗，箭稍微提亮
	s.shaded = true
	s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	s.layers = 1 << (ACTOR_LAYER - 1)
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	holder.add_child(s)
	var p0 := from.global_position + Vector3(0, 1.15, 0)
	var p1 := to.global_position + Vector3(0, 1.0, 0)
	var dur := 0.32
	var t := 0.0
	var prev := _cam.unproject_position(p0)
	while t < dur:
		await get_tree().process_frame
		t += get_process_delta_time()
		var k := minf(1.0, t / dur)
		holder.position = p0.lerp(p1, k) + Vector3(0, sin(k * PI) * 0.45, 0)
		var sp := _cam.unproject_position(holder.position)
		var dv := sp - prev
		if dv.length() > 0.5:
			s.rotation.z = -atan2(dv.y, dv.x)
			s.flip_h = false
		prev = sp
		if k >= 0.45 and k < 0.45 + 1.0 / (dur * 24.0) + 0.02:
			_snap("戰鬥_3_弓手放箭")
	holder.queue_free()


func _run() -> void:
	_banner.text = ""
	await _wait(0.6)
	await _set_grid_alpha(1.0, 0.4)
	_banner.text = "白沙澳　夜襲　　第一回合　我方"
	await _wait(0.6)
	# 1. 選裴照：游標、移動範圍（藍）
	_cursor = _units["hero"]["cell"]
	_redraw_grid()
	await _wait(0.4)
	for c in _reach(_cursor, 6):
		_marks[c] = Color(0.32, 0.58, 0.92, 0.3)
	print("reach ", _marks.size())
	_redraw_grid()
	if _args.has("probe"):
		_grid_img.save_png("/tmp/grid_dbg.png")
	await _wait(0.5)
	_cursor = Vector2i(6, 3)
	_redraw_grid()
	await _wait(0.3)
	await _snap("戰鬥_1_移動範圍")
	await _wait(0.5)
	_marks.clear()
	_redraw_grid()
	await _walk("hero", [Vector2i(3, 3), Vector2i(4, 3), Vector2i(4, 4), Vector2i(5, 4), Vector2i(6, 4), Vector2i(6, 3)])
	var hero: Actor3D = _units["hero"]["actor"]
	hero.facing = "side"
	hero.face_left = false
	hero.play("battle_idle")
	# 2. 攻擊範圍（紅）→ 剪燭打刀手
	for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		if _walkable(Vector2i(6, 3) + d) or Vector2i(6, 3) + d == Vector2i(7, 3):
			_marks[Vector2i(6, 3) + d] = Color(0.9, 0.3, 0.24, 0.45)
	_cursor = Vector2i(7, 3)
	_redraw_grid()
	await _wait(0.7)
	_marks.clear()
	_cursor = Vector2i(-1, -1)
	_redraw_grid()
	_show_skill("剪　燭")
	hero.play("skill_jianzhu")
	var blade: Actor3D = _units["blade_a"]["actor"]
	_play_fx("fx_jianzhu_blade", hero, blade)
	_play_fx("fx_jianzhu_spark", hero, blade)
	await _wait(0.333)
	_hit("blade_a", 40, true)
	await _wait(0.05)
	await _snap("戰鬥_2_剪燭")
	await _wait(hero.anim_length("skill_jianzhu") - 0.38 + 0.5)
	hero.play("battle_idle")
	# 3. 海寇回合：弓手放箭
	_banner.text = "第一回合　海寇"
	await _wait(0.6)
	var bow: Actor3D = _units["bow"]["actor"]
	bow.facing = "side"
	bow.face_left = true
	bow.play("attack")
	await _wait(0.2)  # 第 3 格放箭（10 拍／秒）
	await _arrow(bow, hero)
	_hit("hero", 9)
	await _wait(0.6)
	bow.play("")
	# 4. 吳三逼近
	_units["blade_a"]["actor"].visible = false  # 倒地的刀手退場，讓出格子
	await _walk("wu_san", [Vector2i(9, 5), Vector2i(9, 4), Vector2i(8, 4), Vector2i(8, 3), Vector2i(7, 3)])
	var wu: Actor3D = _units["wu_san"]["actor"]
	wu.facing = "side"
	wu.face_left = true
	wu.play("attack")
	await _wait(0.3)
	_hit("hero", 14)
	await _wait(0.5)
	wu.play("")
	await _snap("戰鬥_4_吳三與名字血條")
	# 5. 我方回合：橫刀・斷浪
	_banner.text = "第二回合　我方"
	await _wait(0.6)
	_cursor = Vector2i(7, 3)
	_redraw_grid()
	await _wait(0.4)
	_cursor = Vector2i(-1, -1)
	_redraw_grid()
	_show_skill("橫刀・斷浪")
	hero.play("skill_hengdao")
	_play_fx("fx_hengdao_blade", hero, wu)
	_play_fx("fx_hengdao_spray", hero, wu)
	_play_fx("fx_hengdao_spark", hero, wu)
	await _wait(0.583)
	_hit("wu_san", 62)
	await _wait(0.05)
	await _snap("戰鬥_5_橫刀斷浪")
	await _wait(1.6)
	hero.play("battle_idle")
	await _wait(1.2)
	await _set_grid_alpha(0.0, 0.4)
	await _wait(0.4)
	get_tree().quit()


func _process(delta: float) -> void:
	super(delta)
	if _cam == null or _units.is_empty():
		return
	# 鏡頭固定看整塊棋盤（比走路時拉遠一點，12×8 格才放得下）
	_cam_dist_scale = float(_args.get("bdist", "0.86"))
	_cam_focus = Vector2(ORIGIN.x + 6.2, ORIGIN.y + 3.8)
	var d := _cam_distance()
	_cam.position = Vector3(_cam_focus.x, 0.8, _cam_focus.y) + _cam_offset(d)
	_cam.rotation = Vector3(-deg_to_rad(PITCH), deg_to_rad(YAW), 0.0)
	_apply_dof(d)
	var hu: Actor3D = _units["hero"]["actor"]
	_hero_pos = Vector2(hu.position.x, hu.position.z)  # 房子淡化照戰鬥裡的裴照算
	_hero.position = hu.position
	_place_ui()
