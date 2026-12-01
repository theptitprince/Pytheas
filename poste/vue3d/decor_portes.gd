# ETDEL © 2026 — portes d'écluse en maquette grise : un pavé gris en travers du sas pour chaque porte que le serveur donne fermée,
# et trois feux verticaux par mât de la porte (rouges porte fermée, verts sinon)
#
# plans_eau.json du monde (docs/30_monde.md § 7.12.1, docs/10_physique.md § 5.8), clé `portes` : `id`, `segment` [[x, y], [x, y]]
# (Lambert Manche, x = e, y = n, comme maree_monde.py de Pytheas), `cabine`, `epaisseur` (m), `dessus` (m NM, cote du bajoyer).
# Seules les portes `cabine` sont dessinées (celles qui font contact au serveur) ; sans `epaisseur` ou `dessus`, la porte n'est pas
# dessinée et une ligne le dit au journal. La vue ne décide rien : une porte se montre quand son id est dans `monde.portes_fermees`.
# Feux : clé `mats` d'une porte `cabine`, chaque mât [x, y] ou [x, y, z] (z : cote du sommet du mât, m NM) ; clé facultative
# `mats_espacement` (m entre feux, par porte). Trois feux fixes en colonne sous le sommet, de jour comme de nuit, rouges quand
# la porte est fermée, verts sinon. Règle d'ETDEL du 14/11/2026 « 3 rouges / 3 verts », étayée par le règlement particulier de
# police du GPM de Rouen (janvier 2015, annexe, p. 22/24) pour Tancarville : 3 feux rouges verticaux = défense d'entrer, 3 verts
# = autorisation d'entrer. Simplification : le vrai signal est une autorisation par sens ; ni bleu ni clignotement ici.
# Les feux sont ceux de passerelle_3d.gd::_animer_feux (même forme d'entrée que DecorBalisage.feux).
# Place comme le balisage : (x − e, y − n) du navire joué à chaque image, racine hors de l'origine flottante ; cote − (marée + zh).
extends RefCounted

const Repere := preload("res://socle/repere.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")
## m : pied du pavé sous `dessus`, la vue ne lisant aucune cote du fond en un point. # ESTIME : la tâche du 28/11/2026 fixe 15 m sous
## le bajoyer ; le pied est caché par le fond du sas s'il est plus bas que lui.
const PIED_SOUS_DESSUS := 15.0

## m : hauteur du sommet du mât au-dessus de `dessus` quand `mats` n'a pas de z. # ESTIME : 29,22 m, hauteur du mât de signaux du
## poste central de François Ier (SHOM SISTAT-0002), le plus bas des trois mâts relevés du Havre (29,22 ; 33,43 ; 42 m, journal
## recherches_r2) ; référence verticale du SHOM non fixée, appliquée à tous les mâts.
const HAUTEUR_MAT := 29.22
## m : écart entre deux feux d'une colonne sans `mats_espacement`. # ESTIME : 1,5 m, feux de signalisation portuaire en colonne
## (ordre de grandeur de la signalisation IALA R0111, dont la disposition n'a pas été lue).
const ESPACEMENT_FEUX := 1.5
const NOMBRE_FEUX := 3
## m : portée de rendu des feux. # ESTIME : 4 milles, comme un feu fixe de balisage sans portée (DecorBalisage.PORTEE_DEFAUT_FIXE,
## valeur retenue par ETDEL le 27/11/2026) ; aucune portée de ces feux n'est publiée.
const PORTEE := 4.0 * Feux.METRES_PAR_MILLE

var parent: Node3D
var racine: Node3D
var maree := 0.0
var zh := 0.0                           # m : cote du ZH au-dessus du niveau moyen (monde.json, niveaux.zh)
## Portes dessinées : id → {noeud: MeshInstance3D, x, y (milieu du segment, plan du monde), cote (milieu du pavé, m NM)}.
var portes := {}
## Feux des mâts, au format de DecorBalisage.feux (+ porte, x, y, cote) ; animés par la passerelle.
var feux: Array[Dictionary] = []
var creer_feu := Callable()             # func() -> MeshInstance3D : point lumineux de la passerelle
var _fermees: Array = []


func _init(noeud: Node3D) -> void:
	parent = noeud


