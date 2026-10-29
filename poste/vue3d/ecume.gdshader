// ETDEL © 2026 — écume de la vue 3D (J8) : sillages des navires et ressac du rivage, rubans posés sur la mer
// Rubans construits par le poste (poste/vue3d/sillages.gd, poste/vue3d/decor_zone.gd) : UV.x de 0 à 1 en travers
// du ruban, UV.y : distance (m) le long du ruban, fixée sur l'eau (l'écume ne glisse pas avec le navire) ; COLOR.a :
// intensité de l'écume (vitesse du navire au passage, âge). Motif : bruit de valeur à deux octaves, découpé par un
// seuil qui monte quand l'intensité baisse (l'écume se défait en taches avant de disparaître), bords adoucis.
// Ressac (ressac > 0) : bandes d'écume qui avancent vers le rivage (UV.x = 0 au rivage). Choix de rendu (ESTIME).
// Bruit : poste/vue3d/bruit.gdshaderinc (hachage « Hash without Sine » de David Hoskins, licence MIT).
// 0.15.1 : l'écume suit les vagues de la mer du vent (vue3d/vagues.gdshaderinc, mêmes paramètres que la mer).
shader_type spatial;
render_mode world_vertex_coords, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

#include "res://poste/vue3d/courbure.gdshaderinc"
#include "res://poste/vue3d/bruit.gdshaderinc"
#include "res://poste/vue3d/vagues.gdshaderinc"

uniform float hs = 0.0;             // m, hauteur significative de la mer établie
uniform float ressac = 0.0;         // 1 : rubans du rivage
uniform float lumiere = 1.0;        // éclairement de la scène (nuit : l'écume reste visible mais sombre)
uniform vec4 couleur : source_color = vec4(0.93, 0.96, 0.98, 1.0);

varying float intensite;

void vertex() {
	intensite = COLOR.a;
	vec2 position_mer = VERTEX.xz + decalage;
	vec2 position_absolue = vec2(VERTEX.x + position_navire.x, -VERTEX.z + position_navire.y);
	VERTEX += deplacement_vagues(position_mer, length(VERTEX.xz))
			* facteur_vagues(position_absolue, VERTEX.xz, hs);
	VERTEX.y -= abaissement(VERTEX);
	// Rapprochée de l'œil de 0,4 % le long de son rayon de vue (même place à l'écran) : au loin, la précision du
	// tampon de profondeur ne sépare plus les quelques centimètres entre l'écume et la mer.
	vec4 vue = VIEW_MATRIX * vec4(VERTEX, 1.0);
	vue.xyz *= 0.996;
	POSITION = PROJECTION_MATRIX * vue;
}

void fragment() {
	float travers = UV.x;
	float le_long = UV.y;
	vec2 p = vec2(travers * 9.0, le_long / 2.5);
	float motif = 0.65 * bruit_valeur(p + vec2(0.0, temps * 0.05))
			+ 0.35 * bruit_valeur(p * 2.7 + vec2(temps * 0.11, 0.0));
	float bords;
	float alpha;
	if (ressac > 0.5) {
		// Bandes qui avancent vers le rivage, plus denses tout près.
		float vague = 0.5 + 0.5 * sin(travers * 18.0 + temps * 1.3 + motif * 3.0);
		bords = 1.0 - smoothstep(0.15, 1.0, travers);
		alpha = smoothstep(0.35, 0.8, motif * 0.6 + vague * 0.55) * bords * intensite;
	} else {
		bords = 1.0 - pow(abs(travers * 2.0 - 1.0), 2.5);
		float seuil = mix(0.85, 0.35, clamp(intensite, 0.0, 1.0));
		alpha = smoothstep(seuil, seuil + 0.25, motif * 0.8 + 0.35 * bords) * bords * min(intensite * 2.0, 1.0);
	}
	ALBEDO = couleur.rgb;
	ALPHA = clamp(alpha, 0.0, 1.0) * 0.9;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
	EMISSION = couleur.rgb * 0.08 * lumiere;
}
