// ETDEL © 2026 — Phileas Radar : PPI, image polaire traitée et traînées converties en image ronde (centre = antenne)
//
// Ligne de l'image polaire = gisement à l'écran (0 en haut, sens horaire), case = distance ; un pixel prend le plus fort
// niveau des cases qu'il couvre en distance (petits échos gardés sur les grandes échelles).
shader_type canvas_item;
render_mode unshaded;

uniform sampler2D traite : filter_nearest;
uniform sampler2D trainees : filter_nearest;
uniform vec3 couleur_echo = vec3(1.0, 1.0, 0.24);
uniform float intensite = 1.0;          // palette (BRILL)
uniform float pas_r = 0.002;            // rayon du PPI (1) par pixel d'écran
uniform float maintenant_cs = 0.0;      // heure de simulation (cs) modulo 2^24
uniform float duree_trainees_cs = 0.0;  // 0 : traînées masquées

const float TOUR = 6.283185307;
const float MODULO_CS = 16777216.0;
// ESTIME : traînée au niveau 2 sur 7 au départ, éteinte linéairement sur sa durée (rémanence ; couleur des échos).
const float TRAINEE_MAX = 2.0 / 7.0;
const int CASES_PAR_PIXEL_MAX = 4;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	if (r > 1.0) {
		discard;
	}
	ivec2 taille = textureSize(traite, 0);
	int ligne = min(int(fract(atan(p.x, -p.y) / TOUR) * float(taille.y)), taille.y - 1);
	int c0 = min(int(r * float(taille.x)), taille.x - 1);
	int c1 = min(min(int((r + pas_r) * float(taille.x)), c0 + CASES_PAR_PIXEL_MAX), taille.x - 1);
	float v = 0.0;
	for (int c = c0; c <= c1; c++) {
		v = max(v, texelFetch(traite, ivec2(c, ligne), 0).r);
	}
	if (duree_trainees_cs > 0.0) {
		vec4 t = texelFetch(trainees, ivec2(c0, ligne), 0);
		if (t.a > 0.5) {
			float instant = round(t.r * 255.0) * 65536.0 + round(t.g * 255.0) * 256.0 + round(t.b * 255.0);
			float age = mod(maintenant_cs - instant + MODULO_CS, MODULO_CS);
			if (age < duree_trainees_cs) {
				v = max(v, TRAINEE_MAX * (1.0 - age / duree_trainees_cs));
			}
		}
	}
	COLOR = vec4(couleur_echo * intensite * v, 1.0);
}
