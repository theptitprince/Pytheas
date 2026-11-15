# ETDEL © 2026 — Phileas ECDIS : Ownship History (traces des capteurs, positions passées, Event Marks), Man Overboard
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, « UG c-p ») :
# - Ownship History (UG 5-27 à 5-30, figure UG 5-27) : Selected Sensor (Primary) = trace principale (trait plein épais,
#   source de position de l'ECDIS) ; Position Sensors : traces fines des autres sources (GPS1, GPS2, DR), chacune son
#   trait (GPS1 plein, GPS2 tirets longs, DR tirets ; motifs de la figure, ESTIME pour GPS2) ; History Live de 6 min à
#   24 h ; Connect Past Positions ; Position Details (date, heure et position au survol d'un point ou d'une marque) ;
#   Display Events ; Spacing of Positions (Desired, Displayed : 1 à 120 min) ; Add Event : carré orange barré d'une
#   diagonale sur la trace, à la position de O. Ni Daily ni Summary (pas d'historique d'une séance à l'autre).
# - Man Overboard (UG 5-41 à 5-44, figures UG 5-41 et 5-42) : bouton MOB de l'Upper Toolbar (marque aussitôt, fond jaune
#   cerclé de noir tant que l'événement dure) ou Start de la fenêtre ; symbole magenta (carré barré, « MOB ») posé à O,
#   dérivant au Set and Drift calculé par l'ECDIS au départ (sans Set and Drift : posé, alerte No Set and Drift for
#   MOB) ; fenêtre : Select A Position On Chart, Manual Edit (Bearing (T), Range ou Elapsed Time ; le temps seul place
#   la marque sur la trace du navire à cet instant, dérive comprise), Bearing (R), Bearing (T), Range, Elapsed Time,
#   Latitude, Longitude, Search Pattern (schémas IAMSAR, poste/ecdis/recherche_ecdis.gd), Start ou Cancel MOB (confirmé).
extends RefCounted

const Geo := preload("res://socle/geo.gd")
const Repere := preload("res://socle/repere.gd")
const CalculsEcdis := preload("res://poste/ecdis/calculs_ecdis.gd")
const Route := preload("res://poste/ecdis/route_ecdis.gd")
const CapteursEcdis := preload("res://poste/ecdis/capteurs_ecdis.gd")
const ThemeEcdis := preload("res://poste/ecdis/theme_ecdis.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")

const MILLE := 1852.0
const ESPACEMENT_MIN := 1.0                    # min (UG 5-29)
const ESPACEMENT_MAX := 120.0
const ESPACEMENT_DEFAUT := 1.0                 # figure UG 5-27
const SOURCES := ["gps1", "gps2", "dr"]
const MOTIFS := {"gps1": [1.0e9, 0.0], "gps2": [12.0, 6.0], "dr": [5.0, 5.0]}
const PRISE := 6.0                             # px : survol d'un point ou d'une marque (ESTIME)

var e
## Réglages (gardés).
var sources := {}                              # traces des capteurs de position cochées
var relier := true
var details := false
var montrer_evenements := true
var espacement := ESPACEMENT_DEFAUT            # min
## Séance.
var evenements: Array = []                     # [Vector3(n, e, heure)]
var mob := {}                                  # {n, e, heure (de la position n, e), debut, derive (n, e m/s), sans_derive}
var _place := Vector2(NAN, NAN)                # position choisie sur la carte avant Start
var _choisir := false                          # Select A Position On Chart en cours
var _edition := false                          # Manual Edit en cours
var _textes_edition := {}                      # valeurs montrées à l'entrée en Manual Edit (comparées à Done)
var couche: Control                            # traces, positions passées et Event Marks : redessinés au changement
var _signature := ""
var _essai_mob := INF
var _essai_evenements: Array = []
var _f: PanelContainer
var _f_mob: PanelContainer
var _ui := {}


func oublier() -> void:
	evenements.clear()
	mob.clear()
	_place = Vector2(NAN, NAN)
	_choisir = false
	_edition = false
	_textes_edition.clear()
	if _f_mob != null and _f_mob.visible:
		_remplir_mob()


func reglages() -> Dictionary:
	return {"historique_sources": PackedStringArray(sources.keys()), "historique_relier": relier,
			"historique_details": details, "historique_evenements": montrer_evenements, "historique_espacement": espacement}


