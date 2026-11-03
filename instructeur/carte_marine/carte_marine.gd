# ETDEL © 2026 — poste instructeur (J11, 0.19.0) : carte marine S-57 dans l'esprit S-52, fond de la carte 2D
#
# Demande d'ETDEL du 02/11/2026 : le poste instructeur affiche les cellules S-57 de la zone (la nôtre, produite par
# l'atelier de zones, et toute ENC ouverte posée dans le dossier de cartes), pour organiser les exercices sur la vraie
# carte. Python calcule, Godot affiche : l'atelier lit chaque cellule et en écrit le rendu (pytheas/outils/rendu_s57.py :
# positions dans le plan de calcul de la zone, aplats triangulés, contours, symboles et textes) ; le poste le reçoit par
# le paquet de la zone (client_pytheas.carte_s57_recue) et le dessine ici, sous tout ce que la carte 2D dessine par
# dessus (navires, PNJ et leurs routes, vecteurs) : couche de fond externe de Carte2D (regler_fond_externe).
#
# Rendu (inspiré de la Bibliothèque de présentation S-52 de l'OHI, sans la recopier) :
#   - aplats : zones de profondeur DEPARE et chenaux dragués DRGARE en quatre teintes selon les profondeurs faible, de
#     sécurité et grande (réglables ; estran découvrant en vert), terre LNDARE, bâtiments, ouvrages ;
#   - traits fins antialiasés, largeur fixe à l'écran : isobathes (isobathe de sécurité renforcée), trait de côte,
#     ouvrages, bords des bâtiments ; tirets pour les limites réglementaires, chenaux, câbles, alignements ;
#   - sondes en chiffres fins (décimale en indice sous 31 m ; plus foncées au-dessous de la profondeur de sécurité),
#     sans chevauchement ;
#   - balisage à taille constante (bouées par forme et couleurs, voyants, balises fixes), feux (éclat coloré, secteurs
#     et caractère abrégé), amers, postes à quai, ducs-d'Albe ; noms sans chevauchement à partir d'une certaine échelle ;
#   - canevas de latitudes et de longitudes (minutes), mentions de la carte (dont « ne pas utiliser pour la navigation »).
# Palettes jour, crépuscule et nuit : couleurs des tables DAY_BRIGHT, DUSK et NIGHT de la S-52 (valeurs RVB lues dans
# s57data/chartsymbols.xml d'OpenCPN 5.14.2), crépuscule par défaut (thème sombre du poste instructeur).
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Geo := preload("res://socle/geo.gd")
const Habillage := preload("res://poste/habillage.gd")

const PALETTE_JOUR := "jour"
const PALETTE_CREPUSCULE := "crepuscule"
const PALETTE_NUIT := "nuit"
const PALETTES_NOMS: Array[String] = [PALETTE_JOUR, PALETTE_CREPUSCULE, PALETTE_NUIT]
## Couleurs S-52 (R, V, B) : DAY_BRIGHT, DUSK, NIGHT.
const PALETTES := {
	"jour": {"NODTA": [163, 180, 183], "CHBLK": [7, 7, 7], "CHGRD": [125, 137, 140], "CHGRF": [163, 180, 183],
		"CHRED": [241, 84, 105], "CHGRN": [104, 228, 86], "CHYLW": [244, 218, 72], "CHMGD": [197, 69, 195],
		"CHMGF": [211, 166, 233], "CHBRN": [177, 145, 57], "CHWHT": [212, 234, 238], "LITRD": [241, 84, 105],
		"LITGN": [104, 228, 86], "LITYW": [244, 218, 72], "LANDA": [201, 185, 122], "LANDF": [139, 102, 31],
		"CSTLN": [82, 90, 92], "SNDG1": [125, 137, 140], "SNDG2": [7, 7, 7], "DEPSC": [82, 90, 92],
		"DEPCN": [125, 137, 140], "DEPDW": [212, 234, 238], "DEPMD": [186, 213, 225], "DEPMS": [152, 197, 242],
		"DEPVS": [115, 182, 239], "DEPIT": [131, 178, 149], "TRFCD": [197, 69, 195], "TRFCF": [211, 166, 233],
		"RESBL": [58, 120, 240], "NINFO": [235, 125, 54], "UINFD": [7, 7, 7]},
	"crepuscule": {"NODTA": [41, 46, 46], "CHBLK": [54, 60, 61], "CHGRD": [54, 60, 61], "CHGRF": [41, 46, 46],
		"CHRED": [80, 28, 35], "CHGRN": [35, 76, 29], "CHYLW": [81, 73, 24], "CHMGD": [74, 58, 81],
		"CHMGF": [58, 20, 57], "CHBRN": [54, 44, 17], "CHWHT": [71, 78, 79], "LITRD": [80, 28, 35],
		"LITGN": [35, 76, 29], "LITYW": [81, 73, 24], "LANDA": [44, 41, 27], "LANDF": [76, 56, 17],
		"CSTLN": [54, 60, 61], "SNDG1": [41, 46, 46], "SNDG2": [71, 78, 79], "DEPSC": [54, 60, 61],
		"DEPCN": [41, 46, 46], "DEPDW": [7, 7, 7], "DEPMD": [12, 14, 15], "DEPMS": [21, 27, 33],
		"DEPVS": [22, 35, 47], "DEPIT": [21, 37, 31], "TRFCD": [74, 58, 81], "TRFCF": [58, 20, 57],
		"RESBL": [19, 40, 80], "NINFO": [75, 38, 19], "UINFD": [71, 78, 79]},
	"nuit": {"NODTA": [7, 7, 7], "CHBLK": [31, 34, 35], "CHGRD": [31, 34, 35], "CHGRF": [16, 18, 18],
		"CHRED": [59, 17, 10], "CHGRN": [22, 34, 7], "CHYLW": [41, 33, 10], "CHMGD": [52, 18, 52],
		"CHMGF": [52, 18, 52], "CHBRN": [15, 13, 5], "CHWHT": [37, 41, 41], "LITRD": [59, 17, 10],
		"LITGN": [22, 34, 7], "LITYW": [41, 33, 10], "LANDA": [13, 10, 8], "LANDF": [23, 17, 5],
		"CSTLN": [37, 41, 41], "SNDG1": [31, 34, 35], "SNDG2": [43, 48, 48], "DEPSC": [37, 41, 41],
		"DEPCN": [31, 34, 35], "DEPDW": [7, 7, 7], "DEPMD": [7, 7, 7], "DEPMS": [3, 4, 19],
		"DEPVS": [3, 4, 19], "DEPIT": [8, 11, 9], "TRFCD": [58, 20, 58], "TRFCF": [52, 18, 52],
		"RESBL": [21, 29, 69], "NINFO": [52, 28, 12], "UINFD": [43, 48, 48]},
}
## Couleurs S-57 (COLOUR) → jetons de palette.
const COULEURS_S57 := {"1": "CHWHT", "2": "CHBLK", "3": "CHRED", "4": "CHGRN", "6": "CHYLW", "5": "RESBL",
		"7": "CHGRD", "8": "CHBRN", "11": "NINFO", "12": "CHMGD"}
