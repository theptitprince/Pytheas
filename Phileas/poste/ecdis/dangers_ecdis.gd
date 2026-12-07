# ETDEL © 2026 — Phileas ECDIS : dangers de la carte (Safety Checking, contrôle de la route), fonctions pures
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, « UG c-p ») : la carte reçue (rendu S-57 des cellules,
# pytheas/outils/rendu_s57.py) est confrontée à une région (polygone convexe du plan de la zone, n Nord grille, e Est) :
# - région de sécurité du navire (UG 4-74 à 4-76, 3-45) : coque élargie de l'Added Breadth de chaque bord, prolongée le
#   long du COG de la longueur du Look-Ahead (« dog legged rectangle » quand le COG diffère du cap : enveloppe convexe de
#   la coque et de la coque déplacée) ;
# - région de la route (UG 8-20, 8-21) : par branche et par virage, couloir des limites XTD élargi d'une demi-largeur du
#   navire (« Route safety region buffer = cross track error limit + ½ ship beam »).
# Dangers et zones de prudence (UG 3-45, 4-72) : « Contours, prohibited areas, and areas with special conditions are
# considered dangerous if their depth is less than own ship's safety depth or no depth is defined ». Retenu :
# - dangers (Chart Dangers) : zones de profondeur (DEPARE, DRGARE) dont DRVAL1 est sous le Safety Contour réglé ou
#   absent (même règle que la teinte de la carte), terre (LNDARE), zones non hydrographiées (UNSARE) ; ouvrages (SLCONS,
#   PONTON, FLODOC, DRYDOC, CAUSWY, MORFAC) ; dangers isolés (OBSTRN, WRECKS, UWTROC) dont la cote VALSOU est sous le
#   Safety Contour ou inconnue ; sondes sous la Safety Depth (comme leur teinte) hors d'une zone déjà dangereuse ;
# - prudence (Chart Cautions) : zones à conditions particulières que porte le rendu, ESTIME d'après la liste de l'OMI
#   MSC.232(82), appendice 4, citée de mémoire (texte absent du poste ; question ouverte) : TSEZNE, ISTZNE, PRCARE,
#   TWRTPT, DWRTPT, FAIRWY, RESARE, CTNARE, PRDARE, MIPARE, SPLARE, ACHARE, OFSPLF.
# Objets au-dessus de l'eau (tirant d'air, Safety Height) : non contrôlés, le rendu ne porte pas VERCLR.
# Intersections : séparation des axes entre polygones convexes (triangles des surfaces, segments des lignes, points).
extends RefCounted

const Route := preload("res://poste/ecdis/route_ecdis.gd")
const Protocole := preload("res://reseau/protocole.gd")

const ZONES_PROFONDEUR := ["DEPARE", "DRGARE"]
const TERRE := ["LNDARE", "UNSARE"]
const OUVRAGES := ["SLCONS", "PONTON", "FLODOC", "DRYDOC", "CAUSWY", "MORFAC"]
const DANGERS_ISOLES := ["OBSTRN", "WRECKS", "UWTROC"]
const PRUDENCE := ["TSEZNE", "ISTZNE", "PRCARE", "TWRTPT", "DWRTPT", "FAIRWY", "RESARE", "CTNARE", "PRDARE", "MIPARE",
		"SPLARE", "ACHARE", "OFSPLF"]
const DANGER := "danger"
const PRUDENT := "prudence"
## Pas d'angle des morceaux d'un virage dans la région de la route (rad, ESTIME : flèche sous 0,4 % du rayon).
const PAS_VIRAGE := 0.1745


# --- Index de la carte -------------------------------------------------------------------------------------------------

## Côté (m) des cases de la grille de l'index (ESTIME : quelques dizaines d'éléments par case sur la cellule d'essai).
const CASE := 500.0

## Objets de la carte à contrôler, tirés des rendus `rendus` (cellules de la zone) : Safety Contour réglé `contour` (m),
## comparé à DRVAL1 comme la teinte des zones de profondeur de la carte (CarteS57.jeton_profondeur) et à la cote des
## dangers isolés (S-52, procédure des dangers isolés : isobathe de sécurité) ; Safety Depth `securite` (m) pour les
## sondes, comme leur teinte sur la carte. Rend {objets: [{cle, c, genre (DANGER ou PRUDENT), profondeur (zone qui fait
## franchir l'isobathe de sécurité), forme (« surface », « ligne », « point »), a, cellule, sommets (triangles à plat,
## segments ou point, n, e), plus_fines (emprises des cellules d'usage plus grand)}], sondes: [{cle, p, cote, cellule,
## plus_fines}], grille: case → PackedInt32Array [rang de l'objet, rang de l'élément]…, grille_sondes: case →
## PackedInt32Array}. Choix des cellules comme la carte (socle/carte_s57/carte_s57.gd) : un élément dans l'emprise d'une
## cellule plus fine (usage plus grand) est écarté à la recherche, la plus fine qui couvre l'endroit fait foi.
static func index(rendus: Array, contour: float, securite: float) -> Dictionary:
	var idx := index_neuf(rendus)
	while not index_pas(idx, contour, securite):
		pass
	return idx


## Index construit cellule par cellule (une cellule par appel d'index_pas) pour ne pas bloquer l'image : index_neuf, puis
## index_pas jusqu'à ce qu'il rende vrai ; l'index (mêmes clés que index) est alors complet.
static func index_neuf(rendus: Array) -> Dictionary:
	var emprises: Array = []                     # [Rect2 (n, e), usage]
	for rendu: Dictionary in rendus:
		var em: Dictionary = rendu.get("emprise", {})
		if not em.is_empty() and float(em.get("n_max", 0.0)) > float(em.get("n_min", 0.0)):
			emprises.append([Rect2(float(em["n_min"]), float(em["e_min"]), float(em["n_max"]) - float(em["n_min"]),
					float(em["e_max"]) - float(em["e_min"])), int(rendu.get("usage", 0))])
	var objets: Array[Dictionary] = []
	var sondes: Array[Dictionary] = []
	return {"objets": objets, "sondes": sondes, "grille": {}, "grille_sondes": {}, "_emprises": emprises,
			"_rendus": rendus, "_rang": 0}


static func index_pas(idx: Dictionary, contour: float, securite: float) -> bool:
	var rendus: Array = idx["_rendus"]
	var rang: int = idx["_rang"]
	if rang >= rendus.size():
		return true
	idx["_rang"] = rang + 1
	var objets: Array[Dictionary] = idx["objets"]
	var sondes: Array[Dictionary] = idx["sondes"]
	var n_objets := objets.size()
	var n_sondes := sondes.size()
	var rendu: Dictionary = rendus[rang]
	var cellule := str(rendu.get("cellule", ""))
	var usage := int(rendu.get("usage", 0))
	var fines: Array[Rect2] = []
	for em: Array in idx["_emprises"]:
		if int(em[1]) > usage:
			fines.append(em[0])
	var surfaces: Array = rendu.get("surfaces", [])
	for i in surfaces.size():
		var s: Dictionary = surfaces[i]
		var genre := _genre(str(s["c"]), s.get("a", {}), contour)
		if genre.is_empty():
			continue
		var plat: Array = s["s"]
		var t: Array = s["t"]
		var sommets := PackedVector2Array()
		sommets.resize(t.size())
		for k in t.size():
			var j := int(t[k])
			sommets[k] = Vector2(float(plat[2 * j]), float(plat[2 * j + 1]))
		_ajouter(objets, "%s|s%d" % [cellule, i], s, genre, "surface", cellule, sommets, fines)
	var lignes: Array = rendu.get("lignes", [])
	for i in lignes.size():
		var l: Dictionary = lignes[i]
		var genre := _genre(str(l["c"]), l.get("a", {}), contour)
		if genre.is_empty():
			continue
		var plat: Array = l["p"]
		var sommets := PackedVector2Array()
		for k in range(0, plat.size() - 3, 2):
			sommets.append_array([Vector2(float(plat[k]), float(plat[k + 1])),
					Vector2(float(plat[k + 2]), float(plat[k + 3]))])
		_ajouter(objets, "%s|l%d" % [cellule, i], l, genre, "ligne", cellule, sommets, fines)
	var points: Array = rendu.get("points", [])
	for i in points.size():
		var p: Dictionary = points[i]
		var genre := _genre(str(p["c"]), p.get("a", {}), contour)
		if not genre.is_empty():
			_ajouter(objets, "%s|p%d" % [cellule, i], p, genre, "point", cellule,
					PackedVector2Array([Vector2(float(p["n"]), float(p["e"]))]), fines)
	var plat_sondes: Array = rendu.get("sondes", [])
	for k in range(0, plat_sondes.size() - 2, 3):
		if float(plat_sondes[k + 2]) < securite:
			sondes.append({"cle": "%s|d%d" % [cellule, k / 3], "p": Vector2(float(plat_sondes[k]), float(plat_sondes[k + 1])),
					"cote": float(plat_sondes[k + 2]), "cellule": cellule, "plus_fines": fines})
	# Grille : chaque élément (triangle, segment, point) rangé dans les cases que couvre sa boîte.
	var grille: Dictionary = idx["grille"]
	for i in range(n_objets, objets.size()):
		var o: Dictionary = objets[i]
		var sommets: PackedVector2Array = o["sommets"]
		var pas := _pas(str(o["forme"]))
		for k in range(0, sommets.size() - pas + 1, pas):
			for cle in _cases(_boite(sommets.slice(k, k + pas))):
				if not grille.has(cle):
					grille[cle] = PackedInt32Array()
				var liste: PackedInt32Array = grille[cle]
				liste.append_array([i, k])
				grille[cle] = liste
	var grille_sondes: Dictionary = idx["grille_sondes"]
	for i in range(n_sondes, sondes.size()):
		var cle := _case_de(sondes[i]["p"])
		var liste: PackedInt32Array = grille_sondes.get(cle, PackedInt32Array())
		liste.append(i)
		grille_sondes[cle] = liste
	return rang + 1 >= rendus.size()


static func _pas(forme: String) -> int:
	return 3 if forme == "surface" else (2 if forme == "ligne" else 1)


static func _case_de(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / CASE), floori(p.y / CASE))


