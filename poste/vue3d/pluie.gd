# ETDEL © 2026 — pluie de la vue 3D (0.15.1) : traits de pluie autour de l'œil
#
# Affichage seul, d'après l'intensité de pluie publiée par le serveur (`pluie`, 0 à 1 : 0,3 faible, 0,6 modérée,
# 1 forte) ; la pluie ne change pas la visibilité d'elle-même (l'instructeur règle les deux), mais la brume de la scène
# atténue les traits au loin. Trois cylindres de traits (vue3d/pluie.gdshader) suivent l'œil sans tourner avec le regard,
# inclinés selon le vent apparent (vent vrai moins la vitesse du navire, chute de 7 m/s) ; depuis la timonerie, ils
# commencent au-delà des vitres (pas de pluie dans la timonerie). Rien sur les vitres ni sur l'écran (demande d'ETDEL :
# « ne salis pas les sabords »). Choix de rendu, ESTIME.
extends RefCounted

const SHADER_PLUIE := preload("res://poste/vue3d/pluie.gdshader")

const CHUTE := 7.0                    # m/s, vitesse de chute des gouttes (pluie modérée ; Gunn et Kinzer 1949)
const RAYONS_DEHORS: Array[float] = [2.5, 6.0, 14.0]
const RAYONS_DEDANS: Array[float] = [9.0, 16.0, 28.0]

var racine: Node3D
var cylindres: Array[MeshInstance3D] = []
var materiaux: Array[ShaderMaterial] = []
var intensite := 0.0
var _dedans := false


func _init(scene: Node) -> void:
	racine = Node3D.new()
	racine.name = "Pluie"
	scene.add_child(racine)
	for i in 3:
		var maillage := CylinderMesh.new()
		maillage.cap_top = false
		maillage.cap_bottom = false
		maillage.radial_segments = 32
		maillage.rings = 1
		var noeud := MeshInstance3D.new()
		noeud.mesh = maillage
		noeud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		noeud.extra_cull_margin = 64.0
		var m := ShaderMaterial.new()
		m.shader = SHADER_PLUIE
		m.set_shader_parameter("graine", float(i) * 3.7 + 1.0)
		noeud.material_override = m
		racine.add_child(noeud)
		cylindres.append(noeud)
		materiaux.append(m)
	_regler_rayons(RAYONS_DEHORS)
	regler(0.0, false)


func _regler_rayons(rayons: Array[float]) -> void:
	for i in 3:
		var r := rayons[i]
		var maillage := cylindres[i].mesh as CylinderMesh
		maillage.top_radius = r
		maillage.bottom_radius = r
		maillage.height = 3.0 * r + 4.0
		materiaux[i].set_shader_parameter("rayon", r)
		materiaux[i].set_shader_parameter("demi_hauteur", 1.5 * r + 2.0)


## Intensité (0 à 1) ; `dedans` : œil dans la timonerie (la pluie commence au-delà des vitres).
func regler(nouvelle: float, dedans: bool) -> void:
	intensite = clampf(nouvelle, 0.0, 1.0)
	if dedans != _dedans:
		_dedans = dedans
		_regler_rayons(RAYONS_DEDANS if dedans else RAYONS_DEHORS)
	racine.visible = intensite > 0.01
	for m in materiaux:
		m.set_shader_parameter("intensite", intensite)


## À chaque image : centre (œil, repère de la scène), vent apparent (m/s, plan de la scène X, Z : vers où il souffle),
## éclairement (0 à 1), temps d'horloge (s).
func animer(oeil: Vector3, vent_apparent: Vector2, lumiere: float, temps: float) -> void:
	if not racine.visible:
		return
	racine.position = oeil
	# Axe des cylindres le long de la chute apparente (vers le haut) : (−vent, CHUTE).
	var chute := Vector3(vent_apparent.x, -CHUTE, vent_apparent.y)
	var vitesse := chute.length()
	var axe := -chute / vitesse
	racine.basis = Basis(Quaternion(Vector3.UP, axe))
	for m in materiaux:
		m.set_shader_parameter("temps", fposmod(temps, 1000.0))
		m.set_shader_parameter("vitesse", vitesse)
		m.set_shader_parameter("lumiere", lumiere)
