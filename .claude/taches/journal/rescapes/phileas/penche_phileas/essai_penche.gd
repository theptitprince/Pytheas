# ETDEL © 2026 — essai du penché borné aux plages (outil d'essai, non publié)
#
#   set PYTHEAS_MODELES_TIERS=D:\CLAUDE_CODE\_SIMU\Pytheas
#   godot --headless --path . --script res://tests/essai_penche.gd
# Pour chaque navire, chaque plage au bordé : fraction admise (PostesVue.fractions_penche, temps de calcul) et distance
# de la caméra aux faces visibles du modèle (toutes, sans tri), debout, penchée au plus fort sans borne (avant) et avec
# (après). Attendu : après ≥ DEGAGEMENT_PENCHE (ou ≥ debout si les yeux droits en sont déjà plus près : fiche), fraction 1
# aux témoins (E-Flexer). Code de sortie 1 sinon.
extends SceneTree

const Protocole := preload("res://reseau/protocole.gd")
const Navire3D := preload("res://navires3d/navire_3d.gd")
const ModeleTiers := preload("res://navires3d/modele_tiers.gd")
const PostesVue := preload("res://socle/postes_vue.gd")
const Rendu := preload("res://socle/rendu.gd")

const NAVIRES: Array[String] = ["conteneurs_cma_cgm_marco_polo", "roulier_coraggio", "transporteur_voitures_k",
		"ferry_pride_of_kent", "petrolier_panamax", "peche_chalutier_20m", "ferry_eflexer"]
const TEMOINS: Array[String] = ["ferry_eflexer"]
const SCRIPT_NAVIRES := "from pytheas.banc_essais.fiches import imprimer_navires_vues; imprimer_navires_vues()"


func _init() -> void:
	_verifier_distance()
	var navires := _descriptions()
	if navires.is_empty():
		quit(2)
		return
	var defauts := 0
	for nom in NAVIRES:
		var d: Protocole.DescriptionNavire = navires[nom][0]
		var modele := ModeleTiers.construire_navire(d, Navire3D.niveau_rendu(Rendu.niveau), navires[nom][1],
				{"interieur": true})
		var p := Navire3D.passerelle_de(d, navires[nom][1])
		var debut := Time.get_ticks_msec()
		var fractions := PostesVue.fractions_penche(p, modele)
		var duree := Time.get_ticks_msec() - debut
		var toutes := PackedVector3Array()
		for piece: Array in PostesVue.pieces_visibles(modele):
			toutes.append_array(piece[1] as Transform3D * (piece[0] as MeshInstance3D).mesh.get_faces())
		print("%s (%s) : %d triangles visibles, fractions en %d ms" % [nom, "reçu" if not modele.tiers.is_empty()
				else "généré", toutes.size() / 3, duree])
		for plage in PostesVue.PLAGES:
			var o := PostesVue.position_poste(p, plage)
			var dp := PostesVue.penche(plage, 90.0 if plage.ends_with("tribord") else -90.0, PostesVue.PENCHE_PLEIN)
			var e := Vector3(o.y, o.z, -o.x)
			var dg := Vector3(dp.y, dp.z, -dp.x)
			var f: float = fractions[plage]
			var debout := PostesVue.distance_faces(e, toutes)
			var avant := PostesVue.distance_faces(e + dg, toutes)
			var apres := PostesVue.distance_faces(e + dg * f, toutes)
			# Yeux droits déjà sous le dégagement (fiche) : le penché ne doit pas en rapprocher.
			var bon := apres >= minf(PostesVue.DEGAGEMENT_PENCHE, debout) - 1e-4 and (f == 1.0 or not TEMOINS.has(nom))
			if not bon:
				defauts += 1
			print("  %-22s debout %.3f m  avant %.3f m  après %.3f m  fraction %.3f%s%s" % [plage, debout, avant, apres,
					f, "" if bon else "  DÉFAUT", "  (yeux droits trop près : fiche)" if debout < PostesVue.DEGAGEMENT_PENCHE
					else ""])
		modele.free()
	print("essai_penche : %d défauts" % defauts)
	quit(1 if defauts > 0 else 0)


## Distance point-triangle (PostesVue.distance_faces) sur des cas connus.
static func _verifier_distance() -> void:
	var t := PackedVector3Array([Vector3(0, 0, 0), Vector3(2, 0, 0), Vector3(0, 0, 2)])
	assert(is_equal_approx(PostesVue.distance_faces(Vector3(0.5, 0.3, 0.5), t), 0.3))       # au-dessus de l'intérieur
	assert(is_equal_approx(PostesVue.distance_faces(Vector3(1, 0, -0.4), t), 0.4))          # au-delà d'une arête
	assert(is_equal_approx(PostesVue.distance_faces(Vector3(3, 0, 0), t), 1.0))             # au-delà d'un sommet
	var effile := PackedVector3Array([Vector3(13.532, 11.29, 25.405), Vector3(13.5305, 11.29, 39.756),
			Vector3(13.5315, 11.29, 28.08)])
	assert(PostesVue.distance_faces(Vector3(0.85, 11.3, -98.23), effile) > 100.0)           # effilé lointain (Coraggio)
	assert(is_equal_approx(PostesVue.distance_faces(Vector3(13.531, 11.69, 30.0), effile), 0.4))   # effilé, au-dessus
	assert(PostesVue.distance_faces(Vector3.ZERO, PackedVector3Array()) == INF)


## {nom: [description, apparence]} des navires à fiche, tels que le serveur les publierait (coherence_navires3d.gd).
func _descriptions() -> Dictionary:
	var racine := OS.get_environment("PYTHEAS_MODELES_TIERS").get_slice(";", 0)
	if racine.is_empty():
		racine = ProjectSettings.globalize_path("res://").path_join("../Pytheas").simplify_path()
	var python := racine.path_join(".venv/Scripts/python.exe")
	if not FileAccess.file_exists(python):
		python = "python"
	OS.set_environment("PYTHONPATH", racine)
	var sortie := []
	var code := OS.execute(python, ["-c", SCRIPT_NAVIRES], sortie, true)
	var texte := "\n".join(sortie)
	var debut := texte.find("NAVIRES_JSON:")
	if code != 0 or debut < 0:
		printerr("essai_penche : descriptions illisibles (%d)\n%s" % [code, texte])
		return {}
	var message: Dictionary = JSON.parse_string(texte.substr(debut + "NAVIRES_JSON:".length()).split("\n")[0])
	var apparences := {}
	for n: Dictionary in message["navires"]:
		apparences[n["nom"]] = n.get("apparence", {})
		n.erase("apparence")
	var lecteur := Protocole.Lecteur.new()
	var lus := Protocole.lire_navires(message, lecteur)
	if not lecteur.valide():
		printerr("essai_penche : " + lecteur.erreur)
		return {}
	var r := {}
	for d in lus.liste:
		r[d.nom] = [d, apparences[d.nom]]
	return r
