extends RefCounted
## 美術接口：特效表、特殊動作的選法、地圖物件依劇情出現或換樣子。

const Art := preload("res://src/art/art_library.gd")
const Painter := preload("res://src/art/area_painter.gd")


func test_vfx_table_covers_every_skill() -> String:
	var table := Art.vfx_table()
	var effects: Dictionary = table.get("effects", {})
	if effects.size() != 28:
		return "設計書 09 第 6.3 節有 28 組特效，表裡有 %d" % effects.size()
	for id: String in effects:
		var e: Dictionary = effects[id]
		if (e.get("size", []) as Array).size() != 2 or int(e.get("frames", 0)) < 1:
			return "%s 要有 size 和 frames" % id
	for skill: String in table["skills"]:
		if not effects.has(table["skills"][skill]):
			return "招式 %s 對到不存在的特效" % skill
	for f: String in DirAccess.get_files_at("res://data/martial_arts"):
		if f.get_extension() != "json":
			continue
		var art: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/martial_arts/" + f))
		for sk: Dictionary in art.get("skills", []):
			if not table["skills"].has(sk["id"]):
				return "招式 %s 沒有對應特效" % sk["id"]
	return ""


func test_pose_picks_named_animation() -> String:
	var info := {"frame_width": 64, "frame_height": 96, "hframes": 4, "animations": {
		"idle": {"frames": [0], "fps": 1}, "walk": {"frames": [1], "fps": 1},
		"carry_walk": {"frames": [2], "fps": 1}, "attack": {"frames": [3], "fps": 1}}}
	if Art.anim_frame_rect(info, true, 0.0, "carry").position.x != 128:
		return "扛筐走路要用 carry_walk"
	if Art.anim_frame_rect(info, false, 0.0, "carry").position.x != 0:
		return "沒有 carry_idle 時站著照舊用 idle"
	if Art.anim_frame_rect(info, false, 0.0, "attack").position.x != 192:
		return "attack 要用 attack"
	if Art.anim_frame_rect(info, true, 0.0, "nothing").position.x != 64:
		return "沒有的動作照舊用 walk"
	return ""


func test_story_objects_carry_conditions() -> String:
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/harbor.json"))
	var props := Painter.props(map, 32)
	var found := {}
	for p: Dictionary in props:
		found[p["id"]] = p
	if not found.has("shuttlecock") or not found["shuttlecock"].has("when"):
		return "毽子要在劇情到了才畫"
	if not found.has("kitten_nest") or not found["kitten_nest"].has("when"):
		return "小貓要找到後才畫"
	if found.has("rusty_trident"):
		return "沒有 when 的隱藏要素不畫"
	if not found["leaky_sampan"].has("art_variants"):
		return "舢板修好要換圖"
	return ""


func test_seaview_direction_roundtrip() -> String:
	var Parser := load("res://src/story/story_parser.gd")
	var result: Dictionary = Parser.parse("# 事件 t\n觸發：調查 lookout_top\n演出：看海 3\n", {"narrator": ""})
	if not result["errors"].is_empty():
		return str(result["errors"])
	var step: Dictionary = result["events"][0]["steps"][0]
	if step.get("direct", "") != "seaview" or float(step["seconds"]) != 3.0:
		return "看海轉成 %s" % [step]
	if SeaView.layer_names("dawn2") != ["sky_dawn2", "far", "mist_thick", "near"]:
		return "第二天清晨要用濃霧那層"
	return ""


func test_damage_digits_mapping() -> String:
	var Battle := load("res://scenes/battle/battle.gd")
	var cases := {"-31": ["-31", 0], "暴擊 -40": ["暴-40", 1], "格擋 -12": ["擋-12", 0], "閃開": ["閃", 2], "+48": ["+48", 2]}
	for text: String in cases:
		var g: Dictionary = Battle._popup_glyphs(text)
		if g.get("glyphs", "") != cases[text][0] or g.get("row", -1) != cases[text][1]:
			return "%s 轉成 %s" % [text, g]
	if not Battle._popup_glyphs("背擊").is_empty():
		return "字型沒有的字要回傳空的（照舊寫字）"
	return ""


func test_tile_table_covers_map_terrain() -> String:
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/art/tiles.json"))
	for mark: String in ["\"", ".", ",", "=", "~", "%", "^", "#"]:
		if not table["outdoor"].has(mark):
			return "戶外地面「%s」沒有對應圖塊名" % mark
	return ""


