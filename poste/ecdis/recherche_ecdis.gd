# ETDEL © 2026 — Phileas ECDIS : schémas de recherche IAMSAR (Expanding Square, Sector Search, Parallel Track)
#
# Choix d'ETDEL (15/11/2026, remarque 18 du troisième essai) : schémas de recherche IAMSAR, ouverts depuis la fenêtre Man
# Overboard (bouton Search Pattern). Le VisionMaster les a en option (Supplementary Features 65900014, notice non
# disponible) : on en reprend l'esprit sans l'inventer, le schéma est une route comme une autre (enregistrée sous un nom
# daté, surveillée par Monitor Route, rouverte par Edit Route, listée par Select Route).
# Source de la géométrie : OMI/OACI, IAMSAR Manual, vol. III « Mobile Facilities », section 3 « On-scene co-ordination »,
# schémas de recherche (search patterns) et leurs figures. ESTIME : aucune source téléchargée (consigne de la tâche), le
# manuel est cité de mémoire ; édition, numéros de paragraphe et libellé cité non vérifiés sur un exemplaire.
# - Expanding Square (SS) : départ au datum ; « the length of the first two legs is equal to the track spacing (S), and
#   every succeeding two legs are increased by another track space » : S, S, 2S, 2S, 3S, 3S… ; virages de 90°.
# - Sector Search (VS) : départ au datum ; branches de longueur égale au rayon de recherche, virages de 120°
#   (normalement sur tribord) : trois triangles équilatéraux, neuf branches, la route repasse par le datum. Une seconde
#   recherche tournée de 30° se fait en reprenant le schéma avec la première route + 30°.
# - Parallel Track (PS) : départ (CSP) à une demi-distance S à l'intérieur du coin de la zone, sur ses deux côtés ; traces
#   parallèles au grand côté, espacées de S : longueur de trace = longueur de zone − S, nombre de traces = largeur / S.
# Le point de départ est le point MOB du moment (fixé à la création : la dérive n'est pas suivie ensuite), ou un point
# choisi sur la carte. Aucune physique : géométrie plane locale (Mercator à l'échelle vraie au point de départ).
extends RefCounted

const Route := preload("res://poste/ecdis/route_ecdis.gd")
const Geo := preload("res://socle/geo.gd")
const Repere := preload("res://socle/repere.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")
const Historique := preload("res://poste/ecdis/historique_ecdis.gd")

const MILLE := 1852.0
const SCHEMAS := [["SS", "Expanding Square (SS)"], ["VS", "Sector Search (VS)"], ["PS", "Parallel Track (PS)"]]
const BRANCHES_VS := 9                          # trois triangles (IAMSAR vol. III)
## Défauts (ESTIME) : S = 0,5 NM, table IAMSAR vol. III des espacements recommandés aux navires de commerce, personne à
## l'eau par visibilité de 5 NM (de mémoire) ; rayon VS 2 NM, bas de la fourchette 2 à 5 NM du manuel (de mémoire) ;
## 12 branches en SS (carré d'environ 6 S de côté) ; zone PS de 2 × 4 NM ; première route 000° ; virages sur tribord.
const S_DEFAUT := 0.5
const RAYON_DEFAUT := 2.0
const BRANCHES_DEFAUT := 12
const LARGEUR_DEFAUT := 2.0
const LONGUEUR_DEFAUT := 4.0

var e                                           # écran ECDIS (ecran_ecdis.gd), non typé : pas de préchargement circulaire
var schema := "SS"
var route_initiale := 0.0                       # degrés vrais
var tribord := true
var espacement := S_DEFAUT                      # NM
var rayon := RAYON_DEFAUT                       # NM
var branches := BRANCHES_DEFAUT
var largeur := LARGEUR_DEFAUT                   # NM
var longueur := LONGUEUR_DEFAUT                 # NM
var depart := Vector2(NAN, NAN)                 # point de départ (n, e du plan)
var _choisir := false                           # Select On Chart en cours
var _f: PanelContainer
var _ui := {}


