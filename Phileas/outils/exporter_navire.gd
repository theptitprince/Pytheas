# ETDEL © 2026 — outil hors jeu : export d'un navire généré en glTF (.glb), paquet .pck d'un modèle tiers importé
#
# Depuis le dépôt Pytheas :
#   godot --headless --path ..\Phileas --script res://outils/exporter_navire.gd -- --fiche <fiche.json> --sortie <x.glb>
#           [--niveau compatibilite|standard|eleve] [--livree <nom>]
#   godot --headless --path ..\Phileas --script res://outils/exporter_navire.gd -- --empaqueter <navires\<modele>>
#           [--sortie <modele.pck>]
#
# Export : la fiche du navire (python -m pytheas.outils.importer_modele --fiche <modele>) donne sa description
# (dimensions, passerelle, feux, apparence) ; le navire est construit par Navire3D comme dans la vue, puis écrit par
# GLTFDocument (append_from_scene, write_to_filesystem). Nos shaders ne passent pas en glTF : chaque lot reçoit un
# StandardMaterial3D à couleurs des sommets ; la livrée du bordé (coque.gdshader : carène, coque, filets, haut de
# coque selon la hauteur) est cuite dans les couleurs des sommets ; couleurs passées de sRGB en linéaire (convention
# de glTF 2.0) ; points lumineux des feux et lentilles omis (Phileas les dessine), projecteurs gardés (lumières).
# Sert d'essai à la chaîne d'import (le modèle exporté se réimporte comme un modèle reçu, d'après la recette [modele_3d]
# d'un navire : python -m pytheas.outils.importer_modele <navire> <x.glb> --sortie <dossier>).
#
# Empaquetage : modele_importe.glb et manifeste.json du dossier d'un navire (navires/<modele>/ du dépôt Pytheas) rangés dans un
# paquet Godot (PCKPacker) sous res://modeles_tiers/<modele>/ ; Phileas Vue monte `modele.pck` s'il le trouve dans le dossier
# du navire (modele_tiers.gd) : les fichiers du modèle ne restent pas en vrac (licences « royalty free » et 3D
# Warehouse, docs/recherches/ressources_libres.md § 0).
extends SceneTree

const Protocole := preload("res://reseau/protocole.gd")
const Navire3D := preload("res://navires3d/navire_3d.gd")
const ModeleTiers := preload("res://navires3d/modele_tiers.gd")
const SHADER_COQUE := preload("res://navires3d/coque.gdshader")


func _init() -> void:
	var args := _arguments(OS.get_cmdline_user_args())
	var code := 2
	if args.has("empaqueter"):
		code = empaqueter(args["empaqueter"], args.get("sortie", ""))
	elif args.has("fiche") and args.has("sortie"):
		code = exporter(args["fiche"], args["sortie"], args.get("niveau", "standard"), args.get("livree", ""))
	else:
		printerr("exporter_navire : --fiche <fiche.json> --sortie <x.glb> [--niveau …] [--livree …], ou "
				+ "--empaqueter <dossier> [--sortie <modele.pck>]")
	quit(code)


static func _arguments(liste: PackedStringArray) -> Dictionary:
	var r := {}
	var i := 0
	while i < liste.size():
		if liste[i].begins_with("--") and i + 1 < liste.size():
			r[liste[i].substr(2)] = liste[i + 1]
			i += 2
		else:
			i += 1
	return r


