# ETDEL © 2026 — carte des cabines en tuiles (J11c) : chargement selon le navire joué et la vue, éviction, préparation
#
# Grandes zones (Pas-de-Calais, baie de Seine) : la carte complète du paquet (carte/zone_affichage.json) n'est plus
# qu'une vue d'ensemble (grille lâche, terres simplifiées, sans bâtiments) ; le détail est dans les tuiles du paquet
# (carte/tuiles/<i>_<j>.json, index carte/tuiles/index.json, rôle publié « carte_tuiles » ; pytheas/outils/
# carte_tuiles.py) : grille des fonds au pas d'affichage, dessus des terres découpés à la tuile, trait de côte,
# bâtiments triangulés, ouvrages. Python calcule, ce chargeur ne fait que lire et préparer l'affichage.
#
# Chargement : les tuiles voulues sont celles qui recoupent la vue de chaque carte branchée (avec MARGE_TUILES de plus
# autour), tant que la vue fait moins de LARGEUR_VUE_MAX de large, et celles qui entourent le navire joué (RAYON_NAVIRE),
# chargées d'avance même quand la carte montre ailleurs ; les plus proches du navire (sinon du centre de la vue) d'abord,
# DEMANDES_MAX à la fois (client_pytheas.demander_fichier_paquet : fichier lu sur ce PC s'il y est intact, sinon
# demandé au serveur en morceaux). Au-delà de TUILES_MAX tuiles gardées, les plus éloignées non voulues sont oubliées.
# Préparation (lecture du JSON, teintes, isobathes, sommets) hors du fil principal (WorkerThreadPool) ; les maillages
# sont faits dans le fil principal, puis tuiles_changees est émis (les cartes redessinent leur fond).
class_name CarteTuiles
extends Node

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const BathymetrieCarte := preload("res://poste/bathymetrie_carte.gd")

## Une tuile ou plus est prête ou oubliée : les cartes redessinent leur fond.
signal tuiles_changees

const ROLE := "carte_tuiles"
## ESTIME, choix d'affichage : au plus 36 tuiles gardées (six sur six, 30 km de côté avec des tuiles de 5 km),
## 3 demandes à la fois, vue de 12 km de large au plus pour charger les tuiles de la vue (une maille de 60 m y fait
## encore 8 px sur 1 600 px ; au-delà, la vue d'ensemble suffit ; même seuil que Carte2D.LARGEUR_TUILES_MAX), une tuile
## de marge autour de la vue et un anneau d'une tuile autour du navire joué ; réévaluation au plus toutes les
## PERIODE_MISE_A_JOUR s quand rien d'autre ne la provoque (navire non suivi qui avance).
const TUILES_MAX := 36
const DEMANDES_MAX := 3
const LARGEUR_VUE_MAX := 12000.0
const MARGE_TUILES := 1
const RAYON_NAVIRE := 1
const PERIODE_MISE_A_JOUR := 1.0


## Tuile prête à dessiner (coordonnées de la carte : socle/repere.gd point_carte).
class Tuile:
	extends RefCounted
	var i := 0
	var j := 0
	var rect := Rect2()                       # emprise de la tuile dans le repère de la carte
	var bathymetrie: Protocole.Bathymetrie = null
	var teintes: ArrayMesh = null
	var isobathes := PackedVector2Array()     # segments
	var terres: ArrayMesh = null
	var cotes := PackedVector2Array()         # segments
	var batiments: ArrayMesh = null
	var bords_batiments := PackedVector2Array()   # segments
	var ouvrages: Array[PackedVector2Array] = []
	var rang_n := 0                           # rang de la première rangée de la grille dans la grille de la zone
	var rang_e := 0


## Index reçu (vide : pas de carte en tuiles).
var index := {}
## Demande d'un fichier du paquet : func(chemin: String, sha256: String, taille: int) (client_pytheas).
var demander := Callable()
## Essais : préparation dans le fil principal, sans tâche de fond.
var synchrone := false
## Navire joué : (n, e) du plan de calcul, NAN si inconnu (posé par le poste ou lu sur la carte principale).
var position_navire := Vector2(NAN, NAN)

var _cartes: Array[Control] = []
var _tuiles := {}                 # Vector2i → Tuile
var _entrees := {}                # Vector2i → entrée de l'index
var _par_chemin := {}             # chemin → Vector2i
var _demandees := {}              # Vector2i → vrai (demandée, pas encore reçue)
var _en_preparation := {}         # Vector2i → identifiant de tâche (-1 : synchrone)
var _voulues: Array[Vector2i] = []
var _illisibles := {}             # Vector2i → vrai : tuile reçue mais illisible (pas redemandée)
var _point_interet := Vector2.ZERO   # (n, e) : navire joué, sinon centre de la dernière vue
var _depuis_mise_a_jour := 0.0
var _generation := 0              # change à chaque nouvel index : les préparations d'avant sont ignorées


