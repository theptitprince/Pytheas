// ETDEL © 2026 — couverture nuageuse dans une direction : partagée par le ciel (qui la dessine) et les étoiles (qu'elle cache)
#include "res://poste/vue3d/bruit.gdshaderinc"

uniform float couverture = 0.45;                       // fraction du ciel couverte, 0 à 1
uniform vec2 derive = vec2(0.0);                       // m, décalage de la couche de nuages
uniform int octaves_nuages = 5;
uniform float voile = 0.0;                             // 0.15.1 : ciel couvert (couche uniforme), 0 à 1
uniform float altitude_nuages = 1500.0;                // m (0.15.1 : plus bas sous un ciel couvert)

const float ECHELLE_NUAGES = 2600.0;                   // m par unité de bruit

// Densité des nuages dans la direction d (d.y > 0), 0 à 1.
float nuages(vec3 d, int octaves) {
	vec2 p = d.xz * (altitude_nuages / max(d.y, 0.03)) + derive;
	float n = somme_octaves(p / ECHELLE_NUAGES, octaves);
	float seuil = mix(0.75, 0.25, couverture);
	return smoothstep(seuil, seuil + 0.22, n);
}

// Voile du ciel couvert dans la direction d, 0 à 1 : il cache les astres comme un nuage épais.
float part_voilee(vec3 d) {
	return voile * smoothstep(-0.05, 0.12, d.y);
}

// Part du ciel cachée dans la direction d (nuages et voile), 0 à 1.
float part_couverte(vec3 d, int octaves) {
	float couvert = d.y > 0.0 ? nuages(d, octaves) * smoothstep(0.0, 0.08, d.y) : 0.0;
	return max(couvert, part_voilee(d));
}