func lire_reglages(f: ConfigFile) -> void:
	sources.clear()
	for s: String in e._lire(f, "historique_sources", PackedStringArray()):
		if s in SOURCES:
			sources[s] = true
	relier = e._lire(f, "historique_relier", relier)
	details = e._lire(f, "historique_details", details)
	montrer_evenements = e._lire(f, "historique_evenements", montrer_evenements)
	espacement = clampf(e._lire(f, "historique_espacement", espacement), ESPACEMENT_MIN, ESPACEMENT_MAX)


# --- Man Overboard ---------------------------------------------------------------------------------------------------

func mob_actif() -> bool:
	return not mob.is_empty()


## Position (n, e) de la marque à l'heure `h` : dérive au Set and Drift du départ.
func position_mob(h: float) -> Vector2:
	if mob.is_empty():
		return _place
	var d: Vector2 = mob["derive"]
	var p := CalculsEcdis.estime(PackedFloat64Array([mob["n"], mob["e"]]), PackedFloat64Array([d.x, d.y]),
			h - float(mob["heure"]))
	return Vector2(p[0], p[1])


## Set and Drift du moment (n, e grille, m/s) ; NAN s'il ne se calcule pas (UG 5-41, 7-20).
func _derive() -> Vector2:
	var m = e._mesure
	if m == null:
		return Vector2(NAN, NAN)
	var eau: Vector2 = e._vitesse_eau()
	var sd := CalculsEcdis.set_derive(m.vitesse_fond, m.route_fond, eau.x, eau.y, m.cap_vrai)
	if not is_finite(sd.x):
		return Vector2(NAN, NAN)
	var a: float = sd.x - e._convergence()
	return Vector2(cos(a), sin(a)) * sd.y


## Bouton MOB de l'Upper Toolbar (`au_ccrp` : toujours à O, UG 5-41), ou Start (position choisie sur la carte, à défaut
## O) : marque posée, fenêtre ouverte.
func demarrer_mob(au_ccrp := false) -> void:
	var h: float = e._heure_etat
	if mob_actif():
		ouvrir("mob")
		return
	var p := _place if not au_ccrp else Vector2(NAN, NAN)
	if not is_finite(p.x):
		if e._pose == null or not is_finite(h):
			return
		p = Vector2(e._pose.n, e._pose.e)
	var d := _derive()
	mob = {"n": p.x, "e": p.y, "heure": h, "debut": h, "derive": d if is_finite(d.x) else Vector2.ZERO,
			"sans_derive": not is_finite(d.x)}
	_place = Vector2(NAN, NAN)
	_choisir = false
	print("PHILEAS ECDIS MOB h=%.1f n=%.1f e=%.1f derive=(%.3f, %.3f) m/s" % [h, p.x, p.y, (mob["derive"] as Vector2).x,
			(mob["derive"] as Vector2).y])
	ouvrir("mob")
	e._redessiner_barres()


func _annuler_mob() -> void:
	e._routes._demander("Cancel the MOB event?", func() -> void:
		mob.clear()
		_edition = false
		_remplir_mob()
		e._redessiner_barres()
		e._dessus.queue_redraw())


func alertes() -> Dictionary:
	if mob_actif() and bool(mob["sans_derive"]):
		return {"no_set_and_drift_for_mob": {"details": "MOB position not adjusted."}}
	return {}


## Bouton MOB (figure UG 5-41) : personne à l'eau ; bouton du thème, fond jaune cerclé de noir pendant l'événement.
func bouton_mob(cv: CanvasItem, r: Rect2) -> void:
	var actif := mob_actif()
	if actif:
		ThemeEcdis.case(cv, r, Color8(240, 225, 40))
		cv.draw_rect(r.grow(-1.0), Color.BLACK, false, 2.0)
	else:
		ThemeEcdis.bouton(cv, r, false, e._survol == "mob")
	e._zones["mob"] = r
	var t: Color = Color.BLACK if actif else (e.JAUNE if e._survol == "mob" else e.BLANC)
	var c := r.get_center()
	cv.draw_circle(c + Vector2(0, -3), 3.2, t, true, -1.0, true)
	cv.draw_line(c + Vector2(-9, -8), c + Vector2(-4, 1), t, 1.6, true)
	cv.draw_line(c + Vector2(9, -8), c + Vector2(4, 1), t, 1.6, true)
	cv.draw_polyline(PackedVector2Array([c + Vector2(-10, 5), c + Vector2(-5, 3), c + Vector2(0, 5), c + Vector2(5, 3),
			c + Vector2(10, 5)]), t, 1.4, true)


