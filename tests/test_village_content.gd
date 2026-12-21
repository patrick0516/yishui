extends RefCounted
## 漁港開場設計書第 5 節：村務、支線、彩蛋（ADR 0019）。劇本的物品／錢／好感／標籤／經驗步驟、
## 比較條件、商店買賣、翻魚乾小遊戲，以及第 10 個劇本檔的事件都接得上地圖。

const Parser := preload("res://src/story/story_parser.gd")
const Validator := preload("res://src/events/event_validator.gd")
const Runner := preload("res://src/events/event_runner.gd")
const Library := preload("res://src/events/event_library.gd")
const State := preload("res://src/core/game_state.gd")
const SPEAKERS := {"narrator": "", "hero": "你", "fisher_wife": "阿蘭嫂", "lookout": "小六"}


func _parse(text: String) -> Dictionary:
	return Parser.parse(text, SPEAKERS)


func test_change_steps_parse() -> String:
	var cases := {
		"獲得 魚乾 2": {"change": "item", "item": "dried_fish", "amount": 2},
		"失去 桐油": {"change": "item", "item": "tung_oil", "amount": -1},
		"錢 +10": {"change": "money", "amount": 10},
		"錢 -5": {"change": "money", "amount": -5},
		"好感 阿蘭嫂 +1": {"change": "favor", "actor": "fisher_wife", "amount": 1},
		"標籤 小六 哨友": {"change": "tag", "actor": "lookout", "text": "哨友"},
		"經驗 10": {"change": "exp", "amount": 10},
		"加 well_count": {"change": "add", "flag": "well_count", "amount": 1},
	}
	for line: String in cases:
		var result := _parse("# 事件 t\n觸發：對話 阿蘭嫂\n%s\n" % line)
		if not result["errors"].is_empty():
			return "%s：%s" % [line, result["errors"]]
		var step: Dictionary = result["events"][0]["steps"][0]
		if step != cases[line]:
			return "%s 轉成 %s" % [line, step]
		var problems := Validator.validate(JSON.parse_string(JSON.stringify(result["events"][0])))
		if not problems.is_empty():
			return "%s 檢查不過：%s" % [line, problems]
	for bad: String in ["獲得 不存在的東西", "好感 路人 +1", "錢 很多"]:
		if _parse("# 事件 t\n觸發：對話 阿蘭嫂\n%s\n" % bad)["errors"].is_empty():
			return "「%s」應該報錯" % bad
	return ""


func test_compare_conditions() -> String:
	var result := _parse("# 事件 t\n觸發：對話 阿蘭嫂\n條件：有 魚乾，well_count >= 4，錢 < 5，沒有 桐油\n旁白：嗯。\n")
	if not result["errors"].is_empty():
		return str(result["errors"])
	var conds: Array = result["events"][0]["conditions"]
	var want := [
		{"flag": "item_dried_fish", "op": ">=", "value": 1},
		{"flag": "well_count", "op": ">=", "value": 4},
		{"flag": "money", "op": "<", "value": 5},
		{"flag": "item_tung_oil", "op": "<", "value": 1},
	]
	if conds.size() != want.size():
		return "條件轉成 %s" % [conds]
	for i in want.size():
		for key: String in want[i]:
			if conds[i].get(key) != want[i][key]:
				return "條件轉成 %s" % [conds]
	var state := State.new()
	state.set_flag("item_dried_fish", 1)
	state.set_flag("well_count", 4)
	state.set_flag("money", 3)
	if not Library.conditions_hold(conds, state):
		return "條件應該成立"
	state.set_flag("item_tung_oil", 1)
	if Library.conditions_hold(conds, state):
		return "有桐油時「沒有 桐油」不該成立"
	# 寫回文字再讀一次要一樣
	var again := _parse(Parser.format(result["events"][0], SPEAKERS))
	var back: Array = again["events"][0]["conditions"]
	for i in conds.size():
		for key: String in conds[i]:
			if back[i].get(key) != conds[i][key]:
				return "格式化後再讀不一樣：%s" % [back]
	return ""


