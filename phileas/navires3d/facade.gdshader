// ETDEL © 2026 — murs des superstructures d'un navire 3D : peinture et fenêtres dessinées (jour : verre sombre qui
// reflète le ciel ; nuit : une partie des fenêtres éclairées, timonerie sombre), bandeau de livrée, joints des ponts,
// salissures légères
// Paramètres portés par les sommets : COLOR.rgb couleur du mur, COLOR.a sorte de fenêtres (dixièmes : 0 aucune,
// 1 cabines, 2 salons, 3 timonerie, 4 hublots, 5 bureaux, 6 portes vitrées, 7 fenêtres carrées de façade, 8 grands
// hublots ronds) ; UV = (hauteur d'un pont, hauteur de référence des ponts) ; UV2 = étendue (début, fin) des fenêtres
// le long du mur, dans la coordonnée horizontale du mur (Z local pour un mur de bordé, X local pour une façade avant ou
// arrière). Dimensions des fenêtres : ESTIME, ordres de grandeur usuels (cabine 1,0 × 1,1 m ; salon 2,6 × 1,7 m ;
// timonerie 1,45 × 1,45 m, allège à 1,0 m) ; 7 et 8 : façade et ponts 8 et 9 de la classe E-Flexer, relevés sur
// photographies (docs/recherches/j8_navires_3d.md § 3.2.1 : fenêtres carrées ≈ 1,5 m, hublots ronds ≈ 1,1 m au pas de
// ≈ 2,4 m).
// 0.15.1 (remarque d'ETDEL : un navire tout blanc « fait navire-hôpital ») : bandeau de livrée entre bandeau_bas et
// bandeau_haut (m au-dessus de la flottaison, repère du modèle ; les fenêtres y restent sombres : vitrage continu),
// joint sombre à chaque pont, et `salissure` (0 à 1) : taches larges, coulures sous les fenêtres et au pied des ponts
// (choix d'affichage, ESTIME : un navire en service n'a jamais une peinture uniforme).
shader_type spatial;
render_mode cull_back;

#include "res://navires3d/courbure_navire.gdshaderinc"
#include "res://navires3d/vagues_livree.gdshaderinc"

uniform float nuit = 0.0;           // 0 : jour ; 1 : nuit (fenêtres éclairées)
uniform vec4 couleur_vitre : source_color = vec4(0.045, 0.06, 0.08, 1.0);
uniform vec4 couleur_lumiere : source_color = vec4(1.0, 0.8, 0.52, 1.0);
uniform float graine = 0.0;         // varie l'éclairage d'un navire à l'autre
uniform vec4 couleur_bandeau : source_color = vec4(0.09, 0.15, 0.29, 1.0);
uniform float bandeau_bas = -1.0;   // m ; bandeau_haut <= bandeau_bas : pas de bandeau
uniform float bandeau_haut = -1.0;
uniform float salissure = 0.0;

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

