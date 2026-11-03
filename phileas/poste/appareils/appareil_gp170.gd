# ETDEL © 2026 — navigateur GPS à l'image du Furuno GP-170 (J11b) : position, données de navigation, traceur, MOB
#
# 0.20.0 (J11b). D'après la description publique du navigateur GNSS GP-170 (guide d'utilisation OSE-44820-C, notice
# OME-44820-A ; résumé dans docs/recherches/appareils_reels_references.md § 7), redessiné, sans logo ni marque
# d'homologation :
# - façade : écran couleur à gauche ; à droite, touches numériques portant leur fonction (1 DISPLAY, 4 MOB, 5 MARK,
#   6 PLOT, 7 ZOOM IN, 8 CENTER, 9 ZOOM OUT, 0 CURSOR), LIST, NU/CU, MENU/ESC, ENT, ACK, croix, BRILL, POWER ;
# - écrans (DISPLAY) : données de navigation (position, vitesse fond, route fond, date et heure UTC, ou locale avec le
#   décalage réglé) et traceur de la trace (positions mémorisées par l'appareil, nord en haut ou route en haut : NU/CU ;
#   ZOOM IN/OUT : échelle ; CURSOR et croix : curseur, distance et relèvement du curseur ; CENTER : recentré) ;
# - MOB (appui long sur 4) : point de l'homme à la mer mémorisé à la position du moment ; distance et relèvement
#   calculés par l'appareil (plan local équirectangulaire, comme le moniteur AIS FA-170) ; MARK (5) : marque à la
#   position du moment ; LIST : liste des marques (distance, relèvement) ; PLOT (6) : enregistrement de la trace ;
# - perte de la position (phrase GPS absente ou sans position) : « NO FIX », tirets, alerte locale à
#   l'appareil (clignotante jusqu'à ACK ; l'appareil réel a la sienne, aucune alarme partagée du protocole) ;
# - MENU : intervalle de la trace, effacements (trace, marques, MOB), décalage horaire ; réglages gardés côté cabine ;
# - BRILL : luminosité (appui court), jour, crépuscule, nuit (appui long ; ESTIME : la combinaison exacte de l'appareil
#   réel n'est pas relevée) ; POWER : afficheur « gps » (message afficheur, partagé avec l'onglet GPS).
# « On joue le vrai » : seules les mesures du GPS en service (phrases NMEA du serveur) sont montrées ; trace, marques,
# MOB, curseur et distances sont des mémoires et des calculs de l'appareil.
# Non simulé (n'apparaît pas) : satellites et leur vue, SBAS et correction différentielle (hors l'indication reçue),
# points de passage et routes (touche 2 : chiffre seul), autoroute, alarmes d'arrivée, d'écart de route et d'ancre,
# messages des balises, sorties de données.
# Écrans en anglais, comme l'appareil réel (termes de la notice ; question 205), point décimal.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "gp170"
const INSTRUMENT := "gps"
const NOEUD := 1852.0 / 3600.0
const DONNEES := 0
const TRACEUR := 1
const LISTE := 2
const NOMS_PAGES: Array[String] = ["NAV DATA", "PLOTTER", "MARK LIST"]
## Échelles du traceur (NM, demi-hauteur ; ESTIME : gamme d'un traceur de navigation côtière).
const ECHELLES: Array[float] = [0.125, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]
const INTERVALLES_TRACE: Array[int] = [5, 10, 30, 60]         # s (ESTIME)
const POINTS_TRACE_MAX := 2000                                # ESTIME : mémoire de trace de l'appareil
const MARQUES_MAX := 50                                       # ESTIME
const DECALAGE_MIN := -12
const DECALAGE_MAX := 14
const ENTREES_MENU: Array[String] = ["TRACK INTERVAL", "CLEAR TRACK", "CLEAR MARKS", "CLEAR MOB", "TIME DIFF"]
const PAS_CURSEUR := 0.08                                     # fraction de l'échelle par appui de la croix

