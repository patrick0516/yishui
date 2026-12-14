class_name GameState
extends RefCounted
## 一局遊戲的狀態：劇情旗標（flag）和主角氣血。之後會加隊伍、物品、存檔。
## 旗標值可以是布林、數字或字串（從 JSON 讀進來的數字都是浮點數）。

const HERO_MAX_HP := 30

var flags: Dictionary = {}  # String -> Variant
var hero_max_hp := HERO_MAX_HP
var hero_hp := HERO_MAX_HP  ## 戰鬥和奪舍反噬都會改它


func get_flag(flag_name: String, default_value: Variant = false) -> Variant:
	return flags.get(flag_name, default_value)


func set_flag(flag_name: String, value: Variant) -> void:
	flags[flag_name] = value