# --- Dessin ------------------------------------------------------------------------------------------------------------

## Couche des traces : traces des capteurs de position (une polyligne par source), positions passées de la trace
## principale, Event Marks ; redessinée au changement de vue (ecran._vue_changee) ou de contenu (maj_etat).
func dessiner_couche() -> void:
	var h: float = e._heure
	if not is_finite(h) or e._carte_tenue:
		return
	var vue: Transform2D = e.vue_ecran()
	var teinte: Color = e._c("PSTRK")
	var debut: float = h - e.duree_trace * 60.0
	for s: String in sources:
		var t: PackedVector3Array = e._capteurs.traces.get(s, PackedVector3Array())
		var points := PackedVector2Array()
		for k in range(premier_point(t, debut), t.size()):
			points.append(vue * Repere.point_carte(t[k].x, t[k].y))
		if points.size() < 2:
			continue
		var motif: Array = MOTIFS[s]
		if motif[1] <= 0.0:
			couche.draw_polyline(points, teinte, 1.0, true)
		else:
			couche.draw_multiline(tirets(points, motif[0], motif[1]), teinte, 1.0, true)
	for p in _positions_passees():
		couche.draw_circle(vue * Repere.point_carte(p.x, p.y), 2.5, teinte)
	if montrer_evenements:
		var orange: Color = e._c("NINFO")
		for p: Vector3 in evenements:
			var q: Vector2 = vue * Repere.point_carte(p.x, p.y)
			var r := Rect2(q - Vector2(6, 6), Vector2(12, 12))
			couche.draw_polyline(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end,
					Vector2(r.position.x, r.end.y), r.position]), orange, 1.5, true)
			couche.draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.position.y), orange, 1.5, true)


## Positions passées de la trace principale (UG 5-29) : un point tous les `espacement` min.
func _positions_passees() -> PackedVector3Array:
	var points := PackedVector3Array()
	if not e.trace_active or not is_finite(float(e._heure)):
		return points
	var trace: PackedVector3Array = e._trace
	var tranche := -1
	var pas := espacement * 60.0
	for k in range(premier_point(trace, float(e._heure) - e.duree_trace * 60.0), trace.size()):
		var t := floori(trace[k].z / pas)
		if t != tranche:
			tranche = t
			points.append(trace[k])
	return points


## Indice du premier point d'heure ≥ `heure` d'une trace (n, e, heure) rangée par heure (dichotomie).
static func premier_point(trace: PackedVector3Array, heure: float) -> int:
	var bas := 0
	var haut := trace.size()
	while bas < haut:
		var m := (bas + haut) >> 1
		if trace[m].z < heure:
			bas = m + 1
		else:
			haut = m
	return bas


## Segments d'une polyligne en tirets (tiret, vide en px), motif continu d'un sommet à l'autre : un seul draw_multiline.
static func tirets(points: PackedVector2Array, tiret: float, vide: float) -> PackedVector2Array:
	var segments := PackedVector2Array()
	var pas := tiret + vide
	var s := 0.0                                  # abscisse curviligne au début du segment
	for k in points.size() - 1:
		var a := points[k]
		var b := points[k + 1]
		var l := a.distance_to(b)
		if l < 1e-6:
			continue
		var d := (b - a) / l
		var phase := fposmod(s, pas)
		if phase < tiret:                         # tiret commencé au segment précédent
			segments.append_array([a, a + d * minf(tiret - phase, l)])
		var x := pas - phase
		while x < l:
			segments.append_array([a + d * x, a + d * minf(x + tiret, l)])
			x += pas
		s += l
	return segments


