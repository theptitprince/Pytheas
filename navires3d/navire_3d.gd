# ETDEL © 2026 — navires 3D réalistes : construction d'un modèle à l'échelle de sa description, livrée, feux, LOD
#
# Interface (à brancher dans la vue 3D) :
#   var modele := Navire3D.construire(description, Navire3D.niveau_rendu(Rendu.niveau), description.apparence,
#           {"interieur": joue})
#   Navire3D.regler_feux(modele, etat.feux)                         # à chaque état reçu (10 Hz)
#   Navire3D.animer(modele, camera.global_position, soleil_hauteur, visibilite)   # à chaque image
#   Navire3D.signal_sonore(modele, actif)                           # début et fin d'un son du sifflet
#   Navire3D.regler_marques(modele, etat.marques)                   # marques de jour publiées (0.15.1), à chaque état
#   Navire3D.repeindre(modele, description)                         # 0.26.0 : livrée changée (navires[].livree)
# (`maj(modele, etat, oeil, soleil_hauteur, visibilite)` fait regler_feux, regler_marques et animer d'un coup.)
# Le modèle rendu est un Node3D (modele_navire_3d.gd) dont l'origine est O (milieu de Lpp, plan diamétral,
# flottaison), l'avant vers −Z local, le tribord vers +X, le haut vers +Y : il se pose par Repere.transform_godot comme
# les modèles de passerelle_3d.gd. Aucune physique (règle 2) : formes et livrées sont de l'affichage.
#
# Méthode (docs/recherches/j8_navires_3d.md) : génération procédurale, sans modèle tiers ; coque paramétrique
# (coque.gd), superstructures, apparaux et feux par gabarit (gabarits.gd), couleurs de [apparence] (livree.gd ; ni nom
# ni logo depuis la 0.15.1), marques de jour (modele_navire_3d.gd). Deux niveaux de détail au moins (atelier.gd :
# silhouette toujours, apparaux moyens jusqu'à 4 km, petits apparaux jusqu'à 900 m) ; trois niveaux de rendu (RENDU_*).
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
const SHADER_FEU := preload("res://navires3d/feu_navire.gdshader")

## Niveaux de rendu (à accorder avec la vue 3D) : compatibilité (OpenGL 3.3, PC modeste : moitié des segments, sans
## petits apparaux, sans projecteurs ni ombres des détails), standard, élevé (coque et cylindres plus fins).
const RENDU_COMPATIBILITE := 0
const RENDU_STANDARD := 1
const RENDU_ELEVE := 2
const NOMS_RENDU := {"compatibilite": RENDU_COMPATIBILITE, "standard": RENDU_STANDARD, "eleve": RENDU_ELEVE}

