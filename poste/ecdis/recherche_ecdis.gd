# ETDEL © 2026 — Phileas ECDIS : Search and Rescue (schémas SAR, routes spécialisées pour patrouiller une zone)
#
# D'après Sperry Marine, VisionMaster FT ECDIS User Guide 65900012 rév. A, ch. 8 Routes, « Search and Rescue », 8-52 à 8-56
# (lue en ligne, texte seul, figures non vues ; décision d'ETDEL du 15/11/2026 : les schémas SAR suivent la notice) :
# - fenêtre Search and Rescue ouverte par Routes > Search and Rescue ; le dernier schéma choisi paraît sur la carte ;
# - bouton SAR au nom du schéma : un clic passe au suivant, clic droit : liste ; Parallel Line, Creeping Line, Expanding
#   Box, Sector Search ;
# - à l'ouverture : Heading = cap du navire, Speed = 10 kn, ETD = heure du moment, Start Position = position du navire ;
#   champs réglés à la boule (champ_boule_ecdis.gd) ;
# - Start Position : LAT/LON au clavier, Query (objet du Chart Query, cercle rouge, OK), Ownship (CCRP), From Chart (clic
#   sur la carte), Offset (distance et relèvement depuis le navire) ;
# - Length, Width, Separation, Sector Width (défauts du tableau 8-55) ; Port / Starboard ; Rhumb Line / Great Circle ;
#   Reset (défauts), Clear (schéma retiré de la carte, réglages gardés dans la fenêtre), Save (nom demandé : « When a SAR
#   pattern is saved the system creates a route », surveillée ou éditée ensuite comme les autres) ; No Errors / Errors
#   (jaune) comme Edit Route ; distance totale et durée.
# Géométrie : la notice ne la décrit que d'une phrase par schéma ; le tracé exact est ESTIME (voir points()). Aucune
# physique : géométrie plane locale (Mercator à l'échelle vraie au point de départ).
extends RefCounted

const Route := preload("res://poste/ecdis/route_ecdis.gd")
const Geo := preload("res://socle/geo.gd")
const Repere := preload("res://socle/repere.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")
const Historique := preload("res://poste/ecdis/historique_ecdis.gd")

const MILLE := 1852.0
const NOEUD := 1852.0 / 3600.0
const SCHEMAS := [["PL", "Parallel Line"], ["CL", "Creeping Line"], ["EB", "Expanding Box"], ["SS", "Sector Search"]]
## Paramètres montrés par schéma (notice 8-55 : Length, Width et Separation pour Creeping Line et Parallel Line ; Width
## et Separation pour Expanding Box ; Sector Width pour Sector Search).
const PARAMETRES := {"PL": ["longueur", "largeur", "separation"], "CL": ["longueur", "largeur", "separation"],
		"EB": ["largeur", "separation"], "SS": ["secteur"]}
## Défauts (notice 8-55, tableau lu en texte seul : l'appariement ligne par ligne Length 5 NM, Width 2 NM, Separation
## 1 NM, Sector Width 5 NM est ESTIME, l'ordre des lignes du texte suivant celui des paramètres) ; vitesse 10 kn (8-53).
const DEFAUTS := {"longueur": 5.0, "largeur": 2.0, "separation": 1.0, "secteur": 5.0}
const VITESSE_DEFAUT := 10.0
const BRANCHES_SECTEUR := 9                     # trois triangles équilatéraux (8-52)

var e                                           # écran ECDIS (ecran_ecdis.gd), non typé : pas de préchargement circulaire
var schema := "PL"
var cap := 0.0                                  # Heading, degrés vrais
var vitesse := VITESSE_DEFAUT                   # Speed, nœuds
var etd := NAN                                  # ETD, s Unix UTC
var depart := Vector2(NAN, NAN)                 # Start Position (n, e du plan)
var valeurs := DEFAUTS.duplicate()              # NM
var tribord := true                             # Orientation : Starboard
var affiche := true                             # Clear : schéma retiré de la carte
var _mode_depart := ""                          # « carte » (From Chart), « query » (clic attendu), « query_choix »
var _f: PanelContainer
var _f_offset: PanelContainer
var _ui := {}
var _liste: PopupMenu
var _validation_prevue := false


