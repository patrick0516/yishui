class_name DataLibrary
extends RefCounted
## 讀戰鬥與成長用的 JSON（ADR 0017）。數值全部放在 data/，這裡只負責讀和查。
## 用靜態快取，戰鬥場景、測試和模擬工具都能直接呼叫，不必依賴自動載入。

const ROOT := "res://data/"

static var _cache: Dictionary = {}
static var _skills: Dictionary = {}


static func reload() -> void:
	_cache.clear()
	_skills.clear()


static func _read(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		push_error("DataLibrary: 找不到 %s" % path)
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed == null:
		push_error("DataLibrary: %s 不是合法的 JSON" % path)
		return {}
	return parsed


static func _file(name: String) -> Dictionary:
	if not _cache.has(name):
		var data: Dictionary = _read(ROOT + name + ".json")
		data.erase("_說明")
		_cache[name] = data
	return _cache[name]


static func _folder_entry(folder: String, id: String) -> Dictionary:
	var key := folder + "/" + id
	if not _cache.has(key):
		var data: Dictionary = _read(ROOT + folder + "/" + id + ".json")
		data.erase("_說明")
		_cache[key] = data
	return _cache[key]


static func balance() -> Dictionary:
	return _file("balance")


static func progression() -> Dictionary:
	return _file("progression")


static func statuses() -> Dictionary:
	return _file("statuses")


static func status(id: String) -> Dictionary:
	return statuses().get(id, {})


static func trait_data(id: String) -> Dictionary:
	return _file("traits").get(id, {})


static func item(id: String) -> Dictionary:
	return _file("items").get(id, {})


static func loot_table(id: String) -> Dictionary:
	return _file("loot_tables").get(id, {})


static func ai_profile(id: String) -> Dictionary:
	return _file("ai_profiles").get(id, {})


static func terrain(id: String) -> Dictionary:
	return _file("terrain").get(id, {})


static func actor(id: String) -> Dictionary:
	return _folder_entry("actors", id)


static func art(id: String) -> Dictionary:
	return _folder_entry("martial_arts", id)


static func battle(id: String) -> Dictionary:
	return _folder_entry("battles_v2", id)


## 招式 id 對到招式資料，資料裡多一個 art 欄位指出屬於哪門武學。
## 同一招在兩門武學都有時（例如翻浪砍），以第一個讀到的為準。
static func skill(id: String) -> Dictionary:
	if _skills.is_empty():
		_index_skills()
	return _skills.get(id, {})


static func _index_skills() -> void:
	var dir := DirAccess.open(ROOT + "martial_arts")
	if dir == null:
		return
	var names: Array = []
	for file_name: String in dir.get_files():
		if file_name.ends_with(".json"):
			names.append(file_name.get_basename())
	names.sort()
	for art_id: String in names:
		for raw: Dictionary in art(art_id).get("skills", []):
			if _skills.has(raw["id"]):
				continue
			var entry: Dictionary = raw.duplicate(true)
			entry["art"] = art_id
			_skills[raw["id"]] = entry
	# 共用招式（翻江刀也會翻浪砍）只記在 shared_skills，招式本體仍屬原武學。
