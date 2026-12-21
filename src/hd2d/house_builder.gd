extends RefCounted
## HD-2D 原型（docs/design/14）：用程式搭簡單的唐風房子當灰模，等桌機的 glb 模型（assets/models/<id>/）來了就換掉。
## - 牆身：方盒，側面和背面貼程式產生的白灰牆＋木框（顏色取自那棟房子的牆圖層）。
## - 正面：直接貼 2D 版的牆圖層（assets/sprites/buildings/<id>_wall.png），門窗、盆栽都是畫好的像素。
## - 屋頂：懸山頂，坡面微凹，瓦頂屋角微微翹起（茅草頂不翹），貼屋頂圖層中段裁出來的瓦／草。
## - 屋脊：一條深色的長條，瓦頂兩端加翹起的脊頭。
## 一格 = 1 單位 = 32 像素；地圖的 (x, y) 格 = 3D 的 (x, z)，南邊（往畫面下方）是 +z。

const PX := 1.0 / 32.0
const BUILDINGS := "res://assets/sprites/buildings/"

## 每棟房子的形體參數：ridge 屋脊高（牆頂以上）、overhang 出簷、upturn 屋角起翹、thatch 是否茅草。
## 唐風：屋頂坡度平緩（屋脊不高）、出簷深、只有屋角微微起翹；瓦頂屋脊兩端是鴟尾。
const STYLE := {
	"shop": {"ridge": 1.5, "overhang": 1.0, "upturn": 0.22, "thatch": false},
	"chen": {"ridge": 1.6, "overhang": 0.7, "upturn": 0.0, "thatch": true},
	"zheng": {"ridge": 1.45, "overhang": 0.95, "upturn": 0.2, "thatch": false},
	"zhou": {"ridge": 1.35, "overhang": 0.9, "upturn": 0.18, "thatch": false},
	"wang": {"ridge": 1.4, "overhang": 0.6, "upturn": 0.0, "thatch": true},
	"shrine": {"ridge": 1.8, "overhang": 1.15, "upturn": 0.3, "thatch": false},
	"net_shed": {"ridge": 1.7, "overhang": 0.8, "upturn": 0.0, "thatch": true},
}
const PLINTH := 0.22  # 台基高（唐代房子都坐在一層石台上）
const PIXEL_CARD := preload("res://shaders/hd2d/pixel_card.gdshader")


