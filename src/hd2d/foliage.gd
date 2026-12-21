extends RefCounted
## HD-2D 原型（docs/design/14）：程式產生的立體樹。樹冠是幾團變形的球（shaders/hd2d/foliage.gdshader 畫像素葉子），
## 樹幹、氣根是收尖的圓柱（shaders/hd2d/bark.gdshader）。等美術有正式模型再換。

const FOLIAGE := preload("res://shaders/hd2d/foliage.gdshader")
const BARK := preload("res://shaders/hd2d/bark.gdshader")

## 葉色：榕樹偏深綠、海邊松偏黛綠、林子遠處偏灰（空氣感另外交給霧）
const LEAVES := {
	"banyan": [Color8(26, 46, 40), Color8(44, 76, 50), Color8(80, 112, 56), Color8(140, 150, 74)],
	"pine": [Color8(28, 46, 44), Color8(46, 72, 60), Color8(78, 102, 72), Color8(128, 140, 92)],
	"bush": [Color8(36, 60, 42), Color8(62, 96, 54), Color8(112, 136, 66), Color8(160, 160, 84)],
}

static var _mats := {}


static func leaf_material(kind: String, seed := 0.0) -> ShaderMaterial:
	var key := "%s_%d" % [kind, int(seed * 10.0)]
	if _mats.has(key):
		return _mats[key]
	var m := ShaderMaterial.new()
	m.shader = FOLIAGE
	var c: Array = LEAVES.get(kind, LEAVES["bush"])
	m.set_shader_parameter("dark", c[0])
	m.set_shader_parameter("mid", c[1])
	m.set_shader_parameter("light", c[2])
	m.set_shader_parameter("tip", c[3])
	m.set_shader_parameter("seed", seed)
	_mats[key] = m
	return m


static func bark_material() -> ShaderMaterial:
	if _mats.has("bark"):
		return _mats["bark"]
	var m := ShaderMaterial.new()
	m.shader = BARK
	_mats["bark"] = m
	return m


static func blob(pos: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	s.radial_segments = 18
	s.rings = 10
	mi.mesh = s
	mi.position = pos
	mi.scale = size
	mi.material_override = mat
	return mi


## 從 a 到 b 的收尖圓柱（樹幹、枝、氣根）。
static func limb(a: Vector3, b: Vector3, r0: float, r1: float, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.bottom_radius = r0
	c.top_radius = r1
	c.height = a.distance_to(b)
	c.radial_segments = 8
	c.rings = 1
	mi.mesh = c
	mi.material_override = mat
	var up := (b - a).normalized()
	var basis := Basis()
	var side := up.cross(Vector3.FORWARD)
	if side.length() < 0.01:
		side = up.cross(Vector3.RIGHT)
	side = side.normalized()
	basis = Basis(side, up, side.cross(up)).orthonormalized()
	mi.transform = Transform3D(basis, (a + b) / 2.0)
	return mi


## 村中心的大榕樹：粗短樹幹＋板根，寬而扁的樹冠，冠下垂一排氣根。
static func banyan(base: Vector3, rng: RandomNumberGenerator) -> Node3D:
	var root := Node3D.new()
	root.name = "Banyan"
	var bark := bark_material()
	var leaf := leaf_material("banyan", 0.3)
	root.add_child(limb(base, base + Vector3(0.1, 3.4, -0.2), 0.95, 0.6, bark))
	for i in 6:
		var a := TAU * i / 6.0 + 0.3
		var d := Vector3(cos(a), 0.0, sin(a))
		root.add_child(limb(base + d * 1.7 + Vector3(0, -0.05, 0), base + d * 0.3 + Vector3(0, 1.4, 0), 0.32, 0.38, bark))
	# 大枝
	var tops: Array[Vector3] = []
	for i in 5:
		var a := -PI + PI * (i + 0.5) / 5.0 + rng.randf_range(-0.2, 0.2)
		var tip := base + Vector3(cos(a) * 4.2, 5.4 + rng.randf_range(-0.3, 0.5), sin(a) * 1.6 - 0.6)
		root.add_child(limb(base + Vector3(0, 3.0, -0.2), tip, 0.38, 0.16, bark))
		tops.append(tip)
	# 樹冠
	var crown := [
		[Vector3(0, 6.6, -0.6), Vector3(3.4, 1.8, 2.6)],
		[Vector3(-3.2, 6.0, -0.2), Vector3(2.4, 1.5, 2.0)],
		[Vector3(3.3, 6.1, -0.3), Vector3(2.5, 1.5, 2.1)],
		[Vector3(-1.4, 7.4, -1.2), Vector3(2.2, 1.4, 1.8)],
		[Vector3(1.7, 7.5, -1.0), Vector3(2.3, 1.4, 1.9)],
		[Vector3(-4.8, 5.4, 0.3), Vector3(1.4, 1.0, 1.4)],
		[Vector3(4.9, 5.5, 0.2), Vector3(1.5, 1.0, 1.4)],
		[Vector3(0.2, 5.6, 1.2), Vector3(2.6, 1.1, 1.4)],
		[Vector3(-2.4, 5.5, 1.0), Vector3(1.6, 0.9, 1.2)],
		[Vector3(2.6, 5.5, 1.0), Vector3(1.6, 0.9, 1.2)],
	]
	for c: Array in crown:
		root.add_child(blob(base + c[0], c[1], leaf))
	# 氣根：從冠底垂下，有幾根落地
	for i in 22:
		var x := rng.randf_range(-4.6, 4.6)
		var z := rng.randf_range(-1.2, 1.4)
		var top := base + Vector3(x, 5.0 - absf(x) * 0.12, z)
		var length := rng.randf_range(1.2, 4.8)
		var bottom := top - Vector3(rng.randf_range(-0.1, 0.1), length, 0)
		bottom.y = maxf(bottom.y, base.y)
		root.add_child(limb(bottom, top, 0.025 if bottom.y > base.y + 0.05 else 0.05, 0.035, bark))
	return root


## 一般的樹：一根幹、兩三團冠。kind = pine / bush。
static func tree(base: Vector3, height: float, rng: RandomNumberGenerator, kind := "pine") -> Node3D:
	var root := Node3D.new()
	var leaf := leaf_material(kind, float(rng.randi_range(0, 3)) * 0.1)
	var lean := Vector3(rng.randf_range(-0.4, 0.4), 0.0, rng.randf_range(-0.2, 0.2))
	var top := base + Vector3(0, height * 0.72, 0) + lean
	root.add_child(limb(base, top, 0.16 * height / 3.0 + 0.06, 0.08, bark_material()))
	var n := rng.randi_range(2, 4)
	for i in n:
		var off := Vector3(rng.randf_range(-0.8, 0.8), rng.randf_range(-0.3, 0.6) + float(i) * 0.25, rng.randf_range(-0.4, 0.4)) * height / 3.0
		var r := rng.randf_range(0.7, 1.1) * height / 3.0
		root.add_child(blob(top + off, Vector3(r * 1.25, r * 0.75, r), leaf))
	return root


static func bush(base: Vector3, size: float, rng: RandomNumberGenerator) -> MeshInstance3D:
	return blob(base + Vector3(0, size * 0.45, 0), Vector3(size, size * 0.65, size * 0.85), leaf_material("bush", float(rng.randi_range(0, 3)) * 0.1))
