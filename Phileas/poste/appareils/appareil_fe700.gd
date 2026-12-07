# ETDEL © 2026 — sondeur de navigation à l'image du Furuno FE-700 (J11b) : écho, profondeur, alarmes, gradation
#
# Onglet ECHO SOUNDER du conning et FE-700 communs (docs/20_instruments.md § 6.8) : l'onglet est cet appareil. Mêmes
# informations : profondeur avant et arrière au décimètre (FWD, AFT), sous le transducteur, au ras de la quille (NAV),
# ou sous la surface (DBS : tirants d'eau mesurés par le navire ajoutés, lus à DRAFT, en lecture seule) ; mesure
# négative lue 0.0 ; alarme de petits fonds réglable (ALARM : en service ou non ; seuil SEUIL_DEFAUT, désactivée par
# défaut ; MUTE ALARM : acquittement) ; POWER. Seuil et alarme repartent des défauts à chaque ouverture.
# 0.20.0 (J11b). D'après la description publique de l'afficheur FE-701 du FE-700 (notice OME-23660-U2, § 1.1 commandes,
# § 1.6 modes, § 1.9 automatique, § 1.11 alarmes ; résumé dans docs/recherches/appareils_reels_references.md § 2),
# redessiné, sans logo ni marque d'homologation :
# - écran couleur de 6,5 pouces : écho (tracé de la profondeur mesurée, qui défile de droite à gauche), ligne
#   d'émission, échelle de profondeur à droite, ligne d'alarme de petits fonds, mode, portée, gain, transducteur,
#   profondeur en grands chiffres en bas à gauche avec sa référence (BELOW TRANSDUCER, ou BELOW SURFACE en DBS),
#   tendance du fond en haut à gauche ;
# - sélecteur de mode rotatif : NAV (profondeur sous le transducteur), DBS (profondeur sous la surface = sous le
#   transducteur + tirant d'eau mesuré par le navire), HISTORY (contour de la profondeur sur 24 h,
#   enregistré par l'afficheur depuis son allumage), OS DATA (position, route et vitesse fond, heure UTC répétées du
#   GPS), MENU (transducteur du tracé, avant ou arrière ; alarme de petits fonds) ;
# - commandes RANGE et GAIN (0,0 à 10,0 par pas de 0,5) ; touches POWER (afficheur du sondeur, message afficheur :
#   partagé avec l'onglet ECHO SOUNDER), BRILL (luminosité de l'écran), DIM (jour, crépuscule, nuit), AUTO (portée et gain
#   réglés par l'appareil pour garder le fond dans la moitié basse de l'écran ; RANGE ou GAIN à la main l'annule),
#   COLOR (palettes), DRAFT (tirants mesurés), ALARM, MUTE ALARM (coupe le bip, sinon ouvre le réglage du seuil), + et − ;
# - alarmes : petits fonds (la plus petite des deux profondeurs affichées sous le seuil, alarme en service ;
#   « sondeur:seuil ») et fond perdu (sondeur en service et allumé sans mesure : « sondeur:fond_perdu ») : message
#   clignotant tant qu'elle n'est pas acquittée, fixe ensuite.
# L'écho est un tracé de la profondeur mesurée (pas de simulation acoustique) : le gain ne change que le dessin.
# Non simulé (n'apparaît pas) : double fréquence 50 / 200 kHz, strata (nature du fond), LOGBOOK, bruit et
# interférences, avance d'image et intervalle réglables, chute de tension, menu système (unités, son), afficheur
# numérique FE-720, unité d'alarme AU-12, sorties IEC 61162.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "fe700"
const INSTRUMENT := "sondeur"
const NOEUD := 1852.0 / 3600.0
## Modes du sélecteur (MENU en dernier).
const MODES: Array[String] = ["NAV", "DBS", "HISTORY", "OS DATA", "MENU"]
## Portées (m ; ESTIME : échelles d'un sondeur de navigation, doublées de 5 à 640 m).
const PORTEES: Array[float] = [5.0, 10.0, 20.0, 40.0, 80.0, 160.0, 320.0, 640.0]
const GAIN_MAX := 10.0
const PAS_GAIN := 0.5
const SEUIL_DEFAUT := 6.0                            # m, alarme de petits fonds (docs/20_instruments.md § 6.8)
const PAS_SEUIL := 0.5                               # m (ESTIME : réglage au demi-mètre)
## Écho : un échantillon toutes les PERIODE_ECHO s, ECHANTILLONS_ECHO à l'écran (ESTIME : défilement de 2 min).
const PERIODE_ECHO := 0.5
const ECHANTILLONS_ECHO := 240
## Historique de 24 h : un échantillon toutes les PERIODE_HISTORIQUE s.
const PERIODE_HISTORIQUE := 10.0
const ECHANTILLONS_HISTORIQUE := 8640
## Tendance : pente de la profondeur sur DUREE_TENDANCE s, flèche au-delà de SEUIL_TENDANCE m/min (ESTIME).
const DUREE_TENDANCE := 30.0
const SEUIL_TENDANCE := 0.5
## AUTO : fond dans la moitié basse (notice § 1.9) : plus petite portée où le fond est au-dessus de 85 % (ESTIME).
const FRACTION_AUTO := 0.85
## Palettes de l'écho (COLOR) : fond, écho fort, moyen, faible (ESTIME, réduites des 9 palettes de la notice).
const PALETTES := {
	"BLUE": [Color("0a1f5c"), Color("e8321e"), Color("f0c020"), Color("2fb860")],
	"BLACK": [Color("050505"), Color("e8321e"), Color("f0c020"), Color("3a7fd0")],
	"AMBER": [Color("120a02"), Color("ffb040"), Color("b8741e"), Color("5a3a10")],
	"WHITE": [Color("f2f2ee"), Color("b01a10"), Color("e07020"), Color("8aa0c0")],
}
const NOMS_PALETTES: Array[String] = ["BLUE", "BLACK", "AMBER", "WHITE"]
const LIGNES_MENU: Array[String] = ["transducteur", "seuil"]