// Bruit de valeur lissé (taches de salissure).
float bruit(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hachage(vec3(i, graine));
	float b = hachage(vec3(i + vec2(1.0, 0.0), graine));
	float c = hachage(vec3(i + vec2(0.0, 1.0), graine));
	float d = hachage(vec3(i + vec2(1.0, 1.0), graine));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void fragment() {
	int sorte = int(round(teinte.a * 10.0));
	vec3 mur = lineaire(teinte.rgb);
	bool vertical = abs(normale_locale.y) < 0.6;
	bool cote = abs(normale_locale.x) > abs(normale_locale.z);
	float s = cote ? local.z : local.x;
	float h = local.y - parametres.y;
	float niveau = floor(h / max(parametres.x, 0.5));
	float hc = h - niveau * parametres.x;
	float loin = clamp(fwidth(s) * 2.0 - 0.5, 0.0, 1.0);
	// Bandeau de livrée (murs verticaux seulement).
	if (vertical && bandeau_haut > bandeau_bas) {
		float dans = marche(local.y, bandeau_bas) * (1.0 - marche(local.y, bandeau_haut));
		mur = mix(mur, lineaire(couleur_bandeau.rgb), dans);
	}
	// Rubans ondulés de la livrée sur les flancs (vagues_livree.gdshaderinc).
	if (vertical && cote) {
		vec4 ruban = vagues_livree(-local.z, local.y);
		mur = mix(mur, ruban.rgb, ruban.a);
	}
	float verre = 0.0;
	float allume = 0.0;
	float coulure = 0.0;
	if (sorte > 0 && vertical) {
		// Fenêtre de la sorte : largeur, pas, allège (depuis le pont), hauteur, part éclairée la nuit.
		float largeur = 1.0; float pas_h = 2.6; float seuil = 1.0; float hauteur = 1.1; float part = 0.35;
		if (sorte == 2) { largeur = 2.6; pas_h = 3.0; seuil = 0.7; hauteur = 1.7; part = 0.9; }
		else if (sorte == 3) { largeur = 1.45; pas_h = 1.6; seuil = 1.0; hauteur = 1.45; part = 0.0; }
		else if (sorte == 4) { largeur = 0.6; pas_h = 1.8; seuil = 1.2; hauteur = 0.6; part = 0.3; }
		else if (sorte == 5) { largeur = 1.1; pas_h = 3.8; seuil = 1.1; hauteur = 0.95; part = 0.5; }
		else if (sorte == 6) { largeur = 1.8; pas_h = 2.2; seuil = 0.1; hauteur = 2.1; part = 0.8; }
		else if (sorte == 7) { largeur = 1.5; pas_h = 2.3; seuil = 0.9; hauteur = 1.45; part = 0.8; }
		else if (sorte == 8) { largeur = 1.15; pas_h = 2.3; seuil = 1.1; hauteur = 1.15; part = 0.5; }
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
			float dedans_h = marche(uc, 0.0) * (1.0 - marche(uc, largeur));
			if (cellule < 0.0 || cellule > nombre - 1.0) {
				dedans_h = 0.0;
			}
			float dedans_v = marche(hc, seuil) * (1.0 - marche(hc, seuil + hauteur));
			if (sorte == 4 || sorte == 8) {
				vec2 q = vec2(uc - 0.5 * largeur, hc - seuil - 0.5 * hauteur);
				float r = length(q);
				float w = max(fwidth(r), 1e-4);
				dedans_h = 1.0 - smoothstep(0.5 * largeur - w, 0.5 * largeur + w, r);
				dedans_v = (cellule < 0.0 || cellule > nombre - 1.0) ? 0.0 : 1.0;
			}
			verre = dedans_h * dedans_v;
			// Coulure sous la fenêtre : sur sa largeur, en dessous de l'allège, plus ou moins marquée.
			float sous = clamp(1.0 - (seuil - hc) / 1.3, 0.0, 1.0) * step(hc, seuil);
			float sur_largeur = marche(uc, 0.15 * largeur) * (1.0 - marche(uc, 0.85 * largeur));
			coulure = sous * sur_largeur * hachage(vec3(cellule, niveau, 7.0 + graine));
			if (cellule < 0.0 || cellule > nombre - 1.0) {
				coulure = 0.0;
			}
			// Au loin, le motif devient plus fin que le pixel : fondu vers la couverture moyenne.
			float loin_f = clamp(fwidth(s) / largeur * 2.0 - 0.5, 0.0, 1.0);
			float couverture = (largeur / pas_h) * (hauteur / max(parametres.x, 0.5)) * 0.85;
			verre = mix(verre, couverture, loin_f);
			coulure *= 1.0 - loin_f;
			float cote_signe = cote ? sign(normale_locale.x) : 2.0 * sign(normale_locale.z);
			allume = step(hachage(vec3(cellule, niveau, cote_signe + graine)), part);
			allume = mix(allume, part, loin_f);
		}
	}
	if (vertical && salissure > 0.0) {
		// Taches larges, joint sombre au pied de chaque pont, coulures sous les fenêtres et en traînées verticales.
		float taches = bruit(vec2(s * 0.12, local.y * 0.25)) * 0.6 + bruit(vec2(s * 0.5, local.y * 0.9)) * 0.4;
		float joint = (1.0 - marche(hc, 0.12)) * step(0.0, h) * (1.0 - loin);
		float trainee = step(0.93, hachage(vec3(floor(s * 1.6), niveau, 3.0 + graine)))
				* clamp(1.0 - hc / max(parametres.x, 0.5), 0.0, 1.0) * (1.0 - loin);
		float assombri = salissure * (0.12 * taches + 0.4 * joint + 0.3 * coulure + 0.12 * trainee);
		mur *= 1.0 - assombri;
		mur = mix(mur, mur * vec3(1.0, 0.97, 0.9), salissure * 0.35 * taches);
	}
	ALBEDO = mix(mur, couleur_vitre.rgb, verre);
	ROUGHNESS = mix(0.6, 0.06, verre);
	SPECULAR = mix(0.4, 0.95, verre);
	METALLIC = mix(0.0, 0.25, verre);
	EMISSION = couleur_lumiere.rgb * (verre * allume * nuit * 2.2);
}
