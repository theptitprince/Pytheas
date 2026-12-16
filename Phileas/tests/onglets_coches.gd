# ETDEL © 2026 — essai du configurateur des cabines : une fenêtre Instruments affiche les onglets cochés, eux seuls
#
#   godot --headless --path Phileas --script res://tests/onglets_coches.gd
# Vraies cases du configurateur, sans serveur : à chaque geste, les onglets que la fenêtre calée construit d'après les
# rôles de sa place (ConningOnglets) sont ceux qui sont cochés. Code de sortie 1 au moindre écart.
extends SceneTree

const Configurateur := preload("res://instructeur/configurateur/configurateur.gd")
const Modele := preload("res://instructeur/configurateur/modele_cabine.gd")
const ConningOnglets := preload("res://poste/conning/conning_onglets.gd")
const Protocole := preload("res://reseau/protocole.gd")
const IDENT := "PC#0@1920x1080"
## Onglets du conning complet qui n'ont pas de case à eux : celle de l'appareil de même fonction (§ 6.8).
const CASE_DE := {"sondeur": "fe700", "pilote": "navipilot"}

var _configurateur: Configurateur
var _defauts := 0


func _init() -> void:
	_configurateur = Configurateur.new()
	root.add_child(_configurateur)
	await process_frame
	_configurateur.recevoir_cabines({"ecrans": [{"ident": IDENT, "numero": 1.0, "poste": "PC", "ecran": 0.0,
			"largeur": 1920.0, "hauteur": 1080.0, "application": "instruments", "present": true}], "cabines": []})
	_configurateur.attribuer_ecran(IDENT)
	_verifier("écran déposé (conning complet)")
	_cocher("gp170", true)
	_verifier("GP-170 ajouté au conning complet")
	_choisir(Modele.CHOIX_CONNING)
	_choisir(Modele.CHOIX_ONGLETS)
	_verifier("« Onglets au choix » après « Conning complet »")
	for onglet in Modele.ONGLETS_LIBRES:
		_cocher(onglet, true)
		_verifier("coché : " + onglet)
	for onglet in Modele.ONGLETS_LIBRES:
		_cocher(onglet, false)
		_verifier("décoché : " + onglet)
	print("onglets cochés et affichés : %d défaut(s)" % _defauts)
	quit(1 if _defauts > 0 else 0)


func _cocher(onglet: String, valeur: bool) -> void:
	var case: CheckBox = _configurateur._cases_onglets[onglet]
	if case.disabled:
		_defauts += 1
		print("DÉFAUT case « %s » inactive" % onglet)
		return
	case.button_pressed = valeur


func _choisir(choix: String) -> void:
	var liste: OptionButton = _configurateur._choix_role
	liste.select(Modele.CHOIX.find(choix))
	liste.item_selected.emit(liste.selected)


func _verifier(geste: String) -> void:
	var coches := []
	for onglet: String in _configurateur._cases_onglets:
		if (_configurateur._cases_onglets[onglet] as CheckBox).button_pressed and onglet != Protocole.FENETRE_MOSAIQUE:
			coches.append(onglet)
	var affiches := ConningOnglets.onglets_des_roles(str(_configurateur.place_choisie()["roles"])).map(
			func(o: String) -> String: return CASE_DE.get(o, o))
	coches.sort()
	affiches.sort()
	if coches != affiches:
		_defauts += 1
		print("DÉFAUT %s : cochés %s, affichés %s" % [geste, coches, affiches])
