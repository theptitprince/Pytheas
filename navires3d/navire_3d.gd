# ETDEL © 2026 — navires 3D réalistes : construction d'un modèle à l'échelle de sa description, livrée, feux, LOD
#
# Interface (à brancher dans la vue 3D) :
#   var modele := Navire3D.construire(description, Navire3D.niveau_rendu(Rendu.niveau), description.apparence,
#           {"interieur": joue})
#   Navire3D.regler_feux(modele, etat.feux)                         # à chaque état reçu (10 Hz)
#   Navire3D.animer(modele, camera.global_position, soleil_hauteur, visibilite)   # à chaque image
#   Navire3D.signal_sonore(modele, actif)                           # début et fin d'un son du sifflet
# (`maj(modele, etat, oeil, soleil_hauteur, visibilite)` fait les deux premiers d'un coup.)
# Le modèle rendu est un Node3D (modele_navire_3d.gd) dont l'origine est O (milieu de Lpp, plan diamétral,
# flottaison), l'avant vers −Z local, le tribord vers +X, le haut vers +Y : il se pose par Repere.transform_godot comme
# les modèles de passerelle_3d.gd. Aucune physique (règle 2) : formes et livrées sont de l'affichage.
#
# Méthode (docs/recherches/j8_navires_3d.md) : génération procédurale, sans modèle tiers ; coque paramétrique
# (coque.gd), superstructures, apparaux et feux par gabarit (gabarits.gd), livrée de [apparence] (livree.gd), textures
# des logos dessinées par le code, noms en Label3D. Deux niveaux de détail au moins (atelier.gd : silhouette toujours,
# apparaux moyens jusqu'à 4 km, petits apparaux jusqu'à 900 m) ; trois niveaux de rendu (RENDU_*).
class_name Navire3D
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Feux := preload("res://socle/feux.gd")
const Atelier := preload("res://navires3d/atelier.gd")
const Coque := preload("res://navires3d/coque.gd")
const Gabarits := preload("res://navires3d/gabarits.gd")
const Livree := preload("res://navires3d/livree.gd")
const ModeleNavire3D := preload("res://navires3d/modele_navire_3d.gd")
const SHADER_COQUE := preload("res://navires3d/coque.gdshader")
const SHADER_PEINTURE := preload("res://navires3d/peinture.gdshader")
const SHADER_FACADE := preload("res://navires3d/facade.gdshader")
const SHADER_MARQUE := preload("res://navires3d/marque.gdshader")
const SHADER_FEU := preload("res://navires3d/feu_navire.gdshader")

## Niveaux de rendu (à accorder avec la vue 3D) : compatibilité (OpenGL 3.3, PC modeste : moitié des segments, sans
## petits apparaux, sans projecteurs ni ombres des détails), standard, élevé (coque et cylindres plus fins).
const RENDU_COMPATIBILITE := 0
const RENDU_STANDARD := 1
const RENDU_ELEVE := 2
const NOMS_RENDU := {"compatibilite": RENDU_COMPATIBILITE, "standard": RENDU_STANDARD, "eleve": RENDU_ELEVE}
## m : portée de vue des inscriptions et des logos (au-delà, illisibles ; ils ne suivent pas la courbure).
const PORTEE_INSCRIPTIONS := 2500.0
const TAILLE_POLICE := 96

## Proportions des passerelles de référence (navire.toml des navires joués), pour estimer celle d'un navire du même
## gabarit qui n'en déclare pas (maquettes) : longueurs rapportées à Lpp, largeurs à B, hauteurs au tirant d'eau.
const REFERENCES := {
	Gabarits.PETROLIER: {"Lpp": 320.0, "B": 58.0, "d": 20.8, "x": -90.5, "y_aileron": 28.0, "hauteur_oeil": 27.8,
		"L_OA": 333.0, "franc_bord": 9.2, "chateau_arriere": -113.5, "chateau_avant": -87.5, "chateau_hauteur": 19.6},
	Gabarits.FERRY_EFLEXER: {"Lpp": 202.5, "B": 27.8, "d": 6.4, "x": 76.0, "y_aileron": 14.2, "hauteur_oeil": 30.3,
		"L_OA": 214.5, "franc_bord": 14.0, "chateau_arriere": -10.0, "chateau_avant": 80.0, "chateau_hauteur": 17.3},
	Gabarits.FERRY_100M: {"Lpp": 100.0, "B": 18.0, "d": 4.85, "x": 29.0, "y_aileron": 9.0, "hauteur_oeil": 14.8,
		"L_OA": 108.0, "franc_bord": 6.8, "chateau_arriere": -40.0, "chateau_avant": 32.0, "chateau_hauteur": 9.0},
}


