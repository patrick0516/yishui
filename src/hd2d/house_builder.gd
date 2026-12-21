extends RefCounted
## HD-2D 原型（docs/design/12）：用程式搭簡單的唐風房子當灰模，等桌機的 glb 模型（assets/models/<id>/）來了就換掉。
## - 牆身：方盒，側面和背面貼程式產生的白灰牆＋木框（顏色取自那棟房子的牆圖層）。
## - 正面：直接貼 2D 版的牆圖層（assets/sprites/buildings/<id>_wall.png），門窗、盆栽都是畫好的像素。
## - 屋頂：懸山頂，坡面微凹，瓦頂屋角微微翹起（茅草頂不翹），貼屋頂圖層中段裁出來的瓦／草。
## - 屋脊：一條深色的長條，瓦頂兩端加翹起的脊頭。
## 一格 = 1 單位 = 32 像素；地圖的 (x, y) 格 = 3D 的 (x, z)，南邊（往畫面下方）是 +z。

const PX := 1.0 / 32.0
const BUILDINGS := "res://assets/sprites/buildings/"

## 每棟房子的形體參數：ridge 屋脊高（牆頂以上）、overhang 出簷、upturn 屋角起翹、thatch 是否茅草。
const STYLE := {
	"shop": {"ridge": 2.0, "overhang": 0.75, "upturn": 0.45, "thatch": false},
	"chen": {"ridge": 1.9, "overhang": 0.6, "upturn": 0.0, "thatch": true},
	"zheng": {"ridge": 1.9, "overhang": 0.65, "upturn": 0.3, "thatch": false},
	"zhou": {"ridge": 1.7, "overhang": 0.6, "upturn": 0.25, "thatch": false},
	"wang": {"ridge": 1.6, "overhang": 0.5, "upturn": 0.0, "thatch": true},
	"shrine": {"ridge": 2.4, "overhang": 0.8, "upturn": 0.6, "thatch": false},
	"net_shed": {"ridge": 2.1, "overhang": 0.7, "upturn": 0.0, "thatch": true},
}


