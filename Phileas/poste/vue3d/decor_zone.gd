# ETDEL © 2026 — décor de la zone pour la vue 3D (J8) : terres en pente, ressac, ports, bâtiments, amers, balisage
#
# Construit sous `parent` (le décor de la passerelle, déplacé par l'origine flottante) tout ce que décrit le message
# « zone » du serveur (décor de zone.toml) ; rien n'est inventé sur le monde : formes et détails sont tirés du genre
# de chaque objet et de ses dimensions publiées, les détails ajoutés (toits, fenêtres, bittes d'amarrage,
# lampadaires, galeries, voyants) sont des choix de rendu (ESTIME) sans donnée réelle.
# - Terres : genres cote, ile, colline et roche en pente (vue3d/geometrie.gd, terre_en_pente : profil de longueur
#   PROFILS[genre], « colline » posée sur la terre qui la porte) ; jetées en enrochements (pente douce de 6 m dans
#   leur emprise, la crête à leur altitude) ; terre-plein à murs de quai verticaux (béton, bas mouillé sous 1,2 m).
# - Ressac : rubans d'écume (vue3d/ecume.gdshader) le long des rivages naturels et des jetées, pas le long des quais.
# - Bâtiments : selon le genre (terminal vitré, bureau à étages et vigie, hangar à toit à deux pans, bourg découpé
#   en maisons à toits de tuiles, industrie) ; fenêtres sur les murs, une partie éclairée la nuit (decor.gdshader).
# - Ouvrages : quais à arête de béton, bittes d'amarrage tous les 20 m et lampadaires tous les 45 m côté terre ;
#   défenses ; ducs-d'Albe (tête en béton sur pieux).
# - Amers : château d'eau à réservoir en champignon, église et clocher à flèche d'ardoise, cheminée rayée rouge et
#   blanc à galeries et feux d'obstacle rouges, grues portuaires à portique et flèche.
# - Supports des feux : phare (tour blanche, galerie, lanterne et dôme rouge, maison de gardien), tourelles des musoirs
#   à leur couleur, mâts et tourelles d'alignement à voyant rectangulaire blanc à bande rouge, tourné vers le large.
# - Balisage AISM région A (recommandation AISM O-139, *The IALA Maritime Buoyage System*, et guide AISM G1066, *The
#   design of floating aids to navigation*, pour l'ordre de grandeur) : bouées à flotteur de 2,4 à 2,6 m et
#   superstructure de leur forme (latérale bâbord cylindrique rouge, tribord conique verte, cardinales, danger isolé,
#   eaux saines et spéciales en bouées charpentes à bandes), voyants réglementaires (cylindre, cône, deux cônes noirs,
#   deux sphères noires, sphère rouge, croix de Saint-André jaune), lanterne au foyer publié, réflecteur radar.
#   Dimensions : ESTIME (ordre de grandeur des bouées de 2,4 à 2,6 m de diamètre, foyer à 4 m) ; couleurs
#   réglementaires franches, légère émission propre pour qu'elles restent nettes de près (choix de rendu).
# Lampadaires et feux d'obstacle : `lampes`, points lumineux de taille constante animés par la passerelle (nuit).
# 0.19.0 (J11, Calais schématique, décor 3D simple tiré du même extrait que la carte) : terres à trous (bassins
# enclos) en prisme à murs de quai (dessus des triangles de l'atelier de zones, murs du contour et des bassins) ;
# au-delà de SEUIL_FUSION bâtiments, les bâtiments sans genre du simulateur (bâtiments OpenStreetMap : yes, house,
# industrial…) sont extrudés dans un seul maillage (un seul appel de dessin) ; balises décrites par leur source :
# bouées charpentes latérales (forme « charpente ») et tourelles (forme « tourelle »), aux couleurs publiées.
# 0.21.0 (J11c, décor 3D réel en tuiles, vue3d/decor_tuiles.gd) : éléments que les tuiles remplacent (`remplace`, de
# l'index du décor) : « terres » (terres naturelles : le terrain des tuiles et le lointain ; ressac gardé ; jetées et
# terre-pleins gardés), « batiments » et « amers » (bâtiments, amers et supports de feux à terre situés sous une tuile,
# `sous_tuile(n, e)`) ; quais, jetées, ouvrages, balisage et feux sont gardés.
# 0.22.0 (J12, marée) : ce qui flotte (bouées, ressac) va sous `parent_flottant` (à la surface de la mer), le reste,
# coté au zéro hydrographique, sous `parent` (que la passerelle pose à −marée) ; sans parent_flottant, tout sous parent.
# 0.25.0 : emprise d'une scène assemblée de port (`emprises_scene`, de l'index du décor) : la scène seule s'y voit. Ni ouvrage, ni
# jetée, ni terre-plein, ni bâtiment, ni amer, ni phare ou tourelle de la zone, ni ressac le long du trait de côte de la carte.
# Balises et mâts des feux restent : le feu y est porté par la position publiée.
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Geometrie := preload("res://poste/vue3d/geometrie.gd")
const Rendu := preload("res://socle/rendu.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")
const SHADER_TERRAIN := preload("res://poste/vue3d/terrain.gdshader")
const SHADER_ECUME := preload("res://poste/vue3d/ecume.gdshader")
const SHADER_FEU := preload("res://poste/vue3d/feu.gdshader")

## Profil des pentes (m) et rugosité de chaque genre de terre (ESTIME, choix de rendu).
const PROFILS := {"cote": [110.0, 0.05], "ile": [70.0, 0.08], "colline": [170.0, 0.03], "roche": [14.0, 0.9]}
const COULEURS_TERRES := {
	"cote": Color(0.3, 0.37, 0.2), "ile": Color(0.36, 0.38, 0.24), "colline": Color(0.22, 0.31, 0.17),
	"roche": Color(0.32, 0.3, 0.27), "jetee": Color(0.36, 0.35, 0.33), "terre_plein": Color(0.52, 0.51, 0.48),
}
const ROUGE := Color(0.78, 0.07, 0.05)
const VERT := Color(0.0, 0.48, 0.22)
const NOIR := Color(0.035, 0.035, 0.035)
const JAUNE := Color(0.95, 0.74, 0.02)
const BLANC := Color(0.92, 0.92, 0.9)
const BETON := Color(0.66, 0.65, 0.61)
const ARDOISE := Color(0.2, 0.22, 0.25)
const TUILES := Color(0.62, 0.27, 0.16)
## Émission propre des marques (part de leur couleur) : choix de rendu.
const CLARTE_MARQUES := 0.18
## Foyer des bouées sans feu publié (m au-dessus de l'eau), ESTIME.
const FOYER_BOUEE := 4.0
## 0.19.0 : nombre de bâtiments au-delà duquel les bâtiments sans genre du simulateur sont fusionnés.
const SEUIL_FUSION := 200
const GENRES_BATIMENTS: Array[String] = ["terminal", "bureau", "hangar", "bourg", "industrie"]
## 0.19.0 : couleurs nommées des marques (Balise.couleurs).
const COULEURS_NOMMEES := {"rouge": Color(0.78, 0.07, 0.05), "vert": Color(0.0, 0.48, 0.22),
		"noir": Color(0.035, 0.035, 0.035), "jaune": Color(0.95, 0.74, 0.02), "blanc": Color(0.92, 0.92, 0.9),
		"gris": Color(0.55, 0.56, 0.57), "orange": Color(0.95, 0.45, 0.05)}

