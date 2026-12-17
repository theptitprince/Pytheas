# ETDEL © 2026 — Phileas ECDIS : Chart Dangers (Safety Checking du navire), fenêtre, dessin, Crossing Safety Contour
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, « UG c-p ») ; calculs : poste/ecdis/dangers_ecdis.gd.
# - Recherche périodique (UG 3-46 : « as much as 30 seconds between searches ») sur l'heure de la simulation, aux
#   multiples de PERIODE : toutes les fenêtres ECDIS du navire cherchent au même instant (UG 3-47) ; région dessinée sur
#   le navire à chaque image (ETDEL, 15/11/2026 : écart à « redrawn every 30 seconds », UG 4-76, où elle restait derrière
#   lui ; Show Safety Region et les deux surlignages de Local Display la masquent sans toucher aux alertes). Navire
#   connu par ses seules mesures (GPS :
#   position, COG, SOG ; gyro : cap), carte reçue (rendu S-57).
# - Liste (UG 4-72, 4-73) : Dangers (fond rouge) et Cautions (fond jaune), du plus récent au plus ancien ; objet retiré
#   120 s après son dernier recouvrement avec la région ; clic : objet vu, seul encadré (blanc) sur la carte, détails dessous
#   (Object Type, Latitude, Longitude, Database, Chart, Depth range value 1 et 2) ; Mark All As Viewed ; flèches.
# - Danger Settings (UG 4-74 à 4-76) : Look-Ahead en temps (0 à 60 min) ou en distance (0 à 10 NM), Added Breadth,
#   Alarm On Cautions (décochée par défaut), Local Display : Show Safety Region (trait blanc), Highlight Safety Contour
#   (fond rouge transparent et trait rouge), Highlight NAV Hazards (trait jaune autour). Défauts : ceux de la figure
#   UG 4-72 (Distance 0.7 NM, Time 18 min, Added Breadth 40 m, trois cases cochées), la notice n'en donne pas d'autres.
# - Alertes (UG 3-45, 4-72, 4-75, 7-13, 7-20) : Chart Dangers (Alarm) tant qu'un danger est listé, rouverte par un
#   danger nouveau ; Chart Cautions (Alarm) de même si Alarm On Cautions ; Minimal Safety Region (Caution) sous 1 min ou
#   0,3 NM, et alors aucune alerte de la région ; Crossing Safety Contour (Alarm, notice 65900012) : coque du navire
#   (Lpp × B au cap mesuré, sur la position GPS) dans une zone plus faible que le Safety Contour, vérifié à chaque
#   position reçue, avec hystérésis (sortie à MARGE_SORTIE). Sans position : rien d'ajouté, liste purgée à 120 s.
# - Icône des dangers de l'Upper Toolbar (UG 3-45) : rouge s'il reste un danger non vu, jaune une prudence, sinon fond
#   du système.
extends RefCounted

const Dangers := preload("res://poste/ecdis/dangers_ecdis.gd")
const RequeteS57 := preload("res://poste/ecdis/requete_s57.gd")
const Repere := preload("res://socle/repere.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")

const PERIODE := 30.0                         # s de simulation entre deux recherches (UG 3-46)
const OUBLI := 120.0                          # s sans recouvrement : objet retiré de la liste (UG 4-73)
const TEMPS_MAX := 60.0                       # min (UG 4-74)
const DISTANCE_MAX := 10.0                    # NM (UG 4-74)
const MINIMAL_TEMPS := 1.0                    # min : Minimal Safety Region au-dessous (UG 4-75)
const MINIMAL_DISTANCE := 0.3                 # NM
const AJOUT_MAX := 999.0                      # m, ESTIME (la notice ne borne pas l'Added Breadth)
const MILLE := 1852.0
const NOEUD := 1852.0 / 3600.0
const MARGE_SORTIE := 10.0                    # m : sortie de Crossing Safety Contour (ESTIME, au-delà du bruit GNSS)
const CADRE_MIN := 6.0                        # px : demi-côté minimal du cadre d'un objet sur la carte (ESTIME)

