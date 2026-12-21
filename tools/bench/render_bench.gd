extends Node
## 畫面效果的效能量測（0.33.0）：同一個畫面（碼頭黃昏，有水、有燈、有倒影），先全開量一次，再每次只關一項量一次，
## 印出每格平均毫秒和「關掉省多少」。由 tools/bench/run_bench.sh 掛成 autoload 跑。
## 雲端機器沒有顯示卡（軟體算圖 llvmpipe），數字只能比大小、看哪項最貴，不代表玩家電腦上的實際毫秒。

const KEYS := ["normal_maps", "sun_light", "point_light_shading", "contact_shadows", "wall_ao", "long_shadows",
		"reflections", "sun_glint", "lut", "bloom", "depth_of_field", "fog", "aerial_perspective", "light_rays",
		"leaf_sway", "particles", "foreground"]
const RenderSettings := preload("res://src/art/render_settings.gd")
const WARM := 30
const FRAMES := 100
const REPEAT := 2   # 每種設定量兩次取比較快的那次（軟體算圖雜訊大）


func _ready() -> void:
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await get_tree().create_timer(0.3).timeout
	var cell := Vector2i(int(OS.get_environment("BENCH_X")) if OS.get_environment("BENCH_X") != "" else 48,
			int(OS.get_environment("BENCH_Y")) if OS.get_environment("BENCH_Y") != "" else 18)
	var time_of_day := OS.get_environment("BENCH_TIME") if OS.get_environment("BENCH_TIME") != "" else "dusk"
	await _measure("", cell, time_of_day)   # 先跑一次暖機（shader 第一次編譯）
	var base := await _best("", cell, time_of_day)
	var all_off := await _best("*", cell, time_of_day)
	print("BENCH all_on %.2f ms" % base)
	print("BENCH all_off %.2f ms" % all_off)
	for key: String in KEYS:
		var ms := await _best(key, cell, time_of_day)
		print("BENCH %s off %.2f ms saves %.2f" % [key, ms, base - ms])
	print("BENCH all_on_again %.2f ms" % await _best("", cell, time_of_day))
	get_tree().quit()


func _best(off_key: String, cell: Vector2i, time_of_day: String) -> float:
	var best := INF
	for i in REPEAT:
		best = minf(best, await _measure(off_key, cell, time_of_day))
	return best


func _measure(off_key: String, cell: Vector2i, time_of_day: String) -> float:
	for key: String in KEYS:
		RenderSettings.set_value(key, not (off_key == "*" or key == off_key))
	var s := GameState.data
	s.town_area = "harbor"
	s.hero_area = "harbor"
	s.town_player_cell = cell
	for f in ["prologue_seen", "woke_up", "asked_identity", "robe_on"]:
		s.set_flag(f, true)
	s.set_flag("time_of_day", time_of_day)
	s.set_flag("lamp_hung", true)
	get_tree().change_scene_to_file("res://scenes/town/town.tscn")
	for i in WARM:
		await RenderingServer.frame_post_draw
	var t0 := Time.get_ticks_usec()
	for i in FRAMES:
		await RenderingServer.frame_post_draw
	return float(Time.get_ticks_usec() - t0) / 1000.0 / FRAMES
