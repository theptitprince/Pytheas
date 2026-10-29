# ETDEL © 2026 — masque des terres de la zone pour l'abri des vagues de la vue 3D (0.15.1, affichage seul)
#
# Image (une composante, 1 : terre) des polygones des terres publiées (message zone : côtes, îles, roches, jetées,
# terre-pleins), remplie ligne par ligne (balayage, règle pair-impair) ; les shaders de la mer remontent le vent dans ce
# masque pour trouver le fetch (vue3d/vagues.gdshaderinc). Pas de l'image : la plus grande dimension de la zone sur
# TAILLE_MAX pixels, au moins PAS_MIN m (une jetée de 30 m reste marquée). Hors de la zone : mer ouverte.
# Fetch effectif en un point (méthode du Shore Protection Manual, 1984, § 3-V : moyenne des fetchs radiaux de ±45° autour
# du vent, pondérés par cos²) : neuf rayons de −40° à +40° ; un rayon qui sort du masque sans toucher terre vaut
# FETCH_LARGE (haute mer, ESTIME : la mer du vent y est établie).
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")

const TAILLE_MAX := 1024
const PAS_MIN := 12.0              # m
const MARGE := 200.0               # m autour des terres
const FETCH_LARGE := 500000.0      # m

var image: Image
var texture: ImageTexture
## Coin Sud-Ouest (e, n) et taille (m) de l'image dans le plan de calcul.
var origine := Vector2.ZERO
var taille := Vector2.ONE
var pas := PAS_MIN


## Construit le masque des terres d'une zone ; faux s'il n'y a aucune terre.
func construire(terres: Array) -> bool:
	var e_min := INF
	var e_max := -INF
	var n_min := INF
	var n_max := -INF
	var polygones: Array[PackedVector2Array] = []
	for terre: Protocole.Terre in terres:
		if terre == null or terre.n.size() < 3 or terre.n.size() != terre.e.size():
			continue
		var poly := PackedVector2Array()
		for i in terre.n.size():
			poly.append(Vector2(terre.e[i], terre.n[i]))
			e_min = minf(e_min, terre.e[i])
			e_max = maxf(e_max, terre.e[i])
			n_min = minf(n_min, terre.n[i])
			n_max = maxf(n_max, terre.n[i])
		polygones.append(poly)
	if polygones.is_empty():
		return false
	origine = Vector2(e_min - MARGE, n_min - MARGE)
	var etendue := Vector2(e_max - e_min, n_max - n_min) + Vector2(2.0 * MARGE, 2.0 * MARGE)
	pas = maxf(maxf(etendue.x, etendue.y) / TAILLE_MAX, PAS_MIN)
	var largeur := clampi(int(ceil(etendue.x / pas)), 2, TAILLE_MAX)
	var hauteur := clampi(int(ceil(etendue.y / pas)), 2, TAILLE_MAX)
	taille = Vector2(largeur * pas, hauteur * pas)
	image = Image.create(largeur, hauteur, false, Image.FORMAT_R8)
	image.fill(Color(0.0, 0.0, 0.0))
	for poly in polygones:
		_remplir(poly, largeur, hauteur)
	texture = ImageTexture.create_from_image(image)
	return true


## Remplissage d'un polygone : pour chaque ligne de pixels (n au centre du pixel), intersections avec les côtés,
## triées, segments pair-impair remplis.
func _remplir(poly: PackedVector2Array, largeur: int, hauteur: int) -> void:
	var nb := poly.size()
	var bas := INF
	var haut := -INF
	for p in poly:
		bas = minf(bas, p.y)
		haut = maxf(haut, p.y)
	var ligne_min := clampi(int(floor((bas - origine.y) / pas)), 0, hauteur - 1)
	var ligne_max := clampi(int(ceil((haut - origine.y) / pas)), 0, hauteur - 1)
	for ligne in range(ligne_min, ligne_max + 1):
		var y := origine.y + (ligne + 0.5) * pas
		var xs := PackedFloat64Array()
		for i in nb:
			var a := poly[i]
			var b := poly[(i + 1) % nb]
			if (a.y <= y and b.y > y) or (b.y <= y and a.y > y):
				xs.append(a.x + (y - a.y) / (b.y - a.y) * (b.x - a.x))
		xs.sort()
		var k := 0
		while k + 1 < xs.size():
			var c0 := clampi(int(round((xs[k] - origine.x) / pas)), 0, largeur)
			var c1 := clampi(int(round((xs[k + 1] - origine.x) / pas)), 0, largeur)
			if c1 > c0:
				# Ligne 0 de l'image au Sud (n_min) : la coordonnée v des shaders croît vers le Nord.
				image.fill_rect(Rect2i(c0, ligne, c1 - c0, 1), Color(1.0, 0.0, 0.0))
			k += 2


## Vrai si le point (e, n) est à terre dans le masque (essais).
func terre(e: float, n: float) -> bool:
	if image == null:
		return false
	var c := int(floor((e - origine.x) / pas))
	var l := int(floor((n - origine.y) / pas))
	if c < 0 or l < 0 or c >= image.get_width() or l >= image.get_height():
		return false
	return image.get_pixel(c, l).r > 0.5


## Fetch effectif (m) au point (e, n) pour un vent venant de `direction` (rad, grille) : moyenne pondérée par cos² des
## fetchs radiaux de −40° à +40° (pas de 10°).
func fetch_effectif(e: float, n: float, direction: float) -> float:
	if image == null:
		return FETCH_LARGE
	var somme := 0.0
	var poids := 0.0
	for k in range(-4, 5):
		var ecart := deg_to_rad(10.0 * k)
		var w := cos(ecart) * cos(ecart)
		somme += w * fetch_radial(e, n, direction + ecart)
		poids += w
	return somme / poids


## Distance (m) sur l'eau du point (e, n) jusqu'à la terre dans la direction `direction` (rad, grille, d'où vient le
## vent) ; FETCH_LARGE si le rayon sort du masque sans toucher terre.
func fetch_radial(e: float, n: float, direction: float) -> float:
	var sens := Vector2(sin(direction), cos(direction))
	var d := pas
	var limite := (taille.length() + (Vector2(e, n) - origine - 0.5 * taille).length()) + pas
	while d < limite:
		var c := int(floor((e + sens.x * d - origine.x) / pas))
		var l := int(floor((n + sens.y * d - origine.y) / pas))
		if c < 0 or l < 0 or c >= image.get_width() or l >= image.get_height():
			if (c < 0 and sens.x <= 0.0) or (l < 0 and sens.y <= 0.0) or (c >= image.get_width() and sens.x >= 0.0) 					or (l >= image.get_height() and sens.y >= 0.0):
				return FETCH_LARGE
		elif image.get_pixel(c, l).r > 0.5:
			return d
		d += pas
	return FETCH_LARGE
