# ETDEL © 2026 — essai de cohérence géométrique des navires 3D générés (outil d'essai, non publié)
#
# Depuis le dépôt Pytheas (Python du dépôt pour décrire les navires, comme la vitrine) :
#   godot --headless --path ..\Phileas --script res://tests/coherence_navires3d.gd [-- --navire <nom>]
# Navires : ceux dont le modèle est généré (GENERES), ou `--navire` ; décrits comme le serveur les publie, construits au
# dehors et au dedans (option « interieur »), niveau standard, registre des pièces (navires3d/atelier.gd). Vérifie :
#   1. aucune pièce isolée : chaque pièce reliée à la coque de proche en proche (boîtes à TOLERANCE), à chaque niveau
#      de détail (une pièce ne tient pas par un apparaux qui disparaît au loin) ;
#   2. supports portés : pied des barres et cylindres verticaux, deux bouts des consoles et des bras des feux, sur une
#      autre pièce (triangles ou axe) ou dans la coque, à TOLERANCE + demi-section ;
#   3. montants de la timonerie et des ailerons : pied sur l'appui de l'allège, tête au linteau ;
#   4. lanternes d'une pièce, posées sur leur support ;
#   5. yeux : timonerie 1,2 m derrière sa façade, ailerons et plages à HAUTEUR_YEUX au-dessus du plancher ou du pont
#      sous eux, points au bordé RETRAIT_BORDE en dedans du livet.
# Une ligne par défaut, un bilan par navire ; code de sortie 1 au moindre défaut.
extends SceneTree

const Protocole := preload("res://reseau/protocole.gd")
const Atelier := preload("res://navires3d/atelier.gd")
const Coque := preload("res://navires3d/coque.gd")
const ModeleNavire3D := preload("res://navires3d/modele_navire_3d.gd")
const PostesVue := preload("res://socle/postes_vue.gd")

const GENERES: Array[String] = ["kvlcc2", "ferry_hiroshima", "ferry_eflexer", "peche_chalutier"]
const SCRIPT_NAVIRES := "from pytheas.banc_essais.fiches import imprimer_navires_vues; imprimer_navires_vues()"
const TOLERANCE := 0.05          # m : contact entre deux pièces
const TOLERANCE_YEUX := 0.06     # m : cotes des yeux de navire.toml, arrondies au décimètre près

var _defauts := 0
var _verifications := 0


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--navire")
	var noms: Array[String] = GENERES.duplicate()
	if i >= 0 and i + 1 < args.size():
		noms = [args[i + 1]]
	var navires := _descriptions()
	if navires.is_empty():
		quit(2)
		return
	for nom in noms:
		if not navires.has(nom):
			_defaut(nom, "navire absent des descriptions")
			continue
		var d: Protocole.DescriptionNavire = navires[nom][0]
		for interieur: bool in [false, true]:
			var modele := Navire3D.construire(d, Navire3D.RENDU_STANDARD, navires[nom][1],
					{"registre": true, "interieur": interieur})
			var avant := _defauts
			var nombre := _verifications
			var etiquette := "%s %s" % [nom, "dedans" if interieur else "dehors"]
			_isolees(etiquette, modele)
			_supports(etiquette, modele)
			_montants(etiquette, modele)
			_lanternes(etiquette, modele, interieur)
			if not interieur:
				_yeux(etiquette, modele)
			print("%s : %d pièces, %d vérifications, %d défauts" % [etiquette, modele.pieces.size(),
					_verifications - nombre, _defauts - avant])
			modele.free()
	print("coherence_navires3d : %d vérifications, %d défauts" % [_verifications, _defauts])
	quit(1 if _defauts > 0 else 0)


