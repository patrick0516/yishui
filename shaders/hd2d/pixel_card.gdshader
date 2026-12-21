shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, specular_disabled;
// HD-2D 原型：像素紙片（人物、擺件）。
// 1. 「銳利雙線性」取樣：像素放大成非整數倍時，邊緣只在一個螢幕像素內過渡，不會一格寬一格窄、走路時閃爍。
// 2. 法線改成「朝上偏向鏡頭」，紙片受光跟地面一致，太陽在背後時人物不會整片黑掉。
// 3. 透明度用剪裁（alpha scissor），影子形狀照圖。

uniform sampler2D tex : source_color, filter_linear, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float emission = 0.0;   // 燈籠之類自己發光

void fragment() {
	vec2 sz = vec2(textureSize(tex, 0));
	vec2 uv = UV * sz;
	vec2 seam = floor(uv + 0.5);
	vec2 dudv = max(fwidth(uv), vec2(1e-4));
	uv = seam + clamp((uv - seam) / dudv, -0.5, 0.5);
	vec4 c = texture(tex, uv / sz) * tint;
	ALBEDO = c.rgb;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	EMISSION = c.rgb * emission;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 0.75, 0.66, 0.0)).xyz);
	ROUGHNESS = 1.0;
}