var e
## Réglages (gardés).
var en_temps := false
var avance_min := 18.0
var avance_nm := 0.7
var ajout := 40.0
var alarme_prudence := false
var montrer_region := true
var surligner_contour := true
var surligner_dangers := true

var region := PackedVector2Array()            # région du dernier instant de recherche (n, e)
var liste := {}                               # cle → {trouve, genre, premier, dernier, vu}
var choix := ""                               # objet choisi dans la liste
var choix_route := {}                         # danger choisi dans l'onglet Dngrs d'une route (trouvé)
var franchi := false
var essai_choisir := false                    # --ecdis-essai danger_choisi : premier objet choisi dès qu'il y en a un
var _franchi_objet := {}
var _idx := {}
var _cle_idx := ""
var _nb_rendus_vus := 0
var _idx_en_cours := {}
var _image_pas := -1
var _cle_en_cours := ""
var _rendus_ms := 0
const ATTENTE_RENDUS_MS := 1000   # ESTIME : pause d'une seconde dans l'arrivée des cartes avant de refaire l'index des dangers
var _tranche := -1
var _nouveau_danger := false
var _nouvelle_prudence := false
var _position_vue := Vector2(NAN, NAN)
var _f: PanelContainer
var _arbre: Tree
var _texte: Label
var _ui := {}
var _remplissage := false                     # arbre en cours de remplissage : sélection sans effet
var _us_coque := 0                            # essais : plus longue recherche de Crossing Safety Contour (µs)


# --- Index et recherche ----------------------------------------------------------------------------------------------

## Index des objets de la carte (refait si la zone, les cellules, le Safety Contour ou la Safety Depth changent) : la
## limite des zones de profondeur est le Safety Contour réglé, comme leur teinte (Chart Settings, Depths).
func index() -> Dictionary:
	if e._zone == null:
		return {}
	var rendus: Array = e.carte.rendus_zone()
	var contour: float = e.profondeurs["securite"]
	var securite: float = e.profondeurs["securite_sondes"]
	var cle := "%s|%d|%s|%s" % [e._zone.nom, rendus.size(), str(contour), str(securite)]
	if rendus.size() != _nb_rendus_vus:        # cellules encore en cours de réception : index refait après la dernière
		_nb_rendus_vus = rendus.size()
		_rendus_ms = Time.get_ticks_msec()
	if cle != _cle_idx and Time.get_ticks_msec() - _rendus_ms >= ATTENTE_RENDUS_MS:
		if _idx_en_cours.is_empty() or _cle_en_cours != cle:   # nouvel index, bâti une cellule par appel (jamais d'arrêt d'image)
			_cle_en_cours = cle
			_idx_en_cours = Dangers.index_neuf(rendus)
		if Engine.get_process_frames() == _image_pas:           # une cellule par image au plus, même si plusieurs états arrivent
			return _idx
		_image_pas = Engine.get_process_frames()
		if Dangers.index_pas(_idx_en_cours, contour, securite):
			_idx = _idx_en_cours
			_idx_en_cours = {}
			_cle_idx = cle
			_tranche = -1                         # carte ou réglage changé : recherche aussitôt
	return _idx


## Longueur du Look-Ahead (m) au moment présent : distance, ou temps à la SOG mesurée.
func longueur() -> float:
	if not en_temps:
		return avance_nm * MILLE
	var sog: float = e._mesure.vitesse_fond if e._mesure != null else NAN
	return avance_min * 60.0 * sog if is_finite(sog) else 0.0


func minimale() -> bool:
	return avance_min < MINIMAL_TEMPS if en_temps else avance_nm < MINIMAL_DISTANCE


