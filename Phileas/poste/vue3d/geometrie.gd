# ETDEL © 2026 — géométrie de la vue 3D : prismes, troncs de cône, boîtes, toits, terres en pente, rubans
#
# Fonctions pures (maillages Godot) partagées par la passerelle 3D (poste/passerelle_3d.gd), le décor de la zone
# (poste/vue3d/decor_zone.gd) et la timonerie (poste/vue3d/timonerie.gd). Plan horizontal de la scène : (X, Z) =
# (e, −n) ; hauteur Y. Godot : faces avant dans le sens des aiguilles d'une montre vues de face (_triangle).
# Terres en pente (J8) : anneaux intérieurs décalés du trait de côte (Geometry2D.offset_polygon) à des distances
# croissantes, points intérieurs en grille au-delà du dernier anneau, triangulation de Delaunay gardant les triangles
# dans le polygone ; hauteur selon la distance au rivage, h = base + (altitude − base)·(1 − exp(−d/D)), D le profil du
# genre de terre, modulé par un bruit de valeur déterministe (falaises et plages alternent) ; jupe verticale sous l'eau
# le long du rivage. Choix de rendu (ESTIME) : aucune donnée de relief réelle.
extends RefCounted


## Prisme droit d'un polygone simple du plan horizontal (points (X, Z) de la scène), de `bas` à `haut` (Y) : dessus
## triangulé et parois ; null si le polygone n'est pas triangulable.
static func prisme(contour: PackedVector2Array, bas: float, haut: float, avec_dessus := true) -> ArrayMesh:
	var triangles := Geometry2D.triangulate_polygon(contour)
	if triangles.is_empty():
		return null
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	if avec_dessus:
		for k in range(0, triangles.size(), 3):
			var a := contour[triangles[k]]
			var b := contour[triangles[k + 1]]
			var c := contour[triangles[k + 2]]
			_triangle(surface, Vector3(a.x, haut, a.y), Vector3(b.x, haut, b.y), Vector3(c.x, haut, c.y), Vector3.UP)
	parois(surface, contour, bas, haut)
	return surface.commit()


## 0.19.0 (J11) : prisme d'une terre à trous : dessus des triangles donnés (indices dans les sommets du contour puis des
## trous, calculés par l'atelier de zones), parois du contour (vers l'extérieur) et des trous (vers l'eau des bassins).
static func prisme_triangles(sommets: PackedVector2Array, triangles: PackedInt32Array,
		anneaux: Array[PackedVector2Array], bas: float, haut: float) -> ArrayMesh:
	if triangles.is_empty() or anneaux.is_empty():
		return null
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(0, triangles.size() - 2, 3):
		var a := sommets[triangles[k]]
		var b := sommets[triangles[k + 1]]
		var c := sommets[triangles[k + 2]]
		_triangle(surface, Vector3(a.x, haut, a.y), Vector3(b.x, haut, b.y), Vector3(c.x, haut, c.y), Vector3.UP)
	for i in anneaux.size():
		parois(surface, anneaux[i], bas, haut, i > 0)
	return surface.commit()


## Parois verticales d'un contour fermé, normales vers l'extérieur (vers l'intérieur pour un trou, `interieur`).
static func parois(surface: SurfaceTool, contour: PackedVector2Array, bas: float, haut: float,
		interieur := false) -> void:
	var nombre := contour.size()
	for i in nombre:
		var a := contour[i]
		var b := contour[(i + 1) % nombre]
		var arete := b - a
		if arete.length() <= 0.0:
			continue
		var normale := Vector2(arete.y, -arete.x).normalized()
		var milieu := (a + b) * 0.5
		if Geometry2D.is_point_in_polygon(milieu + normale * minf(0.01 * arete.length(), 0.05), contour) != interieur:
			normale = -normale
		var n3 := Vector3(normale.x, 0.0, normale.y)
		var a_bas := Vector3(a.x, bas, a.y)
		var b_bas := Vector3(b.x, bas, b.y)
		var a_haut := Vector3(a.x, haut, a.y)
		var b_haut := Vector3(b.x, haut, b.y)
		_triangle(surface, a_bas, b_bas, b_haut, n3)
		_triangle(surface, a_bas, b_haut, a_haut, n3)


