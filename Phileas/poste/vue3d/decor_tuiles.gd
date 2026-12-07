# ETDEL © 2026 — décor 3D réel en tuiles (J11c) : chargement des tuiles glTF du paquet selon la position du navire joué
#
# Index du décor (paquet/decor3d/index.json, construit par l'atelier de zones, pytheas/outils/decor3d_zone.py) :
# tuiles carrées du plan de calcul, chacune en niveaux de détail (.glb, repère relatif au centre de la tuile, Y au
# ZH de la zone), et un « lointain » pour toute la zone. Le poste charge, pour chaque tuile, le niveau le plus fin
# dont `distance_max` couvre la distance horizontale du navire joué au centre de la tuile ; au-delà du dernier niveau,
# la tuile est retirée (le lointain la remplace : ses fragments sous une tuile affichée sont écartés). Niveau de rendu
# « compatibilité » : niveau 0 seulement à moins de DISTANCE_FINE_COMPATIBILITE.
# Chargement hors de l'image : lecture et décodage glTF (GLTFDocument) dans un fil de WorkerThreadPool, au plus
# SIMULTANES à la fois, les plus proches d'abord ; l'ancien niveau reste affiché jusqu'à ce que le nouveau soit prêt.
# Fichiers : lus dans un dossier local (essais, dossier du paquet) ou demandés au client réseau (demander_fichier_paquet,
# réponse fichier_paquet_recu → recevoir_fichier).
# Matériaux : « sol » (terrain, toits) et « rivage » (murs du bord de l'eau) → vue3d/tuiles.gdshader (orthophoto,
# falaises de craie sur les pentes fortes, pierre au bord de l'eau, courbure) ;
# « murs_* » → vue3d/decor.gdshader à fenêtres (éclairées la nuit, comme le décor simple) ; « amer_* » et matériaux des
# modèles tiers → decor.gdshader ou tuiles.gdshader à leur couleur (courbure de la Terre partout). Nœuds
# « feu_obstacle_<portée> » : feux d'obstacle rouges fixes, allumés la nuit par la passerelle (lampes).
# 0.25.0 : tuiles de scène (source autre que « ouvert ») : même rendu que le visualiseur du décor. Sol et ouvrages à couleurs de
# sommets ou atlas (« couleurs_* », « atlas* ») : leur lumière est dans le fichier, aucun éclairage ajouté (tuiles_cuites.gdshader) ;
# objets de modèle : lumière fixe du visualiseur, textures répétées, deux faces (tuiles_modele.gdshader). Aucune ombre portée : la scène n'est pas
# dessinée deux fois. Une scène à un seul niveau reste entière jusqu'à son distance_max.
# 0.28.0 : monde au contrat (docs/30_monde.md § 7.12.1, charger_monde) : tuiles de 1 km en Lambert Manche, (n, e) du navire = (y, x) du
# monde. Par tuile, tous ses .glb (terrain, ouvrages) depuis son coin sud-ouest, sous un même nœud posé à (coin − navire), soustraction
# en double à chaque image (la racine ne suit pas l'origine flottante du parent) ; nœuds « -colonly » retirés (aucune physique ici).
# Cotes au niveau moyen : racine à −(marée + zh), marée au-dessus du ZH et zh = cote du ZH (monde.json, niveaux.zh).
# 0.29.0 : remarquables (amers ; § 7.8.4, format de mobilier.json en tête de outils/monde_3d/generer.py de Monde) : chaque placement
# de la tuile (tuiles[cle]["mobilier"]) est une instance de son modèle (`fichier`, lu une fois quel que soit le nombre de placements),
# enfant de la tuile et retirée avec elle, ses images gardées (remarquable.gdshader).
# Monde en pyramide (index au format 2, docs/30_monde.md § 7.5.3 et § 7.12.1) : une tuile z/x/y par terrain.glb, posée à coins[0]
# (axes Lambert, rien n'est projeté), chargée quand la distance du navire à son quadrilatère est sous le rayon de son niveau.
# Une tuile reste affichée sous les plus fines et en écarte ses fragments par leurs quadrilatères (tuiles.gdshader, `masques`),
# rentrés d'une maille de leur niveau sur les bords sans voisine du même niveau : le terrain fin s'y arrête aux derniers
# centres de ses mailles, la tuile grossière reste visible dans cette bande. Placements de l'index chargés selon leur anneau,
# posés à x, y absolus, indépendamment des tuiles. Grilles altitude.* jamais demandées.
extends RefCounted

const Rendu := preload("res://socle/rendu.gd")
const SHADER_TUILES := preload("res://poste/vue3d/tuiles.gdshader")
const SHADER_CUITES := preload("res://poste/vue3d/tuiles_cuites.gdshader")
const SHADER_MODELE := preload("res://poste/vue3d/tuiles_modele.gdshader")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")
const SHADER_FEU := preload("res://poste/vue3d/feu.gdshader")
const SHADER_REMARQUABLE := preload("res://poste/vue3d/remarquable.gdshader")

## Tuiles chargées en même temps au plus (fils de travail).
const SIMULTANES := 2
## Modèles de remarquables lus en même temps au plus, en plus des tuiles (un fil : le chargement du terrain n'attend pas les modèles,
## ni les modèles le terrain).
const REMARQUABLES_SIMULTANES := 1
## m : au niveau compatibilité, niveau 0 à moins de cette distance seulement (spécification J11c § 2).
const DISTANCE_FINE_COMPATIBILITE := 2000.0
## m : hystérésis des changements de niveau (évite le va-et-vient à la limite).
const HYSTERESIS := 150.0
## s d'horloge entre deux choix des niveaux.
const PERIODE_CHOIX := 0.25
## Budget (µs) par image pour récolter et poser les modèles de remarquables (lus dans un fil), compté depuis le premier de l'image ;
## au-delà le reste attend l'image suivante, un modèle au moins récolté et un posé par image.
# ESTIME : modèle lu 5 ms en moyenne hors écran, 2 fois plus avec fenêtre (diagnostic du 27/11/2026, 149 modèles en 784 ms) ;
# 8 ms laissent l'image sous ~25 ms ; à régler par la mesure.
const BUDGET_REMARQUABLES_US := 8000
## Murs du bord de l'eau (quais, pied des falaises, matériau « rivage ») : pierre et béton (choix de rendu).
const COULEUR_RIVAGE := Color(0.62, 0.6, 0.55)
## Couleur des feux d'obstacle (rouge fixe) et taille apparente (choix de rendu).
const COULEUR_OBSTACLE := Color(1.0, 0.12, 0.08)
const TAILLE_OBSTACLE_PX := 5.0
## Texture du sol au niveau compatibilité : côté maximal (px) gardé en mémoire graphique.
const TEXTURE_MAX_COMPATIBILITE := 1024
## 0.25.0 : textures d'une tuile de scène : côté maximal (px) au niveau compatibilité.
const TEXTURE_MAX_SCENE := 8192
## m : anneau lointain, jusqu'à l'horizon (docs/30_monde.md § 7.5.3) ; monde au format 1 : toutes ses tuiles jusque-là.
const RAYON_LOINTAIN := 40000.0
## m : rayon de chargement d'une tuile selon son niveau z (docs/30_monde.md § 7.5.3).
const RAYONS_NIVEAUX := {9: RAYON_LOINTAIN, 11: RAYON_LOINTAIN, 13: 10000.0, 15: 3000.0, 16: 3000.0}
## m : rayon de chargement d'un placement selon son anneau (docs/30_monde.md § 7.5.3) ; « toujours » : aucun.
const RAYONS_ANNEAUX := {"proche": 3000.0, "moyen": 10000.0, "toujours": INF}
## m : retrait du masque d'une tuile sur un bord sans voisine du même niveau, où son terrain s'arrête aux derniers centres de
## ses mailles. ESTIME : 1,2 maille de son niveau (pas du § 7.5.1 : 5, 10, 50, 200 m ; 16 : aucune grille aujourd'hui, celle du
## 15) ; bande non couverte mesurée sur le monde manche du 17/11/2026 : 5,15 m au plus au bord 15/13, 10,4 m au 13/11, au-delà
## d'une maille sur 1 % des points : une maille juste laisserait un jour de quelques décimètres.
const RETRAITS := {9: 240.0, 11: 60.0, 13: 12.0, 15: 6.0, 16: 6.0}
## Tuiles plus fines masquées au plus sous une tuile (tableau `masques` de tuiles.gdshader : 4 bords chacune).
const MASQUES_MAX := 16
## m : côté des cases où le bâti à distance de visibilité est découpé (`_niveaux_bati`). ESTIME : demi-diagonale horizontale 35 m (6 % de
## la distance de 600 m du détail, un détail d'un pixel à cette distance) pour peu de cases et d'instances par tuile.
const CASE_BATI := 50.0
## m : marge de visibility_range_end du bâti (hystérésis de Godot, sans fondu) ; ESTIME : un à-coup d'affichage au passage de la limite.
const HYSTERESIS_BATI := 10.0

