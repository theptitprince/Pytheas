# ETDEL © 2026 — poste instructeur (J10, 0.18.0) : route d'un PNJ, forme canonique et retouches, textes ; aucune physique
#
# Forme canonique (PROTOCOLE_RESEAU.md, route d'un PNJ ; la même dans le message route, la préparation et la salle) :
#   {"points": [{"n", "e", "vitesse", "attente", "rayon", "barre"[, "statut"]}, ...], "vitesse", "depart", "fin"}
# positions en m dans le plan de calcul, vitesses en m/s (null au point : celle du segment précédent), attente en s,
# rayon en m ou barre en rad (au plus l'un des deux ; tous deux null : rayon automatique du modèle cinématique du
# serveur), statut pris au passage du point (Protocole.STATUTS_TRAFIC ; absent : inchangé), depart en s d'exercice
# (null : aussitôt), fin parmi Protocole.FINS_ROUTE. Le poste ne fait que composer
# la route : c'est le serveur qui la vérifie et la conduit, et la salle qu'il renvoie fait foi.
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")

## Modes de giration au point tournant (éditeur) et libellés.
const GIRATION_AUTO := "auto"
const GIRATION_RAYON := "rayon"
const GIRATION_BARRE := "barre"
const GIRATIONS: Array[String] = [GIRATION_AUTO, GIRATION_RAYON, GIRATION_BARRE]
const LIBELLES_GIRATION := {GIRATION_AUTO: "Automatique", GIRATION_RAYON: "Rayon (M)", GIRATION_BARRE: "Barre (°)"}
## Fins de route affichées (mouiller : J14 ; en attendant, le serveur stoppe).
const LIBELLES_FIN := {"continuer": "Garder cap et vitesse", "stopper": "Stopper", "boucler": "Boucler",
		"disparaitre": "Disparaître", "mouiller": "Mouiller (J14)"}
## Phases publiées (etat.navires[].route.phase).
const LIBELLES_PHASE := {"depart": "attend le départ", "route": "vers le point %d", "attente": "attend au point %d",
		"fin": "fin de route", "arret": "arrêté"}
## 0.26.0 : statuts de navigation du trafic (Protocole.STATUTS_TRAFIC ; "" : par défaut), en clair au poste instructeur.
const LIBELLES_STATUT := {"": "Par défaut", "route": "En route", "mouillage": "Au mouillage",
		"non_maitre": "Non maître de sa manœuvre", "manoeuvre_restreinte": "Capacité de manœuvre restreinte",
		"tirant_eau": "Handicapé par son tirant d'eau", "peche": "En pêche", "echoue": "Échoué", "a_quai": "À quai"}
## Bornes de l'éditeur : vitesse de 0 à 30 nœuds (celle des vitesses de départ de la préparation), rayon et barre de
## giration (choix d'interface : 0,01 à 5 M ; 1 à 45° de barre, au-delà de la barre maximale des navires de la
## bibliothèque).
const VITESSE_MAX_NOEUDS := 30.0
const RAYON_MIN_MILLES := 0.01
const RAYON_MAX_MILLES := 5.0
const BARRE_MIN_DEGRES := 1.0
const BARRE_MAX_DEGRES := 45.0


## Route vide (sans point) à la vitesse `vitesse` (m/s) : départ aussitôt, fin par défaut.
static func nouvelle(vitesse: float) -> Dictionary:
	return {"points": [], "vitesse": clampf(vitesse, 0.0, VITESSE_MAX_NOEUDS * Unites.METRES_PAR_SECONDE_PAR_NOEUD),
			"depart": null, "fin": Protocole.FIN_ROUTE_DEFAUT}


## Point tournant en (n, e) (m) : vitesse inchangée, sans attente, giration automatique.
static func point(n: float, e: float) -> Dictionary:
	return {"n": n, "e": e, "vitesse": null, "attente": 0.0, "rayon": null, "barre": null}


static func _nombre_ou_null(valeur: Variant) -> Variant:
	return null if valeur == null else float(valeur)


