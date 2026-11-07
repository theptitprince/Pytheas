// ETDEL © 2026 — feu de navigation d'un navire 3D : point lumineux de taille constante à l'écran, sans brume Godot
// Même rendu que les feux du décor (res://poste/vue3d/feu.gdshader) : l'atténuation par l'atmosphère est dans l'éclat
// (socle/feux.gd, loi d'Allard) ; le feu est rapproché de 1 m de l'œil pour ne pas être caché par sa lanterne.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform vec4 couleur : source_color = vec4(1.0);
uniform float eclat = 1.0;          // 0 à 1
uniform float taille_px = 9.0;      // diamètre apparent, pixels

void vertex() {
	vec3 centre = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	centre.y -= abaissement(centre);
	vec4 vue = VIEW_MATRIX * vec4(centre, 1.0);
	float distance = max(-vue.z, 0.5);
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
	// Plafonné à 1 : au-delà, le rendu (ACES) blanchit un feu vu de près, et un officier ne distingue plus le vert du blanc.
	ALBEDO = couleur.rgb * min((coeur * 2.5 + halo) * eclat, 1.0);
}
