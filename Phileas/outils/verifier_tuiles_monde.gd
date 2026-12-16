# ETDEL © 2026 — outil hors jeu : contrôle sans affichage du chargement des tuiles du monde par poste/vue3d/decor_tuiles.gd
#
#   godot --headless --path phileas --script res://outils/verifier_tuiles_monde.gd -- <dossier du monde>
#
# Charge le monde au contrat (docs/30_monde.md § 7.12.1 : monde.json, tuiles/index.json) par DecorTuiles.charger_monde, navire
# au centre de l'emprise, et contrôle : toutes les tuiles de l'index affichées ; boîte englobante de chacune, ramenée au plan du
# monde, dans son carré (i, j) et dans l'emprise ; chaque nœud des .glb (lus ici dans leur morceau JSON, sans GLTFDocument)
# retrouvé par son nom, donc chaque ouvrage par son id_monde ; aucun « -colonly » visible ; placements de mobilier.json gardés ;
# racine à −(marée + zh) ; remarquables (0.29.0, `remarquables`) : chaque placement posé, une instance chacun, à sa place, à sa cote,
# à son cap, images du modèle gardées ; navire éloigné au-delà de l'horizon : rien ne reste affiché (`restes`).
# Monde en pyramide (index au format 2) : voir _verifier_pyramide.
# Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const DecorTuiles := preload("res://poste/vue3d/decor_tuiles.gd")

## m : écart admis sur une boîte (sommets des .glb en float32 : pas de 0,06 mm à 1 km).
const TOLERANCE := 0.001
## s : délai de chargement au plus.
const DELAI := 120.0
## m : marée d'essai au-dessus du ZH (valeur quelconque, pour le contrôle de la cote de la racine).
const MAREE := 1.25
## m et degrés : écarts admis sur la place (cote comprise) et le cap d'un remarquable.
const ECART_PLACEMENT := 0.05
const ECART_CAP := 0.01


func _init() -> void:
	var arguments := OS.get_cmdline_user_args()
	quit(0 if arguments.size() == 1 and _verifier(arguments[0]) else 1)


static func _json(chemin: String) -> Dictionary:
	var donnees: Variant = JSON.parse_string(FileAccess.get_file_as_string(chemin))
	return donnees if typeof(donnees) == TYPE_DICTIONARY else {}


## Morceau JSON d'un .glb (spécification glTF 2.0) ; vide s'il est illisible.
static func _doc_glb(chemin: String) -> Dictionary:
	var octets := FileAccess.get_file_as_bytes(chemin)
	var doc: Variant = JSON.parse_string(octets.slice(20, 20 + octets.decode_u32(12)).get_string_from_utf8()) if octets.size() >= 20 else null
	return doc if typeof(doc) == TYPE_DICTIONARY else {}


## Noms des nœuds d'un .glb.
static func _noms_glb(chemin: String) -> PackedStringArray:
	var noms := PackedStringArray()
	for noeud: Dictionary in _doc_glb(chemin).get("nodes", []):
		noms.append(str(noeud.get("name", "")))
	return noms


