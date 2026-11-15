# ETDEL © 2026 — Phileas ECDIS : routes à l'écran (préparation, suivi, dessin, page CID Route, fenêtres CID)
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, « UG c-p ») ; calculs : poste/ecdis/route_ecdis.gd.
# - Menu Routes (UG 8-1) : Monitor Route, ETA Calculator, Route ETA, Required Speed, Edit Route, Route Status, Route
#   Display Settings ; bouton de l'Upper Toolbar « No Route Loaded » / « Route MON: <nom> » (UG 2-7, 8-2, 8-5).
# - Edit Route (UG 8-9 à 8-19), onglets Route et WPT ; Route Editor Table (UG 8-26 à 8-29). Sur la carte, fenêtre
#   ouverte : clic droit Add Waypoint, Add Waypoint to Beginning, Insert New Waypoint (sur une branche), Delete Waypoint
#   (sur un point) (UG 8-5 à 8-8) ; point tiré à la souris ; rayon réglé en tirant la pastille du milieu de l'arc
#   (UG 8-8).
# - Dessin (UG 8-3, 8-7, 8-14, 8-36, 8-49) : branches en tirets fins, chemin prévu (droites et arcs) en tirets épais,
#   cercles des points, lignes de barre, couloir XTD en traits rouges fins ; route en préparation APLRT, surveillée
#   PLRTE (« monitor colour (red) »), point choisi et ses branches en rose (« editable colour (pink) »).
# - Suivi : Monitor Route (onglets Route avec Settings, Dngrs, CPs), Route Status (UG 8-43), page CID Route (UG 12-8),
#   fenêtres CID Bearing to Wheelover et Steering Mode & Route Info (UG 12-1, 12-3).
# - Étape 4 : onglets Dngrs (UG 8-20 à 8-22, 8-37 ; calculs : poste/ecdis/dangers_ecdis.gd) et CPs (UG 8-23 à 8-25,
#   8-38) d'Edit Route et de Monitor Route ; alertes de la route surveillée (`alertes`, poste/ecdis/alertes_ecdis.gd).
# La route reste propre à cette fenêtre ECDIS : ni pilote automatique, ni serveur.
extends RefCounted

const Route := preload("res://poste/ecdis/route_ecdis.gd")
const Dangers := preload("res://poste/ecdis/dangers_ecdis.gd")
const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Geo := preload("res://socle/geo.gd")
const ThemeEcdis := preload("res://poste/ecdis/theme_ecdis.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")

const NOEUD := Route.NOEUD
const MILLE := Route.MILLE
## Couleurs S-52 (OpenCPN 5.14.2, s57data/chartsymbols.xml : DAY_BRIGHT, DUSK, NIGHT) : PLRTE route surveillée, APLRT
## route en préparation (orange des figures UG 8-3 et 8-49).
const PLRTE := [Color8(220, 64, 37), Color8(73, 21, 12), Color8(66, 19, 11)]
const APLRT := [Color8(235, 125, 54), Color8(75, 38, 19), Color8(52, 28, 12)]
## Couleur d'édition : moyenne des pixels magenta de la figure UG 8-3 (165, 0, 165 à 170, 0, 170), ESTIME ; atténuée en
## Dusk et Night comme l'interface.
const ROSE := Color8(170, 0, 170)
## Symboles (ESTIME d'après les figures UG 8-3 et 8-49) : rayon du cercle d'un point, demi-ligne de barre, tirets (px)
## des branches et du chemin prévu, rayon de prise à la souris.
const CERCLE_MM := 2.0
const WOL_MM := 3.0
const TIRETS_BRANCHE := Vector2(4.0, 4.0)
const TIRETS_CHEMIN := Vector2(10.0, 5.0)
const PRISE := 9.0
const PAS_ARC := 0.05                          # rad entre deux points d'un arc dessiné
enum {CTX_AJOUTER = 100, CTX_AJOUTER_DEBUT, CTX_INSERER, CTX_SUPPRIMER, CTX_SUPPRIMER_CP}
## Points critiques (figures UG 8-23, 8-38, ESTIME) : côté du carré choisi et des autres (mm) ; rose du point choisi.
const CP_MM := 2.6
const CP_PETIT_MM := 1.6
const FONCTIONS := ["edit", "table", "monitor", "statut", "affichage_route", "btw", "steering", "eta", "route_eta",
		"vitesse_requise"]

## Écran ECDIS (poste/ecdis/ecran_ecdis.gd), non typé : pas de préchargement circulaire.
var e

## Route Display Settings (UG 8-49), gardés avec les réglages de l'écran.
var etiquettes_wpt := true
var etiquettes_wol := false
var relevements := false
var vitesses := false
var lignes_xtd := true
var wol_parallele := false

## Route en préparation ({} : aucune), sa géométrie, modifiée depuis l'enregistrement, point choisi, ETD.
var edition := {}
var modifiee := false
var _avant_reglage := []                       # [edition, modifiee] au début d'un réglage à la boule
var choisi := -1
var _geo_e := {}
var _etd := NAN
var _chemin_e := ""                            # fichier de la route en préparation ("" : jamais enregistrée)
## Route surveillée ({} : aucune), sa géométrie, état du suivi (clés de Route.suivi_neuf) et dernières grandeurs.
var surveillee := {}
var _chemin_s := ""
var _geo_s := {}
var _etat_s := {}
var suivi := {}
var _dessin_e := {}
var _dessin_s := {}
var _glisse := ""
var _glisse_k := -1
var _journal_ms := 0
var _texte_journal := ""
var _essai_journal := false

var _f := {}                                   # fonction → fenêtre (PanelContainer)
var _ui := {}                                  # clé → contrôle
var _cellules: Array = []                      # Route Editor Table : [ligne][colonne] → LineEdit
var _dialogue: ConfirmationDialog
var _info: AcceptDialog
var _ne_pas: Button = null
var _apres_dialogue := Callable()
var _sans_enregistrer := Callable()
var _mode_liste := ""
var _liste_routes: Array = []
## Étape 4 : dangers de la route (UG 8-20, 8-37) : régions et résultat du contrôle, en préparation (e) et surveillée (s),
## refaits quand la route ou l'index de la carte change ; réglages des onglets Dngrs.
var _dangers := {"e": [], "s": []}
var _regions := {"e": [], "s": []}
var _cle_dangers := {"e": "", "s": ""}
var _sale := {"e": true, "s": true}
var _controle_ms := 0
var montrer_regions := {"e": false, "s": false}
var lister_prudence := {"e": true, "s": true}
## Points critiques : choisi en préparation et en suivi (UG 8-23, 8-38).
var cp_choisi := -1
var cp_suivi := -1
## Monitor Route, Settings (UG 8-34) : Wheelover Notifications (cochée, ESTIME), Course Difference Limit 25,0°.
var avis_virage := true
var limite_ecart_cap := 25.0
var _arrete := false                           # Route Monitoring Stopped : suivi perdu après avoir suivi
var _suivait := false
var _wol_avant := -1
var _cps_avant := {}
var _essai_danger := ""                        # --ecdis-essai route_danger=e|s
var _choix_dn := {"e": "", "s": ""}            # danger choisi dans l'onglet Dngrs (rang du segment|genre|rang)


# --- Construction -----------------------------------------------------------------------------------------------------

func construire() -> void:
	_dialogue = ConfirmationDialog.new()
	_dialogue.theme = e._theme_popups
	_dialogue.confirmed.connect(func() -> void:
		if _apres_dialogue.is_valid():
			_apres_dialogue.call())
	_dialogue.custom_action.connect(func(_action: StringName) -> void:
		_dialogue.hide()
		if _sans_enregistrer.is_valid():
			_sans_enregistrer.call())
	e.add_child(_dialogue)
	_info = AcceptDialog.new()
	_info.theme = e._theme_popups
	e.add_child(_info)
	_construire_edition()
	_construire_table()
	_construire_suivi()
	_construire_petites()


func _fenetre(fonction: String, titre: String) -> VBoxContainer:
	var f: Array = e._creer_fenetre(titre, Vector2.ZERO)
	_f[fonction] = f[0]
	_ui["titre_" + fonction] = f[1]
	return f[2]


func _etiquette(parent: Control, texte: String, blanc := false) -> Label:
	var l := Label.new()
	l.text = texte
	if blanc:
		l.theme_type_variation = &"Titre"
	parent.add_child(l)
	return l


func _champ(parent: Control, largeur: float) -> Label:
	var c: Label = e._champ(largeur)
	parent.add_child(c)
	return c


func _bouton(parent: Control, texte: String, action: Callable) -> Button:
	var b: Button = e._bouton_menu(texte)
	b.pressed.connect(action)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(b)
	return b


func _rangee(parent: Control) -> HBoxContainer:
	var r := HBoxContainer.new()
	parent.add_child(r)
	return r


## Champ numérique réglé à la boule (champ_boule_ecdis.gd, UG 8-14, 8-18) ; `suffixe` : unité affichée dans le champ.
func _nombre(parent: Control, mini: float, maxi: float, pas: float, changer: Callable, suffixe := "") -> ChampBoule:
	var s := ChampBoule.new()
	s.ecran = e
	s.min_value = mini
	s.max_value = maxi
	s.step = pas
	s.suffix = suffixe
	s.value_changed.connect(changer)
	# Réglage annulé (clic droit) : la route revient telle qu'elle était au début du réglage, point par point (une valeur
	# de l'onglet Route a pu écraser toutes les branches, le taux recalcule le rayon), et « modifiée » aussi.
	s.reglage_commence.connect(func() -> void: _avant_reglage = [edition.duplicate(true), modifiee])
	s.reglage_fini.connect(func(annule: bool) -> void:
		if annule and not _avant_reglage.is_empty() and edition != _avant_reglage[0]:
			edition = _avant_reglage[0]
			_modifier()
			modifiee = _avant_reglage[1]
			_maj_noms()
		_avant_reglage = [])
	parent.add_child(s)
	return s


## Champ de saisie : la saisie reste liée au point choisi quand le champ a pris le focus ; elle est appliquée (valider(texte,
## rang)) à la validation ou à la perte du focus, seulement si le texte a changé (sinon ni arrondi ni route modifiée).
func _saisie(parent: Control, largeur: float, valider: Callable) -> LineEdit:
	var l := LineEdit.new()
	l.custom_minimum_size = Vector2(largeur, 0.0)
	l.focus_entered.connect(func() -> void:
		l.set_meta("k", choisi)
		l.set_meta("texte", l.text))
	var appliquer := func() -> void:
		if l.text == str(l.get_meta("texte", "")):
			return
		l.set_meta("texte", l.text)
		valider.call(l.text, int(l.get_meta("k", choisi)))
	l.text_submitted.connect(func(_t: String) -> void: appliquer.call())
	l.focus_exited.connect(appliquer)
	parent.add_child(l)
	return l


## Edit Route (UG 8-9 à 8-25) : onglets Route, WPT, Dngrs et CPs.
func _construire_edition() -> void:
	var corps := _fenetre("edit", "Edit Route")
	var onglets := _onglets(corps)
	_ui["onglets"] = onglets
	var r := VBoxContainer.new()
	r.name = "Route"
	onglets.add_child(r)
	_etiquette(r, "Route", true)
	_ui["nom_r"] = _champ(r, 240.0)
	var g := GridContainer.new()
	g.columns = 2
	r.add_child(g)
	_bouton(g, "Save", _enregistrer)
	_ui["err_r"] = _bouton(g, "No Errors", _montrer_erreurs)
	_bouton(g, "Save As", func() -> void: _ouvrir_nom())
	_bouton(g, "Open", func() -> void: _garder_puis(func() -> void: _ouvrir_liste("ouvrir")))
	_bouton(g, "Clear / New", func() -> void: _garder_puis(_effacer))
	_bouton(g, "Delete", func() -> void: _ouvrir_liste("supprimer"))
	_bouton(g, "Editor Table", func() -> void: ouvrir("table"))
	var inverser := func() -> void:
		edition = Route.inverser(edition)
		_chemin_e = ""                            # route inversée sans nom (UG 8-13)
		choisi = -1
		_modifier()
	_bouton(g, "Reverse", func() -> void:
		if not edition.is_empty():
			_garder_puis(inverser))
	_etiquette(r, "Total Distance and Duration", true)
	var l := _rangee(r)
	_ui["dist_r"] = _champ(l, 110.0)
	_ui["duree_r"] = _champ(l, 110.0)
	for cle: String in ["ETD", "ETA", "Time Zone", "Average Speed"]:
		l = _rangee(r)
		var t := _etiquette(l, cle)
		t.custom_minimum_size = Vector2(100.0, 0.0)
		_ui[cle] = _champ(l, 150.0)
	(_ui["Time Zone"] as Label).text = "UTC"
	_etiquette(r, "XTD Limits", true)
	l = _rangee(r)
	_ui["xtd_b_r"] = _nombre(l, 0.0, Route.XTD_MAX, 1.0, func(v: float) -> void: _toutes_branches("xtd_babord", v), "m")
	_etiquette(l, "PORT")
	_ui["xtd_t_r"] = _nombre(l, 0.0, Route.XTD_MAX, 1.0, func(v: float) -> void: _toutes_branches("xtd_tribord", v), "m")
	_etiquette(l, "STBD")
	l = _rangee(r)
	_etiquette(l, "Planned Speed")
	_ui["v_r"] = _nombre(l, 0.1, Route.VITESSE_MAX / NOEUD, 0.1, func(v: float) -> void:
		_toutes_branches("vitesse", v * NOEUD), "kn")
	for cle: String in ["description", "notes"]:
		_etiquette(r, cle.capitalize(), true)
		var champ := LineEdit.new()
		champ.custom_minimum_size = Vector2(240.0, 0.0)
		champ.text_changed.connect(func(t: String) -> void:
			if not edition.is_empty() and str(edition[cle]) != t:
				edition[cle] = t
				modifiee = true
				_maj_noms())
		r.add_child(champ)
		_ui[cle] = champ
	var w := VBoxContainer.new()
	w.name = "WPT"
	onglets.add_child(w)
	_etiquette(w, "Route", true)
	_ui["nom_w"] = _champ(w, 240.0)
	l = _rangee(w)
	_bouton(l, "Save", _enregistrer)
	_ui["err_w"] = _bouton(l, "No Errors", _montrer_erreurs)
	_etiquette(w, "Waypoint", true)
	l = _rangee(w)
	_bouton(l, "<", func() -> void: _choisir(choisi - 1))
	_ui["label"] = _saisie(l, 130.0, func(t: String, k: int) -> void:
		if k >= 0 and k < _nombre_points() and str(edition["points"][k]["nom"]) != t.strip_edges():
			edition["points"][k]["nom"] = t.strip_edges()
			_modifier())
	_bouton(l, ">", func() -> void: _choisir(choisi + 1))
	l = _rangee(w)
	_bouton(l, "<<", func() -> void: _choisir(0))
	_bouton(l, "New", _nouveau_point)
	_bouton(l, "Delete", func() -> void:
		if _point_choisi():
			_supprimer_point(choisi))
	_bouton(l, ">>", func() -> void: _choisir(_nombre_points() - 1))
	l = _rangee(w)
	var ll := VBoxContainer.new()
	l.add_child(ll)
	_ui["lat"] = _saisie(ll, 150.0, func(t: String, k: int) -> void: _saisir_position(t, false, k))
	_ui["lon"] = _saisie(ll, 150.0, func(t: String, k: int) -> void: _saisir_position(t, true, k))
	_bouton(l, "Goto", func() -> void:
		if _point_choisi():
			_centrer_sur(edition["points"][choisi]))
	for cote: String in ["a", "d"]:
		_etiquette(w, "Approaching Leg" if cote == "a" else "Departing Leg", true)
		l = _rangee(w)
		_ui[cote + "_dist"] = _champ(l, 110.0)
		_ui[cote + "_brg"] = _champ(l, 110.0)
		l = _rangee(w)
		_champ(l, 110.0).text = "Rhumb Line"
		var c := cote
		_ui[cote + "_v"] = _nombre(l, 0.1, Route.VITESSE_MAX / NOEUD, 0.1, func(v: float) -> void:
			_regler_branche(c, "vitesse", v * NOEUD), "kn")
		l = _rangee(w)
		_etiquette(l, "XTD Limits").custom_minimum_size = Vector2(80.0, 0.0)
		var limites := VBoxContainer.new()
		l.add_child(limites)
		var lb := _rangee(limites)
		_ui[cote + "_xb"] = _nombre(lb, 0.0, Route.XTD_MAX, 1.0, func(v: float) -> void: _regler_branche(c, "xtd_babord", v),
				"m")
		_etiquette(lb, "PORT")
		var lt := _rangee(limites)
		_ui[cote + "_xt"] = _nombre(lt, 0.0, Route.XTD_MAX, 1.0, func(v: float) -> void: _regler_branche(c, "xtd_tribord", v),
				"m")
		_etiquette(lt, "STBD")
		if cote == "a":
			_etiquette(w, "Turn", true)
			l = _rangee(w)
			_ui["rayon"] = _nombre(l, 0.0, Route.RAYON_MAX / MILLE, 0.01, func(v: float) -> void:
				if _point_choisi():
					edition["points"][choisi]["rayon"] = v * MILLE
					_modifier(), "NM")
			# Taux de giration prévu = vitesse de la branche d'arrivée / rayon ; le régler change le rayon (UG 8-18).
			_ui["rot"] = _nombre(l, 1.0, 1200.0, 1.0, func(v: float) -> void:
				if _point_choisi():
					var p: Dictionary = edition["points"][choisi]
					p["rayon"] = clampf(float(p["vitesse"]) / deg_to_rad(v / 60.0), 0.0, Route.RAYON_MAX)
					_modifier(), "°/min")
			l = _rangee(w)
			_etiquette(l, "Speed")
			_ui["v_virage"] = _champ(l, 80.0)
			_champ(l, 80.0).text = "No change"       # vitesse du virage = vitesse de la branche d'arrivée (UG 8-18)
	_construire_dangers(onglets, "e")
	_construire_cps(onglets, "e")