# --- Branchements --------------------------------------------------------------------------------------------------

## Branche le chargeur sur le client réseau (signaux index_paquet_recu, fichier_paquet_recu, zone_recue ; demande des
## fichiers par demander_fichier_paquet). Le poste met client.carte_tuiles_voulues à vrai avant la connexion.
## Sans ces signaux (client d'avant J11c), rien n'est branché : la carte reste la vue d'ensemble.
func brancher(client: Node) -> void:
	if not client.has_signal("index_paquet_recu") or not client.has_signal("fichier_paquet_recu") \
			or not client.has_method("demander_fichier_paquet"):
		return
	if "carte_tuiles_voulues" in client:
		client.set("carte_tuiles_voulues", true)
	demander = Callable(client, "demander_fichier_paquet")
	client.connect("index_paquet_recu", recevoir_index)
	client.connect("fichier_paquet_recu", recevoir_fichier)
	client.connect("zone_recue", func(zone: Protocole.Zone) -> void:
		if not index.is_empty() and str(index.get("zone", "")) != zone.nom:
			oublier())


## Carte 2D qui dessine les tuiles (carte principale, mini-carte) : ses changements de vue réévaluent les tuiles voulues.
func ajouter_carte(carte: Control) -> void:
	if carte in _cartes:
		return
	_cartes.append(carte)
	carte.call("regler_tuiles", self)
	carte.connect("vue_changee", mettre_a_jour)


# --- Réception -----------------------------------------------------------------------------------------------------

## Index lu et vérifié par le client (rôle « carte_tuiles ») ; les autres rôles sont ignorés.
func recevoir_index(role: String, donnees: Dictionary) -> void:
	if role != ROLE:
		return
	oublier()
	index = donnees
	for entree: Dictionary in donnees.get("tuiles", []):
		var cle := Vector2i(int(entree["i"]), int(entree["j"]))
		_entrees[cle] = entree
		_par_chemin[str(entree["chemin"])] = cle
	mettre_a_jour()


## Fichier du paquet intact sur ce PC (chemin local absolu ou user://) : préparé s'il s'agit d'une tuile attendue.
func recevoir_fichier(chemin: String, local: String) -> void:
	if not _par_chemin.has(chemin):
		return
	var cle: Vector2i = _par_chemin[chemin]
	if not _demandees.has(cle):
		return
	_demandees.erase(cle)
	if not _cle_voulue(cle):
		mettre_a_jour()
		return
	var generation := _generation
	if synchrone:
		_en_preparation[cle] = -1
		_terminer(cle, generation, preparer(FileAccess.get_file_as_string(local), _isobathes_index()))
		return
	var niveaux := _isobathes_index()
	_en_preparation[cle] = WorkerThreadPool.add_task(func() -> void:
		var resultat := preparer(FileAccess.get_file_as_string(local), niveaux)
		_terminer.call_deferred(cle, generation, resultat))


## Oublie l'index et toutes les tuiles (nouvelle zone).
func oublier() -> void:
	_generation += 1
	index = {}
	_entrees.clear()
	_par_chemin.clear()
	_demandees.clear()
	_illisibles.clear()
	_voulues.clear()
	var avait := not _tuiles.is_empty()
	_tuiles.clear()
	if avait:
		tuiles_changees.emit()


# --- Interface des cartes ------------------------------------------------------------------------------------------

## Vrai si une carte en tuiles est annoncée.
func actif() -> bool:
	return not _entrees.is_empty()


## Tuiles prêtes qui recoupent un rectangle du repère de la carte.
func tuiles_dans(rect: Rect2) -> Array[Tuile]:
	var liste: Array[Tuile] = []
	for tuile: Tuile in _tuiles.values():
		if tuile.rect.intersects(rect):
			liste.append(tuile)
	return liste


## Vrai si les tuiles prêtes couvrent tout le rectangle (repère de la carte) dans l'emprise de la zone.
func couvre(rect: Rect2) -> bool:
	if _entrees.is_empty():
		return false
	var cles := _cles_rect(rect, 0)
	if cles.is_empty():
		return false
	for cle in cles:
		if not _tuiles.has(cle):
			return false
	return true


## Nombre de tuiles prêtes.
func nombre() -> int:
	return _tuiles.size()


## Tuile prête (i, j), ou null.
func tuile(i: int, j: int) -> Tuile:
	return _tuiles.get(Vector2i(i, j), null)


## Tuiles voulues à la dernière évaluation, de la plus urgente à la moins urgente.
func voulues() -> Array[Vector2i]:
	return _voulues.duplicate()


