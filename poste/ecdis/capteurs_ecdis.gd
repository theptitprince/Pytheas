# ETDEL © 2026 — Phileas ECDIS : sources des capteurs (menu Sensors), estime (DR), traces des capteurs de position
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, « UG c-p ») ; calculs : poste/ecdis/calculs_ecdis.gd.
# - Menu Sensors (UG 6-1 à 6-13, figure UG 6-1) : un dossier par grandeur (Heading, STW, COG, SOG, Position, Depth Below
#   Keel, Set and Drift, Rate of Turn, Date and Time, Wind), sources listées avec leur valeur, source en service en gras
#   et cochée ; changement de source confirmé (« Yes » / « No »). Sources proposées : capteurs du navire vus en service
#   dans la séance (liste des instruments reçue ; un capteur tombé reste listé, en tirets), et DR pour la position.
#   Défaut : le GPS et le gyro de la place de la fenêtre (EtatNavire.capteurs, posé par le client) ; le choix est propre à
#   la fenêtre et repart du défaut à chaque séance (§ 6.8). Ni MAN, ni LOP, ni Position Offset, ni réglage du gyro.
# - L'ECDIS voit le navire par ses sources : copie de l'état du navire dont position, COG, SOG, cap, ROT et date viennent
#   des capteurs choisis (EtatNavire.capteurs : « gps » position, « gyro » cap, « cog », « sog », « rot », « heure »).
# - Estime (UG 6-8) : sans position valide de la source choisie, position estimée depuis la dernière position valide sur
#   le cap du gyro et la vitesse sur l'eau du loch (à défaut, la dernière vitesse connue) : état « Dead Reckoned »,
#   utilisable mais dégradé (UG 13-18) : position en jaune, navire en orange (UG 3-4) ; au-delà de DELAI_DR s sans
#   position valide, position invalide : Position Unusable et passage en stabilisation eau (UG 6-8). Retour à la source
#   dès qu'elle donne de nouveau une position. Source DR choisie : estime depuis la dernière position, sans alarme.
# - Écart des capteurs (UG 7-17, 7-21, 13-19) : Position Uncorroborated et Heading Uncorroborated (Warning) quand les deux
#   GPS, ou les deux gyros, ne s'accordent pas ; AIS Degraded (Warning, UG 7-11) en estime avec l'AIS en service.
# - Position Sensor Tracks (UG 5-27) : trace de chaque source de position (GPS1, GPS2, DR), un point par PAS_TRACE s.
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Geo := preload("res://socle/geo.gd")
const CalculsEcdis := preload("res://poste/ecdis/calculs_ecdis.gd")

const DR := "dr"
const DELAI_DR := 30.0                        # s : « timeout limit applied to valid dead reckoning values » (UG 6-8)
## Seuils des alertes d'écart : la notice ne les donne pas (« depending on configuration ») : ESTIME, au-delà de l'écart
## de deux capteurs sans défaut (identiques jusqu'à J16, § 6.5), à revoir avec les pannes des capteurs.
const ECART_POSITION := 50.0                  # m
const ECART_CAP := 0.0872665                  # rad (5°)
const PAS_TRACE := 10.0                       # s, comme la trace principale
const TRACE_MAX := 86400.0                    # s : 24 h (UG 5-28)
## Clés de EtatNavire.capteurs tenues par l'ECDIS et capteurs qu'elles admettent.
const CHOIX := {"gyro": ["gyro1", "gyro2"], "gps": ["gps1", "gps2", DR], "cog": ["gps1", "gps2"],
		"sog": ["gps1", "gps2"], "rot": ["gyro1", "gyro2"], "heure": ["gps1", "gps2"]}
## Dossiers du menu Sensors (figure UG 6-1) : fonction du menu, titre, clé de EtatNavire.capteurs ("" : source unique).
const DOSSIERS := [["heading", "Heading", "gyro"], ["stw", "STW", ""], ["cog", "COG", "cog"], ["sog", "SOG", "sog"],
		["position", "Position", "gps"], ["depth", "Depth Below Keel", ""], ["set_drift", "Set and Drift", ""],
		["rot", "Rate of Turn", "rot"], ["date_time", "Date and Time", "heure"], ["wind", "Wind", ""]]

