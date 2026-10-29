// ETDEL © 2026 — relief des terres de la vue 3D (J8) : sable au bord de l'eau, herbe et landes, roche des pentes
// Terres en pente construites par le poste (poste/vue3d/decor_zone.gd) ; teinte selon l'altitude (varying avant la
// courbure), la pente (normale du monde) et un bruit de valeur (bruit.gdshaderinc) qui varie les herbes et esquisse
// des parcelles ; choix de rendu (ESTIME), sans donnée réelle. Courbure de la Terre comme le reste du décor.
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"
#include "res://poste/vue3d/bruit.gdshaderinc"

uniform vec4 couleur : source_color = vec4(0.32, 0.38, 0.22, 1.0);     // herbe ou lande du genre de terre
uniform vec4 couleur_roche : source_color = vec4(0.36, 0.34, 0.31, 1.0);
uniform vec4 couleur_sable : source_color = vec4(0.62, 0.57, 0.45, 1.0);
uniform float roche = 0.0;          // 1 : terre de roche (plateau rocheux, îlot)
uniform float parcelles = 0.0;      // 1 : parcelles cultivées esquissées

varying float altitude;
varying vec3 normale_monde;
varying vec2 sol;

void vertex() {
	altitude = VERTEX.y;
	normale_monde = NORMAL;
	sol = (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.0)).xz;   // (e, −n) : motifs fixés au sol
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	float pente = 1.0 - clamp(normalize(normale_monde).y, 0.0, 1.0);
	float n1 = bruit_valeur(sol / 37.0);
	float n2 = bruit_valeur(sol / 9.0);
	vec3 c = couleur.rgb * (0.82 + 0.3 * n1) * (0.92 + 0.12 * n2);
	if (parcelles > 0.5) {
		vec2 cellule = floor(sol / vec2(140.0, 95.0));
		float h = hachage12(cellule);
		c = mix(c, c * vec3(1.15, 1.08, 0.75), step(0.62, h) * 0.6);
		c = mix(c, c * vec3(0.8, 0.9, 0.8), step(h, 0.2) * 0.5);
	}
	float rocheux = max(roche, smoothstep(0.35, 0.6, pente + 0.15 * (n2 - 0.5)));
	c = mix(c, couleur_roche.rgb * (0.8 + 0.35 * n2), rocheux);
	float plage = (1.0 - smoothstep(0.6, 2.2, altitude + 0.8 * (n1 - 0.5))) * (1.0 - roche * 0.7);
	c = mix(c, couleur_sable.rgb * (0.9 + 0.15 * n2), plage);
	// Bas mouillé, sombre, au ras de l'eau.
	c *= mix(0.55, 1.0, smoothstep(0.0, 0.5, altitude));
	ALBEDO = c;
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