## Traits (px logiques, antialiasés, fixes à l'écran) : comme la carte 2D (TRAIT_FIN de Carte2D : 1 px au moins).
const TRAIT_FIN := 1.0
const TRAIT := 1.25
const TRAIT_FORT := 2.0
const TIRET := 7.0
const BLANC := 4.0
const RAYON_SECTEUR := 46.0          # px : arcs des secteurs des feux (ESTIME, choix d'affichage)
const ECART_SONDES := 30.0           # px entre deux sondes écrites, au moins
const ECHELLE_NOMS := 0.06           # px par m au-dessus de laquelle les noms sont écrits (1 km = 60 px)
const ECHELLE_SONDES := 0.025        # px par m au-dessus de laquelle les sondes sont écrites
const ECHELLE_BORDS_BATIMENTS := 0.4 # px par m au-dessus de laquelle les bords des bâtiments sont tracés
const ECART_CANEVAS := 110.0         # px entre deux lignes du canevas, au moins
const PAS_CANEVAS_MINUTES: Array[float] = [0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0, 30.0, 60.0]
const TAILLE_SONDE := 11
const TAILLE_TEXTE := 11

## Classes dont le bord se trace en tirets, et leur couleur.
const BORDS_TIRETS := {"RESARE": "CHMGD", "DMPGRD": "CHMGD", "ISTZNE": "TRFCD", "TSEZNE": "TRFCD",
		"TSSLPT": "TRFCD", "ACHARE": "CHMGD", "FAIRWY": "CHGRD", "CTNARE": "CHMGD", "DRGARE": "CHGRD",
		"LOKBSN": "CHGRD", "BERTHS": "CHGRD", "CBLARE": "CHMGD", "PIPARE": "CHMGD", "UNSARE": "CHGRD"}
const LIGNES_TIRETS := {"CBLSUB": "CHMGD", "PIPSOL": "CHMGD", "NAVLNE": "CHBLK", "RECTRC": "CHBLK",
		"TSELNE": "TRFCD", "TSSBND": "TRFCD", "FERYRT": "CHMGD"}

var palette := PALETTE_CREPUSCULE:
	set(valeur):
		if valeur not in PALETTES_NOMS or valeur == palette:
			return
		palette = valeur
		_aplats = null
		queue_redraw()
## Profondeurs (m, zéro hydrographique) des teintes : faible, de sécurité, grande (réglages du poste ; ESTIME, choix
## d'affichage pour un ferry : isobathe de sécurité 10 m).
var profondeur_faible := 2.0
var profondeur_securite := 10.0:
	set(valeur):
		profondeur_securite = maxf(valeur, 0.0)
		_aplats = null
		queue_redraw()
var profondeur_grande := 20.0
## Carte 2D hôte (vue, échelle, conversion du plan à l'écran).
var carte: Control = null

var _rendus := {}                    # zone → {chemin → données}
var _zone: Protocole.Zone = null
var _actives: Array[Dictionary] = []  # rendus de la zone affichée, petite échelle d'abord
var _surfaces: Array[Dictionary] = []   # {c, sommets: PackedVector2Array (carte), indices, a}
var _traits := {}                    # style → PackedVector2Array (segments, coordonnées de la carte)
var _tirets: Array[Dictionary] = []  # {jeton, points: PackedVector2Array (carte)}
var _sondes := PackedVector2Array()
var _cotes_sondes := PackedFloat32Array()
var _points: Array[Dictionary] = []
var _mentions := PackedStringArray()
var _aplats: ArrayMesh = null
var _isobathe_securite := NAN


# --- Interface ---------------------------------------------------------------------------------------------------

## Rendu S-57 reçu (fichier publié du paquet, données lues) pour la zone `nom_zone`.
func ajouter_rendu(nom_zone: String, chemin: String, donnees: Dictionary) -> void:
	if not _rendus.has(nom_zone):
		_rendus[nom_zone] = {}
	_rendus[nom_zone][chemin] = donnees
	if _zone != null and _zone.nom == nom_zone:
		_preparer()
		queue_redraw()


