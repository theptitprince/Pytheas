// ETDEL © 2026 — feu de navigation de la vue 3D : point lumineux de taille constante à l'écran, sans brume Godot
// L'atténuation par l'atmosphère est déjà dans l'éclat (socle/feux.gd : loi d'Allard, visibilité du serveur) ; le feu
// reste caché par le relief (test de profondeur) et passe sous l'horizon avec la courbure de la Terre.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform vec4 couleur : source_color = vec4(1.0);
uniform float eclat = 1.0;          // 0 à 1
uniform float taille_px = 10.0;     // diamètre apparent, pixels

void vertex() {
	vec3 centre = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	centre.y -= abaissement(centre);
	vec4 vue = VIEW_MATRIX * vec4(centre, 1.0);
	float distance = max(-vue.z, 0.5);
	// Rapproché d'un mètre vers l'œil : pas caché par sa propre lanterne.
	vue.xyz *= max(distance - 1.0, 0.25) / distance;
	float metres_par_pixel = 2.0 * max(-vue.z, 0.25) / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y);
	vue.xy += VERTEX.xy * taille_px * metres_par_pixel;
	POSITION = PROJECTION_MATRIX * vue;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r2 = dot(p, p);
	float coeur = exp(-r2 * 9.0);
	float halo = exp(-r2 * 2.5) * 0.35;
	ALBEDO = couleur.rgb * (coeur * 2.5 + halo) * eclat;
}
