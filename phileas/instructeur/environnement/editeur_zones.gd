# ETDEL © 2026 — poste instructeur (J12, 0.22.0) : zones d'environnement de l'instructeur, copie de travail et dessin
#
# Souhait d'ETDEL (26/10/2026) : l'instructeur dessine sur sa carte des zones où le vent, le courant, la visibilité ou
# les rafales diffèrent de ceux de l'exercice. Le serveur les applique (rampe de 60 s, bordure de raccord) ; ce script
# ne tient que la copie de travail du poste et fabrique le message zones, le jeu complet (PROTOCOLE_RESEAU.md § 5,
# zones) : chaque zone sous sa forme canonique {nom, points [[lat, lon]…] (WGS84, degrés), vent, courant ({vitesse m/s,
# direction rad} ou null ; vent d'où il vient, courant vers où il porte), visibilite (m ou null), rafales (facteur ou
# null), bordure (m)}.
# Dessin : sommets posés dans le plan de calcul (n, e) et convertis en WGS84 par socle/geo.gd (transverse de Mercator
# de la zone, centre lat0, lon0), arrondis au millionième de degré (0,1 m). Une zone a de 3 à ZONE_POINTS_MAX
# sommets ; un sommet se déplace, s'insère au milieu d'un côté, se retire (pas sous 3).
# Copie de travail : remplacée par les zones publiées (salle.preparation.zones en préparation, champs.zones en
# exercice, accuse.zones après un envoi) tant que l'instructeur n'a rien changé depuis son dernier envoi (modifiee).
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Geo := preload("res://socle/geo.gd")
const Unites := preload("res://socle/unites.gd")

const DECIMALES_DEGRES := 6
## Réglages d'une zone nouvelle (choix d'affichage) : brume d'un demi-mille, bordure par défaut du protocole.
const VISIBILITE_NOUVELLE := 926.0      # m (0,5 mille)

var zones: Array[Dictionary] = []
var choisie := -1                       # rang de la zone choisie (−1 : aucune)
var modifiee := false                   # changée ici depuis le dernier envoi ou la dernière reprise
## Dessin en cours : sommets (n, e) dans des Vector2 (x = n, y = e) ; vide : pas de dessin.
var dessin := PackedVector2Array()
var dessin_actif := false
## Centre de la zone (origine du plan de calcul, degrés).
var lat0 := 0.0
var lon0 := 0.0


## Remplace la copie de travail par les zones publiées, sauf si l'instructeur les a changées (modifiee) et que
## `forcer` est faux ; rend vrai si la copie a changé.
func reprendre(publiees: Array, forcer := false) -> bool:
	if modifiee and not forcer:
		return false
	var nouvelles: Array[Dictionary] = []
	for zone: Variant in publiees:
		if zone is Dictionary:
			nouvelles.append((zone as Dictionary).duplicate(true))
	var change := var_to_str(nouvelles) != var_to_str(zones)
	var nom_choisi := nom_zone(choisie)
	zones = nouvelles
	choisie = -1
	for k in zones.size():
		if str(zones[k]["nom"]) == nom_choisi:
			choisie = k
	modifiee = false
	return change


## Nom de la zone de rang `rang` ("" hors de la liste).
func nom_zone(rang: int) -> String:
	return str(zones[rang]["nom"]) if rang >= 0 and rang < zones.size() else ""


## Premier nom libre « Zone k ».
func nom_libre() -> String:
	var k := 1
	while _rang_du_nom("Zone %d" % k) >= 0:
		k += 1
	return "Zone %d" % k


func _rang_du_nom(nom: String) -> int:
	for k in zones.size():
		if str(zones[k]["nom"]) == nom:
			return k
	return -1


# --- Dessin -------------------------------------------------------------------------------------------------

## Commence le dessin d'une zone nouvelle (rien si la liste est pleine).
func commencer_dessin() -> bool:
	if zones.size() >= Protocole.ZONES_MAX:
		return false
	dessin = PackedVector2Array()
	dessin_actif = true
	return true


