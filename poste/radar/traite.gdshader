// ETDEL © 2026 — Phileas Radar : image polaire traitée (niveau affiché de chaque case), lignes neuves seulement
shader_type canvas_item;
render_mode blend_disabled, unshaded;

#include "res://poste/radar/traitement_radar.gdshaderinc"

void fragment() {
	ivec2 cl = case_ligne(UV, textureSize(brut, 0).y);
	if (!ligne_neuve(cl.y)) {
		discard;
	}
	COLOR = vec4(niveau_traite(cl.x, cl.y), 0.0, 0.0, 1.0);
}
