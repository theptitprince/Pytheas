# ETDEL © 2026 — Phileas ECDIS : Parallel Index Lines et Clearing Lines (édition, dessin, surveillance, garde)
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, ch. 5, « UG c-p ») ; géométrie :
# poste/ecdis/calculs_ecdis.gd.
# - Parallel Index Lines (UG 5-2 à 5-9) : jeux nommés de quinze lignes au plus, « <Default Set> » ni supprimé ni renommé ;
#   une ligne est définie par sa distance au navire (point O, le CCRP de la notice), son relèvement vrai, son côté et son
#   style ; elle suit le navire et traverse toute la carte, sauf extrémités tronquées (Truncate Front / Back, 2,0 NM par
#   défaut). Onglet Edit : Selected Set, Add Set, Delete Set, Copy Set, Rename Set, Add Line (axe par O au cap du
#   moment), Realign Set, Apply for Set, Line Data (case d'affichage, numéro, distance, style, relèvement et réciproque,
#   côté), Delete Line, Realign Line, Truncate Front / Back. Onglet Display : jeux affichés, Turn Off All. Ligne choisie en
#   magenta, autres en orange ; au survol : distance et relèvement de la ligne. Menu de la carte : Realign PI Line
#   Parallel to Own Ship, Truncate PI Line at Cursor.
# - Clearing Lines (UG 5-11 à 5-18) : ligne de relèvement (trait plein terminé par une flèche vers l'origine, axe en
#   tirets jusqu'au bord de la carte, 315° par défaut) ou de distance (arc de 1 NM, demi-cercle tourné vers le navire,
#   flèches aux deux bouts) ; NMT ou NLT et valeur sous la ligne, libellé de l'opérateur. Onglet Editor : nom du jeu
#   (« * » s'il est modifié), Save, Open, Save As, Delete, Clear / New, Description, Cursor Options (Add Bearing, Add
#   Range, Delete), données de la ligne choisie. Onglet Monitor : jeux enregistrés surveillés, Select All, Select None.
#   Jeu édité en orange (« amber »), jeux surveillés en magenta (« pink ») ; seuls les jeux enregistrés et surveillés
#   sont contrôlés : la région de sécurité qui coupe une ligne en fait un danger de Chart Dangers (UG 5-18).
#   Menu de la carte : Add Clearing Bearing/Range Line Here, Move Selected Clearing Line Here, Set Clearing Line
#   Start/End Pt Here, Delete Clearing Line.
# - Garde : user://pi_lines.json et user://clearing_lines.json (un dictionnaire nom → jeu) ; jeux affichés et surveillés
#   dans les réglages de l'ECDIS. Ni I/O (import, export), ni AUTO Join, ni déplacement à la souris.
extends RefCounted

const Geo := preload("res://socle/geo.gd")
const Repere := preload("res://socle/repere.gd")
const CalculsEcdis := preload("res://poste/ecdis/calculs_ecdis.gd")
const Route := preload("res://poste/ecdis/route_ecdis.gd")
const Dangers := preload("res://poste/ecdis/dangers_ecdis.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")

const CTX_PREMIER := 200
enum {CTX_PI_ALIGNER = 200, CTX_PI_TRONQUER, CTX_CL_RELEVEMENT, CTX_CL_DISTANCE, CTX_CL_DEPLACER, CTX_CL_BOUT,
		CTX_CL_SUPPRIMER}
const FICHIER_PI := "user://pi_lines.json"
const FICHIER_CL := "user://clearing_lines.json"
const DEFAUT := "<Default Set>"
const MILLE := 1852.0
const LIGNES_MAX := 15                          # UG 5-2
const TRONQUE_DEFAUT := 2.0 * MILLE             # UG 5-8
const DISTANCE_MAX := 24.0                      # NM, ESTIME (la notice ne borne pas la distance)
## Styles (UG 5-6 : « each style is a variation of line dashes », en chiffres) : tiret et vide (px), ESTIME.
const STYLES := ["Solid", "1", "2", "3"]
const TIRETS := [[1.0e9, 0.0], [14.0, 6.0], [8.0, 6.0], [3.0, 4.0]]
const RELEVEMENT_DEFAUT := 315.0                # degrés (UG 5-12)
const RAYON_DEFAUT := 1.0 * MILLE               # UG 5-12
## Ligne de relèvement : trait plein de DEBUT_DEFAUT à FIN_DEFAUT de l'origine (ESTIME : « near to the line origin »).
const DEBUT_DEFAUT := 0.1 * MILLE
const FIN_DEFAUT := 1.5 * MILLE
const PRISE := 8.0                              # px : prise d'une ligne à la souris (ESTIME)
const GRAND := 1.0e6                            # px : ligne « sur toute la carte », découpée au cadre

var e
# Parallel Index Lines.
var jeux := {DEFAUT: []}                        # nom → [ligne] ; ligne : {on, distance (m), releve (rad vrai), tribord,
												# style, avant, arriere (m ; < 0 : non tronquée)}
var jeu := DEFAUT
var montres := {}                               # jeux cochés dans l'onglet Display
var choisie := -1
# Clearing Lines.
var cl_jeux := {}                               # nom → {description, lignes} (jeux enregistrés)
var edition := {"nom": "", "description": "", "lignes": [], "modifie": false}
var cl_choisie := -1
var surveilles := {}                            # jeux enregistrés surveillés (onglet Monitor)
var mode := ""                                  # Cursor Options : "relevement", "distance", "supprimer"
var essai_contact := {}                         # essais : lignes au contact de la région du moment (clé → heure)
var _f_pi: PanelContainer
var _f_cl: PanelContainer
var _ui := {}
var _dialogue: ConfirmationDialog
var _dialogue_texte: LineEdit
var _dialogue_liste: ItemList
var _dialogue_ok := Callable()
var _essai_pi: Array = []


# --- Garde -------------------------------------------------------------------------------------------------------------

func charger() -> void:
	var pi: Variant = JSON.parse_string(FileAccess.get_file_as_string(FICHIER_PI)) if FileAccess.file_exists(FICHIER_PI) \
			else null
	jeux = {DEFAUT: []}
	if typeof(pi) == TYPE_DICTIONARY:
		for nom: String in pi:
			if typeof(pi[nom]) == TYPE_ARRAY:
				jeux[nom] = _lire_pi(pi[nom])
	var cl: Variant = JSON.parse_string(FileAccess.get_file_as_string(FICHIER_CL)) if FileAccess.file_exists(FICHIER_CL) \
			else null
	cl_jeux = {}
	if typeof(cl) == TYPE_DICTIONARY:
		for nom: String in cl:
			var j: Variant = cl[nom]
			if typeof(j) == TYPE_DICTIONARY and typeof(j.get("lignes")) == TYPE_ARRAY:
				cl_jeux[nom] = {"description": str(j.get("description", "")), "lignes": _lire_cl(j["lignes"])}


