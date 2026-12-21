class_name SeaView
extends CanvasLayer
## 看海（漁港開場設計書 7.7 的遠景分層）：整個畫面換成天空、遠海與外島、海霧、近景，四層用不同速度往旁邊飄。
## 有圖就用 assets/backgrounds/layers/ 的 sky_<時段>.png、far.png、mist.png（第二天清晨用 mist_thick.png）、near.png，
## 每張 960×540、左右接得上；沒有圖時用程式畫的天色、海面、兩座外島和霧帶代替。劇本寫「演出：看海 3」。

const Pal := preload("res://src/art/palette.gd")
const Screen := preload("res://src/core/screen.gd")
const Art := preload("res://src/art/art_library.gd")
## 每一層每秒往左飄幾像素：越近越快。
const SPEEDS := {"sky": 2.0, "far": 6.0, "mist": 16.0, "near": 34.0}
## 程式畫的天色（上、下）與海色（遠、近）。
const SKY := {
	"dawn": [Color8(120, 132, 168), Color8(232, 186, 150)], "day": [Color8(122, 168, 204), Color8(206, 222, 226)],
	"dusk": [Color8(70, 62, 104), Color8(236, 146, 92)], "night": [Color8(14, 18, 40), Color8(40, 50, 84)],
	"dawn2": [Color8(150, 156, 166), Color8(206, 204, 196)],
}
const SEA := {
	"dawn": [Color8(120, 130, 150), Color8(60, 80, 104)], "day": [Color8(96, 140, 164), Color8(50, 92, 120)],
	"dusk": [Color8(120, 96, 110), Color8(44, 54, 82)], "night": [Color8(30, 40, 66), Color8(12, 18, 34)],
	"dawn2": [Color8(148, 152, 156), Color8(96, 106, 116)],
}

## 遠海、霧、近景只有一張圖（白天畫的），換時段時照這個顏色調暗、調暖（天空每個時段有自己的圖，不調）。
const LAYER_TINT := {
	"dawn": Color(0.92, 0.88, 0.94), "day": Color(1, 1, 1), "dusk": Color(1.0, 0.74, 0.6),
	"night": Color(0.34, 0.4, 0.62), "dawn2": Color(0.82, 0.84, 0.88),
}

var time_id := "day"
var foreground := ""  # "net"：近景換成掛著漁網的那張（near_net.png）
var _t := 0.0
var _alpha := 0.0
var _canvas := Control.new()


## 播 seconds 秒（前後各淡入淡出 0.5 秒），播完自己消失。
func play(seconds: float, time_of_day: String, near := "") -> void:
	layer = 15
	foreground = near
	time_id = time_of_day if SKY.has(time_of_day) else "day"
	_canvas.size = Vector2(Screen.SIZE)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_draw_view)
	add_child(_canvas)
	var tw := create_tween()
	tw.tween_property(self, "_alpha", 1.0, 0.5)
	tw.tween_interval(maxf(0.0, seconds))
	tw.tween_property(self, "_alpha", 0.0, 0.5)
	await tw.finished
	queue_free()


func _process(delta: float) -> void:
	_t += delta
	_canvas.queue_redraw()


## 某一層有沒有正式圖（給測試和美術清單用）。
static func layer_names(time_of_day: String, near := "") -> Array:
	var front := "near_net" if near == "net" and Art.layer("near_net") != null else "near"
	return ["sky_" + time_of_day, "far", "mist_thick" if time_of_day == "dawn2" else "mist", front]


func _draw_view() -> void:
	var a := _alpha
	# 先鋪一層不透明的天色和海色當底，正式圖有透明的地方才不會透出後面的城鎮
	_base(a)
	var names := layer_names(time_id, foreground)
	var keys := ["sky", "far", "mist", "near"]
	for i in names.size():
		var tex := Art.layer(names[i])
		if tex == null and i == 0:
			tex = Art.layer("sky_day")
		if tex != null:
			_tile(tex, SPEEDS[keys[i]], a, Color.WHITE if i == 0 else LAYER_TINT.get(time_id, Color.WHITE))
		else:
			_fallback(keys[i], a)


