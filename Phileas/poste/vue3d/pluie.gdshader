// ETDEL © 2026 — pluie de la vue 3D (0.15.1) : traits de gouttes qui tombent, sur des cylindres autour de l'œil
// Technique classique des jeux (« rain cylinders ») : trois cylindres ouverts, centrés sur l'œil (sans tourner avec le
// regard), inclinés selon le vent apparent (vue3d/pluie.gd) ; sur chaque cylindre, des colonnes de traits qui défilent
// vers le bas (vitesse de chute des gouttes de pluie : 6 à 9 m/s ; Gunn et Kinzer 1949). Densité selon l'intensité de
// la pluie publiée (0 à 1), luminosité selon l'éclairement de la scène ; la brume de la scène s'y applique. Choix de
// rendu, ESTIME. Bruit : bruit.gdshaderinc (hachage de David Hoskins, licence MIT).
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

#include "res://poste/vue3d/bruit.gdshaderinc"

uniform float intensite = 0.0;       // 0 à 1
uniform float temps = 0.0;           // s (horloge)
uniform float rayon = 5.0;           // m
uniform float demi_hauteur = 8.0;    // m
uniform float vitesse = 8.0;         // m/s, chute apparente le long du cylindre
uniform float lumiere = 1.0;         // éclairement de la scène, 0 à 1
uniform float graine = 0.0;

varying vec3 locale;

void vertex() {
	locale = VERTEX;
}

void fragment() {
	float angle = atan(locale.z, locale.x);
	float x = angle * rayon;                     // m le long du cylindre
	float y = locale.y;                          // m
	// Colonnes : plus serrées quand il pleut fort ; largeur à l'écran à peu près constante d'un cylindre à l'autre.
	float largeur = 0.045 * rayon / 5.0 + 0.02;
	float colonne = floor(x / largeur);
	float dans_colonne = fract(x / largeur);
	float h1 = hachage12(vec2(colonne, graine));
	float h2 = hachage12(vec2(colonne * 1.37 + 11.0, graine + 3.0));
	float h3 = hachage12(vec2(colonne * 0.71 + 5.0, graine + 7.0));
	float cellule = 1.6 + 1.4 * h3;              // m entre deux gouttes d'une colonne
	float yy = y + temps * vitesse * (0.85 + 0.3 * h1) + h2 * 37.0;
	float rang = floor(yy / cellule);
	float dans_cellule = fract(yy / cellule);
	float present = step(1.0 - mix(0.04, 0.4, intensite), hachage12(vec2(colonne, rang + graine * 13.0)));
	float longueur = (0.28 + 0.25 * h2) / cellule;
	float trait = smoothstep(0.0, longueur * 0.3, dans_cellule) * (1.0 - smoothstep(longueur * 0.6, longueur,
			dans_cellule));
	float travers = 1.0 - smoothstep(0.04, 0.14, abs(dans_colonne - 0.5));
	float bords = 1.0 - smoothstep(0.6, 1.0, abs(y) / demi_hauteur);
	float a = trait * travers * present * bords * (0.07 + 0.13 * intensite);
	ALBEDO = vec3(0.78, 0.8, 0.83) * (0.12 + 0.88 * lumiere);
	ALPHA = clamp(a, 0.0, 1.0);
}