var parent: Node3D
var racine: Node3D
var index := {}
var dossier_local := ""                 # dossier contenant decor3d/ (essais ou paquet lu sur place) ; "" : réseau
var demandeur := Callable()             # func(chemin: String, sha256: String, taille: int)
var maree := 0.0
var monde := {}                         # 0.28.0 : monde.json du monde au contrat ; vide : décor du paquet
var simultanes := SIMULTANES            # 1 au contrôle sans affichage : le rendu factice de --headless ne supporte pas deux fils
var zh := 0.0                           # m : cote du ZH par rapport au zéro des tuiles (0 : décor du paquet, coté au ZH)
var niveau_rendu := Rendu.DEFAUT
## Matériaux à fenêtres et de scène (paramètre « nuit », réglé par la passerelle).
var materiaux_fenetres: Array[ShaderMaterial] = []
## 0.25.0 : dernier réglage de la nuit et du clair de lune (0 à 1), pour les tuiles chargées ensuite.
var nuit := 0.0
var clair_de_lune := 0.0
## Feux d'obstacle : {noeud, materiau, couleur, portee}, comme DecorZone.lampes.
var lampes: Array[Dictionary] = []
## Tuiles : clé « i_j_source » → {entree, voulu, affiche, noeud, en_cours}.
var tuiles := {}
var _taille := 2000.0
var _n_min := 0.0
var _e_min := 0.0
var _colonnes := 0
var _lignes := 0
var _locaux := {}                       # chemin du paquet → chemin local intact
var _demandes := {}                     # chemin du paquet → vrai (demande en cours)
var _taches := {}                       # id de tâche → {cle, niveau, resultat}
var _resultats: Array[Dictionary] = []
var _verrou := Mutex.new()
var _lointain: Node3D
var _materiau_lointain: ShaderMaterial
var _masque_image: Image
var _masque: ImageTexture
var _materiaux_partages := {}           # nom → ShaderMaterial (murs, amers)
var _gabarits := {}                     # monde : chemin du .glb d'un remarquable → Node3D lu, caché sous la racine (null : illisible)
var _prochain_choix := 0.0
var _debut_budget_us := 0               # premier remarquable récolté ou posé dans l'image (0 : aucun encore)
var _recoltes_image := 0                # remarquables récoltés dans l'image
var _poses_image := 0                   # remarquables posés dans l'image
var _traites_image := 0                 # remarquables traités dans l'image (posés, demandés, lancés)
var _synchrone := false                 # --headless : tâches lues dans le fil principal, une par image
var _lances_image := 0                  # tâches lancées dans l'image (fil principal)
var _en_lecture := {}                   # chemin d'un remarquable → vrai : lu dans un fil ou en attente de récolte
var _poser_reste := false               # des remarquables de tuile différés par le budget : _poser à refaire
var _attente := 0                       # tuiles à charger non lancées au dernier choix (fils occupés, fichier attendu)
var _n := NAN
var _e := NAN
var _pyramide := false                  # monde en pyramide (index au format 2)
## Pyramide : placements de l'index, identifiant → {p (entrée de l'index), noeud (instance affichée ou null)}.
var placements := {}
var _racine_placements: Node3D
var _debut_chargement := 0              # ms : chargement du monde en pyramide en cours depuis (0 : fini ; −1 : pas commencé)


func _init(noeud: Node3D) -> void:
	parent = noeud
	niveau_rendu = Rendu.niveau
	# Rendu factice de --headless : ses ressources ne supportent pas deux fils à la fois (erreurs « wrong RID » mesurées le 27/11/2026
	# entre un fil de chargement et le fil principal) : lecture dans le fil principal, une tâche par image (images non représentatives).
	_synchrone = DisplayServer.get_name() == "headless"


## Nouvel index (dictionnaire de decor3d/index.json) ; `dossier` : dossier local qui contient decor3d/ (sinon les
## fichiers sont demandés par `demandeur`). Rend faux si l'index est illisible. `donnees_monde` : voir charger_monde.
func charger_index(donnees: Dictionary, dossier := "", donnees_monde := {}) -> bool:
	vider()
	if int(donnees.get("format", 0)) != 1 or not donnees.has("tuiles"):
		return false
	index = donnees
	monde = donnees_monde
	zh = float(monde.get("niveaux", {}).get("zh", 0.0))
	dossier_local = dossier
	_taille = float(donnees.get("taille_tuile", 2000.0))
	_n_min = float(donnees.get("n_min", 0.0))
	_e_min = float(donnees.get("e_min", 0.0))
	racine = Node3D.new()
	racine.name = "DecorTuiles"
	racine.top_level = not monde.is_empty()     # monde : tuiles posées par rapport au navire (mettre_a_jour)
	racine.position.y = -(maree + zh)
	parent.add_child(racine)
	for entree: Dictionary in donnees["tuiles"]:
		if entree.has("cle"):                  # pyramide : « z_x_y »
			tuiles[entree["cle"]] = {"entree": entree, "voulu": -1, "affiche": -1, "noeud": null, "en_cours": -1}
			continue
		var cle := "%d_%d_%s" % [int(entree["i"]), int(entree["j"]), str(entree.get("source", "ouvert"))]
		tuiles[cle] = {"entree": entree, "voulu": -1, "affiche": -1, "noeud": null, "en_cours": -1}
		_colonnes = maxi(_colonnes, int(entree["j"]) + 1)
		_lignes = maxi(_lignes, int(entree["i"]) + 1)
	if monde.is_empty():                        # monde : ni lointain ni masque (i, j comptés en kilomètres du plan)
		_masque_image = Image.create(maxi(_colonnes, 1), maxi(_lignes, 1), false, Image.FORMAT_R8)
		_masque_image.fill(Color(0, 0, 0))
		_masque = ImageTexture.create_from_image(_masque_image)
	_creer_materiaux()
	var lointain: Variant = donnees.get("lointain")
	if typeof(lointain) == TYPE_DICTIONARY:
		_obtenir(str(lointain["chemin"]), str(lointain.get("sha256", "")), int(lointain.get("taille", 0)))
	_n = NAN
	return true


