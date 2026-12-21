extends SceneTree
## 不需要外掛的最小測試執行器。
## 執行方式（在 repo 根目錄）：
##   godot --headless --path . -s res://tests/run_tests.gd
## 每個測試檔 extends RefCounted，裡面以 test_ 開頭的函式回傳空字串代表通過，
## 回傳其他文字代表失敗原因。全部通過時結束碼為 0，否則為 1。

const TEST_SCRIPTS := [
	"res://tests/test_events.gd",
	"res://tests/test_audio.gd",
	"res://tests/test_scene_pieces.gd",
	"res://tests/test_battle_retry.gd",
	"res://tests/test_town_map.gd",
	"res://tests/test_possession.gd",
	"res://tests/test_town_layout.gd",
	"res://tests/test_state_and_save.gd",
	"res://tests/test_art_library.gd",
	"res://tests/test_story_format.gd",
	"res://tests/test_script_extensions.gd",
	"res://tests/test_combat_rules.gd",
	"res://tests/test_village_content.gd",
	"res://tests/test_barks.gd",
	"res://tests/test_menus.gd",
	"res://tests/test_art_hooks.gd",
	"res://tests/test_prologue_martial.gd",
]


func _initialize() -> void:
	var total := 0
	var failures := 0
	for path: String in TEST_SCRIPTS:
		var script: GDScript = load(path)
		var suite: Object = script.new()
		for method: Dictionary in script.get_script_method_list():
			var method_name: String = method["name"]
			if not method_name.begins_with("test_"):
				continue
			total += 1
			var error: String = suite.call(method_name)
			if error.is_empty():
				print("PASS  %s::%s" % [path.get_file(), method_name])
			else:
				failures += 1
				printerr("FAIL  %s::%s  %s" % [path.get_file(), method_name, error])
	print("%d tests, %d failed" % [total, failures])
	quit(1 if failures > 0 else 0)