var e
var choix := {}                               # clé → capteur choisi par l'opérateur (absent : défaut de la place)
var vus := {}                                 # capteurs vus en service dans la séance
var en_dr := false                            # position estimée (source perdue ou DR choisi)
var position_invalide := false                # plus de DELAI_DR s sans position valide de la source choisie
var traces := {}                              # source de position → PackedVector3Array (n, e, heure)
var dr := PackedFloat64Array([NAN, NAN])      # position estimée [n, e] : la dernière position valide, puis l'estime
var essai_perdus := {}                        # --ecdis-essai perte=<capteur>@<h> : mesures écartées dès l'heure h
var essai_place := {}                         # --ecdis-essai place_gps=2 : capteur de la place simulé
var _essai_choix: Array = []                  # [cle, capteur, heure]
var _essai_tranche := -1
var _defauts := {}
var _dr_heure := NAN
var _vitesse_dr := PackedFloat64Array([NAN, NAN])   # [n, e] m/s
var _valide_heure := NAN
var _derniere := {}                           # source → heure du dernier point de sa trace
var _dossier := ""
var _f: PanelContainer
var _titre: Label
var _corps: VBoxContainer
var _valeurs := {}                            # capteur → [Label…]
var _cases := {}                              # capteur → CheckBox


# --- Sources ---------------------------------------------------------------------------------------------------------

## Capteur en service pour la clé `cle` (choix de l'opérateur, sinon celui de la place).
func source(cle: String) -> String:
	return str(choix.get(cle, _defauts.get(cle, str(CHOIX[cle][0]))))


## Nouvelle séance : défauts de la place, rien d'estimé, traces vidées (§ 6.8).
func oublier() -> void:
	choix.clear()
	vus.clear()
	nouvel_exercice()


## Nouvel exercice de la même séance : estime, traces et dernière position valide oubliées ; sources choisies gardées.
func nouvel_exercice() -> void:
	traces.clear()
	_derniere.clear()
	dr = PackedFloat64Array([NAN, NAN])
	_dr_heure = NAN
	_vitesse_dr = PackedFloat64Array([NAN, NAN])
	_valide_heure = NAN
	_essai_tranche = -1
	en_dr = false
	position_invalide = false


