shader_type spatial;
render_mode specular_schlick_ggx;
// HD-2D 原型：白沙澳的海面（y = -0.75）。
// 我們的海：偏深的青灰，岸邊淺一點、帶一圈碎浪；遠處交給潮霧。不要參考影片那種飽和的青綠。
// 深淺用 2D 版同一張地面資料圖的「離海岸距離」（G 通道），顏色每 1/32 單位取一格，跟像素紙片一樣顆粒。

uniform sampler2D field_lin : filter_linear, repeat_disable;
uniform vec2 map_px = vec2(2048.0, 1088.0);
uniform float anim_time = 0.0;
uniform vec3 shallow : source_color = vec3(0.34, 0.54, 0.58);
uniform vec3 deep : source_color = vec3(0.10, 0.25, 0.35);
uniform vec3 foam : source_color = vec3(0.78, 0.82, 0.80);
uniform vec3 sun_dir = vec3(0.5, 0.4, -0.7);   // 指向太陽（世界座標），程式依時段給
uniform float glint = 0.6;                       // 碎金反光強度
uniform vec3 glint_color : source_color = vec3(1.0, 0.72, 0.45);
uniform vec2 band_origin = vec2(40.0, 40.0);   // 鏡頭的地面位置（程式每格給）
uniform float band_width = 1.6;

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
	// 細浪紋：很淡、短短的，不要整條白線（會看成下雨）
	float wave = vnoise(vec2(p.x / 9.0 + t * 0.4, p.y / 4.0)) * vnoise(p / 30.0 + t * 0.1);
	if (wave > 0.55) c = mix(c, shallow * 1.15, 0.18);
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
	// 碎金：太陽在海面上的反射，拆成一顆一顆跳動的像素亮點
	vec3 lv = normalize((VIEW_MATRIX * vec4(sun_dir, 0.0)).xyz);
	vec3 rv = reflect(-VIEW, NORMAL);
	// 碎金帶：太陽方向一條寬的反光帶（低次方），帶子裡的亮點一顆一顆閃
	// 碎金帶：從鏡頭朝太陽方位畫一條帶子（窄角俯視鏡頭看不到真正的鏡面反射），帶子裡的亮點一顆一顆閃。
	vec2 sunh = normalize(sun_dir.xz);
	vec2 rel = wpos.xz - band_origin;
	float along = dot(rel, sunh);
	float across = abs(rel.x * sunh.y - rel.y * sunh.x);
	float w = band_width * (1.0 + along * 0.015);
	float inband = along > 0.0 ? exp(-(across * across) / (w * w)) : 0.0;
	float twinkle = step(0.88, hash(floor(p / 2.0) + floor(t * 5.0)));
	EMISSION = glint_color * (inband * glint * 0.12 + inband * inband * twinkle * glint * 2.2);
	// 天光：海面多少反一點天色，不要像墨水
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION += vec3(0.06, 0.12, 0.17) * (0.6 + fres);
}
