// ETDEL © 2026 — ciel de la vue 3D : dégradé zénith-horizon, lueur du côté du soleil, disque du soleil, étoiles la nuit
// Couleurs données par le poste selon la hauteur du soleil publiée par le serveur (socle/ciel.gd) ; choix de rendu.
shader_type sky;

uniform vec3 zenith : source_color = vec3(0.16, 0.38, 0.76);
uniform vec3 horizon : source_color = vec3(0.68, 0.79, 0.9);
uniform vec3 lueur : source_color = vec3(0.9, 0.92, 0.95);
uniform vec3 couleur_soleil : source_color = vec3(1.0, 0.98, 0.94);
uniform vec3 direction_soleil = vec3(0.0, 1.0, 0.0);   // vers le soleil, repère Godot
uniform float etoiles = 0.0;                           // 0 à 1

float hachage(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float haut = max(d.y, 0.0);
	vec3 c = mix(horizon, zenith, pow(haut, 0.45));
	vec2 horizontal = normalize(d.xz + vec2(1e-6));
	vec2 soleil_h = normalize(direction_soleil.xz + vec2(1e-6));
	float vers_soleil = max(dot(horizontal, soleil_h), 0.0);
	c = mix(c, lueur, pow(vers_soleil, 4.0) * exp(-haut * 7.0) * 0.85);
	float cosinus = dot(d, normalize(direction_soleil));
	c += couleur_soleil * (smoothstep(0.99996, 0.99999, cosinus) * 30.0 + pow(max(cosinus, 0.0), 300.0) * 0.6);
	if (etoiles > 0.0 && d.y > 0.0) {
		vec3 cellule = floor(d * 420.0);
		float h = hachage(cellule);
		c += vec3(smoothstep(0.9975, 1.0, h) * etoiles * 1.4 * smoothstep(0.0, 0.15, d.y));
	}
	if (d.y < 0.0) {
		c = horizon * 0.85;
	}
	COLOR = c;
}
