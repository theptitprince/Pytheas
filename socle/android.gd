# ETDEL © 2026 — Phileas sur Android (J9b, 0.17.0) : appareil mobile, échelle selon la densité, mode tactile
#
# Consigne d'ETDEL : jamais l'affichage du monde sur Android (trop lourd) ; seul Phileas Instruments (conning, onglets
# d'instruments, instruments, feux, signaux, pilote, onglet Vue ; aucune 3D) part sur tablette et téléphones Android
# récents (préréglage d'export « Phileas Android », installation/export_presets.modele.cfg ; notice
# installation/NOTICE_ANDROID.md). Rendu Compatibility (project.godot : rendering_method.mobile), écran toujours allumé
# (project.godot : display/window/energy_saving/keep_screen_on, et preparer() au démarrage), orientation selon le
# capteur, portrait et paysage (display/window/handheld/orientation) ; une fenêtre qui montre un appareil ou un onglet
# prend le sens qui le montre le plus grand (`orienter`, appelé par le conning à onglets).
# Échelle : sur PC, celle du texte du poste (socle/echelle_texte.gd), inchangée. Sur un appareil mobile, un pixel
# logique du canevas vaut un « dp » d'Android (densité de l'écran rapportée à 160 ppp, DPI_ANDROID), multiplié par
# l'échelle du texte si l'utilisateur l'a réglée ; le petit côté du canevas garde au moins COTE_MIN dp (sinon l'échelle
# baisse) : un téléphone en portrait a environ 360 à 420 dp de large, une tablette de 10 pouces 800 dp.
# Mode tactile du conning à onglets (conning_onglets.gd) : sur un appareil mobile, ou dans une fenêtre plus haute que
# large (téléphone en portrait simulé sur PC) : barre d'onglets à cibles de 48 dp au moins, défilable au doigt, onglets
# rangés en colonne selon la largeur, glisser pour défiler ; une fenêtre de PC plus large que haute n'est jamais
# tactile (rien ne change à 1 600 × 900 et au-delà).
# Simulation sur PC (captures, essais) : la variable d'environnement PHILEAS_DENSITE (par exemple 1.31 pour un
# téléphone de 1 080 × 2 340 px à 2,625 dp/px montré dans une fenêtre de 540 × 1 170) fait jouer à Phileas un appareil
# mobile de cette densité ; l'échelle du texte réglée sur ce PC (user://affichage.cfg) n'y est pas appliquée (elle
# n'est pas celle de l'appareil simulé).
extends RefCounted

const EchelleTexte := preload("res://socle/echelle_texte.gd")

## Densité de référence d'Android : 1 dp = 1 px à 160 ppp (Android Developers, « Support different pixel densities »).
const DPI_ANDROID := 160.0
## Petit côté du canevas d'un appareil mobile (dp) au moins : plus petit téléphone courant en portrait.
const COTE_MIN := 320.0
## Bornes de l'échelle d'un appareil mobile (garde-fou contre une densité mal lue).
const ECHELLE_MIN := 0.75
const ECHELLE_MAX := 4.0
## Variable d'environnement de la simulation d'un appareil mobile sur PC (densité, nombre décimal).
const VARIABLE_DENSITE := "PHILEAS_DENSITE"


## Vrai sur un appareil mobile (Android, ou appareil simulé par PHILEAS_DENSITE).
static func mobile() -> bool:
	return OS.has_feature("android") or OS.has_feature("mobile") or densite_simulee() > 0.0


## Densité simulée par PHILEAS_DENSITE (0 sans elle, ou si elle ne se lit pas).
static func densite_simulee() -> float:
	var texte := OS.get_environment(VARIABLE_DENSITE).strip_edges()
	if texte.is_empty() or not texte.is_valid_float():
		return 0.0
	return maxf(texte.to_float(), 0.0)