static func _cases(b: Rect2) -> Array[Vector2i]:
	var cles: Array[Vector2i] = []
	var a := _case_de(b.position)
	var z := _case_de(b.end)
	for x in range(a.x, z.x + 1):
		for y in range(a.y, z.y + 1):
			cles.append(Vector2i(x, y))
	return cles


## Genre d'un objet (DANGER, PRUDENT ou "" : sans danger), voir l'en-tête.
static func _genre(c: String, a: Dictionary, contour: float) -> String:
	if c in ZONES_PROFONDEUR:
		return DANGER if not a.has("DRVAL1") or float(a["DRVAL1"]) < contour else ""
	if c in TERRE or c in OUVRAGES:
		return DANGER
	if c in DANGERS_ISOLES:
		return DANGER if not a.has("VALSOU") or float(a["VALSOU"]) < contour else ""
	if c in PRUDENCE:
		return PRUDENT
	return ""


static func _ajouter(objets: Array[Dictionary], cle: String, o: Dictionary, genre: String, forme: String, cellule: String,
		sommets: PackedVector2Array, fines: Array[Rect2]) -> void:
	if sommets.is_empty():
		return
	var c := str(o["c"])
	objets.append({"cle": cle, "c": c, "genre": genre, "profondeur": c in ZONES_PROFONDEUR or c in TERRE, "forme": forme,
			"a": o.get("a", {}), "cellule": cellule, "sommets": sommets, "plus_fines": fines})


