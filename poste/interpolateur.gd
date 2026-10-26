# ETDEL © 2026 — pose affichée du navire entre deux états reçus (10 Hz) : interpolation, extrapolation courte
#
# Le serveur publie un état toutes les periode_etats s d'horloge ; l'écran se rafraîchit 60 fois par
# seconde. Pour un mouvement fluide, la pose est dessinée avec un léger retard (RETARD_EN_PERIODES
# périodes, de l'ordre de 0,15 s) : l'heure affichée tombe presque toujours entre deux états reçus,
# entre lesquels position et cap sont interpolés linéairement. Si les états manquent (datagrammes
# perdus), la pose est extrapolée à partir du dernier état reçu (vitesses fond u, v et lacet r),
# au plus EXTRAPOLATION_MAX s d'horloge, puis se fige.
# L'heure affichée avance au rythme de l'horloge multipliée par l'accélération (nulle en pause) et
# est rappelée en douceur vers sa cible ; elle ne recule jamais pendant la marche (pas de
# tremblement en arrière). Un retour en arrière de l'heure publiée (nouvel exercice) vide l'historique.
# Pure cinématique d'affichage : aucune physique, aucune incidence sur la simulation (§ 3).
class_name Interpolateur
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")

## Retard de l'affichage, en périodes des états. Choix d'affichage : 1,5 période absorbe la gigue d'un
## réseau local sans retard perceptible pour un navire (ESTIME, réglé à l'œil sur un PC de bureau).
const RETARD_EN_PERIODES := 1.5
## s d'horloge d'extrapolation au plus après le dernier état reçu.
const EXTRAPOLATION_MAX := 0.5
## 1/s : vitesse du rappel de l'heure affichée vers sa cible.
const GAIN_RAPPEL := 4.0
## s d'horloge (multipliées par l'accélération) : un écart plus grand entre l'heure affichée et sa cible est
## rattrapé d'un coup (nouvel exercice, longue coupure) ; un écart plus petit (changement d'accélération,
## reprise après une perte d'états) est rattrapé en douceur.
const ECART_RECALAGE := 3.0
const ECHANTILLONS_MAX := 32


## Pose dessinée d'un navire : position dans le plan de calcul et cap grille.
class Pose:
	var n := 0.0
	var e := 0.0
	var cap_grille := 0.0


## État reçu, réduit à ce qu'il faut pour interpoler.
class Echantillon:
	var heure := 0.0
	var n := 0.0
	var e := 0.0
	var cap_grille := 0.0
	var u := 0.0
	var v := 0.0
	var r := 0.0


## Période de publication des états (s d'horloge), donnée par bienvenue.
var periode_etats := Protocole.PERIODE_ETATS

var _echantillons: Array[Echantillon] = []
var _heure_affichee := 0.0
var _horloge_precedente := -1.0
var _horloge_dernier := 0.0
var _acceleration := 1.0
var _pause := false


## Oublie tout (nouvelle session).
func vider() -> void:
	_echantillons.clear()
	_horloge_precedente = -1.0


func est_vide() -> bool:
	return _echantillons.is_empty()


## Heure de simulation de la dernière pose rendue (s).
func heure_affichee() -> float:
	return _heure_affichee


## Ajoute l'état d'un navire reçu à l'heure d'horloge `horloge` (s) ; heure, pause et accélération
## sont celles du message etat.
func ajouter(etat: Protocole.EtatNavire, heure: float, pause: bool, acceleration: float, horloge: float) -> void:
	if not _echantillons.is_empty() and heure < _echantillons[-1].heure:
		vider()
	var echantillon := Echantillon.new()
	echantillon.heure = heure
	echantillon.n = etat.n
	echantillon.e = etat.e
	echantillon.cap_grille = etat.cap_grille
	echantillon.u = etat.u
	echantillon.v = etat.v
	echantillon.r = etat.r
	if not _echantillons.is_empty() and heure == _echantillons[-1].heure:
		_echantillons[-1] = echantillon   # même pas (pause) : le plus récent fait foi
	else:
		_echantillons.append(echantillon)
		if _echantillons.size() > ECHANTILLONS_MAX:
			_echantillons.pop_front()
	_horloge_dernier = horloge
	_pause = pause
	_acceleration = acceleration


## Pose à l'heure d'horloge `horloge` (s, croissante d'un appel à l'autre) ; null sans état reçu.
func pose(horloge: float) -> Pose:
	if _echantillons.is_empty():
		return null
	var dernier := _echantillons[-1]
	var acceleration := 0.0 if _pause else _acceleration
	var retard := RETARD_EN_PERIODES * periode_etats
	var cible := dernier.heure + (horloge - _horloge_dernier - retard) * acceleration
	cible = minf(cible, dernier.heure + EXTRAPOLATION_MAX * acceleration)
	if _horloge_precedente < 0.0 or absf(cible - _heure_affichee) > ECART_RECALAGE * maxf(acceleration, 1.0):
		_heure_affichee = cible
	else:
		var pas := maxf(0.0, horloge - _horloge_precedente)
		var suivante := _heure_affichee + pas * acceleration
		suivante += (cible - suivante) * minf(1.0, pas * GAIN_RAPPEL)
		# En marche, l'heure affichée ne recule pas ; en pause, elle rejoint exactement l'état publié.
		_heure_affichee = suivante if acceleration == 0.0 else maxf(_heure_affichee, suivante)
	_horloge_precedente = horloge
	return _echantillonner(minf(_heure_affichee, dernier.heure + EXTRAPOLATION_MAX * acceleration))


func _echantillonner(heure: float) -> Pose:
	var resultat := Pose.new()
	var premier := _echantillons[0]
	if heure <= premier.heure:
		return _pose_de(premier)
	for i in range(_echantillons.size() - 1, 0, -1):
		var avant := _echantillons[i - 1]
		var apres := _echantillons[i]
		if heure >= avant.heure and heure <= apres.heure:
			var t := (heure - avant.heure) / maxf(apres.heure - avant.heure, 1e-9)
			resultat.n = lerpf(avant.n, apres.n, t)
			resultat.e = lerpf(avant.e, apres.e, t)
			resultat.cap_grille = fposmod(lerp_angle(avant.cap_grille, apres.cap_grille, t), TAU)
			return resultat
	# Au-delà du dernier état : vitesses fond et lacet constants, cap moyen sur l'intervalle.
	var dernier := _echantillons[-1]
	var duree := heure - dernier.heure
	var cap_moyen := dernier.cap_grille + 0.5 * dernier.r * duree
	var deplacement := Repere.vecteur_plan(dernier.u, dernier.v, cap_moyen) * duree
	resultat.n = dernier.n + deplacement.x
	resultat.e = dernier.e + deplacement.y
	resultat.cap_grille = fposmod(dernier.cap_grille + dernier.r * duree, TAU)
	return resultat


static func _pose_de(echantillon: Echantillon) -> Pose:
	var resultat := Pose.new()
	resultat.n = echantillon.n
	resultat.e = echantillon.e
	resultat.cap_grille = echantillon.cap_grille
	return resultat
