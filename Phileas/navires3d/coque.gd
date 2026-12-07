# ETDEL © 2026 — coque paramétrique d'un navire 3D : formes (étrave, bulbe, bouchain, épaules, arrière, tonture)
#
# La coque est décrite par sa demi-largeur hb(x, h) (h : hauteur au-dessus de la quille) et par ses profils d'étrave
# et d'arrière x(h) ; elle est maillée en lignes d'eau (une rangée de points par hauteur relative ζ, de la quille au
# livet), symétriques. Aucune physique : formes d'affichage, ESTIME, réglées par le gabarit (gabarits.gd) d'après les
# proportions publiées des navires de chaque type (méthode dans docs/recherches/j8_navires_3d.md).
#
# Demi-largeur :
# - corps parallèle entre x_epaule_ar et x_epaule_av : B/2 ; bouchain circulaire de rayon `rayon_bouchain` ;
# - entrée (vers l'avant) : facteur (1 − t^p)^q, t de l'épaule (0) à l'étrave (1) ; p croît avec la hauteur (lignes
#   d'eau fines en bas, pleines et évasées au livet ; linéairement, ou comme une puissance `exposant_hauteur` de la
#   hauteur relative), q règle la finesse (0,5 : ellipse, avant de pétrolier ; 1 : avant fin) ;
# - sortie (vers l'arrière) : facteur 1 → fraction du tableau, en t^p_ar ; sous le tableau, la carène se resserre vers
#   l'étambot (voûte) ;
# - le bouchain s'ouvre vers les extrémités (rayon croissant) : sections en V à l'avant et à l'arrière ;
# - bulbe : ellipsoïde ajouté (union) sous la flottaison.
# Livet : franc-bord + tonture (parabolique à l'avant et à l'arrière) + gaillard et dunette (marches franches).
extends RefCounted

const Atelier := preload("res://navires3d/atelier.gd")

var L_OA := 100.0
var Lpp := 100.0
var B := 20.0
var T := 5.0
var franc_bord := 5.0
var x_ar := -50.0
var x_av := 50.0
var rayon_bouchain := 1.5
var x_epaule_av := 10.0
var x_epaule_ar := -20.0
var p_av_bas := 1.8
var p_av_haut := 2.5
var q_av := 0.8
var p_ar := 1.8
var tableau_haut := 0.8          # demi-largeur du tableau / (B/2), au livet
var tableau_bas := 0.05          # sous le tableau (étambot, aileron)
var h_tableau := 6.0             # m au-dessus de la quille : bas du tableau
var etrave := PackedVector2Array()       # (h depuis la quille, x), h croissant
var profil_arriere := PackedVector2Array()
var bulbe := {}                  # {x_base, x_nez, h_centre, demi_hauteur, demi_largeur}
var tonture_av := 0.0
var x_tonture_av := 0.0
var tonture_ar := 0.0
var x_tonture_ar := 0.0
var gaillard := {}               # {x, dh} : pont relevé de dh à l'avant de x
var dunette := {}                # {x, dh} : pont relevé de dh à l'arrière de x
var evasement := 0.0             # m : largeur gagnée au livet à l'avant (dévers des ferries), en plus de B/2·f
var exposant_hauteur := 1.0      # variation de p_av avec la hauteur relative h/creux (1 : linéaire ; 2 : en carré)


func _init(forme: Dictionary) -> void:
	for cle: String in forme:
		set(cle, forme[cle])


## m au-dessus de la flottaison : hauteur du livet (pont exposé au bordé) à l'abscisse x.
func hauteur_pont(x: float) -> float:
	var z := franc_bord
	if tonture_av > 0.0 and x > x_tonture_av:
		z += tonture_av * pow(clampf((x - x_tonture_av) / maxf(x_av - x_tonture_av, 1.0), 0.0, 1.0), 2.0)
	if tonture_ar > 0.0 and x < x_tonture_ar:
		z += tonture_ar * pow(clampf((x_tonture_ar - x) / maxf(x_tonture_ar - x_ar, 1.0), 0.0, 1.0), 2.0)
	if not gaillard.is_empty():
		z += float(gaillard["dh"]) * smoothstep(float(gaillard["x"]) - 0.15, float(gaillard["x"]) + 0.15, x)
	if not dunette.is_empty():
		z += float(dunette["dh"]) * (1.0 - smoothstep(float(dunette["x"]) - 0.15, float(dunette["x"]) + 0.15, x))
	return z


