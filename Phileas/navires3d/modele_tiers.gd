# ETDEL © 2026 — modèles 3D tiers dans Phileas Vue : recherche, chargement à l'exécution, LOD, feux, passerelle de Phileas
#
# Un navire se construit par `ModeleTiers.construire_navire(description, niveau, apparence, options)` (mêmes
# arguments que Navire3D.construire) : le modèle tiers de son modèle physique (`description.modele`) s'il est installé
# et que le réglage de la cabine le permet (Rendu.modeles_tiers_permis(), défaut : oui), sinon notre modèle généré
# (secours, Navire3D.construire). La livrée nommée publiée (`description.livree`, lue par `get` : propriété ajoutée
# au protocole en 0.18.0) est passée à Navire3D en option « livree ».
#
# Installation (jamais versionnée) : `modele_importe.glb` (nœuds LOD0, LOD1…, Points) et `manifeste.json` (LOD, points des
# feux et des marques, passerelle) dans le dossier du navire, `navires/<modele>/` du dépôt Pytheas, écrits par `python -m
# pytheas.outils.importer_modele --fiches`, ou les deux dans un paquet `modele.pck` (outils/exporter_navire.gd --empaqueter),
# monté par ProjectSettings.load_resource_pack sous res://modeles_tiers/<modele>/. Cherchés dans `navires/<modele>/`, puis
# `modeles_tiers/<modele>/`, de chaque racine, dans l'ordre : celles de la variable d'environnement PYTHEAS_MODELES_TIERS
# (séparées par « ; ») ; Phileas exporté : dossier de l'exécutable, son parent, `..\Pytheas`, deux niveaux au-dessus ; projet
# lancé par godot --path : dépôt Pytheas à côté du dépôt Phileas. Les consoles de la timonerie (poste/vue3d/timonerie.gd) se
# cherchent dans les mêmes dossiers (`modeles_tiers/passerelles/<nom>/`). Chaque cabine lit ses propres fichiers : sur un
# réseau de plusieurs PC, ils sont à installer sur chaque PC qui affiche la vue.
#
# Le modèle rendu reste un ModeleNavire3D (même interface : regler_feux, animer, regler_marques, timonerie…) :
# Navire3D.construire avec « seulement_passerelle » (seules notre timonerie et nos ailerons sont dessinés, aux cotes de
# navire.toml, à la place de la passerelle du modèle tiers que la chaîne d'import a retirée ; intérieur compris pour
# le navire joué), puis le modèle tiers en enfant (« ModeleTiers ») : niveaux de détail par portées de vue, matériaux
# passés sur nos shaders (courbure de la Terre), feux dessinés aux points repérés (position publiée par le serveur,
# remontée comme la chaîne l'a trouvée), lanternes et poteaux, drisse des marques de jour. Aucune physique (règle 2).
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Navire3D := preload("res://navires3d/navire_3d.gd")
const ModeleNavire3D := preload("res://navires3d/modele_navire_3d.gd")
const Rendu := preload("res://socle/rendu.gd")
const Atelier := preload("res://navires3d/atelier.gd")
const Gabarits := preload("res://navires3d/gabarits.gd")
const SHADER_OPAQUE := preload("res://navires3d/modele_tiers.gdshader")
const SHADER_DOUBLE := preload("res://navires3d/modele_tiers_double.gdshader")

const DOSSIER := "modeles_tiers"
const DOSSIER_NAVIRES := "navires"
const FICHIER_GLB := "modele_importe.glb"
const FICHIER_MANIFESTE := "manifeste.json"
const FICHIER_PAQUET := "modele.pck"
const NOEUD_PASSERELLE := "PasserelleModele"     # 0.26.0 : passerelle du modèle, à part dans le LOD0 (importer_modele.py)
const VARIABLE := "PYTHEAS_MODELES_TIERS"
const FORMAT_MANIFESTE := 1
## Écart relatif des dimensions de navire.toml depuis l'import au-delà duquel le modèle est remis à l'échelle.
const ECART_DIMENSIONS := 0.002
## Marge des portées de vue des niveaux de détail (hystérésis, fraction de la distance de passage).
const MARGE_LOD := 0.05