## Couche à redessiner si son contenu a changé (nouveau point d'une trace, réglage, marque).
func _suivre_couche() -> void:
	var sig := "%d|%d|%s|%s|%s|%s|%s" % [e._trace.size(), evenements.size(), str(sources.keys()), montrer_evenements,
			espacement, e.trace_active, e.duree_trace]
	for s: String in sources:
		sig += "|%d" % (e._capteurs.traces.get(s, PackedVector3Array()) as PackedVector3Array).size()
	if sig != _signature:
		_signature = sig
		couche.queue_redraw()


## Sur la couche de l'ECDIS redessinée à chaque image : marque MOB (elle dérive) et Position Details au survol.
func dessiner(cv: CanvasItem, vue: Transform2D) -> void:
	var h: float = e._heure
	if not is_finite(h):
		return
	var survol := ""
	var souris: Vector2 = e._souris - e._zone_carte.position
	if details:
		for p in _positions_passees():
			if (vue * Repere.point_carte(p.x, p.y)).distance_to(souris) < PRISE:
				survol = _detail(p)
				break
		if survol.is_empty() and montrer_evenements:
			for p: Vector3 in evenements:
				if (vue * Repere.point_carte(p.x, p.y)).distance_to(souris) < PRISE + 4.0:
					survol = "Event\n" + _detail(p)
					break
	# Marque MOB (figure UG 5-41) : carré magenta barré, « MOB » dessous.
	if mob_actif() or is_finite(_place.x):
		var p := position_mob(float(e._heure_etat) if is_finite(float(e._heure_etat)) else h)
		var q: Vector2 = vue * Repere.point_carte(p.x, p.y)
		var magenta: Color = e._c("CHMGD")
		var r := Rect2(q - Vector2(7, 7), Vector2(14, 14))
		cv.draw_polyline(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y),
				r.position]), magenta, 2.0, true)
		cv.draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.position.y), magenta, 2.0, true)
		cv.draw_string(e._police, q + Vector2(-12, 21), "MOB", HORIZONTAL_ALIGNMENT_LEFT, -1, e.TAILLE_PETITE, magenta)
	if not survol.is_empty():
		var lignes := survol.split("\n")
		var boite := Rect2(souris + Vector2(12, 4), Vector2(190, 16.0 * lignes.size() + 6.0))
		cv.draw_rect(boite, Color(0, 0, 0, 0.55))
		for k in lignes.size():
			cv.draw_string(e._police, boite.position + Vector2(6, 15 + 16 * k), lignes[k], HORIZONTAL_ALIGNMENT_LEFT, -1,
					e.TAILLE_PETITE, e.BLANC)


## Date et heure (UTC du GPS de l'ECDIS, ramené à l'instant du point) et position d'un point (n, e, heure).
func _detail(p: Vector3) -> String:
	var utc := float(e._instrument("heure").get("utc", NAN))
	var date := ""
	if is_finite(utc) and is_finite(float(e._heure_etat)):
		date = e._date_heure({"utc": utc - (float(e._heure_etat) - p.z)})
	var ll := Geo.wgs84_depuis_plan_f64(p.x, p.y, e._zone.centre_lat, e._zone.centre_lon) if e._zone != null \
			else PackedFloat64Array([NAN, NAN])
	return "%s\n%s %s" % [date, e._latitude(ll[0]), e._longitude(ll[1])]


## Fenêtre Man Overboard fermée : Select A Position On Chart désarmé, position choisie oubliée.
func fermee() -> void:
	_choisir = false
	_place = Vector2(NAN, NAN)
	_edition = false
	e._dessus.queue_redraw()


## Clic sur la carte : Select A Position On Chart (UG 5-44), fenêtre ouverte.
func appuyer(p: Vector2) -> bool:
	if not _choisir or _f_mob == null or not _f_mob.visible:
		return false
	var plan := Repere.plan_depuis_carte(e.vue_ecran().affine_inverse() * p)
	_choisir = false
	if mob_actif():
		mob["n"] = plan.x
		mob["e"] = plan.y
		mob["heure"] = e._heure_etat
	else:
		_place = plan
	_remplir_mob()
	e._dessus.queue_redraw()
	return true


# --- État ---------------------------------------------------------------------------------------------------------------

