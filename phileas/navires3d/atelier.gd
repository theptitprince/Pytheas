# ETDEL © 2026 — atelier des navires 3D : géométrie accumulée par matériau et niveau de détail, primitives usuelles
#
# Toutes les primitives prennent leurs points dans le repère du navire (§ 4.7) : x vers l'avant depuis le milieu de
# Lpp, y vers tribord, z vers le haut depuis la flottaison (attention : z monte, contrairement au repère de calcul). Le
# passage au repère local Godot du modèle (X tribord, Y haut, Z arrière ; avant vers −Z) est fait une seule fois, par
# `p()`, en ajoutant chaque sommet.
#
# La géométrie est rangée en lots (matériau, niveau de détail) : un lot devient un seul MeshInstance3D, ce qui garde
# le nombre d'objets dessinés bas (quelques dizaines par navire) malgré des milliers de pièces. Niveaux de détail :
# DETAIL_TOUJOURS (silhouette : coque, superstructures, cheminée), DETAIL_MOYEN (mâts, embarcations, grues,
# tuyautages, vus jusqu'à PORTEE_MOYEN), DETAIL_FIN (garde-corps, bittes, petits apparaux, vus jusqu'à PORTEE_FIN).
#
# Matériaux (noms de lots, voir navire_3d.gd) : "coque" (livrée par la hauteur, coque.gdshader), "peinture" (couleur
# des sommets), "facade" (murs à fenêtres : couleur des sommets et paramètres des fenêtres en UV/UV2,
# facade.gdshader), "metal" (peinture plus brillante), "verre" (lanternes).
#
# Ordre des sommets : Godot dessine la face avant d'un triangle dont les sommets tournent dans le sens des aiguilles
# d'une montre vus de face ; chaque triangle est remis dans cet ordre d'après la normale voulue (`_tri`).
#
# Registre des pièces (essais de cohérence géométrique seulement, `registre_actif`, éteint en service : aucun coût) :
# chaque appel de premier niveau d'une primitive (boite, cylindre, ellipsoide, prisme, plancher, barre, tube,
# garde_corps) et chaque quad ou tri brut appelé directement devient une pièce {nom, primitive, min, max, materiau,
# detail, sommets (ses triangles, repère navire ; pas pour la coque), bouts (barre, cylindre, boîte : [bas de l'axe,
# haut de l'axe, demi-section ; boîte : tournée ou inclinée])} (boîte englobante de ses sommets, repère navire) ; les appels imbriqués (la barre
# d'un garde-corps) restent dans la pièce de leur appelant. `debut_piece(nom)` … `fin_piece()` regroupent tout ce qui est dessiné entre les deux
# (la coque maillée, par exemple) en une seule pièce. `etiquette` préfixe le nom des pièces suivantes.
extends RefCounted

const DETAIL_TOUJOURS := 0
const DETAIL_MOYEN := 1
const DETAIL_FIN := 2
## m : portée de vue des niveaux de détail (choix d'affichage : un garde-corps de 4 cm n'est plus visible au-delà de
## quelques centaines de mètres, un mât ou une embarcation au-delà de quelques kilomètres).
const PORTEE_MOYEN := 4000.0
const PORTEE_FIN := 900.0


class Lot:
	var sommets := PackedVector3Array()
	var normales := PackedVector3Array()
	var couleurs := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()


var lots := {}                       # "materiau|detail" → Lot
var couleur := Color.WHITE           # couleur des sommets ajoutés
var materiau := "peinture"
var detail := DETAIL_TOUJOURS
var uv := Vector2.ZERO               # paramètres des fenêtres (facade) : pas des ponts, base
var uv2 := Vector2.ZERO              # étendue des fenêtres le long du mur
var segments_min := 6                # segments d'un cylindre au niveau de rendu le plus bas
var finesse := 1.0                   # multiplicateur du nombre de segments (niveau de rendu)
var etiquette := ""                  # nom des pièces suivantes (registre)
var registre_actif := false          # essais seulement : registre des pièces
var pieces: Array[Dictionary] = []   # registre : {nom, primitive, min, max, materiau, detail, sommets, bouts}
var _profondeur := 0                 # registre : profondeur d'appel (seul le premier niveau est une pièce)
var _piece_ouverte := ""             # registre : nom de la pièce ouverte par debut_piece
var _depart := {}                    # registre : nombre de sommets de chaque lot au début de la pièce en cours