## Modèles chargés (chemin du .glb → {modele (Node3D, gabarit à dupliquer), manifeste, date}).
static var _cache := {}
static var _paquets := {}
static var _mipmaps := {}               # identifiant de la texture du glTF → texture à mipmaps
## 0.26.0 (ETDEL, 180) : matériaux des fenêtres des modèles reçus, éclairés la nuit (nom du matériau ; ESTIME, couleur et éclat).
static var _fenetres: Array[ShaderMaterial] = []
static var _nuit_fenetres := 0.0        # dernière nuit reçue : un modèle chargé la nuit naît éclairé (regler_nuit n'est rappelé que si elle change)
const MOTS_FENETRE: Array[String] = ["window", "glass", "vitr", "fenetre", "sabord", "hublot"]
const LUEUR_FENETRE := Vector3(1.0, 0.82, 0.55)


## Navire de la vue : modèle tiers s'il est installé et permis, sinon notre modèle généré.
static func construire_navire(description: Protocole.DescriptionNavire, niveau_rendu := Navire3D.RENDU_STANDARD,
		apparence := {}, options := {}) -> ModeleNavire3D:
	var opts := options.duplicate()
	var livree: Variant = description.get("livree") if description != null else null
	if livree != null and not str(livree).is_empty() and not opts.has("livree"):
		opts["livree"] = str(livree)
	if Rendu.modeles_tiers_permis():
		var trouve := trouver(description.modele)
		if not trouve.is_empty():
			var modele := construire(description, trouve, niveau_rendu, apparence, opts)
			if modele != null:
				return modele
	return Navire3D.construire(description, niveau_rendu, apparence, opts)


## Racines possibles du dépôt Pytheas pour un projet lancé par godot --path, dans l'ordre : la copie Pytheas voisine d'un
## chantier `<nom>_phileas` (`../<nom>`), le dépôt voisin (`../Pytheas`), le dépôt de `_SIMU` depuis `chantiers/` (`../../Pytheas`).
static func racines_pytheas() -> PackedStringArray:
	var projet := ProjectSettings.globalize_path("res://").simplify_path().trim_suffix("/")
	var liste := PackedStringArray()
	if projet.get_file().ends_with("_phileas"):
		liste.append(projet.path_join("../" + projet.get_file().trim_suffix("_phileas")).simplify_path())
	liste.append(projet.path_join("../Pytheas").simplify_path())
	liste.append(projet.path_join("../../Pytheas").simplify_path())
	return liste


## Dossiers où chercher les modèles reçus et les consoles, dans l'ordre : `navires` puis `modeles_tiers` de chaque racine (voir l'en-tête).
static func dossiers() -> PackedStringArray:
	var racines := PackedStringArray()
	for d in OS.get_environment(VARIABLE).split(";", false):
		racines.append(d.strip_edges())
	if OS.has_feature("template"):
		var exe := OS.get_executable_path().get_base_dir()
		for d: String in [exe, exe.path_join(".."), exe.path_join("../Pytheas"), exe.path_join("../..")]:
			racines.append(d)
	else:
		racines.append_array(racines_pytheas())
	var liste := PackedStringArray()
	for racine in racines:
		liste.append(racine.path_join(DOSSIER_NAVIRES).simplify_path())
		liste.append(racine.path_join(DOSSIER).simplify_path())
	return liste


## Modèle tiers installé pour le modèle physique `modele` : {dossier, glb, manifeste (Dictionary)} ; {} s'il n'y en a
## pas (ou s'il est invalide : message dans la console).
static func trouver(modele: String) -> Dictionary:
	if modele.is_empty():
		return {}
	for d in dossiers():
		var dossier := d.path_join(modele)
		var paquet := dossier.path_join(FICHIER_PAQUET)
		if FileAccess.file_exists(paquet):
			if not _paquets.has(paquet):
				_paquets[paquet] = ProjectSettings.load_resource_pack(paquet)
			if _paquets[paquet]:
				dossier = "res://".path_join(DOSSIER).path_join(modele)
		var chemin_manifeste := dossier.path_join(FICHIER_MANIFESTE)
		if not FileAccess.file_exists(chemin_manifeste):
			continue
		var manifeste: Variant = JSON.parse_string(FileAccess.get_file_as_string(chemin_manifeste))
		if typeof(manifeste) != TYPE_DICTIONARY or int(manifeste.get("format", 0)) != FORMAT_MANIFESTE \
				or str(manifeste.get("modele", "")) != modele:
			print("PHILEAS modèle tiers %s : manifeste illisible ou d'un autre format (%s), modèle généré" % [modele,
					chemin_manifeste])
			continue
		var glb := dossier.path_join(str(manifeste.get("fichier", FICHIER_GLB)))
		if not FileAccess.file_exists(glb):
			print("PHILEAS modèle tiers %s : %s absent, modèle généré" % [modele, glb])
			continue
		return {"dossier": dossier, "glb": glb, "manifeste": manifeste}
	return {}


