// ETDEL © 2026 — Phileas Radar : traitement d'affichage de la vidéo brute (STC, FTC, réglage AUTO, gain, 8 niveaux)
//
// Partagé par traite.gdshader (image traitée) et trainees.gdshader (instant du dernier écho). Entrée : image polaire des
// codes bruts (video_radar.gd), case c de la ligne l : dB au-dessus de la puissance moyenne du bruit du récepteur
// = zero_db + code × pas_db (PROTOCOLE_RESEAU.md § 7). Python ne fait rien de cela (docs/20_instruments.md § 6.3).
// MAN : STC (SEA), puis FTC (RAIN), puis gain ; AUTO : seuil adaptatif à la place du STC et du FTC, puis gain.
// Sortie : niveau 0 à 7 sur 7 (vidéo sur 8 niveaux à l'écran, Sperry BridgeMaster E Ship's Manual 65800010B, p. 1-12).

uniform sampler2D brut : filter_nearest;
uniform sampler2D masque : filter_nearest;
uniform float zero_db = -10.0;
uniform float pas_db = 0.375;
uniform float taille_case = 10.85;     // m, portée / nombre de cases
uniform float gain = 0.85;             // 0 à 1
uniform float mer = 0.0;               // SEA, 0 à 1
uniform float pluie = 0.0;             // RAIN, 0 à 1
uniform bool automatique = false;      // AUTO
uniform int fenetre_ftc = 14;          // cases de la moyenne du FTC (ecran_radar.gd : LONGUEUR_FTC / taille_case)

const int CASES = 1024;
const int NIVEAUX = 8;
// Moyenne du bruit seul en dB : E[10·log10 P] pour une puissance P exponentielle de moyenne 1 (bruit gaussien complexe,
// enveloppe de Rayleigh) = −10·γ/ln 10, γ constante d'Euler-Mascheroni (0,5772) : −2,507 dB.
const float BRUIT_MOYEN_DB = -2.507;
// Gain : seuil du bas de la vidéo affichée, de SEUIL_MAX_DB (gain 0) à SEUIL_MIN_DB (gain 1, tout le bruit visible), et
// DYNAMIQUE_DB de vidéo sur les 8 niveaux. ESTIME : bornes prises pour qu'à gain 0 seuls les échos de terre et de
// navires proches restent et qu'au maximum le bruit couvre l'écran ; dynamique de l'ordre de celle d'un écran à 8
// niveaux (≈ 4 dB par niveau).
const float SEUIL_MIN_DB = -5.0;
const float SEUIL_MAX_DB = 45.0;
const float DYNAMIQUE_DB = 30.0;
// STC (SEA) : affaiblissement 30·log10(R_stc/R) en deçà de R_stc, la puissance du fouillis de mer décroissant en R⁻³
// au-delà de la distance critique (Skolnik M. I., Introduction to Radar Systems, 3e éd., 2001, chap. 7) ; SEA règle
// R_stc de 0 à R_STC_MAX. ESTIME : R_STC_MAX 6 milles (le fouillis de mer en bande X ne dépasse guère quelques milles ;
// 8 milles à l'essai effaçaient les côtes à 3 milles dès SEA 60 %), plafond 50 dB (pas d'affaiblissement infini au pied
// de l'antenne).
const float R_STC_MAX = 6.0 * 1852.0;
const float STC_MAX_DB = 50.0;
// AUTO : seuil adaptatif à moyenne de cellules (CA-CFAR, Finn H. M. et Johnson R. S., RCA Review 29, 1968) sur la vidéo
// logarithmique : le niveau moyen des REFERENCES cases de part et d'autre (GARDE cases de garde) au-dessus du bruit est
// retranché. ESTIME : 16 et 2 cases ; retranchement plafonné à PLAFOND_AUTO_DB pour garder les côtes (une moyenne de
// cellules creuse sinon l'intérieur des grands échos).
const int REFERENCES = 16;
const int GARDE = 2;
const float PLAFOND_AUTO_DB = 20.0;

float niveau_db(int c, int ligne) {
	return zero_db + texelFetch(brut, ivec2(c, ligne), 0).r * 255.0 * pas_db;
}

bool ligne_neuve(int ligne) {
	return texelFetch(masque, ivec2(0, ligne), 0).r > 0.5;
}

// Niveau affiché de la case c de la ligne : 0 à 1 par pas de 1/7.
float niveau_traite(int c, int ligne) {
	float x = niveau_db(c, ligne);
	if (automatique) {
		float somme = 0.0;
		float n = 0.0;
		for (int k = GARDE + 1; k <= GARDE + REFERENCES; k++) {
			if (c - k >= 0) { somme += niveau_db(c - k, ligne); n += 1.0; }
			if (c + k < CASES) { somme += niveau_db(c + k, ligne); n += 1.0; }
		}
		x -= clamp(somme / max(n, 1.0) - BRUIT_MOYEN_DB, 0.0, PLAFOND_AUTO_DB);
	} else {
		// FTC (RAIN), sur la vidéo logarithmique (« log-FTC », Skolnik 2001, chap. 7) : différenciation par la moyenne des
		// cases précédentes, dont l'excès sur le bruit est retranché ; le front avant des échos reste.
		if (pluie > 0.0) {
			float somme = 0.0;
			float n = 0.0;
			for (int k = 1; k <= fenetre_ftc; k++) {
				if (c - k >= 0) { somme += niveau_db(c - k, ligne); n += 1.0; }
			}
			x -= pluie * max(somme / max(n, 1.0) - BRUIT_MOYEN_DB, 0.0);
		}
		float r = (float(c) + 0.5) * taille_case;
		float r_stc = mer * R_STC_MAX;
		if (r < r_stc) {
			x -= min(30.0 * log(r_stc / r) / log(10.0), STC_MAX_DB);
		}
	}
	float seuil = SEUIL_MAX_DB - gain * (SEUIL_MAX_DB - SEUIL_MIN_DB);
	float v = clamp((x - seuil) / DYNAMIQUE_DB, 0.0, 1.0);
	return min(floor(v * float(NIVEAUX)), float(NIVEAUX - 1)) / float(NIVEAUX - 1);
}

// Case et ligne de l'image polaire couvertes par le pixel d'une image de CASES × lignes.
ivec2 case_ligne(vec2 uv, int lignes) {
	return ivec2(min(int(uv.x * float(CASES)), CASES - 1), min(int(uv.y * float(lignes)), lignes - 1));
}
