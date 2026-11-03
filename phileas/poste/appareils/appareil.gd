# ETDEL © 2026 — base des appareils réels de la cabine (J11b) : façade dessinée, écran, touches, gradation, alarmes
#
# 0.20.0 (J11b, demande d'ETDEL du 02/11/2026 ; note docs/recherches/j11b_appareils.md). Chaque appareil
# (appareil_<nom>.gd, scène appareil_<nom>.tscn, `const APPAREIL := "<rôle>"`) étend ce script : il reproduit l'aspect
# d'un appareil de passerelle réel (façade, proportions, couleurs, touches, écran, typographie d'écran), sans logo ni
# marque d'homologation, redessiné en vectoriel d'après la description publique (rien n'est recopié d'une notice).
#
# Contrat suivi par le conning à onglets (comme les instruments OpenBridge, contrat J9a § 7) :
#   var description: Protocole.DescriptionNavire ; var etat: Protocole.EtatNavire ; var etat_pilote: Protocole.EtatPilote
#   Callables posées par le poste : envoyer_afficheur(instrument, marche) ; envoyer_ais(en_service, statut) ;
#   envoyer_voyage_ais(voyage) -> int ;
#   envoyer_pilote(reglages) -> int ; envoyer_feux(feux) -> int ; envoyer_signal(action, motif) -> int ;
#   prendre_commande() -> int ; alarmes : suivi partagé des alarmes (alarmes_partagees.gd) ; actif : exercice en cours ;
#   spectatrice : fenêtre qui peut conduire sans être aux commandes.
#   func afficher_navire(description) ; func afficher_etat(etat_navire) ; func afficher_pilote(etat_pilote)
#   func alarme_active() -> bool ; func alarme_a_acquitter() -> bool ; func acquitter_alarmes()
# « On joue le vrai » : un appareil ne montre que ce que montrerait l'appareil réel branché sur les instruments en
# service (mesures NMEA, état publié des commandes, messages AIS reçus) ; il fait lui-même les calculs de l'appareil
# réel (moyennes, CPA et TCPA, distance parcourue, gradation…), jamais sur la vérité. Ce que Pytheas ne simule pas
# n'apparaît pas (pas de fausse fonction).
#
# Façade : dessinée dans un repère de référence propre à l'appareil (`taille_facade`, px de référence aux proportions
# de l'appareil réel), mise à l'échelle uniformément et centrée dans la place (nette à toute taille : texte dessiné à la
# taille d'écran). Interrupteur : l'afficheur de l'instrument (`INSTRUMENT`, message afficheur : partagé avec
# l'instrument OpenBridge de même nom) ou, sans instrument, un interrupteur local gardé avec les réglages de la fenêtre.
# Éteint ou hors service : écran noir. Gradation (touche DIM, BRILL ou DAY/NT selon l'appareil) : jour, crépuscule,
# nuit (`eclairage`, palettes de l'appareil) et luminosité (`luminosite`, 1 à NIVEAUX_LUMINOSITE) ; réglages
# d'affichage gardés côté cabine (user://appareils.cfg, par appareil et par fenêtre), jamais envoyés au serveur.
# Touches : cibles tactiles (au moins CIBLE_MIN px d'écran), appui simple, appui long (`touche` avec `long`), maintien
# (sifflet : `maintien` et `relache`), molettes (glisser au doigt ou molette de la souris : `molette`).
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Habillage := preload("res://poste/habillage.gd")
const AlarmesPartagees := preload("res://poste/conning/alarmes_partagees.gd")
const Segments := preload("res://poste/appareils/segments.gd")

