extends Node
## 自動試玩（回歸測試、錄影用）：從標題畫面開新遊戲，照真人玩家的按鍵一路玩到白沙澳的章末，最後印出 AUTOPLAY_DONE 和所有旗標。
## 不放進遊戲：tools/autoplay/run_route.sh 把 repo 複製到暫存資料夾、把這支掛成全域單例再跑。
## 環境變數：ROUTE=fight（動手）／truth（說實話）／hide 或 full（隱瞞並說出斗笠人）；TOUR=1 先走一遍村務導覽；
## FORCE_DEFEAT=1 每場戰鬥第一次直接判輸，檢查輸了重打接不接得上；DIFF=easy／normal／hard；SHOTS=<資料夾> 沿路截圖；READ_SEC 每句停幾秒。

const DIRS := {Vector2i.LEFT: "ui_left", Vector2i.RIGHT: "ui_right", Vector2i.UP: "ui_up", Vector2i.DOWN: "ui_down"}
var log_lines: Array = []


func _ready() -> void:
	_run()


func _tree() -> SceneTree:
	return get_tree()


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func _press(action: String) -> void:
	var down := InputEventAction.new()
	down.action = action
	down.pressed = true
	Input.parse_input_event(down)
	await get_tree().process_frame
	var up := InputEventAction.new()
	up.action = action
	up.pressed = false
	Input.parse_input_event(up)
	await get_tree().process_frame


func _shot(shot_name: String) -> void:
	if not OS.has_environment("SHOTS"):
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("SHOTS").path_join(shot_name + ".png"))


func _scene() -> Node:
	return get_tree().current_scene


func _wait_scene(scene_name: String) -> void:
	while _scene() == null or _scene().name != scene_name or Game.is_changing_scene:
		await get_tree().process_frame
	await _wait(0.3)


## 對話：照 choices 依序選，直到對話結束或場景換掉。
func _play_dialogue(choices: Array) -> void:
	var town := _scene()
	var box = town.get_node("DialogueBox")
	while is_instance_valid(town) and box.is_playing():
		var runner = box._runner
		var step: Dictionary = runner.current_step()
		if step.has("choice"):
			await _wait(1.6 if OS.has_environment("READ_SEC") else 0.9)
			await _shot("choice_%d" % Time.get_ticks_msec())
			var want: int = choices.pop_front() if not choices.is_empty() else 0
			for i in want:
				await _press("ui_down")
				await _wait(0.25)
			await _wait(0.4)
			await _press("ui_accept")
		elif box.has_method("is_waiting_card") and box.is_waiting_card():
			await _wait(2.5 if OS.has_environment("READ_SEC") else 0.6)
			await _shot("card_%d" % Time.get_ticks_msec())
			await _press("ui_accept")
		elif _overlay(town) != null:
			await _drive_overlay(_overlay(town))
		elif step.has("direct") or step.is_empty():
			pass  # 演出進行中，等它做完
		elif box.is_line_complete():
			await _wait(float(OS.get_environment("READ_SEC")) if OS.has_environment("READ_SEC") else 0.7)
			if OS.has_environment("SHOTS") and OS.get_environment("SHOTS") != "" and randf() < 0.12:
				await _shot("line_%d" % Time.get_ticks_msec())
			if box.is_playing() and runner.current_step() == step:
				await _press("ui_accept")
		await get_tree().process_frame
		if Game.is_changing_scene:
			return


## 商店、翻魚乾這類蓋在畫面上的介面。
func _overlay(town: Node) -> Node:
	for c in town.get_children():
		if c is ShopPanel or c is FishFlip:
			return c
	return null


var shop_plan: Array = []  # 例如 ["sell:dried_fish", "buy:tung_oil"]


func _drive_overlay(o: Node) -> void:
	if o is FishFlip:
		await _wait(0.45)
		if is_instance_valid(o) and not o.need.is_empty() and o.flipped < o.need.size():
			await _press(o.expected_action())
		return
	if o is ShopPanel:
		await _wait(1.2)
		for plan: String in shop_plan + ["leave"]:
			var parts := plan.split(":")
			var target := -1
			for i in o.rows.size():
				var r: Dictionary = o.rows[i]
				if r["kind"] == parts[0] and (parts.size() == 1 or r.get("item", "") == parts[1]):
					target = i
			while is_instance_valid(o) and o.index != target and target >= 0:
				await _press("ui_down" if target > o.index else "ui_up")
				await _wait(0.3)
			await _wait(0.5)
			await _press("ui_accept")
			await _wait(1.3)
			await _shot("shop_%d" % Time.get_ticks_msec())
		shop_plan = []