## Point dans l'emprise d'une cellule plus fine : l'élément de cette cellule ne compte pas (choix de la carte).
static func _sous_plus_fine(fines: Array, p: Vector2) -> bool:
	for r: Rect2 in fines:
		if r.has_point(p):
			return true
	return false


# --- Recherche ---------------------------------------------------------------------------------------------------------

## Objets de l'index qui coupent le polygone convexe `region` (n, e) ; `profondeur_seule` : zones qui font franchir
## l'isobathe de sécurité seulement (Crossing Safety Contour). Candidats pris dans les cases de la grille que couvre la
## région. Rend [{cle, objet, genre, boite (partie dans la région), position (n, e : son centre)}], dangers puis
## prudence ; une sonde (« SOUNDG ») n'y est qu'hors d'une zone de profondeur trouvée dangereuse.
static func chercher(idx: Dictionary, region: PackedVector2Array, profondeur_seule := false) -> Array[Dictionary]:
	var trouves: Array[Dictionary] = []
	if region.size() < 1 or idx.is_empty():
		return trouves
	var boite_region := _boite(region)
	var objets: Array = idx["objets"]
	var vus := {}
	var touches := {}                          # rang de l'objet → éléments touchés (à plat)
	for cle in _cases(boite_region):
		var elements: PackedInt32Array = idx["grille"].get(cle, PackedInt32Array())
		for m in range(0, elements.size(), 2):
			var i := elements[m]
			var k := elements[m + 1]
			var id := i * 1048576 + k
			if vus.has(id):
				continue
			vus[id] = true
			var o: Dictionary = objets[i]
			if profondeur_seule and not bool(o["profondeur"]):
				continue
			var sommets: PackedVector2Array = o["sommets"]
			var element := sommets.slice(k, k + _pas(str(o["forme"])))
			if not boite_region.intersects(_boite(element), true) or not convexes_se_coupent(region, element):
				continue
			var fines: Array = o["plus_fines"]
			# Partie de l'élément dans la région (boîte commune) sous une cellule plus fine : écartée.
			if not fines.is_empty() and _sous_plus_fine(fines, _boite(element).intersection(boite_region).get_center()):
				continue
			var t: PackedVector2Array = touches.get(i, PackedVector2Array())
			t.append_array(element)
			touches[i] = t
	var zones_dangereuses: Array[PackedVector2Array] = []
	var rangs := touches.keys()
	rangs.sort()
	for i: int in rangs:
		var o: Dictionary = objets[i]
		var t: PackedVector2Array = touches[i]
		var b := _boite(t).intersection(boite_region) if str(o["forme"]) != "point" else _boite(t)
		if b.size == Vector2.ZERO and str(o["forme"]) != "point":
			b = _boite(t)
		trouves.append({"cle": o["cle"], "objet": o, "genre": o["genre"], "boite": b, "position": b.get_center()})
		if str(o["genre"]) == DANGER and bool(o["profondeur"]) and str(o["forme"]) == "surface":
			zones_dangereuses.append(t)
	if not profondeur_seule:
		var liste_sondes: Array = idx["sondes"]
		for cle in _cases(boite_region):
			for i: int in idx["grille_sondes"].get(cle, PackedInt32Array()):
				var s: Dictionary = liste_sondes[i]
				var p: Vector2 = s["p"]
				if not boite_region.has_point(p) or not convexes_se_coupent(region, PackedVector2Array([p])) \
						or _sous_plus_fine(s["plus_fines"], p):
					continue
				var dedans := false
				for tris in zones_dangereuses:
					for k in range(0, tris.size() - 2, 3):
						if Geometry2D.point_is_inside_triangle(p, tris[k], tris[k + 1], tris[k + 2]):
							dedans = true
							break
					if dedans:
						break
				if not dedans:
					var objet := {"cle": s["cle"], "c": "SOUNDG", "genre": DANGER, "profondeur": false, "forme": "point",
							"a": {"VALSOU": "%.1f" % float(s["cote"])}, "cellule": s["cellule"],
							"sommets": PackedVector2Array([p]), "plus_fines": []}
					trouves.append({"cle": s["cle"], "objet": objet, "genre": DANGER, "boite": Rect2(p, Vector2.ZERO),
							"position": p})
	trouves.sort_custom(func(x: Dictionary, y: Dictionary) -> bool:
		return str(x["genre"]) == DANGER and str(y["genre"]) != DANGER)
	return trouves