var parent: Node3D
var parent_flottant: Node3D = null
## Points lumineux du décor (lampadaires, feux d'obstacle) : {noeud, materiau, couleur, portee (m)}.
var lampes: Array[Dictionary] = []
## Matériaux à fenêtres (paramètre « nuit »).
var materiaux_fenetres: Array[ShaderMaterial] = []
## Matériaux d'écume du rivage (temps, lumière).
var materiaux_ecume: Array[ShaderMaterial] = []
## Matériaux du terrain (décalage des motifs).
var materiaux_terrain: Array[ShaderMaterial] = []
## 0.21.0 : éléments remplacés par le décor en tuiles, et test « point (n, e) sous une tuile ».
var remplace := PackedStringArray()
var sous_tuile := Callable()
## 0.25.0 : emprises des scènes assemblées, dans le plan de la scène (X, Z) = (e, −n).
var emprises_scene: Array[Rect2] = []
var _terres: Array[Protocole.Terre] = []
var _contours: Array[PackedVector2Array] = []
var _decor_fin := true


func _init(noeud: Node3D) -> void:
	parent = noeud
	_decor_fin = bool(Rendu.parametres(Rendu.niveau)["decor_fin"])


## Tout le décor de la zone.
func construire(zone: Protocole.Zone) -> void:
	_terres.clear()
	_contours.clear()
	for terre in zone.terres:
		_terres.append(terre)
		_contours.append(contour_terre(terre))
	for i in _terres.size():
		if _terres[i].genre in ["jetee", "terre_plein"] and _sous_scene(_terres[i].n, _terres[i].e):
			continue
		if "terres" in remplace and not _terres[i].genre in ["jetee", "terre_plein"]:
			if _terres[i].genre in ["cote", "ile", "roche"]:
				_ajouter_ressac(_contours[i], 1.0)
			continue
		ajouter_terre(_terres[i], _contours[i])
	var feux_balises := {}
	if zone.decor != null:
		for feu in zone.decor.feux:
			if not feu.balise.is_empty():
				feux_balises[feu.balise] = feu
	for balise in zone.balises:
		var feu: Protocole.Feu = feux_balises.get(balise.nom)
		ajouter_balise(balise, feu.hauteur if feu != null else FOYER_BOUEE)
	if zone.decor == null:
		return
	var generiques: Array[Protocole.Volume] = []
	for volume in zone.decor.batiments:
		if ("batiments" in remplace and _sous_tuile(volume.n, volume.e)) or _sous_scene(volume.n, volume.e):
			continue
		if zone.decor.batiments.size() > SEUIL_FUSION and volume.genre not in GENRES_BATIMENTS:
			generiques.append(volume)
		else:
			ajouter_batiment(volume)
	ajouter_batiments_fusionnes(generiques)
	for volume in zone.decor.ouvrages:
		if not _sous_scene(volume.n, volume.e):
			ajouter_ouvrage(volume)
	for amer in zone.decor.amers:
		if "amers" in remplace and _sous_tuile(PackedFloat64Array([amer.n]), PackedFloat64Array([amer.e])):
			continue
		if _sous_scene(PackedFloat64Array([amer.n]), PackedFloat64Array([amer.e])):
			continue
		ajouter_amer(amer)
	for feu in zone.decor.feux:
		if feu.support in ["phare", "tourelle"] and _sous_scene(PackedFloat64Array([feu.n]), PackedFloat64Array([feu.e])):
			continue
		if "amers" in remplace and feu.support == "phare" and _sous_tuile(PackedFloat64Array([feu.n]),
				PackedFloat64Array([feu.e])):
			continue
		ajouter_support(feu)


## 0.21.0 : vrai si le centre des points (n, e) est sous une tuile du décor en tuiles.
func _sous_tuile(n: PackedFloat64Array, e: PackedFloat64Array) -> bool:
	if not sous_tuile.is_valid() or n.is_empty():
		return false
	var cn := 0.0
	var ce := 0.0
	for k in n.size():
		cn += n[k]
		ce += e[k]
	return bool(sous_tuile.call(cn / n.size(), ce / n.size()))


## 0.25.0 : vrai si l'un des points (n, e) est dans l'emprise d'une scène assemblée.
func _sous_scene(n: PackedFloat64Array, e: PackedFloat64Array) -> bool:
	for emprise in emprises_scene:
		for k in n.size():
			if emprise.has_point(Vector2(e[k], -n[k])):
				return true
	return false


## Contour d'une terre dans le plan de la scène (X, Z) = (e, −n).
static func contour_terre(terre: Protocole.Terre) -> PackedVector2Array:
	var contour := PackedVector2Array()
	for i in terre.n.size():
		contour.append(Vector2(terre.e[i], -terre.n[i]))
	return contour


static func point_scene(n: float, e: float, h: float) -> Vector3:
	return Repere.position_godot(n, e, -h)