## Triangle ajouté avec la normale `normale`, dans l'ordre qui le rend visible de ce côté.
static func _triangle(surface: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, normale: Vector3) -> void:
	if (b - a).cross(c - a).dot(normale) > 0.0:
		var t := b
		b = c
		c = t
	for sommet: Vector3 in [a, b, c]:
		surface.set_normal(normale)
		surface.add_vertex(sommet)


## Tronc de cône vertical (rayons en bas et en haut), de `bas` à `haut`.
static func cylindre(rayon_bas: float, rayon_haut: float, bas: float, haut: float, segments := 12) -> ArrayMesh:
	var maillage := CylinderMesh.new()
	maillage.bottom_radius = rayon_bas
	maillage.top_radius = rayon_haut
	maillage.height = maxf(haut - bas, 0.01)
	maillage.radial_segments = segments
	maillage.rings = 1
	var resultat := ArrayMesh.new()
	var tableaux := maillage.get_mesh_arrays()
	var sommets: PackedVector3Array = tableaux[Mesh.ARRAY_VERTEX]
	var decalage := Vector3(0.0, 0.5 * (bas + haut), 0.0)
	for i in sommets.size():
		sommets[i] = sommets[i] + decalage
	tableaux[Mesh.ARRAY_VERTEX] = sommets
	resultat.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
	return resultat


static func boite(x: float, z: float, y: float) -> BoxMesh:
	var maillage := BoxMesh.new()
	maillage.size = Vector3(x, y, z)
	return maillage


static func sphere(rayon: float, segments := 12) -> SphereMesh:
	var maillage := SphereMesh.new()
	maillage.radius = rayon
	maillage.height = 2.0 * rayon
	maillage.radial_segments = segments
	maillage.rings = maxi(segments / 2, 4)
	return maillage


## Toit à deux pans sur un rectangle centré à l'origine (longueur selon Z, largeur selon X), de l'égout à `bas` au
## faîtage à `haut` ; pignons fermés.
static func toit(largeur: float, longueur: float, bas: float, haut: float) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w := 0.5 * largeur
	var l := 0.5 * longueur
	var pente_g := Vector3(-(haut - bas), w, 0.0).normalized()
	var pente_d := Vector3(haut - bas, w, 0.0).normalized()
	for s: float in [-1.0, 1.0]:
		var normale := pente_g if s < 0.0 else pente_d
		var e0 := Vector3(s * w, bas, -l)
		var e1 := Vector3(s * w, bas, l)
		var f0 := Vector3(0.0, haut, -l)
		var f1 := Vector3(0.0, haut, l)
		_triangle(surface, e0, e1, f1, normale)
		_triangle(surface, e0, f1, f0, normale)
		# Pignon.
		var n_pignon := Vector3(0.0, 0.0, s)
		_triangle(surface, Vector3(-w, bas, s * l), Vector3(w, bas, s * l), Vector3(0.0, haut, s * l), n_pignon)
	return surface.commit()


## Pyramide à `cotes` faces (flèche de clocher), base de rayon `rayon` à `bas`, pointe à `haut`.
static func fleche(rayon: float, bas: float, haut: float, cotes := 8) -> ArrayMesh:
	return cylindre(rayon, 0.0, bas, haut, cotes)


## Polygone subdivisé : aucun côté plus long que `pas` (fermé : le dernier point rejoint le premier).
static func subdiviser(contour: PackedVector2Array, pas: float) -> PackedVector2Array:
	var resultat := PackedVector2Array()
	var nombre := contour.size()
	for i in nombre:
		var a := contour[i]
		var b := contour[(i + 1) % nombre]
		var morceaux := maxi(ceili(a.distance_to(b) / pas), 1)
		for k in morceaux:
			resultat.append(a.lerp(b, float(k) / morceaux))
	return resultat


## Bruit de valeur déterministe (0 à 1) du plan, grille de pas 1.
static func bruit(x: float, y: float) -> float:
	var ix := floori(x)
	var iy := floori(y)
	var fx := x - ix
	var fy := y - iy
	var ux := fx * fx * (3.0 - 2.0 * fx)
	var uy := fy * fy * (3.0 - 2.0 * fy)
	var a := _hachage(ix, iy)
	var b := _hachage(ix + 1, iy)
	var c := _hachage(ix, iy + 1)
	var d := _hachage(ix + 1, iy + 1)
	return lerpf(lerpf(a, b, ux), lerpf(c, d, ux), uy)


