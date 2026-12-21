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
	# 第一批正式動作圖（12/21）之後，主要角色都有圖；劇本裡只出聲音的倭寇甲還沒有，要退回佔位圖
	for id in ["hero", "old_fisher", "fisher_wife", "lookout", "stranger", "xiaoqi", "pirate_blade", "cat"]:
		if not Art.has_anim(id):
			return "%s 的正式動作圖沒有載入" % id
	if Art.has_sheet("wokou_a"):
		return "倭寇甲還沒有正式圖，這個測試要更新"
	if Art.actor_frame("wokou_a", Vector2i.DOWN, 0) == null:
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
	for id in ["fisher_wife", "old_fisher", "lookout", "stranger"]:
		if Art.bust(id) == null or Art.portrait(id) == null:
			return "%s 的立繪或頭像沒有載入" % id
	if Art.bust("wokou_a") != null:
		return "沒有立繪的人應回傳 null（對話框改用頭像）"
	return ""


func test_anim_frames_follow_json() -> String:
	# 照 hero.json 自己寫的格子表驗算（美術每批都可能改格數、fps，測試不寫死排法）
	var info := Art.anim_info("hero")
	var anims: Dictionary = info["animations"]
	var cols := int(info["hframes"])
	var size := Vector2i(int(info["frame_width"]), int(info["frame_height"]))
	var at := func(index: int) -> Rect2i: return Rect2i(Vector2i(index % cols, index / cols) * size, size)
	for anim_name: String in ["idle", "walk"]:
		var a: Dictionary = anims[anim_name]
		var frames: Array = a["frames"]
		var step := 1.0 / float(a["fps"])
		var moving := anim_name == "walk"
		if Art.anim_frame_rect(info, moving, 0.0) != at.call(int(frames[0])):
			return "%s 第 0 格位置不對" % anim_name
		if Art.anim_frame_rect(info, moving, step * 1.5) != at.call(int(frames[1 % frames.size()])):
			return "%s 每秒 %s 格，1.5 格的時間應是第 1 格" % [anim_name, a["fps"]]
		if Art.anim_frame_rect(info, moving, step * (frames.size() + 0.5)) != at.call(int(frames[0])):
			return "%s 播完要從頭" % anim_name
	if Art.anim_name(info, true, "", Vector2i.DOWN) != "walk_down" or Art.anim_name(info, false, "", Vector2i.UP) != "idle_up":
		return "朝下、朝上要用正面、背面那組"
	if not Art.anim_is_frontal("walk_down") or Art.anim_is_frontal("walk"):
		return "只有正面、背面不翻轉"
	# 倒地只播一次，停在最後一格（第三輪起是 96×64 的躺平寬格）
	var down: Dictionary = anims["down"]
	var lay := Art.anim_layout(info, "down")
	var last_index := int(down["frames"][-1])
	var cols_down: int = lay["columns"]
	var wide: Vector2i = lay["size"]
	var last := Rect2i(Vector2i(lay["origin"]) + Vector2i(last_index % cols_down, last_index / cols_down) * wide, wide)
	if Art.anim_frame_rect(info, false, 0.0, "down", Vector2i.RIGHT, 30.0) != last:
		return "倒地（loop false）播完要停在最後一格"
	if Art.anim_frame_rect(info, false, 0.0, "down", Vector2i.RIGHT, 0.0) == last:
		return "倒地剛開始不該已經是最後一格"
	var expected := float(Art._distinct_frames(down["frames"]).size()) / float(down["fps"])
	if absf(Art.anim_seconds("hero", "down") - expected) > 0.01:
		return "倒地播一次的時間算錯"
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


## 一段動畫可以有自己的格子大小：躺平的倒地 96×64，腳底對到一般 64×96 格子的腳底。
func test_wide_frame_animation() -> String:
	var info := {"frame_width": 64, "frame_height": 96, "hframes": 8, "pivot": {"x": 32, "y": 95},
		"animations": {"idle": {"frames": [0, 1], "fps": 3},
			"fall": {"frame_width": 96, "frame_height": 64, "origin": [0, 864], "frames": [0, 1, 2, 2, 2], "fps": 6,
				"loop": false, "pivot": {"x": 48, "y": 60}}}}
	if Art.anim_frame_rect(info, false, 0.0, "fall", Vector2i.RIGHT, 0.4) != Rect2i(192, 864, 96, 64):
		return "倒地第 3 格應在 (192, 864)、96×64"
	if Art.anim_frame_rect(info, false, 0.0, "fall", Vector2i.RIGHT, 9.0) != Rect2i(192, 864, 96, 64):
		return "播完停在最後一格"
	if Art.anim_place(info, "fall", Rect2(100, 200, 64, 96)) != Rect2(84, 235, 96, 64):
		return "躺平的圖腳底要對到一般格子的腳底：%s" % str(Art.anim_place(info, "fall", Rect2(100, 200, 64, 96)))
	if Art.anim_place(info, "idle", Rect2(100, 200, 64, 96)) != Rect2(100, 200, 64, 96):
		return "一般動畫位置不變"
	if Art.anim_frame_rect(info, false, 0.0) != Rect2i(0, 0, 64, 96):
		return "一般動畫的格子不變"
	if absf(Art.anim_pivot_x(info, Rect2(100, 200, 64, 96)) - 132.0) > 0.01:
		return "左右翻的軸在腳底"
	return ""


## 戰鬥的教學提示框：上方會蓋到人就放到下方。
func test_story_bar_avoids_units() -> String:
	var Hud: GDScript = load("res://scenes/battle/battle_hud.gd")
	var free: Rect2 = Hud.story_rect(1, 560, [Rect2(400, 300, 48, 96)])
	if free.position.y != 60:
		return "上方沒人時放上方"
	var top_unit := Rect2(600, 40, 48, 96)
	var moved: Rect2 = Hud.story_rect(1, 560, [top_unit])
	if moved.intersects(top_unit) or moved.position.y <= 60:
		return "上方有人時要移到下方"
	return ""