## Description d'un navire depuis sa fiche (dictionnaire de importer_modele --fiche).
static func description_de(fiche: Dictionary) -> Protocole.DescriptionNavire:
	var d := Protocole.DescriptionNavire.new()
	d.nom = str(fiche.get("modele", "navire"))
	d.modele = d.nom
	d.titre = str(fiche.get("titre", d.nom))
	d.type_navire = str(fiche.get("type", ""))
	d.Lpp = float(fiche["Lpp"])
	d.B = float(fiche["B"])
	d.d = float(fiche["d"])
	var q: Variant = fiche.get("passerelle")
	if typeof(q) == TYPE_DICTIONARY:
		var p := Protocole.Passerelle.new()
		for cle: String in ["x", "y_aileron", "hauteur_oeil", "L_OA", "franc_bord", "chateau_arriere", "chateau_avant",
				"chateau_hauteur"]:
			p.set(cle, float(q[cle]))
		for plage: String in ["plage_avant", "plage_arriere"]:
			var v: Variant = q.get(plage)
			if typeof(v) == TYPE_DICTIONARY:
				p.set(plage + "_x", float(v["x"]))
				p.set(plage + "_hauteur", float(v["hauteur_oeil"]))
				var b: Variant = v.get("borde")
				if typeof(b) == TYPE_DICTIONARY:
					p.set(plage + "_borde_x", float(b["x"]))
					p.set(plage + "_borde_y", float(b["y"]))
		d.passerelle = p
	for f: Dictionary in fiche.get("feux", []):
		var feu := Protocole.FeuNavire.new()
		for cle: String in ["nom", "libelle", "couleur"]:
			feu.set(cle, str(f.get(cle, "")))
		for cle: String in ["x", "y", "z", "debut", "fin", "portee"]:
			feu.set(cle, float(f.get(cle, 0.0)))
		d.feux.append(feu)
	d.apparence = fiche.get("apparence", {})
	return d


## Navire généré prêt pour le glTF : nœud racine « Navire » (repère des modèles de Phileas), un MeshInstance3D par lot
## à StandardMaterial3D, couleurs des sommets linéaires, livrée du bordé cuite ; projecteurs gardés.
static func scene_export(description: Protocole.DescriptionNavire, niveau: int, livree := "") -> Node3D:
	var opts := {}
	if not livree.is_empty():
		opts["livree"] = livree
	var modele := Navire3D.construire(description, niveau, description.apparence, opts)
	var racine := Node3D.new()
	racine.name = "Navire_" + description.modele
	for enfant in modele.get_children():
		if enfant is OmniLight3D:
			var lumiere := (enfant as OmniLight3D).duplicate() as OmniLight3D
			racine.add_child(lumiere)
			continue
		var instance := enfant as MeshInstance3D
		if instance == null or not (instance.mesh is ArrayMesh) or instance.mesh is QuadMesh:
			continue
		var source := instance.material_override as ShaderMaterial
		var tableaux := instance.mesh.surface_get_arrays(0)
		var sommets: PackedVector3Array = tableaux[Mesh.ARRAY_VERTEX]
		var couleurs: PackedColorArray = tableaux[Mesh.ARRAY_COLOR]
		if couleurs.size() != sommets.size():
			couleurs.resize(sommets.size())
			couleurs.fill(Color.WHITE)
		var borde := source != null and source.shader == SHADER_COQUE
		for i in sommets.size():
			var c := _couleur_borde(source, sommets[i]) if borde else couleurs[i]
			couleurs[i] = Color(c.r, c.g, c.b, 1.0).srgb_to_linear()
		var sortie := []
		sortie.resize(Mesh.ARRAY_MAX)
		sortie[Mesh.ARRAY_VERTEX] = sommets
		sortie[Mesh.ARRAY_NORMAL] = tableaux[Mesh.ARRAY_NORMAL]
		sortie[Mesh.ARRAY_COLOR] = couleurs
		var maillage := ArrayMesh.new()
		maillage.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, sortie)
		var materiau := StandardMaterial3D.new()
		materiau.resource_name = str(instance.name)
		materiau.vertex_color_use_as_albedo = true
		materiau.roughness = 0.35 if str(instance.name).begins_with("Metal") else 0.7
		materiau.metallic = 0.5 if str(instance.name).begins_with("Metal") else 0.05
		maillage.surface_set_material(0, materiau)
		var copie := MeshInstance3D.new()
		copie.name = instance.name
		copie.mesh = maillage
		racine.add_child(copie)
	modele.free()
	return racine


