shader_type spatial;
render_mode diffuse_toon, specular_disabled, cull_back;
// HD-2D 原型：有體積的樹冠（參考影片的做法：一團一團、像素顆粒的葉子、受光亮背光暗、邊緣破碎）。
// 顏色在世界座標裡每 1/32 單位取一格（和像素紙片同一個像素大小），葉叢用雜訊分深淺，邊緣用雜訊剪掉。

uniform vec3 dark : source_color = vec3(0.16, 0.27, 0.18);
uniform vec3 mid : source_color = vec3(0.31, 0.45, 0.22);
uniform vec3 light : source_color = vec3(0.58, 0.66, 0.27);
uniform vec3 tip : source_color = vec3(0.80, 0.78, 0.38);
uniform float bump = 0.18;
uniform float seed = 0.0;

varying vec3 wpos;
varying vec3 wnorm;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3) + seed);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float vnoise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float n = vnoise(w * 1.3) * 0.7 + vnoise(w * 3.1) * 0.3;
	VERTEX += NORMAL * (n - 0.5) * bump * 2.0;
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 p = floor(wpos * 32.0) / 32.0;
	float clump = vnoise(p * 2.6);
	float leaf = hash(floor(p * 32.0 / 2.0));
	float up = wnorm.y * 0.5 + 0.5;
	float k = clump * 0.6 + leaf * 0.25 + up * 0.35;
	vec3 c = k < 0.45 ? dark : (k < 0.68 ? mid : (k < 0.86 ? light : tip));
	ALBEDO = c;
	// 邊緣破碎：越靠輪廓越容易被剪掉
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALPHA = (rim > 0.55 && leaf * 0.8 + clump * 0.4 < rim) ? 0.0 : 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 1.0;
	BACKLIGHT = vec3(0.25, 0.3, 0.1);
}