## 0.28.0 : monde au contrat : `donnees_monde` = monde.json, `index_tuiles` = tuiles/index.json ; `dossier` : dossier local
## du monde (sinon les fichiers, chemins relatifs à ce dossier, sont demandés par `demandeur`). Rend faux si illisible.
func charger_monde(donnees_monde: Dictionary, index_tuiles: Dictionary, dossier := "") -> bool:
	if int(index_tuiles.get("format", 0)) == 2:
		return _charger_pyramide(donnees_monde, index_tuiles, dossier)
	var niveaux: Variant = index_tuiles.get("niveaux")
	if int(donnees_monde.get("format", 0)) != 1 or int(index_tuiles.get("format", 0)) != 1 \
			or typeof(niveaux) != TYPE_DICTIONARY or (niveaux as Dictionary).is_empty():
		return false
	var taille := 0
	for nom: String in niveaux:
		taille = nom.to_int() if taille == 0 else mini(taille, nom.to_int())
	var entrees := []
	for t: Dictionary in niveaux[str(taille)]:
		var chemins: Array = []
		for fichier: String in t.get("fichiers", []):
			if fichier.ends_with(".glb") or fichier == "mobilier.json":
				chemins.append("tuiles/%s/%s" % [t["dossier"], fichier])
		chemins.sort_custom(func(a: String, b: String) -> bool: return a.ends_with(".glb") and not b.ends_with(".glb"))
		if chemins.is_empty() or not str(chemins[0]).ends_with(".glb"):
			continue
		# Coin sud-ouest (e_0, n_0) et centre (e_c, n_c) en double ; i vers l'Est, j vers le Nord (§ 7.5.2).
		entrees.append({"i": int(t["i"]), "j": int(t["j"]), "source": str(t.get("source", "base")),
				"e_0": float(t["i"]) * taille, "n_0": float(t["j"]) * taille,
				"e_c": (float(t["i"]) + 0.5) * taille, "n_c": (float(t["j"]) + 0.5) * taille,
				"niveaux": [{"chemin": chemins[0], "autres": chemins.slice(1), "distance_max": RAYON_LOINTAIN}]})
	return charger_index({"format": 1, "tuiles": entrees, "taille_tuile": taille}, dossier, donnees_monde)


## Monde en pyramide (index au format 2, docs/30_monde.md § 7.12.1) : une entrée par tuile à terrain.glb (une tuile d'eau n'a
## que sa grille), quadrilatère `coins` relatif à coins[0] (origine de ses fichiers), retrait du masque par bord (sud, est,
## nord, ouest : y croît vers le Sud) ; placements gardés pour _choisir_placements.
func _charger_pyramide(donnees_monde: Dictionary, index_tuiles: Dictionary, dossier: String) -> bool:
	if int(donnees_monde.get("format", 0)) != 1 or typeof(index_tuiles.get("tuiles")) != TYPE_ARRAY:
		return false
	var entrees := []
	var presentes := {}
	for t: Dictionary in index_tuiles["tuiles"]:
		var fichiers: Array = t.get("fichiers", [])
		if not fichiers.has("terrain.glb"):     # cherché dans la liste : l'ordre n'est pas un contrat de lecture
			continue
		var z := int(t["z"])
		var dossier_tuile := "tuiles/%d/%d/%d/" % [z, int(t["x"]), int(t["y"])]
		var autres: Array = []
		for fichier: String in fichiers:
			if fichier.ends_with(".glb") and fichier != "terrain.glb":
				autres.append(dossier_tuile + fichier)
		var coins: Array = t["coins"]
		var e_0 := float(coins[0][0])
		var n_0 := float(coins[0][1])
		var quad := PackedVector2Array()
		for coin: Array in coins:
			quad.append(Vector2(float(coin[0]) - e_0, float(coin[1]) - n_0))   # différence en double, puis float
		var cle := "%d_%d_%d" % [z, int(t["x"]), int(t["y"])]
		presentes[cle] = true
		entrees.append({"cle": cle, "z": z, "x": int(t["x"]), "y": int(t["y"]), "e_0": e_0, "n_0": n_0, "quad": quad,
				"niveaux": [{"chemin": dossier_tuile + "terrain.glb", "autres": autres,
						"distance_max": float(RAYONS_NIVEAUX.get(z, RAYON_LOINTAIN))}]})
	for entree: Dictionary in entrees:
		var retraits := PackedFloat32Array()
		for voisine: Vector2i in [Vector2i(0, 1), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, 0)]:
			var cle := "%d_%d_%d" % [entree["z"], int(entree["x"]) + voisine.x, int(entree["y"]) + voisine.y]
			retraits.append(0.0 if presentes.has(cle) else float(RETRAITS.get(int(entree["z"]), 0.0)))
		entree["retraits"] = retraits
	if not charger_index({"format": 1, "tuiles": entrees}, dossier, donnees_monde):
		return false
	_pyramide = true
	_debut_chargement = -1                  # posé au premier mettre_a_jour : la vue cachée n'appelle pas
	_racine_placements = Node3D.new()
	_racine_placements.name = "Placements"
	racine.add_child(_racine_placements)
	var donnees: Variant = index_tuiles.get("placements", {})
	if typeof(donnees) == TYPE_DICTIONARY:
		for id: String in donnees:
			placements[id] = {"p": donnees[id], "noeud": null}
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
	if racine != null:
		racine.queue_free()
	racine = null
	_lointain = null
	_racine_placements = null
	_pyramide = false
	_debut_chargement = 0
	placements.clear()
	tuiles.clear()
	lampes.clear()
	materiaux_fenetres.clear()
	_materiaux_partages.clear()
	_gabarits.clear()
	_en_lecture.clear()
	_locaux.clear()
	_demandes.clear()
	index = {}
	monde = {}
	zh = 0.0
	_masque_image = null
	_masque = null
	_colonnes = 0
	_lignes = 0


func regler_maree(hauteur: float) -> void:
	maree = hauteur
	if racine != null:
		racine.position.y = -(maree + zh)
		_caler_flottants()


## flottants.glb est coté depuis l'eau (Monde, generer.py : catégorie « flottant », 0 = flottaison, pontons et coffres) ; HYPOTHESE : cette
## référence est la même pour tous ses objets. Son nœud compense la racine (−(marée + zh)) : y global constant, comme le balisage.
func _caler_flottants() -> void:
	for t: Dictionary in tuiles.values():
		var noeud: Node3D = t["noeud"]
		var flottants := noeud.get_node_or_null("Flottants") as Node3D if noeud != null else null
		if flottants != null:
			flottants.position.y = maree + zh


## 0.25.0 : clair de lune (0 à 1) sur les matériaux de scène, dont la lumière n'est pas celle du moteur.
func regler_lune(valeur: float) -> void:
	clair_de_lune = valeur
	for m in materiaux_fenetres:
		if m.has_meta("recoit_nuit"):
			m.set_shader_parameter("clair_de_lune", valeur)


## Vrai si le point (n, e) du plan est sous une tuile du décor ouvert (décor simple à y retirer).
func sous_tuile(n: float, e: float) -> bool:
	if index.is_empty():
		return false
	if _pyramide:                           # quadrilatères des tuiles affichées
		for t: Dictionary in tuiles.values():
			var entree: Dictionary = t["entree"]
			if t["noeud"] != null and Geometry2D.is_point_in_polygon(
					Vector2(e - float(entree["e_0"]), n - float(entree["n_0"])), entree["quad"]):
				return true
		return false
	var i := int(floor((n - _n_min) / _taille))
	var j := int(floor((e - _e_min) / _taille))
	return tuiles.has("%d_%d_ouvert" % [i, j])


## Éléments du décor simple que les tuiles remplacent (index « remplace »).
func remplaces() -> PackedStringArray:
	return PackedStringArray(index.get("remplace", []))


## 0.25.0 : emprises des scènes assemblées (index « emprises_scene », rectangles de sommets (n, e)), dans le plan (X, Z) = (e, −n).
func emprises_scene() -> Array[Rect2]:
	var rectangles: Array[Rect2] = []
	for sommets: Array in index.get("emprises_scene", []):
		var boite := Rect2(Vector2(float(sommets[0][1]), -float(sommets[0][0])), Vector2.ZERO)
		for sommet: Array in sommets:
			boite = boite.expand(Vector2(float(sommet[1]), -float(sommet[0])))
		rectangles.append(boite)
	return rectangles


## Fichier du paquet reçu (client réseau) ou lu sur place : chemin local intact.
func recevoir_fichier(chemin: String, local: String) -> void:
	if index.is_empty():
		return
	_locaux[chemin] = local
	_demandes.erase(chemin)
	if chemin == _chemin_lointain() and _lointain == null:
		_lancer("", -1, local)
	if chemin.begins_with("remarquables/"):     # monde : modèle attendu par les tuiles déjà affichées, posé sous le budget
		_poser_reste = true
	_n = NAN                            # nouveau choix des niveaux à la prochaine image


