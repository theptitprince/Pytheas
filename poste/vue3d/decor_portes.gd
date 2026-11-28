# ETDEL © 2026 — portes d'écluse en maquette grise : un pavé gris en travers du sas pour chaque porte que le serveur donne fermée
#
# plans_eau.json du monde (docs/30_monde.md § 7.12.1, docs/10_physique.md § 5.8), clé `portes` : `id`, `segment` [[x, y], [x, y]]
# (Lambert Manche, x = e, y = n, comme maree_monde.py de Pytheas), `cabine`, `epaisseur` (m), `dessus` (m NM, cote du bajoyer).
# Seules les portes `cabine` sont dessinées (celles qui font contact au serveur) ; sans `epaisseur` ou `dessus`, la porte n'est pas
# dessinée et une ligne le dit au journal. La vue ne décide rien : une porte se montre quand son id est dans `monde.portes_fermees`.
# Place comme le balisage : (x − e, y − n) du navire joué à chaque image, racine hors de l'origine flottante ; cote − (marée + zh).
extends RefCounted

const Repere := preload("res://socle/repere.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")
## m : pied du pavé sous `dessus`, la vue ne lisant aucune cote du fond en un point. # ESTIME : la tâche du 28/11/2026 fixe 15 m sous
## le bajoyer ; le pied est caché par le fond du sas s'il est plus bas que lui.
const PIED_SOUS_DESSUS := 15.0

var parent: Node3D
var racine: Node3D
var maree := 0.0
var zh := 0.0                           # m : cote du ZH au-dessus du niveau moyen (monde.json, niveaux.zh)
## Portes dessinées : id → {noeud: MeshInstance3D, x, y (milieu du segment, plan du monde), cote (milieu du pavé, m NM)}.
var portes := {}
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


func regler_maree(hauteur: float) -> void:
	maree = hauteur


## Id des portes fermées visibles en cabine (`monde.portes_fermees`) : seules celles-ci se montrent.
func regler_fermees(ids: Array) -> void:
	_fermees = ids.duplicate()
	for id: String in portes:
		(portes[id]["noeud"] as Node3D).visible = _fermees.has(id)


## Position du navire joué (plan du monde) : chaque porte posée par rapport à lui. À appeler à chaque image.
func mettre_a_jour(n_navire: float, e_navire: float) -> void:
	for p: Dictionary in portes.values():
		(p["noeud"] as Node3D).position = Repere.position_godot(p["y"] - n_navire, p["x"] - e_navire, -(p["cote"] - (maree + zh)))