## Copie canonique d'une route (Dictionary de la salle ou de la préparation ; null ou {} : {} sans route) : tous les
## champs présents, nombres en float, fin connue (sinon FIN_ROUTE_DEFAUT).
static func copie(route: Variant) -> Dictionary:
	if typeof(route) != TYPE_DICTIONARY or (route as Dictionary).is_empty():
		return {}
	var r: Dictionary = route
	var points := []
	for p: Dictionary in r.get("points", []):
		var c := {"n": float(p.get("n", 0.0)), "e": float(p.get("e", 0.0)),
				"vitesse": _nombre_ou_null(p.get("vitesse")), "attente": float(p.get("attente", 0.0)),
				"rayon": _nombre_ou_null(p.get("rayon")), "barre": _nombre_ou_null(p.get("barre"))}
		if p.get("statut") != null:               # 0.26.0 : statut au passage, absent quand il est inchangé
			c["statut"] = str(p["statut"])
		points.append(c)
	var fin := str(r.get("fin", Protocole.FIN_ROUTE_DEFAUT))
	return {"points": points, "vitesse": float(r.get("vitesse", 0.0)), "depart": _nombre_ou_null(r.get("depart")),
			"fin": fin if fin in Protocole.FINS_ROUTE else Protocole.FIN_ROUTE_DEFAUT}


## Route à envoyer (message route, pnj) : copie canonique, ou null si elle n'a aucun point (sans route).
static func message(route: Dictionary) -> Variant:
	var c := copie(route)
	return null if c.is_empty() or (c["points"] as Array).is_empty() else c


## Nombre de points (0 sans route).
static func nombre_points(route: Dictionary) -> int:
	return (route.get("points", []) as Array).size()


## Insère un point en (n, e) au rang `rang` (0 à nombre_points ; au-delà : à la fin) ; rend son rang, ou −1 si la
## route a déjà ROUTE_POINTS_MAX points.
static func inserer(route: Dictionary, rang: int, n: float, e: float) -> int:
	var points: Array = route["points"]
	if points.size() >= Protocole.ROUTE_POINTS_MAX:
		return -1
	rang = clampi(rang, 0, points.size())
	points.insert(rang, point(n, e))
	return rang


static func supprimer(route: Dictionary, rang: int) -> void:
	var points: Array = route.get("points", [])
	if rang >= 0 and rang < points.size():
		points.remove_at(rang)


static func deplacer(route: Dictionary, rang: int, n: float, e: float) -> void:
	var points: Array = route.get("points", [])
	if rang >= 0 and rang < points.size():
		points[rang]["n"] = n
		points[rang]["e"] = e


## Mode de giration d'un point (GIRATION_AUTO, _RAYON ou _BARRE).
static func giration(p: Dictionary) -> String:
	if p.get("rayon") != null:
		return GIRATION_RAYON
	if p.get("barre") != null:
		return GIRATION_BARRE
	return GIRATION_AUTO


## Règle la giration d'un point : mode et valeur (rayon en m, barre en rad ; ignorée en automatique) ; au plus l'un
## des deux est donné.
static func regler_giration(p: Dictionary, mode: String, valeur: float) -> void:
	p["rayon"] = maxf(valeur, RAYON_MIN_MILLES * Unites.METRES_PAR_MILLE) if mode == GIRATION_RAYON else null
	p["barre"] = clampf(valeur, deg_to_rad(BARRE_MIN_DEGRES), deg_to_rad(BARRE_MAX_DEGRES)) \
			if mode == GIRATION_BARRE else null


## Heure d'exercice saisie (« hh:mm:ss » ou « hh:mm », temps écoulé depuis le début) → s ; NAN si illisible.
static func lire_heure(texte: String) -> float:
	var parties := texte.strip_edges().split(":")
	if parties.size() < 2 or parties.size() > 3:
		return NAN
	var total := 0.0
	var facteurs := [3600.0, 60.0, 1.0]
	for i in parties.size():
		var morceau := parties[i].strip_edges()
		if not morceau.is_valid_int() or int(morceau) < 0 or (i > 0 and int(morceau) >= 60):
			return NAN
		total += int(morceau) * float(facteurs[i])
	return total


