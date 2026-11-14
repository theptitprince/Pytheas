// ETDEL © 2026 — Phileas Radar : PPI, image polaire traitée et traînées converties en image ronde
//
// Ligne de l'image polaire = gisement à l'écran (0 en haut, sens horaire), case = distance à l'antenne ; un pixel prend
// le plus fort niveau des cases qu'il couvre en distance (petits échos gardés sur les grandes échelles). L'antenne est
// au point `decalage` du cercle vidéo (rayon 1 : navire décentré, ou mouvement vrai) ; `rapport` = échelle affichée /
// portée de la vidéo reçue (au-delà de la vidéo : noir). Traînées relatives (polaires, trainees.gdshader) ou vraies
// (image du fond, trainees_vraies.gdshader).
shader_type canvas_item;
render_mode unshaded;

uniform sampler2D traite : filter_nearest;
uniform sampler2D trainees : filter_nearest;
uniform sampler2D trainees_vraies : filter_nearest;
uniform vec3 couleur_echo = vec3(1.0, 1.0, 0.24);
uniform float intensite = 1.0;          // palette (BRILL)
uniform float pas_r = 0.002;            // rayon du PPI (1) par pixel d'écran
uniform float maintenant_cs = 0.0;      // heure de simulation (cs) modulo 2^24
uniform float duree_trainees_cs = 0.0;  // 0 : traînées masquées
uniform vec2 decalage = vec2(0.0);      // antenne dans le cercle vidéo (x à droite, y en bas, rayon 1)
uniform float rapport = 1.0;            // échelle affichée / portée de la vidéo
uniform bool vraies = false;            // traînées vraies (RM(T), TM)
uniform vec2 ancre_rel = vec2(0.0);     // m (Est, Nord) : antenne − centre de l'image du fond
uniform float cote = 1.0;               // m : côté de l'image du fond
uniform float rotation = 0.0;           // rad : gisement à l'écran → relèvement vrai (cap du gyro en cap en haut)
uniform float echelle_m = 11112.0;      // m : rayon du cercle vidéo

const float TOUR = 6.283185307;
const float MODULO_CS = 16777216.0;
// ESTIME : traînée au niveau 2 sur 7 au départ, éteinte linéairement sur sa durée (rémanence ; couleur des échos).
const float TRAINEE_MAX = 2.0 / 7.0;
const int CASES_PAR_PIXEL_MAX = 4;

float age_cs(vec4 t) {
	float instant = round(t.r * 255.0) * 65536.0 + round(t.g * 255.0) * 256.0 + round(t.b * 255.0);
	return mod(maintenant_cs - instant + MODULO_CS, MODULO_CS);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	if (length(p) > 1.0) {
		discard;
	}
	vec2 q = p - decalage;
	float angle = atan(q.x, -q.y);
	float r = length(q) * rapport;
	ivec2 taille = textureSize(traite, 0);
	int ligne = min(int(fract(angle / TOUR) * float(taille.y)), taille.y - 1);
	int c0 = min(int(r * float(taille.x)), taille.x - 1);
	float v = 0.0;
	if (r <= 1.0) {
		int c1 = min(min(int((r + pas_r * rapport) * float(taille.x)), c0 + CASES_PAR_PIXEL_MAX), taille.x - 1);
		for (int c = c0; c <= c1; c++) {
			v = max(v, texelFetch(traite, ivec2(c, ligne), 0).r);
		}
	}
	if (duree_trainees_cs > 0.0) {
		vec4 t = vec4(0.0);
		if (vraies) {
			float a = angle + rotation;
			vec2 monde = ancre_rel + length(q) * echelle_m * vec2(sin(a), cos(a));
			vec2 uv = vec2(0.5 + monde.x / cote, 0.5 - monde.y / cote);
			if (uv.x >= 0.0 && uv.x < 1.0 && uv.y >= 0.0 && uv.y < 1.0) {
				ivec2 n = textureSize(trainees_vraies, 0);
				t = texelFetch(trainees_vraies, ivec2(uv * vec2(n)), 0);
			}
		} else if (r <= 1.0) {
			t = texelFetch(trainees, ivec2(c0, ligne), 0);
		}
		if (t.a > 0.5) {
			float age = age_cs(t);
			if (age < duree_trainees_cs) {
				v = max(v, TRAINEE_MAX * (1.0 - age / duree_trainees_cs));
			}
		}
	}
	COLOR = vec4(couleur_echo * intensite * v, 1.0);
}
