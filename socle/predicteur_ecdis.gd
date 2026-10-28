# ETDEL © 2026 — prédicteur ECDIS simple : poses futures à vitesses fond et taux de giration constants
#
# Symbole cinématique d'affichage, comme le vecteur vitesse fond (décision d'ETDEL, J4 : le serveur est le monde
# réel en direct, le prédicteur est tracé par le poste) : aucune physique, aucun modèle du navire. Principe des
# prédicteurs d'ECDIS et de radar (Furuno FMD-3200/3300, « Predictor » : composantes de vitesse « docking » et ROT
# actuels tenus constants ; Furuno FAR-3000, silhouettes de 30 à 180 s) ; formule fermée qui en découle, écrite
# pour Pytheas : les vitesses fond dans le repère du navire (u en avant, v sur tribord) et le taux de giration r
# sont tenus constants sur l'horizon, ce qui revient à tenir constants la vitesse fond, le ROT et la dérive
# (route fond − cap).
#
#   θ = r·t ;  S(θ) = sin θ / θ ;  C(θ) = (1 − cos θ) / θ   (|θ| < SEUIL_SERIE : S ≈ 1 − θ²/6, C ≈ θ/2 − θ³/24)
#   déplacement de O dans le repère du navire à t = 0 :  Δx = t·(u·S − v·C)   Δy = t·(u·C + v·S)
#   dans le plan de calcul (Repere.vecteur_plan, rotation Rz(ψ0)) ;  cap ψ(t) = ψ0 + r·t
#
# Contrôles (phileas/tests/test_predicteur_ecdis.gd) : r = 0 donne le vecteur droit ; demi-tour (θ = π) : Δx = 0,
# Δy = 2u/r ; continuité en r = 0 ; dérive ; symétrie bâbord-tribord ; navire stoppé immobile.
# Aucune singularité à basse vitesse ni à r = 0. Pas de seuil de vitesse (§ 5.5 : en option chez Furuno, non retenu).
class_name PredicteurEcdis
extends RefCounted

const Repere := preload("res://socle/repere.gd")

## |θ| (rad) sous lequel S et C sont pris par leur développement limité : à 1e-4 rad, le terme négligé de S
## (θ⁴/120) vaut 8e-19 et celui de C (θ⁵/720) 1,4e-23, sous la précision du double ; au-dessus, la forme
## exacte perd au plus quelques 1e-13 en relatif par l'annulation de 1 − cos θ.
const SEUIL_SERIE := 1e-4


## S(θ) = sin θ / θ, prolongée par continuité en 0.
static func fonction_s(theta: float) -> float:
	if absf(theta) < SEUIL_SERIE:
		return 1.0 - theta * theta / 6.0
	return sin(theta) / theta


## C(θ) = (1 − cos θ) / θ, prolongée par continuité en 0.
static func fonction_c(theta: float) -> float:
	if absf(theta) < SEUIL_SERIE:
		return theta * 0.5 - theta * theta * theta / 24.0
	return (1.0 - cos(theta)) / theta


## Déplacement de O après `t` s (m), dans le repère du navire à t = 0 : (x avant, y tribord).
static func deplacement_navire(u: float, v: float, r: float, t: float) -> Vector2:
	var theta := r * t
	var s := fonction_s(theta)
	var c := fonction_c(theta)
	return Vector2(t * (u * s - v * c), t * (u * c + v * s))


## Pose prédite après `t` s : (n, e, cap grille dans [0, 2π[) dans un Vector3, à partir de la pose (n0, e0, ψ0)
## et des vitesses fond u, v (m/s) et du taux de giration r (rad/s) tenus constants.
static func pose(n0: float, e0: float, cap0: float, u: float, v: float, r: float, t: float) -> Vector3:
	var local := deplacement_navire(u, v, r, t)
	var plan := Repere.vecteur_plan(local.x, local.y, cap0)
	return Vector3(n0 + plan.x, e0 + plan.y, fposmod(cap0 + r * t, TAU))


## Poses des silhouettes k = 1 à ⌊duree/intervalle⌋ (au plus `maximum`), aux instants k·intervalle ; vide si
## l'intervalle n'est pas positif.
static func silhouettes(n0: float, e0: float, cap0: float, u: float, v: float, r: float, intervalle: float,
		duree: float, maximum: int) -> PackedVector3Array:
	var poses := PackedVector3Array()
	if not intervalle > 0.0 or not duree > 0.0:
		return poses
	var compte := mini(floori(duree / intervalle + 1e-9), maximum)
	for k in range(1, compte + 1):
		poses.append(pose(n0, e0, cap0, u, v, r, k * intervalle))
	return poses


## Trace de O sur `duree` s, de `pas` en `pas` s (le dernier point exactement à `duree`) : points (n, e) du plan
## dans des Vector2 (x = n, y = e), le premier étant (n0, e0). Sert au vecteur courbe.
static func trace(n0: float, e0: float, cap0: float, u: float, v: float, r: float, duree: float,
		pas: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	if not duree > 0.0 or not pas > 0.0:
		return points
	var compte := ceili(duree / pas - 1e-9)
	for k in range(0, compte + 1):
		var p := pose(n0, e0, cap0, u, v, r, minf(k * pas, duree))
		points.append(Vector2(p.x, p.y))
	return points
