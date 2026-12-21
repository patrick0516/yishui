shader_type spatial;
render_mode cull_back;
// HD-2D 原型（docs/design/12）：地面跟 2D 版用同一套算法（shaders/ground.gdshader 的函式原樣搬來），
// 差別只在座標從 3D 世界的 x、z 來（一格 = 1 單位 = 32 像素），顏色當成材質的底色，光影交給 3D 的光。
varying vec3 world_pos;
// 室外地面（CHANGELOG 0.30.0）：照 src/art/ground_field.gd 的資料圖，每個像素算出草、泥路、石板、沙、海、碼頭、礁石、山坡、菜畦。
// 目標是村中心樣板（docs/art/風格樣板.md）：地面整塊、不見格子；交界不規則；草有明暗和小花；泥地沿人走的路散開；
// 石板一塊一塊、邊上陷進土裡；海是連續的深淺，岸邊淺水、浪花線，水面慢慢動。
// 算出來的顏色對到 1 像素（不做半像素），光從左上。

uniform sampler2D field_near : filter_nearest, repeat_disable;
uniform sampler2D field_lin : filter_linear, repeat_disable;
uniform vec2 map_px = vec2(2048.0, 1088.0);
uniform float cell = 32.0;
uniform float anim_time = 0.0;   // 由程式給（截圖、暫停時可以固定）
// HD-2D：海和碼頭底下挖空，海面是另一片低 0.75 的水（shaders/hd2d/sea.gdshader），岸邊留一圈濕石的邊。
uniform bool cut_sea = false;
// 桌機第四批的像素地面貼圖（assets/textures/ground/，每張 128 px = 4 格），疊成一張陣列：
// 0–2 草 a b c、3–5 泥路 a b 車轍、6–8 石板 a b c、9–11 沙 a b c、12–13 濕沙 a b。
// 世界座標取樣、每 4×4 格隨機挑一張變體；交界照原本「扭過的格子遮罩」逐像素挑一種，不混色，像素留在色盤上。
uniform bool use_tex = true;
uniform sampler2DArray ground_tex : filter_nearest, repeat_enable;
uniform vec2 rut_road = vec2(10.0, 21.5);   // 官道：x 小於這個值、中線 z
uniform float wet_cells = 2.8;              // 離水線幾格內是濕沙
uniform vec3 ground_mul = vec3(1.0);        // 時段整體地面亮度與色偏（夜晚壓暗、別讓月光把沙地照成雪）
uniform vec3 grass_mul = vec3(1.0);         // 時段草地（清晨降綠降亮）
uniform vec3 sand_mul = vec3(1.0);          // 時段沙地、濕沙（夜晚保持暖灰）

const int MAT_GRASS = 0;
const int MAT_PATH = 1;
const int MAT_PLAZA = 2;
const int MAT_SAND = 3;
const int MAT_WATER = 4;
const int MAT_DOCK = 5;
const int MAT_ROCK = 6;
const int MAT_HILL = 7;
const int MAT_CROP = 8;
const int MAT_WALL = 9;

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

vec2 hash2(vec2 p) {
	return vec2(hash(p), hash(p + 17.31));
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++) {
		v += a * vnoise(p);
		p = p * 2.03 + vec2(11.7, 3.1);
		a *= 0.5;
	}
	return v;
}

// 不規則石塊：回傳 (到最近中心的距離, 到第二近的距離, 最近那塊的編號雜湊, 最近中心的 y 偏移)
vec4 voronoi(vec2 p, float size) {
	vec2 g = floor(p / size);
	vec2 f = p / size - g;
	float d1 = 9.0;
	float d2 = 9.0;
	float id = 0.0;
	float dy = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 o = vec2(float(x), float(y));
			vec2 c = o + 0.15 + 0.7 * hash2(g + o);
			vec2 r = c - f;
			float d = length(r * vec2(1.0, 1.25));
			if (d < d1) {
				d2 = d1;
				d1 = d;
				id = hash(g + o + 3.7);
				dy = r.y;
			} else if (d < d2) {
				d2 = d;
			}
		}
	}
	return vec4(d1 * size, d2 * size, id, dy);
}