## 村務導覽（TOUR=1）：翻魚乾、撿網上的銅錢、賣魚乾買桐油、用滑鼠點地走路、修舢板坐著看海、打開選單。
func _village_tour() -> void:
	var town := _scene()
	await _inspect(_obj("net_rack_3"))         # 網眼裡的 3 文
	await _inspect(_obj("fish_rack_zheng"), [0])   # 翻魚乾
	await _shot("10_fish_done")
	# 滑鼠點何四娘：自己走過去、開口
	town.click_cell(_npc_cell("he_siniang"))
	for i in 80:
		await _wait(0.2)
		if town.get_node("DialogueBox").is_playing():
			break
	shop_plan = ["sell:dried_fish", "sell:dried_fish", "buy:tung_oil"]
	await _settle([0])
	await _shot("11_after_shop")
	# 滑鼠點地走到舢板旁邊
	town.click_cell(_obj("leaky_sampan") + Vector2i.UP)
	for i in 150:
		await _wait(0.2)
		if not town._is_moving() and town._path.is_empty():
			break
	await _inspect(_obj("leaky_sampan"), [0, 0, 0])  # 修舢板
	await _inspect(_obj("leaky_sampan"))             # 坐上去看海（全景）
	await _shot("12_sampan")
	# 選單：背包、人物
	await _press("ui_cancel")
	await _wait(2.0)
	await _shot("13_menu_bag")
	await _press("ui_right")
	await _wait(2.5)
	await _shot("14_menu_people")
	await _press("ui_cancel")
	await _wait(0.8)


func _path(town: Node, from: Vector2i, goals: Array, small: bool) -> Array:
	var came := {from: from}
	var queue: Array = [from]
	var found = null
	while not queue.is_empty():
		var c: Vector2i = queue.pop_front()
		if goals.has(c):
			found = c
			break
		for d: Vector2i in DIRS:
			var n: Vector2i = c + d
			if came.has(n):
				continue
			if small and n == town._player_cell:
				continue
			if town._map.can_enter(n, small):
				came[n] = c
				queue.append(n)
	if found == null:
		return []
	var path: Array = []
	var cur: Vector2i = found
	while cur != from:
		path.push_front(cur)
		cur = came[cur]
	return path


func _walk_to_face(target: Vector2i) -> void:
	var town := _scene()
	var small: bool = town._possession.active
	var goals: Array = []
	for d: Vector2i in DIRS:
		goals.append(target - d)
	var me: Vector2i = town._controlled_cell()
	var path := _path(town, me, goals, small)
	for cell: Vector2i in path:
		var dir: Vector2i = cell - town._controlled_cell()
		await _press(DIRS[dir])
		while town._is_moving():
			await get_tree().process_frame
		await get_tree().process_frame
	var face: Vector2i = target - town._controlled_cell()
	if town._facing != face:
		town._facing = face  # 原地轉身（遊戲裡撞牆也會轉）
		town.queue_redraw()
	await _wait(0.25)


func _npc_cell(npc: String) -> Vector2i:
	var cells: Dictionary = _scene()._map.npc_cells()
	for c: Vector2i in cells:
		if cells[c] == npc:
			return c
	return Vector2i(-99, -99)


## 白沙澳的物件和錨點用名字找格子，地圖重排時這裡不用改（設計稿 11 第 9 節）。
func _obj(id: String) -> Vector2i:
	for o: Dictionary in _scene()._area.get("objects", []):
		if o["id"] == id:
			return Vector2i(int(o["cells"][0][0]), int(o["cells"][0][1]))
	print("AUTOPLAY_MISSING_OBJECT ", id)
	return Vector2i(-99, -99)


func _anchor(name: String) -> Vector2i:
	var a: Array = _scene()._area.get("anchors", {}).get(name, [-99, -99])
	return Vector2i(int(a[0]), int(a[1]))


func _talk(npc: String, choices: Array = []) -> void:
	await _walk_to_face(_npc_cell(npc))
	await _press("ui_accept")
	await _wait(0.2)
	await _play_dialogue(choices)
	await _wait(0.4)


var _forced := {}