static func _boite(points: PackedVector2Array) -> Rect2:
	var b := Rect2(points[0], Vector2.ZERO)
	for p in points:
		b = b.expand(p)
	return b


## Deux polygones convexes (n points ; un segment à 2, un point à 1) se coupent-ils ? Séparation des axes : normales des
## côtés de l'un et de l'autre ; contact au bord compté comme coupure.
static func convexes_se_coupent(a: PackedVector2Array, b: PackedVector2Array) -> bool:
	for poly: PackedVector2Array in [a, b]:
		var n := poly.size()
		if n < 2:
			continue
		for i in n:
			var p := poly[i]
			var q := poly[(i + 1) % n]
			var axe := Vector2(q.y - p.y, p.x - q.x)
			if axe.length_squared() < 1e-18:
				continue
			var ia := _projection(a, axe)
			var ib := _projection(b, axe)
			if ia.y < ib.x or ib.y < ia.x:
				return false
	return true


static func _projection(poly: PackedVector2Array, axe: Vector2) -> Vector2:
	var mini := INF
	var maxi := -INF
	for p in poly:
		var d := p.dot(axe)
		mini = minf(mini, d)
		maxi = maxf(maxi, d)
	return Vector2(mini, maxi)


# --- Régions -----------------------------------------------------------------------------------------------------------

## Région de sécurité du navire (UG 4-74 à 4-76) : `o` (n, e) position de O (milieu de Lpp), cap grille `cap`, route fond
## grille `cog` (NAN : cap), coque `lpp` × `largeur`, Added Breadth `ajout` (m de chaque bord), Look-Ahead `avance` (m
## le long du COG). Enveloppe convexe de la coque élargie et de la même, déplacée : polygone convexe (n, e).
static func region_navire(o: Vector2, cap: float, cog: float, lpp: float, largeur: float, ajout: float,
		avance: float) -> PackedVector2Array:
	var u := Vector2(cos(cap), sin(cap))
	var t := Vector2(-u.y, u.x)                 # tribord (n, e)
	var demi := largeur * 0.5 + maxf(ajout, 0.0)
	var coque := PackedVector2Array([o + u * lpp * 0.5 - t * demi, o + u * lpp * 0.5 + t * demi,
			o - u * lpp * 0.5 + t * demi, o - u * lpp * 0.5 - t * demi])
	var d := Vector2(cos(cog), sin(cog)) * maxf(avance, 0.0) if is_finite(cog) else u * maxf(avance, 0.0)
	var tous := coque.duplicate()
	for p in coque:
		tous.append(p + d)
	var enveloppe := Geometry2D.convex_hull(tous)
	if enveloppe.size() > 1 and enveloppe[0] == enveloppe[enveloppe.size() - 1]:
		enveloppe.remove_at(enveloppe.size() - 1)
	return enveloppe