## Points du schéma (x Est, y Nord, m) depuis le point de départ (0, 0) ; `route` rad vraie ; distances en m. La notice
## (8-52) ne donne qu'une phrase par schéma ; le tracé ci-dessous en est une lecture (ESTIME) :
## - Parallel Line : branches de longueur L dans l'axe du cap, aller-retour, décalées de S vers le côté choisi, sur la
##   largeur W (W/S + 1 branches) ;
## - Creeping Line : branches de longueur W en travers du cap, aller-retour, avançant de S dans l'axe du cap sur la
##   longueur L (L/S + 1 branches) ;
## - Expanding Box (« concentric squares centred on the starting point; the size of the square increases every four
##   legs ») : carrés de demi-côté S/2, 3S/2, 5S/2… (pistes espacées de S, la plus proche du départ à S/2), le plus grand
##   d'au plus W de côté (rien sinon) ; première branche au Heading depuis le départ jusqu'au côté avant du premier carré,
##   quatre branches par carré, virages du côté choisi, passage au carré suivant par l'allongement de la quatrième branche
##   jusqu'au côté avant du carré suivant (ESTIME : la notice ne dit ni l'espacement, ni le premier côté, ni le passage) ;
## - Sector Search : trois triangles équilatéraux de côté égal à Sector Width, sommet commun au départ, virages de 120°
##   du côté choisi, la route repassant par le départ.
static func points(genre: String, route: float, a_tribord: bool, l: float, w: float, s: float, secteur: float) \
		-> PackedVector2Array:
	var u := Route.direction(route)
	var v := Route.direction(route + (1.0 if a_tribord else -1.0) * PI * 0.5)
	var p := Vector2.ZERO
	var sortie := PackedVector2Array([p])
	match genre:
		"PL", "CL":
			var axe := u if genre == "PL" else v
			var pas := v if genre == "PL" else u
			var n := floori((w if genre == "PL" else l) / s + 1e-9) + 1
			var longueur := l if genre == "PL" else w
			for k in n:
				p += axe * longueur * (1.0 if k % 2 == 0 else -1.0)
				sortie.append(p)
				if k < n - 1:
					p += pas * s
					sortie.append(p)
		"EB":
			var m := floori((w / s + 1.0) * 0.5 + 1e-9)      # côtés S, 3S, 5S… ≤ W
			for k in range(1, m + 1):
				var h := (k - 0.5) * s
				# Avant (vers le côté choisi), depuis l'axe ou depuis la piste du carré précédent : branche allongée.
				sortie.append(u * h + v * (0.0 if k == 1 else -(k - 1.5) * s))
				sortie.append(u * h + v * h)
				sortie.append(-u * h + v * h)
				sortie.append(-u * h - v * h)
			if m > 0:
				sortie.append(u * (m - 0.5) * s - v * (m - 0.5) * s)     # dernier carré fermé
		"SS":
			var c := route
			for k in BRANCHES_SECTEUR:
				p += Route.direction(c) * secteur
				sortie.append(p)
				if k % 3 != 2:
					c += (1.0 if a_tribord else -1.0) * TAU / 3.0      # la troisième branche revient au départ
	return sortie


