# ETDEL © 2026 — plan des points de vue de la passerelle 3D : silhouette du navire vue du dessus, points cliquables
#
# Petite incrustation dans un coin de la passerelle 3D (choix d'ETDEL du 28/10/2026) : la silhouette du navire joué,
# l'avant en haut, et un point par poste de vue (timonerie, ailerons bâbord et tribord, arrière de la passerelle ; J7 :
# plages de manœuvre ; 0.15.1 : quatre points au bordé des plages, avant et arrière, bâbord et tribord) ; le point actif
# en surbrillance, avec la direction du regard. Un clic choisit le poste. Aucune physique : simple dessin. Toujours
# affiché, en petit, dans le coin bas gauche de la passerelle (décision d'ETDEL).
# 0.15.1 (remarque d'ETDEL : « à l'échelle, le navire est un trait étroit et les points de la timonerie et des ailerons
# se chevauchent ; comme dans la fenêtre des feux, voir pour ne pas nécessairement être à l'échelle ») : SCHÉMA, pas
# plan à l'échelle (`schema`, partagé avec l'onglet Vue du conning) : largeur exagérée (PROPORTION de la longueur),
# plages à des rangs fixes près de l'étrave et du tableau, passerelle à sa place en longueur mais écartée des plages
# d'au moins trois rayons de point, arrière de la passerelle sur son arrière ; l'ordre de l'avant à l'arrière est gardé.
# Sans texte d'aide : seul le nom court du point choisi est écrit.
class_name PlanPostes
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Habillage := preload("res://poste/habillage.gd")
const PostesVue := preload("res://socle/postes_vue.gd")

signal poste_choisi(nom: String)

const TAILLE := Vector2(132.0, 236.0)    # px
const MARGE := 12.0                      # px
const HAUT_TITRE := 22.0                 # px : bande du titre
const BAS_NOM := 20.0                    # px : bande du nom du point choisi
const RAYON_POINT := 7.0                 # px
const LONGUEUR_REGARD := 22.0            # px

## Schéma (choix d'affichage, pas d'échelle) : demi-largeur dessinée du navire en fraction de sa longueur dessinée ;
## rangs des plages en fraction de la longueur depuis l'étrave ; points des plages à FRACTION_PLAGE de la demi-largeur
## de la silhouette à leur rang ; écart minimal entre deux rangs de points, en rayons de point.
const PROPORTION := 0.19
const RANG_PLAGE_AVANT := 0.10
const RANG_PLAGE_ARRIERE := 0.92
const FRACTION_PLAGE := 0.62
const ECART_RAYONS := 3.0
## Silhouette vue du dessus (comme l'onglet Feux) : [x / longueur (> 0 vers l'avant), demi-largeur / demi-largeur
## maximale], de l'arrière à l'étrave ; tribord, le bâbord par symétrie.
const SILHOUETTE := [Vector2(-0.5, 0.42), Vector2(-0.35, 1.0), Vector2(0.2, 1.0), Vector2(0.32, 0.93),
		Vector2(0.41, 0.7), Vector2(0.47, 0.38), Vector2(0.5, 0.0)]

var passerelle: Node = null              # passerelle 3D suivie (poste/passerelle_3d.gd), null sans vue 3D
var _description: Protocole.DescriptionNavire = null


func _ready() -> void:
	custom_minimum_size = TAILLE
	size = TAILLE
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE


func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_description = description
	queue_redraw()


func _process(_delta: float) -> void:
	if visible:
		queue_redraw()


# --- Schéma (partagé avec l'onglet Vue du conning) -------------------------------------------------------------

## Demi-largeur de la silhouette (fraction de la demi-largeur maximale) au rang `t` (0 : étrave, 1 : tableau).
static func demi_largeur_schema(t: float) -> float:
	var x := 0.5 - clampf(t, 0.0, 1.0)
	for i in range(SILHOUETTE.size() - 1):
		var a: Vector2 = SILHOUETTE[i]
		var b: Vector2 = SILHOUETTE[i + 1]
		if x >= a.x and x <= b.x:
			return lerpf(a.y, b.y, (x - a.x) / maxf(b.x - a.x, 1e-9))
	return 0.0


