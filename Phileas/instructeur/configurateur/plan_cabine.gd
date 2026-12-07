# ETDEL © 2026 — plan d'une cabine vu de dessus (configurateur du poste instructeur, J9b) : œil de l'officier, écrans
# à leur place, arc vu de l'œil de chaque écran de vue ; gestes à la souris
#
# Écran debout : un trait (son image vue par la tranche). Écran à plat sur le pupitre (0.18.0) : sa surface vue de
# dessus, rectangle teinté et cerné (largeur × profondeur de l'image) ; sa poignée part du bord éloigné de l'officier.
#
# Gestes : glisser un écran le déplace ; glisser sa poignée (rond derrière l'écran) ou la molette sur l'écran
# l'oriente (1° par cran, 5° avec Maj) ; glisser l'œil le déplace ; un clic sur un écran le choisit (place_cliquee :
# le configurateur fait clignoter son numéro sur le vrai écran) ; un écran de la liste des non attribués déposé sur le
# plan y est attribué (ecran_depose) ; un écran déplacé près d'un autre s'y joint par son coin (magnetisme) ; clic
# droit sur un écran : menu du configurateur (menu_demande). Pendant le geste, le plan redessine la copie de travail (aperçu de l'arc,
# calcul d'affichage) ; à la fin du geste (geste_termine), le configurateur envoie la disposition au serveur, dont le
# message cabines fait foi.
extends Control

const Habillage := preload("res://poste/habillage.gd")
const Modele := preload("res://instructeur/configurateur/modele_cabine.gd")

signal place_choisie(rang: int)
signal place_cliquee(rang: int)
signal geste_termine
signal ecran_depose(ident: String, position: Vector2)
## Clic droit sur l'écran `rang` (position à l'écran, pour le menu du configurateur).
signal menu_demande(rang: int, position_ecran: Vector2)

const ETENDUE_MIN := 1.0            # m : demi-largeur minimale montrée autour de l'œil (0,4 en arrière, 1 en avant)
const MARGE := 0.3                  # m autour des écrans
const PAS_GRILLE := 0.5             # m
const SEUIL_CLIC := 4.0             # px : en deçà, un appui-relâché est un clic
const PRISE_ECRAN := 9.0            # px : distance de prise d'un écran
const RAYON_POIGNEE := 7.0          # px
const DECALAGE_POIGNEE := 22.0      # px derrière l'écran
const RAYON_OEIL := 9.0             # px
const CRAN_MOLETTE := 1.0           # degrés par cran de molette (5 avec Maj)
const DELAI_MOLETTE := 0.5          # s sans cran avant d'envoyer l'orientation réglée à la molette
const EPAISSEUR_ECRAN := 5.0        # px
const EPAISSEUR_CONTOUR_PLAT := 2.0 # px : contour d'un écran à plat
const OPACITE_PLAT := 0.24          # teinte de la surface d'un écran à plat présent (0.10 absent ou libre)
const TAILLE_NUMERO := 20
const TAILLE_NOM := 13

const COULEUR_VUE := Habillage.ACCENT
const COULEUR_INSTRUMENTS := Habillage.SILLAGE
const COULEUR_ABSENT := Habillage.TEXTE_ATTENUE
const COULEUR_LIBRE := Habillage.BORDURE
const COULEUR_ARC := Color(0.29, 0.68, 0.89, 0.13)
const COULEUR_ARC_ABSENT := Color(0.48, 0.53, 0.59, 0.08)

## Copie de travail de la disposition (partagée avec le configurateur) et écrans annoncés (ident → écran du message
## cabines).
var disposition: Dictionary = {}
var ecrans: Dictionary = {}
var choisi := -1
## Disposition figée (monde chargé) : un clic choisit encore un écran, rien ne se déplace ni ne s'oriente.
var figee := false
## Écart (m) sous lequel un coin de l'écran déplacé rejoint celui d'un autre écran ; 0 : sans magnétisme.
var magnetisme := 0.0

var _echelle := 200.0               # px par m
var _centre_m := Vector2.ZERO       # point du plan au centre du contrôle
var _geste := ""                    # "", "deplacer", "orienter", "oeil"
var _rang_geste := -1
var _depart_px := Vector2.ZERO
var _depart_m := Vector2.ZERO
var _origine_m := Vector2.ZERO      # position de l'objet saisi au départ
var _bouge := false
var _molette := 0.0                 # s restant avant l'envoi après la molette


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	resized.connect(_cadrer)


