extends RefCounted
## 聲音：對照表裡寫了檔案的都要真的載得到；戰鬥資料指定的音樂要在表裡；音量格數有上下限。


func test_audio_table_files_load() -> String:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/audio/audio.json"))
	if not parsed is Dictionary:
		return "data/audio/audio.json 讀不出來"
	for kind: String in ["music", "ambience", "sfx"]:
		for id: String in parsed[kind]:
			var entry: Variant = parsed[kind][id]
			var file := String(entry.get("file", "")) if entry is Dictionary else String(entry)
			if file.is_empty():
				continue
			if not Sound.has_sound(kind, id):
				return "%s/%s 指到 %s，但載不到" % [kind, id, file]
	return ""


func test_battles_name_known_music() -> String:
	for battle_id: String in ["harbor_raid", "xiaoqi_fight"]:
		var music := String(DataLibrary.battle(battle_id).get("music", ""))
		if music.is_empty() or not Sound.has_sound("music", music):
			return "戰鬥 %s 的音樂 %s 沒有對到檔案" % [battle_id, music]
	return ""


func test_volume_levels_clamp() -> String:
	var before := Sound.level("SFX")
	Sound.set_level("SFX", 15)
	var high := Sound.level("SFX")
	Sound.set_level("SFX", -3)
	var low := Sound.level("SFX")
	Sound.set_level("SFX", before)
	if high != 10 or low != 0:
		return "音量要夾在 0 到 10：%d、%d" % [high, low]
	return ""