## {nom: [description, apparence]} des navires à fiche, tels que le serveur les publierait.
func _descriptions() -> Dictionary:
	# Chantier : dépôt Pytheas donné par PYTHEAS_MODELES_TIERS (première racine), sinon à côté de Phileas.
	var racine := OS.get_environment("PYTHEAS_MODELES_TIERS").get_slice(";", 0)
	if racine.is_empty():
		racine = ProjectSettings.globalize_path("res://").path_join("../Pytheas").simplify_path()
	var python := racine.path_join(".venv/Scripts/python.exe")
	if not FileAccess.file_exists(python):
		python = "python"
	OS.set_environment("PYTHONPATH", racine)
	var sortie := []
	var code := OS.execute(python, ["-c", SCRIPT_NAVIRES], sortie, true)
	var texte := "\n".join(sortie)
	var debut := texte.find("NAVIRES_JSON:")
	if code != 0 or debut < 0:
		printerr("coherence_navires3d : descriptions illisibles (%d)\n%s" % [code, texte])
		return {}
	var message: Dictionary = JSON.parse_string(texte.substr(debut + "NAVIRES_JSON:".length()).split("\n")[0])
	var apparences := {}
	for n: Dictionary in message["navires"]:
		apparences[n["nom"]] = n.get("apparence", {})
		n.erase("apparence")
	var lecteur := Protocole.Lecteur.new()
	var lus := Protocole.lire_navires(message, lecteur)
	if not lecteur.valide():
		printerr("coherence_navires3d : " + lecteur.erreur)
		return {}
	var r := {}
	for d in lus.liste:
		r[d.nom] = [d, apparences[d.nom]]
	return r


func _defaut(ou: String, texte: String) -> void:
	_defauts += 1
	print("DÉFAUT %s : %s" % [ou, texte])


func _verifier(condition: bool, ou: String, texte: String) -> void:
	_verifications += 1
	if not condition:
		_defaut(ou, texte)


static func _nom(piece: Dictionary) -> String:
	var bas: Vector3 = piece["min"]
	var haut: Vector3 = piece["max"]
	return "%s (x %.2f…%.2f, y %.2f…%.2f, z %.2f…%.2f)" % [piece["nom"], bas.x, haut.x, bas.y, haut.y, bas.z, haut.z]


# --- 1. Pièces isolées ------------------------------------------------------------------------------------------

## Point dans la coque (repère navire), à `marge` près.
static func _dans_coque(k: Coque, q: Vector3, marge: float) -> bool:
	if q.x < k.x_ar - marge or q.x > k.x_av + marge or q.z < -k.T - marge:
		return false
	var x := clampf(q.x, k.x_ar, k.x_av)
	var pont := k.hauteur_pont(x)
	if q.z > pont + marge:
		return false
	return absf(q.y) <= k.demi_largeur(x, minf(q.z, pont)) + marge


static func _touche_coque(k: Coque, piece: Dictionary, pont_max: float) -> bool:
	if (piece["min"] as Vector3).z > pont_max + TOLERANCE:
		return false
	for q: Vector3 in piece["sommets"]:
		if _dans_coque(k, q, TOLERANCE):
			return true
	return false


static func _racine(parents: PackedInt32Array, i: int) -> int:
	while parents[i] != i:
		parents[i] = parents[parents[i]]
		i = parents[i]
	return i