func _process(delta: float) -> void:
	if _molette > 0.0:
		_molette -= delta
		if _molette <= 0.0:
			geste_termine.emit()


## Vrai pendant un glisser ou juste après la molette (une disposition reçue du serveur attend la fin du geste).
func geste_en_cours() -> bool:
	return not _geste.is_empty() or _molette > 0.0


## Nouvelle disposition (ou écrans) à montrer.
func montrer(nouvelle: Dictionary, ecrans_annonces: Dictionary, rang_choisi: int) -> void:
	disposition = nouvelle
	ecrans = ecrans_annonces
	choisi = rang_choisi
	_cadrer()
	queue_redraw()


# --- Repère ------------------------------------------------------------------------------------------------

## Échelle et centre pour voir l'œil et tous les écrans (pas pendant un geste : le plan ne bouge pas sous la souris).
func _cadrer() -> void:
	if not _geste.is_empty() or disposition.is_empty() or size.x < 10.0 or size.y < 10.0:
		return
	var oeil := Modele.position_oeil(disposition)
	var boite := Rect2(oeil + Vector2(-ETENDUE_MIN, -0.4 * ETENDUE_MIN), Vector2(2.0, 1.4) * ETENDUE_MIN)
	for place: Dictionary in disposition.get("places", []):
		for coin in Modele.contour(place):
			boite = boite.expand(coin)
	boite = boite.grow(MARGE)
	_echelle = minf(size.x / boite.size.x, size.y / boite.size.y)
	_centre_m = boite.get_center()


func vers_px(m: Vector2) -> Vector2:
	return size * 0.5 + Vector2(m.x - _centre_m.x, -(m.y - _centre_m.y)) * _echelle


func vers_m(px: Vector2) -> Vector2:
	var d := (px - size * 0.5) / _echelle
	return _centre_m + Vector2(d.x, -d.y)


func _poignee_px(place: Dictionary) -> Vector2:
	var n := Modele.normale(float(place.get("orientation", 0.0)))
	var depart := 0.5 * float(place["hauteur"]) * _echelle if Modele.est_plat(place) else 0.0
	return vers_px(Modele.centre(place)) + Vector2(n.x, -n.y) * (depart + DECALAGE_POIGNEE)


## Rang de l'écran sous le point (px), −1 sinon.
func place_au_point(px: Vector2) -> int:
	var places: Array = disposition.get("places", [])
	var meilleur := -1
	var ecart := PRISE_ECRAN
	for rang in places.size():
		var d := _distance_px(places[rang], px)
		if d <= ecart:
			meilleur = rang
			ecart = d
	return meilleur


## Distance (px) du point à l'image d'une place : à son trait (debout), 0 dans sa surface (à plat).
func _distance_px(place: Dictionary, px: Vector2) -> float:
	var coins := PackedVector2Array()
	for coin in Modele.contour(place):
		coins.append(vers_px(coin))
	if coins.size() > 2 and Geometry2D.is_point_in_polygon(px, coins):
		return 0.0
	var d := INF
	var cotes := 1 if coins.size() == 2 else coins.size()
	for i in cotes:
		d = minf(d, px.distance_to(Geometry2D.get_closest_point_to_segment(px, coins[i], coins[(i + 1) % coins.size()])))
	return d


func _poignee_au_point(px: Vector2) -> int:
	var places: Array = disposition.get("places", [])
	for rang in places.size():
		if px.distance_to(_poignee_px(places[rang])) <= RAYON_POIGNEE + 3.0:
			return rang
	return -1


# --- Gestes ------------------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if disposition.is_empty():
		return
	if event is InputEventMouseButton:
		var bouton := event as InputEventMouseButton
		if bouton.button_index == MOUSE_BUTTON_RIGHT and bouton.pressed and _geste.is_empty():
			var rang := place_au_point(bouton.position)
			if rang >= 0:
				menu_demande.emit(rang, get_screen_transform() * bouton.position)
				accept_event()
		elif bouton.button_index == MOUSE_BUTTON_LEFT:
			if bouton.pressed:
				_commencer(bouton.position)
			else:
				_terminer()
			accept_event()
		elif not figee and bouton.pressed and bouton.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var rang := place_au_point(bouton.position)
			if rang < 0:
				rang = _poignee_au_point(bouton.position)
			if rang >= 0:
				var cran := deg_to_rad(CRAN_MOLETTE * (5.0 if bouton.shift_pressed else 1.0))
				orienter(rang, float(disposition["places"][rang].get("orientation", 0.0))
						+ (cran if bouton.button_index == MOUSE_BUTTON_WHEEL_UP else -cran))
				_molette = DELAI_MOLETTE
				if rang != choisi:
					choisi = rang
					place_choisie.emit(rang)
				accept_event()
	elif event is InputEventMouseMotion and not _geste.is_empty():
		_suivre((event as InputEventMouseMotion).position)
		accept_event()


