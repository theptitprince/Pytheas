// ETDEL © 2026 — vitres de la timonerie (vue 3D) : verre teinté vu du dehors, invisible du dedans (faces arrière)
// Une seule face, tournée vers l'extérieur : depuis la timonerie, l'officier voit le monde sans reflet ; depuis
// l'aileron ou un autre navire, la vitre sombre reflète le ciel. Choix de rendu.
shader_type spatial;
render_mode world_vertex_coords, cull_back, blend_mix, depth_draw_opaque;

#include "res://poste/vue3d/courbure.gdshaderinc"

uniform vec4 couleur : source_color = vec4(0.05, 0.08, 0.1, 0.65);

void vertex() {
	VERTEX.y -= abaissement(VERTEX);
}

void fragment() {
	ALBEDO = couleur.rgb;
	ALPHA = couleur.a;
	ROUGHNESS = 0.05;
	METALLIC = 0.3;
	SPECULAR = 0.6;
}