# --- Choix des tuiles ----------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_depuis_mise_a_jour += delta
	if _depuis_mise_a_jour >= PERIODE_MISE_A_JOUR and actif():
		mettre_a_jour()


## Réévalue les tuiles voulues (vue des cartes, navire joué), lance les demandes et oublie les tuiles en trop.
func mettre_a_jour() -> void:
	_depuis_mise_a_jour = 0.0
	if _entrees.is_empty():
		return
	var priorites := {}            # Vector2i → distance (m) au point d'intérêt
	var navire := position_navire
	for carte in _cartes:
		if not is_instance_valid(carte) or not carte.is_visible_in_tree():
			continue
		var connu: Vector2 = carte.call("position_navire_plan")
		if not is_finite(navire.x) and is_finite(connu.x):
			navire = connu
		if not bool(carte.call("dessine_le_fond")):
			continue
		var vue: Rect2 = carte.call("rect_vue_carte")
		if vue.size.x > LARGEUR_VUE_MAX:
			continue
		var centre := Repere.plan_depuis_carte(vue.get_center())
		_point_interet = centre
		for cle in _cles_rect(vue, MARGE_TUILES):
			var d := _distance(cle, centre)
			priorites[cle] = minf(priorites.get(cle, INF), d)
	if is_finite(navire.x) and is_finite(navire.y):
		_point_interet = navire
		var taille := float(index.get("taille_tuile", 5000.0))
		var autour := Rect2(Repere.point_carte(navire.x, navire.y) - Vector2.ONE * 0.5, Vector2.ONE)
		for cle in _cles_rect(autour.grow(RAYON_NAVIRE * taille), 0):
			priorites[cle] = minf(priorites.get(cle, INF), _distance(cle, navire) * 0.5)
	var cles: Array = priorites.keys().filter(func(c: Vector2i) -> bool: return _entrees.has(c))
	cles.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return priorites[a] < priorites[b])
	_voulues.assign(cles.slice(0, TUILES_MAX))
	_evincer()
	for cle in _voulues:
		if _demandees.size() >= DEMANDES_MAX:
			break
		if _tuiles.has(cle) or _demandees.has(cle) or _en_preparation.has(cle) or _illisibles.has(cle):
			continue
		var entree: Dictionary = _entrees[cle]
		_demandees[cle] = true
		if demander.is_valid():
			demander.call(str(entree["chemin"]), str(entree["sha256"]), int(entree["taille"]))


func _cle_voulue(cle: Vector2i) -> bool:
	return cle in _voulues


## Au-delà de TUILES_MAX tuiles prêtes : les tuiles non voulues les plus éloignées du point d'intérêt sont oubliées.
func _evincer() -> void:
	if _tuiles.size() <= TUILES_MAX:
		return
	var retirees := false
	var surplus := _tuiles.size() - TUILES_MAX
	var candidates: Array = _tuiles.keys().filter(func(c: Vector2i) -> bool: return not c in _voulues)
	candidates.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return _distance(a, _point_interet) > _distance(b, _point_interet))
	for cle: Vector2i in candidates.slice(0, surplus):
		_tuiles.erase(cle)
		retirees = true
	if retirees:
		tuiles_changees.emit()


## Clés des tuiles de l'index qui recoupent un rectangle du repère de la carte, élargi de `marge` tuiles.
func _cles_rect(rect: Rect2, marge: int) -> Array[Vector2i]:
	var cles: Array[Vector2i] = []
	if index.is_empty():
		return cles
	var taille := float(index.get("taille_tuile", 5000.0))
	var n_min := float(index.get("n_min", 0.0))
	var e_min := float(index.get("e_min", 0.0))
	var lignes := int(index.get("lignes", 0))
	var colonnes := int(index.get("colonnes", 0))
	# Repère de la carte : x = e, y = −n.
	var i0 := maxi(0, floori((-rect.end.y - n_min) / taille) - marge)
	var i1 := mini(lignes - 1, floori((-rect.position.y - n_min) / taille) + marge)
	var j0 := maxi(0, floori((rect.position.x - e_min) / taille) - marge)
	var j1 := mini(colonnes - 1, floori((rect.end.x - e_min) / taille) + marge)
	for i in range(i0, i1 + 1):
		for j in range(j0, j1 + 1):
			cles.append(Vector2i(i, j))
	return cles


func _distance(cle: Vector2i, point: Vector2) -> float:
	var entree: Dictionary = _entrees.get(cle, {})
	if entree.is_empty():
		return INF
	return Vector2(float(entree["n_c"]), float(entree["e_c"])).distance_to(point)


func _isobathes_index() -> PackedFloat64Array:
	return PackedFloat64Array(index.get("isobathes", []))