var page := DONNEES
var menu_ouvert := false
var ligne_menu := 0
var curseur := false
var position_curseur := Vector2.ZERO                          # NM depuis le navire (x Est, y Nord)
var trace: Array[Vector2] = []                                # [lat, lon] (degrés) mémorisés
var marques: Array[Vector2] = []
var mob := Vector2(NAN, NAN)
var _instant_trace := -1.0e9
var _perte_depuis := -1.0                                     # s : début de la perte de position (−1 : position)
var _perte_acquittee := false


func taille_facade() -> Vector2:
	return Vector2(560.0, 330.0)            # ESTIME : proportions (écran 4:3, clavier à droite)


func rect_ecran() -> Rect2:
	return Rect2(22.0, 24.0, 352.0, 264.0)


func reglages_defaut() -> Dictionary:
	return {"echelle": 3, "cap_en_haut": false, "trace": true, "intervalle": 10, "decalage": 0}


func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("0a1626"), "texte": Color("b4c4d4"), "fort": Color("eaf2f8"),
					"faible": Color("5a6e84"), "accent": Color("5ac8f0"), "alarme": Color("ff4a3d"),
					"grille": Color("24405e"), "trace": Color("e0c040"), "barre": Color("14304e"),
					"propre": Color("eaf2f8"), "mob": Color("ff5050")}
		NUIT:
			return {"fond": Color("000000"), "texte": Color("b4402a"), "fort": Color("d85a3a"),
					"faible": Color("5a1c10"), "accent": Color("c0482a"), "alarme": Color("e02a1a"),
					"grille": Color("2a0c06"), "trace": Color("a03a20"), "barre": Color("140604"),
					"propre": Color("d85a3a"), "mob": Color("e02a1a")}
	return {"fond": Color("f2f4f6"), "texte": Color("1c2834"), "fort": Color("000000"), "faible": Color("7a8896"),
			"accent": Color("0a5ca8"), "alarme": Color("d01c10"), "grille": Color("c0cad2"), "trace": Color("d06a10"),
			"barre": Color("1a3a5e"), "propre": Color("000000"), "mob": Color("d01c10")}


func couleur(cle: String) -> Color:
	var c: Color = palette().get(cle, Color.MAGENTA)
	if eclairage == JOUR:
		return c.lerp(Color("c8ced3"), 0.4 * (1.0 - float(luminosite) / NIVEAUX_LUMINOSITE)) if cle == "fond" else c
	return lum(c)


# --- Mesures et calculs de l'appareil --------------------------------------------------------------------------------

func latitude() -> float:
	return mesure(INSTRUMENT, "lat")


func longitude() -> float:
	return mesure(INSTRUMENT, "lon")


## Position reçue du GPS en service.
func a_une_position() -> bool:
	return is_finite(latitude()) and is_finite(longitude())


## Position relative (NM : x Est, y Nord) de (lat, lon) vue de (lat0, lon0), plan local équirectangulaire.
static func vecteur_nm(lat0: float, lon0: float, lat: float, lon: float) -> Vector2:
	return Vector2(wrapf(lon - lon0, -180.0, 180.0) * 60.0 * cos(deg_to_rad(lat0)), (lat - lat0) * 60.0)


## [distance (NM), relèvement vrai (rad)] du point (lat, lon) depuis la position reçue ; NAN sans position.
func distance_relevement(point: Vector2) -> Array[float]:
	if not a_une_position() or is_nan(point.x):
		return [NAN, NAN]
	var p := vecteur_nm(latitude(), longitude(), point.x, point.y)
	return [p.length(), fposmod(atan2(p.x, p.y), TAU)]


func apres_etat() -> void:
	enregistrer_position(maintenant())