## Onglet Dngrs (UG 8-20, 8-21, 8-37) : nom de la route, arbre des branches et virages (Dangers, Cautions), flèches et
## Description, Settings (Display Safety Regions, List Cautions). Highlight Safety Contour et Highlight NAV Hazards de
## la route : non faits (dessin de la notice sans règle écrite).
func _construire_dangers(onglets: TabContainer, q: String) -> void:
	var d := VBoxContainer.new()
	d.name = "Dngrs"
	onglets.add_child(d)
	_etiquette(d, "Route", true)
	_ui["dn_nom_" + q] = _champ(d, 240.0)
	_etiquette(d, "(Excludes Temp Route)")
	if q == "s":
		_bouton(d, "Show Present Leg or Turn", _montrer_segment_present)
	var arbre := Tree.new()
	arbre.hide_root = true
	arbre.custom_minimum_size = Vector2(240.0, 140.0)
	arbre.focus_mode = Control.FOCUS_NONE
	arbre.item_selected.connect(func() -> void: _choisir_danger(q))
	d.add_child(arbre)
	_ui["dn_arbre_" + q] = arbre
	var l := _rangee(d)
	_bouton(l, "▲", func() -> void: _danger_suivant(q, -1)).size_flags_horizontal = Control.SIZE_FILL
	_etiquette(l, "Description").size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bouton(l, "▼", func() -> void: _danger_suivant(q, 1)).size_flags_horizontal = Control.SIZE_FILL
	var texte: Label = e._zone_texte(Vector2(240.0, 92.0))
	d.add_child(texte)
	_ui["dn_texte_" + q] = texte
	_etiquette(d, "Settings", true)
	for c: Array in [["Display Safety Regions", "montrer_regions"], ["List Cautions", "lister_prudence"]]:
		var case := CheckBox.new()
		case.text = c[0]
		case.focus_mode = Control.FOCUS_NONE
		var cle: String = c[1]
		case.button_pressed = get(cle)[q]
		case.toggled.connect(func(oui: bool) -> void:
			get(cle)[q] = oui
			_maj_dangers(q)
			e._couche_routes.queue_redraw()
			e._enregistrer())
		d.add_child(case)
		_ui["dn_%s_%s" % [cle, q]] = case


## Onglet CPs (UG 8-23 à 8-25 ; suivi : UG 8-38) : route, point critique choisi, position, Goto, déclencheur (Distance
## ou Time), proximité, Alarm ou Warning, Description ; en suivi, DTG et TTG du point choisi.
func _construire_cps(onglets: TabContainer, q: String) -> void:
	var c := VBoxContainer.new()
	c.name = "CPs"
	onglets.add_child(c)
	_etiquette(c, "Route", true)
	_ui["cp_nom_" + q] = _champ(c, 240.0)
	var l := _rangee(c)
	if q == "e":
		_ui["nom_c"] = _ui["cp_nom_e"]
		_bouton(l, "Save", _enregistrer)
		_ui["err_c"] = _bouton(l, "No Errors", _montrer_erreurs)
	else:
		_bouton(l, "Load Route", func() -> void: _ouvrir_liste("surveiller"))
		_bouton(l, "Clear Route", _effacer_surveillee)
	_etiquette(c, "Critical Point", true)
	l = _rangee(c)
	_bouton(l, "<", func() -> void: _choisir_cp(q, _cp(q) - 1)).size_flags_horizontal = Control.SIZE_FILL
	if q == "e":
		_ui["cp_label"] = _saisie(l, 130.0, func(t: String, _k: int) -> void:
			if _cp_ok("e") and str(edition["points_critiques"][cp_choisi]["nom"]) != t.strip_edges():
				edition["points_critiques"][cp_choisi]["nom"] = t.strip_edges()
				_modifier())
	else:
		_ui["cp_label_s"] = _champ(l, 130.0)
	_bouton(l, ">", func() -> void: _choisir_cp(q, _cp(q) + 1)).size_flags_horizontal = Control.SIZE_FILL
	if q == "e":
		l = _rangee(c)
		_bouton(l, "<<", func() -> void: _choisir_cp(q, 0))
		_bouton(l, "New", _nouveau_cp)
		_bouton(l, "Delete", func() -> void:
			if _cp_ok("e"):
				_supprimer_cp(cp_choisi))
		_bouton(l, ">>", func() -> void: _choisir_cp(q, _cps(q).size() - 1))
	l = _rangee(c)
	var ll := VBoxContainer.new()
	l.add_child(ll)
	if q == "e":
		_ui["cp_lat"] = _saisie(ll, 150.0, func(t: String, _k: int) -> void: _saisir_cp(t, false))
		_ui["cp_lon"] = _saisie(ll, 150.0, func(t: String, _k: int) -> void: _saisir_cp(t, true))
	else:
		_ui["cp_lat_s"] = _champ(ll, 150.0)
		_ui["cp_lon_s"] = _champ(ll, 150.0)
	_bouton(l, "Goto", func() -> void:
		if _cp_ok(q):
			_centrer_sur(_cps(q)[_cp(q)]))
	l = _rangee(c)
	_etiquette(l, "Alert Trigger").custom_minimum_size = Vector2(110.0, 0.0)
	if q == "e":
		var o := OptionButton.new()
		o.focus_mode = Control.FOCUS_NONE
		o.get_popup().theme = e._theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
		o.add_item("Distance")
		o.add_item("Time")
		o.item_selected.connect(func(i: int) -> void:
			if _cp_ok("e"):
				var cp: Dictionary = edition["points_critiques"][cp_choisi]
				cp["declencheur"] = "temps" if i == 1 else "distance"
				cp["proximite"] = Route.CP_TEMPS if i == 1 else Route.CP_DISTANCE
				_modifier())
		l.add_child(o)
		_ui["cp_declencheur"] = o
	else:
		_ui["cp_declencheur_s"] = _champ(l, 110.0)
	l = _rangee(c)
	_etiquette(l, "Ownship Proximity").custom_minimum_size = Vector2(110.0, 0.0)
	if q == "e":
		_ui["cp_proximite"] = _nombre(l, 0.0, 99999.0, 1.0, func(v: float) -> void:
			if _cp_ok("e"):
				var cp: Dictionary = edition["points_critiques"][cp_choisi]
				cp["proximite"] = v * (60.0 if str(cp["declencheur"]) == "temps" else 1.0)
				_modifier())
	else:
		_ui["cp_proximite_s"] = _champ(l, 110.0)
	if q == "e":
		var groupe := ButtonGroup.new()
		for k in 2:
			var b := CheckBox.new()
			b.text = "Generate Alarm" if k == 0 else "Generate Warning"
			b.button_group = groupe
			b.focus_mode = Control.FOCUS_NONE
			var alarme := k == 0
			b.pressed.connect(func() -> void:
				if _cp_ok("e"):
					edition["points_critiques"][cp_choisi]["alarme"] = alarme
					_modifier())
			c.add_child(b)
			_ui["cp_alarme%d" % k] = b
	else:
		l = _rangee(c)
		_etiquette(l, "Generates").custom_minimum_size = Vector2(110.0, 0.0)
		_ui["cp_genere_s"] = _champ(l, 110.0)
	_etiquette(c, "Description")
	if q == "e":
		var desc := LineEdit.new()
		desc.custom_minimum_size = Vector2(240.0, 0.0)
		desc.text_submitted.connect(func(t: String) -> void: _decrire_cp(t))
		desc.focus_exited.connect(func() -> void: _decrire_cp(desc.text))
		c.add_child(desc)
		_ui["cp_desc"] = desc
	else:
		_ui["cp_desc_s"] = _champ(c, 240.0)
		_etiquette(c, "Critical Point Status", true)
		for cle: String in ["DTG", "TTG"]:
			l = _rangee(c)
			_etiquette(l, cle).custom_minimum_size = Vector2(60.0, 0.0)
			_ui["cp_" + cle] = _champ(l, 170.0)


