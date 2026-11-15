# ETDEL © 2026 — Phileas ECDIS : HUD widgets (vents, safrans, propulseurs latéraux), objets semi-transparents sur la carte
#
# VisionMaster FT ECDIS-E, UG 12-1 (liste du bouton CID : Azipod, Bow Thruster, Port Rudder, Relative Wind, Starboard
# Rudder, True Wind ; Rudder unique à la demande d'ETDEL), UG 12-4 et 12-5 (figure True Wind vue) : objet semi-transparent sur la carte, barre de titre
# visible au survol seulement (déplacement en la tirant, fermeture X), opacité au clic droit de 20 à 80 % (60 % par
# défaut) ; la carte reste cliquable dessous (clics non pris rendus à l'écran ECDIS). Valeurs posées par l'écran ECDIS :
# vent de l'anémomètre, angle de chaque safran mesuré (RSA), poussée réelle de chaque propulseur latéral (état publié du
# propulseur, comme le conning). Capteur absent : petits tirets rouges (UG 12-6). Azipod : aucun navire n'en a.
extends Control

## Genres dans l'ordre de la liste du bouton CID (alphabétique, figure UG 12-1) ; Rudder : un indicateur par safran du
## navire (ETDEL, 15/11/2026, remarque 11 : plus de Port et Starboard Rudder séparés ; UG 12-4 ne nomme que « Rudder ») ;
## Stern Thruster : navire à propulseur arrière (élément du CID Designer, absent de la liste par défaut).
const TITRES := {"azipod": "Azipod", "bow_thruster": "Bow Thruster", "relative_wind": "Relative Wind",
		"rudder": "Rudder", "stern_thruster": "Stern Thruster", "true_wind": "True Wind"}
const LARGEUR_SAFRAN := 150.0                  # px d'un indicateur de safran (ESTIME)
const OPACITES: Array[float] = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
const H_TITRE := 18.0
## Teintes (ESTIME, à l'œil sur la figure UG 12-4) : fond bleu-gris translucide, cadran bleu, valeurs vertes.
const FOND := Color8(70, 80, 110)
const CADRAN := Color8(60, 90, 190)
const TRAIT := Color8(225, 230, 240)
const VERT := Color8(12, 202, 15)
const ROUGE := Color8(220, 50, 50)
const TITRE := Color8(132, 130, 135)          # barre de titre grise (relevé de pixels de l'agent principal, # ESTIME)

signal ferme

var genre := "true_wind"
var opacite := 0.6
var police: Font
var theme_menu: Theme                        # thème des listes de l'ECDIS (atténué en Dusk et Night)
## Posées par l'écran : angle (rad ; vrai : direction d'où vient le vent ; relatif : depuis l'avant), vitesse (m/s), cap
## (rad vrai, cadran du vent vrai), barre (rad, > 0 tribord), poussees (Array de fractions de −1 à 1, > 0 vers tribord),
## absent (capteur hors service).
var valeurs := {}
var borner := Callable()                     # posée par l'écran : position ramenée dans la zone utile
var lignes := 1                              # propulseurs montrés (hauteur du HUD), posé avant l'ajout à l'arbre
var _survol := false
var _prise = null                            # point pris dans la barre de titre (Vector2), null : pas tiré
var _menu: PopupMenu


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	size = Vector2(170.0, 190.0) if genre.ends_with("wind") else Vector2(190.0, 140.0)
	regler_lignes(lignes)
	mouse_entered.connect(func() -> void:
		_survol = true
		queue_redraw())
	mouse_exited.connect(func() -> void:
		_survol = false                         # le glisser continue : le widget garde la souris jusqu'au relâchement
		queue_redraw())
	_menu = PopupMenu.new()
	_menu.theme = theme_menu
	for o in OPACITES:
		_menu.add_check_item("HUD Opacity %d%%" % roundi(o * 100.0))
	_menu.id_pressed.connect(func(i: int) -> void:
		opacite = OPACITES[i]
		queue_redraw())
	add_child(_menu)


## Propulseurs montrés : une ligne chacun (hauteur du HUD) ; safrans : un indicateur chacun, côte à côte.
func regler_lignes(n: int) -> void:
	lignes = n
	if genre.ends_with("thruster") or genre == "azipod":
		size = Vector2(190.0, H_TITRE + 42.0 + 34.0 * maxi(n, 1))
	elif genre == "rudder":
		size = Vector2(maxf(190.0, LARGEUR_SAFRAN * n), 140.0)


