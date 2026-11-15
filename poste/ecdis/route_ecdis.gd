# ETDEL © 2026 — Phileas ECDIS : routes (géométrie, suivi, garde), calculs sur les seules mesures reçues
#
# Route à la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, ch. 8 ; « UG c-p ») : points WGS84, branches
# loxodromiques (Rhumb Line, UG 8-17), virage de rayon donné à chaque point intermédiaire (UG 8-3, 8-6), ligne de barre
# (wheel-over) avant le début du virage, prise à l'étrave (UG 8-7) ; limites d'écart latéral (XTD) bâbord et tribord
# et vitesse prévue par branche (UG 8-17), portées par le point d'arrivée de la branche. Suivi (Monitor Route, UG 8-30
# à 8-33 ; page CID Route, UG 12-8) : fonctions pures sur la position, la SOG et le COG du GPS, jamais sur la vérité.
#
# Géodésie sur l'ellipsoïde WGS84 (NIMA TR8350.2, tableaux 3.1 et 3.3) : latitude croissante et arc de méridien
# (Snyder 1987, Map Projections — A Working Manual, éq. 7-7 et 3-21) ; la loxodromie est droite dans le plan de
# Mercator. Écart et virages se calculent dans un plan de Mercator à l'échelle vraie au point de référence (`local`) :
# conforme (angles et perpendiculaires exacts), écart d'échelle Δφ·tan φ (3·10⁻⁴ à 1 NM du point à 50° N) ; les
# distances le long des branches sont des distances loxodromiques exactes (`loxodromie`).
#
# Garde : user://routes/<nom>.json. La structure du format RTZ de la CEI 61174 (XML) n'est dans aucun document du
# poste et rien n'est téléchargé : format JSON simple (clés ci-dessous), ni import ni export vers un autre dossier.
extends RefCounted

const A := 6378137.0                          # m, demi-grand axe WGS84 (NIMA TR8350.2, tableau 3.1)
const E := 0.0818191908426215                 # première excentricité WGS84 (NIMA TR8350.2, tableau 3.3)
const E2 := E * E
const MILLE := 1852.0
const NOEUD := 1852.0 / 3600.0
## Défauts : XTD 100 m de chaque bord (UG 8-14) ; vitesse prévue 10,0 nœuds (UG 8-41 : « 10.0 kn if no changes ») ;
## rayon 1,00 NM (figures UG 8-15 et 8-31, valeur de l'appareil à sa livraison ; « system default radius », UG 8-6).
const XTD_DEFAUT := 100.0
const VITESSE_DEFAUT := 10.0 * NOEUD
const RAYON_DEFAUT := 1852.0
## Bornes de saisie (UG 8-17, 8-18) : vitesse 99 nœuds, rayon 10 NM, taux de giration 1 200 °/min.
const VITESSE_MAX := 99.0 * NOEUD
const RAYON_MAX := 10.0 * 1852.0
const XTD_MAX := 9999.0                       # m, ESTIME (la notice ne borne pas l'écart)
## Critère de cap (UG 8-31) : COG à moins de 110° de la branche en s'en rapprochant, 80° en s'en éloignant.
const VERS_ROUTE := 1.9198621771937625          # rad, 110°
const LOIN_ROUTE := 1.3962634015954636          # rad, 80°
## « Approaching » et « Ending » : TWOL (ou temps jusqu'au dernier point) sous 1 min (ESTIME : la notice nomme les
## états sans seuil, UG 12-8 ; seuil de l'avis de changement de route, réglable à bord, pris à 1 min).
const APPROCHE := 60.0
const VIRAGE_MAX := 3.1066860685499065        # rad, 178° ; ESTIME : demi-tour refusé par la validation (tangente infinie)
static var dossier := "user://routes"              # essais : --ecdis-essai routes=<dossier>, routes de l'utilisateur intactes
const SOG_MIN := 0.1 * NOEUD                  # en deçà, ni temps ni ETA


# --- Ellipsoïde -------------------------------------------------------------------------------------------------------

## Latitude croissante (isométrique) ψ(φ), rad (Snyder éq. 7-7).
static func psi(phi: float) -> float:
	var s := sin(phi)
	return 0.5 * log((1.0 + s) / (1.0 - s)) - E * 0.5 * log((1.0 + E * s) / (1.0 - E * s))


## Latitude φ (rad) d'une latitude croissante ψ (itération de Snyder éq. 7-9).
static func phi_de_psi(p: float) -> float:
	var t := exp(p)
	var phi := 2.0 * atan(t) - PI * 0.5
	for i in 8:
		var es := E * sin(phi)
		phi = 2.0 * atan(t * pow((1.0 + es) / (1.0 - es), E * 0.5)) - PI * 0.5
	return phi


## Arc de méridien de l'équateur à φ (m, Snyder éq. 3-21).
static func meridien(phi: float) -> float:
	var e4 := E2 * E2
	var e6 := e4 * E2
	return A * ((1.0 - E2 / 4.0 - 3.0 * e4 / 64.0 - 5.0 * e6 / 256.0) * phi
			- (3.0 * E2 / 8.0 + 3.0 * e4 / 32.0 + 45.0 * e6 / 1024.0) * sin(2.0 * phi)
			+ (15.0 * e4 / 256.0 + 45.0 * e6 / 1024.0) * sin(4.0 * phi) - (35.0 * e6 / 3072.0) * sin(6.0 * phi))


## Rayon du parallèle ν·cos φ (m).
static func rayon_parallele(phi: float) -> float:
	return A * cos(phi) / sqrt(1.0 - E2 * sin(phi) * sin(phi))


## Loxodromie de (lat1, lon1) à (lat2, lon2), degrés : Vector2(route vraie rad [0, 2π[, distance m). Δm/Δψ tend vers
## ν·cos φ quand Δψ s'annule (route Est-Ouest), d'où une formule sans singularité : d = (Δm/Δψ)·√(Δψ² + Δλ²).
static func loxodromie(lat1: float, lon1: float, lat2: float, lon2: float) -> Vector2:
	var p1 := deg_to_rad(lat1)
	var p2 := deg_to_rad(lat2)
	var dl := wrapf(deg_to_rad(lon2 - lon1), -PI, PI)
	var dpsi := psi(p2) - psi(p1)
	var q := (meridien(p2) - meridien(p1)) / dpsi if absf(dpsi) > 1e-12 else rayon_parallele(p1)
	return Vector2(fposmod(atan2(dl, dpsi), TAU), absf(q) * sqrt(dpsi * dpsi + dl * dl))


## Point (x Est, y Nord, m) du plan de Mercator à l'échelle vraie en (lat0, lon0).
static func local(lat: float, lon: float, lat0: float, lon0: float) -> Vector2:
	var k := rayon_parallele(deg_to_rad(lat0))
	return Vector2(k * wrapf(deg_to_rad(lon - lon0), -PI, PI), k * (psi(deg_to_rad(lat)) - psi(deg_to_rad(lat0))))