## Route Editor Table (UG 8-26 à 8-29) : une ligne par point, données du point et de la branche qui y arrive.
func _construire_table() -> void:
	var corps := _fenetre("table", "Route Editor Table")
	var l := _rangee(corps)
	_ui["nom_t"] = _champ(l, 200.0)
	# Waypoint Data, Leg Data (UG 8-26) : seules les colonnes du point, ou de la branche ; les deux : toutes.
	for cle: String in ["Waypoint Data", "Leg Data"]:
		var case := CheckBox.new()
		case.text = cle
		case.button_pressed = true
		case.focus_mode = Control.FOCUS_NONE
		case.toggled.connect(func(_oui: bool) -> void: _maj_table())
		l.add_child(case)
		_ui[cle] = case
	_bouton(l, "Save", _enregistrer)
	_ui["err_t"] = _bouton(l, "No Errors", _montrer_erreurs)
	_bouton(l, "Add", func() -> void:
		choisi = _nombre_points() - 1
		_nouveau_point())
	_bouton(l, "Insert", _nouveau_point)
	_bouton(l, "Delete", func() -> void:
		if _point_choisi():
			_supprimer_point(choisi))
	_bouton(l, "Reset", func() -> void:
		if _point_choisi():
			var p: Dictionary = edition["points"][choisi]
			var defaut := Route.point(0.0, 0.0)
			for cle: String in ["rayon", "vitesse", "xtd_babord", "xtd_tribord"]:
				p[cle] = defaut[cle]
			_modifier())
	var defile := ScrollContainer.new()
	defile.custom_minimum_size = Vector2(900.0, 240.0)
	corps.add_child(defile)
	var g := GridContainer.new()
	g.columns = 12
	g.add_theme_constant_override("h_separation", 2)     # tableau : cellules serrées, 900 px pour 12 colonnes
	g.add_theme_constant_override("v_separation", 2)
	defile.add_child(g)
	_ui["grille"] = g
	for titre: String in ["WPT", "Latitude", "Longitude", "Radius
NM", "ROT
°/min", "Speed
kn", "XTD P
m", "XTD S
m",
			"Distance
NM", "Bearing
°T", "Leg Time", "ETA"]:
		_etiquette(g, titre, true)


## Monitor Route (UG 8-30 à 8-38) : onglets Route (Leg & Turn, Overall, Settings), Dngrs, CPs.
func _construire_suivi() -> void:
	var fenetre := _fenetre("monitor", "Monitor Route")
	var tabs := _onglets(fenetre)
	_ui["onglets_m"] = tabs
	var corps := VBoxContainer.new()
	corps.name = "Route"
	tabs.add_child(corps)
	_etiquette(corps, "Route", true)
	_ui["nom_m"] = _champ(corps, 260.0)
	var l := _rangee(corps)
	_bouton(l, "Load Route", func() -> void: _ouvrir_liste("surveiller"))
	_bouton(l, "Clear Route", _effacer_surveillee)
	_etiquette(corps, "Ship State", true)
	_ui["etat_m"] = _champ(corps, 260.0)
	l = _rangee(corps)
	_etiquette(l, "XTD").custom_minimum_size = Vector2(90.0, 0.0)
	_ui["xtd_m"] = _champ(l, 160.0)
	l = _rangee(corps)
	_etiquette(l, "XTD Limits").custom_minimum_size = Vector2(90.0, 0.0)
	_ui["lim_b"] = _champ(l, 60.0)
	_etiquette(l, "PORT")
	_ui["lim_t"] = _champ(l, 60.0)
	_etiquette(l, "STBD")
	l = _rangee(corps)
	_etiquette(l, "To WPT").custom_minimum_size = Vector2(90.0, 0.0)
	var vers := OptionButton.new()
	vers.focus_mode = Control.FOCUS_NONE
	vers.get_popup().theme = e._theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
	vers.custom_minimum_size = Vector2(160.0, 0.0)
	vers.item_selected.connect(func(i: int) -> void:
		if surveillee.is_empty():
			return
		_etat_s = Route.suivi_neuf()
		_etat_s["branche"] = vers.get_item_id(i) - 1
		_etat_s["manuel"] = true
		maj_etat())
	l.add_child(vers)
	_ui["vers"] = vers
	var onglets := _onglets(corps)
	for page: Array in [["Leg & Turn", ["Leg Bearing", "Leg DWOL", "Leg TWOL", "Turn Radius", "Plan ROT", "Planned SPD",
			"Present SPD", "Required ROT", "ETA", "Time Zone", "Next Leg BRG", "Next Leg DIST"]], ["Overall", ["Distance To Go",
			"Time To Go", "Overall ETA", "Overall Time Zone", "Route Distance", "Duration", "Avg Speed", "Modified",
			"Description"]]]:
		var g := GridContainer.new()
		g.name = page[0]
		g.columns = 2
		onglets.add_child(g)
		for cle: String in page[1]:
			var libelle := _etiquette(g, cle.trim_prefix("Overall ").trim_prefix("Route ") if cle != "Overall ETA" else "ETA")
			libelle.custom_minimum_size = Vector2(110.0, 0.0)
			_ui["m:" + cle] = _champ(g, 170.0)
	# Settings (UG 8-34) : Wheelover Notifications, Course Difference Limit ; Backup Navigator Alarm et Req ROT
	# Difference Limit non faits (ni second officier appelé, ni pilote en track control).
	var reglages := VBoxContainer.new()
	reglages.name = "Settings"
	onglets.add_child(reglages)
	var avis := CheckBox.new()
	avis.text = "Wheelover Notifications"
	avis.focus_mode = Control.FOCUS_NONE
	avis.button_pressed = avis_virage
	avis.toggled.connect(func(oui: bool) -> void:
		avis_virage = oui
		e._enregistrer())
	reglages.add_child(avis)
	_ui["avis_virage"] = avis
	l = _rangee(reglages)
	_etiquette(l, "Course Difference Limit").custom_minimum_size = Vector2(150.0, 0.0)
	_ui["limite_ecart"] = _nombre(l, 1.0, 90.0, 0.1, func(v: float) -> void:
		limite_ecart_cap = v)                      # enregistré à la fin du réglage (ecran_ecdis.gd, _finir_reglage)
	(_ui["limite_ecart"] as ChampBoule).set_value_no_signal(limite_ecart_cap)
	_etiquette(l, "°")
	_construire_dangers(tabs, "s")
	_construire_cps(tabs, "s")


func _effacer_surveillee() -> void:
	surveillee = {}
	suivi = {}
	_dessin_s = {}
	_dangers["s"] = []
	_regions["s"] = []
	_oublier_choix_danger("s")
	_arrete = false
	_suivait = false
	cp_suivi = -1
	_maj_suivi()
	_maj_dangers("s")
	_maj_cps("s")
	e._couche_routes.queue_redraw()
	e._redessiner_barres()


## Route Status (UG 8-43), Route Display Settings (UG 8-49), liste des routes, nom, fenêtres CID, ETA Calculator, Route
## ETA, Required Speed (UG 8-39 à 8-42).
func _construire_petites() -> void:
	var corps := _fenetre("statut", "Route Status")
	var g := GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	for cle: String in ["Name", "Route Progress", "XTD", "DWOL", "TWOL", "ETA"]:
		_etiquette(g, cle).custom_minimum_size = Vector2(110.0, 0.0)
		_ui["s:" + cle] = _champ(g, 190.0)
	corps = _fenetre("affichage_route", "Route Display Settings")
	_etiquette(corps, "Routes", true)
	var monitor := CheckBox.new()
	monitor.text = "Display Monitored Route"
	monitor.button_pressed = true
	monitor.disabled = true
	corps.add_child(monitor)
	var cases := [["Show waypoint labels", "etiquettes_wpt"], ["Show wheelover labels", "etiquettes_wol"],
			["Show leg bearings", "relevements"], ["Show planned speeds", "vitesses"], ["Show XTD Alarm Lines", "lignes_xtd"]]
	for i in cases.size():
		if i == 1:
			_etiquette(corps, "Wheelover type", true)
			var groupe := ButtonGroup.new()
			for k in 2:
				var b := CheckBox.new()
				b.text = "Parallel to next leg" if k == 0 else "Perpendicular to leg"
				b.button_group = groupe
				b.button_pressed = wol_parallele == (k == 0)
				b.focus_mode = Control.FOCUS_NONE
				var parallele := k == 0
				b.pressed.connect(func() -> void: _regler_affichage("wol_parallele", parallele))
				corps.add_child(b)
				_ui["wol%d" % k] = b
		var c := CheckBox.new()
		c.text = cases[i][0]
		c.focus_mode = Control.FOCUS_NONE
		var cle: String = cases[i][1]
		c.toggled.connect(func(oui: bool) -> void: _regler_affichage(cle, oui))
		corps.add_child(c)
		_ui["a:" + cle] = c
	corps = _fenetre("liste", "Open Route")
	var liste := ItemList.new()
	liste.custom_minimum_size = Vector2(330.0, 160.0)
	liste.item_selected.connect(func(i: int) -> void:
		(_ui["desc_liste"] as Label).text = str(_liste_routes[i]["description"]))
	liste.item_activated.connect(func(_i: int) -> void: _valider_liste())
	corps.add_child(liste)
	_ui["liste"] = liste
	_etiquette(corps, "Description", true)
	_ui["desc_liste"] = _champ(corps, 330.0)
	var l := _rangee(corps)
	_bouton(l, "OK", _valider_liste)
	_bouton(l, "Cancel", func() -> void: (_f["liste"] as Control).visible = false)
	corps = _fenetre("nom", "Save Route As")
	_etiquette(corps, "Route Name")
	_ui["nom_saisi"] = LineEdit.new()
	(_ui["nom_saisi"] as LineEdit).custom_minimum_size = Vector2(260.0, 0.0)
	(_ui["nom_saisi"] as LineEdit).text_submitted.connect(func(_t: String) -> void: _valider_nom())
	corps.add_child(_ui["nom_saisi"])
	l = _rangee(corps)
	_bouton(l, "OK", _valider_nom)
	_bouton(l, "Cancel", func() -> void: (_f["nom"] as Control).visible = false)
	corps = _fenetre("btw", "Bearing to Wheelover")
	l = _rangee(corps)
	_ui["btw_l"] = _etiquette(l, "RL bearing for W")
	_ui["btw"] = _champ(l, 80.0)
	corps = _fenetre("steering", "Steering Mode & Route Info")
	var dessin := Control.new()
	dessin.custom_minimum_size = Vector2(560.0, 360.0)
	dessin.draw.connect(func() -> void: _dessiner_steering(dessin))
	corps.add_child(dessin)
	_ui["steering"] = dessin
	corps = _fenetre("eta", "ETA Calculator")
	l = _rangee(corps)
	_etiquette(l, "WPT").custom_minimum_size = Vector2(80.0, 0.0)
	_ui["eta_wpt"] = _choix_point(l, func() -> void: _maj_calculs(true))
	for cle: Array in [["Distance", "NM", 0.0, 9999.0, 0.1], ["Speed", "kn", 0.0, 99.0, 0.1]]:
		l = _rangee(corps)
		_etiquette(l, cle[0]).custom_minimum_size = Vector2(80.0, 0.0)
		_ui["eta_" + str(cle[0])] = _nombre(l, cle[2], cle[3], cle[4], func(_v: float) -> void: _maj_calculs(false))
		_etiquette(l, cle[1])
	for cle: String in ["Time", "ETA"]:
		l = _rangee(corps)
		_etiquette(l, cle).custom_minimum_size = Vector2(80.0, 0.0)
		_ui["eta_" + cle] = _champ(l, 170.0)
	corps = _fenetre("route_eta", "Route ETA")
	l = _rangee(corps)
	_etiquette(l, "WPT").custom_minimum_size = Vector2(80.0, 0.0)
	_ui["re_wpt"] = _choix_point(l, func() -> void: _maj_calculs(false))
	_ui["re_dist"] = _champ(l, 90.0)
	for cle: Array in [["Present Leg", ["SOG", "Planned", "Manual"]], ["Future Legs", ["Planned", "Manual"]]]:
		_etiquette(corps, cle[0], true)
		l = _rangee(corps)
		var o := OptionButton.new()
		o.focus_mode = Control.FOCUS_NONE
		o.get_popup().theme = e._theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
		for t: String in cle[1]:
			o.add_item(t)
		o.item_selected.connect(func(_i: int) -> void: _maj_calculs(false))
		l.add_child(o)
		_ui["re_mode_" + str(cle[0])] = o
		_ui["re_v_" + str(cle[0])] = _nombre(l, 0.0, 99.0, 0.1, func(_v: float) -> void: _maj_calculs(false))
		_etiquette(l, "kn")
	l = _rangee(corps)
	_etiquette(l, "ETA").custom_minimum_size = Vector2(80.0, 0.0)
	_ui["re_eta"] = _champ(l, 170.0)
	corps = _fenetre("vitesse_requise", "Required Speed")
	l = _rangee(corps)
	_etiquette(l, "WPT").custom_minimum_size = Vector2(90.0, 0.0)
	_ui["rs_wpt"] = _choix_point(l, func() -> void: _maj_calculs(false))
	_ui["rs_dist"] = _champ(l, 90.0)
	l = _rangee(corps)
	_etiquette(l, "Desired ETA").custom_minimum_size = Vector2(90.0, 0.0)
	_ui["rs_eta"] = _saisie(l, 170.0, func(_t: String, _k: int) -> void: _maj_calculs(false))
	_etiquette(l, "UTC")
	l = _rangee(corps)
	_etiquette(l, "Calculated").custom_minimum_size = Vector2(90.0, 0.0)
	_ui["rs_v"] = _champ(l, 170.0)


## Onglets du thème (comme ceux du CID : onglet choisi un ton plus clair, page sans cadre).
func _onglets(parent: Control) -> TabContainer:
	var onglets := TabContainer.new()
	parent.add_child(onglets)
	return onglets


func _choix_point(parent: Control, changer: Callable) -> OptionButton:
	var o := OptionButton.new()
	o.focus_mode = Control.FOCUS_NONE
	o.get_popup().theme = e._theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
	o.custom_minimum_size = Vector2(150.0, 0.0)
	o.item_selected.connect(func(_i: int) -> void: changer.call())
	parent.add_child(o)
	return o


# --- Interface avec l'écran -------------------------------------------------------------------------------------------

## Fonction du menu Routes ou des fenêtres CID ; faux si elle n'est pas d'ici.
func ouvrir(fonction: String) -> bool:
	if not fonction in FONCTIONS:
		return false
	var f: PanelContainer = _f[fonction]
	if not f.has_meta("placee"):                  # première ouverture : place de départ (le coin (0, 0) est atteignable)
		f.set_meta("placee", true)
		var i := FONCTIONS.find(fonction)
		f.position = Vector2(e._l_panneau + 40.0 + 40.0 * i, e.H_HAUT + 40.0 + 24.0 * i)
	f.visible = true
	if fonction in ["edit", "monitor"]:
		_synchroniser()
		var q := "e" if fonction == "edit" else "s"
		_maj_dangers(q)
		_maj_cps(q)
	match fonction:
		"edit", "table":
			_maj_edition()
		"affichage_route":
			for cle: String in ["etiquettes_wpt", "etiquettes_wol", "relevements", "vitesses", "lignes_xtd"]:
				(_ui["a:" + cle] as CheckBox).set_pressed_no_signal(get(cle))
			(_ui["wol0"] as CheckBox).set_pressed_no_signal(wol_parallele)
			(_ui["wol1"] as CheckBox).set_pressed_no_signal(not wol_parallele)
		"eta", "route_eta", "vitesse_requise":
			_remplir_choix()
			_maj_calculs(fonction == "eta")
			if fonction == "vitesse_requise" and is_finite(float(suivi.get("duree_reste", NAN))):
				(_ui["rs_eta"] as LineEdit).text = _texte_date(_utc() + float(suivi["duree_reste"]))
				_maj_calculs(false)
		_:
			_maj_suivi()
	_garder_dans_ecran(f)
	e._couche_routes.queue_redraw()
	return true


## Fenêtre recalée dans l'écran après son dimensionnement, par le bornage commun des fenêtres (ecran_ecdis.gd, _borner).
func _garder_dans_ecran(f: PanelContainer) -> void:
	f.reset_size()
	e._borner(f)


func basculer(fonction: String) -> void:
	var f: PanelContainer = _f[fonction]
	if f.visible:
		f.visible = false
	else:
		ouvrir(fonction)


func visible(fonction: String) -> bool:
	return (_f[fonction] as Control).visible


## Texte de l'Upper Toolbar (UG 2-7, 8-5).
func texte_bandeau() -> String:
	return "Route MON: %s" % _nom_route(surveillee) if not surveillee.is_empty() else "No Route Loaded"


## Nouvelle géométrie après la description du navire (étrave) ou une autre zone (dessin).
func recalculer() -> void:
	if not edition.is_empty():
		_geo_e = _geometrie(edition)
	if not surveillee.is_empty():
		_geo_s = _geometrie(surveillee)
	_dessin_e = {}
	_dessin_s = {}
	_sale["e"] = true
	_sale["s"] = true
	e._couche_routes.queue_redraw()


func reglages() -> Dictionary:
	return {"route_wpt": etiquettes_wpt, "route_wol": etiquettes_wol, "route_relevements": relevements,
			"route_vitesses": vitesses, "route_xtd": lignes_xtd, "route_wol_parallele": wol_parallele,
			"route_avis_virage": avis_virage, "route_limite_ecart": limite_ecart_cap,
			"route_regions_e": montrer_regions["e"], "route_regions_s": montrer_regions["s"],
			"route_prudence_e": lister_prudence["e"], "route_prudence_s": lister_prudence["s"]}


func lire_reglages(f: ConfigFile) -> void:
	etiquettes_wpt = e._lire(f, "route_wpt", etiquettes_wpt)
	etiquettes_wol = e._lire(f, "route_wol", etiquettes_wol)
	relevements = e._lire(f, "route_relevements", relevements)
	vitesses = e._lire(f, "route_vitesses", vitesses)
	lignes_xtd = e._lire(f, "route_xtd", lignes_xtd)
	wol_parallele = e._lire(f, "route_wol_parallele", wol_parallele)
	avis_virage = e._lire(f, "route_avis_virage", avis_virage)
	limite_ecart_cap = clampf(e._lire(f, "route_limite_ecart", limite_ecart_cap), 1.0, 90.0)
	for q: String in ["e", "s"]:
		montrer_regions[q] = e._lire(f, "route_regions_" + q, montrer_regions[q])
		lister_prudence[q] = e._lire(f, "route_prudence_" + q, lister_prudence[q])


## Cases des réglages remises aux valeurs lues (fenêtres construites avant la lecture des réglages).
func _synchroniser() -> void:
	(_ui["avis_virage"] as CheckBox).set_pressed_no_signal(avis_virage)
	(_ui["limite_ecart"] as ChampBoule).set_value_no_signal(limite_ecart_cap)
	for q: String in ["e", "s"]:
		(_ui["dn_montrer_regions_" + q] as CheckBox).set_pressed_no_signal(montrer_regions[q])
		(_ui["dn_lister_prudence_" + q] as CheckBox).set_pressed_no_signal(lister_prudence[q])


func _regler_affichage(cle: String, valeur: bool) -> void:
	set(cle, valeur)
	_dessin_e = {}
	_dessin_s = {}
	e._couche_routes.queue_redraw()
	e._enregistrer()


## État reçu : suivi de la route surveillée sur les mesures (GPS : position, SOG, COG), fenêtres de suivi.
func maj_etat() -> void:
	if is_nan(_etd) and is_finite(_utc()):
		_etd = _utc()                         # route préparée avant la première heure du GPS
		_maj_edition()
	if surveillee.is_empty():
		suivi = {}
	else:
		var m = e._mesure
		var lat: float = m.lat if m != null else NAN
		var lon: float = m.lon if m != null else NAN
		var sog: float = m.vitesse_fond if m != null else NAN
		var cog: float = m.route_fond if m != null else NAN
		if _etat_s.is_empty():
			_etat_s = Route.suivi_neuf()
		suivi = Route.suivre(surveillee, _geo_s, _etat_s, lat, lon, sog, cog, _avance())
		for cle: String in ["branche", "virage", "fini", "manuel"]:
			_etat_s[cle] = suivi[cle]
		if _essai_journal and (Time.get_ticks_msec() - _journal_ms >= 2000 or str(suivi["texte"]) != _texte_journal):
			_journal_ms = Time.get_ticks_msec()
			_texte_journal = str(suivi["texte"])
			print(("PHILEAS ECDIS route utc=%.2f lat=%.8f lon=%.8f sog=%.5f cog=%.6f etrave=%.2f etat=\"%s\" xtd=%.2f "
					+ "dwol=%.2f twol=%.1f btw=%.3f dist_wpt=%.2f reste=%.2f duree=%.1f") % [
					_utc(), lat, lon, sog, cog, _avance(), suivi["texte"], suivi["xtd"], suivi["dwol"], suivi["twol"],
					rad_to_deg(float(suivi["btw"])), suivi["dist_wpt"], suivi["reste"], suivi["duree_reste"]])
	_maj_suivi()
	controler_dangers()
	if visible("monitor") and not surveillee.is_empty():
		_maj_cps("s")


# --- Préparation ------------------------------------------------------------------------------------------------------

## Distance de la position (O, milieu de Lpp, antenne GPS) à l'étrave, qui prend la ligne de barre (UG 8-7), et avance
## de la ligne de barre sur le début du virage : Lpp/2 (ESTIME : l'étrave sur la ligne, O est à une longueur du début
## du virage, l'erre d'un navire qui met la barre ; « configurable to the ship's turning characteristics », UG 8-3).
func _avance() -> float:
	var d = e._description
	return float(d.Lpp) * 0.5 if d != null and float(d.Lpp) > 0.0 else 0.0


func _nombre_points() -> int:
	return (edition["points"] as Array).size() if not edition.is_empty() else 0


func _point_choisi() -> bool:
	return choisi >= 0 and choisi < _nombre_points()


func _edition_active() -> bool:
	return visible("edit") or visible("table")


func _modifier() -> void:
	modifiee = true
	_geo_e = _geometrie(edition)
	_dessin_e = {}
	_sale["e"] = true
	_oublier_choix_danger("e")
	_maj_edition()
	e._couche_routes.queue_redraw()


## Géométrie de la route (Route.geometrie) et, étape 4, contrôle des points critiques : un point loin de la route est une
## erreur (UG 8-24 : « If a CP is moved away from the route ... Errors »). Sur la route (« on or near the route »,
## UG 8-23) : dans le couloir des limites XTD du chemin prévu ou des branches entières, sommets des virages compris
## (ESTIME) ; une route enregistrée avec un point au sommet d'un virage reste surveillable.
func _geometrie(route: Dictionary) -> Dictionary:
	var geo := Route.geometrie(route, _avance())
	if e._zone == null or not (geo["erreurs"] as PackedStringArray).is_empty():
		return geo
	var regions := Dangers.regions_route(route, geo, e._zone.centre_lat, e._zone.centre_lon, 0.0)
	regions.append_array(Dangers.couloirs_branches(route, e._zone.centre_lat, e._zone.centre_lon))
	var cps: Array = route.get("points_critiques", [])
	var hors := PackedInt32Array()
	for k in cps.size():
		if not Dangers.dans_regions(regions, _plan(float(cps[k]["lat"]), float(cps[k]["lon"]))):
			hors.append(k)
			(geo["erreurs"] as PackedStringArray).append("Critical point %s is off the route" % Route.nom_cp(route, k))
	geo["cps_hors"] = hors
	return geo


func _plan(lat: float, lon: float) -> Vector2:
	var ne := Geo.plan_depuis_wgs84_f64(lat, lon, e._zone.centre_lat, e._zone.centre_lon)
	return Vector2(ne[0], ne[1])


# --- Dangers de la route (UG 8-20 à 8-22, 8-37) -----------------------------------------------------------------------

## Contrôle refait au besoin (route ou carte changée), au plus deux fois par seconde : régions (couloir XTD + ½ B) et
## dangers de chaque branche et de chaque virage.
func controler_dangers(force := false) -> void:
	if e._zone == null or e._veille == null:
		return
	var idx: Dictionary = e._veille.index()
	for q: String in ["e", "s"]:
		var route := edition if q == "e" else surveillee
		var geo := _geo_e if q == "e" else _geo_s
		var cle := "%s|%s" % [e._veille._cle_idx, e._zone.nom]
		if not force and not bool(_sale[q]) and _cle_dangers[q] == cle:
			continue
		if not force and Time.get_ticks_msec() - _controle_ms < 500:
			return
		_controle_ms = Time.get_ticks_msec()
		_sale[q] = false
		_cle_dangers[q] = cle
		var d = e._description
		var demi := float(d.B) * 0.5 if d != null and float(d.B) > 0.0 else 0.0
		var debut := Time.get_ticks_usec()
		_regions[q] = Dangers.regions_route(route, geo, e._zone.centre_lat, e._zone.centre_lon, demi) \
				if not route.is_empty() and not geo.is_empty() else []
		_dangers[q] = Dangers.controler_route(idx, _regions[q])
		var duree := Time.get_ticks_usec() - debut
		_maj_dangers(q)
		if _essai_danger == q and (_dangers[q] as Array).any(func(r: Dictionary) -> bool:
				return not (r["dangers"] as Array).is_empty()):
			_essai_danger = ""
			_danger_suivant(q, 1)
		if montrer_regions[q]:
			e._couche_routes.queue_redraw()
		if _essai_journal:
			var n := 0
			for r: Dictionary in _dangers[q]:
				n += (r["dangers"] as Array).size()
				for t: Dictionary in r["dangers"]:
					print("PHILEAS ECDIS route %s %s : %s %s" % [q, r["nom"], e._veille.type_objet(t["objet"]),
							str(t["position"])])
			print("PHILEAS ECDIS route %s contrôlée : %d segment(s), %d danger(s), %d µs" % [q,
					(_dangers[q] as Array).size(), n, duree])


## Arbre de l'onglet Dngrs (UG 8-20) : segments, puis Dangers et Cautions (List Cautions).
func _maj_dangers(q: String) -> void:
	var arbre: Tree = _ui.get("dn_arbre_" + q)
	if arbre == null:
		return
	var route := edition if q == "e" else surveillee
	(_ui["dn_nom_" + q] as Label).text = str(route.get("nom", "")) if not route.is_empty() else ""
	arbre.clear()
	var racine := arbre.create_item()
	var resultats: Array = _dangers[q]
	for i in resultats.size():
		var r: Dictionary = resultats[i]
		var seg := racine.create_child()
		seg.set_text(0, str(r["nom"]))
		seg.set_metadata(0, "")
		seg.set_selectable(0, false)
		seg.collapsed = (r["dangers"] as Array).is_empty() and (not lister_prudence[q] or (r["prudence"] as Array).is_empty())
		for genre: Array in [["dangers", "Dangers"], ["prudence", "Cautions"]]:
			if genre[0] == "prudence" and not lister_prudence[q]:
				continue
			var liste: Array = r[genre[0]]
			var tete := seg.create_child()
			tete.set_text(0, "%s (%d)" % [genre[1], liste.size()])
			tete.set_metadata(0, "")
			tete.set_selectable(0, false)
			tete.collapsed = liste.is_empty()
			for j in liste.size():
				var it := tete.create_child()
				it.set_text(0, e._veille.type_objet(liste[j]["objet"]))
				var cle := "%d|%s|%d" % [i, genre[0], j]
				it.set_metadata(0, cle)
				it.set_custom_color(0, Color8(240, 80, 70) if genre[0] == "dangers" else Color8(240, 230, 40))
				if cle == str(_choix_dn[q]):
					seg.collapsed = false
					tete.collapsed = false
					it.select(0)               # même danger choisi après un nouveau contrôle
	var t := _danger_de(q, str(_choix_dn[q]))
	(_ui["dn_texte_" + q] as Label).text = e._veille.description(t) if not t.is_empty() else ""
	if not t.is_empty():
		e._veille.choix_route = t                # même danger, géométrie du nouveau contrôle


func _danger_de(q: String, cle: String) -> Dictionary:
	var m := cle.split("|")
	if m.size() != 3:
		return {}
	var resultats: Array = _dangers[q]
	var i := int(m[0])
	var j := int(m[2])
	if i >= resultats.size() or j >= (resultats[i][m[1]] as Array).size():
		return {}
	return resultats[i][m[1]][j]


## Danger choisi de la route q oublié (route effacée, modifiée, autre route) : plus de cadre blanc sur la carte.
func _oublier_choix_danger(q: String) -> void:
	e._veille.choix_route = {}
	e._dessus.queue_redraw()
	_choix_dn[q] = ""


## Danger choisi : montré sur la carte (cadre blanc) et décrit (UG 8-20).
func _choisir_danger(q: String) -> void:
	var it := (_ui["dn_arbre_" + q] as Tree).get_selected()
	if it == null:
		return
	var t := _danger_de(q, str(it.get_metadata(0)))
	if t.is_empty():
		return
	_choix_dn[q] = str(it.get_metadata(0))
	e._veille.choix_route = t
	(_ui["dn_texte_" + q] as Label).text = e._veille.description(t)
	e._dessus.queue_redraw()


## Flèches de l'onglet Dngrs : danger suivant ou précédent de l'arbre (tous segments).
func _danger_suivant(q: String, sens: int) -> void:
	var arbre: Tree = _ui["dn_arbre_" + q]
	var items: Array[TreeItem] = []
	var it := arbre.get_root()
	while it != null:
		it = it.get_next_in_tree()
		if it != null and str(it.get_metadata(0)) != "":
			items.append(it)
	if items.is_empty():
		return
	var i := items.find(arbre.get_selected())
	var choisi_ := items[clampi(i + sens, 0, items.size() - 1)] if i >= 0 else items[0]
	var parent := choisi_.get_parent()
	while parent != null:
		parent.collapsed = false
		parent = parent.get_parent()
	choisi_.select(0)
	arbre.scroll_to_item(choisi_)
	_choisir_danger(q)


## Show Present Leg or Turn (UG 8-37) : segment où se trouve le navire déplié, les autres repliés.
func _montrer_segment_present() -> void:
	var arbre: Tree = _ui["dn_arbre_s"]
	var b := int(suivi.get("vers", -1)) - 1
	if b < 0 or arbre.get_root() == null:
		return
	var nom := ("Turn at W%d" % (b + 1)) if bool(suivi.get("virage", false)) else ("Leg to W%d" % (b + 2))
	var seg := arbre.get_root().get_first_child()
	while seg != null:
		seg.collapsed = seg.get_text(0) != nom
		for tete in seg.get_children():
			tete.collapsed = seg.collapsed
		if not seg.collapsed:
			arbre.scroll_to_item(seg)
		seg = seg.get_next()


# --- Points critiques (UG 8-23 à 8-25, 8-38) ----------------------------------------------------------------------------

func _cps(q: String) -> Array:
	return (edition if q == "e" else surveillee).get("points_critiques", [])


func _cp(q: String) -> int:
	return cp_choisi if q == "e" else cp_suivi


func _cp_ok(q: String) -> bool:
	return _cp(q) >= 0 and _cp(q) < _cps(q).size()


func _choisir_cp(q: String, k: int) -> void:
	var n := _cps(q).size()
	if n == 0:
		return
	if q == "e":
		cp_choisi = clampi(k, 0, n - 1)
	else:
		cp_suivi = clampi(k, 0, n - 1)
	_maj_cps(q)
	e._couche_routes.queue_redraw()


## Onglet CPs en préparation : ouvert, un clic sur la carte crée un point critique (« ADD CRTP », UG 8-23).
func _onglet_cps() -> bool:
	return visible("edit") and (_ui["onglets"] as TabContainer).get_current_tab_control().name == "CPs" \
			and not edition.is_empty()


func _ajouter_cp(lat: float, lon: float) -> void:
	if not edition.has("points_critiques"):
		edition["points_critiques"] = []
	(edition["points_critiques"] as Array).append(Route.point_critique(lat, lon))
	cp_choisi = (edition["points_critiques"] as Array).size() - 1
	_modifier()


## New : point critique sur le chemin prévu au point de route choisi (à défaut le premier) : milieu de l'arc de son
## virage s'il en a un, sinon le point lui-même.
func _nouveau_cp() -> void:
	if _nombre_points() == 0:
		return
	var k := choisi if _point_choisi() else 0
	var p: Dictionary = edition["points"][k]
	var virages: Dictionary = _geo_e.get("virages", {})
	if virages.has(k):
		var m: Array = Array(virages[k]["milieu"])
		_ajouter_cp(float(m[0]), float(m[1]))
	else:
		_ajouter_cp(float(p["lat"]), float(p["lon"]))


func _supprimer_cp(k: int) -> void:
	(edition["points_critiques"] as Array).remove_at(k)
	cp_choisi = mini(k, _cps("e").size() - 1)
	_modifier()


func _saisir_cp(texte: String, longitude: bool) -> void:
	if not _cp_ok("e"):
		return
	var v := Route.lire_angle(texte, longitude)
	var cp: Dictionary = edition["points_critiques"][cp_choisi]
	if is_finite(v) and absf(v - float(cp["lon" if longitude else "lat"])) > 1e-9:
		cp["lon" if longitude else "lat"] = v
		_modifier()
	else:
		_maj_cps("e")


func _decrire_cp(texte: String) -> void:
	if _cp_ok("e") and str(edition["points_critiques"][cp_choisi]["description"]) != texte:
		edition["points_critiques"][cp_choisi]["description"] = texte
		_modifier()


## Onglet CPs (préparation ou suivi) rempli d'après le point choisi.
func _maj_cps(q: String) -> void:
	if not _ui.has("cp_nom_" + q):
		return
	var route := edition if q == "e" else surveillee
	(_ui["cp_nom_" + q] as Label).text = str(route.get("nom", "")) if not route.is_empty() else ""
	var ok := _cp_ok(q)
	var cp: Dictionary = _cps(q)[_cp(q)] if ok else {}
	var temps := str(cp.get("declencheur", "")) == "temps"
	var proximite := float(cp.get("proximite", 0.0))
	var texte_proximite := ("%.0f min" % (proximite / 60.0) if temps else "%.0f m" % proximite) if ok else ""
	if q == "e":
		var label: LineEdit = _ui["cp_label"]
		if not label.has_focus():
			label.text = str(cp.get("nom", ""))
		label.placeholder_text = Route.nom_cp(edition, cp_choisi) if ok else ""
		for cle: String in ["cp_lat", "cp_lon"]:
			var champ: LineEdit = _ui[cle]
			if not champ.has_focus():
				champ.text = "" if not ok else (e._latitude(float(cp["lat"])) if cle == "cp_lat" else e._longitude(float(cp["lon"])))
		(_ui["cp_declencheur"] as OptionButton).select(1 if temps else 0)
		var s: ChampBoule = _ui["cp_proximite"]
		s.suffix = "min" if temps else "m"
		s.set_value_no_signal(proximite / (60.0 if temps else 1.0))
		(_ui["cp_alarme0"] as CheckBox).set_pressed_no_signal(ok and bool(cp["alarme"]))
		(_ui["cp_alarme1"] as CheckBox).set_pressed_no_signal(ok and not bool(cp["alarme"]))
		var desc: LineEdit = _ui["cp_desc"]
		if not desc.has_focus():
			desc.text = str(cp.get("description", ""))
		return
	(_ui["cp_label_s"] as Label).text = Route.nom_cp(surveillee, cp_suivi) if ok else ""
	(_ui["cp_lat_s"] as Label).text = e._latitude(float(cp["lat"])) if ok else ""
	(_ui["cp_lon_s"] as Label).text = e._longitude(float(cp["lon"])) if ok else ""
	(_ui["cp_declencheur_s"] as Label).text = ("Time" if temps else "Distance") if ok else ""
	(_ui["cp_proximite_s"] as Label).text = texte_proximite
	(_ui["cp_genere_s"] as Label).text = ("Alarm" if bool(cp["alarme"]) else "Warning") if ok else ""
	(_ui["cp_desc_s"] as Label).text = str(cp.get("description", ""))
	var dtg := _distance_cp(cp) if ok else NAN
	(_ui["cp_DTG"] as Label).text = _txt(_nm(dtg))
	(_ui["cp_TTG"] as Label).text = _txt(Route.texte_hms(dtg / _sog()) if is_finite(dtg / _sog()) else "")


## Distance (loxodromie) de la position GPS au point critique ; NAN sans position. ESTIME : DTG en ligne droite, la
## notice ne dit pas s'il se compte le long de la route.
func _distance_cp(cp: Dictionary) -> float:
	var m = e._mesure
	if m == null or not (is_finite(m.lat) and is_finite(m.lon)):
		return NAN
	return Route.loxodromie(m.lat, m.lon, float(cp["lat"]), float(cp["lon"])).y


# --- Alertes de la route (UG 7-12 à 7-24, 8-31, 8-34) -------------------------------------------------------------------

## Alertes de la route surveillée, sur le suivi du moment : Off Track (XTD hors des limites), Early Course Change
## (Wheelover Notifications : TWOL sous APPROCHE de Route, nouvelle à chaque ligne de barre), Approaching Route End
## (« Ending »), Course Difference (cap gyro et route de la branche, hors virage), Route Monitoring Stopped (suivi perdu
## après avoir suivi), Critical Point Approach (Alarm si un point déclenché le demande), Wheelover Notifications Off.
## Priorités « Alarm or Warning depending on configuration » de la notice : Warning (ESTIME).
func alertes() -> Dictionary:
	var a := {}
	if surveillee.is_empty() or suivi.is_empty():
		_suivait = false
		_arrete = false
		_wol_avant = -1
		_cps_avant.clear()
		return a
	var etat := str(suivi.get("etat", "Idle"))
	var suit := etat in ["Sailing", "Approaching", "Turning", "Ending"]
	if suit:
		_arrete = false
	elif _suivait and etat == "Idle" and str(suivi.get("texte", "")) == "Idle":
		_arrete = true
	_suivait = suit
	if _arrete:
		a["route_monitoring_stopped"] = {"details": "Route %s." % _nom_route(surveillee)}
	if not avis_virage:
		a["wheelover_notifications_off"] = {}
	if not suit:
		_wol_avant = -1
	else:
		var xtd := float(suivi.get("xtd", NAN))
		var limite := float(suivi.get("xtd_tribord" if xtd >= 0.0 else "xtd_babord", NAN))
		if is_finite(xtd) and is_finite(limite) and absf(xtd) > limite:
			a["off_track"] = {"details": "XTD %s, limit %.0f m." % [_texte_xtd(xtd), limite]}
		var wol := int(suivi.get("wol", -1))
		if etat == "Approaching" and avis_virage and wol >= 0:
			a["early_course_change"] = {"details": "WO(%d) in %s, next leg %s." % [wol + 1,
					Route.texte_hms(float(suivi.get("twol", NAN))), _angle(float(suivi.get("route_suivante", NAN)))],
					"nouveau": wol != _wol_avant}
			_wol_avant = wol
		if etat == "Ending":
			a["approaching_route_end"] = {"details": "%s in %s." % [Route.nom_point(surveillee,
					(surveillee["points"] as Array).size() - 1), Route.texte_hms(float(suivi.get("duree_reste", NAN)))]}
		var cap: float = e._mesure.cap_vrai if e._mesure != null else NAN
		var branche := float(suivi.get("route_branche", NAN))
		if etat != "Turning" and is_finite(cap) and is_finite(branche) \
				and absf(rad_to_deg(wrapf(cap - branche, -PI, PI))) > limite_ecart_cap:
			a["course_difference"] = {"details": "HDG %s, leg bearing %s." % [_angle(cap), _angle(branche)]}
	var cps: Array = surveillee.get("points_critiques", [])
	var alarme := false
	var noms := PackedStringArray()
	var nouveau := false
	var dedans := {}
	for k in cps.size():
		var cp: Dictionary = cps[k]
		var d := _distance_cp(cp)
		var mesure := d / _sog() if str(cp["declencheur"]) == "temps" else d
		if is_finite(mesure) and mesure < float(cp["proximite"]):
			dedans[k] = true
			nouveau = nouveau or not _cps_avant.has(k)
			alarme = alarme or bool(cp["alarme"])
			noms.append("%s %s" % [Route.nom_cp(surveillee, k), str(cp["description"])])
	_cps_avant = dedans
	if not dedans.is_empty():
		a["critical_point_approach"] = {"details": "; ".join(noms).strip_edges(), "nouveau": nouveau,
				"priorite": 0 if alarme else 1}
	return a

func _choisir(k: int) -> void:
	if _nombre_points() == 0:
		return
	choisi = clampi(k, 0, _nombre_points() - 1)
	_maj_edition()
	e._couche_routes.queue_redraw()


func _ajouter(lat: float, lon: float, rang: int) -> void:
	if edition.is_empty():
		edition = Route.nouvelle()
		_chemin_e = ""
		_etd = _utc()
	var points: Array = edition["points"]
	var modele: Dictionary = points[clampi(rang - 1, 0, points.size() - 1)] if not points.is_empty() else {}
	points.insert(rang, Route.point(lat, lon, modele))
	choisi = rang
	_modifier()


## New (WPT, UG 8-16) et Insert (Editor Table) : point au milieu de la branche qui part du point choisi ; Add : au
## bout. Après le dernier point : 1 NM plus loin dans la route de la dernière branche (ESTIME), au Nord s'il est seul.
func _nouveau_point() -> void:
	if _nombre_points() == 0:
		# Route vide : New ne restait sans effet ; premier point au CCRP du navire (option Ownship des positions, UG 8-17 ;
		# la notice ne dit rien de New sur une route vide, ESTIME).
		var m = e._mesure
		if m != null and is_finite(m.lat) and is_finite(m.lon):
			_ajouter(m.lat, m.lon, 0)
		else:
			_informer("No ownship position: right-click on the chart to add a waypoint.")
		return
	if not _point_choisi():
		choisi = _nombre_points() - 1                  # aucun point choisi : New après le dernier
	var points: Array = edition["points"]
	var p: Dictionary = points[choisi]
	var q := Vector2(0.0, MILLE)
	if choisi + 1 < points.size():
		q = Route.local(points[choisi + 1]["lat"], points[choisi + 1]["lon"], p["lat"], p["lon"]) * 0.5
	elif choisi > 0:
		q = -Route.local(points[choisi - 1]["lat"], points[choisi - 1]["lon"], p["lat"], p["lon"]).normalized() * MILLE
	var ll := Route.depuis_local(q, p["lat"], p["lon"])
	_ajouter(ll[0], ll[1], choisi + 1)


func _supprimer_point(k: int) -> void:
	(edition["points"] as Array).remove_at(k)
	choisi = mini(k, _nombre_points() - 1)
	_modifier()


func _saisir_position(texte: String, longitude: bool, k: int) -> void:
	if k < 0 or k >= _nombre_points():
		return
	var valeur := Route.lire_angle(texte, longitude)
	var p: Dictionary = edition["points"][k]
	var cle := "lon" if longitude else "lat"
	if is_finite(valeur) and absf(valeur - float(p[cle])) > 1e-9:
		p[cle] = valeur
		_modifier()
	else:
		_maj_edition()


## Vitesse ou limite d'une branche du point choisi : a = branche d'arrivée (portée par ce point), d = de départ.
func _regler_branche(cote: String, cle: String, valeur: float) -> void:
	var k := choisi if cote == "a" else choisi + 1
	if not _point_choisi() or k < 1 or k >= _nombre_points():
		return
	edition["points"][k][cle] = valeur
	_modifier()


## XTD Limits et vitesse de l'onglet Route : à toutes les branches (UG 8-14).
func _toutes_branches(cle: String, valeur: float) -> void:
	if _nombre_points() < 2:
		return
	for k in range(1, _nombre_points()):
		edition["points"][k][cle] = valeur
	_modifier()


func _effacer() -> void:
	edition = {}
	_chemin_e = ""
	_geo_e = {}
	_dessin_e = {}
	_dangers["e"] = []
	_regions["e"] = []
	_oublier_choix_danger("e")
	_maj_dangers("e")
	cp_choisi = -1
	modifiee = false
	choisi = -1
	_etd = _utc()
	_maj_edition()
	e._couche_routes.queue_redraw()


func _enregistrer() -> void:
	if edition.is_empty():
		return
	if _chemin_e.is_empty():
		_ouvrir_nom()
		return
	var erreur := Route.enregistrer(edition, _chemin_e)          # dans le fichier ouvert, quel que soit le nom lu
	if erreur != OK:
		_informer("Route not saved (error %d)." % erreur)
		return
	modifiee = false
	_maj_noms()
	if not surveillee.is_empty() and _chemin_s == _chemin_e:
		_informer("The route saved is the route loaded for monitoring: changes will not affect the monitored route.")


func _ouvrir_nom() -> void:
	if edition.is_empty():
		return
	var saisie: LineEdit = _ui["nom_saisi"]
	saisie.text = str(edition["nom"])
	ouvrir_fenetre("nom")
	saisie.grab_focus.call_deferred()               # nom tapé aussitôt, sans clic dans le champ


func _valider_nom() -> void:
	var nom := (_ui["nom_saisi"] as LineEdit).text
	if not Route.nom_valide(nom):
		_informer("Invalid route name: %s" % nom)
		return
	(_f["nom"] as Control).visible = false
	var faire := func() -> void:
		edition["nom"] = nom
		_chemin_e = Route.chemin(nom)
		_enregistrer()
	if FileAccess.file_exists(Route.chemin(nom)) and Route.chemin(nom) != _chemin_e:
		_demander("Route %s already exists. Overwrite?" % nom, faire)
	else:
		faire.call()


## Modifications non enregistrées : Save, Don't Save ou Cancel avant d'effacer ou d'ouvrir (UG 8-12).
func _garder_puis(action: Callable) -> void:
	if edition.is_empty() or not modifiee:
		action.call()
		return
	var enregistrer_puis := func() -> void:
		_enregistrer()
		if not modifiee:
			action.call()
	_demander("Save changes to route %s?" % _nom_route(edition), enregistrer_puis, action, "Save")


func _demander(texte: String, oui: Callable, non := Callable(), texte_oui := "Yes") -> void:
	if _ne_pas != null:
		_dialogue.remove_button(_ne_pas)
		_ne_pas.queue_free()
		_ne_pas = null
	_dialogue.title = "Action Required"
	_dialogue.dialog_text = texte
	_dialogue.ok_button_text = texte_oui
	_dialogue.cancel_button_text = "Cancel" if non.is_valid() else "No"
	_apres_dialogue = oui
	_sans_enregistrer = non
	if non.is_valid():
		_ne_pas = _dialogue.add_button("Don't Save", true, "ne_pas")
	_dialogue.popup_centered()


func _informer(texte: String) -> void:
	_info.title = "Route"
	_info.dialog_text = texte
	_info.popup_centered()


func _montrer_erreurs() -> void:
	var erreurs: PackedStringArray = _geo_e.get("erreurs", PackedStringArray())
	_info.title = "Route Validation Messages"
	_info.dialog_text = "\n".join(erreurs) if not erreurs.is_empty() else "{No validation messages}"
	_info.popup_centered()


## Liste des routes gardées (Open, Delete, Load Route) avec leur date de modification (UG 8-12, 8-35).
func _ouvrir_liste(mode: String) -> void:
	_mode_liste = mode
	_liste_routes = Route.lister()
	var liste: ItemList = _ui["liste"]
	liste.clear()
	for r: Dictionary in _liste_routes:
		liste.add_item("%s    %s" % [r["nom"], _texte_date(float(r["modifie"]))])
	(_ui["desc_liste"] as Label).text = ""
	(_ui["titre_liste"] as Label).text = {"ouvrir": "Open Route",
			"supprimer": "Delete Route", "surveiller": "Load Route"}[mode]
	ouvrir_fenetre("liste")


func ouvrir_fenetre(nom: String) -> void:
	var f: PanelContainer = _f[nom]
	if not f.has_meta("placee"):
		f.set_meta("placee", true)
		f.position = Vector2(e._l_panneau + 300.0, e.H_HAUT + 80.0)
	f.visible = true
	_garder_dans_ecran(f)


func _valider_liste() -> void:
	var choix := (_ui["liste"] as ItemList).get_selected_items()
	if choix.is_empty():
		return
	var r: Dictionary = _liste_routes[choix[0]]
	(_f["liste"] as Control).visible = false
	match _mode_liste:
		"ouvrir":
			ouvrir_route(str(r["chemin"]))
		"supprimer":
			_demander("Delete route %s?" % r["nom"], func() -> void:
				var erreur := Route.supprimer(str(r["chemin"]))
				if erreur != OK:
					_informer("Route not deleted (error %d)." % erreur))
		"surveiller":
			surveiller_route(str(r["chemin"]))


func ouvrir_route(chemin: String) -> void:
	var route := Route.charger(chemin)
	if route.is_empty():
		_informer("Route file cannot be read.")
		return
	edition = route
	_chemin_e = chemin
	modifiee = false
	choisi = -1
	cp_choisi = -1
	_oublier_choix_danger("e")
	_sale["e"] = true
	_etd = _utc()
	_geo_e = _geometrie(edition)
	_dessin_e = {}
	_maj_edition()
	e._couche_routes.queue_redraw()


## Routes enregistrées sans erreur de validation (liste de la case route de l'Upper Toolbar), {nom, chemin, modifie}.
func routes_valides() -> Array:
	return Route.lister().filter(func(r: Dictionary) -> bool:
		var route := Route.charger(str(r["chemin"]))
		return not route.is_empty() and (_geometrie(route)["erreurs"] as PackedStringArray).is_empty())


## Load Route (UG 8-35) : route enregistrée et validée seulement (UG 8-30).
func surveiller_route(chemin: String) -> void:
	var route := Route.charger(chemin)
	if route.is_empty():
		_informer("Route file cannot be read.")
		return
	var geo := _geometrie(route)
	if not (geo["erreurs"] as PackedStringArray).is_empty():
		_informer("Route %s has errors and cannot be monitored." % route["nom"])
		return
	surveillee = route
	_chemin_s = chemin
	_geo_s = geo
	_etat_s = Route.suivi_neuf()
	_dessin_s = {}
	_sale["s"] = true
	_oublier_choix_danger("s")
	_suivait = false
	_arrete = false
	_wol_avant = -1
	_cps_avant.clear()
	cp_suivi = -1
	_maj_cps("s")
	var vers: OptionButton = _ui["vers"]
	vers.clear()
	for k in range(1, (route["points"] as Array).size()):
		vers.add_item(Route.nom_point(route, k), k)
	maj_etat()
	e._couche_routes.queue_redraw()
	e._redessiner_barres()


func _centrer_sur(p: Dictionary) -> void:
	if e._zone == null:
		return
	e._libre = true
	e._centre = _carte(float(p["lat"]), float(p["lon"]))
	e._vue_changee()


# --- Fenêtres : mise à jour -------------------------------------------------------------------------------------------

func _nom_route(route: Dictionary) -> String:
	var nom := str(route.get("nom", ""))
	return nom if not nom.is_empty() else "Unnamed"


func _maj_noms() -> void:
	var erreurs: PackedStringArray = _geo_e.get("erreurs", PackedStringArray())
	var texte := "" if edition.is_empty() else _nom_route(edition) + ("*" if modifiee else "")
	var jaune := Color8(255, 255, 0)
	for k: String in ["r", "w", "t", "c"]:
		var nom: Label = _ui["nom_" + k]
		nom.text = texte
		nom.add_theme_color_override("font_color", jaune if not erreurs.is_empty() else e.VERT)
		var b: Button = _ui["err_" + k]
		b.text = "Errors" if not erreurs.is_empty() else "No Errors"
		if erreurs.is_empty():
			b.remove_theme_stylebox_override("normal")
			b.remove_theme_color_override("font_color")
		else:
			b.add_theme_stylebox_override("normal", ThemeEcdis.boite(jaune))     # erreurs : bouton jaune (état)
			b.add_theme_color_override("font_color", Color.BLACK)


func _maj_edition() -> void:
	# Champ en saisie d'un autre point que le point choisi : saisie appliquée à son point, puis champ rafraîchi.
	for cle: String in ["label", "lat", "lon"]:
		var champ: LineEdit = _ui[cle]
		if champ.has_focus() and int(champ.get_meta("k", choisi)) != choisi:
			champ.release_focus()
	_maj_noms()
	var points: Array = edition.get("points", [])
	var n := points.size()
	var geo := _geo_e
	var total: float = geo.get("total", 0.0)
	var duree: float = geo.get("duree", 0.0)
	(_ui["dist_r"] as Label).text = "%.2f NM" % (total / MILLE)
	(_ui["duree_r"] as Label).text = Route.texte_jours(duree)
	(_ui["ETD"] as Label).text = _texte_date(_etd)
	(_ui["ETA"] as Label).text = _texte_date(_etd + duree)
	(_ui["Average Speed"] as Label).text = "%.1f kn" % (total / duree / NOEUD) if duree > 0.0 else "---"
	for cle: String in ["xtd_b_r", "xtd_t_r", "v_r"]:
		(_ui[cle] as ChampBoule).editable = n >= 2
		(_ui[cle] as ChampBoule).vide = n < 2         # aucune branche : champs vides, pas de valeur fictive
	if n >= 2:
		(_ui["xtd_b_r"] as ChampBoule).set_value_no_signal(float(points[1]["xtd_babord"]))
		(_ui["xtd_t_r"] as ChampBoule).set_value_no_signal(float(points[1]["xtd_tribord"]))
		(_ui["v_r"] as ChampBoule).set_value_no_signal(float(points[1]["vitesse"]) / NOEUD)
	for cle: String in ["description", "notes"]:
		var champ: LineEdit = _ui[cle]
		if not champ.has_focus():
			champ.text = str(edition.get(cle, ""))
	# Onglet WPT : point choisi, branche d'arrivée (portée par lui), virage, branche de départ (portée par le suivant).
	var ok := _point_choisi()
	var p: Dictionary = points[choisi] if ok else {}
	var label: LineEdit = _ui["label"]
	if not label.has_focus():
		label.text = str(p.get("nom", ""))
	label.placeholder_text = Route.nom_point(edition, choisi) if ok else ""
	for cle: String in ["lat", "lon"]:
		var champ: LineEdit = _ui[cle]
		if not champ.has_focus():
			champ.text = "" if not ok else (e._latitude(float(p["lat"])) if cle == "lat" else e._longitude(float(p["lon"])))
	for cote: String in ["a", "d"]:
		var k := choisi if cote == "a" else choisi + 1
		var branche := ok and k >= 1 and k < n
		var b: Dictionary = geo["branches"][k - 1] if branche else {}
		(_ui[cote + "_dist"] as Label).text = "%.2f NM" % (float(b["dist"]) / MILLE) if branche else "---"
		(_ui[cote + "_brg"] as Label).text = "%05.1f°" % rad_to_deg(float(b["route"])) if branche else "---"
		for champ: Array in [["_v", "vitesse", NOEUD], ["_xb", "xtd_babord", 1.0], ["_xt", "xtd_tribord", 1.0]]:
			var s: ChampBoule = _ui[cote + champ[0]]
			s.editable = branche
			s.vide = not branche
			if branche:
				s.set_value_no_signal(float(points[k][champ[1]]) / float(champ[2]))
	var virage: bool = ok and geo.get("virages", {}).has(choisi)
	for cle: String in ["rayon", "rot"]:
		(_ui[cle] as ChampBoule).editable = virage
		(_ui[cle] as ChampBoule).vide = not virage
	if virage:
		(_ui["rayon"] as ChampBoule).set_value_no_signal(float(p["rayon"]) / MILLE)
		if float(p["rayon"]) > 0.0:
			(_ui["rot"] as ChampBoule).set_value_no_signal(rad_to_deg(float(p["vitesse"]) / float(p["rayon"])) * 60.0)
	(_ui["v_virage"] as Label).text = "%.1f kn" % (float(p["vitesse"]) / NOEUD) if virage else "---"
	_maj_cps("e")
	_maj_table()
	for f: String in ["edit", "table"]:
		(_f[f] as Control).reset_size()


## Route Editor Table : lignes refaites si le nombre de points change, sinon textes mis à jour (champ en saisie gardé).
func _maj_table() -> void:
	var g: GridContainer = _ui["grille"]
	var points: Array = edition.get("points", [])
	var n := points.size()
	if _cellules.size() != n:
		for enfant in g.get_children().slice(12):
			g.remove_child(enfant)
			enfant.queue_free()
		_cellules.clear()
		for k in n:
			var ligne: Array = []
			for c in 12:
				var cellule := LineEdit.new()
				cellule.custom_minimum_size = Vector2([58.0, 100.0, 108.0, 52.0, 52.0, 52.0, 52.0, 52.0, 60.0, 60.0, 74.0,
						136.0][c], 0.0)
				var rang := k
				var colonne := c
				if c == 0:
					cellule.editable = false
					cellule.gui_input.connect(func(ev: InputEvent) -> void:
						if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
							_choisir(rang))
				else:
					cellule.text_submitted.connect(func(t: String) -> void: _saisir_cellule(rang, colonne, t))
				g.add_child(cellule)
				ligne.append(cellule)
			_cellules.append(ligne)
	var montrees := _colonnes_montrees()
	g.columns = montrees.count(true)
	for c in 12:
		(g.get_child(c) as Control).visible = montrees[c]
	var t := _etd
	for k in n:
		var p: Dictionary = points[k]
		var virage: bool = _geo_e.get("virages", {}).has(k)
		var b: Dictionary = _geo_e["branches"][k - 1] if k >= 1 and _geo_e.has("branches") else {}
		if not b.is_empty():
			t += float(b["dist"]) / maxf(float(p["vitesse"]), 1e-6)
		var textes := [Route.nom_point(edition, k), e._latitude(float(p["lat"])), e._longitude(float(p["lon"])),
				"%.2f" % (float(p["rayon"]) / MILLE) if virage else "---",
				"%.0f" % (rad_to_deg(float(p["vitesse"]) / float(p["rayon"])) * 60.0) if virage and float(p["rayon"]) > 0.0
						else "---",
				"%.1f" % (float(p["vitesse"]) / NOEUD) if k >= 1 else "---",
				"%.0f" % float(p["xtd_babord"]) if k >= 1 else "---", "%.0f" % float(p["xtd_tribord"]) if k >= 1 else "---",
				"%.2f" % (float(b["dist"]) / MILLE) if not b.is_empty() else "---",
				"%05.1f" % rad_to_deg(float(b["route"])) if not b.is_empty() else "---",
				Route.texte_jours(float(b["dist"]) / maxf(float(p["vitesse"]), 1e-6)) if not b.is_empty() else "---",
				_texte_date(t)]
		for c in 12:
			var cellule: LineEdit = _cellules[k][c]
			cellule.visible = montrees[c]
			cellule.editable = c in [1, 2] or (c == 3 and virage) or (c in [5, 6, 7] and k >= 1)
			if not cellule.has_focus():
				cellule.text = textes[c]
			cellule.add_theme_color_override("font_color", e.BLANC if k == choisi else e.VERT)


## Colonnes de la Route Editor Table montrées : point (nom, position, virage, ETA) si Waypoint Data, branche (vitesse,
## XTD, distance, route, durée) si Leg Data ; le nom du point toujours.
func _colonnes_montrees() -> Array[bool]:
	var point: bool = (_ui["Waypoint Data"] as CheckBox).button_pressed
	var branche: bool = (_ui["Leg Data"] as CheckBox).button_pressed
	if not point and not branche:
		point = true
		branche = true
	var montrees: Array[bool] = []
	for c in 12:
		montrees.append(c == 0 or (point if c in [1, 2, 3, 4, 11] else branche))
	return montrees


func _saisir_cellule(k: int, c: int, texte: String) -> void:
	if k >= _nombre_points():
		return
	var p: Dictionary = edition["points"][k]
	match c:
		1, 2:
			var v := Route.lire_angle(texte, c == 2)
			if is_finite(v):
				p["lat" if c == 1 else "lon"] = v
		3:
			if texte.is_valid_float():
				p["rayon"] = clampf(texte.to_float() * MILLE, 0.0, Route.RAYON_MAX)
		5:
			if texte.is_valid_float() and texte.to_float() > 0.0:
				p["vitesse"] = clampf(texte.to_float() * NOEUD, 0.0, Route.VITESSE_MAX)
		6, 7:
			if texte.is_valid_float():
				p["xtd_babord" if c == 6 else "xtd_tribord"] = clampf(texte.to_float(), 0.0, Route.XTD_MAX)
	choisi = k
	_modifier()


## Monitor Route, Route Status, Bearing to Wheelover, Steering Mode & Route Info, calculs d'ETA.
func _maj_suivi() -> void:
	var s := suivi
	var route := surveillee
	var vide := s.is_empty()
	if visible("btw"):
		# Bearing to Wheelover (UG 12-1) : astérisques sans route surveillée.
		var wol := int(s.get("wol", -1))
		(_ui["btw_l"] as Label).text = "RL bearing for W%s" % (str(wol + 1) if wol >= 0 else "")
		(_ui["btw"] as Label).text = "***.*°" if vide else (_angle(float(s["brg_wol"])) if wol >= 0 else "---.-°")
	if visible("steering"):
		(_ui["steering"] as Control).queue_redraw()
	if visible("eta") or visible("route_eta") or visible("vitesse_requise"):
		_maj_calculs(false)
	var utc := _utc()
	if visible("statut"):
		var statut := {"Name": str(route.get("nom", "")), "Route Progress": s.get("texte", ""),
				"XTD": _texte_xtd(float(s.get("xtd", NAN))), "DWOL": _nm(float(s.get("dwol", NAN))),
				"TWOL": Route.texte_hms(float(s.get("twol", NAN))),
				"ETA": _texte_date(utc + float(s.get("duree_reste", NAN)))}
		for cle: String in statut:
			(_ui["s:" + cle] as Label).text = _txt(statut[cle])
	if not visible("monitor"):
		return
	(_ui["nom_m"] as Label).text = str(route.get("nom", "")) if not route.is_empty() else ""
	(_ui["etat_m"] as Label).text = _txt(s.get("texte", ""))
	(_ui["xtd_m"] as Label).text = _texte_xtd(float(s.get("xtd", NAN)))
	for cote: Array in [["lim_b", "xtd_babord"], ["lim_t", "xtd_tribord"]]:
		var limite := float(s.get(cote[1], NAN))
		(_ui[cote[0]] as Label).text = "%.0f m" % limite if is_finite(limite) else "---"
	var vers: OptionButton = _ui["vers"]
	var i := vers.get_item_index(int(s.get("vers", -1)))
	if i >= 0 and vers.selected != i:
		vers.select(i)
	var valeurs := valeurs_branche()
	valeurs.merge({
		"Distance To Go": _nm(float(s.get("reste", NAN))),
		"Time To Go": Route.texte_hms(float(s.get("duree_reste", NAN))),
		"Overall ETA": _texte_date(utc + float(s.get("duree_reste", NAN))),
		"Overall Time Zone": "UTC" if not vide else "",
		"Route Distance": _nm(float(_geo_s.get("total", NAN))) if not vide else "",
		"Duration": Route.texte_jours(float(_geo_s.get("duree", NAN))) if not vide else "",
		"Avg Speed": _kn(float(_geo_s["total"]) / float(_geo_s["duree"])) if not vide and float(_geo_s["duree"]) > 0.0
				else "",
		"Modified": _texte_date(float(route.get("modifie", NAN))) if not vide else "",
		"Description": str(route.get("description", "")),
	})
	for cle: String in valeurs:
		(_ui["m:" + cle] as Label).text = _txt(valeurs[cle])


## Onglet Leg & Turn de Monitor Route (UG 8-31) : textes des grandeurs du suivi de la route surveillée ("" sans valeur),
## aussi au bloc Leg and Turn du CID (remarque 19 d'ETDEL) : calculées une fois, par le suivi.
func valeurs_branche() -> Dictionary:
	var s := suivi
	var vide := s.is_empty()
	var utc := _utc()
	var sog: float = e._mesure.vitesse_fond if e._mesure != null else NAN
	return {
		"Leg Bearing": _angle(float(s.get("route_branche", NAN))),
		"Leg DWOL": _nm(float(s.get("dwol", NAN))),
		"Leg TWOL": Route.texte_hms(float(s.get("twol", NAN))),
		"Turn Radius": _nm(float(s.get("rayon", NAN))),
		"Plan ROT": _rot(float(s.get("rot_prevue", NAN))),
		"Planned SPD": _kn(float(s.get("vitesse_prevue", NAN))),
		"Present SPD": _kn(sog) if not vide else "",
		"Required ROT": _rot(float(s.get("rot_requise", NAN))),
		"ETA": _texte_date(utc + float(s.get("twol", NAN))),
		"Time Zone": "UTC" if not vide else "",
		"Next Leg BRG": _angle(float(s.get("route_suivante", NAN))),
		"Next Leg DIST": _nm(float(s.get("dist_suivante", NAN))),
	}


func _remplir_choix() -> void:
	var points: Array = surveillee.get("points", [])
	for cle: String in ["eta_wpt", "re_wpt", "rs_wpt"]:
		var o: OptionButton = _ui[cle]
		var avant := o.get_selected_id()
		o.clear()
		if cle == "eta_wpt":
			o.add_item("End of Route", points.size() - 1 if not points.is_empty() else -1)
		for k in range(1, points.size()):
			o.add_item(Route.nom_point(surveillee, k), k)
		if o.get_item_index(avant) >= 0:
			o.select(o.get_item_index(avant))
		elif o.item_count > 0:
			o.select(o.item_count - 1 if cle != "eta_wpt" else 0)


## ETA Calculator (UG 8-39) : distance (jusqu'au point choisi, 1,0 NM sans route), vitesse (SOG), temps, ETA ;
## Route ETA (UG 8-41) : vitesse de la branche en cours (SOG, prévue ou saisie) et des suivantes (prévues ou saisie) ;
## Required Speed (UG 8-42) : vitesse unique pour arriver au point à l'heure voulue.
func _maj_calculs(reprendre: bool) -> void:
	var utc := _utc()
	var sog: float = e._mesure.vitesse_fond if e._mesure != null else NAN
	var d_eta: ChampBoule = _ui["eta_Distance"]
	var v_eta: ChampBoule = _ui["eta_Speed"]
	if reprendre:
		var j := (_ui["eta_wpt"] as OptionButton).get_selected_id()
		var trajet := Route.trajet_jusqua(surveillee, _geo_s, suivi, j, sog, 0.0) if not surveillee.is_empty() \
				else Vector2(NAN, NAN)
		d_eta.set_value_no_signal(trajet.x / MILLE if is_finite(trajet.x) else 1.0)
		v_eta.set_value_no_signal(sog / NOEUD if is_finite(sog) else 0.0)
	var t := d_eta.value / v_eta.value * 3600.0 if v_eta.value > 0.0 else NAN
	(_ui["eta_Time"] as Label).text = Route.texte_jours(t) if is_finite(t) else "---"
	(_ui["eta_ETA"] as Label).text = _txt(_texte_date(utc + t))
	if surveillee.is_empty():
		for cle: String in ["re_dist", "re_eta", "rs_dist", "rs_v"]:
			(_ui[cle] as Label).text = "---"
		return
	var j_re := (_ui["re_wpt"] as OptionButton).get_selected_id()
	var mode_p := (_ui["re_mode_Present Leg"] as OptionButton).selected
	var v_p: float = [sog, float(surveillee["points"][maxi(int(suivi.get("vers", 1)), 1)]["vitesse"]),
			(_ui["re_v_Present Leg"] as ChampBoule).value * NOEUD][mode_p]
	var v_f: float = 0.0 if (_ui["re_mode_Future Legs"] as OptionButton).selected == 0 \
			else (_ui["re_v_Future Legs"] as ChampBoule).value * NOEUD
	var trajet := Route.trajet_jusqua(surveillee, _geo_s, suivi, j_re, v_p, v_f)
	(_ui["re_dist"] as Label).text = _txt(_nm(trajet.x))
	(_ui["re_eta"] as Label).text = _txt(_texte_date(utc + trajet.y))
	var j_rs := (_ui["rs_wpt"] as OptionButton).get_selected_id()
	var voulu: LineEdit = _ui["rs_eta"]
	if voulu.text.is_empty() and not voulu.has_focus() and is_finite(float(suivi.get("duree_reste", NAN))):
		voulu.text = _texte_date(utc + float(suivi["duree_reste"]))      # proposée : Final ETA du moment
	var d := Route.trajet_jusqua(surveillee, _geo_s, suivi, j_rs, 1.0, 1.0).x
	(_ui["rs_dist"] as Label).text = _txt(_nm(d))
	var voulue := _lire_date((_ui["rs_eta"] as LineEdit).text)
	var v := d / (voulue - utc) if is_finite(voulue) and voulue > utc else NAN
	(_ui["rs_v"] as Label).text = _txt(_kn(v))


# --- Souris et menu contextuel ----------------------------------------------------------------------------------------

## Point de la carte (coordonnées de la zone de la carte, px) → [lat, lon].
func _lat_lon(p: Vector2) -> PackedFloat64Array:
	var plan := Repere.plan_depuis_carte(e.vue_ecran().affine_inverse() * p)
	return Geo.wgs84_depuis_plan_f64(plan.x, plan.y, e._zone.centre_lat, e._zone.centre_lon)


func _carte(lat: float, lon: float) -> Vector2:
	var ne := Geo.plan_depuis_wgs84_f64(lat, lon, e._zone.centre_lat, e._zone.centre_lon)
	return Repere.point_carte(ne[0], ne[1])


func _point_sous(p: Vector2) -> int:
	var d := _dessin(true)
	if d.is_empty():
		return -1
	var vue: Transform2D = e.vue_ecran()
	var wp: PackedVector2Array = d["wp"]
	for k in range(wp.size() - 1, -1, -1):
		if (vue * wp[k]).distance_to(p) <= PRISE:
			return k
	return -1


func _pastille_sous(p: Vector2) -> int:
	var d := _dessin(true)
	if d.is_empty():
		return -1
	var vue: Transform2D = e.vue_ecran()
	for k: int in d["pastilles"]:
		if (vue * (d["pastilles"][k] as Vector2)).distance_to(p) <= PRISE:
			return k
	return -1


func _branche_sous(p: Vector2) -> int:
	var d := _dessin(true)
	if d.is_empty():
		return -1
	var vue: Transform2D = e.vue_ecran()
	for k in (d["branches"] as Array).size():
		var poly: PackedVector2Array = d["branches"][k]
		for i in poly.size() - 1:
			var q := Geometry2D.get_closest_point_to_segment(p, vue * poly[i], vue * poly[i + 1])
			if q.distance_to(p) <= PRISE * 0.75:
				return k
	return -1


## Curseur à double flèche au-dessus d'un point ou de la pastille du rayon, fenêtre d'édition ouverte (UG 8-7).
func prise(p: Vector2) -> bool:
	return _edition_active() and (_glisse != "" or _point_sous(p) >= 0 or _pastille_sous(p) >= 0
			or (_onglet_cps() and _cp_sous(p) >= 0))


## Point critique sous le curseur (route en préparation).
func _cp_sous(p: Vector2) -> int:
	if e._zone == null:
		return -1
	var vue: Transform2D = e.vue_ecran()
	var cps := _cps("e")
	for k in range(cps.size() - 1, -1, -1):
		if (vue * _carte(float(cps[k]["lat"]), float(cps[k]["lon"]))).distance_to(p) <= PRISE:
			return k
	return -1


func appuyer(p: Vector2) -> bool:
	if not _edition_active() or e._zone == null:
		return false
	if _onglet_cps():
		# Onglet CPs : un point critique se tire ; ailleurs, un clic en crée un (« ADD CRTP », UG 8-23).
		var c := _cp_sous(p)
		if c < 0:
			var ll := _lat_lon(p)
			_ajouter_cp(ll[0], ll[1])
			c = cp_choisi
		_glisse = "cp"
		_glisse_k = c
		_choisir_cp("e", c)
		return true
	var k := _pastille_sous(p)
	var kp := _point_sous(p)
	if k >= 0 and kp >= 0:
		# Pastille d'un virage réduit presque sur son point : la plus proche du curseur est prise.
		var vue: Transform2D = e.vue_ecran()
		var d := _dessin(true)
		if (vue * (d["wp"][kp] as Vector2)).distance_to(p) <= (vue * (d["pastilles"][k] as Vector2)).distance_to(p):
			k = -1
	if k >= 0:
		_glisse = "rayon"
		_glisse_k = k
		choisi = k
		_maj_edition()
		return true
	k = _point_sous(p)
	if k >= 0:
		_glisse = "point"
		_glisse_k = k
		_choisir(k)
		return true
	return false


## Point tiré à la souris, ou rayon : distance du point au milieu de l'arc = R·(1/cos(Δ/2) − 1).
func glisser(p: Vector2) -> bool:
	if _glisse == "cp":
		if _glisse_k >= _cps("e").size():
			return false
		var lc := _lat_lon(p)
		edition["points_critiques"][_glisse_k]["lat"] = lc[0]
		edition["points_critiques"][_glisse_k]["lon"] = lc[1]
		_modifier()
		return true
	if _glisse.is_empty() or _glisse_k >= _nombre_points():
		return false
	var ll := _lat_lon(p)
	var q: Dictionary = edition["points"][_glisse_k]
	if _glisse == "point":
		q["lat"] = ll[0]
		q["lon"] = ll[1]
	elif _geo_e.get("virages", {}).has(_glisse_k):
		var delta := absf(float(_geo_e["virages"][_glisse_k]["delta"]))
		var d := Route.local(ll[0], ll[1], q["lat"], q["lon"]).length()
		var f := 1.0 / cos(delta * 0.5) - 1.0
		if f > 1e-6:
			# Arrondi par défaut (jamais au-dessus du maximum tracé), 0,01 NM au moins : la pastille ne disparaît pas.
			q["rayon"] = clampf(floorf(d / f / MILLE * 100.0) / 100.0 * MILLE, 0.01 * MILLE, Route.RAYON_MAX)
	_modifier()
	return true


func relacher() -> void:
	_glisse = ""


## Clic droit sur la carte, Edit Route ouverte (UG 8-5 à 8-8).
func contexte(menu: PopupMenu, p: Vector2) -> void:
	if not _edition_active() or e._zone == null:
		return
	if _onglet_cps():
		var c := _cp_sous(p)
		menu.set_meta("route_cp", c)
		if c >= 0:
			menu.add_item("Delete Critical Point", CTX_SUPPRIMER_CP)
			menu.add_separator()
			return
	menu.add_item("Add Waypoint", CTX_AJOUTER)
	menu.add_item("Add Waypoint to Beginning", CTX_AJOUTER_DEBUT)
	var k := _point_sous(p)
	var b := _branche_sous(p) if k < 0 else -1
	menu.set_meta("route_k", k)
	menu.set_meta("route_b", b)
	if k >= 0:
		menu.add_item("Delete Waypoint", CTX_SUPPRIMER)
	elif b >= 0:
		menu.add_item("Insert New Waypoint", CTX_INSERER)
	menu.add_separator()


func choisir_contexte(menu: PopupMenu, id: int, p: Vector2) -> void:
	var ll := _lat_lon(p)
	match id:
		CTX_AJOUTER:
			_ajouter(ll[0], ll[1], _nombre_points())
		CTX_AJOUTER_DEBUT:
			_ajouter(ll[0], ll[1], 0)
		CTX_INSERER:
			_ajouter(ll[0], ll[1], int(menu.get_meta("route_b", 0)) + 1)
		CTX_SUPPRIMER:
			_supprimer_point(int(menu.get_meta("route_k", 0)))
		CTX_SUPPRIMER_CP:
			_supprimer_cp(int(menu.get_meta("route_cp", 0)))


# --- Dessin sur la carte ----------------------------------------------------------------------------------------------

## Dessin d'une route en coordonnées de la carte, refait au changement de route, de zone ou de réglage : points,
## branches entières, chemin prévu (droites entre virages et arcs), couloir XTD, lignes de barre, étiquettes, pastilles.
func _dessin(edite: bool) -> Dictionary:
	var route := edition if edite else surveillee
	var geo := _geo_e if edite else _geo_s
	if route.is_empty() or geo.is_empty() or e._zone == null:
		return {}
	var cache := _dessin_e if edite else _dessin_s
	if not cache.is_empty() and cache["zone"] == e._zone.nom:
		return cache
	var points: Array = route["points"]
	var n := points.size()
	var wp := PackedVector2Array()
	for p: Dictionary in points:
		wp.append(_carte(p["lat"], p["lon"]))
	var d := {"zone": e._zone.nom, "wp": wp, "branches": [], "droites": [], "arcs": {}, "xtd": [], "wol": [],
			"pastilles": {}, "etiquettes": []}
	var virages: Dictionary = geo["virages"]
	for k in n - 1:
		var a: Dictionary = points[k]
		var b: Dictionary = points[k + 1]
		d["branches"].append(_loxo(a["lat"], a["lon"], b["lat"], b["lon"], 0.0))
		var debut: Array = [a["lat"], a["lon"]] if not virages.has(k) else Array(virages[k]["t2"])
		var fin: Array = [b["lat"], b["lon"]] if not virages.has(k + 1) else Array(virages[k + 1]["t1"])
		d["droites"].append(_loxo(debut[0], debut[1], fin[0], fin[1], 0.0))
		d["xtd"].append(_loxo(debut[0], debut[1], fin[0], fin[1], -float(b["xtd_babord"])))
		d["xtd"].append(_loxo(debut[0], debut[1], fin[0], fin[1], float(b["xtd_tribord"])))
		var milieu := Route.depuis_local(Route.local(b["lat"], b["lon"], a["lat"], a["lon"]) * 0.5, a["lat"], a["lon"])
		d["etiquettes"].append([_carte(milieu[0], milieu[1]), (wp[k + 1] - wp[k]).normalized(),
				float(geo["branches"][k]["route"]), float(b["vitesse"])])
	for k: int in virages:
		var v: Dictionary = virages[k]
		var p: Dictionary = points[k]
		var s := signf(float(v["delta"]))
		# ESTIME : virage de moins de 1°, ni arc ni pastille (le rayon n'y a plus de sens à l'écran).
		if float(v["rayon"]) > 0.0 and absf(float(v["delta"])) > 0.01745:
			d["arcs"][k] = _arc(p, v, 0.0)
			d["xtd"].append(_arc(p, v, s * float(p["xtd_tribord"])))   # tribord : dedans d'un virage sur tribord
			d["xtd"].append(_arc(p, v, -s * float(p["xtd_babord"])))
			d["pastilles"][k] = _carte(v["milieu"][0], v["milieu"][1])
		var w := _carte(v["wol"][0], v["wol"][1])
		var avant := (wp[k] - wp[k - 1]).normalized()
		var apres := (wp[k + 1] - wp[k]).normalized()
		d["wol"].append([w, Vector2(-avant.y, avant.x), apres, k])
	if edite:
		_dessin_e = d
	else:
		_dessin_s = d
	return d


## Loxodromie (droite du plan de Mercator local), décalée de `decalage` m sur tribord, en points de la carte (un par
## mille au plus).
func _loxo(lat1: float, lon1: float, lat2: float, lon2: float, decalage: float) -> PackedVector2Array:
	var fin := Route.local(lat2, lon2, lat1, lon1)
	var u := fin.normalized()
	var cote := Vector2(u.y, -u.x) * decalage
	var n := maxi(1, ceili(fin.length() / MILLE))
	var sortie := PackedVector2Array()
	for i in n + 1:
		var ll := Route.depuis_local(fin * (float(i) / n) + cote, lat1, lon1)
		sortie.append(_carte(ll[0], ll[1]))
	return sortie


## Arc du virage (plan local au point), rayon R − `rentre` (rentre > 0 : vers le centre).
func _arc(p: Dictionary, v: Dictionary, rentre: float) -> PackedVector2Array:
	var lat0: float = p["lat"]
	var lon0: float = p["lon"]
	var c := Route.local(v["centre"][0], v["centre"][1], lat0, lon0)
	var t1 := Route.local(v["t1"][0], v["t1"][1], lat0, lon0)
	var t2 := Route.local(v["t2"][0], v["t2"][1], lat0, lon0)
	var a1 := (t1 - c).angle()
	var balayage := wrapf((t2 - c).angle() - a1, -PI, PI)
	var r := maxf(float(v["rayon"]) - rentre, 0.0)
	var n := maxi(2, ceili(absf(balayage) / PAS_ARC))
	var sortie := PackedVector2Array()
	for i in n + 1:
		var ll := Route.depuis_local(c + Vector2.from_angle(a1 + balayage * i / n) * r, lat0, lon0)
		sortie.append(_carte(ll[0], ll[1]))
	return sortie


func dessiner(cv: CanvasItem, vue: Transform2D) -> void:
	var k: float = e._intensite()
	var palette: int = e.palette
	if not surveillee.is_empty():
		_dessiner_route(cv, vue, _dessin(false), surveillee, PLRTE[palette], false)
	if not edition.is_empty():
		_dessiner_route(cv, vue, _dessin(true), edition, APLRT[palette], _edition_active())
		var d := _dessin(true)
		if not d.is_empty() and _point_choisi():
			_dessiner_choisi(cv, vue, d, Color(ROSE.r * k, ROSE.g * k, ROSE.b * k))
	for q: String in ["s", "e"]:
		var route := edition if q == "e" else surveillee
		if route.is_empty() or e._zone == null:
			continue
		var teinte: Color = (APLRT if q == "e" else PLRTE)[palette]
		if montrer_regions[q]:
			# Régions de sécurité de la route (UG 8-21) : trait fin, couleur de la route.
			for r: Dictionary in _regions[q]:
				for poly: PackedVector2Array in r["polygones"]:
					var pts := PackedVector2Array()
					for p in poly:
						pts.append(vue * Repere.point_carte(p.x, p.y))
					pts.append(pts[0])
					cv.draw_polyline(pts, teinte, 1.0, true)
		# Points critiques (UG 8-23, 8-38) : carrés de la couleur de la route, le choisi plus grand en rose ; hors de la
		# route, vert (UG 8-24).
		var cps := _cps(q)
		var hors: PackedInt32Array = (_geo_e if q == "e" else _geo_s).get("cps_hors", PackedInt32Array())
		for j in cps.size():
			var o := vue * _carte(float(cps[j]["lat"]), float(cps[j]["lon"]))
			var choisi_ := j == _cp(q)
			var cote: float = e._px_mm(CP_MM if choisi_ else CP_PETIT_MM)
			var c := teinte
			if choisi_:
				c = Color(ROSE.r * k, ROSE.g * k, ROSE.b * k)
			if hors.has(j):
				c = e._c("CHGRN")
			cv.draw_rect(Rect2(o - Vector2(cote, cote) * 0.5, Vector2(cote, cote)), c)
			if etiquettes_wpt:
				cv.draw_string(e._police, o + Vector2(cote, -cote), Route.nom_cp(route, j), HORIZONTAL_ALIGNMENT_LEFT, -1,
						e.TAILLE_PETITE, c)


func _dessiner_route(cv: CanvasItem, vue: Transform2D, d: Dictionary, route: Dictionary, teinte: Color,
		pastilles: bool) -> void:
	if d.is_empty():
		return
	var cadre: Rect2 = e._visible()
	for poly: PackedVector2Array in d["branches"]:
		_tirets(cv, vue, poly, TIRETS_BRANCHE, teinte, 1.0, cadre)
	for poly: PackedVector2Array in d["droites"]:
		_tirets(cv, vue, poly, TIRETS_CHEMIN, teinte, 2.0, cadre)
	for k: int in d["arcs"]:
		_tirets(cv, vue, d["arcs"][k], TIRETS_CHEMIN, teinte, 2.0, cadre)
	if lignes_xtd:
		var rouge: Color = e._c("CHRED")
		for poly: PackedVector2Array in d["xtd"]:
			cv.draw_polyline(vue * poly, rouge, 1.0, true)
	var r: float = e._px_mm(CERCLE_MM)
	var police: Font = e._police
	var taille: int = e.TAILLE_PETITE
	var wp: PackedVector2Array = d["wp"]
	for k in wp.size():
		var p := vue * wp[k]
		cv.draw_arc(p, r, 0.0, TAU, 24, teinte, 1.5, true)
		cv.draw_circle(p, 1.2, teinte, true, -1.0, true)
		if etiquettes_wpt:
			cv.draw_string(police, p + Vector2(r + 3.0, -r - 2.0), Route.nom_point(route, k), HORIZONTAL_ALIGNMENT_LEFT, -1,
					taille, teinte)
	var l: float = e._px_mm(WOL_MM)
	for w: Array in d["wol"]:
		var p: Vector2 = vue * (w[0] as Vector2)
		var dir := vue.basis_xform(w[2] if wol_parallele else w[1]).normalized()
		cv.draw_line(p - dir * l, p + dir * l, teinte, 1.5, true)
		if etiquettes_wol:
			cv.draw_string(police, p + dir * l + Vector2(3.0, -3.0), "WO(%d)" % (int(w[3]) + 1), HORIZONTAL_ALIGNMENT_LEFT, -1,
					taille, teinte)
	if relevements or vitesses:
		for t: Array in d["etiquettes"]:
			var p: Vector2 = vue * (t[0] as Vector2)
			var dir := vue.basis_xform(t[1]).normalized()
			var normale := Vector2(-dir.y, dir.x) * 14.0
			if relevements:
				cv.draw_string(police, p + normale - Vector2(20.0, -4.0), "%05.1f°" % rad_to_deg(float(t[2])),
						HORIZONTAL_ALIGNMENT_LEFT, -1, taille, teinte)
			if vitesses:
				var texte := "%.1f kn" % (float(t[3]) / NOEUD)
				var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
				var q := p - normale - Vector2(largeur * 0.5, -4.0)
				cv.draw_rect(Rect2(q - Vector2(2.0, taille), Vector2(largeur + 4.0, taille + 4.0)), teinte, false, 1.0)
				cv.draw_string(police, q, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, teinte)
	if pastilles:
		for k: int in d["pastilles"]:
			cv.draw_circle(vue * (d["pastilles"][k] as Vector2), 3.0, teinte, true, -1.0, true)


## Point choisi, ses branches et son virage dans la couleur d'édition (UG 8-7).
func _dessiner_choisi(cv: CanvasItem, vue: Transform2D, d: Dictionary, teinte: Color) -> void:
	var cadre: Rect2 = e._visible()
	for k: int in [choisi - 1, choisi]:
		if k >= 0 and k < (d["branches"] as Array).size():
			_tirets(cv, vue, d["branches"][k], TIRETS_BRANCHE, teinte, 1.5, cadre)
			_tirets(cv, vue, d["droites"][k], TIRETS_CHEMIN, teinte, 2.0, cadre)
	if d["arcs"].has(choisi):
		_tirets(cv, vue, d["arcs"][choisi], TIRETS_CHEMIN, teinte, 2.0, cadre)
		cv.draw_circle(vue * (d["pastilles"][choisi] as Vector2), 3.5, teinte, true, -1.0, true)
	cv.draw_arc(vue * (d["wp"][choisi] as Vector2), e._px_mm(CERCLE_MM), 0.0, TAU, 24, teinte, 2.0, true)


## Ligne brisée en tirets, motif continu d'un segment au suivant ; segments hors du cadre sautés ; un segment très long
## (grande échelle) passe par le découpage de l'écran (motif recalé).
func _tirets(cv: CanvasItem, vue: Transform2D, poly: PackedVector2Array, motif: Vector2, teinte: Color, largeur: float,
		cadre: Rect2) -> void:
	var pas := motif.x + motif.y
	var phase := 0.0
	var segments := PackedVector2Array()
	for i in poly.size() - 1:
		var a := vue * poly[i]
		var b := vue * poly[i + 1]
		var l := a.distance_to(b)
		if l < 1e-3:
			continue
		if not cadre.intersects(Rect2(a, Vector2.ZERO).expand(b).grow(1.0)):
			phase = fmod(phase + l, pas)
			continue
		if l > 2000.0:
			e._tirets(cv, a, b, motif.x, motif.y, teinte, largeur, cadre)
			phase = 0.0
			continue
		var dir := (b - a) / l
		var s := -phase
		while s < l:
			var s0 := maxf(s, 0.0)
			var s1 := minf(s + motif.x, l)
			if s1 > s0:
				segments.append(a + dir * s0)
				segments.append(a + dir * s1)
			s += pas
		phase = fmod(phase + l, pas)
	if not segments.is_empty():
		cv.draw_multiline(segments, teinte, largeur, true)


# --- Page CID Route et Steering Mode & Route Info ---------------------------------------------------------------------

## Page CID Route (UG 12-8), groupe des données de la route : nom, état, Leg Bearing, To, Cross Track Distance (valeur
## et barre), DWOL, TWOL, WPT ETA, BTW, Next WPT, Overall TWOL, Final ETA ; tirets sans valeur valide (UG 8-31).
## Hauteur du groupe de la page Route (px) : nom et état, 3 lignes, barre de l'écart, 7 lignes.
## To WPT DIST (ETDEL, 15/11/2026, remarque 19 : cap et distance du point visé depuis la position ; BTW de la figure donne
## le cap, la notice ne nomme pas la distance) : loxodromie depuis la position de l'ECDIS, calculée par le suivi.
func hauteur_page() -> float:
	return 13.0 * e.H_LIGNE + 34.0


func dessiner_page(y: float, h: float) -> float:
	var s := suivi
	var lp: float = e._lp
	var marge: float = e.MARGE
	_valeur(Rect2(marge, y, lp - 2.0 * marge, e.H_LIGNE), str(surveillee.get("nom", "")) if not surveillee.is_empty()
			else "", HORIZONTAL_ALIGNMENT_CENTER)
	_valeur(Rect2(marge, y + e.H_LIGNE, lp - 2.0 * marge, e.H_LIGNE), str(s.get("texte", "")), HORIZONTAL_ALIGNMENT_CENTER)
	var xtd := float(s.get("xtd", NAN))
	var lignes := [["Leg Bearing", _angle(float(s.get("route_branche", NAN)))],
			["To", Route.nom_point(surveillee, int(s.get("vers", -1))) if int(s.get("vers", -1)) >= 0 else ""],
			["Cross Track Distance", _texte_xtd(xtd)]]
	var yy: float = y + 2.0 * e.H_LIGNE
	for ligne: Array in lignes:
		_ligne(yy, ligne[0], ligne[1])
		yy += e.H_LIGNE
	_barre_xtd(Rect2(marge + 8.0, yy + 2.0, lp - 2.0 * marge - 16.0, 28.0), xtd, s)
	yy += 34.0
	var utc := _utc()
	for ligne: Array in [["DWOL", _nm(float(s.get("dwol", NAN)))], ["TWOL", Route.texte_hms(float(s.get("twol", NAN)))],
			["WPT ETA", _texte_date(utc + float(s.get("dist_wpt", NAN)) / _sog())], ["BTW", _angle(float(s.get("btw", NAN)))],
			["To WPT DIST", _nm(float(s.get("dist_directe", NAN)))],
			["Next WPT", Route.nom_point(surveillee, int(s.get("suivant", -1))) if int(s.get("suivant", -1)) >= 0 else ""],
			["Overall TWOL", Route.texte_hms(float(s.get("duree_reste", NAN)))],
			["Final ETA", _texte_date(utc + float(s.get("duree_reste", NAN)))]]:
		_ligne(yy, ligne[0], ligne[1])
		yy += e.H_LIGNE
	return y + h


## Bloc Leg and Turn du CID (remarque 19 d'ETDEL) : grandeurs de l'onglet Leg & Turn de Monitor Route que le bloc Route
## Data ne montre pas déjà (Leg Bearing, DWOL et TWOL y sont) ; tirets sans route surveillée.
const LIGNES_BRANCHE := ["Turn Radius", "Plan ROT", "Planned SPD", "Present SPD", "Required ROT", "ETA", "Time Zone",
		"Next Leg BRG", "Next Leg DIST"]


func hauteur_branche() -> float:
	return (LIGNES_BRANCHE.size() + 1) * e.H_LIGNE


func dessiner_branche(y: float, h: float) -> float:
	e._titre_dans(Rect2(e.MARGE, y, e._lp - 2.0 * e.MARGE, e.H_LIGNE), "Leg & Turn")
	var valeurs := valeurs_branche()
	var yy: float = y + e.H_LIGNE
	for cle: String in LIGNES_BRANCHE:
		_ligne(yy, cle, valeurs[cle])
		yy += e.H_LIGNE
	return y + h


func _ligne(y: float, libelle: String, valeur: String) -> void:
	var lp: float = e._lp
	var marge: float = e.MARGE
	e._texte_dans(Rect2(marge, y, (lp - 2.0 * marge) * 0.5, e.H_LIGNE), libelle, e.LIBELLE, e.TAILLE_PETITE)
	_valeur(Rect2(marge + (lp - 2.0 * marge) * 0.3, y, (lp - 2.0 * marge) * 0.7, e.H_LIGNE), valeur,
			HORIZONTAL_ALIGNMENT_RIGHT)


## Valeur de la route : blanche (figure UG 12-8), posée sur le fond ; tirets sans valeur.
func _valeur(r: Rect2, texte: String, alignement: HorizontalAlignment) -> void:
	e._texte_dans(r, _txt(texte), e.BLANC, e.TAILLE, alignement)


## Barre de l'écart (UG 12-8) : 0 au milieu, bords aux limites XTD de la branche (ESTIME), bloc gris jusqu'à l'écart.
func _barre_xtd(r: Rect2, xtd: float, s: Dictionary) -> void:
	var cv: CanvasItem = e._cv
	var milieu := r.get_center().x
	var limites := Vector2(float(s.get("xtd_babord", NAN)), float(s.get("xtd_tribord", NAN)))
	if is_finite(xtd) and is_finite(limites.x) and is_finite(limites.y):
		var limite := limites.y if xtd >= 0.0 else limites.x
		var x := milieu + clampf(xtd / maxf(limite, 1.0), -1.0, 1.0) * r.size.x * 0.5
		ThemeEcdis.case(cv, Rect2(minf(milieu, x), r.position.y + 2.0, absf(x - milieu), 12.0), e.LIBELLE)
	var segments := PackedVector2Array([Vector2(r.position.x, r.position.y + 14.0), Vector2(r.end.x, r.position.y + 14.0)])
	for i in range(-3, 4):
		var x := milieu + i * r.size.x / 6.0
		segments.append_array([Vector2(x, r.position.y + 6.0), Vector2(x, r.position.y + 14.0)])
		var limite := limites.y if i > 0 else limites.x
		var texte := "%d" % roundi(absf(i) / 3.0 * limite) if is_finite(limite) else ("0" if i == 0 else "")
		e._texte_dans(Rect2(x - 14.0, r.position.y + 14.0, 28.0, 14.0), texte, e.LIBELLE, e.TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_CENTER)
	cv.draw_multiline(segments, e.BLANC, 1.0, true)


## Steering Mode & Route Info (UG 12-3) : à gauche cap, giration, STW, SOG, COG, sonde, position ; à droite la route
## surveillée (tirets sans route), date et heure. Track Control non simulé.
func _dessiner_steering(dessin: Control) -> void:
	var cv = e._cv
	var lp = e._lp
	var zones: Dictionary = e._zones.duplicate()
	e._cv = dessin
	e._lp = 290.0
	var m = e._mesure
	e._texte_dans(Rect2(0.0, 0.0, 120.0, e.H_LIGNE), "Selected Mode", e.LIBELLE, e.TAILLE_PETITE)
	e._texte_dans(Rect2(130.0, 0.0, 420.0, e.H_LIGNE), "Track Control Not Configured", e.BLANC, e.TAILLE,
			HORIZONTAL_ALIGNMENT_CENTER)
	var y: float = e._filet_sous(e.H_LIGNE)
	y = e._bloc_cap(y, e.H_CAP, "HDG", m.cap_vrai if m != null else NAN, e._nom_source(Protocole.INSTRUMENT_GYRO, "Gyro"),
			Protocole.INSTRUMENT_GYRO)
	y = e._bloc_cog_rot(e._filet_sous(y), e.H_COG_ROT)
	y = e._filet_sous(y)
	var eau: Vector2 = e._vitesse_eau()
	var sog: float = m.vitesse_fond if m != null else NAN
	var profondeur: float = m.sondes[0] if m != null and m.sondes.size() > 0 else NAN
	e._ligne(y, "STW", e._vitesse(eau.x), Protocole.INSTRUMENT_LOCH, "Log", e.TAILLE, false)
	e._ligne(y + e.H_LIGNE, "SOG", e._vitesse(sog), "sog", e._nom_source("sog", "GPS"), e.TAILLE, false)
	e._ligne(y + 2.0 * e.H_LIGNE, "DEPTH", "%.1f m" % profondeur if is_finite(profondeur) else "",
			Protocole.INSTRUMENT_SONDEUR, "DBT", e.TAILLE, false)
	y = e._filet_sous(y + 3.0 * e.H_LIGNE)
	e._bloc_position(y, e.H_DEUX_LIGNES)
	dessin.draw_set_transform(Vector2(294.0, 0.0))
	e._lp = dessin.size.x - 294.0
	var s := suivi
	var l: float = e._lp
	dessin.draw_line(Vector2(-4.5, e.H_LIGNE), Vector2(-4.5, dessin.size.y), ThemeEcdis.FILET, 1.0)
	e._titre_dans(Rect2(0.0, e.H_LIGNE + 6.0, l, e.H_LIGNE), "Route Information")
	_valeur(Rect2(e.MARGE, 2.0 * e.H_LIGNE + 6.0, l - 2.0 * e.MARGE, e.H_LIGNE), str(surveillee.get("nom", "")),
			HORIZONTAL_ALIGNMENT_CENTER)
	var utc := _utc()
	var yy: float = 3.0 * e.H_LIGNE + 10.0
	for ligne: Array in [["Leg Bearing", _angle(float(s.get("route_branche", NAN)))],
			["To", Route.nom_point(surveillee, int(s.get("vers", -1))) if int(s.get("vers", -1)) >= 0 else ""],
			["Cross Track Error", _texte_xtd(float(s.get("xtd", NAN)))], ["DWOL", _nm(float(s.get("dwol", NAN)))],
			["TWOL", Route.texte_hms(float(s.get("twol", NAN)))],
			["WPT ETA", _texte_date(utc + float(s.get("dist_wpt", NAN)) / _sog())],
			["Next Leg Bearing", _angle(float(s.get("route_suivante", NAN)))],
			["Next WPT", Route.nom_point(surveillee, int(s.get("suivant", -1))) if int(s.get("suivant", -1)) >= 0 else ""],
			["Overall TTG", Route.texte_hms(float(s.get("duree_reste", NAN)))],
			["Final ETA", _texte_date(utc + float(s.get("duree_reste", NAN)))]]:
		_ligne(yy, ligne[0], ligne[1])
		yy += e.H_LIGNE
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc))) if is_finite(utc) else {}
	_ligne(yy + 6.0, "System Date", _texte_date(utc).left(11))
	_ligne(yy + 6.0 + e.H_LIGNE, "System Time", "%02d:%02d:%02d UTC" % [t["hour"], t["minute"], t["second"]] if not t.is_empty()
			else "")
	dessin.draw_set_transform(Vector2.ZERO)
	e._zones = zones
	e._cv = cv
	e._lp = lp