## Interpolation linéaire d'un profil (h, x), prolongé par ses pentes extrêmes.
static func _profil(points: PackedVector2Array, h: float) -> float:
	if points.size() == 1:
		return points[0].y
	var i := 0
	while i < points.size() - 2 and h > points[i + 1].x:
		i += 1
	var a := points[i]
	var b := points[i + 1]
	var t := (h - a.x) / maxf(b.x - a.x, 1e-6)
	return lerpf(a.y, b.y, t)


## Abscisse du nez du bulbe à la hauteur h (−INF hors du bulbe).
func _nez_bulbe(h: float) -> float:
	if bulbe.is_empty():
		return -INF
	var dz := (h - float(bulbe["h_centre"])) / float(bulbe["demi_hauteur"])
	if absf(dz) >= 1.0:
		return -INF
	var xb := float(bulbe["x_base"])
	return xb + (float(bulbe["x_nez"]) - xb) * sqrt(1.0 - dz * dz)


## Abscisse de l'avant de la coque à la hauteur h (étrave ou nez du bulbe).
func x_avant(h: float) -> float:
	return minf(maxf(_profil(etrave, h), _nez_bulbe(h)), x_av)


## Abscisse de l'arrière de la coque à la hauteur h (tableau, voûte ou étambot).
func x_arriere(h: float) -> float:
	return maxf(_profil(profil_arriere, h), x_ar)


## m : demi-largeur de la coque à l'abscisse x et à la hauteur h au-dessus de la quille.
func demi_largeur_quille(x: float, h: float) -> float:
	var bd := 0.5 * B
	var profondeur := T + franc_bord
	var xs := _profil(etrave, h)
	var xa := x_arriere(h)
	var f := 1.0
	var bout := 0.0                       # 0 au corps parallèle, 1 aux extrémités
	if x > x_epaule_av:
		var t := clampf((x - x_epaule_av) / maxf(xs - x_epaule_av, 0.1), 0.0, 1.0)
		var pv := lerpf(p_av_bas, p_av_haut, pow(clampf(h / profondeur, 0.0, 1.0), exposant_hauteur))
		f = pow(maxf(1.0 - pow(t, pv), 0.0), q_av)
		bout = t
		# Dévers : au-dessus de la flottaison, la coque s'évase vers le livet sur l'avant.
		if evasement > 0.0 and h > T:
			f += evasement / bd * clampf((h - T) / maxf(franc_bord, 0.1), 0.0, 1.0) * sin(PI * clampf(t, 0.0, 1.0)) \
					* (1.0 - t)
	elif x < x_epaule_ar:
		var t := clampf((x_epaule_ar - x) / maxf(x_epaule_ar - xa, 0.1), 0.0, 1.0)
		var fin := lerpf(tableau_bas, tableau_haut, smoothstep(h_tableau - 1.5, h_tableau + 0.5, h))
		f = lerpf(1.0, fin, pow(t, p_ar))
		bout = t * (1.0 - smoothstep(h_tableau - 1.5, h_tableau + 0.5, h))
	var largeur := bd * f
	var r := rayon_bouchain + (maxf(0.85 * T, rayon_bouchain) - rayon_bouchain) * bout * bout
	var hb := largeur
	if h < r:
		hb = maxf(largeur - r + sqrt(maxf(r * r - (r - h) * (r - h), 0.0)), 0.0)
	if x > xs + 0.01:
		hb = 0.0
	return maxf(hb, _demi_largeur_bulbe(x, h))