## Navire vu par l'ECDIS à l'heure `heure` (s de simulation) : copie de `navire` (flux instruments et NMEA) dont
## position, COG, SOG, cap, ROT et capteurs viennent des sources choisies, position estimée sans position valide.
func assembler(navire: Protocole.EtatNavire, heure: float) -> Protocole.EtatNavire:
	var m := Protocole.EtatNavire.new()
	for p in navire.get_property_list():
		if int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE:
			m.set(p["name"], navire.get(p["name"]))
	m.mesures = navire.mesures.duplicate()
	m.instruments = navire.instruments.duplicate()
	for capteur: String in essai_perdus:
		if is_finite(heure) and heure >= float(essai_perdus[capteur]):
			m.mesures.erase(capteur)
			if m.instruments.has(capteur):
				m.instruments.remove_at(m.instruments.find(capteur))
	if not m.instruments.has(Protocole.INSTRUMENT_SONDEUR):
		m.sondes = PackedFloat64Array()            # sondeur perdu : plus de sonde (valeur et historique, remarque 5)
	for capteur in m.instruments:
		vus[capteur] = true
	_essai_sources(heure)
	m.capteurs = {}
	for cle: String in CHOIX:
		var sorte := "gyro" if cle in ["gyro", "rot"] else "gps"
		_defauts[cle] = str(essai_place.get(sorte, navire.capteur(sorte)))
		m.capteurs[cle] = source(cle)
	for champ: String in ["n", "e", "lat", "lon", "cap_grille", "cap_vrai", "r", "vitesse_fond", "route_fond"]:
		m.set(champ, NAN)
	var lat0: float = e._zone.centre_lat if e._zone != null else NAN
	var lon0: float = e._zone.centre_lon if e._zone != null else NAN
	var gps: Dictionary = m.mesures.get(m.capteurs["gps"], {})
	var lat := _val(gps, "lat")
	var lon := _val(gps, "lon")
	m.vitesse_fond = _val(m.mesures.get(m.capteurs["sog"], {}), "sog")
	m.route_fond = _val(m.mesures.get(m.capteurs["cog"], {}), "cog")
	m.cap_vrai = _val(m.mesures.get(m.capteurs["gyro"], {}), "cap")
	m.r = _val(m.mesures.get(m.capteurs["rot"], {}), "rot")
	var valide := is_finite(lat) and is_finite(lon) and is_finite(lat0)
	if valide:
		var ne := Geo.plan_depuis_wgs84_f64(lat, lon, lat0, lon0)
		m.lat = lat
		m.lon = lon
		m.n = ne[0]
		m.e = ne[1]
		dr = PackedFloat64Array([m.n, m.e])
		_dr_heure = heure
		_valide_heure = heure
	elif is_finite(dr[0]) and is_finite(heure) and is_finite(lat0):
		if is_finite(_dr_heure) and is_finite(_vitesse_dr[0]) and heure > _dr_heure:
			dr = CalculsEcdis.estime(dr, _vitesse_dr, heure - _dr_heure)
		_dr_heure = heure
		var ll := Geo.wgs84_depuis_plan_f64(dr[0], dr[1], lat0, lon0)
		m.lat = ll[0]
		m.lon = ll[1]
		m.n = dr[0]
		m.e = dr[1]
	# Convergence à la position de l'ECDIS (GPS ou estime), à défaut au centre de la zone.
	var gamma := 0.0
	if is_finite(lat0):
		gamma = Geo.convergence(m.lat if is_finite(m.lat) else lat0, m.lon if is_finite(m.lon) else lon0, lat0, lon0)
	if is_finite(m.cap_vrai):
		m.cap_grille = fposmod(m.cap_vrai - gamma, TAU)
	# Vitesse de l'estime : cap du gyro et vitesse sur l'eau du loch ; à défaut, la vitesse fond mesurée ; sinon la dernière.
	var loch: Dictionary = m.mesures.get(Protocole.INSTRUMENT_LOCH, {})
	var v := CalculsEcdis.vitesse_estime(m.cap_vrai, _val(loch, "u_eau"),
			(_val(loch, "v_eau_avant") + _val(loch, "v_eau_arriere")) * 0.5, gamma)
	if not is_finite(v[0]) and is_finite(m.vitesse_fond) and is_finite(m.route_fond):
		v = PackedFloat64Array([cos(m.route_fond - gamma) * m.vitesse_fond, sin(m.route_fond - gamma) * m.vitesse_fond])
	if is_finite(v[0]):
		_vitesse_dr = v
	en_dr = not valide and is_finite(m.n)
	var src := source("gps")
	if src == DR or valide:
		position_invalide = false
	elif is_finite(_valide_heure):
		position_invalide = heure - _valide_heure > DELAI_DR
	else:
		position_invalide = not m.instruments.has(src)          # jamais reçue : hors service, sinon on l'attend
	_tracer(m, heure, lat0, lon0)
	maj_fenetre(m)
	if not e.essai.is_empty() and is_finite(heure) and floori(heure / 30.0) != _essai_tranche:
		_essai_tranche = floori(heure / 30.0)
		_journal(navire, m, heure, lat0, lon0)
	return m


## Essais : position de l'ECDIS et position du GPS reçu en NMEA (même écarté par une perte d'essai : référence, jamais
## montrée), toutes les 30 s.
func _journal(navire: Protocole.EtatNavire, m: Protocole.EtatNavire, heure: float, lat0: float, lon0: float) -> void:
	var ref: Dictionary = navire.mesures.get("gps1", navire.mesures.get("gps2", {}))
	var r := Vector2(NAN, NAN)
	if is_finite(_val(ref, "lat")) and is_finite(lat0):
		var ne := Geo.plan_depuis_wgs84_f64(_val(ref, "lat"), _val(ref, "lon"), lat0, lon0)
		r = Vector2(ne[0], ne[1])
	var p := Vector2(m.n, m.e)
	print("PHILEAS ECDIS essai capteurs h=%.1f gps=%s gyro=%s en_dr=%s invalide=%s n=%.1f e=%.1f ref_n=%.1f ref_e=%.1f ecart=%.1f m (n %+.1f, e %+.1f) cap=%.2f" % [
			heure, m.capteurs["gps"], m.capteurs["gyro"], en_dr, position_invalide, p.x, p.y, r.x, r.y, p.distance_to(r),
			r.x - p.x, r.y - p.y, rad_to_deg(m.cap_vrai)])


