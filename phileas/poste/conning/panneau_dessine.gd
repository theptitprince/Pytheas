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
extends Control

const Palette := preload("res://poste/conning/palette.gd")
const Habillage := preload("res://poste/habillage.gd")
const UnitesTexte := preload("res://socle/unites.gd")

const REDESSINS_PAR_SECONDE := 15.0
const PERIODE_CLIGNOTEMENT := 0.5          # s, alarmes
const PERIODE_ATTENTE := 0.1               # s, clignotement rapide d'un ordre envoyé pas encore publié
const HAUT_BOUTON := 40.0                  # px à l'échelle 1 : cible tactile

## Couleurs (posées par le conning ; thème sombre).
var palette := Palette.new()
## Taille de référence du dessin (px), posée par l'onglet selon sa disposition.
var reference := Vector2(800.0, 500.0)
## Échelle maximale (le conning agrandi au-delà devient flou et démesuré).
var echelle_max := 2.0
## 0.16.0 : taille de police au moins (px de référence) ; 0 : tailles demandées.
var taille_min := 0

var _cibles: Array[Dictionary] = []        # {"rect", "action", "relache"} en coordonnées de référence
var _relache_en_attente := Callable()
var _echelle := 1.0
var _decalage := Vector2.ZERO
var _attente := 0.0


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
	_echelle = clampf(minf(size.x / reference.x, size.y / reference.y), 0.25, echelle_max)
	_decalage = ((size - reference * _echelle) * 0.5).floor()


## Échelle appliquée (essais, placement d'enfants comme le pupitre).
func echelle() -> float:
	return _echelle


func decalage() -> Vector2:
	return _decalage


func _draw() -> void:
	calculer_reference()
	ajuster()
	_cibles.clear()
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


## Zone cliquable (coordonnées de référence) ; `relache` : action au relâchement (bouton tenu).
func cible(rect: Rect2, action: Callable, relache := Callable()) -> void:
	_cibles.append({"rect": rect, "action": action, "relache": relache})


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
