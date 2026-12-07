# ETDEL © 2026 — constructions posées sur le terrain (0.25.0) : modèles de la bibliothèque 3D, posés d'après objets3d/index.json du paquet
#
# Terrain et constructions séparés (décision d'ETDEL, 07/11/2026) : les tuiles portent le terrain (vue3d/decor_tuiles.gd), ce fichier pose
# par-dessus chaque objet de la liste de la zone (zones/<zone>/objets.toml, pytheas/outils/objets_zone.py). Un modèle employé plusieurs fois
# n'est lu qu'une fois : ses copies partagent maillages et matériaux. Un objet est posé tant que le navire joué est à moins de sa
# `distance_max`. Rendu : celui des objets de scène (tuiles_modele.gdshader : lumière fixe, courbure de la Terre, pas d'ombre portée) ;
# matériaux dont le nom désigne une vitre (MOTS_FENETRE) : lueur la nuit.
# Fichiers : lus dans un dossier local (essais, dossier du paquet) ou demandés au client réseau, comme les tuiles.
extends RefCounted

const DecorTuiles := preload("res://poste/vue3d/decor_tuiles.gd")
const SHADER_MODELE := preload("res://poste/vue3d/tuiles_modele.gdshader")

## Modèles lus en même temps au plus (fils de travail).
const SIMULTANES := 2
## s d'horloge entre deux choix des objets à poser.
const PERIODE_CHOIX := 0.5
## m : hystérésis autour de distance_max (évite le va-et-vient à la limite).
const HYSTERESIS := 300.0
const MOTS_FENETRE: Array[String] = ["window", "glass", "vitr", "fenetre", "hublot"]
## Lueur des vitres la nuit, ESTIME : comme les fenêtres des navires reçus (modele_tiers.gd).
const LUEUR_FENETRE := Vector3(0.6, 0.49, 0.33)

var parent: Node3D
var racine: Node3D
var index := {}
var dossier_local := ""                 # dossier contenant objets3d/ (essais, paquet lu sur place) ; "" : réseau
var demandeur := Callable()             # func(chemin: String, sha256: String, taille: int)
var maree := 0.0
var nuit := 0.0
var clair_de_lune := 0.0
## Objets de la liste : {entree, noeud}.
var objets: Array[Dictionary] = []
var _modeles := {}                      # nom → {chemin, sha256, taille, local, gabarit, en_cours}
var _materiaux: Array[ShaderMaterial] = []
var _taches := {}                       # id de tâche → nom du modèle
var _resultats: Array[Dictionary] = []
var _verrou := Mutex.new()
var _prochain_choix := 0.0
var _attente := 0


func _init(noeud: Node3D) -> void:
	parent = noeud


## Nouvel index (dictionnaire de objets3d/index.json) ; `dossier` : dossier local qui contient objets3d/ (sinon les modèles sont
## demandés par `demandeur`). Rend faux si l'index est illisible.
func charger_index(donnees: Dictionary, dossier := "") -> bool:
	vider()
	if int(donnees.get("format", 0)) != 1 or not donnees.has("objets") or not donnees.has("modeles"):
		return false
	index = donnees
	dossier_local = dossier
	racine = Node3D.new()
	racine.name = "DecorObjets"
	racine.position.y = -maree
	parent.add_child(racine)
	for nom: String in donnees["modeles"]:
		var m: Dictionary = donnees["modeles"][nom]
		_modeles[nom] = {"chemin": str(m["chemin"]), "sha256": str(m.get("sha256", "")), "taille": int(m.get("taille", 0)),
				"local": "", "gabarit": null, "en_cours": false}
	for entree: Dictionary in donnees["objets"]:
		if _modeles.has(str(entree.get("modele", ""))):
			objets.append({"entree": entree, "noeud": null})
		else:
			push_warning("objets 3D : modèle inconnu pour %s" % str(entree.get("nom", "?")))
	_prochain_choix = 0.0
	return true