## Matériau du décor ; options : rugosite, clarte, fenetres (Vector2 : bas et haut des baies), laisse, relief,
## couleur2 et rayures, emission.
func materiau(couleur: Color, options := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER_DECOR
	m.set_shader_parameter("couleur", couleur)
	m.set_shader_parameter("rugosite", float(options.get("rugosite", 0.85)))
	m.set_shader_parameter("clarte", float(options.get("clarte", 0.0)))
	m.set_shader_parameter("emission", float(options.get("emission", 0.0)))
	m.set_shader_parameter("relief", float(options.get("relief", 0.0)))
	m.set_shader_parameter("laisse", float(options.get("laisse", -100.0)))
	if options.has("rayures"):
		m.set_shader_parameter("rayures", float(options["rayures"]))
		m.set_shader_parameter("couleur2", options.get("couleur2", BLANC))
	if options.has("fenetres"):
		var etages: Vector2 = options["fenetres"]
		m.set_shader_parameter("fenetres", 1.0)
		m.set_shader_parameter("etages", etages)
		m.set_shader_parameter("baie", options.get("baie", Vector2(3.2, 3.4)))
		materiaux_fenetres.append(m)
	return m


func _piece(maillage: Mesh, mat: Material, position := Vector3.ZERO, racine: Node3D = null) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = maillage
	instance.material_override = mat
	instance.position = position
	(parent if racine == null else racine).add_child(instance)
	return instance


func _racine(position: Vector3, nom := "") -> Node3D:
	var racine := Node3D.new()
	racine.position = position
	if not nom.is_empty():
		racine.name = nom.validate_node_name()
	parent.add_child(racine)
	return racine


## Terre la plus petite qui contient le point (X, Z), autre que `sauf` ; -1 : aucune.
func _terre_sous(p: Vector2, sauf := -1) -> int:
	var choisie := -1
	var aire := INF
	for i in _contours.size():
		if i == sauf or not Geometry2D.is_point_in_polygon(p, _contours[i]):
			continue
		var a := _aire(_contours[i])
		if a < aire:
			aire = a
			choisie = i
	return choisie


static func _aire(contour: PackedVector2Array) -> float:
	var somme := 0.0
	for i in contour.size():
		var a := contour[i]
		var b := contour[(i + 1) % contour.size()]
		somme += a.x * b.y - b.x * a.y
	return absf(0.5 * somme)


# --- Terres ------------------------------------------------------------------------------------------------------

func ajouter_terre(terre: Protocole.Terre, contour: PackedVector2Array) -> void:
	if not terre.triangles.is_empty():              # 0.19.0 : terre à trous (atelier de zones)
		var sommets := contour.duplicate()
		var anneaux: Array[PackedVector2Array] = [contour]
		for k in terre.trous_n.size():
			var trou := PackedVector2Array()
			for i in terre.trous_n[k].size():
				trou.append(Vector2(terre.trous_e[k][i], -terre.trous_n[k][i]))
			sommets.append_array(trou)
			anneaux.append(trou)
		var maillage := Geometrie.prisme_triangles(sommets, terre.triangles, anneaux, -4.0, terre.altitude)
		if maillage != null:
			var genre_triangles := terre.genre if COULEURS_TERRES.has(terre.genre) else "cote"
			var mat: Material
			if genre_triangles in ["jetee", "terre_plein"]:
				mat = materiau(COULEURS_TERRES[genre_triangles], {"laisse": 1.2, "relief": 0.12})
			else:
				var m := ShaderMaterial.new()          # terrain (parcelles), comme les terres en pente
				m.shader = SHADER_TERRAIN
				m.set_shader_parameter("couleur", COULEURS_TERRES[genre_triangles])
				m.set_shader_parameter("roche", 0.0)
				m.set_shader_parameter("parcelles", 1.0)
				materiaux_terrain.append(m)
				mat = m
			var instance := _piece(maillage, mat)
			instance.name = ("Terre_" + terre.nom).validate_node_name()
		return
	var genre := terre.genre if COULEURS_TERRES.has(terre.genre) else "cote"
	match genre:
		"terre_plein":
			# Murs de quai verticaux en béton, bas mouillé.
			var maillage := Geometrie.prisme(contour, -4.0, terre.altitude)
			if maillage != null:
				_piece(maillage, materiau(COULEURS_TERRES[genre], {"laisse": 1.2, "relief": 0.12}))
		"jetee":
			# Enrochements : pente douce de 6 m vers le rivage de l'emprise, crête à l'altitude.
			var maillage := Geometrie.terre_en_pente(contour, 0.4, terre.altitude, 2.5, 0.25)
			if maillage == null:
				maillage = Geometrie.prisme(contour, -4.0, terre.altitude)
			if maillage != null:
				_piece(maillage, materiau(COULEURS_TERRES[genre], {"relief": 0.35, "laisse": 1.0, "rugosite": 0.95}))
			_ajouter_ressac(contour, 0.8)
		_:
			var profil: Array = PROFILS[genre]
			var base := 0.3
			if genre == "colline":
				var porteuse := _terre_sous(contour[0], _terres.find(terre))
				base = _terres[porteuse].altitude if porteuse >= 0 else 0.3
			var maillage := Geometrie.terre_en_pente(contour, base, maxf(terre.altitude, base + 0.5),
					float(profil[0]), float(profil[1]))
			if maillage == null:
				return
			var m := ShaderMaterial.new()
			m.shader = SHADER_TERRAIN
			m.set_shader_parameter("couleur", COULEURS_TERRES[genre])
			m.set_shader_parameter("roche", 1.0 if genre == "roche" else 0.0)
			m.set_shader_parameter("parcelles", 1.0 if genre == "cote" else 0.0)
			materiaux_terrain.append(m)
			var instance := _piece(maillage, m)
			instance.name = ("Terre_" + terre.nom).validate_node_name()
			if genre != "colline":
				_ajouter_ressac(contour, 1.0 if genre != "roche" else 1.2)


## Écume du ressac le long d'un rivage, sauf au droit des quais (terre-plein).
func _ajouter_ressac(contour: PackedVector2Array, intensite: float) -> void:
	var maillage := Geometrie.ruban_rivage(contour, 14.0, 0.06, intensite)
	if maillage == null:
		return
	# Pas d'écume le long des murs de quai (sommets dans l'emprise élargie d'un terre-plein) : alpha nul.
	var quais: Array[Rect2] = []
	for i in _terres.size():
		if _terres[i].genre == "terre_plein":
			var boite := Rect2(_contours[i][0], Vector2.ZERO)
			for p in _contours[i]:
				boite = boite.expand(p)
			quais.append(boite.grow(25.0))
	quais.append_array(emprises_scene)
	if not quais.is_empty():
		var tableaux := maillage.surface_get_arrays(0)
		var sommets: PackedVector3Array = tableaux[Mesh.ARRAY_VERTEX]
		var couleurs: PackedColorArray = tableaux[Mesh.ARRAY_COLOR]
		for i in sommets.size():
			for boite in quais:
				if boite.has_point(Vector2(sommets[i].x, sommets[i].z)):
					couleurs[i].a = 0.0
		tableaux[Mesh.ARRAY_COLOR] = couleurs
		maillage = ArrayMesh.new()
		maillage.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
	var m := ShaderMaterial.new()
	m.shader = SHADER_ECUME
	m.set_shader_parameter("ressac", 1.0)
	materiaux_ecume.append(m)
	var instance := _piece(maillage, m, Vector3.ZERO, parent_flottant)   # 0.22.0 : à la surface de la mer
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


# --- Bâtiments ---------------------------------------------------------------------------------------------------

## Rectangle orienté d'une emprise à quatre points : centre (X, Z), axe long (angle de rotation Y), largeur, longueur.
static func rectangle(contour: PackedVector2Array) -> Dictionary:
	var centre := Vector2.ZERO
	for p in contour:
		centre += p
	centre /= contour.size()
	var a := contour[0]
	var b := contour[1]
	var c := contour[2]
	var cote1 := a.distance_to(b)
	var cote2 := b.distance_to(c)
	var axe := (b - a) if cote1 >= cote2 else (c - b)
	return {"centre": centre, "angle": atan2(axe.x, axe.y), "longueur": maxf(cote1, cote2),
		"largeur": minf(cote1, cote2)}


func ajouter_batiment(volume: Protocole.Volume) -> void:
	var contour := PackedVector2Array()
	for i in volume.n.size():
		contour.append(Vector2(volume.e[i], -volume.n[i]))
	var bas := volume.base - 3.0           # fondations sous le terrain (relief ondulé)
	var haut := volume.base + volume.hauteur
	if contour.size() != 4:
		var maillage := Geometrie.prisme(contour, bas, haut)
		if maillage != null:
			_piece(maillage, materiau(Color(0.75, 0.73, 0.68), {"fenetres": Vector2(volume.base + 1.0, haut - 1.0)}))
		return
	var r := rectangle(contour)
	var racine := _racine(Vector3(r["centre"].x, 0.0, r["centre"].y), "Batiment_" + volume.nom)
	racine.rotation.y = float(r["angle"])
	var w: float = r["largeur"]
	var l: float = r["longueur"]
	var b := volume.base
	var h := volume.hauteur
	match volume.genre:
		"terminal":
			# Gare maritime : socle, étage vitré en bandeau, toit plat débordant, auvent côté quai.
			_piece(Geometrie.boite(w, l, h * 0.45 + 3.0), materiau(Color(0.84, 0.83, 0.79),
					{"fenetres": Vector2(b + 1.0, b + h * 0.45 - 0.5), "baie": Vector2(4.0, 3.6)}),
					Vector3(0.0, b + h * 0.225 - 1.5, 0.0), racine)
			_piece(Geometrie.boite(w - 0.6, l - 0.6, h * 0.45), materiau(Color(0.2, 0.3, 0.36),
					{"rugosite": 0.15, "fenetres": Vector2(b + h * 0.45, b + h), "baie": Vector2(1.8, 2.2)}),
					Vector3(0.0, b + h * 0.675, 0.0), racine)
			_piece(Geometrie.boite(w + 2.0, l + 2.0, 0.6), materiau(BLANC), Vector3(0.0, b + h * 0.9 + 0.3, 0.0), racine)
			_piece(Geometrie.boite(w + 4.0, 6.0, 0.4), materiau(BLANC), Vector3(0.0, b + 4.5, l * 0.5 + 3.0), racine)
		"bureau":
			# Capitainerie : étages à fenêtres, vigie vitrée sur le toit, mât.
			_piece(Geometrie.boite(w, l, h + 3.0), materiau(Color(0.86, 0.85, 0.8),
					{"fenetres": Vector2(b + 0.8, b + h - 0.8)}), Vector3(0.0, b + h * 0.5 - 1.5, 0.0), racine)
			_piece(Geometrie.boite(w * 0.7, l * 0.6, 3.2), materiau(Color(0.15, 0.22, 0.27), {"rugosite": 0.1,
					"fenetres": Vector2(b + h + 0.2, b + h + 3.0), "baie": Vector2(1.6, 3.0)}),
					Vector3(0.0, b + h + 1.6, 0.0), racine)
			_piece(Geometrie.boite(w * 0.8, l * 0.7, 0.3), materiau(BLANC), Vector3(0.0, b + h + 3.35, 0.0), racine)
			_piece(Geometrie.cylindre(0.08, 0.06, b + h + 3.5, b + h + 12.0, 6), materiau(BLANC), Vector3.ZERO, racine)
		"hangar":
			# Hangar : bardage à nervures, toit à deux pans, grandes portes.
			var murs := h * 0.72
			_piece(Geometrie.boite(w, l, murs + 3.0), materiau(Color(0.56, 0.6, 0.64), {"rayures": 0.0,
					"relief": 0.05}), Vector3(0.0, b + murs * 0.5 - 1.5, 0.0), racine)
			_piece(Geometrie.toit(w + 0.8, l + 0.6, b + murs, b + h), materiau(Color(0.42, 0.45, 0.5), {"rugosite": 0.5}),
					Vector3.ZERO, racine)
			for s: float in [-1.0, 1.0]:
				_piece(Geometrie.boite(w * 0.5, 0.2, murs * 0.75), materiau(Color(0.3, 0.33, 0.36)),
						Vector3(0.0, b + murs * 0.375, s * (l * 0.5 + 0.05)), racine)
		"bourg":
			_maisons(racine, w, l, b, h)
		"industrie":
			# Centrale : halle principale, bâtiment annexe, conduites.
			_piece(Geometrie.boite(w, l, h + 3.0), materiau(Color(0.6, 0.59, 0.56), {"relief": 0.06,
					"fenetres": Vector2(b + 2.0, b + h - 2.0), "baie": Vector2(5.0, 5.0)}),
					Vector3(0.0, b + h * 0.5 - 1.5, 0.0), racine)
			_piece(Geometrie.boite(w * 0.4, l * 0.3, h * 0.6 + 3.0), materiau(Color(0.52, 0.52, 0.5)),
					Vector3(w * 0.25, b + h * 0.3 - 1.5, l * 0.55), racine)
			for k in 3:
				_piece(Geometrie.boite(0.8, l * 0.9, 0.8), materiau(Color(0.45, 0.45, 0.43)),
						Vector3(-w * 0.5 - 0.6, b + 4.0 + k * 1.4, 0.0), racine)
		_:
			_piece(Geometrie.boite(w, l, h + 3.0), materiau(Color(0.75, 0.73, 0.68),
					{"fenetres": Vector2(b + 1.0, b + h - 1.0)}), Vector3(0.0, b + h * 0.5 - 1.5, 0.0), racine)


## 0.19.0 : bâtiments sans genre du simulateur, extrudés de leur pied à leur hauteur publiée, dans un seul maillage.
func ajouter_batiments_fusionnes(volumes: Array[Protocole.Volume]) -> void:
	if volumes.is_empty():
		return
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for volume in volumes:
		var contour := PackedVector2Array()
		for i in volume.n.size():
			contour.append(Vector2(volume.e[i], -volume.n[i]))
		var triangles := Geometry2D.triangulate_polygon(contour)
		if triangles.is_empty():
			continue
		var haut := volume.base + volume.hauteur
		for k in range(0, triangles.size(), 3):
			var a := contour[triangles[k]]
			var b := contour[triangles[k + 1]]
			var c := contour[triangles[k + 2]]
			Geometrie._triangle(surface, Vector3(a.x, haut, a.y), Vector3(b.x, haut, b.y), Vector3(c.x, haut, c.y),
					Vector3.UP)
		Geometrie.parois(surface, contour, volume.base - 3.0, haut)
	var instance := _piece(surface.commit(), materiau(Color(0.72, 0.7, 0.66), {"relief": 0.04}))
	instance.name = "Batiments"


## Bourg : emprise découpée en maisons (environ 9 × 11 m, ruelles de 3 m) à murs clairs et toits de tuiles (ESTIME).
func _maisons(racine: Node3D, w: float, l: float, b: float, h: float) -> void:
	var colonnes := maxi(roundi(w / 12.0), 1)
	var rangs := maxi(roundi(l / 13.0), 1)
	var largeur := w / colonnes - 3.0
	var longueur := l / rangs - 3.0
	for i in colonnes:
		for j in rangs:
			var graine := Geometrie.bruit(i * 1.7 + 0.3, j * 2.3 + 0.7)
			var murs := maxf(h * (0.55 + 0.25 * graine), 3.0)
			var x := -0.5 * w + (i + 0.5) * w / colonnes
			var z := -0.5 * l + (j + 0.5) * l / rangs
			var teinte := Color(0.9, 0.86, 0.76).lerp(Color(0.82, 0.78, 0.7), graine)
			_piece(Geometrie.boite(largeur, longueur, murs + 3.0), materiau(teinte,
					{"fenetres": Vector2(b + 0.9, b + murs - 0.4), "baie": Vector2(2.6, 2.8)}),
					Vector3(x, b + murs * 0.5 - 1.5, z), racine)
			var faitage := b + murs + minf(largeur, longueur) * 0.38
			var toit := _piece(Geometrie.toit(minf(largeur, longueur) + 0.6, maxf(largeur, longueur) + 0.4, b + murs,
					faitage), materiau(TUILES.lerp(Color(0.5, 0.22, 0.14), graine), {"rugosite": 0.8}),
					Vector3(x, 0.0, z), racine)
			if largeur > longueur:
				toit.rotation.y = PI / 2.0


# --- Ouvrages -------------------------------------------------------------------------------------------------------

func ajouter_ouvrage(volume: Protocole.Volume) -> void:
	match volume.genre:
		"defense":
			_segments(volume, materiau(NOIR, {"rugosite": 0.7}))
		"duc_d_albe":
			_duc_d_albe(volume)
		"quai":
			_segments(volume, materiau(Color(0.84, 0.83, 0.78), {"rugosite": 0.8}))
			if _decor_fin:
				_equiper_quai(volume)
		_:
			_segments(volume, materiau(Color(0.82, 0.8, 0.72)))


## Boîtes le long des segments d'un ouvrage (largeur et hauteur publiées).
func _segments(volume: Protocole.Volume, mat: Material) -> void:
	for i in range(volume.n.size() - 1):
		var a := point_scene(volume.n[i], volume.e[i], volume.base)
		var b := point_scene(volume.n[i + 1], volume.e[i + 1], volume.base)
		var longueur := Vector2(b.x - a.x, b.z - a.z).length()
		if longueur <= 0.0:
			continue
		var instance := _piece(Geometrie.boite(volume.largeur, longueur, volume.hauteur), mat,
				(a + b) * 0.5 + Vector3(0.0, volume.hauteur * 0.5, 0.0))
		instance.rotation.y = atan2(b.x - a.x, b.z - a.z)


## Duc-d'Albe : tête en béton de 2,5 m sur pieux d'acier (ESTIME), bitte d'amarrage.
func _duc_d_albe(volume: Protocole.Volume) -> void:
	var contour := PackedVector2Array()
	for i in volume.n.size():
		var p := Vector2(volume.e[i], -volume.n[i])
		if contour.is_empty() or p.distance_to(contour[0]) > 0.01:
			contour.append(p)
	var haut := volume.base + volume.hauteur
	var tete := Geometrie.prisme(contour, haut - 2.5, haut)
	if tete == null:
		return
	_piece(tete, materiau(BETON, {"relief": 0.1}))
	var centre := Vector2.ZERO
	for p in contour:
		centre += p
	centre /= contour.size()
	for p in contour:
		var pieu := centre.lerp(p, 0.7)
		_piece(Geometrie.cylindre(0.45, 0.45, -3.0, haut - 2.5, 10), materiau(Color(0.25, 0.22, 0.2), {"laisse": 1.0}),
				Vector3(pieu.x, 0.0, pieu.y))
	_piece(Geometrie.cylindre(0.3, 0.25, haut, haut + 0.6, 10), materiau(Color(0.15, 0.15, 0.15)),
			Vector3(centre.x, 0.0, centre.y))


## Quai : bittes d'amarrage tous les 20 m à 1 m de l'arête, lampadaires tous les 45 m à 12 m, côté terre.
func _equiper_quai(volume: Protocole.Volume) -> void:
	for i in range(volume.n.size() - 1):
		var a := Vector2(volume.e[i], -volume.n[i])
		var b := Vector2(volume.e[i + 1], -volume.n[i + 1])
		var longueur := a.distance_to(b)
		if longueur < 5.0:
			continue
		var t := (b - a) / longueur
		var normale := Vector2(-t.y, t.x)
		if _terre_sous((a + b) * 0.5 + normale * 6.0) < 0:
			normale = -normale
		var sol := volume.base + volume.hauteur
		var s := 10.0
		while s < longueur - 5.0:
			var p := a + t * s + normale * 1.0
			_piece(Geometrie.cylindre(0.22, 0.28, sol, sol + 0.7, 10), materiau(Color(0.12, 0.12, 0.12)),
					Vector3(p.x, 0.0, p.y))
			s += 20.0
		s = 20.0
		while s < longueur - 5.0:
			var p := a + t * s + normale * 12.0
			_lampadaire(Vector3(p.x, sol, p.y), 12.0)
			s += 45.0


## Lampadaire : mât, crosse, lanterne ; point lumineux orangé la nuit (sodium).
func _lampadaire(pied: Vector3, hauteur: float) -> void:
	_piece(Geometrie.cylindre(0.12, 0.08, 0.0, hauteur, 6), materiau(Color(0.5, 0.52, 0.54)), pied)
	_piece(Geometrie.boite(0.5, 1.0, 0.25), materiau(Color(0.3, 0.3, 0.3)), pied + Vector3(0.0, hauteur, 0.0))
	ajouter_lampe(pied + Vector3(0.0, hauteur - 0.2, 0.0), Color(1.0, 0.72, 0.38), 4000.0, 6.0)


## Point lumineux du décor (lampadaire, feu d'obstacle), animé par la passerelle.
func ajouter_lampe(position: Vector3, couleur: Color, portee: float, taille_px: float) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(1.0, 1.0)
	var noeud := MeshInstance3D.new()
	noeud.mesh = quad
	var mat := ShaderMaterial.new()
	mat.shader = SHADER_FEU
	mat.set_shader_parameter("taille_px", taille_px)
	mat.set_shader_parameter("couleur", couleur)
	noeud.material_override = mat
	noeud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	noeud.position = position
	noeud.extra_cull_margin = 16384.0
	noeud.visible = false
	parent.add_child(noeud)
	lampes.append({"noeud": noeud, "materiau": mat, "couleur": couleur, "portee": portee})


# --- Amers ---------------------------------------------------------------------------------------------------------

func ajouter_amer(amer: Protocole.Amer) -> void:
	var racine := _racine(point_scene(amer.n, amer.e, amer.base), "Amer_" + amer.nom)
	var h := amer.hauteur
	match amer.genre:
		"chateau_eau":
			# Château d'eau en champignon : fût conique, évasement, réservoir, toit en cône surbaissé.
			var beton := materiau(Color(0.86, 0.85, 0.81), {"relief": 0.05})
			_piece(Geometrie.cylindre(2.6, 2.0, -3.0, h * 0.62, 16), beton, Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(2.0, 7.5, h * 0.62, h * 0.74, 20), beton, Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(7.5, 7.5, h * 0.74, h * 0.94, 24), beton, Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(7.7, 0.6, h * 0.94, h, 24), materiau(Color(0.7, 0.7, 0.68)), Vector3.ZERO, racine)
			ajouter_lampe(racine.position + Vector3(0.0, h + 0.3, 0.0), Color(1.0, 0.12, 0.08), 9000.0, 5.0)
		"clocher":
			# Église : nef à toit d'ardoise, clocher carré à abat-sons, flèche octogonale d'ardoise, croix.
			var pierre := materiau(Color(0.78, 0.74, 0.64), {"relief": 0.08})
			var tour := h * 0.55
			_piece(Geometrie.boite(6.5, 6.5, tour + 3.0), pierre, Vector3(0.0, tour * 0.5 - 1.5, 0.0), racine)
			for s: float in [-1.0, 1.0]:
				_piece(Geometrie.boite(1.4, 0.2, 2.6), materiau(Color(0.12, 0.12, 0.12)),
						Vector3(0.0, tour - 2.2, s * 3.3), racine)
				_piece(Geometrie.boite(0.2, 1.4, 2.6), materiau(Color(0.12, 0.12, 0.12)),
						Vector3(s * 3.3, tour - 2.2, 0.0), racine)
			_piece(Geometrie.fleche(4.4, tour, h - 1.5, 8), materiau(ARDOISE, {"rugosite": 0.55}), Vector3.ZERO, racine)
			_piece(Geometrie.boite(0.15, 0.15, 1.8), materiau(Color(0.3, 0.3, 0.28)), Vector3(0.0, h - 0.6, 0.0), racine)
			_piece(Geometrie.boite(0.9, 0.15, 0.15), materiau(Color(0.3, 0.3, 0.28)), Vector3(0.0, h - 0.4, 0.0), racine)
			_piece(Geometrie.boite(11.0, 26.0, 9.0 + 3.0), pierre, Vector3(0.0, 3.0, 16.0), racine)
			_piece(Geometrie.toit(12.0, 27.0, 9.0, 15.0), materiau(ARDOISE, {"rugosite": 0.55}),
					Vector3(0.0, 0.0, 16.0), racine)
		"cheminee":
			# Cheminée : bandes rouges et blanches (balisage d'obstacle), deux galeries, feux d'obstacle rouges.
			var bandes := 7
			for k in bandes:
				var couleur := ROUGE if k % 2 == 0 else BLANC
				_piece(Geometrie.cylindre(3.2 - 1.0 * k / bandes, 3.2 - 1.0 * (k + 1) / bandes, h * k / bandes - (
						3.0 if k == 0 else 0.0), h * (k + 1) / bandes, 16), materiau(couleur, {"clarte": 0.06}),
						Vector3.ZERO, racine)
			for f: float in [0.55, 0.92]:
				var r := 3.2 - 1.0 * f + 0.9
				_piece(Geometrie.cylindre(r, r, h * f - 0.2, h * f, 16), materiau(Color(0.3, 0.3, 0.3)), Vector3.ZERO,
						racine)
				ajouter_lampe(racine.position + Vector3(r, h * f + 0.5, 0.0), Color(1.0, 0.12, 0.08), 12000.0, 5.0)
			_piece(Geometrie.cylindre(2.25, 2.2, h - 0.5, h, 16), materiau(Color(0.1, 0.1, 0.1)), Vector3.ZERO, racine)
			ajouter_lampe(racine.position + Vector3(0.0, h + 0.5, 0.0), Color(1.0, 0.12, 0.08), 12000.0, 6.0)
		"grue":
			_grue(racine, h)
		_:
			_piece(Geometrie.boite(4.0, 4.0, h), materiau(Color(0.7, 0.7, 0.7)), Vector3(0.0, h * 0.5, 0.0), racine)


## Grue portuaire sur portique (ESTIME) : quatre pieds, plate-forme, cabine et machinerie, fût, flèche inclinée vers
## le quai et contre-flèche ; jaune.
func _grue(racine: Node3D, h: float) -> void:
	var jaune := materiau(JAUNE, {"rugosite": 0.6})
	var portique := 8.0
	for sx: float in [-1.0, 1.0]:
		for sz: float in [-1.0, 1.0]:
			_piece(Geometrie.boite(0.9, 0.9, portique), jaune, Vector3(sx * 4.0, portique * 0.5, sz * 4.0), racine)
	_piece(Geometrie.boite(9.5, 9.5, 1.2), jaune, Vector3(0.0, portique + 0.6, 0.0), racine)
	_piece(Geometrie.cylindre(1.4, 1.2, portique + 1.2, h * 0.62, 12), jaune, Vector3.ZERO, racine)
	_piece(Geometrie.boite(5.5, 8.0, 4.5), materiau(Color(0.85, 0.85, 0.82)), Vector3(0.0, h * 0.62 + 2.2, 1.5), racine)
	_piece(Geometrie.boite(1.8, 2.0, 2.2), materiau(Color(0.2, 0.28, 0.32), {"rugosite": 0.15}),
			Vector3(1.8, h * 0.62 + 1.4, -3.2), racine)
	# Flèche : 36 m, relevée de 25°, vers −Z (le quai) ; contre-flèche.
	var fleche := Node3D.new()
	fleche.position = Vector3(0.0, h * 0.62 + 1.0, -2.5)
	fleche.rotation.x = deg_to_rad(25.0)
	racine.add_child(fleche)
	_piece(Geometrie.boite(1.2, 36.0, 1.4), jaune, Vector3(0.0, 0.0, -18.0), fleche)
	_piece(Geometrie.boite(1.0, 8.0, 1.0), jaune, Vector3(0.0, h * 0.62 + 4.8, 6.0), racine)
	_piece(Geometrie.boite(2.4, 2.4, 2.0), materiau(Color(0.3, 0.3, 0.3)), Vector3(0.0, h * 0.62 + 4.0, 9.5), racine)
	ajouter_lampe(racine.position + Vector3(0.0, h * 0.62 + 7.0, 6.0), Color(1.0, 0.12, 0.08), 8000.0, 4.0)


# --- Supports des feux -------------------------------------------------------------------------------------------

func ajouter_support(feu: Protocole.Feu) -> void:
	if not feu.support in ["phare", "tourelle", "mat"]:
		return
	var racine := _racine(point_scene(feu.n, feu.e, 0.0), "Support_" + feu.nom)
	var haut := maxf(feu.hauteur - 1.0, 1.0)
	match feu.support:
		"phare":
			# Phare : tour blanche tronconique, galerie, lanterne vitrée, dôme rouge ; maison de gardien.
			_piece(Geometrie.cylindre(3.4, 2.4, -2.0, haut - 2.0, 20), materiau(BLANC, {"clarte": 0.05}), Vector3.ZERO,
					racine)
			_piece(Geometrie.cylindre(3.4, 3.4, haut - 2.0, haut - 1.6, 20), materiau(ROUGE), Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(3.3, 3.3, haut - 1.6, haut - 0.6, 20), materiau(Color(0.15, 0.15, 0.15)),
					Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(1.6, 1.6, haut - 1.6, haut + 1.6, 12), materiau(Color(0.25, 0.32, 0.35),
					{"rugosite": 0.1}), Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(1.8, 0.3, haut + 1.6, haut + 3.0, 12), materiau(ROUGE), Vector3.ZERO, racine)
			for k in 6:
				_piece(Geometrie.boite(0.5, 0.15, 1.2), materiau(Color(0.12, 0.14, 0.16)),
						Vector3(0.0, haut * (0.2 + 0.11 * k), 2.75 - 0.08 * k), racine)
		"tourelle":
			var couleur := BLANC if feu.couleur == "blanc" else (ROUGE if feu.couleur == "rouge" else VERT)
			_piece(Geometrie.cylindre(1.6, 1.1, -2.0, haut - 0.6, 16), materiau(couleur, {"clarte": CLARTE_MARQUES}),
					Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(1.5, 1.5, haut - 0.6, haut - 0.4, 16), materiau(Color(0.2, 0.2, 0.2)),
					Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(0.45, 0.45, haut - 0.4, haut + 1.4, 10), materiau(Color(0.2, 0.25, 0.28),
					{"rugosite": 0.1}), Vector3.ZERO, racine)
			_piece(Geometrie.cylindre(0.5, 0.1, haut + 1.4, haut + 1.8, 10), materiau(couleur), Vector3.ZERO, racine)
			if not feu.secteurs.is_empty():
				_voyant_alignement(racine, feu, haut - 3.0)
		"mat":
			_piece(Geometrie.cylindre(0.2, 0.15, 0.0, haut + 0.5, 8), materiau(Color(0.85, 0.85, 0.85)), Vector3.ZERO,
					racine)
			if not feu.secteurs.is_empty():
				_voyant_alignement(racine, feu, haut - 3.6)
			else:
				_piece(Geometrie.boite(2.0, 0.1, 1.5), materiau(BLANC), Vector3(0.0, haut - 0.6, 0.0), racine)


## Voyant d'alignement : panneau rectangulaire blanc à bande verticale rouge, tourné vers le large (direction moyenne
## du secteur du feu), sous le foyer.
func _voyant_alignement(racine: Node3D, feu: Protocole.Feu, centre: float) -> void:
	var secteur: Array = feu.secteurs[0]
	var relevement := 0.5 * (float(secteur[0]) + float(secteur[1]))   # relèvement vrai du feu depuis le large
	var voyant := Node3D.new()
	voyant.position = Vector3(0.0, centre, 0.0)
	# Le panneau fait face au large : normale vers le relèvement + 180° (X = Est, Z = Sud).
	var vers_large := relevement + PI
	voyant.rotation.y = -vers_large + PI
	racine.add_child(voyant)
	_piece(Geometrie.boite(3.0, 0.15, 4.5), materiau(BLANC, {"clarte": CLARTE_MARQUES}), Vector3.ZERO, voyant)
	_piece(Geometrie.boite(1.0, 0.2, 4.5), materiau(ROUGE, {"clarte": CLARTE_MARQUES}), Vector3.ZERO, voyant)


# --- Balisage -----------------------------------------------------------------------------------------------------

## Bouée AISM région A à son foyer `foyer` (m au-dessus de l'eau).
func ajouter_balise(balise: Protocole.Balise, foyer: float) -> void:
	var racine := _racine(point_scene(balise.n, balise.e, 0.0), "Balise_" + balise.nom)
	if parent_flottant != null:
		racine.reparent(parent_flottant, false)      # 0.22.0 : la bouée flotte avec la marée
	var sommet := foyer - 0.35                  # haut de la superstructure, sous la lanterne
	# 0.19.0 : marque décrite par sa source (bouée charpente latérale, tourelle).
	if balise.forme == "tourelle" or (balise.forme == "charpente" and balise.genre.begins_with("laterale_")):
		_marque_selon_source(racine, balise, foyer, sommet)
		return
	match balise.genre:
		"laterale_babord":
			_flotteur(racine, 1.2, ROUGE)
			_marque(racine, Geometrie.cylindre(0.8, 0.8, 1.0, sommet, 16), ROUGE)
			_lanterne(racine, foyer, ROUGE)
			_marque(racine, Geometrie.cylindre(0.3, 0.3, foyer + 0.55, foyer + 1.15, 12), ROUGE)
		"laterale_tribord":
			_flotteur(racine, 1.2, VERT)
			_marque(racine, Geometrie.cylindre(0.9, 0.12, 1.0, sommet + 0.2, 16), VERT)
			_lanterne(racine, foyer, VERT)
			_marque(racine, Geometrie.cylindre(0.34, 0.0, foyer + 0.55, foyer + 1.2, 12), VERT)
		"danger_isole":
			_charpente(racine, [NOIR, ROUGE, NOIR], sommet)
			_lanterne(racine, foyer, NOIR)
			_marque(racine, Geometrie.sphere(0.3), NOIR, Vector3(0.0, foyer + 0.85, 0.0))
			_marque(racine, Geometrie.sphere(0.3), NOIR, Vector3(0.0, foyer + 1.55, 0.0))
		"eaux_saines":
			_flotteur(racine, 1.3, ROUGE, BLANC)
			var fut := _marque(racine, Geometrie.cylindre(0.75, 0.5, 1.0, sommet, 16), ROUGE)
			var m := fut.material_override as ShaderMaterial
			m.set_shader_parameter("couleur2", BLANC)
			m.set_shader_parameter("rayures", 8.0)
			_lanterne(racine, foyer, ROUGE)
			_marque(racine, Geometrie.sphere(0.35), ROUGE, Vector3(0.0, foyer + 0.9, 0.0))
		"speciale":
			_charpente(racine, [JAUNE], sommet)
			_lanterne(racine, foyer, JAUNE)
			for angle: float in [PI / 4.0, -PI / 4.0]:
				var branche := _marque(racine, Geometrie.boite(0.14, 0.14, 0.95), JAUNE, Vector3(0.0, foyer + 0.95, 0.0))
				branche.rotation.z = angle
		_:
			if balise.genre.begins_with("cardinale_"):
				# Bandes de bas en haut : le noir est du côté où pointent les cônes (Nord : noir sur jaune ; Sud : jaune
				# sur noir ; Est : noir à bande jaune ; Ouest : jaune à bande noire).
				var bandes := {"cardinale_nord": [JAUNE, NOIR], "cardinale_sud": [NOIR, JAUNE],
						"cardinale_est": [NOIR, JAUNE, NOIR], "cardinale_ouest": [JAUNE, NOIR, JAUNE]}
				_charpente(racine, bandes[balise.genre], sommet)
				_lanterne(racine, foyer, JAUNE)
				var pointes := {"cardinale_nord": [true, true], "cardinale_sud": [false, false],
						"cardinale_est": [true, false], "cardinale_ouest": [false, true]}
				var sens: Array = pointes[balise.genre]
				# Voyant : deux cônes noirs de 0,6 m de base sur un mât, au-dessus de la lanterne (haut puis bas).
				_marque(racine, Geometrie.cylindre(0.05, 0.05, foyer + 0.3, foyer + 2.1, 6), NOIR)
				for k in 2:
					var bas := foyer + 0.5 + 0.85 * (1 - k)
					var en_haut: bool = sens[k]
					_marque(racine, Geometrie.cylindre(0.38 if en_haut else 0.0, 0.0 if en_haut else 0.38, bas,
							bas + 0.6, 14), NOIR)
			else:
				_charpente(racine, [Color(0.6, 0.6, 0.6)], sommet)
				_lanterne(racine, foyer, Color(0.6, 0.6, 0.6))


## 0.19.0 : couleurs publiées d'une marque (de haut en bas), ou celle de son genre.
func couleurs_marque(balise: Protocole.Balise) -> Array[Color]:
	var couleurs: Array[Color] = []
	for nom in balise.couleurs.split(",", false):
		if COULEURS_NOMMEES.has(nom.strip_edges()):
			couleurs.append(COULEURS_NOMMEES[nom.strip_edges()])
	if couleurs.is_empty():
		couleurs.append(ROUGE if balise.genre == "laterale_babord" else (VERT if balise.genre == "laterale_tribord"
				else Color(0.6, 0.6, 0.6)))
	return couleurs


## 0.19.0 : bouée charpente latérale (flotteur, fût, voyant cylindrique ou conique) ou tourelle (fût maçonné aux
## couleurs publiées, de haut en bas, voyant de son genre). Dimensions : ESTIME, ordre de grandeur (guide AISM G1066).
func _marque_selon_source(racine: Node3D, balise: Protocole.Balise, foyer: float, sommet: float) -> void:
	var couleurs := couleurs_marque(balise)
	var principale := couleurs[0]
	if balise.forme == "tourelle":
		var bas := 0.0
		var pas := sommet / couleurs.size()
		for k in couleurs.size():                 # bandes de haut en bas : la première en haut
			var couleur := couleurs[couleurs.size() - 1 - k]
			_marque(racine, Geometrie.cylindre(1.6 - 0.3 * k, 1.6 - 0.3 * (k + 1), bas + k * pas,
					bas + (k + 1) * pas, 16), couleur)
	else:
		var bandes: Array = []
		for k in couleurs.size():
			bandes.append(couleurs[couleurs.size() - 1 - k])
		_charpente(racine, bandes, sommet)
	_lanterne(racine, foyer, principale)
	if balise.genre == "laterale_babord":
		_marque(racine, Geometrie.cylindre(0.3, 0.3, foyer + 0.55, foyer + 1.15, 12), ROUGE)
	elif balise.genre == "laterale_tribord":
		_marque(racine, Geometrie.cylindre(0.34, 0.0, foyer + 0.55, foyer + 1.2, 12), VERT)


func _marque(racine: Node3D, maillage: Mesh, couleur: Color, position := Vector3.ZERO) -> MeshInstance3D:
	return _piece(maillage, materiau(couleur, {"clarte": CLARTE_MARQUES, "rugosite": 0.55}), position, racine)


## Flotteur : cylindre de 2·rayon m, franc-bord 1 m, tirant d'eau 1,5 m, liston noir (défense) à la flottaison.
func _flotteur(racine: Node3D, rayon: float, couleur: Color, couleur2 := Color(-1, 0, 0)) -> void:
	var flotteur := _marque(racine, Geometrie.cylindre(rayon, rayon, -1.5, 1.0, 20), couleur)
	if couleur2.r >= 0.0:
		var m := flotteur.material_override as ShaderMaterial
		m.set_shader_parameter("couleur2", couleur2)
		m.set_shader_parameter("rayures", 8.0)
	_piece(Geometrie.cylindre(rayon + 0.08, rayon + 0.08, 0.2, 0.5, 20), materiau(Color(0.08, 0.08, 0.08)), Vector3.ZERO,
			racine)


## Bouée charpente : flotteur de 2,6 m et fût tronconique à bandes horizontales (de bas en haut) jusqu'à `sommet`.
func _charpente(racine: Node3D, bandes: Array, sommet: float) -> void:
	_flotteur(racine, 1.3, bandes[0])
	var bas := 1.0
	var pas := (sommet - bas) / bandes.size()
	for k in bandes.size():
		var r0 := lerpf(0.75, 0.45, float(k) / bandes.size())
		var r1 := lerpf(0.75, 0.45, float(k + 1) / bandes.size())
		_marque(racine, Geometrie.cylindre(r0, r1, bas + pas * k, bas + pas * (k + 1), 16), bandes[k])


## Lanterne au foyer, socle de la couleur du haut, réflecteur radar (décor fin).
func _lanterne(racine: Node3D, foyer: float, couleur: Color) -> void:
	_piece(Geometrie.cylindre(0.32, 0.32, foyer - 0.35, foyer - 0.2, 12), materiau(couleur), Vector3.ZERO, racine)
	_piece(Geometrie.cylindre(0.16, 0.16, foyer - 0.2, foyer + 0.2, 10), materiau(Color(0.35, 0.4, 0.42),
			{"rugosite": 0.15}), Vector3.ZERO, racine)
	_piece(Geometrie.cylindre(0.2, 0.05, foyer + 0.2, foyer + 0.32, 10), materiau(Color(0.15, 0.15, 0.15)),
			Vector3.ZERO, racine)
	if _decor_fin:
		var reflecteur := _piece(Geometrie.boite(0.45, 0.45, 0.45), materiau(Color(0.7, 0.72, 0.74), {"rugosite": 0.3}),
				Vector3(0.55, foyer - 0.9, 0.0), racine)
		reflecteur.rotation = Vector3(deg_to_rad(35.0), deg_to_rad(45.0), 0.0)