# --- Interface ---------------------------------------------------------------------------------------------------

## Modèle 3D du navire `description`, au niveau de rendu `niveau_rendu` (RENDU_* ; niveau_rendu(Rendu.niveau) pour le
## niveau de la vue 3D), dans la livrée `apparence` (navires[].apparence, section [apparence] de navire.toml ; {} :
## livrée neutre). Options :
## - "interieur" (bool) : navire vu de sa propre timonerie (navire joué) ; la timonerie reçoit en plus ses faces
##   intérieures, son plafond et ses montants (les vitres sont des ouvertures), les ailerons restent (postes de vue),
##   les boîtiers des feux de côté (aux yeux des ailerons) sont omis ; le mobilier reste à la vue 3D, aux cotes de
##   `modele.timonerie` ;
## - "sans_timonerie" (bool) : volume de la timonerie omis (toit compris), pour une timonerie construite ailleurs ;
## - "sans_ailerons" (bool) : ailerons omis.
static func construire(description: Protocole.DescriptionNavire, niveau_rendu := RENDU_STANDARD,
		apparence := {}, options := {}) -> ModeleNavire3D:
	var gabarit := gabarit_de(description, apparence)
	var p := passerelle_de(description, apparence)
	var livree := Livree.depuis(apparence, gabarit) as Livree
	if livree.limite_coque_ar < 0.0:
		livree.limite_coque_ar = 0.62 * p.franc_bord
	if livree.limite_coque_av < 0.0:
		livree.limite_coque_av = 0.78 * p.franc_bord
	var coque := Coque.new(Gabarits.forme(gabarit, description, p))
	var atelier := Atelier.new()
	atelier.finesse = [0.5, 1.0, 1.5][clampi(niveau_rendu, 0, 2)]
	var c := Gabarits.chantier(atelier, coque, p, livree, description)
	var interieur := bool(options.get("interieur", false))
	c.interieur = interieur
	c.sans_timonerie = bool(options.get("sans_timonerie", false))
	c.sans_ailerons = bool(options.get("sans_ailerons", false))
	c.niveau = niveau_rendu
	var colonnes: int = [56, 110, 160][clampi(niveau_rendu, 0, 2)]
	var pas_vertical: float = [2.4, 1.2, 0.8][clampi(niveau_rendu, 0, 2)]
	var abscisses := PackedFloat64Array()
	for marche: Dictionary in [coque.gaillard, coque.dunette]:
		if not marche.is_empty():
			abscisses.append(float(marche["x"]) - 0.2)
			abscisses.append(float(marche["x"]) + 0.2)
	c.livet = coque.mailler(atelier, colonnes, pas_vertical, livree.pont, abscisses)
	if gabarit == Gabarits.PETROLIER:
		Gabarits.petrolier(c)
	else:
		Gabarits.ferry(c, gabarit == Gabarits.FERRY_EFLEXER)
	var modele := ModeleNavire3D.new()
	modele.name = "Navire3D_" + description.nom.validate_node_name()
	modele.gabarit = gabarit
	modele.description = description
	modele.passerelle = p
	modele.coque = coque
	modele.timonerie = c.timonerie
	modele.niveau_rendu = niveau_rendu
	_poser_lanternes(c, modele, interieur)
	modele.materiaux = _materiaux(livree, description.nom)
	var detail_max := Atelier.DETAIL_MOYEN if niveau_rendu == RENDU_COMPATIBILITE else Atelier.DETAIL_FIN
	atelier.construire(modele, modele.materiaux, niveau_rendu != RENDU_COMPATIBILITE, detail_max)
	modele.triangles = atelier.triangles()
	_poser_inscriptions(c, modele)
	_poser_logos(c, modele, livree)
	_poser_feux(c, modele)
	if niveau_rendu != RENDU_COMPATIBILITE:
		for q in c.projecteurs:
			var lumiere := OmniLight3D.new()
			lumiere.position = Atelier.p(q.x, q.y, q.z)
			lumiere.omni_range = 90.0
			lumiere.light_energy = 5.0
			lumiere.light_color = Feux.couleur_affichage("blanc").lerp(Color(1.0, 0.8, 0.55), 0.5)
			lumiere.shadow_enabled = false
			lumiere.visible = false
			lumiere.distance_fade_enabled = true
			lumiere.distance_fade_begin = 1500.0
			lumiere.distance_fade_length = 500.0
			modele.add_child(lumiere)
			modele.projecteurs.append(lumiere)
	return modele


