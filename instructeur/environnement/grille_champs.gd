# ETDEL © 2026 — poste instructeur (J12, 0.22.0) : grille des champs de l'environnement (message champs) décodée
#
# Python calcule, Godot affiche : le serveur publie sur une grille régulière du plan de calcul (case (i, j) en
# n = n_min + i·pas, e = e_min + j·pas) le courant (cm/s), le vent (dm/s), composantes vers le Nord vrai puis vers
# l'Est vrai, « vers où va le fluide », et la hauteur de la marée (cm au-dessus du zéro hydrographique de référence de
# la zone). Ce script ne fait que les ranger en unités SI (m/s, m), les interpoler entre les cases pour l'affichage
# (bilinéaire, cases à terre écartées) et donner les couleurs des légendes.
# Masque des terres : une case dont le centre est dans une terre de la zone (message zone, polygones dans le plan) est
# à terre : ni teinte, ni flèche, ni particule (le serveur publie aussi le vent et la marée sur la terre).
# Couleurs (choix d'affichage, inspirées des cartes de vent et de courant grand public) : du bleu (faible) au violet
# (fort) par le vert, le jaune et le rouge, aux vitesses en nœuds de ECHELLE_COURANT et ECHELLE_VENT ; marée du bleu
# nuit (basse) au jaune pâle (haute), sur l'étendue des hauteurs de la grille (au moins ETENDUE_MAREE_MIN m).
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")

const COURANT := "courant"
const VENT := "vent"
const MAREE := "maree"

## Échelles des couleurs : [valeur (nœuds ou m), couleur], valeurs croissantes.
const ECHELLE_COURANT: Array = [[0.0, Color("3b5bdb")], [0.5, Color("1c9fc4")], [1.0, Color("2fb36b")],
	[2.0, Color("e3c02e")], [3.0, Color("f08c20")], [4.0, Color("d8383d")], [5.0, Color("b03fbf")]]
const ECHELLE_VENT: Array = [[0.0, Color("3b5bdb")], [8.0, Color("1c9fc4")], [16.0, Color("2fb36b")],
	[24.0, Color("e3c02e")], [34.0, Color("f08c20")], [44.0, Color("d8383d")], [56.0, Color("b03fbf")]]
const COULEURS_MAREE: Array[Color] = [Color("1a2a6c"), Color("2c5aa0"), Color("2f9ec4"), Color("5fd0b0"),
	Color("d8e86a"), Color("f5f0c0")]
const ETENDUE_MAREE_MIN := 2.0          # m : étendue minimale de la légende de la marée

var n_min := 0.0
var e_min := 0.0
var pas := 1.0
var lignes := 0
var colonnes := 0
## Par case (ligne par ligne) : [Nord, Est] en m/s ; marée en m ; vides si le message ne les porte pas.
var courant := PackedFloat64Array()
var vent := PackedFloat64Array()
var maree := PackedFloat64Array()
## 1 : case en mer, 0 : case à terre (centre dans une terre de la zone).
var eau := PackedByteArray()


## Lit la grille d'un message champs (forme canonique de Protocole.lire_champs) ; `terres` : polygones (n, e) des
## terres de la zone (PackedVector2Array, x = n, y = e), [] : tout en mer.
func lire(champs: Dictionary, terres: Array = []) -> void:
	var grille: Dictionary = champs.get("grille", {})
	n_min = float(grille.get("n_min", 0.0))
	e_min = float(grille.get("e_min", 0.0))
	pas = maxf(float(grille.get("pas", 1.0)), 1.0)
	lignes = int(grille.get("lignes", 0))
	colonnes = int(grille.get("colonnes", 0))
	courant = _echelle(champs.get(COURANT, []), 0.01)
	vent = _echelle(champs.get(VENT, []), 0.1)
	maree = _echelle(champs.get(MAREE, []), 0.01)
	eau = PackedByteArray()
	eau.resize(lignes * colonnes)
	eau.fill(1)
	for i in lignes:
		for j in colonnes:
			var point := Vector2(n_min + i * pas, e_min + j * pas)
			for terre: PackedVector2Array in terres:
				if Geometry2D.is_point_in_polygon(point, terre):
					eau[i * colonnes + j] = 0
					break


