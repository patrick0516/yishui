shader_type spatial;
render_mode specular_schlick_ggx;
// HD-2D 原型：白沙澳的海面（y = -0.75）。
// 我們的海：偏深的青灰，岸邊淺一點、帶一圈碎浪；遠處交給潮霧。不要參考影片那種飽和的青綠。
// 深淺用 2D 版同一張地面資料圖的「離海岸距離」（G 通道），顏色每 1/32 單位取一格，跟像素紙片一樣顆粒。

uniform sampler2D field_lin : filter_linear, repeat_disable;
uniform vec2 map_px = vec2(2048.0, 1088.0);
uniform float anim_time = 0.0;
uniform vec3 shallow : source_color = vec3(0.30, 0.42, 0.44);
uniform vec3 deep : source_color = vec3(0.11, 0.19, 0.24);
uniform vec3 foam : source_color = vec3(0.78, 0.82, 0.80);

varying vec3 wpos;

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = floor(wpos.xz * 32.0);   // 像素
	float t = anim_time;
	float coast = texture(field_lin, p / map_px).g;
	float depth = clamp((coast - 0.5) * 10.0, 0.0, 1.0);
	// 慢慢移動的深淺斑（水下的光）
	float n = vnoise(p / 40.0 + vec2(t * 0.6, t * 0.25)) * 0.6 + vnoise(p / 13.0 - vec2(t * 0.9, 0.0)) * 0.4;
	vec3 c = mix(shallow, deep, smoothstep(0.0, 0.9, depth + (n - 0.5) * 0.25));
	// 橫向的細浪紋：一條一條亮線，往岸邊推
	float wave = vnoise(vec2(p.x / 22.0 + t * 0.4, p.y / 3.0));
	if (wave > 0.78) c = mix(c, shallow * 1.25, 0.35);
	// 岸邊碎浪：靠岸一圈白，隨時間一進一退
	// 岸邊：先是一條淺色的水（看得到底下的濕沙），再是一進一退的碎浪白邊（沙灘斜進水裡，交界就是浪打的地方）
	float shore = 1.0 - clamp((coast - 0.5) * 14.0, 0.0, 1.0);
	c = mix(c, shallow * 1.35 + vec3(0.03, 0.03, 0.02), shore * 0.55);
	float pulse = 0.5 + 0.5 * sin(t * 1.1 + coast * 60.0);
	float froth = vnoise(p / 4.0 + vec2(t * 0.8, t * 0.3));
	if (shore > 0.55 + 0.3 * pulse && froth > 0.35) c = mix(c, foam, 0.85);
	if (shore > 0.92 && froth > 0.25) c = mix(c, foam, 0.9);
	ALBEDO = c;
	ROUGHNESS = 0.12 + n * 0.12;
	SPECULAR = 0.55;
	METALLIC = 0.0;
	// 微微起伏的法線，太陽在水面打出閃光
	float nx = vnoise(p / 9.0 + vec2(t * 0.7, 0.0)) - 0.5;
	float nz = vnoise(p / 9.0 + vec2(0.0, t * 0.5) + 17.0) - 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(nx * 0.25, 1.0, nz * 0.25, 0.0)).xyz);
}