## État pour la carte de l'ECDIS (règle de Poste.etat_carte_mesure, sur les sources de l'ECDIS) : navire propre à sa
## position (GPS choisi ou estime), cap du gyro (à défaut COG, à défaut Nord), vitesses rapportées au cap : fond du GPS,
## eau en estime ; giration du gyro. Sans position : aucun navire.
func etat_carte(etat: Protocole.Etat, m: Protocole.EtatNavire) -> Protocole.Etat:
	var r := Protocole.Etat.new()
	for champ: String in ["pas", "heure", "pause", "acceleration", "retard", "exercice", "flux", "soleil_hauteur",
			"soleil_azimut"]:
		r.set(champ, etat.get(champ))
	if m == null or not (is_finite(m.n) and is_finite(m.e)):
		return r
	var propre := Protocole.EtatNavire.new()
	for champ: String in ["nom", "n", "e", "lat", "lon", "fige_cause", "fige_objet", "alertes", "feux", "marques"]:
		propre.set(champ, m.get(champ))
	var cap := m.cap_vrai if is_finite(m.cap_vrai) else (m.route_fond if is_finite(m.route_fond) else 0.0)
	var gamma: float = m.cap_vrai - m.cap_grille if is_finite(m.cap_grille) else 0.0
	propre.cap_vrai = fposmod(cap, TAU)
	propre.cap_grille = fposmod(cap - gamma, TAU)
	var c := propre.cap_grille
	if en_dr and is_finite(_vitesse_dr[0]):
		propre.u = _vitesse_dr[0] * cos(c) + _vitesse_dr[1] * sin(c)
		propre.v = -_vitesse_dr[0] * sin(c) + _vitesse_dr[1] * cos(c)
	elif is_finite(m.vitesse_fond) and (is_finite(m.route_fond) or m.vitesse_fond < 0.01):
		var derive := m.route_fond - cap if is_finite(m.route_fond) else 0.0
		propre.u = m.vitesse_fond * cos(derive)
		propre.v = m.vitesse_fond * sin(derive)
	else:
		propre.u = m.u if is_finite(m.u) else 0.0
		propre.v = m.v if is_finite(m.v) else 0.0
	propre.r = m.r if is_finite(m.r) else 0.0
	propre.vitesse_fond = m.vitesse_fond
	propre.route_fond = m.route_fond
	r.navires.append(propre)
	return r


## Alertes des capteurs propres à l'étape 5 (voir l'en-tête).
func alertes(m: Protocole.EtatNavire) -> Dictionary:
	var a := {}
	if m == null or e._zone == null:
		return a
	var g1: Dictionary = m.mesures.get("gps1", {})
	var g2: Dictionary = m.mesures.get("gps2", {})
	var d := CalculsEcdis.ecart_positions(_val(g1, "lat"), _val(g1, "lon"), _val(g2, "lat"), _val(g2, "lon"),
			e._zone.centre_lat, e._zone.centre_lon)
	if is_finite(d) and d > ECART_POSITION:
		a["position_uncorroborated"] = {"details": "GPS1 and GPS2 differ by %.0f m." % d}
	var ecart := CalculsEcdis.ecart_caps(_val(m.mesures.get("gyro1", {}), "cap"), _val(m.mesures.get("gyro2", {}), "cap"))
	if is_finite(ecart) and ecart > ECART_CAP:
		a["heading_uncorroborated"] = {"details": "GYRO1 and GYRO2 differ by %.1f°." % rad_to_deg(ecart)}
	if en_dr and m.instruments.has(Protocole.INSTRUMENT_AIS) and e.ais_entree:
		a["ais_degraded"] = {"details": "Own ship position is dead reckoned."}
	return a


## Trace de chaque source de position (GPS1, GPS2, DR), un point toutes les PAS_TRACE s, 24 h au plus.
func _tracer(m: Protocole.EtatNavire, heure: float, lat0: float, lon0: float) -> void:
	if not is_finite(heure) or not is_finite(lat0):
		return
	var positions := {}
	for c: String in ["gps1", "gps2"]:
		var g: Dictionary = m.mesures.get(c, {})
		if is_finite(_val(g, "lat")) and is_finite(_val(g, "lon")):
			var ne := Geo.plan_depuis_wgs84_f64(_val(g, "lat"), _val(g, "lon"), lat0, lon0)
			positions[c] = Vector2(ne[0], ne[1])
	if is_finite(dr[0]):
		positions[DR] = Vector2(dr[0], dr[1])
	for c: String in positions:
		var avant := float(_derniere.get(c, -INF))
		if heure < avant:
			traces[c] = PackedVector3Array()
		elif heure - avant < PAS_TRACE:
			continue
		_derniere[c] = heure
		var t: PackedVector3Array = traces.get(c, PackedVector3Array())
		var p: Vector2 = positions[c]
		t.append(Vector3(p.x, p.y, heure))
		while t.size() > 1 and heure - t[0].z > TRACE_MAX:
			t.remove_at(0)
		traces[c] = t