## Schéma des points de vue d'une passerelle : `postes` (nom → Vector2(u, t) : u de −1 à 1 en travers, fraction de
## la demi-largeur dessinée, > 0 à tribord ; t de 0 à l'étrave à 1 au tableau), `contour` (silhouette, mêmes
## coordonnées), `chateau` (Rect2 du château), `ailerons` (rang de la passerelle). `ecart` : écart minimal entre deux
## rangs de points (en fraction de la longueur dessinée : ECART_RAYONS rayons de point).
static func schema(p: Protocole.Passerelle, ecart: float) -> Dictionary:
	var contour := PackedVector2Array()
	for sommet: Vector2 in SILHOUETTE:
		contour.append(Vector2(sommet.y, 0.5 - sommet.x))
	for i in range(SILHOUETTE.size() - 2, -1, -1):
		var sommet: Vector2 = SILHOUETTE[i]
		contour.append(Vector2(-sommet.y, 0.5 - sommet.x))
	var resultat := {"contour": contour, "postes": {}, "chateau": Rect2(), "ailerons": 0.5}
	if p == null:
		return resultat
	var longueur := maxf(p.L_OA, 1.0)
	# Rang de la passerelle : sa place en longueur, écartée des plages (et de l'arrière de la passerelle).
	var t_passerelle := clampf(0.5 - p.x / longueur, RANG_PLAGE_AVANT + ecart, RANG_PLAGE_ARRIERE - 2.0 * ecart)
	var t_arriere := t_passerelle + ecart
	var postes := {}
	postes[PostesVue.TIMONERIE] = Vector2(0.0, t_passerelle)
	var bord := demi_largeur_schema(t_passerelle)
	postes[PostesVue.AILERON_BABORD] = Vector2(-bord, t_passerelle)
	postes[PostesVue.AILERON_TRIBORD] = Vector2(bord, t_passerelle)
	postes[PostesVue.ARRIERE] = Vector2(0.0, t_arriere)
	for nom: String in PostesVue.PLAGES:
		var t := RANG_PLAGE_AVANT if nom.begins_with("plage_avant") else RANG_PLAGE_ARRIERE
		var u := FRACTION_PLAGE * demi_largeur_schema(t) * (1.0 if nom.ends_with("tribord") else -1.0)
		postes[nom] = Vector2(u, t)
	resultat["postes"] = postes
	resultat["ailerons"] = t_passerelle
	# Château : abscisses ramenées au schéma par les rangs connus (étrave, plages, passerelle, tableau).
	var reperes := [Vector2(0.5 * longueur, 0.0), Vector2(p.x, t_passerelle), Vector2(-0.5 * longueur, 1.0)]
	var avant := PostesVue.position_poste(p, PostesVue.PLAGE_AVANT_TRIBORD).x
	var arriere := PostesVue.position_poste(p, PostesVue.PLAGE_ARRIERE_TRIBORD).x
	if avant > p.x:
		reperes.insert(1, Vector2(avant, RANG_PLAGE_AVANT))
	if arriere < p.x:
		reperes.insert(reperes.size() - 1, Vector2(arriere, RANG_PLAGE_ARRIERE))
	var t_av := _rang(reperes, p.chateau_avant)
	var t_ar := _rang(reperes, p.chateau_arriere)
	var demi := 0.84 * minf(demi_largeur_schema(t_av), demi_largeur_schema(t_ar))
	resultat["chateau"] = Rect2(-demi, t_av, 2.0 * demi, maxf(t_ar - t_av, 0.0))
	return resultat


## Rang du schéma d'une abscisse (m), par interpolation entre repères (abscisse décroissante, rang croissant).
static func _rang(reperes: Array, x: float) -> float:
	for i in range(reperes.size() - 1):
		var a: Vector2 = reperes[i]
		var b: Vector2 = reperes[i + 1]
		if x <= a.x and x >= b.x:
			return lerpf(a.y, b.y, (a.x - x) / maxf(a.x - b.x, 1e-9))
	return 0.0 if x > 0.0 else 1.0


