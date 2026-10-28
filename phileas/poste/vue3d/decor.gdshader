// ETDEL © 2026 — matériau du décor de la vue 3D : couleur unie ou rayures verticales, courbure de la Terre, brume
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform vec4 couleur : source_color = vec4(0.5, 0.5, 0.5, 1.0);
uniform vec4 couleur2 : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float rayures = 0.0;        // nombre de rayures verticales sur le tour (0 : uni) ; eaux saines
uniform float rugosite = 0.9;
uniform float emission = 0.0;       // éclairage propre (fenêtres éclairées la nuit, lanterne)

varying vec3 local;

void vertex() {
	local = (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	vec3 c = couleur.rgb;
	if (rayures > 0.5) {
		float angle = atan(local.x, local.z) / 6.283185307179586 + 0.5;
		if (fract(angle * rayures) > 0.5) {
			c = couleur2.rgb;
		}
	}
	ALBEDO = c;
	ROUGHNESS = rugosite;
	EMISSION = c * emission;
}