## Contrôle par assertions (version de débogage).
static func controler() -> void:
	var m := 1000.0
	var pl := points("PL", 0.0, true, 5.0 * m, 2.0 * m, m, 0.0)
	assert(pl.size() == 6 and pl[1].is_equal_approx(Vector2(0.0, 5.0 * m)) and pl[2].is_equal_approx(Vector2(m, 5.0 * m))
			and pl[5].is_equal_approx(Vector2(2.0 * m, 5.0 * m)), "Parallel Line : trois branches vers tribord")
	var cl := points("CL", 0.0, false, 5.0 * m, 2.0 * m, m, 0.0)
	assert(cl.size() == 12 and cl[1].is_equal_approx(Vector2(-2.0 * m, 0.0)) and cl[2].is_equal_approx(Vector2(-2.0 * m, m)),
			"Creeping Line : six branches en travers, vers bâbord, avançant au nord")
	var eb := points("EB", 0.0, true, 0.0, 4.0 * m, m, 0.0)
	assert(eb.size() == 10 and eb[1].is_equal_approx(Vector2(0.0, 0.5 * m)) and eb[2].is_equal_approx(Vector2(0.5 * m, 0.5 * m))
			and eb[5].is_equal_approx(Vector2(-0.5 * m, 1.5 * m)) and eb[9].is_equal_approx(Vector2(-1.5 * m, 1.5 * m)),
			"Expanding Box : départ au nord, carrés de 1 et 3 centrés sur le départ, pistes à S")
	assert(points("EB", 0.0, true, 0.0, 0.5 * m, m, 0.0).size() == 1, "Expanding Box : rien au-delà de W")
	var ss := points("SS", 0.0, true, 0.0, 0.0, 0.0, m)
	assert(ss.size() == BRANCHES_SECTEUR + 1, "Sector Search : neuf branches")
	for k in BRANCHES_SECTEUR:
		assert(is_equal_approx(ss[k].distance_to(ss[k + 1]), m), "Sector Search : côté %d" % k)
	for k in [3, 6, 9]:
		assert(ss[k].length() < 1e-6, "Sector Search : passage au départ %d" % k)


# --- Fenêtre ------------------------------------------------------------------------------------------------------------

