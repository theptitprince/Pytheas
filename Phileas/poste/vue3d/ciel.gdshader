// ETDEL © 2026 — ciel de la vue 3D (J8) : dégradé, lueur du soleil, soleil, lune et sa phase, nuages
// Couleurs données par le poste selon la hauteur du soleil publiée par le serveur (socle/ciel.gd) ; choix de rendu.
// Lune : direction calculée par le poste (socle/ciel.gd, formules de faible précision) ; disque de 15,5′ de
// demi-diamètre, éclairé du côté du soleil (normale de la sphère lunaire face à l'observateur, produit scalaire avec la
// direction du soleil : la phase et l'orientation du croissant en découlent), lumière cendrée faible, mers lunaires
// esquissées par du bruit. Nuages : couche plane à 1 500 m vue en perspective (somme d'octaves de bruit de valeur,
// nuages.gdshaderinc), couverture et décalage (dérive) donnés par le poste, éclairés du côté du soleil, gris dessous,
// fondus dans la brume de l'horizon ; ils cachent étoiles (etoiles.gdshader), lune et soleil. Passe de la carte de rayonnement
// (AT_CUBEMAP_PASS) : nuages à trois octaves, sans disques (reflets et lumière ambiante seulement).
// 0.15.1 : couverture publiée (nuages) ; voile (ciel couvert, stratus) : couche basse uniforme et grise, à peine
// modelée, qui cache le soleil et les astres ; plafond plus bas sous un ciel couvert (`altitude_nuages`).
shader_type sky;

#include "res://poste/vue3d/nuages.gdshaderinc"

uniform vec3 zenith : source_color = vec3(0.16, 0.38, 0.76);
uniform vec3 horizon : source_color = vec3(0.68, 0.79, 0.9);
uniform vec3 lueur : source_color = vec3(0.9, 0.92, 0.95);
uniform vec3 couleur_soleil : source_color = vec3(1.0, 0.98, 0.94);
uniform vec3 direction_soleil = vec3(0.0, 1.0, 0.0);   // vers le soleil, repère Godot
uniform vec3 direction_lune = vec3(0.0, -1.0, 0.0);     // vers la lune, repère Godot
uniform float lune = 0.0;                              // 0 : invisible, 1 : nuit noire (disque à pleine luminance)
uniform float rayon_lune = 0.004509;                   // rad
uniform vec3 nuages_clair : source_color = vec3(1.0, 1.0, 1.0);
uniform vec3 nuages_sombre : source_color = vec3(0.55, 0.58, 0.63);
uniform float pollution = 0.0;                         // lueur des villes à l'horizon la nuit (0 à 1)
uniform vec3 couleur_voile : source_color = vec3(0.5, 0.52, 0.55);

void sky() {
	vec3 d = normalize(EYEDIR);
	float haut = max(d.y, 0.0);
	vec3 c = mix(horizon, zenith, pow(haut, 0.45));
	vec2 horizontal = normalize(d.xz + vec2(1e-6));
	vec2 soleil_h = normalize(direction_soleil.xz + vec2(1e-6));
	float vers_soleil = max(dot(horizontal, soleil_h), 0.0);
	c = mix(c, lueur, pow(vers_soleil, 4.0) * exp(-haut * 7.0) * 0.85);
	c += vec3(0.55, 0.48, 0.42) * pollution * exp(-haut * 30.0) * 0.012;
	vec3 s = normalize(direction_soleil);
	float cosinus = dot(d, s);
	float couvert = part_couverte(d, AT_CUBEMAP_PASS ? 3 : octaves_nuages);
	if (!AT_CUBEMAP_PASS) {
		c += couleur_soleil * smoothstep(0.99996, 0.99999, cosinus) * 30.0 * (1.0 - couvert);
		if (lune > 0.0) {
			vec3 m = normalize(direction_lune);
			float angle = acos(clamp(dot(d, m), -1.0, 1.0));
			if (angle < rayon_lune * 4.0) {
				vec3 t = (d - m * dot(d, m)) / rayon_lune;
				float r2 = dot(t, t);
				if (r2 < 1.0) {
					vec3 normale = t - m * sqrt(1.0 - r2);
					float eclaire = smoothstep(-0.04, 0.06, dot(normale, s));
					vec3 base = cross(m, vec3(0.0, 1.0, 0.0));
					vec3 haut_lune = normalize(cross(base, m) + vec3(1e-6));
					vec2 uv_lune = vec2(dot(t, normalize(base + vec3(1e-6))), dot(t, haut_lune));
					float mers = 0.72 + 0.28 * smoothstep(0.35, 0.65, somme_octaves(uv_lune * 2.2 + 3.0, 3));
					vec3 disque = vec3(0.98, 0.96, 0.9) * mers * (eclaire + 0.03);
					c = mix(c, disque * 0.8, lune * smoothstep(1.0, 0.85, r2) * (1.0 - couvert));
				}
				c += vec3(0.6, 0.65, 0.75) * lune * 0.25 * exp(-angle / (rayon_lune * 1.2)) * (1.0 - couvert);
			}
		}
	}
	c += couleur_soleil * pow(max(cosinus, 0.0), 300.0) * 0.6;
	if (couvert > 0.0) {
		// Nuages : clairs du côté du soleil, sombres dessous ; liseré lumineux autour du soleil.
		float face = 0.5 + 0.5 * dot(d, s);
		vec3 teinte = mix(nuages_sombre, nuages_clair, face * 0.7 + 0.3 * (1.0 - couvert));
		teinte += couleur_soleil * pow(max(cosinus, 0.0), 12.0) * 0.5 * (1.0 - couvert);
		// Fondus dans la brume de l'horizon.
		teinte = mix(horizon, teinte, smoothstep(0.0, 0.25, d.y));
		c = mix(c, teinte, couvert * 0.92);
	}
	if (voile > 0.0) {
		// Ciel couvert : gris uniforme modelé de bandes plus sombres (bruit étiré, qui dérive avec les nuages).
		vec2 pv = d.xz * (altitude_nuages * 0.6 / max(d.y, 0.05)) + derive * 0.8;
		float modele = somme_octaves(pv / vec2(1800.0, 900.0), AT_CUBEMAP_PASS ? 2 : 3);
		vec3 gris = couleur_voile * (0.82 + 0.3 * modele) * mix(0.92, 1.0, smoothstep(0.0, 0.4, d.y));
		gris = mix(horizon, gris, smoothstep(-0.02, 0.2, d.y));
		c = mix(c, gris, part_voilee(d));
	}
	if (d.y < 0.0) {
		// Sous l'horizon géométrique (entre lui et l'horizon de la mer, abaissé par la courbure) : couleur de
		// l'horizon, à peine plus sombre par beau temps (0.15.1 : pas de liseré sombre sous un ciel couvert).
		c = horizon * mix(0.85, 1.0, voile);
	}
	COLOR = c;
}