## Réciproque de `local` : [lat, lon] (degrés, doubles).
static func depuis_local(p: Vector2, lat0: float, lon0: float) -> PackedFloat64Array:
	var k := rayon_parallele(deg_to_rad(lat0))
	var phi := phi_de_psi(psi(deg_to_rad(lat0)) + p.y / k)
	return PackedFloat64Array([rad_to_deg(phi), wrapf(lon0 + rad_to_deg(p.x / k), -180.0, 180.0)])


## Direction unitaire (x Est, y Nord) d'une route vraie.
static func direction(route: float) -> Vector2:
	return Vector2(sin(route), cos(route))


# --- Route ------------------------------------------------------------------------------------------------------------

## Route vide : nom, description, notes, date de modification (s Unix), points, points critiques (UG 8-23 : nom, lat,
## lon, declencheur « distance » ou « temps », proximite m ou s, alarme (sinon Warning), description).
static func nouvelle() -> Dictionary:
	return {"nom": "", "description": "", "notes": "", "modifie": 0.0, "points": [], "points_critiques": []}


## Point critique nouveau (UG 8-25) : déclenché à la distance, 1 852 m (figure UG 8-23), Warning ; en temps : 6 min
## (ESTIME, la notice n'en donne pas).
const CP_DISTANCE := 1852.0
const CP_TEMPS := 360.0
static func point_critique(lat: float, lon: float) -> Dictionary:
	return {"nom": "", "lat": lat, "lon": lon, "declencheur": "distance", "proximite": CP_DISTANCE, "alarme": false,
			"description": ""}


static func nom_cp(route: Dictionary, k: int) -> String:
	var cps: Array = route.get("points_critiques", [])
	if k < 0 or k >= cps.size():
		return "---"
	var nom := str(cps[k]["nom"])
	return nom if not nom.is_empty() else "CP%d" % (k + 1)


## Point nouveau : branche et virage hérités du point précédent `modele` (UG 8-19), défauts sinon.
static func point(lat: float, lon: float, modele: Dictionary = {}) -> Dictionary:
	return {"nom": "", "lat": lat, "lon": lon, "rayon": float(modele.get("rayon", RAYON_DEFAUT)),
			"vitesse": float(modele.get("vitesse", VITESSE_DEFAUT)),
			"xtd_babord": float(modele.get("xtd_babord", XTD_DEFAUT)),
			"xtd_tribord": float(modele.get("xtd_tribord", XTD_DEFAUT))}


## Libellé d'un point : son nom, à défaut WPT et son rang (UG 8-6).
static func nom_point(route: Dictionary, k: int) -> String:
	var points: Array = route["points"]
	if k < 0 or k >= points.size():
		return "---"
	var nom := str(points[k]["nom"])
	return nom if not nom.is_empty() else "WPT%d" % (k + 1)


## Route inversée (UG 8-13) : points dans l'ordre inverse, chaque branche garde sa vitesse et ses limites, sans nom.
static func inverser(route: Dictionary) -> Dictionary:
	var points: Array = route["points"]
	var n := points.size()
	var sortie := route.duplicate(true)
	sortie["nom"] = ""
	var inverses: Array = []
	for k in n:
		inverses.append((points[n - 1 - k] as Dictionary).duplicate())
	for k in range(1, n):
		for cle: String in ["vitesse", "xtd_babord", "xtd_tribord"]:
			inverses[k][cle] = points[n - k][cle]
	sortie["points"] = inverses
	return sortie


## Géométrie : branches (route vraie, distance), virages aux points intermédiaires (angle, rayon, tangente, début T1,
## fin T2, centre, milieu de l'arc, ligne de barre WOL à `avance_wol` m avant T1 ; positions [lat, lon]), erreurs de
## validation (géométrie seule, UG 8-11), distance et durée totales à vitesse prévue.
static func geometrie(route: Dictionary, avance_wol: float) -> Dictionary:
	var points: Array = route["points"]
	var n := points.size()
	var branches: Array = []
	var virages := {}
	var erreurs := PackedStringArray()
	var total := 0.0
	var duree := 0.0
	if n < 2:
		erreurs.append("Route must have at least two waypoints")
	for k in n - 1:
		var a: Dictionary = points[k]
		var b: Dictionary = points[k + 1]
		var lox := loxodromie(a["lat"], a["lon"], b["lat"], b["lon"])
		branches.append({"route": lox.x, "dist": lox.y})
		if not (is_finite(lox.x) and is_finite(lox.y)):
			erreurs.append("Leg %s - %s: invalid waypoint position" % [nom_point(route, k), nom_point(route, k + 1)])
			continue
		total += lox.y
		var v := float(b["vitesse"])
		if v <= 0.0:
			erreurs.append("Leg %s - %s: planned speed must be greater than 0" % [nom_point(route, k), nom_point(route, k + 1)])
		else:
			duree += lox.y / v
		if lox.y < 1.0:
			erreurs.append("Leg %s - %s: waypoints coincide" % [nom_point(route, k), nom_point(route, k + 1)])
	# Tangente demandée de chaque virage (rayon saisi), puis contrôle de la place sur chaque branche : fin du virage de
	# départ + ligne de barre et début du virage d'arrivée.
	var demandee := {}
	for k in range(1, n - 1):
		var delta := wrapf(float(branches[k]["route"]) - float(branches[k - 1]["route"]), -PI, PI)
		if not is_finite(delta):
			continue
		if absf(delta) > VIRAGE_MAX:
			erreurs.append("Turn at %s: course change too large" % nom_point(route, k))
			continue
		demandee[k] = float(points[k]["rayon"]) * tan(absf(delta) * 0.5)
	var permise := demandee.duplicate()
	for k in n - 1:
		var depart: float = demandee.get(k, 0.0)
		var wol := avance_wol if demandee.has(k + 1) else 0.0
		var arrivee: float = demandee.get(k + 1, 0.0)
		var longueur := float(branches[k]["dist"])
		if depart + arrivee + wol > longueur + 0.01:
			erreurs.append("Leg %s - %s: turns overlap (reduce turn radius)" % [nom_point(route, k), nom_point(route, k + 1)])
			# Virage tracé au rayon qui tient dans la branche : jamais d'arc qui dépasse sa branche ni ne chevauche le virage
			# voisin ; la route reste en erreur (pas de surveillance). Seul le virage qui ne tient pas seul dans la place
			# (longueur − ligne de barre) est réduit, à la place que lui laisse le voisin tel qu'il est demandé : ce maximum,
			# saisi, fait sortir la branche d'erreur. Aucun ou les deux ne tenant seuls : parts au prorata.
			var dispo := maxf(longueur - wol, 0.0)
			var trop_depart := depart > dispo
			var trop_arrivee := arrivee > dispo
			if trop_depart != trop_arrivee:
				if trop_depart:
					permise[k] = minf(permise[k], dispo - arrivee)
				else:
					permise[k + 1] = minf(permise[k + 1], dispo - depart)
			else:
				var f := dispo / (depart + arrivee) if depart + arrivee > 0.0 else 0.0
				if permise.has(k):
					permise[k] = minf(permise[k], depart * f)
				if permise.has(k + 1):
					permise[k + 1] = minf(permise[k + 1], arrivee * f)
	for k: int in permise:
		var p: Dictionary = points[k]
		var r1: float = branches[k - 1]["route"]
		var r2: float = branches[k]["route"]
		var delta := wrapf(r2 - r1, -PI, PI)
		var lt: float = permise[k]
		var rayon := float(p["rayon"]) if lt >= float(demandee[k]) else lt / maxf(tan(absf(delta) * 0.5), 1e-9)
		if lt < float(demandee[k]):
			erreurs.append("Turn at %s: turn radius too large for its legs (max %.2f NM)" % [nom_point(route, k),
					floorf(rayon / MILLE * 100.0) / 100.0])
		var u1 := direction(r1)
		var u2 := direction(r2)
		var s := signf(delta) if delta != 0.0 else 1.0
		var t1 := -u1 * lt
		var t2 := u2 * lt
		var centre := t1 + Vector2(u1.y, -u1.x) * s * rayon       # tribord de u1 : (u1.y, −u1.x)
		var milieu := centre + (-centre).normalized() * rayon if centre.length() > 1e-6 else Vector2.ZERO
		var lat0: float = p["lat"]
		var lon0: float = p["lon"]
		# Ligne de barre tracée dans sa branche, même plus courte que l'avance (route alors en erreur).
		var wol := clampf(float(branches[k - 1]["dist"]) - lt, 0.0, avance_wol)
		virages[k] = {"delta": delta, "rayon": rayon, "lt": lt, "t1": depuis_local(t1, lat0, lon0),
				"t2": depuis_local(t2, lat0, lon0), "centre": depuis_local(centre, lat0, lon0),
				"milieu": depuis_local(milieu, lat0, lon0), "wol": depuis_local(t1 - u1 * wol, lat0, lon0)}
	# Chemin prévu (droites entre virages, arcs) : longueur de la droite de chaque branche, et depuis le début T1 du virage
	# de chaque point (le point lui-même sans virage) jusqu'au bout de la route, distance et durée aux vitesses prévues
	# (virage à la vitesse de la branche d'arrivée).
	var apres_t1 := PackedFloat64Array()
	var duree_t1 := PackedFloat64Array()
	apres_t1.resize(maxi(n, 1))
	duree_t1.resize(maxi(n, 1))
	if erreurs.is_empty():
		for j in range(n - 2, 0, -1):
			var arc := float(virages[j]["rayon"]) * absf(float(virages[j]["delta"]))
			var droite := float(branches[j]["dist"]) - float(virages[j]["lt"]) \
					- (float(virages[j + 1]["lt"]) if virages.has(j + 1) else 0.0)
			apres_t1[j] = arc + droite + apres_t1[j + 1]
			duree_t1[j] = arc / float(points[j]["vitesse"]) + droite / float(points[j + 1]["vitesse"]) + duree_t1[j + 1]
	return {"branches": branches, "virages": virages, "erreurs": erreurs, "total": total, "duree": duree,
			"avance_wol": avance_wol, "apres_t1": apres_t1, "duree_t1": duree_t1}


