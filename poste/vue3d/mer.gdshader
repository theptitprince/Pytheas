// ETDEL © 2026 — mer de la vue 3D : surface plane abaissée par la courbure de la Terre, normales de vagues simples
// Petites vagues de forme, sans état de mer (J13) : somme de sinusoïdes dont les vecteurs d'onde sont des multiples
// entiers de 2π/1000 m, donc périodiques de 1 000 m ; le poste passe la position du navire modulo 1 000 m (calculée
// en double précision) : la mer ne glisse pas avec le navire et la simple précision ne la fait pas trembler.
// Pulsation des vagues de gravité en eau profonde, ω = √(g·k).
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform vec2 decalage = vec2(0.0);  // (e, −n) du navire modulo 1 000 m
uniform float temps = 0.0;          // s
uniform vec4 couleur_profonde : source_color = vec4(0.03, 0.12, 0.17, 1.0);
uniform float pente = 1.0;          // facteur des pentes des vagues

varying vec2 position_mer;

const int NOMBRE_VAGUES = 8;
const vec2 ONDES[NOMBRE_VAGUES] = vec2[](vec2(9.0, 4.0), vec2(-5.0, 11.0), vec2(17.0, -7.0), vec2(23.0, 15.0),
		vec2(-37.0, 29.0), vec2(61.0, 44.0), vec2(97.0, -71.0), vec2(-149.0, -113.0));
const float PENTES[NOMBRE_VAGUES] = float[](0.035, 0.03, 0.03, 0.025, 0.025, 0.02, 0.02, 0.015);

void vertex() {
	position_mer = VERTEX.xz + decalage;
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	vec2 gradient = vec2(0.0);
	float distance = length(VERTEX);
	for (int i = 0; i < NOMBRE_VAGUES; i++) {
		vec2 k = ONDES[i] * (6.283185307179586 / 1000.0);
		float nombre = length(k);
		float longueur = 6.283185307179586 / nombre;
		// Vagues plus courtes que l'empreinte d'un pixel : effacées (pas de moirage au loin).
		float garde = clamp(1.0 - distance / (longueur * 40.0), 0.0, 1.0);
		float phase = dot(k, position_mer) - sqrt(9.81 * nombre) * temps;
		gradient += PENTES[i] * pente * garde * cos(phase) * k / nombre;
	}
	vec3 normale_monde = normalize(vec3(-gradient.x, 1.0, -gradient.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(normale_monde, 0.0)).xyz);
	ALBEDO = couleur_profonde.rgb;
	ROUGHNESS = 0.06;
	METALLIC = 0.0;
	SPECULAR = 0.5;
}