## 輸了遊戲會重開同一場（按 Enter）；一直打到贏、回到城鎮為止（最多 6 次）。
func _battle_until_won() -> void:
	for attempt in 6:
		await _battle()
		for i in 150:
			await _wait(0.1)
			var s := _scene()
			if s == null or Game.is_changing_scene:
				continue
			if s.name == "Town":
				return
			if s.name == "Battle" and s.phase != s.Phase.OVER:
				break
		print("BATTLE_RETRY attempt=", attempt + 1)


func _battle() -> void:
	await _wait_scene("Battle")
	var b := _scene()
	var shots := 0
	# 回歸測試用：FORCE_DEFEAT=1 時每場第一次直接判輸，檢查輸了重打接不接得上
	if OS.get_environment("FORCE_DEFEAT") == "1" and not _forced.has(b.battle_id):
		_forced[b.battle_id] = true
		while b.phase != b.Phase.MOVE:
			await get_tree().process_frame
		b.combat.result = "defeat"
		b._finish()
	while is_instance_valid(b) and b.phase != b.Phase.OVER:
		if b.phase == b.Phase.MOVE:
			var f: Fighter = b.active
			var c: Dictionary = CombatAI.new(b.combat).greedy_choice(f)
			var dest: Vector2i = f.cell
			if c["kind"] == "attack":
				dest = c["option"]["cell"]
			elif c["kind"] == "move":
				dest = c["cell"]
			await _wait(0.25)
			while b.cursor != dest:
				var d: Vector2i = dest - b.cursor
				var step := Vector2i(signi(d.x), 0) if d.x != 0 else Vector2i(0, signi(d.y))
				await _press(DIRS[step])
				await _wait(0.06)
			if shots < 4:
				shots += 1
				await _shot("04_battle_move_%d" % Time.get_ticks_msec())
			await _press("ui_accept")
			while b.phase == b.Phase.BUSY:
				await get_tree().process_frame
			# 選單
			var want := "wait"
			var want_id := ""
			if c["kind"] == "attack":
				want = "skill"
				want_id = c["option"]["skill"]
			elif c["kind"] == "item":
				want = "item"
			var idx := -1
			for i in b.menu_actions.size():
				var a: Dictionary = b.menu_actions[i]
				if a["kind"] == want and (want_id == "" or a.get("id", "") == want_id):
					idx = i
			if idx < 0:
				idx = b.menu_actions.size() - 1
			while b.hud.menu_index != idx:
				await _press("ui_down")
				await _wait(0.05)
			await _wait(0.2)
			await _press("ui_accept")
			await get_tree().process_frame
			if b.phase == b.Phase.TARGET:
				var want_aim: Vector2i = c["option"]["strike"]["aim"]
				var guard := 0
				while b.strikes[b.strike_index]["aim"] != want_aim and guard < 20:
					guard += 1
					await _press("ui_right")
					await _wait(0.05)
				await _wait(0.25)
				if shots < 8:
					shots += 1
					await _shot("04_battle_target_%d" % Time.get_ticks_msec())
				await _press("ui_accept")
			while b.phase == b.Phase.BUSY:
				await get_tree().process_frame
			if b.phase == b.Phase.FACING:
				await _wait(0.15)
				await _press("ui_accept")
		await get_tree().process_frame
	await _wait(1.5)
	await _shot("04_battle_end_%d" % Time.get_ticks_msec())
	print("BATTLE_RESULT ", b.combat.result, " actions=", b.combat.total_actions, " seed=", b.seed_value)
	if b.combat.result != "victory":
		# 同一場重打時遊戲用同一個種子，自動試玩的走法又固定，會一直輸同一盤；換個種子當作玩家換了打法
		GameState.set_flag("battle_seed_" + b.battle_id, randi() % 1000000 + 1)
	await _press("ui_accept")


func _settle(choices: Array = []) -> void:
	# 把正在播、或接著自動開始的劇情都播完（換場後會自動跑新地圖的進入劇情）
	for i in 40:
		var town := _scene()
		if town == null or Game.is_changing_scene:
			return
		if town.has_node("DialogueBox") and town.get_node("DialogueBox").is_playing():
			await _play_dialogue(choices)
		elif town.get("_busy"):
			await get_tree().process_frame
		else:
			await _wait(0.3)
			if not town.get_node("DialogueBox").is_playing() and not town.get("_busy"):
				return


