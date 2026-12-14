shader_type canvas_item;
// 整個畫面的氣氛層（ADR 0008）：中間一層淡淡的色調，四周暗角。
// 用 4×4 抖動讓暗角在低解析度下不會出現一圈一圈的色帶。

uniform vec4 tint : source_color = vec4(1.0, 0.86, 0.62, 0.06);
uniform vec4 edge_color : source_color = vec4(0.08, 0.06, 0.05, 1.0);
uniform float edge_strength = 0.42;

const float BAYER[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0,
		3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);

void fragment() {
	vec2 centered = (UV - 0.5) * vec2(1.0, 0.78);
	float edge = smoothstep(0.32, 0.72, length(centered));
	ivec2 p = ivec2(mod(FRAGCOORD.xy, 4.0));
	float threshold = (BAYER[p.y * 4 + p.x] + 0.5) / 16.0;
	float amount = edge * edge_strength;
	amount = floor(amount * 8.0 + threshold) / 8.0;
	vec3 rgb = mix(tint.rgb, edge_color.rgb, clamp(amount / max(edge_strength, 0.001), 0.0, 1.0));
	COLOR = vec4(rgb, max(tint.a * (1.0 - amount), amount));
}
