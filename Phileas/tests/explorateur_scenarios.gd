# ETDEL © 2026 — essai de la fenêtre « Exercices » du poste instructeur : tri, sélection de lignes entières, suppression
#
#   godot --headless --path Phileas --script res://tests/explorateur_scenarios.gd
# Vraie fenêtre, sans serveur, clics souris injectés : clic, Ctrl+clic (ajoute, retire), clic simple (remplace) ; tri par
# colonne ; « Supprimer » nomme les scénarios choisis et rend leurs noms ; « Ouvrir » inactif hors d'une seule ligne
# choisie ; fenêtre gardée ouverte quand le poste refuse le chargement ; double-clic ouvre. Code de sortie 1 au moindre
# écart.
extends SceneTree

const Explorateur := preload("res://instructeur/explorateur_scenarios.gd")
const SCENARIOS := [{"nom": "a", "titre": "A", "trafic": 2.0, "livre": true}, {"nom": "b", "titre": "B", "trafic": 0.0},
		{"nom": "c", "titre": "C", "trafic": 1.0, "description": "trois navires"}]

var _defauts := 0
var _e: Explorateur


func _initialize() -> void:
	_e = Explorateur.new()
	root.add_child.call_deferred(_e)
	await process_frame
	_e.montrer(SCENARIOS)
	for i in 5:
		await process_frame
	await _cliquer("a", false)
	_attendu("clic A", ["a"])
	await _cliquer("c", true)
	_attendu("Ctrl+clic C", ["a", "c"])
	_verifier("description de C en pied", _e._description.text.contains("trois navires"))
	await _cliquer("a", true)
	_attendu("Ctrl+clic A", ["c"])
	await _cliquer("b", false)
	_attendu("clic B", ["b"])
	await _cliquer("a", true)
	var supprimes := []
	_e.supprimer.connect(func(noms: Array) -> void: supprimes.assign(noms))
	_e._demander_suppression()
	_verifier("confirmation qui nomme A et B", _e._confirmation.visible and _e._confirmation.dialog_text.contains("A (a, livré)")
			and _e._confirmation.dialog_text.contains("B (b, enregistré)"))
	_e._confirmation.confirmed.emit()
	_e._confirmation.hide()
	_verifier("supprimer rend a et b", supprimes == ["a", "b"])
	_e._trier(3, MOUSE_BUTTON_LEFT)                 # trafic croissant
	_verifier("tri par trafic", _ordre() == ["b", "c", "a"])
	_attendu("sélection gardée au tri", ["b", "a"])
	_e._trier(3, MOUSE_BUTTON_LEFT)
	_verifier("tri par trafic inversé", _ordre() == ["a", "c", "b"])
	var ouvert := [""]
	var accepte := [false]                          # réponse du poste : faux = exercice en cours
	_e.charger = func(nom: String) -> bool:
		ouvert[0] = nom
		return accepte[0]
	await process_frame
	_verifier("Ouvrir inactif avec deux lignes", _e._bouton_ouvrir.disabled)
	_e._ouvrir_choisie()
	_verifier("Ouvrir refusé avec deux lignes", ouvert[0] == "" and _e.visible)
	await _cliquer("c", false)
	_attendu("clic C après le tri", ["c"])
	_verifier("Ouvrir actif avec une ligne", not _e._bouton_ouvrir.disabled)
	_e._ouvrir_choisie()
	_verifier("chargement refusé : fenêtre gardée", ouvert[0] == "c" and _e.visible)
	ouvert[0] = ""
	accepte[0] = true
	await _cliquer("c", false, true)
	_verifier("double-clic ouvre C et ferme", ouvert[0] == "c" and not _e.visible)
	print("explorateur de scénarios : %d défaut(s)" % _defauts)
	quit(1 if _defauts > 0 else 0)


func _ligne(nom: String) -> TreeItem:
	for ligne: TreeItem in _e._liste.get_root().get_children():
		if ligne.get_metadata(0)["nom"] == nom:
			return ligne
	return null


func _ordre() -> Array:
	return _e._liste.get_root().get_children().map(func(l: TreeItem) -> String: return l.get_metadata(0)["nom"])


func _cliquer(nom: String, ctrl: bool, double := false) -> void:
	var liste: Tree = _e._liste
	var rect := liste.get_item_area_rect(_ligne(nom), 0)
	var position := liste.get_global_transform() * (rect.position + rect.size / 2)
	for appui in ([true, false, true, false] if double else [true, false]):
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = appui
		ev.double_click = double and appui
		ev.ctrl_pressed = ctrl
		ev.position = position
		ev.global_position = position
		_e.push_input(ev)
	await process_frame
	await process_frame


func _attendu(geste: String, noms: Array) -> void:
	_verifier("%s : %s (choisis %s)" % [geste, noms, _e.noms_choisis()], _e.noms_choisis() == noms)


func _verifier(quoi: String, vrai: bool) -> void:
	if not vrai:
		_defauts += 1
		print("DÉFAUT " + quoi)
