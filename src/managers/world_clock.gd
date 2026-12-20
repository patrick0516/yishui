extends Node
## 管理者層：WorldClock（autoload）。日曆（定案第 13 題）：移動和休息花天數，部分事件有期限。
## 目前第一版還沒有花時間的動作，只先放好「第幾天」和推進的入口；天數存在 GameState.data.day。

signal day_changed(day: int)


func day() -> int:
	return GameState.data.day


func advance(days: int) -> void:
	if days <= 0:
		return
	GameState.data.day += days
	day_changed.emit(GameState.data.day)