func _walk_to(target: Vector2i) -> void:
	var town := _scene()
	var small: bool = town._possession.active
	var path := _path(town, town._controlled_cell(), [target], small)
	if path.is_empty() and town._controlled_cell() != target:
		print("AUTOPLAY_NO_PATH to ", target, " from ", town._controlled_cell(), " in ", town._area_id)
	for cell: Vector2i in path:
		var dir: Vector2i = cell - town._controlled_cell()
		await _press(DIRS[dir])
		while town._is_moving():
			await get_tree().process_frame
		await get_tree().process_frame
		if town._busy or town.get_node("DialogueBox").is_playing():
			break


func _inspect(target: Vector2i, choices: Array = []) -> void:
	await _walk_to_face(target)
	await _press("ui_accept")
	await _wait(0.2)
	await _settle(choices)


func _talk2(npc: String, choices: Array = []) -> void:
	var c := _npc_cell(npc)
	if c.x < -50:
		print("AUTOPLAY_MISSING_NPC ", npc, " in ", _scene()._area_id)
		return
	await _walk_to_face(c)
	await _press("ui_accept")
	await _wait(0.2)
	await _settle(choices)


func _exit_house() -> void:
	await _walk_to(Vector2i(6, 7))
	await _press("ui_down")
	await _wait(1.0)
	await _settle()


func _run() -> void:
	var route: String = OS.get_environment("ROUTE") if OS.has_environment("ROUTE") else "full"
	while _scene() == null:
		await get_tree().process_frame
	if _scene().name == "Title":
		await _wait(1.5)
		await _shot("00_title")
		_scene().start_new(OS.get_environment("DIFF") if OS.has_environment("DIFF") else "normal")
	await _wait_scene("Town")
	await _wait(1.0)
	var box = _scene().get_node("DialogueBox")
	await _wait(2.5)
	await _shot("00_prologue")
	await _settle([0])
	await _shot("01_wake_house")
	await _inspect(Vector2i(10, 2))
	await _inspect(Vector2i(6, 2))
	await _shot("01b_after_lamp")
	await _exit_house()
	await _shot("02_harbor_day")
	if OS.has_environment("TOUR"):
		await _village_tour()
	await _talk2("old_fisher")
	await _inspect(_obj("peddler_load"))
	await _talk2("lookout")
	await _shot("02b_lookout_rock")
	await _talk2("cat")
	var town := _scene()
	await _walk_to_face(_npc_cell("cat"))
	await _press("possess")
	await _wait(0.6)
	await _walk_to(_obj("fence_gap"))
	await _wait(1.0)
	await _shot("03_cat_yard")
	await _walk_to(Vector2i(13, 3))
	await _walk_to(Vector2i(12, 2))
	await _walk_to(Vector2i(11, 2))
	await _wait(0.3)
	await _settle()
	await _press("possess")
	await _wait(1.2)
	await _settle()
	await _shot("04_dusk")
	await _talk2("fisher_wife")
	await _inspect(_obj("lamp_post"))
	await _shot("04b_lamp_hung")
	await _talk2("lookout", [0])
	await _battle_until_won()
	await _wait_scene("Town")
	await _wait(1.0)
	await _settle([0])
	await _shot("05_bandaged")
	await _talk2("lookout")
	await _exit_house()
	await _talk2("old_fisher")
	await _shot("05b_night")
	await _walk_to(_anchor("鄭家門口"))
	await _walk_to(_anchor("鄭家門口") + Vector2i.UP)
	await _wait(1.0)
	await _settle()
	await _inspect(Vector2i(3, 4))
	await _shot("06_morning")
	if route == "fight":
		await _talk2("xiaoqi", [2])
		await _battle_until_won()
		await _wait_scene("Town")
		await _wait(1.0)
		await _settle()
		await _shot("07_fight_end")
	else:
		# 選項：0 說實話、1 隱瞞（接著 1 = 說出斗笠人）。ROUTE=truth 走說實話，hide／full 走隱瞞
		var picks: Array = [0] if route == "truth" else [1, 1]
		await _talk2("xiaoqi", picks)
		await _shot("06b_after_choice")
		await _talk2("old_fisher")
	await _wait(1.5)
	print("AUTOPLAY_DONE area=", _scene()._area_id, " flags=", GameState.data.flags, " hp=", GameState.data.hero_hp)
	get_tree().quit()