## Remarquables (aussi appelé par verifier_monde_reseau) : placements à `fichier` des mobilier.json du monde de `dossier` contre les tuiles
## affichées par `decor`, navire en (n, e), marée `maree` m au-dessus du ZH. Chaque placement est une instance sous sa tuile, une
## seule (enfants de la tuile = ses .glb + ses placements), à ECART_PLACEMENT de sa place (coin de la tuile + position − navire, pied
## à cote − (marée + zh)), façade (−Z) à ECART_CAP de son cap, sans « colonly », avec autant d'images que son fichier en porte ; un
## modèle n'est lu qu'une fois (maillage partagé par ses instances). Rend vrai si tout y est.
static func remarquables(decor: Variant, dossier: String, n: float, e: float, maree: float) -> bool:
	var monde := _json(dossier.path_join("monde.json"))
	if monde.is_empty():
		print("remarquables : monde illisible dans « %s » ; ECHEC" % dossier)
		return false
	var niveaux: Dictionary = _json(dossier.path_join(str(monde.get("tuiles", {}).get("index", "tuiles/index.json")))).get("niveaux", {})
	var taille := 0
	for nom: String in niveaux:
		taille = nom.to_int() if taille == 0 else mini(taille, nom.to_int())
	var niveau := maree + float(monde["niveaux"]["zh"])
	var juste := true
	var total := 0
	var poses := 0
	var pire := 0.0
	var pire_cap := 0.0
	var colonly := 0
	var maillages := {}                     # maillage de l'instance → fichier du modèle
	var fichiers := {}
	for t: Dictionary in niveaux.get(str(taille), []):
		if not "mobilier.json" in t["fichiers"]:
			continue
		var placements: Array = _json(dossier.path_join("tuiles").path_join(str(t["dossier"])).path_join("mobilier.json")).get("placements", [])
		placements = placements.filter(func(p: Dictionary) -> bool: return p.has("fichier"))   # sans `fichier` (ancien monde) : rien à poser
		total += placements.size()
		var tuile: Node3D = decor.tuiles.get("%d_%d_%s" % [int(t["i"]), int(t["j"]), t["source"]], {}).get("noeud")
		if tuile == null:
			continue
		var glb: int = t["fichiers"].filter(func(f: String) -> bool: return f.ends_with(".glb")).size()
		if tuile.get_child_count() != glb + placements.size():
			print("  tuile %s : %d enfants pour %d .glb et %d placements ; ECHEC" % [t["dossier"], tuile.get_child_count(), glb, placements.size()])
			juste = false
		for p: Dictionary in placements:
			var instance := tuile.get_node_or_null(str(p["id_monde"])) as Node3D
			if instance == null or not instance.visible or not tuile.visible:
				continue
			poses += 1
			fichiers[p["fichier"]] = true
			var passage: Transform3D = decor.racine.transform * tuile.transform * instance.transform
			var attendu := Vector3(float(t["i"]) * taille + float(p["position"][0]) - e, float(p["cote"]) - niveau,
					-(float(t["j"]) * taille + float(p["position"][1]) - n))
			var ecart := (passage.origin - attendu).length()
			var cap := fposmod(rad_to_deg(atan2(-passage.basis.z.x, passage.basis.z.z)), 360.0)   # façade −Z : (Est, Nord) = (−z.x, z.z)
			var ecart_cap := absf(wrapf(cap - float(p["rotation_deg"]), -180.0, 180.0))
			var textures := {}
			for maille: MeshInstance3D in instance.find_children("*", "MeshInstance3D", true, false):
				maillages[maille.mesh] = p["fichier"]
				for s in maille.mesh.get_surface_count():
					var m := maille.mesh.surface_get_material(s) as ShaderMaterial
					var texture: Texture2D = m.get_shader_parameter("texture_sol") if m != null else null
					if texture != null and texture.get_width() > 0 and float(m.get_shader_parameter("avec_texture")) > 0.5:
						textures[texture] = true
			var images: int = _doc_glb(dossier.path_join(str(p["fichier"]))).get("images", []).size()
			var collisions := instance.find_children("*colonly*", "", true, false).size()
			var bon := ecart < ECART_PLACEMENT and ecart_cap < ECART_CAP and textures.size() == images and collisions == 0
			pire = maxf(pire, ecart)
			pire_cap = maxf(pire_cap, ecart_cap)
			colonly += collisions
			juste = juste and bon
			print("  %s : %s, écart %.3f m, Y = %+.2f m, cap %.3f° (écart %.4f°), %d images gardées sur %d%s" % [p["id_monde"],
					p["modele"], ecart, passage.origin.y, cap, ecart_cap, textures.size(), images, "" if bon else " ; ECHEC"])
	juste = juste and poses == total and maillages.size() == fichiers.size()
	print("remarquables : %d placements posés sur %d, écart maximal %.3f m et %.4f° ; %d modèles pour %d maillages lus ; %d « colonly » sous les instances ; %s"
			% [poses, total, pire, pire_cap, fichiers.size(), maillages.size(), colonly, "conforme" if juste else "ECHEC"])
	return juste


## Ce qui reste affiché sous la racine du décor : enfants ni cachés (modèles à dupliquer) ni en file de suppression (tuiles retirées).
static func restes(decor: Variant) -> int:
	var total := 0
	for enfant: Node3D in decor.racine.get_children():
		total += int(enfant.visible and not enfant.is_queued_for_deletion())
	return total


