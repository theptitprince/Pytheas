# ETDEL © 2026 — balisage du monde au contrat (0.29.0) : bouées, balises, voyants et feux de balisage.json, modèles de la banque livrée
#
# balisage.json et banque/catalogue.json (docs/30_monde.md § 7.8.5, § 7.9.4, § 7.12.1 ; formats en tête de
# outils/monde_3d/donnees_moteur.py de Monde) : chaque bouée, balise ou voyant porte `modele`, identifiant du catalogue, dont le
# .glb (banque/<chemin>) est lu en cours de partie, sans son nœud « collision-colonly » (aucune physique ici). Un modèle employé
# plusieurs fois n'est lu qu'une fois. Fichiers lus dans un dossier local ou demandés au client réseau, comme les tuiles.
# Place : x, y du monde (Lambert Manche) moins (e, n) du navire joué, soustraction en double à chaque image (racine hors de l'origine
# flottante, comme les tuiles) ; un flottant au niveau de l'eau (Y = 0, origine du modèle à la flottaison), un objet fixe à sa cote
# (au niveau moyen) : Y = cote − (marée + zh), marée au-dessus du ZH. Un voyant est posé au nœud « voyant » du modèle de son support,
# un feu au nœud « feu » ; un feu dont le support n'a pas de modèle ici (amer) est posé à la cote de son foyer.
# Feux : le point lumineux vient de la passerelle (`creer_feu`), qui l'anime avec les siens (rythme, secteur, portée : `feux`).
extends RefCounted

const DecorTuiles := preload("res://poste/vue3d/decor_tuiles.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")
## Codes COLOUR (OHI S-57 éd. 3.1, catalogue des attributs) → noms de Feux.COULEURS.
# shortcut: un feu à plusieurs couleurs (alternatif) prend la première ; à reprendre quand un maître en contient.
const COULEURS_S57 := {1: "blanc", 3: "rouge", 4: "vert", 6: "jaune", 10: "violet"}

## m : portée de rendu d'un feu sans portée dans la source (VALNMR absent). ESTIME : valeurs retenues par ETDEL le 27/11/2026
## pour les feux sans portée de Seine aval (gel 3, point 1), 2 milles pour un feu porté par un flotteur, 4 milles pour un feu fixe.
const PORTEE_DEFAUT_FLOTTANT := 2.0 * Feux.METRES_PAR_MILLE
const PORTEE_DEFAUT_FIXE := 4.0 * Feux.METRES_PAR_MILLE

var parent: Node3D
var racine: Node3D
var dossier_local := ""                 # dossier du monde sur ce PC ; "" : fichiers demandés par `demandeur`
var demandeur := Callable()             # func(chemin: String, sha256: String, taille: int)
var creer_feu := Callable()             # func() -> MeshInstance3D : point lumineux de la passerelle
var maree := 0.0
var zh := 0.0                           # m : cote du ZH au-dessus du niveau moyen (monde.json, niveaux.zh)
## Objets : id_monde → {entree, noeud, modele (instance posée ou null)}.
var objets := {}
## Feux, comme ceux de la passerelle : {feu: Protocole.Feu, noeud, materiau, intensite, sequence}.
var feux: Array[Dictionary] = []
## Position du navire joué à la dernière image (contrôles).
var n := 0.0
var e := 0.0
var _chemins := {}                      # identifiant du modèle → chemin du .glb dans le monde
var _gabarits := {}                     # identifiant du modèle → Node3D lu, caché sous la racine


func _init(noeud: Node3D) -> void:
	parent = noeud


## balisage.json et banque/catalogue.json déjà lus ; `dossier` : dossier local du monde. Rend faux s'ils sont illisibles.
func charger(balisage: Dictionary, catalogue: Dictionary, dossier := "") -> bool:
	vider()
	if int(balisage.get("format", 0)) != 1 or int(catalogue.get("format", 0)) != 1 \
			or typeof(balisage.get("objets")) != TYPE_DICTIONARY or typeof(catalogue.get("modeles")) != TYPE_DICTIONARY:
		return false
	dossier_local = dossier
	racine = Node3D.new()
	racine.name = "DecorBalisage"
	racine.top_level = true
	parent.add_child(racine)
	for id: String in balisage["objets"]:
		var entree: Dictionary = balisage["objets"][id]
		var noeud: Node3D = _feu(id, entree) if entree.has("feu") else Node3D.new()
		noeud.name = id
		objets[id] = {"entree": entree, "noeud": noeud, "modele": null}
	for id: String in objets:
		var entree: Dictionary = objets[id]["entree"]
		if not _porte(entree):
			if entree["flottant"] or _cote(entree) != null:
				racine.add_child(objets[id]["noeud"])
			else:
				push_warning("balisage : %s sans cote ni support à modèle, non posé" % id)
		var modele: Variant = entree.get("modele")
		if modele != null and not _chemins.has(modele):
			if not catalogue["modeles"].has(modele):
				push_warning("balisage : modèle %s absent du catalogue livré" % modele)
				continue
			_chemins[modele] = "banque/" + str(catalogue["modeles"][modele]["chemin"])
			if dossier_local.is_empty():
				if demandeur.is_valid():
					demandeur.call(_chemins[modele], "", 0)
			else:
				recevoir_fichier(_chemins[modele], dossier_local.path_join(_chemins[modele]))
	return true