var _echo: Array[float] = []                         # profondeur sous le transducteur (m ; NAN : fond perdu)
var _historique: Array[float] = []
var _prochain_echo := 0.0                            # s de simulation, échéance du prochain échantillon
var _prochain_historique := 0.0
var _fenetre := ""                                   # fenêtre ouverte : « tirant » (lecture), « seuil » ou ""
var _ligne_menu := 0
## Alarme de petits fonds : seuil (m) et mise en service, jamais gardés d'une séance à l'autre.
var seuil := SEUIL_DEFAUT
var alarme_en_service := false
## Seuil par défaut donné par --seuil-hsq (posé par le poste ; NAN : SEUIL_DEFAUT).
var seuil_option := NAN:
	set(valeur):
		seuil_option = valeur
		if is_finite(valeur):
			seuil = valeur


func taille_facade() -> Vector2:
	return Vector2(560.0, 400.0)                     # ESTIME : proportions de l'afficheur FE-701


func rect_ecran() -> Rect2:
	return Rect2(22.0, 22.0, 380.0, 286.0)          # 6,5 pouces en 4:3


func reglages_defaut() -> Dictionary:
	return {"mode": "NAV", "portee": 40.0, "gain": 5.0, "auto": true, "palette": "BLUE", "transducteur": "avant"}


func palette() -> Dictionary:
	var echo: Array = PALETTES.get(str(reglage("palette")), PALETTES["BLUE"])
	var fond: Color = echo[0]
	var clair := fond.get_luminance() > 0.5
	var texte_c := Color("101010") if clair else Color("e8ecf0")
	match eclairage:
		CREPUSCULE:
			fond = fond.darkened(0.35)
			texte_c = texte_c if clair else Color("c8ccd0")
		NUIT:
			# De nuit, palette sombre imposée (fond noir, caractères ambrés), quelle que soit la palette choisie.
			return {"fond": Color("030201"), "texte": Color("b87420"), "fort": Color("d08a2a"), "faible": Color("5a3a10"),
					"accent": Color("d08a2a"), "alarme": Color("d03020"), "grille": Color("2a1a08"),
					"echo_fort": Color("d08a2a"), "echo_moyen": Color("8a5a1a"), "echo_faible": Color("3a2408")}
	return {"fond": fond, "texte": texte_c, "fort": texte_c, "faible": texte_c.lerp(fond, 0.45),
			"accent": Color("f0c020") if not clair else Color("1a3a8a"), "alarme": Color("ff4030"),
			"grille": texte_c.lerp(fond, 0.7), "echo_fort": echo[1], "echo_moyen": echo[2], "echo_faible": echo[3]}