## Coque du navire (rectangle Lpp × largeur au cap grille `cap`, centré sur O) : Crossing Safety Contour.
static func coque(o: Vector2, cap: float, lpp: float, largeur: float) -> PackedVector2Array:
	return region_navire(o, cap, NAN, lpp, largeur, 0.0, 0.0)


## Régions de la route (UG 8-20, 8-21) : une par branche (« Leg to Wn ») et par virage (« Turn at Wn »), dans l'ordre de
## la route ; chacune [{nom, branche (rang du point d'arrivée de la branche, ou du point du virage), virage, polygones
## (convexes, n, e)}]. Couloir des limites XTD (branche : celles de la branche ; virage : de la branche d'arrivée)
## élargi de `demi_largeur` ; plan de calcul de `zone`. Route sans géométrie valide : [].
static func regions_route(route: Dictionary, geo: Dictionary, zone: Protocole.Zone,
		demi_largeur: float) -> Array[Dictionary]:
	var regions: Array[Dictionary] = []
	var points: Array = route.get("points", [])
	if points.size() < 2 or geo.is_empty() or not (geo["erreurs"] as PackedStringArray).is_empty():
		return regions
	var plan := func(ll: Variant) -> Vector2:
		var ne := zone.plan_depuis_wgs84(float(ll[0]), float(ll[1]))
		return Vector2(ne[0], ne[1])
	var virages: Dictionary = geo["virages"]
	for k in points.size() - 1:
		var a: Dictionary = points[k]
		var b: Dictionary = points[k + 1]
		if virages.has(k):
			regions.append(_region_virage(virages[k], a, plan, demi_largeur, k))
		var s: Vector2 = plan.call(virages[k]["t2"] if virages.has(k) else [a["lat"], a["lon"]])
		var f: Vector2 = plan.call(virages[k + 1]["t1"] if virages.has(k + 1) else [b["lat"], b["lon"]])
		var u := (f - s).normalized() if s.distance_to(f) > 1e-6 else Vector2(1.0, 0.0)
		var t := Vector2(-u.y, u.x)
		var bab := float(b["xtd_babord"]) + demi_largeur
		var tri := float(b["xtd_tribord"]) + demi_largeur
		regions.append({"nom": "Leg to W%d" % (k + 2), "branche": k + 1, "virage": false,
				"polygones": [PackedVector2Array([s - t * bab, f - t * bab, f + t * tri, s + t * tri])]})
	return regions


## Virage au point k : morceaux d'anneau (quadrilatères) de T1 à T2 autour du centre, rayon intérieur et extérieur selon
## le bord du virage (tribord : le centre est à tribord).
static func _region_virage(v: Dictionary, p: Dictionary, plan: Callable, demi_largeur: float, k: int) -> Dictionary:
	var c: Vector2 = plan.call(v["centre"])
	var t1: Vector2 = plan.call(v["t1"])
	var t2: Vector2 = plan.call(v["t2"])
	var rayon := float(v["rayon"])
	var s := signf(float(v["delta"])) if float(v["delta"]) != 0.0 else 1.0
	var dedans := (float(p["xtd_tribord"]) if s > 0.0 else float(p["xtd_babord"])) + demi_largeur
	var dehors := (float(p["xtd_babord"]) if s > 0.0 else float(p["xtd_tribord"])) + demi_largeur
	var polygones: Array = []
	if rayon <= 0.0 or t1.distance_to(t2) < 1e-3:
		# Virage sans rayon : disque du point approché par un carré du couloir le plus large.
		var m := maxf(dedans, dehors)
		var q: Vector2 = plan.call([p["lat"], p["lon"]])
		polygones.append(PackedVector2Array([q + Vector2(-m, -m), q + Vector2(-m, m), q + Vector2(m, m), q + Vector2(m, -m)]))
	else:
		var a1 := (t1 - c).angle()
		var balayage := wrapf((t2 - c).angle() - a1, -PI, PI)
		var n := maxi(1, ceili(absf(balayage) / PAS_VIRAGE))
		var r_in := maxf(rayon - dedans, 0.0)
		var r_out := (rayon + dehors) / cos(absf(balayage) / n * 0.5)   # la corde extérieure couvre l'arc
		for i in n:
			var d0 := Vector2.from_angle(a1 + balayage * i / n)
			var d1 := Vector2.from_angle(a1 + balayage * (i + 1) / n)
			polygones.append(PackedVector2Array([c + d0 * r_in, c + d0 * r_out, c + d1 * r_out, c + d1 * r_in]))
	return {"nom": "Turn at W%d" % (k + 1), "branche": k, "virage": true, "polygones": polygones}