## Échantillon reçu à l'instant `t` (s) : trace mémorisée à l'intervalle réglé, perte de position.
func enregistrer_position(t: float) -> void:
	if not allume():
		return
	if not a_une_position():
		if _perte_depuis < 0.0:
			_perte_depuis = t
			_perte_acquittee = false
		return
	_perte_depuis = -1.0
	if bool(reglage("trace")) and t - _instant_trace >= float(int(reglage("intervalle"))):
		_instant_trace = t
		trace.append(Vector2(latitude(), longitude()))
		if trace.size() > POINTS_TRACE_MAX:
			trace.pop_front()


## Perte de la position en cours (alerte locale à l'appareil).
func perte_position() -> bool:
	return allume() and instrument_en_service(INSTRUMENT) and _perte_depuis >= 0.0


func alerte_a_acquitter() -> bool:
	return perte_position() and not _perte_acquittee


# --- Touches ---------------------------------------------------------------------------------------------------------

func touche_display() -> void:
	menu_ouvert = false
	page = TRACEUR if page == DONNEES else DONNEES
	queue_redraw()


func touche_mob_long() -> void:
	if not a_une_position():
		return
	mob = Vector2(latitude(), longitude())
	page = TRACEUR
	menu_ouvert = false
	queue_redraw()


func touche_mark() -> void:
	if not a_une_position():
		return
	marques.append(Vector2(latitude(), longitude()))
	if marques.size() > MARQUES_MAX:
		marques.pop_front()
	queue_redraw()


func touche_plot() -> void:
	poser_reglage("trace", not bool(reglage("trace")))


func touche_zoom(sens: int) -> void:
	poser_reglage("echelle", clampi(int(reglage("echelle")) + sens, 0, ECHELLES.size() - 1))


func touche_zoom_avant() -> void:
	touche_zoom(-1)


func touche_zoom_arriere() -> void:
	touche_zoom(1)


func touche_center() -> void:
	position_curseur = Vector2.ZERO
	queue_redraw()


func touche_cursor() -> void:
	curseur = not curseur
	position_curseur = Vector2.ZERO
	page = TRACEUR
	queue_redraw()


func touche_list() -> void:
	menu_ouvert = false
	page = DONNEES if page == LISTE else LISTE
	queue_redraw()


func touche_nu_cu() -> void:
	poser_reglage("cap_en_haut", not bool(reglage("cap_en_haut")))


func touche_menu() -> void:
	menu_ouvert = not menu_ouvert
	ligne_menu = 0
	queue_redraw()


func touche_ent() -> void:
	if not menu_ouvert:
		return
	match ligne_menu:
		0:
			var i := INTERVALLES_TRACE.find(int(reglage("intervalle")))
			poser_reglage("intervalle", INTERVALLES_TRACE[(i + 1) % INTERVALLES_TRACE.size()])
		1:
			trace.clear()
		2:
			marques.clear()
		3:
			mob = Vector2(NAN, NAN)
		4:
			var d := int(reglage("decalage")) + 1
			poser_reglage("decalage", DECALAGE_MIN if d > DECALAGE_MAX else d)
	queue_redraw()


func touche_ack() -> void:
	if perte_position():
		_perte_acquittee = true
	queue_redraw()


func touche_brill() -> void:
	luminosite = luminosite % NIVEAUX_LUMINOSITE + 1
	enregistrer_reglages()
	queue_redraw()


func _croix(dx: int, dy: int) -> void:
	if menu_ouvert:
		if dy != 0:
			ligne_menu = posmod(ligne_menu + dy, ENTREES_MENU.size())
		elif dx != 0 and ligne_menu == 4:
			poser_reglage("decalage", clampi(int(reglage("decalage")) + dx, DECALAGE_MIN, DECALAGE_MAX))
		queue_redraw()
		return
	if page == TRACEUR and curseur:
		var echelle_nm: float = ECHELLES[clampi(int(reglage("echelle")), 0, ECHELLES.size() - 1)]
		var pas := Vector2(dx, -dy) * echelle_nm * PAS_CURSEUR
		if bool(reglage("cap_en_haut")):
			pas = pas.rotated(-_route_affichage())     # écran tourné : déplacement dans le repère de l'écran
		position_curseur += pas
		queue_redraw()