## Point du repère navire (x avant, y tribord, z haut) dans le repère local Godot du modèle.
static func p(x: float, y: float, z: float) -> Vector3:
	return Vector3(y, z, -x)


## Vecteur du repère navire dans le repère local Godot (même application que p).
static func v(x: float, y: float, z: float) -> Vector3:
	return Vector3(y, z, -x)


## Réglage courant : couleur, matériau et niveau de détail des pièces suivantes.
func regler(couleur_piece: Color, materiau_piece := "peinture", detail_piece := DETAIL_TOUJOURS) -> void:
	couleur = couleur_piece
	materiau = materiau_piece
	detail = detail_piece


func _lot() -> Lot:
	var cle := "%s|%d" % [materiau, detail]
	if not lots.has(cle):
		lots[cle] = Lot.new()
	return lots[cle]


func segments(n: int) -> int:
	return maxi(roundi(n * finesse), segments_min)


# --- Registre des pièces (essais) -------------------------------------------------------------------------------

## Entrée d'une primitive : vrai si elle ouvre une pièce (premier niveau, registre actif).
func _entrer() -> bool:
	if not registre_actif:
		return false
	_profondeur += 1
	if _profondeur > 1:
		return false
	_depart.clear()
	for cle: String in lots:
		_depart[cle] = (lots[cle] as Lot).sommets.size()
	return true


## Sortie d'une primitive : enregistre la pièce qu'elle avait ouverte ; `bouts` : axe de la primitive (registre).
func _sortir(ouverte: bool, primitive: String, bouts := []) -> void:
	if not registre_actif:
		return
	_profondeur -= 1
	if ouverte:
		_enregistrer(etiquette if not etiquette.is_empty() else primitive, primitive, bouts)


func _enregistrer(nom: String, primitive: String, bouts := []) -> void:
	var bas := Vector3(INF, INF, INF)
	var haut := -bas
	var cle_piece := ""
	var triangles := PackedVector3Array()
	for cle: String in lots:
		var sommets := (lots[cle] as Lot).sommets
		for i in range(int(_depart.get(cle, 0)), sommets.size()):
			var q := sommets[i]
			var navire := Vector3(-q.z, q.x, q.y)          # local Godot → navire (inverse de p)
			bas = bas.min(navire)
			haut = haut.max(navire)
			cle_piece = cle
			if nom != "coque":
				triangles.append(navire)
	if bas.x == INF:
		return
	var parties := cle_piece.split("|")
	pieces.append({"nom": nom, "primitive": primitive, "min": bas, "max": haut, "materiau": parties[0],
			"detail": int(parties[1]), "sommets": triangles, "bouts": bouts})


## Ouvre une pièce nommée : tout ce qui est dessiné jusqu'à fin_piece() en fait partie (registre).
func debut_piece(nom: String) -> void:
	if not registre_actif:
		return
	_piece_ouverte = nom
	_entrer()


func fin_piece() -> void:
	if not registre_actif:
		return
	_profondeur -= 1
	if _profondeur == 0:
		_enregistrer(_piece_ouverte, "piece")
	_piece_ouverte = ""


# --- Triangles (repère local Godot) ---------------------------------------------------------------------------------

## Triangle de normales par sommet (lisse) ; l'ordre est réglé sur la moyenne des normales.
func tri_lisse(a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3) -> void:
	var ouverte := registre_actif and _entrer()
	_tri_lisse(a, b, c, na, nb, nc)
	if registre_actif:
		_sortir(ouverte, "tri_lisse")


func _tri_lisse(a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3) -> void:
	var lot := _lot()
	var face := (b - a).cross(c - a)
	if face.dot(na + nb + nc) > 0.0:
		var t := b
		b = c
		c = t
		var tn := nb
		nb = nc
		nc = tn
	lot.sommets.append_array([a, b, c])
	lot.normales.append_array([na, nb, nc])
	for _i in 3:
		lot.couleurs.append(couleur)
		lot.uv.append(uv)
		lot.uv2.append(uv2)