func construire() -> void:
	var f: Array = e._creer_fenetre("Search and Rescue", Vector2.ZERO)
	_f = f[0]
	var r = e._routes
	var corps: VBoxContainer = f[2]
	# Bouton SAR (8-53) : un clic passe au schéma suivant, clic droit : liste.
	var bouton: Button = r._bouton(corps, "", func() -> void:
		var i := _indice()
		_choisir(SCHEMAS[(i + 1) % SCHEMAS.size()][0]))
	bouton.gui_input.connect(func(ev: InputEvent) -> void:
		var b := ev as InputEventMouseButton
		if b != null and b.pressed and b.button_index == MOUSE_BUTTON_RIGHT:
			_liste.position = Vector2i(bouton.get_screen_transform() * Vector2(0.0, bouton.size.y))
			_liste.popup())
	_ui["sar"] = bouton
	_liste = e._liste(SCHEMAS.map(func(s: Array) -> String: return s[1]), func(i: int) -> void: _choisir(SCHEMAS[i][0]))
	var g := GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	_ui["cap"] = _ligne(g, "Heading", r._nombre(g, 0.0, 359.0, 1.0, func(x: float) -> void:
		cap = x
		_maj(), "°"))
	_ui["vitesse"] = _ligne(g, "Speed", r._nombre(g, 0.1, 99.0, 0.1, func(x: float) -> void:
		vitesse = x
		_maj(), "kn"))
	r._etiquette(g, "ETD")
	_ui["etd"] = r._champ(g, 170.0)
	r._etiquette(corps, "Start Position")
	g = GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	for cle: String in ["LAT", "LON"]:
		r._etiquette(g, cle)
		var saisie := LineEdit.new()
		saisie.custom_minimum_size = Vector2(150.0, 0.0)
		saisie.text_submitted.connect(func(_t: String) -> void:
			saisie.release_focus()                   # les deux champs relus et réécrits par _maj
			_saisir_depart())
		g.add_child(saisie)
		_ui[cle] = saisie
	var h: HBoxContainer = r._rangee(corps)
	_ui["query"] = r._bouton(h, "Query", func() -> void:
		_mode_depart = "" if _mode_depart.begins_with("query") else "query"
		_maj())
	r._bouton(h, "Ownship", func() -> void:
		_mode_depart = ""
		depart = _navire()
		_maj())
	_ui["carte"] = r._bouton(h, "From Chart", func() -> void:
		_mode_depart = "" if _mode_depart == "carte" else "carte"
		_maj())
	r._bouton(h, "Offset", _ouvrir_offset)
	g = GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	for p: Array in [["longueur", "Length"], ["largeur", "Width"], ["separation", "Separation"], ["secteur", "Sector Width"]]:
		var cle: String = p[0]
		_ui[cle] = _ligne(g, p[1], r._nombre(g, 0.1, 50.0, 0.1, func(x: float) -> void:
			valeurs[cle] = x
			_maj(), "NM"))
	h = r._rangee(corps)
	var groupe := ButtonGroup.new()
	for cote: Array in [["Port", false], ["Starboard", true]]:
		var c := CheckBox.new()
		c.text = cote[0]
		c.button_group = groupe
		c.focus_mode = Control.FOCUS_NONE
		var a_tribord: bool = cote[1]
		c.pressed.connect(func() -> void:
			tribord = a_tribord
			_maj())
		h.add_child(c)
		_ui["cote_" + str(a_tribord)] = c
	# Type de branche : Rhumb Line seul ici (routes de cet ECDIS en loxodromies, route_ecdis.gd) ; Great Circle grisé.
	var type := OptionButton.new()
	type.focus_mode = Control.FOCUS_NONE
	type.get_popup().theme = e._theme_popups
	type.add_item("Rhumb Line")
	type.add_item("Great Circle")
	type.set_item_disabled(1, true)
	h.add_child(type)
	_ui["total"] = r._etiquette(corps, "")
	_ui["erreurs"] = r._bouton(corps, "No Errors", _montrer_erreurs)
	h = r._rangee(corps)
	r._bouton(h, "Reset", _reinitialiser)
	r._bouton(h, "Clear", func() -> void:
		affiche = false
		e._dessus.queue_redraw())
	r._bouton(h, "Save", func() -> void:
		(_ui["nom"] as LineEdit).text = ""
		(_ui["ligne_nom"] as Control).visible = true
		_f.reset_size()
		(_ui["nom"] as LineEdit).grab_focus.call_deferred())
	# Nom demandé au Save (8-55).
	h = r._rangee(corps)
	var nom := LineEdit.new()
	nom.placeholder_text = "Route Name"
	nom.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nom.text_submitted.connect(func(_t: String) -> void: _enregistrer())
	h.add_child(nom)
	_ui["nom"] = nom
	r._bouton(h, "OK", _enregistrer)
	r._bouton(h, "Cancel", func() -> void:
		h.visible = false
		_f.reset_size())
	h.visible = false
	_ui["ligne_nom"] = h
	# Offset (8-54) : distance et relèvement vrai depuis la position du navire.
	f = e._creer_fenetre("Offset", Vector2.ZERO)
	_f_offset = f[0]
	g = GridContainer.new()
	g.columns = 2
	(f[2] as VBoxContainer).add_child(g)
	_ui["distance"] = _ligne(g, "Range", r._nombre(g, 0.0, 99.0, 0.1, func(_x: float) -> void: pass, "NM"))
	_ui["releve"] = _ligne(g, "Bearing", r._nombre(g, 0.0, 359.9, 0.1, func(_x: float) -> void: pass, "°"))
	r._bouton(f[2], "OK", _appliquer_offset)
	_reinitialiser_parametres()


## Ligne « libellé, champ » de la grille (le champ vient d'y être ajouté : le libellé est placé avant lui).
func _ligne(g: GridContainer, libelle: String, champ: ChampBoule) -> Array:
	var l: Label = e._routes._etiquette(g, libelle)
	g.move_child(l, champ.get_index())
	return [l, champ]