const ECHELLE_MIN := 0.15
const ECHELLE_MAX := 6.0
const CIBLE_MIN := 40.0                    # px d'écran, cible tactile
const MARGE_PLACE := 6.0                   # px d'écran autour de la façade
const REDESSINS_PAR_SECONDE := 12.0
const PERIODE_CLIGNOTEMENT := 0.5          # s, alarmes, touches en attente
const DUREE_APPUI_LONG := 1.0              # s, appui long (MENU/ESC → alertes, MOB…)
const PAS_MOLETTE := 18.0                  # px d'écran de glissement par cran de molette
const NIVEAUX_LUMINOSITE := 8
## Éclairage de l'appareil : jour, crépuscule, nuit (palettes propres à chaque appareil).
const JOUR := 0
const CREPUSCULE := 1
const NUIT := 2
const NOMS_ECLAIRAGE: Array[String] = ["JOUR", "CRÉPUSCULE", "NUIT"]

## Fichier des réglages d'affichage (les essais en prennent un autre).
static var fichier_reglages := "user://appareils.cfg"

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
var etat_pilote: Protocole.EtatPilote = null
var envoyer_afficheur := Callable()
var envoyer_ais := Callable()
## 0.20.0 : données de voyage du transpondeur (voyage: Dictionary : destination, tirant, eta, personnes) -> int.
var envoyer_voyage_ais := Callable()
var envoyer_pilote := Callable()
var envoyer_feux := Callable()
var envoyer_signal := Callable()
var prendre_commande := Callable()
var alarmes := AlarmesPartagees.new()
## Exercice en cours (ordres admis) ; fenêtre spectatrice (pilote : touches de commande inactives).
var actif := true
var spectatrice := false
## Clé des réglages de cette fenêtre (posée par le conning : rôles de la fenêtre) ; "" : réglages non gardés.
var cle_reglages := ""
## Réglages d'affichage (gardés côté cabine).
var eclairage := JOUR
var luminosite := NIVEAUX_LUMINOSITE
var sous_tension := true                   # appareil sans instrument : interrupteur local

var _nom := ""
var _instrument := ""
var _e := 1.0                              # px d'écran par px de référence
var _origine := Vector2.ZERO               # px d'écran du coin de la façade
var _cibles: Array[Dictionary] = []
var _appui: Dictionary = {}                # cible appuyée : {cible, instant, point, long_fait}
var _attente_redessin := 0.0
var _marche_demandee: Variant = null
var _instant_marche := 0.0
var _reglages := {}                        # réglages propres à l'appareil (reglages_defaut)


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	clip_contents = true


func _ready() -> void:
	charger_reglages()


func _exit_tree() -> void:
	if not _reglages.is_empty():
		enregistrer_reglages()             # totalisateurs, mémoires de l'appareil


## Nom de l'appareil (constante APPAREIL du script) et instrument dont il est l'afficheur ("" : aucun).
func nom_appareil() -> String:
	if _nom.is_empty():
		var script := get_script() as Script
		if script != null:
			var constantes := script.get_script_constant_map()
			_nom = str(constantes.get("APPAREIL", ""))
			_instrument = str(constantes.get("INSTRUMENT", ""))
	return _nom


func instrument() -> String:
	nom_appareil()
	return _instrument


# --- À redéfinir -----------------------------------------------------------------------------------------------------

## Taille de la façade (px de référence), aux proportions de l'appareil réel.
func taille_facade() -> Vector2:
	return Vector2(400.0, 300.0)


## Dessin de la façade (boîtier, touches) ; l'écran se dessine dans `dessiner_ecran` quand l'appareil est allumé.
func dessiner_facade(_taille: Vector2) -> void:
	pass


## Dessin de l'écran allumé dans `zone` (px de référence).
func dessiner_ecran(_zone: Rect2) -> void:
	pass


## Rectangle de l'écran dans la façade (px de référence).
func rect_ecran() -> Rect2:
	return Rect2(Vector2(20.0, 20.0), taille_facade() - Vector2(40.0, 40.0))


## Palette de l'écran pour l'éclairage courant : clés « fond », « texte », « fort », « faible », « accent »,
## « alarme », « grille » au moins.
func palette() -> Dictionary:
	return {"fond": Color.BLACK, "texte": Color.WHITE, "fort": Color.WHITE, "faible": Color.GRAY,
			"accent": Color.CYAN, "alarme": Color.RED, "grille": Color.DIM_GRAY}