## Boîte des maillages visibles sous `noeud`, dans le repère de la scène (`passage` : repère du parent → scène).
static func _boite(noeud: Node, passage: Transform3D, boites: Array[AABB]) -> void:
	var n3 := noeud as Node3D
	if n3 == null or not n3.visible:
		return
	passage = passage * n3.transform
	var instance := noeud as MeshInstance3D
	if instance != null and instance.mesh != null:
		boites.append(passage * instance.mesh.get_aabb())
	for enfant in noeud.get_children():
		_boite(enfant, passage, boites)


func _verifier(dossier: String) -> bool:
	var monde := _json(dossier.path_join("monde.json"))
	var index := _json(dossier.path_join(str(monde.get("tuiles", {}).get("index", "tuiles/index.json"))))
	if int(index.get("format", 0)) == 2:
		return _verifier_pyramide(dossier, monde, index)
	var parent := Node3D.new()
	parent.position = Vector3(-5.0e5, 0.0, 5.0e5)   # origine flottante du parent : ne doit rien déplacer
	var decor := DecorTuiles.new(parent)
	decor.maree = MAREE
	decor.simultanes = 1                         # rendu factice de --headless : un seul fil de chargement
	if not decor.charger_monde(monde, index, dossier):
		print("verifier_tuiles_monde : monde illisible (%s) ; ECHEC" % dossier)
		parent.free()
		return false
	var emprise: Dictionary = monde["emprise"]
	var e := 0.5 * (float(emprise["x_min"]) + float(emprise["x_max"])) + 0.37   # hors d'un nombre rond, exprès
	var n := 0.5 * (float(emprise["y_min"]) + float(emprise["y_max"])) - 0.61
	var debut := Time.get_ticks_msec()
	decor.mettre_a_jour(n, e, 0.0)
	while not decor.au_repos() and Time.get_ticks_msec() - debut < DELAI * 1000.0:
		OS.delay_msec(20)
		decor.mettre_a_jour(n, e, (Time.get_ticks_msec() - debut) / 1000.0)
	decor.mettre_a_jour(n, e, DELAI)

	var niveaux: Dictionary = index["niveaux"]
	var taille := 0
	for nom: String in niveaux:
		taille = nom.to_int() if taille == 0 else mini(taille, nom.to_int())
	var juste := true
	var chargees := 0
	var ouvrages := {}
	var introuvables := PackedStringArray()
	var colonly_fichiers := 0
	var placements := 0
	var ecart := 0.0
	for t: Dictionary in niveaux[str(taille)]:
		var cle := "%d_%d_%s" % [int(t["i"]), int(t["j"]), t["source"]]
		var noeud: Node3D = decor.tuiles.get(cle, {}).get("noeud")
		if noeud == null:
			print("  tuile %s : non chargée" % t["dossier"])
			juste = false
			continue
		chargees += 1
		# À sa place : boîte ramenée au plan du monde (x = e + X, y = n − Z), en double.
		var boites: Array[AABB] = []
		var poses: Array = decor.tuiles[cle].get("mobilier", []).map(func(p: Dictionary) -> String: return str(p["id_monde"]))
		for enfant in noeud.get_children():
			if not String(enfant.name) in poses:     # un remarquable, posé par son point, peut déborder de son carré
				_boite(enfant, decor.racine.transform * noeud.transform, boites)
		var x0 := float(t["i"]) * taille
		var y0 := float(t["j"]) * taille
		for b in boites:
			var bornes := [x0 - (e + b.position.x), (e + b.end.x) - (x0 + taille),
					y0 - (n - b.end.z), (n - b.position.z) - (y0 + taille),
					float(emprise["x_min"]) - (e + b.position.x), (e + b.end.x) - float(emprise["x_max"]),
					float(emprise["y_min"]) - (n - b.end.z), (n - b.position.z) - float(emprise["y_max"])]
			ecart = maxf(ecart, bornes.max())
		if boites.is_empty():
			print("  tuile %s : aucun maillage" % t["dossier"])
			juste = false
		# Nœuds des fichiers retrouvés par leur nom.
		for fichier: String in t["fichiers"]:
			var chemin := dossier.path_join("tuiles").path_join(str(t["dossier"])).path_join(fichier)
			if fichier == "mobilier.json":
				var attendus: Array = _json(chemin).get("placements", [])
				placements += attendus.size()
				if decor.tuiles[cle].get("mobilier", []) != attendus:
					print("  tuile %s : placements du mobilier non gardés" % t["dossier"])
					juste = false
			elif fichier.ends_with(".glb"):
				for nom in _noms_glb(chemin):
					if nom.ends_with("-colonly"):
						colonly_fichiers += 1
						continue
					var trouve := noeud.find_child(nom, true, false) as MeshInstance3D
					if trouve == null or not trouve.visible:
						introuvables.append("%s/%s" % [t["dossier"], nom])
					elif fichier == "ouvrages.glb":
						ouvrages[nom] = true
	var colonly_visibles := 0
	for c in decor.racine.find_children("*-colonly", "", true, false):
		if (c as Node3D).visible:
			colonly_visibles += 1
	var cote := decor.racine.position.y
	var cote_attendue := -(MAREE + float(monde["niveaux"]["zh"]))
	juste = (juste and chargees == niveaux[str(taille)].size() and ecart <= TOLERANCE and introuvables.is_empty()
			and colonly_visibles == 0 and is_equal_approx(cote, cote_attendue) and decor.racine.top_level)
	print("verifier_tuiles_monde : %d tuiles chargées sur %d ; débord maximal d'une boîte hors de son carré ou de l'emprise : %.6f m"
			% [chargees, niveaux[str(taille)].size(), ecart])
	print("verifier_tuiles_monde : %d ouvrages retrouvés par leur id_monde ; %d nœuds introuvables %s"
			% [ouvrages.size(), introuvables.size(), introuvables])
	print("verifier_tuiles_monde : %d « -colonly » dans les fichiers, %d visibles ; %d placements de mobilier gardés"
			% [colonly_fichiers, colonly_visibles, placements])
	print("verifier_tuiles_monde : racine à %+.3f m pour une marée de %.2f m et un ZH à %+.2f m (attendu %+.3f) ; %s"
			% [cote, MAREE, float(monde["niveaux"]["zh"]), cote_attendue, "conforme" if juste else "ECHEC"])
	juste = remarquables(decor, dossier, n, e, MAREE) and juste
	decor.mettre_a_jour(n + 1.0e5, e, DELAI + 1.0)   # navire à 100 km au Nord : toutes les tuiles au-delà de l'horizon
	var tenues: int = decor.tuiles.values().filter(func(t: Dictionary) -> bool: return t["noeud"] != null).size()
	juste = juste and tenues == 0 and restes(decor) == 0
	print("verifier_tuiles_monde : navire à 100 km : %d tuiles encore tenues, %d nœuds encore affichés sous la racine ; %s"
			% [tenues, restes(decor), "conforme" if juste else "ECHEC"])
	decor.vider()
	parent.free()
	return juste