## Triangle plat, visible du côté de `normale` (repère local Godot) ; normale nulle : celle de l'ordre a, b, c.
func tri(a: Vector3, b: Vector3, c: Vector3, normale := Vector3.ZERO) -> void:
	var ouverte := registre_actif and _entrer()
	_tri(a, b, c, normale)
	if registre_actif:
		_sortir(ouverte, "tri")


func _tri(a: Vector3, b: Vector3, c: Vector3, normale := Vector3.ZERO) -> void:
	var n := (b - a).cross(c - a)
	if n.length_squared() < 1e-12:
		return
	n = n.normalized()
	if normale != Vector3.ZERO and n.dot(normale) < 0.0:
		n = -n
	# Godot : face avant dans le sens des aiguilles d'une montre vue de face : (b − a) × (c − a) opposé à la normale.
	_tri_lisse(a, b, c, n, n, n)


## Quadrilatère plat a, b, c, d (dans l'ordre du tour), visible du côté de `normale`.
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, normale := Vector3.ZERO) -> void:
	var ouverte := registre_actif and _entrer()
	_quad(a, b, c, d, normale)
	if registre_actif:
		_sortir(ouverte, "quad")


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, normale := Vector3.ZERO) -> void:
	if normale == Vector3.ZERO:
		normale = (b - a).cross(c - a) + (c - a).cross(d - a)
	_tri(a, b, c, normale)
	_tri(a, c, d, normale)


# --- Primitives (repère navire) ---------------------------------------------------------------------------------

## Boîte de centre (x, y, z), de dimensions (longueur selon x, largeur selon y, hauteur selon z), tournée de `cap`
## (rad, autour de la verticale, > 0 vers tribord) et inclinée de `assiette` (rad, autour de y, > 0 l'avant monte).
func boite(centre: Vector3, taille: Vector3, cap := 0.0, assiette := 0.0, dessous := true) -> void:
	var ouverte := registre_actif and _entrer()
	_boite(centre, taille, cap, assiette, dessous)
	if registre_actif:
		var axe := Vector3(-sin(assiette) * cos(cap), -sin(assiette) * sin(cap), cos(assiette)) * 0.5 * taille.z
		_sortir(ouverte, "boite", [centre - axe, centre + axe, 0.5 * minf(taille.x, taille.y),
				absf(cap) > 1e-6 or absf(assiette) > 1e-6])


func _boite(centre: Vector3, taille: Vector3, cap := 0.0, assiette := 0.0, dessous := true) -> void:
	var base := Basis(Vector3.UP, -cap) * Basis(Vector3.RIGHT, assiette)
	var c := p(centre.x, centre.y, centre.z)
	var demi := Vector3(taille.y, taille.z, taille.x) * 0.5          # (X, Y, Z) locaux
	var axes := [base.x * demi.x, base.y * demi.y, base.z * demi.z]
	for k in 3:
		for signe: float in [-1.0, 1.0]:
			if k == 1 and signe < 0.0 and not dessous:
				continue
			var n: Vector3 = axes[k] * signe
			var u: Vector3 = axes[(k + 1) % 3]
			var w: Vector3 = axes[(k + 2) % 3]
			var o := c + n
			_quad(o - u - w, o + u - w, o + u + w, o - u + w, n)


## Cylindre (tronc de cône) de l'axe a → b (repère navire), rayons ra en a et rb en b ; bouchons plats.
func cylindre(a: Vector3, b: Vector3, ra: float, rb: float, n: int = 12, bouchons := true) -> void:
	var ouverte := registre_actif and _entrer()
	_cylindre(a, b, ra, rb, n, bouchons)
	if registre_actif:
		_sortir(ouverte, "cylindre", [a, b, maxf(ra, rb)])


func _cylindre(a: Vector3, b: Vector3, ra: float, rb: float, n: int = 12, bouchons := true) -> void:
	var pa := p(a.x, a.y, a.z)
	var pb := p(b.x, b.y, b.z)
	var axe := pb - pa
	if axe.length() < 1e-6:
		return
	var z := axe.normalized()
	var x := z.cross(Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).normalized()
	var y := z.cross(x)
	var m := segments(n)
	var pente := (ra - rb) / axe.length()
	for i in m:
		var t0 := TAU * i / m
		var t1 := TAU * (i + 1) / m
		var d0 := x * cos(t0) + y * sin(t0)
		var d1 := x * cos(t1) + y * sin(t1)
		var n0 := (d0 + z * pente).normalized()
		var n1 := (d1 + z * pente).normalized()
		_tri_lisse(pa + d0 * ra, pb + d0 * rb, pb + d1 * rb, n0, n0, n1)
		_tri_lisse(pa + d0 * ra, pb + d1 * rb, pa + d1 * ra, n0, n1, n1)
		if bouchons:
			if rb > 0.0:
				_tri(pb, pb + d0 * rb, pb + d1 * rb, z)
			if ra > 0.0:
				_tri(pa, pa + d1 * ra, pa + d0 * ra, -z)