## Zone affichée : ses rendus deviennent le fond de la carte.
func afficher_zone(zone: Protocole.Zone) -> void:
	_zone = zone
	_preparer()
	queue_redraw()


## Vrai si la zone affichée a au moins une carte S-57.
func a_une_carte() -> bool:
	return not _actives.is_empty()


func cellules() -> PackedStringArray:
	var noms := PackedStringArray()
	for rendu in _actives:
		noms.append(str(rendu.get("cellule", "")))
	return noms


static func couleur(jeton: String, nom_palette: String) -> Color:
	var rvb: Array = PALETTES[nom_palette].get(jeton, [255, 0, 255])
	return Color8(int(rvb[0]), int(rvb[1]), int(rvb[2]))


func c(jeton: String) -> Color:
	return couleur(jeton, palette)


## Jeton de teinte d'une zone de profondeur (DRVAL1, DRVAL2 en m) selon les profondeurs faible, de sécurité et grande
## (S-52, procédure conditionnelle des zones de profondeur, en quatre teintes).
static func jeton_profondeur(drval1: float, drval2: float, faible: float, securite: float, grande: float) -> String:
	if drval1 < 0.0 and drval2 <= 0.0:
		return "DEPIT"
	if drval1 < 0.0 or drval1 < faible:
		return "DEPVS"
	if drval1 < securite:
		return "DEPMS"
	if drval1 < grande:
		return "DEPMD"
	return "DEPDW"


## Texte d'une sonde : partie entière et décimale en indice sous 31 m (comme la S-52), "" pour une cote négative.
static func texte_sonde(cote: float) -> PackedStringArray:
	if cote < 0.0:
		return PackedStringArray()
	if cote >= 31.0:
		return PackedStringArray([str(int(floorf(cote))), ""])
	var dixiemes := int(floorf(cote * 10.0 + 1e-6))
	var entier := dixiemes / 10
	var decimale := dixiemes % 10
	return PackedStringArray([str(entier), "" if decimale == 0 else str(decimale)])


## Pas du canevas (minutes) pour une échelle (px par minute de latitude).
static func pas_canevas(px_par_minute: float) -> float:
	for pas in PAS_CANEVAS_MINUTES:
		if pas * px_par_minute >= ECART_CANEVAS:
			return pas
	return PAS_CANEVAS_MINUTES[-1]


## Texte d'une latitude ou d'une longitude en degrés et minutes décimales (« 50°58,5′N »).
static func texte_angle(valeur: float, latitude: bool, decimales: int) -> String:
	var hemisphere := ("N" if valeur >= 0.0 else "S") if latitude else ("E" if valeur >= 0.0 else "W")
	var absolu := absf(valeur)
	var degres := int(floorf(absolu + 1e-9))
	var minutes := (absolu - degres) * 60.0
	if minutes >= 59.9995:
		degres += 1
		minutes = 0.0
	return "%d°%s′%s" % [degres, String.num(minutes, decimales).replace(".", ","), hemisphere]


# --- Préparation (à la réception d'un rendu ou d'une zone) ------------------------------------------------------------

func _preparer() -> void:
	_actives.clear()
	_surfaces.clear()
	_traits.clear()
	_tirets.clear()
	_sondes = PackedVector2Array()
	_cotes_sondes = PackedFloat32Array()
	_points.clear()
	_mentions = PackedStringArray()
	_aplats = null
	if _zone == null or not _rendus.has(_zone.nom):
		return
	for rendu: Dictionary in _rendus[_zone.nom].values():
		_actives.append(rendu)
	_actives.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return float(a.get("echelle", 0.0)) > float(b.get("echelle", 0.0)))
	var valeurs_isobathes := {}
	for rendu in _actives:
		for mention: Variant in rendu.get("mentions", []):
			if not _mentions.has(str(mention)):
				_mentions.append(str(mention))
		for s: Dictionary in rendu.get("surfaces", []):
			var sommets := _points_carte(s["s"])
			var indices := PackedInt32Array()
			for i: Variant in s["t"]:
				indices.append(int(i))
			_surfaces.append({"c": str(s["c"]), "sommets": sommets, "indices": indices, "a": s.get("a", {})})
		for o: Dictionary in rendu.get("contours", []):
			_ajouter_ligne(str(o["c"]), o["p"], o.get("a", {}), true)
		for o: Dictionary in rendu.get("lignes", []):
			_ajouter_ligne(str(o["c"]), o["p"], o.get("a", {}), false)
			if str(o["c"]) == "DEPCNT" and o.get("a", {}).has("VALDCO"):
				valeurs_isobathes[float(o["a"]["VALDCO"])] = true
		var s: Array = rendu.get("sondes", [])
		for k in range(0, s.size() - 2, 3):
			_sondes.append(Repere.point_carte(float(s[k]), float(s[k + 1])))
			_cotes_sondes.append(float(s[k + 2]))
		for p: Dictionary in rendu.get("points", []):
			_points.append({"c": str(p["c"]), "k": str(p.get("k", "point")), "x": str(p.get("x", "")),
					"a": p.get("a", {}), "position": Repere.point_carte(float(p["n"]), float(p["e"]))})
	_isobathe_securite = NAN
	var valeurs := valeurs_isobathes.keys()
	valeurs.sort()
	_valeurs_isobathes = valeurs


var _valeurs_isobathes: Array = []


func _points_carte(plats: Array) -> PackedVector2Array:
	var points := PackedVector2Array()
	points.resize(plats.size() / 2)
	for k in points.size():
		points[k] = Repere.point_carte(float(plats[2 * k]), float(plats[2 * k + 1]))
	return points