func _gui_input(event: InputEvent) -> void:
	var b := event as InputEventMouseButton
	if b != null and b.pressed and b.button_index == MOUSE_BUTTON_RIGHT:
		for i in OPACITES.size():
			_menu.set_item_checked(i, is_equal_approx(OPACITES[i], opacite))
		_menu.position = Vector2i(get_screen_transform() * b.position)
		_menu.popup()
		accept_event()
		return
	if b != null and b.button_index == MOUSE_BUTTON_LEFT and not b.pressed and _prise != null:
		_prise = null                           # relâché où que soit le curseur
		accept_event()
		return
	if b != null and b.button_index == MOUSE_BUTTON_LEFT and b.position.y <= H_TITRE:
		if b.pressed and b.position.x >= size.x - H_TITRE:
			visible = false
			ferme.emit()
		elif b.pressed:
			_prise = b.position
		accept_event()
		return
	var m := event as InputEventMouseMotion
	if m != null and _prise != null and (m.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
		position += m.position - _prise
		if borner.is_valid():
			borner.call(self)                       # gardé dans la zone utile de la carte (écran ECDIS)
		accept_event()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(FOND, opacite * 0.6))
	draw_rect(Rect2(Vector2.ZERO, size), Color(TRAIT, opacite * 0.5), false, 1.0)
	if _survol:
		draw_rect(Rect2(0.0, 0.0, size.x, H_TITRE), Color(TITRE, 0.9))
		draw_string(police, Vector2(4.0, 13.0), TITRES[genre], HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color.WHITE)
		var x := Rect2(size.x - H_TITRE + 3.0, 3.0, H_TITRE - 6.0, H_TITRE - 6.0)
		draw_rect(x, Color.WHITE, false, 1.0)
		draw_line(x.position, x.end, Color.WHITE, 1.0)
		draw_line(Vector2(x.position.x, x.end.y), Vector2(x.end.x, x.position.y), Color.WHITE, 1.0)
	var a := opacite + 0.2
	_texte(Vector2(size.x * 0.5, H_TITRE + 14.0), TITRES[genre], Color(TRAIT, a * 0.7), 13, HORIZONTAL_ALIGNMENT_CENTER)
	var absent := bool(valeurs.get("absent", false))
	if genre == "rudder":
		var barres: Array = valeurs.get("barres", [])
		var cotes: Array = valeurs.get("cotes", [])
		var n := maxi(lignes, 1)
		for i in n:
			_dessiner_barre(a, absent, Rect2(i * size.x / n, 0.0, size.x / n, size.y),
					float(barres[i]) if i < barres.size() else NAN, str(cotes[i]) if i < cotes.size() and n > 1 else "")
		return
	if genre.ends_with("thruster") or genre == "azipod":
		_dessiner_propulseurs(a, absent)
		return
	var c := Vector2(size.x * 0.5, H_TITRE + 82.0)
	var vrai := genre == "true_wind"
	cadran_vent(self, c, 56.0, float(valeurs.get("cap", NAN)) if vrai else 0.0, float(valeurs.get("angle", NAN)),
			Color(CADRAN, a * 0.6), Color(TRAIT, a), Color(VERT, minf(a + 0.2, 1.0)))
	var angle := float(valeurs.get("angle", NAN))
	var vitesse := float(valeurs.get("vitesse", NAN))
	var y := size.y - 8.0
	if absent or not is_finite(angle):
		_texte(Vector2(size.x * 0.27, y), "- - -", ROUGE if absent else Color(1.0, 0.55, 0.2), 14, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_texte(Vector2(size.x * 0.27, y), "%05.1f" % fposmod(rad_to_deg(angle), 360.0), VERT, 15, HORIZONTAL_ALIGNMENT_CENTER)
	if absent or not is_finite(vitesse):
		_texte(Vector2(size.x * 0.73, y), "- - -", ROUGE if absent else Color(1.0, 0.55, 0.2), 14, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_texte(Vector2(size.x * 0.73, y), "%.1f kn" % (vitesse * 3600.0 / 1852.0), VERT, 15, HORIZONTAL_ALIGNMENT_CENTER)


## Angle de barre d'un safran dans `zone` : échelle de 35° à bâbord à 35° à tribord, aiguille, valeur et sens (P, S) ;
## `nom` (« Port », « Stbd ») au-dessus de l'échelle quand le navire en a plusieurs. Sans mesure : tirets rouges (safran
## absent) ou orange.
func _dessiner_barre(a: float, absent: bool, zone: Rect2, barre: float, nom: String) -> void:
	var c := Vector2(zone.get_center().x, H_TITRE + 26.0)
	var r := minf(64.0, zone.size.x * 0.5 - 8.0)
	var teinte_trait := Color(TRAIT, a)
	if not nom.is_empty():
		_texte(Vector2(c.x, H_TITRE + 14.0), nom, Color(TRAIT, a * 0.7), 11, HORIZONTAL_ALIGNMENT_CENTER)
	draw_arc(c, r, deg_to_rad(90.0 - 35.0), deg_to_rad(90.0 + 35.0), 24, teinte_trait, 1.5, true)
	for d in range(-35, 36, 5):
		var dir := Vector2(sin(deg_to_rad(-d)), cos(deg_to_rad(-d)))
		draw_line(c + dir * r, c + dir * (r - (8.0 if d % 10 == 0 else 4.0)), teinte_trait, 1.0, true)
	var y := size.y - 8.0
	if absent or not is_finite(barre):
		_texte(Vector2(c.x, y), "- - -", ROUGE if absent else Color(1.0, 0.55, 0.2), 14, HORIZONTAL_ALIGNMENT_CENTER)
		return
	var b := clampf(barre, deg_to_rad(-35.0), deg_to_rad(35.0))
	draw_line(c, c + Vector2(sin(b), cos(b)) * (r - 2.0), Color(VERT, minf(a + 0.2, 1.0)), 2.0, true)  # tribord : à droite
	var deg := rad_to_deg(barre)
	_texte(Vector2(c.x, y), "%.1f° %s" % [absf(deg), "S" if deg > 0.05 else ("P" if deg < -0.05 else "")],
			VERT, 15, HORIZONTAL_ALIGNMENT_CENTER)


## Propulseurs latéraux (UG 12-4 : « percentage of thrust and the port/starboard direction ») : une ligne par propulseur,
## jauge de 100 % à bâbord à 100 % à tribord remplie depuis le milieu, valeur et sens (P, S). Azipod : tirets.
func _dessiner_propulseurs(a: float, absent: bool) -> void:
	var poussees: Array = valeurs.get("poussees", [])
	var teinte_trait := Color(TRAIT, a)
	_texte(Vector2(14.0, H_TITRE + 34.0), "P", Color(TRAIT, a * 0.7), 11, HORIZONTAL_ALIGNMENT_LEFT)
	_texte(Vector2(size.x - 22.0, H_TITRE + 34.0), "S", Color(TRAIT, a * 0.7), 11, HORIZONTAL_ALIGNMENT_LEFT)
	for i in maxi(lignes, 1):
		var y := H_TITRE + 40.0 + 34.0 * i
		var j := Rect2(14.0, y, size.x - 28.0, 10.0)
		draw_rect(j, teinte_trait, false, 1.0)
		draw_line(Vector2(j.get_center().x, y - 3.0), Vector2(j.get_center().x, j.end.y + 3.0), teinte_trait, 1.0)
		var f := float(poussees[i]) if i < poussees.size() else NAN
		if absent or not is_finite(f):
			_texte(Vector2(size.x * 0.5, y + 26.0), "- - -", ROUGE if absent else Color(1.0, 0.55, 0.2), 14,
					HORIZONTAL_ALIGNMENT_CENTER)
			continue
		var l := clampf(f, -1.0, 1.0) * j.size.x * 0.5
		draw_rect(Rect2(j.get_center().x + minf(l, 0.0), y + 1.0, absf(l), 8.0), Color(VERT, minf(a + 0.2, 1.0)))
		var pc := roundi(f * 100.0)
		_texte(Vector2(size.x * 0.5, y + 26.0), "%d %% %s" % [absi(pc), "S" if pc > 0 else ("P" if pc < 0 else "")],
				VERT, 15, HORIZONTAL_ALIGNMENT_CENTER)


func _texte(p: Vector2, t: String, couleur: Color, taille: int, alignement: HorizontalAlignment) -> void:
	var l := police.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	var x := p.x - l * 0.5 if alignement == HORIZONTAL_ALIGNMENT_CENTER else p.x
	draw_string(police, Vector2(x, p.y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, couleur)


## Cadran du vent (aussi pages Environment et Sea du CID) : cercle gradué tous les 30°, silhouette du navire orientée au
## cap `cap` (0 : avant en haut), flèche du vent venant de `angle` (même repère que le cap ; NAN : pas de flèche).
static func cadran_vent(cv: CanvasItem, c: Vector2, r: float, cap: float, angle: float, fond: Color, teinte_trait: Color,
		fleche: Color) -> void:
	cv.draw_circle(c, r, fond)
	cv.draw_arc(c, r, 0.0, TAU, 48, teinte_trait, 1.0, true)
	for k in 12:
		var dir := Vector2.from_angle(k * TAU / 12.0)
		cv.draw_line(c + dir * r, c + dir * (r - 6.0), teinte_trait, 1.0, true)
	var avant := Vector2(sin(cap), -cos(cap)) if is_finite(cap) else Vector2(0.0, -1.0)
	var cote := Vector2(-avant.y, avant.x)
	var l := r * 0.62
	var b := r * 0.26
	var coque := PackedVector2Array([c + avant * l, c + avant * l * 0.45 + cote * b, c - avant * l * 0.9 + cote * b,
			c - avant * l * 0.9 - cote * b, c + avant * l * 0.45 - cote * b])
	cv.draw_colored_polygon(coque, Color(teinte_trait, teinte_trait.a * 0.35))
	cv.draw_polyline(coque + PackedVector2Array([coque[0]]), teinte_trait, 1.0, true)
	if is_finite(angle):
		var d := Vector2(sin(angle), -cos(angle))
		var bout := c + d * (r * 0.25)
		cv.draw_line(c + d * r, bout, fleche, 2.5, true)
		var t := Vector2(-d.y, d.x)
		cv.draw_colored_polygon(PackedVector2Array([bout, bout + d * 10.0 + t * 6.0, bout + d * 10.0 - t * 6.0]), fleche)