# --- Mesures et mémoires de l'afficheur ------------------------------------------------------------------------------

## Profondeur sous le transducteur choisi (m) ; NAN : pas de mesure (fond perdu).
func profondeur_transducteur() -> float:
	return profondeur("arriere" if str(reglage("transducteur")) == "arriere" else "avant")


## Tirant d'eau mesuré à l'avant ou à l'arrière (m) : celui du sondeur s'il le donne, sinon celui des capteurs de
## tirant d'eau du navire (navires[].tirants) ; NAN sans navire.
func tirant(cote: String) -> float:
	var t := mesure(INSTRUMENT, "tirant_" + cote)
	if is_finite(t):
		return t
	return description.tirant_eau_mesure(0 if cote == "avant" else 1) if description != null else NAN


## Profondeur affichée au transducteur `cote` (m) : sous le transducteur (NAV), ou sous la surface (DBS : + tirant
## mesuré).
func profondeur_affichee(cote: String) -> float:
	var d := profondeur(cote)
	return d + tirant(cote) if str(reglage("mode")) == "DBS" else d


## Transducteur du tracé (« avant » ou « arriere »).
func transducteur() -> String:
	return "arriere" if str(reglage("transducteur")) == "arriere" else "avant"


func apres_etat() -> void:
	echantillonner(Horloge.heure)
	if bool(reglage("auto")):
		_regler_auto()


func oublier_dates() -> void:
	_echo.clear()
	_historique.clear()
	_prochain_echo = Horloge.heure
	_prochain_historique = Horloge.heure


## Échantillons de l'écho et de l'historique dus à l'heure de simulation `t` (s). Échéances fixes : en accéléré,
## plusieurs périodes passent entre deux états et donnent autant d'échantillons, l'axe du temps du tracé reste juste.
func echantillonner(t: float) -> void:
	if not allume():
		_prochain_echo = t
		_prochain_historique = t
		return
	var d := profondeur_transducteur()
	while t >= _prochain_echo:
		_echo.append(d)
		if _echo.size() > ECHANTILLONS_ECHO:
			_echo.pop_front()
		_prochain_echo += PERIODE_ECHO
	while t >= _prochain_historique:
		_historique.append(d)
		if _historique.size() > ECHANTILLONS_HISTORIQUE:
			_historique.pop_front()
		_prochain_historique += PERIODE_HISTORIQUE


## Tendance du fond (m/min, > 0 : le fond descend, la profondeur augmente) sur DUREE_TENDANCE s ; NAN sans données.
func tendance() -> float:
	var n := int(DUREE_TENDANCE / PERIODE_ECHO)
	if _echo.size() < 4:
		return NAN
	var debut := maxi(_echo.size() - n, 0)
	var a: float = _echo[debut]
	var b: float = _echo[_echo.size() - 1]
	if not (is_finite(a) and is_finite(b)):
		return NAN
	return (b - a) / ((_echo.size() - 1 - debut) * PERIODE_ECHO) * 60.0


## Divisions de l'échelle de profondeur (ESTIME, pas de graduation absent de la notice : quarts de la portée,
## cinquièmes quand le quart n'est pas un nombre entier de mètres, soit le pas entier le plus proche du quart :
## 5 m : 0 1 2 3 4 5 ; 10 m : 0 2 4 6 8 10 ; 20 m : 0 5 10 15 20 ; … ; 640 m : 0 160 320 480 640).
static func divisions(portee: float) -> int:
	return 4 if is_equal_approx(fmod(portee, 4.0), 0.0) else 5


## Portée AUTO : la plus petite où le fond reste au-dessus de FRACTION_AUTO de l'écran (dans sa moitié basse).
static func portee_auto(profondeur: float) -> float:
	if not is_finite(profondeur):
		return PORTEES[PORTEES.size() - 1]
	for p in PORTEES:
		if profondeur <= FRACTION_AUTO * p:
			return p
	return PORTEES[PORTEES.size() - 1]


