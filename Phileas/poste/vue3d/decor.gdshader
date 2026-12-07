// ETDEL © 2026 — matériau du décor de la vue 3D : couleur unie ou rayures, fenêtres, bas mouillé, courbure, brume
// J8 : fenêtres des bâtiments (grille de baies sur les murs, vitres sombres de jour, une partie éclairée la nuit selon
// `nuit`), bas des ouvrages sombre et mouillé sous `laisse` m (algues), légère émission propre (`clarte`) qui garde
// lisibles de près les couleurs réglementaires des marques (choix de rendu, ESTIME), bandes horizontales (`bandes`).
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"
#include "res://poste/vue3d/bruit.gdshaderinc"

uniform vec4 couleur : source_color = vec4(0.5, 0.5, 0.5, 1.0);
uniform vec4 couleur2 : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float rayures = 0.0;        // nombre de rayures verticales sur le tour (0 : uni) ; eaux saines
uniform float rugosite = 0.9;
uniform float emission = 0.0;       // éclairage propre (fenêtres éclairées la nuit, lanterne)
uniform float clarte = 0.0;         // émission de la couleur elle-même (marques, de jour comme de nuit)
uniform float fenetres = 0.0;       // 1 : grille de fenêtres sur les murs
uniform vec2 baie = vec2(3.2, 3.4); // m, pas horizontal et vertical des fenêtres
uniform vec2 etages = vec2(1.5, 1000.0);  // m (hauteur au-dessus du zéro) : bas et haut de la zone des fenêtres
uniform float nuit = 0.0;           // 0 à 1 : part des fenêtres éclairées la nuit
uniform vec4 couleur_vitres : source_color = vec4(0.12, 0.15, 0.18, 1.0);
uniform float laisse = -100.0;      // m (monde) : sous cette hauteur, bas mouillé sombre
uniform float relief = 0.0;         // variation de teinte par bruit (enrochements, béton vieilli)

varying vec3 local;
varying vec3 normale_locale;
varying float hauteur_monde;

void vertex() {
	local = (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.0)).xyz;
	normale_locale = (inverse(MODEL_MATRIX) * vec4(NORMAL, 0.0)).xyz;
	hauteur_monde = VERTEX.y;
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
	if (relief > 0.0) {
		c *= 1.0 - relief + relief * 2.0 * bruit_valeur(local.xz * 0.9 + local.y * 0.7);
	}
	vec3 lumineux = vec3(0.0);
	if (fenetres > 0.5) {
		vec3 n = normalize(normale_locale);
		if (abs(n.y) < 0.3 && hauteur_monde > etages.x && hauteur_monde < etages.y) {
			float le_long = abs(n.x) > abs(n.z) ? local.z : local.x;
			vec2 cellule = vec2(le_long / baie.x, (hauteur_monde - etages.x) / baie.y);
			vec2 f = fract(cellule);
			float dans_baie = step(0.2, f.x) * step(f.x, 0.8) * step(0.3, f.y) * step(f.y, 0.8);
			if (dans_baie > 0.5) {
				c = couleur_vitres.rgb;
				float allumee = step(0.45, hachage12(floor(cellule) + floor(local.xz * 0.01)));
				lumineux = vec3(1.0, 0.78, 0.45) * allumee * nuit * 1.6;
			}
		}
	}
	if (hauteur_monde < laisse) {
		c *= 0.45;
	}
	ALBEDO = c;
	ROUGHNESS = rugosite;
	EMISSION = c * (emission + clarte) + lumineux;
}
