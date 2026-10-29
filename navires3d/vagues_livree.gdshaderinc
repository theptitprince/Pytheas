// ETDEL © 2026 — bandes ondulées de livrée peintes sur le bordé et les flancs d'un navire 3D (repère du modèle)
// 0.15.1, demandes d'ETDEL pour le ferry classe E-Flexer : « des bandes de couleur ondulées […] qui rappellent Stena,
// pour remplacer le texte », « du vert, du bleu, du rouge, sur une plus grande partie du bordé ». Dessin propre (ni
// texte, ni logo, ni copie du dessin réel) : trois groupes de trois rubans en fuseau qui montent en ondulant du début à
// la fin de leur groupe : A et B dans les couleurs couleur_vague_1 à 3 (vagues vertes de l'arrière et de l'avant), C
// dans les couleurs couleur_vague_c_1 à 3 (grandes formes bleues à la place et à peu près de la masse du texte réel),
// chacun avec son épaisseur. Paramètres : [apparence] de navire.toml (phileas/navires3d/livree.gd).
uniform float vagues = 0.0;                  // 1 : rubans peints
uniform vec4 vagues_x = vec4(0.0);           // m (x navire) : début et fin du groupe A, puis du groupe B
uniform vec4 vagues_z = vec4(0.0);           // m au-dessus de la flottaison : bas (au début) et haut (à la fin) de A, de B
uniform vec4 vagues_c = vec4(0.0);           // groupe C : début, fin, bas, haut
uniform vec3 vagues_epaisseur = vec3(1.0);   // multiplicateur d'épaisseur des groupes A, B, C
uniform vec4 couleur_vague_1 : source_color = vec4(0.3, 0.69, 0.25, 1.0);
uniform vec4 couleur_vague_2 : source_color = vec4(0.14, 0.48, 0.2, 1.0);
uniform vec4 couleur_vague_3 : source_color = vec4(0.55, 0.78, 0.25, 1.0);
uniform vec4 couleur_vague_c_1 : source_color = vec4(0.1, 0.24, 0.6, 1.0);
uniform vec4 couleur_vague_c_2 : source_color = vec4(0.06, 0.15, 0.4, 1.0);
uniform vec4 couleur_vague_c_3 : source_color = vec4(0.2, 0.42, 0.78, 1.0);

// Un groupe de trois rubans : couleur (rgb) et couverture (a) au point (x, z), par-dessus `fond`.
vec4 groupe_rubans(vec4 fond, float x, float z, float xs, float xe, float zb, float zh, float epaisseur, vec3 c1,
		vec3 c2, vec3 c3) {
	if (abs(xe - xs) < 1.0) {
		return fond;
	}
	float u = (x - xs) / (xe - xs);
	if (u <= 0.0 || u >= 1.0) {
		return fond;
	}
	float w = max(fwidth(z), 1e-3);
	float enveloppe = pow(sin(3.14159265 * u), 0.6) * smoothstep(0.0, 0.2, u);
	float echelle = clamp(abs(xe - xs) / 60.0, 0.5, 1.3);
	vec4 resultat = fond;
	for (int i = 0; i < 3; i++) {
		float fi = float(i);
		float centre = mix(zb, zh, u * u * (1.6 - 0.6 * u)) - 1.4 * fi * echelle * epaisseur
				+ (1.3 + 0.4 * fi) * echelle * sin(6.2831853 * (0.9 + 0.2 * fi) * u + 1.9 * fi);
		float demi = (1.9 - 0.45 * fi) * echelle * epaisseur * enveloppe;
		float dans = 1.0 - smoothstep(demi - w, demi + w, abs(z - centre));
		vec3 couleur = i == 0 ? c1 : (i == 1 ? c2 : c3);
		resultat = mix(resultat, vec4(couleur, 1.0), dans);
	}
	return resultat;
}

// Couleur (rgb) et couverture (a) des rubans au point (x, z) du flanc.
vec4 vagues_livree(float x, float z) {
	vec4 resultat = vec4(0.0);
	if (vagues < 0.5) {
		return resultat;
	}
	resultat = groupe_rubans(resultat, x, z, vagues_c.x, vagues_c.y, vagues_c.z, vagues_c.w, vagues_epaisseur.z,
			couleur_vague_c_1.rgb, couleur_vague_c_2.rgb, couleur_vague_c_3.rgb);
	resultat = groupe_rubans(resultat, x, z, vagues_x.x, vagues_x.y, vagues_z.x, vagues_z.y, vagues_epaisseur.x,
			couleur_vague_1.rgb, couleur_vague_2.rgb, couleur_vague_3.rgb);
	resultat = groupe_rubans(resultat, x, z, vagues_x.z, vagues_x.w, vagues_z.z, vagues_z.w, vagues_epaisseur.y,
			couleur_vague_1.rgb, couleur_vague_2.rgb, couleur_vague_3.rgb);
	return resultat;
}