# --- Incrustation -----------------------------------------------------------------------------------------------

## Cadre du schéma : [origine (px, étrave sur l'axe), longueur dessinée (px), demi-largeur dessinée (px)].
func _cadre() -> Array:
	var hauteur := size.y - HAUT_TITRE - BAS_NOM - 2.0 * RAYON_POINT
	var longueur := minf(hauteur, (size.x - 2.0 * MARGE) / (2.0 * PROPORTION))
	return [Vector2(size.x * 0.5, HAUT_TITRE + RAYON_POINT + 0.5 * (hauteur - longueur)), longueur,
			longueur * PROPORTION]


## Point de l'incrustation (px) d'un point (u, t) du schéma.
func point_plan(u: float, t: float) -> Vector2:
	var cadre := _cadre()
	return Vector2(cadre[0]) + Vector2(u * float(cadre[2]), t * float(cadre[1]))


func _schema() -> Dictionary:
	return schema(PostesVue.passerelle_de(_description), ECART_RAYONS * RAYON_POINT / float(_cadre()[1]))


## Position (u, t) dans le schéma de chaque poste de vue.
func positions() -> Dictionary:
	if _description == null:
		return {}
	return _schema()["postes"]


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(Habillage.PANNEAU, 0.88))
	draw_rect(Rect2(Vector2.ZERO, size), Habillage.BORDURE, false, 1.0)
	var police := get_theme_default_font()
	draw_string(police, Vector2(8.0, 16.0), "POINTS DE VUE", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Habillage.TEXTE_ATTENUE)
	if _description == null:
		return
	var plan := _schema()
	var contour := PackedVector2Array()
	for sommet: Vector2 in plan["contour"]:
		contour.append(point_plan(sommet.x, sommet.y))
	draw_colored_polygon(contour, Habillage.NAVIRE_REMPLISSAGE)
	contour.append(contour[0])
	draw_polyline(contour, Habillage.NAVIRE, 1.2, true)
	var chateau: Rect2 = plan["chateau"]
	if chateau.size.y > 0.0:
		var coin := point_plan(chateau.position.x, chateau.position.y)
		draw_rect(Rect2(coin, point_plan(chateau.end.x, chateau.end.y) - coin), Color(Habillage.NAVIRE, 0.18))
	var postes: Dictionary = plan["postes"]
	if postes.has(PostesVue.AILERON_BABORD):
		draw_line(point_plan(postes[PostesVue.AILERON_BABORD].x, plan["ailerons"]),
				point_plan(postes[PostesVue.AILERON_TRIBORD].x, plan["ailerons"]), Color(Habillage.NAVIRE, 0.6), 3.0)
	var actif: String = passerelle.get("poste") if passerelle != null else ""
	for nom: String in postes:
		var centre := point_plan(postes[nom].x, postes[nom].y)
		if nom == actif:
			var lacet := deg_to_rad(float(passerelle.get("lacet")))
			draw_line(centre, centre + Vector2(sin(lacet), -cos(lacet)) * LONGUEUR_REGARD, Habillage.ACCENT, 2.0, true)
			draw_circle(centre, RAYON_POINT, Habillage.ACCENT)
		else:
			draw_circle(centre, RAYON_POINT - 1.0, Color(Habillage.PANNEAU, 0.9))
			draw_circle(centre, RAYON_POINT - 1.5, Habillage.TEXTE_ATTENUE, false, 1.5, true)
	if not actif.is_empty():
		draw_string(police, Vector2(8.0, size.y - 6.0), str(PostesVue.NOMS_COURTS.get(actif, actif)),
				HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Habillage.ACCENT)


## Poste dont le point est sous `position` (px), "" sinon.
func poste_sous(position: Vector2) -> String:
	var postes := positions()
	var meilleur := ""
	var distance := RAYON_POINT + 4.0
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
