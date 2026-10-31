# ETDEL © 2026 — commandes de la cabine dans le langage d'OpenBridge : leviers, barre, propulseurs, boutons, manomètre
#
# J9b (0.17.0, demande d'ETDEL : « redessiner les commandes comme les instruments l'ont été en J9a »). Langage visuel
# repris d'OpenBridge Design System, OpenBridge Web Components v1.0.1 (licence Apache-2.0, Ocean Industries Concept Lab,
# AHO ; OpenBridge Components AS ; https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents), seule
# version de référence (voir style_openbridge.gd). Rien n'est copié ni téléchargé : seuls l'esprit et les formes des
# composants de commande sont redessinés ici en `draw_*` Godot :
#   - levier de transmetteur ou de pas (d'après obc-thruster / propeller, vertical) : piste étroite enfoncée, graduations
#     de part et d'autre, trait du zéro (Stop), valeur réelle en remplissage depuis le zéro, consigne (ordre voulu) en
#     poignée claire avec son repère triangulaire ; même dessin couché pour les propulseurs d'étrave (tunnel thruster) ;
#   - barre et safrans (d'après obc-rudder) : arc ouvert vers le haut sous le pivot (vue de dessus, l'arrière en bas :
#     safran à tribord, pelle vers la droite), piste épaisse, filets rouge bâbord et vert tribord, barre réelle en
#     remplissage depuis le zéro et pelle du safran, consigne en triangle sur le bord extérieur ;
#   - boutons (d'après obc-button et obc-toggle-button-group) : bouton ordinaire à coins arrondis, groupe de segments
#     (mode de la machine), bouton lumineux de commande selon la règle du synoptique de la 0.15.1 (éclairé en service,
#     sombre coupé avec un filet de sa couleur, ordre en attente : bord qui clignote ; aucun mot d'état) ;
#   - manomètre (d'après les instruments radiaux) : piste de 270° à zones (rouge, orange), aiguille, valeur ; voyant rond.
# ESTIME (méthode) : couleurs reconstituées d'après le thème « night » d'OpenBridge tel qu'on le connaît (piste
# d'instrument, consigne, élément choisi), sans relevé dans les fichiers de la v1.0.1, assorties à la palette de
# style_openbridge.gd ; il ne s'agit que de dessin (règle 9 sans objet : aucune grandeur physique ici).
#
# Les fonctions dessinent dans le repère courant du contrôle `ci` (pupitre mis à l'échelle par `scale`, onglet du
# conning sous sa transformation) ; le texte est dessiné à la taille demandée (px du repère courant).
extends RefCounted

const Style := preload("res://poste/instruments/style_openbridge.gd")

# --- Couleurs des commandes (palette nuit, ESTIME : voir l'en-tête) -----------------------------------------------
const PISTE := Color("101215")             # piste d'un levier ou de la barre (enfoncée)
const PISTE_BORD := Color("3a3f45")        # bord de la piste (cadre d'instrument)
const REEL := Color("2f6aa0")              # valeur réelle : remplissage depuis le zéro
const REEL_BOUT := Color("6fa3d4")         # bout du remplissage
const CONSIGNE := Color("9cc7ee")          # consigne (ordre voulu) : poignée, repère
const POIGNEE := Color("1f3347")           # corps de la poignée
const BOUTON := Color("1f2327")            # bouton au repos
const BOUTON_BORD := Color("373d43")
const CHOISI := Color("1c3a58")            # élément choisi d'un groupe, saisie en cours
const CHOISI_BORD := Color("4f8fcc")
const ENCRE := Color("c3c9ce")             # texte d'un bouton
const ENCRE_ALLUMEE := Color("e6ebef")     # texte d'un bouton éclairé
const ENCRE_INACTIVE := Color("4e555c")
const RAYON := 6.0                         # coins des boutons (px du repère)


# --- Formes et texte -----------------------------------------------------------------------------------------------

static func boite(ci: CanvasItem, rect: Rect2, fond: Color, bord: Color, epaisseur := 1.0, rayon := RAYON) -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = fond
	style.border_color = bord
	style.set_border_width_all(maxi(roundi(epaisseur), 0))
	style.set_corner_radius_all(roundi(rayon))
	style.anti_aliasing = true
	ci.draw_style_box(style, rect)