## Points du schéma (x Est, y Nord, m), depuis le point de départ (0, 0) ; `route` rad vraie ; distances en m.
static func points(genre: String, route: float, a_tribord: bool, s: float, r: float, n: int, l_zone: float,
		lg_zone: float) -> PackedVector2Array:
	var cote := 1.0 if a_tribord else -1.0
	var p := Vector2.ZERO
	var sortie := PackedVector2Array([p])
	match genre:
		"SS":                                       # IAMSAR vol. III, section 3, Expanding Square (de mémoire, ESTIME)
			var cap := route
			for k in n:
				p += Route.direction(cap) * s * (floorf(k * 0.5) + 1.0)
				sortie.append(p)
				cap += cote * PI * 0.5
		"VS":                                       # IAMSAR vol. III, section 3, Sector Search (de mémoire, ESTIME)
			var cap := route
			for k in BRANCHES_VS:
				p += Route.direction(cap) * r
				sortie.append(p)
				if k % 3 != 2:
					cap += cote * TAU / 3.0                # la troisième branche revient au datum et le traverse sans virer
		"PS":                                       # IAMSAR vol. III, section 3, Parallel Track (de mémoire, ESTIME)
			var traces := traces_ps(s, l_zone)
			var lt := maxf(lg_zone, 2.0 * s) - s          # zone d'au moins 2 S de long : traces d'au moins S
			var cap := route
			for k in traces:
				p += Route.direction(cap) * lt
				sortie.append(p)
				if k < traces - 1:
					p += Route.direction(route + cote * PI * 0.5) * s
					sortie.append(p)
				cap += PI
	return sortie


## Nombre de traces PS : largeur / S, une au moins.
static func traces_ps(s: float, l_zone: float) -> int:
	return maxi(1, floori(l_zone / s + 1e-9))


## Zone balayée PS (x Est, y Nord, m) : ses quatre coins, le départ étant à S/2 de ses deux côtés ; largeur = traces × S,
## longueur d'au moins 2 S (celle que parcourent les traces, plus S/2 à chaque bout).
static func zone_ps(route: float, a_tribord: bool, s: float, l_zone: float, lg_zone: float) -> PackedVector2Array:
	var u := Route.direction(route)
	var v := Route.direction(route + (1.0 if a_tribord else -1.0) * PI * 0.5)
	var coin := -(u + v) * s * 0.5
	var l := traces_ps(s, l_zone) * s
	var lg := maxf(lg_zone, 2.0 * s)
	return PackedVector2Array([coin, coin + u * lg, coin + u * lg + v * l, coin + v * l, coin])


## Contrôle par assertions (version de débogage) : longueurs SS, retour au datum en VS, traces PS.
static func controler() -> void:
	var s := 1000.0
	var ss := points("SS", 0.0, true, s, 0.0, 6, 0.0, 0.0)
	var attendues := [1.0, 1.0, 2.0, 2.0, 3.0, 3.0]
	for k in 6:
		assert(is_equal_approx(ss[k].distance_to(ss[k + 1]), attendues[k] * s), "SS : branche %d" % k)
	assert(ss[1].is_equal_approx(Vector2(0.0, s)) and ss[2].is_equal_approx(Vector2(s, s)), "SS : nord puis virage sur tribord")
	var vs := points("VS", 0.0, true, 0.0, s, 0, 0.0, 0.0)
	assert(vs.size() == BRANCHES_VS + 1, "VS : neuf branches")
	for k in BRANCHES_VS:
		assert(is_equal_approx(vs[k].distance_to(vs[k + 1]), s), "VS : branche %d égale au rayon" % k)
	for k in [3, 6, 9]:
		assert(vs[k].length() < 1e-6, "VS : passage au datum %d" % k)
	var ps := points("PS", PI * 0.5, false, s, 0.0, 0, 4.0 * s, 6.0 * s)
	assert(ps.size() == 8, "PS : quatre traces et trois traversées")
	assert(ps[1].is_equal_approx(Vector2(5.0 * s, 0.0)) and ps[2].is_equal_approx(Vector2(5.0 * s, s)), "PS : à l'Est puis à bâbord")
	assert(ps[7].is_equal_approx(Vector2(0.0, 3.0 * s)), "PS : dernière trace à 3 S")


# --- Fenêtre ------------------------------------------------------------------------------------------------------------