func _ajouter_ligne(classe: String, plats: Array, attributs: Dictionary, contour: bool) -> void:
	var points := _points_carte(plats)
	if points.size() < 2:
		return
	var jeton := ""
	if contour and BORDS_TIRETS.has(classe):
		jeton = BORDS_TIRETS[classe]
	elif not contour and LIGNES_TIRETS.has(classe):
		jeton = LIGNES_TIRETS[classe]
	if not jeton.is_empty():
		_tirets.append({"jeton": jeton, "points": points})
		return
	var style := "divers"
	match classe:
		"DEPCNT":
			style = "isobathe:%s" % str(attributs.get("VALDCO", ""))
		"COALNE", "SLCONS", "PONTON":
			style = "cote"
		"BUISGL", "SILTNK":
			style = "batiment"
		"MORFAC", "CAUSWY", "DRYDOC", "FLODOC", "GATCON":
			style = "ouvrage"
	if not _traits.has(style):
		_traits[style] = PackedVector2Array()
	var segments: PackedVector2Array = _traits[style]
	for k in points.size() - 1:
		segments.append(points[k])
		segments.append(points[k + 1])
	_traits[style] = segments


## Isobathe de sécurité : la plus petite isobathe tracée au moins égale à la profondeur de sécurité.
func isobathe_securite() -> float:
	for valeur: Variant in _valeurs_isobathes:
		if float(valeur) >= profondeur_securite - 1e-6:
			return float(valeur)
	return NAN


func _jeton_surface(s: Dictionary) -> String:
	var a: Dictionary = s["a"]
	match str(s["c"]):
		"DEPARE", "DRGARE":
			var d1 := float(a.get("DRVAL1", "0"))
			var d2 := float(a.get("DRVAL2", str(d1)))
			return jeton_profondeur(d1, d2, profondeur_faible, profondeur_securite, profondeur_grande)
		"UNSARE":
			return "NODTA"
		"LNDARE":
			return "LANDA"
		"BUISGL", "SILTNK":
			return "CHBRN"
		"SLCONS", "PONTON", "MORFAC", "CAUSWY", "DRYDOC", "FLODOC":
			return "CHGRF"
		"TSEZNE":
			return "TRFCF"
	return ""


func _construire_aplats() -> void:
	var sommets := PackedVector2Array()
	var couleurs := PackedColorArray()
	var indices := PackedInt32Array()
	for s in _surfaces:
		var jeton := _jeton_surface(s)
		if jeton.is_empty():
			continue
		var teinte := c(jeton)
		if str(s["c"]) == "TSEZNE":
			teinte.a = 0.35
		var base := sommets.size()
		var points: PackedVector2Array = s["sommets"]
		sommets.append_array(points)
		var bloc := PackedColorArray()
		bloc.resize(points.size())
		bloc.fill(teinte)
		couleurs.append_array(bloc)
		for i: int in s["indices"]:
			indices.append(base + i)
	_aplats = null
	if indices.is_empty():
		return
	var tableaux := []
	tableaux.resize(Mesh.ARRAY_MAX)
	tableaux[Mesh.ARRAY_VERTEX] = sommets
	tableaux[Mesh.ARRAY_COLOR] = couleurs
	tableaux[Mesh.ARRAY_INDEX] = indices
	_aplats = ArrayMesh.new()
	_aplats.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)


# --- Dessin ------------------------------------------------------------------------------------------------------

func _vue() -> Transform2D:
	return carte.call("vue_ecran") if carte != null else Transform2D.IDENTITY


func _echelle() -> float:
	return float(carte.call("echelle_px_par_m")) if carte != null else 1.0


func _draw() -> void:
	if _actives.is_empty():
		return
	var ecran := Rect2(Vector2.ZERO, size)
	draw_rect(ecran, c("NODTA"))
	if _aplats == null:
		_construire_aplats()
	var vue := _vue()
	if _aplats != null:
		draw_mesh(_aplats, null, vue)
	var securite := isobathe_securite()
	for style: String in _traits:
		var segments := vue * (_traits[style] as PackedVector2Array)
		var jeton := "CHGRD"
		var largeur := TRAIT_FIN
		if style.begins_with("isobathe:"):
			jeton = "DEPCN"
			var valeur := float(style.trim_prefix("isobathe:"))
			if is_finite(securite) and absf(valeur - securite) < 1e-6:
				jeton = "DEPSC"
				largeur = TRAIT_FORT
		elif style == "cote":
			jeton = "CSTLN"
			largeur = TRAIT
		elif style == "batiment":
			if _echelle() < ECHELLE_BORDS_BATIMENTS:
				continue
			draw_multiline(segments, c("CHBRN").darkened(0.35), TRAIT_FIN, true)
			continue
		elif style == "ouvrage":
			jeton = "CHBLK" if palette == PALETTE_JOUR else "CHGRD"
		draw_multiline(segments, c(jeton), largeur, true)
	_dessiner_tirets(vue)
	var echelle := _echelle()
	var occupation := {}
	# Symboles et textes d'abord (leurs places réservées), puis les sondes là où il reste de la place.
	_dessiner_points(vue, echelle >= ECHELLE_NOMS, occupation)
	if echelle >= ECHELLE_SONDES:
		_dessiner_sondes(vue, securite if is_finite(securite) else profondeur_securite, occupation)
	_dessiner_canevas()
	_dessiner_mentions()