static func _echelle(valeurs: Array, facteur: float) -> PackedFloat64Array:
	var resultat := PackedFloat64Array()
	resultat.resize(valeurs.size())
	for k in valeurs.size():
		resultat[k] = float(valeurs[k]) * facteur
	return resultat


## Vrai si la grille porte la grandeur `cle` (COURANT, VENT, MAREE).
func porte(cle: String) -> bool:
	match cle:
		COURANT:
			return not courant.is_empty()
		VENT:
			return not vent.is_empty()
		MAREE:
			return not maree.is_empty()
	return false


## Vrai si la case (i, j) est dans la grille et en mer.
func en_mer(i: int, j: int) -> bool:
	return i >= 0 and j >= 0 and i < lignes and j < colonnes and eau[i * colonnes + j] == 1


## Vecteur de la case (i, j) : Vector2(Nord vrai, Est vrai) en m/s (COURANT ou VENT).
func vecteur_case(cle: String, i: int, j: int) -> Vector2:
	var valeurs := courant if cle == COURANT else vent
	var k := 2 * (i * colonnes + j)
	return Vector2(valeurs[k], valeurs[k + 1])


## Vecteur interpolé au point (n, e) du plan : Vector2(Nord vrai, Est vrai) en m/s ; (NAN, NAN) hors de la grille, à
## terre (toutes les cases voisines à terre) ou si la grille ne le porte pas.
func vecteur(cle: String, n: float, e: float) -> Vector2:
	if not porte(cle):
		return Vector2(NAN, NAN)
	var poids := _poids(n, e)
	if poids.is_empty():
		return Vector2(NAN, NAN)
	var somme := Vector2.ZERO
	var total := 0.0
	for p: Vector3 in poids:
		somme += vecteur_case(cle, int(p.x), int(p.y)) * p.z
		total += p.z
	return somme / total


## Hauteur de la marée interpolée au point (n, e) (m au-dessus du ZH de référence) ; NAN hors de la grille ou à terre.
func maree_au_point(n: float, e: float) -> float:
	if maree.is_empty():
		return NAN
	var poids := _poids(n, e)
	if poids.is_empty():
		return NAN
	var somme := 0.0
	var total := 0.0
	for p: Vector3 in poids:
		somme += maree[int(p.x) * colonnes + int(p.y)] * p.z
		total += p.z
	return somme / total


## Cases voisines en mer du point (n, e) et leurs poids bilinéaires : Vector3(i, j, poids) ; [] hors de la grille
## (au-delà d'une demi-case du bord) ou sans case voisine en mer.
func _poids(n: float, e: float) -> Array[Vector3]:
	var resultat: Array[Vector3] = []
	var fi := (n - n_min) / pas
	var fj := (e - e_min) / pas
	if lignes <= 0 or colonnes <= 0 or fi < -0.5 or fj < -0.5 or fi > lignes - 0.5 or fj > colonnes - 0.5:
		return resultat
	fi = clampf(fi, 0.0, lignes - 1.0)
	fj = clampf(fj, 0.0, colonnes - 1.0)
	if not en_mer(roundi(fi), roundi(fj)):
		return resultat                       # case la plus proche à terre : rien (pas de flèche sur la terre)
	var i0 := mini(int(floorf(fi)), maxi(lignes - 2, 0))
	var j0 := mini(int(floorf(fj)), maxi(colonnes - 2, 0))
	var ti := fi - i0
	var tj := fj - j0
	for di in 2:
		for dj in 2:
			var i := i0 + di
			var j := j0 + dj
			var w := (ti if di == 1 else 1.0 - ti) * (tj if dj == 1 else 1.0 - tj)
			if w > 0.0 and en_mer(i, j):
				resultat.append(Vector3(i, j, w))
	if resultat.is_empty():
		resultat.append(Vector3(roundi(fi), roundi(fj), 1.0))
	return resultat


