// ETDEL © 2026 — Phileas Radar : traînées vraies (RM(T), TM), instant du dernier écho sur une image du fond
//
// Image carrée de `cote` m, centrée sur une ancre fixe du fond (ecran_radar.gd ; en N UP RM(R), sur le CCRP qu'elle suit :
// traînées relatives rapportées au CCRP), l'antenne à `ancre_rel` de son centre : chaque texel dont la case polaire est
// dans un rayon neuf et dont le niveau traité atteint SEUIL_TRAINEE reçoit l'heure de simulation (cs, 24 bits, comme
// trainees.gdshader) ; les autres gardent l'instant précédent. Le déplacement du navire (estime du GPS, arpa.gd) est
// ainsi retiré des traînées : un écho fixe n'en laisse pas (UG 5.4, 5.8).
shader_type canvas_item;
render_mode blend_disabled, unshaded;

#include "res://poste/radar/traitement_radar.gdshaderinc"

uniform float maintenant_cs = 0.0;     // heure de simulation (cs) modulo 2^24
uniform vec2 ancre_rel = vec2(0.0);    // m (Est, Nord) : antenne − centre de l'image
uniform float cote = 1.0;              // m
uniform float rotation = 0.0;          // rad : relèvement vrai − gisement de la ligne polaire
uniform float portee_m = 11112.0;      // m : portée de la vidéo reçue
// Même seuil que trainees.gdshader. ESTIME : niveau 2 sur 7.
const float SEUIL_TRAINEE = 2.0 / 7.0;
const float TOUR = 6.283185307;

void fragment() {
	vec2 monde = vec2(UV.x - 0.5, 0.5 - UV.y) * cote - ancre_rel;   // m, depuis l'antenne
	float r = length(monde) / portee_m;
	if (r >= 1.0) {
		discard;
	}
	int lignes = textureSize(brut, 0).y;
	int ligne = min(int(fract((atan(monde.x, monde.y) - rotation) / TOUR) * float(lignes)), lignes - 1);
	int c = min(int(r * float(CASES)), CASES - 1);
	if (!ligne_neuve(ligne) || niveau_traite(c, ligne) < SEUIL_TRAINEE - 0.01) {
		discard;
	}
	float t = maintenant_cs;
	float rr = floor(t / 65536.0);
	float g = floor((t - rr * 65536.0) / 256.0);
	float b = t - rr * 65536.0 - g * 256.0;
	COLOR = vec4(rr / 255.0, g / 255.0, b / 255.0, 1.0);
}
