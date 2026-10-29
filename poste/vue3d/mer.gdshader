// ETDEL © 2026 — mer de la vue 3D (J8) : vagues et rides, reflets du ciel, éclat du soleil et de la lune, petits fonds
// Surface plane abaissée par la courbure de la Terre (courbure.gdshaderinc) ; aucun déplacement des sommets : les
// vagues ne sont que des normales (pas de houle physique avant J20), la flottaison des navires reste juste.
// Vagues : somme de trains sinusoïdaux (technique des « vagues par somme de sinus » : Finch, GPU Gems, chap. 1, 2004)
// dont les vecteurs d'onde sont des multiples entiers de 2π/1000 m, donc périodiques de 1 000 m ; le poste passe la
// position du navire modulo 1 000 m (calculée en double précision) : la mer ne glisse pas avec le navire et la simple
// précision ne la fait pas trembler. Pulsation des vagues de gravité en eau profonde, ω = √(g·k). Deux familles :
// vagues de 13 à 110 m (pentes de 2 à 3,5 %) et rides de 2 à 9 m (pentes de 4 à 7 %), choix de rendu (ESTIME, mer
// calme à belle ; l'état de mer viendra du serveur en J20). Chaque train s'efface quand sa longueur d'onde devient
// plus courte que quatre fois l'empreinte d'un pixel (anticrénelage par fwidth, pas de moirage au loin).
// Reflets : modèle d'éclairage de Godot (carte de rayonnement du ciel, facteur de Fresnel de Schlick, F0 ≈ 0,02 pour
// l'eau : SPECULAR = 0,25), éclat spéculaire du soleil (lumière directionnelle) ; rugosité croissante au loin (les
// facettes trop petites pour être vues élargissent le reflet). Niveau élevé : reflets à l'écran (SSR) en plus.
// Petits fonds : teinte de l'eau selon la profondeur lue dans une texture des cotes publiées par le serveur (grille de
// 300 m de la bathymétrie, message zone) : turquoise sous 15 m, sable sous 3 m (choix de rendu).
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"
#include "res://poste/vue3d/bruit.gdshaderinc"

uniform vec2 decalage = vec2(0.0);  // (e, −n) du navire modulo 1 000 m
uniform float temps = 0.0;          // s
uniform vec4 couleur_profonde : source_color = vec4(0.02, 0.07, 0.1, 1.0);
uniform vec4 couleur_peu_profonde : source_color = vec4(0.04, 0.2, 0.2, 1.0);
uniform vec4 couleur_sable : source_color = vec4(0.25, 0.27, 0.2, 1.0);
uniform float pente = 1.0;          // facteur des pentes des vagues
uniform int nombre_vagues = 8;      // trains de vagues (niveau de rendu)
uniform int nombre_rides = 8;       // trains de rides (niveau de rendu)
uniform int octaves_clapot = 2;     // octaves du clapot irrégulier (bruit), niveau de rendu
// Profondeurs (m, positives vers le bas) : texture de la grille de la bathymétrie, position absolue du navire (e, n),
// origine (e_min, n_min) et taille (m) de la grille ; avec_fonds = 0 : eau profonde partout.
uniform sampler2D profondeurs : filter_linear, repeat_disable;
uniform vec2 position_navire = vec2(0.0);
uniform vec2 origine_fonds = vec2(0.0);
uniform vec2 taille_fonds = vec2(1.0);
uniform float avec_fonds = 0.0;

varying vec2 position_mer;
varying vec2 position_absolue;

const int VAGUES_MAX = 12;
const vec2 ONDES[VAGUES_MAX] = vec2[](vec2(9.0, 4.0), vec2(-5.0, 11.0), vec2(17.0, -7.0), vec2(23.0, 15.0),
		vec2(-37.0, 29.0), vec2(61.0, 44.0), vec2(14.0, -29.0), vec2(-29.0, -13.0), vec2(41.0, -53.0),
		vec2(73.0, 19.0), vec2(-19.0, 71.0), vec2(53.0, 61.0));
const float PENTES[VAGUES_MAX] = float[](0.035, 0.03, 0.03, 0.028, 0.026, 0.024, 0.024, 0.022, 0.02, 0.02, 0.02,
		0.018);
const vec2 RIDES[VAGUES_MAX] = vec2[](vec2(97.0, -71.0), vec2(-149.0, -113.0), vec2(131.0, 157.0),
		vec2(-211.0, 89.0), vec2(229.0, -167.0), vec2(-103.0, 263.0), vec2(311.0, 127.0), vec2(-281.0, -239.0),
		vec2(353.0, -293.0), vec2(-401.0, 197.0), vec2(173.0, 433.0), vec2(467.0, 241.0));