## Lignes de parallel index lues (fichier modifiable hors de l'ECDIS : valeurs vérifiées, bornées).
static func _lire_pi(liste: Array) -> Array:
	var lignes := []
	for l: Variant in liste.slice(0, LIGNES_MAX):
		if typeof(l) != TYPE_DICTIONARY:
			continue
		lignes.append({"on": l.get("on", true) == true, "distance": clampf(_nombre(l, "distance", 0.0), 0.0,
				DISTANCE_MAX * MILLE), "releve": fposmod(_nombre(l, "releve", 0.0), TAU), "tribord": l.get("tribord", true) == true,
				"style": clampi(int(_nombre(l, "style", 0.0)), 0, STYLES.size() - 1), "avant": _nombre(l, "avant", -1.0),
				"arriere": _nombre(l, "arriere", -1.0)})
	return lignes


static func _lire_cl(liste: Array) -> Array:
	var lignes := []
	for l: Variant in liste:
		if typeof(l) != TYPE_DICTIONARY:
			continue
		var lat := _nombre(l, "lat", NAN)
		var lon := _nombre(l, "lon", NAN)
		if not (is_finite(lat) and is_finite(lon) and absf(lat) < 90.0 and absf(lon) <= 180.0):
			continue
		lignes.append({"lat": lat, "lon": lon, "distance": l.get("distance", false) == true,
				"releve": fposmod(_nombre(l, "releve", deg_to_rad(RELEVEMENT_DEFAUT)), TAU),
				"rayon": clampf(_nombre(l, "rayon", RAYON_DEFAUT), 1.0, DISTANCE_MAX * MILLE),
				"debut": _nombre(l, "debut", DEBUT_DEFAUT), "fin": _nombre(l, "fin", FIN_DEFAUT),
				"nmt": l.get("nmt", true) == true, "label": str(l.get("label", ""))})
	return lignes


static func _nombre(d: Dictionary, cle: String, defaut: float) -> float:
	var v: Variant = d.get(cle)
	return float(v) if (typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT) and is_finite(float(v)) else defaut


func _garder_pi() -> void:
	_ecrire(FICHIER_PI, jeux)


func _garder_cl() -> void:
	_ecrire(FICHIER_CL, cl_jeux)


func _ecrire(chemin: String, donnees: Dictionary) -> void:
	if not ReglagesLocaux.ecriture_permise() or not e.essai.is_empty():
		return                                    # essais et captures : les jeux de l'utilisateur restent intacts
	var f := FileAccess.open(chemin, FileAccess.WRITE)
	if f == null:
		print("PHILEAS ECDIS %s non écrit (erreur %d)" % [chemin, FileAccess.get_open_error()])
		return
	f.store_string(JSON.stringify(donnees, "\t", true, true))
	f.close()


func reglages() -> Dictionary:
	return {"pi_montres": PackedStringArray(montres.keys()), "cl_surveilles": PackedStringArray(surveilles.keys())}


func lire_reglages(f: ConfigFile) -> void:
	montres.clear()
	for nom: String in e._lire(f, "pi_montres", PackedStringArray()):
		if jeux.has(nom):
			montres[nom] = true
	surveilles.clear()
	for nom: String in e._lire(f, "cl_surveilles", PackedStringArray()):
		if cl_jeux.has(nom):
			surveilles[nom] = true


# --- Géométrie ----------------------------------------------------------------------------------------------------------

func _o() -> Vector2:
	return Vector2(e._pose.n, e._pose.e) if e._pose != null else Vector2(NAN, NAN)


## Ligne de parallel index dans le plan : [pied, direction] ; [] sans navire.
func geometrie_pi(l: Dictionary) -> Array:
	var o := _o()
	if not is_finite(o.x):
		return []
	return CalculsEcdis.ligne_index(o, float(l["releve"]) - e._convergence(), float(l["distance"]), bool(l["tribord"]))


## Extrémités (plan) de la partie dessinée d'une ligne de parallel index : tronquée, ou très loin.
func _bouts_pi(l: Dictionary, g: Array) -> Array:
	var pied: Vector2 = g[0]
	var d: Vector2 = g[1]
	var loin := 1.0e7
	var avant := float(l["avant"])
	var arriere := float(l["arriere"])
	return [pied - d * (arriere if arriere >= 0.0 else loin), pied + d * (avant if avant >= 0.0 else loin)]


func _origine(l: Dictionary) -> Vector2:
	var ne := Geo.plan_depuis_wgs84_f64(float(l["lat"]), float(l["lon"]), e._zone.centre_lat, e._zone.centre_lon)
	return Vector2(ne[0], ne[1])


## Polyligne (plan) d'une Clearing Line.
func polyligne(l: Dictionary) -> PackedVector2Array:
	var gamma := Geo.convergence(float(l["lat"]), float(l["lon"]), e._zone.centre_lat, e._zone.centre_lon)
	return CalculsEcdis.polyligne_degagement(_origine(l), bool(l["distance"]), float(l["releve"]), float(l["rayon"]),
			float(l["debut"]), float(l["fin"]), gamma)


## Dangers de la région de sécurité (UG 5-18) : lignes des jeux surveillés qu'elle coupe, au format de Chart Dangers.
func dangers(region: PackedVector2Array) -> Array[Dictionary]:
	var trouves: Array[Dictionary] = []
	if e._zone == null or region.size() < 3:
		return trouves
	for nom: String in surveilles:
		if not cl_jeux.has(nom):
			continue
		var lignes: Array = cl_jeux[nom]["lignes"]
		for k in lignes.size():
			var p := polyligne(lignes[k])
			if CalculsEcdis.region_coupe(region, p):
				var b := Rect2(p[0], Vector2.ZERO)
				for q in p:
					b = b.expand(q)
				trouves.append({"cle": "clearing:%d:%s" % [k, nom], "genre": Dangers.DANGER, "position": _origine(lignes[k]),
						"boite": b, "objet": {"c": "Clearing Line", "a": {"OBJNAM": _texte_cl(lignes[k])}, "cellule": nom,
						"base": "Clearing Lines"}})
	return trouves


func alertes() -> Dictionary:
	return {}