# --- Suivi ------------------------------------------------------------------------------------------------------------

## État de suivi neuf : branche −1 (aucune), hors virage, route non finie, choix automatique.
static func suivi_neuf() -> Dictionary:
	return {"branche": -1, "virage": false, "fini": false, "manuel": false}


## Suivi de la route (UG 8-30 à 8-33, 12-8) sur les mesures : lat, lon (GPS, degrés ; NAN sans GPS), sog (m/s), cog
## (rad vrai ; NAN à l'arrêt), etrave (m, distance de la position à l'étrave : la ligne de barre se prend à l'étrave,
## UG 8-7). `etat` : rendu par l'appel précédent (suivi_neuf() au chargement). Rend les grandeurs du suivi et le nouvel
## état (clés de suivi_neuf) ; NAN pour ce qui n'est pas valide.
## Règles : départ sur la branche la plus proche qui satisfait le critère de cap (UG 8-31) ; à la ligne de barre (étrave
## sur la WOL) le point suivant devient le point visé, état Turning (UG 8-31, figure « Turning To WPT6 ») ; l'écart se
## mesure au chemin prévu : branche d'arrivée jusqu'au début T1 du virage, arc de T1 à T2, branche suivante ensuite
## (`_phase_virage`). Fin de Turning : rayon du centre vers T2 dépassé, ou bissectrice du virage passée avec un écart
## hors des limites XTD du virage (le navire ne suit pas le virage : la branche suivante et son critère de cap
## reprennent, Idle s'il le manque). Critère de cap manqué hors virage : suivi arrêté (Idle), repris sur la branche la
## plus proche qui le satisfait ; dernier point dépassé : Finished, gardé jusqu'à Load Route ou To WPT (la notice nomme
## l'état sans dire comment il se quitte, UG 12-8). Restes (distance et temps) le long du chemin prévu : continus.
static func suivre(route: Dictionary, geo: Dictionary, etat: Dictionary, lat: float, lon: float, sog: float, cog: float,
		etrave: float) -> Dictionary:
	var points: Array = route["points"]
	var n := points.size()
	var r := {"etat": "Idle", "texte": "Idle", "branche": int(etat["branche"]), "virage": bool(etat["virage"]),
			"fini": bool(etat["fini"]), "manuel": bool(etat.get("manuel", false)), "vers": -1, "suivant": -1, "xtd": NAN,
			"route_branche": NAN, "dwol": NAN, "twol": NAN, "dist_wpt": NAN, "btw": NAN, "dist_directe": NAN, "reste": NAN,
			"duree_reste": NAN,
			"rayon": NAN, "rot_prevue": NAN, "vitesse_prevue": NAN, "rot_requise": NAN, "route_suivante": NAN,
			"dist_suivante": NAN, "xtd_babord": NAN, "xtd_tribord": NAN, "wol": -1, "brg_wol": NAN}
	if n < 2 or not (geo["erreurs"] as PackedStringArray).is_empty():
		return r
	if not (is_finite(lat) and is_finite(lon)):
		r["texte"] = ""                       # sans GPS : tirets
		return r
	var cog_connu := is_finite(cog) and is_finite(sog)
	var b: int = r["branche"]
	if b < 0 or b > n - 2:
		b = _branche_proche(points, geo, lat, lon, cog if cog_connu else NAN)
		r["virage"] = false
		r["fini"] = false
		r["manuel"] = false
		if b < 0:
			r["branche"] = -1
			return r
	var pr := _projeter(points, geo, b, lat, lon)
	var tour := {}
	for i in 3:
		if bool(r["fini"]):
			break
		if bool(r["virage"]):
			tour = _phase_virage(points, geo, b, lat, lon)
			if tour["phase"] == "sortie":
				r["virage"] = false
				tour = {}
				continue                          # branche suivante : sa ligne de barre peut être déjà passée
			break
		if b < n - 2 and geo["virages"].has(b + 1):
			if _distance_signee(pr, geo["virages"][b + 1]["wol"]) - etrave <= 0.0:
				b += 1
				r["virage"] = true
				pr = _projeter(points, geo, b, lat, lon)
				continue
		elif b == n - 2 and _signe_devant(pr, [points[n - 1]["lat"], points[n - 1]["lon"]]) <= 0.0:
			r["fini"] = true
		break
	r["branche"] = b
	if bool(r["fini"]):
		r["etat"] = "Finished"
		r["texte"] = "Finished"
		r["vers"] = n - 1
		return r
	var branche: Dictionary = geo["branches"][b]
	var xtd: float = tour["xtd"] if not tour.is_empty() else float(pr["xtd"])
	if not bool(r["virage"]) and cog_connu and not _critere(float(branche["route"]), xtd, cog):
		if not bool(r["manuel"]):
			r["branche"] = -1                 # suivi arrêté, repris au prochain appel sur la branche la plus proche
		return r
	r["manuel"] = false
	var arrivee: Dictionary = points[b + 1]
	var virages: Dictionary = geo["virages"]
	r["vers"] = b + 1
	r["suivant"] = b + 2 if b + 2 < n else -1
	r["xtd"] = xtd
	# Limites XTD : celles de la branche ; en virage, celles de la branche d'arrivée au point du virage (question 36).
	var limites: Dictionary = points[b] if not tour.is_empty() else arrivee
	r["xtd_babord"] = float(limites["xtd_babord"])
	r["xtd_tribord"] = float(limites["xtd_tribord"])
	r["route_branche"] = NAN if bool(r["virage"]) else float(branche["route"])
	# Distance le long du chemin prévu jusqu'au début T1 du virage du point visé (le point lui-même s'il n'en a pas).
	var fin_droite: Variant = virages[b + 1]["t1"] if virages.has(b + 1) else [arrivee["lat"], arrivee["lon"]]
	var lt_vers: float = virages[b + 1]["lt"] if virages.has(b + 1) else 0.0
	var d_t1: float
	if tour.is_empty():
		d_t1 = _distance_signee(pr, fin_droite)
	else:
		var droite := float(branche["dist"]) - float(virages[b]["lt"]) - lt_vers
		d_t1 = float(tour["reste"]) + droite
	var dist_wpt := d_t1 + lt_vers
	r["dist_wpt"] = dist_wpt
	var vers_wpt := loxodromie(lat, lon, arrivee["lat"], arrivee["lon"])
	r["btw"] = vers_wpt.x
	r["dist_directe"] = vers_wpt.y              # distance loxodromique au point visé (To WPT DIST, CID Route)
	var vitesse := sog if is_finite(sog) and sog >= SOG_MIN else NAN
	if b < n - 2 and virages.has(b + 1):
		var v: Dictionary = virages[b + 1]
		r["dwol"] = d_t1 - float(geo["avance_wol"]) - etrave
		r["wol"] = b + 1
		r["brg_wol"] = loxodromie(lat, lon, v["wol"][0], v["wol"][1]).x
		r["rayon"] = float(v["rayon"])
		r["vitesse_prevue"] = float(arrivee["vitesse"])
		if float(v["rayon"]) > 0.0:
			r["rot_prevue"] = float(arrivee["vitesse"]) / float(v["rayon"])
			r["rot_requise"] = vitesse / float(v["rayon"])
	else:
		r["dwol"] = dist_wpt                  # dernier point : pas de ligne de barre, distance au point
	if b + 1 < n - 1:
		r["route_suivante"] = float(geo["branches"][b + 1]["route"])
		r["dist_suivante"] = float(geo["branches"][b + 1]["dist"])
	if float(r["dwol"]) >= 0.0:
		r["twol"] = float(r["dwol"]) / vitesse
	# Reste de la route le long du chemin prévu : SOG jusqu'au virage du point visé (« this leg »), vitesses prévues
	# ensuite (UG 8-33, 12-8).
	var reste := maxf(d_t1, 0.0)
	r["reste"] = reste + float(geo["apres_t1"][b + 1])
	r["duree_reste"] = reste / vitesse + float(geo["duree_t1"][b + 1])
	var duree: float = r["duree_reste"]
	var etat_nom := "Sailing"
	if bool(r["virage"]):
		etat_nom = "Turning"
	elif b == n - 2:
		etat_nom = "Ending" if is_finite(duree) and duree <= APPROCHE else "Sailing"
	elif is_finite(float(r["twol"])) and float(r["twol"]) <= APPROCHE:
		etat_nom = "Approaching"
	r["etat"] = etat_nom
	r["texte"] = "%s To %s (%d/%d)" % [etat_nom, nom_point(route, b + 1), b + 2, n]
	return r


