# ETDEL © 2026 — Phileas ECDIS : Chart Query, objets S-57 du rendu sous le curseur et leurs noms longs
#
# Chart Query (VisionMaster FT ECDIS-E, UG 4-67 à 4-71) : objets de la carte sous le point demandé, dans les données
# de rendu des cellules dessinées (pytheas/outils/rendu_s57.py : classe « c », attributs utiles « a ») : objets
# ponctuels, puis lignes, puis surfaces. Valeurs des attributs en forme courte (UG 4-68).
# Noms longs des classes et des attributs : catalogue des objets S-57 (OHI S-57 éd. 3.1, appendice A, chapitres 1 et
# 2), lus dans s57data/s57objectclasses.csv et s57attributes.csv d'OpenCPN 5.14.2, pour les seules classes nommées
# par le rendu (rendu_s57.py, socle/carte_s57/carte_s57.gd) et les attributs qu'il garde (ATTRIBUTS_UTILES) ; une
# autre classe s'écrit par son acronyme.
extends RefCounted

const CLASSES := {
		"ACHARE": "Anchorage area", "BCNCAR": "Beacon, cardinal", "BCNISD": "Beacon, isolated danger",
		"BCNLAT": "Beacon, lateral", "BCNSAW": "Beacon, safe water", "BCNSPP": "Beacon, special purpose/general",
		"BERTHS": "Berth", "BOYCAR": "Buoy, cardinal", "BOYINB": "Buoy, installation",
		"BOYISD": "Buoy, isolated danger", "BOYLAT": "Buoy, lateral", "BOYSAW": "Buoy, safe water",
		"BOYSPP": "Buoy, special purpose/general", "BRIDGE": "Bridge", "BUISGL": "Building, single",
		"CAUSWY": "Causeway", "CBLARE": "Cable area", "CBLSUB": "Cable, submarine", "COALNE": "Coastline",
		"CRANES": "Crane", "CTNARE": "Caution area", "CTSARE": "Cargo transshipment area", "DAMCON": "Dam",
		"DAYMAR": "Daymark", "DEPARE": "Depth area", "DEPCNT": "Depth contour", "DMPGRD": "Dumping ground",
		"DOCARE": "Dock area", "DRGARE": "Dredged area", "DRYDOC": "Dry dock", "DWRTPT": "Deep water route part",
		"FAIRWY": "Fairway", "FERYRT": "Ferry route", "FLODOC": "Floating dock", "FOGSIG": "Fog signal",
		"FSHZNE": "Fishery zone", "GATCON": "Gate", "HRBARE": "Harbour area (administrative)",
		"HRBFAC": "Harbour facility", "HULKES": "Hulk", "ISTZNE": "Inshore traffic zone", "LIGHTS": "Light",
		"LNDARE": "Land area", "LNDELV": "Land elevation", "LNDMRK": "Landmark", "LNDRGN": "Land region",
		"LOKBSN": "Lock basin", "MIPARE": "Military practice area", "MORFAC": "Mooring/warping facility",
		"NAVLNE": "Navigation line", "OBSTRN": "Obstruction", "OFSPLF": "Offshore platform",
		"PILBOP": "Pilot boarding place", "PILPNT": "Pile", "PIPARE": "Pipeline area",
		"PIPSOL": "Pipeline, submarine/on land", "PONTON": "Pontoon", "PRCARE": "Precautionary area",
		"PRDARE": "Production / storage area", "RADSTA": "Radar station", "RDOSTA": "Radio station",
		"RECTRC": "Recommended track", "RESARE": "Restricted area", "RSCSTA": "Rescue station",
		"RTPBCN": "Radar transponder beacon", "SBDARE": "Seabed area", "SEAARE": "Sea area / named water area",
		"SILTNK": "Silo / tank", "SISTAT": "Signal station, traffic", "SLCONS": "Shoreline Construction",
		"SPLARE": "Sea-plane landing area", "TOPMAR": "Topmark", "TSELNE": "Traffic Separation Line",
		"TSEZNE": "Traffic Separation Zone", "TSSBND": "Traffic Separation Scheme Boundary",
		"TSSLPT": "Traffic Separation Scheme Lane part", "TWRTPT": "Two-way route part", "UNSARE": "Unsurveyed area",
		"UWTROC": "Underwater rock / awash rock", "WEDKLP": "Weed/Kelp", "WRECKS": "Wreck"}