# --- Textes -----------------------------------------------------------------------------------------------------------

func _utc() -> float:
	return float(e._instrument("heure").get("utc", NAN))


func _sog() -> float:
	var m = e._mesure
	return m.vitesse_fond if m != null and float(m.vitesse_fond) >= Route.SOG_MIN else NAN


static func _txt(texte: Variant) -> String:
	var t := str(texte)
	return t if not t.is_empty() else "------"


static func _angle(rad: float) -> String:
	return "%05.1f°" % fposmod(rad_to_deg(rad), 360.0) if is_finite(rad) else ""


static func _nm(m: float) -> String:
	return "%.2f NM" % (m / MILLE) if is_finite(m) else ""


static func _kn(ms: float) -> String:
	return "%.1f kn" % (ms / NOEUD) if is_finite(ms) else ""


static func _rot(rad_s: float) -> String:
	return "%.0f °/min" % (rad_to_deg(rad_s) * 60.0) if is_finite(rad_s) else ""


## Écart : en mètres sous 0,1 NM, en milles au-delà (figures UG 12-8 et 8-31), PORT ou STBD.
static func _texte_xtd(xtd: float) -> String:
	if not is_finite(xtd):
		return ""
	var cote := "STBD" if xtd >= 0.0 else "PORT"
	return "%d m %s" % [roundi(absf(xtd)), cote] if absf(xtd) < 0.1 * MILLE else "%.2f NM %s" % [absf(xtd) / MILLE, cote]