## Temps (s) jusqu'au point `j` depuis la position suivie : branche en cours à `v_present`, branches suivantes à
## `v_futur` (≤ 0 : vitesses prévues). Rend [distance m, durée s] ; NAN sans suivi valide ou si `j` est derrière.
static func trajet_jusqua(route: Dictionary, geo: Dictionary, suivi: Dictionary, j: int, v_present: float,
		v_futur: float) -> Vector2:
	var b := int(suivi.get("vers", -1)) - 1
	var points: Array = route["points"]
	if b < 0 or j <= b or j >= points.size() or not is_finite(float(suivi.get("dist_wpt", NAN))):
		return Vector2(NAN, NAN)
	var d := maxf(float(suivi["dist_wpt"]), 0.0)
	var t := d / v_present if v_present > 0.0 else NAN
	for k in range(b + 1, j):
		var l := float(geo["branches"][k]["dist"])
		d += l
		t += l / (v_futur if v_futur > 0.0 else maxf(float(points[k + 1]["vitesse"]), 1e-6))
	return Vector2(d, t)


## Phase du virage au point b (navire en Turning vers b + 1), dans le plan local au navire : « entree » (avant T1 sur
## la branche d'arrivée : écart à cette branche), « arc » (écart à l'arc), « sortie » (rayon du centre vers T2 dépassé,
## ou bissectrice passée avec un écart hors des limites XTD du virage). Rend phase, xtd (> 0 tribord) et reste : distance
## le long du chemin prévu jusqu'à T2. Virage dégénéré (rayon nul, points alignés) : branche d'arrivée jusqu'à la
## bissectrice, puis sortie.
static func _phase_virage(points: Array, geo: Dictionary, b: int, lat: float, lon: float) -> Dictionary:
	var v: Dictionary = geo["virages"][b]
	var p: Dictionary = points[b]
	var q := -local(p["lat"], p["lon"], lat, lon)            # navire depuis le point du virage
	var u1 := direction(float(geo["branches"][b - 1]["route"]))
	var u2 := direction(float(geo["branches"][b]["route"]))
	var lt := float(v["lt"])
	var rayon := float(v["rayon"])
	var delta := float(v["delta"])
	var arc := rayon * absf(delta)
	var bissectrice := q.dot(u1 + u2)                         # > 0 : bissectrice passée
	if bissectrice < 0.0 and (q.dot(u1) < -lt or arc < 0.01):
		return {"phase": "entree", "xtd": q.dot(Vector2(u1.y, -u1.x)), "reste": -lt - q.dot(u1) + arc}
	if arc < 0.01:
		return {"phase": "sortie"}
	var s := signf(delta)
	var c := local(v["centre"][0], v["centre"][1], lat, lon)
	var depart := local(v["t1"][0], v["t1"][1], lat, lon) - c
	var navire := -c
	# Angle tourné depuis le rayon de T1 dans le sens du virage (sur tribord : sens des aiguilles, angle négatif du plan).
	var tourne := -s * atan2(depart.cross(navire), depart.dot(navire))
	if bissectrice >= 0.0 and tourne < 0.0:
		tourne += TAU
	var xtd := s * (rayon - navire.length())
	var limite := float(p["xtd_tribord"]) if xtd >= 0.0 else float(p["xtd_babord"])
	if tourne >= absf(delta) or (bissectrice >= 0.0 and absf(xtd) > limite):
		return {"phase": "sortie"}
	return {"phase": "arc", "xtd": xtd, "reste": arc * (1.0 - clampf(tourne / absf(delta), 0.0, 1.0))}


