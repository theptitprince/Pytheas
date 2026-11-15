# ETDEL © 2026 — cibles AIS reçues : perte, plan local, rapprochement (CPA, TCPA, BCR, BCT) ; moniteur FA-170 et ECDIS
#
# Mis en commun (J18) entre le moniteur AIS FA-170 (poste/appareils/appareil_fa170.gd) et Phileas ECDIS
# (poste/ecdis/ecran_ecdis.gd), qui ne lisent que les messages AIS reçus (règle 4).
# - Perte d'une cible : délais de la notice du Furuno FA-170 (OME-44900-G § 1.8.4), effacement à 7 min.
# - Rapprochement : mouvement rectiligne uniforme des deux navires (exception de la règle 2 : CPA et TCPA de l'ECDIS
#   sur l'AIS reçu, docs/20_instruments.md § 6.1, § 6.7) ; BCR et BCT au passage de la cible devant l'étrave, sur la
#   ligne de cap du navire propre (VisionMaster FT ECDIS-E, UG 9-10 à 9-12).
extends RefCounted

const NOEUD := 1852.0 / 3600.0
const MINUTES_PAR_DEGRE := 60.0
## Perte d'une cible (s sans message de position, notice FA-170 § 1.8.4) : au mouillage ou amarrée à 3 nœuds au plus,
## 0 à 14 nœuds, 14 à 23 nœuds, au-delà ; effacement de l'écran.
const PERTE_MOUILLAGE := 420.0
const PERTE_LENTE := 50.0
const PERTE_MOYENNE := 30.0
const PERTE_RAPIDE := 10.0
const EFFACEMENT := 420.0
const STATUTS_MOUILLE: Array[int] = [1, 5]
## Vitesse relative (m/s) sous laquelle le TCPA est sans objet (ESTIME : 0,002 nœud, sous la résolution de la SOG AIS).
const VITESSE_RELATIVE_MIN := 0.001


## Position relative (milles : x vers l'Est, y vers le Nord) du point (lat, lon) vu de (lat0, lon0), plan local
## équirectangulaire.
static func vecteur_nm(lat0: float, lon0: float, lat: float, lon: float) -> Vector2:
	return Vector2(wrapf(lon - lon0, -180.0, 180.0) * MINUTES_PAR_DEGRE * cos(deg_to_rad(lat0)),
			(lat - lat0) * MINUTES_PAR_DEGRE)


## Délai de perte (s) d'une cible selon sa vitesse fond (m/s) et son statut (notice FA-170 § 1.8.4).
static func delai_perte(sog: float, statut: int) -> float:
	var kn := sog / NOEUD if is_finite(sog) else 0.0
	if STATUTS_MOUILLE.has(statut) and kn <= 3.0:
		return PERTE_MOUILLAGE
	if kn <= 14.0:
		return PERTE_LENTE
	if kn <= 23.0:
		return PERTE_MOYENNE
	return PERTE_RAPIDE


## Grandeur numérique `cle` d'un message décodé ; NAN si elle manque.
static func nombre(d: Dictionary, cle: String) -> float:
	var v: Variant = d.get(cle)
	return float(v) if typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT else NAN


## Rapprochement d'une cible en mouvement rectiligne uniforme. `p` : position de la cible vue du point de référence du
## navire propre (m) ; `v_propre`, `v_cible` : vitesses (m/s) dans le même repère ; `etrave` : direction unitaire du
## cap propre (Vector2.ZERO : pas de BCR) ; `avance` : distance du point de référence à l'étrave (m).
## Rend {cpa (m), tcpa (s, négatif : point passé), bcr (m), bct (s)} : TCPA NAN et CPA = distance actuelle à vitesse
## relative nulle ; BCR et BCT NAN si la cible ne passe pas devant l'étrave (temps ou distance non positifs, UG 9-12).
static func rapprochement(p: Vector2, v_propre: Vector2, v_cible: Vector2, etrave := Vector2.ZERO,
		avance := 0.0) -> Dictionary:
	var v := v_cible - v_propre
	var resultat := {"cpa": p.length(), "tcpa": NAN, "bcr": NAN, "bct": NAN}
	if v.length() >= VITESSE_RELATIVE_MIN:
		var t := -p.dot(v) / v.length_squared()
		resultat["tcpa"] = t
		resultat["cpa"] = (p + v * t).length()
	if etrave != Vector2.ZERO:
		var q := p - etrave * avance
		var travers := etrave.cross(v)
		if absf(travers) > 1e-9:
			var t := -etrave.cross(q) / travers
			var s := etrave.dot(q + v * t)
			if t > 0.0 and s > 0.0:
				resultat["bcr"] = s
				resultat["bct"] = t
	return resultat


## Contrôle par assertions (lancé par l'ECDIS dans une version de débogage) : rencontre en routes opposées, cibles
## parallèles, cible qui s'éloigne, passage devant l'étrave.
static func controler() -> void:
	var nord := Vector2(1.0, 0.0)                     # repère (n, e) : x vers le Nord
	# Routes opposées, cible à 10 000 m droit devant, décalée de 500 m sur tribord, 10 m/s chacun.
	var r := rapprochement(Vector2(10000.0, 500.0), nord * 10.0, -nord * 10.0, nord, 50.0)
	assert(is_equal_approx(r["cpa"], 500.0) and is_equal_approx(r["tcpa"], 500.0), "CPA en routes opposées")
	assert(is_nan(r["bcr"]), "routes opposées : pas de passage devant l'étrave")
	# Parallèles, même vitesse : CPA = distance, TCPA sans objet.
	r = rapprochement(Vector2(0.0, 1852.0), nord * 6.0, nord * 6.0)
	assert(is_equal_approx(r["cpa"], 1852.0) and is_nan(r["tcpa"]), "cibles parallèles")
	# Cible qui s'éloigne droit derrière : TCPA négatif, CPA = 0.
	r = rapprochement(Vector2(-1000.0, 0.0), nord * 5.0, nord * 2.0)
	assert(r["tcpa"] < 0.0 and is_equal_approx(r["cpa"], 0.0), "cible qui s'éloigne")
	# Cible venant de tribord, cap à l'Ouest, qui coupe la route 2 000 m devant l'étrave : relatif v = (−5, −5).
	r = rapprochement(Vector2(2050.0, 1000.0), nord * 5.0, Vector2(0.0, -5.0), nord, 50.0)
	assert(is_equal_approx(r["bct"], 200.0) and is_equal_approx(r["bcr"], 1000.0), "BCR et BCT")
