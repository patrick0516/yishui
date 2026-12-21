extends RefCounted
## 打完一場之後怎麼接（戰鬥畫面和測試共用）：輸了記一次重打、留著待打的戰鬥、按 Enter 重開同一場；
## 贏了回城鎮，由城鎮跑「戰鬥勝利」的劇情。劇情旗標（例如 raid_started）輸了也不動，重打的還是同一場。

const TOWN_SCENE := "res://scenes/town/town.tscn"
const BATTLE_SCENE := "res://scenes/battle/battle.tscn"


## 輸了：這場的重打次數加一，回傳現在是第幾次重打。待打的戰鬥（pending_battle）照舊留著，重開時讀的就是它。
static func record_defeat(state: Object, battle_id: String) -> int:
	var count := int(state.get_flag("battle_retry_" + battle_id, 0)) + 1
	state.set_flag("battle_retry_" + battle_id, count)
	if String(state.pending_battle).is_empty():
		state.pending_battle = battle_id
	return count


## 敗北橫幅下面那行：輸兩次以上提醒可以調低難度。
static func defeat_hint(retry: int) -> String:
	if retry >= 2:
		return "可以按 Esc 在選單把難度調低。按 Enter 再戰一次"
	return "按 Enter 再戰一次　Esc 選單"


## 橫幅按 Enter 之後去哪：贏了回城鎮，其他（輸了）重開戰鬥畫面。
static func next_scene(result: String) -> String:
	return TOWN_SCENE if result == "victory" else BATTLE_SCENE