func test_state_changes_apply() -> String:
	var state := State.new()
	for step: Dictionary in [
		{"change": "item", "item": "dried_fish", "amount": 2},
		{"change": "item", "item": "dried_fish", "amount": -1},
		{"change": "money", "amount": 10},
		{"change": "money", "amount": -30},
		{"change": "favor", "actor": "fisher_wife", "amount": 3},
		{"change": "tag", "actor": "fisher_wife", "text": "託付"},
		{"change": "tag", "actor": "fisher_wife", "text": "託付"},
		{"change": "add", "flag": "well_count", "amount": 1},
		{"change": "add", "flag": "well_count", "amount": 1},
		{"change": "exp", "amount": 10},
	]:
		StateChanges.apply(step, state)
	if StateChanges.item_count(state, "dried_fish") != 1:
		return "魚乾應該剩 1"
	if int(state.get_flag("money", -1)) != 0:
		return "錢不會變成負的，應該是 0"
	if StateChanges.favor(state, "fisher_wife") != 23:
		return "阿蘭嫂開場 20，+3 應該 23：%d" % StateChanges.favor(state, "fisher_wife")
	if StateChanges.favor(state, "lookout") != 15 or StateChanges.favor_stage(15) != "普通" or StateChanges.favor_stage(23) != "友善":
		return "小六開場 15（普通）；23 是友善"
	if state.get_flag("tags_fisher_wife", []) != ["託付"]:
		return "同一個標籤只記一次：%s" % [state.get_flag("tags_fisher_wife", [])]
	if int(state.get_flag("well_count", 0)) != 2:
		return "累加旗標應該 2"
	var hero: Dictionary = CombatProgress.record_for(state.get_flag("combat_party", {}), "hero")
	if int(hero.get("exp", 0)) != 10:
		return "主角經驗應該 10：%s" % [hero]
	var inv := StateChanges.inventory(state)
	if inv.size() != 1 or inv[0]["id"] != "dried_fish":
		return "背包應該只有魚乾：%s" % [inv]
	return ""


func test_event_runner_applies_changes() -> String:
	var result := _parse("# 事件 t\n觸發：對話 阿蘭嫂\n獲得 魚乾\n錢 +3\n旁白：拿著。 ｜ 若 有 魚乾\n")
	var state := State.new()
	var runner := Runner.new()
	runner.start(result["events"][0], state)
	var said := []
	for _i in 20:
		if runner.is_finished():
			break
		var step := runner.current_step()
		if step.has("say"):
			said.append(step["text"])
		runner.advance()
	if StateChanges.item_count(state, "dried_fish") != 1 or int(state.get_flag("money", 0)) != 3:
		return "跑完事件應該有魚乾 1、錢 3"
	if said != ["拿著。"]:
		return "有魚乾那句要說出來：%s" % [said]
	return ""


func test_shop_buy_sell_and_discount() -> String:
	var saved := GameState.data
	GameState.data = State.new()
	var panel := ShopPanel.new()
	panel.open("he_siniang")
	var tung := -1
	var sell := -1
	for i in panel.rows.size():
		if panel.rows[i].get("item", "") == "tung_oil" and panel.rows[i]["kind"] == "buy":
			tung = i
		if panel.rows[i]["kind"] == "sell":
			sell = i
	if tung < 0 or sell < 0:
		GameState.data = saved
		return "何四娘要賣桐油、收魚乾：%s" % [panel.rows]
	panel._pick(panel.rows[tung])
	var problem := ""
	if StateChanges.item_count(GameState.data, "tung_oil") != 0:
		problem = "沒錢不能買"
	GameState.data.set_flag("money", 5)
	panel._pick(panel.rows[tung])
	if problem.is_empty() and (StateChanges.item_count(GameState.data, "tung_oil") != 1 or int(GameState.data.get_flag("money", 0)) != 0):
		problem = "5 文買一罐桐油"
	StateChanges.add_item(GameState.data, "dried_fish", 1)
	panel._pick(panel.rows[sell])
	if problem.is_empty() and int(GameState.data.get_flag("money", 0)) != 2:
		problem = "賣一條魚乾得 2 文"
	GameState.data.set_flag("s3_done", true)
	panel._build_rows()
	var yao: int = panel.rows[0]["price"]
	if problem.is_empty() and yao != 10:
		problem = "阿柚的畫拿到後金創藥九折（12→10），現在是 %d" % yao
	panel.free()
	GameState.data = saved
	return problem