func maj_etat() -> void:
	var h: float = e._heure_etat
	if is_finite(h) and h >= _essai_mob and e._pose != null:
		_essai_mob = INF
		demarrer_mob()
	for t: float in _essai_evenements.duplicate():
		if is_finite(h) and h >= t and e._pose != null:
			_essai_evenements.erase(t)
			_ajouter_evenement()
	if _f_mob != null and _f_mob.visible and not _edition:
		_maj_mob()
	_suivre_couche()
	if _f != null and _f.visible:
		if _sources_listees() != _ui.get("listees", PackedStringArray()):
			_remplir()                                # capteur vu depuis l'ouverture : listé
		(_ui["affiche"] as Label).text = "%d min" % int(espacement)


func _ajouter_evenement() -> void:
	if e._pose == null or not is_finite(float(e._heure_etat)):
		return
	evenements.append(Vector3(e._pose.n, e._pose.e, e._heure_etat))
	print("PHILEAS ECDIS Event Mark h=%.1f n=%.1f e=%.1f" % [e._heure_etat, e._pose.n, e._pose.e])
	_suivre_couche()


# --- Fenêtres ------------------------------------------------------------------------------------------------------------

func construire() -> void:
	couche = Control.new()
	couche.name = "Historique"
	couche.mouse_filter = Control.MOUSE_FILTER_IGNORE
	e._zone_carte.add_child(couche)
	e._zone_carte.move_child(couche, e._dessus.get_index())          # sous le navire et les mentions
	couche.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	couche.draw.connect(dessiner_couche)
	var f: Array = e._creer_fenetre("Ownship History", Vector2.ZERO)
	_f = f[0]
	_ui["corps"] = f[2]
	f = e._creer_fenetre("Man Overboard", Vector2.ZERO)
	_f_mob = f[0]
	_ui["corps_mob"] = f[2]


func ouvrir(fonction: String) -> bool:
	match fonction:
		"historique":
			_f.visible = true
			_remplir()
		"mob":
			_f_mob.visible = true
			_remplir_mob()
		_:
			return false
	return true


func fenetre(fonction: String) -> Control:
	return {"historique": _f, "mob": _f_mob}.get(fonction)


func _case(parent: Control, texte: String, valeur: bool, changer: Callable) -> CheckBox:
	var c := CheckBox.new()
	c.text = texte
	c.focus_mode = Control.FOCUS_NONE
	c.button_pressed = valeur
	c.toggled.connect(func(oui: bool) -> void:
		changer.call(oui)
		e._enregistrer()
		e._dessus.queue_redraw())
	parent.add_child(c)
	return c


func _remplir() -> void:
	var r = e._routes
	var corps: VBoxContainer = _ui["corps"]
	for enfant in corps.get_children():
		corps.remove_child(enfant)
		enfant.queue_free()
	_case(corps, "Selected Sensor (Primary)", e.trace_active, func(oui: bool) -> void: e.trace_active = oui)
	r._etiquette(corps, "Position Sensors")
	_ui["listees"] = _sources_listees()
	for s: String in _ui["listees"]:
		var h: HBoxContainer = r._rangee(corps)
		var c := _case(h, CapteursEcdis.libelle(s), sources.has(s), func(oui: bool) -> void:
			if oui:
				sources[s] = true
			else:
				sources.erase(s))
		c.custom_minimum_size = Vector2(80.0, 0.0)
		var motif: Array = MOTIFS[s]
		var apercu := Control.new()
		apercu.custom_minimum_size = Vector2(90.0, 18.0)
		apercu.draw.connect(func() -> void:
			e._tirets(apercu, Vector2(0, 9), Vector2(90, 9), motif[0], motif[1], e.BLANC, 1.0))
		h.add_child(apercu)
	r._etiquette(corps, "History")
	var h: HBoxContainer = r._rangee(corps)
	r._etiquette(h, "Live")
	var durees := OptionButton.new()
	durees.focus_mode = Control.FOCUS_NONE
	durees.get_popup().theme = e._theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
	for d: float in e.DUREES_TRACE:
		durees.add_item("%d min" % int(d) if d < 60.0 else "%d h" % int(d / 60.0))
	durees.select(e.DUREES_TRACE.find(e.duree_trace))
	durees.item_selected.connect(func(i: int) -> void:
		e.duree_trace = e.DUREES_TRACE[i]
		e._enregistrer()
		e._dessus.queue_redraw())
	h.add_child(durees)
	_case(corps, "Connect Past Positions", relier, func(oui: bool) -> void: relier = oui)
	_case(corps, "Position Details", details, func(oui: bool) -> void: details = oui)
	_case(corps, "Display Events", montrer_evenements, func(oui: bool) -> void: montrer_evenements = oui)
	r._etiquette(corps, "Spacing of Positions")
	h = r._rangee(corps)
	r._etiquette(h, "Desired").size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var s: ChampBoule = r._nombre(h, ESPACEMENT_MIN, ESPACEMENT_MAX, 1.0, func(v: float) -> void:
		espacement = v
		e._enregistrer()
		e._dessus.queue_redraw())
	s.suffix = "min"
	s.set_value_no_signal(espacement)
	h = r._rangee(corps)
	r._etiquette(h, "Displayed").size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ui["affiche"] = r._champ(h, 84.0)
	(_ui["affiche"] as Label).text = "%d min" % int(espacement)
	r._bouton(corps, "Add Event", _ajouter_evenement)
	_f.reset_size()