# --- Préparation ---------------------------------------------------------------------------------------------------

## Données d'une tuile lues et mises en tableaux d'affichage (fonction pure, sans ressource : appelée hors du fil
## principal) ; {} si le texte n'est pas une tuile lisible.
static func preparer(texte: String, isobathes: PackedFloat64Array) -> Dictionary:
	var lecteur := JSON.new()
	if lecteur.parse(texte) != OK or typeof(lecteur.data) != TYPE_DICTIONARY:
		return {}
	var d: Dictionary = lecteur.data
	if int(d.get("format", 0)) != 1:
		return {}
	var r := {"i": int(d["i"]), "j": int(d["j"])}
	var coin := Repere.point_carte(float(d["n_max"]), float(d["e_min"]))
	var oppose := Repere.point_carte(float(d["n_min"]), float(d["e_max"]))
	r["rect"] = Rect2(coin, oppose - coin)
	if d.has("bathymetrie"):
		var g: Dictionary = d["bathymetrie"]
		var b := Protocole.Bathymetrie.new()
		b.n_min = float(g["n_min"])
		b.e_min = float(g["e_min"])
		b.pas = float(g["pas"])
		b.lignes = int(g["lignes"])
		b.colonnes = int(g["colonnes"])
		b.cotes = PackedFloat64Array(g["cotes"])
		b.isobathes = isobathes
		r["bathymetrie"] = b
		r["teintes"] = BathymetrieCarte.tableaux_teintes(b)
		var segments := PackedVector2Array()
		for niveau in isobathes:
			segments.append_array(BathymetrieCarte.isobathe(b, niveau))
		r["isobathes"] = segments
	var terres: Dictionary = d.get("terres", {})
	r["terres"] = [_points(terres.get("s", [])), PackedInt32Array(terres.get("t", []))]
	r["cotes"] = _points(d.get("cotes", []))
	var batiments: Dictionary = d.get("batiments", {})
	r["batiments"] = [_points(batiments.get("s", [])), PackedInt32Array(batiments.get("t", []))]
	r["bords_batiments"] = _points(batiments.get("b", []))
	var ouvrages: Array[PackedVector2Array] = []
	for o: Dictionary in d.get("ouvrages", []):
		var ligne := _points(o.get("p", []))
		if ligne.size() >= 2:
			ouvrages.append(ligne)
	r["ouvrages"] = ouvrages
	return r


static func _points(plats: Array) -> PackedVector2Array:
	var points := PackedVector2Array()
	points.resize(plats.size() / 2)
	for k in points.size():
		points[k] = Repere.point_carte(float(plats[2 * k]), float(plats[2 * k + 1]))
	return points


static func _maillage(sommets: PackedVector2Array, indices: PackedInt32Array) -> ArrayMesh:
	if sommets.is_empty() or indices.is_empty():
		return null
	var tableaux := []
	tableaux.resize(Mesh.ARRAY_MAX)
	tableaux[Mesh.ARRAY_VERTEX] = sommets
	tableaux[Mesh.ARRAY_INDEX] = indices
	var maillage := ArrayMesh.new()
	maillage.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
	return maillage


func _terminer(cle: Vector2i, generation: int, r: Dictionary) -> void:
	var tache: int = _en_preparation.get(cle, -1)
	_en_preparation.erase(cle)
	if tache >= 0:
		WorkerThreadPool.wait_for_task_completion(tache)
	if generation != _generation:
		mettre_a_jour()
		return
	if r.is_empty():
		_illisibles[cle] = true
		print("PHILEAS carte en tuiles : tuile %s illisible, ignorée" % str(cle))
		mettre_a_jour()
		return
	var t := Tuile.new()
	t.i = int(r["i"])
	t.j = int(r["j"])
	t.rect = r["rect"]
	if r.has("bathymetrie"):
		t.bathymetrie = r["bathymetrie"]
		t.teintes = BathymetrieCarte.maillage_depuis(r["teintes"])
		t.isobathes = r["isobathes"]
		t.rang_n = roundi((t.bathymetrie.n_min - float(index.get("n_min", 0.0))) / t.bathymetrie.pas)
		t.rang_e = roundi((t.bathymetrie.e_min - float(index.get("e_min", 0.0))) / t.bathymetrie.pas)
	t.terres = _maillage(r["terres"][0], r["terres"][1])
	t.cotes = r["cotes"]
	t.batiments = _maillage(r["batiments"][0], r["batiments"][1])
	t.bords_batiments = r["bords_batiments"]
	t.ouvrages = r["ouvrages"]
	_tuiles[cle] = t
	_evincer()
	tuiles_changees.emit()
	mettre_a_jour()