## Région de sécurité du moment (vide sans position mesurée) ; `pose` (Interpolateur.Pose, facultative) : posée sur le
## navire tel qu'il est dessiné.
func region_du_moment(pose = null) -> PackedVector2Array:
	var m = e._mesure
	if m == null or not (is_finite(m.n) and is_finite(m.e)) or e._zone == null:
		return PackedVector2Array()
	var gamma: float = e._convergence()
	var cog: float = m.route_fond - gamma if e._cog_valide() else NAN
	var cap: float = m.cap_vrai - gamma if is_finite(m.cap_vrai) else (cog if is_finite(cog) else 0.0)
	var o := Vector2(m.n, m.e)
	if pose != null:
		o = Vector2(pose.n, pose.e)
		if is_finite(m.cap_vrai):
			cap = pose.cap_grille
	return Dangers.region_navire(o, cap, cog, _lpp(), _largeur(), ajout, longueur())


func _lpp() -> float:
	var d = e._description
	return float(d.Lpp) if d != null and float(d.Lpp) > 0.0 else 100.0


func _largeur() -> float:
	var d = e._description
	return float(d.B) if d != null and float(d.B) > 0.0 else 20.0


## État reçu : recherche aux multiples de PERIODE (heure de la simulation), Crossing Safety Contour à chaque position.
func maj_etat() -> void:
	var h: float = e._heure_etat
	if not is_finite(h):
		return
	var idx := index()
	var tranche := floori(h / PERIODE)
	var m = e._mesure
	if tranche != _tranche or (region.is_empty() and m != null and is_finite(m.n) and is_finite(m.e)):
		# Aux multiples de PERIODE ; et dès la première position (région encore inconnue).
		_tranche = tranche
		chercher(h, idx)
	var o := Vector2(m.n, m.e) if m != null else Vector2(NAN, NAN)
	if o != _position_vue:
		_position_vue = o
		# Hystérésis : entrée au contact de la coque (Lpp × B) ; sortie seulement quand la coque élargie de MARGE_SORTIE
		# de chaque côté ne touche plus rien (le bruit de la position ne fait pas battre l'alerte, à quai non plus).
		# Sans position ni cap : état gardé.
		if is_finite(o.x) and is_finite(o.y) and not idx.is_empty():
			var gamma: float = e._convergence()
			var cap: float = m.cap_vrai - gamma if is_finite(m.cap_vrai) else (m.route_fond - gamma if e._cog_valide() else NAN)
			if is_finite(cap):
				var marge := 2.0 * MARGE_SORTIE if franchi else 0.0
				var debut := Time.get_ticks_usec()
				var t := Dangers.chercher(idx, Dangers.coque(o, cap, _lpp() + marge, _largeur() + marge), true)
				_us_coque = maxi(_us_coque, Time.get_ticks_usec() - debut)
				franchi = not t.is_empty()
				_franchi_objet = t[0] if franchi else {}


## Recherche à l'heure `h` : liste tenue à jour, objets nouveaux notés pour les alertes.
func chercher(h: float, idx: Dictionary) -> void:
	region = region_du_moment()
	var debut := Time.get_ticks_usec()
	var trouves: Array[Dictionary] = []
	if not region.is_empty():
		trouves = Dangers.chercher(idx, region)
		trouves.append_array(e._lignes.dangers(region))     # Clearing Lines surveillées (UG 5-18)
	if e._essai_journal and not region.is_empty():
		print("PHILEAS ECDIS recherche Chart Dangers h=%.1f : %d µs, %d objet(s) ; coque : %d µs au plus" % [h,
				Time.get_ticks_usec() - debut, trouves.size(), _us_coque])
		_us_coque = 0
	# Sans position (ou sans carte) : pas de région, rien d'ajouté ; la liste se vide quand même 120 s après le dernier
	# recouvrement de chaque objet.
	for t in trouves:
		var cle := str(t["cle"])
		if liste.has(cle):
			liste[cle]["dernier"] = h
			liste[cle]["trouve"] = t
		else:
			liste[cle] = {"trouve": t, "genre": t["genre"], "premier": h, "dernier": h, "vu": false}
			if str(t["genre"]) == Dangers.DANGER:
				_nouveau_danger = true
			else:
				_nouvelle_prudence = true
	for cle: String in liste.keys():
		var d: float = liste[cle]["dernier"]
		# Clearing Line d'un jeu qui n'est plus surveillé (ou supprimé) : retirée aussitôt (clé « clearing:<k>:<jeu> »).
		var plus_surveillee: bool = cle.begins_with("clearing:") and not e._lignes.surveilles.has(cle.split(":", true, 2)[2])
		if h - d >= OUBLI or h < d or plus_surveillee:
			liste.erase(cle)
			if choix == cle:
				choix = ""
	maj_fenetre()
	if essai_choisir and not liste.is_empty():
		essai_choisir = false
		_suivant(1)
	e._redessiner_barres()