## Modèle d'un navire sur un modèle tiers trouvé (trouver) ; null si le .glb est illisible.
static func construire(description: Protocole.DescriptionNavire, trouve: Dictionary,
		niveau_rendu := Navire3D.RENDU_STANDARD, apparence := {}, options := {}) -> ModeleNavire3D:
	var gabarit := _charger(str(trouve["glb"]))
	if gabarit == null:
		return null
	var manifeste: Dictionary = trouve["manifeste"]
	var passerelle: Dictionary = manifeste.get("passerelle", {})
	var remplacee := bool(passerelle.get("remplacee", false))
	var separee := bool(passerelle.get("separee", false))      # 0.26.0 : à part dans le LOD0, retirée ci-dessous sur le navire conduit
	var interieur := bool(options.get("interieur", false))
	var opts := options.duplicate()
	opts["seulement_passerelle"] = true
	if not remplacee and not interieur:
		# Passerelle du modèle gardée (PNJ seulement) : rien de la nôtre.
		opts["sans_timonerie"] = true
		opts["sans_ailerons"] = true
	elif not remplacee and not separee:
		print("PHILEAS modèle tiers %s : passerelle du modèle gardée à l'import, celle de Phileas posée quand même "
				% description.modele + "(navire joué)")
	var modele := Navire3D.construire(description, niveau_rendu, apparence, opts)
	var noeud := gabarit.duplicate() as Node3D
	noeud.name = "ModeleTiers"
	modele.add_child(noeud)
	if interieur and separee:
		var pont := noeud.find_child(NOEUD_PASSERELLE, true, false)
		if pont != null:
			pont.get_parent().remove_child(pont)
			pont.free()
	# Correction d'échelle si navire.toml a changé depuis l'import.
	var p := Navire3D.passerelle_de(description, apparence)
	var dim: Dictionary = manifeste.get("navire", {})
	var kL := p.L_OA / maxf(float(dim.get("L_OA", p.L_OA)), 1e-6)
	var kB := description.B / maxf(float(dim.get("B", description.B)), 1e-6)
	var echelle := Vector3.ONE
	if absf(kL - 1.0) > ECART_DIMENSIONS or absf(kB - 1.0) > ECART_DIMENSIONS:
		echelle = Vector3(kB, kL, kL)
		noeud.scale = echelle
		noeud.position.y = -description.d + float(dim.get("d", description.d)) * kL
		print("PHILEAS modèle tiers %s : dimensions de navire.toml changées depuis l'import (L_OA %.1f → %.1f m, B %.1f"
				% [description.modele, float(dim.get("L_OA", 0.0)), p.L_OA, float(dim.get("B", 0.0))]
				+ " → %.1f m) : modèle remis à l'échelle ; relancer l'import" % description.B)
	var lod := _regler_lod(noeud, manifeste.get("lod", []))
	_poser_feux(modele, manifeste, interieur, kL, kB, niveau_rendu)
	var marques: Variant = manifeste.get("points", {}).get("marques")
	if typeof(marques) == TYPE_DICTIONARY:
		var e := minf(p.L_OA / 20.0, 1.0)
		modele.drisse_marques = {"x": float(marques["x"]) * kL, "y": float(marques["y"]) * kB,
				"haut": float(marques["haut"]) * kL, "z_vergue": float(marques["z_vergue"]) * kL,
				"diametre": Navire3D.diametre_marque(p.L_OA), "ecart": 1.5 * e, "x_mat": float(marques["x"]) * kL,
				"y_mat": float(marques.get("y_mat", float(marques["y"]) - 1.0)) * kB}
	modele.tiers = {"dossier": trouve["dossier"], "fichier": trouve["glb"], "manifeste": manifeste, "lod": lod,
			"echelle": echelle, "passerelle_remplacee": remplacee}
	modele.triangles += int(lod[0]["triangles"]) if not lod.is_empty() else 0
	return modele


## Fenêtres des modèles reçus selon la nuit (0 à 1).
static func regler_nuit(nuit: float) -> void:
	_nuit_fenetres = nuit
	for m in _fenetres:
		m.set_shader_parameter("lueur_fenetre", LUEUR_FENETRE * 0.6 * nuit)


## Vide le cache (essais, ou modèles réimportés pendant que la vue tourne).
static func oublier() -> void:
	_fenetres.clear()
	_mipmaps.clear()
	for cle: String in _cache:
		var m: Node = _cache[cle]["modele"]
		if is_instance_valid(m):
			m.free()
	_cache.clear()


# --- Chargement -----------------------------------------------------------------------------------------------------