func ouvrir(fonction: String) -> bool:
	if fonction != "sar":
		return false
	# À l'ouverture (8-53) : cap et position du navire, 10 kn, heure du moment ; schéma et paramètres gardés (8-56 :
	# « Edits made to the pattern remain on the SAR window »), de nouveau montré.
	_valeurs_ouverture()
	affiche = true
	_f.visible = true
	_maj()
	return true


func fenetre(fonction: String) -> Control:
	return _f if fonction == "sar" else null


func fermee() -> void:
	_mode_depart = ""
	_f_offset.visible = false
	(_ui["ligne_nom"] as Control).visible = false


func _valeurs_ouverture() -> void:
	var m = e._mesure
	cap = rad_to_deg(fposmod(m.cap_vrai, TAU)) if m != null and is_finite(m.cap_vrai) else 0.0
	vitesse = VITESSE_DEFAUT
	etd = float(e._routes._utc())
	if not is_finite(etd):
		etd = Time.get_unix_time_from_system()
	depart = _navire()
	_mode_depart = ""


## Reset (8-55) : valeurs par défaut, paramètres et valeurs d'ouverture.
func _reinitialiser() -> void:
	_reinitialiser_parametres()
	_valeurs_ouverture()
	_maj()


func _reinitialiser_parametres() -> void:
	valeurs = DEFAUTS.duplicate()
	tribord = true


func _indice() -> int:
	return SCHEMAS.find_custom(func(s: Array) -> bool: return s[0] == schema)


## Schéma choisi : montré de nouveau (8-56 : un schéma effacé reparaît en en choisissant un autre puis lui).
func _choisir(genre: String) -> void:
	schema = genre
	affiche = true
	_maj()


func _navire() -> Vector2:
	return Vector2(e._pose.n, e._pose.e) if e._pose != null else Vector2(NAN, NAN)


func _lat_lon(p: Vector2) -> PackedFloat64Array:
	if not is_finite(p.x) or e._zone == null:
		return PackedFloat64Array([NAN, NAN])
	return Geo.wgs84_depuis_plan_f64(p.x, p.y, e._zone.centre_lat, e._zone.centre_lon)


func _saisir_depart() -> void:
	var lat := Route.lire_angle((_ui["LAT"] as LineEdit).text, false)
	var lon := Route.lire_angle((_ui["LON"] as LineEdit).text, true)
	if is_finite(lat) and is_finite(lon) and e._zone != null:
		var ne := Geo.plan_depuis_wgs84_f64(lat, lon, e._zone.centre_lat, e._zone.centre_lon)
		depart = Vector2(ne[0], ne[1])
		_mode_depart = ""
	else:
		e._routes._informer("Invalid position.")
	_maj()


func _ouvrir_offset() -> void:
	_f_offset.visible = true
	_f_offset.reset_size()
	_f_offset.position = _f.position - Vector2(_f_offset.size.x + 4.0, 0.0)     # à gauche de la fenêtre SAR (ESTIME)
	e._borner(_f_offset)


func _appliquer_offset() -> void:
	var o := _navire()
	if is_finite(o.x):
		var a: float = deg_to_rad((_ui["releve"][1] as ChampBoule).value) - e._convergence()
		depart = o + Vector2(cos(a), sin(a)) * (_ui["distance"][1] as ChampBoule).value * MILLE
		_mode_depart = ""
	_f_offset.visible = false
	_maj()


## Clic sur la carte : From Chart, ou Query (Chart Query au point, le départ suit l'objet choisi jusqu'à OK).
func appuyer(p: Vector2) -> bool:
	if _f == null or not _f.visible or not _mode_depart in ["carte", "query"]:
		return false
	if _mode_depart == "carte":
		depart = Repere.plan_depuis_carte(e.vue_ecran().affine_inverse() * p)
		_mode_depart = ""
	else:
		e._ouvrir_fonction("requete")
		e._interroger(p)
		var q: Vector2 = e.position_objet_requete()
		_mode_depart = "query_choix" if is_finite(q.x) else ""
		if is_finite(q.x):
			depart = q
	_maj()
	return true


