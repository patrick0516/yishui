extends Node
## 全域單例（autoload 名稱 Sound）：音樂、環境音、音效和音量。
## 檔案對照寫在 data/audio/audio.json（邏輯名稱 → assets/audio/ 底下的檔案）。檔案不存在就安靜跳過，
## 所以美術或音效還沒到的時候遊戲照樣能玩，放進去、匯入一次就有聲音，不用改程式。
## 音量存在 user://settings.cfg，跟存檔分開（換存檔不會改音量）。

const AUDIO_JSON := "res://data/audio/audio.json"
const SETTINGS_PATH := "user://settings.cfg"
const BUSES := ["Music", "Ambience", "SFX"]
## 音量設定 0 到 10 格；預設音樂 7、環境音 8、音效 8。
const DEFAULT_LEVELS := {"Music": 7, "Ambience": 8, "SFX": 8}
const SFX_VOICES := 8

var levels: Dictionary = DEFAULT_LEVELS.duplicate()
var music_id := ""
var ambience_id := ""

var _table: Dictionary = {}
var _music: Array[AudioStreamPlayer] = []     # 兩台輪流用，換曲時交叉淡入淡出
var _music_on := 0
var _ambience: Array[AudioStreamPlayer] = []
var _ambience_on := 0
var _voices: Array[AudioStreamPlayer] = []
var _next_voice := 0
var _streams: Dictionary = {}
var _last_played: Dictionary = {}             # 同一個音效太密集時跳過（例如打字音）


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_ensure_buses()
	for i in 2:
		_music.append(_player("Music"))
		_ambience.append(_player("Ambience"))
	for i in SFX_VOICES:
		_voices.append(_player("SFX"))
	_load_settings()


## 換背景音樂；同一首就不動。id 空字串代表停掉。fade 秒數內舊的淡出、新的淡入。
func play_music(id: String, fade := 1.2) -> void:
	if id == music_id:
		return
	music_id = id
	_crossfade(_music, "music", id, fade, true)
	_music_on = 1 - _music_on


## 換環境音（海浪、海鷗、夜裡的風），規則跟音樂一樣。
func play_ambience(id: String, fade := 1.5) -> void:
	if id == ambience_id:
		return
	ambience_id = id
	_crossfade(_ambience, "ambience", id, fade, false)
	_ambience_on = 1 - _ambience_on


## 播一個音效。pitch_jitter 讓連續播的同一個音不會聽起來一模一樣；min_gap 秒內重複的跳過。
func sfx(id: String, pitch_jitter := 0.06, min_gap := 0.0) -> void:
	if _voices.is_empty():  # 還沒進場景樹（例如測試裡）
		return
	var entry := _entry("sfx", id)
	if entry.is_empty():
		return
	var now := Time.get_ticks_msec() / 1000.0
	if min_gap > 0.0 and now - float(_last_played.get(id, -99.0)) < min_gap:
		return
	var stream := _stream(entry)
	if stream == null:
		return
	_last_played[id] = now
	var p := _voices[_next_voice]
	_next_voice = (_next_voice + 1) % _voices.size()
	p.stream = stream
	p.volume_db = float(entry.get("db", 0.0))
	p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	p.play()


## 這個名稱有沒有實際的檔案（測試與選單用）。
func has_sound(kind: String, id: String) -> bool:
	var entry := _entry(kind, id)
	return not entry.is_empty() and _stream(entry) != null


func set_level(bus: String, level: int) -> void:
	levels[bus] = clampi(level, 0, 10)
	_apply_level(bus)
	_save_settings()


func level(bus: String) -> int:
	return int(levels.get(bus, 8))


## 一個邏輯名稱的設定：{"file": "music/xxx.ogg", "db": -6}；字串簡寫等於只有 file。
func _entry(kind: String, id: String) -> Dictionary:
	if id.is_empty():
		return {}
	if _table.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(AUDIO_JSON)) if FileAccess.file_exists(AUDIO_JSON) else null
		_table = parsed if parsed is Dictionary else {}
	var value: Variant = _table.get(kind, {}).get(id, null)
	if value is String:
		return {"file": value} if not String(value).is_empty() else {}
	if value is Dictionary and not String(value.get("file", "")).is_empty():
		return value
	return {}


func _stream(entry: Dictionary) -> AudioStream:
	var path := "res://assets/audio/" + String(entry["file"])
	if not _streams.has(path):
		_streams[path] = load(path) as AudioStream if ResourceLoader.exists(path) else null
	return _streams[path]


func _crossfade(players: Array[AudioStreamPlayer], kind: String, id: String, fade: float, is_music: bool) -> void:
	if players.is_empty():
		return
	var on := _music_on if is_music else _ambience_on
	var old := players[on]
	var incoming := players[1 - on]
	if old.playing:
		var out := create_tween()
		out.tween_property(old, "volume_db", -60.0, fade)
		out.tween_callback(old.stop)
	var entry := _entry(kind, id)
	var stream := _stream(entry) if not entry.is_empty() else null
	if stream == null:
		incoming.stop()
		return
	_set_loop(stream)
	incoming.stream = stream
	var target := float(entry.get("db", 0.0))
	incoming.volume_db = -60.0
	incoming.play()
	var tween := create_tween()
	tween.tween_property(incoming, "volume_db", target, fade)


static func _set_loop(stream: AudioStream) -> void:
	if stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	elif stream is AudioStreamMP3:
		(stream as AudioStreamMP3).loop = true
	elif stream is AudioStreamWAV:
		var wav := stream as AudioStreamWAV
		if wav.loop_mode == AudioStreamWAV.LOOP_DISABLED:
			wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
			wav.loop_end = int(wav.get_length() * wav.mix_rate)


func _player(bus: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	add_child(p)
	return p


func _ensure_buses() -> void:
	for bus: String in BUSES:
		if AudioServer.get_bus_index(bus) == -1:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, bus)
			AudioServer.set_bus_send(i, "Master")


func _apply_level(bus: String) -> void:
	var i := AudioServer.get_bus_index(bus)
	if i == -1:
		return
	var lv := level(bus)
	AudioServer.set_bus_mute(i, lv == 0)
	# 0 到 10 格對到線性音量，再轉成分貝（耳朵對音量是對數的）
	AudioServer.set_bus_volume_db(i, linear_to_db(lv / 10.0) if lv > 0 else -80.0)


func _load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SETTINGS_PATH) == OK:
		for bus: String in BUSES:
			levels[bus] = clampi(int(cfg.get_value("volume", bus, DEFAULT_LEVELS[bus])), 0, 10)
	for bus: String in BUSES:
		_apply_level(bus)


func _save_settings() -> void:
	var cfg := ConfigFile.new()
	for bus: String in BUSES:
		cfg.set_value("volume", bus, level(bus))
	cfg.save(SETTINGS_PATH)