func _demi_largeur_bulbe(x: float, h: float) -> float:
	if bulbe.is_empty():
		return 0.0
	var dz := (h - float(bulbe["h_centre"])) / float(bulbe["demi_hauteur"])
	if absf(dz) >= 1.0:
		return 0.0
	var w := float(bulbe["demi_largeur"]) * sqrt(1.0 - dz * dz)
	var xb := float(bulbe["x_base"])
	var nez := _nez_bulbe(h)
	if x <= xb:
		return w * clampf(1.0 - (xb - x) / 25.0, 0.0, 1.0)
	if x >= nez:
		return 0.0
	var u := (x - xb) / maxf(nez - xb, 0.01)
	return w * sqrt(maxf(1.0 - u * u, 0.0))


## m : demi-largeur à l'abscisse x et à la hauteur z au-dessus de la flottaison.
func demi_largeur(x: float, z: float) -> float:
	return demi_largeur_quille(x, z + T)


## Maille la coque dans l'atelier : bordé (matériau "coque"), pont (couleur `couleur_pont`, "peinture"), fond et
## tableau. `colonnes` : points par ligne d'eau ; `pas_vertical` : m entre deux lignes d'eau ; `abscisses` : x
## imposées (marches du livet, ruptures). Rend les rangées du livet (points tribord, repère navire) pour poser pavois
## et garde-corps.
func mailler(atelier: Atelier, colonnes: int, pas_vertical: float, couleur_pont: Color,
		abscisses := PackedFloat64Array()) -> PackedVector3Array:
	var profondeur_milieu := T + hauteur_pont(0.0)
	# Hauteurs relatives des lignes d'eau : bouchain serré, bulbe, flottaison, puis pas régulier jusqu'au livet.
	var hauteurs := PackedFloat64Array([0.0])
	for k: float in [0.04, 0.12, 0.25, 0.42, 0.62, 0.82, 1.0]:
		hauteurs.append(rayon_bouchain * k)
	if not bulbe.is_empty():
		for k: float in [-0.95, -0.8, -0.55, -0.25, 0.0, 0.25, 0.55, 0.8, 0.95]:
			hauteurs.append(float(bulbe["h_centre"]) + k * float(bulbe["demi_hauteur"]))
	for k: float in [-0.6, -0.25, 0.0, 0.3]:
		hauteurs.append(T + k)
	hauteurs.append(h_tableau)
	var h := pas_vertical
	while h < profondeur_milieu:
		hauteurs.append(h)
		h += pas_vertical
	hauteurs.append(profondeur_milieu)
	hauteurs.sort()
	var zetas := PackedFloat64Array()
	for valeur in hauteurs:
		var zeta := clampf(valeur / profondeur_milieu, 0.0, 1.0)
		if zetas.is_empty() or zeta - zetas[zetas.size() - 1] > 0.004:
			zetas.append(zeta)
	if zetas[zetas.size() - 1] < 1.0:
		zetas.append(1.0)
	else:
		zetas[zetas.size() - 1] = 1.0
	# Rangées de points (tribord) : x, hb, z.
	var rangees: Array[PackedVector3Array] = []
	for zeta in zetas:
		rangees.append(_rangee(zeta, colonnes, abscisses))
	# Normales par différences finies sur la grille.
	var nj := rangees.size()
	var ni := rangees[0].size()
	var normales: Array[PackedVector3Array] = []
	for j in nj:
		var ligne := PackedVector3Array()
		for i in ni:
			var a := rangees[j][mini(i + 1, ni - 1)] - rangees[j][maxi(i - 1, 0)]
			var b := rangees[mini(j + 1, nj - 1)][i] - rangees[maxi(j - 1, 0)][i]
			# Repère navire : a vers l'avant, b vers le haut ; tribord : normale (a × b) orientée vers +y.
			var n := a.cross(b)
			if n.y < 0.0:
				n = -n
			ligne.append(n.normalized() if n.length_squared() > 1e-12 else Vector3(0.0, 1.0, 0.0))
		normales.append(ligne)
	atelier.materiau = "coque"
	atelier.detail = Atelier.DETAIL_TOUJOURS
	atelier.couleur = Color.WHITE
	for cote: float in [1.0, -1.0]:
		for j in nj - 1:
			for i in ni - 1:
				var q := [rangees[j][i], rangees[j][i + 1], rangees[j + 1][i + 1], rangees[j + 1][i]]
				var nq := [normales[j][i], normales[j][i + 1], normales[j + 1][i + 1], normales[j + 1][i]]
				var pts := []
				var nrm := []
				for k in 4:
					var s: Vector3 = q[k]
					var n: Vector3 = nq[k]
					pts.append(Atelier.p(s.x, cote * s.y, s.z))
					nrm.append(Atelier.v(n.x, cote * n.y, n.z))
				if (pts[0] as Vector3).distance_squared_to(pts[3]) < 1e-8 \
						and (pts[1] as Vector3).distance_squared_to(pts[2]) < 1e-8:
					continue
				atelier.tri_lisse(pts[0], pts[1], pts[2], nrm[0], nrm[1], nrm[2])
				atelier.tri_lisse(pts[0], pts[2], pts[3], nrm[0], nrm[2], nrm[3])
	# Tableau et étambot (bout arrière de chaque rangée), étrave si elle n'est pas fermée.
	for j in nj - 1:
		for i: int in [0, ni - 1]:
			var a := rangees[j][i]
			var b := rangees[j + 1][i]
			if a.y < 0.005 and b.y < 0.005:
				continue
			var normale := Atelier.v(-1.0 if i == 0 else 1.0, 0.0, 0.0)
			atelier.quad(Atelier.p(a.x, a.y, a.z), Atelier.p(a.x, -a.y, a.z), Atelier.p(b.x, -b.y, b.z),
					Atelier.p(b.x, b.y, b.z), normale)
	# Fond plat.
	var fond := rangees[0]
	for i in ni - 1:
		var a := fond[i]
		var b := fond[i + 1]
		if a.y < 0.005 and b.y < 0.005:
			continue
		atelier.quad(Atelier.p(a.x, a.y, a.z), Atelier.p(b.x, b.y, b.z), Atelier.p(b.x, -b.y, b.z),
				Atelier.p(a.x, -a.y, a.z), Vector3.DOWN)
	# Pont (livet à livet).
	atelier.materiau = "peinture"
	atelier.couleur = couleur_pont
	var livet := rangees[nj - 1]
	for i in ni - 1:
		var a := livet[i]
		var b := livet[i + 1]
		atelier.quad(Atelier.p(a.x, a.y, a.z), Atelier.p(b.x, b.y, b.z), Atelier.p(b.x, -b.y, b.z),
				Atelier.p(a.x, -a.y, a.z), Vector3.UP)
	return livet


## Une rangée de points (tribord, repère navire : x, hb, z au-dessus de la flottaison) à la hauteur relative zeta.
func _rangee(zeta: float, colonnes: int, abscisses: PackedFloat64Array) -> PackedVector3Array:
	var xs := x_av
	var xa := x_ar
	for _k in 3:
		xs = x_avant(zeta * (T + hauteur_pont(xs)))
		xa = x_arriere(zeta * (T + hauteur_pont(xa)))
	var liste := PackedFloat64Array()
	var base := colonnes - abscisses.size()
	for k in base:
		var u := float(k) / (base - 1)
		# Points serrés aux extrémités (formes de l'étrave et de l'arrière) ; un peu plus à l'avant.
		var s := 0.5 - 0.5 * cos(PI * u)
		s = lerpf(s, u, 0.35)
		liste.append(lerpf(xa, xs, s))
	for x in abscisses:
		liste.append(clampf(x, xa + 0.01, xs - 0.01))
	liste.sort()
	var rangee := PackedVector3Array()
	for x in liste:
		var h := zeta * (T + hauteur_pont(x))
		rangee.append(Vector3(x, demi_largeur_quille(x, h), h - T))
	return rangee