## Alertes du moment (voir l'en-tête) ; les objets nouveaux ne rouvrent l'alerte qu'une fois.
func alertes() -> Dictionary:
	var a := {}
	if minimale():
		a["minimal_safety_region"] = {}
	else:
		var dangers := 0
		var prudences := 0
		for cle: String in liste:
			if str(liste[cle]["genre"]) == Dangers.DANGER:
				dangers += 1
			else:
				prudences += 1
		if dangers > 0:
			a["chart_dangers"] = {"details": "%d danger(s) listed in Chart Dangers." % dangers, "nouveau": _nouveau_danger}
		if prudences > 0 and alarme_prudence:
			a["chart_cautions"] = {"details": "%d caution(s) listed in Chart Dangers." % prudences,
					"nouveau": _nouvelle_prudence}
	if franchi:
		a["crossing_safety_contour"] = {"details": _resume(_franchi_objet)}
	_nouveau_danger = false
	_nouvelle_prudence = false
	return a


## Icône des dangers de l'Upper Toolbar : "danger", "prudence" (objet non vu) ou "".
func etat_icone() -> String:
	var prudence := false
	for cle: String in liste:
		if not bool(liste[cle]["vu"]):
			if str(liste[cle]["genre"]) == Dangers.DANGER:
				return "danger"
			prudence = true
	return "prudence" if prudence else ""


func oublier() -> void:
	liste.clear()
	region = PackedVector2Array()
	choix = ""
	choix_route = {}
	franchi = false
	_tranche = -1
	_position_vue = Vector2(NAN, NAN)
	maj_fenetre()


# --- Textes ------------------------------------------------------------------------------------------------------------

## Nom de la sorte d'objet (catalogue S-57, noms longs ; « Sounding » pour une sonde).
static func type_objet(objet: Dictionary) -> String:
	var c := str(objet["c"])
	return "Sounding" if c == "SOUNDG" else RequeteS57.CLASSES.get(c, c)


func _resume(t: Dictionary) -> String:
	return "" if t.is_empty() else "%s, %s" % [type_objet(t["objet"]), str(t["objet"]["cellule"])]


## Détails d'un objet trouvé (UG 4-73, 8-20).
func description(t: Dictionary) -> String:
	if t.is_empty() or e._zone == null:
		return ""
	var o: Dictionary = t["objet"]
	var a: Dictionary = o["a"]
	var p: Vector2 = t["position"]
	var ll: PackedFloat64Array = e._zone.wgs84_depuis_plan(p.x, p.y)
	var lignes := PackedStringArray(["Object Type: " + type_objet(o), "Latitude: " + e._latitude(ll[0]),
			"Longitude: " + e._longitude(ll[1]), "Database: " + str(o.get("base", "S-57")), "Chart: " + str(o["cellule"])])
	if a.has("OBJNAM"):
		lignes.append("Name: " + str(a["OBJNAM"]))
	for cle: String in ["DRVAL1", "DRVAL2", "VALSOU"]:
		if a.has(cle):
			lignes.append("%s: %s m" % [RequeteS57.nom_attribut(cle), str(a[cle])])
	return "\n".join(lignes)


# --- Fenêtre Chart Dangers (UG 4-72 à 4-76) -----------------------------------------------------------------------------