## Densité de l'écran (px par dp) : la simulée, sinon celle que donne Android (facteur d'échelle de l'écran, sinon ppp
## rapportés à DPI_ANDROID) ; 1 sans écran.
static func densite() -> float:
	var simulee := densite_simulee()
	if simulee > 0.0:
		return simulee
	if DisplayServer.get_name() == "headless":
		return 1.0
	var ecran := DisplayServer.window_get_current_screen()
	var facteur := DisplayServer.screen_get_scale(ecran)
	if is_equal_approx(facteur, 1.0) or facteur <= 0.0:
		facteur = DisplayServer.screen_get_dpi(ecran) / DPI_ANDROID
	return facteur if facteur > 0.0 else 1.0


## Échelle du canevas d'un appareil mobile de densité `densite_ecran` dans une fenêtre de `taille` px ; `reglee` :
## échelle du texte réglée par l'utilisateur (NAN : aucune). Calcul seul (essais).
static func echelle_mobile(densite_ecran: float, reglee: float, taille: Vector2) -> float:
	var echelle := densite_ecran * (reglee if not is_nan(reglee) else 1.0)
	var cote := minf(taille.x, taille.y)
	if cote > 0.0:
		echelle = minf(echelle, cote / COTE_MIN)
	return clampf(echelle, ECHELLE_MIN, ECHELLE_MAX)


## Échelle à appliquer au canevas d'une fenêtre de `taille` px : sur PC, celle de l'échelle du texte (inchangée) ; sur
## un appareil mobile, echelle_mobile (sans l'échelle du texte de ce PC pour un appareil simulé).
static func echelle(echelle_texte: EchelleTexte, taille: Vector2) -> float:
	if not mobile():
		return echelle_texte.appliquee(taille)
	return echelle_mobile(densite(), NAN if densite_simulee() > 0.0 else echelle_texte.reglee, taille)


## Remplace echelle_texte.appliquer(fenetre) dans le poste (poste.gd, appliquer_echelle) : sur PC, exactement
## EchelleTexte.appliquer ; sur un appareil mobile, l'échelle selon la densité (changée seulement si elle diffère).
static func appliquer_echelle(echelle_texte: EchelleTexte, fenetre: Window) -> void:
	if not mobile():
		echelle_texte.appliquer(fenetre)
		return
	var valeur := echelle(echelle_texte, Vector2(fenetre.size))
	if not is_equal_approx(fenetre.content_scale_factor, valeur):
		fenetre.content_scale_factor = valeur


## Mode tactile d'un conning à onglets de `taille` px logiques : appareil mobile, ou place plus haute que large.
static func tactile(taille: Vector2) -> bool:
	return mobile() or taille.y > taille.x


## Sens de l'écran qui montre le plus grand un dessin de proportions fixes `taille` (décision d'ETDEL du 11/11/2026 :
## FE-700 en paysage sur un téléphone) : la place la plus large le reçoit dès qu'il est au moins aussi large que haut.
static func sens_pour(taille: Vector2) -> DisplayServer.ScreenOrientation:
	return DisplayServer.SCREEN_SENSOR_LANDSCAPE if taille.x >= taille.y else DisplayServer.SCREEN_SENSOR_PORTRAIT


## Sur un vrai appareil mobile, tourne l'écran pour le dessin de `taille` px de référence (nulle : selon le capteur,
## portrait et paysage). Rien sur PC, ni dans un appareil simulé (PHILEAS_DENSITE).
static func orienter(taille: Vector2) -> void:
	if not (OS.has_feature("android") or OS.has_feature("mobile")) or DisplayServer.get_name() == "headless":
		return
	DisplayServer.screen_set_orientation(DisplayServer.SCREEN_SENSOR if taille == Vector2.ZERO else sens_pour(taille))


## Au démarrage du poste (poste.gd, _ready) : sur un appareil mobile, l'écran ne se met pas en veille (le réglage du
## projet le demande déjà ; redit ici pour un appareil qui l'aurait oublié). Rien sur PC.
static func preparer() -> void:
	if mobile() and DisplayServer.get_name() != "headless":
		DisplayServer.screen_set_keep_on(true)
