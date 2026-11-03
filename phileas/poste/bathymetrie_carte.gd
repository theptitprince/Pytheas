# ETDEL © 2026 — bathymétrie de la carte 2D (J5) : teintes de fond, isobathes, chenaux dragués, sondes
#
# Dessin seulement (aucune physique) de la bathymétrie publiée par le serveur (message zone, champ bathymetrie :
# grille de cotes au zéro hydrographique, chenaux, isobathes ; pytheas/commun/PROTOCOLE_RESEAU.md). Style ECDIS sobre,
# palette de nuit du poste :
#   - teintes de fond : chaque maille de la grille prend la teinte de la tranche d'eau de sa cote moyenne (quatre
#     coins), du plus clair (petits fonds) au plus sombre ; au-delà de la dernière isobathe, l'eau de la carte ;
#   - isobathes : courbes de niveau de la grille (carrés marchants, interpolation linéaire sur les côtés d'une maille ;
#     maille en selle : les deux segments qui laissent le centre du côté de sa moyenne) ;
#   - chenaux dragués : contour du plafond, et cote de dragage écrite au milieu quand la vue le permet ;
#   - sondes : cotes de la grille, à l'écart d'au moins ECART_SONDES px, au décimètre sous 21 m, au mètre au-delà.
# Tout est précalculé à la réception de la zone, dans le repère de la carte (socle/repere.gd : point_carte).
class_name BathymetrieCarte
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")

## Teintes des tranches d'eau, des petits fonds vers le large (une de plus que d'isobathes au plus ; la dernière
## tranche, au-delà de la dernière isobathe, garde l'eau de la carte).
const TEINTES: Array[Color] = [
	Color("1f4d6e"), Color("1a4262"), Color("153855"), Color("112e47"), Color("0d2539"), Color("0a1c2c"),
]
const COULEUR_ISOBATHE := Color("3f7397")
const COULEUR_CHENAL := Color("7fb6d6")
const COULEUR_SONDE := Color("7f98ac")
const ECART_SONDES := 46.0             # px au moins entre deux sondes écrites
const SONDE_DECIMETRE := 21.0          # m : en dessous, sonde au décimètre (usage des cartes marines)


## Maillage des teintes de fond (sommets dans le repère de la carte, couleur par sommet) ; null sans maille teintée.
static func maillage_teintes(b: Protocole.Bathymetrie) -> ArrayMesh:
	return maillage_depuis(tableaux_teintes(b))


## J11c : sommets et couleurs des teintes de fond ([PackedVector2Array, PackedColorArray], triangles par trois) : les
## mailles voisines d'une même rangée et d'une même tranche forment un seul rectangle (deux triangles), pour les grandes
## grilles (tuiles de la carte des cabines) ; sans effet sur l'image. Fonction pure (sans ressource), utilisable hors du
## fil principal.
static func tableaux_teintes(b: Protocole.Bathymetrie) -> Array:
	var sommets := PackedVector2Array()
	var couleurs := PackedColorArray()
	for i in b.lignes - 1:
		var debut := -1
		var tranche_debut := -1
		for j in b.colonnes:
			var tranche := -1
			if j < b.colonnes - 1:
				var moyenne := 0.25 * (b.cote(i, j) + b.cote(i, j + 1) + b.cote(i + 1, j) + b.cote(i + 1, j + 1))
				tranche = tranche_de(moyenne, b.isobathes)
				if tranche >= b.isobathes.size() or tranche >= TEINTES.size():
					tranche = -1   # au-delà de la dernière isobathe : l'eau de la carte
			if tranche == tranche_debut:
				continue
			if tranche_debut >= 0:
				var n0 := b.n_min + i * b.pas
				var a := Repere.point_carte(n0, b.e_min + debut * b.pas)
				var c := Repere.point_carte(n0 + b.pas, b.e_min + j * b.pas)
				for coin in PackedVector2Array([a, Vector2(c.x, a.y), c, a, c, Vector2(a.x, c.y)]):
					sommets.append(coin)
					couleurs.append(TEINTES[tranche_debut])
			debut = j
			tranche_debut = tranche
	return [sommets, couleurs]