func touche_haut() -> void:
	_croix(0, -1)


func touche_bas() -> void:
	_croix(0, 1)


func touche_gauche() -> void:
	_croix(-1, 0)


func touche_droite() -> void:
	_croix(1, 0)


func choisir_ligne(i: int) -> void:
	if ligne_menu == i:
		touche_ent()
	ligne_menu = i
	queue_redraw()


## Route d'orientation de l'écran (route fond reçue ; 0 sans elle).
func _route_affichage() -> float:
	var cog := mesure(INSTRUMENT, "cog")
	return cog if is_finite(cog) else 0.0


# --- Mise en forme -----------------------------------------------------------------------------------------------------

static func texte_position(valeur: float, positif: String, negatif: String, chiffres_degres: int) -> String:
	if not is_finite(valeur):
		return ("-".repeat(chiffres_degres)) + "°--.---'"
	var a := absf(valeur)
	var degres := floori(a)
	var minutes := (a - degres) * 60.0
	if minutes >= 59.9995:
		degres += 1
		minutes = 0.0
	return ("%0" + str(chiffres_degres) + "d°%06.3f'%s") % [degres, minutes, positif if valeur >= 0.0 else negatif]


static func texte_angle(a: float) -> String:
	return "%05.1f°" % rad_to_deg(fposmod(a, TAU)) if is_finite(a) else "---.-°"


static func texte_nm(d: float) -> String:
	if not is_finite(d):
		return "--.-- NM"
	return ("%.3f NM" if d < 1.0 else "%.2f NM") % d


## Date et heure de l'instant `utc` (s depuis le 01/01/1970, UTC), décalées de `decalage` h : [date, heure].
static func date_heure(utc: float, decalage: int) -> Array[String]:
	if not is_finite(utc):
		return ["--/--/----", "--:--:--"]
	var d := Time.get_datetime_dict_from_unix_time(int(floor(utc)) + decalage * 3600)
	return ["%02d/%02d/%04d" % [d["day"], d["month"], d["year"]], "%02d:%02d:%02d" % [d["hour"], d["minute"],
			d["second"]]]


static func texte_echelle(e: float) -> String:
	var t := ("%d" % int(e)) if is_equal_approx(e, roundf(e)) else String.num(e, 3)
	return t + " NM"


# --- Dessin : façade -------------------------------------------------------------------------------------------------

