shader_type canvas_item;
// 水面倒影（0.33.0）：岸邊的房子、船、燈柱上下翻過來畫在地面上，這個 shader 只讓落在海面上的部分顯示，
// 再加上左右晃的波紋、一條條斷開的橫紋、離岸越遠越淡，顏色往海水的青色靠。
// 畫在城鎮的倒影層（town.gd 的 _reflect_layer），在地面之上、影子之下。

uniform sampler2D field_lin : filter_linear, repeat_disable;
uniform vec2 map_px = vec2(2048.0, 1088.0);
uniform float anim_time = 0.0;
uniform vec3 tint = vec3(0.46, 0.62, 0.66);
uniform float strength = 0.62;

varying vec2 world;

void vertex() {
	world = VERTEX;
}

void fragment() {
	float wave = sin(world.y * 0.55 + anim_time * 2.2) * 1.3 + sin(world.y * 0.19 - anim_time * 1.3) * 0.9;
	vec4 t = texture(TEXTURE, UV + vec2(wave * TEXTURE_PIXEL_SIZE.x, 0.0));
	float coast = texture(field_lin, (world + vec2(wave, 0.0)) / map_px).g;
	float water = smoothstep(0.505, 0.54, coast);
	float lines = 0.72 + 0.28 * step(0.45, fract(world.y / 3.0 + sin(world.x * 0.045 + anim_time * 0.8) * 0.25));
	float fade = mix(0.2, 1.0, clamp(UV.y, 0.0, 1.0));   // 貼著岸（原圖底邊）最清楚，往外淡掉
	COLOR = vec4(t.rgb * tint * 1.05, t.a * water * strength * lines * fade);
}
