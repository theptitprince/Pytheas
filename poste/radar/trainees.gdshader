// ETDEL © 2026 — Phileas Radar : instant du dernier écho de chaque case (traînées), lignes neuves seulement
//
// Une case dont le niveau atteint SEUIL_TRAINEE reçoit l'heure de simulation du rayon en centièmes de seconde, sur
// 24 bits (R, V, B ; 46 h), A = 1 ; les autres gardent l'instant précédent (image jamais effacée, sauf nouvelle échelle
// ou présentation). ppi.gdshader en tire l'âge de la traînée.
shader_type canvas_item;
render_mode blend_disabled, unshaded;

#include "res://poste/radar/traitement_radar.gdshaderinc"

uniform float maintenant_cs = 0.0;     // heure de simulation (cs) modulo 2^24
// ESTIME : niveau 2 sur 7, au-dessus du chatoiement du bruit au gain conseillé (ecran_radar.gd, GAIN_DEFAUT).
const float SEUIL_TRAINEE = 2.0 / 7.0;

void fragment() {
	ivec2 cl = case_ligne(UV, textureSize(brut, 0).y);
	if (!ligne_neuve(cl.y) || niveau_traite(cl.x, cl.y) < SEUIL_TRAINEE - 0.01) {
		discard;
	}
	float t = maintenant_cs;
	float r = floor(t / 65536.0);
	float g = floor((t - r * 65536.0) / 256.0);
	float b = t - r * 65536.0 - g * 256.0;
	COLOR = vec4(r / 255.0, g / 255.0, b / 255.0, 1.0);
}
