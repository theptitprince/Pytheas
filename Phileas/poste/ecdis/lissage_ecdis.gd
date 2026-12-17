# ETDEL © 2026 — Phileas ECDIS : dessin du navire propre lissé entre deux positions reçues (GPS à 1 Hz)
#
# La position du GPS (GGA, 1 Hz : Pytheas/pytheas/commun/nmea.py) ne change qu'une fois par seconde ; dessiné tel quel,
# le navire saute à chaque fix. Décision d'ETDEL (17/12/2026) : dessin lissé, comme sur un vrai ECDIS (la notice du
# VisionMaster FT, UG 3-16, est muette sur la méthode). Règle, appliquée à chaque état reçu :
#   - fix : (n, e) qui diffère du dernier fix retenu (ou premier état) ; ou état reçu plus de RECALAGE_MAX s d'heure
#     simulée après lui, ou vitesses u = v = 0 reçues alors que le fix en avait (position figée, navire arrêté : le
#     dessin rejoint la position reçue au lieu d'extrapoler) ; on garde n, e, l'heure t1 et cap_grille, u, v, r de cet état ;
#   - estimée(t) = fix + déplacement de PredicteurEcdis.pose(n1, e1, cap1, u1, v1, r1, t − t1) (formule du prédicteur,
#     § 6.4 : deplacement_navire tourné du cap, ajouté en double au fix) + écart · max(0, 1 − (t − t1) / D) ;
#   - au nouveau fix : écart = estimée de l'ancien fix à t1 − nouveau fix (dessin continu), mis à 0 au-delà de SAUT_MAX
#     (navire reposé) ou si l'heure n'a pas avancé depuis l'état précédent (déplacé en pause) ; D = t1 − heure de
#     l'ancien fix, bornée à [RECALAGE_MIN, RECALAGE_MAX].
# Navire stoppé (u = v = 0) : position du fix, même en giration sur place. Le cap n'est pas lissé ici (gyro à 10 Hz, suivi
# par l'interpolateur). Retour en arrière de l'heure : tout est oublié. Affichage seul : les mesures, alertes et calculs
# de l'ECDIS restent sur la position reçue (règle 2).
class_name LissageEcdis
extends RefCounted

const PredicteurEcdis := preload("res://socle/predicteur_ecdis.gd")
const Repere := preload("res://socle/repere.gd")

## m : écart d'estimée au-delà duquel le fix est pris tel quel (navire reposé par l'instructeur, saut de source). ESTIME :
## à 30 kn, 1 s de fix d'écart vaut 15 m ; une erreur de prédiction sur 1 s reste sous le mètre ; 50 m les sépare largement.
const SAUT_MAX := 50.0
## s : durée de recalage la plus courte. ESTIME : la moitié de la période des états (Protocole.PERIODE_ETATS, 0,1 s), pour
## qu'une source à 10 Hz (estime, vérité du mode labo) soit recalée avant l'état suivant.
const RECALAGE_MIN := 0.05
## s : durée de recalage la plus longue, et attente d'un fix au-delà de laquelle la position tenue devient un fix. ESTIME :
## deux périodes du GGA (1 Hz) : un fix manqué est encore attendu, deux ne le sont plus.
const RECALAGE_MAX := 2.0

var _fix := false
var _n := 0.0
var _e := 0.0
var _heure_fix := 0.0
var _cap := 0.0
var _u := 0.0
var _v := 0.0
var _r := 0.0
var _ecart := Vector2.ZERO
var _duree := RECALAGE_MIN
var _heure := -INF


## Oublie tout (nouvel exercice, nouvelle session, navire sans position).
func vider() -> void:
	_fix = false
	_heure = -INF


## Position dessinée [n, e] à l'heure simulée `heure` de l'état reçu (n, e, cap grille, vitesses fond u, v dans le repère
## du navire, lacet r). En flottants doubles : un Vector2 (simple précision) arrondirait n, e du Lambert Manche (~5·10⁵ m)
## à 0,03-0,06 m près, un demi-pixel à 1:500.
func lisser(n: float, e: float, cap_grille: float, u: float, v: float, r: float, heure: float) -> PackedFloat64Array:
	if heure < _heure:
		vider()
	var avance := heure > _heure
	_heure = heure
	if not _fix or n != _n or e != _e or heure - _heure_fix > RECALAGE_MAX \
			or (u == 0.0 and v == 0.0 and (_u != 0.0 or _v != 0.0)):
		var ecart := Vector2.ZERO
		var duree := RECALAGE_MIN
		if _fix and avance:
			var ancienne := _estimee(heure)
			ecart = Vector2(ancienne[0] - n, ancienne[1] - e)
			if ecart.length() > SAUT_MAX:
				ecart = Vector2.ZERO
			duree = clampf(heure - _heure_fix, RECALAGE_MIN, RECALAGE_MAX)
		_fix = true
		_n = n
		_e = e
		_heure_fix = heure
		_cap = cap_grille
		_u = u
		_v = v
		_r = r
		_ecart = ecart
		_duree = duree
	return _estimee(heure)


## Estimée : formule de PredicteurEcdis.pose, le déplacement (petit) ajouté en double au fix.
func _estimee(heure: float) -> PackedFloat64Array:
	var t := heure - _heure_fix
	var local := PredicteurEcdis.deplacement_navire(_u, _v, _r, t)
	var d := Repere.vecteur_plan(local.x, local.y, _cap) + _ecart * maxf(0.0, 1.0 - t / _duree)
	return PackedFloat64Array([_n + d.x, _e + d.y])
