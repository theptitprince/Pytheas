# ETDEL © 2026 — intérieur de la timonerie du navire joué (J8) : pupitres, écrans éteints, sièges, répétiteurs, nuit
#
# Timonerie fixe « un peu plus riche, toujours sommaire, sans essuie-glaces » (demande d'ETDEL, J8) : seul le mobilier
# est construit ici ; le volume de la timonerie vue du dedans (faces intérieures, plafond, plancher, montants, vitres
# ouvertes) et les ailerons viennent du modèle du navire (navires3d/, option « interieur »). Repère du navire (avant
# −Z, tribord +X, haut +Y, origine au milieu de Lpp à la flottaison), aux cotes de la timonerie du modèle
# (`modele.timonerie` : x_avant, x_arriere, plancher, plafond, toit, demi_largeur ; plancher 1,80 m sous les yeux,
# allège à 1,0 m, façade 1,2 m devant les yeux, fond 5,0 m derrière ; murs de EPAISSEUR_MURS).
# Contenu (ESTIME, choix d'affichage ; références : OMI MSC/Circ.982 pour la disposition générale d'une passerelle) :
# pupitre de façade en deux pans (plan de travail incliné, écrans sombres : les instruments restent en incrustation
# 2D), console centrale de conduite, deux fauteuils de pilotage, table à cartes à l'arrière, portes vers les ailerons,
# répétiteurs suspendus au plafond devant les vitres (cap, angle de barre, vitesse de giration, vent), plafonniers.
# Nuit discrète : plafonniers et rétroéclairage des écrans en rouge sombre (préservation de la vision nocturne,
# pratique courante), d'intensité réglée par `regler_nuit` ; lumière rouge très faible dans la timonerie au niveau
# standard et élevé (aucune lumière ajoutée en compatibilité).
extends RefCounted

const Geometrie := preload("res://poste/vue3d/geometrie.gd")
const Rendu := preload("res://socle/rendu.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")

const PUPITRE := Color(0.11, 0.12, 0.13)
const PLAN := Color(0.2, 0.21, 0.22)
const ECRAN := Color(0.02, 0.025, 0.03)
const SIEGE := Color(0.15, 0.15, 0.16)
const MURS := Color(0.55, 0.56, 0.55)
const ROUGE_NUIT := Color(0.9, 0.08, 0.04)
## m : épaisseur des murs de la timonerie du modèle (navires3d/gabarits.gd, _coque_timonerie) : le mobilier s'appuie
## sur leurs faces intérieures.
const EPAISSEUR_MURS := 0.12

var racine: Node3D
var _ecrans: Array[ShaderMaterial] = []
var _plafonniers: Array[ShaderMaterial] = []
var _lumiere: OmniLight3D


## Mobilier de la timonerie aux cotes `cotes` (repère navire, m) : {x_avant, x_arriere, plancher, plafond, demi_largeur}
## (`modele.timonerie` d'un navire construit par Navire3D).
func _init(cotes: Dictionary) -> void:
	racine = Node3D.new()
	racine.name = "Timonerie"
	var plancher := float(cotes["plancher"])
	var allege := plancher + 1.0
	var plafond := float(cotes["plafond"])
	var avant := -float(cotes["x_avant"]) + EPAISSEUR_MURS      # faces intérieures des murs (Z = −x)
	var arriere := -float(cotes["x_arriere"]) - EPAISSEUR_MURS
	var demi := float(cotes["demi_largeur"]) - EPAISSEUR_MURS
	var largeur := 2.0 * demi
	var largeur_pupitre := minf(largeur * 0.78, 14.0)
	# Pupitre de façade : caisson sous l'allège, plan de travail incliné de 20° vers l'officier.
	_piece(Geometrie.boite(largeur_pupitre, 0.8, allege - 0.1 - plancher), _mat(PUPITRE),
			Vector3(0.0, 0.5 * (plancher + allege - 0.1), avant + 0.45))
	var plan := _piece(Geometrie.boite(largeur_pupitre, 0.75, 0.05), _mat(PLAN, 0.5),
			Vector3(0.0, allege - 0.05, avant + 0.5))
	plan.rotation.x = deg_to_rad(-20.0)
	# Écrans éteints (sombres) sur le plan incliné, de part et d'autre de l'axe.
	var nombre := clampi(int(largeur_pupitre / 1.6), 2, 8)
	for k in nombre:
		var x := -0.5 * largeur_pupitre + (k + 0.5) * largeur_pupitre / nombre
		if absf(x) < 0.5:
			continue
		_piece(Geometrie.boite(0.82, 0.05, 0.52), _mat(Color(0.05, 0.05, 0.06), 0.6), Vector3(x, allege - 0.005,
				avant + 0.4)).rotation.x = deg_to_rad(-20.0)
		var ecran := _piece(Geometrie.boite(0.72, 0.03, 0.42), _ecran(), Vector3(x, allege + 0.02, avant + 0.4))
		ecran.rotation.x = deg_to_rad(-20.0)
	# Console centrale de conduite, derrière l'officier (barre et transmetteurs : pupitre vu du haut en incrustation).
	_piece(Geometrie.boite(1.4, 0.7, 1.0), _mat(PUPITRE), Vector3(0.0, plancher + 0.5, avant + 2.0))
	_piece(Geometrie.boite(1.4, 0.7, 0.04), _mat(PLAN, 0.5), Vector3(0.0, plancher + 1.02, avant + 2.0))
	var petit := _piece(Geometrie.boite(0.5, 0.03, 0.35), _ecran(), Vector3(0.0, plancher + 1.06, avant + 1.9))
	petit.rotation.x = deg_to_rad(-30.0)
	# Fauteuils de pilotage de part et d'autre.
	for cote: float in [-1.0, 1.0]:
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
	# Portes vers les ailerons (panneaux sombres contre les cloisons latérales, vers l'arrière).
	for cote: float in [-1.0, 1.0]:
		_piece(Geometrie.boite(0.06, 0.9, 2.0), _mat(Color(0.3, 0.32, 0.33)),
				Vector3(cote * (demi - 0.04), plancher + 1.0, arriere - 1.2))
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
	if _lumiere != null:
		_lumiere.light_energy = 0.05 * nuit
		_lumiere.visible = nuit > 0.02