static func _val(d: Dictionary, cle: String) -> float:
	var v: Variant = d.get(cle)
	return float(v) if typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT else NAN


## Libellé d'un capteur (« GPS1 », « GYRO2 », « DR »).
static func libelle(capteur: String) -> String:
	return "DR" if capteur == DR else capteur.to_upper()


# --- Menu Sensors (UG 6-1 à 6-13) -------------------------------------------------------------------------------------

func construire() -> void:
	var f: Array = e._creer_fenetre("Sensors", Vector2.ZERO)
	_f = f[0]
	_titre = f[1]
	_corps = f[2]


## Fonction du Main Menu « capteur:<dossier> » : ouvre le dossier (vrai), sinon faux.
func ouvrir(fonction: String) -> bool:
	if not fonction.begins_with("capteur:"):
		return false
	_dossier = fonction.get_slice(":", 1)
	_remplir()
	_f.visible = true
	maj_fenetre(e._mesure)
	_f.reset_size()
	return true


func fenetre(fonction: String) -> Control:
	return _f if fonction == "capteur:" + _dossier else null


func _info_dossier() -> Array:
	for d: Array in DOSSIERS:
		if d[0] == _dossier:
			return d
	return DOSSIERS[0]


## Sources listées du dossier en cours : [capteur, libellé].
func _sources() -> Array:
	var d := _info_dossier()
	var cle: String = d[2]
	match _dossier:
		"stw":
			return [[Protocole.INSTRUMENT_LOCH, "LOG"]]
		"depth":
			return [[Protocole.INSTRUMENT_SONDEUR, "ECHO"]]
		"set_drift":
			return [["calcule", "Computed"]]
		"wind":
			return [[Protocole.INSTRUMENT_ANEMOMETRE, "WIND"]]
	var liste := []
	for c: String in CHOIX[cle]:
		if c == DR or vus.has(c) or source(cle) == c:
			liste.append([c, libelle(c)])
	return liste


func _remplir() -> void:
	for enfant in _corps.get_children():
		_corps.remove_child(enfant)
		enfant.queue_free()
	_valeurs.clear()
	_cases.clear()
	var d := _info_dossier()
	_titre.text = d[1]
	var t := Label.new()
	t.text = "Sensors"
	_corps.add_child(t)
	var grille := GridContainer.new()
	grille.columns = 2
	_corps.add_child(grille)
	var groupe := ButtonGroup.new()
	var cle: String = d[2]
	for s: Array in _sources():
		var capteur: String = s[0]
		var b := CheckBox.new()
		b.text = s[1]
		b.focus_mode = Control.FOCUS_NONE
		b.button_group = groupe
		b.custom_minimum_size = Vector2(76.0, 0.0)
		b.disabled = cle.is_empty()
		b.pressed.connect(func() -> void: _demander(cle, capteur))
		grille.add_child(b)
		_cases[capteur] = b
		var colonne := VBoxContainer.new()
		colonne.add_theme_constant_override("separation", 0)    # lignes d'une même source, serrées
		grille.add_child(colonne)
		var lignes := (2 if capteur == DR else 3) if _dossier == "position" else (2 if _dossier in ["set_drift", "wind", "date_time"] else 1)
		var labels := []
		for k in lignes:
			var l: Label = e._champ(150.0)
			colonne.add_child(l)
			labels.append(l)
		_valeurs[capteur] = labels
	_f.reset_size()


## Changement de source confirmé (UG 6-4 : « a window prompts you to confirm the change ») ; « No » : source gardée.
func _demander(cle: String, capteur: String) -> void:
	if capteur == source(cle):
		return
	e._routes._demander("Change %s source to %s?" % [_info_dossier()[1], libelle(capteur)],
			func() -> void: choisir(cle, capteur))
	maj_fenetre(e._mesure)                        # coche remise sur la source en service jusqu'à la réponse


func choisir(cle: String, capteur: String) -> void:
	if not CHOIX.has(cle) or not CHOIX[cle].has(capteur):
		return
	choix[cle] = capteur
	print("PHILEAS ECDIS source %s : %s h=%.1f" % [cle, capteur, float(e._heure_etat)])
	e._redessiner_barres()