func _commencer(px: Vector2) -> void:
	_depart_px = px
	_depart_m = vers_m(px)
	_bouge = false
	_rang_geste = _poignee_au_point(px)
	if _rang_geste >= 0:
		_geste = "orienter"
	else:
		_rang_geste = place_au_point(px)
		if _rang_geste >= 0:
			_geste = "deplacer"
			_origine_m = Modele.centre(disposition["places"][_rang_geste])
		elif px.distance_to(vers_px(Modele.position_oeil(disposition))) <= RAYON_OEIL + 4.0:
			_geste = "oeil"
			_origine_m = Modele.position_oeil(disposition)
		else:
			_geste = ""
	if _rang_geste >= 0 and _rang_geste != choisi:
		choisi = _rang_geste
		place_choisie.emit(_rang_geste)
		queue_redraw()


func _suivre(px: Vector2) -> void:
	if figee or (not _bouge and px.distance_to(_depart_px) < SEUIL_CLIC):
		return
	_bouge = true
	var m := vers_m(px)
	match _geste:
		"deplacer":
			var place: Dictionary = disposition["places"][_rang_geste]
			var c := _origine_m + (m - _depart_m)
			place["x"] = c.x
			place["y"] = c.y
			var aimant := _aimant(_rang_geste)
			place["x"] += aimant.x
			place["y"] += aimant.y
		"orienter":
			var c := Modele.centre(disposition["places"][_rang_geste])
			var d := m - c
			if d.length() > 1e-6:
				orienter(_rang_geste, atan2(d.x, d.y))
		"oeil":
			var o := _origine_m + (m - _depart_m)
			disposition["oeil"]["x"] = o.x
			disposition["oeil"]["y"] = o.y
	queue_redraw()


func _terminer() -> void:
	var geste := _geste
	var rang := _rang_geste
	_geste = ""
	_rang_geste = -1
	if geste.is_empty():
		return
	if _bouge:
		_cadrer()
		queue_redraw()
		geste_termine.emit()
	elif rang >= 0:
		place_cliquee.emit(rang)


## Déplacement (m) qui joint le coin le plus proche de la place `rang` à celui d'un autre écran, dans `magnetisme`.
func _aimant(rang: int) -> Vector2:
	var places: Array = disposition.get("places", [])
	var meilleur := Vector2.ZERO
	var ecart := magnetisme
	for autre in places.size():
		if autre == rang:
			continue
		for a in Modele.contour(places[autre]):
			for m in Modele.contour(places[rang]):
				if a.distance_to(m) < ecart:
					ecart = a.distance_to(m)
					meilleur = a - m
	return meilleur


## Oriente la place `rang` (rad, ramené dans ]−π, π]).
func orienter(rang: int, orientation: float) -> void:
	disposition["places"][rang]["orientation"] = atan2(sin(orientation), cos(orientation))
	queue_redraw()


func _can_drop_data(_position: Vector2, donnees: Variant) -> bool:
	return donnees is Dictionary and (donnees as Dictionary).has("ident_ecran") and not disposition.is_empty()


func _drop_data(position: Vector2, donnees: Variant) -> void:
	ecran_depose.emit(str((donnees as Dictionary)["ident_ecran"]), vers_m(position))