func _dessiner_tirets(vue: Transform2D) -> void:
	var par_jeton := {}
	var ecran := Rect2(Vector2.ZERO, size).grow(20.0)
	for ligne in _tirets:
		var points := vue * (ligne["points"] as PackedVector2Array)
		var segments: PackedVector2Array = par_jeton.get(ligne["jeton"], PackedVector2Array())
		var reste := 0.0                                  # position dans le motif (tiret puis blanc)
		for k in points.size() - 1:
			var a := points[k]
			var b := points[k + 1]
			if not ecran.has_point(a) and not ecran.has_point(b) and not ecran.intersects(Rect2(a, Vector2.ZERO).expand(b)):
				continue
			var longueur := a.distance_to(b)
			if longueur <= 0.0:
				continue
			var direction := (b - a) / longueur
			var s := 0.0
			while s < longueur:
				var phase := fmod(reste + s, TIRET + BLANC)
				if phase < TIRET:
					var fin := minf(longueur, s + TIRET - phase)
					segments.append(a + direction * s)
					segments.append(a + direction * fin)
					s = fin
				else:
					s += TIRET + BLANC - phase
			reste = fmod(reste + longueur, TIRET + BLANC)
		par_jeton[ligne["jeton"]] = segments
	for jeton: String in par_jeton:
		var segments: PackedVector2Array = par_jeton[jeton]
		if not segments.is_empty():
			draw_multiline(segments, c(jeton), TRAIT_FIN, true)


func _occupe(occupation: Dictionary, cadre: Rect2) -> bool:
	var cellule := 24.0
	var i0 := floori(cadre.position.x / cellule)
	var i1 := floori(cadre.end.x / cellule)
	var j0 := floori(cadre.position.y / cellule)
	var j1 := floori(cadre.end.y / cellule)
	for i in range(i0, i1 + 1):
		for j in range(j0, j1 + 1):
			for autre: Rect2 in occupation.get(Vector2i(i, j), []):
				if autre.intersects(cadre):
					return true
	for i in range(i0, i1 + 1):
		for j in range(j0, j1 + 1):
			var cle := Vector2i(i, j)
			if not occupation.has(cle):
				occupation[cle] = []
			occupation[cle].append(cadre)
	return false


func _dessiner_sondes(vue: Transform2D, securite: float, occupation: Dictionary) -> void:
	var police := get_theme_default_font()
	var ecran := Rect2(Vector2.ZERO, size)
	var ecrans := vue * _sondes
	var dernieres := {}
	for k in ecrans.size():
		var p := ecrans[k]
		if not ecran.has_point(p):
			continue
		var cle := Vector2i(floori(p.x / ECART_SONDES), floori(p.y / ECART_SONDES))
		if dernieres.has(cle):
			continue
		dernieres[cle] = true
		var morceaux := texte_sonde(_cotes_sondes[k])
		if morceaux.is_empty():
			continue
		var teinte := c("SNDG2") if _cotes_sondes[k] < securite else c("SNDG1")
		if palette != PALETTE_JOUR:
			teinte = teinte.lightened(0.3 if palette == PALETTE_CREPUSCULE else 0.15)
		var largeur := police.get_string_size(morceaux[0], HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_SONDE).x
		var largeur_decimale := 0.0
		if not morceaux[1].is_empty():
			largeur_decimale = police.get_string_size(morceaux[1], HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_SONDE - 3).x
		var origine := Vector2(p.x - (largeur + largeur_decimale) * 0.5, p.y + TAILLE_SONDE * 0.35)
		if _occupe(occupation, Rect2(origine - Vector2(0.0, TAILLE_SONDE), Vector2(largeur + largeur_decimale,
				TAILLE_SONDE + 3.0))):
			continue
		draw_string(police, origine, morceaux[0], HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_SONDE, teinte)
		if not morceaux[1].is_empty():
			draw_string(police, origine + Vector2(largeur, 3.0), morceaux[1], HORIZONTAL_ALIGNMENT_LEFT, -1,
					TAILLE_SONDE - 3, teinte)


## Couleurs d'une marque (attribut COLOUR) en couleurs de la palette ; au moins une.
func _couleurs_marque(a: Dictionary) -> Array[Color]:
	var couleurs: Array[Color] = []
	for code in str(a.get("COLOUR", "")).split(",", false):
		couleurs.append(c(COULEURS_S57.get(code.strip_edges(), "CHGRD")))
	if couleurs.is_empty():
		couleurs.append(c("CHGRD"))
	return couleurs


func _dessiner_points(vue: Transform2D, noms: bool, occupation: Dictionary) -> void:
	var police := get_theme_default_font()
	var ecran := Rect2(Vector2.ZERO, size).grow(60.0)
	var liste := []
	for p in _points:
		var position: Vector2 = vue * (p["position"] as Vector2)
		if ecran.has_point(position):
			liste.append([p, position])
	# Secteurs et éclats des feux d'abord, symboles ensuite, textes à la fin.
	for element: Array in liste:
		var p: Dictionary = element[0]
		if p["c"] == "LIGHTS":
			_dessiner_feu(p, element[1])
	for element: Array in liste:
		var p: Dictionary = element[0]
		if p["c"] != "LIGHTS":
			_dessiner_symbole(p, element[1])
	for element: Array in liste:
		var p: Dictionary = element[0]
		var texte: String = p["x"]
		if texte.is_empty() or p["c"] in ["TOPMAR", "DAYMAR"]:
			continue
		var est_feu: bool = p["c"] == "LIGHTS"
		if not noms and not est_feu:
			continue
		if est_feu and not noms:
			continue
		var position: Vector2 = element[1] + (Vector2(10.0, 14.0) if est_feu else Vector2(9.0, -6.0))
		var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE).x
		if _occupe(occupation, Rect2(position - Vector2(0.0, TAILLE_TEXTE), Vector2(largeur, TAILLE_TEXTE + 3.0))):
			continue
		var teinte := couleur_texte(est_feu)
		draw_string(police, position, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE, teinte)


