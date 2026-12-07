// ETDEL © 2026 — remarquables du monde (amers posés par mobilier.json) : images dessinées du modèle, lumière du moteur, courbure
// Ce que tuiles.gdshader (orthophoto d'une tuile, sans répétition) ne fait pas : images répétées (échantillonneurs glTF en
// répétition, UV hors de 0 à 1) et masque alpha (garde-corps, cages). Faces simples, comme le disent les fichiers. Éclairé par le
// moteur comme le terrain et les ouvrages du monde (jour, nuit, ombres) ; courbure de la Terre comme tout le décor.
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform sampler2D texture_sol : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float avec_texture = 0.0;
uniform vec4 couleur : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float rugosite = 0.9;
uniform float metal = 0.0;

void vertex() {
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	vec4 c = couleur;
	if (avec_texture > 0.5) {
		c *= texture(texture_sol, UV);
	}
	ALBEDO = c.rgb * COLOR.rgb;         // COLOR_0 du bâti du monde (teinte par bâtiment, multiplicateur ≤ 1) ; sans COLOR_0 Godot donne du blanc
	ROUGHNESS = rugosite;
	METALLIC = metal;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;      // glTF 2.0 : alphaCutoff par défaut, celui des modèles livrés
}