# --- Dessin ------------------------------------------------------------------------------------------------

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Habillage.EAU)
	if disposition.is_empty():
		return
	_dessiner_grille()
	var oeil := Modele.position_oeil(disposition)
	var places: Array = disposition.get("places", [])
	# Arcs vus de l'œil d'abord (sous les écrans).
	for place: Dictionary in places:
		if Modele.est_vue(str(place.get("roles", ""))) and Modele.distance_oeil(place, oeil) >= Modele.DISTANCE_MIN:
			var b := Modele.bords(place)
			var present := _present(place)
			draw_colored_polygon(PackedVector2Array([vers_px(oeil), vers_px(b[0]), vers_px(b[1])]),
					COULEUR_ARC if present else COULEUR_ARC_ABSENT)
			var couleur := (COULEUR_VUE if present else COULEUR_ABSENT)
			couleur.a = 0.45
			draw_line(vers_px(oeil), vers_px(b[0]), couleur, 1.0, true)
			draw_line(vers_px(oeil), vers_px(b[1]), couleur, 1.0, true)
			var g := b[0] - oeil
			var d := b[1] - oeil
			var debut := atan2(-g.y, g.x)
			var fin := atan2(-d.y, d.x)
			if fin - debut > PI:                 # arc le plus court entre les deux bords
				fin -= TAU
			elif debut - fin > PI:
				fin += TAU
			var rayon := 0.22 * _echelle
			draw_arc(vers_px(oeil), rayon, debut, fin, 24, couleur, 2.0, true)
	for rang in places.size():
		_dessiner_place(places[rang], rang)
	_dessiner_oeil(oeil)


func _dessiner_grille() -> void:
	var haut_gauche := vers_m(Vector2.ZERO)
	var bas_droit := vers_m(size)
	var x := ceilf(haut_gauche.x / PAS_GRILLE) * PAS_GRILLE
	while x <= bas_droit.x:
		draw_line(vers_px(Vector2(x, haut_gauche.y)), vers_px(Vector2(x, bas_droit.y)), Habillage.QUADRILLAGE, 1.0)
		x += PAS_GRILLE
	var y := ceilf(bas_droit.y / PAS_GRILLE) * PAS_GRILLE
	while y <= haut_gauche.y:
		draw_line(vers_px(Vector2(haut_gauche.x, y)), vers_px(Vector2(bas_droit.x, y)), Habillage.QUADRILLAGE, 1.0)
		y += PAS_GRILLE
	# Échelle (1 m) et avant, en bas à gauche et en haut au centre.
	var police := get_theme_default_font()
	var depart := Vector2(14.0, size.y - 14.0)
	draw_line(depart, depart + Vector2(_echelle, 0.0), Habillage.TEXTE_CARTE, 2.0)
	for bout: Vector2 in [depart, depart + Vector2(_echelle, 0.0)]:
		draw_line(bout + Vector2(0.0, -4.0), bout + Vector2(0.0, 4.0), Habillage.TEXTE_CARTE, 2.0)
	draw_string(police, depart + Vector2(4.0, -6.0), "1 m", HORIZONTAL_ALIGNMENT_LEFT, -1.0, TAILLE_NOM,
			Habillage.TEXTE_CARTE)
	var avant := Vector2(size.x * 0.5, 8.0)
	draw_colored_polygon(PackedVector2Array([avant, avant + Vector2(-7.0, 12.0), avant + Vector2(7.0, 12.0)]),
			Habillage.TEXTE_CARTE)
	draw_string(police, avant + Vector2(12.0, 12.0), "AVANT", HORIZONTAL_ALIGNMENT_LEFT, -1.0, TAILLE_NOM,
			Habillage.TEXTE_CARTE)


func _present(place: Dictionary) -> bool:
	var ident := str(place.get("ident", ""))
	return not ident.is_empty() and bool((ecrans.get(ident, {}) as Dictionary).get("present", false))