## Essais : contact de la région de sécurité du moment avec chaque ligne surveillée, à chaque état (heure exacte du
## contact, pour comparer à l'heure de l'alerte Chart Dangers, qui suit la recherche de 30 s).
func maj_etat() -> void:
	if not _essai_pi.is_empty() and e._pose != null:
		for spec: Array in _essai_pi:
			_ajouter_pi(spec[0], spec[1], spec[2])
		_essai_pi.clear()
	if e.essai.is_empty() or surveilles.is_empty():
		return
	var region: PackedVector2Array = e._veille.region_du_moment()
	for t in dangers(region):
		var cle := str(t["cle"])
		if not essai_contact.has(cle):
			essai_contact[cle] = e._heure_etat
			var m = e._mesure
			print("PHILEAS ECDIS essai : région de sécurité au contact de %s h=%.1f n=%.1f e=%.1f" % [cle, e._heure_etat,
					m.n if m != null else NAN, m.e if m != null else NAN])


# --- Dessin ---------------------------------------------------------------------------------------------------------------

func dessiner(cv: CanvasItem, vue: Transform2D) -> void:
	var orange: Color = e._c("NINFO")
	var magenta: Color = e._c("CHMGD")
	var cadre: Rect2 = e._visible()
	# Parallel index : jeu choisi (fenêtre ouverte) et jeux affichés.
	var dessines := montres.duplicate()
	if _f_pi != null and _f_pi.visible:
		dessines[jeu] = true
	var survol := ""
	for nom: String in dessines:
		if not jeux.has(nom):
			continue
		var lignes: Array = jeux[nom]
		for k in lignes.size():
			var l: Dictionary = lignes[k]
			if not bool(l["on"]):
				continue
			var g := geometrie_pi(l)
			if g.is_empty():
				continue
			var bouts := _bouts_pi(l, g)
			var a: Vector2 = vue * Repere.point_carte(bouts[0].x, bouts[0].y)
			var b: Vector2 = vue * Repere.point_carte(bouts[1].x, bouts[1].y)
			var choisi := nom == jeu and k == choisie and _f_pi != null and _f_pi.visible
			var t: Array = TIRETS[int(l["style"])]
			e._tirets(cv, a, b, t[0], t[1], magenta if choisi else orange, 1.5, cadre)
			if choisi:
				var n := (b - a).normalized().orthogonal() * 6.0
				for k2 in 2:
					var bout: Vector2 = [a, b][k2]
					if float(l["arriere" if k2 == 0 else "avant"]) >= 0.0:
						cv.draw_line(bout - n, bout + n, magenta, 1.5, true)       # extrémité tronquée (UG 5-8)
			if survol.is_empty() and _pres_segment(e._souris - e._zone_carte.position, a, b):
				survol = "%.2f NM  %05.1f°" % [float(l["distance"]) / MILLE, rad_to_deg(float(l["releve"]))]
	if not survol.is_empty():
		var p: Vector2 = e._souris - e._zone_carte.position + Vector2(14.0, -8.0)
		cv.draw_string(e._police, p, survol, HORIZONTAL_ALIGNMENT_LEFT, -1, e.TAILLE_PETITE, orange)
	# Clearing Lines : jeux surveillés (magenta), jeu édité (orange).
	if e._zone == null:
		return
	for nom: String in surveilles:
		if cl_jeux.has(nom):
			for l: Dictionary in cl_jeux[nom]["lignes"]:
				_dessiner_cl(cv, vue, l, magenta, false, cadre)
	if (_f_cl != null and _f_cl.visible) or not str(edition["nom"]).is_empty() or not (edition["lignes"] as Array).is_empty():
		var lignes: Array = edition["lignes"]
		for k in lignes.size():
			_dessiner_cl(cv, vue, lignes[k], orange, k == cl_choisie, cadre)


func _dessiner_cl(cv: CanvasItem, vue: Transform2D, l: Dictionary, teinte: Color, choisie_cl: bool, cadre: Rect2) -> void:
	var o := _origine(l)
	var oe: Vector2 = vue * Repere.point_carte(o.x, o.y)
	cv.draw_circle(oe, 3.0 if not choisie_cl else 4.5, teinte, true, -1.0, true)
	var p := polyligne(l)
	var pts := PackedVector2Array()
	for q in p:
		pts.append(vue * Repere.point_carte(q.x, q.y))
	var largeur := 2.5 if choisie_cl else 1.5
	if not bool(l["distance"]):
		var d := (oe - pts[1]).normalized()
		e._tirets(cv, oe - d * GRAND, oe + d * GRAND, 6.0, 6.0, teinte, 1.0, cadre)       # axe jusqu'au bord (UG 5-12)
		cv.draw_line(pts[0], pts[1], teinte, largeur, true)
		_fleche(cv, pts[0], d, teinte)
	else:
		cv.draw_polyline(pts, teinte, largeur, true)
		if pts.size() >= 2:
			_fleche(cv, pts[0], (pts[0] - pts[1]).normalized(), teinte)
			_fleche(cv, pts[pts.size() - 1], (pts[pts.size() - 1] - pts[pts.size() - 2]).normalized(), teinte)
	# Valeur et libellé sous la ligne, dans sa couleur (UG 5-11).
	var milieu := pts[pts.size() / 2] if bool(l["distance"]) else (pts[0] + pts[1]) * 0.5
	var sens := (pts[1] - pts[0]) if not bool(l["distance"]) else (pts[pts.size() / 2 + 1] - pts[pts.size() / 2 - 1]) \
			if pts.size() > 2 else Vector2.RIGHT
	var angle := sens.angle()
	if angle > PI / 2.0 or angle < -PI / 2.0:
		angle += PI
	cv.draw_set_transform(milieu, angle)
	cv.draw_string(e._police, Vector2(-40.0, 14.0), _texte_cl(l), HORIZONTAL_ALIGNMENT_LEFT, -1, e.TAILLE_PETITE, teinte)
	cv.draw_set_transform(Vector2.ZERO)


func _fleche(cv: CanvasItem, pointe: Vector2, d: Vector2, teinte: Color) -> void:
	var t := d.orthogonal()
	cv.draw_colored_polygon(PackedVector2Array([pointe, pointe - d * 11.0 + t * 4.5, pointe - d * 11.0 - t * 4.5]), teinte)


## « NMT 315.0° label » ou « NLT 1.00 NM label » (UG 5-11, 5-12).
static func _texte_cl(l: Dictionary) -> String:
	var valeur := "%.2f NM" % (float(l["rayon"]) / MILLE) if bool(l["distance"]) \
			else "%05.1f°" % rad_to_deg(float(l["releve"]))
	return ("%s %s %s" % ["NMT" if bool(l["nmt"]) else "NLT", valeur, str(l["label"])]).strip_edges()