func construire() -> void:
	var f: Array = e._creer_fenetre("Chart Dangers", Vector2.ZERO)
	_f = f[0]
	var corps: VBoxContainer = f[2]
	_arbre = Tree.new()
	_arbre.hide_root = true
	_arbre.custom_minimum_size = Vector2(250.0, 170.0)
	_arbre.focus_mode = Control.FOCUS_NONE
	_arbre.item_selected.connect(func() -> void:
		if _remplissage:
			return
		var it := _arbre.get_selected()
		if it != null and str(it.get_metadata(0)) != "":
			_choisir(str(it.get_metadata(0))))
	corps.add_child(_arbre)
	var l := HBoxContainer.new()
	corps.add_child(l)
	var haut: Button = e._bouton_menu("▲")
	haut.pressed.connect(func() -> void: _suivant(-1))
	l.add_child(haut)
	var tous: Button = e._bouton_menu("Mark All As Viewed")
	tous.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tous.pressed.connect(func() -> void:
		for cle: String in liste:
			liste[cle]["vu"] = true
		maj_fenetre()
		e._redessiner_barres())
	l.add_child(tous)
	var bas: Button = e._bouton_menu("▼")
	bas.pressed.connect(func() -> void: _suivant(1))
	l.add_child(bas)
	_texte = e._zone_texte(Vector2(250.0, 104.0))
	corps.add_child(_texte)
	_groupe(corps, "Look-Ahead")
	var groupe := ButtonGroup.new()
	for k in 2:
		l = HBoxContainer.new()
		corps.add_child(l)
		var b := CheckBox.new()
		b.text = "Time" if k == 0 else "Distance"
		b.button_group = groupe
		b.focus_mode = Control.FOCUS_NONE
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var temps := k == 0
		b.pressed.connect(func() -> void: _regler("en_temps", temps))
		l.add_child(b)
		_ui["mode%d" % k] = b
		var s := ChampBoule.new()                # réglé à la boule ou au pavé (UG 4-74)
		s.ecran = e
		s.min_value = 0.0
		s.max_value = TEMPS_MAX if k == 0 else DISTANCE_MAX
		s.step = 1.0 if k == 0 else 0.1
		s.suffix = "min" if k == 0 else "NM"
		s.custom_minimum_size.x = 96.0
		var cle := "avance_min" if k == 0 else "avance_nm"
		s.value_changed.connect(func(v: float) -> void: _regler(cle, v))
		l.add_child(s)
		_ui[cle] = s
	l = HBoxContainer.new()
	corps.add_child(l)
	var t := Label.new()
	t.text = "Added Breadth"
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(t)
	var s_ajout := ChampBoule.new()
	s_ajout.ecran = e
	s_ajout.max_value = AJOUT_MAX
	s_ajout.suffix = "m"
	s_ajout.custom_minimum_size.x = 96.0
	s_ajout.value_changed.connect(func(v: float) -> void: _regler("ajout", v))
	l.add_child(s_ajout)
	_ui["ajout"] = s_ajout
	_groupe(corps, "Alarm")
	_case(corps, "Alarm On Cautions", "alarme_prudence")
	_groupe(corps, "Local Display")
	_case(corps, "Show Safety Region", "montrer_region")
	_case(corps, "Highlight Safety Contour", "surligner_contour")
	_case(corps, "Highlight NAV Hazards", "surligner_dangers")


func _groupe(corps: VBoxContainer, texte: String) -> void:
	var t := Label.new()
	t.text = texte
	t.theme_type_variation = &"Titre"
	corps.add_child(t)


func _case(corps: VBoxContainer, texte: String, cle: String) -> void:
	var c := CheckBox.new()
	c.text = texte
	c.focus_mode = Control.FOCUS_NONE
	c.toggled.connect(func(oui: bool) -> void: _regler(cle, oui))
	corps.add_child(c)
	_ui[cle] = c


