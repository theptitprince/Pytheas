# ETDEL © 2026 — plan des points de vue de la passerelle 3D : silhouette du navire vue du dessus, points cliquables
#
# Petite incrustation dans un coin de la passerelle 3D (choix d'ETDEL du 28/10/2026) : la silhouette du navire joué,
# la même que sur la carte 2D (Carte2D.FORME_COQUE, à l'échelle de Lpp et B), l'avant en haut, et un point par poste de
# vue (timonerie, ailerons bâbord et tribord, arrière de la passerelle ; J7 : plages de manœuvre avant et arrière) à sa place dans le navire (navire.toml,
# [postes_de_vue]) ; le point actif en surbrillance, avec la direction du regard. Un clic choisit le poste. Aucune
# physique : simple dessin. Toujours affiché, en petit, dans le coin bas gauche de la passerelle (décision d'ETDEL).
class_name PlanPostes
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Habillage := preload("res://poste/habillage.gd")
const Carte2D := preload("res://poste/carte_2d.gd")
const Passerelle3D := preload("res://poste/passerelle_3d.gd")

signal poste_choisi(nom: String)

const TAILLE := Vector2(132.0, 236.0)    # px
const MARGE := 12.0                      # px
const RAYON_POINT := 7.0                 # px
const LONGUEUR_REGARD := 22.0            # px
const NOMS := {"timonerie": "Timonerie", "babord": "Aileron Bd", "tribord": "Aileron Td", "arriere": "Arrière",
		"plage_avant": "Plage avant", "plage_arriere": "Plage arrière"}

var passerelle: Passerelle3D = null
var _description: Protocole.DescriptionNavire = null


func _ready() -> void:
	custom_minimum_size = TAILLE
	size = TAILLE
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	tooltip_text = "Points de vue : cliquer pour s'y placer"


func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_description = description
	queue_redraw()


func _process(_delta: float) -> void:
	if visible:
		queue_redraw()


## Échelle (px par m) et centre du dessin : le navire tient dans le cadre, l'avant en haut.
func _cadre() -> Array:
	var lpp := _description.Lpp if _description != null else 100.0
	var largeur := _description.B if _description != null else 20.0
	var echelle := minf((size.y - 2.0 * MARGE - 14.0) / lpp, (size.x - 2.0 * MARGE) / maxf(largeur, 1.0))
	return [echelle, Vector2(size.x * 0.5, MARGE + 14.0 + 0.5 * (size.y - 2.0 * MARGE - 14.0))]


## Point du plan (px) d'un point (x avant, y tribord) du navire, en m.
func point_plan(x: float, y: float) -> Vector2:
	var cadre := _cadre()
	return Vector2(cadre[1]) + Vector2(y, -x) * float(cadre[0])


## Position (x, y) dans le navire de chaque poste de vue.
func positions() -> Dictionary:
	var p := Passerelle3D.passerelle_de(_description)
	if p == null:
		return {}
	var resultat := {}
	for nom: String in Passerelle3D.POSTES:
		var oeil := Passerelle3D.position_poste(p, nom)
		resultat[nom] = Vector2(oeil.x, oeil.y)
	return resultat


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Habillage.PANNEAU, 0.88))
	draw_rect(Rect2(Vector2.ZERO, size), Habillage.BORDURE, false, 1.0)
	var police := get_theme_default_font()
	draw_string(police, Vector2(8.0, 16.0), "POINTS DE VUE", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Habillage.TEXTE_ATTENUE)
	if _description == null:
		return
	var contour := PackedVector2Array()
	for sommet in Carte2D.FORME_COQUE:
		contour.append(point_plan(sommet.x * _description.Lpp, sommet.y * _description.B))
	draw_colored_polygon(contour, Habillage.NAVIRE_REMPLISSAGE)
	contour.append(contour[0])
	draw_polyline(contour, Habillage.NAVIRE, 1.2, true)
	var actif := passerelle.poste if passerelle != null else ""
	var postes := positions()
	for nom: String in postes:
		var centre := point_plan(postes[nom].x, postes[nom].y)
		if nom == actif:
			var lacet := deg_to_rad(passerelle.lacet)
			draw_line(centre, centre + Vector2(sin(lacet), -cos(lacet)) * LONGUEUR_REGARD, Habillage.ACCENT, 2.0, true)
			draw_circle(centre, RAYON_POINT, Habillage.ACCENT)
		else:
			draw_circle(centre, RAYON_POINT - 1.5, Habillage.TEXTE_ATTENUE, false, 1.5, true)
	if not actif.is_empty():
		draw_string(police, Vector2(8.0, size.y - 6.0), NOMS.get(actif, actif), HORIZONTAL_ALIGNMENT_LEFT, -1, 11,
				Habillage.ACCENT)


## Poste dont le point est sous `position` (px), "" sinon.
func poste_sous(position: Vector2) -> String:
	var postes := positions()
	var meilleur := ""
	var distance := RAYON_POINT + 5.0
	for nom: String in postes:
		var d := position.distance_to(point_plan(postes[nom].x, postes[nom].y))
		if d < distance:
			distance = d
			meilleur = nom
	return meilleur


func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null and bouton.pressed and bouton.button_index == MOUSE_BUTTON_LEFT:
		var nom := poste_sous(bouton.position)
		if not nom.is_empty():
			poste_choisi.emit(nom)
		accept_event()