int mat_at(vec2 p) {
	vec2 c = clamp(floor(p / cell), vec2(0.0), map_px / cell - 1.0);
	float r = texelFetch(field_near, ivec2(c), 0).r;
	return int(floor(r * 255.0 / 16.0 + 0.5));
}

vec4 field(vec2 p) {
	return texture(field_lin, p / map_px);
}

vec3 rgb(float r, float g, float b) {
	return vec3(r, g, b) / 255.0;
}

vec3 grass_color(vec2 p, float wear, float shade) {
	// 照村中心樣板的地面草色（ground_banyan.png 量到的三階）：大面積、低頻的柔和明暗，不要碎斑點
	vec3 dark = rgb(43.0, 69.0, 48.0);
	vec3 base = rgb(61.0, 92.0, 58.0);
	vec3 light = rgb(84.0, 117.0, 70.0);
	float broad = fbm(p / 190.0);
	float soft = fbm(p / 70.0 + 9.0);
	float tone = broad * 0.7 + soft * 0.3;
	vec3 c = mix(dark, base, smoothstep(0.32, 0.5, tone));
	c = mix(c, light, smoothstep(0.52, 0.7, tone));
	c *= 0.985 + 0.03 * hash(floor(p / 2.0));
	// 草叢：只在少數地方成叢（離路遠的地方多一點），叢裡的草葉一根根往上，葉尖亮
	float clump = vnoise(p / 36.0 + 3.0);
	float density = smoothstep(0.66, 0.8, clump) * mix(0.75, 0.1, wear);
	vec2 blk = floor(p / vec2(2.0, 1.0));
	float col_seed = hash(vec2(blk.x, 0.0));
	float h = hash(vec2(blk.x, floor((p.y + col_seed * 7.0) / 7.0)));
	if (h < density) {
		float top = floor(hash(blk + 9.0) * 3.0);
		float ly = mod(p.y + col_seed * 7.0, 7.0);
		if (mod(p.x, 2.0) < 1.0 && ly >= top) {
			c = (ly < top + 1.0) ? rgb(118.0, 146.0, 76.0) : ((ly > 5.0) ? dark * 0.9 : light);
		}
	}
	// 小花：很稀，離路遠的草叢邊才有
	float flower = hash(floor(p / 2.0) + 91.0);
	if (flower > 0.9988 && wear < 0.5 && clump > 0.55) {
		float pick = hash(floor(p / 2.0) + 7.0);
		c = pick < 0.55 ? rgb(226.0, 196.0, 96.0) : (pick < 0.9 ? rgb(226.0, 222.0, 204.0) : rgb(190.0, 84.0, 62.0));
	}
	return c * shade;
}

vec3 dirt_color(vec2 p) {
	float n = fbm(p / 30.0);
	float fine = hash(floor(p));
	vec3 c = mix(rgb(132.0, 98.0, 62.0), rgb(170.0, 132.0, 84.0), smoothstep(0.3, 0.7, n));
	c = mix(c, rgb(186.0, 150.0, 98.0), step(0.93, fine) * 0.5);
	c *= 0.94 + 0.08 * fine;
	// 小石子：上緣亮、下緣暗
	vec2 b = floor(p / 7.0);
	vec2 sp = b * 7.0 + 1.0 + floor(hash2(b) * 4.0);
	if (hash(b + 2.3) > 0.82) {
		if (p.x >= sp.x && p.x < sp.x + 2.0 && p.y >= sp.y && p.y < sp.y + 1.0) c = rgb(196.0, 170.0, 128.0);
		if (p.x >= sp.x && p.x < sp.x + 2.0 && p.y >= sp.y + 1.0 && p.y < sp.y + 2.0) c = rgb(98.0, 74.0, 50.0);
	}
	return c;
}

vec3 sand_color(vec2 p, float coast) {
	float n = fbm(p / 40.0);
	vec3 c = mix(rgb(196.0, 174.0, 128.0), rgb(222.0, 204.0, 156.0), smoothstep(0.3, 0.7, n));
	// 風吹的沙紋
	float ripple = sin((p.x * 0.35 + p.y * 0.9) + fbm(p / 18.0) * 6.0);
	c *= ripple > 0.86 ? 1.05 : (ripple < -0.9 ? 0.93 : 1.0);
	float fine = hash(floor(p));
	c *= 0.95 + 0.07 * fine;
	if (hash(floor(p / 3.0) + 5.0) > 0.992) c = rgb(236.0, 226.0, 210.0);   // 碎貝殼
	// 潮水打得到的濕沙
	float wet = smoothstep(0.43, 0.49, coast);
	c = mix(c, rgb(150.0, 140.0, 112.0), wet * 0.75);
	return c;
}

