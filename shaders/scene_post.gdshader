shader_type canvas_item;
// 室外的整體氛圍（CHANGELOG 0.30.0）：照村中心樣板的合成參數（art/ai_round2/style_scene.py 的 post、grade）搬到畫面上。
// 順序：上下景深 → 日光 → 依畫面高度的霧和橫飄的薄霧 → 中間亮、四角暗 → 左上斜射的光束 → 調色（暗部偏青橄欖、亮部米白、S 曲線、彩度）。
// 參數照時段由 data/art/lighting.json 的 post 給。

uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
uniform vec2 screen_px = vec2(960.0, 540.0);
uniform vec3 sun = vec3(1.0);
uniform vec3 fog_color = vec3(0.886, 0.839, 0.675);
uniform float fog_k = 0.0;
uniform vec3 lo = vec3(0.07, 0.11, 0.12);
uniform vec3 hi = vec3(0.98, 0.95, 0.84);
uniform float expo = 1.0;
uniform float sat = 1.0;
uniform float rays = 0.0;
uniform float crush = 1.0;
uniform float bloom = 0.0;   // 泛光（樣板第四節第 9 項）：亮過門檻的地方往外暈開   // 暗部壓多深（pow），樣板的暗處比我們畫面上的暗；>1 越大越暗
uniform float vignette = 0.6;   // 樣板的四角暗化乘這個（前景樹枝、芒草已經壓暗了角落，全開會比樣板暗太多）
uniform float tilt = 1.0;
uniform float anim_time = 0.0;
uniform vec2 world_offset = vec2(0.0);   // 鏡頭左上角的世界座標（薄霧跟著地面走）

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

float noise1(float x) {
	return vnoise(vec2(x, 0.37));
}

vec3 grade(vec3 c) {
	vec3 x = clamp(c, 0.0, 1.6);
	float l = dot(x, vec3(0.299, 0.587, 0.114));
	x = l + (x - l) * sat;
	x = x * 0.92 * expo;
	x = mix(x, 0.62 + (1.0 - exp(-(x - 0.62) / 0.34)) * 0.34, step(0.62, x));
	x = clamp(x, 0.0, 1.0);
	x = x * x * (3.0 - 2.0 * x) * 0.62 + x * 0.38;
	return lo * 0.35 + x * (hi - lo * 0.35);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 px = uv * screen_px;
	vec3 c = textureLod(screen_texture, uv, 0.0).rgb;
	// 上下景深：只有最上 112、最下 48 像素變軟，中間保持清楚
	float k = (clamp((112.0 - px.y) / 70.0, 0.0, 1.0) + clamp((px.y - 492.0) / 60.0, 0.0, 1.0) * 0.8) * tilt;
	if (k > 0.0) {
		vec3 bl = textureLod(screen_texture, uv, 1.4).rgb;
		c = mix(c, bl, k);
	}
	c = pow(max(c, vec3(0.0)), vec3(crush));
	c *= sun;
	// 霧：畫面上方（遠處）濃，另有一層貼地橫飄的薄霧
	float f = pow(clamp(1.0 - (px.y - 40.0) / 300.0, 0.0, 1.0), 1.7) * fog_k;
	vec2 w = (px + world_offset) / vec2(240.0, 36.0) + vec2(anim_time * 0.016, 0.0);
	float wisp = clamp(vnoise(w) * 1.3 - 0.35, 0.0, 1.0) * clamp(1.0 - abs(px.y - 190.0) / 130.0, 0.0, 1.0) * 0.16 * step(0.01, fog_k);
	f = clamp(f + wisp, 0.0, 0.85);
	c = c * (1.0 - f) + fog_color * f;
	// 中間亮、四角暗
	float r = pow((px.x - 500.0) / 620.0, 2.0) + pow((px.y - 270.0) / 380.0, 2.0);
	c *= mix(1.0, 1.14 - 0.56 * clamp(r, 0.0, 1.25), vignette);
	// 左上斜射的光束，慢慢明暗
	if (rays > 0.0) {
		float ang = (px.x + 260.0) * cos(0.95) - (px.y + 420.0) * sin(0.95);
		float q = (noise1(ang / 26.0) - 0.5) * 3.2 + (noise1(ang / 9.0 + 40.0) - 0.5) * 0.8;
		float ray = clamp(q - 0.35, 0.0, 1.4) * clamp(1.0 - length(px + 40.0) / 760.0, 0.0, 1.0);
		ray *= 0.8 + 0.2 * sin(anim_time * 6.2831 / 8.0);
		c = 1.0 - (1.0 - clamp(c, 0.0, 1.0)) * (1.0 - ray * rays * fog_color);
	}
	// 泛光：拿畫面縮小的兩層（越小越糊）裡亮過 0.65 的部分疊上去
	if (bloom > 0.0) {
		vec3 b1 = max(textureLod(screen_texture, uv, 3.0).rgb * sun - 0.65, vec3(0.0));
		vec3 b2 = max(textureLod(screen_texture, uv, 5.0).rgb * sun - 0.65, vec3(0.0));
		vec3 b = clamp(b1 * 1.2 + b2 * 1.1, 0.0, 1.0) * bloom;
		c = 1.0 - (1.0 - clamp(c, 0.0, 1.0)) * (1.0 - b);
	}
	c = grade(c);
	COLOR = vec4(c, 1.0);
}