## Sources de position listées : capteurs vus en service dans la séance, et DR.
func _sources_listees() -> PackedStringArray:
	var liste := PackedStringArray()
	for s: String in SOURCES:
		if s == CapteursEcdis.DR or e._capteurs.vus.has(s):
			liste.append(s)
	return liste


func _remplir_mob() -> void:
	if _f_mob == null or not _f_mob.visible:
		return
	var r = e._routes
	var corps: VBoxContainer = _ui["corps_mob"]
	for enfant in corps.get_children():
		corps.remove_child(enfant)
		enfant.queue_free()
	r._bouton(corps, "Cancel" if _choisir else "Select A Position On Chart", func() -> void:
		_choisir = not _choisir
		_remplir_mob())
	if not _edition:
		var b: Button = r._bouton(corps, "Manual Edit", func() -> void:
			_edition = true
			_textes_edition = _textes_mob()
			_remplir_mob())
		b.disabled = not mob_actif()
	var g := GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	_ui["mob"] = {}
	for cle: String in ["Bearing (R)", "Bearing (T)", "Range", "Elapsed Time", "Latitude", "Longitude"]:
		var l: Label = r._etiquette(g, cle)
		l.custom_minimum_size = Vector2(96.0, 0.0)
		if _edition and cle in ["Bearing (T)", "Range", "Elapsed Time"]:
			var champ := LineEdit.new()
			champ.custom_minimum_size = Vector2(120.0, 0.0)
			g.add_child(champ)
			_ui["mob"][cle] = champ
		else:
			_ui["mob"][cle] = r._champ(g, 120.0)
	if _edition:
		var rangee: HBoxContainer = r._rangee(corps)
		r._bouton(rangee, "Done", _valider_edition)
		r._bouton(rangee, "Cancel Edit", func() -> void:
			_edition = false
			_remplir_mob())
	_maj_mob()
	# Schémas de recherche IAMSAR (choix d'ETDEL, 15/11/2026 ; poste/ecdis/recherche_ecdis.gd).
	r._bouton(corps, "Search Pattern", func() -> void: e._recherche.ouvrir())
	if mob_actif():
		r._bouton(corps, "Cancel MOB", _annuler_mob)
	else:
		var start: Button = r._bouton(corps, "Start", func() -> void: demarrer_mob())
		start.disabled = not is_finite(_place.x) and e._pose == null
	_f_mob.reset_size()


## Données de la marque (UG 5-42) : relèvements depuis O, distance, temps écoulé, position (dérive comprise).
func _textes_mob() -> Dictionary:
	var textes := {}
	var h: float = e._heure_etat
	if (mob_actif() or is_finite(_place.x)) and e._pose != null and is_finite(h) and e._zone != null:
		var p := position_mob(h)
		var rb: Vector2 = e._relevement(Vector2(e._pose.n, e._pose.e), p)
		var cap: float = e._mesure.cap_vrai if e._cap_valide() else NAN
		textes["Bearing (T)"] = "%05.1f°" % rad_to_deg(rb.x)
		textes["Bearing (R)"] = "%05.1f°" % fposmod(rad_to_deg(rb.x - cap), 360.0) if is_finite(cap) else ""
		textes["Range"] = "%.2f NM" % (rb.y / MILLE)
		textes["Elapsed Time"] = Route.texte_hms(h - float(mob["debut"])) if mob_actif() else ""
		var ll := Geo.wgs84_depuis_plan_f64(p.x, p.y, e._zone.centre_lat, e._zone.centre_lon)
		textes["Latitude"] = e._latitude(ll[0])
		textes["Longitude"] = e._longitude(ll[1])
	return textes