func _isolees(ou: String, modele: ModeleNavire3D) -> void:
	var k := modele.coque
	var pont_max := -INF
	for j in 201:
		pont_max = maxf(pont_max, k.hauteur_pont(lerpf(k.x_ar, k.x_av, j / 200.0)))
	var pieces := modele.pieces
	var sur_coque := PackedByteArray()
	sur_coque.resize(pieces.size())
	for i in pieces.size():
		sur_coque[i] = 1 if pieces[i]["nom"] != "coque" and _touche_coque(k, pieces[i], pont_max) else 0
	for niveau: int in [Atelier.DETAIL_TOUJOURS, Atelier.DETAIL_MOYEN, Atelier.DETAIL_FIN]:
		var liste: Array[int] = []
		for i in pieces.size():
			if pieces[i]["nom"] != "coque" and int(pieces[i]["detail"]) <= niveau:
				liste.append(i)
		liste.sort_custom(func(a: int, b: int) -> bool: return (pieces[a]["min"] as Vector3).x < (pieces[b]["min"] as Vector3).x)
		var parents := PackedInt32Array()
		parents.resize(pieces.size())
		for i in pieces.size():
			parents[i] = i
		# Balayage sur x : boîtes qui se touchent à TOLERANCE près, réunies.
		for a in liste.size():
			var pa: Dictionary = pieces[liste[a]]
			var amin: Vector3 = pa["min"]
			var amax: Vector3 = pa["max"]
			for b in range(a + 1, liste.size()):
				var pb: Dictionary = pieces[liste[b]]
				var bmin: Vector3 = pb["min"]
				if bmin.x > amax.x + TOLERANCE:
					break
				var bmax: Vector3 = pb["max"]
				if bmin.y <= amax.y + TOLERANCE and bmax.y >= amin.y - TOLERANCE and bmin.z <= amax.z + TOLERANCE \
						and bmax.z >= amin.z - TOLERANCE:
					parents[_racine(parents, liste[a])] = _racine(parents, liste[b])
		var tenus := {}
		for i in liste:
			if sur_coque[i] == 1:
				tenus[_racine(parents, i)] = true
		for i in liste:
			_verifier(tenus.has(_racine(parents, i)), ou, "pièce isolée au niveau de détail %d : %s" % [niveau,
					_nom(pieces[i])])


# --- 2. Supports --------------------------------------------------------------------------------------------------

## Point le plus proche de q sur le triangle a, b, c.
static func _proche_triangle(q: Vector3, a: Vector3, b: Vector3, c: Vector3) -> Vector3:
	var n := (b - a).cross(c - a)
	if n.length_squared() > 1e-12:
		var plan := q - n * (q - a).dot(n) / n.length_squared()
		var bary := Geometry3D.get_triangle_barycentric_coords(plan, a, b, c)
		if bary.x >= 0.0 and bary.y >= 0.0 and bary.z >= 0.0:
			return plan
	var meilleur := Geometry3D.get_closest_point_to_segment(q, a, b)
	for s: Vector3 in [Geometry3D.get_closest_point_to_segment(q, b, c), Geometry3D.get_closest_point_to_segment(q, c, a)]:
		if q.distance_squared_to(s) < q.distance_squared_to(meilleur):
			meilleur = s
	return meilleur


## Point q (demi-section r) porté par une pièce autre que `soi`, ou par la coque.
static func _porte(modele: ModeleNavire3D, q: Vector3, r: float, soi: int) -> bool:
	if _dans_coque(modele.coque, q, TOLERANCE + r):
		return true
	var marge := Vector3.ONE * (TOLERANCE + r + 0.5)
	for j in modele.pieces.size():
		var p: Dictionary = modele.pieces[j]
		if j == soi or p["nom"] == "coque" or not AABB(p["min"] - marge, p["max"] - p["min"] + 2.0 * marge).has_point(q):
			continue
		var bouts: Array = p["bouts"]
		if bouts.size() == 3 and q.distance_to(Geometry3D.get_closest_point_to_segment(q, bouts[0], bouts[1])) \
				<= r + float(bouts[2]) + TOLERANCE:
			return true
		var t: PackedVector3Array = p["sommets"]
		for i in range(0, t.size(), 3):
			if q.distance_to(_proche_triangle(q, t[i], t[i + 1], t[i + 2])) <= r + TOLERANCE:
				return true
	return false