## plans_eau.json déjà lu ; rend le nombre de portes dessinées.
func charger(plans_eau: Dictionary) -> int:
	vider()
	racine = Node3D.new()
	racine.name = "DecorPortes"
	racine.top_level = true
	parent.add_child(racine)
	var materiau := ShaderMaterial.new()
	materiau.shader = SHADER_DECOR             # gris par défaut du matériau du décor
	for q: Dictionary in plans_eau.get("portes", []):
		if not q.get("cabine", false):
			continue
		_mats(q)
		if q.get("epaisseur") == null or q.get("dessus") == null:
			print("PHILEAS vue 3D : porte %s visible en cabine sans « epaisseur » ou « dessus » dans plans_eau.json, non dessinée"
					% q.get("id"))
			continue
		var a: Array = q["segment"][0]
		var b: Array = q["segment"][1]
		var dn := float(b[1]) - float(a[1])
		var de := float(b[0]) - float(a[0])
		var boite := BoxMesh.new()
		boite.size = Vector3(Vector2(dn, de).length(), PIED_SOUS_DESSUS, float(q["epaisseur"]))
		var noeud := MeshInstance3D.new()
		noeud.name = str(q["id"])
		noeud.mesh = boite
		noeud.material_override = materiau
		var long := Repere.vecteur_godot(Vector3(dn, de, 0.0)).normalized()   # X local le long du segment
		noeud.basis = Basis(long, Vector3.UP, long.cross(Vector3.UP))
		noeud.visible = _fermees.has(noeud.name)
		racine.add_child(noeud)
		portes[noeud.name] = {"noeud": noeud, "x": 0.5 * (float(a[0]) + float(b[0])), "y": 0.5 * (float(a[1]) + float(b[1])),
				"cote": float(q["dessus"]) - 0.5 * PIED_SOUS_DESSUS}
	return portes.size()


func vider() -> void:
	if racine != null:
		racine.queue_free()
	racine = null
	portes.clear()
	feux.clear()


## Trois feux par mât de la porte `q` ; rien sans `mats` (ni sans creer_feu). Un mât sans z sur une porte sans `dessus` : ignoré, dit au journal.
func _mats(q: Dictionary) -> void:
	if creer_feu.is_null():
		return
	var espacement := float(q.get("mats_espacement", ESPACEMENT_FEUX))
	for m: Array in q.get("mats", []):
		if m.size() < 3 and q.get("dessus") == null:
			print("PHILEAS vue 3D : mât de la porte %s sans z ni « dessus » dans plans_eau.json, sans feux" % q.get("id"))
			continue
		var sommet := float(m[2]) if m.size() > 2 else float(q["dessus"]) + HAUTEUR_MAT
		for i in NOMBRE_FEUX:
			var feu := Protocole.Feu.new()
			feu.nom = "%s-mat-%d" % [q.get("id"), i]
			feu.n = float(m[1])
			feu.e = float(m[0])
			feu.portee = PORTEE
			var noeud: MeshInstance3D = creer_feu.call()
			racine.add_child(noeud)
			feux.append({"feu": feu, "noeud": noeud, "materiau": noeud.material_override, "intensite": Feux.intensite(PORTEE),
					"sequence": "1", "exhibition": 1, "porte": str(q.get("id")), "x": feu.e, "y": feu.n,
					"cote": sommet - (i + 1) * espacement})
	_couleurs()


## Rouge pour une porte fermée, vert sinon : la couleur du `Feu` lue par _animer_feux.
func _couleurs() -> void:
	for f: Dictionary in feux:
		f["feu"].couleur = "rouge" if _fermees.has(f["porte"]) else "vert"


func regler_maree(hauteur: float) -> void:
	maree = hauteur


## Id des portes fermées visibles en cabine (`monde.portes_fermees`) : seules celles-ci se montrent.
func regler_fermees(ids: Array) -> void:
	_fermees = ids.duplicate()
	for id: String in portes:
		(portes[id]["noeud"] as Node3D).visible = _fermees.has(id)
	_couleurs()


## Position du navire joué (plan du monde) : chaque porte posée par rapport à lui. À appeler à chaque image.
func mettre_a_jour(n_navire: float, e_navire: float) -> void:
	for f: Dictionary in feux:
		(f["noeud"] as Node3D).position = Repere.position_godot(f["y"] - n_navire, f["x"] - e_navire, -(f["cote"] - (maree + zh)))
	for p: Dictionary in portes.values():
		(p["noeud"] as Node3D).position = Repere.position_godot(p["y"] - n_navire, p["x"] - e_navire, -(p["cote"] - (maree + zh)))
