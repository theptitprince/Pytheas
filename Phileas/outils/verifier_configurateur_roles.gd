# ETDEL © 2026 — outil hors jeu : contrôle des rôles radar et ECDIS du configurateur (instructeur/configurateur/modele_cabine.gd)
#
#   godot --headless --path phileas --script res://outils/verifier_configurateur_roles.gd
#
# Radar et ECDIS ne se choisissent pas : la place prend le type de l'application de l'écran (docs/50_postes.md § 11.11).
# Essai du 17/12/2026 : rôles grisés selon l'application de l'écran, place à relancer (a_relancer du message cabines)
# dans les avertissements, alerte de la fenêtre (poste.gd motif_relance) ; le rôle d'une place n'en change pas.
# Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Modele := preload("res://instructeur/configurateur/modele_cabine.gd")
const Poste := preload("res://poste/poste.gd")
const Configurateur := preload("res://instructeur/configurateur/configurateur.gd")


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
	# Rôles grisés : ceux que l'application de l'écran présent ne montre pas ; application vide : rien de grisé.
	verifs["instruments : vue3d grisé"] = not Modele.choix_admis("vue3d", "instruments")
	verifs["instruments : vue_conning grisé"] = not Modele.choix_admis("vue_conning", "instruments")
	verifs["instruments : conning admis"] = Modele.choix_admis("conning", "instruments")
	verifs["instruments : onglets admis"] = Modele.choix_admis("onglets", "instruments")
	verifs["instruments : onglet vue admis"] = Modele.choix_admis("vue", "instruments")
	verifs["vue : vue_conning admis"] = Modele.choix_admis("vue_conning", "vue")
	verifs["vue : conning et onglets grisés"] = (not Modele.choix_admis("conning", "vue")
			and not Modele.choix_admis("onglets", "vue") and not Modele.choix_admis("gyro", "vue"))
	verifs["sans application : rien de grisé"] = Modele.CHOIX.all(func(c: String) -> bool: return Modele.choix_admis(c, ""))
	# Place à relancer : avertissement nommant les deux applications, grave sans autre écran de conduite.
	var relance := {"place": "conning complet", "application": "instruments", "attendue": "vue"}
	var etat := {"cabines": [{"cabine": "Cabine 1", "absents": [], "a_relancer": [relance], "conduite": false},
			{"cabine": "Cabine 2", "absents": [], "a_relancer": [relance], "conduite": true}]}
	var avert := Modele.avertissements(etat)
	verifs["avertissement à relancer"] = avert.size() == 2 and avert[0]["texte"] == ("Cabine 1 : conning complet : " +
			"Phileas Instruments lancé, Phileas Vue attendu ; aucun écran de conduite présent") and avert[0]["grave"]
	verifs["à relancer, conduite ailleurs : pas grave"] = avert.size() == 2 and not avert[1]["grave"]
	verifs["a_relancer trouvé"] = Modele.a_relancer(etat, "Cabine 1", "conning complet") == relance
	verifs["a_relancer absent"] = Modele.a_relancer(etat, "Cabine 1", "vue droite").is_empty()
	# Alerte de la fenêtre : Instruments sur une place vue_conning.
	var motif := Poste.motif_relance("vue_conning", "instruments", "conning complet")
	verifs["alerte de la fenêtre"] = (motif.get("attendue") == "vue"
			and str(motif.get("texte", "")).begins_with("Phileas Instruments lancé ici — la place « conning complet » (")
			and str(motif.get("texte", "")).ends_with(") attend Phileas Vue : fermer et lancer Phileas Vue sur cet écran")
			and motif.get("journal") == "Phileas Instruments lancé, Phileas Vue attendu")
	verifs["pas d'alerte : rôle montré"] = Poste.motif_relance("vue_conning", "vue", "p").is_empty()
	verifs["pas d'alerte : projet complet"] = Poste.motif_relance("vue_conning", "", "p").is_empty()
	verifs["pas d'alerte : sans rôle"] = Poste.motif_relance("", "instruments", "p").is_empty()
	verifs["alerte radar"] = Poste.motif_relance("radar", "instruments", "p").get("attendue") == "radar"
	var affiche: Variant = _configurateur_affiche(relance)
	verifs["configurateur réel joué"] = affiche is Dictionary and (affiche as Dictionary).size() == 8
	if affiche is Dictionary:
		verifs.merge(affiche)
	for nom: String in verifs:
		if not verifs[nom]:
			echecs += 1
			print("verifier_configurateur_roles : ECHEC ", nom)
	print("verifier_configurateur_roles : %d contrôles ; %s" % [verifs.size(), "conforme" if echecs == 0 else "ECHEC"])
	quit(0 if echecs == 0 else 1)


## Configurateur réel : Phileas Instruments présent sur une place vue_conning ; ligne de l'écran signalée, rôles que
## Instruments ne montre pas grisés, rôle de la place gardé.
func _configurateur_affiche(relance: Dictionary) -> Dictionary:
	var conf := Configurateur.new()
	conf._ready()                              # hors de l'arbre : _initialize rend la main avant la première image
	var d := Modele.disposition_vide()
	d["places"].append({"nom": "conning complet", "ident": "e1", "roles": "vue_conning", "x": 0.0, "y": 0.7,
			"orientation": 0.0, "largeur": 0.5, "hauteur": 0.3})
	conf.recevoir_cabines({"ecrans": [{"ident": "e1", "numero": 2.0, "poste": "PC", "application": "instruments",
			"present": true, "cabine": "Cabine 1", "place": "conning complet", "mode": "simulation"}],
			"cabines": [{"cabine": "Cabine 1", "disposition": d, "absents": [], "a_relancer": [relance],
			"conduite": false}]})
	conf.choisir_place(0)
	var lignes := conf._liste_ecrans.find_children("Ecran_2", "Button", true, false)
	var ligne: Button = lignes[0] if not lignes.is_empty() else null
	var r := {
		"ligne à relancer": ligne != null and " · à relancer" in ligne.text
				and ligne.tooltip_text.ends_with("Phileas Instruments lancé, Phileas Vue attendu"),
		"vue 3D et vue_conning grisés": conf._choix_role.is_item_disabled(0) and conf._choix_role.is_item_disabled(1),
		"onglets et conning ouverts": not conf._choix_role.is_item_disabled(2) and not conf._choix_role.is_item_disabled(3),
		"rôle réglé gardé": conf._choix_role.selected == 1 and conf.place_choisie()["roles"] == "vue_conning",
		"écran de la place : deux noms": "Phileas Instruments lancé, Phileas Vue attendu" in conf._ecran_place.text,
		"avertissement grave": conf._avertissement.visible and "conning complet : Phileas Instruments lancé" in conf._avertissement.text,
	}
	# Rôle de la place changé au serveur (plus rien à relancer) : la ligne n'est plus signalée.
	var etat: Dictionary = conf.etat.duplicate(true)
	etat["cabines"][0]["a_relancer"] = []
	conf.recevoir_cabines(etat)
	lignes = conf._liste_ecrans.find_children("Ecran_2", "Button", true, false)
	r["plus à relancer : ligne rafraîchie"] = (lignes.size() == 1 and not " · à relancer" in (lignes[0] as Button).text
			and not "attendu" in (lignes[0] as Button).tooltip_text)
	# Écran absent : rien de grisé.
	etat["ecrans"][0]["present"] = false
	conf.recevoir_cabines(etat)
	r["écran absent : rien de grisé"] = range(Modele.CHOIX.size()).all(func(i: int) -> bool:
		return not conf._choix_role.is_item_disabled(i))
	conf.free()
	return r
