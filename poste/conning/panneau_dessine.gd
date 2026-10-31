# ETDEL © 2026 — base des onglets du conning : dessin à la main dans la palette, mise à l'échelle, boutons tactiles
#
# J7 (0.14.0) : chaque onglet du conning (Conduite, Sondeur, Feux, Signaux, Vue, Mouillage, Amarrage) se dessine à une
# taille de référence (`reference`, px), mise à l'échelle uniformément pour tenir dans la place donnée et centrée :
# conning compact, lisible à 1 600 × 900 comme dans un panneau plus petit. Les boutons sont des zones dessinées
# (`bouton`), de 40 px de haut au moins à l'échelle 1 (écran tactile) : un appui exécute l'action ; un bouton
# « tenu » (sifflet) a une action d'appui et une de relâchement. Le texte suit la palette (thème sombre).
# 0.15.1 (ETDEL : « "allumé" ou "éteint", ça n'existe pas sur de vrais boutons ») : les fonctions en service ou coupées
# se montrent par des boutons lumineux (`bouton_lumineux`), éclairés ou sombres, sans mot d'état.
# Redessiné au plus REDESSINS_PAR_SECONDE fois par seconde tant qu'il est visible (clignotement des alarmes, valeurs
# reçues à 10 Hz). Aucun calcul de physique : les onglets affichent l'état publié et envoient des ordres.
# 0.16.0 : taille de police plancher (`taille_min`, px de référence ; 0 : aucune) pour un onglet dessiné petit (la
# Conduite dans la bande de vue_conning).
# 0.17.0 (J9b, Android : tablette et téléphone, portrait et paysage) : mode tactile (`tactile`, posé par le conning à
# onglets selon socle/android.gd ; jamais sur une fenêtre de PC plus large que haute, où rien ne change) : le dessin
# remplit la largeur (`defilement_horizontal` : la hauteur, pour la barre d'onglets) et l'on glisse au doigt pour
# défiler dans l'autre sens ; sans rien à défiler, il est mis à l'échelle comme avant. Tant que le dessin défile, un
# appui ne devient un clic qu'au relâchement, s'il n'a pas glissé de plus de SEUIL_GLISSER px (un bouton tenu, le
# sifflet, agit toujours à l'appui) ; la molette défile aussi. Disposition en blocs (`disposer_en_blocs`) : un onglet
# trop large pour la place (téléphone en portrait) range ses blocs (groupes du dessin paysage) en rangées dans la
# largeur disponible, chaque bloc dessiné tel quel, déplacé et réduit au besoin (`commencer_bloc`) ; ses cibles suivent.
extends Control

const Palette := preload("res://poste/conning/palette.gd")
const Habillage := preload("res://poste/habillage.gd")
const UnitesTexte := preload("res://socle/unites.gd")

const REDESSINS_PAR_SECONDE := 15.0
const PERIODE_CLIGNOTEMENT := 0.5          # s, alarmes
const PERIODE_ATTENTE := 0.1               # s, clignotement rapide d'un ordre envoyé pas encore publié
const HAUT_BOUTON := 40.0                  # px à l'échelle 1 : cible tactile
## 0.17.0, mode tactile : déplacement (px d'écran) au-delà duquel un appui devient un glissement (défilement, sans
## clic) ; pas d'un cran de molette (px d'écran) ; écart entre les blocs rangés (px de référence) ; un dessin qui
## déborderait de moins de DEBORD_TOLERE de la place (fraction) est réduit plutôt que de défiler.
const SEUIL_GLISSER := 10.0
const PAS_MOLETTE := 60.0
const ECART_BLOCS := 8.0
const DEBORD_TOLERE := 0.25

## Couleurs (posées par le conning ; thème sombre).
var palette := Palette.new()
## Taille de référence du dessin (px), posée par l'onglet selon sa disposition.
var reference := Vector2(800.0, 500.0)
## Échelle maximale (le conning agrandi au-delà devient flou et démesuré).
var echelle_max := 2.0
## 0.16.0 : taille de police au moins (px de référence) ; 0 : tailles demandées.
var taille_min := 0

## 0.17.0 : mode tactile (posé par le conning à onglets) ; défilement horizontal plutôt que vertical (barre d'onglets).
var tactile := false:
	set(valeur):
		if valeur != tactile:
			tactile = valeur
			_defilement = Vector2.ZERO
			queue_redraw()