func vider() -> void:
	for o: Dictionary in objets.values():
		if not (o["noeud"] as Node).is_inside_tree():
			(o["noeud"] as Node).free()       # objet porté dont le support n'a pas encore son modèle
	if racine != null:
		racine.queue_free()
	racine = null
	objets.clear()
	feux.clear()
	_chemins.clear()
	_gabarits.clear()


func regler_maree(hauteur: float) -> void:
	maree = hauteur


## Modèle de la banque reçu (client réseau) ou lu sur place : posé sur chaque objet qui l'emploie, avec ce qu'il porte.
func recevoir_fichier(chemin: String, local: String) -> void:
	var modele: Variant = _chemins.find_key(chemin)
	if racine == null or modele == null or _gabarits.has(modele):
		return
	var gabarit := DecorTuiles.modele_glb(local)
	if gabarit == null:
		push_warning("balisage : modèle illisible (%s)" % local)
		return
	_materiaux(gabarit)
	gabarit.name = "gabarit_%s" % modele
	gabarit.visible = false
	racine.add_child(gabarit)
	_gabarits[modele] = gabarit
	for id: String in objets:
		var o: Dictionary = objets[id]
		if o["entree"].get("modele") != modele:
			continue
		o["modele"] = gabarit.duplicate()
		(o["modele"] as Node3D).visible = true
		(o["noeud"] as Node3D).add_child(o["modele"])
		for porte: Dictionary in objets.values():
			if porte["entree"].get("support") == id and (porte["noeud"] as Node).get_parent() == null:
				var point := (o["modele"] as Node).find_child("feu" if porte["entree"].has("feu") else "voyant", true, false)
				if point != null:
					point.add_child(porte["noeud"])
				else:
					push_warning("balisage : modèle %s sans nœud pour %s" % [modele, porte["noeud"].name])


## Position du navire joué (plan du monde) : chaque objet posé par rapport à lui. À appeler à chaque image.
func mettre_a_jour(n_navire: float, e_navire: float) -> void:
	n = n_navire
	e = e_navire
	if racine == null:
		return
	for o: Dictionary in objets.values():
		var noeud: Node3D = o["noeud"]
		if noeud.get_parent() == racine:
			var entree: Dictionary = o["entree"]
			noeud.position = Vector3(float(entree["x"]) - e, 0.0 if entree["flottant"] else float(_cote(entree)) - (maree + zh),
					-(float(entree["y"]) - n))


## Vrai si l'objet se pose sur le modèle de son support (voyant, feu d'une bouée ou d'une balise de ce fichier).
func _porte(entree: Dictionary) -> bool:
	var support: Variant = entree.get("support")
	return support != null and objets.has(support) and objets[support]["entree"].get("modele") != null


## Cote (m au-dessus du niveau moyen) d'un objet fixe posé pour lui-même : pied d'une balise, foyer d'un feu ; null : inconnue.
static func _cote(entree: Dictionary) -> Variant:
	return entree["feu"].get("cote_foyer") if entree.has("feu") else entree.get("cote")


## Point lumineux d'un feu et son entrée dans `feux` : séquence jouée telle quelle, secteur en relèvements grille.
func _feu(id: String, entree: Dictionary) -> Node3D:
	var donnees: Dictionary = entree["feu"]
	var feu := Protocole.Feu.new()
	feu.nom = id
	feu.n = float(entree["y"])
	feu.e = float(entree["x"])
	var codes: Array = donnees.get("couleur", [])
	feu.couleur = COULEURS_S57.get(int(codes[0]) if not codes.is_empty() else 1, "blanc")
	# Rendu seulement : la portée publiée reste absente sur la carte et l'ECDIS ; un feu sans portée brille quand même.
	var publiee: Variant = donnees.get("portee")
	if publiee != null and float(publiee) > 0.0:
		feu.portee = float(publiee) * Feux.METRES_PAR_MILLE
	else:
		feu.portee = PORTEE_DEFAUT_FLOTTANT if entree["flottant"] else PORTEE_DEFAUT_FIXE
	var secteur: Variant = donnees.get("secteur_grille")
	if typeof(secteur) == TYPE_ARRAY:
		feu.secteurs = [[deg_to_rad(float(secteur[0])), deg_to_rad(float(secteur[1])), feu.couleur]]
	var noeud: MeshInstance3D = creer_feu.call()
	feux.append({"feu": feu, "noeud": noeud, "materiau": noeud.material_override, "intensite": Feux.intensite(feu.portee),
			"sequence": str(donnees.get("sequence", "1")), "exhibition": donnees.get("exhibition")})
	return noeud


## Matériaux du .glb (aplats de la palette, sans texture) remplacés par ceux du décor : courbure de la Terre, lumière du moteur.
static func _materiaux(noeud: Node) -> void:
	for enfant in noeud.get_children():
		_materiaux(enfant)
	var instance := noeud as MeshInstance3D
	if instance == null or instance.mesh == null:
		return
	for s in instance.mesh.get_surface_count():
		var ancien := instance.mesh.surface_get_material(s) as BaseMaterial3D
		var m := ShaderMaterial.new()
		m.shader = SHADER_DECOR
		m.set_shader_parameter("couleur", ancien.albedo_color if ancien != null else Color.WHITE)
		m.set_shader_parameter("rugosite", ancien.roughness if ancien != null else 0.9)
		instance.mesh.surface_set_material(s, m)