## Après chaque état reçu (moyennes, mémoires de l'appareil).
func apres_etat() -> void:
	pass


## Genres d'alarme de l'appareil (codes « genre:nom ») et alarmes présentes (vides : aucune).
func genres_alarmes() -> Array:
	return []


func alarmes_presentes() -> PackedStringArray:
	return PackedStringArray()


# --- Contrat du conning --------------------------------------------------------------------------------------------

func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	description = nouvelle
	queue_redraw()


func afficher_etat(etat_navire: Protocole.EtatNavire) -> void:
	etat = etat_navire
	if _marche_demandee != null and en_marche() == bool(_marche_demandee):
		_marche_demandee = null
	apres_etat()
	_relever_alarmes()
	queue_redraw()


func afficher_pilote(nouveau: Protocole.EtatPilote) -> void:
	etat_pilote = nouveau
	queue_redraw()


## Instrument dont l'appareil est l'afficheur, installé et en service (sans état reçu : en service).
func en_service() -> bool:
	return instrument().is_empty() or etat == null or etat.instruments.has(instrument())


## Appareil allumé : afficheur de l'instrument (état publié), sinon interrupteur local.
func en_marche() -> bool:
	if instrument().is_empty():
		return sous_tension
	return etat == null or bool(etat.afficheurs.get(instrument(), true))


## Écran éclairé : en service et allumé.
func allume() -> bool:
	return en_service() and en_marche()


func alarme_active() -> bool:
	return allume() and not alarmes_presentes().is_empty()


func alarme_a_acquitter() -> bool:
	return not genres_alarmes().is_empty() and alarmes.a_acquitter(genres_alarmes())


func acquitter_alarmes() -> void:
	if not genres_alarmes().is_empty():
		alarmes.acquitter(genres_alarmes())
	queue_redraw()


## Alarme `code` présente et pas encore acquittée (voyant clignotant, bip).
func alarme_non_acquittee(code: String) -> bool:
	return alarmes_presentes().has(code) and not alarmes.acquittee(code)


func _relever_alarmes() -> void:
	var genres := genres_alarmes()
	if genres.is_empty():
		return
	if not allume():
		alarmes.oublier_genres(genres)      # appareil éteint ou hors service : plus d'alarme
		return
	alarmes.relever(genres, alarmes_presentes())


# --- Interrupteur et gradation ---------------------------------------------------------------------------------------

## Interrupteur de l'appareil : afficheur de l'instrument (message afficheur), sinon interrupteur local.
func basculer_marche() -> void:
	if instrument().is_empty():
		sous_tension = not sous_tension
		enregistrer_reglages()
		_relever_alarmes()
		queue_redraw()
		return
	if not en_service() or not envoyer_afficheur.is_valid():
		return
	var voulu := not (bool(_marche_demandee) if marche_en_attente() else en_marche())
	_marche_demandee = voulu
	_instant_marche = maintenant()
	envoyer_afficheur.call(instrument(), voulu)


func marche_en_attente() -> bool:
	return _marche_demandee != null and maintenant() - _instant_marche < 3.0


## Touche de gradation (DIM, DAY/NT…) : jour → crépuscule → nuit → jour.
func changer_eclairage() -> void:
	eclairage = (eclairage + 1) % 3
	enregistrer_reglages()
	queue_redraw()


func regler_eclairage(valeur: int) -> void:
	eclairage = clampi(valeur, JOUR, NUIT)
	enregistrer_reglages()
	queue_redraw()


## Luminosité (BRILL ▲▼) de 1 à NIVEAUX_LUMINOSITE.
func regler_luminosite(sens: int) -> void:
	luminosite = clampi(luminosite + sens, 1, NIVEAUX_LUMINOSITE)
	enregistrer_reglages()
	queue_redraw()