func annuler_dessin() -> void:
	dessin = PackedVector2Array()
	dessin_actif = false


## Pose un sommet (n, e) du dessin ; rend vrai si le polygone est fermé par ce clic (clic sur le premier sommet, à
## moins de `tolerance` m, avec au moins 3 sommets posés) ou s'il atteint ZONE_POINTS_MAX sommets.
func poser_sommet(n: float, e: float, tolerance := 0.0) -> bool:
	if not dessin_actif:
		return false
	var point := Vector2(n, e)
	if dessin.size() >= 3 and point.distance_to(dessin[0]) <= tolerance:
		return fermer_dessin()
	dessin.append(point)
	if dessin.size() >= Protocole.ZONE_POINTS_MAX:
		return fermer_dessin()
	return false


## Ferme le dessin : la zone nouvelle (réglages de départ : brume VISIBILITE_NOUVELLE, bordure par défaut) est
## ajoutée et choisie ; rend vrai si elle l'est (au moins 3 sommets, polygone simple).
func fermer_dessin() -> bool:
	if not dessin_actif or dessin.size() < 3 or not polygone_simple(dessin):
		return false
	var zone := {"nom": nom_libre(), "points": _points_wgs84(dessin), "vent": null, "courant": null,
			"visibilite": VISIBILITE_NOUVELLE, "rafales": null, "bordure": Protocole.BORDURE_ZONE_DEFAUT}
	zones.append(zone)
	choisie = zones.size() - 1
	annuler_dessin()
	modifiee = true
	return true


# --- Édition ------------------------------------------------------------------------------------------------

## Sommets (n, e) de la zone de rang `rang` dans le plan de calcul.
func sommets_plan(rang: int) -> PackedVector2Array:
	var resultat := PackedVector2Array()
	if rang < 0 or rang >= zones.size():
		return resultat
	for point: Variant in zones[rang]["points"]:
		var plan := Geo.plan_depuis_wgs84_f64(float(point[0]), float(point[1]), lat0, lon0)
		resultat.append(Vector2(plan[0], plan[1]))
	return resultat


## Déplace le sommet k de la zone choisie au point (n, e) ; refusé s'il rend le polygone non simple.
func deplacer_sommet(k: int, n: float, e: float) -> bool:
	var sommets := sommets_plan(choisie)
	if k < 0 or k >= sommets.size():
		return false
	sommets[k] = Vector2(n, e)
	if not polygone_simple(sommets):
		return false
	zones[choisie]["points"][k] = _point_wgs84(Vector2(n, e))
	modifiee = true
	return true


## Insère un sommet au point (n, e) après le sommet k de la zone choisie (au plus ZONE_POINTS_MAX).
func inserer_sommet(k: int, n: float, e: float) -> bool:
	var sommets := sommets_plan(choisie)
	if k < 0 or k >= sommets.size() or sommets.size() >= Protocole.ZONE_POINTS_MAX:
		return false
	sommets.insert(k + 1, Vector2(n, e))
	if not polygone_simple(sommets):
		return false
	(zones[choisie]["points"] as Array).insert(k + 1, _point_wgs84(Vector2(n, e)))
	modifiee = true
	return true


## Retire le sommet k de la zone choisie (jamais sous 3 sommets).
func retirer_sommet(k: int) -> bool:
	var points: Array = zones[choisie]["points"] if choisie >= 0 and choisie < zones.size() else []
	if k < 0 or k >= points.size() or points.size() <= 3:
		return false
	points.remove_at(k)
	modifiee = true
	return true


## Retire la zone de rang `rang`.
func supprimer_zone(rang: int) -> bool:
	if rang < 0 or rang >= zones.size():
		return false
	zones.remove_at(rang)
	choisie = mini(choisie, zones.size() - 1) if choisie != rang else -1
	modifiee = true
	return true


## Renomme la zone choisie (nom non vide et libre) ; rend vrai s'il est pris.
func renommer(nom: String) -> bool:
	nom = nom.strip_edges()
	if choisie < 0 or nom.is_empty() or (_rang_du_nom(nom) >= 0 and _rang_du_nom(nom) != choisie):
		return false
	if str(zones[choisie]["nom"]) != nom:
		zones[choisie]["nom"] = nom
		modifiee = true
	return true