var defilement_horizontal := false
## 0.17.0 : un dessin qui déborderait de peu (DEBORD_TOLERE) est réduit plutôt que de défiler ; faux : il défile toujours
## (barre d'onglets, dont les cibles gardent leur taille).
var reduction_toleree := true

var _cibles: Array[Dictionary] = []        # {"rect", "action", "relache"} en coordonnées de référence
var _relache_en_attente := Callable()
var _echelle := 1.0
var _decalage := Vector2.ZERO
var _attente := 0.0
## 0.17.0, mode tactile : défilement (px d'écran), débord du dessin sur la place (px d'écran ; nul : rien à défiler),
## appui en attente de son relâchement (px d'écran ; NAN : aucun), défilement au moment de l'appui, glissement en cours.
var _defilement := Vector2.ZERO
var _debord := Vector2.ZERO
var _appui := Vector2(NAN, NAN)
var _defilement_appui := Vector2.ZERO
var _glisse := false
## 0.17.0 : bloc en cours de dessin (disposition en blocs) : position et facteur appliqués aux cibles.
var _bloc_position := Vector2.ZERO
var _bloc_facteur := 1.0
## 0.17.0 : rangement des blocs (disposer_en_blocs) : {"origines": rects du dessin paysage, "rects": leurs places} ;
## vide : dessin paysage.
var _rangement := {}


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	clip_contents = true


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_attente -= delta
	if _attente <= 0.0:
		_attente = 1.0 / REDESSINS_PAR_SECONDE
		queue_redraw()


## Échelle et décalage du dessin de référence dans la taille du contrôle.
func ajuster() -> void:
	if reference.x <= 0.0 or reference.y <= 0.0 or size.x <= 0.0 or size.y <= 0.0:
		return
	var tout_tient := clampf(minf(size.x / reference.x, size.y / reference.y), 0.25, echelle_max)
	_debord = Vector2.ZERO
	if not tactile:
		_echelle = tout_tient
		_decalage = ((size - reference * _echelle) * 0.5).floor()
		return
	# 0.17.0, tactile : le dessin remplit la place dans un sens et défile dans l'autre, sauf s'il ne déborderait que
	# de peu (réduit alors comme hors du mode tactile).
	var remplit := clampf(size.y / reference.y if defilement_horizontal else size.x / reference.x, 0.25, echelle_max)
	var contenu := reference * remplit
	var tolere := size * (1.0 + DEBORD_TOLERE)
	if reduction_toleree and (contenu.x <= tolere.x if defilement_horizontal else contenu.y <= tolere.y):
		remplit = tout_tient
		contenu = reference * remplit
	_echelle = remplit
	_debord = (contenu - size).max(Vector2.ZERO)
	if defilement_horizontal:
		_debord.y = 0.0
	else:
		_debord.x = 0.0
	_defilement = _defilement.clamp(Vector2.ZERO, _debord)
	# Calé en haut (à gauche pour la barre) quand rien ne défile : le haut de l'onglet reste sous la barre.
	var marge := (size - contenu) * 0.5
	_decalage = Vector2(-_defilement.x if _debord.x > 0.0 else (0.0 if defilement_horizontal else marge.x),
			-_defilement.y if _debord.y > 0.0 else (marge.y if defilement_horizontal else 0.0)).floor()


## 0.17.0 : vrai si le dessin déborde de la place et défile (mode tactile).
func defile() -> bool:
	return _debord.x > 0.0 or _debord.y > 0.0


## 0.17.0 : défilement courant (px d'écran) et débord défilable (px d'écran) ; essais, placement d'enfants.
func defilement() -> Vector2:
	return _defilement


func debord() -> Vector2:
	return _debord


## 0.17.0 : défile de `ecart` px d'écran (borné au débord).
func faire_defiler(ecart: Vector2) -> void:
	_defilement = (_defilement + ecart).clamp(Vector2.ZERO, _debord)
	ajuster()
	queue_redraw()


## Échelle appliquée (essais, placement d'enfants comme le pupitre).
func echelle() -> float:
	return _echelle


func decalage() -> Vector2:
	return _decalage


