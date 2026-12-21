extends Node3D
# env: GLB="path@x@z@yaw,..." PPL=people "path@x@z,..." SIZE=metres high, YAW, PITCH, CX, CY, CZ
func f(k: String, d: float) -> float:
	var v := OS.get_environment(k); return float(v) if v != "" else d
# SCENE_FILE: json with GLB / PPL / LAND, for scenes too long for the environment
func ev(k: String) -> String:
	var p := OS.get_environment("SCENE_FILE")
	return OS.get_environment(k) if p == "" else str(JSON.parse_string(FileAccess.get_file_as_string(p)).get(k, ""))
func _ready() -> void:
	for s in ev("GLB").split(",", false):
		var a := s.split("@"); var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file(a[0], st); var n: Node3D = d.generate_scene(st)
		n.position = Vector3(float(a[1]), 0, float(a[2])); n.rotation_degrees.y = float(a[3]); add_child(n)
		if a.size() > 4: n.scale = Vector3.ONE * float(a[4]); n.position.y = float(a[5])
	var yaw := f("YAW", 0); var pitch := f("PITCH", 35)
	for s in ev("PPL").split(",", false):
		var a := s.split("@"); var sp := Sprite3D.new(); var im := Image.load_from_file(a[0]); sp.texture = ImageTexture.create_from_image(im); sp.pixel_size = 1.7 / 64.0; sp.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		sp.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD; sp.shaded = true; sp.position = Vector3(float(a[1]), 0.85 * 80 / 64.0 + (float(a[3]) if a.size() > 3 else 0.0), float(a[2])); sp.rotation_degrees.y = yaw; sp.scale.y = 1.0 / cos(deg_to_rad(pitch)) if OS.get_environment("STRETCH") != "" else 1.0; add_child(sp)
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(120, 120); g.mesh = pm; var gm := StandardMaterial3D.new(); gm.albedo_color = Color8(140, 118, 82); gm.roughness = 1; g.material_override = gm; add_child(g)
	g.position.y = f("GY", 0)
	if OS.get_environment("GCOL") != "": gm.albedo_color = Color(OS.get_environment("GCOL"))
	for k in ev("LAND").split(",", false): # x0@z0@x1@z1@top@colour
		var a := k.split("@"); var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(float(a[2]) - float(a[0]), 3, float(a[3]) - float(a[1])); b.mesh = bm; var mm := StandardMaterial3D.new(); mm.albedo_color = Color(a[5]); mm.roughness = 1; b.material_override = mm; b.position = Vector3((float(a[0]) + float(a[2])) / 2, float(a[4]) - 1.5, (float(a[1]) + float(a[3])) / 2); add_child(b)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-46, -48, 0); sun.light_color = Color(1, .93, .8); sun.light_energy = 1.25; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 80; add_child(sun)
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color8(92, 104, 62); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(.62, .7, .86); e.ambient_light_energy = .62; e.ssao_enabled = true
	var w := WorldEnvironment.new(); w.environment = e; add_child(w)
	var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = f("SIZE", 10); c.far = 200; c.rotation_degrees = Vector3(-pitch, yaw, 0); add_child(c)
	c.position = Vector3(f("CX", 0), f("CY", 2), f("CZ", 0)) + c.basis.z * 60; c.make_current()