static func _hachage(x: int, y: int) -> float:
	var h := (x * 374761393 + y * 668265263) & 0xFFFFFFFF
	h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
	h = h ^ (h >> 16)
	return float(h & 0xFFFF) / 65535.0


## Terre en pente d'un polygone (points (X, Z) de la scène) : hauteur `base` au rivage, `altitude` à l'intérieur,
## profil exponentiel de longueur `profil` (m), rugosité `rugosite` (0 : régulier, 1 : chaos de roches) ; jupe jusqu'à
## `fond` m sous le rivage. null si le polygone est dégénéré.
static func terre_en_pente(contour: PackedVector2Array, base: float, altitude: float, profil: float,
		rugosite := 0.3, fond := -4.0) -> ArrayMesh:
	if contour.size() < 3 or Geometry2D.triangulate_polygon(contour).is_empty():
		return null
	var points := PackedVector2Array()
	var hauteurs := PackedFloat32Array()
	var cote := subdiviser(contour, clampf(profil * 0.3, 8.0, 30.0))
	for p in cote:
		points.append(p)
		hauteurs.append(base)
	var interieurs: Array[PackedVector2Array] = []
	for facteur: float in [0.06, 0.16, 0.35, 0.65, 1.1, 1.8, 2.8]:
		var d := profil * facteur
		var anneaux := Geometry2D.offset_polygon(contour, -d, Geometry2D.JOIN_ROUND)
		if anneaux.is_empty():
			break
		interieurs.clear()
		for anneau: PackedVector2Array in anneaux:
			if anneau.size() < 3:
				continue
			interieurs.append(anneau)
			for p in subdiviser(anneau, clampf(d * 0.5, 10.0, 160.0)):
				points.append(p)
				hauteurs.append(_hauteur(p, d, base, altitude, profil, rugosite))
	# Grille à l'intérieur du dernier anneau.
	var boite := Rect2(contour[0], Vector2.ZERO)
	for p in contour:
		boite = boite.expand(p)
	var pas := clampf(profil * 1.2, 40.0, 220.0)
	var dernier := profil * 2.8
	var y := boite.position.y + 0.5 * pas
	while y < boite.end.y:
		var x := boite.position.x + 0.5 * pas
		while x < boite.end.x:
			var p := Vector2(x, y)
			for anneau in interieurs:
				if Geometry2D.is_point_in_polygon(p, anneau):
					points.append(p)
					hauteurs.append(_hauteur(p, dernier * 1.3, base, altitude, profil, rugosite))
					break
			x += pas
		y += pas
	# Sommets calés sur 0,5 m : en flottants simples, des points presque alignés (côtés longs subdivisés, hors des axes
	# du plan) font tourner sans fin triangulate_delaunay de Godot 4.7.2 (zone d'essai en Lambert Manche).
	for i in points.size():
		points[i] = points[i].snapped(Vector2(0.5, 0.5))
	var indices := Geometry2D.triangulate_delaunay(points)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var sommets := PackedVector3Array()
	sommets.resize(points.size())
	for i in points.size():
		sommets[i] = Vector3(points[i].x, hauteurs[i], points[i].y)
	var normales := PackedVector3Array()
	normales.resize(points.size())
	var gardes := PackedInt32Array()
	for k in range(0, indices.size(), 3):
		var ia := indices[k]
		var ib := indices[k + 1]
		var ic := indices[k + 2]
		var a := points[ia]
		var b := points[ib]
		var c := points[ic]
		if not Geometry2D.is_point_in_polygon((a + b + c) / 3.0, contour) \
				or not Geometry2D.is_point_in_polygon((a + b) * 0.5, contour) \
				or not Geometry2D.is_point_in_polygon((b + c) * 0.5, contour) \
				or not Geometry2D.is_point_in_polygon((c + a) * 0.5, contour):
			continue
		var n := (sommets[ib] - sommets[ia]).cross(sommets[ic] - sommets[ia])
		if n.y < 0.0:
			n = -n
		else:
			var t := ib
			ib = ic
			ic = t
		normales[ia] += n
		normales[ib] += n
		normales[ic] += n
		gardes.append_array([ia, ib, ic])
	if gardes.is_empty():
		return null
	for i in sommets.size():
		surface.set_normal(normales[i].normalized() if normales[i].length() > 0.0 else Vector3.UP)
		surface.add_vertex(sommets[i])
	for i in gardes:
		surface.add_index(i)
	var maillage := surface.commit()
	# Jupe verticale sous le rivage (pas de jour entre la terre et la mer, courbure comprise).
	var jupe := SurfaceTool.new()
	jupe.begin(Mesh.PRIMITIVE_TRIANGLES)
	parois(jupe, contour, fond, base)
	jupe.commit(maillage)
	return maillage