## Route vraie (rad, [0, 2π[) et distance (m) de a vers b, points (n, e) du plan dans des Vector2 (x = n, y = e) ;
## gamma : convergence (cap vrai = cap grille + γ).
static func route_vraie(a: Vector2, b: Vector2, gamma: float) -> float:
	return fposmod(atan2(b.y - a.y, b.x - a.x) + gamma, TAU)


## Texte d'un point de la liste : « 3  045° 1,20 M  12,0 nd  att. 5 min  R 0,30 M » (route vraie et distance depuis
## le point précédent, ou depuis `depart` (position du navire) pour le premier ; vitesse, attente, giration s'il y en a).
static func texte_point(route: Dictionary, rang: int, depart: Vector2, gamma: float) -> String:
	var points: Array = route["points"]
	var p: Dictionary = points[rang]
	var ici := Vector2(float(p["n"]), float(p["e"]))
	var avant := depart
	if rang > 0:
		avant = Vector2(float(points[rang - 1]["n"]), float(points[rang - 1]["e"]))
	var morceaux := PackedStringArray(["%d" % (rang + 1)])
	if is_finite(avant.x) and is_finite(avant.y) and avant.distance_to(ici) >= 0.5:
		morceaux.append("%03d° %s" % [roundi(rad_to_deg(route_vraie(avant, ici, gamma))) % 360,
				Unites.texte_distance_instructeur(avant.distance_to(ici))])
	morceaux.append_array(textes_reglages_point(p))
	return "  ".join(morceaux)


## Réglages d'un point en clair (vitesse, attente, giration, statut pris au passage), pour la liste et la carte ; vide
## s'il n'y en a aucun.
static func textes_reglages_point(p: Dictionary) -> PackedStringArray:
	var textes := PackedStringArray()
	if p.get("vitesse") != null:
		textes.append(Unites.nombre(float(p["vitesse"]) / Unites.METRES_PAR_SECONDE_PAR_NOEUD, 1) + " nd")
	if float(p.get("attente", 0.0)) > 0.0:
		textes.append("att. " + texte_duree(float(p["attente"])))
	match giration(p):
		GIRATION_RAYON:
			textes.append("R " + Unites.texte_distance(float(p["rayon"])))
		GIRATION_BARRE:
			textes.append("barre %d°" % roundi(rad_to_deg(float(p["barre"]))))
	if p.get("statut") != null:
		textes.append("→ " + texte_statut(str(p["statut"])).to_lower())
	return textes


## Statut de navigation en clair (« manoeuvre_restreinte » → « Capacité de manœuvre restreinte » ; "" : « Par défaut »).
static func texte_statut(statut: String) -> String:
	return str(LIBELLES_STATUT.get(statut, statut))


## Durée (s) : « 45 s », « 5 min », « 2 h 30 ».
static func texte_duree(secondes: float) -> String:
	if secondes < 60.0:
		return "%d s" % roundi(secondes)
	if secondes < 3600.0:
		var minutes := secondes / 60.0
		return (Unites.nombre(minutes, 1) if absf(minutes - roundf(minutes)) > 0.04 else "%d" % roundi(minutes)) + " min"
	var heures := floori(secondes / 3600.0)
	return "%d h %02d" % [heures, roundi((secondes - heures * 3600.0) / 60.0)]


## Résumé d'une route pour la liste des PNJ : « 4 points, boucler, départ 00:10:00 » ; « sans route ».
static func resume(route: Dictionary) -> String:
	var nombre := nombre_points(route)
	if nombre == 0:
		return "sans route"
	var texte := "%d point%s, %s" % [nombre, "s" if nombre > 1 else "", str(LIBELLES_FIN.get(route.get("fin"),
			route.get("fin"))).to_lower()]
	if route.get("depart") != null:
		texte += ", départ " + Unites.texte_heure(float(route["depart"]))
	return texte


## Phase publiée en clair (etat.navires[].route : {"point", "phase"}) ; "" sans route.
static func texte_phase(etat_route: Dictionary) -> String:
	if etat_route.is_empty():
		return ""
	var phase := str(etat_route.get("phase", ""))
	var libelle := str(LIBELLES_PHASE.get(phase, phase))
	return libelle % (int(etat_route.get("point", 0)) + 1) if libelle.contains("%d") else libelle
