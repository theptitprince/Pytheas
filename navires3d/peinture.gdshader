// ETDEL © 2026 — peinture des pièces d'un navire 3D : couleur portée par les sommets, courbure de la Terre
shader_type spatial;
render_mode cull_back;

#include "res://navires3d/courbure_navire.gdshaderinc"

uniform float rugosite = 0.7;
uniform float metal = 0.05;
uniform float emission = 0.0;       // éclairage propre (lentilles, projecteurs)

void vertex() {
	VERTEX = abaisser_local(VERTEX, MODEL_MATRIX);
}

void fragment() {
	vec3 c = lineaire(COLOR.rgb);
	ALBEDO = c;
	ROUGHNESS = rugosite;
	METALLIC = metal;
	EMISSION = c * emission;
}