## Tout retirer (nouvelle zone, nouvel index).
func vider() -> void:
	for id: int in _taches:
		WorkerThreadPool.wait_for_task_completion(id)
	_taches.clear()
	_verrou.lock()
	for r: Dictionary in _resultats:
		if r["noeud"] != null:
			(r["noeud"] as Node).free()
	_resultats.clear()
	_verrou.unlock()
	for m: Dictionary in _modeles.values():
		if m["gabarit"] != null:
			(m["gabarit"] as Node).free()
	_modeles.clear()
	if racine != null:
		racine.queue_free()
	racine = null
	objets.clear()
	_materiaux.clear()
	index = {}
	_attente = 0


func regler_maree(hauteur: float) -> void:
	maree = hauteur
	if racine != null:
		racine.position.y = -maree


func regler_nuit(valeur: float) -> void:
	nuit = valeur
	for m in _materiaux:
		m.set_shader_parameter("nuit", nuit)


## Clair de lune (0 à 1).
func regler_lune(valeur: float) -> void:
	clair_de_lune = valeur
	for m in _materiaux:
		m.set_shader_parameter("clair_de_lune", clair_de_lune)


## Fichier du paquet reçu (client réseau) ou lu sur place : chemin local intact.
func recevoir_fichier(chemin: String, local: String) -> void:
	for m: Dictionary in _modeles.values():
		if m["chemin"] == chemin:
			m["local"] = local
	_prochain_choix = 0.0


## Position du navire joué (plan de calcul) : objets posés ou retirés selon la distance, modèles lus. À appeler à chaque image.
func mettre_a_jour(n: float, e: float, maintenant: float) -> void:
	if index.is_empty():
		return
	_recolter()
	if maintenant < _prochain_choix:
		return
	_prochain_choix = maintenant + PERIODE_CHOIX
	_attente = 0
	for o: Dictionary in objets:
		var entree: Dictionary = o["entree"]
		var limite := float(entree.get("distance_max", 30000.0)) + (HYSTERESIS if o["noeud"] != null else 0.0)
		var voulu := Vector2(float(entree["e"]) - e, float(entree["n"]) - n).length() <= limite
		if not voulu:
			if o["noeud"] != null:
				(o["noeud"] as Node).queue_free()
				o["noeud"] = null
			continue
		if o["noeud"] != null:
			continue
		var modele: Dictionary = _modeles[str(entree["modele"])]
		if modele["gabarit"] != null:
			_poser(o, modele)
		else:
			_attente += 1
			_demander(str(entree["modele"]), modele)


## Vrai si aucun chargement n'est en cours ni en attente (essais, captures).
func au_repos() -> bool:
	return _taches.is_empty() and _resultats.is_empty() and _attente == 0


func _poser(o: Dictionary, modele: Dictionary) -> void:
	var entree: Dictionary = o["entree"]
	var noeud := (modele["gabarit"] as Node3D).duplicate() as Node3D
	noeud.name = str(entree.get("nom", "objet")).validate_node_name()
	noeud.position = Vector3(float(entree["e"]), float(entree["y"]), -float(entree["n"]))
	noeud.rotation_degrees.y = float(entree.get("rotation_y", 0.0))
	noeud.scale = Vector3.ONE * float(entree.get("echelle", 1.0))
	racine.add_child(noeud)
	o["noeud"] = noeud


func _demander(nom: String, modele: Dictionary) -> void:
	if modele["en_cours"] or _taches.size() >= SIMULTANES:
		return
	var local: String = modele["local"]
	if local.is_empty() and not dossier_local.is_empty():
		var chemin_local := dossier_local.path_join(str(modele["chemin"]))
		if FileAccess.file_exists(chemin_local):
			local = chemin_local
			modele["local"] = local
	if local.is_empty():
		if demandeur.is_valid():
			demandeur.call(modele["chemin"], modele["sha256"], modele["taille"])
		return
	modele["en_cours"] = true
	var id := WorkerThreadPool.add_task(_charger.bind(nom, local))
	_taches[id] = nom