## Règle un champ de la zone choisie : « vent » ou « courant » (vecteur {vitesse, direction} ou null), « visibilite »
## (m ou null), « rafales » (facteur ou null), « bordure » (m) ; une zone garde au moins un réglage (refus sinon).
func regler(cle: String, valeur: Variant) -> bool:
	if choisie < 0 or choisie >= zones.size():
		return false
	var zone := zones[choisie]
	var avant: Variant = zone.get(cle)
	zone[cle] = valeur
	if zone["vent"] == null and zone["courant"] == null and zone["visibilite"] == null and zone["rafales"] == null:
		zone[cle] = avant
		return false
	if var_to_str(avant) != var_to_str(valeur):
		modifiee = true
	return true


## Jeu complet des zones pour le message zones (copie).
func message() -> Array:
	var liste := []
	for zone in zones:
		liste.append(zone.duplicate(true))
	return liste


## Rang de la zone qui contient le point (n, e), la dernière dessinée d'abord ; −1 : aucune.
func zone_au_point(n: float, e: float) -> int:
	for k in range(zones.size() - 1, -1, -1):
		if Geometry2D.is_point_in_polygon(Vector2(n, e), sommets_plan(k)):
			return k
	return -1


## Résumé d'une zone : « vis. 0,2 M · vent 30 nd du 260° · rafales ×1,40 · bordure 1,00 M ».
static func resume(zone: Dictionary) -> String:
	var parties := PackedStringArray()
	if zone.get("visibilite") != null:
		parties.append("vis. %s M" % Unites.nombre(float(zone["visibilite"]) / Unites.METRES_PAR_MILLE,
				2 if float(zone["visibilite"]) < Unites.METRES_PAR_MILLE else 1))
	if zone.get("vent") != null:
		parties.append("vent %s nd du %03d°" % [Unites.nombre(Unites.noeuds(float(zone["vent"]["vitesse"])), 0),
				posmod(roundi(rad_to_deg(float(zone["vent"]["direction"]))), 360)])
	if zone.get("courant") != null:
		parties.append("courant %s nd vers %03d°" % [Unites.nombre(Unites.noeuds(float(zone["courant"]["vitesse"])), 1),
				posmod(roundi(rad_to_deg(float(zone["courant"]["direction"]))), 360)])
	if zone.get("rafales") != null:
		parties.append("rafales ×%s" % Unites.nombre(float(zone["rafales"]), 2))
	parties.append("bordure %s M" % Unites.nombre(float(zone.get("bordure", 0.0)) / Unites.METRES_PAR_MILLE, 2))
	return " · ".join(parties)


## Vrai si le polygone (au moins 3 sommets) n'a pas deux côtés non voisins qui se coupent.
static func polygone_simple(sommets: PackedVector2Array) -> bool:
	var nombre := sommets.size()
	if nombre < 3:
		return false
	for a in nombre:
		var a1 := sommets[a]
		var a2 := sommets[(a + 1) % nombre]
		if a1.distance_to(a2) < 1e-6:
			return false
		for b in range(a + 2, nombre):
			if a == 0 and b == nombre - 1:
				continue                      # côtés voisins par le premier sommet
			if Geometry2D.segment_intersects_segment(a1, a2, sommets[b], sommets[(b + 1) % nombre]) != null:
				return false
	return true


func _points_wgs84(sommets: PackedVector2Array) -> Array:
	var points := []
	for sommet in sommets:
		points.append(_point_wgs84(sommet))
	return points


func _point_wgs84(sommet: Vector2) -> Array:
	var wgs := Geo.wgs84_depuis_plan_f64(sommet.x, sommet.y, lat0, lon0)
	return [snappedf(wgs[0], pow(10.0, -DECIMALES_DEGRES)), snappedf(wgs[1], pow(10.0, -DECIMALES_DEGRES))]