## Projection de la position sur la droite de la branche b (plan local au navire) : pied F (lat, lon), écart signé
## (> 0 : à droite de la route, tribord), direction de la branche dans le plan.
static func _projeter(points: Array, geo: Dictionary, b: int, lat: float, lon: float) -> Dictionary:
	var a: Dictionary = points[b]
	var pa := local(a["lat"], a["lon"], lat, lon)
	var u := direction(float(geo["branches"][b]["route"]))
	var le_long := (-pa).dot(u)
	var f := depuis_local(pa + u * le_long, lat, lon)
	return {"f": f, "xtd": (-pa).dot(Vector2(u.y, -u.x)), "u": u, "lat": lat, "lon": lon}


## Signe de la position d'un point [lat, lon] devant (> 0) ou derrière (< 0) le pied F le long de la branche (F est la
## projection de la position, origine du plan local : F·u = 0).
static func _signe_devant(pr: Dictionary, point: Variant) -> float:
	return local(point[0], point[1], pr["lat"], pr["lon"]).dot(pr["u"])


## Distance loxodromique du pied F à un point de la branche, signée (négative : point dépassé).
static func _distance_signee(pr: Dictionary, point: Variant) -> float:
	var f: PackedFloat64Array = pr["f"]
	return loxodromie(f[0], f[1], point[0], point[1]).y * signf(_signe_devant(pr, point))


## Critère de cap (UG 8-31) : écart du COG à la route de la branche, vers la route (110°) ou en s'en éloignant (80°).
static func _critere(route: float, xtd: float, cog: float) -> bool:
	var ecart := wrapf(cog - route, -PI, PI)
	var vers := (xtd > 0.0 and ecart < 0.0) or (xtd < 0.0 and ecart > 0.0)
	return absf(ecart) <= (VERS_ROUTE if vers else LOIN_ROUTE)


## Branche la plus proche (distance au segment) qui satisfait le critère de cap (tous si le COG est inconnu), sans celles
## dont le navire a déjà dépassé le point d'arrivée (sinon le suivi partirait « Finished ») ; −1.
static func _branche_proche(points: Array, geo: Dictionary, lat: float, lon: float, cog: float) -> int:
	var choix := -1
	var mieux := INF
	for k in points.size() - 1:
		var pa := local(points[k]["lat"], points[k]["lon"], lat, lon)
		var pb := local(points[k + 1]["lat"], points[k + 1]["lon"], lat, lon)
		var ab := pb - pa
		var t := (-pa).dot(ab) / maxf(ab.length_squared(), 1e-9)
		if t >= 1.0:
			continue
		var d := (pa + ab * maxf(t, 0.0)).length()
		var u := direction(float(geo["branches"][k]["route"]))
		if is_finite(cog) and not _critere(float(geo["branches"][k]["route"]), (-pa).dot(Vector2(u.y, -u.x)), cog):
			continue
		if d < mieux:
			mieux = d
			choix = k
	return choix


# --- Saisie et textes -------------------------------------------------------------------------------------------------

## Latitude ou longitude saisie en degrés et minutes décimales (« 49°28.500' N », « 49 28.5 N », « 0 5.25 W ») ou en
## degrés décimaux signés ; NAN si le texte ne se lit pas ou sort des bornes.
static func lire_angle(texte: String, longitude: bool) -> float:
	var t := texte.strip_edges().to_upper()
	var signe := 1.0
	for lettre: String in (["E", "W"] if longitude else ["N", "S"]):
		if t.ends_with(lettre):
			signe = -1.0 if lettre in ["S", "W"] else 1.0
			t = t.trim_suffix(lettre)
	for c: String in ["°", "'", "′", ","]:
		t = t.replace(c, " ")
	var nombres := t.split(" ", false)
	if nombres.is_empty() or nombres.size() > 2:
		return NAN
	for nb in nombres:
		if not nb.is_valid_float():
			return NAN
	var valeur := nombres[0].to_float()
	if nombres.size() == 2:
		var minutes := nombres[1].to_float()
		if minutes < 0.0 or minutes >= 60.0 or valeur < 0.0 or valeur != floorf(valeur):
			return NAN
		valeur += minutes / 60.0
	valeur *= signe
	return valeur if (absf(valeur) <= 180.0 if longitude else absf(valeur) < 90.0) else NAN       # pôles exclus


## Durée « 0d 00:24 » (UG 8-10).
static func texte_jours(s: float) -> String:
	if not is_finite(s):
		return "--d --:--"
	var m := roundi(s / 60.0)
	return "%dd %02d:%02d" % [m / 1440, (m / 60) % 24, m % 60]


## Durée « 00:01:03 » (UG 12-8).
static func texte_hms(s: float) -> String:
	if not is_finite(s) or s < 0.0:
		return ""
	var t := roundi(s)
	return "%02d:%02d:%02d" % [t / 3600, (t / 60) % 60, t % 60]


# --- Garde ------------------------------------------------------------------------------------------------------------

static func chemin(nom: String) -> String:
	return "%s/%s.json" % [dossier, nom]


## Nom de route utilisable comme nom de fichier, tel quel (« .. », « a/b », « x:y », espaces de bord : refusés, jamais
## transformés).
static func nom_valide(nom: String) -> bool:
	return not nom.is_empty() and nom == nom.strip_edges() and nom == nom.validate_filename() and not nom.begins_with(".")