const MOIS := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


## Date « 13 Sep 2017 06:33 » (UG 12-8).
static func _texte_date(unix: float) -> String:
	if not is_finite(unix) or unix <= 0.0:
		return ""
	var t := Time.get_datetime_dict_from_unix_time(int(roundf(unix)))
	return "%02d %s %04d %02d:%02d" % [t["day"], MOIS[int(t["month"]) - 1], t["year"], t["hour"], t["minute"]]


## Lecture de « 13 Sep 2017 06:33 » (UTC) ; NAN sinon.
static func _lire_date(texte: String) -> float:
	var morceaux := texte.strip_edges().split(" ", false)
	if morceaux.size() != 4 or not morceaux[3].contains(":"):
		return NAN
	var mois := MOIS.find(morceaux[1].capitalize())
	if mois < 0 or not morceaux[0].is_valid_int() or not morceaux[2].is_valid_int():
		return NAN
	var hm := morceaux[3].split(":")
	if hm.size() != 2 or not hm[0].is_valid_int() or not hm[1].is_valid_int():
		return NAN
	return float(Time.get_unix_time_from_datetime_dict({"year": morceaux[2].to_int(), "month": mois + 1,
			"day": morceaux[0].to_int(), "hour": hm[0].to_int(), "minute": hm[1].to_int(), "second": 0}))