## Couleur des noms et des caractères des feux : celle de la S-52 de jour ; plus claire au crépuscule et la nuit, pour
## rester lisible au poste instructeur (choix d'affichage).
func couleur_texte(feu: bool) -> Color:
	match palette:
		PALETTE_JOUR:
			return c("CHMGD") if feu else c("CHBLK")
		PALETTE_CREPUSCULE:
			return c("CHMGD").lightened(0.45) if feu else Habillage.TEXTE_CARTE
	return c("CHMGD").lightened(0.3) if feu else Habillage.TEXTE_CARTE.darkened(0.4)


func _jeton_feu(a: Dictionary) -> String:
	var couleurs := str(a.get("COLOUR", "1")).split(",", false)
	match couleurs[0] if not couleurs.is_empty() else "1":
		"3":
			return "LITRD"
		"4":
			return "LITGN"
	return "LITYW"


func _dessiner_feu(p: Dictionary, o: Vector2) -> void:
	var a: Dictionary = p["a"]
	var teinte := c(_jeton_feu(a))
	if a.has("SECTR1") and a.has("SECTR2"):
		# Secteur : relèvements vrais depuis le large ; à l'écran, angle depuis le feu = relèvement + 180°.
		var debut := deg_to_rad(float(a["SECTR1"]) + 180.0)
		var fin := deg_to_rad(float(a["SECTR2"]) + 180.0)
		while fin <= debut:
			fin += TAU
		var gamma := _convergence(p["position"])
		var a0 := debut - gamma - PI * 0.5
		var a1 := fin - gamma - PI * 0.5
		draw_arc(o, RAYON_SECTEUR, a0, a1, maxi(8, int((a1 - a0) * 24.0)), teinte, 3.0, true)
		for angle: float in [a0, a1]:
			var bout := o + Vector2.from_angle(angle) * RAYON_SECTEUR * 1.25
			_tirets_ecran(o, bout, c("CHBLK"))
		return
	# Éclat (S-52 : « light flare »), pointe vers le feu, orienté à 135°.
	var axe := Vector2.from_angle(deg_to_rad(135.0 - 90.0))
	var normale := Vector2(-axe.y, axe.x)
	var forme := PackedVector2Array([o, o + axe * 14.0 + normale * 3.5, o + axe * 17.0, o + axe * 14.0 - normale * 3.5])
	draw_colored_polygon(forme, teinte)
	forme.append(o)
	draw_polyline(forme, c("CHBLK"), TRAIT_FIN, true)


func _tirets_ecran(a: Vector2, b: Vector2, teinte: Color) -> void:
	var longueur := a.distance_to(b)
	var direction := (b - a) / maxf(longueur, 1e-6)
	var segments := PackedVector2Array()
	var s := 0.0
	while s < longueur:
		segments.append(a + direction * s)
		segments.append(a + direction * minf(s + 4.0, longueur))
		s += 7.0
	draw_multiline(segments, teinte, TRAIT_FIN, true)


func _convergence(point_carte: Vector2) -> float:
	if _zone == null:
		return 0.0
	var plan := Repere.plan_depuis_carte(point_carte)
	var wgs := Geo.wgs84_depuis_plan_f64(plan.x, plan.y, _zone.centre_lat, _zone.centre_lon)
	return Geo.convergence(wgs[0], wgs[1], _zone.centre_lat, _zone.centre_lon)


func _dessiner_symbole(p: Dictionary, o: Vector2) -> void:
	var k: String = p["k"]
	var a: Dictionary = p["a"]
	var noir := c("CHBLK")
	var encre := noir if palette == PALETTE_JOUR else c("CHGRD").lightened(0.3)
	if k.begins_with("bouee:") or k.begins_with("balise:"):
		_dessiner_marque(k, a, o, encre)
		return
	match k:
		"amer":
			draw_circle(o, 5.0, encre, false, TRAIT, true)
			draw_circle(o, 1.5, encre, true, -1.0, true)
		"poste":
			draw_circle(o, 6.0, c("CHMGD"), false, TRAIT_FIN, true)
		"amarrage":
			draw_rect(Rect2(o - Vector2(2.5, 2.5), Vector2(5.0, 5.0)), encre, false, TRAIT_FIN)
		"grue", "signaux", "sauvetage", "pilote", "port", "radar", "porte", "pieu", "reservoir", "radio":
			draw_circle(o, 3.0, c("CHMGD"), false, TRAIT_FIN, true)
		"epave", "obstruction", "roche":
			draw_circle(o, 5.0, encre, false, TRAIT_FIN, true)
		"voyant", "feu":
			pass
		_:
			draw_circle(o, 2.0, encre, true, -1.0, true)


