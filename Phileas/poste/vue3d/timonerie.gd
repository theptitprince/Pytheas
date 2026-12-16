# ETDEL © 2026 — intérieur de la timonerie du navire joué (J8) : le pupitre de façade, ses écrans éteints, la nuit
#
# Timonerie fixe « un peu plus riche, toujours sommaire, sans essuie-glaces » (demande d'ETDEL, J8) : seul le mobilier
# est construit ici ; le volume de la timonerie vue du dedans (faces intérieures, plafond, plancher, montants, vitres
# ouvertes) et les ailerons viennent du modèle du navire (navires3d/, option « interieur »). Repère du navire (avant
# −Z, tribord +X, haut +Y, origine au milieu de Lpp à la flottaison), aux cotes de la timonerie du modèle
# (`modele.timonerie` : x_avant, x_arriere, plancher, allege, linteau, plafond, toit, demi_largeur, epaisseur_murs,
# cloisons_laterales ; plancher 1,70 m sous les yeux, façade 1,2 m devant les yeux, fond 5,0 m derrière) : les cotes de
# vitrage sont celles du modèle (audit 0.15.1 : le mobilier supposait une allège à 1,0 m ; à défaut de cote publiée,
# plancher + 1,0 m et murs de EPAISSEUR_MURS).
# Contenu (ESTIME, choix d'affichage ; références : OMI MSC/Circ.982 pour la disposition générale d'une passerelle) :
# pupitre de façade contre l'allège, plan de travail incliné qui part de l'appui de l'allège (aucune pièce ne dépasse
# l'appui : les montants des vitres restent vus posés dessus, remarque d'ETDEL), écrans sombres encastrés dans le plan
# (les instruments restent en incrustation 2D), un seul pupitre par timonerie, sans sièges ni mobilier à l'arrière ni répétiteurs
# (ETDEL, 07/11/2026 : on ne garde que le pupitre de commande avant) ; portes vers les ailerons quand la timonerie a des
# cloisons latérales (ailerons fermés de l'E-Flexer : ouverte sur eux), plafonniers.
# Nuit discrète : plafonniers et rétroéclairage des écrans en rouge sombre (préservation de la vision nocturne,
# pratique courante), d'intensité réglée par `regler_nuit` ; lumière rouge très faible dans la timonerie au niveau
# standard et élevé (aucune lumière ajoutée en compatibilité).
extends RefCounted

const Geometrie := preload("res://poste/vue3d/geometrie.gd")
const Rendu := preload("res://socle/rendu.gd")
const ModeleTiers := preload("res://navires3d/modele_tiers.gd")
const PostesVue := preload("res://socle/postes_vue.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")

const PUPITRE := Color(0.11, 0.12, 0.13)
const PLAN := Color(0.2, 0.21, 0.22)
const ECRAN := Color(0.02, 0.025, 0.03)
const MURS := Color(0.55, 0.56, 0.55)
const ROUGE_NUIT := Color(0.9, 0.08, 0.04)
## m : épaisseur des murs de la timonerie du modèle (navires3d/gabarits.gd, _coque_timonerie), à défaut de la cote
## publiée `epaisseur_murs` : le mobilier s'appuie sur leurs faces intérieures.
const EPAISSEUR_MURS := 0.12
## Plan de travail du pupitre de façade : profondeur (m) et pente vers l'officier (ESTIME, pupitres usuels).
const PROFONDEUR_PUPITRE := 0.8
const PENTE_PUPITRE := 0.3490658503988659       # 20°
## 0.26.0 (ETDEL, 179) : grande console des grands navires, pupitres, et notre petit pupitre en dessous (pêche).
const CONSOLE_GRANDS := "ships_driving_systems_2"
const CONSOLE_PUPITRES := "integrated_navigation_system"
const LARGEUR_GRANDS := 20.0                    # m entre cloisons : ESTIME, sépare l'E-Flexer et le VLCC du ferry de 100 m
const LARGEUR_PUPITRES := 8.2                   # m entre cloisons : les pupitres (7,68 m) à 94 % de la largeur
## ETDEL, 07/11/2026 : la timonerie d'un petit navire reste à sa taille, c'est le pupitre qu'on coupe (importer_modele, CONSOLES).
const CONSOLE_COURTE := "integrated_navigation_system_court"
const LARGEUR_COURTE := 3.6                     # m entre cloisons : le pupitre coupé (3,4 m) à 94 % de la largeur
## ESTIME : à son échelle, la grande console (1,65 m de haut) cache l'étrave de la passerelle (façade à 1,1 m des yeux). Réduite, elle garde le
## dessus des écrans sous 1,30 m, comme une console d'officier assis.
const ECHELLE_GRANDE_CONSOLE := 0.79
## m : officier debout derrière le pupitre (ETDEL, 16/12/2026), yeux en arrière de son bord : demi-épaisseur du corps,
## 0,15 m, et autant de jeu (ESTIME) ; demi-largeur du corps, où ce bord est cherché (ESTIME).
const MARGE_DEBOUT := 0.3
const DEMI_CORPS := 0.25
## Essais : sans les consoles reçues, même si elles sont installées sur ce poste.
static var sans_consoles := false

