// ETDEL © 2026 — terrain du décor 3D en tuiles (J11c) : orthophoto ou couleurs par sommet, falaises, courbure, lointain
// Matériau « sol » des tuiles (vue3d/decor_tuiles.gd) : couleur de l'orthophoto (texture intégrée au .glb) ; sur les
// pentes fortes et les murs du bord de l'eau, où la photo verticale n'a pas de sens, couleur de la falaise (craie par
// défaut, choix de rendu) légèrement bruitée ; bas mouillé sombre au ras de l'eau. Lointain : couleurs par sommet, et
// les fragments situés sous une tuile affichée sont écartés (texture `masque` : une case par tuile, 1 = affichée).
// Modèles tiers (scènes MSFS) : couleur et texture de leur matériau, sans falaise. Courbure de la Terre comme le reste
// du décor (courbure.gdshaderinc).
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"
#include "res://poste/vue3d/bruit.gdshaderinc"

uniform sampler2D texture_sol : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float avec_texture = 1.0;
uniform float couleurs_sommets = 0.0;
uniform vec4 couleur : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform vec4 couleur_falaise : source_color = vec4(0.91, 0.90, 0.87, 1.0);
uniform float falaise = 1.0;            // part de la couleur de falaise sur les pentes fortes (0 : aucune)
uniform float rugosite = 0.95;
uniform float lointain = 0.0;           // 1 : fragments sous une tuile affichée écartés
uniform sampler2D masque : filter_nearest, repeat_disable;
uniform vec2 origine_masque = vec2(0.0);  // (e_min, n_min) de la grille des tuiles, m
uniform float taille_tuile = 2000.0;
uniform vec2 dimensions_masque = vec2(1.0);  // (colonnes j, lignes i)
uniform float eau = 0.0;                // hauteur du monde de la surface de l'eau (bas mouillé au-dessous)
// Monde en pyramide (decor_tuiles.gd, _masquer) : tuiles plus fines affichées au-dessus, 4 bords chacune (nx, ny, c, 0) dans
// le repère de la tuile (x Est, y Nord) ; un fragment dont les quatre nx·x + ny·y + c sont positifs est sous l'une d'elles.
uniform int nombre_masques = 0;
uniform vec4 masques[64];               // 4 × MASQUES_MAX de decor_tuiles.gd

varying vec3 local;
varying vec3 normale_monde;
varying float hauteur_monde;

void vertex() {
	local = (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.0)).xyz;
	normale_monde = NORMAL;
	hauteur_monde = VERTEX.y;
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	vec4 p = vec4(local.x, -local.z, 1.0, 0.0);
	for (int k = 0; k < nombre_masques; k++) {
		if (dot(masques[4 * k], p) >= 0.0 && dot(masques[4 * k + 1], p) >= 0.0
				&& dot(masques[4 * k + 2], p) >= 0.0 && dot(masques[4 * k + 3], p) >= 0.0) {
			discard;
		}
	}
	if (lointain > 0.5) {
		vec2 ij = floor(vec2((local.x - origine_masque.x) / taille_tuile, (-local.z - origine_masque.y) / taille_tuile));
		if (ij.x >= 0.0 && ij.y >= 0.0 && ij.x < dimensions_masque.x && ij.y < dimensions_masque.y) {
			if (texture(masque, (ij + 0.5) / dimensions_masque).r > 0.5) {
				discard;
			}
		}
	}
	vec3 c = couleur.rgb;
	if (avec_texture > 0.5) {
		c *= texture(texture_sol, UV).rgb;
	}
	if (couleurs_sommets > 0.5) {
		c *= COLOR.rgb;
	}
	float pente = 1.0 - clamp(normalize(normale_monde).y, 0.0, 1.0);
	float f = falaise * smoothstep(0.30, 0.55, pente);
	float n = bruit_valeur(local.xz / 6.0 + vec2(local.y / 2.5, 0.0));
	c = mix(c, couleur_falaise.rgb * (0.78 + 0.32 * n), f);
	c *= mix(0.5, 1.0, smoothstep(eau - 0.3, eau + 0.6, hauteur_monde));
	ALBEDO = c;
	ROUGHNESS = rugosite;
	SPECULAR = 0.2;
}