## Couleur `c` de l'écran à la luminosité réglée (fond noir : la luminosité assombrit).
func lum(c: Color) -> Color:
	var f := 0.35 + 0.65 * float(luminosite) / NIVEAUX_LUMINOSITE
	return Color(c.r * f, c.g * f, c.b * f, c.a)


## Couleur `cle` de la palette de l'écran, à la luminosité réglée.
func couleur(cle: String) -> Color:
	return lum(palette().get(cle, Color.MAGENTA))


# --- Réglages d'affichage (côté cabine) ----------------------------------------------------------------------------

## Clés des réglages propres à l'appareil (à redéfinir : {nom: valeur par défaut}) ; lues et écrites avec
## `reglage` et `poser_reglage`.
func reglages_defaut() -> Dictionary:
	return {}



func reglage(cle: String) -> Variant:
	return _reglages.get(cle, reglages_defaut().get(cle))


func poser_reglage(cle: String, valeur: Variant) -> void:
	_reglages[cle] = valeur
	enregistrer_reglages()
	queue_redraw()


func _section() -> String:
	return "%s_%s" % [nom_appareil(), cle_reglages] if not cle_reglages.is_empty() else nom_appareil()


func charger_reglages() -> void:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) != OK:
		return
	var section := _section()
	eclairage = clampi(int(fichier.get_value(section, "eclairage", eclairage)), JOUR, NUIT)
	luminosite = clampi(int(fichier.get_value(section, "luminosite", luminosite)), 1, NIVEAUX_LUMINOSITE)
	sous_tension = bool(fichier.get_value(section, "sous_tension", sous_tension))
	var defauts := reglages_defaut()
	for cle: String in defauts:
		var lu: Variant = fichier.get_value(section, cle, defauts[cle])
		if typeof(lu) == typeof(defauts[cle]) or (typeof(defauts[cle]) == TYPE_FLOAT and typeof(lu) == TYPE_INT):
			_reglages[cle] = lu


func enregistrer_reglages() -> void:
	const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
	if not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	var section := _section()
	fichier.set_value(section, "eclairage", eclairage)
	fichier.set_value(section, "luminosite", luminosite)
	fichier.set_value(section, "sous_tension", sous_tension)
	for cle: String in _reglages:
		fichier.set_value(section, cle, _reglages[cle])
	fichier.save(fichier_reglages)


# --- Mesures -------------------------------------------------------------------------------------------------------

## Mesure `cle` de l'instrument `nom` (SI, rad) ; NAN si l'instrument est hors service, muet, ou la valeur absente.
func mesure(nom: String, cle: String) -> float:
	if etat == null or not etat.instruments.has(nom):
		return NAN
	var grandeurs: Variant = etat.mesures.get(nom)
	if typeof(grandeurs) != TYPE_DICTIONARY:
		return NAN
	var valeur: Variant = (grandeurs as Dictionary).get(cle)
	if typeof(valeur) == TYPE_FLOAT or typeof(valeur) == TYPE_INT:
		return float(valeur)
	return NAN


## Vrai si l'instrument `nom` est en service sur le navire (sans état : supposé en service).
func instrument_en_service(nom: String) -> bool:
	return etat == null or etat.instruments.has(nom)


static func maintenant() -> float:
	return Time.get_ticks_msec() / 1000.0


## Phase visible d'un clignotement de période `periode`.
static func clignote(periode := PERIODE_CLIGNOTEMENT) -> bool:
	return fmod(maintenant(), 2.0 * periode) < periode


# --- Dessin --------------------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	if not _appui.is_empty() and not bool(_appui.get("long_fait", true)) \
			and maintenant() - float(_appui["instant"]) >= DUREE_APPUI_LONG:
		_appui["long_fait"] = true
		var long: Callable = (_appui["cible"] as Dictionary).get("long", Callable())
		if long.is_valid():
			long.call()
	_attente_redessin -= delta
	if _attente_redessin <= 0.0:
		_attente_redessin = 1.0 / REDESSINS_PAR_SECONDE
		queue_redraw()


## Échelle (px d'écran par px de référence) et origine de la façade au dernier dessin.
func echelle() -> float:
	return _e