var racine: Node3D
## m (repère navire) : allège retenue (cote publiée du modèle), pour les essais de cohérence.
var allege := 0.0
var _pupitre_pose: Node3D               # console reçue, ou notre caisson
var _fond := 0.0                        # m (repère navire, x) : faces intérieures du fond et de la façade
var _facade := 0.0
var _ecrans: Array[ShaderMaterial] = []
var _plafonniers: Array[ShaderMaterial] = []
## Matériaux des consoles reçues : avec texture (écrans, panneaux), et unis.
var _ecrans_recus: Array[ShaderMaterial] = []
var _unis_recus: Array[ShaderMaterial] = []
var _lumiere: OmniLight3D


## Mobilier de la timonerie aux cotes `cotes` (repère navire, m) : {x_avant, x_arriere, plancher, allege, plafond,
## demi_largeur, epaisseur_murs, cloisons_laterales, porte_laterale} (`modele.timonerie` d'un navire construit par
## Navire3D).
func _init(cotes: Dictionary) -> void:
	racine = Node3D.new()
	racine.name = "Timonerie"
	var plancher := float(cotes["plancher"])
	allege = float(cotes.get("allege", plancher + 1.0))
	var plafond := float(cotes["plafond"])
	var e := float(cotes.get("epaisseur_murs", EPAISSEUR_MURS))
	var avant := -float(cotes["x_avant"]) + e      # faces intérieures des murs (Z = −x)
	var arriere := -float(cotes["x_arriere"]) - e
	var demi := float(cotes["demi_largeur"]) - e
	var largeur := 2.0 * demi
	var largeur_pupitre := minf(largeur * 0.78, 14.0)
	# 0.26.0 : console reçue sur les grands navires (écrans en images fixes, jamais nos instruments), si elle est installée sur ce poste ; un seul pupitre, en façade (ETDEL, 07/11/2026).
	var console: Node3D = null
	var grande_console := false
	if largeur >= LARGEUR_GRANDS:
		console = _console(CONSOLE_GRANDS)
		grande_console = console != null
	if console == null and largeur >= LARGEUR_PUPITRES:
		console = _console(CONSOLE_PUPITRES)
	if console == null and largeur >= LARGEUR_COURTE:
		console = _console(CONSOLE_COURTE)
	if grande_console:
		console.scale = Vector3.ONE * ECHELLE_GRANDE_CONSOLE
	_fond = -arriere
	_facade = -avant
	_pupitre_pose = console
	if console != null:
		_poser_console(console, plancher, avant)
	var pupitre_genere := console == null
	# Pupitre de façade contre l'allège : plan de travail qui part de l'appui de l'allège et descend de 20° vers
	# l'officier ; écrans encastrés dans le plan (sous la ligne de l'appui).
	var chute := PROFONDEUR_PUPITRE * tan(PENTE_PUPITRE)
	if pupitre_genere:
		_pupitre_pose = _piece(_pupitre(largeur_pupitre, PROFONDEUR_PUPITRE, allege - plancher, allege - plancher - chute), _mat(PUPITRE),
				Vector3(0.0, plancher, avant))
	var nombre := clampi(int(largeur_pupitre / 1.6), 2, 8) if pupitre_genere else 0
	var milieu_pente := Vector3(0.0, allege - 0.5 * chute, avant + 0.5 * PROFONDEUR_PUPITRE)
	var normale_pente := Vector3(0.0, cos(PENTE_PUPITRE), sin(PENTE_PUPITRE))
	for k in nombre:
		var x := -0.5 * largeur_pupitre + (k + 0.5) * largeur_pupitre / nombre
		if absf(x) < 0.5:
			continue
		var cadre := _piece(Geometrie.boite(0.82, 0.52, 0.02), _mat(Color(0.05, 0.05, 0.06), 0.6),
				milieu_pente + Vector3(x, 0.0, 0.0) + normale_pente * 0.01)
		cadre.rotation.x = PENTE_PUPITRE
		var ecran := _piece(Geometrie.boite(0.72, 0.42, 0.01), _ecran(),
				milieu_pente + Vector3(x, 0.0, 0.0) + normale_pente * 0.025)
		ecran.rotation.x = PENTE_PUPITRE
	# Portes vers les ailerons (panneaux sombres contre les cloisons latérales, vers l'arrière), à la place publiée par
	# le modèle (`porte_laterale` : entre deux montants, jusqu'au linteau) ; sans cloisons (ailerons fermés), la
	# timonerie est ouverte sur eux.
	var porte: Array = cotes.get("porte_laterale", [-float(arriere) + 1.2, 0.9, 2.0])
	for cote: float in ([-1.0, 1.0] if bool(cotes.get("cloisons_laterales", true)) else []):
		_piece(Geometrie.boite(0.06, float(porte[1]), float(porte[2])), _mat(Color(0.3, 0.32, 0.33)),
				Vector3(cote * (demi - 0.03), plancher + 0.5 * float(porte[2]), -float(porte[0])))
	# Plafonniers, en arrière des yeux (hors de la vue vers l'avant).
	for i in 3:
		for j in 2:
			var m := _mat(Color(0.7, 0.7, 0.68), 0.6)
			_plafonniers.append(m)
			_piece(Geometrie.boite(0.3, 0.3, 0.03), m, Vector3(-largeur * 0.3 + i * largeur * 0.3,
					plafond - 0.02, avant + 2.6 + j * 1.8))
	if Rendu.niveau != Rendu.COMPATIBILITE:
		_lumiere = OmniLight3D.new()
		_lumiere.light_color = ROUGE_NUIT
		_lumiere.omni_range = maxf(largeur * 0.6, 6.0)
		_lumiere.shadow_enabled = false
		_lumiere.light_energy = 0.0
		_lumiere.position = Vector3(0.0, plafond - 0.3, avant + 2.0)
		racine.add_child(_lumiere)


