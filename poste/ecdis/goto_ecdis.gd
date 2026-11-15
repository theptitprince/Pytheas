# ETDEL © 2026 — Phileas ECDIS : Goto (lieux nommés, centre de la carte porté sur une position)
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, UG 3-30 à 3-33, figures UG 3-32 et 3-33) : fenêtre Goto
# ouverte par Goto.. du menu de la carte (position cliquée) ou par le bouton Goto de la Lower Toolbar (centre de la carte,
# ESTIME : la notice ne dit pas la position montrée), juste au-dessus de ce bouton ; LAT, LON, Go ; Locations (liste
# triée par nom, <New Location> en tête) ; Update, Delete, Create.., Rename ; nom saisi ou { Auto-Generate Name }
# (date et heure). Go porte la position au centre de la carte et coupe les TM limits (TM Limits Off). Lieux gardés avec
# les réglages de l'ECDIS (clé goto_lieux).
extends RefCounted

const Route := preload("res://poste/ecdis/route_ecdis.gd")

const NOUVEAU := "<New Location>"
const AUTO := "{ Auto-Generate Name }"

var e                                           # écran ECDIS (ecran_ecdis.gd), non typé : pas de préchargement circulaire
var lieux := {}                                 # nom → [lat, lon] (degrés)
var _f: PanelContainer
var _ui := {}
var _nommer := ""                               # « create » ou « rename » : nom en saisie


func reglages() -> Dictionary:
	return {"goto_lieux": lieux}


func lire_reglages(f: ConfigFile) -> void:
	lieux.clear()
	var lus: Dictionary = e._lire(f, "goto_lieux", {})
	for nom: Variant in lus:
		var ll: Variant = lus[nom]
		if ll is Array and ll.size() == 2 and (ll[0] is float or ll[0] is int) and (ll[1] is float or ll[1] is int) \
				and absf(float(ll[0])) < 90.0 and absf(float(ll[1])) <= 180.0:
			lieux[str(nom)] = [float(ll[0]), float(ll[1])]


func construire() -> void:
	var f: Array = e._creer_fenetre("Goto", Vector2.ZERO)
	_f = f[0]
	var r = e._routes
	var corps: VBoxContainer = f[2]
	var h: HBoxContainer = r._rangee(corps)
	var g := GridContainer.new()
	g.columns = 2
	h.add_child(g)
	for cle: String in ["LAT", "LON"]:
		r._etiquette(g, cle)
		var saisie := LineEdit.new()
		saisie.custom_minimum_size = Vector2(130.0, 0.0)
		g.add_child(saisie)
		_ui[cle] = saisie
	r._bouton(h, "Go", _aller).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	r._etiquette(corps, "Locations")
	var liste := OptionButton.new()
	liste.focus_mode = Control.FOCUS_NONE
	liste.get_popup().theme = e._theme_popups
	liste.item_selected.connect(func(_i: int) -> void: _choisir())
	corps.add_child(liste)
	_ui["liste"] = liste
	h = r._rangee(corps)
	var nom := LineEdit.new()
	nom.placeholder_text = AUTO
	nom.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nom.text_submitted.connect(func(_t: String) -> void: _valider_nom())
	h.add_child(nom)
	_ui["nom"] = nom
	r._bouton(h, "OK", _valider_nom)
	_ui["ligne_nom"] = h
	g = GridContainer.new()
	g.columns = 2
	corps.add_child(g)
	_ui["update"] = r._bouton(g, "Update", func() -> void: _garder(_choisi()))
	_ui["delete"] = r._bouton(g, "Delete", func() -> void:
		lieux.erase(_choisi())
		e._enregistrer()
		_remplir(""))
	r._bouton(g, "Create..", func() -> void: _demander_nom("create"))
	_ui["rename"] = r._bouton(g, "Rename", func() -> void: _demander_nom("rename"))


## Fenêtre ouverte sur la position (lat, lon) (UG 3-32 : « displays the L/L position selected »), juste au-dessus du
## bouton Goto de la Lower Toolbar.
func ouvrir(lat: float, lon: float) -> void:
	_nommer = ""
	_remplir("")
	_poser(lat, lon)
	_f.visible = true
	_placer.call_deferred()


