# ETDEL © 2026 — échelle du texte du poste : réglable, gardée dans user://, par défaut celle de l'écran
#
# Le canevas du poste n'est plus étiré avec la fenêtre (0.6.0, project.godot : display/window/stretch/mode =
# disabled) : textes et panneaux gardent leur taille quand la fenêtre change, la carte prend la place gagnée.
# L'échelle du texte multiplie tout le canevas (Window.content_scale_factor) : textes, cases, boutons et carte
# ensemble, pour que rien ne déborde de sa case.
# Réglage : un cran de ECHELLES (75 % à 200 %) ; par défaut, le facteur d'échelle de l'écran, arrondi au cran le plus
# proche : DisplayServer.screen_get_scale (macOS, Wayland), et sous Windows, où Godot le donne toujours à 1, la densité
# de l'écran rapportée à DPI_REFERENCE. Gardé dans fichier_reglages (ConfigFile de user://) seulement quand
# l'utilisateur l'a changé ; une valeur absente ou invalide du fichier laisse le défaut de l'écran.
# Fenêtre plus petite que TAILLE_MIN_LOGIQUE à l'échelle voulue : l'échelle appliquée est réduite juste assez pour que
# le poste y garde TAILLE_MIN_LOGIQUE px logiques (panneaux ouverts, fenêtre des touches), comme le faisait
# l'étirement de la 0.5.0 sous 1600 × 900 ; au-dessus, elle ne dépend pas de la taille de la fenêtre.
class_name EchelleTexte
extends RefCounted

const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

## Crans proposés (facteurs du canevas).
const ECHELLES: Array[float] = [0.75, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5, 1.75, 2.0]
## Densité de l'écran à 100 % sous Windows (Microsoft Learn, « High DPI Desktop Application Development on Windows » :
## 96 ppp pour le facteur d'échelle 100 %).
const DPI_REFERENCE := 96.0
## Plus petit canevas du poste (px logiques) : il y tient, panneaux de manœuvre et d'environnement ouverts ou fenêtre
## des touches (1200 px de texte et ses marges).
const TAILLE_MIN_LOGIQUE := Vector2(1280.0, 720.0)

## Fichier des réglages (les essais en prennent un autre avant de monter le poste).
static var fichier_reglages := "user://affichage.cfg"

## Échelle réglée par l'utilisateur (un cran de ECHELLES) ; NAN : celle de l'écran.
var reglee := NAN
var _erreur_signalee := false


## Relit le réglage ; un fichier absent, une valeur absente ou hors des crans laisse l'échelle de l'écran.
func charger() -> void:
	reglee = NAN
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) != OK or not fichier.has_section_key("affichage", "echelle_texte"):
		return
	var valeur: Variant = fichier.get_value("affichage", "echelle_texte")
	if typeof(valeur) in [TYPE_FLOAT, TYPE_INT] and _cran(float(valeur)) >= 0:
		reglee = ECHELLES[_cran(float(valeur))]


## Échelle voulue : le réglage, ou celle de l'écran.
func voulue() -> float:
	return reglee if not is_nan(reglee) else defaut_ecran()


## Échelle de l'écran du poste, arrondie au cran le plus proche (1 sans écran).
static func defaut_ecran() -> float:
	var facteur := 1.0
	if DisplayServer.get_name() != "headless":
		var ecran := DisplayServer.window_get_current_screen()
		facteur = DisplayServer.screen_get_scale(ecran)
		if is_equal_approx(facteur, 1.0):
			facteur = DisplayServer.screen_get_dpi(ecran) / DPI_REFERENCE
	return plus_proche(facteur)


## Cran de ECHELLES le plus proche de `facteur`.
static func plus_proche(facteur: float) -> float:
	var meilleur := 1.0
	for echelle in ECHELLES:
		if absf(echelle - facteur) < absf(meilleur - facteur) - 1e-9:
			meilleur = echelle
	return meilleur


## Échelle appliquée dans une fenêtre de `taille` px : la voulue, réduite si la fenêtre n'a pas TAILLE_MIN_LOGIQUE px
## logiques à cette échelle.
func appliquee(taille: Vector2) -> float:
	return minf(voulue(), minf(taille.x / TAILLE_MIN_LOGIQUE.x, taille.y / TAILLE_MIN_LOGIQUE.y))


## Cran suivant (sens > 0 : plus grand) à partir de l'échelle voulue ; gardé dans le fichier. Rend vrai s'il a changé.
func changer(sens: int) -> bool:
	var actuel := _cran(voulue())
	if actuel < 0:
		actuel = ECHELLES.find(plus_proche(voulue()))
	var suivant := clampi(actuel + signi(sens), 0, ECHELLES.size() - 1)
	if suivant == actuel and not is_nan(reglee):
		return false
	reglee = ECHELLES[suivant]
	_enregistrer()
	return suivant != actuel


## Retour à l'échelle de l'écran (le réglage est retiré du fichier).
func par_defaut() -> void:
	reglee = NAN
	_enregistrer()


## Échelle appliquée au canevas de la fenêtre (changée seulement si elle diffère).
func appliquer(fenetre: Window) -> void:
	var echelle := appliquee(Vector2(fenetre.size))
	if not is_equal_approx(fenetre.content_scale_factor, echelle):
		fenetre.content_scale_factor = echelle


## Texte de l'échelle, « 125 % ».
static func texte(echelle: float) -> String:
	return "%d %%" % roundi(echelle * 100.0)


## Indice du cran égal à `valeur` (−1 s'il n'y en a pas).
static func _cran(valeur: float) -> int:
	for i in ECHELLES.size():
		if is_equal_approx(ECHELLES[i], valeur):
			return i
	return -1


func _enregistrer() -> void:
	if not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)   # garde les autres réglages éventuels de la section
	if is_nan(reglee):
		if fichier.has_section_key("affichage", "echelle_texte"):
			fichier.erase_section_key("affichage", "echelle_texte")
	else:
		fichier.set_value("affichage", "echelle_texte", reglee)
	var erreur := fichier.save(fichier_reglages)
	if erreur != OK and not _erreur_signalee:
		_erreur_signalee = true
		print("PHILEAS échelle du texte non enregistrée dans %s (erreur %d)" % [fichier_reglages, erreur])
