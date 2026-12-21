extends RefCounted
## 美術第 12 批的場景零件、水面動畫、騎馬、看海的漁網近景（CHANGELOG 0.25.0）。

const Art := preload("res://src/art/art_library.gd")
const Painter := preload("res://src/art/area_painter.gd")
const Area := preload("res://src/town/area_data.gd")
const Parser := preload("res://src/story/story_parser.gd")
const SPEAKERS := {"narrator": "", "xiaoqi": "沈鐸"}


func test_prop_animation_frames() -> String:
	if Art.prop_image("tide_lantern_flame") == null:
		return ""  # 沒有圖時照靜態畫，不測
	var anim := Art.prop_anim("tide_lantern_flame")
	if anim.is_empty() or (anim["frames"] as Array).size() != 4 or anim["frame"] != Vector2i(32, 48):
		return "引潮燈火焰要讀成 4 格 32×48：%s" % [anim]
	if not Art.prop_anim("well").is_empty():
		return "沒有 json 的物件不該當成動畫"
	return ""


func test_scene_pieces_on_harbor() -> String:
	var data := Area.load_area("harbor")
	var props := Painter.props(data, 32)
	var by_id := {}
	for p: Dictionary in props:
		by_id[p["id"]] = p
	for id: String in ["banyan", "gate_arch", "islet", "fishing_boat_a", "fishing_boat_b", "smuggler_junk", "sea_lantern"]:
		if not by_id.has(id):
			return "白沙澳少了 %s" % id
	if by_id["net_rack_2"].get("art", "") != "net_rack_b" or by_id["back_path"].get("art", "") != "fallen_tree":
		return "共用圖的物件要帶 art"
	if float(by_id["islet"]["sort_y"]) > 0.0:
		return "外島要畫在所有人後面"
	if not by_id["sea_lantern"].get("bob", false):
		return "海上的燈要跟著浪起伏"
	# 只是畫面的東西不擋路、不能調查
	var map = Area.build_map(data)
	if map.object_at(Vector2i(1, 19)) == "gate_arch":
		return "牌坊不該變成可以調查的物件"
	if not map.is_blocked(Vector2i(20, 15)):
		return "大榕樹的樹幹要擋路"
	return ""


func test_lamp_pole_states() -> String:
	var data := Area.load_area("harbor")
	var pole := Area.object_info(data, "lamp_post")
	var arts: Array = []
	for v: Dictionary in pole.get("art_variants", []):
		arts.append(v["art"])
	if pole.get("art", "") != "lamp_pole_empty" or not ("lamp_pole_lit" in arts and "lamp_pole_fallen" in arts):
		return "燈柱要有空鉤、掛燈、被撞倒三種樣子"
	return ""


func test_water_frame_cells_are_open_sea() -> String:
	var data := Area.load_area("harbor")
	var cells := Painter.water_frame_cells(data)
	if Art.tile_frames("water_shallow") == null and Art.tile_frames("water_deep") == null:
		return ""
	var count := 0
	for tile_name: String in cells:
		for c: Vector2i in cells[tile_name]:
			count += 1
			for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				var n: Vector2i = c + d
				var size := Area.size_of(data)
				if n.x >= 0 and n.y >= 0 and n.x < size.x and n.y < size.y and Area.char_at(data, n) != "~":
					return "會動的水 %s 旁邊不是海" % [c]
	if count < 20:
		return "白沙澳外海應該有一片會動的水，只找到 %d 格" % count
	return ""


func test_ride_animation_names() -> String:
	var info := Art.anim_info("xiaoqi_ride")
	if info.is_empty():
		return ""
	if Art.anim_name(info, true) != "ride" or Art.anim_name(info, false) != "ride_idle":
		return "騎馬圖：跑用 ride、停著用 ride_idle"
	if Art.anim_name(info, true, "", Vector2i.DOWN) != "ride_down":
		return "騎馬往下跑用 ride_down"
	if Art.anim_name(Art.anim_info("hero"), true) == "ride":
		return "一般走路圖不受影響"
	return ""


func test_ride_and_net_view_directions() -> String:
	var text := "# 事件 t\n觸發：調查 x\n演出：騎馬 沈鐸\n演出：下馬 沈鐸 53,15\n演出：看海 4 漁網\n"
	var result := Parser.parse(text, SPEAKERS)
	if not result["errors"].is_empty():
		return str(result["errors"])
	var steps: Array = result["events"][0]["steps"]
	if steps[0] != {"direct": "ride", "actor": "xiaoqi"}:
		return "騎馬轉成 %s" % [steps[0]]
	if steps[1].get("direct", "") != "dismount" or steps[1].get("horse", []) != [53, 15]:
		return "下馬轉成 %s" % [steps[1]]
	if steps[2].get("foreground", "") != "net":
		return "看海 漁網 轉成 %s" % [steps[2]]
	var back := Parser.format(result["events"][0], SPEAKERS)
	for line: String in ["演出：騎馬 沈鐸", "演出：下馬 沈鐸 53,15", "演出：看海 4 漁網"]:
		if not back.contains(line):
			return "轉回劇本少了「%s」：\n%s" % [line, back]
	if Art.layer("near_net") != null and SeaView.layer_names("day", "net")[3] != "near_net":
		return "看海寫漁網時近景要換成 near_net"
	return ""