func _base(a: float) -> void:
	var w := float(Screen.SIZE.x)
	var h := float(Screen.SIZE.y)
	var horizon := h * 0.52
	var c: Array = SKY[time_id]
	var sea: Array = SEA[time_id]
	_canvas.draw_rect(Rect2(0, 0, w, horizon), Color(c[1], a))
	_canvas.draw_rect(Rect2(0, horizon, w, h - horizon), Color(sea[1], a))


## 一層圖左右接著鋪滿畫面，往左飄。
func _tile(tex: Texture2D, speed: float, a: float, tint := Color.WHITE) -> void:
	var w := float(Screen.SIZE.x)
	var x := -fposmod(_t * speed, w)
	for k in 2:
		_canvas.draw_texture_rect(tex, Rect2(x + k * w, 0, w, Screen.SIZE.y), false, Color(tint, a))


func _fallback(key: String, a: float) -> void:
	var w := float(Screen.SIZE.x)
	var h := float(Screen.SIZE.y)
	var horizon := h * 0.52
	match key:
		"sky":
			var c: Array = SKY[time_id]
			for i in 24:
				var y0 := horizon * i / 24.0
				_canvas.draw_rect(Rect2(0, y0, w, horizon / 24.0 + 1), Color((c[0] as Color).lerp(c[1], i / 23.0), a))
			var body := Vector2(fposmod(620.0 - _t * 2.0, w), horizon * (0.32 if time_id == "night" else 0.7))
			var glow := Color8(250, 236, 200) if time_id == "night" else Color8(255, 214, 150)
			_canvas.draw_circle(body, 26.0, Color(glow, 0.18 * a))
			_canvas.draw_circle(body, 14.0, Color(glow, 0.9 * a))
			if time_id == "night":
				for i in 40:
					var sx := fposmod(i * 97.0 - _t * 2.0, w)
					_canvas.draw_rect(Rect2(sx, (i * 53) % int(horizon * 0.8), 1, 1), Color(1, 1, 1, (0.4 + 0.4 * sin(_t * 2.0 + i)) * a))
		"far":
			var s: Array = SEA[time_id]
			for i in 20:
				var y0 := horizon + (h - horizon) * i / 20.0
				_canvas.draw_rect(Rect2(0, y0, w, (h - horizon) / 20.0 + 1), Color((s[0] as Color).lerp(s[1], i / 19.0), a))
			var rock := (SEA[time_id][1] as Color).darkened(0.35)
			for island: Array in [[180.0, 60.0, 22.0], [520.0, 38.0, 14.0]]:
				var ix := fposmod(island[0] - _t * 6.0, w + 200.0) - 100.0
				var pts := PackedVector2Array([Vector2(ix - island[1], horizon + 2), Vector2(ix - island[1] * 0.4, horizon - island[2] * 0.7),
					Vector2(ix - island[1] * 0.1, horizon - island[2]), Vector2(ix + island[1] * 0.3, horizon - island[2] * 0.6), Vector2(ix + island[1], horizon + 2)])
				_canvas.draw_colored_polygon(pts, Color(rock, a))
			for i in 30:
				var wy := horizon + 10 + (i * 37) % int(h - horizon - 14)
				var wx := fposmod(i * 131.0 - _t * (8.0 + (wy - horizon) * 0.08), w)
				_canvas.draw_rect(Rect2(wx, wy, 6 + (wy - horizon) * 0.06, 1), Color(Pal.FOAM, 0.35 * a))
		"mist":
			var thick := 0.32 if time_id == "dawn2" else 0.12
			for i in 5:
				var my := horizon - 30 + i * 46.0
				var mx := fposmod(i * 211.0 - _t * 16.0, w + 400.0) - 200.0
				_canvas.draw_rect(Rect2(mx, my, 360, 18), Color(1, 1, 1, thick * a))
				_canvas.draw_rect(Rect2(mx + 60, my + 6, 240, 8), Color(1, 1, 1, thick * 0.8 * a))
		"near":
			pass  # 近景（竹葉框、漁網框）沒有圖就不畫