static func _charger(chemin: String) -> Node3D:
	var date := FileAccess.get_modified_time(chemin)
	if _cache.has(chemin) and int(_cache[chemin]["date"]) == date and is_instance_valid(_cache[chemin]["modele"]):
		return _cache[chemin]["modele"]
	var doc := GLTFDocument.new()
	var etat := GLTFState.new()
	var erreur := doc.append_from_file(chemin, etat)
	if erreur != OK:
		print("PHILEAS modèle tiers : %s illisible (erreur %d), modèle généré" % [chemin, erreur])
		return null
	var scene := doc.generate_scene(etat) as Node3D
	if scene == null:
		return null
	var racine := scene.find_child("ModeleTiers", false, false) as Node3D
	if racine == null:
		racine = scene
	else:
		scene.remove_child(racine)
		scene.free()
	var points := racine.find_child("Points", false, false)
	if points != null:
		racine.remove_child(points)
		points.free()
	_convertir_materiaux(racine, {})
	if _cache.has(chemin) and is_instance_valid(_cache[chemin]["modele"]):
		(_cache[chemin]["modele"] as Node).free()
	_cache[chemin] = {"modele": racine, "date": date}
	return racine


## Matériaux du glTF (StandardMaterial3D) passés sur nos shaders (courbure de la Terre ; couleurs des sommets
## linéaires, comme le glTF).
static func _convertir_materiaux(noeud: Node, faits: Dictionary) -> void:
	var instance := noeud as MeshInstance3D
	if instance != null and instance.mesh != null:
		for i in instance.mesh.get_surface_count():
			var source := instance.mesh.surface_get_material(i) as BaseMaterial3D
			var cle := source.get_instance_id() if source != null else 0
			if not faits.has(cle):
				faits[cle] = _materiau(source)
			instance.mesh.surface_set_material(i, faits[cle])
	for enfant in noeud.get_children():
		_convertir_materiaux(enfant, faits)