func _regler(cle: String, valeur: Variant) -> void:
	set(cle, valeur)
	if cle in ["en_temps", "avance_min", "avance_nm", "ajout"]:
		_tranche = -1                             # région changée : recherche au prochain état
		if is_finite(float(e._heure_etat)):
			chercher(e._heure_etat, index())
			_tranche = floori(float(e._heure_etat) / PERIODE)
	e._enregistrer()
	e._dessus.queue_redraw()


func ouvrir() -> void:
	(_ui["mode0"] as CheckBox).set_pressed_no_signal(en_temps)
	(_ui["mode1"] as CheckBox).set_pressed_no_signal(not en_temps)
	for cle: String in ["avance_min", "avance_nm", "ajout"]:
		(_ui[cle] as ChampBoule).set_value_no_signal(get(cle))
	for cle: String in ["alarme_prudence", "montrer_region", "surligner_contour", "surligner_dangers"]:
		(_ui[cle] as CheckBox).set_pressed_no_signal(get(cle))
	_f.visible = true
	maj_fenetre()
	_f.reset_size()


## Arbre Dangers / Cautions, du plus récent au plus ancien ; fond rouge ou jaune tant que l'objet n'est pas vu.
func maj_fenetre() -> void:
	if _f == null or not _f.visible:
		return
	_remplissage = true
	_arbre.clear()
	var racine := _arbre.create_item()
	var cles := liste.keys()
	cles.sort_custom(func(a: String, b: String) -> bool: return float(liste[a]["premier"]) > float(liste[b]["premier"]))
	for genre: Array in [[Dangers.DANGER, "Dangers"], [Dangers.PRUDENT, "Cautions"]]:
		var tete := racine.create_child()
		tete.set_text(0, genre[1])
		tete.set_metadata(0, "")
		tete.set_selectable(0, false)
		tete.set_custom_color(0, e.BLANC)
		for cle: String in cles:
			var d: Dictionary = liste[cle]
			if str(d["genre"]) != genre[0]:
				continue
			var it := tete.create_child()
			it.set_text(0, type_objet(d["trouve"]["objet"]))
			it.set_metadata(0, cle)
			if not bool(d["vu"]):
				it.set_custom_bg_color(0, Color8(220, 40, 30) if genre[0] == Dangers.DANGER else Color8(240, 230, 40))
				it.set_custom_color(0, e.BLANC if genre[0] == Dangers.DANGER else Color.BLACK)
			else:
				it.set_custom_color(0, e.BLANC)
			if cle == choix:
				it.select(0)
	_remplissage = false
	_texte.text = description(liste[choix]["trouve"]) if liste.has(choix) else ""


func _choisir(cle: String) -> void:
	if not liste.has(cle):
		return
	choix = cle
	var deja_vu := bool(liste[cle]["vu"])
	liste[cle]["vu"] = true
	_texte.text = description(liste[cle]["trouve"])
	if not deja_vu:
		maj_fenetre.call_deferred()             # fond de l'objet vu retiré
	e._redessiner_barres()
	e._dessus.queue_redraw()


func _suivant(sens: int) -> void:
	var cles := liste.keys()
	cles.sort_custom(func(a: String, b: String) -> bool: return float(liste[a]["premier"]) > float(liste[b]["premier"]))
	if cles.is_empty():
		return
	var i := cles.find(choix)
	_choisir(cles[clampi(i + sens, 0, cles.size() - 1)] if i >= 0 else cles[0])


# --- Dessin ------------------------------------------------------------------------------------------------------------