## Feux allumés publiés (etat.navires[].feux).
static func regler_feux(modele: ModeleNavire3D, masque: int) -> void:
	modele.regler_feux(masque)


## Une image : feux vus depuis `oeil` (position globale de la caméra), fenêtres éclairées et projecteurs la nuit.
static func animer(modele: ModeleNavire3D, oeil: Vector3, soleil_hauteur: float,
		visibilite := Protocole.VISIBILITE_DEFAUT) -> void:
	modele.animer(oeil, soleil_hauteur, visibilite)


## Sifflet : début (true) ou fin (false) d'un son ; le feu de manœuvre s'allume avec chaque son s'il est en service.
static func signal_sonore(modele: ModeleNavire3D, actif: bool) -> void:
	modele.signal_sonore(actif)


## regler_feux puis animer.
static func maj(modele: ModeleNavire3D, etat: Protocole.EtatNavire, oeil: Vector3, soleil_hauteur: float,
		visibilite := Protocole.VISIBILITE_DEFAUT) -> void:
	if etat != null:
		modele.regler_feux(etat.feux)
	modele.animer(oeil, soleil_hauteur, visibilite)


## Niveau de rendu d'un nom (« compatibilite », « standard », « eleve ») ; RENDU_STANDARD si inconnu.
static func niveau_rendu(nom: String) -> int:
	return NOMS_RENDU.get(nom, RENDU_STANDARD)


## Gabarit du navire : `apparence.gabarit` s'il est connu, sinon d'après le modèle de bibliothèque et le type.
static func gabarit_de(description: Protocole.DescriptionNavire, apparence := {}) -> String:
	var choisi := str(apparence.get("gabarit", ""))
	if Gabarits.GABARITS.has(choisi):
		return choisi
	var modele := description.modele.to_lower()
	if modele.contains("kvlcc") or description.type_navire.to_lower().contains("trolier"):
		return Gabarits.PETROLIER
	if modele.contains("eflexer") or modele.contains("e_flexer"):
		return Gabarits.FERRY_EFLEXER
	if modele.contains("hiroshima"):
		return Gabarits.FERRY_100M
	# Autre navire : le gabarit le plus proche par sa longueur.
	if description.type_navire.to_lower().contains("ferry"):
		return Gabarits.FERRY_EFLEXER if description.Lpp > 150.0 else Gabarits.FERRY_100M
	return Gabarits.PETROLIER


## Passerelle du navire : celle de la description (navire.toml), sinon estimée à l'échelle de la passerelle de
## référence de son gabarit (REFERENCES ; longueurs à Lpp, largeurs à B, hauteurs au tirant d'eau : ESTIME).
static func passerelle_de(description: Protocole.DescriptionNavire, apparence := {}) -> Protocole.Passerelle:
	if description.passerelle != null:
		return description.passerelle
	var r: Dictionary = REFERENCES[gabarit_de(description, apparence)]
	var kl := description.Lpp / float(r["Lpp"])
	var kb := description.B / float(r["B"])
	var p := Protocole.Passerelle.new()
	p.x = float(r["x"]) * kl
	p.y_aileron = float(r["y_aileron"]) * kb
	p.L_OA = float(r["L_OA"]) * kl
	p.chateau_arriere = float(r["chateau_arriere"]) * kl
	p.chateau_avant = float(r["chateau_avant"]) * kl
	# Hauteurs : à l'échelle de Lpp (maquette homothétique).
	p.franc_bord = float(r["franc_bord"]) * kl
	p.chateau_hauteur = float(r["chateau_hauteur"]) * kl
	p.hauteur_oeil = float(r["hauteur_oeil"]) * kl
	return p


# --- Construction ------------------------------------------------------------------------------------------------