## Enregistre la route dans le fichier `chemin_fichier` (date de modification : horloge du poste).
static func enregistrer(route: Dictionary, chemin_fichier: String) -> Error:
	DirAccess.make_dir_recursive_absolute(dossier)
	route["modifie"] = Time.get_unix_time_from_system()
	var f := FileAccess.open(chemin_fichier, FileAccess.WRITE)
	if f == null:
		return FileAccess.get_open_error()
	f.store_string(JSON.stringify(route, "\t", true, true))
	f.close()
	return OK


## Route lue d'un fichier, vérifiée (fichier modifiable hors de l'ECDIS) ; {} si elle ne se lit pas.
static func charger(chemin_fichier: String) -> Dictionary:
	var donnees: Variant = JSON.parse_string(FileAccess.get_file_as_string(chemin_fichier))
	if typeof(donnees) != TYPE_DICTIONARY or typeof(donnees.get("points")) != TYPE_ARRAY:
		return {}
	var route := nouvelle()
	for cle: String in ["nom", "description", "notes"]:
		route[cle] = str(donnees.get(cle, ""))
	route["modifie"] = float(donnees.get("modifie", 0.0)) if typeof(donnees.get("modifie")) == TYPE_FLOAT else 0.0
	for p: Variant in donnees["points"]:
		if typeof(p) != TYPE_DICTIONARY:
			return {}
		var lat := float(p.get("lat", NAN)) if typeof(p.get("lat")) == TYPE_FLOAT else NAN
		var lon := float(p.get("lon", NAN)) if typeof(p.get("lon")) == TYPE_FLOAT else NAN
		if not (is_finite(lat) and is_finite(lon) and absf(lat) < 90.0 and absf(lon) <= 180.0):
			return {}
		var q := point(lat, lon)
		q["nom"] = str(p.get("nom", ""))
		for borne: Array in [["rayon", RAYON_MAX], ["vitesse", VITESSE_MAX], ["xtd_babord", XTD_MAX],
				["xtd_tribord", XTD_MAX]]:
			var cle: String = borne[0]
			if typeof(p.get(cle)) == TYPE_FLOAT and is_finite(float(p[cle])):
				q[cle] = clampf(float(p[cle]), 0.0, borne[1])
		route["points"].append(q)
	var cps: Variant = donnees.get("points_critiques", [])
	for c: Variant in (cps if typeof(cps) == TYPE_ARRAY else []):
		if typeof(c) != TYPE_DICTIONARY or typeof(c.get("lat")) != TYPE_FLOAT or typeof(c.get("lon")) != TYPE_FLOAT \
				or not (absf(float(c["lat"])) < 90.0 and absf(float(c["lon"])) <= 180.0):
			continue
		var q := point_critique(float(c["lat"]), float(c["lon"]))
		q["nom"] = str(c.get("nom", ""))
		q["description"] = str(c.get("description", ""))
		q["declencheur"] = "temps" if str(c.get("declencheur", "")) == "temps" else "distance"
		q["alarme"] = c.get("alarme", false) == true
		if typeof(c.get("proximite")) == TYPE_FLOAT and is_finite(float(c["proximite"])):
			q["proximite"] = clampf(float(c["proximite"]), 0.0, 99999.0)
		route["points_critiques"].append(q)
	return route


## Routes gardées : [{nom, modifie, description, chemin}], par nom.
static func lister() -> Array:
	var liste := []
	for fichier in DirAccess.get_files_at(dossier):
		if not fichier.ends_with(".json"):
			continue
		var route := charger(dossier + "/" + fichier)
		if route.is_empty():
			continue
		liste.append({"nom": route["nom"], "modifie": route["modifie"], "description": route["description"],
				"chemin": dossier + "/" + fichier})
	liste.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a["nom"]).naturalnocasecmp_to(b["nom"]) < 0)
	return liste


## Route supprimée : fichier mis à la Corbeille du système (après confirmation, UG 8-12).
static func supprimer(chemin_fichier: String) -> Error:
	return OS.move_to_trash(ProjectSettings.globalize_path(chemin_fichier))


# --- Contrôle ---------------------------------------------------------------------------------------------------------