func _maj_mob() -> void:
	if not _ui.has("mob"):
		return
	var champs: Dictionary = _ui["mob"]
	var textes := _textes_mob() if not _edition else _textes_edition
	for cle: String in champs:
		var t := str(textes.get(cle, ""))
		if champs[cle] is LineEdit:
			if (champs[cle] as LineEdit).text.is_empty():
				(champs[cle] as LineEdit).text = t
		else:
			(champs[cle] as Label).text = t if not t.is_empty() else "---"


## Manual Edit, Done (UG 5-42, 5-43) : champs comparés aux valeurs montrées à l'entrée en édition ; relèvement ou distance
## changés : marque à ce relèvement et cette distance de O ; temps écoulé seul : marque sur la trace du navire à cet
## instant, plus la dérive depuis (sans trace à cet instant : message, marque inchangée).
func _valider_edition() -> void:
	var champs: Dictionary = _ui["mob"]
	var h: float = e._heure_etat
	var brg := (champs["Bearing (T)"] as LineEdit).text.strip_edges()
	var dist := (champs["Range"] as LineEdit).text.strip_edges()
	var temps := (champs["Elapsed Time"] as LineEdit).text.strip_edges()
	var change_rb := brg != str(_textes_edition.get("Bearing (T)", "")) or dist != str(_textes_edition.get("Range", ""))
	if change_rb and e._pose != null:
		var a: float = deg_to_rad(brg.trim_suffix("°").to_float()) - e._convergence()
		var p := Vector2(e._pose.n, e._pose.e) + Vector2(cos(a), sin(a)) * dist.trim_suffix("NM").strip_edges().to_float() \
				* MILLE
		mob["n"] = p.x
		mob["e"] = p.y
		mob["heure"] = h
	elif temps != str(_textes_edition.get("Elapsed Time", "")):
		var morceaux := temps.split(":")
		var ecoule := NAN
		if morceaux.size() == 3:
			ecoule = morceaux[0].to_float() * 3600.0 + morceaux[1].to_float() * 60.0 + morceaux[2].to_float()
		var p := _sur_trace(h - ecoule) if is_finite(ecoule) and ecoule >= 0.0 else Vector2(NAN, NAN)
		if is_finite(p.x):
			mob["n"] = p.x
			mob["e"] = p.y
			mob["heure"] = h - ecoule
			mob["debut"] = h - ecoule
		else:
			e._routes._info.title = "Man Overboard"
			e._routes._info.dialog_text = "No own ship history at this elapsed time."
			e._routes._info.popup_centered()
	_edition = false
	_textes_edition.clear()
	_remplir_mob()
	e._dessus.queue_redraw()


## Position de O à l'heure `t` sur la trace principale (interpolée) ; NAN hors de la trace.
func _sur_trace(t: float) -> Vector2:
	var trace: PackedVector3Array = e._trace
	for k in range(1, trace.size()):
		if trace[k].z >= t and trace[k - 1].z <= t:
			var f := (t - trace[k - 1].z) / maxf(trace[k].z - trace[k - 1].z, 1e-6)
			return Vector2(lerpf(trace[k - 1].x, trace[k].x, f), lerpf(trace[k - 1].y, trace[k].y, f))
	return Vector2(NAN, NAN)


# --- Essais ----------------------------------------------------------------------------------------------------------

## --ecdis-essai : mob=<h> (bouton MOB à l'heure h de simulation), evenement=<h> (Add Event à l'heure h, répétable),
## trace_capteur=<gps1|gps2|dr> (trace du capteur cochée) ; vrai si la clé est d'ici.
func essai(cle: String, valeur: String) -> bool:
	match cle:
		"mob":
			_essai_mob = valeur.to_float()
		"evenement":
			_essai_evenements.append(valeur.to_float())
		"trace_capteur":
			sources[valeur] = true
		_:
			return false
	return true