## Étendue [min, max] des hauteurs de marée des cases en mer (m), élargie à ETENDUE_MAREE_MIN m au moins et arrondie
## au demi-mètre ; [0, ETENDUE_MAREE_MIN] sans marée.
func etendue_maree() -> Vector2:
	var bas := INF
	var haut := -INF
	for k in maree.size():
		if eau[k] == 1:
			bas = minf(bas, maree[k])
			haut = maxf(haut, maree[k])
	if not is_finite(bas):
		return Vector2(0.0, ETENDUE_MAREE_MIN)
	bas = floorf(bas * 2.0) / 2.0
	haut = maxf(ceilf(haut * 2.0) / 2.0, bas + ETENDUE_MAREE_MIN)
	return Vector2(bas, haut)


## Image des teintes de la grandeur `cle` : une case par pixel (colonne j → x, ligne i → y = lignes − 1 − i : le Nord
## en haut), cases à terre transparentes ; `opacite` de 0 à 1.
func image_teintes(cle: String, opacite: float) -> Image:
	var image := Image.create_empty(maxi(colonnes, 1), maxi(lignes, 1), false, Image.FORMAT_RGBA8)
	image.fill(Color(0, 0, 0, 0))
	if not porte(cle):
		return image
	var etendue := etendue_maree()
	for i in lignes:
		for j in colonnes:
			if not en_mer(i, j):
				continue
			var couleur: Color
			if cle == MAREE:
				couleur = couleur_maree(maree[i * colonnes + j], etendue.x, etendue.y)
			else:
				var noeuds := Unites.noeuds(vecteur_case(cle, i, j).length())
				couleur = couleur_courant(noeuds) if cle == COURANT else couleur_vent(noeuds)
			couleur.a = opacite
			image.set_pixel(j, lignes - 1 - i, couleur)
	return image


# --- Couleurs et textes ----------------------------------------------------------------------------------------

static func couleur_courant(noeuds: float) -> Color:
	return couleur_echelle(ECHELLE_COURANT, noeuds)


static func couleur_vent(noeuds: float) -> Color:
	return couleur_echelle(ECHELLE_VENT, noeuds)


## Couleur d'une hauteur de marée sur l'étendue [bas, haut] (m).
static func couleur_maree(hauteur: float, bas: float, haut: float) -> Color:
	var t := clampf((hauteur - bas) / maxf(haut - bas, 1e-6), 0.0, 1.0) * (COULEURS_MAREE.size() - 1)
	var k := mini(int(floorf(t)), COULEURS_MAREE.size() - 2)
	return COULEURS_MAREE[k].lerp(COULEURS_MAREE[k + 1], t - k)


## Couleur interpolée d'une échelle [[valeur, couleur], …] (valeurs croissantes), bornée à ses extrémités.
static func couleur_echelle(echelle: Array, valeur: float) -> Color:
	if valeur <= float(echelle[0][0]):
		return echelle[0][1]
	for k in range(1, echelle.size()):
		if valeur <= float(echelle[k][0]):
			var a: float = echelle[k - 1][0]
			var b: float = echelle[k][0]
			return (echelle[k - 1][1] as Color).lerp(echelle[k][1], (valeur - a) / (b - a))
	return echelle[echelle.size() - 1][1]


## Direction vraie (rad, [0, 2π[) vers où va un vecteur (Nord, Est).
static func direction_vers(v: Vector2) -> float:
	return fposmod(atan2(v.y, v.x), TAU)


## Courant en clair : « 2,4 nd vers 045° » (vecteur Nord, Est en m/s, vers où il porte).
static func texte_courant(v: Vector2) -> String:
	if is_nan(v.x):
		return "—"
	return "%s nd vers %s" % [Unites.nombre(Unites.noeuds(v.length()), 1), _degres(direction_vers(v))]


## Vent en clair : « 12 nd du 230° » (vecteur Nord, Est en m/s, vers où va l'air : il vient de l'opposé).
static func texte_vent(v: Vector2) -> String:
	if is_nan(v.x):
		return "—"
	return "%s nd du %s" % [Unites.nombre(Unites.noeuds(v.length()), 0), _degres(direction_vers(v) + PI)]


## Marée en clair : « 5,32 m » (au-dessus du ZH de référence).
static func texte_maree(hauteur: float) -> String:
	if is_nan(hauteur):
		return "—"
	return "%s m" % Unites.nombre(hauteur, 2)


static func _degres(angle: float) -> String:
	return "%03d°" % posmod(roundi(rad_to_deg(fposmod(angle, TAU))), 360)