func dessiner_facade(taille: Vector2) -> void:
	boitier(Rect2(Vector2.ZERO, taille), Color("25282c"), 14.0)
	draw_rect(rect_ecran().grow(6.0), Color("0e1012"))
	var gris := {"couleur": Color("474c52"), "taille": 8.0}
	var x0 := 394.0
	var l := 46.0
	var h := 30.0
	var e := 4.0
	touche(Rect2(x0, 24.0, l, h - 4.0), "NU/CU", touche_nu_cu, gris)
	touche(Rect2(x0 + l + e, 24.0, l, h - 4.0), "LIST", touche_list, gris)
	touche(Rect2(x0 + 2.0 * (l + e), 24.0, l, h - 4.0), "MENU\nESC", touche_menu, gris)
	# Clavier numérique : fonction au-dessus du chiffre (les fonctions non simulées ne sont pas inscrites).
	var touches := [["DISPLAY", "1", touche_display, Callable()], ["", "2", Callable(), Callable()],
			["", "3", Callable(), Callable()], ["MOB", "4", Callable(), touche_mob_long],
			["MARK", "5", touche_mark, Callable()], ["PLOT", "6", touche_plot, Callable()],
			["ZOOM IN", "7", touche_zoom_avant, Callable()], ["CENTER", "8", touche_center, Callable()],
			["ZOOM OUT", "9", touche_zoom_arriere, Callable()], ["ACK", "", touche_ack, Callable()],
			["CURSOR", "0", touche_cursor, Callable()], ["ENT", "", touche_ent, Callable()]]
	for i in touches.size():
		var t: Array = touches[i]
		@warning_ignore("integer_division")
		var r := Rect2(x0 + (i % 3) * (l + e), 58.0 + (i / 3) * (h + e), l, h)
		var options := gris.duplicate()
		var fonction: String = t[0]
		var chiffre: String = t[1]
		if fonction == "MOB":
			options["couleur"] = Color("7a2a24")
		if fonction == "ENT":
			options["couleur"] = Color("3d5470") if eclairage != NUIT else Color("474c52")
		var action: Callable = t[2]
		var long: Callable = t[3]
		if long.is_valid():
			options["long"] = long
		options["actif"] = action.is_valid() or long.is_valid()
		var libelle := fonction if chiffre.is_empty() else (chiffre if fonction.is_empty() else fonction + "\n" + chiffre)
		touche(r, libelle, action if action.is_valid() else Callable(), options)
	# Croix directionnelle.
	var c := Vector2(470.0, 242.0)
	draw_circle(c, 40.0, Color("1d2023"))
	touche(Rect2(c.x - 15.0, c.y - 38.0, 30.0, 24.0), "@haut", touche_haut, gris)
	touche(Rect2(c.x - 15.0, c.y + 14.0, 30.0, 24.0), "@bas", touche_bas, gris)
	touche(Rect2(c.x - 39.0, c.y - 12.0, 24.0, 24.0), "@gauche", touche_gauche, gris)
	touche(Rect2(c.x + 15.0, c.y - 12.0, 24.0, 24.0), "@droite", touche_droite, gris)
	draw_circle(c, 8.0, Color("33373c"))
	touche(Rect2(x0, 290.0, 46.0, 26.0), "BRILL", touche_brill, gris.merged({"long": changer_eclairage}, true))
	touche(Rect2(22.0, 298.0, 58.0, 22.0), "@marche", basculer_marche,
			{"couleur": Color("474c52"), "voyant": Color("40c060") if en_marche() else Color("203020")})


# --- Dessin : écran ----------------------------------------------------------------------------------------------------

const H_BARRE := 15.0


func dessiner_ecran(zone: Rect2) -> void:
	var barre := Rect2(zone.position, Vector2(zone.size.x, H_BARRE))
	var centre := Rect2(zone.position.x + 3.0, barre.end.y + 3.0, zone.size.x - 6.0, zone.size.y - H_BARRE - 6.0)
	_barre(barre)
	if menu_ouvert:
		_menu(centre)
	else:
		match page:
			TRACEUR:
				_traceur(centre)
			LISTE:
				_liste(centre)
			_:
				_donnees(centre)
	if perte_position():
		var r := Rect2(zone.get_center() - Vector2(88.0, 16.0), Vector2(176.0, 32.0))
		draw_rect(r, couleur("alarme") if alerte_a_acquitter() and clignote() else couleur("barre"))
		draw_rect(r, couleur("alarme"), false, 2.0)
		texte_milieu(r.get_center(), "NO FIX", 11.0, Color.WHITE if eclairage != NUIT else Color.BLACK)


func _barre(barre: Rect2) -> void:
	draw_rect(barre, couleur("barre"))
	var clair := Color("e6eef5") if eclairage != NUIT else couleur("fort")
	var y := barre.position.y + 11.0
	texte(Vector2(barre.position.x + 4.0, y), NOMS_PAGES[page] if not menu_ouvert else "MENU", 8.0, clair)
	var qualite := mesure(INSTRUMENT, "qualite")
	var fix := "---"
	if a_une_position():
		fix = "DGPS" if is_finite(qualite) and qualite >= 2.0 else "GPS"
	texte(Vector2(barre.end.x - 4.0, y), fix, 8.0, Color("40d060") if a_une_position() and eclairage != NUIT
			else clair, 1)
	if bool(reglage("trace")):
		texte(Vector2(barre.end.x - 44.0, y), "PLOT", 8.0, clair, 1)
	if page == TRACEUR:
		texte(Vector2(barre.end.x - 84.0, y), "CU" if bool(reglage("cap_en_haut")) else "NU", 8.0, clair, 1)