## Contrôle de la route (UG 8-20, 8-37) : pour chaque région de `regions`, dangers et zones de prudence de l'index.
## Rend [{nom, branche, virage, dangers: [trouvés], prudence: [trouvés]}].
static func controler_route(idx: Dictionary, regions: Array) -> Array[Dictionary]:
	var resultat: Array[Dictionary] = []
	for r: Dictionary in regions:
		var vus := {}
		var dangers: Array[Dictionary] = []
		var prudence: Array[Dictionary] = []
		for poly: PackedVector2Array in r["polygones"]:
			for t in chercher(idx, poly):
				if vus.has(t["cle"]):
					var avant: Dictionary = vus[t["cle"]]
					avant["boite"] = (avant["boite"] as Rect2).merge(t["boite"])
					avant["position"] = (avant["boite"] as Rect2).get_center()
					continue
				vus[t["cle"]] = t
				(dangers if str(t["genre"]) == DANGER else prudence).append(t)
		resultat.append({"nom": r["nom"], "branche": r["branche"], "virage": r["virage"], "dangers": dangers,
				"prudence": prudence})
	return resultat


## Couloirs des branches entières, d'un point de route au suivant (limites XTD de la branche) : un point critique posé
## « on or near the route » (UG 8-24), sommet d'un virage compris, y est sur la route.
static func couloirs_branches(route: Dictionary, zone: Protocole.Zone) -> Array[Dictionary]:
	var couloirs: Array[Dictionary] = []
	var points: Array = route.get("points", [])
	for k in points.size() - 1:
		var a: Dictionary = points[k]
		var b: Dictionary = points[k + 1]
		var na := zone.plan_depuis_wgs84(float(a["lat"]), float(a["lon"]))
		var nb := zone.plan_depuis_wgs84(float(b["lat"]), float(b["lon"]))
		var s := Vector2(na[0], na[1])
		var f := Vector2(nb[0], nb[1])
		var u := (f - s).normalized() if s.distance_to(f) > 1e-6 else Vector2(1.0, 0.0)
		var t := Vector2(-u.y, u.x)
		var bab := float(b["xtd_babord"])
		var tri := float(b["xtd_tribord"])
		couloirs.append({"nom": "Leg to W%d" % (k + 2), "polygones": [PackedVector2Array([s - t * bab, f - t * bab,
				f + t * tri, s + t * tri])]})
	return couloirs


## Point (n, e) dans une des régions de la route (Critical Point sur la route).
static func dans_regions(regions: Array, p: Vector2) -> bool:
	for r: Dictionary in regions:
		for poly: PackedVector2Array in r["polygones"]:
			if convexes_se_coupent(poly, PackedVector2Array([p])):
				return true
	return false


# --- Contrôle ----------------------------------------------------------------------------------------------------------