static func _pres_segment(p: Vector2, a: Vector2, b: Vector2) -> bool:
	return p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) < PRISE


# --- Souris et menu de la carte -----------------------------------------------------------------------------------------

## Clic gauche sur la carte (p : coordonnées de la zone de la carte) : Cursor Options des Clearing Lines (« ADD »,
## « DEL », UG 5-12, 5-15).
func appuyer(p: Vector2) -> bool:
	if mode.is_empty() or _f_cl == null or not _f_cl.visible or e._zone == null:
		return false
	if mode == "supprimer":
		var k := _cl_sous(p, true)
		if k >= 0:
			_supprimer_cl(k)
		return true
	_ajouter_cl(p, mode == "distance")
	return true


func contexte(menu: PopupMenu, p: Vector2) -> void:
	if _f_pi != null and _f_pi.visible and _pi_sous(p) >= 0:
		menu.add_item("Realign PI Line Parallel to Own Ship", CTX_PI_ALIGNER)
		menu.add_item("Truncate PI Line at Cursor", CTX_PI_TRONQUER)
		menu.set_meta("pi", _pi_sous(p))
	if _f_cl != null and _f_cl.visible and e._zone != null:
		menu.add_item("Add Clearing Bearing Line Here", CTX_CL_RELEVEMENT)
		menu.add_item("Add Clearing Range Line Here", CTX_CL_DISTANCE)
		if cl_choisie >= 0:
			menu.add_item("Move Selected Clearing Line Here", CTX_CL_DEPLACER)
		var k := _cl_sous(p, false)
		menu.set_meta("cl", k)
		if k >= 0:
			menu.add_item("Set Clearing Line Start/End Pt Here", CTX_CL_BOUT)
			menu.add_item("Delete Clearing Line", CTX_CL_SUPPRIMER)


func choisir_contexte(id: int, p: Vector2) -> void:
	var menu: PopupMenu = e._contexte
	match id:
		CTX_PI_ALIGNER:
			choisie = int(menu.get_meta("pi", -1))
			_realigner([choisie])
		CTX_PI_TRONQUER:
			choisie = int(menu.get_meta("pi", -1))
			_tronquer_au_point(choisie, p)
		CTX_CL_RELEVEMENT, CTX_CL_DISTANCE:
			_ajouter_cl(p, id == CTX_CL_DISTANCE)
		CTX_CL_DEPLACER:
			var ll: PackedFloat64Array = e._routes._lat_lon(p)
			var l: Dictionary = edition["lignes"][cl_choisie]
			l["lat"] = ll[0]
			l["lon"] = ll[1]
			_cl_modifie()
		CTX_CL_BOUT:
			_bout_au_point(int(menu.get_meta("cl", -1)), p)
		CTX_CL_SUPPRIMER:
			_supprimer_cl(int(menu.get_meta("cl", -1)))


## Ligne de parallel index du jeu choisi sous le point `p` (-1 : aucune).
func _pi_sous(p: Vector2) -> int:
	var vue: Transform2D = e.vue_ecran()
	var lignes: Array = jeux.get(jeu, [])
	for k in lignes.size():
		var g := geometrie_pi(lignes[k])
		if g.is_empty() or not bool(lignes[k]["on"]):
			continue
		var bouts := _bouts_pi(lignes[k], g)
		if _pres_segment(p, vue * Repere.point_carte(bouts[0].x, bouts[0].y), vue * Repere.point_carte(bouts[1].x, bouts[1].y)):
			return k
	return -1


## Clearing Line du jeu édité sous `p` : origine seule (`origine`, mode Delete, UG 5-15) ou tout le trait.
func _cl_sous(p: Vector2, origine: bool) -> int:
	var vue: Transform2D = e.vue_ecran()
	var lignes: Array = edition["lignes"]
	for k in lignes.size():
		var o := _origine(lignes[k])
		if p.distance_to(vue * Repere.point_carte(o.x, o.y)) < PRISE:
			return k
		if origine:
			continue
		var pts := polyligne(lignes[k])
		for j in pts.size() - 1:
			if _pres_segment(p, vue * Repere.point_carte(pts[j].x, pts[j].y), vue * Repere.point_carte(pts[j + 1].x,
					pts[j + 1].y)):
				return k
	return -1


func _tronquer_au_point(k: int, p: Vector2) -> void:
	var lignes: Array = jeux[jeu]
	if k < 0 or k >= lignes.size():
		return
	var g := geometrie_pi(lignes[k])
	if g.is_empty():
		return
	var plan := Repere.plan_depuis_carte(e.vue_ecran().affine_inverse() * p)
	var s := (plan - (g[0] as Vector2)).dot(g[1])
	lignes[k]["avant" if s >= 0.0 else "arriere"] = absf(s)
	_pi_modifie()


func _bout_au_point(k: int, p: Vector2) -> void:
	var lignes: Array = edition["lignes"]
	if k < 0 or k >= lignes.size():
		return
	var l: Dictionary = lignes[k]
	var plan := Repere.plan_depuis_carte(e.vue_ecran().affine_inverse() * p)
	var v := plan - _origine(l)
	if bool(l["distance"]):
		var gamma := Geo.convergence(float(l["lat"]), float(l["lon"]), e._zone.centre_lat, e._zone.centre_lon)
		var az := fposmod(v.angle() + gamma, TAU)
		# Extrémité la plus proche de l'arc ramenée à l'azimut du point.
		if absf(wrapf(az - float(l["debut"]), -PI, PI)) <= absf(wrapf(az - float(l["fin"]), -PI, PI)):
			l["debut"] = az
		else:
			l["fin"] = az
	else:
		var gamma := Geo.convergence(float(l["lat"]), float(l["lon"]), e._zone.centre_lat, e._zone.centre_lon)
		var s := -v.dot(Vector2(cos(float(l["releve"]) - gamma), sin(float(l["releve"]) - gamma)))
		if absf(s - float(l["debut"])) <= absf(s - float(l["fin"])):
			l["debut"] = maxf(s, 0.0)
		else:
			l["fin"] = maxf(s, 0.0)
	_cl_modifie()


# --- Parallel Index Lines : actions --------------------------------------------------------------------------------------

func _cap_vrai() -> float:
	var m = e._mesure
	return m.cap_vrai if m != null and is_finite(m.cap_vrai) else NAN