## Ellipsoïde de centre c et de demi-axes (selon x, y, z du navire), incliné de `assiette` (rad, > 0 l'avant monte) ;
## `z_min` (relatif au centre, avant inclinaison) coupe le bas : coque d'embarcation.
func ellipsoide(c: Vector3, demi: Vector3, n: int = 12, anneaux: int = 6, assiette := 0.0,
		z_min := -INF) -> void:
	var ouverte := registre_actif and _entrer()
	_ellipsoide(c, demi, n, anneaux, assiette, z_min)
	if registre_actif:
		_sortir(ouverte, "ellipsoide")


func _ellipsoide(c: Vector3, demi: Vector3, n: int = 12, anneaux: int = 6, assiette := 0.0,
		z_min := -INF) -> void:
	var m := segments(n)
	var r := maxi(roundi(anneaux * finesse), 3)
	var ca := cos(assiette)
	var sa := sin(assiette)
	for j in r:
		var a0 := PI * j / r - PI / 2.0
		var a1 := PI * (j + 1) / r - PI / 2.0
		for i in m:
			var t0 := TAU * i / m
			var t1 := TAU * (i + 1) / m
			var pts := []
			var nrm := []
			for e: Array in [[a0, t0], [a1, t0], [a1, t1], [a0, t1]]:
				var u := Vector3(cos(e[0]) * cos(e[1]), cos(e[0]) * sin(e[1]), sin(e[0]))
				var q := Vector3(demi.x * u.x, demi.y * u.y, maxf(demi.z * u.z, z_min))
				var g := Vector3(u.x / maxf(demi.x, 1e-3), u.y / maxf(demi.y, 1e-3), u.z / maxf(demi.z, 1e-3))
				if demi.z * u.z < z_min:
					g = Vector3(0.0, 0.0, -1.0)
				q = Vector3(q.x * ca - q.z * sa, q.y, q.x * sa + q.z * ca)
				g = Vector3(g.x * ca - g.z * sa, g.y, g.x * sa + g.z * ca)
				pts.append(p(c.x + q.x, c.y + q.y, c.z + q.z))
				nrm.append(v(g.x, g.y, g.z).normalized())
			_tri_lisse(pts[0], pts[1], pts[2], nrm[0], nrm[1], nrm[2])
			_tri_lisse(pts[0], pts[2], pts[3], nrm[0], nrm[2], nrm[3])


## Prisme vertical d'un contour (points (x, y) du navire, polygone simple), de z = bas à z = haut ; dessus et dessous
## facultatifs. Murs plats (une normale par face).
func prisme(contour: PackedVector2Array, bas: float, haut: float, dessus := true, dessous := false) -> void:
	var ouverte := registre_actif and _entrer()
	_prisme(contour, bas, haut, dessus, dessous)
	if registre_actif:
		_sortir(ouverte, "prisme")


func _prisme(contour: PackedVector2Array, bas: float, haut: float, dessus := true, dessous := false) -> void:
	var nombre := contour.size()
	if nombre < 3:
		return
	var sens := _sens(contour)
	for i in nombre:
		var a := contour[i]
		var b := contour[(i + 1) % nombre]
		var arete := b - a
		if arete.length() < 1e-4:
			continue
		var normale := Vector2(arete.y, -arete.x).normalized() * sens
		_quad(p(a.x, a.y, bas), p(b.x, b.y, bas), p(b.x, b.y, haut), p(a.x, a.y, haut), v(normale.x, normale.y, 0.0))
	if dessus or dessous:
		var triangles := Geometry2D.triangulate_polygon(contour)
		for k in range(0, triangles.size(), 3):
			var a := contour[triangles[k]]
			var b := contour[triangles[k + 1]]
			var c := contour[triangles[k + 2]]
			if dessus:
				_tri(p(a.x, a.y, haut), p(b.x, b.y, haut), p(c.x, c.y, haut), Vector3.UP)
			if dessous:
				_tri(p(a.x, a.y, bas), p(b.x, b.y, bas), p(c.x, c.y, bas), Vector3.DOWN)