func test_path_pieces_pick_and_rotate() -> String:
	var Battle: GDScript = load("res://scenes/battle/battle.gd")
	var got: Array = Battle.path_pieces([Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(2, 1)])
	var want := [["start", 0], ["straight", 0], ["turn", 0], ["head", 1]]
	for i in want.size():
		if got[i]["piece"] != want[i][0] or got[i]["turns"] != want[i][1]:
			return "第 %d 格應該是 %s 轉 %d，結果 %s 轉 %d" % [i, want[i][0], want[i][1], got[i]["piece"], got[i]["turns"]]
	var up: Array = Battle.path_pieces([Vector2i(0, 2), Vector2i(0, 1), Vector2i(0, 0)])
	if up[0]["turns"] != 3 or up[1]["turns"] != 1 or up[2]["turns"] != 3:
		return "往上走：起點和箭頭要轉 3 次、直線轉 1 次"
	# 四種轉彎：轉完的圖（接左邊和下面）要剛好接到這格的兩邊
	for path: Array in [[Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, 0)], [Vector2i(1, 0), Vector2i(1, 1), Vector2i(2, 1)],
			[Vector2i(2, 1), Vector2i(1, 1), Vector2i(1, 2)], [Vector2i(1, 2), Vector2i(1, 1), Vector2i(0, 1)]]:
		var turn: Dictionary = Battle.path_pieces(path)[1]
		var a: Vector2i = Battle._rotate_cw(Vector2i.LEFT, turn["turns"])
		var b: Vector2i = Battle._rotate_cw(Vector2i.DOWN, turn["turns"])
		if turn["piece"] != "turn" or not (turn["links"].has(a) and turn["links"].has(b)):
			return "轉彎 %s 轉 %d 次接不上" % [str(path), turn["turns"]]
	return ""


func test_blend_layers_and_corners() -> String:
	if Painter.blend_layers([3, 3, 4, 4]) != [[4, 12]]:
		return "上兩格泥路、下兩格草：草這層的位元要是 4+8"
	if not Painter.blend_layers([-1, 2, 2, 2]).is_empty():
		return "只有一種會交界的地面時不用畫"
	if Painter.blend_layers([0, 1, 2, 2]) != [[1, 14], [2, 12]]:
		return "三種地面要從下往上一層一層畫"
	if Painter.blend_value(12, 0.3, 0.0) != 0.0 or Painter.blend_value(12, 0.3, 1.0) != 1.0 or Painter.blend_value(15, 0.5, 0.5) != 1.0:
		return "交界內插算錯"
	return ""


func test_blend_hides_grid_seam() -> String:
	# 上兩排泥路、下兩排草：交界那一排像素不該是一條直線，也不能動到格子中間
	var data := {"rows": ["....", "....", "\"\"\"\"", "\"\"\"\""]}
	var img := Painter.ground_image(data, 32)
	var greens := 0
	var heights := {}
	for x in img.get_width():
		var top := 64
		for y in range(48, 72):
			var c := img.get_pixel(x, y)
			if c.g > c.r + 0.02 or c.v < 0.42:   # 草色或交界的暗線
				top = y
				break
		heights[top] = true
		for y in range(8, 24):
			var c := img.get_pixel(x, y)
			if c.g > c.r + 0.02:
				greens += 1
	if heights.size() < 3:
		return "草和泥路的交界還是一條直線"
	if greens > 0:
		return "交界畫到格子中間去了"
	# 碼頭石不參加交界：旁邊是草也不能長進去
	var pier := {"rows": ["\"=", "\"="]}
	var p_img := Painter.ground_image(pier, 32)
	for y in 64:
		for x in range(32, 64):
			var c := p_img.get_pixel(x, y)
			if c.g > c.r + 0.05:
				return "草長進碼頭石裡了"
	return ""


func test_preview_card_stays_off_fighters() -> String:
	var Hud: GDScript = load("res://scenes/battle/battle_hud.gd")
	var size := Vector2(220, 110)
	for anchor: Vector2 in [Vector2(576, 144), Vector2(240, 300), Vector2(720, 420), Vector2(400, 96)]:
		var avoid := Rect2(anchor + Vector2(-48, -48), Vector2(48, 96))   # 出手的人站在目標左邊
		var at: Vector2 = Hud.card_position(anchor, size, [avoid])
		var r := Rect2(at, size)
		if r.intersects(avoid) or r.intersects(Rect2(anchor + Vector2(0, -48), Vector2(48, 96))):
			return "目標在 %s 時，預覽卡蓋到人了" % str(anchor)
		if r.position.x < 188 or r.end.x > 772 or r.end.y > 464:
			return "目標在 %s 時，預覽卡跑出棋盤中間" % str(anchor)
	return ""


func test_battle_marks_helpers() -> String:
	var Battle: GDScript = load("res://scenes/battle/battle.gd")
	if Battle.foot_ring_name("player", false) != "foot_player" or Battle.foot_ring_name("enemy", false) != "foot_enemy" \
			or Battle.foot_ring_name("enemy", true) != "foot_active":
		return "腳下圈的圖名選錯"
	var a := Fighter.new()
	a.cell = Vector2i(2, 3)
	var b := Fighter.new()
	b.cell = Vector2i(4, 3)
	var cells: Array = Battle.strike_cells([{"targets": [a]}, {"targets": [a, b]}])
	if cells != [Vector2i(2, 3), Vector2i(4, 3)]:
		return "招式範圍要列出所有打得到的格子、不重複：%s" % str(cells)
	return ""