## Add Line (UG 5-4) : axe par O, au cap du moment (Nord sans cap).
func _ajouter_pi(distance: float, releve: float, tribord: bool) -> void:
	var lignes: Array = jeux[jeu]
	if lignes.size() >= LIGNES_MAX:
		return
	var cap := _cap_vrai()
	lignes.append({"on": true, "distance": distance, "releve": fposmod(releve if is_finite(releve) else (cap if
			is_finite(cap) else 0.0), TAU), "tribord": tribord, "style": 0, "avant": -1.0, "arriere": -1.0})
	choisie = lignes.size() - 1
	_pi_modifie()
	if not e.essai.is_empty():
		_mesurer_pi(lignes[choisie])


## Essais : distance de O à la ligne dessinée, mesurée sur ses extrémités dessinées (écran ramené au plan).
func _mesurer_pi(l: Dictionary) -> void:
	var g := geometrie_pi(l)
	if g.is_empty():
		return
	var vue: Transform2D = e.vue_ecran()
	var bouts := _bouts_pi(l, g)
	var a := Repere.plan_depuis_carte(vue.affine_inverse() * (vue * Repere.point_carte(bouts[0].x, bouts[0].y)))
	var b := Repere.plan_depuis_carte(vue.affine_inverse() * (vue * Repere.point_carte(bouts[1].x, bouts[1].y)))
	var mesure := CalculsEcdis.distance_a_ligne(_o(), a, (b - a).normalized())
	print("PHILEAS ECDIS essai : parallel index %.2f NM au %05.1f° %s : distance mesurée %.2f m (réglée %.2f m)" % [
			float(l["distance"]) / MILLE, rad_to_deg(float(l["releve"])), "tribord" if bool(l["tribord"]) else "bâbord",
			mesure, float(l["distance"])])


## Realign (UG 5-4, 5-5) : relèvement des lignes `indices` au cap du moment ; refusé sans cap valide.
func _realigner(indices: Array) -> void:
	var cap := _cap_vrai()
	if not is_finite(cap):
		return
	var lignes: Array = jeux[jeu]
	for k: int in indices:
		if k >= 0 and k < lignes.size():
			lignes[k]["releve"] = cap
	_pi_modifie()


func _pi_modifie() -> void:
	_garder_pi()
	_remplir_pi()
	e._dessus.queue_redraw()


# --- Clearing Lines : actions --------------------------------------------------------------------------------------------

func _ajouter_cl(p: Vector2, distance: bool) -> void:
	var ll: PackedFloat64Array = e._routes._lat_lon(p)
	var l := {"lat": ll[0], "lon": ll[1], "distance": distance, "releve": deg_to_rad(RELEVEMENT_DEFAUT),
			"rayon": RAYON_DEFAUT, "debut": DEBUT_DEFAUT, "fin": FIN_DEFAUT, "nmt": true, "label": ""}
	if distance:
		# Demi-cercle tourné vers le navire (ESTIME ; la notice : « a half circle radius of 1 nautical mile »).
		var az := PI
		var o: Vector2 = _origine(l)
		if e._pose != null:
			var gamma := Geo.convergence(ll[0], ll[1], e._zone.centre_lat, e._zone.centre_lon)
			az = (Vector2(e._pose.n, e._pose.e) - o).angle() + gamma
		l["debut"] = fposmod(az - PI / 2.0, TAU)
		l["fin"] = fposmod(az + PI / 2.0, TAU)
	(edition["lignes"] as Array).append(l)
	cl_choisie = (edition["lignes"] as Array).size() - 1
	_cl_modifie()


func _supprimer_cl(k: int) -> void:
	var lignes: Array = edition["lignes"]
	if k < 0 or k >= lignes.size():
		return
	lignes.remove_at(k)
	cl_choisie = mini(cl_choisie, lignes.size() - 1)
	_cl_modifie()


func _cl_modifie() -> void:
	edition["modifie"] = true
	_remplir_cl()
	e._dessus.queue_redraw()


func _nom_par_defaut() -> String:
	var utc := float(e._instrument("heure").get("utc", NAN))
	var t := Time.get_datetime_dict_from_unix_time(int(utc)) if is_finite(utc) else Time.get_datetime_dict_from_system(true)
	return "%02d %s %04d %02d:%02d:%02d UTC" % [t["day"], e.MOIS[int(t["month"]) - 1], t["year"], t["hour"], t["minute"],
			t["second"]]


# --- Fenêtres ------------------------------------------------------------------------------------------------------------

func construire() -> void:
	charger()
	var f: Array = e._creer_fenetre("Parallel Index Lines", Vector2.ZERO)
	_f_pi = f[0]
	_ui["pi_corps"] = f[2]
	f = e._creer_fenetre("Clearing Lines", Vector2.ZERO)
	_f_cl = f[0]
	_ui["cl_corps"] = f[2]
	_dialogue = ConfirmationDialog.new()
	_dialogue.theme = e._theme_popups
	var colonne := VBoxContainer.new()
	_dialogue.add_child(colonne)
	_dialogue_texte = LineEdit.new()
	_dialogue_texte.custom_minimum_size = Vector2(260.0, 0.0)
	colonne.add_child(_dialogue_texte)
	_dialogue_liste = ItemList.new()
	_dialogue_liste.custom_minimum_size = Vector2(260.0, 140.0)
	colonne.add_child(_dialogue_liste)
	_dialogue.confirmed.connect(func() -> void:
		var valeur := _dialogue_texte.text.strip_edges() if _dialogue_texte.visible else ""
		if _dialogue_liste.visible:
			var s := _dialogue_liste.get_selected_items()
			valeur = _dialogue_liste.get_item_text(s[0]) if not s.is_empty() else ""
		if not valeur.is_empty() and _dialogue_ok.is_valid():
			_dialogue_ok.call(valeur))
	e.add_child(_dialogue)


## « Action Required » : nom saisi (date et heure par défaut, UG 5-3) ou choisi dans une liste (UG 5-17).
func _demander_nom(titre: String, defaut: String, ok: Callable, liste := PackedStringArray()) -> void:
	_dialogue.title = "Action Required"
	_dialogue.dialog_text = titre
	_dialogue_texte.visible = liste.is_empty()
	_dialogue_texte.text = defaut
	_dialogue_liste.visible = not liste.is_empty()
	_dialogue_liste.clear()
	for nom in liste:
		_dialogue_liste.add_item(nom)
	_dialogue_ok = ok
	_dialogue.popup_centered()


func ouvrir(fonction: String) -> bool:
	match fonction:
		"pi":
			_f_pi.visible = true
			_remplir_pi()
		"degagement":
			_f_cl.visible = true
			_remplir_cl()
		_:
			return false
	e._dessus.queue_redraw()
	return true