func _dessiner_place(place: Dictionary, rang: int) -> void:
	var ident := str(place.get("ident", ""))
	var vue := Modele.est_vue(str(place.get("roles", "")))
	var present := _present(place)
	var couleur: Color = (COULEUR_VUE if vue else COULEUR_INSTRUMENTS) if present else \
			(COULEUR_LIBRE if ident.is_empty() else COULEUR_ABSENT)
	var plat := Modele.est_plat(place)
	if plat:
		_dessiner_surface(place, couleur, present, ident.is_empty(), rang == choisi)
	else:
		var b := Modele.bords(place)
		var a := vers_px(b[0])
		var z := vers_px(b[1])
		if rang == choisi:
			draw_line(a, z, Habillage.TEXTE_FORT, EPAISSEUR_ECRAN + 5.0, true)
		if ident.is_empty():
			draw_dashed_line(a, z, couleur, EPAISSEUR_ECRAN, 6.0, true, true)
		else:
			draw_line(a, z, couleur, EPAISSEUR_ECRAN, true)
	# Dos de l'écran (bord éloigné d'un écran à plat) et poignée d'orientation.
	var c := vers_px(Modele.centre(place))
	var poignee := _poignee_px(place)
	var dos := c.lerp(poignee, 0.5 * float(place["hauteur"]) * _echelle / (0.5 * float(place["hauteur"]) * _echelle
			+ DECALAGE_POIGNEE)) if plat else c
	draw_line(dos, poignee, couleur, 1.5, true)
	draw_circle(poignee, RAYON_POIGNEE, Habillage.FOND)
	draw_arc(poignee, RAYON_POIGNEE, 0.0, TAU, 20, couleur, 1.5, true)
	# Grand numéro et nom : derrière un écran de vue (au-delà de sa poignée), du côté de l'œil pour un écran
	# d'instruments (souvent sous une vue).
	var police := get_theme_default_font()
	var n := Modele.normale(float(place.get("orientation", 0.0)))
	var numero := "%d" % int((ecrans.get(ident, {}) as Dictionary).get("numero", 0)) if ecrans.has(ident) else "—"
	var nom := str(place.get("nom", ""))
	if not ident.is_empty() and not present:
		nom += " · absent"
	elif ident.is_empty():
		nom += " · libre"
	var largeur_numero := police.get_string_size(numero, HORIZONTAL_ALIGNMENT_LEFT, -1.0, TAILLE_NUMERO).x
	var largeur_nom := police.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1.0, TAILLE_NOM).x
	var boite := Vector2(maxf(largeur_numero, largeur_nom) + 8.0, TAILLE_NUMERO + TAILLE_NOM + 8.0)
	var sens := Vector2(n.x, -n.y) * (1.0 if vue else -1.0)
	var ecart := (DECALAGE_POIGNEE + RAYON_POIGNEE + 3.0) if vue else 8.0
	if plat:
		ecart += 0.5 * float(place["hauteur"]) * _echelle         # au-delà du bord proche de l'officier
	var milieu := c + sens * (ecart + absf(sens.x) * boite.x * 0.5 + absf(sens.y) * boite.y * 0.5)
	draw_rect(Rect2(milieu - boite * 0.5, boite), Habillage.FOND_ETIQUETTE)
	var couleur_texte := Habillage.TEXTE_FORT if present else Habillage.TEXTE_ATTENUE
	var ligne := milieu.y - boite.y * 0.5 + TAILLE_NUMERO
	draw_string(police, Vector2(milieu.x - largeur_numero * 0.5, ligne), numero, HORIZONTAL_ALIGNMENT_LEFT, -1.0,
			TAILLE_NUMERO, couleur if present else couleur_texte)
	draw_string(police, Vector2(milieu.x - largeur_nom * 0.5, ligne + TAILLE_NOM + 3.0), nom, HORIZONTAL_ALIGNMENT_LEFT,
			-1.0, TAILLE_NOM, couleur_texte)


## Écran à plat : sa surface vue de dessus (teinte légère, contour ; tirets pour une place libre ; liseré clair
## autour de la place choisie).
func _dessiner_surface(place: Dictionary, couleur: Color, present: bool, libre: bool, choisie: bool) -> void:
	var coins := PackedVector2Array()
	for coin in Modele.contour(place):
		coins.append(vers_px(coin))
	var ferme := coins.duplicate()
	ferme.append(coins[0])
	if choisie:
		draw_polyline(ferme, Habillage.TEXTE_FORT, EPAISSEUR_CONTOUR_PLAT + 4.0, true)
	var teinte := couleur
	teinte.a = OPACITE_PLAT if present else 0.10
	draw_colored_polygon(coins, teinte)
	if libre:
		for i in coins.size():
			draw_dashed_line(coins[i], coins[(i + 1) % coins.size()], couleur, EPAISSEUR_CONTOUR_PLAT, 6.0, true, true)
	else:
		draw_polyline(ferme, couleur, EPAISSEUR_CONTOUR_PLAT, true)


func _dessiner_oeil(oeil: Vector2) -> void:
	var c := vers_px(oeil)
	draw_circle(c, RAYON_OEIL, Habillage.FOND)
	draw_arc(c, RAYON_OEIL, 0.0, TAU, 24, Habillage.TEXTE_FORT, 2.0, true)
	draw_circle(c, 3.0, Habillage.TEXTE_FORT)
	draw_string(get_theme_default_font(), c + Vector2(-14.0, RAYON_OEIL + 15.0), "ŒIL", HORIZONTAL_ALIGNMENT_LEFT,
			-1.0, TAILLE_NOM, Habillage.TEXTE)
