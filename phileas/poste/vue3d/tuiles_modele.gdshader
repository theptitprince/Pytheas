// ETDEL © 2026 — objets de modèle d'une scène du décor 3D (matières SketchUp) : même rendu que le visualiseur du décor
// Le sol et les ouvrages de la scène portent leur lumière dans le fichier, fixe (tuiles_cuites.gdshader) ; les objets posés dessus reçoivent ici
// une lumière fixe du même ordre, celle du visualiseur (soleil et ambiance constants), calculée sans le moteur : l'ambiance tirée du ciel de la
// passerelle les brûlait (Jetée Est blanche). Faces visibles des deux côtés (les modèles en ont d'ouvertes), textures répétées, bord des
// feuillages et grilles coupé au seuil glTF (masque alpha). Courbure de la Terre comme tout le décor ; `nuit` assombrit comme la photo cuite.
shader_type spatial;
render_mode world_vertex_coords, cull_disabled, unshaded;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform sampler2D texture_sol : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float avec_texture = 0.0;
uniform vec4 couleur : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float metal = 0.0;
uniform float nuit = 0.0;               // 0 : jour ; 1 : nuit
uniform float clarte_nuit = 0.05;       // ESTIME : comme tuiles_cuites.gdshader, à juger à l'écran

// Lumière du visualiseur du décor (visualiseur.gd : soleil de rotation -50°, -30°, énergie 1 ; ambiance 0,6) ; REFLET : ESTIME, ciel reflété, réglé
// sur les captures du visualiseur.
const vec3 SOLEIL = vec3(-0.321, 0.766, 0.557);
const float AMBIANCE = 0.6;
const float ENERGIE_SOLEIL = 1.0;
const float REFLET = 0.55;

varying vec3 normale_monde;

void vertex() {
	normale_monde = NORMAL;
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	vec4 c = couleur;
	if (avec_texture > 0.5) {
		c *= texture(texture_sol, UV);
	}
	vec3 n = normalize(normale_monde) * (FRONT_FACING ? 1.0 : -1.0);
	float diffus = (1.0 - metal) * (AMBIANCE + ENERGIE_SOLEIL * max(dot(n, SOLEIL), 0.0));
	vec3 reflet = mix(vec3(0.04), c.rgb, metal) * REFLET;
	ALBEDO = (c.rgb * diffus + reflet) * mix(1.0, clarte_nuit, nuit);
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;      // glTF 2.0 : alphaCutoff par défaut ; les fichiers du modèle n'en donnent pas d'autre
}