func fenetre(fonction: String) -> Control:
	return {"pi": _f_pi, "degagement": _f_cl}.get(fonction)


func _vider(corps: Control) -> void:
	for enfant in corps.get_children():
		corps.remove_child(enfant)
		enfant.queue_free()


func _remplir_pi() -> void:
	if _f_pi == null or not _f_pi.visible:
		return
	var r = e._routes
	var corps: VBoxContainer = _ui["pi_corps"]
	var onglet := 0
	if _ui.has("pi_onglets") and is_instance_valid(_ui["pi_onglets"]):
		onglet = (_ui["pi_onglets"] as TabContainer).current_tab
	_vider(corps)
	var onglets: TabContainer = r._onglets(corps)
	_ui["pi_onglets"] = onglets
	# Edit (UG 5-3 à 5-8).
	var ed := VBoxContainer.new()
	ed.name = "Edit"
	onglets.add_child(ed)
	r._etiquette(ed, "Selected Set")
	var choix_jeu := OptionButton.new()
	choix_jeu.focus_mode = Control.FOCUS_NONE
	choix_jeu.get_popup().theme = e._theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
	var noms := jeux.keys()
	for nom: String in noms:
		choix_jeu.add_item(nom)
	choix_jeu.select(noms.find(jeu))
	choix_jeu.item_selected.connect(func(i: int) -> void:
		jeu = noms[i]
		choisie = -1
		_pi_modifie())
	ed.add_child(choix_jeu)
	var grille := GridContainer.new()
	grille.columns = 2
	ed.add_child(grille)
	r._bouton(grille, "Add Set", func() -> void:
		_demander_nom("Enter a name for the new set of parallel index lines.", _nom_par_defaut(), func(nom: String) -> void:
			if not jeux.has(nom):
				jeux[nom] = []
			jeu = nom
			_pi_modifie()))
	var b_supprimer: Button = r._bouton(grille, "Delete Set", func() -> void:
		r._demander("Delete set %s?" % jeu, func() -> void:
			jeux.erase(jeu)
			montres.erase(jeu)
			jeu = DEFAUT
			e._enregistrer()
			_pi_modifie(), Callable(), "OK"))
	r._bouton(grille, "Copy Set", func() -> void:
		_demander_nom("Enter a name for the copied set of parallel index lines.", _nom_par_defaut(), func(nom: String) -> void:
			if jeux.has(nom):
				return                                # nom déjà pris : refusé, comme Rename Set
			jeux[nom] = (jeux[jeu] as Array).duplicate(true)
			jeu = nom
			_pi_modifie()))
	var b_renommer: Button = r._bouton(grille, "Rename Set", func() -> void:
		_demander_nom("Enter a new name for the set.", _nom_par_defaut(), func(nom: String) -> void:
			if jeux.has(nom):
				return
			jeux[nom] = jeux[jeu]
			jeux.erase(jeu)
			if montres.has(jeu):
				montres.erase(jeu)
				montres[nom] = true
			jeu = nom
			_pi_modifie()))
	b_supprimer.disabled = jeu == DEFAUT
	b_renommer.disabled = jeu == DEFAUT
	var b_ligne: Button = r._bouton(grille, "Add Line", func() -> void: _ajouter_pi(0.0, NAN, true))
	b_ligne.disabled = (jeux[jeu] as Array).size() >= LIGNES_MAX
	r._bouton(grille, "Realign Set", func() -> void:
		if is_finite(_cap_vrai()):
			r._demander("Realign all lines of the set to own ship's heading?", func() -> void:
				_realigner(range((jeux[jeu] as Array).size()))))
	var rangee: HBoxContainer = r._rangee(ed)
	var style_jeu := _choix_style(rangee, 0)
	r._bouton(rangee, "Apply for Set", func() -> void:
		for l: Dictionary in jeux[jeu]:
			l["style"] = style_jeu.selected
		_pi_modifie())
	rangee.move_child(rangee.get_child(1), 0)
	r._etiquette(ed, "Line Data (True Bearings)")
	var lignes: Array = jeux[jeu]
	for k in lignes.size():
		_ligne_pi(ed, lignes, k)
	rangee = r._rangee(ed)
	var b_effacer: Button = r._bouton(rangee, "Delete Line", func() -> void:
		lignes.remove_at(choisie)
		choisie = -1
		_pi_modifie())
	var b_aligner: Button = r._bouton(rangee, "Realign Line", func() -> void: _realigner([choisie]))
	b_effacer.disabled = choisie < 0 or choisie >= lignes.size()
	b_aligner.disabled = b_effacer.disabled
	if choisie >= 0 and choisie < lignes.size():
		var l: Dictionary = lignes[choisie]
		for cle: String in ["avant", "arriere"]:
			rangee = r._rangee(ed)
			var c := CheckBox.new()
			c.text = "Truncate Front" if cle == "avant" else "Truncate Back"
			c.focus_mode = Control.FOCUS_NONE
			c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			c.button_pressed = float(l[cle]) >= 0.0
			var s: ChampBoule = r._nombre(rangee, 0.0, DISTANCE_MAX, 0.01, func(v: float) -> void:
				if float(l[cle]) >= 0.0:
					l[cle] = v * MILLE
					_garder_pi()
					e._dessus.queue_redraw())
			s.suffix = "NM"
			s.set_value_no_signal(float(l[cle]) / MILLE if float(l[cle]) >= 0.0 else TRONQUE_DEFAUT / MILLE)
			c.toggled.connect(func(oui: bool) -> void:
				l[cle] = s.value * MILLE if oui else -1.0
				_pi_modifie())
			rangee.add_child(c)
			rangee.move_child(c, 0)
	# Display (UG 5-9).
	var af := VBoxContainer.new()
	af.name = "Display"
	onglets.add_child(af)
	for nom: String in jeux:
		var c := CheckBox.new()
		c.text = nom
		c.focus_mode = Control.FOCUS_NONE
		c.button_pressed = montres.has(nom)
		c.toggled.connect(func(oui: bool) -> void:
			if oui:
				montres[nom] = true
			else:
				montres.erase(nom)
			e._enregistrer()
			e._dessus.queue_redraw())
		af.add_child(c)
	r._bouton(af, "Turn Off All", func() -> void:
		montres.clear()
		e._enregistrer()
		_pi_modifie())
	onglets.current_tab = onglet
	_f_pi.reset_size()