# --- Essais -----------------------------------------------------------------------------------------------------------

## --ecdis-essai (clés route_*) : route_points=lat:lon:rayonNM/… (route en préparation), route_nom=<nom>,
## route_enregistrer, route_ouvrir=<nom>, route_surveiller=<nom>, route_fenetre=<fonction> (répétable),
## route_choisi=<rang>, route_onglet=<rang de l'onglet d'Edit Route>, route_affichage (toutes les étiquettes),
## route_journal (suivi dans la sortie), route_souris (essai_souris). Vrai si la clé est d'ici.
func essai(cle: String, valeur: String) -> bool:
	match cle:
		"route_points":
			edition = Route.nouvelle()
			_etd = _utc()
			for morceau in valeur.split("/", false):
				var c := morceau.split(":")
				var p := Route.point(c[0].to_float(), c[1].to_float())
				if c.size() > 2:
					p["rayon"] = c[2].to_float() * MILLE
				(edition["points"] as Array).append(p)
			_modifier()
		"route_nom":
			edition["nom"] = valeur
			_chemin_e = Route.chemin(valeur)
		"route_enregistrer":
			_geo_e = _geometrie(edition)
			_enregistrer()
			print("PHILEAS ECDIS route enregistrée %s : %s" % [Route.chemin(str(edition["nom"])),
					JSON.stringify(edition["points"], "", true, true)])
		"route_ouvrir":
			ouvrir_route(Route.chemin(valeur))
			print("PHILEAS ECDIS route ouverte %s : %s" % [Route.chemin(valeur),
					JSON.stringify(edition.get("points", []), "", true, true)])
		"route_surveiller":
			surveiller_route(Route.chemin(valeur))
		"route_fenetre":
			ouvrir(valeur)
		"route_choisi":
			choisi = valeur.to_int()
			_maj_edition()
		"route_onglet":
			(_ui["onglets"] as TabContainer).current_tab = valeur.to_int()
		"route_onglet_m":
			(_ui["onglets_m"] as TabContainer).current_tab = valeur.to_int()
		"route_cp":
			var c := valeur.split(":")
			_ajouter_cp(c[0].to_float(), c[1].to_float())
			if c.size() > 2:
				edition["points_critiques"][cp_choisi]["proximite"] = c[2].to_float()
				edition["points_critiques"][cp_choisi]["alarme"] = c.size() > 3 and c[3] == "alarm"
				_modifier()
		"route_regions":
			montrer_regions["e"] = true
			montrer_regions["s"] = true
			_synchroniser()
		"route_cp_suivi":
			cp_suivi = valeur.to_int()
			_maj_cps("s")
		"route_cp_choisi":
			_choisir_cp("e", valeur.to_int())
		"route_cp_nouveau":
			_nouveau_cp()
			print("PHILEAS ECDIS point critique New : %s ; erreurs : %s" % [str(edition["points_critiques"][cp_choisi]),
					str(_geo_e.get("erreurs", []))])
		"route_danger":
			# Premier danger de l'onglet Dngrs choisi (après le contrôle) : montré sur la carte.
			_essai_danger = valeur
		"route_affichage":
			for c: String in ["etiquettes_wpt", "etiquettes_wol", "relevements", "vitesses", "lignes_xtd"]:
				set(c, true)
		"route_journal":
			_essai_journal = true
		"route_souris":
			e._essai_points += "route_souris;"         # après la première position : essai_souris()
		_:
			return false
	return true