static func build(id: String, rect: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "House_" + id
	var style: Dictionary = STYLE.get(id, STYLE["shop"])
	var wall_img: Image = load(BUILDINGS + id + "_wall.png").get_image()
	var roof_img: Image = load(BUILDINGS + id + "_roof.png").get_image()
	var wall_box := wall_img.get_used_rect()
	var roof_box := roof_img.get_used_rect()
	# 寬：牆圖層實際寬度（像素）換成單位，置中在占地裡；深：占地格數
	var x0 := float(rect[0])
	var z0 := float(rect[1])
	var w_cells := float(rect[2])
	var d_cells := float(rect[3])
	var width := minf(float(wall_box.size.x) * PX, w_cells)
	var height := float(wall_box.size.y) * PX * 0.92  # 牆圖底下有一點地面，扣掉
	var cx := x0 + w_cells / 2.0
	var front_z := z0 + d_cells
	var depth := maxf(2.5, d_cells - 0.3)
	var back_z := front_z - depth
	var plaster := _plaster_color(wall_img, wall_box)
	var wood := _wood_color(wall_img, wall_box)

	# 牆身
	var body := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(width - 0.1, height, depth - 0.06)
	body.mesh = box
	body.position = Vector3(cx, height / 2.0, back_z + depth / 2.0 - 0.03)
	body.material_override = _wall_material(plaster, wood, height)
	root.add_child(body)

	# 正面：2D 牆圖層（含門窗、盆栽）
	var face := Sprite3D.new()
	face.texture = load(BUILDINGS + id + "_wall.png")
	face.pixel_size = PX
	face.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	face.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	face.shaded = true
	face.centered = true
	face.region_enabled = true
	face.region_rect = Rect2(wall_box)
	face.position = Vector3(cx, float(wall_box.size.y) * PX / 2.0 - 0.06, front_z + 0.01)
	face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(face)

	# 屋頂
	var roof_tex := _roof_texture(roof_img, roof_box)
	var roof := _roof_mesh(cx, width, back_z, front_z, height, style)
	var roof_mi := MeshInstance3D.new()
	roof_mi.mesh = roof
	var rmat := StandardMaterial3D.new()
	rmat.albedo_texture = roof_tex
	rmat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	rmat.roughness = 0.9 if style["thatch"] else 0.7
	rmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	roof_mi.material_override = rmat
	root.add_child(roof_mi)

	# 山牆（兩側三角形）
	var gable := MeshInstance3D.new()
	gable.mesh = _gable_mesh(cx, width - 0.1, back_z, front_z, height, float(style["ridge"]) * 0.92)
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = plaster.darkened(0.06)
	gmat.roughness = 0.95
	gmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	gable.material_override = gmat
	root.add_child(gable)

	# 屋脊
	var ridge_y := height + float(style["ridge"])
	var ridge_col := _avg_dark(roof_img, roof_box)
	var ridge_len := width + 2.0 * float(style["overhang"]) - 0.2
	root.add_child(_box(Vector3(cx, ridge_y + 0.08, (back_z + front_z) / 2.0), Vector3(ridge_len, 0.28 if not style["thatch"] else 0.34, 0.36), ridge_col))
	if not style["thatch"] and float(style["upturn"]) > 0.0:
		for side: float in [-1.0, 1.0]:
			var tip := _box(Vector3(cx + side * ridge_len / 2.0, ridge_y + 0.3, (back_z + front_z) / 2.0), Vector3(0.24, 0.5, 0.3), ridge_col.darkened(0.1))
			tip.rotation.z = -side * 0.5
			root.add_child(tip)
	# 簷下的木椽陰影帶（從畫面上看得到的簷口厚度）
	var fascia_z := front_z + float(style["overhang"])
	root.add_child(_box(Vector3(cx, height - 0.22, front_z + 0.12), Vector3(width, 0.18, 0.22), wood.darkened(0.25)))
	return root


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
	var nx := 24
	var nt := 10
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
				var y := wall_h + ridge_h - ridge_h * 1.16 * pow(t, 0.78)
				var corner := pow(smoothstep(0.55, 1.0, xn), 2.0) * pow(t, 2.5)
				y += up * corner
				z += slope * up * 0.35 * corner
				row.append(Vector3(x, y, z))
			grid.append(row)
		for i in nx:
			for j in nt:
				var a: Vector3 = grid[i][j]
				var b: Vector3 = grid[i + 1][j]
				var c: Vector3 = grid[i + 1][j + 1]
				var d: Vector3 = grid[i][j + 1]
				var ua := float(i) / nx
				var ub := float(i + 1) / nx
				var va := float(j) / nt
				var vb := float(j + 1) / nt
				# 貼圖：橫向每 3 單位重複一次，縱向一整坡
				var su := half * 2.0 / 3.0
				var quad := [[a, Vector2(ua * su, va)], [b, Vector2(ub * su, va)], [c, Vector2(ub * su, vb)], [d, Vector2(ua * su, vb)]]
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


## 屋頂貼圖：從屋頂圖層中段裁一條（避開兩端的翹角和屋脊）。
static func _roof_texture(img: Image, box: Rect2i) -> ImageTexture:
	var x0 := box.position.x + int(box.size.x * 0.28)
	var x1 := box.position.x + int(box.size.x * 0.72)
	var y0 := box.position.y + int(box.size.y * 0.18)
	var y1 := box.position.y + int(box.size.y * 0.86)
	var crop := img.get_region(Rect2i(x0, y0, x1 - x0, y1 - y0))
	crop.convert(Image.FORMAT_RGBA8)
	# 透明的像素補成旁邊的顏色，免得屋頂破洞
	for y in crop.get_height():
		var last := Color(0.3, 0.32, 0.36)
		for x in crop.get_width():
			var c := crop.get_pixel(x, y)
			if c.a < 0.5:
				crop.set_pixel(x, y, last)
			else:
				crop.set_pixel(x, y, Color(c.r, c.g, c.b, 1.0))
				last = c
	return ImageTexture.create_from_image(crop)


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