## Couleur (sRGB) du bordé au sommet v (repère local du modèle), d'après les paramètres de coque.gdshader : carène sous
## la ligne de carène, liseré, coque jusqu'à la limite (montant vers l'avant), bande, haut de coque.
static func _couleur_borde(m: ShaderMaterial, v: Vector3) -> Color:
	var x := -v.z
	var z := v.y
	var x_debut := float(m.get_shader_parameter("x_debut") if m.get_shader_parameter("x_debut") != null else 0.0)
	var x_fin := float(m.get_shader_parameter("x_fin") if m.get_shader_parameter("x_fin") != null else 100.0)
	var t := smoothstep(x_debut, x_fin, x)
	var limite := lerpf(float(m.get_shader_parameter("limite_ar")), float(m.get_shader_parameter("limite_av")), t * t)
	var ligne := float(m.get_shader_parameter("ligne_carene"))
	var c: Color = m.get_shader_parameter("couleur_coque") if z < limite else m.get_shader_parameter("couleur_haut")
	var epaisseur := float(m.get_shader_parameter("bande_epaisseur"))
	if epaisseur > 0.0 and z >= limite + 0.3 and z < limite + 0.3 + epaisseur:
		c = m.get_shader_parameter("couleur_bande")
	var liseret := float(m.get_shader_parameter("liseret"))
	if liseret > 0.0 and z >= ligne and z < ligne + liseret:
		c = m.get_shader_parameter("couleur_liseret")
	if z < ligne:
		c = m.get_shader_parameter("couleur_carene")
	return c


## Exporte le navire de la fiche en .glb ; 0 si réussi.
static func exporter(chemin_fiche: String, sortie: String, nom_niveau := "standard", livree := "") -> int:
	var fiche: Variant = JSON.parse_string(FileAccess.get_file_as_string(chemin_fiche))
	if typeof(fiche) != TYPE_DICTIONARY:
		printerr("exporter_navire : fiche illisible : %s" % chemin_fiche)
		return 1
	var debut := Time.get_ticks_msec()
	var racine := scene_export(description_de(fiche), Navire3D.niveau_rendu(nom_niveau), livree)
	var erreur := ecrire_glb(racine, sortie)
	var triangles := 0
	for enfant in racine.get_children():
		if enfant is MeshInstance3D:
			triangles += (enfant as MeshInstance3D).mesh.surface_get_array_len(0) / 3
	racine.free()
	if erreur != OK:
		printerr("exporter_navire : écriture de %s impossible (erreur %d)" % [sortie, erreur])
		return 1
	print("exporter_navire : %s (%s, niveau %s, %d triangles, %d ms)" % [sortie, fiche.get("modele", "?"), nom_niveau,
			triangles, Time.get_ticks_msec() - debut])
	return 0


static func ecrire_glb(racine: Node3D, sortie: String) -> int:
	var doc := GLTFDocument.new()
	var etat := GLTFState.new()
	var erreur := doc.append_from_scene(racine, etat)
	if erreur != OK:
		return erreur
	return doc.write_to_filesystem(etat, sortie)


## Paquet .pck du modèle importé du dossier d'un navire (navires/<modele>/) ; 0 si réussi.
static func empaqueter(dossier: String, sortie := "") -> int:
	dossier = dossier.trim_suffix("/").trim_suffix("\\")
	var modele := dossier.replace("\\", "/").get_file()
	if sortie.is_empty():
		sortie = dossier.path_join(ModeleTiers.FICHIER_PAQUET)
	var paquet := PCKPacker.new()
	if paquet.pck_start(sortie) != OK:
		printerr("exporter_navire : %s impossible à écrire" % sortie)
		return 1
	for nom: String in [ModeleTiers.FICHIER_GLB, ModeleTiers.FICHIER_MANIFESTE]:
		var source := dossier.path_join(nom)
		if not FileAccess.file_exists(source):
			printerr("exporter_navire : %s absent" % source)
			return 1
		paquet.add_file("res://%s/%s/%s" % [ModeleTiers.DOSSIER, modele, nom], source)
	if paquet.flush() != OK:
		return 1
	print("exporter_navire : %s (res://%s/%s/)" % [sortie, ModeleTiers.DOSSIER, modele])
	return 0