## Dessus seul d'un contour, à la hauteur z.
func plancher(contour: PackedVector2Array, z: float, vers_le_haut := true) -> void:
	var ouverte := registre_actif and _entrer()
	_plancher(contour, z, vers_le_haut)
	if registre_actif:
		_sortir(ouverte, "plancher")


func _plancher(contour: PackedVector2Array, z: float, vers_le_haut := true) -> void:
	var triangles := Geometry2D.triangulate_polygon(contour)
	for k in range(0, triangles.size(), 3):
		var a := contour[triangles[k]]
		var b := contour[triangles[k + 1]]
		var c := contour[triangles[k + 2]]
		_tri(p(a.x, a.y, z), p(b.x, b.y, z), p(c.x, c.y, z), Vector3.UP if vers_le_haut else Vector3.DOWN)


## +1 si le contour (x, y) tourne de façon que la normale (arête.y, −arête.x) soit extérieure, −1 sinon.
static func _sens(contour: PackedVector2Array) -> float:
	var aire := 0.0
	for i in contour.size():
		var a := contour[i]
		var b := contour[(i + 1) % contour.size()]
		aire += a.x * b.y - b.x * a.y
	return 1.0 if aire > 0.0 else -1.0


## Poutre de section carrée (côté `section`) de a à b (repère navire).
func barre(a: Vector3, b: Vector3, section: float) -> void:
	var ouverte := registre_actif and _entrer()
	_barre(a, b, section)
	if registre_actif:
		_sortir(ouverte, "barre", [a, b, 0.5 * section])


func _barre(a: Vector3, b: Vector3, section: float) -> void:
	var d := b - a
	var longueur := d.length()
	if longueur < 1e-4:
		return
	var horizontale := Vector2(d.x, d.y).length()
	var cap := atan2(d.y, d.x)
	var assiette := atan2(d.z, horizontale)
	_boite((a + b) * 0.5, Vector3(longueur, section, section), cap, assiette)


## Tube de rayon r le long d'une polyligne (repère navire).
func tube(points: Array, r: float, n: int = 8) -> void:
	var ouverte := registre_actif and _entrer()
	_tube(points, r, n)
	if registre_actif:
		_sortir(ouverte, "tube")


func _tube(points: Array, r: float, n: int = 8) -> void:
	for i in range(points.size() - 1):
		_cylindre(points[i], points[i + 1], r, r, n, i == 0 or i == points.size() - 2)


## Garde-corps le long d'une polyligne posée au niveau du pont (repère navire) : main courante, lisse intermédiaire
## et montants tous les `pas` m ; hauteur 1,0 m (ESTIME, valeur usuelle des garde-corps de navire, SOLAS II-1/3-2 et
## ILLC 1966 règle 25 : au moins 1 m).
func garde_corps(points: Array, hauteur := 1.0, pas := 1.5) -> void:
	var ouverte := registre_actif and _entrer()
	_garde_corps(points, hauteur, pas)
	if registre_actif:
		_sortir(ouverte, "garde_corps")


func _garde_corps(points: Array, hauteur := 1.0, pas := 1.5) -> void:
	for i in range(points.size() - 1):
		var a: Vector3 = points[i]
		var b: Vector3 = points[i + 1]
		_barre(a + Vector3(0.0, 0.0, hauteur), b + Vector3(0.0, 0.0, hauteur), 0.06)
		_barre(a + Vector3(0.0, 0.0, hauteur * 0.5), b + Vector3(0.0, 0.0, hauteur * 0.5), 0.035)
		var longueur := a.distance_to(b)
		var nombre := maxi(int(longueur / pas), 1)
		for k in nombre:
			var q := a.lerp(b, float(k) / nombre)
			_barre(q, q + Vector3(0.0, 0.0, hauteur), 0.045)
	if not points.is_empty():
		var fin: Vector3 = points[points.size() - 1]
		_barre(fin, fin + Vector3(0.0, 0.0, hauteur), 0.045)


