# ETDEL © 2026 — vue panoramique : projection décentrée des écrans de vue, grossissement lié (jumelles), image assemblée
#
# J9b (0.17.0, docs/50 § 11.2) : plusieurs écrans de vue extérieure d'un même navire forment une image continue. Le
# serveur calcule, d'après la cabine dessinée vue de dessus (œil de l'officier, position, orientation et taille de
# chaque écran), pour chaque écran de vue un dictionnaire {ecran, azimut, gauche, droite, bas, haut} (poste/arguments.gd,
# lire_panorama) : `azimut` (rad) direction de la normale de l'écran depuis l'œil, relative à l'avant du navire, > 0
# vers tribord ; `gauche` < `droite`, `bas` < `haut` : étendue de l'écran vue de l'œil, en tangentes, sur le plan de
# l'écran à distance unité le long de la normale (0 : la normale ; 0 en vertical : hauteur de l'œil).
#
# Projection exacte : caméra tournée de l'azimut (lacet −azimut dans le repère de la tête, l'avant vers −Z, tribord
# vers +X), projection en tronc décentré (Camera3D.PROJECTION_FRUSTUM) en garde-largeur calculée ici : `size` = hauteur
# du tronc au plan proche = (droite − gauche)·near / format de la vue, `frustum_offset` = ((gauche + droite)/2·near,
# (bas + haut)/2·near), keep_aspect = KEEP_HEIGHT ; la hauteur vient ainsi du format de la vue (pixels carrés), à
# recalculer quand la vue change de taille. Godot 4.7 : le rendu lit `size` comme la largeur sous KEEP_WIDTH, mais
# Camera3D (unproject_position, get_camera_projection) toujours comme la hauteur : KEEP_HEIGHT met les deux d'accord
# (mesuré). Chaque rayon de l'œil vers un point de l'écran physique tombe sur le pixel de ce point (essai par
# unproject_position : project_ray_normal de Godot ignore frustum_offset).
#
# Grossissement (jumelles, molette) : le champ vertical `champ` de la passerelle (CHAMP_DEFAUT en vue normale) devient
# un grossissement k = tan(CHAMP_DEFAUT/2) / tan(champ/2) (k = 1 : géométrie de la cabine ; k ≈ 5,9 aux jumelles de
# 7°). Il est appliqué en angles, à tous les écrans à la fois : l'azimut de la normale et les angles des bords vus de
# l'œil sont divisés par k (`grossir`). Les bords communs de deux écrans voisins (même direction avant grossissement)
# gardent donc la même direction après : l'image reste continue d'un écran à l'autre, exactement en horizontal, et en
# vertical pour deux écrans symétriques par rapport à leur bord commun (cas des écrans identiques disposés en arc) ;
# pour des écrans différents, l'écart vertical au bord reste du second ordre (essai test_panorama.gd). À k = 1 la
# projection est la projection exacte ci-dessus.
#
# Fenêtre partagée (vue_conning : vue 3D en haut, bande d'instruments en bas) : `recadrer` réduit l'écran à la partie
# où la 3D est dessinée (rectangle normalisé de la fenêtre) ; appliqué après le grossissement, il montre exactement la
# partie haute de ce que montrerait l'écran entier.
#
# Secteur vu (docs/50 § 11.9) : `secteurs` et `champ_horizontal` sont la seule source de l'ouverture horizontale : caméra
# de la passerelle, arc de l'onglet VIEW et cône de la carte de l'instructeur en viennent tous.
extends RefCounted

const PostesVue := preload("res://socle/postes_vue.gd")

## Format d'écran où une vue libre a son champ vertical nominal `champ` ; son ouverture horizontale y est prise et tenue.
const FORMAT_REFERENCE := 16.0 / 9.0


## Grossissement k pour un champ vertical `champ` (degrés) rapporté au champ normal `champ_normal` (degrés).
static func grossissement(champ: float, champ_normal: float) -> float:
	return tan(deg_to_rad(champ_normal) * 0.5) / tan(deg_to_rad(champ) * 0.5)


## Écran grossi de k : azimut et angles des bords vus de l'œil divisés par k (k = 1 : inchangé).
static func grossir(e: Dictionary, k: float) -> Dictionary:
	if is_equal_approx(k, 1.0):
		return e.duplicate()
	var r := e.duplicate()
	r["azimut"] = float(e["azimut"]) / k
	for cle: String in ["gauche", "droite", "bas", "haut"]:
		r[cle] = tan(atan(float(e[cle])) / k)
	return r


## Écran réduit à la partie `part` de sa surface (rectangle normalisé : x de gauche à droite, y de haut en bas, 0 à 1),
## celle où la vue 3D est dessinée.
static func recadrer(e: Dictionary, part: Rect2) -> Dictionary:
	if part == Rect2(0.0, 0.0, 1.0, 1.0):
		return e.duplicate()
	var r := e.duplicate()
	var g := float(e["gauche"])
	var d := float(e["droite"])
	var b := float(e["bas"])
	var h := float(e["haut"])
	r["gauche"] = g + (d - g) * part.position.x
	r["droite"] = g + (d - g) * part.end.x
	r["haut"] = h - (h - b) * part.position.y
	r["bas"] = h - (h - b) * part.end.y
	return r