## J11c : maillage de triangles colorés depuis [sommets, couleurs] ; null s'il n'y a aucun sommet.
static func maillage_depuis(tableaux_couleurs: Array) -> ArrayMesh:
	var sommets: PackedVector2Array = tableaux_couleurs[0]
	if sommets.is_empty():
		return null
	var tableaux := []
	tableaux.resize(Mesh.ARRAY_MAX)
	tableaux[Mesh.ARRAY_VERTEX] = sommets
	tableaux[Mesh.ARRAY_COLOR] = tableaux_couleurs[1]
	var maillage := ArrayMesh.new()
	maillage.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
	return maillage


## Indice de la tranche d'eau d'une cote : 0 sous la première isobathe, k entre les isobathes k − 1 et k.
static func tranche_de(cote: float, isobathes: PackedFloat64Array) -> int:
	var k := 0
	while k < isobathes.size() and cote >= isobathes[k]:
		k += 1
	return k


## Segments de l'isobathe `niveau` (paires de points de la carte, pour draw_multiline).
static func isobathe(b: Protocole.Bathymetrie, niveau: float) -> PackedVector2Array:
	var segments := PackedVector2Array()
	for i in b.lignes - 1:
		for j in b.colonnes - 1:
			# Coins dans l'ordre du tour : (i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j).
			var valeurs := PackedFloat64Array([b.cote(i, j), b.cote(i, j + 1), b.cote(i + 1, j + 1), b.cote(i + 1, j)])
			var points := PackedVector2Array([Vector2(i, j), Vector2(i, j + 1), Vector2(i + 1, j + 1), Vector2(i + 1, j)])
			var coupes := PackedVector2Array()
			for k in 4:
				var v1 := valeurs[k]
				var v2 := valeurs[(k + 1) % 4]
				if (v1 < niveau) != (v2 < niveau):
					var t := (niveau - v1) / (v2 - v1)
					var q := points[k].lerp(points[(k + 1) % 4], t)
					coupes.append(Repere.point_carte(b.n_min + q.x * b.pas, b.e_min + q.y * b.pas))
			if coupes.size() == 2:
				segments.append_array(coupes)
			elif coupes.size() == 4:
				# Maille en selle : coupes sur les côtés 0-1, 1-2, 2-3, 3-0 ; le centre, à la moyenne des coins, tranche.
				var centre_haut := 0.25 * (valeurs[0] + valeurs[1] + valeurs[2] + valeurs[3]) >= niveau
				var coin_haut := valeurs[0] >= niveau
				if centre_haut == coin_haut:
					segments.append_array(PackedVector2Array([coupes[0], coupes[1], coupes[2], coupes[3]]))
				else:
					segments.append_array(PackedVector2Array([coupes[3], coupes[0], coupes[1], coupes[2]]))
	return segments


## Contour fermé d'un chenal dans le repère de la carte.
static func contour_chenal(chenal: Protocole.Chenal) -> PackedVector2Array:
	var contour := PackedVector2Array()
	for k in chenal.n.size():
		contour.append(Repere.point_carte(chenal.n[k], chenal.e[k]))
	if not contour.is_empty():
		contour.append(contour[0])
	return contour


## Texte d'une sonde : « 7,7 », « 18,0 » au décimètre sous SONDE_DECIMETRE, « 32 » au mètre au-delà.
static func texte_sonde(cote: float) -> String:
	if cote < SONDE_DECIMETRE:
		return ("%.1f" % cote).replace(".", ",")
	return "%d" % roundi(cote)


## Pas (en mailles) entre deux sondes écrites à l'échelle `echelle` (px par m).
static func pas_sondes(b: Protocole.Bathymetrie, echelle: float) -> int:
	return maxi(1, ceili(ECART_SONDES / maxf(b.pas * echelle, 1e-9)))