const float PENTES_RIDES[VAGUES_MAX] = float[](0.035, 0.032, 0.03, 0.03, 0.028, 0.028, 0.025, 0.025, 0.022,
		0.022, 0.02, 0.02);
const float DEUX_PI = 6.283185307179586;

void vertex() {
	position_mer = VERTEX.xz + decalage;
	position_absolue = vec2(VERTEX.x + position_navire.x, -VERTEX.z + position_navire.y);
	VERTEX.y -= abaissement(VERTEX);
}

vec2 train(vec2 onde, float pente_train, float empreinte) {
	vec2 k = onde * (DEUX_PI / 1000.0);
	float nombre = length(k);
	float longueur = DEUX_PI / nombre;
	float garde = clamp(1.0 - 4.0 * empreinte / longueur, 0.0, 1.0);
	float phase = dot(k, position_mer) - sqrt(9.81 * nombre) * temps;
	return pente_train * garde * cos(phase) * k / nombre;
}

// Bruit de valeur périodique de `periode` cellules (la mer reste périodique de 1 000 m : voir `decalage`).
float bruit_periodique(vec2 p, float periode) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	float a = hachage12(mod(i, periode));
	float b = hachage12(mod(i + vec2(1.0, 0.0), periode));
	float c = hachage12(mod(i + vec2(0.0, 1.0), periode));
	float d = hachage12(mod(i + vec2(1.0, 1.0), periode));
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// Pente (gradient) du clapot : bruit de cellule `cellule` m, différences centrées.
vec2 clapot(vec2 p, float cellule, vec2 glissement, float empreinte) {
	float periode = 1000.0 / cellule;
	vec2 q = p / cellule + glissement;
	float h = 0.2;
	float gx = bruit_periodique(q + vec2(h, 0.0), periode) - bruit_periodique(q - vec2(h, 0.0), periode);
	float gy = bruit_periodique(q + vec2(0.0, h), periode) - bruit_periodique(q - vec2(0.0, h), periode);
	float garde = clamp(1.0 - 3.0 * empreinte / cellule, 0.0, 1.0);
	return vec2(gx, gy) / (2.0 * h) * garde;
}

void fragment() {
	vec2 derivees = fwidth(position_mer);
	float empreinte = max(derivees.x, derivees.y);
	vec2 gradient = vec2(0.0);
	for (int i = 0; i < VAGUES_MAX; i++) {
		if (i >= nombre_vagues) {
			break;
		}
		gradient += train(ONDES[i], PENTES[i], empreinte);
	}
	for (int i = 0; i < VAGUES_MAX; i++) {
		if (i >= nombre_rides) {
			break;
		}
		gradient += train(RIDES[i], PENTES_RIDES[i], empreinte);
	}
	// Clapot irrégulier (casse la régularité des sinus) : cellules de 8, 3,125 et 1,25 m qui glissent lentement.
	if (octaves_clapot > 0) {
		gradient += 0.05 * clapot(position_mer, 8.0, vec2(temps * 0.06, temps * 0.035), empreinte);
	}
	if (octaves_clapot > 1) {
		gradient += 0.035 * clapot(position_mer, 3.125, vec2(-temps * 0.11, temps * 0.07), empreinte);
	}
	if (octaves_clapot > 2) {
		gradient += 0.025 * clapot(position_mer, 1.25, vec2(temps * 0.17, -temps * 0.13), empreinte);
	}
	gradient *= pente;
	vec3 normale_monde = normalize(vec3(-gradient.x, 1.0, -gradient.y));
	// Au loin, l'œil voit surtout les facettes tournées vers lui (elles masquent les autres) : normale moyenne
	// inclinée vers l'œil, ce qui modère le reflet rasant du ciel (choix de rendu).
	float loin = length(VERTEX);
	vec3 normale_vue = normalize((VIEW_MATRIX * vec4(normale_monde, 0.0)).xyz);
	NORMAL = normalize(normale_vue + normalize(-VERTEX) * 0.3 * smoothstep(150.0, 3000.0, loin));
	vec3 couleur = couleur_profonde.rgb;
	if (avec_fonds > 0.5) {
		vec2 uv = (position_absolue - origine_fonds) / taille_fonds;
		if (uv.x >= 0.0 && uv.x <= 1.0 && uv.y >= 0.0 && uv.y <= 1.0) {
			float profondeur = texture(profondeurs, uv).r;
			couleur = mix(couleur, couleur_peu_profonde.rgb, 1.0 - smoothstep(3.0, 15.0, profondeur));
			couleur = mix(couleur, couleur_sable.rgb, 1.0 - smoothstep(0.5, 3.0, profondeur));
		}
	}
	ALBEDO = couleur;
	ROUGHNESS = mix(0.04, 0.12, smoothstep(300.0, 6000.0, loin));
	METALLIC = 0.0;
	SPECULAR = 0.25;
}