static func _materiau(source: BaseMaterial3D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER_OPAQUE
	if source == null:
		return m
	m.resource_name = source.resource_name
	var nom := source.resource_name.to_lower()
	if MOTS_FENETRE.any(func(mot: String) -> bool: return nom.contains(mot)):
		m.set_shader_parameter("lueur_fenetre", LUEUR_FENETRE * 0.6 * _nuit_fenetres)
		_fenetres.append(m)
	# 0.26.0 (ETDEL, 05/11/2026) : sabords et fenêtres opaques sur tous les navires ; seule la passerelle de Phileas, sur le navire conduit, reste ouverte.
	if source.cull_mode == BaseMaterial3D.CULL_DISABLED:
		m.shader = SHADER_DOUBLE
	m.set_shader_parameter("couleur", source.albedo_color)
	if source.albedo_texture != null:
		m.set_shader_parameter("texture_couleur", _avec_mipmaps(source.albedo_texture))
	m.set_shader_parameter("rugosite", source.roughness)
	m.set_shader_parameter("metal", source.metallic)
	if source.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
		m.set_shader_parameter("seuil_alpha", source.alpha_scissor_threshold)
	return m


## 0.26.0 : les textures d'un .glb lu à l'exécution arrivent sans mipmaps : de loin, elles fourmillent (rayures des conteneurs). Mipmaps calculés une fois par texture.
static func _avec_mipmaps(texture: Texture2D) -> Texture2D:
	var cle := texture.get_instance_id()
	if _mipmaps.has(cle):
		return _mipmaps[cle]
	var image := texture.get_image()
	var resultat := texture
	if image != null and not image.is_empty() and not image.has_mipmaps():
		if image.is_compressed():
			image.decompress()
		image.generate_mipmaps()
		resultat = ImageTexture.create_from_image(image)
	_mipmaps[cle] = resultat
	return resultat


## Portées de vue des nœuds LODn d'après le manifeste ; rend [{noeud, triangles, debut, fin}].
static func _regler_lod(racine: Node3D, lod: Array) -> Array:
	var resultat := []
	for d: Dictionary in lod:
		var noeud := racine.find_child(str(d.get("noeud", "")), false, false) as Node3D
		if noeud == null:
			continue
		var debut := float(d.get("debut", 0.0))
		var fin := float(d.get("fin", 0.0))
		for instance in _instances(noeud):
			instance.visibility_range_begin = debut
			instance.visibility_range_begin_margin = MARGE_LOD * debut
			instance.visibility_range_end = fin
			instance.visibility_range_end_margin = MARGE_LOD * fin
		resultat.append({"noeud": noeud.name, "triangles": int(d.get("triangles", 0)), "debut": debut, "fin": fin})
	return resultat


static func _instances(noeud: Node) -> Array[MeshInstance3D]:
	var liste: Array[MeshInstance3D] = []
	if noeud is MeshInstance3D:
		liste.append(noeud)
	for enfant in noeud.get_children():
		liste.append_array(_instances(enfant))
	return liste


# --- Feux -----------------------------------------------------------------------------------------------------------

## 0.26.0 : point dans ce que le navire conduit ne montre pas du modèle (`passerelle_du_modele`, importer_modele.py) :
## le mât qui portait la lanterne n'y est plus, elle flotterait devant les vitres (colonne de feux d'un chalutier).
static func _sans_support(q: Vector3, boite: Dictionary, kL: float, kB: float) -> bool:
	if q.x < float(boite["x0"]) * kL or q.x > float(boite["x1"]) * kL or absf(q.y) > float(boite["y"]) * kB or q.z < float(boite["z0"]) * kL:
		return false
	return q.z <= float(boite["z1"]) * kL or q.x >= float(boite.get("x_oeil", boite["x0"])) * kL


## Feux aux points repérés : position publiée (description) remontée de ce que la chaîne a trouvé (feu pris dans une
## superstructure du modèle) ; lanternes, et poteau jusqu'à la surface au-dessous pour un feu qui ne tient à rien du
## modèle ni à un support ajouté par l'import ; feux de côté du navire joué omis (vus de l'aileron, comme navire_3d.gd),
## et lanternes sans support.
static func _poser_feux(modele: ModeleNavire3D, manifeste: Dictionary, interieur: bool, kL: float, kB: float,
		niveau_rendu: int) -> void:
	var points := {}
	for f: Dictionary in manifeste.get("points", {}).get("feux", []):
		points[str(f.get("nom", ""))] = f
	var boite: Variant = manifeste.get("passerelle", {}).get("boite")
	var a := Atelier.new()
	a.finesse = [0.5, 1.0, 1.5][clampi(niveau_rendu, 0, 2)]
	# 0.26.0 (ETDEL, 06/11/2026 : mâts de signaux démesurés) : lanternes à la taille du navire, ESTIME : pleine taille à partir de 50 m, 40 % à 20 m.
	var taille := clampf(float(manifeste.get("navire", {}).get("L_OA", 50.0)) * kL / 50.0, 0.3, 1.0)
	for i in modele.feux.size():
		var feu: Protocole.FeuNavire = modele.feux[i]["feu"]
		var q := Vector3(feu.x, feu.y, feu.z)
		var point: Dictionary = points.get(feu.nom, {})
		var sous := NAN
		var tient := false
		if not point.is_empty():
			q.z += (float(point.get("z", feu.z)) - float(point.get("z_publie", feu.z))) * kL
			# 0.26.0 : feu porté par un mât du modèle reçu (recette `mats`) : abscisse et bord du point repéré, pas ceux de notre gabarit.
			if point.has("x_modele"):
				q.x = float(point["x_modele"]) * kL
				q.y = float(point["y_modele"]) * kB
			if point.get("sous") != null:
				sous = float(point["sous"]) * kL
			tient = bool(point.get("tient", false))
			modele.deplacer_feu(i, q, bool(point.get("releve", false)))
		var cote := feu.nom.begins_with("cote_")
		if cote and interieur:
			continue
		if interieur and typeof(boite) == TYPE_DICTIONARY and _sans_support(q, boite, kL, kB):
			continue
		# Feu porté par le modèle ou par un support ajouté à l'import (points.supports, tous « tient ») : rien à dessiner dessous.
		if not tient and not is_nan(sous) and q.z - sous > 0.6:
			# Poteau à l'échelle comme les mâts ajoutés (§ 8.7, ESTIME) : côté = hauteur / 30, de 0,15 à 0,6 m.
			var r := clampf((q.z - sous) / 30.0, 0.15, 0.6) / 2.0
			a.regler(Gabarits.BLANC, "peinture", Atelier.DETAIL_MOYEN)
			a.cylindre(Vector3(q.x, q.y, sous), Vector3(q.x, q.y, q.z - 0.3 * taille), r, 0.8 * r, 6)
		Navire3D.lanterne(a, feu, q, taille)
	var lanternes := Node3D.new()
	lanternes.name = "Lanternes"
	modele.add_child(lanternes)
	a.construire(lanternes, {"peinture": modele.materiaux.get("peinture"), "metal": modele.materiaux.get("metal")},
			niveau_rendu != Navire3D.RENDU_COMPATIBILITE)