## Valeurs du dossier ouvert ; source en service en gras et cochée (UG 6-2).
func maj_fenetre(m: Protocole.EtatNavire) -> void:
	if _f == null or not _f.visible or m == null:
		return
	var listes := []
	for s: Array in _sources():
		listes.append(s[0])
	if listes != _valeurs.keys():
		_remplir()                                # capteur vu depuis l'ouverture : listé
	var cle: String = _info_dossier()[2]
	var actif := source(cle) if not cle.is_empty() else ""
	for capteur: String in _valeurs:
		var textes := _textes(m, capteur)
		var labels: Array = _valeurs[capteur]
		var en_service := cle.is_empty() or capteur == actif
		for k in labels.size():
			var l: Label = labels[k]
			var t: String = textes[k] if k < textes.size() else ""
			l.text = t if not t.is_empty() else "- - -"
			var degrade := capteur == DR or (_dossier == "position" and capteur == actif and en_dr)
			l.add_theme_color_override("font_color", e.ORANGE if t.is_empty() else (e.JAUNE if degrade else e.VERT))
			l.add_theme_font_override("font", e._police_grasse if en_service else e._police)
		var b: CheckBox = _cases[capteur]
		b.set_pressed_no_signal(en_service)


func _textes(m: Protocole.EtatNavire, capteur: String) -> Array:
	var g: Dictionary = m.mesures.get(capteur, {})
	match _dossier:
		"heading":
			return [e._angle(_val(g, "cap"))]
		"stw":
			return [e._vitesse(_val(g, "u_eau"))]
		"cog":
			return [e._angle(_val(g, "cog")) if _val(g, "sog") >= e.COG_MIN else ""]
		"sog":
			return [e._vitesse(_val(g, "sog"))]
		"position":
			if capteur == DR:
				if not is_finite(dr[0]) or e._zone == null:
					return []
				var ll := Geo.wgs84_depuis_plan_f64(dr[0], dr[1], e._zone.centre_lat, e._zone.centre_lon)
				return [e._latitude(ll[0]), e._longitude(ll[1]), "DR"]
			var lat := _val(g, "lat")
			return [e._latitude(lat) if is_finite(lat) else "", e._longitude(_val(g, "lon")) if is_finite(lat) else "",
					e._qualite(g, is_finite(lat))]
		"depth":
			var p := _val(g, "avant")
			return ["%.1f m DBT" % p if is_finite(p) else ""]
		"set_drift":
			var eau: Vector2 = e._vitesse_eau()
			var sd := CalculsEcdis.set_derive(m.vitesse_fond, m.route_fond, eau.x, eau.y, m.cap_vrai)
			return ["Set " + e._angle(sd.x) if is_finite(sd.x) else "", "Drift " + e._vitesse(sd.y) if is_finite(sd.y) else ""]
		"rot":
			var r := _val(g, "rot")
			return ["%+.1f °/min" % (rad_to_deg(r) * 60.0) if is_finite(r) else ""]
		"date_time":
			var utc := _val(g, "utc")
			return [e._date_heure(g) if is_finite(utc) else "", ""]
		"wind":
			var vv := _val(g, "vrai_vitesse")
			return ["True " + e._angle(_val(g, "vrai_direction")) if is_finite(vv) else "",
					e._vitesse(vv) if is_finite(vv) else ""]
	return []


# --- Essais --------------------------------------------------------------------------------------------------------------

## --ecdis-essai : perte=<capteur>@<h> (mesures et service du capteur écartés par l'ECDIS dès l'heure h de simulation :
## panne simulée côté poste, pour l'essai seulement) ; source_<cle>=<capteur>@<h> (choix de la source à l'heure h, comme
## au menu Sensors après confirmation) ; place_gps=2, place_gyro=2 (capteur de la place simulé) ; vrai si la clé est d'ici.
func essai(cle: String, valeur: String) -> bool:
	if cle == "perte":
		essai_perdus[valeur.get_slice("@", 0)] = valeur.get_slice("@", 1).to_float()
		return true
	if cle.begins_with("source_"):
		_essai_choix.append([cle.trim_prefix("source_"), valeur.get_slice("@", 0), valeur.get_slice("@", 1).to_float()])
		return true
	if cle in ["place_gps", "place_gyro"]:
		var sorte := cle.trim_prefix("place_")
		essai_place[sorte] = sorte + valeur
		return true
	return false


func _essai_sources(heure: float) -> void:
	for c: Array in _essai_choix.duplicate():
		if is_finite(heure) and heure >= float(c[2]):
			_essai_choix.erase(c)
			choisir(c[0], c[1])