## Position du navire joué (plan de calcul) : choix des niveaux, chargements, retraits ; résultats des fils de travail
## ajoutés à la scène. À appeler à chaque image.
func mettre_a_jour(n: float, e: float, maintenant: float) -> void:
	if index.is_empty():
		return
	if _debut_chargement < 0:
		_debut_chargement = Time.get_ticks_msec()
	_debut_budget_us = 0
	_recoltes_image = 0
	_poses_image = 0
	_traites_image = 0
	_lances_image = 0
	_recolter()
	if not monde.is_empty():
		for t: Dictionary in tuiles.values():
			if t["noeud"] != null:
				_placer(t["noeud"], t["entree"], n, e)
		for pl: Dictionary in placements.values():
			if pl["noeud"] != null:
				_placer_placement(pl["noeud"], pl["p"], n, e)
	if maintenant < _prochain_choix and not is_nan(_n):
		return
	_prochain_choix = maintenant + PERIODE_CHOIX
	if _poser_reste:
		_poser_reste = false
		for t: Dictionary in tuiles.values():
			if t["noeud"] != null:
				_poser(t)
	_n = n
	_e = e
	var candidats: Array = []
	for cle: String in tuiles:
		var t: Dictionary = tuiles[cle]
		var entree: Dictionary = t["entree"]
		var d := distance_quadrilatere(Vector2(e - float(entree["e_0"]), n - float(entree["n_0"])), entree["quad"]) \
				if _pyramide else Vector2(float(entree["e_c"]) - e, float(entree["n_c"]) - n).length()
		var voulu := niveau_voulu(entree["niveaux"], d, int(t["affiche"]), niveau_rendu)
		t["voulu"] = voulu
		if voulu < 0:
			if t["noeud"] != null:
				_retirer(cle)
			continue
		if voulu != int(t["affiche"]) and int(t["en_cours"]) != voulu:
			candidats.append([d, cle, voulu, int(entree.get("z", 0))])
	# Les plus proches d'abord ; à égalité (navire dans plusieurs tuiles), la plus grossière, qui couvre le plus.
	candidats.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0] or (a[0] == b[0] and a[3] < b[3]))
	_attente = candidats.size()
	# Tuiles d'abord (terrain), les modèles des remarquables dans les fils restés libres.
	for c: Array in candidats:
		if _en_cours(false) >= simultanes or (_synchrone and _lances_image > 0):
			break
		if _budget_epuise() and c != candidats[0]:
			_prochain_choix = 0.0               # demandes des fichiers (≈ 4 ms par tuile mesuré le 27/11/2026) : la suite à l'image suivante
			break
		var t: Dictionary = tuiles[c[1]]
		var niveau: Dictionary = t["entree"]["niveaux"][c[2]]
		var local := _obtenir(str(niveau["chemin"]), str(niveau.get("sha256", "")), int(niveau.get("taille", 0)))
		var autres := PackedStringArray()           # monde : autres fichiers de la tuile (ouvrages, mobilier)
		for chemin: String in niveau.get("autres", []):
			autres.append(_obtenir(chemin, "", 0))
		if not local.is_empty() and not autres.has(""):
			_lancer(c[1], c[2], local, autres)
			_attente -= 1
	if _pyramide:
		_attente += _choisir_placements(n, e)
		# Mesure du premier chargement autour du navire (avant sa position, aucune tuile n'est voulue).
		if _debut_chargement > 0 and _taches.is_empty() and _resultats.is_empty() and _attente == 0 and not _par_niveau().is_empty():
			print("PHILEAS décor : tuiles affichées par niveau %s, %d placements, chargés en %.1f s" % [_par_niveau(),
					placements.values().filter(func(pl: Dictionary) -> bool: return pl["noeud"] != null).size(),
					(Time.get_ticks_msec() - _debut_chargement) / 1000.0])
			_debut_chargement = 0


## Monde : tuile posée par son coin sud-ouest par rapport au navire ; soustraction en double avant le Vector3.
static func _placer(noeud: Node3D, entree: Dictionary, n: float, e: float) -> void:
	noeud.position = Vector3(float(entree["e_0"]) - e, 0.0, -(float(entree["n_0"]) - n))


## Distance (m) du point `p` au quadrilatère convexe `quad` (même repère) ; 0 dedans.
static func distance_quadrilatere(p: Vector2, quad: PackedVector2Array) -> float:
	if Geometry2D.is_point_in_polygon(p, quad):
		return 0.0
	var d := INF
	for k in quad.size():
		d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, quad[k], quad[(k + 1) % quad.size()])))
	return d


## Pyramide : placement posé à x, y absolus (m Lambert) par rapport au navire, pied à sa cote ; soustraction en double.
static func _placer_placement(noeud: Node3D, p: Dictionary, n: float, e: float) -> void:
	noeud.position = Repere.position_godot(float(p["y"]) - n, float(p["x"]) - e, -float(p["cote"]))


## Pyramide : placements chargés selon leur anneau (RAYONS_ANNEAUX, hystérésis HYSTERESIS), indépendamment des tuiles ; façade
## (−Z) au cap grille `rotation_deg`, pied à `cote` (au NM, comme ceux de mobilier.json). Rend le nombre de modèles attendus.
func _choisir_placements(n: float, e: float) -> int:
	var attendus := 0
	for id: String in placements:
		var pl: Dictionary = placements[id]
		var p: Dictionary = pl["p"]
		var d := Vector2(float(p["x"]) - e, float(p["y"]) - n).length()
		var rayon := float(RAYONS_ANNEAUX.get(str(p.get("anneau", "")), RAYONS_ANNEAUX["proche"]))
		if pl["noeud"] != null and d > rayon + HYSTERESIS:
			(pl["noeud"] as Node).queue_free()
			pl["noeud"] = null
		elif pl["noeud"] == null and d <= rayon and not str(p.get("fichier", "")).is_empty():
			if _differer(str(p["fichier"])):
				attendus += 1
				_prochain_choix = 0.0       # le reste à l'image suivante
				continue
			var gabarit := _gabarit(str(p["fichier"]))
			if gabarit == null:
				attendus += int(not _gabarits.has(str(p["fichier"])))   # illisible : rien n'est attendu
				continue
			var instance := gabarit.duplicate() as Node3D
			instance.name = id
			instance.basis = Repere.basis_godot(deg_to_rad(float(p["rotation_deg"])), 0.0, 0.0)
			instance.visible = true
			_placer_placement(instance, p, n, e)
			_racine_placements.add_child(instance)
			pl["noeud"] = instance
			_poses_image += 1
	return attendus


## Vrai si le budget des remarquables de l'image est dépassé ; le premier appel de l'image en démarre le compte.
func _budget_epuise() -> bool:
	var t := Time.get_ticks_usec()
	if _debut_budget_us == 0:
		_debut_budget_us = t
	return t - _debut_budget_us > BUDGET_REMARQUABLES_US


## Tâches en cours : modèles de remarquables (vrai) ou tuiles et lointain (faux).
func _en_cours(remarquables: bool) -> int:
	var nombre := 0
	for tache: Dictionary in _taches.values():
		nombre += int(str(tache["cle"]).begins_with(REMARQUABLE) == remarquables)
	return nombre


## Vrai si ce remarquable attend l'image suivante (budget dépassé) ; un traité au moins par image, et un posé si son modèle est lu.
func _differer(chemin: String) -> bool:
	if _budget_epuise() and _traites_image > 0 and not (_poses_image == 0 and _gabarits.get(chemin) != null):
		return true
	_traites_image += 1
	return false


## Modèle d'un remarquable lu une fois, caché sous la racine, à dupliquer ; null s'il n'est pas encore là (demandé, lu dans un fil,
## fils occupés) ou illisible.
func _gabarit(chemin: String) -> Node3D:
	if _gabarits.has(chemin):
		return _gabarits[chemin]
	if _en_lecture.has(chemin) or _en_cours(true) >= REMARQUABLES_SIMULTANES or (_synchrone and _lances_image > 0):
		return null
	var local := _obtenir(chemin, "", 0)
	if local.is_empty():
		return null
	var bati: Variant = monde.get("bati", {})
	var noeuds: Variant = bati.get("noeuds", {}) if typeof(bati) == TYPE_DICTIONARY else {}
	_en_lecture[chemin] = true
	_lancer(REMARQUABLE + chemin, -1, local, PackedStringArray(), noeuds if typeof(noeuds) == TYPE_DICTIONARY else {})   # lu seulement
	return null