## Texte centré sur `centre` (horizontalement et verticalement).
static func texte_centre(ci: CanvasItem, police: Font, centre: Vector2, chaine: String, taille: int,
		couleur: Color) -> void:
	if chaine.is_empty():
		return
	var l := police.get_string_size(chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	var y := centre.y + (police.get_ascent(taille) - police.get_descent(taille)) * 0.5
	ci.draw_string(police, Vector2(centre.x - l * 0.5, y), chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, couleur)


## Taille de police (au plus `taille`) qui fait tenir `chaine` dans `largeur_max`.
static func taille_ajustee(police: Font, chaine: String, taille: int, largeur_max: float) -> int:
	var l := police.get_string_size(chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	if l <= largeur_max or l <= 0.0:
		return taille
	return maxi(floori(taille * largeur_max / l), 8)


## Triangle plein : pointe, direction de la pointe (vers elle), largeur de la base, hauteur.
static func triangle(ci: CanvasItem, pointe: Vector2, direction: Vector2, l: float, h: float, couleur: Color,
		bord := Color(0, 0, 0, 0)) -> void:
	var d := direction.normalized()
	var t := Vector2(-d.y, d.x)
	var base := pointe - d * h
	var points := PackedVector2Array([pointe, base + t * l * 0.5, base - t * l * 0.5])
	ci.draw_colored_polygon(points, couleur)
	if bord.a > 0.0:
		points.append(points[0])
		ci.draw_polyline(points, bord, 1.0, true)


# --- Boutons -------------------------------------------------------------------------------------------------------

## Bouton ordinaire (obc-button) : `etat` "" (repos), "choisi" (élément choisi, saisie), "alerte" (alarme à acquitter) ;
## `actif` faux : terne (sans effet, la cible n'est pas posée par l'appelant).
static func bouton(ci: CanvasItem, police: Font, rect: Rect2, libelle: String, taille: int, actif := true,
		etat := "") -> void:
	var fond := BOUTON
	var bord := BOUTON_BORD
	var epaisseur := 1.0
	if not actif:
		fond = Style.SECTION
		bord = Style.BORDURE
	elif etat == "choisi":
		fond = CHOISI
		bord = CHOISI_BORD
		epaisseur = 1.5
	elif etat == "alerte":
		fond = Style.ALARME
		bord = Style.ALARME.lightened(0.3)
	boite(ci, rect, fond, bord, epaisseur)
	if actif and etat == "":
		# Relief discret du bouton « raised » : filet clair en haut.
		ci.draw_line(Vector2(rect.position.x + RAYON, rect.position.y + 1.5), Vector2(rect.end.x - RAYON,
				rect.position.y + 1.5), Color(1.0, 1.0, 1.0, 0.05), 1.0)
	_libelle(ci, police, rect, libelle, taille, encre_bouton(actif, etat))


## Couleur du libellé d'un bouton ordinaire (pour l'écrire soi-même, `libelle` vide passé à bouton).
static func encre_bouton(actif: bool, etat := "") -> Color:
	if not actif:
		return ENCRE_INACTIVE
	return ENCRE_ALLUMEE if etat == "choisi" or etat == "alerte" else ENCRE


## Bouton lumineux de commande (synoptique, 0.15.1) : éclairé de `couleur` quand la fonction est en service (`allume`),
## sombre sinon avec un filet de sa couleur ; ordre envoyé pas encore publié (`attente`) : bord qui clignote
## (`clignote` : phase visible). Aucun mot d'état : le libellé ne dit que la fonction. `actif` faux : sans effet.
static func bouton_lumineux(ci: CanvasItem, police: Font, rect: Rect2, libelle: String, taille: int, allume: bool,
		couleur: Color, attente := false, clignote := false, actif := true) -> void:
	if allume:
		boite(ci, rect.grow(3.0), Color(couleur, 0.2), Color(couleur, 0.0), 0.0, RAYON + 3.0)
		boite(ci, rect, couleur.darkened(0.3), couleur.lightened(0.15), 1.5)
	else:
		boite(ci, rect, Style.SECTION if not actif else BOUTON, Style.BORDURE if not actif else BOUTON_BORD, 1.0)
		ci.draw_rect(Rect2(rect.position.x + 8.0, rect.end.y - 5.0, maxf(rect.size.x - 16.0, 2.0), 2.0),
				Color(couleur, 0.5 if actif else 0.2))
	if attente and clignote:
		boite(ci, rect.grow(2.0), Color(0, 0, 0, 0), CONSIGNE, 3.0, RAYON + 2.0)
	_libelle(ci, police, rect, libelle, taille, encre_lumineux(allume, actif))


## Couleur du libellé d'un bouton lumineux (pour l'écrire soi-même, `libelle` vide passé à bouton_lumineux).
static func encre_lumineux(allume: bool, actif: bool) -> Color:
	return ENCRE_ALLUMEE if allume else (ENCRE if actif else ENCRE_INACTIVE)


## Groupe de segments (obc-toggle-button-group) : un segment par libellé dans `rect`, le segment `allume` éclairé (état
## publié), `attente` (indice voulu pas encore publié, −1 : aucun) au bord qui clignote. Rend les rectangles des segments.
static func segments(ci: CanvasItem, police: Font, rect: Rect2, libelles: Array, allume: int, taille: int,
		attente := -1, clignote := false, actif := true) -> Array[Rect2]:
	var rects: Array[Rect2] = []
	var n := maxi(libelles.size(), 1)
	boite(ci, rect, Style.SECTION, Style.BORDURE if not actif else BOUTON_BORD, 1.0)
	var l := (rect.size.x - 4.0) / n
	for i in libelles.size():
		var r := Rect2(rect.position.x + 2.0 + i * l, rect.position.y + 2.0, l, rect.size.y - 4.0)
		rects.append(r)
		if i == allume:
			boite(ci, r.grow(-1.0), CHOISI if actif else Style.SECTION.lightened(0.04), CHOISI_BORD if actif
					else Style.BORDURE, 1.5, RAYON - 1.0)
		elif i > 0 and i - 1 != allume:
			ci.draw_line(Vector2(r.position.x, r.position.y + 8.0), Vector2(r.position.x, r.end.y - 8.0), BOUTON_BORD,
					1.0)
		if i == attente and clignote:
			boite(ci, r.grow(1.0), Color(0, 0, 0, 0), CONSIGNE, 2.5, RAYON)
		var encre := ENCRE_INACTIVE if not actif else (ENCRE_ALLUMEE if i == allume else ENCRE)
		var chaine := str(libelles[i])
		_libelle(ci, police, r, chaine, taille_ajustee(police, chaine, taille, r.size.x - 8.0), encre)
	return rects


static func _libelle(ci: CanvasItem, police: Font, rect: Rect2, libelle: String, taille: int, encre: Color) -> void:
	var lignes := libelle.split("\n")
	var hauteur := lignes.size() * (taille + 3.0)
	for i in lignes.size():
		var t := taille_ajustee(police, lignes[i], taille, rect.size.x - 10.0)
		texte_centre(ci, police, Vector2(rect.get_center().x, rect.get_center().y - hauteur * 0.5
				+ (i + 0.5) * (taille + 3.0)), lignes[i], t, encre)


## Voyant rond (indicateur) : éclairé de `couleur`, sombre sinon.
static func voyant(ci: CanvasItem, centre: Vector2, rayon: float, allume: bool, couleur: Color) -> void:
	if allume:
		ci.draw_circle(centre, rayon + 3.0, Color(couleur, 0.2))
		ci.draw_circle(centre, rayon, couleur)
		ci.draw_circle(centre - Vector2(rayon, rayon) * 0.3, rayon * 0.35, Color(1.0, 1.0, 1.0, 0.25))
	else:
		ci.draw_circle(centre, rayon, Style.SECTION)
		ci.draw_arc(centre, rayon, 0.0, TAU, 24, Color(couleur, 0.45), 1.0, true)


# --- Leviers (obc-thruster, propeller) -----------------------------------------------------------------------------

## Levier vertical : piste `piste` (étroite), graduations `graduations` ([[y, rang], …] ; rang 2 : zéro, 1 : grande,
## 0 : petite), réel en remplissage de `y_zero` à `y_reel` (NAN : rien), consigne en poignée à `y_voulu` (NAN : aucune) ;
## `vif` faux (commande sans effet, sans puissance) : couleurs éteintes.
static func levier_vertical(ci: CanvasItem, piste: Rect2, graduations: Array, y_zero: float, y_reel: float,
		y_voulu: float, vif := true) -> void:
	var cx := piste.get_center().x
	for g: Array in graduations:
		var y := float(g[0])
		var rang := int(g[1])
		var l := 12.0 if rang >= 1 else 6.0
		var couleur := Style.TEXTE if rang >= 1 else Style.GRADUATION
		if rang == 2:
			l = 15.0
			couleur = Style.TEXTE_FORT
		ci.draw_line(Vector2(piste.position.x - 3.0 - l, y), Vector2(piste.position.x - 3.0, y), couleur, 1.5 if rang
				>= 1 else 1.0, true)
		ci.draw_line(Vector2(piste.end.x + 3.0, y), Vector2(piste.end.x + 3.0 + l, y), couleur, 1.5 if rang >= 1
				else 1.0, true)
	boite(ci, piste, PISTE, PISTE_BORD, 1.0, minf(piste.size.x * 0.5, 5.0))
	if not is_nan(y_reel):
		var y := clampf(y_reel, piste.position.y + 2.0, piste.end.y - 2.0)
		var haut := minf(y, y_zero)
		var h := absf(y - y_zero)
		if h > 0.5:
			ci.draw_rect(Rect2(piste.position.x + 3.0, haut, piste.size.x - 6.0, h), REEL if vif else Style.BORDURE)
		ci.draw_line(Vector2(piste.position.x + 2.0, y), Vector2(piste.end.x - 2.0, y), REEL_BOUT if vif
				else Style.GRADUATION, 2.0)
	ci.draw_line(Vector2(piste.position.x + 1.0, y_zero), Vector2(piste.end.x - 1.0, y_zero), Style.TEXTE, 1.0)
	if not is_nan(y_voulu):
		var poignee := Rect2(cx - piste.size.x * 0.5 - 14.0, y_voulu - 8.0, piste.size.x + 28.0, 16.0)
		boite(ci, poignee.grow(2.0), Color(0, 0, 0, 0.45), Color(0, 0, 0, 0), 0.0, 6.0)
		boite(ci, poignee, POIGNEE if vif else Style.SECTION, CONSIGNE if vif else Style.GRADUATION, 2.0, 5.0)
		ci.draw_line(Vector2(poignee.position.x + 6.0, y_voulu), Vector2(poignee.end.x - 6.0, y_voulu), CONSIGNE if vif
				else Style.GRADUATION, 2.0)
		triangle(ci, Vector2(poignee.end.x + 1.0, y_voulu), Vector2.LEFT, 12.0, 9.0, CONSIGNE if vif
				else Style.GRADUATION)


## Levier horizontal (propulseurs d'étrave, tunnel thruster) : comme levier_vertical, couché (zéro au milieu,
## tribord à droite), graduations [[x, rang], …] au-dessus de la piste, poignée sans repère triangulaire (place des
## chiffres dessous).
static func levier_horizontal(ci: CanvasItem, piste: Rect2, graduations: Array, x_zero: float, x_reel: float,
		x_voulu: float, vif := true) -> void:
	var cy := piste.get_center().y
	for g: Array in graduations:
		var x := float(g[0])
		var rang := int(g[1])
		var l := 10.0 if rang >= 1 else 5.0
		var couleur := Style.TEXTE if rang >= 1 else Style.GRADUATION
		if rang == 2:
			l = 13.0
			couleur = Style.TEXTE_FORT
		if not vif:
			couleur = Style.BORDURE
		ci.draw_line(Vector2(x, piste.position.y - 3.0 - l), Vector2(x, piste.position.y - 3.0), couleur, 1.5 if rang
				>= 1 else 1.0, true)
	boite(ci, piste, PISTE, PISTE_BORD, 1.0, minf(piste.size.y * 0.5, 5.0))
	if not is_nan(x_reel):
		var x := clampf(x_reel, piste.position.x + 2.0, piste.end.x - 2.0)
		var gauche := minf(x, x_zero)
		var l := absf(x - x_zero)
		if l > 0.5:
			ci.draw_rect(Rect2(gauche, piste.position.y + 3.0, l, piste.size.y - 6.0), REEL if vif else Style.BORDURE)
		ci.draw_line(Vector2(x, piste.position.y + 2.0), Vector2(x, piste.end.y - 2.0), REEL_BOUT if vif
				else Style.GRADUATION, 2.0)
	ci.draw_line(Vector2(x_zero, piste.position.y + 1.0), Vector2(x_zero, piste.end.y - 1.0), Style.TEXTE, 1.0)
	if not is_nan(x_voulu):
		var poignee := Rect2(x_voulu - 8.0, cy - piste.size.y * 0.5 - 12.0, 16.0, piste.size.y + 24.0)
		boite(ci, poignee.grow(2.0), Color(0, 0, 0, 0.45), Color(0, 0, 0, 0), 0.0, 6.0)
		boite(ci, poignee, POIGNEE if vif else Style.SECTION, CONSIGNE if vif else Style.GRADUATION, 2.0, 5.0)
		ci.draw_line(Vector2(x_voulu, poignee.position.y + 5.0), Vector2(x_voulu, poignee.end.y - 5.0), CONSIGNE if vif
				else Style.GRADUATION, 2.0)


# --- Barre (obc-rudder) ----------------------------------------------------------------------------------------------

## Angle de l'écran (rad) d'une barre `degres` (> 0 : tribord) sur un arc de ±`debattement` (degrés d'arc) à
## ±`barre_max` : zéro en bas (pelle vers l'arrière), tribord à droite.
static func angle_safran(degres: float, barre_max: float, debattement: float) -> float:
	return PI * 0.5 - deg_to_rad(debattement) * clampf(degres, -barre_max, barre_max) / maxf(barre_max, 1e-6)


## Barre (degrés) au point `point` d'un cadran de safran de pivot `centre` ; NAN au-dessus du pivot.
static func barre_au_point(point: Vector2, centre: Vector2, barre_max: float, debattement: float) -> float:
	var v := point - centre
	if v.y < -4.0 or v.length() < 6.0:
		return NAN
	var angle := atan2(v.y, v.x)
	return clampf((PI * 0.5 - angle) / deg_to_rad(debattement) * barre_max, -barre_max, barre_max)


## Cadran de safran : arc sous le pivot `centre` de rayon `rayon`, gradué tous les 5° à l'extérieur (chiffres tous les
## `chiffres`°, à l'intérieur de l'arc), filets bâbord et tribord, barre réelle (remplissage et pelle), consigne (triangle) ; NAN : rien de la valeur.
static func safran(ci: CanvasItem, police: Font, centre: Vector2, rayon: float, barre_max: float, debattement: float,
		reelle: float, voulue: float, taille: int, chiffres := 10, vif := true) -> void:
	var epaisseur := clampf(rayon * 0.15, 9.0, 16.0)
	var a_bd := angle_safran(-barre_max, barre_max, debattement)
	var a_td := angle_safran(barre_max, barre_max, debattement)
	var a_zero := PI * 0.5
	var points := maxi(ceili(absf(a_bd - a_td) / deg_to_rad(3.0)), 8)
	# Filets des bords, à l'extérieur de la piste.
	var r_filet := rayon + epaisseur * 0.5 + 3.0
	ci.draw_arc(centre, r_filet, a_zero, a_bd, points, Color(Style.BABORD, 0.75), 3.0, true)
	ci.draw_arc(centre, r_filet, a_td, a_zero, points, Color(Style.TRIBORD, 0.75), 3.0, true)
	# Piste.
	ci.draw_arc(centre, rayon, a_td, a_bd, points, PISTE, epaisseur, true)
	ci.draw_arc(centre, rayon + epaisseur * 0.5, a_td, a_bd, points, PISTE_BORD, 1.0, true)
	ci.draw_arc(centre, rayon - epaisseur * 0.5, a_td, a_bd, points, PISTE_BORD, 1.0, true)
	# Graduations et chiffres.
	var k := -floori(barre_max / 5.0)
	while k * 5.0 <= barre_max + 1e-9:
		var degres := k * 5.0
		var a := angle_safran(degres, barre_max, debattement)
		var dir := Vector2(cos(a), sin(a))
		var grande := roundi(degres) % 10 == 0
		var debut := r_filet + 3.0
		ci.draw_line(centre + dir * debut, centre + dir * (debut + (8.0 if grande else 4.0)), Style.TEXTE if grande
				else Style.GRADUATION, 1.5 if grande else 1.0, true)
		if grande and roundi(absf(degres)) % chiffres == 0 and roundi(degres) != 0:
			texte_centre(ci, police, centre + dir * (rayon - epaisseur * 0.5 - 4.0 - taille * 0.75),
					str(absi(roundi(degres))), taille, Style.TEXTE)
		k += 1
	ci.draw_line(centre + Vector2(0.0, rayon - epaisseur * 0.5), centre + Vector2(0.0, rayon + epaisseur * 0.5),
			Style.TEXTE, 1.5)
	# Barre réelle : remplissage du zéro à la valeur, pelle du safran.
	if not is_nan(reelle):
		var a := angle_safran(reelle, barre_max, debattement)
		if absf(a - a_zero) > 0.003:
			ci.draw_arc(centre, rayon, minf(a, a_zero), maxf(a, a_zero), maxi(ceili(absf(a - a_zero) / 0.05), 2),
					REEL if vif else Style.BORDURE, epaisseur - 5.0, true)
		var dir := Vector2(cos(a), sin(a))
		ci.draw_line(centre + dir * (rayon - epaisseur * 0.5 + 1.0), centre + dir * (rayon + epaisseur * 0.5 - 1.0),
				REEL_BOUT, 2.5, true)
		# Pelle du safran (profil épais, mèche au pivot), plus courte que le rayon : ce n'est pas une aiguille.
		var t := Vector2(-dir.y, dir.x)
		var longueur := (rayon - epaisseur * 0.5) * 0.62
		var demi := clampf(rayon * 0.08, 5.0, 8.0)
		var pelle := PackedVector2Array([centre + t * demi * 0.7, centre + dir * longueur * 0.3 + t * demi,
				centre + dir * longueur * 0.75 + t * demi * 0.55, centre + dir * longueur,
				centre + dir * longueur * 0.75 - t * demi * 0.55, centre + dir * longueur * 0.3 - t * demi,
				centre - t * demi * 0.7])
		ci.draw_colored_polygon(pelle, Style.TEXTE_FORT if vif else Style.GRADUATION)
	ci.draw_circle(centre, 6.0, Style.TEXTE_FORT if vif else Style.GRADUATION)
	ci.draw_circle(centre, 2.5, Style.SURFACE)
	# Consigne : triangle sur le bord extérieur, pointe vers la piste.
	if not is_nan(voulue):
		var a := angle_safran(voulue, barre_max, debattement)
		var dir := Vector2(cos(a), sin(a))
		triangle(ci, centre + dir * (rayon + epaisseur * 0.5 - 2.0), -dir, 14.0, 12.0, CONSIGNE, Style.SURFACE)


# --- Manomètre ---------------------------------------------------------------------------------------------------

## Manomètre de 0 à `maximum` : piste de 270°, zone rouge sous `minimum`, orange jusqu'à `alarme`, graduations tous les
## `pas` (chiffres un sur deux), aiguille à `valeur` (NAN : aucune).
static func manometre(ci: CanvasItem, police: Font, centre: Vector2, rayon: float, maximum: float, minimum: float,
		alarme: float, valeur: float, pas: float, taille: int) -> void:
	var debut := deg_to_rad(135.0)
	var course := deg_to_rad(270.0)
	var angle_de := func(v: float) -> float: return debut + course * clampf(v / maxf(maximum, 1e-6), 0.0, 1.0)
	var epaisseur := 7.0
	ci.draw_arc(centre, rayon, debut, debut + course, 48, PISTE, epaisseur, true)
	ci.draw_arc(centre, rayon, debut, angle_de.call(minimum), 16, Color(Style.ALARME, 0.85), epaisseur - 3.0, true)
	ci.draw_arc(centre, rayon, angle_de.call(minimum), angle_de.call(alarme), 8, Color(Style.AVERTISSEMENT, 0.85),
			epaisseur - 3.0, true)
	ci.draw_arc(centre, rayon + epaisseur * 0.5, debut, debut + course, 48, PISTE_BORD, 1.0, true)
	var k := 0
	while k * pas <= maximum + 1e-9:
		var a: float = angle_de.call(k * pas)
		var dir := Vector2(cos(a), sin(a))
		ci.draw_line(centre + dir * (rayon - epaisseur * 0.5 - 1.0), centre + dir * (rayon - epaisseur * 0.5 - (7.0
				if k % 2 == 0 else 4.0)), Style.TEXTE if k % 2 == 0 else Style.GRADUATION, 1.0, true)
		if k % 2 == 0:
			texte_centre(ci, police, centre + dir * (rayon - epaisseur - 12.0), str(roundi(k * pas)), taille, Style.TEXTE)
		k += 1
	if not is_nan(valeur):
		var a: float = angle_de.call(valeur)
		var dir := Vector2(cos(a), sin(a))
		var t := Vector2(-dir.y, dir.x)
		ci.draw_colored_polygon(PackedVector2Array([centre + t * 3.0, centre + dir * (rayon - 4.0), centre - t * 3.0,
				centre - dir * 8.0]), Style.AIGUILLE)
	ci.draw_circle(centre, 5.0, Style.AIGUILLE)
	ci.draw_circle(centre, 2.0, Style.SURFACE)
