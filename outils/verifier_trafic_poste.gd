# ETDEL © 2026 — outil hors jeu : essai court de la page « Trafic et routes » du poste instructeur (statut « À quai »,
# nombre tapé sans Entrée, vitesse du navire sans route)
#
#   godot --headless --path phileas --script res://outils/verifier_trafic_poste.gd
#
# Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const PanneauPnj := preload("res://instructeur/pnj/panneau_pnj.gd")
const EditeurRoute := preload("res://instructeur/pnj/editeur_route.gd")
const RoutePnj := preload("res://instructeur/pnj/route_pnj.gd")

var _echecs := 0


class PosteBidon extends PosteInstructeur:
	var envois := 0

	func preparation_modifiable() -> bool:
		return true

	func envoyer_preparation() -> int:
		envois += 1
		return 0

	func _rafraichir() -> void:
		pass


func _verifier(condition: bool, titre: String) -> void:
	print(("ok   " if condition else "ECHEC ") + titre)
	if not condition:
		_echecs += 1


func _initialize() -> void:
	await process_frame
	await _essai()
	quit(1 if _echecs > 0 else 0)



func _essai() -> void:
	# Statut « À quai » : libellé, proposé à la création, pas à un point de route.
	_verifier(RoutePnj.texte_statut("a_quai") == "À quai", "libellé « À quai »")
	var panneau := PanneauPnj.new()
	var editeur := EditeurRoute.new()
	root.add_child(panneau)
	root.add_child(editeur)
	var statut: OptionButton = panneau.get_node("StatutPnj") if panneau.has_node("StatutPnj") else panneau._statut
	_verifier(statut.get_item_text(statut.item_count - 1) == "À quai", "« À quai » dernier statut du navire de trafic")
	_verifier(editeur._statut_point.item_count == Protocole.STATUTS_POINT_ROUTE.size() + 1
			and editeur._statut_point.get_item_text(editeur._statut_point.item_count - 1) != "À quai",
			"point de route : pas de « À quai » (%d choix)" % editeur._statut_point.item_count)
	# Nombre tapé sans Entrée, puis clic ailleurs : pris en compte (à l'ajout, la vitesse tapée part).
	var poste := PosteBidon.new()
	root.add_child(poste)
	var spin := SpinBox.new()
	spin.min_value = 0.0
	spin.max_value = 30.0
	spin.value = 10.0
	root.add_child(spin)
	spin.get_line_edit().grab_focus()
	await process_frame
	spin.get_line_edit().grab_focus()
	spin.get_line_edit().text = "0"
	var clic := InputEventMouseButton.new()
	clic.button_index = MOUSE_BUTTON_LEFT
	clic.pressed = true
	_verifier(spin.value == 10.0, "avant le clic : la SpinBox garde 10")
	poste._input(clic)
	_verifier(spin.value == 0.0, "clic sans Entrée : valeur tapée prise en compte (%s)" % spin.value)
	# Vitesse d'un navire sans route : liste, champ, préparation.
	var salle := Protocole.Salle.new()
	salle.preparation = Protocole.Preparation.new()
	var pn := Protocole.NavirePrepare.new()
	pn.nom = "kvlcc2_1"
	pn.vitesse = 5.0 * Unites.METRES_PAR_SECONDE_PAR_NOEUD
	salle.preparation.navires.append(pn)
	panneau.salle = salle
	panneau._actualiser()
	panneau.choisir("kvlcc2_1")
	_verifier(" nd" in panneau.texte_ligne("kvlcc2_1") and "5" in panneau.texte_ligne("kvlcc2_1"),
			"liste : vitesse affichée : " + panneau.texte_ligne("kvlcc2_1"))
	_verifier(is_equal_approx(panneau._vitesse_choisi.value, 5.0), "champ : vitesse du navire (%s)" % panneau._vitesse_choisi.value)
	var recus := []
	panneau.vitesse_change.connect(func(nom: String, v: float) -> void: recus.append([nom, v]))
	panneau._vitesse_choisi.value = 0.0
	await process_frame
	_verifier(recus.size() == 1 and recus[0][0] == "kvlcc2_1" and recus[0][1] == 0.0, "geste du champ : signal %s" % [recus])
	# Exercice : la liste ne suit pas la vitesse publiée (pas de reconstruction à 10 Hz), le champ oui.
	salle.etat = Protocole.EXERCICE_EN_COURS
	var en := Protocole.EtatNavire.new()
	en.nom = "kvlcc2_1"
	en.vitesse_fond = 3.0 * Unites.METRES_PAR_SECONDE_PAR_NOEUD
	var etat := Protocole.Etat.new()
	etat.navires.append(en)
	panneau.etat = etat
	panneau._actualiser()
	var avant := panneau._signature_liste
	_verifier(not (" nd" in panneau.texte_ligne("kvlcc2_1")), "exercice : pas de vitesse dans la liste : " + panneau.texte_ligne("kvlcc2_1"))
	_verifier(is_equal_approx(panneau._vitesse_choisi.value, 3.0), "exercice : champ à la vitesse publiée (%s)" % panneau._vitesse_choisi.value)
	en.vitesse_fond = 7.0 * Unites.METRES_PAR_SECONDE_PAR_NOEUD
	panneau._actualiser()
	_verifier(panneau._signature_liste == avant, "exercice : liste non reconstruite quand la vitesse change")
	_verifier(is_equal_approx(panneau._vitesse_choisi.value, 7.0), "exercice : champ suit la vitesse (%s)" % panneau._vitesse_choisi.value)
	poste.preparation = {"navires": [{"nom": "kvlcc2_1", "cabine": "", "vitesse": 2.5}]}
	poste._changer_vitesse("kvlcc2_1", 0.0)
	_verifier(poste.preparation["navires"][0]["vitesse"] == 0.0 and poste.envois == 1, "préparation : vitesse 0 envoyée une fois")

