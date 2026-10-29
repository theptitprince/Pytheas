# ETDEL © 2026 — cadre de la mini-carte ECDIS de la passerelle 3D (J8) : déplaçable, redimensionnable, gardé
#
# Demande d'ETDEL (J8) : mini-carte (F4) déplaçable et redimensionnable, position et taille gardées, zoom et
# déplacement du fond sans faire tourner la vue 3D. Le cadre porte un bandeau de titre (glisser : déplacer ; bouton
# « Suivre » : recentrer sur le navire) et une poignée en bas à droite (glisser : redimensionner) ; la carte occupe le
# reste et prend elle-même la souris (molette : zoom, glisser avec n'importe quel bouton : déplacement du fond), si
# bien que la vue 3D dessous ne reçoit rien. Position et taille gardées en fractions de la zone de la vue (elles
# suivent un changement de taille de fenêtre) dans fichier_reglages, sauf si la fenêtre n'écrit aucun réglage.
extends Panel

const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const Habillage := preload("res://poste/habillage.gd")

const BANDEAU := 24.0                  # px, hauteur du bandeau de titre
const POIGNEE := 18.0                  # px, côté de la poignée de redimensionnement
const TAILLE_MIN := Vector2(220.0, 160.0)
const MARGE := 4.0                     # px laissés au bord de la zone de la vue
## Place par défaut (fractions de la zone de la vue) : en haut à gauche, 38 % × 45 % (J12a).
const DEFAUT := Rect2(0.0075, 0.013, 0.38, 0.45)

static var fichier_reglages := "user://mini_carte.cfg"

## Place relative (fractions de la zone de la vue).
var place := DEFAUT
var carte: Control
var bouton_suivre: Button
var _titre: Label
var _mode := ""                        # "deplacer", "redimensionner" ou ""
var _depart_souris := Vector2.ZERO
var _depart := Rect2()


func _ready() -> void:
	theme_type_variation = &"Panneau"
	mouse_filter = Control.MOUSE_FILTER_STOP
	_titre = Label.new()
	_titre.name = "Titre"
	_titre.text = "ECDIS — mini-carte (F4)"
	_titre.position = Vector2(8.0, 2.0)
	_titre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_titre.add_theme_color_override("font_color", Habillage.TEXTE_ATTENUE)
	add_child(_titre)
	bouton_suivre = Button.new()
	bouton_suivre.name = "Suivre"
	bouton_suivre.text = "Suivre"
	bouton_suivre.flat = true
	bouton_suivre.focus_mode = Control.FOCUS_NONE
	bouton_suivre.tooltip_text = "Recentrer la mini-carte sur le navire et le suivre"
	add_child(bouton_suivre)
	charger()


## Carte (enfant) placée sous le bandeau.
func porter(controle: Control) -> void:
	carte = controle
	carte.set_anchors_preset(Control.PRESET_FULL_RECT)
	carte.offset_left = 3.0
	carte.offset_top = BANDEAU
	carte.offset_right = -3.0
	carte.offset_bottom = -3.0
	add_child(carte)
	move_child(carte, 0)


## Place la mini-carte dans la zone de la vue (`zone` : taille du parent), selon sa place relative.
func placer(zone: Vector2) -> void:
	if zone.x <= 0.0 or zone.y <= 0.0:
		return
	var taille := Vector2(maxf(place.size.x * zone.x, TAILLE_MIN.x), maxf(place.size.y * zone.y, TAILLE_MIN.y))
	taille = taille.min(zone - Vector2(2.0 * MARGE, 2.0 * MARGE)).max(Vector2(10.0, 10.0))
	var coin := Vector2(place.position.x * zone.x, place.position.y * zone.y)
	coin = coin.clamp(Vector2(MARGE, MARGE), (zone - taille - Vector2(MARGE, MARGE)).max(Vector2(MARGE, MARGE)))
	position = coin
	size = taille
	if bouton_suivre != null:
		bouton_suivre.position = Vector2(taille.x - bouton_suivre.size.x - POIGNEE - 2.0, 0.0)
	queue_redraw()


func _zone() -> Vector2:
	var parent := get_parent() as Control
	return parent.size if parent != null else get_viewport_rect().size


func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null and bouton.button_index == MOUSE_BUTTON_LEFT:
		if bouton.pressed:
			if Rect2(size - Vector2(POIGNEE, POIGNEE), Vector2(POIGNEE, POIGNEE)).has_point(bouton.position):
				_mode = "redimensionner"
			elif bouton.position.y <= BANDEAU:
				_mode = "deplacer"
			else:
				_mode = ""
			_depart_souris = bouton.position + position
			_depart = Rect2(position, size)
		elif not _mode.is_empty():
			_mode = ""
			garder()
		accept_event()
		return
	var mouvement := event as InputEventMouseMotion
	if mouvement != null:
		if _mode.is_empty():
			mouse_default_cursor_shape = Control.CURSOR_FDIAGSIZE if Rect2(size - Vector2(POIGNEE, POIGNEE),
					Vector2(POIGNEE, POIGNEE)).has_point(mouvement.position) else (
					Control.CURSOR_MOVE if mouvement.position.y <= BANDEAU else Control.CURSOR_ARROW)
			return
		glisser(mouvement.position + position - _depart_souris)
		accept_event()


## Glissement de `delta` px depuis le début du geste (déplacer ou redimensionner selon le geste en cours).
func glisser(delta: Vector2) -> void:
	var zone := _zone()
	if zone.x <= 0.0 or zone.y <= 0.0:
		return
	if _mode == "redimensionner":
		var taille := (_depart.size + delta).max(TAILLE_MIN)
		place.size = Vector2(taille.x / zone.x, taille.y / zone.y)
	elif _mode == "deplacer":
		var coin := _depart.position + delta
		place.position = Vector2(coin.x / zone.x, coin.y / zone.y)
	placer(zone)
	# La place relative suit ce qui a vraiment été appliqué (bords de la zone).
	place = Rect2(position.x / zone.x, position.y / zone.y, size.x / zone.x, size.y / zone.y)


## Commence un geste (essais) : "deplacer" ou "redimensionner".
func commencer(mode: String) -> void:
	_mode = mode
	_depart = Rect2(position, size)


func terminer() -> void:
	_mode = ""
	garder()


func _draw() -> void:
	# Poignée : trois traits en diagonale dans le coin bas droit.
	var couleur := Habillage.TEXTE_ATTENUE
	for k in 3:
		var d := 5.0 + 4.0 * k
		draw_line(size - Vector2(d, 3.0), size - Vector2(3.0, d), couleur, 1.5)


func charger() -> void:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) != OK:
		return
	var valeur: Variant = fichier.get_value("mini_carte", "place", DEFAUT)
	if valeur is Rect2:
		var r: Rect2 = valeur
		if r.size.x > 0.0 and r.size.y > 0.0 and r.size.x <= 1.0 and r.size.y <= 1.0:
			place = r


func garder() -> void:
	if not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	fichier.set_value("mini_carte", "place", place)
	fichier.save(fichier_reglages)
