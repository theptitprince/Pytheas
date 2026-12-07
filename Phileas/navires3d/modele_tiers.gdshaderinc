// ETDEL © 2026 — corps commun des shaders des modèles 3D tiers : couleur, texture, couleurs des sommets, courbure de la Terre
// Matériau d'un modèle importé par la chaîne d'import (pytheas/outils/importer_modele.py, modele_tiers.gd) : la
// couleur du matériau (sRGB, comme StandardMaterial3D) multipliée par la texture et par la couleur des sommets
// (COLOR_0 du glTF, linéaire : les matériaux unis fusionnés par la chaîne y ont leur couleur cuite) ; sommets abaissés
// par la courbure de la Terre comme ceux de nos navires (courbure_navire.gdshaderinc).
#include "res://navires3d/courbure_navire.gdshaderinc"

uniform vec4 couleur : source_color = vec4(1.0);
uniform sampler2D texture_couleur : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float rugosite = 0.8;
uniform float metal = 0.0;
uniform float seuil_alpha = -1.0;       // > 0 : alpha découpé (MASK du glTF)
uniform float lueur = 0.0;              // éclairage propre : écrans d'une console reçue, la nuit (vue3d/timonerie.gd)
uniform vec3 lueur_fenetre = vec3(0.0); // 0.26.0 : fenêtres d'un navire reçu, la nuit (modele_tiers.gd, regler_nuit)

void vertex() {
	VERTEX = abaisser_local(VERTEX, MODEL_MATRIX);
}

void fragment() {
	vec4 t = texture(texture_couleur, UV);
	vec4 c = couleur * t * COLOR;
	if (seuil_alpha > 0.0 && c.a < seuil_alpha) {
		discard;
	}
	ALBEDO = c.rgb;
	ROUGHNESS = rugosite;
	METALLIC = metal;
	EMISSION = c.rgb * lueur + lueur_fenetre;
}
