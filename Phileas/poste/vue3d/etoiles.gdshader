// ETDEL © 2026 — étoiles de la vue 3D : points du catalogue réel, orientés d'après l'orientation du ciel du serveur
// Un point par étoile : VERTEX = direction équatoriale J2000 (unitaire), UV.x = magnitude visuelle, COLOR = teinte. Points
// rejetés à l'infini : cachés par le navire, la terre et la mer ; taille en pixels, quel que soit le champ. Extinction
// par l'atmosphère selon la masse d'air ; cachées par les nuages et le voile (mêmes paramètres que ciel.gdshader), par
// le disque de la lune ; `etoiles` porte la clarté du ciel et la brume. Matériau à part de celui du ciel : un
// paramètre du ciel changé recalcule la carte de rayonnement, et l'orientation change à chaque état reçu.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

#include "res://poste/vue3d/nuages.gdshaderinc"

uniform mat3 orientation = mat3(1.0);                  // équatorial J2000 vers repère Godot
uniform float etoiles = 0.0;                           // 0 (aucune) à 1 (nuit noire)
uniform vec3 direction_lune = vec3(0.0, -1.0, 0.0);
uniform float rayon_lune = 0.004509;                   // rad, comme ciel.gdshader

const float EXTINCTION = 0.25;                         // magnitudes par masse d'air, ESTIME : air clair au niveau de la mer
const float MAGNITUDE_LIMITE = 6.0;                    // œil nu, au zénith
// Éclat à l'écran : flux^CONTRASTE (ESTIME, choix de rendu : un écran ne rend pas un rapport de 1 à 1 000).
const float CONTRASTE = 0.6;
const float ECLAT = 6.0;                               // ESTIME, étoile de magnitude 0

varying flat vec3 lumiere;

void vertex() {
	vec3 d = normalize(orientation * VERTEX);
	vec4 p = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX) * d, 1.0);
	POSITION = vec4(p.xy, CLIP_SPACE_FAR * p.w, p.w);  // à l'infini, dans chaque moteur de rendu
	// Masse d'air : Kasten et Young (1989), hauteur en degrés ; extinction comptée à partir du zénith.
	float sin_h = max(d.y, 0.0);
	float masse = 1.0 / (sin_h + 0.50572 * pow(degrees(asin(min(sin_h, 1.0))) + 6.07995, -1.6364));
	float magnitude = UV.x + EXTINCTION * (masse - 1.0);
	float eclat = ECLAT * pow(10.0, -0.4 * CONTRASTE * magnitude) * smoothstep(MAGNITUDE_LIMITE + 0.5, MAGNITUDE_LIMITE - 0.5, magnitude);
	eclat *= etoiles * step(0.0, d.y) * (1.0 - part_couverte(d, octaves_nuages));
	eclat *= step(rayon_lune, distance(d, direction_lune));
	lumiere = COLOR.rgb * eclat;
	// Les plus brillantes s'étalent un peu plus : 3 px, jusqu'à 7 px pour Sirius.
	POINT_SIZE = 3.0 + 4.0 * clamp(eclat / 12.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = POINT_COORD * 2.0 - 1.0;
	ALBEDO = lumiere * exp(-4.0 * dot(p, p));
	// Forward+ code ensuite la couleur en sRGB, pas Compatibility : même éclat à l'écran dans les deux.
	if (!OUTPUT_IS_SRGB) {
		ALBEDO = pow(min(ALBEDO, vec3(1.5)), vec3(2.2));
	}
}
