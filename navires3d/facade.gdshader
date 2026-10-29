// ETDEL © 2026 — murs des superstructures d'un navire 3D : peinture et fenêtres dessinées (jour : verre sombre qui
// reflète le ciel ; nuit : une partie des fenêtres éclairées, timonerie sombre)
// Paramètres portés par les sommets : COLOR.rgb couleur du mur, COLOR.a sorte de fenêtres (dixièmes : 0 aucune,
// 1 cabines, 2 salons, 3 timonerie, 4 hublots, 5 bureaux, 6 portes vitrées) ; UV = (hauteur d'un pont, hauteur de
// référence des ponts) ; UV2 = étendue (début, fin) des fenêtres le long du mur, dans la coordonnée horizontale du mur
// (Z local pour un mur de bordé, X local pour une façade avant ou arrière). Dimensions des fenêtres : ESTIME, ordres de
// grandeur usuels (cabine 1,0 × 1,1 m ; salon 2,6 × 1,7 m ; timonerie 1,45 × 1,45 m, allège à 1,0 m).
shader_type spatial;
render_mode cull_back;

#include "res://navires3d/courbure_navire.gdshaderinc"

uniform float nuit = 0.0;           // 0 : jour ; 1 : nuit (fenêtres éclairées)
uniform vec4 couleur_vitre : source_color = vec4(0.07, 0.1, 0.13, 1.0);
uniform vec4 couleur_lumiere : source_color = vec4(1.0, 0.8, 0.52, 1.0);
uniform float graine = 0.0;         // varie l'éclairage d'un navire à l'autre

varying vec3 local;
varying vec3 normale_locale;
varying vec4 parametres;
varying vec4 teinte;

void vertex() {
	local = VERTEX;
	normale_locale = NORMAL;
	parametres = vec4(UV, UV2);
	teinte = COLOR;
	VERTEX = abaisser_local(VERTEX, MODEL_MATRIX);
}

float marche(float valeur, float seuil) {
	float w = max(fwidth(valeur), 1e-4) * 0.6;
	return smoothstep(seuil - w, seuil + w, valeur);
}

float hachage(vec3 p) {
	return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
}

void fragment() {
	int sorte = int(round(teinte.a * 10.0));
	vec3 mur = lineaire(teinte.rgb);
	float verre = 0.0;
	float allume = 0.0;
	if (sorte > 0 && abs(normale_locale.y) < 0.6) {
		// Fenêtre de la sorte : largeur, pas, allège (depuis le pont), hauteur, part éclairée la nuit.
		float largeur = 1.0; float pas_h = 2.6; float seuil = 1.0; float hauteur = 1.1; float part = 0.35;
		if (sorte == 2) { largeur = 2.6; pas_h = 3.0; seuil = 0.7; hauteur = 1.7; part = 0.9; }
		else if (sorte == 3) { largeur = 1.45; pas_h = 1.6; seuil = 1.0; hauteur = 1.45; part = 0.0; }
		else if (sorte == 4) { largeur = 0.6; pas_h = 1.8; seuil = 1.2; hauteur = 0.6; part = 0.3; }
		else if (sorte == 5) { largeur = 1.1; pas_h = 3.8; seuil = 1.1; hauteur = 0.95; part = 0.5; }
		else if (sorte == 6) { largeur = 1.8; pas_h = 2.2; seuil = 0.1; hauteur = 2.1; part = 0.8; }
		bool cote = abs(normale_locale.x) > abs(normale_locale.z);
		float s = cote ? local.z : local.x;
		float s0 = parametres.z;
		float s1 = parametres.w;
		float marge = 0.6;
		float longueur = s1 - s0 - 2.0 * marge;
		float nombre = floor((longueur - largeur) / pas_h) + 1.0;
		if (longueur > largeur && nombre >= 1.0) {
			float debut = s0 + 0.5 * (s1 - s0 - ((nombre - 1.0) * pas_h + largeur));
			float u = s - debut;
			float cellule = floor(u / pas_h);
			float uc = u - cellule * pas_h;
			float h = local.y - parametres.y;
			float niveau = floor(h / max(parametres.x, 0.5));
			float hc = h - niveau * parametres.x;
			float dedans_h = marche(uc, 0.0) * (1.0 - marche(uc, largeur));
			if (cellule < 0.0 || cellule > nombre - 1.0) {
				dedans_h = 0.0;
			}
			float dedans_v = marche(hc, seuil) * (1.0 - marche(hc, seuil + hauteur));
			if (sorte == 4) {
				vec2 q = vec2(uc - 0.5 * largeur, hc - seuil - 0.5 * hauteur);
				float r = length(q);
				float w = max(fwidth(r), 1e-4);
				dedans_h = 1.0 - smoothstep(0.5 * largeur - w, 0.5 * largeur + w, r);
				dedans_v = (cellule < 0.0 || cellule > nombre - 1.0) ? 0.0 : 1.0;
			}
			verre = dedans_h * dedans_v;
			// Au loin, le motif devient plus fin que le pixel : fondu vers la couverture moyenne.
			float loin = clamp(fwidth(s) / largeur * 2.0 - 0.5, 0.0, 1.0);
			float couverture = (largeur / pas_h) * (hauteur / max(parametres.x, 0.5)) * 0.85;
			verre = mix(verre, couverture, loin);
			float cote_signe = cote ? sign(normale_locale.x) : 2.0 * sign(normale_locale.z);
			allume = step(hachage(vec3(cellule, niveau, cote_signe + graine)), part);
			allume = mix(allume, part, loin);
		}
	}
	ALBEDO = mix(mur, couleur_vitre.rgb, verre);
	ROUGHNESS = mix(0.62, 0.08, verre);
	SPECULAR = mix(0.4, 0.9, verre);
	METALLIC = mix(0.0, 0.2, verre);
	EMISSION = couleur_lumiere.rgb * (verre * allume * nuit * 2.2);
}
