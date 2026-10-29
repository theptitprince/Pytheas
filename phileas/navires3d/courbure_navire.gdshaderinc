// ETDEL © 2026 — fonctions communes des shaders de navires : courbure de la Terre (sommet abaissé dans le repère du
// modèle), couleurs des sommets passées de sRGB en linéaire
// Reprend abaissement() de la vue 3D (res://poste/vue3d/courbure.gdshaderinc : même rayon apparent, distance prise
// depuis l'origine de la scène, le navire joué y restant) ; le modèle garde ses coordonnées locales pour sa livrée.
#include "res://poste/vue3d/courbure.gdshaderinc"

vec3 abaisser_local(vec3 sommet, mat4 modele) {
	vec3 monde = (modele * vec4(sommet, 1.0)).xyz;
	float a = abaissement(monde);
	return sommet - (inverse(modele) * vec4(0.0, a, 0.0, 0.0)).xyz;
}

// Les couleurs des sommets (COLOR) arrivent telles quelles : écrites en sRGB (comme les couleurs « #rrggbb » de la
// livrée), elles sont passées en linéaire avant l'éclairage (formule de la norme sRGB, CEI 61966-2-1).
vec3 lineaire(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}