## Contour (x, y) d'un rectangle à coins arrondis côté avant et arrière : de x_ar à x_av, demi-largeur `demi`,
## extrémités en super-ellipse d'exposant `exposant` (2 : ellipse ; plus grand : plus carré) sur `rayon_av` et
## `rayon_ar` m. Points dans le sens trigonométrique du plan (x, y).
static func contour_arrondi(x_ar: float, x_av: float, demi: float, rayon_av: float, rayon_ar: float,
		exposant := 2.5, n := 10) -> PackedVector2Array:
	var points := PackedVector2Array()
	rayon_av = clampf(rayon_av, 0.0, (x_av - x_ar) * 0.5)
	rayon_ar = clampf(rayon_ar, 0.0, (x_av - x_ar) * 0.5)
	# Avant : de (x_av − rayon_av, −demi) à (x_av − rayon_av, +demi) par (x_av, 0).
	if rayon_av > 0.01:
		for i in n + 1:
			var t := -PI / 2.0 + PI * i / n
			var c := cos(t)
			var s := sin(t)
			var cx := signf(c) * pow(absf(c), 2.0 / exposant)
			var sy := signf(s) * pow(absf(s), 2.0 / exposant)
			points.append(Vector2(x_av - rayon_av + rayon_av * cx, demi * sy))
	else:
		points.append(Vector2(x_av, -demi))
		points.append(Vector2(x_av, demi))
	if rayon_ar > 0.01:
		for i in n + 1:
			var t := PI / 2.0 + PI * i / n
			var c := cos(t)
			var s := sin(t)
			var cx := signf(c) * pow(absf(c), 2.0 / exposant)
			var sy := signf(s) * pow(absf(s), 2.0 / exposant)
			points.append(Vector2(x_ar + rayon_ar + rayon_ar * cx, demi * sy))
	else:
		points.append(Vector2(x_ar, demi))
		points.append(Vector2(x_ar, -demi))
	return points


# --- Fin ---------------------------------------------------------------------------------------------------------

## Instances des lots sous `racine`, avec le matériau de leur nom (dictionnaire nom → Material) ; portées de vue
## selon le niveau de détail. Les lots dont le matériau manque, ou plus fins que `detail_max`, sont ignorés.
func construire(racine: Node3D, materiaux: Dictionary, ombres := true,
		detail_max := DETAIL_FIN) -> Array[MeshInstance3D]:
	var instances: Array[MeshInstance3D] = []
	var cles := lots.keys()
	cles.sort()
	for cle: String in cles:
		var parties := cle.split("|")
		var nom := parties[0]
		var niveau := int(parties[1])
		if not materiaux.has(nom) or niveau > detail_max:
			continue
		var lot: Lot = lots[cle]
		if lot.sommets.is_empty():
			continue
		var tableaux := []
		tableaux.resize(Mesh.ARRAY_MAX)
		tableaux[Mesh.ARRAY_VERTEX] = lot.sommets
		tableaux[Mesh.ARRAY_NORMAL] = lot.normales
		tableaux[Mesh.ARRAY_COLOR] = lot.couleurs
		tableaux[Mesh.ARRAY_TEX_UV] = lot.uv
		tableaux[Mesh.ARRAY_TEX_UV2] = lot.uv2
		var maillage := ArrayMesh.new()
		maillage.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
		var instance := MeshInstance3D.new()
		instance.name = "%s_%d" % [nom.capitalize(), niveau]
		instance.mesh = maillage
		instance.material_override = materiaux[nom]
		if niveau == DETAIL_MOYEN:
			instance.visibility_range_end = PORTEE_MOYEN
		elif niveau == DETAIL_FIN:
			instance.visibility_range_end = PORTEE_FIN
		if niveau != DETAIL_TOUJOURS:
			instance.visibility_range_end_margin = 0.1 * instance.visibility_range_end
		if not ombres or niveau == DETAIL_FIN:
			instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		racine.add_child(instance)
		instances.append(instance)
	return instances


## Nombre de triangles accumulés (tous lots).
func triangles() -> int:
	var total := 0
	for lot: Lot in lots.values():
		total += lot.sommets.size() / 3
	return total