func _choix_style(parent: Control, choisi: int) -> OptionButton:
	var o := OptionButton.new()
	o.focus_mode = Control.FOCUS_NONE
	o.get_popup().theme = e._theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
	for s: String in STYLES:
		o.add_item(s)
	o.select(choisi)
	parent.add_child(o)
	return o


## Ligne de Line Data (figure UG 5-4) : case, numéro, distance, style ; relèvement, réciproque, côté.
func _ligne_pi(parent: Control, lignes: Array, k: int) -> void:
	var r = e._routes
	var l: Dictionary = lignes[k]
	var h: HBoxContainer = r._rangee(parent)
	var c := CheckBox.new()
	c.focus_mode = Control.FOCUS_NONE
	c.button_pressed = bool(l["on"])
	c.toggled.connect(func(oui: bool) -> void:
		l["on"] = oui
		_garder_pi()
		e._dessus.queue_redraw())
	h.add_child(c)
	var n: Button = e._bouton_menu(str(k + 1))
	n.toggle_mode = true
	n.button_pressed = k == choisie
	n.custom_minimum_size = Vector2(26.0, 0.0)
	n.pressed.connect(func() -> void:
		choisie = k
		_pi_modifie())
	h.add_child(n)
	var d: ChampBoule = r._nombre(h, 0.0, DISTANCE_MAX, 0.01, func(v: float) -> void:
		l["distance"] = v * MILLE
		_garder_pi()
		e._dessus.queue_redraw())
	d.suffix = "NM"
	d.set_value_no_signal(float(l["distance"]) / MILLE)
	var st := _choix_style(h, int(l["style"]))
	st.item_selected.connect(func(i: int) -> void:
		l["style"] = i
		choisie = k
		_pi_modifie())
	h = r._rangee(parent)
	h.add_child(Control.new())
	(h.get_child(0) as Control).custom_minimum_size = Vector2(56.0, 0.0)
	var reciproque: Label = e._champ(64.0)
	var brg: ChampBoule = r._nombre(h, 0.0, 359.9, 0.1, func(v: float) -> void:
		l["releve"] = deg_to_rad(v)
		reciproque.text = "(%05.1f°)" % fposmod(v + 180.0, 360.0)
		_garder_pi()
		e._dessus.queue_redraw())
	brg.suffix = "°"
	brg.set_value_no_signal(snappedf(rad_to_deg(float(l["releve"])), 0.1))
	reciproque.text = "(%05.1f°)" % fposmod(rad_to_deg(float(l["releve"])) + 180.0, 360.0)
	h.add_child(reciproque)
	var cote: Button = e._bouton_menu("⇆")
	cote.tooltip_text = "Toggle Side of Ship"
	cote.pressed.connect(func() -> void:
		l["tribord"] = not bool(l["tribord"])
		choisie = k
		_pi_modifie())
	h.add_child(cote)


func _remplir_cl() -> void:
	if _f_cl == null or not _f_cl.visible:
		return
	var r = e._routes
	var corps: VBoxContainer = _ui["cl_corps"]
	var onglet := 0
	if _ui.has("cl_onglets") and is_instance_valid(_ui["cl_onglets"]):
		onglet = (_ui["cl_onglets"] as TabContainer).current_tab
	_vider(corps)
	var onglets: TabContainer = r._onglets(corps)
	_ui["cl_onglets"] = onglets
	# Editor (UG 5-12 à 5-17).
	var ed := VBoxContainer.new()
	ed.name = "Editor"
	onglets.add_child(ed)
	r._etiquette(ed, "Clearing Lines")
	var nom: Label = r._champ(ed, 240.0)
	nom.text = str(edition["nom"]) + ("*" if bool(edition["modifie"]) and not str(edition["nom"]).is_empty() else "")
	var grille := GridContainer.new()
	grille.columns = 2
	ed.add_child(grille)
	var b_garder: Button = r._bouton(grille, "Save", func() -> void: _enregistrer_cl(str(edition["nom"])))
	b_garder.disabled = str(edition["nom"]).is_empty()
	r._bouton(grille, "Open", func() -> void:
		_demander_nom("Open\nPlease select an object to edit.", "", func(n: String) -> void:
			edition = {"nom": n, "description": str(cl_jeux[n]["description"]),
					"lignes": (cl_jeux[n]["lignes"] as Array).duplicate(true), "modifie": false}
			cl_choisie = -1
			_remplir_cl()
			e._dessus.queue_redraw(), PackedStringArray(cl_jeux.keys())))
	r._bouton(grille, "Save As", func() -> void:
		_demander_nom("Enter a name for the clearing line set.", _nom_par_defaut(), _enregistrer_cl))
	r._bouton(grille, "Delete", func() -> void:
		_demander_nom("Delete\nPlease select an object to delete.", "", func(n: String) -> void:
			r._demander("Delete clearing line set %s?" % n, func() -> void:
				cl_jeux.erase(n)
				surveilles.erase(n)
				_garder_cl()
				_apres_surveillance(), Callable(), "OK"), PackedStringArray(cl_jeux.keys())))
	r._bouton(grille, "Clear / New", func() -> void:
		var vider := func() -> void:
			edition = {"nom": "", "description": "", "lignes": [], "modifie": false}
			cl_choisie = -1
			_remplir_cl()
			e._dessus.queue_redraw()
		if bool(edition["modifie"]) and not (edition["lignes"] as Array).is_empty():
			r._demander("Save changes to clearing line set %s?" % str(edition["nom"]), func() -> void:
				if str(edition["nom"]).is_empty():
					_demander_nom("Enter a name for the clearing line set.", _nom_par_defaut(), func(n: String) -> void:
						_enregistrer_cl(n)
						vider.call())
				else:
					_enregistrer_cl(str(edition["nom"]))
					vider.call(), vider, "Save")
		else:
			vider.call())
	r._etiquette(ed, "Description")
	var desc := LineEdit.new()
	desc.text = str(edition["description"])
	desc.custom_minimum_size = Vector2(240.0, 0.0)
	desc.text_changed.connect(func(t: String) -> void:
		edition["description"] = t
		edition["modifie"] = true)
	ed.add_child(desc)
	r._etiquette(ed, "Cursor Options")
	var options: HBoxContainer = r._rangee(ed)
	for o: Array in [["Add Bearing", "relevement"], ["Add Range", "distance"], ["Delete", "supprimer"]]:
		var b: Button = e._bouton_menu(o[0])
		b.toggle_mode = true
		b.button_pressed = mode == o[1]
		var m: String = o[1]
		b.pressed.connect(func() -> void:
			mode = "" if mode == m else m
			_remplir_cl())
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		options.add_child(b)
	var lignes: Array = edition["lignes"]
	var liste: HBoxContainer = r._rangee(ed)
	for k in lignes.size():
		var b: Button = e._bouton_menu(str(k + 1))
		b.toggle_mode = true
		b.button_pressed = k == cl_choisie
		b.pressed.connect(func() -> void:
			cl_choisie = k
			_remplir_cl()
			e._dessus.queue_redraw())
		liste.add_child(b)
	if cl_choisie >= 0 and cl_choisie < lignes.size():
		_donnees_cl(ed, lignes[cl_choisie])
	# Monitor (UG 5-18).
	var mo := VBoxContainer.new()
	mo.name = "Monitor"
	onglets.add_child(mo)
	r._etiquette(mo, "Monitored Sets")
	for n: String in cl_jeux:
		var c := CheckBox.new()
		c.text = n
		c.focus_mode = Control.FOCUS_NONE
		c.button_pressed = surveilles.has(n)
		c.toggled.connect(func(oui: bool) -> void: _surveiller(n, oui))
		mo.add_child(c)
	var rangee: HBoxContainer = r._rangee(mo)
	r._bouton(rangee, "Select All", func() -> void:
		for n: String in cl_jeux:
			surveilles[n] = true
		_apres_surveillance())
	r._bouton(rangee, "Select None", func() -> void:
		surveilles.clear()
		_apres_surveillance())
	onglets.current_tab = onglet
	_f_cl.reset_size()