func test_fish_flip_rules() -> String:
	var game := FishFlip.new()
	game.start(7)
	if game.need.size() != 6:
		return "要 6 條魚乾"
	var wrong := "ui_up" if game.need[0] != "ui_up" else "ui_down"
	game._press(wrong)
	if not game.dropped or game.expected_action() != "ui_accept":
		return "按錯要掉地上、等 Enter"
	game._press("ui_accept")
	for i in 5:
		game._press(game.expected_action())
	if game.flipped != 5:
		return "應該翻了 5 條：%d" % game.flipped
	game.free()
	return ""


func test_village_events_reach_map_objects() -> String:
	var objects := {}
	for file: String in DirAccess.get_files_at("res://data/maps"):
		if file.get_extension() != "json":
			continue
		var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/" + file))
		for o: Dictionary in map.get("objects", []):
			objects[o["id"]] = true
	var loaded := Library.load_dir("res://data/events")
	if not loaded["errors"].is_empty():
		return "事件讀取錯誤：%s" % [loaded["errors"]]
	var ids := {}
	var missing := []
	for ev: Dictionary in loaded["events"]:
		ids[ev["id"]] = true
		var trig: Dictionary = ev["trigger"]
		if trig.get("type", "") == "inspect" and not objects.has(trig["object"]):
			missing.append("%s → %s" % [ev["id"], trig["object"]])
	if not missing.is_empty():
		return "調查的物件地圖上沒有：%s" % [missing]
	for id: String in ["chore_fish_flip", "chore_clams_deliver", "chore_sampan", "s1_charm_give", "s2_done",
			"s3_done", "s4_feed", "egg_sampan_sit", "egg_song", "egg_well_echo", "egg_shuttle_back"]:
		if not ids.has(id):
			return "少了事件 %s" % id
	return ""


func test_loot_is_seeded_and_skips_retreated() -> String:
	var data := DataLibrary.battle("harbor_raid")
	var a := Combat.new()
	a.setup(data, {}, {}, 1234)
	for f: Fighter in a.fighters:
		if f.team == "enemy":
			f.hp = 0
	var wu := a.find("wu_san")
	if wu != null:
		wu.retreated = true
	var one := CombatLoot.roll(a, 1234)
	var two := CombatLoot.roll(a, 1234)
	if one["coins"] != two["coins"] or str(one["items"]) != str(two["items"]):
		return "同一個種子掉落要一樣"
	if one["coins"] <= 0:
		return "倒下的嘍囉一定掉錢"
	var state := State.new()
	CombatLoot.give(one, state)
	if int(state.get_flag("money", 0)) != one["coins"]:
		return "錢要寫進旗標"
	return ""


## 從 data/events 跑一個事件：台詞和演出一路往下，選項照 picks 依序選；小遊戲當作做完。
func _play(id: String, state: State, picks: Array = []) -> String:
	var loaded := Library.load_dir("res://data/events")
	var event := {}
	for ev: Dictionary in loaded["events"]:
		if ev["id"] == id:
			event = ev
	if event.is_empty():
		return "找不到事件 %s" % id
	if not Library.conditions_met(event, state):
		return "事件 %s 的條件不成立" % id
	var runner := Runner.new()
	runner.start(event, state)
	var pick_i := 0
	for _i in 200:
		if runner.is_finished():
			return ""
		var step := runner.current_step()
		if step.has("choice"):
			runner.choose(int(picks[pick_i]) if pick_i < picks.size() else 0)
			pick_i += 1
			continue
		if step.get("direct", "") == "minigame":
			state.set_flag("minigame_" + String(step["id"]), "won")
		runner.advance()
	return "事件 %s 沒有結束" % id