## Recul (m, ≥ 0) des yeux de la timonerie, d'abscisse `x_yeux` à la fiche, pour que l'officier se tienne derrière le
## pupitre posé sans sortir de la timonerie.
func recul_debout(x_yeux: float) -> float:
	return clampf(x_yeux - x_arriere_pupitre() + MARGE_DEBOUT, 0.0, maxf(x_yeux - _fond - MARGE_DEBOUT, 0.0))


## Reculs admis (m, depuis les yeux `x_yeux` de la fiche ; x le plus en avant, < 0) : de la façade vitrée, où l'officier
## s'avance, au point « arrière de la passerelle », sans sortir de la timonerie.
func limites_recul(x_yeux: float) -> Vector2:
	return Vector2(-maxf(_facade - MARGE_DEBOUT - x_yeux, 0.0), clampf(x_yeux - _fond - MARGE_DEBOUT, 0.0,
			PostesVue.RECUL_ARRIERE))


## Abscisse (m, repère navire) du bord arrière du pupitre devant l'officier : point le plus en arrière de ses faces, à
## DEMI_CORPS de l'axe au plus.
func x_arriere_pupitre() -> float:
	var z := -INF
	var plans: Array[Plane] = [Plane(Vector3.RIGHT, DEMI_CORPS), Plane(Vector3.LEFT, DEMI_CORPS)]
	for instance in ModeleTiers._instances(_pupitre_pose):
		var repere := Transform3D.IDENTITY
		var n: Node = instance
		while n != racine:
			repere = (n as Node3D).transform * repere
			n = n.get_parent()
		if instance.mesh == null or (repere * instance.mesh.get_aabb()).end.z <= z:
			continue
		var f := repere * instance.mesh.get_faces()
		for i in range(0, f.size(), 3):
			if maxf(f[i].z, maxf(f[i + 1].z, f[i + 2].z)) <= z:
				continue
			var coupe := PackedVector3Array([f[i], f[i + 1], f[i + 2]])
			for plan in plans:
				coupe = Geometry3D.clip_polygon(coupe, plan)
			for q in coupe:
				z = maxf(z, q.z)
	return -z


## Console reçue : modeles_tiers/passerelles/<nom>/console.glb ; null si elle n'est pas installée ou illisible.
static func _console(nom: String) -> Node3D:
	if sans_consoles or not Rendu.modeles_tiers_permis():
		return null
	for d: String in ModeleTiers.dossiers():
		var chemin := d.path_join("passerelles").path_join(nom).path_join("console.glb")
		if FileAccess.file_exists(chemin):
			var gabarit := ModeleTiers._charger(chemin)
			return gabarit.duplicate() as Node3D if gabarit != null else null
	return null


