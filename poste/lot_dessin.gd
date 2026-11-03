# ETDEL © 2026 — lot de dessin (J11c) : petits symboles de carte accumulés puis tracés en quelques appels
#
# Les symboles du balisage se dessinent par dizaines d'appels chacun (draw_rect, draw_colored_polygon, draw_polyline…) ;
# sur une grande zone (centaines de marques), le coût par appel l'emporte. Ce lot a la même interface que CanvasItem pour
# ces appels : les aplats sont mis dans un seul tableau de triangles (polygones convexes, en éventail), les traits sont
# groupés par couleur et largeur ; vider() les trace sur un élément de canevas (traits antialiasés, comme avant).
class_name LotDessin
extends RefCounted

const COTES_CERCLE := 16

var _sommets := PackedVector2Array()
var _couleurs := PackedColorArray()
var _indices := PackedInt32Array()
var _traits := {}                     # largeur → {antialiasé → {couleur → segments}}


func draw_colored_polygon(points: PackedVector2Array, couleur: Color) -> void:
	if points.size() < 3:
		return
	var base := _sommets.size()
	_sommets.append_array(points)
	var bloc := PackedColorArray()
	bloc.resize(points.size())
	bloc.fill(couleur)
	_couleurs.append_array(bloc)
	for r in range(1, points.size() - 1):
		_indices.append(base)
		_indices.append(base + r)
		_indices.append(base + r + 1)


func draw_rect(rect: Rect2, couleur: Color, plein := true, largeur := -1.0, antialiase := false) -> void:
	var coins := PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y), rect.end,
			Vector2(rect.position.x, rect.end.y)])
	if plein:
		draw_colored_polygon(coins, couleur)
	else:
		coins.append(coins[0])
		draw_polyline(coins, couleur, largeur, antialiase)


func draw_polyline(points: PackedVector2Array, couleur: Color, largeur := -1.0, antialiase := false) -> void:
	var segments := _segments(couleur, largeur, antialiase)
	for k in points.size() - 1:
		segments.append(points[k])
		segments.append(points[k + 1])
	_ranger(couleur, largeur, antialiase, segments)


func draw_line(de: Vector2, a: Vector2, couleur: Color, largeur := -1.0, antialiase := false) -> void:
	var segments := _segments(couleur, largeur, antialiase)
	segments.append(de)
	segments.append(a)
	_ranger(couleur, largeur, antialiase, segments)


func draw_circle(centre: Vector2, rayon: float, couleur: Color, plein := true, largeur := -1.0,
		antialiase := false) -> void:
	var points := _cercle(centre, rayon, 0.0, TAU, COTES_CERCLE)
	if plein:
		draw_colored_polygon(points, couleur)
	else:
		points.append(points[0])
		draw_polyline(points, couleur, largeur, antialiase)


func draw_arc(centre: Vector2, rayon: float, debut: float, fin: float, nombre: int, couleur: Color, largeur := -1.0,
		antialiase := false) -> void:
	draw_polyline(_cercle(centre, rayon, debut, fin, maxi(nombre - 1, 1), true), couleur, largeur, antialiase)


## Trace le lot sur `cible` (un appel pour les aplats, un par couleur et largeur de trait) et le vide.
func vider(cible: CanvasItem) -> void:
	if not _indices.is_empty():
		RenderingServer.canvas_item_add_triangle_array(cible.get_canvas_item(), _indices, _sommets, _couleurs)
	for largeur: float in _traits:
		for antialiase: bool in _traits[largeur]:
			for couleur: Color in _traits[largeur][antialiase]:
				cible.draw_multiline(_traits[largeur][antialiase][couleur], couleur, largeur, antialiase)
	_sommets = PackedVector2Array()
	_couleurs = PackedColorArray()
	_indices = PackedInt32Array()
	_traits = {}


## Vrai si le lot est vide.
func vide() -> bool:
	return _indices.is_empty() and _traits.is_empty()


func _segments(couleur: Color, largeur: float, antialiase: bool) -> PackedVector2Array:
	return _traits.get(largeur, {}).get(antialiase, {}).get(couleur, PackedVector2Array())


func _ranger(couleur: Color, largeur: float, antialiase: bool, segments: PackedVector2Array) -> void:
	if not _traits.has(largeur):
		_traits[largeur] = {}
	if not _traits[largeur].has(antialiase):
		_traits[largeur][antialiase] = {}
	_traits[largeur][antialiase][couleur] = segments


static func _cercle(centre: Vector2, rayon: float, debut: float, fin: float, nombre: int,
		bornes := false) -> PackedVector2Array:
	var points := PackedVector2Array()
	var total := nombre + 1 if bornes else nombre
	for i in total:
		points.append(centre + Vector2.from_angle(debut + (fin - debut) * i / nombre) * rayon)
	return points