const REMARQUABLE := "remarquable:"     # préfixe de la clé de tâche d'un modèle de remarquable


## Niveau voulu d'une tuile à la distance `d` (m) : le plus fin dont distance_max couvre d (hystérésis de HYSTERESIS
## autour des limites du niveau affiché) ; −1 : au-delà du dernier niveau. Compatibilité : niveau 0 à moins de
## DISTANCE_FINE_COMPATIBILITE.
static func niveau_voulu(niveaux: Array, d: float, affiche: int, rendu: String) -> int:
	for k in niveaux.size():
		var limite := float(niveaux[k]["distance_max"])
		if k == 0 and rendu == Rendu.COMPATIBILITE and niveaux.size() > 1:
			limite = minf(limite, DISTANCE_FINE_COMPATIBILITE)   # 0.25.0 : une scène à niveau unique n'a pas de niveau plus léger
		if affiche >= 0 and k < affiche:
			limite -= HYSTERESIS             # passer à plus fin : un peu plus près
		elif affiche >= 0 and k == affiche:
			limite += HYSTERESIS             # garder le niveau affiché : un peu plus loin
		if d <= limite:
			return k
	return -1


func _chemin_lointain() -> String:
	var lointain: Variant = index.get("lointain")
	return str(lointain["chemin"]) if typeof(lointain) == TYPE_DICTIONARY else ""


func _obtenir(chemin: String, sha256: String, taille: int) -> String:
	if _locaux.has(chemin):
		return _locaux[chemin]
	if not dossier_local.is_empty():
		var local := dossier_local.path_join(chemin)
		if FileAccess.file_exists(local):
			_locaux[chemin] = local
			if chemin == _chemin_lointain() and _lointain == null:
				_lancer("", -1, local)
			return local
	if demandeur.is_valid() and not _demandes.has(chemin):
		_demandes[chemin] = true
		demandeur.call(chemin, sha256, taille)
	return ""


func _lancer(cle: String, niveau: int, local: String, autres := PackedStringArray(), distances := {}) -> void:
	for id: int in _taches:
		if _taches[id]["cle"] == cle and _taches[id]["niveau"] == niveau:
			return
	if tuiles.has(cle):
		tuiles[cle]["en_cours"] = niveau
	var tache := {"cle": cle, "niveau": niveau, "local": local, "autres": autres, "distances": distances}
	_lances_image += 1
	if _synchrone:
		_charger(tache)                         # résultat récolté à l'image suivante, comme celui d'un fil
		return
	var id := WorkerThreadPool.add_task(_charger.bind(tache))
	_taches[id] = tache


## Fil de travail : lecture du .glb, scène, matériaux remplacés (rien n'est encore dans l'arbre).
## Les images du .glb ne passent pas par GLTFDocument (texture créée hors du fil principal : sans effet au moteur
## Compatibility) : les images sont lues ici (JPEG ou PNG du morceau binaire), réduites au besoin, leurs mipmaps
## calculées, et les textures ne sont créées que dans le fil principal (_recolter).
func _charger(tache: Dictionary) -> void:
	if str(tache["cle"]).begins_with(REMARQUABLE):
		var lu := _remarquable(str(tache["local"]), tache["distances"])
		_verrou.lock()
		_resultats.append({"tache": tache, "noeud": lu[0], "a_texturer": lu[1]})
		_verrou.unlock()
		return
	var noeud := _scene_glb(str(tache["local"]))
	var a_texturer := {}
	if noeud != null and not monde.is_empty():
		noeud = _assembler_monde(noeud, tache)
	if noeud != null:
		# Monde : maquette éclairée par le moteur, comme le décor ouvert.
		var ouvert := str(tache["cle"]).ends_with("_ouvert") or not monde.is_empty()
		var materiaux := _preparer(noeud, str(tache["cle"]).is_empty(), ouvert)
		if not materiaux.is_empty():
			var images := images_glb(str(tache["local"]))
			for m: ShaderMaterial in materiaux:
				var nom := str(m.get_meta("materiau_gltf", ""))
				if images.has(nom):
					a_texturer[m] = images[nom]
			for nom_image: String in images:
				var image: Image = images[nom_image]
				if image.has_mipmaps():
					continue
				var plafond := TEXTURE_MAX_COMPATIBILITE if ouvert else TEXTURE_MAX_SCENE
				if niveau_rendu == Rendu.COMPATIBILITE and maxi(image.get_width(), image.get_height()) > plafond:
					image.resize(plafond, plafond, Image.INTERPOLATE_LANCZOS)
				image.generate_mipmaps()
	_verrou.lock()
	_resultats.append({"tache": tache, "noeud": noeud, "a_texturer": a_texturer})
	_verrou.unlock()


static func _scene_glb(chemin: String) -> Node3D:
	var document := GLTFDocument.new()
	var etat := GLTFState.new()
	etat.handle_binary_image = GLTFState.HANDLE_BINARY_DISCARD_TEXTURES
	if document.append_from_file(chemin, etat) != OK:
		return null
	return document.generate_scene(etat) as Node3D


## Modèle d'une banque (balisage, remarquables) : son .glb sans le nœud « -colonly » (aucune physique ici) ; null : illisible.
static func modele_glb(chemin: String) -> Node3D:
	var modele := _scene_glb(chemin)
	if modele != null:
		for collision in modele.find_children("*-colonly", "", true, false):
			collision.get_parent().remove_child(collision)
			collision.free()
	return modele


## Fil principal, monde : remarquables de la tuile affichée, une instance par placement de son mobilier.json, nommée par son id_monde,
## enfant de la tuile (même origine flottante, même marée, retirée avec elle) : pied du modèle au point et à la cote, façade (−Z) au
## cap grille `rotation_deg`. Un modèle qui n'est pas encore là est demandé : ses placements sont posés à sa réception.
func _poser(t: Dictionary) -> void:
	var tuile: Node3D = t["noeud"]
	for p: Dictionary in t.get("mobilier", []):
		var chemin := str(p.get("fichier", ""))     # sans `fichier` (monde d'avant les remarquables) : aucun modèle livré, rien à poser
		if chemin.is_empty() or tuile.has_node(str(p["id_monde"])):
			continue
		if _differer(chemin):
			_poser_reste = true
			_prochain_choix = 0.0
			return
		var gabarit := _gabarit(chemin)
		if gabarit != null:
			var instance := gabarit.duplicate() as Node3D
			instance.name = str(p["id_monde"])
			instance.transform = Repere.transform_godot(float(p["position"][1]), float(p["position"][0]), -float(p["cote"]),
					deg_to_rad(float(p["rotation_deg"])), 0.0, 0.0)
			instance.visible = true
			tuile.add_child(instance)
			_poses_image += 1


## Fil de travail : modèle d'un remarquable, caché, à dupliquer : matériaux du .glb remplacés par remarquable.gdshader, à leur couleur,
## leur rugosité, leur métal ; rend [modèle ou null, matériau → image (mipmaps calculées)], textures créées à la récolte (_recolter).
static func _remarquable(local: String, distances := {}) -> Array:
	var modele := modele_glb(local)
	if modele == null:
		return [null, {}]
	var images := images_glb(local)
	var a_texturer := {}
	for instance: MeshInstance3D in modele.find_children("*", "MeshInstance3D", true, false):
		for s in instance.mesh.get_surface_count():
			var ancien := instance.mesh.surface_get_material(s) as BaseMaterial3D
			var m := ShaderMaterial.new()
			m.shader = SHADER_REMARQUABLE
			if ancien != null:
				m.set_shader_parameter("couleur", ancien.albedo_color)
				m.set_shader_parameter("rugosite", ancien.roughness)
				m.set_shader_parameter("metal", ancien.metallic)
				var image: Image = images.get(ancien.resource_name)
				if image != null:
					if not image.has_mipmaps():
						image.generate_mipmaps()
					a_texturer[m] = image
			instance.mesh.surface_set_material(s, m)
	_niveaux_bati(modele, distances)
	modele.visible = false
	return [modele, a_texturer]