func _points() -> PackedVector2Array:
	return points(schema, deg_to_rad(cap), tribord, valeurs["longueur"] * MILLE, valeurs["largeur"] * MILLE,
			valeurs["separation"] * MILLE, valeurs["secteur"] * MILLE)


## Route du schéma (virages au point : rayon nul, ESTIME ; vitesse Speed ; limites XTD par défaut des routes) ; {} sans
## départ.
func route_schema(nom: String) -> Dictionary:
	var ll := _lat_lon(depart)
	if not is_finite(ll[0]):
		return {}
	var route := Route.nouvelle()
	route["nom"] = nom
	route["description"] = "SAR %s" % SCHEMAS[_indice()][1]
	for q in _points():
		var p := Route.depuis_local(q, ll[0], ll[1])
		route["points"].append(Route.point(p[0], p[1], {"rayon": 0.0, "vitesse": vitesse * NOEUD}))
	return route


func _maj() -> void:
	if _f == null or not _f.visible:
		return
	(_ui["sar"] as Button).text = SCHEMAS[_indice()][1]
	(_ui["cap"][1] as ChampBoule).set_value_no_signal(cap)
	(_ui["vitesse"][1] as ChampBoule).set_value_no_signal(vitesse)
	(_ui["etd"] as Label).text = e._date_heure({"utc": etd})
	for cle: String in DEFAUTS:
		for c: Control in _ui[cle]:
			c.visible = cle in PARAMETRES[schema]
		(_ui[cle][1] as ChampBoule).set_value_no_signal(valeurs[cle])
	(_ui["cote_" + str(tribord)] as CheckBox).set_pressed_no_signal(true)
	var ll := _lat_lon(depart)
	for c: Array in [["LAT", e._latitude(ll[0])], ["LON", e._longitude(ll[1])]]:
		if not (_ui[c[0]] as LineEdit).has_focus():
			(_ui[c[0]] as LineEdit).text = c[1]
	(_ui["query"] as Button).text = "OK" if _mode_depart == "query_choix" else ("Cancel" if _mode_depart == "query"
			else "Query")
	(_ui["carte"] as Button).text = "Cancel" if _mode_depart == "carte" else "From Chart"
	_f.reset_size()
	e._dessus.queue_redraw()
	# Validation (géométrie et contrôle de la route) au plus toutes les 0,25 s (ESTIME) : un réglage à la boule d'un grand
	# schéma ne la refait pas à chaque pas ; Save la refait toujours.
	if not _validation_prevue:
		_validation_prevue = true
		e.get_tree().create_timer(0.25).timeout.connect(_valider)


func _valider() -> void:
	_validation_prevue = false
	if _f == null or not _f.visible:
		return
	var erreurs := _erreurs()
	var b: Button = _ui["erreurs"]
	b.text = "Errors" if not erreurs.is_empty() else "No Errors"
	b.modulate = Color(1.0, 1.0, 0.0) if not erreurs.is_empty() else Color.WHITE        # jaune (8-56)
	var geo: Dictionary = _ui.get("geo", {})
	(_ui["total"] as Label).text = "Total: %.1f NM  %s" % [float(geo.get("total", 0.0)) / MILLE,
			Route.texte_jours(float(geo.get("duree", NAN)))] if not geo.is_empty() else "Total: ---"
	_f.reset_size()


## Erreurs de validation de la route du schéma (comme Edit Route, routes_ecdis._geometrie).
func _erreurs() -> PackedStringArray:
	var route := route_schema("SAR")
	if route.is_empty():
		_ui["geo"] = {}
		return PackedStringArray(["No start position"])
	var geo: Dictionary = e._routes._geometrie(route)
	_ui["geo"] = geo
	return geo["erreurs"]


