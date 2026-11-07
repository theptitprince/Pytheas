// ETDEL © 2026 — scènes importées du décor 3D : photogrammétrie dont le soleil et les ombres sont déjà dans la texture
// Aucun éclairage du moteur (il s'ajouterait à celui de la photo : blanc brûlé, ombres doublées) ; seul un facteur
// assombrit la scène au crépuscule et la nuit (`nuit`, réglé par la passerelle). Niveau éloigné : couleurs par sommet.
shader_type spatial;
render_mode world_vertex_coords, cull_disabled, unshaded;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform sampler2D texture_sol : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float avec_texture = 0.0;
uniform float couleurs_sommets = 0.0;
uniform vec4 couleur : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float nuit = 0.0;               // 0 : jour ; 1 : nuit
uniform float clarte_nuit = 0.05;       // ESTIME : ce qu'il reste de la photo la nuit, à juger à l'écran

void vertex() {
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	vec3 c = couleur.rgb;
	if (avec_texture > 0.5) {
		c *= texture(texture_sol, UV).rgb;
	}
	if (couleurs_sommets > 0.5) {
		c *= COLOR.rgb;
	}
	ALBEDO = c * mix(1.0, clarte_nuit, nuit);
}