const ATTRIBUTS := {
		"DRVAL1": "Depth range value 1", "DRVAL2": "Depth range value 2", "SECTR1": "Sector limit one",
		"SECTR2": "Sector limit two", "VALDCO": "Value of depth contour", "VALSOU": "Value of sounding", "OBJNAM": "Object name", "COLOUR": "Colour",
		"COLPAT": "Colour pattern", "BOYSHP": "Buoy shape", "BCNSHP": "Beacon shape",
		"CATLAM": "Category of lateral mark", "CATCAM": "Category of cardinal mark",
		"CATSPM": "Category of special purpose mark", "CATLMK": "Category of landmark",
		"CATMOR": "Category of mooring/warping facility", "CATSLC": "Category of shoreline construction",
		"CATLIT": "Category of light", "LITCHR": "Light characteristic", "SIGGRP": "Signal group",
		"SIGPER": "Signal period", "HEIGHT": "Height", "VALNMR": "Value of nominal range", "ORIENT": "Orientation",
		"TOPSHP": "Topmark/daymark shape", "FUNCTN": "Function", "CONVIS": "Conspicuous - Visual",
		"RESTRN": "Restriction", "CATREA": "Category of restricted area", "INFORM": "Information",
		"CATTRK": "Category of recommended track", "WATLEV": "Water level effect", "CATOBS": "Category of obstruction",
		"CATWRK": "Category of wreck", "NOBJNM": "Object name in national language", "STATUS": "Status",
		"SCAMIN": "Scale minimum"}


static func nom_classe(c: String) -> String:
	return "%s (%s)" % [CLASSES[c], c] if CLASSES.has(c) else c


static func nom_attribut(a: String) -> String:
	return ATTRIBUTS.get(a, a)


## Objets des rendus `rendus` (données des cellules) à `rayon` m du point `q` (n, e du plan) : [{c, a, cellule,
## genre ("point", "ligne", "surface"), points (PackedVector2Array, n, e), triangles (surface)}], points d'abord.
static func chercher(rendus: Array, q: Vector2, rayon: float) -> Array[Dictionary]:
	var points: Array[Dictionary] = []
	var lignes: Array[Dictionary] = []
	var surfaces: Array[Dictionary] = []
	for rendu: Dictionary in rendus:
		var cellule := str(rendu.get("cellule", ""))
		for p: Dictionary in rendu.get("points", []):
			var o := Vector2(float(p["n"]), float(p["e"]))
			if o.distance_to(q) <= rayon:
				points.append({"c": p["c"], "a": p.get("a", {}), "cellule": cellule, "genre": "point",
						"points": PackedVector2Array([o])})
		for l: Dictionary in rendu.get("lignes", []):
			var pts := _points(l["p"])
			for k in pts.size() - 1:
				if Geometry2D.get_closest_point_to_segment(q, pts[k], pts[k + 1]).distance_to(q) <= rayon:
					lignes.append({"c": l["c"], "a": l.get("a", {}), "cellule": cellule, "genre": "ligne", "points": pts})
					break
		for s: Dictionary in rendu.get("surfaces", []):
			var pts := _points(s["s"])
			var t: Array = s["t"]
			for k in range(0, t.size() - 2, 3):
				if Geometry2D.point_is_inside_triangle(q, pts[int(t[k])], pts[int(t[k + 1])], pts[int(t[k + 2])]):
					surfaces.append({"c": s["c"], "a": s.get("a", {}), "cellule": cellule, "genre": "surface",
							"points": pts, "triangles": PackedInt32Array(t)})
					break
	points.append_array(lignes)
	points.append_array(surfaces)
	return points


static func _points(plat: Array) -> PackedVector2Array:
	var pts := PackedVector2Array()
	pts.resize(plat.size() / 2)
	for k in pts.size():
		pts[k] = Vector2(float(plat[2 * k]), float(plat[2 * k + 1]))
	return pts


## Arêtes du bord d'une surface triangulée (arêtes d'un seul triangle) : segments (n, e) pour draw_multiline.
static func bord(points: PackedVector2Array, triangles: PackedInt32Array) -> PackedVector2Array:
	var compte := {}
	for k in range(0, triangles.size() - 2, 3):
		for j in 3:
			var a := triangles[k + j]
			var b := triangles[k + (j + 1) % 3]
			var cle := Vector2i(mini(a, b), maxi(a, b))
			compte[cle] = int(compte.get(cle, 0)) + 1
	var segments := PackedVector2Array()
	for cle: Vector2i in compte:
		if int(compte[cle]) == 1:
			segments.append_array([points[cle.x], points[cle.y]])
	return segments
