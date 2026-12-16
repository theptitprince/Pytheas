# ETDEL © 2026 — outil hors jeu : contrôle des rôles radar et ECDIS du configurateur (instructeur/configurateur/modele_cabine.gd)
#
#   godot --headless --path phileas --script res://outils/verifier_configurateur_roles.gd
#
# Radar et ECDIS ne se choisissent pas : la place prend le type de l'application de l'écran (docs/50_postes.md § 11.11).
# Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Modele := preload("res://instructeur/configurateur/modele_cabine.gd")


func _initialize() -> void:
	var echecs := 0
	var verifs := {
		"défaut radar": Modele.roles_par_defaut({"application": "radar"}) == "radar",
		"défaut ecdis": Modele.roles_par_defaut({"application": "ecdis"}) == "ecdis",
		"défaut vue": Modele.roles_par_defaut({"application": "vue"}) == "vue3d",
		"défaut instruments": Modele.roles_par_defaut({"application": "instruments"}) == "conning",
		"défaut inconnu": Modele.roles_par_defaut({}) == "conning",
		"hors de la liste": not Modele.CHOIX.has("radar") and not Modele.CHOIX.has("ecdis"),
		"libellé radar": Modele.texte_roles("radar") == "Radar",
		"libellé ecdis": Modele.texte_roles("ecdis") == "ECDIS",
		"choix_de radar": Modele.choix_de("radar") == {"choix": "radar", "onglets": []},
		"roles_depuis radar": Modele.roles_depuis("radar", []) == "radar",
		"roles_depuis ecdis": Modele.roles_depuis(Modele.choix_de("ecdis")["choix"], []) == "ecdis",
		"texte écran radar": Modele.texte_ecran({"application": "radar", "ecran": 1, "largeur": 1920, "hauteur": 1080}).begins_with("Radar · écran 2 · 1920×1080"),
		"texte écran ecdis": Modele.texte_ecran({"application": "ecdis"}).begins_with("ECDIS · "),
		"texte écran sans application": Modele.texte_ecran({}).begins_with("Phileas · "),
		"roles_depuis inconnu": Modele.roles_depuis("xyz", []) == "",
	}
	# Dépôt d'un écran sur une place existante, au centre de la place.
	var depot := {
		"radar sur conning": ["conning", {"ident": "e1", "application": "radar"}, "radar"],
		"ecdis sur onglets": ["conduite,gps", {"ident": "e1", "application": "ecdis"}, "ecdis"],
		"instruments sur radar": ["radar", {"ident": "e1", "application": "instruments"}, "conning"],
		"vue sur ecdis": ["ecdis", {"ident": "e1", "application": "vue"}, "vue3d"],
		"radar sur radar": ["radar", {"ident": "e1", "application": "radar"}, "radar"],
		"instruments sur conning": ["vue_conning", {"ident": "e1", "application": "instruments"}, "vue_conning"],
		"vue sur place vide de rôle": ["", {"ident": "e1", "application": "vue"}, ""],
	}
	for nom: String in depot:
		var d := Modele.disposition_vide()
		d["places"].append({"nom": "p", "ident": "", "roles": depot[nom][0], "x": 0.0, "y": 0.7, "orientation": 0.0,
				"largeur": 0.5, "hauteur": 0.3})
		var rang := Modele.attribuer(d, depot[nom][1], Vector2(0.0, 0.7))
		verifs["dépôt " + nom] = rang == 0 and d["places"][0]["roles"] == depot[nom][2] and d["places"][0]["ident"] == "e1"
	# Place radar à plat qui reçoit un écran de vue : debout, face à l'œil, bord bas centré sur l'œil.
	var dv := Modele.disposition_vide()
	dv["places"].append({"nom": "p", "ident": "", "roles": "radar", "x": 0.5, "y": 0.7, "orientation": 1.0,
			"largeur": 0.5, "hauteur": 0.3, "bas": 0.9, "pose": "plat"})
	Modele.attribuer(dv, {"ident": "e1", "application": "vue"}, Vector2(0.5, 0.7))
	var pv: Dictionary = dv["places"][0]
	verifs["vue sur radar à plat"] = (pv["roles"] == "vue3d" and pv["pose"] == "debout"
			and absf(float(pv["orientation"]) - atan2(0.5, 0.7)) < 1e-6 and absf(float(pv["bas"]) - 1.05) < 1e-9)
	# Ouverture d'un écran de vue : 60° au plus de part et d'autre de sa normale.
	var large := {"roles": "vue3d", "x": 0.0, "y": 0.87, "orientation": 0.0, "largeur": 3.0}
	verifs["vue de 120° admise"] = not Modele.trop_ouvert(large, Vector2.ZERO)
	verifs["vue de 124° refusée"] = Modele.trop_ouvert(large.merged({"y": 0.8}, true), Vector2.ZERO)
	verifs["œil approché : refusée"] = Modele.vues_trop_ouvertes({"oeil": {"x": 0.0, "y": 0.1, "hauteur": 1.2},
			"places": [large]}) == 1
	verifs["conning large admis"] = not Modele.trop_ouvert(large.merged({"y": 0.2, "roles": "conning"}, true), Vector2.ZERO)
	for nom: String in verifs:
		if not verifs[nom]:
			echecs += 1
			print("verifier_configurateur_roles : ECHEC ", nom)
	print("verifier_configurateur_roles : %d contrôles ; %s" % [verifs.size(), "conforme" if echecs == 0 else "ECHEC"])
	quit(0 if echecs == 0 else 1)