func _donnees(centre: Rect2) -> void:
	var fort := couleur("fort")
	var faible := couleur("faible")
	var x := centre.position.x + 8.0
	var droite := centre.end.x - 8.0
	var y := centre.position.y + 8.0
	texte(Vector2(x, y + 10.0), "POSITION", 8.0, faible)
	texte(Vector2(droite, y + 34.0), texte_position(latitude(), "N", "S", 2), 22.0, fort, 1)
	texte(Vector2(droite, y + 62.0), texte_position(longitude(), "E", "W", 3), 22.0, fort, 1)
	y += 74.0
	draw_line(Vector2(centre.position.x, y), Vector2(centre.end.x, y), couleur("grille"), 1.0)
	var milieu := centre.position.x + centre.size.x * 0.5
	var sog := mesure(INSTRUMENT, "sog")
	texte(Vector2(x, y + 14.0), "SOG", 8.0, faible)
	texte(Vector2(milieu - 10.0, y + 40.0), ("%.1f" % (sog / NOEUD)) if is_finite(sog) else "--.-", 22.0, fort, 1)
	texte(Vector2(milieu - 8.0, y + 40.0), "kn", 9.0, faible)
	texte(Vector2(milieu + 8.0, y + 14.0), "COG", 8.0, faible)
	texte(Vector2(droite, y + 40.0), texte_angle(mesure(INSTRUMENT, "cog")), 22.0, fort, 1)
	y += 50.0
	draw_line(Vector2(centre.position.x, y), Vector2(centre.end.x, y), couleur("grille"), 1.0)
	var decalage := int(reglage("decalage"))
	var dh := date_heure(mesure(INSTRUMENT, "utc"), decalage)
	texte(Vector2(x, y + 14.0), "UTC" if decalage == 0 else "LOC %+d" % decalage, 8.0, faible)
	texte(Vector2(x, y + 36.0), dh[0], 14.0, fort)
	texte(Vector2(droite, y + 36.0), dh[1], 14.0, fort, 1)
	y += 46.0
	if not is_nan(mob.x):
		draw_line(Vector2(centre.position.x, y), Vector2(centre.end.x, y), couleur("grille"), 1.0)
		var dr := distance_relevement(mob)
		texte(Vector2(x, y + 16.0), "MOB", 11.0, couleur("mob"))
		texte(Vector2(milieu + 20.0, y + 16.0), texte_nm(dr[0]), 11.0, fort, 1)
		texte(Vector2(droite, y + 16.0), texte_angle(dr[1]), 11.0, fort, 1)


## Point (lat, lon) à l'écran du traceur : centre, rayon de l'échelle, échelle (NM), rotation (rad).
func _a_l_ecran(point: Vector2, c: Vector2, rayon: float, echelle_nm: float, rotation_: float) -> Vector2:
	var p := vecteur_nm(latitude(), longitude(), point.x, point.y).rotated(rotation_)
	return c + Vector2(p.x, -p.y) / echelle_nm * rayon


