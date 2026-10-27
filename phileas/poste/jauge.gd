# ETDEL © 2026 — jauge horizontale du conning : barre, giration, régime (valeur réelle, consigne, graduations)
#
# Échelle linéaire de `minimum` à `maximum`, zéro marqué ; la valeur est une barre pleine partie du zéro,
# rouge du côté négatif (bâbord), verte du côté positif (tribord) ; la consigne (ordre) est un triangle
# au-dessus de l'échelle. Une valeur hors échelle s'arrête au bord, marquée d'une flèche.
# NAN : pas de valeur (rien n'est dessiné). Ne se redessine que si une valeur affichée change.
# Sans étiquettes (0.6.0, rangées d'une case du conning qui partagent la même échelle : seule la dernière les porte),
# la jauge est moins haute (HAUTEUR_SANS_ETIQUETTES).
class_name Jauge
extends Control

const Habillage := preload("res://poste/habillage.gd")

const HAUTEUR_PISTE := 8.0
const HAUT_PISTE := 9.0                # px au-dessus de la piste : triangle de la consigne (HAUT_CONSIGNE)
const HAUT_CONSIGNE := 8.0
const TAILLE_ETIQUETTE := 10           # px, chiffres des graduations majeures
const MARGE := 8.0                     # px de chaque côté, pour les étiquettes extrêmes
const HAUTEUR := 32.0                  # px : consigne, piste, graduations et leurs étiquettes (0.6.0 : 36 → 32)
const HAUTEUR_SANS_ETIQUETTES := 23.0  # px : consigne, piste, graduations

var minimum := -35.0
var maximum := 35.0
var pas_graduation := 5.0
var pas_etiquette := 10.0
var couleur_negative := Habillage.BABORD
var couleur_positive := Habillage.TRIBORD
## Étiquettes des graduations majeures (faux : jauge moins haute, graduations seules).
var etiquettes := true:
	set(avec):
		if avec != etiquettes:
			etiquettes = avec
			custom_minimum_size = Vector2(0, HAUTEUR if avec else HAUTEUR_SANS_ETIQUETTES)
			queue_redraw()

var valeur := NAN:
	set(nouvelle):
		if not _egales(nouvelle, valeur):
			valeur = nouvelle
			queue_redraw()

var consigne := NAN:
	set(nouvelle):
		if not _egales(nouvelle, consigne):
			consigne = nouvelle
			queue_redraw()


func _init() -> void:
	custom_minimum_size = Vector2(0, HAUTEUR)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Règle l'échelle (et redessine).
func regler(bas: float, haut: float, graduation: float, etiquette: float) -> void:
	minimum = bas
	maximum = maxf(haut, bas + 1e-9)
	pas_graduation = graduation
	pas_etiquette = etiquette
	queue_redraw()


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_RESIZED:
		queue_redraw()


func _draw() -> void:
	var largeur := size.x - 2.0 * MARGE
	if largeur <= 10.0:
		return
	var haut_piste := HAUT_PISTE
	var piste := Rect2(MARGE, haut_piste, largeur, HAUTEUR_PISTE)
	draw_rect(piste, Habillage.FOND)
	draw_rect(piste, Habillage.BORDURE, false, 1.0)
	var x_zero := _x(clampf(0.0, minimum, maximum))

	if not is_nan(valeur):
		var x_valeur := _x(clampf(valeur, minimum, maximum))
		var couleur := couleur_positive if valeur >= 0.0 else couleur_negative
		var debut := minf(x_zero, x_valeur)
		draw_rect(Rect2(debut, haut_piste + 1.0, maxf(absf(x_valeur - x_zero), 2.0), HAUTEUR_PISTE - 2.0), couleur)
		if valeur > maximum or valeur < minimum:
			var sens := 1.0 if valeur > maximum else -1.0
			var pointe := Vector2(x_valeur + sens * 7.0, haut_piste + HAUTEUR_PISTE * 0.5)
			draw_colored_polygon(PackedVector2Array([
				pointe, Vector2(x_valeur, haut_piste - 1.0), Vector2(x_valeur, haut_piste + HAUTEUR_PISTE + 1.0)]), couleur)

	# Zéro, graduations et étiquettes.
	draw_line(Vector2(x_zero, haut_piste - 3.0), Vector2(x_zero, haut_piste + HAUTEUR_PISTE + 3.0), Habillage.TEXTE, 1.5)
	var police := get_theme_default_font()
	var taille := TAILLE_ETIQUETTE
	var bas_piste := haut_piste + HAUTEUR_PISTE
	if pas_graduation > 0.0:
		var k := ceili(minimum / pas_graduation - 1e-9)
		var dernier := floori(maximum / pas_graduation + 1e-9)
		while k <= dernier:
			var graduation := k * pas_graduation
			var x := _x(graduation)
			var majeure := pas_etiquette > 0.0 \
					and absf(graduation - roundf(graduation / pas_etiquette) * pas_etiquette) < 1e-6 * pas_etiquette
			draw_line(Vector2(x, bas_piste), Vector2(x, bas_piste + (5.0 if majeure else 3.0)), Habillage.TEXTE_ATTENUE, 1.0)
			if majeure and etiquettes:
				var texte := str(roundi(absf(graduation)))
				var largeur_texte := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
				draw_string(police, Vector2(x - largeur_texte * 0.5, bas_piste + 3.0 + taille),
						texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, Habillage.TEXTE_ATTENUE)
			k += 1

	# Consigne : triangle pointé vers l'échelle.
	if not is_nan(consigne):
		var x_consigne := _x(clampf(consigne, minimum, maximum))
		var triangle := PackedVector2Array([
			Vector2(x_consigne, haut_piste - 1.0), Vector2(x_consigne - 5.0, haut_piste - 1.0 - HAUT_CONSIGNE),
			Vector2(x_consigne + 5.0, haut_piste - 1.0 - HAUT_CONSIGNE)])
		draw_colored_polygon(triangle, Habillage.ACCENT)
		triangle.append(triangle[0])
		draw_polyline(triangle, Habillage.TEXTE_FORT, 1.0, true)


## Abscisse d'une valeur de l'échelle.
func _x(grandeur: float) -> float:
	return MARGE + (grandeur - minimum) / (maximum - minimum) * (size.x - 2.0 * MARGE)


static func _egales(a: float, b: float) -> bool:
	if is_nan(a) or is_nan(b):
		return is_nan(a) and is_nan(b)
	return absf(a - b) < 1e-6 * maxf(1.0, absf(b))