## Image utile d'un écran de vue, en coordonnées de `zone` (place de la vue 3D dans sa fenêtre, px) : de `haut` à `bas`,
## parts de la hauteur `hauteur` de la fenêtre depuis le haut, sans sortir de `zone`. `recadrer` y garde la vue exacte.
static func image_utile(haut: float, bas: float, hauteur: float, zone: Rect2) -> Rect2:
	var y0 := clampf(haut * hauteur - zone.position.y, 0.0, zone.size.y)
	var y1 := clampf(bas * hauteur - zone.position.y, y0, zone.size.y)
	return Rect2(0.0, y0, zone.size.x, y1 - y0)


## Caméra réglée sur l'écran `e` dans une vue de format `format` (largeur / hauteur en pixels) : lacet de l'azimut
## (rotation locale) et tronc décentré en garde-largeur.
static func regler_camera(camera: Camera3D, e: Dictionary, format: float) -> void:
	camera.rotation = Vector3(0.0, -float(e["azimut"]), 0.0)
	regler_projection(camera, e, format)


## Tronc décentré de l'écran `e` dans une vue de format `format` (sans toucher à l'orientation de la caméra) ; format
## nul ou inconnu : celui de l'écran.
static func regler_projection(camera: Camera3D, e: Dictionary, format: float) -> void:
	var g := float(e["gauche"])
	var d := float(e["droite"])
	var b := float(e["bas"])
	var h := float(e["haut"])
	if not is_finite(format) or format <= 0.0:
		format = (d - g) / (h - b)
	camera.projection = Camera3D.PROJECTION_FRUSTUM
	camera.keep_aspect = Camera3D.KEEP_HEIGHT     # `size` = hauteur, au rendu comme dans Camera3D (voir l'en-tête)
	camera.size = (d - g) * camera.near / format
	camera.frustum_offset = Vector2(0.5 * (g + d), 0.5 * (b + h)) * camera.near


## Format (largeur / hauteur) d'une taille en pixels ; 0 si elle est nulle.
static func format_de(taille: Vector2) -> float:
	return taille.x / taille.y if taille.x > 0.0 and taille.y > 0.0 else 0.0


## Direction (repère de la tête : tribord +X, haut +Y, avant −Z ; non normée) du point de l'écran `e` aux coordonnées
## normalisées (u de gauche à droite, v de bas en haut, 0 à 1).
static func rayon(e: Dictionary, u: float, v: float) -> Vector3:
	var x := lerpf(float(e["gauche"]), float(e["droite"]), u)
	var y := lerpf(float(e["bas"]), float(e["haut"]), v)
	return Basis(Vector3.UP, -float(e["azimut"])) * Vector3(x, y, -1.0)


## Secteur horizontal (rad, relatif à l'axe du regard, > 0 vers tribord) couvert par l'écran `e` : [azimut + atan(gauche),
## azimut + atan(droite)].
static func secteur(e: Dictionary) -> Vector2:
	var a := float(e["azimut"])
	return Vector2(a + atan(float(e["gauche"])), a + atan(float(e["droite"])))


## Ouverture horizontale (degrés) d'une vue libre de champ `champ` (degrés), la même dans toute fenêtre : c'est la hauteur
## vue qui change avec le format.
static func champ_horizontal(champ: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(champ) * 0.5) * FORMAT_REFERENCE))


## Secteurs vus (degrés relatifs à l'axe du regard, x bord gauche, y bord droit) au champ `champ` (degrés) : un par écran
## de vue placé de `ecrans` ; sans écran placé, celui de la vue libre. Une vue placée ne dézoome pas au-delà du champ
## normal (passerelle_3d.gd, _regler_projection).
static func secteurs(ecrans: Array, champ: float) -> Array[Vector2]:
	if ecrans.is_empty():
		var demi := 0.5 * champ_horizontal(champ)
		return [Vector2(-demi, demi)]
	var k := grossissement(minf(champ, PostesVue.CHAMP_DEFAUT), PostesVue.CHAMP_DEFAUT)
	var resultat: Array[Vector2] = []
	for e: Dictionary in ecrans:
		var s := secteur(grossir(e, k))
		resultat.append(Vector2(rad_to_deg(s.x), rad_to_deg(s.y)))
	return resultat


## Direction horizontale (rad, relative à l'axe du regard) du centre de l'écran `e` (mire des jumelles).
static func azimut_centre(e: Dictionary) -> float:
	var x := 0.5 * (float(e["gauche"]) + float(e["droite"]))
	return float(e["azimut"]) + atan(x)


## Image assemblée côte à côte (dans l'ordre donné), alignée en haut, fond noir.
static func assembler(images: Array) -> Image:
	var largeur := 0
	var hauteur := 0
	for image: Image in images:
		largeur += image.get_width()
		hauteur = maxi(hauteur, image.get_height())
	var resultat := Image.create(maxi(largeur, 1), maxi(hauteur, 1), false, Image.FORMAT_RGBA8)
	resultat.fill(Color.BLACK)
	var x := 0
	for image: Image in images:
		var copie := image
		if copie.get_format() != Image.FORMAT_RGBA8:
			copie = image.duplicate() as Image
			copie.convert(Image.FORMAT_RGBA8)
		resultat.blit_rect(copie, Rect2i(Vector2i.ZERO, copie.get_size()), Vector2i(x, 0))
		x += copie.get_width()
	return resultat