## Vrai si le point (x Est, y Nord) du repère d'une tuile est écarté par ses masques (formule de tuiles.gdshader).
static func _masque(m: ShaderMaterial, x: float, y: float) -> bool:
	var bords: PackedVector4Array = m.get_shader_parameter("masques")
	var p := Vector4(x, y, 1.0, 0.0)
	for k in int(m.get_shader_parameter("nombre_masques")):
		if bords[4 * k].dot(p) >= 0.0 and bords[4 * k + 1].dot(p) >= 0.0 and bords[4 * k + 2].dot(p) >= 0.0 \
				and bords[4 * k + 3].dot(p) >= 0.0:
			return true
	return false


## Matériau du terrain d'une tuile affichée (premier ShaderMaterial à masques).
static func _materiau_terrain(noeud: Node) -> ShaderMaterial:
	for instance: MeshInstance3D in noeud.find_children("*", "MeshInstance3D", true, false):
		for s in instance.mesh.get_surface_count():
			var m := instance.mesh.surface_get_material(s) as ShaderMaterial
			if m != null and m.get_shader_parameter("masques") != null:
				return m
	return null


## Monde en pyramide (index au format 2, docs/30_monde.md § 7.5.3 et § 7.12.1), navire au départ du scénario
## manche_cote_d_opale_maquette : chaque tuile à terrain chargée si et seulement si son quadrilatère est sous le rayon de son niveau,
## posée à coins[0], ses maillages dans la boîte de ses coins, chaque nœud de ses .glb retrouvé ; masques : centre d'une tuile
## fine écarté sous sa mère affichée, bande d'un bord sans voisine (moitié du retrait) gardée ; chaque placement de son anneau
## posé à x, y, cote et cap, aucun autre ; toutes les tuiles à terrain chargées une fois (navire au centre de chacune) ; navire
## hors de l'emprise et de l'anneau lointain : aucune tuile, seuls les placements « toujours ».
func _verifier_pyramide(dossier: String, monde: Dictionary, index: Dictionary) -> bool:
	# Départ du scénario manche_cote_d_opale_maquette (compte rendu pytheas_monde_pyramide : n 471 802,58, e 602 157,03), hors d'un
	# nombre rond.
	var n := 471802.58
	var e := 602157.03
	var parent := Node3D.new()
	parent.position = Vector3(-5.0e5, 0.0, 5.0e5)   # origine flottante du parent : ne doit rien déplacer
	var decor := DecorTuiles.new(parent)
	decor.maree = MAREE
	decor.simultanes = 1
	var debut := Time.get_ticks_msec()
	if not decor.charger_monde(monde, index, dossier):
		print("verifier_tuiles_monde : monde illisible (%s) ; ECHEC" % dossier)
		parent.free()
		return false
	decor.mettre_a_jour(n, e, 0.0)
	while not decor.au_repos() and Time.get_ticks_msec() - debut < DELAI * 1000.0:
		OS.delay_msec(20)
		decor.mettre_a_jour(n, e, (Time.get_ticks_msec() - debut) / 1000.0)
	decor.mettre_a_jour(n, e, DELAI)
	var duree := (Time.get_ticks_msec() - debut) / 1000.0
	print("verifier_tuiles_monde : mémoire statique au départ %.0f Mo" % (OS.get_static_memory_usage() / 1048576.0))
	var niveau := MAREE + float(monde["niveaux"]["zh"])
	var juste: bool = is_equal_approx(decor.racine.position.y, -niveau) and decor.racine.top_level
	var par_niveau := {}
	var ecart := 0.0
	var debord := {}
	var introuvables := PackedStringArray()
	var de_trop := PackedStringArray()
	var masques_justes := 0
	var masques_faux := PackedStringArray()
	for t: Dictionary in index["tuiles"]:
		if not t["fichiers"].has("terrain.glb"):
			continue
		var z := int(t["z"])
		var cle := "%d_%d_%d" % [z, int(t["x"]), int(t["y"])]
		var entree: Dictionary = decor.tuiles[cle]["entree"]
		var d := DecorTuiles.distance_quadrilatere(Vector2(e - entree["e_0"], n - entree["n_0"]), entree["quad"])
		var noeud: Node3D = decor.tuiles[cle]["noeud"]
		if (noeud != null) != (d <= float(DecorTuiles.RAYONS_NIVEAUX[z])):
			de_trop.append("%s à %.0f m %s" % [cle, d, "affichée" if noeud != null else "absente"])
			continue
		if noeud == null:
			continue
		par_niveau[z] = int(par_niveau.get(z, 0)) + 1
		# Posée à coins[0] : origine du nœud ramenée au plan du monde, en double.
		var coins: Array = t["coins"]
		var origine := (decor.racine.transform * noeud.transform).origin
		# Écart au-delà de la résolution du float32 de la position (1,2e-7 de la distance au navire).
		var plan := Vector2(e + origine.x - float(coins[0][0]), n - origine.z - float(coins[0][1])).length()
		ecart = maxf(ecart, maxf(plan - 1.2e-7 * Vector2(origine.x, origine.z).length(), absf(origine.y + niveau)))
		# Maillages dans la boîte de ses coins.
		var boites: Array[AABB] = []
		_boite(noeud, decor.racine.transform, boites)
		var x_min := INF
		var x_max := -INF
		var y_min := INF
		var y_max := -INF
		for c: Array in coins:
			x_min = minf(x_min, c[0])
			x_max = maxf(x_max, c[0])
			y_min = minf(y_min, c[1])
			y_max = maxf(y_max, c[1])
		for b in boites:
			debord[z] = maxf(debord.get(z, 0.0), [x_min - (e + b.position.x), (e + b.end.x) - x_max, y_min - (n - b.end.z), (n - b.position.z) - y_max].max())
		for fichier: String in t["fichiers"]:
			if fichier.ends_with(".glb"):
				for nom in _noms_glb(dossier.path_join("tuiles/%d/%d/%d" % [z, int(t["x"]), int(t["y"])]).path_join(fichier)):
					var trouve := noeud.find_child(nom, true, false) as Node3D
					if not nom.ends_with("-colonly") and (trouve == null or not trouve.visible):
						introuvables.append("%s/%s" % [cle, nom])
		# Masque de la mère affichée : centre de la tuile écarté ; bande d'un bord sans voisine gardée.
		var mere: Dictionary = decor.tuiles.get("%d_%d_%d" % [z - 2, int(t["x"]) >> 2, int(t["y"]) >> 2], {})
		if mere.get("noeud") == null:
			continue
		var m := _materiau_terrain(mere["noeud"])
		var dx := float(entree["e_0"]) - float(mere["entree"]["e_0"])
		var dy := float(entree["n_0"]) - float(mere["entree"]["n_0"])
		var quad: PackedVector2Array = entree["quad"]
		var centre := (quad[0] + quad[1] + quad[2] + quad[3]) / 4.0
		var bon := m != null and _masque(m, centre.x + dx, centre.y + dy)
		for k in 4:
			var retrait := float(entree["retraits"][k])
			var milieu := (quad[k] + quad[(k + 1) % 4]) / 2.0
			var vers := (centre - milieu).normalized()
			if retrait > 0.0 and m != null:
				bon = bon and not _masque(m, milieu.x + vers.x * retrait / 2.0 + dx, milieu.y + vers.y * retrait / 2.0 + dy) \
						and _masque(m, milieu.x + vers.x * retrait * 1.5 + dx, milieu.y + vers.y * retrait * 1.5 + dy)
			elif m != null:
				bon = bon and _masque(m, milieu.x + vers.x * 0.01 + dx, milieu.y + vers.y * 0.01 + dy)
		if bon:
			masques_justes += 1
		else:
			masques_faux.append(cle)
	# Débord admis : une maille de son niveau (le terrain de Monde passe d'une maille au plus le bord vers une voisine, mesuré le
	# 17/11/2026) plus la flèche du bord courbe sur la corde des coins (contrat monde_pyramide, « Douteux » : 0,23 m au 13, 3,7 m
	# au 11, 60 m au 9).
	var admis := {9: 260.0, 11: 53.7, 13: 10.23, 15: 5.0, 16: 5.0}
	for z: int in debord:
		juste = juste and debord[z] <= float(admis.get(z, 0.0)) + TOLERANCE
	juste = juste and ecart <= TOLERANCE and introuvables.is_empty() and de_trop.is_empty() and masques_faux.is_empty()
	print("verifier_tuiles_monde : pyramide, navire en n %.2f e %.2f ; tuiles affichées par niveau %s en %.1f s ; écart à coins[0] %.6f m ; débord hors de la boîte des coins par niveau %s m"
			% [n, e, par_niveau, duree, ecart, debord])
	print("verifier_tuiles_monde : affichées hors de leur rayon ou absentes dedans : %s ; nœuds introuvables : %s" % [de_trop, introuvables])
	print("verifier_tuiles_monde : masques sous la mère affichée justes pour %d tuiles, faux : %s ; %s"
			% [masques_justes, masques_faux, "conforme" if juste else "ECHEC"])
	# Placements : ceux de leur anneau posés, aucun autre.
	var poses := 0
	var attendus := 0
	var pire := 0.0
	var pire_cap := 0.0
	for id: String in index.get("placements", {}):
		var p: Dictionary = index["placements"][id]
		var d := Vector2(float(p["x"]) - e, float(p["y"]) - n).length()
		var instance: Node3D = decor.placements[id]["noeud"]
		var voulu := d <= float(DecorTuiles.RAYONS_ANNEAUX[p["anneau"]])
		attendus += int(voulu)
		if instance == null or not voulu:
			juste = juste and instance == null and not voulu
			if instance != null or voulu:
				print("  placement %s (%s, %.0f m) : %s ; ECHEC" % [id, p["anneau"], d, "posé hors de son anneau" if instance != null else "absent"])
			continue
		poses += 1
		var passage: Transform3D = decor.racine.transform * instance.get_parent().transform * instance.transform
		var attendu := Vector3(float(p["x"]) - e, float(p["cote"]) - niveau, -(float(p["y"]) - n))
		var cap := fposmod(rad_to_deg(atan2(-passage.basis.z.x, passage.basis.z.z)), 360.0)
		pire = maxf(pire, (passage.origin - attendu).length())
		pire_cap = maxf(pire_cap, absf(wrapf(cap - float(p["rotation_deg"]), -180.0, 180.0)))
	juste = juste and poses == attendus and pire < ECART_PLACEMENT and pire_cap < ECART_CAP
	print("verifier_tuiles_monde : placements posés %d sur %d attendus dans leur anneau (%d dans l'index), écart maximal %.4f m et %.4f° ; %s"
			% [poses, attendus, index.get("placements", {}).size(), pire, pire_cap, "conforme" if juste else "ECHEC"])
	# Toutes les tuiles à terrain de l'index : navire posé au centre de chacune, des plus fines aux plus grossières (index trié
	# par z, y, x : voisines à la suite), chacune vue chargée au moins une fois ; mémoire statique (seule mesurable sans écran ;
	# sans image entre deux pas, les tuiles retirées ne sont pas encore libérées : majorant).
	var vues := {}
	var debut_tout := Time.get_ticks_msec()
	var memoire_max := 0
	var a_voir: Array = index["tuiles"].filter(func(t: Dictionary) -> bool: return t["fichiers"].has("terrain.glb"))
	a_voir.reverse()
	for t: Dictionary in a_voir:
		var cle := "%d_%d_%d" % [int(t["z"]), int(t["x"]), int(t["y"])]
		if vues.has(cle):
			continue
		var entree: Dictionary = decor.tuiles[cle]["entree"]
		var q: PackedVector2Array = entree["quad"]
		var centre := (q[0] + q[1] + q[2] + q[3]) / 4.0
		var pas := Time.get_ticks_msec()
		decor._n = NAN                          # choix refait au premier appel (sinon au_repos avant tout choix)
		while true:
			decor.mettre_a_jour(float(entree["n_0"]) + centre.y, float(entree["e_0"]) + centre.x, DELAI + (Time.get_ticks_msec() - debut) / 1000.0)
			if decor.au_repos() or Time.get_ticks_msec() - pas > DELAI * 1000.0:
				break
			OS.delay_msec(20)
		for k: String in decor.tuiles:
			if decor.tuiles[k]["noeud"] != null:
				vues[k] = true
		memoire_max = maxi(memoire_max, OS.get_static_memory_usage())
	var manquantes := a_voir.map(func(t: Dictionary) -> String: return "%d_%d_%d" % [int(t["z"]), int(t["x"]), int(t["y"])]) \
			.filter(func(cle: String) -> bool: return not vues.has(cle))
	juste = juste and manquantes.is_empty()
	print("verifier_tuiles_monde : toutes les tuiles à terrain : %d chargées sur %d en %.1f s (%d sans terrain.glb ignorées) ; jamais chargées : %s ; mémoire statique au plus %.0f Mo (pic du processus %.0f Mo) ; %s"
			% [vues.size(), a_voir.size(), (Time.get_ticks_msec() - debut_tout) / 1000.0, index["tuiles"].size() - a_voir.size(),
			manquantes, memoire_max / 1048576.0, OS.get_static_memory_peak_usage() / 1048576.0, "conforme" if juste else "ECHEC"])
	# Retrait : navire au Nord de l'emprise, au-delà de l'anneau lointain (la tuile de 9 la plus au Nord va à 562 km : 100 km
	# au Nord du départ ne suffisent plus).
	var n_loin := float(monde["emprise"]["y_max"]) + 2.0 * DecorTuiles.RAYON_LOINTAIN
	decor._n = NAN
	decor.mettre_a_jour(n_loin, e, DELAI + (Time.get_ticks_msec() - debut) / 1000.0 + 1.0)
	var tenues: int = decor.tuiles.values().filter(func(t: Dictionary) -> bool: return t["noeud"] != null).size()
	var restants: int = decor.placements.values().filter(func(pl: Dictionary) -> bool: return pl["noeud"] != null).size()
	var toujours: int = index.get("placements", {}).values().filter(func(p: Dictionary) -> bool: return p["anneau"] == "toujours").size()
	var vivants := 0
	for enfant: Node in decor._racine_placements.get_children():
		vivants += int(not enfant.is_queued_for_deletion())
	juste = juste and tenues == 0 and restes(decor) == 1 and restants == toujours and vivants == toujours
	print("verifier_tuiles_monde : navire en n %.0f (hors de l'emprise et de l'anneau lointain) : %d tuiles tenues, %d nœuds affichés sous la racine (Placements), %d placements gardés pour %d « toujours » ; %s"
			% [n_loin, tenues,restes(decor), vivants, toujours, "conforme" if juste else "ECHEC"])
	decor.vider()
	parent.free()
	return juste
