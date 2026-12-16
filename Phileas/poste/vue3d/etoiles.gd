# ETDEL © 2026 — étoiles de la vue 3D : maillage de points du catalogue (etoiles.json), un seul dessin
# Aucun calcul d'astronomie : les directions du catalogue (équatorial J2000) sont tournées par l'orientation du ciel que
# publie le serveur (navires[].ciel). Catalogue produit par pytheas/outils/catalogue_etoiles.py (source et licence dedans).
class_name Etoiles
extends MeshInstance3D

const CATALOGUE := preload("res://poste/vue3d/etoiles.json")
const SHADER := preload("res://poste/vue3d/etoiles.gdshader")
## Du repère local (Est, Nord, haut) au repère Godot (X = Est, Y = haut, −Z = Nord).
const LOCAL_VERS_GODOT := Basis(Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0))

var materiau := ShaderMaterial.new()


func _init() -> void:
	name = "Etoiles"
	# Teinte selon l'indice B − V de −0,4 à 2,0 (bleutée, blanche, jaune, orangée), adoucie (ESTIME, choix de rendu).
	var teintes := Gradient.new()
	teintes.offsets = PackedFloat32Array([0.0, 0.17, 0.33, 0.45, 0.6, 0.85])
	teintes.colors = PackedColorArray([Color(0.72, 0.82, 1.0), Color(0.86, 0.92, 1.0), Color(1.0, 1.0, 1.0),
			Color(1.0, 0.96, 0.88), Color(1.0, 0.87, 0.7), Color(1.0, 0.77, 0.56)])
	var directions := PackedVector3Array()
	var magnitudes := PackedVector2Array()
	var couleurs := PackedColorArray()
	for e: Array in CATALOGUE.data["etoiles"]:
		var ad := deg_to_rad(e[0])
		var dec := deg_to_rad(e[1])
		directions.append(Vector3(cos(dec) * cos(ad), cos(dec) * sin(ad), sin(dec)))
		magnitudes.append(Vector2(e[2], 0.0))
		# L'œil ne voit la couleur que des plus brillantes.
		couleurs.append(teintes.sample((float(e[3]) + 0.4) / 2.4).lerp(Color.WHITE, smoothstep(1.5, 4.0, e[2])))
	var tableaux := []
	tableaux.resize(Mesh.ARRAY_MAX)
	tableaux[Mesh.ARRAY_VERTEX] = directions
	tableaux[Mesh.ARRAY_TEX_UV] = magnitudes
	tableaux[Mesh.ARRAY_COLOR] = couleurs
	var maillage := ArrayMesh.new()
	maillage.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, tableaux)
	mesh = maillage
	materiau.shader = SHADER
	materiau.render_priority = -100                       # derrière tout ce qui est transparent (vitres, feux, pluie)
	material_override = materiau
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3.ONE * -1.0e6, Vector3.ONE * 2.0e6)     # jamais écarté : les points sont à l'infini


## Rotation des directions du catalogue vers le repère Godot : `ciel` publié (équatorial J2000 vers Est, Nord, haut),
## puis convergence (rad) : la scène est au Nord grille.
static func orientation(ciel: Quaternion, convergence: float) -> Basis:
	return Basis(Vector3.UP, convergence) * LOCAL_VERS_GODOT * Basis(ciel.normalized())