func _draw() -> void:
	calculer_reference()
	ajuster()
	_cibles.clear()
	_bloc_position = Vector2.ZERO
	_bloc_facteur = 1.0
	draw_set_transform(_decalage, 0.0, Vector2(_echelle, _echelle))
	dessiner()
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## À redéfinir : taille de référence selon la disposition et le navire (avant ajuster et dessiner).
func calculer_reference() -> void:
	pass


## À redéfinir : dessin de l'onglet en coordonnées de référence.
func dessiner() -> void:
	pass


func _gui_input(event: InputEvent) -> void:
	if tactile and _defiler_au_doigt(event):
		return
	var bouton := event as InputEventMouseButton
	if bouton == null or bouton.button_index != MOUSE_BUTTON_LEFT:
		return
	accept_event()
	var point := (bouton.position - _decalage) / _echelle
	if not bouton.pressed:
		if _relache_en_attente.is_valid():
			var relache := _relache_en_attente
			_relache_en_attente = Callable()
			relache.call()
			queue_redraw()
		return
	cliquer(point)


## 0.17.0, mode tactile : molette, et glisser au doigt (ou à la souris) quand le dessin déborde ; vrai si l'événement
## est pris. Tant que le dessin défile, le clic part au relâchement d'un appui qui n'a pas glissé (bouton tenu : à
## l'appui) ; sans débord, rien n'est pris (clic à l'appui, comme hors du mode tactile).
func _defiler_au_doigt(event: InputEvent) -> bool:
	var bouton := event as InputEventMouseButton
	if bouton != null and bouton.pressed and defile() and bouton.button_index in [MOUSE_BUTTON_WHEEL_UP,
			MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_LEFT, MOUSE_BUTTON_WHEEL_RIGHT]:
		var sens := -1.0 if bouton.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_LEFT] else 1.0
		var pas := PAS_MOLETTE * sens * (bouton.factor if bouton.factor > 0.0 else 1.0)
		faire_defiler(Vector2(pas, 0.0) if defilement_horizontal else Vector2(0.0, pas))
		accept_event()
		return true
	if bouton != null and bouton.button_index == MOUSE_BUTTON_LEFT:
		if bouton.pressed:
			if not defile():
				return false
			accept_event()
			_glisse = false
			_appui = bouton.position
			_defilement_appui = _defilement
			var point := (bouton.position - _decalage) / _echelle
			var indice := _cible_a(point)
			if indice >= 0 and (_cibles[indice]["relache"] as Callable).is_valid():
				_appui = Vector2(NAN, NAN)          # bouton tenu : action à l'appui, sans défilement
				cliquer(point)
			return true
		if is_nan(_appui.x):
			return false                          # appui pris ailleurs (sans débord, bouton tenu) : relâchement normal
		accept_event()
		var appui := _appui
		_appui = Vector2(NAN, NAN)
		if not _glisse:
			cliquer((appui - _decalage) / _echelle)
		_glisse = false
		relacher()
		queue_redraw()
		return true
	var mouvement := event as InputEventMouseMotion
	if mouvement != null and not is_nan(_appui.x) and (mouvement.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
		var ecart := mouvement.position - _appui
		var long := ecart.x if defilement_horizontal else ecart.y
		if not _glisse and absf(long) > SEUIL_GLISSER:
			_glisse = true
		if _glisse:
			var vise := _defilement_appui - (Vector2(ecart.x, 0.0) if defilement_horizontal else Vector2(0.0, ecart.y))
			faire_defiler(vise - _defilement)
		accept_event()
		return true
	return false


## Indice de la cible au point `point` (coordonnées de référence ; la dernière dessinée l'emporte), −1 sans cible.
func _cible_a(point: Vector2) -> int:
	for i in range(_cibles.size() - 1, -1, -1):
		if (_cibles[i]["rect"] as Rect2).has_point(point):
			return i
	return -1


## Clic (ou appui) au point `point` (coordonnées de référence) : action de la cible touchée ; vrai si une cible l'a pris.
func cliquer(point: Vector2) -> bool:
	for i in range(_cibles.size() - 1, -1, -1):
		var cible := _cibles[i]
		if (cible["rect"] as Rect2).has_point(point):
			(cible["action"] as Callable).call()
			var relache: Callable = cible["relache"]
			if relache.is_valid():
				_relache_en_attente = relache
			queue_redraw()
			return true
	return false


## Relâchement forcé (fenêtre qui perd la souris, onglet changé) : l'action de relâchement en attente.
func relacher() -> void:
	if _relache_en_attente.is_valid():
		var relache := _relache_en_attente
		_relache_en_attente = Callable()
		relache.call()


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_MOUSE_EXIT or quoi == NOTIFICATION_VISIBILITY_CHANGED \
			or quoi == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		relacher()


## Zone cliquable (coordonnées de référence ; dans un bloc, celles du bloc, ramenées à la référence) ; `relache` : action
## au relâchement (bouton tenu).
func cible(rect: Rect2, action: Callable, relache := Callable()) -> void:
	if _bloc_facteur != 1.0 or _bloc_position != Vector2.ZERO:
		rect = Rect2(_bloc_position + rect.position * _bloc_facteur, rect.size * _bloc_facteur)
	_cibles.append({"rect": rect, "action": action, "relache": relache})


# --- Disposition en blocs (0.17.0, mode tactile) -----------------------------------------------------------------

## Largeur de référence d'un onglet en mode tactile : celle de la place (px logiques), entre `largeur_min` et
## `largeur_paysage` ; hors du mode tactile, `largeur_paysage`.
func largeur_tactile(largeur_paysage: float, largeur_min: float) -> float:
	if not tactile or size.x <= 0.0:
		return largeur_paysage
	return clampf(size.x, minf(largeur_min, largeur_paysage), largeur_paysage)


## Range les blocs `origines` (rectangles du dessin paysage, px de référence) dans la largeur tactile (largeur_tactile)
## si elle est plus étroite que `largeur_paysage` : la référence devient la taille du rangement et rend vrai ; sinon
## (largeur suffisante, ou hors du mode tactile) rend faux, rien n'est rangé.
func disposer_en_blocs(origines: Array[Rect2], largeur_paysage: float, largeur_min: float) -> bool:
	_rangement = {}
	var largeur := largeur_tactile(largeur_paysage, largeur_min)
	if largeur >= largeur_paysage - 0.5:
		return false
	var tailles: Array[Vector2] = []
	for origine in origines:
		tailles.append(origine.size)
	var rangement := ranger(tailles, largeur, ECART_BLOCS)
	_rangement = {"origines": origines, "rects": rangement["rects"]}
	reference = rangement["taille"]
	return true


## Vrai si l'onglet est dessiné en blocs rangés (disposer_en_blocs au dernier calcul de la référence).
func en_blocs() -> bool:
	return not _rangement.is_empty()


## Place de chaque bloc rangé (px de référence), dans l'ordre des origines ; vide hors des blocs.
func places_blocs() -> Array[Rect2]:
	var places: Array[Rect2] = []
	if en_blocs():
		places.assign(_rangement["rects"])
	return places


## Dessine les blocs rangés : `dessins[i]` dessine le bloc i en coordonnées du dessin paysage, déplacé et réduit à sa
## place.
func dessiner_blocs(dessins: Array[Callable]) -> void:
	if not en_blocs():
		return
	var origines: Array = _rangement["origines"]
	var rects: Array = _rangement["rects"]
	for i in mini(dessins.size(), origines.size()):
		var origine: Rect2 = origines[i]
		var place: Rect2 = rects[i]
		commencer_bloc(origine.position, place.position, place.size.x / maxf(origine.size.x, 1.0))
		dessins[i].call()
	finir_bloc()


## Dessin d'un bloc : le point `origine` du dessin paysage vient en `destination` (px de référence), réduit de `facteur`.
func commencer_bloc(origine: Vector2, destination: Vector2, facteur := 1.0) -> void:
	_bloc_facteur = facteur
	_bloc_position = destination - origine * facteur
	draw_set_transform(_decalage + _bloc_position * _echelle, 0.0, Vector2.ONE * _echelle * facteur)


func finir_bloc() -> void:
	_bloc_position = Vector2.ZERO
	_bloc_facteur = 1.0
	draw_set_transform(_decalage, 0.0, Vector2(_echelle, _echelle))


## Rangement de blocs de tailles `tailles` (px de référence) de gauche à droite et de haut en bas dans `largeur`, chaque
## rangée centrée, `ecart` entre eux ; un bloc plus large que `largeur` est réduit à cette largeur. Rend
## {"rects": places des blocs, "taille": taille du rangement}.
static func ranger(tailles: Array[Vector2], largeur: float, ecart := ECART_BLOCS) -> Dictionary:
	var rects: Array[Rect2] = []
	var y := 0.0
	var i := 0
	while i < tailles.size():
		var rangee: Array[Vector2] = []
		var largeur_rangee := 0.0
		while i < tailles.size():
			var taille := tailles[i] * minf(1.0, largeur / maxf(tailles[i].x, 1.0))
			var ajout := taille.x + (0.0 if rangee.is_empty() else ecart)
			if not rangee.is_empty() and largeur_rangee + ajout > largeur + 0.5:
				break
			rangee.append(taille)
			largeur_rangee += ajout
			i += 1
		var x := (largeur - largeur_rangee) * 0.5
		var haut := 0.0
		for taille in rangee:
			rects.append(Rect2(Vector2(x, y), taille))
			x += taille.x + ecart
			haut = maxf(haut, taille.y)
		y += haut + ecart
	return {"rects": rects, "taille": Vector2(largeur, maxf(y - ecart, 0.0))}


## 0.15.2 (essais) : point de l'écran du panneau (px, comme un clic de souris) au centre de la cible dont l'action est
## la méthode `methode` de ce panneau, au dernier dessin ; (NAN, NAN) s'il n'y en a pas (bouton inactif, pas dessiné).
func point_cible(methode: String) -> Vector2:
	for c in _cibles:
		var action: Callable = c["action"]
		if action.get_object() == self and action.get_method() == methode:
			return (c["rect"] as Rect2).get_center() * _echelle + _decalage
	return Vector2(NAN, NAN)


## Rectangles des cibles (essais).
func cibles() -> Array[Rect2]:
	var rects: Array[Rect2] = []
	for c in _cibles:
		rects.append(c["rect"])
	return rects


# --- Aides de dessin --------------------------------------------------------------------------------------------

func police() -> Font:
	return get_theme_default_font()


func texte(ou: Vector2, chaine: String, taille: int, couleur: Color, fixe := false) -> void:
	draw_string(Habillage.police_chasse_fixe() if fixe else police(), ou, chaine, HORIZONTAL_ALIGNMENT_LEFT, -1,
			maxi(taille, taille_min), couleur)


func largeur(chaine: String, taille: int, fixe := false) -> float:
	var p := Habillage.police_chasse_fixe() if fixe else police()
	return p.get_string_size(chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, maxi(taille, taille_min)).x


## Texte centré sur `x` (ligne de base `y`).
func texte_centre(x: float, y: float, chaine: String, taille: int, couleur: Color, fixe := false) -> void:
	texte(Vector2(x - largeur(chaine, taille, fixe) * 0.5, y), chaine, taille, couleur, fixe)


## Texte aligné à droite sur `x`.
func texte_droite(x: float, y: float, chaine: String, taille: int, couleur: Color, fixe := false) -> void:
	texte(Vector2(x - largeur(chaine, taille, fixe), y), chaine, taille, couleur, fixe)


## Rectangle à coins arrondis, rempli et bordé.
func boite(rect: Rect2, fond: Color, bord: Color, epaisseur := 1.0, rayon := 6.0) -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = fond
	style.border_color = bord
	style.set_border_width_all(roundi(epaisseur))
	style.set_corner_radius_all(roundi(rayon))
	style.anti_aliasing = true
	draw_style_box(style, rect)


## Groupe titré (cadre de panneau, titre en petites capitales en haut à gauche).
func groupe(rect: Rect2, titre: String) -> void:
	boite(rect, palette.panneau, palette.bordure, 1.0, 8.0)
	if not titre.is_empty():
		texte(rect.position + Vector2(12.0, 20.0), titre, 12, palette.texte_attenue)


## Bouton dessiné : `etat` "" (repos), "choisi" (en service), "inactif" (sans effet), "alerte" ; action au clic.
func bouton(rect: Rect2, libelle: String, action: Callable, etat := "", taille := 14,
		relache := Callable()) -> void:
	var fond := palette.case
	var bord := palette.bordure
	var couleur := palette.texte_fort
	match etat:
		"choisi":
			fond = palette.poignee
			bord = palette.accent
		"inactif":
			couleur = palette.texte_attenue
		"alerte":
			fond = palette.alerte
			bord = palette.alerte
			couleur = Color.WHITE
		"tenu":
			fond = palette.accent
			bord = palette.accent
			couleur = palette.texte_sur_accent
	boite(rect, fond, bord, 2.0 if etat == "choisi" else 1.0, 6.0)
	var lignes := libelle.split("\n")
	var hauteur := lignes.size() * (taille + 3.0)
	for i in lignes.size():
		texte_centre(rect.get_center().x, rect.get_center().y - hauteur * 0.5 + (i + 1) * (taille + 3.0) - 4.0,
				lignes[i], taille, couleur)
	if etat != "inactif":
		cible(rect, action, relache)


## Bouton lumineux d'un pupitre (0.15.1, demande d'ETDEL : pas de mot d'état sur un bouton) : éclairé de sa couleur
## quand la fonction est en service (`allume`), sombre et non éclairé sinon, avec un filet discret de sa couleur pour
## l'identifier ; le libellé ne dit que la fonction. `attente` : ordre envoyé pas encore publié, bord qui clignote vite
## (signe non textuel, bref : l'état publié fait foi). Sans `actif`, l'état reste affiché mais l'appui est sans effet.
func bouton_lumineux(rect: Rect2, libelle: String, action: Callable, allume: bool, couleur: Color, attente := false,
		taille := 13, actif := true) -> void:
	if allume:
		boite(rect.grow(3.0), Color(couleur, 0.22), Color(couleur, 0.0), 0.0, 9.0)
		boite(rect, couleur, couleur.lightened(0.35), 1.0, 6.0)
	else:
		boite(rect, palette.case, palette.bordure, 1.0, 6.0)
		draw_rect(Rect2(rect.position.x + 6.0, rect.end.y - 6.0, rect.size.x - 12.0, 2.0), Color(couleur, 0.55))
	if attente and clignotement_rapide():
		boite(rect.grow(2.0), Color(0.0, 0.0, 0.0, 0.0), palette.accent, 3.0, 8.0)
	var encre := palette.texte if actif else palette.texte_attenue
	if allume:
		encre = Color("101418") if couleur.get_luminance() > 0.45 else Color.WHITE
	var lignes := libelle.split("\n")
	var hauteur := lignes.size() * (taille + 3.0)
	for i in lignes.size():
		texte_centre(rect.get_center().x, rect.get_center().y - hauteur * 0.5 + (i + 1) * (taille + 3.0) - 4.0,
				lignes[i], taille, encre)
	if actif:
		cible(rect, action)


## 0.16.0 : champ d'instrument (langage OpenBridge, « instrument field ») : cadre, titre court en haut à gauche, valeur
## en chasse fixe alignée à droite, unité en petit à sa droite.
func champ_instrument(rect: Rect2, titre: String, valeur: String, unite := "", couleur := Color(0, 0, 0, 0)) -> void:
	boite(rect, palette.case, palette.bordure, 1.0, 4.0)
	texte(rect.position + Vector2(8.0, 14.0), titre, 11, palette.texte_attenue)
	var largeur_unite := 0.0 if unite.is_empty() else largeur(unite, 12) + 6.0
	texte_droite(rect.end.x - 8.0 - largeur_unite, rect.end.y - 8.0, valeur, 20,
			palette.texte_fort if couleur.a == 0.0 else couleur, true)
	if not unite.is_empty():
		texte_droite(rect.end.x - 8.0, rect.end.y - 9.0, unite, 12, palette.texte_attenue)


## 0.16.0 (« on joue le vrai » : une mesure peut manquer) : taux de giration mesuré (rad/s) : « 12,5 °/min Td » ;
## NAN : « --- °/min ».
static func texte_giration(r: float) -> String:
	return "--- °/min" if is_nan(r) or is_inf(r) else UnitesTexte.texte_giration(r)


## Gîte mesurée (rad) : « 3,2° Td » ; NAN : « ---° ».
static func texte_gite(gite: float) -> String:
	return "---°" if is_nan(gite) or is_inf(gite) else UnitesTexte.texte_gite(gite)


## Phase du clignotement rapide d'un ordre en attente de publication (vrai : signe visible).
static func clignotement_rapide() -> bool:
	return fmod(Time.get_ticks_msec() / 1000.0, 2.0 * PERIODE_ATTENTE) < PERIODE_ATTENTE


## Voyant d'état ou d'alarme : éteint (gris), ou allumé dans sa couleur ; clignotant si `clignote`.
func voyant(rect: Rect2, libelle: String, allume: bool, couleur: Color, clignote := false) -> void:
	var visible_maintenant := not clignote or allumage_clignotant()
	if allume and visible_maintenant:
		boite(rect, couleur, couleur, 1.0, 4.0)
		texte_centre(rect.get_center().x, rect.get_center().y + 5.0, libelle, 13,
				Color.WHITE if couleur.get_luminance() < 0.6 else Color("101820"))
	else:
		boite(rect, palette.case, couleur if allume else palette.bordure, 1.0, 4.0)
		texte_centre(rect.get_center().x, rect.get_center().y + 5.0, libelle, 13,
				couleur if allume else palette.texte_attenue)


## Phase du clignotement des alarmes (vrai : allumé).
static func allumage_clignotant() -> bool:
	return fmod(Time.get_ticks_msec() / 1000.0, 2.0 * PERIODE_CLIGNOTEMENT) < PERIODE_CLIGNOTEMENT


## Face d'un cadran rond : disque, bord, et titre au-dessus.
func face_cadran(centre: Vector2, rayon: float, titre: String) -> void:
	draw_circle(centre, rayon + 4.0, palette.cadran_bord)
	draw_circle(centre, rayon + 2.0, palette.cadran)
	if not titre.is_empty():
		texte_centre(centre.x, centre.y - rayon - 12.0, titre, 12, palette.texte_attenue)


## Aiguille d'un cadran (angle de l'écran, rad).
func aiguille(centre: Vector2, angle: float, longueur: float, couleur: Color, epaisseur := 4.0) -> void:
	var direction := Vector2(cos(angle), sin(angle))
	draw_line(centre - direction * longueur * 0.12, centre + direction * longueur, couleur, epaisseur, true)
	draw_circle(centre, epaisseur * 1.6, couleur)


## Triangle de consigne posé sur le bord extérieur d'un cadran (angle de l'écran, rad).
func consigne(centre: Vector2, angle: float, rayon: float, couleur: Color) -> void:
	var direction := Vector2(cos(angle), sin(angle))
	var travers := Vector2(-direction.y, direction.x)
	var pointe := centre + direction * (rayon - 2.0)
	var base := centre + direction * (rayon + 11.0)
	var triangle := PackedVector2Array([pointe, base + travers * 7.0, base - travers * 7.0])
	draw_colored_polygon(triangle, couleur)
	triangle.append(triangle[0])
	draw_polyline(triangle, palette.cadran, 1.0, true)


## Graduations d'un arc de cadran : de `debut` à `fin` (angles de l'écran) pour les valeurs de `bas` à `haut`, une
## petite graduation tous les `pas_petit`, une grande et son étiquette tous les `pas_grand`.
func graduer(centre: Vector2, rayon: float, debut: float, fin: float, bas: float, haut: float, pas_petit: float,
		pas_grand: float, etiquette: Callable, couleur_secteur := Callable(), taille := 12) -> void:
	if haut <= bas or pas_petit <= 0.0:
		return
	var k := ceili(bas / pas_petit - 1e-9)
	while k * pas_petit <= haut + 1e-9:
		var valeur := k * pas_petit
		var angle := lerpf(debut, fin, (valeur - bas) / (haut - bas))
		var direction := Vector2(cos(angle), sin(angle))
		var grande := absf(fmod(absf(valeur) + 1e-6, pas_grand)) < 2e-6
		var couleur: Color = palette.texte if not couleur_secteur.is_valid() else couleur_secteur.call(valeur)
		draw_line(centre + direction * (rayon - (12.0 if grande else 6.0)), centre + direction * rayon, couleur,
				2.0 if grande else 1.0, true)
		if grande:
			var chaine: String = etiquette.call(valeur)
			var ancre := centre + direction * (rayon - 12.0 - taille)
			texte_centre(ancre.x, ancre.y + taille * 0.4, chaine, taille, palette.texte)
		k += 1