## Niveaux de détail du bâti (monde.json, `bati.noeuds` : nom du nœud → distance en m au-delà de laquelle il est caché, null : jamais).
## Godot juge visibility_range_end depuis le centre de la boîte du nœud (non vérifiable sans fenêtre : le rendu factice de --headless ne
## cull pas) et un nœud couvre toute la tuile (jusqu'à 2,3 km au niveau 13) : chaque nœud à distance est donc découpé en cases de
## CASE_BATI m, une instance par case, posée à son centre (origine = centre de la boîte : même mesure quelle que soit la lecture de
## Godot), cachée à `distance` du centre : l'écart à la distance de chaque triangle est d'une demi-diagonale au plus (≈ 40 m pour
## 600 m, un détail d'un pixel) ; à 500 m d'un triangle sa case est affichée, à 700 m elle est cachée.
static func _niveaux_bati(modele: Node3D, distances: Dictionary) -> void:
	for nom: String in distances:
		var fin: Variant = distances[nom]
		var noeud := modele.get_node_or_null(nom) as MeshInstance3D
		if (typeof(fin) != TYPE_FLOAT and typeof(fin) != TYPE_INT) or noeud == null or noeud.mesh == null:
			continue
		var parent := noeud.get_parent()
		for case_bati: MeshInstance3D in _cases(noeud, CASE_BATI):
			case_bati.visibility_range_end = float(fin)
			case_bati.visibility_range_end_margin = HYSTERESIS_BATI
			parent.add_child(case_bati)
		parent.remove_child(noeud)
		noeud.free()


## Cases carrées de `cote` m (plan horizontal du nœud : X, Z) d'un nœud maillé : un MeshInstance3D par case non vide, ses sommets
## ramenés au centre de leur boîte, matériaux copiés. Surface sans index : gardée entière dans la case de son premier sommet.
static func _cases(noeud: MeshInstance3D, cote: float) -> Array[MeshInstance3D]:
	var par_case := {}           # (i, j) → {surface → liste de sommets d'indices}
	var mesh := noeud.mesh
	var surfaces_mesh := []                  # surface → tableaux, lus une fois
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s)
		surfaces_mesh.append(a)
		var sommets: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		if indices.is_empty():
			indices = PackedInt32Array(range(sommets.size()))
		for t in range(0, indices.size() - 2, 3):
			var c := (sommets[indices[t]] + sommets[indices[t + 1]] + sommets[indices[t + 2]]) / 3.0
			var k := Vector2i(floori(c.x / cote), floori(c.z / cote))
			if not par_case.has(k):
				par_case[k] = {}
			if not par_case[k].has(s):
				par_case[k][s] = []                  # Array : ajout en place (un Packed*Array du dictionnaire serait recopié)
			par_case[k][s].append_array([indices[t], indices[t + 1], indices[t + 2]])
	var resultat: Array[MeshInstance3D] = []
	for k: Vector2i in par_case:
		var nouveau := ArrayMesh.new()
		var boite := AABB()
		var premiere := true
		for s: int in par_case[k]:
			var origine: PackedVector3Array = surfaces_mesh[s][Mesh.ARRAY_VERTEX]
			for i: int in par_case[k][s]:
				var v := origine[i]
				boite = AABB(v, Vector3.ZERO) if premiere else boite.expand(v)
				premiere = false
		var centre := boite.get_center()
		var surfaces: Array = par_case[k].keys()
		for s: int in surfaces:
			var a: Array = surfaces_mesh[s]
			var liste: Array = par_case[k][s]
			var neuf := []
			neuf.resize(Mesh.ARRAY_MAX)
			var table := {}
			var indices_neufs := PackedInt32Array()
			var sommets := PackedVector3Array()
			var normales := PackedVector3Array()
			var uv := PackedVector2Array()
			var couleurs := PackedColorArray()
			var origine_s: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var origine_n: Variant = a[Mesh.ARRAY_NORMAL]
			var origine_uv: Variant = a[Mesh.ARRAY_TEX_UV]
			var origine_c: Variant = a[Mesh.ARRAY_COLOR]
			for i: int in liste:
				if not table.has(i):
					table[i] = sommets.size()
					sommets.append(origine_s[i] - centre)
					if origine_n != null:
						normales.append(origine_n[i])
					if origine_uv != null:
						uv.append(origine_uv[i])
					if origine_c != null:
						couleurs.append(origine_c[i])
				indices_neufs.append(table[i])
			neuf[Mesh.ARRAY_VERTEX] = sommets
			neuf[Mesh.ARRAY_INDEX] = indices_neufs
			if origine_n != null:
				neuf[Mesh.ARRAY_NORMAL] = normales
			if origine_uv != null:
				neuf[Mesh.ARRAY_TEX_UV] = uv
			if origine_c != null:
				neuf[Mesh.ARRAY_COLOR] = couleurs
			nouveau.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, neuf)
			nouveau.surface_set_material(nouveau.get_surface_count() - 1, mesh.surface_get_material(s))
		var instance := MeshInstance3D.new()
		instance.name = "%s_%d_%d" % [noeud.name, k.x, k.y]
		instance.mesh = nouveau
		instance.transform = noeud.transform * Transform3D(Basis.IDENTITY, centre)
		instance.cast_shadow = noeud.cast_shadow
		resultat.append(instance)
	return resultat


## Fil de travail, monde : les .glb de la tuile sous un même nœud, sans leurs « -colonly » (collisions simplifiées que
## GLTFDocument rend en maillages ordinaires) ; placements de mobilier.json rangés dans la tâche.
static func _assembler_monde(premier: Node3D, tache: Dictionary) -> Node3D:
	var tuile := Node3D.new()
	tuile.add_child(premier)
	for autre: String in tache["autres"]:
		if autre.ends_with(".glb"):
			var scene := _scene_glb(autre)
			if scene == null:
				push_warning("décor 3D : fichier illisible (%s)" % autre)
			else:
				if autre.ends_with("flottants.glb"):
					scene.name = "Flottants"
				tuile.add_child(scene)
		else:
			var mobilier: Variant = JSON.parse_string(FileAccess.get_file_as_string(autre))
			if typeof(mobilier) == TYPE_DICTIONARY and int(mobilier.get("format", 0)) == 1:
				tache["mobilier"] = mobilier.get("placements", [])
	for collision in tuile.find_children("*-colonly", "", true, false):
		collision.get_parent().remove_child(collision)
		collision.free()
	return tuile


## Images de couleur des matériaux d'un .glb (morceaux JSON et BIN, spécification glTF 2.0) : nom du matériau → Image
## (une image partagée par plusieurs matériaux n'est décodée qu'une fois).
static func images_glb(chemin: String) -> Dictionary:
	var resultat := {}
	var octets := FileAccess.get_file_as_bytes(chemin)
	if octets.size() < 28 or octets.slice(0, 4).get_string_from_ascii() != "glTF":
		return resultat
	var longueur_json := octets.decode_u32(12)
	var doc: Variant = JSON.parse_string(octets.slice(20, 20 + longueur_json).get_string_from_utf8())
	if typeof(doc) != TYPE_DICTIONARY or not (doc as Dictionary).has("images"):
		return resultat
	var debut_bin := 20 + longueur_json + 8
	var decodees := {}
	for materiau: Dictionary in doc.get("materials", []):
		var pbr: Dictionary = materiau.get("pbrMetallicRoughness", {})
		if not pbr.has("baseColorTexture"):
			continue
		var texture: Dictionary = doc["textures"][int(pbr["baseColorTexture"]["index"])]
		if not texture.has("source"):
			continue
		var k := int(texture["source"])
		if not decodees.has(k):
			var im: Dictionary = doc["images"][k]
			if not im.has("bufferView"):
				continue
			var vue: Dictionary = doc["bufferViews"][int(im["bufferView"])]
			var a := debut_bin + int(vue.get("byteOffset", 0))
			var donnees := octets.slice(a, a + int(vue["byteLength"]))
			var image := Image.new()
			var erreur := image.load_png_from_buffer(donnees) if str(im.get("mimeType", "")) == "image/png" \
					else image.load_jpg_from_buffer(donnees)
			decodees[k] = image if erreur == OK else null
		if decodees[k] != null:
			resultat[str(materiau.get("name", ""))] = decodees[k]
	return resultat