## Fil de travail : lecture du .glb, scène, matériaux remplacés, images décodées (textures créées dans le fil principal, comme pour les tuiles).
func _charger(nom: String, local: String) -> void:
	var document := GLTFDocument.new()
	var etat := GLTFState.new()
	etat.handle_binary_image = GLTFState.HANDLE_BINARY_DISCARD_TEXTURES
	var noeud: Node3D = null
	var a_texturer := {}
	if document.append_from_file(local, etat) == OK:
		noeud = document.generate_scene(etat) as Node3D
	if noeud != null:
		var materiaux := _preparer(noeud)
		var images := DecorTuiles.images_glb(local)
		for m: ShaderMaterial in materiaux:
			var nom_materiau := str(m.get_meta("materiau_gltf", ""))
			if images.has(nom_materiau):
				a_texturer[m] = images[nom_materiau]
		for cle: String in images:
			var image: Image = images[cle]
			if not image.has_mipmaps():
				image.generate_mipmaps()
	_verrou.lock()
	_resultats.append({"nom": nom, "noeud": noeud, "a_texturer": a_texturer})
	_verrou.unlock()


## Fil de travail : matériaux du .glb remplacés par ceux du décor ; rend les matériaux créés.
func _preparer(noeud: Node) -> Array[ShaderMaterial]:
	var crees: Array[ShaderMaterial] = []
	for enfant in noeud.get_children():
		crees.append_array(_preparer(enfant))
	var instance := noeud as MeshInstance3D
	if instance == null or instance.mesh == null:
		return crees
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for s in instance.mesh.get_surface_count():
		var ancien := instance.mesh.surface_get_material(s) as BaseMaterial3D
		var nom := ancien.resource_name if ancien != null else ""
		var m := ShaderMaterial.new()
		m.shader = SHADER_MODELE
		m.set_shader_parameter("couleur", ancien.albedo_color if ancien != null else Color.WHITE)
		m.set_shader_parameter("metal", ancien.metallic if ancien != null else 0.0)
		m.set_shader_parameter("avec_texture", 0.0)
		var en_minuscules := nom.to_lower()
		if MOTS_FENETRE.any(func(mot: String) -> bool: return en_minuscules.contains(mot)):
			m.set_shader_parameter("lueur_fenetre", LUEUR_FENETRE)
		m.set_meta("materiau_gltf", nom)
		instance.mesh.surface_set_material(s, m)
		crees.append(m)
	return crees


func _recolter() -> void:
	for id: int in _taches.keys():
		if WorkerThreadPool.is_task_completed(id):
			WorkerThreadPool.wait_for_task_completion(id)
			_taches.erase(id)
	_verrou.lock()
	var faits := _resultats.duplicate()
	_resultats.clear()
	_verrou.unlock()
	for r: Dictionary in faits:
		var noeud: Node3D = r["noeud"]
		var modele: Dictionary = _modeles.get(str(r["nom"]), {})
		if modele.is_empty():
			if noeud != null:
				noeud.free()
			continue
		modele["en_cours"] = false
		if noeud == null:
			push_warning("objets 3D : modèle illisible (%s)" % str(modele["local"]))
			modele["local"] = ""
			continue
		var textures := {}
		for m: ShaderMaterial in r["a_texturer"]:
			var image: Image = r["a_texturer"][m]
			if not textures.has(image):
				textures[image] = ImageTexture.create_from_image(image)
			m.set_shader_parameter("texture_sol", textures[image])
			m.set_shader_parameter("avec_texture", 1.0)
		for m in _materiaux_de(noeud):
			m.set_shader_parameter("nuit", nuit)
			m.set_shader_parameter("clair_de_lune", clair_de_lune)
			_materiaux.append(m)
		modele["gabarit"] = noeud
		_prochain_choix = 0.0


func _materiaux_de(noeud: Node) -> Array[ShaderMaterial]:
	var resultat: Array[ShaderMaterial] = []
	for enfant in noeud.get_children():
		resultat.append_array(_materiaux_de(enfant))
	var instance := noeud as MeshInstance3D
	if instance != null and instance.mesh != null:
		for s in instance.mesh.get_surface_count():
			var m := instance.mesh.surface_get_material(s) as ShaderMaterial
			if m != null:
				resultat.append(m)
	return resultat