func _draw() -> void:
	_cibles.clear()
	if has_meta("releve_textes"):
		(get_meta("releve_textes") as Array).clear()
	if size.x <= 2.0 or size.y <= 2.0:
		return
	var taille := taille_facade()
	var place := size - Vector2(2.0 * MARGE_PLACE, 2.0 * MARGE_PLACE)
	_e = clampf(minf(place.x / taille.x, place.y / taille.y), ECHELLE_MIN, ECHELLE_MAX)
	_origine = ((size - taille * _e) * 0.5).round()
	draw_set_transform(_origine, 0.0, Vector2(_e, _e))
	dessiner_facade(taille)
	var zone := rect_ecran()
	if allume():
		draw_rect(zone, couleur("fond"))
		dessiner_ecran(zone)
		draw_set_transform(_origine, 0.0, Vector2(_e, _e))
	else:
		draw_rect(zone, Color.BLACK)
	_vitre(zone)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Reflet discret de la vitre de l'écran et son cadre.
func _vitre(zone: Rect2) -> void:
	draw_rect(zone, Color(0.0, 0.0, 0.0, 0.9), false, 2.0)
	var reflet := PackedVector2Array([zone.position, zone.position + Vector2(zone.size.x * 0.35, 0.0),
			zone.position + Vector2(zone.size.x * 0.18, zone.size.y * 0.3), zone.position + Vector2(0.0, zone.size.y * 0.3)])
	if eclairage == JOUR:                    # de nuit et au crépuscule, aucun reflet sur le fond noir
		draw_colored_polygon(reflet, Color(1.0, 1.0, 1.0, 0.025))


# --- Outils de dessin (repère de référence) ------------------------------------------------------------------------

## Police de l'écran de l'appareil : chasse fixe du système (écrans à caractères des appareils réels).
func police_ecran() -> Font:
	return Habillage.police_chasse_fixe()


## Police des inscriptions de la façade (sérigraphie des touches).
func police_facade() -> Font:
	return get_theme_default_font()


