extends RefCounted
## 正式美術的載入規則（ADR 0010）：尺寸可設定、走路圖怎麼切、角色怎麼站在格子裡。

const Art := preload("res://src/art/art_library.gd")
const Screen := preload("res://src/core/screen.gd")
const Area := preload("res://src/town/area_data.gd")


func test_default_sizes_follow_decision() -> String:
	if Art.actor_size("hero") != Vector2i(64, 96):
		return "主角應是 64×96（ADR 0013），拿到 %s" % Art.actor_size("hero")
	if Art.actor_size("cat") != Vector2i(32, 32):
		return "貓應是 32×32（漁港開場設計書）"
	if Art.tile_size() != Screen.CELL:
		return "每格大小和畫面規格不一致"
	return ""


func test_size_can_be_changed_by_config() -> String:
	var cfg := {
		"actor_frame_size": [64, 96], "animal_frame_size": [48, 48],
		"actors": {"boss": {"frame_size": [96, 128]}},
	}
	if Art.frame_size_for("hero", cfg) != Vector2i(64, 96):
		return "改成 64×96 後主角尺寸沒跟著變"
	if Art.frame_size_for("cat", cfg) != Vector2i(48, 48):
		return "動物尺寸沒跟著變"
	if Art.frame_size_for("boss", cfg) != Vector2i(96, 128):
		return "個別角色的尺寸沒有生效"
	return ""


func test_sheet_rows_and_columns() -> String:
	var size := Vector2i(32, 48)
	if Art.frame_rect(Vector2i.DOWN, 0, size, 4) != Rect2i(0, 0, 32, 48):
		return "朝下站立應在左上角"
	if Art.frame_rect(Vector2i.LEFT, 2, size, 4) != Rect2i(64, 48, 32, 48):
		return "朝左第 2 幀位置不對"
	if Art.frame_rect(Vector2i.UP, 1, size, 4) != Rect2i(32, 144, 32, 48):
		return "朝上第 1 幀位置不對"
	if Art.frame_rect(Vector2i.RIGHT, 4, size, 4) != Rect2i(32, 96, 32, 48):
		return "走路幀超過欄數要繞回第 1 欄"
	return ""


func test_atlas_cuts_from_sheet() -> String:
	var img := Image.create(128, 192, false, Image.FORMAT_RGBA8)
	var sheet := ImageTexture.create_from_image(img)
	var frame := Art.atlas_frame(sheet, Vector2i.RIGHT, 1, Vector2i(32, 48), 4)
	if frame.region != Rect2(32, 96, 32, 48) or frame.atlas != sheet:
		return "切出來的區域不對：%s" % frame.region
	return ""


func test_actor_stands_on_cell_bottom() -> String:
	var rect := Art.actor_rect("hero", 32)
	if rect != Rect2(-16, -64, 64, 96):
		return "64×96 的人在 32 格裡應該腳踩格子底、左右各超出 16 像素，拿到 %s" % rect
	return ""


func test_placeholder_used_when_no_art() -> String:
	if Art.has_sheet("old_fisher"):
		return "repo 裡還沒有陳老漢的正式圖，這個測試要更新"
	if Art.actor_frame("old_fisher", Vector2i.DOWN, 0) == null or Art.actor_frame("cat", Vector2i.LEFT, 1) == null:
		return "沒有正式圖時要回傳佔位圖"
	if Art.background("harbor") != null:
		return "沒有正式背景時應回傳 null"
	return ""


func test_town_is_bigger_than_screen() -> String:
	var pixels := Vector2(Area.size_of(Area.load_area("harbor")) * Screen.CELL)
	if pixels.x <= Screen.SIZE.x or pixels.y <= Screen.SIZE.y:
		return "漁港地圖 %s 不比畫面大，就不需要捲動了" % pixels
	return ""


func test_lighting_presets_complete() -> String:
	var presets: Dictionary = (load("res://scenes/town/town_lighting.gd") as GDScript).call("load_presets")
	var keys := ["ambient", "lantern_color", "lantern_energy", "lantern_radius", "window_color", "window_energy", "window_radius", "fog_alpha"]
	for id in ["dawn", "day", "dusk", "night", "dawn2"]:
		if not presets.has(id):
			return "少了光影預設 %s" % id
		for key: String in keys:
			if not presets[id].has(key):
				return "光影預設 %s 少了 %s" % [id, key]
	return ""


func test_round2_hero_art_is_wired() -> String:
	if not Art.has_sheet("hero") or not Art.has_anim("hero"):
		return "主角動畫圖 assets/sprites/actors/hero.png 與 hero.json 沒有載入"
	if Art.bust("hero") == null or Art.portrait("hero") == null or Art.cg("harbor_dusk") == null:
		return "主角立繪、頭像或開場漁港插圖沒有載入"
	if Art.bust("old_fisher") != null or Art.has_anim("old_fisher"):
		return "沒有立繪或動畫的人應回傳 null／false"
	return ""


func test_anim_frames_follow_json() -> String:
	var info := Art.anim_info("hero")
	if Art.anim_frame_rect(info, false, 0.0) != Rect2i(0, 0, 64, 96):
		return "待機第 0 格應在左上角"
	if Art.anim_frame_rect(info, false, 0.26) != Rect2i(64, 0, 64, 96):
		return "待機每秒 4 格，0.26 秒應是第 1 格"
	if Art.anim_frame_rect(info, true, 0.0) != Rect2i(0, 96, 64, 96):
		return "走路第 0 格應在第 2 列開頭（第 8 格）"
	if Art.anim_frame_rect(info, true, 0.75) != Rect2i(448, 96, 64, 96):
		return "走路每秒 10 格，0.75 秒應是走路第 7 格"
	if Art.anim_frame_rect(info, true, 0.85) != Rect2i(0, 96, 64, 96):
		return "走路 8 格播完要從頭"
	return ""




## 每一支遊戲腳本都要能載入（測試不一定會跑到場景腳本，打錯字要在這裡就抓到）。
func test_every_script_compiles() -> String:
	var bad: Array = []
	for root: String in ["res://scenes", "res://src"]:
		var dirs: Array = [root]
		while not dirs.is_empty():
			var dir: String = dirs.pop_back()
			for sub: String in DirAccess.get_directories_at(dir):
				dirs.append(dir.path_join(sub))
			for file: String in DirAccess.get_files_at(dir):
				if file.get_extension() == "gd":
					var script := load(dir.path_join(file)) as GDScript
					if script == null or not script.can_instantiate():
						bad.append(dir.path_join(file))
	return "" if bad.is_empty() else "載不進來：%s" % [bad]