func _placer() -> void:
	_f.reset_size()
	var r: Rect2 = e._zones.get("bas_goto", Rect2(e._souris, Vector2.ZERO))
	_f.position = Vector2(r.position.x, r.position.y - _f.size.y - 2.0)
	e._borner(_f)


func _poser(lat: float, lon: float) -> void:
	(_ui["LAT"] as LineEdit).text = e._latitude(lat)
	(_ui["LON"] as LineEdit).text = e._longitude(lon)


func _lus() -> PackedFloat64Array:
	return PackedFloat64Array([Route.lire_angle((_ui["LAT"] as LineEdit).text, false),
			Route.lire_angle((_ui["LON"] as LineEdit).text, true)])


## Liste des lieux triée par nom (UG 3-31 : « sorted alphabetically »), `choisi` montré.
func _remplir(choisi: String) -> void:
	var liste: OptionButton = _ui["liste"]
	liste.clear()
	liste.add_item(NOUVEAU)
	var noms := lieux.keys()
	noms.sort_custom(func(a: String, b: String) -> bool: return a.naturalnocasecmp_to(b) < 0)
	for nom: String in noms:
		liste.add_item(nom)
		if nom == choisi:
			liste.select(liste.item_count - 1)
	(_ui["ligne_nom"] as Control).visible = not _nommer.is_empty()
	for cle: String in ["update", "delete", "rename"]:
		(_ui[cle] as Button).disabled = _choisi().is_empty()
	_f.reset_size()


func _choisi() -> String:
	var liste: OptionButton = _ui["liste"]
	return "" if liste.selected <= 0 else liste.get_item_text(liste.selected)


func _choisir() -> void:
	var nom := _choisi()
	if lieux.has(nom):
		_poser(lieux[nom][0], lieux[nom][1])
	_nommer = ""
	_remplir(nom)


## Coordonnées des champs gardées sous `nom` (Update, Create).
func _garder(nom: String) -> void:
	var ll := _lus()
	if nom.is_empty() or not (is_finite(ll[0]) and is_finite(ll[1])):
		_informer("Invalid position.")
		return
	lieux[nom] = [ll[0], ll[1]]
	e._enregistrer()
	_remplir(nom)


func _demander_nom(mode: String) -> void:
	if mode == "rename" and _choisi().is_empty():
		return
	_nommer = mode
	(_ui["nom"] as LineEdit).text = ""
	_remplir(_choisi())
	(_ui["nom"] as LineEdit).grab_focus.call_deferred()


## OK : nom saisi, à défaut date et heure (UG 3-32 : « a location name based on the current date and time »).
func _valider_nom() -> void:
	var nom := (_ui["nom"] as LineEdit).text.strip_edges()
	if nom.is_empty():
		nom = e._date_heure(e._instrument("heure")) if is_finite(e._routes._utc()) else Time.get_datetime_string_from_system(true, true)
	var mode := _nommer
	_nommer = ""
	if mode == "rename":
		var ancien := _choisi()
		if lieux.has(ancien) and ancien != nom:
			lieux[nom] = lieux[ancien]
			lieux.erase(ancien)
			e._enregistrer()
		_remplir(nom)
	else:
		_garder(nom)


## Go (UG 3-32) : la position au centre de la carte, TM limits coupées.
func _aller() -> void:
	var ll := _lus()
	if not (is_finite(ll[0]) and is_finite(ll[1])) or e._zone == null:
		_informer("Invalid position.")
		return
	e.couper_tm()
	e._garder_point(e._routes._carte(ll[0], ll[1]), e._zone_carte.size * 0.5)
	e._redessiner_barres()
	print("PHILEAS ECDIS Goto %s %s" % [e._latitude(ll[0]), e._longitude(ll[1])])


func _informer(texte: String) -> void:
	e._routes._informer(texte)
	e._routes._info.title = "Goto"