## Contrôle par assertions (version de débogage) : géodésie, écart à gauche et à droite, passage au point suivant à la
## ligne de barre, fin de virage, ETA, saisie des positions, inversion.
static func controler() -> void:
	# Quart de méridien WGS84 : 10 001 965,729 m (NIMA TR8350.2) ; degré de l'équateur : a·π/180.
	assert(absf(meridien(PI * 0.5) - 10001965.729) < 0.01, "arc de méridien")
	var l := loxodromie(0.0, 0.0, 0.0, 1.0)
	assert(is_equal_approx(l.x, PI * 0.5) and absf(l.y - A * PI / 180.0) < 0.01, "loxodromie Est-Ouest")
	l = loxodromie(46.0, -6.0, 46.5, -5.5)
	var aller := local(46.5, -5.5, 46.0, -6.0)
	# Plan local en Vector2 (simple précision : ~4 mm à 40 km) : tolérances en conséquence.
	assert(absf(rad_to_deg(l.x) - rad_to_deg(atan2(aller.x, aller.y))) < 1e-5, "route loxodromique droite en Mercator")
	var retour := depuis_local(local(46.123456789, -5.987654321, 46.0, -6.0), 46.0, -6.0)
	assert(absf(retour[0] - 46.123456789) < 1e-7 and absf(retour[1] + 5.987654321) < 1e-7, "plan local réciproque")
	# Route au 090 sur 46° N, deux branches et un virage de 0,5 NM sur bâbord au deuxième point (vers le 000).
	var route := nouvelle()
	var lon_b := -6.0 + rad_to_deg(2.0 * MILLE / rayon_parallele(deg_to_rad(46.0)))
	route["points"] = [point(46.0, -6.0), point(46.0, lon_b), point(46.05, lon_b)]
	for p: Dictionary in route["points"]:
		p["rayon"] = 0.5 * MILLE
		p["vitesse"] = 10.0 * NOEUD
	var geo := geometrie(route, 100.0)
	assert((geo["erreurs"] as PackedStringArray).is_empty(), "route valide")
	assert(absf(float(geo["branches"][0]["dist"]) - 2.0 * MILLE) < 0.01, "longueur de branche")
	var d_lat := rad_to_deg(100.0 / (rayon_parallele(deg_to_rad(46.0)) / cos(deg_to_rad(46.0)) * (1.0 - E2)
			/ (1.0 - E2 * pow(sin(deg_to_rad(46.0)), 2.0))))          # 100 m de méridien (rayon M)
	var lon_m := -6.0 + rad_to_deg(MILLE / rayon_parallele(deg_to_rad(46.0)))
	var r := suivre(route, geo, suivi_neuf(), 46.0 + d_lat, lon_m, 10.0 * NOEUD, PI * 0.5, 0.0)
	assert(r["etat"] == "Sailing" and absf(float(r["xtd"]) + 100.0) < 0.05, "écart à gauche (bâbord) négatif")
	r = suivre(route, geo, suivi_neuf(), 46.0 - d_lat, lon_m, 10.0 * NOEUD, PI * 0.5, 0.0)
	assert(absf(float(r["xtd"]) - 100.0) < 0.05, "écart à droite (tribord) positif")
	# Passage : WOL à lt + 100 m avant le point (lt = 926·tan 45° = 926 m), étrave à 50 m en avant de la position.
	var avant := 2.0 * MILLE - 926.0 - 100.0 - 50.0
	var lon_avant := -6.0 + rad_to_deg((avant - 1.0) / rayon_parallele(deg_to_rad(46.0)))
	r = suivre(route, geo, suivi_neuf(), 46.0, lon_avant, 10.0 * NOEUD, PI * 0.5, 50.0)
	assert(r["vers"] == 1 and not bool(r["virage"]) and absf(float(r["dwol"]) - 1.0) < 0.01, "avant la ligne de barre")
	assert(r["etat"] == "Approaching", "approche du virage")
	var lon_apres := -6.0 + rad_to_deg((avant + 1.0) / rayon_parallele(deg_to_rad(46.0)))
	r = suivre(route, geo, r, 46.0, lon_apres, 10.0 * NOEUD, PI * 0.5, 50.0)
	assert(r["vers"] == 2 and bool(r["virage"]) and r["etat"] == "Turning", "point suivant à la ligne de barre")
	# Reste en virage, encore avant T1 : 149 m jusqu'à T1, arc de 926·π/2, droite de la branche 2 (sans virage au bout),
	# le tout à la SOG (10 nœuds) : la branche du point visé.
	var attendu := (149.0 + 926.0 * PI * 0.5 + float(geo["branches"][1]["dist"]) - 926.0) / (10.0 * NOEUD)
	assert(absf(float(r["xtd"])) < 0.05, "avant T1 : écart à la branche d'arrivée, pas au cercle")
	assert(absf(float(r["duree_reste"]) - attendu) < 1.0, "temps jusqu'à la fin de la route")
	# Fin du virage : au-delà de T2, de nouveau Sailing vers le dernier point.
	var t2: PackedFloat64Array = geo["virages"][1]["t2"]
	r = suivre(route, geo, r, t2[0] + 0.0001, t2[1], 10.0 * NOEUD, 0.0, 50.0)
	assert(not bool(r["virage"]) and r["vers"] == 2 and absf(float(r["xtd"])) < 0.5, "fin du virage")
	# Critère de cap : COG à contre-route, suivi arrêté.
	r = suivre(route, geo, suivi_neuf(), 46.0, lon_m, 10.0 * NOEUD, PI * 1.5, 0.0)
	assert(r["etat"] == "Idle", "critère de cap")
	r = suivre(route, geo, suivi_neuf(), 46.06, lon_b, 10.0 * NOEUD, 0.0, 0.0)
	assert(r["etat"] == "Idle", "au-delà du dernier point, pas de départ en Finished")
	assert(is_equal_approx(lire_angle("49°28.500' N", false), 49.475), "saisie de latitude")
	assert(is_equal_approx(lire_angle("000 05.25 W", true), -0.0875), "saisie de longitude")
	assert(is_nan(lire_angle("91 0 N", false)) and is_nan(lire_angle("abc", true)), "saisie refusée")
	var inv := inverser(route)
	assert(is_equal_approx(float(inv["points"][0]["lat"]), 46.05), "route inversée")
	assert(is_nan(lire_angle("90 0 N", false)), "pôle refusé")
	assert(nom_valide("Dover-Calais 2") and not nom_valide("..") and not nom_valide("../x") and not nom_valide("a/b"),
			"noms de route")
	_controler_virages()