## Région de sécurité et objet choisi dans la liste (fond clair et cadre blanc, UG 4-73).
## Région dessinée sur le navire à chaque image (ETDEL, 15/11/2026, remarque 13 : la région, redessinée toutes les 30 s
## comme le dit UG 4-76, restait derrière le navire) ; la recherche des dangers garde sa période (PERIODE).
func dessiner(cv: CanvasItem, vue: Transform2D, k: float) -> void:
	var montree := region_du_moment(e._pose_dessin) if not region.is_empty() else region   # dessinée sur le navire dessiné
	if montree.size() >= 3:
		var pts := PackedVector2Array()
		for p in montree:
			pts.append(vue * Repere.point_carte(p.x, p.y))
		pts.append(pts[0])
		if surligner_contour:
			cv.draw_colored_polygon(pts.slice(0, pts.size() - 1), Color(0.9 * k, 0.1 * k, 0.1 * k, 0.22))
			cv.draw_polyline(pts, Color(0.9 * k, 0.1 * k, 0.1 * k), 3.0, true)
		if surligner_dangers:
			cv.draw_polyline(pts, Color(0.95 * k, 0.85 * k, 0.1 * k), 5.0 if surligner_contour else 3.0, true)
			if surligner_contour:
				cv.draw_polyline(pts, Color(0.9 * k, 0.1 * k, 0.1 * k), 2.0, true)
		if montrer_region:
			cv.draw_polyline(pts, Color(k, k, k), 1.0, true)
	# Objet choisi dans la liste seulement (UG 4-73 : « the danger object is highlighted » quand on le choisit) : plus de
	# cadre rouge ou jaune permanent autour de chaque objet listé, resté à la place de la dernière recherche jusqu'à
	# 120 s (remarque 13 d'ETDEL : rectangle laissé derrière le navire).
	if liste.has(choix):
		_cadre(cv, vue, liste[choix]["trouve"], Color(k, k, k), true)
	if not choix_route.is_empty():
		_cadre(cv, vue, choix_route, Color(k, k, k), true)


## Cadre d'un objet : sa boîte, chaque côté porté à 2·CADRE_MIN px au moins (point, quai parallèle à un axe : jamais
## d'épaisseur nulle).
func _cadre(cv: CanvasItem, vue: Transform2D, t: Dictionary, teinte: Color, choisi: bool) -> void:
	var b: Rect2 = t["boite"]
	var m := 2.0 * CADRE_MIN / maxf(vue.x.length(), 1e-9)
	var taille := Vector2(maxf(b.size.x, m), maxf(b.size.y, m))
	b = Rect2(b.get_center() - taille * 0.5, taille)
	var coins := PackedVector2Array()
	for p: Vector2 in [b.position, Vector2(b.end.x, b.position.y), b.end, Vector2(b.position.x, b.end.y)]:
		coins.append(vue * Repere.point_carte(p.x, p.y))
	if choisi:
		cv.draw_colored_polygon(coins, Color(1, 1, 1, 0.3))
	var ferme := coins.duplicate()
	ferme.append(coins[0])
	cv.draw_polyline(ferme, Color.WHITE if choisi else teinte, 2.0 if choisi else 1.5, true)


# --- Réglages ----------------------------------------------------------------------------------------------------------

func reglages() -> Dictionary:
	return {"dangers_temps": en_temps, "dangers_min": avance_min, "dangers_nm": avance_nm, "dangers_ajout": ajout,
			"dangers_alarme_prudence": alarme_prudence, "dangers_region": montrer_region,
			"dangers_contour": surligner_contour, "dangers_risques": surligner_dangers}


func lire_reglages(f: ConfigFile) -> void:
	en_temps = e._lire(f, "dangers_temps", en_temps)
	avance_min = clampf(e._lire(f, "dangers_min", avance_min), 0.0, TEMPS_MAX)
	avance_nm = clampf(e._lire(f, "dangers_nm", avance_nm), 0.0, DISTANCE_MAX)
	ajout = clampf(e._lire(f, "dangers_ajout", ajout), 0.0, AJOUT_MAX)
	alarme_prudence = e._lire(f, "dangers_alarme_prudence", alarme_prudence)
	montrer_region = e._lire(f, "dangers_region", montrer_region)
	surligner_contour = e._lire(f, "dangers_contour", surligner_contour)
	surligner_dangers = e._lire(f, "dangers_risques", surligner_dangers)