func _recolter() -> void:
	for id: int in _taches.keys():
		if WorkerThreadPool.is_task_completed(id):
			WorkerThreadPool.wait_for_task_completion(id)
			_taches.erase(id)
	_verrou.lock()
	var faits := _resultats.duplicate()
	_resultats.clear()
	_verrou.unlock()
	var reportes: Array[Dictionary] = []
	for r: Dictionary in faits:
		var tache: Dictionary = r["tache"]
		var noeud: Node3D = r["noeud"]
		var remarquable := str(tache["cle"]).begins_with(REMARQUABLE)
		if remarquable and racine != null:
			if _budget_epuise() and _recoltes_image > 0:
				reportes.append(r)              # budget de l'image dépassé : à l'image suivante
				continue
			_recoltes_image += 1
		if noeud != null:
			var textures := {}
			for m: ShaderMaterial in r["a_texturer"]:
				var image: Image = r["a_texturer"][m]
				if not textures.has(image):
					textures[image] = ImageTexture.create_from_image(image)
				m.set_shader_parameter("texture_sol", textures[image])
				m.set_shader_parameter("avec_texture", 1.0)
		var cle := str(tache["cle"])
		if racine == null:
			if noeud != null:
				noeud.free()
			if remarquable:
				_en_lecture.erase(cle.trim_prefix(REMARQUABLE))
			continue
		if remarquable:
			var chemin := cle.trim_prefix(REMARQUABLE)
			_en_lecture.erase(chemin)
			_gabarits[chemin] = noeud
			if noeud == null:
				push_warning("décor 3D : modèle illisible (%s)" % tache["local"])
			else:
				racine.add_child(noeud)
			_poser_reste = true                 # tuiles affichées qui l'attendaient
			_prochain_choix = 0.0               # placements qui l'attendaient : posés au prochain choix
			continue
		if cle.is_empty():                       # lointain
			if noeud == null:
				push_warning("décor 3D : lointain illisible (%s)" % tache["local"])
				continue
			_lointain = noeud
			_lointain.name = "Lointain"
			racine.add_child(_lointain)
			continue
		if not tuiles.has(cle):
			if noeud != null:
				noeud.free()
			continue
		var t: Dictionary = tuiles[cle]
		t["en_cours"] = -1
		if noeud == null:
			push_warning("décor 3D : tuile illisible (%s)" % tache["local"])
			continue
		if int(t["voulu"]) != int(tache["niveau"]):
			noeud.free()                         # le navire a bougé entre-temps
			continue
		if t["noeud"] != null:
			_retirer(cle)
		var entree: Dictionary = t["entree"]
		if monde.is_empty():
			noeud.position = Vector3(float(entree["e_c"]), 0.0, -float(entree["n_c"]))
		else:
			noeud.name = str(entree["cle"]) if _pyramide else "%d_%d" % [int(entree["i"]), int(entree["j"])]
			t["mobilier"] = tache.get("mobilier", [])
			_placer(noeud, entree, _n, _e)
		racine.add_child(noeud)
		t["noeud"] = noeud
		_caler_flottants()
		t["affiche"] = int(tache["niveau"])
		_poser(t)
		_inscrire_nuit(noeud, cle)
		_ajouter_feux(noeud, cle)
		_marquer(entree, true)                  # 0.25.0 : scène comprise, le lointain ne passe plus au-dessus
		_masquer()
	if not reportes.is_empty():
		_verrou.lock()
		_resultats.append_array(reportes)
		_verrou.unlock()


## 0.25.0 : matériaux de scène d'une tuile (réglés sur « nuit » comme les fenêtres), mis au réglage en cours ; fil principal.
func _inscrire_nuit(noeud: Node, cle: String) -> void:
	var instance := noeud as MeshInstance3D
	if instance != null and instance.mesh != null:
		for s in instance.mesh.get_surface_count():
			var m := instance.mesh.surface_get_material(s) as ShaderMaterial
			if m != null and m.has_meta("recoit_nuit"):
				m.set_shader_parameter("nuit", nuit)
				m.set_shader_parameter("clair_de_lune", clair_de_lune)
				m.set_meta("cle_tuile", cle)
				materiaux_fenetres.append(m)
	for enfant in noeud.get_children():
		_inscrire_nuit(enfant, cle)


func _retirer(cle: String) -> void:
	var t: Dictionary = tuiles[cle]
	var noeud: Node3D = t["noeud"]
	if noeud != null:
		lampes = lampes.filter(func(l: Dictionary) -> bool: return l.get("cle", "") != cle)
		materiaux_fenetres = materiaux_fenetres.filter(func(m: ShaderMaterial) -> bool: return m.get_meta("cle_tuile", "") != cle)
		noeud.queue_free()
	t["noeud"] = null
	t["affiche"] = -1
	if _pyramide:
		_masquer()
	else:
		_marquer(t["entree"], _case_affichee(t["entree"]))


## Vrai si une tuile de cette case, de n'importe quelle source, est encore affichée.
func _case_affichee(entree: Dictionary) -> bool:
	for t: Dictionary in tuiles.values():
		if t["noeud"] != null and int(t["entree"]["i"]) == int(entree["i"]) and int(t["entree"]["j"]) == int(entree["j"]):
			return true
	return false


## Pyramide : chaque tuile affichée écarte ses fragments sous ses descendantes affichées les plus proches (aucune tuile affichée
## d'un niveau intermédiaire ne les contient : celle-ci masque déjà) ; filiation par z/x/y (une tuile se coupe en quatre).
## Bords de chacune dans le repère de la tuile masquée (origine à son coins[0]), rentrés de leur retrait (RETRAITS).
func _masquer() -> void:
	if not _pyramide:
		return
	var affichees := {}
	for cle: String in tuiles:
		if tuiles[cle]["noeud"] != null:
			affichees[cle] = tuiles[cle]["entree"]
	for cle: String in affichees:
		var c: Dictionary = affichees[cle]
		var zc := int(c["z"])
		var bords := PackedVector4Array()
		bords.resize(4 * MASQUES_MAX)
		var nombre := 0
		for f: Dictionary in affichees.values():
			var zf := int(f["z"])
			# shortcut: au-delà de MASQUES_MAX, non masquée ; dépassé seulement au milieu des retraits d'un même choix (mère retirée
			# avant ses filles, refait au retrait suivant, aucune image entre-temps) ; au plus 16 en régime sur l'index du
			# 22/11/2026 ; à agrandir (et masques[] de tuiles.gdshader) si un index en demande plus.
			if zf <= zc or nombre >= MASQUES_MAX \
					or "%d_%d_%d" % [zc, int(f["x"]) >> (zf - zc), int(f["y"]) >> (zf - zc)] != cle:
				continue
			var couverte := false
			for za in range(zc + 1, zf):
				couverte = couverte or affichees.has("%d_%d_%d" % [za, int(f["x"]) >> (zf - za), int(f["y"]) >> (zf - za)])
			if couverte:
				continue
			var decalage := Vector2(float(f["e_0"]) - float(c["e_0"]), float(f["n_0"]) - float(c["n_0"]))
			var quad: PackedVector2Array = f["quad"]
			for k in 4:
				var a := quad[k] + decalage
				var b := quad[(k + 1) % 4] + decalage
				var sens := (b - a).normalized()
				var dedans := Vector2(-sens.y, sens.x)    # coins dans le sens trigonométrique : intérieur à gauche
				bords[4 * nombre + k] = Vector4(dedans.x, dedans.y, -dedans.dot(a) - float(f["retraits"][k]), 0.0)
			nombre += 1
		for instance: MeshInstance3D in (tuiles[cle]["noeud"] as Node).find_children("*", "MeshInstance3D", true, false):
			for s in instance.mesh.get_surface_count():
				var m := instance.mesh.surface_get_material(s) as ShaderMaterial
				if m != null and m.shader == SHADER_TUILES:
					m.set_shader_parameter("masques", bords)
					m.set_shader_parameter("nombre_masques", nombre)