vec3 water_color(vec2 p, float coast, float t) {
	float depth = clamp((coast - 0.5) * 12.0, 0.0, 6.0);
	vec2 drift = vec2(t * 3.0, t * 1.2);
	float n = fbm((p + drift) / 60.0);
	depth += (n - 0.5) * 1.2;
	// 石青色階（風格樣板色盤）：近岸淺青藍，往外越深越藍
	vec3 shallow = rgb(92.0, 150.0, 152.0);
	vec3 mid = rgb(50.0, 104.0, 118.0);
	vec3 deep = rgb(20.0, 56.0, 86.0);
	vec3 c = mix(shallow, mid, smoothstep(0.0, 2.0, depth));
	c = mix(c, deep, smoothstep(1.6, 4.5, depth));
	// 一道道慢慢移動的波紋（橫向、斷續）
	float band = sin(p.y * 0.36 + fbm((p + drift * 2.0) / 26.0) * 9.0 + t * 0.9);
	float broken = step(0.58, vnoise((p + vec2(t * 8.0, 0.0)) / vec2(18.0, 4.0)));
	c = mix(c, c * 1.16 + 0.025, step(0.96, band) * broken);
	c = mix(c, c * 0.86, step(band, -0.96) * broken);
	// 碎白光點：一閃一閃
	// 碎白光點：短短一道橫的，一閃一閃，很稀
	vec2 gl = floor(p / vec2(4.0, 2.0));
	float spark = hash(gl + floor(t * 1.2 + hash(gl) * 10.0) * 0.37);
	if (spark > 0.9992 && depth > 0.8 && mod(p.x, 4.0) < 3.0) c = rgb(226.0, 230.0, 214.0);
	// 岸邊浪花線：沿海岸線，會一進一退
	float surf = coast - 0.5 - 0.015 * sin(t * 1.1 + p.x * 0.05 + p.y * 0.07);
	float foam = step(surf, 0.016) * step(0.0, surf) * step(0.45, vnoise((p + vec2(t * 4.0, -t * 2.0)) / 5.0));
	c = mix(c, rgb(226.0, 234.0, 226.0), foam * 0.8);
	return c;
}

vec3 plaza_color(vec2 p, float depth, vec3 under) {
	vec4 v = voronoi(p, 15.0);
	float gap = v.y - v.x;
	// 邊上的石板陷進土裡、缺塊
	bool missing = v.z < 0.45 - depth * 0.6;
	if (missing || gap < 2.2 || v.x > 9.0) {
		vec3 g = under * 0.82;
		if (hash(floor(p)) > 0.8 && !missing) g = rgb(70.0, 92.0, 44.0);   // 縫裡的草
		return g;
	}
	vec3 stone = mix(rgb(138.0, 132.0, 116.0), rgb(184.0, 178.0, 156.0), v.z);
	stone *= 0.95 + 0.05 * hash(floor(p / 2.0));
	// 受光：石塊上緣亮、下緣暗（光從左上），石塊邊上一圈暗一點，看起來是圓的
	if (gap < 3.6) stone *= v.w > 0.0 ? 0.78 : 1.12;
	stone *= 1.0 - smoothstep(5.0, 9.0, v.x) * 0.18;
	return stone;
}

vec3 dock_color(vec2 p) {
	float row = floor(p.y / 10.0);
	float off = mod(row, 2.0) * 9.0;
	vec2 b = vec2(floor((p.x + off) / 18.0), row);
	vec2 local = vec2(mod(p.x + off, 18.0), mod(p.y, 10.0));
	vec3 c = mix(rgb(128.0, 124.0, 114.0), rgb(160.0, 156.0, 142.0), hash(b));
	c *= 0.95 + 0.06 * hash(floor(p / 2.0));
	if (local.x < 1.0 || local.y < 1.0) c = rgb(86.0, 82.0, 76.0);
	else if (local.y < 2.0) c *= 1.08;
	else if (local.y > 8.0) c *= 0.88;
	return c;
}