func test_ground_image_cached() -> String:
	var data := {"rows": ["..\"", "\"\".", ",,~"]}
	if Painter.ground_image(data, 32) != Painter.ground_image(data, 32):
		return "同一張地圖應該只算一次"
	if Painter.ground_image(data, 32) == Painter.ground_image(data, 48):
		return "不同格子大小不能共用"
	return ""


func test_actor_art_wiring() -> String:
	var Battle: GDScript = load("res://scenes/battle/battle.gd")
	if Battle.art_variant("pirate_blade", "blade_a") != "pirate_blade" or Battle.art_variant("pirate_blade", "blade_b") != "pirate_blade_b":
		return "第二個刀手要用第二配色"
	if Battle.art_variant("pirate_fork", "fork_b") != "pirate_fork":
		return "沒有第二配色的人照原圖"
	# 劇本動作做完留著的姿勢，要記得是哪個動作、什麼時候開始（倒地圖才知道播到哪）
	var stage := StageActions.new()
	stage.start("old_fisher", "fall", Vector2.ZERO, null, 1.0)
	if stage.current("old_fisher") != {"action": "fall", "t0": 1.0}:
		return "倒地進行中要回報動作"
	stage.offset("old_fisher", 5.0, 32)
	if stage.current("old_fisher").get("action", "") != "fall":
		return "倒地做完要留著，動作圖才會停在最後一格"
	return ""


func test_building_art_and_roof_layers() -> String:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/harbor.json"))
	for b: Dictionary in data["buildings"]:
		var id: String = b["id"]
		if Art.building_image(id) == null:
			return "房子 %s 沒有正式圖" % id
		if Art.building_image(id + "_roof") == null or Art.building_image(id + "_wall") == null:
			return "房子 %s 少了屋頂或牆的分層圖" % id
	var prop := {"kind": "building", "id": "zheng", "rect": Rect2(448, 640, 352, 160), "cell": 32}
	var place := Painter.building_sprite_rect(prop)
	var tex := Art.building_image("zheng")
	if place.end != Vector2(800, 800) or place.size.x != 352 or not is_equal_approx(place.size.y, tex.get_height() * 352.0 / tex.get_width()):
		return "房子的圖要寬度對齊占地、底邊對齊、照圖的長寬比算高度：%s" % str(place)
	prop["rect"] = Rect2(672, 960, 528, 240)   # 戰鬥地圖每格 48
	if not is_equal_approx(Painter.building_sprite_rect(prop).size.y, tex.get_height() * 528.0 / tex.get_width()):
		return "戰鬥地圖每格 48 時房子高度要跟著寬度放大"
	return ""


## 斜俯視分層房子（CHANGELOG 0.32.0）：圖裡的 base 點對到占地左下角；每格 48 時整張放大 1.5 倍。
func test_layered_building_placement() -> String:
	var layout := {"base": [40, 200], "footprint": [7, 4]}
	var rect := Rect2(640, 736, 224, 128)   # 占地 (20,23) 起 7×4 格
	var place := Painter.layered_place(layout, rect, Vector2(300, 240), 32)
	if place.position != Vector2(600, 664) or place.size != Vector2(300, 240):
		return "分層房子的位置不對：%s" % str(place)
	var big := Painter.layered_place(layout, Rect2(960, 1104, 336, 192), Vector2(300, 240), 48)
	if big.position != Vector2(900, 996) or big.size != Vector2(450, 360):
		return "每格 48 時分層房子要整張放大 1.5 倍：%s" % str(big)
	return ""


## 有分層圖的房子：layout.json 的占地格數要跟地圖上的占地一樣（側牆、碰撞範圍才對得上），base 點要在圖裡面。
func test_layered_buildings_match_footprint() -> String:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/harbor.json"))
	for b: Dictionary in data["buildings"]:
		var layers := Art.building_layers(b["id"])
		if layers.is_empty():
			continue
		var layout: Dictionary = layers["layout"]
		var fp: Array = layout.get("footprint", [])
		if fp.size() != 2 or int(fp[0]) != int(b["rect"][2]) or int(fp[1]) != int(b["rect"][3]):
			return "房子 %s 的分層圖占地 %s 跟地圖 %s 對不上" % [b["id"], str(fp), str(b["rect"])]
		if layers.get("front") == null or layers.get("roof") == null:
			return "房子 %s 的分層圖少了正面牆或屋頂" % b["id"]
		var size: Vector2 = layers["merged"].get_size()
		var base: Array = layout.get("base", [-1, -1])
		if float(base[0]) < 0 or float(base[1]) <= 0 or float(base[0]) > size.x or float(base[1]) > size.y:
			return "房子 %s 的 base 點 %s 不在圖裡" % [b["id"], str(base)]
	return ""
