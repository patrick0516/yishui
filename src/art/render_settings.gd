extends RefCounted
## 畫面效果開關（data/art/render.json）。程式各處問 RenderSettings.on("bloom") 決定要不要做那一項。
## 玩家自己的設定（之後選單用）放 user://render.json，同名的值蓋過預設。

const DEFAULTS_PATH := "res://data/art/render.json"
const USER_PATH := "user://render.json"

static var _values: Dictionary = {}
static var _loaded := false


static func on(key: String) -> bool:
	if not _loaded:
		reload()
	return bool(_values.get(key, true))


static func set_value(key: String, value: bool) -> void:
	if not _loaded:
		reload()
	_values[key] = value


static func reload() -> void:
	_loaded = true
	_values = {}
	for path in [DEFAULTS_PATH, USER_PATH]:
		if FileAccess.file_exists(path):
			var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
			if parsed is Dictionary:
				for key: String in parsed:
					if not key.begins_with("_"):
						_values[key] = parsed[key]