func _regler_auto() -> void:
	var d := profondeur_transducteur()
	if is_finite(d):
		_reglages["portee"] = portee_auto(d)
	_reglages["gain"] = 5.0


func genres_alarmes() -> Array:
	return ["sondeur"]


func alarmes_presentes() -> PackedStringArray:
	var presentes := PackedStringArray()
	if not allume() or etat == null:
		return presentes
	# Fond perdu : phrase du sondeur reçue sans écho (DPT vide), pas avant la première phrase.
	if etat.mesures.get(INSTRUMENT) is Dictionary and not is_finite(profondeur_transducteur()):
		presentes.append(Protocole.ALARME_FOND_PERDU)
	elif alarme_en_service and minf(_ou_inf(profondeur_affichee("avant")), _ou_inf(profondeur_affichee("arriere"))) \
			< seuil:
		presentes.append(Protocole.ALARME_SONDEUR)
	return presentes


static func _ou_inf(valeur: float) -> float:
	return valeur if is_finite(valeur) else INF


# --- Commandes -----------------------------------------------------------------------------------------------------

func choisir_mode(mode: String) -> void:
	if MODES.has(mode):
		_fenetre = ""
		poser_reglage("mode", mode)


## Sélecteur de mode tourné d'un cran.
func tourner_mode(sens: int) -> void:
	var i := MODES.find(str(reglage("mode")))
	choisir_mode(MODES[clampi(i + sens, 0, MODES.size() - 1)])


func tourner_portee(sens: int) -> void:
	var i := PORTEES.find(float(reglage("portee")))
	if i < 0:
		i = 3
	_reglages["auto"] = false
	poser_reglage("portee", PORTEES[clampi(i + sens, 0, PORTEES.size() - 1)])


func tourner_gain(sens: int) -> void:
	_reglages["auto"] = false
	poser_reglage("gain", clampf(float(reglage("gain")) + PAS_GAIN * sens, 0.0, GAIN_MAX))


func touche_auto() -> void:
	poser_reglage("auto", not bool(reglage("auto")))
	if bool(reglage("auto")):
		_regler_auto()


func touche_couleur() -> void:
	var i := NOMS_PALETTES.find(str(reglage("palette")))
	poser_reglage("palette", NOMS_PALETTES[(i + 1) % NOMS_PALETTES.size()])


func touche_brill() -> void:
	# ETDEL, 14/11/2026 : pas de gradation, appareil toujours de nuit à pleine luminosité.
	pass


func touche_tirant() -> void:
	_fenetre = "" if _fenetre == "tirant" else "tirant"
	queue_redraw()


## ALARM : alarme de petits fonds en service ou non.
func touche_alarme_service() -> void:
	alarme_en_service = not alarme_en_service
	_relever_alarmes()
	queue_redraw()


## MUTE ALARM : coupe le bip (acquitte) ; sans alarme à acquitter, ouvre ou ferme le réglage de l'alarme.
func touche_alarme() -> void:
	if alarme_a_acquitter():
		acquitter_alarmes()
		return
	_fenetre = "" if _fenetre == "seuil" else "seuil"
	queue_redraw()


## + et − : seuil (fenêtre ouverte), ou ligne choisie du menu ; les tirants mesurés ne se règlent pas.
func touche_plus_moins(sens: int) -> void:
	var champ := _fenetre
	if champ.is_empty() and str(reglage("mode")) == "MENU":
		champ = LIGNES_MENU[_ligne_menu]
	match champ:
		"seuil":
			seuil = clampf(snappedf(seuil + PAS_SEUIL * sens, PAS_SEUIL), PAS_SEUIL, PORTEES[PORTEES.size() - 1])
			_relever_alarmes()
			queue_redraw()
		"transducteur":
			poser_reglage("transducteur", "arriere" if str(reglage("transducteur")) == "avant" else "avant")


func choisir_ligne_menu(indice: int) -> void:
	_ligne_menu = clampi(indice, 0, LIGNES_MENU.size() - 1)
	queue_redraw()


# --- Dessin --------------------------------------------------------------------------------------------------------

const GRIS_FE := Color("2b2e33")
const TOUCHE_FE := {"couleur": Color("43474e")}