## Proportions des passerelles de référence (navire.toml des navires joués), pour estimer celle d'un navire du même
## gabarit qui n'en déclare pas (maquettes) : longueurs rapportées à Lpp, largeurs à B, hauteurs au tirant d'eau.
const REFERENCES := {
	Gabarits.PETROLIER: {"Lpp": 320.0, "B": 58.0, "d": 20.8, "x": -88.7, "y_aileron": 28.0, "hauteur_oeil": 27.7,
		"L_OA": 333.0, "franc_bord": 9.2, "chateau_arriere": -113.5, "chateau_avant": -87.5, "chateau_hauteur": 19.6},
	Gabarits.FERRY_EFLEXER: {"Lpp": 202.5, "B": 27.8, "d": 6.4, "x": 76.0, "y_aileron": 14.2, "hauteur_oeil": 25.5,
		"L_OA": 214.5, "franc_bord": 14.0, "chateau_arriere": -10.0, "chateau_avant": 80.0, "chateau_hauteur": 12.6},
	Gabarits.FERRY_100M: {"Lpp": 100.0, "B": 18.0, "d": 4.85, "x": 29.0, "y_aileron": 9.0, "hauteur_oeil": 14.7,
		"L_OA": 108.0, "franc_bord": 6.8, "chateau_arriere": -40.0, "chateau_avant": 32.0, "chateau_hauteur": 9.0},
	Gabarits.PECHE: {"Lpp": 15.0, "B": 7.0, "d": 2.6, "x": 4.7, "y_aileron": 1.7, "hauteur_oeil": 5.0,
		"L_OA": 15.95, "franc_bord": 1.2, "chateau_arriere": 0.15, "chateau_avant": 5.9, "chateau_hauteur": 4.9},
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
## - "sans_ailerons" (bool) : ailerons omis ;
## - "livree" (String) : livrée nommée de l'apparence ([apparence.livrees.<nom>], livree.gd) ; défaut : celle de
##   [apparence] ;
## - "registre" (bool) : essais de cohérence géométrique seulement : registre des pièces de l'atelier dans
##   `modele.pieces` (atelier.gd) ;
## - "seulement_passerelle" (bool, 0.18.0) : seules la timonerie et les ailerons sont dessinés (passerelle de Phileas
##   posée sur un modèle tiers, modele_tiers.gd) ; le reste du gabarit est construit sans être dessiné (cotes de la
##   timonerie, coque paramétrique, feux, drisse et projecteurs restent dans le modèle) ; lanternes non dessinées.
static func construire(description: Protocole.DescriptionNavire, niveau_rendu := RENDU_STANDARD,
		apparence := {}, options := {}) -> ModeleNavire3D:
	var gabarit := gabarit_de(description, apparence)
	var p := passerelle_de(description, apparence)
	var livree := _livree(description, apparence, str(options.get("livree", "")))
	var coque := Coque.new(Gabarits.forme(gabarit, description, p))
	var atelier := Atelier.new()
	atelier.finesse = [0.5, 1.0, 1.5][clampi(niveau_rendu, 0, 2)]
	atelier.registre_actif = bool(options.get("registre", false))
	var c := Gabarits.chantier(atelier, coque, p, livree, description)
	var passerelle_seule := bool(options.get("seulement_passerelle", false))
	if passerelle_seule:
		c.atelier_passerelle = Atelier.new()
		c.atelier_passerelle.finesse = atelier.finesse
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
	atelier.debut_piece("coque")
	c.livet = coque.mailler(atelier, colonnes, pas_vertical, livree.pont, abscisses)
	atelier.fin_piece()
	match gabarit:
		Gabarits.PETROLIER:
			Gabarits.petrolier(c)
		Gabarits.FERRY_EFLEXER:
			Gabarits.eflexer(c)
		Gabarits.PECHE:
			Gabarits.peche(c)
		_:
			Gabarits.ferry(c)
	var modele := ModeleNavire3D.new()
	modele.name = "Navire3D_" + description.nom.validate_node_name()
	modele.set_meta("options", options.duplicate())        # repeindre : mêmes formes, autre livrée
	modele.gabarit = gabarit
	modele.description = description
	modele.passerelle = p
	modele.coque = coque
	modele.timonerie = c.timonerie
	modele.niveau_rendu = niveau_rendu
	_poser_lanternes(c, modele, interieur)
	modele.materiaux = _materiaux(livree, description.nom)
	var detail_max := Atelier.DETAIL_MOYEN if niveau_rendu == RENDU_COMPATIBILITE else Atelier.DETAIL_FIN
	var dessin := c.atelier_passerelle if passerelle_seule else atelier
	dessin.construire(modele, modele.materiaux, niveau_rendu != RENDU_COMPATIBILITE, detail_max)
	modele.triangles = dessin.triangles()
	modele.pieces = atelier.pieces
	_poser_feux(c, modele)
	modele.drisse_marques = _drisse_marques(c, p)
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


## 0.26.0 (§ 9.4) : livrée repeinte en place d'après la description nouvelle du même navire (navires[].livree et
## apparence ; message navires qui suit un changement de livrée) : mêmes formes, couleurs des sommets et des matériaux
## refaites ; le nœud, sa pose, ses feux, ses marques et ce que la vue y a ajouté (timonerie intérieure, modèle tiers)
## restent. Les couleurs sont portées par les sommets : les maillages sont refaits par l'atelier (le coût d'une
## construction), puis échangés.
static func repeindre(modele: ModeleNavire3D, description: Protocole.DescriptionNavire) -> void:
	var options: Dictionary = (modele.get_meta("options", {}) as Dictionary).duplicate()
	options["livree"] = description.livree
	var neuf := construire(description, modele.niveau_rendu, description.apparence, options)
	var mailles := {}
	for enfant in neuf.get_children():
		if enfant is MeshInstance3D and (enfant as MeshInstance3D).mesh is ArrayMesh:     # lots de l'atelier
			mailles[enfant.name] = (enfant as MeshInstance3D).mesh
	for enfant in modele.get_children():
		if enfant is MeshInstance3D and mailles.has(enfant.name):
			(enfant as MeshInstance3D).mesh = mailles[enfant.name]
	_peindre(modele.materiaux, _livree(description, description.apparence, description.livree))
	modele.set_meta("options", options)
	modele.description = description
	neuf.free()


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


## Marques de jour publiées (etat.navires[].marques, 0.15.1) : 1 à 4 lettres de haut en bas (B boule, L losange, C
## cylindre, H cône pointe en haut, V cône pointe en bas ; "" : aucune), hissées dans la mâture avant
## (modele_navire_3d.gd). Sans effet si la chaîne n'a pas changé.
static func regler_marques(modele: ModeleNavire3D, marques: String) -> void:
	modele.regler_marques(marques)


## regler_feux, regler_marques (champ `marques` de l'état, "" sans marque) puis animer.
static func maj(modele: ModeleNavire3D, etat: Protocole.EtatNavire, oeil: Vector3, soleil_hauteur: float,
		visibilite := Protocole.VISIBILITE_DEFAUT) -> void:
	if etat != null:
		modele.regler_feux(etat.feux)
		modele.regler_marques(etat.marques)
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
	# 0.18.0 : navire de pêche (modèle « peche_* », type « chalutier », « fileyeur »…).
	var type_navire := description.type_navire.to_lower()
	if modele.begins_with("peche") or type_navire.contains("chalut") or type_navire.contains("fileyeur") \
			or type_navire.contains("pêche"):
		return Gabarits.PECHE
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

## Livrée `nom_livree` du navire ("" : celle de [apparence]) ; limites de la couleur de coque laissées au gabarit
## (−1) prises d'après le franc-bord.
static func _livree(description: Protocole.DescriptionNavire, apparence: Dictionary, nom_livree: String) -> Livree:
	var p := passerelle_de(description, apparence)
	var livree := Livree.depuis(apparence, gabarit_de(description, apparence), nom_livree) as Livree
	if livree.limite_coque_ar < 0.0:
		livree.limite_coque_ar = 0.62 * p.franc_bord
	if livree.limite_coque_av < 0.0:
		livree.limite_coque_av = 0.78 * p.franc_bord
	return livree


static func _materiaux(livree: Livree, nom: String) -> Dictionary:
	var coque := ShaderMaterial.new()
	coque.shader = SHADER_COQUE
	coque.set_shader_parameter("graine", float(hash(nom) % 997))
	var facade := ShaderMaterial.new()
	facade.shader = SHADER_FACADE
	facade.set_shader_parameter("graine", float(hash(nom) % 997))
	var peinture := ShaderMaterial.new()
	peinture.shader = SHADER_PEINTURE
	var metal := ShaderMaterial.new()
	metal.shader = SHADER_PEINTURE
	metal.set_shader_parameter("rugosite", 0.35)
	metal.set_shader_parameter("metal", 0.5)
	var materiaux := {"coque": coque, "peinture": peinture, "metal": metal, "facade": facade}
	_peindre(materiaux, livree)
	return materiaux


## Paramètres de la livrée sur les matériaux de la coque et des façades (les autres couleurs sont aux sommets).
static func _peindre(materiaux: Dictionary, livree: Livree) -> void:
	var coque: ShaderMaterial = materiaux["coque"]
	var facade: ShaderMaterial = materiaux["facade"]
	coque.set_shader_parameter("couleur_carene", livree.carene)
	coque.set_shader_parameter("ligne_carene", livree.ligne_carene)
	coque.set_shader_parameter("couleur_coque", livree.coque)
	coque.set_shader_parameter("couleur_haut", livree.haut_coque)
	coque.set_shader_parameter("limite_ar", livree.limite_coque_ar)
	coque.set_shader_parameter("limite_av", livree.limite_coque_av)
	coque.set_shader_parameter("couleur_bande", livree.bande)
	coque.set_shader_parameter("bande_epaisseur", livree.bande_epaisseur)
	coque.set_shader_parameter("liseret", livree.liseret)
	coque.set_shader_parameter("couleur_liseret", livree.liseret_couleur)
	coque.set_shader_parameter("salissure", livree.salissure)
	for m: ShaderMaterial in [coque, facade]:
		m.set_shader_parameter("vagues", livree.vagues)
		m.set_shader_parameter("vagues_x", livree.vagues_x)
		m.set_shader_parameter("vagues_z", livree.vagues_z)
		m.set_shader_parameter("couleur_vague_1", livree.couleur_vague_1)
		m.set_shader_parameter("couleur_vague_2", livree.couleur_vague_2)
		m.set_shader_parameter("couleur_vague_3", livree.couleur_vague_3)
		m.set_shader_parameter("vagues_c", livree.vagues_c)
		m.set_shader_parameter("vagues_epaisseur", livree.vagues_epaisseur)
		m.set_shader_parameter("couleur_vague_c_1", livree.couleur_vague_c_1)
		m.set_shader_parameter("couleur_vague_c_2", livree.couleur_vague_c_2)
		m.set_shader_parameter("couleur_vague_c_3", livree.couleur_vague_c_3)
	facade.set_shader_parameter("couleur_bandeau", livree.bandeau)
	facade.set_shader_parameter("bandeau_bas", livree.bandeau_bas)
	facade.set_shader_parameter("bandeau_haut", livree.bandeau_haut)
	facade.set_shader_parameter("salissure", livree.salissure)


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
		a.etiquette = "support_feu:" + feu.nom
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
		# Lanterne d'une seule pièce (audit 0.15.1, remarque d'ETDEL : « pomme » qui flottait au-dessus du poteau, le
		# globe n'étant dessiné qu'allumé) : socle, corps de verre sombre toujours dessiné (un peu plus fin que le globe
		# allumé, qui le recouvre), chapeau posé sur le corps.
		a.etiquette = "feu:" + feu.nom
		a.debut_piece("feu:" + feu.nom)
		lanterne(a, feu, q)
		a.fin_piece()
		a.etiquette = ""


## Corps d'une lanterne au point q (repère navire) : socle, corps de verre sombre, chapeau ; écran intérieur d'un feu
## de côté (annexe I 10 du RIPAM). Aussi pour les modèles tiers (modele_tiers.gd).
static func lanterne(a: Atelier, feu: Protocole.FeuNavire, q: Vector3, t := 1.0) -> void:
	a.regler(Gabarits.NOIR, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(q.x, q.y, q.z - 0.3 * t), Vector3(0.5, 0.5, 0.12) * t)
	a.boite(Vector3(q.x, q.y, q.z + 0.25 * t), Vector3(0.42, 0.42, 0.1) * t)
	a.regler(Color(0.12, 0.13, 0.12), "metal", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(q.x, q.y, q.z - 0.24 * t), Vector3(q.x, q.y, q.z + 0.2 * t), 0.14 * t, 0.14 * t, 8)
	if feu.nom.begins_with("cote_"):
		# Écran intérieur du feu de côté (annexe I 10 du RIPAM), peint en noir mat, contre la lanterne.
		a.regler(Gabarits.NOIR, "peinture", Atelier.DETAIL_MOYEN)
		var dedans := -signf(feu.y)
		a.boite(Vector3(q.x - 0.2 * t, q.y + dedans * 0.28 * t, q.z), Vector3(1.0, 0.06, 0.7) * t)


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
		verre.emission_energy_multiplier = 0.8     # au-delà, le rendu (ACES) blanchit la lentille : vue de près, le vert doit rester vert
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

## 0.26.0 (ETDEL, 101 : bien visibles) : m, diamètre d'une boule : 0,6 m à 20 m (minimum de l'annexe I § 6), à l'échelle de la longueur au-dessous ;
## 1 m à 100 m et plus (ESTIME : grands navires, boules de 0,8 à 1 m), entre les deux selon la longueur.
static func diametre_marque(L_OA: float) -> float:
	return 0.6 * minf(L_OA / 20.0, 1.0) + 0.4 * clampf((L_OA - 20.0) / 80.0, 0.0, 1.0)


## Drisse des marques de jour (RIPAM, annexe I § 6) : mât le plus en avant du modèle (mâture avant), au bout tribord de
## sa vergue (le mât ne les cache pas vues de l'avant ni de l'arrière ; l'avant du mât porte les bras des feux de mât
## et de manœuvre), sinon 1 m en arrière d'un mât sans vergue ; première marque 0,4 m sous la vergue (ESTIME). Boule de
## 0,6 m et 1,5 m entre deux marques pour un navire de 20 m et plus (annexe I § 6 a et b, minimums réglementaires) ;
## à l'échelle de la longueur au-dessous (§ 6 a iv : maquettes). {} : navire sans mât.
static func _drisse_marques(c: Gabarits.Chantier, p: Protocole.Passerelle) -> Dictionary:
	if c.mats.is_empty():
		return {}
	var avant: Dictionary = c.mats[0]
	for m: Dictionary in c.mats:
		if float(m["x"]) > float(avant["x"]):
			avant = m
	var echelle := minf(p.L_OA / 20.0, 1.0)
	var vergue := float(avant.get("vergue", 0.0))
	var z_vergue := float(avant.get("z_vergue", float(avant["haut"]) - 0.5 * echelle))
	var x := float(avant["x"])
	var y := float(avant["y"])
	if vergue > 0.6 * echelle:
		y += vergue - 0.3 * echelle
	else:
		x -= 1.0 * echelle
	return {"x": x, "y": y, "haut": z_vergue - 0.4 * echelle, "z_vergue": z_vergue, "diametre": diametre_marque(p.L_OA),
			"ecart": 1.5 * echelle, "x_mat": float(avant["x"]), "y_mat": float(avant["y"])}
