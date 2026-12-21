extends RefCounted
## 戰鬥輸了重打（CHANGELOG 0.26.0）：真人玩家輸掉後按 Enter 一定重開同一場，劇情旗標不動，贏了才回城鎮接劇情。

const Data := preload("res://src/core/game_state.gd")
const Outcome := preload("res://src/combat/battle_outcome.gd")
const Library := preload("res://src/combat/data_library.gd")


func _before_raid() -> Data:
	# 黃昏跟小六說完話、按下開戰時的狀態（設定 raid_started = 是，開戰 harbor_raid）
	var state := Data.new()
	state.set_flag("lamp_hung", true)
	state.set_flag("raid_started", true)
	state.pending_battle = "harbor_raid"
	return state


func test_defeat_keeps_same_battle_and_story() -> String:
	var state := _before_raid()
	if Outcome.record_defeat(state, "harbor_raid") != 1 or Outcome.record_defeat(state, "harbor_raid") != 2:
		return "重打次數要一次加一"
	if state.pending_battle != "harbor_raid":
		return "輸了之後待打的戰鬥要留著，重開才知道打哪一場"
	if state.get_flag("raid_started") != true or state.get_flag("harbor_raid_won", false) != false:
		return "輸了不能動劇情旗標"
	if Outcome.next_scene("defeat") != Outcome.BATTLE_SCENE or Outcome.next_scene("victory") != Outcome.TOWN_SCENE:
		return "輸了重開戰鬥、贏了回城鎮"
	if not Outcome.defeat_hint(2).contains("難度") or Outcome.defeat_hint(1).contains("難度"):
		return "輸兩次以上才提醒調低難度"
	return ""


func test_defeat_survives_save_and_load() -> String:
	# 輸了之後存檔或當掉重開，讀回來還是停在同一場戰鬥
	var state := _before_raid()
	Outcome.record_defeat(state, "harbor_raid")
	var back: Data = Data.from_dict(state.to_dict())
	if back.pending_battle != "harbor_raid" or int(back.get_flag("battle_retry_harbor_raid", 0)) != 1:
		return "存檔要記得待打的戰鬥和重打次數"
	return ""


func test_no_defeat_flags_that_break_retry() -> String:
	# 輸了不套用旗標（戰鬥畫面只在贏的時候設 on_victory）；資料裡也不該寫會跟重打打架的 on_defeat
	for id: String in ["harbor_raid", "xiaoqi_fight"]:
		var data: Dictionary = Library.battle(id)
		if data.is_empty():
			return "讀不到戰鬥 %s" % id
		if not (data.get("on_defeat", {}) as Dictionary).is_empty():
			return "%s 的 on_defeat 要是空的：輸了就是原地重打" % id
	return ""