static func _materiaux(livree: Livree, nom: String) -> Dictionary:
	var coque := ShaderMaterial.new()
	coque.shader = SHADER_COQUE
	coque.set_shader_parameter("couleur_carene", livree.carene)
	coque.set_shader_parameter("ligne_carene", livree.ligne_carene)
	coque.set_shader_parameter("couleur_coque", livree.coque)
	coque.set_shader_parameter("couleur_haut", livree.haut_coque)
	coque.set_shader_parameter("limite_ar", livree.limite_coque_ar)
	coque.set_shader_parameter("limite_av", livree.limite_coque_av)
	coque.set_shader_parameter("couleur_bande", livree.bande)
	coque.set_shader_parameter("bande_epaisseur", livree.bande_epaisseur)
	var peinture := ShaderMaterial.new()
	peinture.shader = SHADER_PEINTURE
	var metal := ShaderMaterial.new()
	metal.shader = SHADER_PEINTURE
	metal.set_shader_parameter("rugosite", 0.35)
	metal.set_shader_parameter("metal", 0.5)
	var facade := ShaderMaterial.new()
	facade.shader = SHADER_FACADE
	facade.set_shader_parameter("graine", float(hash(nom) % 997))
	return {"coque": coque, "peinture": peinture, "metal": metal, "facade": facade}


## Corps des lanternes (boîtier, écran des feux de côté) et support : bras depuis un mât proche, sinon poteau depuis la
## surface au-dessous. Un feu que la description place dans une superstructure du modèle est remonté au-dessus de son
## toit (« releve ») ; la position publiée reste celle du serveur. Depuis la 0.15.0, le serveur place le feu de poupe et
## les feux de mouillage au-dessus des ponts des plages de manœuvre (pytheas/serveur/feux_navire.py) : seul l'éclairage
## des ponts de l'E-Flexer, au milieu, tombe encore dans les superstructures (question 79).
static func _poser_lanternes(c: Gabarits.Chantier, modele: ModeleNavire3D, interieur: bool) -> void:
	var a := c.a
	for feu in c.description.feux:
		var q := Vector3(feu.x, feu.y, feu.z)
		var releve := false
		# Dans une superstructure (volume posé sur le pont) : au-dessus de son toit.
		for vol: Dictionary in c.volumes:
			var sommet := float(vol["haut"])
			if not feu.nom.begins_with("cote_") and q.x >= float(vol["x0"]) and q.x <= float(vol["x1"]) \
					and q.y >= float(vol["y0"]) and q.y <= float(vol["y1"]) and sommet > q.z - 0.3:
				q.z = sommet + 1.3
				releve = true
		modele.feux.append({"feu": feu, "position": q, "releve": releve, "sprite": null, "materiau": null,
				"lentille": null, "intensite": 0.0})
		var cote := feu.nom.begins_with("cote_")
		if cote and interieur:
			continue
		# Support : bras horizontal depuis le mât le plus proche (moins de 4 m), sinon poteau.
		var support := false
		for m: Dictionary in c.mats:
			var d := Vector2(q.x - float(m["x"]), q.y - float(m["y"])).length()
			if d < 4.0 and q.z >= float(m["bas"]) and q.z <= float(m["haut"]) + 0.5:
				if d > 0.25:
					a.regler(Gabarits.BLANC, "peinture", Atelier.DETAIL_MOYEN)
					a.barre(Vector3(float(m["x"]), float(m["y"]), q.z - 0.35), Vector3(q.x, q.y, q.z - 0.35), 0.14)
				support = true
				break
		if not support:
			var s := c.surface_sous(q.x, q.y, q.z - 0.4)
			if s > -INF and q.z - s > 0.6:
				a.regler(Gabarits.BLANC, "peinture", Atelier.DETAIL_MOYEN)
				a.cylindre(Vector3(q.x, q.y, s), Vector3(q.x, q.y, q.z - 0.3), 0.09, 0.07, 6)
		a.regler(Gabarits.NOIR, "peinture", Atelier.DETAIL_MOYEN)
		a.boite(Vector3(q.x, q.y, q.z - 0.3), Vector3(0.5, 0.5, 0.12))
		a.boite(Vector3(q.x, q.y, q.z + 0.25), Vector3(0.42, 0.42, 0.1))
		if cote:
			# Écran intérieur du feu de côté (annexe I 10 du RIPAM), peint en noir mat.
			var dedans := -signf(feu.y)
			a.boite(Vector3(q.x - 0.2, q.y + dedans * 0.35, q.z), Vector3(1.0, 0.06, 0.7))