## Virages (relecture) : rayon nul, points alignés, virage de 120° non suivi, virage serré de 150°, continuité des restes.
static func _controler_virages() -> void:
	var k46 := rayon_parallele(deg_to_rad(46.0))
	var m46 := k46 / cos(deg_to_rad(46.0)) * (1.0 - E2) / (1.0 - E2 * pow(sin(deg_to_rad(46.0)), 2.0))
	var est := func(m: float) -> float: return -6.0 + rad_to_deg(m / k46)              # lon à m mètres à l'Est
	var nord := func(m: float) -> float: return 46.0 + rad_to_deg(m / m46)             # lat à m mètres au Nord
	var faire := func(points: Array, rayon: float) -> Dictionary:
		var r := nouvelle()
		r["points"] = points
		for p: Dictionary in points:
			p["rayon"] = rayon
		return r
	# Rayon nul, virage de 90° sur bâbord : à 500 m du point, Sailing écart nul ; à 50 m (ligne de barre passée),
	# Turning, écart à la branche (pas la distance au point).
	var route: Dictionary = faire.call([point(46.0, -6.0), point(46.0, est.call(2000.0)), point(nord.call(2000.0),
			est.call(2000.0))], 0.0)
	var geo := geometrie(route, 100.0)
	var r := suivre(route, geo, suivi_neuf(), 46.0, est.call(1500.0), 5.0, PI * 0.5, 0.0)
	assert(r["etat"] == "Sailing" and absf(float(r["xtd"])) < 0.05, "rayon nul, avant la ligne de barre")
	r = suivre(route, geo, r, 46.0, est.call(1950.0), 5.0, PI * 0.5, 0.0)
	assert(r["etat"] == "Turning" and absf(float(r["xtd"])) < 0.05, "rayon nul, après la ligne de barre")
	# Points alignés : écart de la branche (10 m au Nord : bâbord).
	route = faire.call([point(46.0, -6.0), point(46.0, est.call(2000.0)), point(46.0, est.call(4000.0))], MILLE)
	geo = geometrie(route, 100.0)
	r = suivre(route, geo, suivi_neuf(), nord.call(10.0), est.call(1950.0), 5.0, PI * 0.5, 0.0)
	assert(r["etat"] == "Turning" and absf(float(r["xtd"]) + 10.0) < 0.05, "points alignés")
	# 90° sur bâbord, R = 100 m, navire sur la route entre la ligne de barre et T1 : écart nul (et non 120 m).
	route = faire.call([point(46.0, -6.0), point(46.0, est.call(2000.0)), point(nord.call(2000.0), est.call(2000.0))],
			100.0)
	geo = geometrie(route, 100.0)
	r = suivre(route, geo, suivi_neuf(), 46.0, est.call(1850.0), 5.0, PI * 0.5, 0.0)
	assert(r["etat"] == "Turning" and absf(float(r["xtd"])) < 0.05, "entre ligne de barre et T1")
	# Continuité des restes de part et d'autre de la ligne de barre (à 1 800 m : WOL = 2 000 − 100 − 100), SOG égale à
	# la vitesse prévue.
	var sog := VITESSE_DEFAUT
	var avant := suivre(route, geo, suivi_neuf(), 46.0, est.call(1799.5), sog, PI * 0.5, 0.0)
	var apres := suivre(route, geo, avant, 46.0, est.call(1800.5), sog, PI * 0.5, 0.0)
	assert(avant["etat"] != "Turning" and apres["etat"] == "Turning", "passage à la ligne de barre")
	assert(absf(float(avant["reste"]) - float(apres["reste"]) - 1.0) < 0.05, "distance restante continue")
	assert(absf(float(avant["duree_reste"]) - float(apres["duree_reste"]) - 1.0 / sog) < 0.02, "temps restant continu")
	# Sur l'arc (120° sur tribord, R = 500 m) : écart nul, reste qui décroît de l'arc parcouru ; non suivi : sortie.
	var r2 := deg_to_rad(210.0)                                   # 090 puis 210 : 120° sur tribord
	route = faire.call([point(46.0, -6.0), point(46.0, est.call(2000.0)), point(nord.call(2000.0 * cos(r2)),
			est.call(2000.0 + 2000.0 * sin(r2)))], 500.0)
	geo = geometrie(route, 100.0)
	var v: Dictionary = geo["virages"][1]
	assert(is_equal_approx(rad_to_deg(float(v["delta"])), 120.0) or absf(rad_to_deg(float(v["delta"])) - 120.0) < 0.1,
			"virage de 120°")
	var etat := suivi_neuf()
	etat["branche"] = 1
	etat["virage"] = true
	var restes := []
	for f: float in [0.25, 0.5, 0.75]:
		var ll := depuis_local(local(v["t1"][0], v["t1"][1], v["centre"][0], v["centre"][1]).rotated(-f * deg_to_rad(120.0)),
				v["centre"][0], v["centre"][1])
		r = suivre(route, geo, etat, ll[0], ll[1], 5.0, NAN, 0.0)
		assert(r["etat"] == "Turning" and absf(float(r["xtd"])) < 0.5, "sur l'arc")
		restes.append(float(r["reste"]))
	var quart := 500.0 * deg_to_rad(120.0) * 0.25
	assert(absf(restes[0] - restes[1] - quart) < 1.0 and absf(restes[1] - restes[2] - quart) < 1.0, "reste le long de l'arc")
	r = suivre(route, geo, etat, 46.0, est.call(2500.0), 5.0, PI * 0.5, 0.0)
	assert(r["etat"] != "Turning", "virage de 120° non suivi : Turning quitté")
	# Virage serré de 150° (R = 150 m) : juste après la ligne de barre, Turning (ni Idle ni fini à l'entrée).
	var r3 := deg_to_rad(240.0)
	route = faire.call([point(46.0, -6.0), point(46.0, est.call(2000.0)), point(nord.call(2000.0 * cos(r3)),
			est.call(2000.0 + 2000.0 * sin(r3)))], 150.0)
	geo = geometrie(route, 100.0)
	var lt := float(geo["virages"][1]["lt"])
	r = suivre(route, geo, suivi_neuf(), 46.0, est.call(2000.0 - lt - 100.0 + 1.0), 5.0, PI * 0.5, 0.0)
	assert(r["etat"] == "Turning", "virage serré : Turning dès la ligne de barre")
	r = suivre(route, geo, r, 46.0, est.call(2000.0 - lt), 5.0, PI * 0.5, 0.0)
	assert(r["etat"] == "Turning" and absf(float(r["xtd"])) < 0.05, "virage serré : à T1, toujours Turning")
	# Branches courtes et grands rayons (essai d'ETDEL, 15/11/2026 : 7 points, branches de 0,5 à 1,5 km, rayon 1 NM) : erreur de
	# validation, et chaque virage tracé tient dans ses branches sans chevaucher son voisin (ligne de barre comprise).
	var zigzag: Array = [[0.0, 0.0], [800.0, 300.0], [1300.0, -400.0], [-200.0, -250.0], [-600.0, -1200.0], [-900.0, -700.0],
			[-1300.0, -1500.0]]
	var pts: Array = []
	for q: Array in zigzag:
		pts.append(point(nord.call(q[1]), est.call(q[0])))
	route = faire.call(pts, MILLE)
	geo = geometrie(route, 100.0)
	assert(not (geo["erreurs"] as PackedStringArray).is_empty(), "rayons trop grands : route en erreur")
	for k in pts.size() - 1:
		var depart := float(geo["virages"][k]["lt"]) if (geo["virages"] as Dictionary).has(k) else 0.0
		var arrivee := float(geo["virages"][k + 1]["lt"]) + 100.0 if (geo["virages"] as Dictionary).has(k + 1) else 0.0
		assert(depart + arrivee <= float(geo["branches"][k]["dist"]) + 0.02, "virages dans leur branche %d" % k)
	for k: int in geo["virages"]:
		var vk: Dictionary = geo["virages"][k]
		assert(float(vk["rayon"]) <= MILLE + 1e-6 and is_equal_approx(float(vk["lt"]),
				float(vk["rayon"]) * tan(absf(float(vk["delta"])) * 0.5)), "rayon tracé cohérent %d" % k)
	# Un seul virage trop grand (branche de 600 m, ligne de barre 100 m, tangentes 1 000 et 100 m, virages de 90°) : lui
	# seul est signalé et réduit ; son maximum annoncé, saisi, fait sortir la route d'erreur.
	route = faire.call([point(nord.call(-3000.0), -6.0), point(46.0, -6.0), point(46.0, est.call(600.0)),
			point(nord.call(-3000.0), est.call(600.0))], 100.0)
	route["points"][1]["rayon"] = 1000.0
	geo = geometrie(route, 100.0)
	var annonces := Array(geo["erreurs"]).filter(func(m: String) -> bool: return m.begins_with("Turn at"))
	assert(annonces.size() == 1 and str(annonces[0]).begins_with("Turn at WPT2"), "seul le virage trop grand signalé")
	assert(is_equal_approx(float(geo["virages"][2]["rayon"]), 100.0), "virage voisin non réduit")
	route["points"][1]["rayon"] = str(annonces[0]).get_slice("max ", 1).to_float() * MILLE
	assert((geometrie(route, 100.0)["erreurs"] as PackedStringArray).is_empty(), "maximum annoncé saisi : sans erreur")
	# Branche plus courte que la ligne de barre (60 m, avance 100 m) : ligne de barre tracée dans la branche.
	route = faire.call([point(46.0, -6.0), point(46.0, est.call(60.0)), point(nord.call(2000.0), est.call(60.0))], 50.0)
	geo = geometrie(route, 100.0)
	var v1: Dictionary = geo["virages"][1]
	assert(not (geo["erreurs"] as PackedStringArray).is_empty() and local(v1["wol"][0], v1["wol"][1], 46.0,
			est.call(60.0)).length() <= 60.0 + 0.01, "ligne de barre dans une branche courte")
