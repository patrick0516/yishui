extends RefCounted
## 選單、存讀檔、難度：存檔摘要、最近的存檔、在城鎮吃東西、選單各頁列得出來、讀檔回到對的地方。

const State := preload("res://src/core/game_state.gd")


func _with_state(fn: Callable) -> String:
	var saved := GameState.data
	GameState.data = State.new()
	var result: String = fn.call()
	GameState.data = saved
	return result


func test_summary_of_state() -> String:
	var s := State.new()
	s.town_area = "harbor"
	s.set_flag("time_of_day", "dusk")
	s.set_flag("money", 12)
	s.set_flag("difficulty", "hard")
	s.set_flag("combat_party", {"hero": {"level": 3, "exp": 5}})
	var info := SaveSystem.summary_of(s)
	if info["place"] != "白沙澳" or info["time"] != "黃昏" or info["level"] != 3 or info["money"] != 12 or info["difficulty"] != "武林高手":
		return "摘要不對：%s" % [info]
	s.pending_battle = "harbor_raid"
	if SaveSystem.summary_of(s)["place"] != "白沙澳・開戰前":
		return "開戰前的自動存檔要標出來"
	return ""


func test_save_load_roundtrip_and_latest() -> String:
	return _with_state(func() -> String:
		for slot: int in [0, 1, 2, 3]:
			DirAccess.remove_absolute(ProjectSettings.globalize_path(SaveSystem.slot_path(slot)))
		if SaveSystem.latest_slot() != -1:
			return "沒有存檔時 latest_slot 要是 -1"
		GameState.data.set_flag("money", 5)
		SaveSystem.save_slot(2)
		GameState.data.set_flag("money", 99)
		if SaveSystem.latest_slot() != 2:
			return "最近的是第 2 格"
		if SaveSystem.load_slot(2) != OK or int(GameState.get_flag("money", 0)) != 5:
			return "讀回來錢要是 5"
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SaveSystem.slot_path(2)))
		return "")


func test_use_item_in_town() -> String:
	return _with_state(func() -> String:
		var s := GameState.data
		s.hero_max_hp = 138
		s.hero_hp = 100
		StateChanges.add_item(s, "dried_fish", 1)
		GameMenu.use_item("dried_fish")
		if s.hero_hp != 120 or StateChanges.item_count(s, "dried_fish") != 0:
			return "魚乾回 20：%d" % s.hero_hp
		StateChanges.add_item(s, "jinchuang_yao", 1)
		GameMenu.use_item("jinchuang_yao")
		if s.hero_hp != 138:
			return "金創藥回 35%%，不超過上限：%d" % s.hero_hp
		if GameMenu.use_item("jinchuang_yao") != "" or StateChanges.item_count(s, "jinchuang_yao") != 0:
			return "沒有就不能用"
		StateChanges.add_item(s, "jinchuang_yao", 1)
		GameMenu.use_item("jinchuang_yao")
		if StateChanges.item_count(s, "jinchuang_yao") != 1:
			return "氣血滿的時候不吃"
		return "")


func test_menu_tabs_build() -> String:
	return _with_state(func() -> String:
		var s := GameState.data
		s.set_flag("woke_up", true)
		s.set_flag("met_old_fisher", true)
		StateChanges.add_item(s, "broken_rope", 1)
		var menu := GameMenu.new()
		menu.open(GameMenu.TOWN_TABS)
		var problem := ""
		if menu.rows.size() != 1 or menu.rows[0]["text"] != "斷繩（回燈結）":
			problem = "背包要有斷繩：%s" % [menu.rows]
		menu.switch_tab(1)
		var names := menu.rows.map(func(r: Dictionary) -> String: return r["text"])
		if problem.is_empty() and (names[0] != "無名" or not names.has("阿蘭嫂") or not names.has("陳老漢") or names.has("沈鐸")):
			problem = "人物頁：%s" % [names]
		menu.switch_tab(4)
		menu.index = 2
		menu.activate()
		if problem.is_empty() and GameState.get_flag("difficulty", "") != "hard":
			problem = "難度頁選第三個要變武林高手"
		menu.free()
		return problem)


## 人物頁右邊的人物卡：每個可能出現在人物頁的人（含主角）都有介紹，列上帶著頭像。
func test_people_cards_have_bios_and_portraits() -> String:
	var bios := GameMenu._bios()
	for actor: String in ["hero"] + GameMenu.PEOPLE:
		if String(bios.get(actor, "")).is_empty():
			return "data/people.json 少了 %s 的介紹" % actor
	return _with_state(func() -> String:
		var s := GameState.data
		s.set_flag("woke_up", true)
		var menu := GameMenu.new()
		menu.open(GameMenu.TOWN_TABS, "people")
		var problem := ""
		for row: Dictionary in menu.rows:
			if row.has("actor") and row.get("portrait") == null:
				problem = "%s 的列沒有先載入頭像" % row["actor"]
		if menu.rows.is_empty() or menu.rows[0].get("actor", "") != "hero":
			problem = "人物頁第一列要是主角（無名）"
		menu.free()
		return problem)


## 聲音頁：三列（音樂、環境音、音效），Enter 進入調整，左右改一格，結束後值留著。
func test_sound_tab_adjusts_volume() -> String:
	var menu := GameMenu.new()
	menu.open(GameMenu.TOWN_TABS, "sound")
	var problem := ""
	if menu.rows.size() != 3 or menu.rows[0]["bus"] != "Music":
		problem = "聲音頁要有音樂、環境音、音效三列：%s" % [menu.rows]
	else:
		var before := Sound.level("Music")
		menu.activate()
		if not menu.editing:
			problem = "Enter 之後要進入調整"
		menu.change_volume(-1 if before > 0 else 1)
		var after := Sound.level("Music")
		Sound.set_level("Music", before)
		if problem.is_empty() and absi(after - before) != 1:
			problem = "左右鍵要改一格：%d → %d" % [before, after]
	menu.free()
	return problem