static func _poser_feux(c: Gabarits.Chantier, modele: ModeleNavire3D) -> void:
	for i in modele.feux.size():
		var entree := modele.feux[i]
		var feu: Protocole.FeuNavire = entree["feu"]
		var q: Vector3 = entree["position"]
		var projecteur := feu.couleur == "projecteur"
		var couleur: Color = ModeleNavire3D.COULEUR_PROJECTEUR if projecteur else Feux.couleur_affichage(feu.couleur)
		var quad := QuadMesh.new()
		quad.size = Vector2(1.0, 1.0)
		var sprite := MeshInstance3D.new()
		sprite.name = "Feu_" + feu.nom
		sprite.mesh = quad
		var materiau := ShaderMaterial.new()
		materiau.shader = SHADER_FEU
		materiau.set_shader_parameter("taille_px", ModeleNavire3D.TAILLE_FEU_PX)
		materiau.set_shader_parameter("couleur", couleur)
		sprite.material_override = materiau
		sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sprite.extra_cull_margin = 16384.0
		sprite.position = Atelier.p(q.x, q.y, q.z)
		sprite.visible = false
		modele.add_child(sprite)
		# Lentille (globe) qui luit quand le feu est allumé, vue de près.
		var globe := SphereMesh.new()
		globe.radius = 0.16
		globe.height = 0.36
		globe.radial_segments = 8
		globe.rings = 4
		var lentille := MeshInstance3D.new()
		lentille.mesh = globe
		var verre := StandardMaterial3D.new()
		verre.albedo_color = couleur.darkened(0.3)
		verre.emission_enabled = true
		verre.emission = couleur
		verre.emission_energy_multiplier = 2.0
		lentille.material_override = verre
		lentille.position = sprite.position
		lentille.visible = false
		lentille.visibility_range_end = 900.0
		lentille.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		modele.add_child(lentille)
		entree["sprite"] = sprite
		entree["materiau"] = materiau
		entree["lentille"] = lentille
		entree["intensite"] = Feux.intensite(ModeleNavire3D.PORTEE_PROJECTEUR if projecteur else feu.portee)


static func _poser_inscriptions(c: Gabarits.Chantier, modele: ModeleNavire3D) -> void:
	for e in c.etiquettes:
		var etiquette := Label3D.new()
		etiquette.text = str(e["texte"])
		etiquette.font_size = TAILLE_POLICE
		# Hauteur des capitales ≈ 0,72 du corps de la police.
		etiquette.pixel_size = float(e["hauteur"]) / (0.72 * TAILLE_POLICE)
		etiquette.modulate = e["couleur"]
		etiquette.outline_size = 0
		etiquette.shaded = true
		etiquette.double_sided = false
		etiquette.alpha_cut = Label3D.ALPHA_CUT_DISCARD
		etiquette.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		etiquette.visibility_range_end = PORTEE_INSCRIPTIONS
		etiquette.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		etiquette.position = Atelier.p(float(e["x"]), float(e["y"]), float(e["z"]))
		var normale := Atelier.v(float(e["nx"]), float(e["ny"]), 0.0).normalized()
		etiquette.basis = Basis.looking_at(-normale, Vector3.UP)
		modele.add_child(etiquette)


static func _poser_logos(c: Gabarits.Chantier, modele: ModeleNavire3D, livree: Livree) -> void:
	if c.marques.is_empty():
		return
	var texture := livree.texture_logo()
	if texture == null:
		return
	var materiau := ShaderMaterial.new()
	materiau.shader = SHADER_MARQUE
	materiau.set_shader_parameter("image", texture)
	for m in c.marques:
		var quad := QuadMesh.new()
		quad.size = Vector2.ONE * float(m["taille"])
		var instance := MeshInstance3D.new()
		instance.mesh = quad
		instance.material_override = materiau
		instance.position = Atelier.p(float(m["x"]), float(m["y"]), float(m["z"]))
		var normale := Atelier.v(float(m["nx"]), float(m["ny"]), 0.0).normalized()
		instance.basis = Basis.looking_at(-normale, Vector3.UP)
		instance.visibility_range_end = PORTEE_INSCRIPTIONS
		instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		modele.add_child(instance)