func construire() -> void:
	var f: Array = e._creer_fenetre("Search Pattern", Vector2.ZERO)
	_f = f[0]
	var r = e._routes
	var corps: VBoxContainer = f[2]
	var choix := OptionButton.new()
	choix.focus_mode = Control.FOCUS_NONE
	choix.get_popup().theme = e._theme_popups
	for s: Array in SCHEMAS:
		choix.add_item(s[1])
	choix.item_selected.connect(func(i: int) -> void:
		schema = SCHEMAS[i][0]
		_maj())
	corps.add_child(choix)
	r._etiquette(corps, "Commence Search Point")
	var g := GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	for cle: String in ["LAT", "LON"]:
		r._etiquette(g, cle).custom_minimum_size = Vector2(110.0, 0.0)
		_ui[cle] = r._champ(g, 130.0)
	var h: HBoxContainer = r._rangee(corps)
	r._bouton(h, "MOB Position", func() -> void:
		depart = _point_mob()
		_maj())
	_ui["choisir"] = r._bouton(h, "Select On Chart", func() -> void:
		_choisir = not _choisir
		_maj())
	g = GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	_ligne(g, "route", "First Course", r._nombre(g, 0.0, 359.0, 1.0, func(v: float) -> void:
		route_initiale = v
		_maj(), "°"), route_initiale)
	var virage := OptionButton.new()
	virage.focus_mode = Control.FOCUS_NONE
	virage.get_popup().theme = e._theme_popups
	virage.add_item("Starboard")
	virage.add_item("Port")
	virage.item_selected.connect(func(i: int) -> void:
		tribord = i == 0
		_maj())
	_ligne(g, "virage", "Turns", virage, NAN)
	_ligne(g, "s", "Track Spacing (S)", r._nombre(g, 0.1, 10.0, 0.1, func(v: float) -> void:
		espacement = v
		_maj(), "NM"), espacement)
	_ligne(g, "rayon", "Radius", r._nombre(g, 0.5, 20.0, 0.1, func(v: float) -> void:
		rayon = v
		_maj(), "NM"), rayon)
	_ligne(g, "branches", "Legs", r._nombre(g, 2.0, 40.0, 1.0, func(v: float) -> void:
		branches = int(v)
		_maj()), branches)
	_ligne(g, "largeur", "Area Width", r._nombre(g, 0.1, 20.0, 0.1, func(v: float) -> void:
		largeur = v
		_maj(), "NM"), largeur)
	_ligne(g, "longueur", "Area Length", r._nombre(g, 0.2, 40.0, 0.1, func(v: float) -> void:
		longueur = v
		_maj(), "NM"), longueur)
	_ui["resume"] = r._etiquette(corps, "")
	_ui["surveiller"] = r._bouton(corps, "Monitor Route", _surveiller)


## Ligne « libellé, champ » de la grille (le champ vient d'y être ajouté : le libellé est placé avant lui).
func _ligne(g: GridContainer, cle: String, libelle: String, champ: Control, valeur: float) -> void:
	if champ.get_parent() == null:
		g.add_child(champ)
	var l: Label = e._routes._etiquette(g, libelle)
	g.move_child(l, champ.get_index())
	if champ is ChampBoule and is_finite(valeur):
		(champ as ChampBoule).set_value_no_signal(valeur)
	_ui[cle] = [l, champ]


func ouvrir() -> void:
	if not is_finite(depart.x):
		depart = _point_mob()
	if not _f.has_meta("placee"):
		_f.set_meta("placee", true)
		_f.position = Vector2(e._l_panneau + 320.0, e.H_HAUT + 60.0)
	_f.visible = true
	_maj()


func fermee() -> void:
	_choisir = false


## Point MOB du moment (dérive comprise), à défaut le navire (O).
func _point_mob() -> Vector2:
	var h = e._historique
	if h.mob_actif():
		return h.position_mob(float(e._heure_etat))
	return Vector2(e._pose.n, e._pose.e) if e._pose != null else Vector2(NAN, NAN)


func _maj() -> void:
	if _f == null or not _f.visible:
		return
	var montres: Array = {"SS": ["s", "branches"], "VS": ["rayon"], "PS": ["s", "largeur", "longueur"]}[schema]
	for cle: String in ["s", "rayon", "branches", "largeur", "longueur"]:
		for c: Control in _ui[cle]:
			c.visible = cle in montres
	var ll := _lat_lon(depart)
	(_ui["LAT"] as Label).text = e._latitude(ll[0])
	(_ui["LON"] as Label).text = e._longitude(ll[1])
	(_ui["choisir"] as Button).text = "Cancel" if _choisir else "Select On Chart"
	# PS (IAMSAR : traces parallèles au grand côté ; départ à S/2 dans le coin) : zone d'au moins S de large et 2 S de long.
	longueur = maxf(longueur, 2.0 * espacement)
	largeur = maxf(largeur, espacement)
	(_ui["longueur"][1] as ChampBoule).set_value_no_signal(longueur)
	(_ui["largeur"][1] as ChampBoule).set_value_no_signal(largeur)
	var pts := _points()
	var total := 0.0
	for k in pts.size() - 1:
		total += pts[k].distance_to(pts[k + 1])
	(_ui["resume"] as Label).text = "%d legs, %.1f NM" % [pts.size() - 1, total / MILLE] if pts.size() > 1 else ""
	if schema == "PS" and largeur > longueur:
		(_ui["resume"] as Label).text += "
