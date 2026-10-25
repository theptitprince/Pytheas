# ETDEL © 2026 — conversion du repère de calcul (Nord grille–Est–Bas) vers le repère d'affichage Godot
#
# Seul endroit du projet où cette conversion est écrite (§ 4.7 du cahier des charges).
# Aucune physique ici : on ne fait que changer d'axes un état reçu du serveur.
#
# Repère de calcul : Nord grille–Est–Bas (n, e, d), local à la zone.
# Repère navire : x avant, y tribord, z bas ; origine O au milieu de Lpp,
# plan diamétral, flottaison au repos.
# Angles d'Euler zyx (psi_g lacet, theta tangage, phi roulis) :
#   R = Rz(psi_g) · Ry(theta) · Rx(phi), qui passe du repère navire au repère de calcul
#   (Fossen 2011, chap. 2, matrice de rotation zyx).
# Signes (§ 4.7) : phi > 0 gîte sur tribord ; theta > 0 l'avant se lève ;
# psi_g > 0 abattée sur tribord (du Nord vers l'Est).
#
# Repère d'affichage Godot (direct, Y vers le haut, l'avant d'un objet vers −Z) :
#   X = e (Est), Y = −d (haut), Z = −n (Sud).
# Un modèle de navire a l'avant vers −Z local, le tribord vers +X local, le haut vers +Y local.
# La même matrice C = [[0, 1, 0], [0, 0, −1], [−1, 0, 0]] (det C = +1) passe :
#   - de (n, e, d) aux axes (X, Y, Z) du monde Godot ;
#   - de (x, y, z) navire aux axes locaux (X, Y, Z) du modèle.
# La base Godot du modèle vaut donc B = C · R · Cᵀ. Avec theta = phi = 0, B est la rotation
# d'angle −psi_g autour de +Y, soit exactement rotation.y = −psi_g (§ 4.7).
#
# Précision : Vector3 et Basis sont en simple précision (Godot standard). À 30 km de l'origine
# de la zone, le pas de représentation d'une position est d'environ 2 mm.
class_name Repere
extends RefCounted


## Position Godot d'un point donné dans le repère de calcul (n, e, d), en mètres.
static func position_godot(n: float, e: float, d: float) -> Vector3:
	return Vector3(e, -d, -n)


## Vecteur Godot d'un vecteur (n, e, d) du repère de calcul (même application linéaire C).
static func vecteur_godot(v_ned: Vector3) -> Vector3:
	return Vector3(v_ned.y, -v_ned.z, -v_ned.x)


## Base Godot B = C · R · Cᵀ d'un navire d'attitude (psi_g, theta, phi), angles en radians.
## Les colonnes de B (basis.x, basis.y, basis.z) sont les axes locaux du modèle exprimés
## dans le monde Godot :
##   basis.x = tribord local (+X) = C · R · ŷ
##   basis.y = haut local (+Y)    = C · R · (−ẑ)
##   basis.z = arrière local (+Z) = C · R · (−x̂)
static func basis_godot(psi_g: float, theta: float, phi: float) -> Basis:
	var cps := cos(psi_g)
	var sps := sin(psi_g)
	var cth := cos(theta)
	var sth := sin(theta)
	var cph := cos(phi)
	var sph := sin(phi)

	# Colonnes de R (Fossen 2011, chap. 2), composantes (n, e, d).
	var r_x := Vector3(cps * cth, sps * cth, -sth)
	var r_y := Vector3(-sps * cph + cps * sth * sph, cps * cph + sps * sth * sph, cth * sph)
	var r_z := Vector3(sps * sph + cps * cph * sth, -cps * sph + sps * sth * cph, cth * cph)

	return Basis(vecteur_godot(r_y), vecteur_godot(-r_z), vecteur_godot(-r_x))


## Transformation Godot complète d'un navire : origine O en (n, e, d), attitude (psi_g, theta, phi).
static func transform_godot(n: float, e: float, d: float, psi_g: float, theta: float, phi: float) -> Transform3D:
	return Transform3D(basis_godot(psi_g, theta, phi), position_godot(n, e, d))
