class_name CombatBoard
extends RefCounted
## 戰鬥棋盤：地形、移動成本、控制區、亮暗、著火格和招式範圍（ADR 0017，docs/design/09 第 3.3 節）。

const DIRS: Array[Vector2i] = [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.DOWN, Vector2i.UP]

var size: Vector2i = Vector2i(12, 8)
var tiles: Dictionary = {}           # Vector2i → 地形 id
var lights: Array = []               # [{cell, radius}]
var dark_rule: bool = false
var fires: Dictionary = {}           # Vector2i → {owner, left}


func load_from(battle: Dictionary) -> void:
	var rows: Array = battle.get("terrain", [])
	size = Vector2i(String(rows[0]).length() if rows.size() > 0 else 0, rows.size())
	var legend: Dictionary = battle.get("legend", {})
	tiles.clear()
	lights.clear()
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			var entry: Variant = legend.get(row[x], "stone")
			var tile_id: String = entry if entry is String else String(entry.get("tile", "stone"))
			tiles[Vector2i(x, y)] = tile_id
			if entry is Dictionary and entry.has("light_radius"):
				lights.append({"cell": Vector2i(x, y), "radius": int(entry["light_radius"])})
	dark_rule = bool(battle.get("dark_rule", false))


func in_bounds(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < size.x and c.y < size.y


func tile_info(c: Vector2i) -> Dictionary:
	return DataLibrary.terrain(tiles.get(c, "stone"))


func blocked(c: Vector2i) -> bool:
	return not in_bounds(c) or bool(tile_info(c).get("blocked", false))


func cost(c: Vector2i) -> int:
	return int(tile_info(c).get("cost", 1))


func shallow(c: Vector2i) -> bool:
	return tiles.get(c, "") == "shallow"


func lit(c: Vector2i) -> bool:
	if not dark_rule:
		return true
	for l: Dictionary in lights:
		var d: Vector2i = c - l["cell"]
		if maxi(absi(d.x), absi(d.y)) <= int(l["radius"]):
			return true
	return false


static func manhattan(a: Vector2i, b: Vector2i) -> int:
	return absi(a.x - b.x) + absi(a.y - b.y)


static func step_toward(from: Vector2i, to: Vector2i) -> Vector2i:
	var d := to - from
	if absi(d.x) >= absi(d.y) and d.x != 0:
		return Vector2i(signi(d.x), 0)
	if d.y != 0:
		return Vector2i(0, signi(d.y))
	return Vector2i.RIGHT


## 方位：攻擊者相對目標面向的正、側、背。掩燈中的人不會被背擊。
static func side_of(attacker_cell: Vector2i, target: Fighter) -> String:
	var v := attacker_cell - target.cell
	var f := target.facing
	var dot := v.x * f.x + v.y * f.y
	var cross := v.x * f.y - v.y * f.x
	var result := "side"
	if dot > 0:
		result = "front"
	elif dot < 0 and absi(dot) >= absi(cross):
		result = "back"
	if result == "back" and target.immune_back():
		result = "side"
	return result


## 能走到的格子和花的移動點數。控制區：進入敵人上下左右必須停下；
## 一開始就在控制區裡的人，第一步多花 1 點。可以穿過同伴但不能停在同伴格上。
func reachable(f: Fighter, fighters: Array, ignore_zoc: bool = false) -> Dictionary:
	var allies := {}
	var foes := {}
	for o: Fighter in fighters:
		if o == f or not o.alive():
			continue
		if o.team == f.team:
			allies[o.cell] = true
		else:
			foes[o.cell] = true
	var zoc := {}
	if not ignore_zoc:
		for c: Vector2i in foes:
			for d in DIRS:
				zoc[c + d] = true
	var extra_first := int(DataLibrary.balance().get("zoc_leave_extra_cost", 1)) if zoc.has(f.cell) else 0
	var mv := f.move_points()
	var best := {f.cell: 0}
	var frontier: Array = [f.cell]
	while not frontier.is_empty():
		var bi := 0
		for i in frontier.size():
			if best[frontier[i]] < best[frontier[bi]]:
				bi = i
		var c: Vector2i = frontier[bi]
		frontier.remove_at(bi)
		if c != f.cell and zoc.has(c):
			continue
		for d in DIRS:
			var n := c + d
			if blocked(n) or foes.has(n):
				continue
			var nc: int = best[c] + cost(n) + (extra_first if c == f.cell else 0)
			if nc <= mv and nc < int(best.get(n, 1 << 20)):
				best[n] = nc
				frontier.append(n)
	var out := {}
	for c: Vector2i in best:
		if c == f.cell or not allies.has(c):
			out[c] = best[c]
	return out


## 從 target 往外的步數地圖（不看人，只看地形），給「朝目標走」用。
func distance_map(target: Vector2i) -> Dictionary:
	var dist := {target: 0}
	var q: Array = [target]
	var i := 0
	while i < q.size():
		var c: Vector2i = q[i]
		i += 1
		for d in DIRS:
			var n := c + d
			if blocked(n) or dist.has(n):
				continue
			dist[n] = dist[c] + 1
			q.append(n)
	return dist


## 站在 cell 用 skill 能打到的組合。每個組合：
## {targets:[Fighter], dir:Vector2i, land:Vector2i(突進落點), aim:Vector2i}
func strikes(f: Fighter, cell: Vector2i, skill_id: String, fighters: Array) -> Array:
	var sk: Dictionary = Fighter.skill_data(skill_id)
	var shape: String = sk.get("shape", "single")
	var at := {}
	var occupied := {}
	for o: Fighter in fighters:
		if not o.alive() or o == f:
			continue
		occupied[o.cell] = true
		if o.team != f.team and not o.untargetable():
			at[o.cell] = o
	var out: Array = []
	var min_targets := int(sk.get("min_targets", 1))
	if min_targets > 1:
		var listed := _strikes_any(f, cell, skill_id, fighters, shape, at, occupied, sk)
		return listed.filter(func(s: Dictionary) -> bool: return (s["targets"] as Array).size() >= min_targets)
	return _strikes_any(f, cell, skill_id, fighters, shape, at, occupied, sk)


func _strikes_any(_f: Fighter, cell: Vector2i, _skill_id: String, _fighters: Array, shape: String, at: Dictionary, occupied: Dictionary, sk: Dictionary) -> Array:
	var out: Array = []
	match shape:
		"single":
			for d in DIRS:
				if at.has(cell + d):
					out.append({"targets": [at[cell + d]], "dir": d, "land": cell, "aim": cell + d})
		"line2":
			for d in DIRS:
				for k in [1, 2]:
					var c: Vector2i = cell + d * k
					if blocked(c):
						break
					if at.has(c):
						out.append({"targets": [at[c]], "dir": d, "land": cell, "aim": c})
						break
					if occupied.has(c):
						break
		"row3":
			for d in DIRS:
				var front: Vector2i = cell + d
				var perp := Vector2i(d.y, d.x)
				var hit: Array = []
				for c: Vector2i in [front, front + perp, front - perp]:
					if at.has(c):
						hit.append(at[c])
				if not hit.is_empty():
					out.append({"targets": hit, "dir": d, "land": cell, "aim": front})
		"around8":
			var hit: Array = []
			for dx in [-1, 0, 1]:
				for dy in [-1, 0, 1]:
					var c := cell + Vector2i(dx, dy)
					if c != cell and at.has(c):
						hit.append(at[c])
			if not hit.is_empty():
				out.append({"targets": hit, "dir": Vector2i.ZERO, "land": cell, "aim": cell})
		"around24":
			# 身邊兩圈（5×5 去掉自己）
			var hit2: Array = []
			for dx in range(-2, 3):
				for dy in range(-2, 3):
					var c := cell + Vector2i(dx, dy)
					if c != cell and at.has(c):
						hit2.append(at[c])
			if not hit2.is_empty():
				out.append({"targets": hit2, "dir": Vector2i.ZERO, "land": cell, "aim": cell})
		"area5":
			# 指定一格（曼哈頓距離 reach 以內），打它周圍 5×5
			var reach := int(sk.get("reach", 3))
			for ax in range(-reach, reach + 1):
				for ay in range(-reach, reach + 1):
					var aim := cell + Vector2i(ax, ay)
					if absi(ax) + absi(ay) > reach or not in_bounds(aim):
						continue
					var hit5: Array = []
					for dx in range(-2, 3):
						for dy in range(-2, 3):
							if at.has(aim + Vector2i(dx, dy)):
								hit5.append(at[aim + Vector2i(dx, dy)])
					if not hit5.is_empty():
						out.append({"targets": hit5, "dir": step_toward(cell, aim) if aim != cell else Vector2i.ZERO, "land": cell, "aim": aim})
		"pierce":
			# 直線衝過去，路上的敵人全中，停在最後一個人背後那格（要空著）
			var reach_p := int(sk.get("reach", 5))
			for d in DIRS:
				var hitp: Array = []
				for k in range(1, reach_p + 1):
					var c: Vector2i = cell + d * k
					if not in_bounds(c) or blocked(c):
						break
					if at.has(c):
						hitp.append(at[c])
						continue
					if occupied.has(c):
						break
					if not hitp.is_empty():
						out.append({"targets": hitp.duplicate(), "dir": d, "land": c, "aim": c - d})
						break
		"ranged":
			for c: Vector2i in at:
				var dd := manhattan(c, cell)
				if dd >= 2 and dd <= 5:
					out.append({"targets": [at[c]], "dir": step_toward(cell, c), "land": cell, "aim": c})
		"dash":
			for d in DIRS:
				for k in [2, 3, 4]:
					var c: Vector2i = cell + d * k
					var clear := true
					for j in range(1, k):
						var p: Vector2i = cell + d * j
						if blocked(p) or occupied.has(p):
							clear = false
							break
					if not clear:
						break
					if at.has(c):
						out.append({"targets": [at[c]], "dir": d, "land": c - d, "aim": c})
						break
		_:
			pass
	return out


## 站在 cell 用 skill 可能打到的格子（不看那裡有沒有人；突進要中間沒擋、遠程 2 到 5 格）。給敵人威脅範圍用。
func skill_area(cell: Vector2i, skill_id: String) -> Array:
	var shape: String = Fighter.skill_data(skill_id).get("shape", "single")
	var out: Array = []
	match shape:
		"single":
			for d in DIRS:
				out.append(cell + d)
		"line2":
			for d in DIRS:
				for k in [1, 2]:
					var c: Vector2i = cell + d * k
					if blocked(c):
						break
					out.append(c)
		"around24":
			for dx in range(-2, 3):
				for dy in range(-2, 3):
					if dx != 0 or dy != 0:
						out.append(cell + Vector2i(dx, dy))
		"area5":
			var r := int(Fighter.skill_data(skill_id).get("reach", 3)) + 2
			for dx in range(-r, r + 1):
				for dy in range(-r, r + 1):
					if (dx != 0 or dy != 0) and absi(dx) + absi(dy) <= r + 2:
						out.append(cell + Vector2i(dx, dy))
		"pierce":
			for d in DIRS:
				for k in range(1, int(Fighter.skill_data(skill_id).get("reach", 5)) + 1):
					if blocked(cell + d * k):
						break
					out.append(cell + d * k)
		"row3", "around8":
			for dx in [-1, 0, 1]:
				for dy in [-1, 0, 1]:
					if dx != 0 or dy != 0:
						out.append(cell + Vector2i(dx, dy))
		"ranged":
			for dx in range(-5, 6):
				for dy in range(-5, 6):
					var dd := absi(dx) + absi(dy)
					if dd >= 2 and dd <= 5:
						out.append(cell + Vector2i(dx, dy))
		"dash":
			for d in DIRS:
				for k in [2, 3, 4]:
					var clear := true
					for j in range(1, k):
						if blocked(cell + d * j):
							clear = false
							break
					if not clear:
						break
					out.append(cell + d * k)
	return out.filter(func(c: Vector2i) -> bool: return in_bounds(c) and not blocked(c))


## 一個人的威脅範圍：move 走得到的格子（含原地），attack 走到那些格子後招式打得到、但走不到的格子。
func threat(f: Fighter, fighters: Array) -> Dictionary:
	var move: Dictionary = reachable(f, fighters)
	move[f.cell] = 0
	var attack := {}
	for c: Vector2i in move:
		for s: String in f.skills:
			if String(Fighter.skill_data(s).get("shape", "single")) == "self":
				continue
			for a: Vector2i in skill_area(c, s):
				if not move.has(a):
					attack[a] = true
	return {"move": move.keys(), "attack": attack.keys()}


func adjacent_enemy(f: Fighter, cell: Vector2i, fighters: Array) -> bool:
	for o: Fighter in fighters:
		if o.alive() and o.team != f.team and manhattan(o.cell, cell) == 1:
			return true
	return false


func free_cell(c: Vector2i, fighters: Array) -> bool:
	if blocked(c):
		return false
	for o: Fighter in fighters:
		if o.alive() and o.cell == c:
			return false
	return true


func nearest_free(c: Vector2i, fighters: Array) -> Vector2i:
	if free_cell(c, fighters):
		return c
	var dist := distance_map(c)
	var best := c
	var bd := 1 << 20
	for n: Vector2i in dist:
		if free_cell(n, fighters) and (dist[n] < bd or (dist[n] == bd and [n.y, n.x] < [best.y, best.x])):
			bd = dist[n]
			best = n
	return best