## --ecdis-essai route_souris : la souris par les mêmes fonctions que les clics (menu contextuel, appui, glissé,
## relâché) : trois points ajoutés, un inséré sur la première branche, le troisième tiré de 40 px, le rayon du virage le
## plus franc tiré de 20 px, le premier supprimé ; contrôles par assertions, résumé dans la sortie.
func essai_souris() -> void:
	var t: Vector2 = e._zone_carte.size
	var menu: PopupMenu = e._contexte
	ouvrir("edit")
	for f: Vector2 in [Vector2(0.3, 0.6), Vector2(0.55, 0.55), Vector2(0.8, 0.3)]:
		menu.clear()
		contexte(menu, t * f)
		choisir_contexte(menu, CTX_AJOUTER, t * f)
	assert(_nombre_points() == 3, "trois points ajoutés")
	var vue: Transform2D = e.vue_ecran()
	var d := _dessin(true)
	var milieu: Vector2 = (vue * (d["wp"][0] as Vector2) + vue * (d["wp"][1] as Vector2)) * 0.5
	menu.clear()
	contexte(menu, milieu)
	assert(menu.get_item_index(CTX_INSERER) >= 0, "Insert New Waypoint sur la branche")
	choisir_contexte(menu, CTX_INSERER, milieu)
	assert(_nombre_points() == 4 and choisi == 1, "point inséré")
	d = _dessin(true)
	var p: Vector2 = vue * (d["wp"][2] as Vector2)
	var avant := [float(edition["points"][2]["lat"]), float(edition["points"][2]["lon"])]
	assert(appuyer(p) and _glisse == "point", "prise du point")
	glisser(p + Vector2(40.0, 0.0))
	relacher()
	assert(float(edition["points"][2]["lon"]) > avant[1], "point tiré vers l'Est")
	d = _dessin(true)
	var k := -1
	for j: int in d["pastilles"]:
		if k < 0 or absf(float(_geo_e["virages"][j]["delta"])) > absf(float(_geo_e["virages"][k]["delta"])):
			k = j                                 # virage le plus franc
	var q: Vector2 = vue * (d["pastilles"][k] as Vector2)
	var rayon := float(edition["points"][k]["rayon"])
	assert(appuyer(q) and _glisse == "rayon", "prise de la pastille")
	glisser(q + (q - vue * (d["wp"][k] as Vector2)).normalized() * 20.0)
	relacher()
	assert(float(edition["points"][k]["rayon"]) > rayon, "rayon agrandi en éloignant la pastille du point")
	p = vue * (_dessin(true)["wp"][0] as Vector2)
	menu.clear()
	contexte(menu, p)
	assert(menu.get_item_index(CTX_SUPPRIMER) >= 0, "Delete Waypoint sur le point")
	choisir_contexte(menu, CTX_SUPPRIMER, p)
	assert(_nombre_points() == 3, "point supprimé")
	# Saisie liée au point qui avait le focus : latitude tapée pour WPT1, puis « > » : WPT1 change, WPT2 non ; focus
	# repris et rendu sans rien changer : route non modifiée.
	(_ui["onglets"] as TabContainer).current_tab = 1
	var champ: LineEdit = _ui["lat"]
	_choisir(0)
	var lat0 := float(edition["points"][0]["lat"])
	var lat1 := float(edition["points"][1]["lat"])
	champ.grab_focus()
	champ.text = e._latitude(lat0 + 0.001)
	_choisir(1)
	assert(absf(float(edition["points"][0]["lat"]) - lat0 - 0.001) < 1e-5, "latitude appliquée au point saisi")
	assert(float(edition["points"][1]["lat"]) == lat1, "autre point inchangé")
	modifiee = false
	champ.grab_focus()
	champ.release_focus()
	assert(not modifiee, "texte inchangé : route non modifiée")
	print("PHILEAS ECDIS route_souris : %d points, rayon du virage %d : %.0f m -> %.0f m, erreurs %s" % [_nombre_points(),
			k + 1, rayon, float(edition["points"][k - 1]["rayon"]), _geo_e["erreurs"]])