func dessiner_facade(taille: Vector2) -> void:
	boitier(Rect2(Vector2.ZERO, taille), GRIS_FE, 14.0)
	draw_rect(rect_ecran().grow(6.0), Color("101114"))
	var inscription := Color("c8ccd0") if eclairage != NUIT else Color("d89a3a")
	# Sélecteur de mode rotatif, en haut à droite, positions inscrites autour.
	var c := Vector2(482.0, 92.0)
	var mode := str(reglage("mode"))
	for i in MODES.size():
		var a := deg_to_rad(-150.0 + 60.0 * i)
		var p := c + Vector2.from_angle(a - PI / 2.0) * 58.0
		texte_milieu(p, MODES[i], 8.5, inscription, 0, police_facade())
		cible(Rect2(p - Vector2(24.0, 9.0), Vector2(48.0, 18.0)), choisir_mode.bind(MODES[i]))
	molette(c, 34.0, tourner_mode, Color("24272b"))
	var a_mode := deg_to_rad(-150.0 + 60.0 * maxi(MODES.find(mode), 0)) - PI / 2.0
	draw_line(c + Vector2.from_angle(a_mode) * 12.0, c + Vector2.from_angle(a_mode) * 31.0, Color("e8eaec"), 3.0)
	# RANGE et GAIN.
	molette(Vector2(448.0, 200.0), 24.0, tourner_portee, Color("24272b"))
	molette(Vector2(516.0, 200.0), 24.0, tourner_gain, Color("24272b"))
	texte_milieu(Vector2(448.0, 236.0), "RANGE", 9.0, inscription, 0, police_facade())
	texte_milieu(Vector2(516.0, 236.0), "GAIN", 9.0, inscription, 0, police_facade())
	# Touches : deux rangées sous l'écran, POWER à droite.
	var y1 := 322.0
	var y2 := 358.0
	var l := 70.0
	touche(Rect2(22.0, y1, l, 28.0), "BRILL", touche_brill, TOUCHE_FE)
	touche(Rect2(100.0, y1, l, 28.0), "DIM", changer_eclairage, TOUCHE_FE)
	touche(Rect2(178.0, y1, l, 28.0), "AUTO", touche_auto, {"couleur": TOUCHE_FE["couleur"],
			"voyant": Color("40c060") if bool(reglage("auto")) else Color("1c2a1c")})
	touche(Rect2(256.0, y1, l, 28.0), "COLOR", touche_couleur, TOUCHE_FE)
	touche(Rect2(334.0, y1, 68.0, 28.0), "DRAFT", touche_tirant, TOUCHE_FE)
	touche(Rect2(22.0, y2, l, 28.0), "ALARM", touche_alarme_service, {"couleur": TOUCHE_FE["couleur"],
			"voyant": Color("e8a020") if alarme_en_service else Color("2a2214")})
	touche(Rect2(100.0, y2, l, 28.0), "MUTE\nALARM", touche_alarme, {"couleur": Color("5a3a34"), "taille": 8.5})
	touche(Rect2(178.0, y2, l, 28.0), "@moins", touche_plus_moins.bind(-1), TOUCHE_FE)
	touche(Rect2(256.0, y2, l, 28.0), "@plus", touche_plus_moins.bind(1), TOUCHE_FE)
	touche(Rect2(432.0, 322.0, 104.0, 64.0), "POWER", basculer_marche, {"couleur": Color("4a3a3a"),
			"voyant": Color("40c060") if en_marche() else Color("203020")})


func dessiner_ecran(zone: Rect2) -> void:
	var mode := str(reglage("mode"))
	match mode:
		"HISTORY":
			_ecran_historique(zone)
		"OS DATA":
			_ecran_navire(zone)
		"MENU":
			_ecran_menu(zone)
		_:
			_ecran_echo(zone, mode)
	_message_alarme(zone)
	if not _fenetre.is_empty():
		_fenetre_reglage(zone)