## Marque de balisage : bouée (charpente, cylindrique, conique, sphérique, espar, tonne) ou balise fixe (tourelle,
## pieu, perche), bandes de couleurs (COLPAT 1 horizontales, 2 verticales), voyant selon la famille, à taille constante.
func _dessiner_marque(k: String, a: Dictionary, o: Vector2, encre: Color) -> void:
	var morceaux := k.split(":")
	var forme := morceaux[1] if morceaux.size() > 1 else ""
	var famille := morceaux[2] if morceaux.size() > 2 else ""
	var couleurs := _couleurs_marque(a)
	var corps := PackedVector2Array()
	match forme:
		"cylindrique":
			corps = PackedVector2Array([o + Vector2(-4.5, 0.0), o + Vector2(4.5, 0.0), o + Vector2(4.5, -9.0),
					o + Vector2(-4.5, -9.0)])
		"conique":
			corps = PackedVector2Array([o + Vector2(-5.0, 0.0), o + Vector2(5.0, 0.0), o + Vector2(0.0, -11.0)])
		"spherique":
			corps = PackedVector2Array()
			for i in 12:
				corps.append(o + Vector2(0.0, -5.0) + Vector2.from_angle(TAU * i / 12.0) * 5.0)
		"espar", "perche", "pieu":
			corps = PackedVector2Array([o + Vector2(-1.5, 0.0), o + Vector2(1.5, 0.0), o + Vector2(1.5, -13.0),
					o + Vector2(-1.5, -13.0)])
		"tourelle", "treillis":
			corps = PackedVector2Array([o + Vector2(-4.0, 0.0), o + Vector2(4.0, 0.0), o + Vector2(2.5, -12.0),
					o + Vector2(-2.5, -12.0)])
		_:   # charpente, tonne, super-bouée : corps élancé
			corps = PackedVector2Array([o + Vector2(-5.0, 0.0), o + Vector2(5.0, 0.0), o + Vector2(2.5, -12.0),
					o + Vector2(-2.5, -12.0)])
	_remplir_bandes(corps, couleurs, str(a.get("COLPAT", "")), o)
	var contour := corps.duplicate()
	contour.append(corps[0])
	draw_polyline(contour, encre, TRAIT_FIN, true)
	if k.begins_with("bouee:"):
		draw_line(o + Vector2(-7.0, 0.5), o + Vector2(7.0, 0.5), encre, TRAIT_FIN, true)   # flottaison
	else:
		draw_line(o + Vector2(-6.0, 0.5), o + Vector2(6.0, 0.5), encre, TRAIT, true)        # base
	var haut := o + Vector2(0.0, -14.0 if forme not in ["conique", "spherique", "cylindrique"] else -11.0)
	_dessiner_voyant(famille, haut, couleurs, encre)


func _remplir_bandes(corps: PackedVector2Array, couleurs: Array[Color], motif: String, o: Vector2) -> void:
	if couleurs.size() <= 1 or (motif != "1" and motif != "2"):
		draw_colored_polygon(corps, couleurs[0])
		return
	var boite := Rect2(corps[0], Vector2.ZERO)
	for point in corps:
		boite = boite.expand(point)
	for i in couleurs.size():
		var bande: Rect2
		if motif == "1":                 # horizontales, de haut en bas
			var h := boite.size.y / couleurs.size()
			bande = Rect2(Vector2(boite.position.x - 1.0, boite.position.y + i * h), Vector2(boite.size.x + 2.0, h))
		else:
			var l := boite.size.x / couleurs.size()
			bande = Rect2(Vector2(boite.position.x + i * l, boite.position.y - 1.0), Vector2(l, boite.size.y + 2.0))
		var morceau := Geometry2D.intersect_polygons(corps, PackedVector2Array([bande.position,
				Vector2(bande.end.x, bande.position.y), bande.end, Vector2(bande.position.x, bande.end.y)]))
		for polygone in morceau:
			draw_colored_polygon(polygone, couleurs[i])


func _dessiner_voyant(famille: String, haut: Vector2, couleurs: Array[Color], encre: Color) -> void:
	var teinte := encre if famille.begins_with("cardinale") else couleurs[0]
	var cone_haut := func(base_y: float) -> PackedVector2Array:
		return PackedVector2Array([haut + Vector2(-3.5, base_y), haut + Vector2(3.5, base_y),
				haut + Vector2(0.0, base_y - 5.0)])
	var cone_bas := func(base_y: float) -> PackedVector2Array:
		return PackedVector2Array([haut + Vector2(-3.5, base_y - 5.0), haut + Vector2(3.5, base_y - 5.0),
				haut + Vector2(0.0, base_y)])
	match famille:
		"cardinale_nord":
			draw_colored_polygon(cone_haut.call(-1.0), teinte)
			draw_colored_polygon(cone_haut.call(-7.0), teinte)
		"cardinale_sud":
			draw_colored_polygon(cone_bas.call(-1.0), teinte)
			draw_colored_polygon(cone_bas.call(-7.0), teinte)
		"cardinale_est":
			draw_colored_polygon(cone_bas.call(-1.0), teinte)
			draw_colored_polygon(cone_haut.call(-7.0), teinte)
		"cardinale_ouest":
			draw_colored_polygon(cone_haut.call(-1.0), teinte)
			draw_colored_polygon(cone_bas.call(-7.0), teinte)
		"laterale_babord":
			draw_rect(Rect2(haut + Vector2(-3.0, -6.0), Vector2(6.0, 5.0)), teinte)
		"laterale_tribord":
			draw_colored_polygon(cone_haut.call(-1.0), teinte)
		"eaux_saines":
			draw_circle(haut + Vector2(0.0, -4.0), 3.0, teinte, true, -1.0, true)
		"danger_isole":
			draw_circle(haut + Vector2(0.0, -3.0), 2.2, encre, true, -1.0, true)
			draw_circle(haut + Vector2(0.0, -8.0), 2.2, encre, true, -1.0, true)
		"speciale":
			draw_line(haut + Vector2(-3.0, -7.0), haut + Vector2(3.0, -1.0), teinte, TRAIT, true)
			draw_line(haut + Vector2(-3.0, -1.0), haut + Vector2(3.0, -7.0), teinte, TRAIT, true)


