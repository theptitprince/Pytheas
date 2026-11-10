# ETDEL © 2026 — outil hors jeu : contrôle sans affichage du chargement des tuiles du monde par poste/vue3d/decor_tuiles.gd
#
#   godot --headless --path phileas --script res://outils/verifier_tuiles_monde.gd -- <dossier du monde>
#
# Charge le monde au contrat (docs/30_monde.md § 7.12.1 : monde.json, tuiles/index.json) par DecorTuiles.charger_monde, navire
# au centre de l'emprise, et contrôle : toutes les tuiles de l'index affichées ; boîte englobante de chacune, ramenée au plan du
# monde, dans son carré (i, j) et dans l'emprise ; chaque nœud des .glb (lus ici dans leur morceau JSON, sans GLTFDocument)
# retrouvé par son nom, donc chaque ouvrage par son id_monde ; aucun « -colonly » visible ; placements de mobilier.json gardés ;
# racine à −(marée + zh). Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const DecorTuiles := preload("res://poste/vue3d/decor_tuiles.gd")

## m : écart admis sur une boîte (sommets des .glb en float32 : pas de 0,06 mm à 1 km).
const TOLERANCE := 0.001
## s : délai de chargement au plus.
const DELAI := 120.0
## m : marée d'essai au-dessus du ZH (valeur quelconque, pour le contrôle de la cote de la racine).
const MAREE := 1.25


func _init() -> void:
	var arguments := OS.get_cmdline_user_args()
	quit(0 if arguments.size() == 1 and _verifier(arguments[0]) else 1)


static func _json(chemin: String) -> Dictionary:
	var donnees: Variant = JSON.parse_string(FileAccess.get_file_as_string(chemin))
	return donnees if typeof(donnees) == TYPE_DICTIONARY else {}


## Noms des nœuds d'un .glb (morceau JSON, spécification glTF 2.0).
static func _noms_glb(chemin: String) -> PackedStringArray:
	var noms := PackedStringArray()
	var octets := FileAccess.get_file_as_bytes(chemin)
	if octets.size() >= 20:
		var doc: Variant = JSON.parse_string(octets.slice(20, 20 + octets.decode_u32(12)).get_string_from_utf8())
		if typeof(doc) == TYPE_DICTIONARY:
			for noeud: Dictionary in doc.get("nodes", []):
				noms.append(str(noeud.get("name", "")))
	return noms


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
		_boite(noeud, decor.racine.transform, boites)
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
	decor.vider()
	parent.free()
	return juste
