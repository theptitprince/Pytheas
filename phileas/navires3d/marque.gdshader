// ETDEL © 2026 — marque peinte d'un navire 3D (logo de cheminée, emblème) : image générée, découpée par son alpha
shader_type spatial;
render_mode cull_back;

#include "res://navires3d/courbure_navire.gdshaderinc"

uniform sampler2D image : source_color, filter_linear_mipmap, repeat_disable;

void vertex() {
	VERTEX = abaisser_local(VERTEX, MODEL_MATRIX);
}

void fragment() {
	vec4 c = texture(image, UV);
	ALBEDO = c.rgb;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.55;
}