func test_chores_give_design_rewards() -> String:
	var s := State.new()
	s.set_flag("woke_up", true)
	var err := _play("chore_fish_flip", s, [0])
	if not err.is_empty():
		return err
	if StateChanges.item_count(s, "dried_fish") != 2 or StateChanges.favor(s, "fisher_wife") != 21 or not s.get_flag("fish_flipped", false):
		return "翻魚乾：魚乾 ×2、阿蘭嫂 +1"
	s.set_flag("clams_started", true)
	for id: String in ["chore_clams_pick", "chore_clams_deliver"]:
		err = _play(id, s)
		if not err.is_empty():
			return err
	if int(s.get_flag("money", 0)) != 10 or not s.get_flag("noticed_peddler_rumor", false) or s.get_flag("carrying_clams", false):
		return "搬蛤蜊：10 文、鹽販的消息、放下筐子"
	StateChanges.add_item(s, "tung_oil", 1)
	err = _play("chore_sampan", s, [1])   # 先敲木釘：順序錯，重來
	if not err.is_empty():
		return err
	if s.get_flag("sampan_fixed", false) or StateChanges.item_count(s, "tung_oil") != 1:
		return "順序錯不該修好、也不該用掉桐油"
	err = _play("chore_sampan", s, [0, 0, 0])
	if not err.is_empty():
		return err
	if not s.get_flag("sampan_fixed", false) or StateChanges.item_count(s, "tung_oil") != 0:
		return "塞麻絮→敲木釘→塗桐油要修好、用掉桐油"
	var hero: Dictionary = CombatProgress.record_for(s.get_flag("combat_party", {}), "hero")
	if int(hero["exp"]) != 30:
		return "三件村務各 10 經驗：%s" % [hero]
	return ""


func test_side_quests_and_eggs() -> String:
	var s := State.new()
	s.set_flag("met_xiaoliu", true)
	for id: String in ["s2_start", "s2_top", "s2_shrine"]:
		var err := _play(id, s)
		if not err.is_empty():
			return err
	s.set_flag("possessing", true)
	s.set_flag("saw_hidden_boats", true)
	var err2 := _play("s2_roof", s)
	if not err2.is_empty():
		return err2
	s.set_flag("possessing", false)
	err2 = _play("s2_done", s)
	if not err2.is_empty():
		return err2
	if s.get_flag("tags_lookout", []) != ["哨友"]:
		return "竹哨三聲做完小六標籤「哨友」"
	StateChanges.add_item(s, "faded_charm", 1)
	err2 = _play("s1_charm_give", s, [0])
	if not err2.is_empty():
		return err2
	if StateChanges.item_count(s, "faded_charm") != 0 or not s.get_flag("charm_given", false) or not (s.get_flag("tags_fisher_wife", []) as Array).has("託付"):
		return "香囊交給阿蘭嫂：失去香囊、標籤託付"
	s.set_flag("found_kittens", true)
	err2 = _play("s4_ask_fish", s)
	if not err2.is_empty():
		return err2
	err2 = _play("s4_feed", s)
	if not err2.is_empty() or not s.get_flag("fed_kittens", false):
		return "跟阿蘭嫂要魚乾、餵小貓：%s" % err2
	s.set_flag("lamp_called", true)
	StateChanges.add_item(s, "lamp_oil", 1)
	err2 = _play("egg_song", s)
	if not err2.is_empty() or StateChanges.item_count(s, "song_baisha") != 1 or StateChanges.item_count(s, "lamp_oil") != 0:
		return "聽完漁歌收藏、燈油送給王婆：%s" % err2
	s.set_flag("well_count", 4)
	if not _play("egg_well_echo", s).is_empty() or not s.get_flag("heard_echo", false):
		return "古井第 5 次有回聲"
	return ""