## Contrôle par assertions (version de débogage) : intersections, région du navire, isobathe franchie, danger dans la
## région, sonde isolée, branche et virage de la route, hors couloir.
static func controler() -> void:
	var carre := PackedVector2Array([Vector2(0, 0), Vector2(0, 10), Vector2(10, 10), Vector2(10, 0)])
	assert(convexes_se_coupent(carre, PackedVector2Array([Vector2(5, 5)])), "point dedans")
	assert(not convexes_se_coupent(carre, PackedVector2Array([Vector2(11, 5)])), "point dehors")
	assert(convexes_se_coupent(carre, PackedVector2Array([Vector2(-5, 5), Vector2(15, 5)])), "segment qui traverse")
	assert(not convexes_se_coupent(carre, PackedVector2Array([Vector2(-5, 12), Vector2(15, 12)])), "segment au-dessus")
	assert(not convexes_se_coupent(carre, PackedVector2Array([Vector2(11, 11), Vector2(20, 11), Vector2(11, 20)])),
			"triangle séparé par sa diagonale")
	# Région du navire : cap au Nord (n), 100 × 20 m, 10 m de chaque bord, 1 000 m devant ; COG 090 : jambe de chien.
	var r := region_navire(Vector2.ZERO, 0.0, 0.0, 100.0, 20.0, 10.0, 1000.0)
	var b := _boite(r)
	assert(is_equal_approx(b.position.x, -50.0) and is_equal_approx(b.end.x, 1050.0), "Look-Ahead le long du COG")
	assert(is_equal_approx(b.position.y, -20.0) and is_equal_approx(b.end.y, 20.0), "Added Breadth de chaque bord")
	var chien := region_navire(Vector2.ZERO, 0.0, PI / 2.0, 100.0, 20.0, 0.0, 500.0)
	assert(is_equal_approx(_boite(chien).end.y, 510.0) and is_equal_approx(_boite(chien).end.x, 50.0), "COG ≠ cap")
	# Carte d'essai : fond de 32 m, plateau 20-30 m à n de 1 000 à 1 200, sonde isolée de 12 m hors du plateau, roche
	# sans cote, zone réglementée (prudence).
	var rendu := {"cellule": "ESSAI", "surfaces": [
			{"c": "DEPARE", "a": {"DRVAL1": "30", "DRVAL2": "50"}, "s": [0.0, -500.0, 0.0, 500.0, 3000.0, 500.0, 3000.0, -500.0],
				"t": [0, 1, 2, 0, 2, 3]},
			{"c": "DEPARE", "a": {"DRVAL1": "20", "DRVAL2": "30"}, "s": [1000.0, -500.0, 1000.0, 500.0, 1200.0, 500.0,
				1200.0, -500.0], "t": [0, 1, 2, 0, 2, 3]},
			{"c": "RESARE", "a": {}, "s": [2000.0, 300.0, 2000.0, 400.0, 2100.0, 400.0, 2100.0, 300.0], "t": [0, 1, 2, 0, 2, 3]}],
			"lignes": [], "points": [{"c": "UWTROC", "n": 600.0, "e": -300.0, "a": {}}],
			"sondes": [800.0, 5.0, 12.0, 1100.0, 0.0, 22.0, 1500.0, 0.0, 35.0]}
	var idx := index([rendu], 30.0, 30.0)
	assert((idx["objets"] as Array).size() == 3, "plateau, roche, zone réglementée (le fond de 32 m n'est pas un danger)")
	assert((idx["sondes"] as Array).size() == 2, "sondes sous la profondeur de sécurité")
	# Navire en n = 0 au Nord, 100 × 20 m : 700 m devant, rien ; 900 m, la sonde isolée de 12 m ; 1 100 m, le plateau.
	assert(chercher(idx, region_navire(Vector2.ZERO, 0.0, 0.0, 100.0, 20.0, 0.0, 700.0)).is_empty(), "rien à 700 m")
	var t := chercher(idx, region_navire(Vector2.ZERO, 0.0, 0.0, 100.0, 20.0, 0.0, 900.0))
	assert(t.size() == 1 and str(t[0]["objet"]["c"]) == "SOUNDG", "sonde isolée dans la région")
	t = chercher(idx, region_navire(Vector2.ZERO, 0.0, 0.0, 100.0, 20.0, 0.0, 1100.0))
	var classes := t.map(func(x: Dictionary) -> String: return str(x["objet"]["c"]))
	assert(classes.has("DEPARE") and classes.count("SOUNDG") == 1, "plateau trouvé, sonde du plateau écartée")
	assert(is_equal_approx((t[0]["boite"] as Rect2).position.x, 1000.0), "partie du plateau dans la région")
	# Isobathe franchie : coque à n = 1 040, au-dessus du plateau ; à n = 940, non (étrave à 990).
	assert(chercher(idx, coque(Vector2(940.0, 0.0), 0.0, 100.0, 20.0), true).is_empty(), "avant le plateau")
	assert(not chercher(idx, coque(Vector2(1040.0, 0.0), 0.0, 100.0, 20.0), true).is_empty(), "isobathe franchie")
	# Roche sans cote à 300 m sur bâbord : dans la région élargie de 300 m, pas dans celle de 280 m.
	assert(not chercher(idx, region_navire(Vector2.ZERO, 0.0, 0.0, 100.0, 20.0, 291.0, 650.0)).is_empty(), "roche")
	assert(chercher(idx, region_navire(Vector2.ZERO, 0.0, 0.0, 100.0, 20.0, 280.0, 650.0)).is_empty(), "roche dehors")
	# Route : deux branches au Nord puis à l'Est (plan de calcul d'une zone centrée en 46° N, 6° W), XTD 100 m,
	# demi-largeur 10 m.
	var zone := Protocole.Zone.new()
	zone.centre_lat = 46.0
	zone.centre_lon = -6.0
	var ll := func(n: float, e: float) -> PackedFloat64Array: return zone.wgs84_depuis_plan(n, e)
	var route := Route.nouvelle()
	for ne: Vector2 in [Vector2(0.0, 0.0), Vector2(2500.0, 0.0), Vector2(2500.0, 2000.0)]:
		var w: PackedFloat64Array = ll.call(ne.x, ne.y)
		var p := Route.point(w[0], w[1])
		p["rayon"] = 200.0
		(route["points"] as Array).append(p)
	var regions := regions_route(route, Route.geometrie(route, 50.0), zone, 10.0)
	assert(regions.size() == 3 and str(regions[0]["nom"]) == "Leg to W2" and str(regions[1]["nom"]) == "Turn at W2",
			"branche, virage, branche")
	var bilan := controler_route(idx, regions)
	var noms: Array = (bilan[0]["dangers"] as Array).map(func(x: Dictionary) -> String: return str(x["objet"]["c"]))
	assert(noms.has("DEPARE") and noms.has("SOUNDG") and not noms.has("UWTROC"), "dangers de la première branche")
	assert((bilan[2]["prudence"] as Array).is_empty() and (bilan[0]["prudence"] as Array).is_empty(), "pas de prudence")
	# Branche hors couloir : la roche à 300 m de l'axe n'y est pas (110 m de demi-couloir).
	assert(not dans_regions(regions, Vector2(600.0, -300.0)), "roche hors du couloir")
	assert(dans_regions(regions, Vector2(600.0, -105.0)), "point dans le couloir élargi")
	# Sommet du virage de 90° : à R·(1/cos 45° − 1) de l'arc ; R = 200 m (83 m) dans le couloir XTD de 100 m, R = 600 m
	# (249 m) dehors ; toujours sur les branches entières.
	var sommet := Vector2(2500.0, 0.0)
	assert(dans_regions(regions_route(route, Route.geometrie(route, 50.0), zone, 0.0), sommet), "R 200 m")
	route["points"][1]["rayon"] = 600.0
	assert(not dans_regions(regions_route(route, Route.geometrie(route, 50.0), zone, 0.0), sommet), "R 600 m")
	assert(dans_regions(couloirs_branches(route, zone), sommet), "sommet sur les branches entières")
	# Limite des dangers = Safety Contour réglé, comparé à DRVAL1 (teinte de la carte), jamais l'isobathe suivante.
	var carre_ne := [0.0, 0.0, 0.0, 100.0, 100.0, 100.0, 100.0, 0.0]
	var profonds := {"cellule": "C", "surfaces": [
			{"c": "DEPARE", "a": {"DRVAL1": "30", "DRVAL2": "50"}, "s": carre_ne, "t": [0, 1, 2, 0, 2, 3]},
			{"c": "DEPARE", "a": {"DRVAL1": "50", "DRVAL2": "100"}, "s": carre_ne, "t": [0, 1, 2, 0, 2, 3]}],
			"lignes": [], "points": [], "sondes": []}
	assert((index([profonds], 60.0, 30.0)["objets"] as Array).size() == 2, "Safety Contour 60 m : 30-50 et 50-100")
	var drague := {"cellule": "C", "surfaces": [{"c": "DRGARE", "a": {"DRVAL1": "15.5"}, "s": carre_ne,
			"t": [0, 1, 2, 0, 2, 3]}], "lignes": [], "points": [], "sondes": []}
	assert((index([drague], 12.0, 12.0)["objets"] as Array).is_empty(), "Safety Contour 12 m : DRGARE 15,5 m sûre")
	# Cellules : la plus fine qui couvre l'endroit fait foi (zone de 5-10 m de la cellule large sous la fine ignorée).
	var large := {"cellule": "LARGE", "usage": 2, "emprise": {"n_min": -5000.0, "n_max": 5000.0, "e_min": -5000.0,
			"e_max": 5000.0}, "surfaces": [{"c": "DEPARE", "a": {"DRVAL1": "5", "DRVAL2": "10"},
			"s": [-5000.0, -5000.0, -5000.0, 5000.0, 5000.0, 5000.0, 5000.0, -5000.0], "t": [0, 1, 2, 0, 2, 3]}],
			"lignes": [], "points": [], "sondes": [0.0, 50.0, 3.0]}
	var fine := {"cellule": "FINE", "usage": 5, "emprise": {"n_min": -1000.0, "n_max": 1000.0, "e_min": -1000.0,
			"e_max": 1000.0}, "surfaces": [], "lignes": [], "points": [], "sondes": []}
	var deux := index([large, fine], 10.0, 10.0)
	assert(chercher(deux, region_navire(Vector2.ZERO, 0.0, 0.0, 100.0, 20.0, 0.0, 200.0)).is_empty(),
			"cellule large ignorée sous l'emprise de la fine")
	assert(not chercher(deux, region_navire(Vector2(3000.0, 0.0), 0.0, 0.0, 100.0, 20.0, 0.0, 200.0)).is_empty(),
			"cellule large hors de la fine")