Width > Length: tracks not along the long side"
	(_ui["surveiller"] as Button).disabled = not is_finite(depart.x) or e._zone == null
	_f.reset_size()
	e._dessus.queue_redraw()


func _lat_lon(p: Vector2) -> PackedFloat64Array:
	if not is_finite(p.x) or e._zone == null:
		return PackedFloat64Array([NAN, NAN])
	return Geo.wgs84_depuis_plan_f64(p.x, p.y, e._zone.centre_lat, e._zone.centre_lon)


func _points() -> PackedVector2Array:
	return points(schema, deg_to_rad(route_initiale), tribord, espacement * MILLE, rayon * MILLE, branches,
			largeur * MILLE, longueur * MILLE)


## Clic sur la carte : Select On Chart, fenêtre ouverte.
func appuyer(p: Vector2) -> bool:
	if not _choisir or _f == null or not _f.visible:
		return false
	depart = Repere.plan_depuis_carte(e.vue_ecran().affine_inverse() * p)
	_choisir = false
	_maj()
	return true


## Schéma enregistré comme route (nom daté, virages au point : rayon nul, ESTIME ; vitesse et limites XTD par défaut des
## routes) puis chargé dans Monitor Route.
func _surveiller() -> void:
	var ll := _lat_lon(depart)
	if not is_finite(ll[0]):
		return
	var route := Route.nouvelle()
	route["nom"] = "SAR %s %s" % [schema, _horodatage()]
	route["description"] = "IAMSAR %s, %s" % [SCHEMAS[SCHEMAS.find_custom(func(s: Array) -> bool: return s[0] == schema)][1],
			_resume_reglages()]
	for q in _points():
		var p := Route.depuis_local(q, ll[0], ll[1])
		route["points"].append(Route.point(p[0], p[1], {"rayon": 0.0}))
	var chemin := Route.chemin(route["nom"])
	var erreur := Route.enregistrer(route, chemin)
	if erreur != OK:
		e._routes._informer("Route not saved (error %d)." % erreur)
		return
	print("PHILEAS ECDIS SAR %s : route %s, %d points" % [schema, route["nom"], (route["points"] as Array).size()])
	e._routes.surveiller_route(chemin)


func _resume_reglages() -> String:
	match schema:
		"VS":
			return "radius %.1f NM, first course %03d°" % [rayon, int(route_initiale)]
		"PS":
			return "S %.1f NM, area %.1f x %.1f NM, first course %03d°" % [espacement, largeur, longueur, int(route_initiale)]
	return "S %.1f NM, %d legs, first course %03d°" % [espacement, branches, int(route_initiale)]


## « 15 Nov 102345 » : heure UTC du GPS de l'ECDIS, à défaut l'horloge du poste (nom de fichier valide, sans « : »).
func _horodatage() -> String:
	var utc: float = e._routes._utc()
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc))) if is_finite(utc) else Time.get_datetime_dict_from_system(true)
	return "%02d %s %02d%02d%02d" % [t["day"], e.MOIS[int(t["month"]) - 1], t["hour"], t["minute"], t["second"]]


## Schéma sur la carte tant que la fenêtre est ouverte : branches en tirets de la couleur d'une route en préparation,
## points, zone PS en pointillés.
func dessiner(cv: CanvasItem, vue: Transform2D) -> void:
	if _f == null or not _f.visible or not is_finite(depart.x) or e._zone == null:
		return
	var ll := _lat_lon(depart)
	var teinte: Color = e._routes.APLRT[e.palette]
	var ecran := func(q: Vector2) -> Vector2:
		var p := Route.depuis_local(q, ll[0], ll[1])
		return vue * e._routes._carte(p[0], p[1])
	var pts := PackedVector2Array()
	for q in _points():
		pts.append(ecran.call(q))
	cv.draw_multiline(Historique.tirets(pts, 10.0, 5.0), teinte, 2.0, true)
	for p in pts:
		cv.draw_arc(p, 4.0, 0.0, TAU, 16, teinte, 1.5, true)
	if schema == "PS":
		var coins := PackedVector2Array()
		for q in zone_ps(deg_to_rad(route_initiale), tribord, espacement * MILLE, largeur * MILLE, longueur * MILLE):
			coins.append(ecran.call(q))
		cv.draw_multiline(Historique.tirets(coins, 3.0, 4.0), teinte, 1.0, true)