static func build(id: String, rect: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "House_" + id
	var style: Dictionary = STYLE.get(id, STYLE["shop"])
	var thatch: bool = style["thatch"]
	var wall_img: Image = load(BUILDINGS + id + "_wall.png").get_image()
	var wall_box := wall_img.get_used_rect()
	# 寬：牆圖層實際寬度（像素）換成單位，置中在占地裡；深：占地格數
	var x0 := float(rect[0])
	var z0 := float(rect[1])
	var w_cells := float(rect[2])
	var d_cells := float(rect[3])
	var width := minf(float(wall_box.size.x) * PX, w_cells)
	var height := float(wall_box.size.y) * PX * 0.9
	var cx := x0 + w_cells / 2.0
	var front_z := z0 + d_cells - 0.15
	var depth := maxf(2.5, d_cells - 0.45)
	var back_z := front_z - depth
	var plaster := _plaster_color(wall_img, wall_box)
	var wood := _wood_color(wall_img, wall_box)
	root.set_meta("rect", Rect2(cx - width / 2.0 - 1.0, back_z - 1.0, width + 2.0, depth + 2.0))
	root.set_meta("height", height + PLINTH + float(style["ridge"]))
	var fade: Array[BaseMaterial3D] = []

	# 台基：一層石台，比牆寬一圈
	root.add_child(_box(Vector3(cx, PLINTH / 2.0, back_z + depth / 2.0 + 0.1), Vector3(width + 0.5, PLINTH, depth + 0.7), Color8(132, 126, 112)))
	# 牆身
	var body := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(width - 0.1, height, depth - 0.06)
	body.mesh = box
	body.position = Vector3(cx, PLINTH + height / 2.0, back_z + depth / 2.0 - 0.03)
	var wmat := _wall_material(plaster, wood, height)
	body.material_override = wmat
	fade.append(wmat)
	root.add_child(body)

	# 正面：2D 牆圖層（含門窗、盆栽），像素紙片 shader
	var face := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(wall_box.size) * PX
	face.mesh = quad
	var fmat := ShaderMaterial.new()
	fmat.shader = PIXEL_CARD
	var crop := wall_img.get_region(wall_box)
	fmat.set_shader_parameter("tex", ImageTexture.create_from_image(crop))
	face.material_override = fmat
	face.position = Vector3(cx, PLINTH + float(wall_box.size.y) * PX / 2.0 - 0.1, front_z + 0.01)
	face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(face)

	# 屋頂
	var roof_mi := MeshInstance3D.new()
	roof_mi.mesh = _roof_mesh(cx, width, back_z, front_z, PLINTH + height, style)
	var rmat := StandardMaterial3D.new()
	rmat.albedo_texture = _thatch_texture() if thatch else _tile_texture()
	rmat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	rmat.roughness = 0.95 if thatch else 0.75
	rmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	roof_mi.material_override = rmat
	fade.append(rmat)
	root.add_child(roof_mi)

	# 山牆（兩側三角形）
	var gable := MeshInstance3D.new()
	gable.mesh = _gable_mesh(cx, width - 0.1, back_z, front_z, PLINTH + height, float(style["ridge"]) * 0.9)
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = plaster.darkened(0.05)
	gmat.roughness = 0.95
	gmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	gable.material_override = gmat
	fade.append(gmat)
	root.add_child(gable)

	# 屋脊、鴟尾
	var top := PLINTH + height + float(style["ridge"])
	var ridge_col := Color8(120, 104, 72) if thatch else Color8(40, 46, 56)
	var ridge_len := width + 2.0 * float(style["overhang"]) - 0.5
	var mid_z := (back_z + front_z) / 2.0
	var ridge := _box(Vector3(cx, top + 0.1, mid_z), Vector3(ridge_len, 0.26 if not thatch else 0.36, 0.34), ridge_col)
	fade.append(ridge.material_override)
	root.add_child(ridge)
	if not thatch:
		for side: float in [-1.0, 1.0]:
			# 鴟尾：屋脊兩端往上、往內彎的魚尾形（兩段方塊疊出來）
			var a := _box(Vector3(cx + side * (ridge_len / 2.0 - 0.1), top + 0.42, mid_z), Vector3(0.22, 0.62, 0.3), ridge_col.darkened(0.15))
			a.rotation.z = side * 0.28
			var b := _box(Vector3(cx + side * (ridge_len / 2.0 - 0.32), top + 0.78, mid_z), Vector3(0.16, 0.3, 0.24), ridge_col.darkened(0.15))
			b.rotation.z = side * 0.95
			root.add_child(a)
			root.add_child(b)
			fade.append(a.material_override)
			fade.append(b.material_override)
	# 簷口封檐板（看得到出簷的厚度）與簷下暗帶
	var ov := float(style["overhang"])
	var eave_y := PLINTH + height + float(style["ridge"]) - float(style["ridge"]) * 1.16 - 0.06
	var board := _box(Vector3(cx, eave_y, front_z + ov - 0.02), Vector3(width + ov * 1.6, 0.12, 0.08), wood.darkened(0.35))
	root.add_child(board)
	fade.append(board.material_override)
	root.set_meta("fade", fade)
	return root


## 鏡頭和主角之間被房子擋住時，整棟變半透明（用像素網點的 alpha hash，不會像玻璃一樣看到裡面的面）。
static func set_faded(house: Node3D, faded: bool) -> void:
	if bool(house.get_meta("faded", false)) == faded:
		return
	house.set_meta("faded", faded)
	for m: BaseMaterial3D in house.get_meta("fade", []):
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_HASH if faded else BaseMaterial3D.TRANSPARENCY_DISABLED
		m.albedo_color.a = 0.45 if faded else 1.0


static func _box(pos: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.position = pos
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.85
	mi.material_override = m
	return mi


## 屋頂網格：沿 x 分 NX 段、沿坡分 NT 段；坡面微凹（靠屋脊陡、靠簷口緩），瓦頂屋角往上翹。
static func _roof_mesh(cx: float, width: float, back_z: float, front_z: float, wall_h: float, style: Dictionary) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ov := float(style["overhang"])
	var ridge_h := float(style["ridge"])
	var up := float(style["upturn"])
	var half := width / 2.0 + ov
	var mid_z := (back_z + front_z) / 2.0
	var nx := int(ceil(half * 2.0 / 0.125))
	var nt := 12
	for slope: float in [1.0, -1.0]:  # 1 = 前坡（朝南、朝鏡頭），-1 = 後坡
		var eave_z: float = (front_z + ov) if slope > 0.0 else (back_z - ov)
		var grid := []
		for i in nx + 1:
			var u := float(i) / nx
			var x := cx - half + u * half * 2.0
			var xn := absf(u * 2.0 - 1.0)
			var row := []
			for j in nt + 1:
				var t := float(j) / nt  # 0 屋脊 -> 1 簷口
				var z := lerpf(mid_z, eave_z, t)
				var y := wall_h + ridge_h - ridge_h * 1.16 * pow(t, 0.72)
				var corner := pow(smoothstep(0.6, 1.0, xn), 2.0) * pow(t, 2.5)
				y += up * corner
				z += slope * up * 0.5 * corner
				# 瓦壟：橫向每 0.25 單位一道凸起（茅草頂起伏小）
				if not style["thatch"]:
					y += 0.05 * (0.5 + 0.5 * cos(TAU * x / 0.25))
				else:
					y += 0.03 * sin(x * 7.0 + t * 3.0)
				row.append(Vector3(x, y, z))
			grid.append(row)
		var slope_len := Vector2(eave_z - mid_z, ridge_h * 1.16).length()
		for i in nx:
			for j in nt:
				var a: Vector3 = grid[i][j]
				var b: Vector3 = grid[i + 1][j]
				var c: Vector3 = grid[i + 1][j + 1]
				var d: Vector3 = grid[i][j + 1]
				var ua := a.x
				var ub := b.x
				var va := float(j) / nt * slope_len
				var vb := float(j + 1) / nt * slope_len
				var quad := [[a, Vector2(ua, va)], [b, Vector2(ub, va)], [c, Vector2(ub, vb)], [d, Vector2(ua, vb)]]
				var order := [0, 1, 2, 0, 2, 3] if slope > 0.0 else [0, 2, 1, 0, 3, 2]
				for k in order:
					st.set_uv(quad[k][1])
					st.add_vertex(quad[k][0])
	st.generate_normals()
	return st.commit()


static func _gable_mesh(cx: float, width: float, back_z: float, front_z: float, wall_h: float, ridge_h: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var mid_z := (back_z + front_z) / 2.0
	for side: float in [-1.0, 1.0]:
		var x := cx + side * width / 2.0
		var pts := [Vector3(x, wall_h, back_z), Vector3(x, wall_h + ridge_h, mid_z), Vector3(x, wall_h, front_z)]
		if side > 0.0:
			pts.reverse()
		for p in pts:
			st.add_vertex(p)
	st.generate_normals()
	return st.commit()


## 側牆、背牆的貼圖：白灰底加一點不勻的斑，上下有木樑，左右有柱。
static func _wall_material(plaster: Color, wood: Color, height: float) -> StandardMaterial3D:
	var w := 64
	var h := int(height * 32.0)
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for y in h:
		for x in w:
			var c := plaster
			var n := rng.randf()
			if n < 0.08:
				c = c.darkened(0.06)
			elif n > 0.95:
				c = c.lightened(0.04)
			# 下半截踢腳（泥水濺上去的髒）
			if y > h - 10:
				c = c.darkened(0.12 + 0.02 * float(y - (h - 10)))
			# 上樑、下樑、柱
			if y < 6 or (y >= h - 14 and y < h - 10) or x < 4 or (x >= 30 and x < 33):
				c = wood.darkened(0.08 if (x + y) % 5 == 0 else 0.0)
			img.set_pixel(x, y, c)
	var tex := ImageTexture.create_from_image(img)
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(0.5, 1.0 / height, 0.5)
	m.uv1_offset = Vector3(0.0, 0.5, 0.0)
	m.roughness = 0.95
	return m


## 唐代的黛瓦：一壟一壟的筒瓦（8 像素一壟 = 0.25 單位），每 11 像素一排，排頭一道亮邊（瓦當壓著下一排）。
## 一張圖 = 1×1 單位，屋頂網格的 UV 用世界尺寸，重複鋪。
static func _tile_texture() -> ImageTexture:
	var img := Image.create(32, 33, true, Image.FORMAT_RGBA8)
	var dark := Color8(34, 40, 50)
	var body := Color8(64, 74, 88)
	var lit := Color8(98, 110, 124)
	var lip := Color8(132, 142, 150)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for y in 33:
		for x in 32:
			var cx := x % 8
			var cy := y % 11
			var c := body
			if cx <= 1:
				c = dark
			elif cx == 3 or cx == 4:
				c = lit
			elif cx == 7:
				c = body.darkened(0.25)
			if cy == 0:
				c = lip if cx > 1 else dark.lightened(0.2)
			elif cy == 10:
				c = dark
			if rng.randf() < 0.06:
				c = c.darkened(0.12)
			img.set_pixel(x, y, c)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


## 茅草：直向的草束，深淺交錯，每排草尾有一道陰影。
static func _thatch_texture() -> ImageTexture:
	var img := Image.create(32, 32, true, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var cols := [Color8(122, 98, 62), Color8(150, 122, 78), Color8(176, 148, 96), Color8(98, 78, 50)]
	var strand := []
	for x in 32:
		strand.append(rng.randi_range(0, 3))
	for y in 32:
		for x in 32:
			var k: int = strand[x]
			if (y + x * 3) % 16 == 0:
				k = 3
			var c: Color = cols[k]
			if y % 16 > 13:
				c = c.darkened(0.25)
			img.set_pixel(x, y, c)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


static func _plaster_color(img: Image, box: Rect2i) -> Color:
	# 牆圖層裡最亮、最多的那一群顏色當白灰
	var best := Color(0.87, 0.83, 0.74)
	var counts := {}
	for y in range(box.position.y, box.end.y, 2):
		for x in range(box.position.x, box.end.x, 2):
			var c := img.get_pixel(x, y)
			if c.a < 0.9 or c.get_luminance() < 0.6:
				continue
			var key := Color8(int(c.r8 / 8) * 8, int(c.g8 / 8) * 8, int(c.b8 / 8) * 8)
			counts[key] = counts.get(key, 0) + 1
	var top := 0
	for k: Color in counts:
		if counts[k] > top:
			top = counts[k]
			best = k
	return best


static func _wood_color(img: Image, box: Rect2i) -> Color:
	var sum := Color(0, 0, 0, 0)
	var n := 0
	for y in range(box.position.y, box.end.y, 2):
		for x in range(box.position.x, box.end.x, 2):
			var c := img.get_pixel(x, y)
			if c.a < 0.9:
				continue
			if c.r > c.b * 1.25 and c.get_luminance() > 0.18 and c.get_luminance() < 0.45:
				sum += c
				n += 1
	if n == 0:
		return Color8(110, 74, 46)
	return Color(sum.r / n, sum.g / n, sum.b / n)


static func _avg_dark(img: Image, box: Rect2i) -> Color:
	var sum := Color(0, 0, 0, 0)
	var n := 0
	for y in range(box.position.y, box.end.y, 2):
		for x in range(box.position.x, box.end.x, 2):
			var c := img.get_pixel(x, y)
			if c.a > 0.9 and c.get_luminance() < 0.35:
				sum += c
				n += 1
	if n == 0:
		return Color(0.2, 0.22, 0.25)
	return Color(sum.r / n, sum.g / n, sum.b / n)