## Texte sur la ligne de base `ou.y` (px de référence) ; `alignement` −1 gauche, 0 centré, 1 droite ; net à toute
## échelle (dessiné à la taille d'écran).
func texte(ou: Vector2, chaine: String, taille: float, c: Color, alignement := -1, police: Font = null) -> void:
	if chaine.is_empty():
		return
	if has_meta("releve_textes"):
		(get_meta("releve_textes") as Array).append(chaine)
	var f := police if police != null else police_ecran()
	var t := maxi(roundi(taille * _e), 5)
	var l := f.get_string_size(chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
	var x := _origine.x + ou.x * _e - l * 0.5 * (alignement + 1)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	draw_string(f, Vector2(roundf(x), roundf(_origine.y + ou.y * _e)), chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, t, c)
	draw_set_transform(_origine, 0.0, Vector2(_e, _e))


## Texte centré verticalement sur `centre.y`.
func texte_milieu(centre: Vector2, chaine: String, taille: float, c: Color, alignement := 0, police: Font = null) -> void:
	var f := police if police != null else police_ecran()
	var t := maxi(roundi(taille * _e), 5)
	var decalage := (f.get_ascent(t) - f.get_descent(t)) * 0.5 / _e
	texte(Vector2(centre.x, centre.y + decalage), chaine, taille, c, alignement, f)


## Largeur d'une chaîne (px de référence).
func largeur_texte(chaine: String, taille: float, police: Font = null) -> float:
	var f := police if police != null else police_ecran()
	return f.get_string_size(chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, maxi(roundi(taille * _e), 5)).x / _e


## Chiffres à sept segments (afficheurs LCD et à LED) : hauteur `h`, coin haut gauche `ou`, alignés à droite si
## `droite` (ou.x est alors le bord droit).
func segments(ou: Vector2, chaine: String, h: float, c: Color, droite := false, eteints := Color(0, 0, 0, 0)) -> void:
	var l := Segments.largeur(chaine, h)
	Segments.dessiner(self, Vector2(ou.x - l if droite else ou.x, ou.y), chaine, h, c, eteints)


## Boîtier : rectangle à coins arrondis, dégradé léger de haut en bas, bord plus clair.
func boitier(rect: Rect2, c: Color, rayon := 10.0, bord := Color(1, 1, 1, 0.08)) -> void:
	var boite := StyleBoxFlat.new()
	boite.bg_color = c
	boite.set_corner_radius_all(int(rayon))
	boite.border_color = bord
	boite.set_border_width_all(2)
	boite.anti_aliasing = true
	draw_style_box(boite, rect)
	var haut := Rect2(rect.position + Vector2(rayon * 0.5, 2.0), Vector2(rect.size.x - rayon, rect.size.y * 0.08))
	draw_rect(haut, Color(1, 1, 1, 0.03))


## Touche de façade (caoutchouc ou membrane) : rectangle arrondi, sérigraphie, voyant éventuel ; enregistre la cible.
## options : « long » (Callable d'appui long), « relache » (Callable au relâchement : touche tenue), « couleur »
## (fond), « texte » (couleur de l'inscription), « voyant » (Color : voyant allumé au-dessus), « taille » (police),
## « actif » (faux : sans effet), « forme » (« ronde »), « eclairee » (inscription rétroéclairée de nuit).
func touche(rect: Rect2, libelle: String, action: Callable, options := {}) -> void:
	var fond: Color = options.get("couleur", Color("3b3f44"))
	var actif: bool = options.get("actif", true)
	var appuyee: bool = not _appui.is_empty() and (_appui["cible"] as Dictionary).get("rect", Rect2()) == rect
	var c := fond.darkened(0.25) if appuyee else fond
	var boite := StyleBoxFlat.new()
	boite.bg_color = c
	boite.anti_aliasing = true
	if str(options.get("forme", "")) == "ronde":
		boite.set_corner_radius_all(int(minf(rect.size.x, rect.size.y) * 0.5))
	else:
		boite.set_corner_radius_all(int(clampf(minf(rect.size.x, rect.size.y) * 0.18, 2.0, 8.0)))
	boite.border_color = c.lightened(0.18)
	boite.set_border_width_all(1)
	boite.shadow_color = Color(0, 0, 0, 0.45)
	boite.shadow_size = 0 if appuyee else 2
	boite.shadow_offset = Vector2(0, 1.5)
	draw_style_box(boite, rect)
	var couleur_texte: Color = options.get("texte", Color("e6e8ea"))
	if bool(options.get("eclairee", true)) and eclairage == NUIT:
		couleur_texte = Color("d89a3a")          # inscriptions rétroéclairées, de nuit
	if not actif:
		couleur_texte = couleur_texte.darkened(0.55)
	var taille: float = options.get("taille", clampf(rect.size.y * 0.32, 7.0, 16.0))
	if libelle.begins_with("@"):
		symbole(rect.get_center(), minf(rect.size.x, rect.size.y) * 0.42, libelle.substr(1), couleur_texte)
		libelle = ""
	var lignes := libelle.split("\n") if not libelle.is_empty() else PackedStringArray()
	var h_ligne := taille * 1.15
	var y0 := rect.get_center().y - h_ligne * (lignes.size() - 1) * 0.5
	for i in lignes.size():
		texte_milieu(Vector2(rect.get_center().x, y0 + i * h_ligne), lignes[i], taille, couleur_texte, 0, police_facade())
	if options.has("voyant"):
		var v: Color = options["voyant"]
		draw_circle(Vector2(rect.position.x + rect.size.x * 0.82, rect.position.y + rect.size.y * 0.2),
				clampf(rect.size.y * 0.08, 1.5, 3.5), v)
	if actif:
		_cibles.append({"rect": rect, "action": action, "long": options.get("long", Callable()),
				"relache": options.get("relache", Callable()), "molette": Callable()})


## Symbole dessiné d'une touche (« haut », « bas », « gauche », « droite », « etoile », « marche » : symbole de mise
## sous tension, « plus », « moins »), dans un carré de demi-côté `r` centré en `centre`.
func symbole(centre: Vector2, r: float, nom: String, c: Color) -> void:
	match nom:
		"haut", "bas", "gauche", "droite":
			var direction: Vector2 = {"haut": Vector2.UP, "bas": Vector2.DOWN, "gauche": Vector2.LEFT,
					"droite": Vector2.RIGHT}[nom]
			var cote := Vector2(-direction.y, direction.x)
			draw_colored_polygon(PackedVector2Array([centre + direction * r * 0.8,
					centre - direction * r * 0.5 + cote * r * 0.75, centre - direction * r * 0.5 - cote * r * 0.75]), c)
		"etoile":
			var points := PackedVector2Array()
			for i in 10:
				var a := -PI / 2.0 + i * PI / 5.0
				points.append(centre + Vector2.from_angle(a) * (r * 0.85 if i % 2 == 0 else r * 0.36))
			draw_colored_polygon(points, c)
		"marche":
			draw_arc(centre, r * 0.7, -PI / 2.0 + 0.6, 3.0 * PI / 2.0 - 0.6, 24, c, maxf(r * 0.16, 1.0), true)
			draw_line(centre - Vector2(0.0, r * 0.9), centre - Vector2(0.0, r * 0.15), c, maxf(r * 0.16, 1.0), true)
		"plus":
			draw_line(centre - Vector2(r * 0.6, 0.0), centre + Vector2(r * 0.6, 0.0), c, maxf(r * 0.18, 1.0))
			draw_line(centre - Vector2(0.0, r * 0.6), centre + Vector2(0.0, r * 0.6), c, maxf(r * 0.18, 1.0))
		"moins":
			draw_line(centre - Vector2(r * 0.6, 0.0), centre + Vector2(r * 0.6, 0.0), c, maxf(r * 0.18, 1.0))


## Molette (bouton rotatif) : disque cranté ; glisser au doigt ou molette de la souris : `pas.call(sens)` par cran.
func molette(centre: Vector2, rayon: float, pas: Callable, c := Color("2a2d31")) -> void:
	draw_circle(centre, rayon + 2.0, Color(0, 0, 0, 0.5))
	draw_circle(centre, rayon, c)
	var crans := 24
	for i in crans:
		var a := TAU * i / crans
		draw_line(centre + Vector2.from_angle(a) * rayon * 0.82, centre + Vector2.from_angle(a) * rayon * 0.98,
				c.lightened(0.25), 1.2)
	draw_circle(centre, rayon * 0.62, c.lightened(0.06))
	draw_circle(centre + Vector2(0.0, -rayon * 0.42), rayon * 0.07, c.lightened(0.4))
	_cibles.append({"rect": Rect2(centre - Vector2(rayon, rayon), Vector2(rayon, rayon) * 2.0), "action": Callable(),
			"long": Callable(), "relache": Callable(), "molette": pas})


## Zone cliquable sans dessin (liste, écran tactile…).
func cible(rect: Rect2, action: Callable, long := Callable()) -> void:
	_cibles.append({"rect": rect, "action": action, "long": long, "relache": Callable(), "molette": Callable()})


## Voyant rond (LED) : allumé ou éteint.
func voyant(centre: Vector2, rayon: float, c: Color, allume_ := true) -> void:
	draw_circle(centre, rayon + 1.0, Color(0, 0, 0, 0.6))
	draw_circle(centre, rayon, c if allume_ else c.darkened(0.75))
	if allume_:
		draw_circle(centre, rayon * 2.2, Color(c.r, c.g, c.b, 0.12))


# --- Entrées -------------------------------------------------------------------------------------------------------

func _cible_en(point_ecran: Vector2) -> Dictionary:
	var p := (point_ecran - _origine) / _e
	var cote_min := CIBLE_MIN / _e
	for i in range(_cibles.size() - 1, -1, -1):
		var rect: Rect2 = _cibles[i]["rect"]
		var dx := maxf(0.0, (cote_min - rect.size.x) * 0.5)
		var dy := maxf(0.0, (cote_min - rect.size.y) * 0.5)
		if rect.grow_individual(dx, dy, dx, dy).has_point(p):
			return _cibles[i]
	return {}


func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null:
		if bouton.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and bouton.pressed:
			var c := _cible_en(bouton.position)
			var pas: Callable = c.get("molette", Callable())
			if pas.is_valid():
				pas.call(1 if bouton.button_index == MOUSE_BUTTON_WHEEL_UP else -1)
				queue_redraw()
				accept_event()
			return
		if bouton.button_index != MOUSE_BUTTON_LEFT:
			return
		if bouton.pressed:
			appuyer(bouton.position)
		else:
			relacher(bouton.position)
		accept_event()
		return
	var mouvement := event as InputEventMouseMotion
	if mouvement != null and not _appui.is_empty():
		var pas: Callable = (_appui["cible"] as Dictionary).get("molette", Callable())
		if pas.is_valid():
			var cumul := float(_appui.get("cumul", 0.0)) - mouvement.relative.y + mouvement.relative.x
			while absf(cumul) >= PAS_MOLETTE:
				pas.call(1 if cumul > 0.0 else -1)
				cumul -= PAS_MOLETTE * signf(cumul)
			_appui["cumul"] = cumul
			queue_redraw()
			accept_event()


## Appui au point `point` (px d'écran du contrôle) : action de la cible (aussitôt, ou au relâchement pour une touche
## à appui long) ; vrai si une cible l'a pris.
func appuyer(point: Vector2) -> bool:
	var c := _cible_en(point)
	if c.is_empty():
		return false
	_appui = {"cible": c, "instant": maintenant(), "point": point,
			"long_fait": not (c["long"] as Callable).is_valid()}
	var action: Callable = c["action"]
	if action.is_valid() and not (c["long"] as Callable).is_valid():
		action.call()
	queue_redraw()
	return true


func relacher(_point: Vector2) -> void:
	if _appui.is_empty():
		return
	var c: Dictionary = _appui["cible"]
	var long: Callable = c["long"]
	if long.is_valid() and not bool(_appui["long_fait"]):
		var action: Callable = c["action"]
		if action.is_valid():
			action.call()          # appui court d'une touche qui a aussi un appui long
	var relache: Callable = c["relache"]
	if relache.is_valid():
		relache.call()
	_appui = {}
	queue_redraw()


## Clic complet (appui et relâchement) au point `point` ; vrai si une cible l'a pris.
func cliquer(point: Vector2) -> bool:
	var pris := appuyer(point)
	relacher(point)
	return pris


## Essais : point d'écran au centre de la `indice`-ième cible dont l'action (ou l'appui long) est la méthode `methode`
## de cet appareil au dernier dessin ; (NAN, NAN) s'il n'y en a pas.
func point_cible(methode: String, indice := 0) -> Vector2:
	var trouves := 0
	for c in _cibles:
		for cle: String in ["action", "long", "molette"]:
			var action: Callable = c[cle]
			if action.is_valid() and action.get_object() == self and action.get_method() == methode:
				if trouves == indice:
					return _origine + (c["rect"] as Rect2).get_center() * _e
				trouves += 1
				break
	return Vector2(NAN, NAN)


## Essais : clic sur la cible de la méthode `methode` ; vrai si elle existe.
func presser(methode: String, indice := 0) -> bool:
	var point := point_cible(methode, indice)
	if is_nan(point.x):
		return false
	return cliquer(point)


## Essais : rectangles des cibles (px d'écran) au dernier dessin.
func cibles_ecran() -> Array[Rect2]:
	var rects: Array[Rect2] = []
	for c in _cibles:
		var r: Rect2 = c["rect"]
		rects.append(Rect2(_origine + r.position * _e, r.size * _e))
	return rects