## Console posée contre la façade (z_mur), centrée, à son échelle (mètres du fichier), écrans vers l'arrière.
func _poser_console(console: Node3D, plancher: float, z_mur: float) -> void:
	# Façade de la console et face intérieure de la cloison coplanaires : elles se battaient au rendu ; la console est posée un peu devant.
	# ESTIME : tampon de profondeur 24 bits, plan proche 0,2 m : écart résolu ≈ d²/(0,2 × 2²⁴), 3 µm à 3 m de l'œil ; 2 mm le dépasse de loin, invisible.
	const ECART_CLOISON := 0.002
	console.position = Vector3(0.0, plancher, z_mur + ECART_CLOISON)
	racine.add_child(console)
	for instance in ModeleTiers._instances(console):
		for i in instance.mesh.get_surface_count() if instance.mesh != null else 0:
			var m := instance.mesh.surface_get_material(i) as ShaderMaterial
			if m != null:
				if m.get_shader_parameter("texture_couleur") != null:
					_ecrans_recus.append(m)
				else:
					_unis_recus.append(m)


## Caisson du pupitre de façade : largeur selon X (centré), de la face du mur (Z = 0) vers l'officier (Z = profondeur),
## du plancher (Y = 0) au plan de travail, haut de `haut_mur` contre le mur et de `haut_avant` côté officier.
static func _pupitre(largeur: float, profondeur: float, haut_mur: float, haut_avant: float) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w := 0.5 * largeur
	var profil: Array[Vector2] = [Vector2(0.0, 0.0), Vector2(profondeur, 0.0), Vector2(profondeur, haut_avant),
			Vector2(0.0, haut_mur)]
	var centre := Vector2(0.5 * profondeur, 0.25 * (haut_mur + haut_avant))
	# Faces du profil (Z, Y) extrudé selon X : dessous, devant, plan incliné, dos ; puis les deux joues.
	for i in 4:
		var a := profil[i]
		var b := profil[(i + 1) % 4]
		var arete := b - a
		var n2 := Vector2(arete.y, -arete.x).normalized()
		if n2.dot(0.5 * (a + b) - centre) < 0.0:
			n2 = -n2
		var n := Vector3(0.0, n2.y, n2.x)
		Geometrie._triangle(surface, Vector3(-w, a.y, a.x), Vector3(w, a.y, a.x), Vector3(w, b.y, b.x), n)
		Geometrie._triangle(surface, Vector3(-w, a.y, a.x), Vector3(w, b.y, b.x), Vector3(-w, b.y, b.x), n)
	for s: float in [-1.0, 1.0]:
		var n := Vector3(s, 0.0, 0.0)
		var q: Array[Vector3] = []
		for pt in profil:
			q.append(Vector3(s * w, pt.y, pt.x))
		Geometrie._triangle(surface, q[0], q[1], q[2], n)
		Geometrie._triangle(surface, q[0], q[2], q[3], n)
	return surface.commit()


func _mat(couleur: Color, rugosite := 0.85) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER_DECOR
	m.set_shader_parameter("couleur", couleur)
	m.set_shader_parameter("rugosite", rugosite)
	return m


func _ecran() -> ShaderMaterial:
	var m := _mat(ECRAN, 0.2)
	_ecrans.append(m)
	return m


func _piece(maillage: Mesh, mat: Material, position := Vector3.ZERO) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = maillage
	instance.material_override = mat
	instance.position = position
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	racine.add_child(instance)
	return instance


## Éclairage de nuit (0 : jour, 1 : nuit noire) : plafonniers et écrans en rouge sombre, lumière rouge très faible.
func regler_nuit(nuit: float) -> void:
	for m in _plafonniers:
		m.set_shader_parameter("couleur", Color(0.7, 0.7, 0.68).lerp(Color(0.25, 0.03, 0.02), nuit))
		m.set_shader_parameter("emission", 0.0 if nuit < 0.05 else 1.2 * nuit)
	for m in _ecrans:
		m.set_shader_parameter("couleur", ECRAN.lerp(Color(0.12, 0.02, 0.015), nuit))
		m.set_shader_parameter("emission", 0.35 * nuit)
	# Écrans en images fixes, baissés la nuit ; le reste de la console à peine visible (ESTIME, choix d'affichage).
	for m in _ecrans_recus:
		m.set_shader_parameter("lueur", 0.2 * nuit)
	for m in _unis_recus:
		m.set_shader_parameter("lueur", 0.015 * nuit)
	if _lumiere != null:
		_lumiere.light_energy = 0.05 * nuit
		_lumiere.visible = nuit > 0.02