## Segment a → b qui traverse un triangle d'une autre pièce que `soi` (tuyau qui sort d'un dessus, mât d'un toit).
static func _traverse(modele: ModeleNavire3D, a: Vector3, b: Vector3, soi: int) -> bool:
	var boite := AABB(a, Vector3.ZERO).expand(b)
	for j in modele.pieces.size():
		var p: Dictionary = modele.pieces[j]
		if j == soi or p["nom"] == "coque" or not boite.intersects(AABB(p["min"], p["max"] - p["min"]).grow(0.01)):
			continue
		var t: PackedVector3Array = p["sommets"]
		for i in range(0, t.size(), 3):
			if Geometry3D.segment_intersects_triangle(a, b, t[i], t[i + 1], t[i + 2]) != null:
				return true
	return false


func _supports(ou: String, modele: ModeleNavire3D) -> void:
	for i in modele.pieces.size():
		var p: Dictionary = modele.pieces[i]
		var bouts: Array = p["bouts"]
		if p["primitive"] not in ["barre", "cylindre"] or bouts.size() != 3:
			continue
		var a: Vector3 = bouts[0]
		var b: Vector3 = bouts[1]
		var r: float = bouts[2]
		var nom: String = p["nom"]
		var porteurs: Array[Vector3] = []
		if nom.contains("console") or nom.begins_with("support_feu:"):
			porteurs = [a, b]
		elif absf(b.z - a.z) >= 0.7 * a.distance_to(b):
			# Pied d'un poteau ; haut d'un câble (garant de grue, de bossoir : section de 8 cm au plus), qui pend.
			var bas := a if a.z < b.z else b
			porteurs = [bas if r > 0.04 else (b if bas == a else a)]
		for q in porteurs:
			_verifier(_porte(modele, q, r, i) or (porteurs.size() == 1 and _traverse(modele, a, b, i)), ou,
					"bout de support dans le vide (%.2f, %.2f, %.2f) : %s" % [q.x, q.y, q.z, _nom(p)])


# --- 3. Montants -------------------------------------------------------------------------------------------------

func _montants(ou: String, modele: ModeleNavire3D) -> void:
	var t := modele.timonerie
	for p: Dictionary in modele.pieces:
		var nom: String = p["nom"]
		var bouts: Array = p["bouts"]
		if nom not in ["timonerie:montant", "aileron:montant", "aileron:pilier"] or bouts.size() < 3:
			continue
		var pied := minf((bouts[0] as Vector3).z, (bouts[1] as Vector3).z)
		var tete := maxf((bouts[0] as Vector3).z, (bouts[1] as Vector3).z)
		var allege := float(t["allege"] if nom.begins_with("timonerie") else t.get("allege_ailerons", t["allege"]))
		_verifier(absf(pied - allege) <= TOLERANCE, ou, "pied à %.2f m, allège à %.2f m : %s" % [pied, allege, _nom(p)])
		_verifier(absf(tete - float(t["linteau"])) <= TOLERANCE, ou, "tête à %.2f m, linteau à %.2f m : %s" % [tete,
				float(t["linteau"]), _nom(p)])


# --- 4. Lanternes ------------------------------------------------------------------------------------------------

func _lanternes(ou: String, modele: ModeleNavire3D, interieur: bool) -> void:
	for f: Protocole.FeuNavire in modele.description.feux:
		if interieur and f.nom.begins_with("cote_"):
			continue
		var trouvees: Array[int] = []
		for i in modele.pieces.size():
			if modele.pieces[i]["nom"] == "feu:" + f.nom:
				trouvees.append(i)
		_verifier(trouvees.size() == 1, ou, "lanterne %s en %d pièces" % [f.nom, trouvees.size()])
		for i in trouvees:
			var p: Dictionary = modele.pieces[i]
			var pied := Vector3(0.5 * ((p["min"] as Vector3).x + (p["max"] as Vector3).x),
					0.5 * ((p["min"] as Vector3).y + (p["max"] as Vector3).y), (p["min"] as Vector3).z)
			_verifier(_porte(modele, pied, 0.25, i), ou, "lanterne sans support : " + _nom(p))


