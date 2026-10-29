// ETDEL © 2026 — bordé d'un navire 3D : livrée peinte selon la hauteur au-dessus de la flottaison (repère du modèle)
// Bandes horizontales nettes quel que soit le maillage : carène (antisalissure) sous ligne_carene, coque jusqu'à la
// limite (qui monte vers l'avant de limite_ar à limite_av, à partir de x_debut), bande de couleur au-dessus, puis haut
// de coque. Repère local du modèle : x navire = −Z, hauteur = Y. Bords lissés par fwidth (pas d'escalier au loin).
shader_type spatial;
render_mode cull_back;

#include "res://navires3d/courbure_navire.gdshaderinc"

uniform vec4 couleur_carene : source_color = vec4(0.45, 0.1, 0.08, 1.0);
uniform float ligne_carene = 0.4;
uniform vec4 couleur_coque : source_color = vec4(0.08, 0.08, 0.09, 1.0);
uniform vec4 couleur_haut : source_color = vec4(0.08, 0.08, 0.09, 1.0);
uniform float limite_ar = 100.0;
uniform float limite_av = 100.0;
uniform float x_debut = 0.0;
uniform float x_fin = 100.0;
uniform vec4 couleur_bande : source_color = vec4(0.1, 0.6, 0.7, 1.0);
uniform float bande_ecart = 0.3;
uniform float bande_epaisseur = 0.0;
uniform vec4 couleur_liseret : source_color = vec4(1.0);
uniform float liseret = 0.0;          // épaisseur d'un liseré (m) au-dessus de la ligne de carène ; 0 : aucun
uniform float rugosite = 0.55;

varying vec3 local;

void vertex() {
	local = VERTEX;
	VERTEX = abaisser_local(VERTEX, MODEL_MATRIX);
}

float marche(float valeur, float seuil) {
	float w = max(fwidth(valeur), 1e-4) * 0.75;
	return smoothstep(seuil - w, seuil + w, valeur);
}

void fragment() {
	float x = -local.z;
	float z = local.y;
	float t = smoothstep(x_debut, x_fin, x);
	float limite = mix(limite_ar, limite_av, t * t);
	vec3 c = mix(couleur_coque.rgb, couleur_haut.rgb, marche(z, limite));
	if (bande_epaisseur > 0.0) {
		float dans = marche(z, limite + bande_ecart) * (1.0 - marche(z, limite + bande_ecart + bande_epaisseur));
		c = mix(c, couleur_bande.rgb, dans);
	}
	if (liseret > 0.0) {
		float dans = marche(z, ligne_carene) * (1.0 - marche(z, ligne_carene + liseret));
		c = mix(c, couleur_liseret.rgb, dans);
	}
	c = mix(couleur_carene.rgb, c, marche(z, ligne_carene));
	ALBEDO = c;
	ROUGHNESS = rugosite;
	METALLIC = 0.15;
	SPECULAR = 0.45;
}
