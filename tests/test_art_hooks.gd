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