# --- 5. Yeux -----------------------------------------------------------------------------------------------------

## Hauteur de la première surface sous q (pont de la coque ou triangle d'une pièce dont le nom ne commence pas par
## `sauf`) ; −INF s'il n'y en a pas.
static func _sol(modele: ModeleNavire3D, q: Vector3, sauf := "coque") -> float:
	var k := modele.coque
	var sol := -INF
	if q.x > k.x_ar and q.x < k.x_av and absf(q.y) <= k.demi_largeur(q.x, k.hauteur_pont(q.x) - 0.05):
		sol = k.hauteur_pont(q.x)
	for p: Dictionary in modele.pieces:
		var bas: Vector3 = p["min"]
		var haut: Vector3 = p["max"]
		if p["nom"] == "coque" or (p["nom"] as String).begins_with(sauf) or q.x < bas.x or q.x > haut.x \
				or q.y < bas.y or q.y > haut.y or bas.z > q.z:
			continue
		var t: PackedVector3Array = p["sommets"]
		for i in range(0, t.size(), 3):
			var impact: Variant = Geometry3D.ray_intersects_triangle(q, Vector3(0.0, 0.0, -1.0), t[i], t[i + 1], t[i + 2])
			if impact != null:
				sol = maxf(sol, (impact as Vector3).z)
	return sol


func _oeil(ou: String, modele: ModeleNavire3D, poste: String, q: Vector3) -> void:
	var sol := _sol(modele, q)
	_verifier(absf(q.z - sol - PostesVue.HAUTEUR_YEUX) <= TOLERANCE_YEUX, ou,
			"%s : yeux à %.2f m au-dessus du sol (%.2f m), attendu %.2f m" % [poste, q.z - sol, sol, PostesVue.HAUTEUR_YEUX])


func _yeux(ou: String, modele: ModeleNavire3D) -> void:
	var p := modele.passerelle
	var t := modele.timonerie
	_verifier(absf(float(t["x_avant"]) - 1.2 - p.x) <= 0.01, ou, "timonerie : façade à %.2f m, yeux à %.2f m" % [
			float(t["x_avant"]), p.x])
	# Plancher de la timonerie sur le pont qui la porte (étage, shelter ou pont de la coque).
	var porte := _sol(modele, Vector3(p.x, 0.0, float(t["plancher"]) + 0.5), "timonerie")
	_verifier(absf(porte - float(t["plancher"])) <= TOLERANCE, ou, "timonerie : plancher à %.2f m, pont au-dessous à %.2f m" % [
			float(t["plancher"]), porte])
	for poste: String in [PostesVue.TIMONERIE, PostesVue.AILERON_BABORD, PostesVue.AILERON_TRIBORD]:
		_oeil(ou, modele, poste, PostesVue.position_poste(p, poste))
	var bout := float(t["demi_largeur"])          # petit navire sans aileron : poste contre la vitre latérale
	for piece: Dictionary in modele.pieces:
		if (piece["nom"] as String).begins_with("aileron"):
			bout = maxf(bout, (piece["max"] as Vector3).y)
	_verifier(p.y_aileron <= bout, ou, "aileron : yeux à y = %.2f m, bout de l'aileron (ou flanc) à %.2f m" % [
			p.y_aileron, bout])
	for poste: String in PostesVue.PLAGES:
		var q := PostesVue.position_poste(p, poste)
		_oeil(ou, modele, poste, q)
		var k := modele.coque
		var livet := k.demi_largeur(q.x, k.hauteur_pont(q.x) - 0.05)
		_verifier(absf(livet - PostesVue.RETRAIT_BORDE - absf(q.y)) <= TOLERANCE_YEUX, ou,
				"%s : yeux à %.2f m du livet (%.2f m), attendu %.2f m" % [poste, livet - absf(q.y), livet,
				PostesVue.RETRAIT_BORDE])
