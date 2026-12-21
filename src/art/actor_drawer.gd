extends RefCounted
## 把一個角色畫在畫面上（城鎮和戰鬥共用）。有側面動畫圖就播動畫、朝左時左右翻轉；
## 沒有就用四方向走路圖或佔位圖（ADR 0010、0014）。

const Art := preload("res://src/art/art_library.gd")


## rect：角色在畫面上的位置大小（Art.actor_rect 算的）。side：1 朝右、-1 朝左（側面圖用）。
## frame：四方向圖用的幀（0 站立，1 以後走路）。moving、time：側面動畫用。
## canvas_offset：呼叫的人已經用 draw_set_transform 加上的位移（例如戰鬥的畫面震動），畫完會還原成它。
## pose：特殊動作名（carry、attack、hit……），動畫圖裡有才播，沒有就照舊。
## pose_time：這個動作開始後過了幾秒（一次性的動作照它播、播完停在最後一格；-1 表示照 time 循環）。
static func draw(canvas: CanvasItem, actor_id: String, rect: Rect2, facing: Vector2i, side: int, frame: int,
		moving: bool, time: float, modulate: Color, canvas_offset := Vector2.ZERO, pose := "", pose_time := -1.0) -> void:
	if not Art.has_anim(actor_id):
		canvas.draw_texture_rect(Art.actor_frame(actor_id, facing, frame), rect, false, modulate)
		return
	var texture := Art.anim_frame(actor_id, moving, time, pose, facing, pose_time)
	var info := Art.anim_info(actor_id)
	var anim := Art.anim_name(info, moving, pose, facing)
	var place := Art.anim_place(info, anim, rect)   # 有自己格子大小的動作（躺平倒地）腳底對齊、往兩邊伸
	if side >= 0 or Art.anim_is_frontal(anim):
		canvas.draw_texture_rect(texture, place, false, modulate)
		return
	# 朝左：以腳底那條直線為軸左右翻
	canvas.draw_set_transform(canvas_offset + Vector2(2.0 * Art.anim_pivot_x(info, rect), 0.0), 0.0, Vector2(-1, 1))
	canvas.draw_texture_rect(texture, place, false, modulate)
	canvas.draw_set_transform(canvas_offset)