## Canevas de latitudes et de longitudes (minutes), cotes sur les bords de la carte.
func _dessiner_canevas() -> void:
	if _zone == null or carte == null:
		return
	var vue := _vue()
	var inverse := vue.affine_inverse()
	var coins: Array[Vector2] = [inverse * Vector2.ZERO, inverse * Vector2(size.x, 0.0), inverse * size,
			inverse * Vector2(0.0, size.y)]
	var lat_min := INF
	var lat_max := -INF
	var lon_min := INF
	var lon_max := -INF
	for coin in coins:
		var plan := Repere.plan_depuis_carte(coin)
		var wgs := Geo.wgs84_depuis_plan_f64(plan.x, plan.y, _zone.centre_lat, _zone.centre_lon)
		lat_min = minf(lat_min, wgs[0])
		lat_max = maxf(lat_max, wgs[0])
		lon_min = minf(lon_min, wgs[1])
		lon_max = maxf(lon_max, wgs[1])
	var px_par_minute := _echelle() * 1852.0
	var pas := pas_canevas(px_par_minute) / 60.0
	var decimales := 1 if pas * 60.0 < 1.0 else 0
	var teinte := c("CHGRD") if palette == PALETTE_JOUR else c("CHGRD").lightened(0.2)
	teinte.a = 0.8
	var police := get_theme_default_font()
	var segments := PackedVector2Array()
	var lat := ceilf(lat_min / pas) * pas
	while lat <= lat_max:
		var points := PackedVector2Array()
		for i in 21:
			var lon := lon_min + (lon_max - lon_min) * i / 20.0
			var plan := Geo.plan_depuis_wgs84_f64(lat, lon, _zone.centre_lat, _zone.centre_lon)
			points.append(vue * Repere.point_carte(plan[0], plan[1]))
		for i in points.size() - 1:
			segments.append(points[i])
			segments.append(points[i + 1])
		var bord := _intersection_bord(points, true)
		if is_finite(bord.y):
			_etiquette(police, Vector2(4.0, bord.y - 3.0), texte_angle(lat, true, decimales))
		lat += pas
	var lon2 := ceilf(lon_min / pas) * pas
	while lon2 <= lon_max:
		var points := PackedVector2Array()
		for i in 21:
			var la := lat_min + (lat_max - lat_min) * i / 20.0
			var plan := Geo.plan_depuis_wgs84_f64(la, lon2, _zone.centre_lat, _zone.centre_lon)
			points.append(vue * Repere.point_carte(plan[0], plan[1]))
		for i in points.size() - 1:
			segments.append(points[i])
			segments.append(points[i + 1])
		var bord := _intersection_bord(points, false)
		if is_finite(bord.x):
			_etiquette(police, Vector2(bord.x + 3.0, size.y - 52.0), texte_angle(lon2, false, decimales))
		lon2 += pas
	draw_multiline(segments, teinte, TRAIT_FIN, true)


## Point d'une ligne du canevas sur le bord gauche (parallèle) ou bas (méridien) de la carte ; NAN sinon.
func _intersection_bord(points: PackedVector2Array, parallele: bool) -> Vector2:
	for i in points.size() - 1:
		var a := points[i]
		var b := points[i + 1]
		if parallele and (a.x - 0.0) * (b.x - 0.0) <= 0.0 and a.x != b.x:
			return a.lerp(b, (0.0 - a.x) / (b.x - a.x))
		if not parallele and (a.y - size.y) * (b.y - size.y) <= 0.0 and a.y != b.y:
			return a.lerp(b, (size.y - a.y) / (b.y - a.y))
	return Vector2(NAN, NAN)


func _etiquette(police: Font, position: Vector2, texte: String) -> void:
	var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE).x
	draw_rect(Rect2(position - Vector2(2.0, TAILLE_TEXTE), Vector2(largeur + 4.0, TAILLE_TEXTE + 4.0)),
			Habillage.FOND_ETIQUETTE)
	draw_string(police, position, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE, Habillage.TEXTE_CARTE)


## Mentions de la carte (cellules, échelle de compilation, sources, « ne pas utiliser pour la navigation »), en bas à
## droite.
func _dessiner_mentions() -> void:
	var police := get_theme_default_font()
	var lignes := PackedStringArray()
	var titres := PackedStringArray()
	for rendu in _actives:
		titres.append("%s 1:%s" % [str(rendu.get("cellule", "")), str(int(float(rendu.get("echelle", 0.0))))])
	lignes.append("Carte S-57 : " + ", ".join(titres) + " — ne pas utiliser pour la navigation")
	for mention in _mentions:
		for morceau in mention.split(";", false):
			var propre := morceau.strip_edges()
			if not propre.is_empty() and not lignes.has(propre) and not propre.to_lower().contains("ne pas utiliser"):
				lignes.append(propre)
	var hauteur := TAILLE_TEXTE + 3.0
	var largeur := 0.0
	for ligne in lignes:
		largeur = maxf(largeur, police.get_string_size(ligne, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE - 1).x)
	largeur = minf(largeur, size.x * 0.6)
	var origine := Vector2(size.x - largeur - 12.0, size.y - lignes.size() * hauteur - 8.0)
	draw_rect(Rect2(origine - Vector2(6.0, 4.0), Vector2(largeur + 12.0, lignes.size() * hauteur + 8.0)),
			Habillage.FOND_ETIQUETTE)
	for i in lignes.size():
		draw_string(police, origine + Vector2(0.0, (i + 1) * hauteur - 3.0), lignes[i], HORIZONTAL_ALIGNMENT_LEFT,
				largeur, TAILLE_TEXTE - 1, Habillage.AVERTISSEMENT if i == 0 else Habillage.TEXTE_CARTE)