## Bandeau du haut : mode, portée, gain, AUTO, transducteur.
func _bandeau(zone: Rect2, mode: String) -> void:
	var t := couleur("texte")
	var y := zone.position.y + 14.0
	texte(Vector2(zone.position.x + 40.0, y), mode, 12.0, couleur("fort"))
	texte(Vector2(zone.position.x + 104.0, y), "%.0f m" % float(reglage("portee")), 11.0, t)
	texte(Vector2(zone.position.x + 164.0, y), "G %.1f" % float(reglage("gain")), 11.0, t)
	if bool(reglage("auto")):
		texte(Vector2(zone.position.x + 222.0, y), "AUTO", 11.0, couleur("accent"))
	texte(Vector2(zone.end.x - 6.0, y), "TD " + ("AFT" if transducteur() == "arriere" else "FWD"), 11.0, t, 1)


func _ecran_echo(zone: Rect2, mode: String) -> void:
	_bandeau(zone, mode)
	var portee := float(reglage("portee"))
	var echelle := Rect2(zone.end.x - 40.0, zone.position.y + 22.0, 40.0, zone.size.y - 22.0)
	var graphe := Rect2(zone.position.x, zone.position.y + 22.0, zone.size.x - 42.0, zone.size.y - 22.0)
	var decalage := tirant(transducteur()) if mode == "DBS" else 0.0   # DBS : 0 de l'écran à la surface
	if not is_finite(decalage):
		decalage = 0.0
	# Ligne d'émission (zéro du transducteur).
	var y0 := graphe.position.y + graphe.size.y * decalage / portee
	draw_rect(Rect2(graphe.position.x, y0, graphe.size.x, 3.0), couleur("echo_fort"))
	# Écho : une colonne par échantillon, la plus récente à droite ; bande du fond (fort, moyen, faible) dont
	# l'épaisseur suit le gain (réglage d'affichage).
	var gain := float(reglage("gain")) / GAIN_MAX
	var largeur_colonne := graphe.size.x / ECHANTILLONS_ECHO
	var depart := ECHANTILLONS_ECHO - _echo.size()
	for i in _echo.size():
		var d: float = _echo[i]
		if not is_finite(d):
			continue
		var y := graphe.position.y + graphe.size.y * (d + decalage) / portee
		if y >= graphe.end.y:
			continue
		var x := graphe.position.x + (depart + i) * largeur_colonne
		var e := graphe.size.y * (0.006 + 0.014 * gain)
		var bandes := [[couleur("echo_fort"), e * 1.2], [couleur("echo_moyen"), e * 1.6], [couleur("echo_faible"),
				e * (1.0 + 4.0 * gain)]]
		var haut := y
		for b: Array in bandes:
			var h := minf(float(b[1]), graphe.end.y - haut)
			if h <= 0.0:
				break
			draw_rect(Rect2(x, haut, largeur_colonne + 0.6, h), b[0])
			haut += h
	# Échelle de profondeur à droite.
	var t := couleur("texte")
	draw_line(Vector2(echelle.position.x, echelle.position.y), Vector2(echelle.position.x, echelle.end.y),
			couleur("grille"), 1.0)
	var n := divisions(portee)
	for k in n + 1:
		var valeur := portee * k / n
		var y := echelle.position.y + echelle.size.y * k / n
		draw_line(Vector2(echelle.position.x, y), Vector2(echelle.position.x + 6.0, y), t, 1.0)
		# Chiffre en face de son trait ; celui de la portée remonté juste assez pour rester dans l'écran.
		texte_milieu(Vector2(echelle.end.x - 3.0, minf(y, echelle.end.y - 5.0)), "%.0f" % valeur, 10.0, t, 1)
	# Ligne d'alarme de petits fonds (profondeur affichée), alarme en service.
	if alarme_en_service and seuil < portee:
		var ya := graphe.position.y + graphe.size.y * seuil / portee
		var x := graphe.position.x
		while x < graphe.end.x:
			draw_line(Vector2(x, ya), Vector2(minf(x + 8.0, graphe.end.x), ya), couleur("alarme"), 1.5)
			x += 14.0
	# Tendance (en haut à gauche) et profondeur en grands chiffres (en bas à gauche).
	var pente := tendance()
	var c := Vector2(zone.position.x + 16.0, zone.position.y + 9.0)
	if is_finite(pente):
		var sens := 0 if absf(pente) < SEUIL_TENDANCE else (1 if pente > 0.0 else -1)
		if sens == 0:
			draw_line(c - Vector2(9.0, 0.0), c + Vector2(9.0, 0.0), couleur("fort"), 3.0)
		else:
			symbole(c, 9.0, "bas" if sens > 0 else "haut", couleur("fort"))
	# Profondeurs avant et arrière en grands chiffres (en bas à gauche), au décimètre.
	var sous_seuil := alarmes_presentes().has(Protocole.ALARME_SONDEUR)
	for i in 2:
		var cote: String = ["avant", "arriere"][i]
		var d := profondeur_affichee(cote)
		var cadre := Rect2(zone.position.x + 6.0 + i * 130.0, zone.end.y - 74.0, 124.0, 68.0)
		draw_rect(cadre, Color(couleur("fond"), 0.82))
		var chaine := "---.-" if not is_finite(d) else ("%.1f" % d if d < 100.0 else "%.0f" % d)
		var couleur_d := couleur("alarme") if sous_seuil and is_finite(d) and d < seuil else couleur("fort")
		texte(Vector2(cadre.position.x + 2.0, cadre.position.y + 12.0), "FWD" if i == 0 else "AFT", 10.0, t)
		texte(Vector2(cadre.end.x - 16.0, cadre.position.y + 46.0), chaine, 32.0, couleur_d, 1)
		texte(Vector2(cadre.end.x - 3.0, cadre.position.y + 46.0), "m", 12.0, couleur("fort"), 1)
	texte(Vector2(zone.position.x + 8.0, zone.end.y - 78.0), "BELOW SURFACE" if mode == "DBS"
			else "BELOW TRANSDUCER", 9.0, t)