func _montrer_erreurs() -> void:
	var erreurs := _erreurs()
	e._routes._informer("\n".join(erreurs) if not erreurs.is_empty() else "{No validation messages}")
	e._routes._info.title = "Route Validation Messages"


## Save (8-55, 8-56) : route au nom saisi ; rien n'est écrit si le nom est refusé, si la route a des erreurs ou si
## l'opérateur n'accepte pas de remplacer une route du même nom.
func _enregistrer() -> void:
	var nom := (_ui["nom"] as LineEdit).text.strip_edges()
	if not Route.nom_valide(nom):
		e._routes._informer("Invalid route name: %s" % nom)
		return
	if not _erreurs().is_empty():
		e._routes._informer("The SAR pattern has errors and is not saved.")
		return
	var route := route_schema(nom)
	var chemin := Route.chemin(nom)
	# Route surveillée ou ouverte dans Edit Route : refusée (la copie en mémoire ne suivrait pas le fichier, et un Save
	# d'Edit Route l'écraserait ensuite sans rien dire).
	var r = e._routes
	if (not r.surveillee.is_empty() and r._chemin_s == chemin) or (not r.edition.is_empty() and r._chemin_e == chemin):
		r._informer("Route %s is %s: choose another name." % [nom, "loaded for monitoring" if r._chemin_s == chemin
				and not r.surveillee.is_empty() else "open in Edit Route"])
		return
	var ecrire := func() -> void:
		var erreur := Route.enregistrer(route, chemin)
		if erreur != OK:
			e._routes._informer("Route not saved (error %d)." % erreur)
			return
		(_ui["ligne_nom"] as Control).visible = false
		_f.reset_size()
		print("PHILEAS ECDIS SAR %s : route %s, %d points" % [schema, nom, (route["points"] as Array).size()])
	if FileAccess.file_exists(chemin):
		e._routes._demander("Route %s already exists. Overwrite?" % nom, ecrire)
	else:
		ecrire.call()


## Schéma sur la carte tant que la fenêtre est ouverte et qu'il n'est pas effacé : branches en tirets de la couleur d'une
## route en préparation, points ; départ choisi par Query : cercle rouge ombré (8-54).
func dessiner(cv: CanvasItem, vue: Transform2D) -> void:
	if _f == null or not _f.visible or e._zone == null:
		return
	if _mode_depart == "query_choix":
		# Chart Query fermé ou vidé sans OK : mode désarmé, départ d'avant gardé.
		var p: Vector2 = e.position_objet_requete() if e._f_requete.visible else Vector2(NAN, NAN)
		if not is_finite(p.x):
			_mode_depart = ""
			_maj.call_deferred()
		elif p != depart:
			depart = p
			_maj.call_deferred()
	if not is_finite(depart.x):
		return
	var ll := _lat_lon(depart)
	if _mode_depart == "query_choix":
		var o: Vector2 = vue * e._routes._carte(ll[0], ll[1])
		cv.draw_circle(o, 10.0, Color(1.0, 0.0, 0.0, 0.3))
		cv.draw_arc(o, 10.0, 0.0, TAU, 24, Color(1.0, 0.0, 0.0), 2.0, true)
	if not affiche:
		return
	var teinte: Color = e._routes.APLRT[e.palette]
	var pts := PackedVector2Array()
	for q in _points():
		var p := Route.depuis_local(q, ll[0], ll[1])
		pts.append(vue * e._routes._carte(p[0], p[1]))
	cv.draw_multiline(Historique.tirets(pts, 10.0, 5.0), teinte, 2.0, true)
	for p in pts:
		cv.draw_arc(p, 4.0, 0.0, TAU, 16, teinte, 1.5, true)