static func _hauteur(p: Vector2, d: float, base: float, altitude: float, profil: float, rugosite: float) -> float:
	# Profil plus ou moins raide selon le lieu (falaises, pentes douces), relief adouci à l'intérieur.
	var variation := bruit(p.x / 700.0, p.y / 700.0)
	var longueur := profil * (0.45 + 1.1 * variation)
	var h := base + (altitude - base) * (1.0 - exp(-d / maxf(longueur, 1.0)))
	var ondulation := (bruit(p.x / 900.0 + 13.0, p.y / 900.0) - 0.5) * 0.25 * (altitude - base) 			+ (bruit(p.x / 300.0 + 5.0, p.y / 300.0) - 0.5) * 0.08 * (altitude - base)
	var chaos := (bruit(p.x / 9.0, p.y / 9.0) - 0.5) * rugosite * (altitude - base) * 1.2
	return maxf(h + ondulation * clampf(d / profil, 0.0, 1.0) + chaos, base)


## Ruban le long d'une polyligne (points (X, Z)) : largeur vers l'extérieur du polygone `contour` (ressac), UV.x de 0
## (rivage) à 1 (large), UV.y = distance le long (m), alpha = `intensite`, posé à `hauteur`.
static func ruban_rivage(contour: PackedVector2Array, largeur: float, hauteur: float, intensite: float) -> ArrayMesh:
	var points := subdiviser(contour, 15.0)
	var nombre := points.size()
	if nombre < 3:
		return null
	# Sens du dehors : essai au milieu du plus long côté (polygone orienté de façon cohérente).
	var signe := 1.0
	var plus_long := 0
	for i in contour.size():
		if contour[i].distance_to(contour[(i + 1) % contour.size()]) 				> contour[plus_long].distance_to(contour[(plus_long + 1) % contour.size()]):
			plus_long = i
	var a0 := contour[plus_long]
	var b0 := contour[(plus_long + 1) % contour.size()]
	var t0 := (b0 - a0).normalized()
	if Geometry2D.is_point_in_polygon((a0 + b0) * 0.5 + Vector2(-t0.y, t0.x) * 0.5, contour):
		signe = -1.0
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var longueur := 0.0
	var precedent := PackedVector3Array()
	var u_precedent := 0.0
	for i in nombre + 1:
		var p := points[i % nombre]
		var avant := points[(i - 1 + nombre) % nombre]
		var apres := points[(i + 1) % nombre]
		var tangente := (apres - avant).normalized()
		var normale := Vector2(-tangente.y, tangente.x) * signe
		if i > 0:
			longueur += p.distance_to(points[(i - 1) % nombre])
		var interieur := Vector3(p.x, hauteur, p.y)
		var dehors := p + normale * largeur
		var exterieur := Vector3(dehors.x, hauteur, dehors.y)
		if i > 0:
			var quad := [precedent[0], precedent[1], exterieur, interieur]
			var uvs := [Vector2(0.0, u_precedent), Vector2(1.0, u_precedent), Vector2(1.0, longueur),
					Vector2(0.0, longueur)]
			for j: int in [0, 1, 2, 0, 2, 3]:
				surface.set_color(Color(1.0, 1.0, 1.0, intensite))
				surface.set_uv(uvs[j])
				surface.set_normal(Vector3.UP)
				surface.add_vertex(quad[j])
		precedent = PackedVector3Array([interieur, exterieur])
		u_precedent = longueur
	return surface.commit()
