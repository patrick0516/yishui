extends Sprite3D
## HD-2D 原型（docs/design/12）：3D 場景裡的像素人物。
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


func setup(sheet_png: String, sheet_json: String, pitch_deg: float) -> void:
	texture = load(sheet_png)
	anim_data = JSON.parse_string(FileAccess.get_file_as_string(sheet_json))
	hframes = int(anim_data["hframes"])
	vframes = int(anim_data["vframes"])
	pixel_size = PX
	centered = true
	# 腳底（pivot）對到節點原點；Sprite3D 的 offset.y 往上為正
	var fh := float(anim_data["frame_height"])
	var pivot: Dictionary = anim_data["pivot"]
	offset = Vector2(0.0, fh / 2.0 - (fh - 1.0 - float(pivot["y"])))
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/hd2d/pixel_card.gdshader")
	m.set_shader_parameter("tex", texture)
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	scale = Vector3(1.0, 1.0 / cos(deg_to_rad(pitch_deg)), 1.0)
	_apply()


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
	var key := ("walk_" if moving else "idle_") + facing
	var anims: Dictionary = anim_data["animations"]
	if not forced.is_empty():
		key = forced + "_" + facing if anims.has(forced + "_" + facing) else forced
	var a: Dictionary = anims.get(key, anims["idle"])
	var frames: Array = a["frames"]
	var i := int(_anim_time * float(a["fps"])) % frames.size()
	frame = int(frames[i])
	flip_h = facing == "side" and face_left