vec3 rock_color(vec2 p, vec3 under) {
	vec4 v = voronoi(p, 13.0);
	if (v.x > 5.0 + v.z * 2.0) return under;
	vec3 c = mix(rgb(64.0, 68.0, 72.0), rgb(106.0, 110.0, 106.0), v.z);
	c *= v.w > 0.0 ? 0.8 : 1.12;
	if (v.x > 4.2 + v.z * 2.0) c *= 0.7;
	return c;
}

vec3 hill_color(vec2 p) {
	// 從上往下看的雜木林：一團團樹冠，上半亮、下半暗
	vec4 v = voronoi(p, 18.0);
	vec3 c = mix(rgb(40.0, 54.0, 34.0), rgb(70.0, 88.0, 44.0), v.z);
	float lit = smoothstep(0.0, -6.0, v.w * 18.0);
	c = mix(c * 0.75, c * 1.18, lit);
	if (v.x > 7.0 + v.z * 3.0) c = rgb(30.0, 40.0, 28.0);
	c *= 0.93 + 0.09 * hash(floor(p / 2.0));
	return c;
}

vec3 crop_color(vec2 p) {
	float row = mod(p.y, 10.0);
	vec3 soil = rgb(104.0, 78.0, 54.0) * (0.92 + 0.1 * hash(floor(p / 2.0)));
	if (row > 7.0) return soil * 0.78;
	float leaf = hash(floor(vec2(p.x / 4.0, p.y / 10.0)));
	if (row < 6.0 && mod(p.x + floor(p.y / 10.0) * 2.0, 4.0) < 3.0 && leaf > 0.15) {
		return row < 2.0 ? rgb(128.0, 152.0, 64.0) : rgb(70.0, 104.0, 42.0);
	}
	return soil;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = floor(world_pos.xz * cell);
	float t = anim_time;
	// 交界扭一扭：拿稍微偏開的位置去查地面種類，邊就不是格子線
	vec2 warp = vec2(fbm(p / 19.0), fbm(p / 19.0 + 31.0)) - 0.5;
	vec2 warp_big = vec2(fbm(p / 64.0 + 13.0), fbm(p / 64.0 + 57.0)) - 0.5;
	vec2 q = p + warp * 80.0 + warp_big * 200.0;   // fbm 大多在 0.5±0.15，所以乘大一點，邊才會彎出半格到一格
	int raw = mat_at(p);
	int m = mat_at(q);
	vec4 f = field(p + warp * 8.0);
	float coast = f.g;
	float wear = f.b;
	float plaza_depth = f.a;
	// 碼頭、礁石的邊保持俐落；海和陸的分界看距離場
	if (raw == MAT_DOCK) m = MAT_DOCK;
	if (m == MAT_DOCK && raw != MAT_DOCK) m = raw;
	if (coast > 0.5 && m != MAT_DOCK && m != MAT_ROCK) m = MAT_WATER;
	if (coast <= 0.5 && m == MAT_WATER) m = MAT_SAND;
	// 路和村中心石板地的邊界：拿距離場畫成圓滑、帶一點起伏的邊（不是一格一格的直角）
	float edge_n = fbm(p / 13.0 + 5.0) - 0.5;
	bool soft = m == MAT_GRASS || m == MAT_PATH || m == MAT_PLAZA || m == MAT_WALL;
	if (soft) {
		if (plaza_depth > 0.32 + edge_n * 0.3) {
			m = MAT_PLAZA;
		} else if (wear > 0.84 + edge_n * 0.16) {
			m = MAT_PATH;
		} else if (m == MAT_PATH || m == MAT_PLAZA) {
			m = MAT_GRASS;
		}
	}
	plaza_depth = clamp((plaza_depth - 0.3) * 1.6, 0.0, 1.0);
	vec3 c;
	float shade = 1.0;
	if (m == MAT_WALL) {
		m = MAT_GRASS;
		shade = 0.85;
	}
	if (m == MAT_GRASS) {
		c = grass_color(p, wear, shade);
		// 路邊踩禿的泥地：離路越近越常露土
		float bare = fbm(p / 14.0 + 7.0);
		if (bare < wear * 0.75 - 0.4) c = mix(dirt_color(p), c, 0.2);
	} else if (m == MAT_PATH) {
		c = dirt_color(p);
		// 路中間偶爾冒一點草
		if (fbm(p / 9.0) > 0.72) c = mix(c, grass_color(p, 1.0, 0.9), 0.7);
	} else if (m == MAT_PLAZA) {
		c = plaza_color(p, plaza_depth, dirt_color(p));
	} else if (m == MAT_SAND) {
		c = sand_color(p, coast);
	} else if (m == MAT_WATER) {
		c = water_color(p, coast, t);
	} else if (m == MAT_DOCK) {
		c = dock_color(p);
	} else if (m == MAT_ROCK) {
		vec3 under = coast > 0.5 ? water_color(p, coast, t) : sand_color(p, coast);
		c = rock_color(p, under);
	} else if (m == MAT_HILL) {
		c = hill_color(p);
	} else if (m == MAT_CROP) {
		c = crop_color(p);
	} else {
		c = grass_color(p, wear, 1.0);
	}
	if (use_tex) {
		vec2 cellp = world_pos.xz;
		vec2 blk = floor(cellp / 4.0);
		float r = hash(blk * 1.37 + float(m) * 7.1);
		int layer = 0;
		float d_cells = (0.5 - coast) * 12.0;   // 離水線多少格（陸上為正）
		if (m == MAT_WATER || m == MAT_DOCK || m == MAT_ROCK || ((m == MAT_SAND || m == MAT_GRASS) && d_cells < wet_cells + (fbm(p / 11.0) - 0.5) * 1.2)) {
			layer = r < 0.75 ? 12 : 13;
		} else if (m == MAT_PLAZA) {
			layer = r < 0.45 ? 6 : (r < 0.67 ? 7 : 8);
		} else if (m == MAT_PATH || m == MAT_CROP) {
			layer = r < 0.75 ? 3 : 4;
			if (cellp.x < rut_road.x && abs(cellp.y - rut_road.y) < 1.3) layer = 5;
		} else if (m == MAT_SAND) {
			layer = r < 0.6 ? 9 : (r < 0.76 ? 10 : 11);
		} else {
			layer = r < 0.57 ? 0 : (r < 0.92 ? 1 : 2);
		}
		vec2 uvw = cellp;
		if (layer == 5 || layer == 3 || layer == 4) uvw.y -= rut_road.y - 2.0;   // 車轍中線對準官道
		ivec2 tx = ivec2(mod(floor(uvw * 32.0), 128.0));
		c = texelFetch(ground_tex, ivec3(tx, layer), 0).rgb;
		// 沙地在黃昏斜陽下容易整片發白，壓暗一點；濕沙再暗一點
		// 沙地改偏暖的灰褐、離水越近越深；石板帶一點暖；整體不要發白
		if (layer >= 12) c *= vec3(0.66, 0.6, 0.52) * (0.75 + 0.25 * clamp(d_cells / wet_cells, 0.0, 1.0));
		else if (layer >= 9) c *= vec3(0.66, 0.6, 0.52);
		else if (layer >= 6) c *= vec3(1.02, 0.96, 0.86);
		else c *= 0.9;
		if (layer >= 9) c *= sand_mul;
		else if (layer <= 2) c *= grass_mul;
		ALBEDO = c * ground_mul;
		ROUGHNESS = layer >= 12 ? 0.6 : 0.95;
		SPECULAR = layer >= 12 ? 0.3 : 0.15;
	} else {
		if (cut_sea) {
			if (raw == MAT_DOCK || raw == MAT_ROCK || coast > 0.505) discard;   // 礁石先挖成海，等桌機的礁石模型
			if (coast > 0.47) c = mix(c, vec3(0.30, 0.29, 0.26), 0.75);   // 岸邊濕石
		}
		// 3D 的光會再照亮一次，底色壓一點，免得整片過曝
		ALBEDO = c * 0.82;
		ROUGHNESS = (m == MAT_WATER) ? 0.06 : ((m == MAT_DOCK || m == MAT_PLAZA) ? 0.75 : 0.95);
		SPECULAR = (m == MAT_WATER) ? 0.7 : 0.3;
	}
}
