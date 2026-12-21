extends Sprite3D
## HD-2D 原型（docs/design/14）：3D 場景裡的像素人物。
## 用桌機第 2 批人物的動畫圖（48×80 一格，8×3 格，json 記待機／走路三個方向，只畫朝右，朝左左右翻轉）。
## 不用 billboard：鏡頭不會轉，人物就是一張正對鏡頭方向的直立紙片，影子才不會跟著光轉。
## 直立的紙片被斜俯視鏡頭看會變矮，所以垂直方向放大 1/cos(俯角)，讓一個像素正好對到畫面上整數個像素。

const PX := 1.0 / 32.0  # 一格 = 1 單位 = 32 像素

var anim_data: Dictionary = {}
var facing := "down"  # side / down / up
var face_left := false
var moving := false
var _anim_time := 0.0
var forced := ""  # 指定播放的動作（例如 attack、hit），空字串＝照走路／待機
var _dir := ""  # 圖檔所在資料夾
var _sheets := {}  # 圖檔名 → Texture2D
var _cur_img := ""
var _cur_key := ""
var _pitch := 0.0
var _base_off_x := 0.0
var _default_img := ""


func setup(sheet_png: String, sheet_json: String, pitch_deg: float) -> void:
	_dir = sheet_png.get_base_dir()
	_default_img = sheet_png.get_file()
	anim_data = JSON.parse_string(FileAccess.get_file_as_string(sheet_json))
	pixel_size = PX
	centered = true
	_pitch = pitch_deg
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/hd2d/pixel_card.gdshader")
	material_override = m
	_use_sheet(str(anim_data.get("image", _default_img)), anim_data)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	scale = Vector3(1.0, 1.0 / cos(deg_to_rad(pitch_deg)), 1.0)
	_apply()


## 換圖：待機走路用 48×80 的圖，攻擊、受傷、招式用 96×80 的寬圖；每段動作自己寫明用哪張。
func _use_sheet(img: String, spec: Dictionary) -> void:
	if img == _cur_img:
		return
	_cur_img = img
	if not _sheets.has(img):
		_sheets[img] = load(_dir + "/" + img)
	texture = _sheets[img]
	var fw := float(spec.get("frame_width", anim_data["frame_width"]))
	var fh := float(spec.get("frame_height", anim_data["frame_height"]))
	hframes = int(spec.get("hframes", anim_data["hframes"]))
	vframes = maxi(1, int(round(float(texture.get_height()) / fh)))
	frame = 0
	# 腳底（pivot）對到節點原點；Sprite3D 的 offset.y 往上為正
	var pivot: Dictionary = spec.get("pivot", anim_data["pivot"])
	_base_off_x = fw / 2.0 - float(pivot["x"])
	offset = Vector2(_base_off_x, fh / 2.0 - (fh - 1.0 - float(pivot["y"])))
	(material_override as ShaderMaterial).set_shader_parameter("tex", texture)


## 從頭播一段動作（不循環的停在最後一格）；空字串回到走路／待機。
func play(anim: String) -> void:
	forced = anim
	_anim_time = 0.0
	_cur_key = ""
	_apply()


## 這段動作播完要幾秒。
func anim_length(anim: String) -> float:
	var a: Dictionary = _anim(anim)
	return float((a["frames"] as Array).size()) / float(a["fps"])


func _anim(name: String) -> Dictionary:
	var anims: Dictionary = anim_data["animations"]
	var k := name + "_" + facing
	if anims.has(k):
		return anims[k]
	return anims.get(name, anims["idle"])


func set_motion(dir: Vector2) -> void:
	moving = dir.length() > 0.01
	if moving:
		if absf(dir.x) >= absf(dir.y) * 0.9:
			facing = "side"
			face_left = dir.x < 0.0
		elif dir.y > 0.0:
			facing = "down"
		else:
			facing = "up"


func face_toward(dir: Vector2) -> void:
	set_motion(dir)
	moving = false


func _process(delta: float) -> void:
	_anim_time += delta
	_apply()


func _apply() -> void:
	if anim_data.is_empty():
		return
	var name := forced if not forced.is_empty() else ("walk" if moving else "idle")
	var a: Dictionary = _anim(name)
	_use_sheet(str(a.get("image", anim_data.get("image", _default_img))), a if a.has("image") else anim_data)
	var frames: Array = a["frames"]
	var i := int(_anim_time * float(a["fps"]))
	i = i % frames.size() if bool(a.get("loop", true)) else mini(i, frames.size() - 1)
	frame = clampi(int(frames[i]), 0, hframes * vframes - 1)
	flip_h = facing == "side" and face_left
	offset.x = -_base_off_x if flip_h else _base_off_x
