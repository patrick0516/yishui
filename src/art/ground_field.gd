extends RefCounted
## 室外地面改由 shader 畫（shaders/ground.gdshader，CHANGELOG 0.30.0）：這裡把地圖整理成一張每格一像素的資料圖給 shader。
##   R：地面種類（MATERIALS 的順序 ×16）。物件、門、人物站位底下照四周最多的地面。
##   G：離海的距離場，0.5 是海岸線；海裡往上加（越深越大），陸上往下減。shader 用線性取樣，海岸線就是平滑的曲線。
##   B：離路多近（路、村中心石板 1，往外每格少 0.25）。草離路越近越稀、越容易露出踩禿的泥地。
##   A：在村中心石板地裡面多深（外面 0，邊上 0.5，往內每格加 0.25）。shader 線性取樣後拿它畫圓滑的石板地邊界，邊上的石板陷進土裡、缺塊。
## 路的邊界也一樣拿 B 線性取樣來畫，所以路和石板地都不會是一格一格的直角。
## 地圖本身（擋路、物件）不受影響；戰鬥背景照舊用 AreaPainter 畫的圖。

const Area := preload("res://src/town/area_data.gd")
const Painter := preload("res://src/art/area_painter.gd")

## 地面字元 -> 種類編號（shader 裡的 MAT_*）。
const MATERIALS := {"\"": 0, ".": 1, ":": 2, ",": 3, "~": 4, "=": 5, "%": 6, "^": 7, "v": 8, "#": 9, "T": 0}
const DIRS := [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]


static func build(data: Dictionary) -> Image:
	var size := Area.size_of(data)
	var image := Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
	var marks := {}
	for y in size.y:
		for x in size.x:
			var here := Vector2i(x, y)
			var mark := Area.char_at(data, here)
			if not MATERIALS.has(mark):
				mark = Painter._terrain(data, here)
			marks[here] = mark
	var sea := _distance(size, func(c: Vector2i) -> bool: return marks[c] == "~")
	var land := _distance(size, func(c: Vector2i) -> bool: return marks[c] != "~")
	var road := _distance(size, func(c: Vector2i) -> bool: return marks[c] == "." or marks[c] == ":")
	var off_plaza := _distance(size, func(c: Vector2i) -> bool: return marks[c] != ":")
	for y in size.y:
		for x in size.x:
			var here := Vector2i(x, y)
			var mark: String = marks[here]
			var code := int(MATERIALS.get(mark, 0))
			var field := 0.5
			if mark == "~":
				field = 0.5 + minf(float(land[here]), 6.0) / 12.0 - 1.0 / 24.0
			else:
				field = 0.5 - minf(float(sea[here]), 6.0) / 12.0 + 1.0 / 24.0
			var wear := clampf(1.0 - float(road[here]) * 0.25, 0.0, 1.0)
			var depth := clampf(0.25 + float(off_plaza[here]) * 0.25, 0.0, 1.0) if mark == ":" else 0.0
			image.set_pixel(x, y, Color(code * 16.0 / 255.0, field, wear, depth))
	return image


## 每格到「符合條件的格子」的步數（四方向），符合的格子是 0。
static func _distance(size: Vector2i, hit: Callable) -> Dictionary:
	var dist := {}
	var frontier: Array[Vector2i] = []
	for y in size.y:
		for x in size.x:
			var c := Vector2i(x, y)
			if hit.call(c):
				dist[c] = 0
				frontier.append(c)
	var head := 0
	while head < frontier.size():
		var c: Vector2i = frontier[head]
		head += 1
		for d: Vector2i in DIRS:
			var n: Vector2i = c + d
			if n.x < 0 or n.y < 0 or n.x >= size.x or n.y >= size.y or dist.has(n):
				continue
			dist[n] = int(dist[c]) + 1
			frontier.append(n)
	for y in size.y:
		for x in size.x:
			if not dist.has(Vector2i(x, y)):
				dist[Vector2i(x, y)] = 99
	return dist