func _marquer(entree: Dictionary, affichee: bool) -> void:
	if _masque_image == null:
		return
	_masque_image.set_pixel(int(entree["j"]), int(entree["i"]), Color(1, 0, 0) if affichee else Color(0, 0, 0))
	_masque.update(_masque_image)


# --- Matériaux ------------------------------------------------------------------------------------------------------

func _creer_materiaux() -> void:
	_materiau_lointain = ShaderMaterial.new()
	_materiau_lointain.shader = SHADER_TUILES
	_materiau_lointain.set_shader_parameter("avec_texture", 0.0)
	_materiau_lointain.set_shader_parameter("couleurs_sommets", 1.0)
	_materiau_lointain.set_shader_parameter("falaise", 0.0)
	_materiau_lointain.set_shader_parameter("lointain", 1.0)
	_materiau_lointain.set_shader_parameter("origine_masque", Vector2(_e_min, _n_min))
	_materiau_lointain.set_shader_parameter("taille_tuile", _taille)
	_materiau_lointain.set_shader_parameter("masque", _masque)
	_materiau_lointain.set_shader_parameter("dimensions_masque", Vector2(maxi(_colonnes, 1), maxi(_lignes, 1)))


## Matériau partagé du décor (murs à fenêtres, amers) d'après le nom et la couleur du matériau glTF.
func _materiau_decor(nom: String, couleur: Color) -> ShaderMaterial:
	_verrou.lock()
	var m: ShaderMaterial = _materiaux_partages.get(nom)
	if m == null:
		m = ShaderMaterial.new()
		m.shader = SHADER_DECOR
		m.set_shader_parameter("couleur", couleur)
		m.set_shader_parameter("rugosite", 0.6 if nom in ["amer_acier", "amer_cable"] else 0.88)
		if nom.begins_with("murs_"):
			m.set_shader_parameter("fenetres", 1.0)
			m.set_shader_parameter("etages", Vector2(-1000.0, 1000.0))
			m.set_shader_parameter("baie", Vector2(3.2, 3.0))
			m.set_shader_parameter("relief", 0.08)
			materiaux_fenetres.append(m)
		elif nom == "amer_lanterne":
			m.set_shader_parameter("rugosite", 0.15)
		_materiaux_partages[nom] = m
	_verrou.unlock()
	return m


## Fil de travail : matériaux du .glb remplacés par ceux du décor (courbure de la Terre, fenêtres, falaises) ; rend
## les matériaux qui attendent l'orthophoto (surfaces texturées du .glb).
func _preparer(noeud: Node, est_lointain: bool, ouvert: bool) -> Array[ShaderMaterial]:
	var a_texturer: Array[ShaderMaterial] = []
	for enfant in noeud.get_children():
		a_texturer.append_array(_preparer(enfant, est_lointain, ouvert))
	var instance := noeud as MeshInstance3D
	if instance == null or instance.mesh == null:
		return a_texturer
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if ouvert and not est_lointain \
			else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for s in instance.mesh.get_surface_count():
		var ancien := instance.mesh.surface_get_material(s) as BaseMaterial3D
		var nom := ancien.resource_name if ancien != null else ""
		var couleur := ancien.albedo_color if ancien != null else Color.WHITE
		var nouveau: Material
		if est_lointain:
			nouveau = _materiau_lointain
		elif nom.begins_with("murs_") or nom.begins_with("amer_"):
			nouveau = _materiau_decor(nom, couleur)
		elif not ouvert and (nom.begins_with("atlas") or nom.begins_with("couleurs")):
			# 0.25.0 : scène importée : soleil et ombres déjà dans la photo, aucun éclairage ajouté.
			var cuit := ShaderMaterial.new()
			cuit.shader = SHADER_CUITES
			cuit.set_shader_parameter("couleurs_sommets", 1.0 if nom.begins_with("couleurs") else 0.0)
			cuit.set_shader_parameter("avec_texture", 0.0)
			cuit.set_meta("materiau_gltf", nom)
			cuit.set_meta("recoit_nuit", true)       # comme les fenêtres (_recolter, fil principal)
			a_texturer.append(cuit)
			nouveau = cuit
		elif not ouvert:
			# 0.25.0 : objet de modèle : matière du fichier, comme au visualiseur.
			var objet := ShaderMaterial.new()
			objet.shader = SHADER_MODELE
			objet.set_shader_parameter("couleur", couleur)
			if ancien != null:
				objet.set_shader_parameter("metal", ancien.metallic)
			objet.set_shader_parameter("avec_texture", 0.0)
			objet.set_meta("materiau_gltf", nom)
			objet.set_meta("recoit_nuit", true)
			a_texturer.append(objet)
			nouveau = objet
		else:
			var m := ShaderMaterial.new()
			m.shader = SHADER_TUILES
			m.set_shader_parameter("falaise", 1.0 if ouvert and nom in ["sol", "rivage"] else 0.0)
			if nom == "rivage":
				m.set_shader_parameter("couleur_falaise", COULEUR_RIVAGE)
			# 0.25.0 : tuiles de scène sans texture (niveau éloigné) : leur couleur est dans les sommets.
			m.set_shader_parameter("couleurs_sommets", 1.0 if nom.begins_with("couleurs") else 0.0)
			m.set_shader_parameter("avec_texture", 0.0)
			m.set_shader_parameter("couleur", couleur)
			m.set_meta("materiau_gltf", nom)
			a_texturer.append(m)                 # texture trouvée ou non par images_glb
			nouveau = m
		instance.mesh.surface_set_material(s, nouveau)
	return a_texturer


# --- Feux d'obstacle -----------------------------------------------------------------------------------------------

func _ajouter_feux(noeud: Node, cle: String) -> void:
	for enfant in noeud.find_children("feu_obstacle_*", "", true, false):
		var support := enfant as Node3D
		if support == null:
			continue
		var morceaux := String(enfant.name).split("_")
		var portee := 12000.0
		if morceaux.size() >= 3 and morceaux[2].is_valid_int():
			portee = float(morceaux[2].to_int())
		var quad := QuadMesh.new()
		quad.size = Vector2(1.0, 1.0)
		var lampe := MeshInstance3D.new()
		lampe.mesh = quad
		var mat := ShaderMaterial.new()
		mat.shader = SHADER_FEU
		mat.set_shader_parameter("taille_px", TAILLE_OBSTACLE_PX)
		mat.set_shader_parameter("couleur", COULEUR_OBSTACLE)
		lampe.material_override = mat
		lampe.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		lampe.extra_cull_margin = 16384.0
		lampe.visible = false
		support.add_child(lampe)
		lampes.append({"noeud": lampe, "materiau": mat, "couleur": COULEUR_OBSTACLE, "portee": portee, "cle": cle})


## Pyramide : nombre de tuiles affichées par z.
func _par_niveau() -> Dictionary:
	var resultat := {}
	for t: Dictionary in tuiles.values():
		if t["noeud"] != null:
			resultat[t["entree"]["z"]] = int(resultat.get(t["entree"]["z"], 0)) + 1
	return resultat


## Nombre de tuiles affichées par niveau (bilan, essais) : {niveau: nombre}.
func bilan() -> Dictionary:
	var resultat := {}
	for cle: String in tuiles:
		var a := int(tuiles[cle]["affiche"])
		if a >= 0:
			resultat[a] = int(resultat.get(a, 0)) + 1
	return resultat


## Vrai si aucun chargement n'est en cours ni en attente (essais, captures).
func au_repos() -> bool:
	return _taches.is_empty() and _resultats.is_empty() and _attente == 0