func _ecran_historique(zone: Rect2) -> void:
	_bandeau(zone, "HISTORY")
	var graphe := Rect2(zone.position.x + 6.0, zone.position.y + 30.0, zone.size.x - 52.0, zone.size.y - 50.0)
	var t := couleur("texte")
	draw_rect(graphe, couleur("grille"), false, 1.0)
	var maximum := 1.0
	for d in _historique:
		if is_finite(d):
			maximum = maxf(maximum, d)
	var portee := portee_auto(maximum / FRACTION_AUTO * 0.99)
	var n := _historique.size()
	var precedent := Vector2(NAN, NAN)
	for i in n:
		var d: float = _historique[i]
		if not is_finite(d):
			precedent = Vector2(NAN, NAN)
			continue
		var p := Vector2(graphe.end.x - (n - 1 - i) * graphe.size.x / ECHANTILLONS_HISTORIQUE,
				graphe.position.y + graphe.size.y * minf(d / portee, 1.0))
		if is_finite(precedent.x):
			draw_line(precedent, p, couleur("echo_fort"), 1.5)
		precedent = p
	var divisions_echelle := divisions(portee)
	for k in divisions_echelle + 1:
		var y := graphe.position.y + graphe.size.y * k / divisions_echelle
		texte(Vector2(zone.end.x - 4.0, y + 4.0), "%.0f" % (portee * k / divisions_echelle), 10.0, t, 1)
	for h: int in [0, 6, 12, 18, 24]:
		var x := graphe.end.x - graphe.size.x * h / 24.0
		draw_line(Vector2(x, graphe.end.y), Vector2(x, graphe.end.y + 4.0), t, 1.0)
		texte(Vector2(x, zone.end.y - 4.0), "-%dh" % h if h > 0 else "0", 9.0, t, 0)


func _ecran_navire(zone: Rect2) -> void:
	_bandeau(zone, "OS DATA")
	var t := couleur("texte")
	var f := couleur("fort")
	var lat := mesure(Protocole.INSTRUMENT_GPS, "lat")
	var lon := mesure(Protocole.INSTRUMENT_GPS, "lon")
	var sog := mesure(Protocole.INSTRUMENT_GPS, "sog")
	var cog := mesure(Protocole.INSTRUMENT_GPS, "cog")
	var utc := mesure(Protocole.INSTRUMENT_GPS, "utc")
	var lignes := [["LAT", _coordonnee(lat, "N", "S", 2)], ["LON", _coordonnee(lon, "E", "W", 3)],
			["COG", "---.-°" if is_nan(cog) else "%05.1f°" % fposmod(rad_to_deg(cog), 360.0)],
			["SOG", "--.- kn" if is_nan(sog) else "%.1f kn" % (sog / NOEUD)],
			["UTC", "--:--:--" if is_nan(utc) else Time.get_time_string_from_unix_time(int(utc))]]
	for i in lignes.size():
		var y := zone.position.y + 62.0 + i * 46.0
		texte(Vector2(zone.position.x + 20.0, y), lignes[i][0], 13.0, t)
		texte(Vector2(zone.end.x - 20.0, y), lignes[i][1], 22.0, f, 1)