func _traceur(centre: Rect2) -> void:
	var c := centre.get_center()
	var rayon := centre.size.y * 0.5 - 4.0
	var echelle_nm: float = ECHELLES[clampi(int(reglage("echelle")), 0, ECHELLES.size() - 1)]
	var cap_en_haut := bool(reglage("cap_en_haut"))
	var rotation_ := -_route_affichage() if cap_en_haut else 0.0
	# Nord : flèche en haut à gauche, tournée avec l'écran.
	var n := centre.position + Vector2(16.0, 18.0)
	var vers_nord := Vector2(sin(rotation_), -cos(rotation_))
	draw_line(n - vers_nord * 9.0, n + vers_nord * 9.0, couleur("faible"), 1.5)
	draw_circle(n + vers_nord * 9.0, 2.0, couleur("faible"))
	texte_milieu(n + vers_nord * 17.0, "N", 8.0, couleur("faible"))
	# Échelle.
	draw_line(Vector2(centre.position.x + 8.0, centre.end.y - 8.0), Vector2(centre.position.x + 8.0 + rayon * 0.5,
			centre.end.y - 8.0), couleur("faible"), 1.5)
	texte(Vector2(centre.position.x + 8.0, centre.end.y - 12.0), texte_echelle(echelle_nm * 0.5), 8.0, couleur("fort"))
	if not a_une_position():
		return
	var cadre := centre.grow(-1.0)
	# Trace.
	var points := PackedVector2Array()
	for p in trace:
		var e := _a_l_ecran(p, c, rayon, echelle_nm, rotation_)
		if cadre.has_point(e):
			points.append(e)
		elif points.size() > 1:
			draw_polyline(points, couleur("trace"), 1.6)
			points = PackedVector2Array()
		else:
			points = PackedVector2Array()
	if points.size() > 1:
		draw_polyline(points, couleur("trace"), 1.6)
	# Marques et MOB.
	for m in marques:
		var e := _a_l_ecran(m, c, rayon, echelle_nm, rotation_)
		if cadre.has_point(e):
			draw_line(e - Vector2(4, 4), e + Vector2(4, 4), couleur("accent"), 1.4)
			draw_line(e + Vector2(-4, 4), e + Vector2(4, -4), couleur("accent"), 1.4)
	if not is_nan(mob.x):
		var e := _a_l_ecran(mob, c, rayon, echelle_nm, rotation_)
		if cadre.has_point(e):
			draw_circle(e, 6.0, couleur("mob"))
			texte_milieu(e + Vector2(0.0, 12.0), "MOB", 8.0, couleur("mob"))
		draw_line(c, e.clamp(cadre.position, cadre.end), Color(couleur("mob"), 0.6), 1.0)
		var dr := distance_relevement(mob)
		texte(Vector2(centre.end.x - 4.0, centre.position.y + 12.0), "MOB %s  %s" % [texte_nm(dr[0]),
				texte_angle(dr[1])], 9.0, couleur("mob"), 1)
	# Navire : orienté selon sa route fond.
	var route := mesure(INSTRUMENT, "cog")
	var a := (route if is_finite(route) else 0.0) + rotation_
	var avant := Vector2(sin(a), -cos(a))
	var cote := Vector2(-avant.y, avant.x)
	draw_colored_polygon(PackedVector2Array([c + avant * 9.0, c - avant * 5.0 + cote * 5.0, c - avant * 5.0 - cote * 5.0]),
			couleur("propre"))
	draw_line(c, c + avant * rayon * 0.45, couleur("propre"), 1.0)
	# Curseur.
	if curseur:
		var p := position_curseur.rotated(rotation_)
		var e := c + Vector2(p.x, -p.y) / echelle_nm * rayon
		e = e.clamp(cadre.position, cadre.end)
		draw_line(e - Vector2(10, 0), e + Vector2(10, 0), couleur("accent"), 1.2)
		draw_line(e - Vector2(0, 10), e + Vector2(0, 10), couleur("accent"), 1.2)
		texte(Vector2(centre.end.x - 4.0, centre.end.y - 22.0), "+ " + texte_nm(position_curseur.length()), 9.0,
				couleur("accent"), 1)
		texte(Vector2(centre.end.x - 4.0, centre.end.y - 8.0),
				texte_angle(fposmod(atan2(position_curseur.x, position_curseur.y), TAU)), 9.0, couleur("accent"), 1)


