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
// 0.33.0：空氣透視、3D LUT 調色
uniform vec3 aerial_color = vec3(0.78, 0.84, 0.88);
uniform float aerial_k = 0.0;   // 畫面上方（遠處）往淡藍灰靠，彩度也降一點
uniform sampler2D lut : filter_linear, repeat_disable;   // 32×32×32 的 LUT 攤成 1024×32 的橫條（tools/art/make_lut.py 產生）
uniform float use_lut = 0.0;   // 1 用 LUT；0 用下面的 grade() 算（LUT 就是照 grade() 烤出來再加時段的色調）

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

vec3 lut3(vec3 c) {
	float s = 32.0;
	c = clamp(c / 1.25, 0.0, 1.0);   // LUT 的輸入範圍是 0..1.25（make_lut.py 的 IN_RANGE）
	float b = c.b * (s - 1.0);
	float b0 = floor(b);
	float b1 = min(b0 + 1.0, s - 1.0);
	vec2 rg = vec2(c.r * (s - 1.0) + 0.5, c.g * (s - 1.0) + 0.5);
	vec3 a = texture(lut, vec2((b0 * s + rg.x) / (s * s), rg.y / s)).rgb;
	vec3 d = texture(lut, vec2((b1 * s + rg.x) / (s * s), rg.y / s)).rgb;
	return mix(a, d, b - b0);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 px = uv * screen_px;
	vec3 c = textureLod(screen_texture, uv, 0.0).rgb;
	// 上下景深（0.33.0 調輕）：只有最上 90、最下 40 像素變軟，中間保持清楚
	float k = (clamp((90.0 - px.y) / 60.0, 0.0, 1.0) * 0.85 + clamp((px.y - 500.0) / 50.0, 0.0, 1.0) * 0.6) * tilt;
	if (k > 0.0) {
		vec3 bl = textureLod(screen_texture, uv, 1.2).rgb;
		c = mix(c, bl, k);
	}
	c = pow(max(c, vec3(0.0)), vec3(crush));
	c *= sun;
	// 空氣透視：越上面（越遠）越淡、越偏藍灰
	if (aerial_k > 0.0) {
		float a = aerial_k * pow(clamp(1.0 - px.y / 380.0, 0.0, 1.0), 1.4);
		float l = dot(c, vec3(0.299, 0.587, 0.114));
		c = mix(c, vec3(l), a * 0.5);
		c = mix(c, aerial_color * (0.75 + 0.35 * l), a);
	}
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
	// 泛光（0.33.0 改細）：縮小的三層（一層貼近亮點、兩層往外暈），門檻用軟膝，亮點周圍細細一圈，不再整片發白
	if (bloom > 0.0) {
		vec3 b0 = textureLod(screen_texture, uv, 1.6).rgb * sun;
		vec3 b1 = textureLod(screen_texture, uv, 3.0).rgb * sun;
		vec3 b2 = textureLod(screen_texture, uv, 4.5).rgb * sun;
		b0 = max(b0 - 0.6, vec3(0.0)); b0 = b0 * b0 / (b0 + 0.08);
		b1 = max(b1 - 0.62, vec3(0.0)); b1 = b1 * b1 / (b1 + 0.1);
		b2 = max(b2 - 0.65, vec3(0.0));
		vec3 b = clamp(b0 * 1.1 + b1 * 0.9 + b2 * 0.6, 0.0, 1.0) * bloom;
		c = 1.0 - (1.0 - clamp(c, 0.0, 1.0)) * (1.0 - b);
	}
	c = use_lut > 0.5 ? lut3(c) : grade(c);
	COLOR = vec4(c, 1.0);
}
