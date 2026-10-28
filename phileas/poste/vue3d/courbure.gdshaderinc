// ETDEL © 2026 — courbure apparente de la Terre (réfraction comprise) pour la vue 3D : socle/ciel.gd, abaissement()
// Origine flottante : le monde est recentré sur le navire joué (l'œil est à quelques dizaines de mètres de l'origine) ;
// la distance horizontale est prise depuis l'origine, ce qui vaut aussi dans la passe des ombres.
// R_e = 6 371 000 / (1 − 0,13) m : rayon moyen de la Terre et coefficient de réfraction terrestre usuel.
const float RAYON_APPARENT = 7322988.505747126;

float abaissement(vec3 monde) {
	return dot(monde.xz, monde.xz) / (2.0 * RAYON_APPARENT);
}