## Données de la Clearing Line choisie : origine (lat, lon, Ownship), Brg ou Rad, NMT ou NLT, Label (UG 5-13 à 5-15).
func _donnees_cl(parent: Control, l: Dictionary) -> void:
	var r = e._routes
	var h: HBoxContainer = r._rangee(parent)
	r._etiquette(h, "Origin")
	for k in 2:
		var champ := LineEdit.new()
		champ.custom_minimum_size = Vector2(112.0, 0.0)
		champ.text = e._latitude(float(l["lat"])) if k == 0 else e._longitude(float(l["lon"]))
		var longitude := k == 1
		champ.text_submitted.connect(func(t: String) -> void:
			var v := Route.lire_angle(t, longitude)
			if is_finite(v):
				l["lon" if longitude else "lat"] = v
				_cl_modifie())
		h.add_child(champ)
	r._bouton(h, "Ownship", func() -> void:
		var m = e._mesure
		if m != null and is_finite(m.lat):
			l["lat"] = m.lat
			l["lon"] = m.lon
			_cl_modifie())
	h = r._rangee(parent)
	var distance := bool(l["distance"])
	r._etiquette(h, "Rad" if distance else "Brg")
	var s: ChampBoule = r._nombre(h, 0.01 if distance else 0.0, DISTANCE_MAX if distance else 359.9, 0.01 if distance else 0.1,
			func(v: float) -> void:
				if distance:
					l["rayon"] = v * MILLE
				else:
					l["releve"] = deg_to_rad(v)
				edition["modifie"] = true
				e._dessus.queue_redraw())
	s.suffix = "NM" if distance else "°"
	s.set_value_no_signal(float(l["rayon"]) / MILLE if distance else snappedf(rad_to_deg(float(l["releve"])), 0.1))
	var groupe := ButtonGroup.new()
	for k in 2:
		var c := CheckBox.new()
		c.text = "NMT" if k == 0 else "NLT"
		c.button_group = groupe
		c.focus_mode = Control.FOCUS_NONE
		c.button_pressed = bool(l["nmt"]) == (k == 0)
		var nmt := k == 0
		c.pressed.connect(func() -> void:
			l["nmt"] = nmt
			_cl_modifie())
		h.add_child(c)
	h = r._rangee(parent)
	r._etiquette(h, "Label")
	var label := LineEdit.new()
	label.text = str(l["label"])
	label.custom_minimum_size = Vector2(180.0, 0.0)
	label.text_changed.connect(func(t: String) -> void:
		l["label"] = t
		edition["modifie"] = true
		e._dessus.queue_redraw())
	h.add_child(label)


## Save / Save As (UG 5-17) : jeu enregistré ; s'il est surveillé, la surveillance prend les lignes enregistrées.
func _enregistrer_cl(nom: String) -> void:
	if nom.is_empty():
		return
	edition["nom"] = nom
	edition["modifie"] = false
	cl_jeux[nom] = {"description": str(edition["description"]), "lignes": (edition["lignes"] as Array).duplicate(true)}
	_garder_cl()
	_remplir_cl()
	e._dessus.queue_redraw()


func _surveiller(nom: String, oui: bool) -> void:
	if oui:
		surveilles[nom] = true
	else:
		surveilles.erase(nom)
	_apres_surveillance()


## Surveillance changée : Chart Dangers cherche aussitôt (comme au changement de ses réglages).
func _apres_surveillance() -> void:
	e._enregistrer()
	if is_finite(float(e._heure_etat)):
		e._veille.chercher(e._heure_etat, e._veille.index())
	_remplir_cl()
	e._dessus.queue_redraw()


# --- Essais ----------------------------------------------------------------------------------------------------------

## --ecdis-essai : pi=<NM>:<relèvement vrai, degrés, ou « cap »>:<s|p> (ligne ajoutée au <Default Set>, distance
## mesurée écrite ; fenêtre par menu_fonction=pi) ; degagement=<lat>:<lon>:<relèvement degrés>:<nmt|nlt> (ligne de
## relèvement d'un jeu « Essai » enregistré et surveillé) ; vrai si la clé est d'ici.
func essai(cle: String, valeur: String) -> bool:
	match cle:
		"pi":
			var p := valeur.split(":")
			if _essai_pi.is_empty():
				jeux[DEFAUT] = []
			_essai_pi.append([p[0].to_float() * MILLE, NAN if p[1] == "cap" else deg_to_rad(p[1].to_float()),
					p.size() < 3 or p[2] != "p"])
			jeu = DEFAUT
			montres[DEFAUT] = true
		"degagement":
			var p := valeur.split(":")
			var l := {"lat": p[0].to_float(), "lon": p[1].to_float(), "distance": false,
					"releve": deg_to_rad(p[2].to_float()), "rayon": RAYON_DEFAUT, "debut": DEBUT_DEFAUT, "fin": FIN_DEFAUT,
					"nmt": p.size() < 4 or p[3] != "nlt", "label": "essai"}
			cl_jeux["Essai"] = {"description": "", "lignes": [l]}
			surveilles["Essai"] = true
			edition = {"nom": "Essai", "description": "", "lignes": [l.duplicate()], "modifie": false}
		_:
			return false
	return true