static func _coordonnee(valeur: float, positif: String, negatif: String, chiffres: int) -> String:
	if is_nan(valeur):
		return "--°--.---'"
	var a := absf(valeur)
	var degres := floori(a)
	var minutes := (a - degres) * 60.0
	return ("%0" + str(chiffres) + "d°%06.3f'%s") % [degres, minutes, positif if valeur >= 0.0 else negatif]


func _ecran_menu(zone: Rect2) -> void:
	_bandeau(zone, "MENU")
	var t := couleur("texte")
	var f := couleur("fort")
	var valeurs := ["FWD" if transducteur() == "avant" else "AFT",
			("%.1f m" % seuil) + ("" if alarme_en_service else "  OFF")]
	var libelles := ["TRANSDUCER", "SHALLOW ALARM"]
	for i in LIGNES_MENU.size():
		var r := Rect2(zone.position.x + 16.0, zone.position.y + 44.0 + i * 40.0, zone.size.x - 32.0, 32.0)
		if i == _ligne_menu:
			draw_rect(r, f)
			texte_milieu(Vector2(r.position.x + 8.0, r.get_center().y), libelles[i], 13.0, couleur("fond"), -1)
			texte_milieu(Vector2(r.end.x - 8.0, r.get_center().y), valeurs[i], 13.0, couleur("fond"), 1)
		else:
			texte_milieu(Vector2(r.position.x + 8.0, r.get_center().y), libelles[i], 13.0, t, -1)
			texte_milieu(Vector2(r.end.x - 8.0, r.get_center().y), valeurs[i], 13.0, f, 1)
		cible(r, choisir_ligne_menu.bind(i))


## Fenêtre au milieu de l'écran : tirants mesurés (DRAFT, lecture seule) ou seuil de l'alarme (MUTE ALARM).
func _fenetre_reglage(zone: Rect2) -> void:
	var r := Rect2(zone.get_center() - Vector2(110.0, 34.0), Vector2(220.0, 68.0))
	draw_rect(r, couleur("fond"))
	draw_rect(r, couleur("fort"), false, 2.0)
	var titre := "DRAFT" if _fenetre == "tirant" else "SHALLOW ALARM" + ("" if alarme_en_service else "  OFF")
	var valeur := "%.1f m" % seuil
	if _fenetre == "tirant":
		var avant := tirant("avant")
		var arriere := tirant("arriere")
		valeur = "FWD %s  AFT %s" % ["--.-" if is_nan(avant) else "%.1f" % avant,
				"--.-" if is_nan(arriere) else "%.1f" % arriere]
	texte_milieu(Vector2(r.get_center().x, r.position.y + 18.0), titre, 12.0, couleur("texte"))
	texte_milieu(Vector2(r.get_center().x, r.position.y + 46.0), valeur, 16.0 if _fenetre == "tirant" else 22.0,
			couleur("fort"))


## Message d'alarme en haut de l'écran : clignotant tant qu'elle n'est pas acquittée, fixe ensuite.
func _message_alarme(zone: Rect2) -> void:
	var presentes := alarmes_presentes()
	if presentes.is_empty():
		return
	var code := presentes[0]
	var message := "BOTTOM LOST" if code == Protocole.ALARME_FOND_PERDU else "SHALLOW DEPTH ALARM"
	var r := Rect2(zone.get_center().x - 100.0, zone.position.y + 28.0, 200.0, 24.0)
	if alarme_non_acquittee(code) and not clignote():
		draw_rect(r, couleur("fond"))
		draw_rect(r, couleur("alarme"), false, 2.0)
		texte_milieu(r.get_center(), message, 12.0, couleur("alarme"))
		return
	draw_rect(r, couleur("alarme"))
	texte_milieu(r.get_center(), message, 12.0, Color.WHITE if eclairage != NUIT else Color("1a0402"))
