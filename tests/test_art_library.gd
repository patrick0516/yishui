extends RefCounted
## 正式美術的載入規則（ADR 0010）：尺寸可設定、走路圖怎麼切、角色怎麼站在格子裡。

const Art := preload("res://src/art/art_library.gd")
const Screen := preload("res://src/core/screen.gd")
const Town := preload("res://scenes/town/town.gd")


func test_default_sizes_follow_decision() -> String:
	if Art.actor_size("hero") != Vector2i(64, 96):
		return "主角應是 64×96（ADR 0013），拿到 %s" % Art.actor_size("hero")
	if Art.actor_size("cat") != Vector2i(48, 48):
		return "貓應是 48×48"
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
	var rect := Art.actor_rect("hero", 48)
	if rect != Rect2(-8, -48, 64, 96):
		return "64×96 的人在 48 格裡應該腳踩格子底、左右各超出 8 像素，拿到 %s" % rect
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
	var pixels := Vector2(Town.MAP_SIZE * Town.CELL_SIZE)
	if pixels.x <= Screen.SIZE.x or pixels.y <= Screen.SIZE.y:
		return "漁港地圖 %s 不比畫面大，就不需要捲動了" % pixels
	return ""


func test_lighting_presets_complete() -> String:
	var presets: Dictionary = (load("res://scenes/town/town_lighting.gd") as GDScript).call("load_presets")
	var keys := ["ambient", "lantern_color", "lantern_energy", "lantern_radius", "window_color", "window_energy", "window_radius", "fog_alpha"]
	for id in ["day", "dusk", "night"]:
		if not presets.has(id):
			return "少了光影預設 %s" % id
		for key: String in keys:
			if not presets[id].has(key):
				return "光影預設 %s 少了 %s" % [id, key]
	if not presets.has(Town.LIGHTING_PRESET):
		return "漁港用的預設 %s 不存在" % Town.LIGHTING_PRESET
	return ""


func test_round2_hero_art_is_wired() -> String:
	if not Art.has_sheet("hero"):
		return "主角走路圖 assets/sprites/actors/hero.png 沒有載入"
	var frame := Art.actor_frame("hero", Vector2i.RIGHT, 0) as AtlasTexture
	if frame == null or frame.region != Rect2(0, 192, 64, 96):
		return "主角朝右的站立圖應該切在第 3 列"
	if Art.bust("hero") == null or Art.portrait("hero") == null or Art.cg("harbor_dusk") == null:
		return "主角立繪、頭像或開場漁港插圖沒有載入"
	if Art.bust("old_fisher") != null:
		return "沒有立繪的人應回傳 null"
	return ""
