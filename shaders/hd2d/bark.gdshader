shader_type spatial;
render_mode diffuse_toon, specular_disabled;
// HD-2D 原型：樹幹、氣根。世界座標像素化的直紋樹皮。
uniform vec3 base : source_color = vec3(0.36, 0.25, 0.17);
uniform vec3 dark : source_color = vec3(0.2, 0.14, 0.1);
uniform vec3 light : source_color = vec3(0.55, 0.42, 0.28);
varying vec3 wpos;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 p = floor(wpos * 32.0);
	float a = atan(wpos.x, wpos.z);
	float stripe = hash(vec2(floor((p.x + p.z) / 3.0), floor(p.y / 9.0)));
	vec3 c = stripe < 0.3 ? dark : (stripe > 0.85 ? light : base);
	ALBEDO = c;
	ROUGHNESS = 1.0;
}
