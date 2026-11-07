# ETDEL © 2026 — intérieur de la timonerie du navire joué (J8) : pupitres, écrans éteints, sièges, répétiteurs, nuit
#
# Timonerie fixe « un peu plus riche, toujours sommaire, sans essuie-glaces » (demande d'ETDEL, J8) : seul le mobilier
# est construit ici ; le volume de la timonerie vue du dedans (faces intérieures, plafond, plancher, montants, vitres
# ouvertes) et les ailerons viennent du modèle du navire (navires3d/, option « interieur »). Repère du navire (avant
# −Z, tribord +X, haut +Y, origine au milieu de Lpp à la flottaison), aux cotes de la timonerie du modèle
# (`modele.timonerie` : x_avant, x_arriere, plancher, allege, linteau, plafond, toit, demi_largeur, epaisseur_murs,
# cloisons_laterales ; plancher 1,80 m sous les yeux, façade 1,2 m devant les yeux, fond 5,0 m derrière) : les cotes de
# vitrage sont celles du modèle (audit 0.15.1 : le mobilier supposait une allège à 1,0 m ; à défaut de cote publiée,
# plancher + 1,0 m et murs de EPAISSEUR_MURS).
# Contenu (ESTIME, choix d'affichage ; références : OMI MSC/Circ.982 pour la disposition générale d'une passerelle) :
# pupitre de façade contre l'allège, plan de travail incliné qui part de l'appui de l'allège (aucune pièce ne dépasse
# l'appui : les montants des vitres restent vus posés dessus, remarque d'ETDEL), écrans sombres encastrés dans le plan
# (les instruments restent en incrustation 2D), un seul pupitre par timonerie (ETDEL, 07/11/2026), deux fauteuils de pilotage, table à
# cartes à l'arrière, portes vers les ailerons quand la timonerie a des cloisons latérales (ailerons fermés de
# l'E-Flexer : ouverte sur eux), répétiteurs suspendus au plafond devant les vitres (cap, angle de barre, vitesse de
# giration, vent), plafonniers.
# Nuit discrète : plafonniers et rétroéclairage des écrans en rouge sombre (préservation de la vision nocturne,
# pratique courante), d'intensité réglée par `regler_nuit` ; lumière rouge très faible dans la timonerie au niveau
# standard et élevé (aucune lumière ajoutée en compatibilité).
extends RefCounted

const Geometrie := preload("res://poste/vue3d/geometrie.gd")
const Rendu := preload("res://socle/rendu.gd")
const ModeleTiers := preload("res://navires3d/modele_tiers.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")

const PUPITRE := Color(0.11, 0.12, 0.13)
const PLAN := Color(0.2, 0.21, 0.22)
const ECRAN := Color(0.02, 0.025, 0.03)
const SIEGE := Color(0.15, 0.15, 0.16)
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
## Essais : sans les consoles reçues, même si elles sont installées sur ce poste.
static var sans_consoles := false

var racine: Node3D
## m (repère navire) : allège retenue (cote publiée du modèle), pour les essais de cohérence.
var allege := 0.0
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
	var sieges_recus := false
	if largeur >= LARGEUR_GRANDS:
		console = _console(CONSOLE_GRANDS)
		sieges_recus = console != null
	if console == null and largeur >= LARGEUR_PUPITRES:
		console = _console(CONSOLE_PUPITRES)
	if console == null and largeur >= LARGEUR_COURTE:
		console = _console(CONSOLE_COURTE)
	if sieges_recus:
		console.scale = Vector3.ONE * ECHELLE_GRANDE_CONSOLE
	if console != null:
		_poser_console(console, plancher, avant)
	var pupitre_genere := console == null
	# Pupitre de façade contre l'allège : plan de travail qui part de l'appui de l'allège et descend de 20° vers
	# l'officier ; écrans encastrés dans le plan (sous la ligne de l'appui).
	var chute := PROFONDEUR_PUPITRE * tan(PENTE_PUPITRE)
	if pupitre_genere:
		_piece(_pupitre(largeur_pupitre, PROFONDEUR_PUPITRE, allege - plancher, allege - plancher - chute), _mat(PUPITRE),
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
	# Fauteuils de pilotage de part et d'autre (ceux du modèle, avec la grande console).
	for cote: float in ([] if sieges_recus else [-1.0, 1.0]):
		var x := cote * 1.6
		_piece(Geometrie.cylindre(0.08, 0.08, plancher, plancher + 0.7, 8), _mat(Color(0.4, 0.4, 0.42)),
				Vector3(x, 0.0, avant + 1.5))
		_piece(Geometrie.boite(0.6, 0.6, 0.15), _mat(SIEGE), Vector3(x, plancher + 0.78, avant + 1.5))
		_piece(Geometrie.boite(0.6, 0.12, 0.75), _mat(SIEGE), Vector3(x, plancher + 1.2, avant + 1.82))
	# Table à cartes et rangements contre la cloison arrière.
	_piece(Geometrie.boite(2.4, 1.0, 0.95), _mat(Color(0.32, 0.3, 0.27)), Vector3(-1.8, plancher + 0.475, arriere - 0.6))
	_piece(Geometrie.boite(2.6, 1.2, 0.04), _mat(Color(0.5, 0.47, 0.4), 0.6),
			Vector3(-1.8, plancher + 0.97, arriere - 0.6))
	_piece(Geometrie.boite(3.0, 0.5, 1.8), _mat(Color(0.42, 0.43, 0.44)), Vector3(2.2, plancher + 0.9, arriere - 0.3))
	# Portes vers les ailerons (panneaux sombres contre les cloisons latérales, vers l'arrière), à la place publiée par
	# le modèle (`porte_laterale` : entre deux montants, jusqu'au linteau) ; sans cloisons (ailerons fermés), la
	# timonerie est ouverte sur eux.
	var porte: Array = cotes.get("porte_laterale", [-float(arriere) + 1.2, 0.9, 2.0])
	for cote: float in ([-1.0, 1.0] if bool(cotes.get("cloisons_laterales", true)) else []):
		_piece(Geometrie.boite(0.06, float(porte[1]), float(porte[2])), _mat(Color(0.3, 0.32, 0.33)),
				Vector3(cote * (demi - 0.03), plancher + 0.5 * float(porte[2]), -float(porte[0])))
	# Répétiteurs suspendus devant les vitres (cap, barre, giration, vent) et leur rail.
	var largeur_rail := minf(largeur * 0.4, 5.0)
	_piece(Geometrie.boite(largeur_rail, 0.08, 0.06), _mat(PUPITRE), Vector3(0.0, plafond - 0.05, avant + 0.35))
	for k in 4:
		var x := -0.5 * largeur_rail + (k + 0.5) * largeur_rail / 4.0
		_piece(Geometrie.boite(0.06, 0.06, 0.2), _mat(PUPITRE), Vector3(x, plafond - 0.15, avant + 0.35))
		var boitier := _piece(Geometrie.boite(0.55, 0.18, 0.32), _mat(PUPITRE), Vector3(x, plafond - 0.4, avant + 0.35))
		boitier.rotation.x = deg_to_rad(12.0)
		var face := _piece(Geometrie.boite(0.45, 0.02, 0.24), _ecran(), Vector3(x, plafond - 0.4, avant + 0.45))
		face.rotation.x = deg_to_rad(12.0)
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
	console.position = Vector3(0.0, plancher, z_mur)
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