func _liste(centre: Rect2) -> void:
	var fort := couleur("fort")
	var faible := couleur("faible")
	texte(centre.position + Vector2(4.0, 12.0), "NO.", 8.0, faible)
	texte(centre.position + Vector2(40.0, 12.0), "POSITION", 8.0, faible)
	texte(Vector2(centre.end.x - 74.0, centre.position.y + 12.0), "RNG", 8.0, faible, 1)
	texte(Vector2(centre.end.x - 4.0, centre.position.y + 12.0), "BRG", 8.0, faible, 1)
	if marques.is_empty():
		texte(centre.position + Vector2(4.0, 34.0), "NO MARK", 9.0, faible)
		return
	var y := centre.position.y + 30.0
	for i in range(marques.size() - 1, -1, -1):
		if y > centre.end.y - 4.0:
			break
		var m := marques[i]
		var dr := distance_relevement(m)
		texte(Vector2(centre.position.x + 4.0, y), "%02d" % (i + 1), 9.0, fort)
		texte(Vector2(centre.position.x + 40.0, y), "%s %s" % [texte_position(m.x, "N", "S", 2),
				texte_position(m.y, "E", "W", 3)], 8.0, fort)
		texte(Vector2(centre.end.x - 74.0, y), texte_nm(dr[0]), 8.5, fort, 1)
		texte(Vector2(centre.end.x - 4.0, y), texte_angle(dr[1]), 8.5, fort, 1)
		y += 17.0


func _menu(centre: Rect2) -> void:
	var valeurs := ["%d s" % int(reglage("intervalle")), "%d PTS" % trace.size(), "%d" % marques.size(),
			"ON" if not is_nan(mob.x) else "---", ("UTC %+d h" % int(reglage("decalage")))]
	for i in ENTREES_MENU.size():
		var r := Rect2(centre.position.x, centre.position.y + 4.0 + i * 22.0, centre.size.x, 20.0)
		var choisie := i == ligne_menu
		if choisie:
			draw_rect(r, couleur("accent"))
		var c := couleur("fond") if choisie else couleur("fort")
		texte(Vector2(r.position.x + 6.0, r.position.y + 14.0), ENTREES_MENU[i], 9.5, c)
		texte(Vector2(r.end.x - 6.0, r.position.y + 14.0), valeurs[i], 9.5, c, 1)
		cible(r, choisir_ligne.bind(i))


# --- Essais ----------------------------------------------------------------------------------------------------------

## Essais et captures : trace d'une demi-heure le long de la route reçue, deux marques, un point MOB, traceur.
func preparer_essai() -> void:
	trace.clear()
	marques.clear()
	if not a_une_position():
		return
	var cog := _route_affichage()
	var sog := mesure(INSTRUMENT, "sog")
	var kn := sog / NOEUD if is_finite(sog) else 10.0
	for i in range(60, 0, -1):
		var d := kn * i * 6.0 / 3600.0 + 0.01 * sin(i * 0.4)        # NM parcourus il y a i × 6 s
		var lat := latitude() - d * cos(cog + 0.15 * sin(i * 0.07)) / 60.0
		var lon := longitude() - d * sin(cog) / (60.0 * cos(deg_to_rad(latitude())))
		trace.append(Vector2(lat, lon))
	marques.append(trace[10])
	marques.append(trace[40])
	mob = trace[50]
	_reglages["echelle"] = 4
	page = DONNEES if eclairage == CREPUSCULE else TRACEUR       # captures : les deux pages


func ouvrir_menu_essai() -> void:
	menu_ouvert = true
	ligne_menu = 4
	queue_redraw()


## Essais et captures : perte de la position (phrases du GPS absentes), alerte locale non acquittée.
func alarme_essai() -> void:
	if etat != null:
		etat.mesures.erase(INSTRUMENT)
	_perte_depuis = -1.0
	enregistrer_position(maintenant())
	page = DONNEES
	menu_ouvert = false
	queue_redraw()
