# ETDEL © 2026 — poste instructeur : fenêtre « Exercices », explorateur des scénarios de la bibliothèque
#
# Demande d'ETDEL (17/12/2026, version minimale) : liste triable (clic sur un titre de colonne, un second clic inverse
# l'ordre) des scénarios publiés dans salle.bibliotheque.scenarios : titre, zone, navires joués, trafic, cabines,
# origine (livré ou enregistré) ; description du scénario choisi en pied. Double-clic ou « Ouvrir » (une seule ligne
# choisie) : `charger` (le poste instructeur le charge dans la préparation, comme « Charger ») ; la fenêtre ne se ferme
# que si le chargement est parti. Sélection multiple et « Supprimer » : une seule confirmation qui les nomme, puis signal
# `supprimer`. Ni renommage, ni dossiers, ni filtre, ni édition.
extends AcceptDialog

signal supprimer(noms: Array)

## Charge le scénario nommé ; rend faux si le poste refuse (exercice en cours).
var charger: Callable

const COLONNES := [["Titre", "titre"], ["Zone", "zone"], ["Navires joués", "navires_joues"], ["Trafic", "trafic"],
		["Cabines", "cabines"], ["Origine", "livre"]]

var _scenarios: Array = []
var _tri := "titre"
var _descendant := false
var _liste: Tree
var _description: Label
var _confirmation: ConfirmationDialog
var _bouton_ouvrir: Button
var _a_supprimer: Array = []
var _normalisation_prevue := false
var _normalisation := false


func _init() -> void:
	title = "Exercices"
	ok_button_text = "Fermer"
	min_size = Vector2i(960, 520)
	var colonne := VBoxContainer.new()
	_liste = Tree.new()
	_liste.columns = COLONNES.size()
	_liste.hide_root = true
	_liste.select_mode = Tree.SELECT_MULTI
	_liste.column_titles_visible = true
	_liste.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for i in COLONNES.size():
		_liste.set_column_title(i, COLONNES[i][0])
		_liste.set_column_expand(i, i == 0)
		_liste.set_column_custom_minimum_width(i, 360 if i == 0 else 90)
	_liste.column_title_clicked.connect(_trier)
	_liste.item_activated.connect(_ouvrir_activee)
	_liste.multi_selected.connect(_choisi)
	colonne.add_child(_liste)
	_description = Label.new()
	_description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_description.custom_minimum_size = Vector2(0, 66)
	colonne.add_child(_description)
	add_child(colonne)
	_bouton_ouvrir = add_button("Ouvrir", false, "ouvrir")
	add_button("Supprimer", false, "supprimer")
	custom_action.connect(func(action: StringName) -> void:
			if action == &"ouvrir":
				_ouvrir_choisie()
			elif action == &"supprimer":
				_demander_suppression())
	_confirmation = ConfirmationDialog.new()
	_confirmation.title = "Supprimer"
	_confirmation.ok_button_text = "Supprimer"
	_confirmation.cancel_button_text = "Annuler"
	_confirmation.confirmed.connect(func() -> void: supprimer.emit(_a_supprimer))
	add_child(_confirmation)


## Ouvre la fenêtre sur la liste donnée (salle.scenarios).
func montrer(scenarios: Array) -> void:
	actualiser(scenarios)
	popup_centered()


## Nouvelle liste (salle reçue) : la sélection est gardée par nom.
func actualiser(scenarios: Array) -> void:
	var choisis := noms_choisis()
	_scenarios = scenarios.duplicate()
	_scenarios.sort_custom(_avant)
	_liste.clear()
	var racine := _liste.create_item()
	for scenario: Dictionary in _scenarios:
		var ligne := _liste.create_item(racine)
		ligne.set_metadata(0, scenario)
		for i in COLONNES.size():
			ligne.set_text(i, _texte(scenario, COLONNES[i][1]))
			if i in [2, 3]:
				ligne.set_text_alignment(i, HORIZONTAL_ALIGNMENT_CENTER)
		if str(scenario["nom"]) in choisis:
			for i in COLONNES.size():
				ligne.select(i)
	_decrire(null)
	_bouton_ouvrir.disabled = noms_choisis().size() != 1


## Noms des scénarios choisis, dans l'ordre de la liste.
func noms_choisis() -> Array:
	var noms := []
	if _liste.get_root() == null:
		return noms
	for ligne: TreeItem in _liste.get_root().get_children():
		if ligne.is_selected(0):
			noms.append(str(ligne.get_metadata(0)["nom"]))
	return noms


func _texte(scenario: Dictionary, cle: String) -> String:
	match cle:
		"navires_joues", "trafic":
			return "%d" % int(scenario.get(cle, 0))
		"cabines":
			return ", ".join(scenario.get("cabines", []))
		"livre":
			return "livré" if scenario.get("livre", false) else "enregistré"
	return str(scenario.get(cle, ""))


func _valeur(scenario: Dictionary, cle: String) -> Variant:
	if cle in ["navires_joues", "trafic"]:
		return int(scenario.get(cle, 0))
	return _texte(scenario, cle).to_lower()


func _avant(a: Dictionary, b: Dictionary) -> bool:
	var va: Variant = _valeur(a, _tri)
	var vb: Variant = _valeur(b, _tri)
	if va == vb:
		return str(a["nom"]) < str(b["nom"])
	return va > vb if _descendant else va < vb


func _trier(colonne: int, _bouton_souris: int) -> void:
	var cle: String = COLONNES[colonne][1]
	_descendant = not _descendant if cle == _tri else false
	_tri = cle
	actualiser(_scenarios)


## Tree ne choisit qu'une case par clic (et en déchoisit d'autres une à une) : la sélection est ramenée à des lignes
## entières une fois le clic traité (la ligne de la case active suit cette case, une autre est choisie si l'une de ses
## cases l'est).
func _choisi(_ligne: TreeItem, _colonne: int, _choisie: bool) -> void:
	if _normalisation:
		return
	if not _normalisation_prevue:
		_normalisation_prevue = true
		_normaliser.call_deferred()


func _normaliser() -> void:
	_normalisation_prevue = false
	var cliquee := _liste.get_selected()            # case active : celle du dernier clic
	var colonne := _liste.get_selected_column()
	if _liste.get_root() == null or cliquee == null or colonne < 0:
		return
	_normalisation = true
	for ligne: TreeItem in _liste.get_root().get_children():
		var choisie := false
		for i in COLONNES.size():
			choisie = choisie or ligne.is_selected(i)
		if ligne == cliquee:
			choisie = ligne.is_selected(colonne)
		for i in COLONNES.size():
			if choisie:
				ligne.select(i)
			else:
				ligne.deselect(i)
	if cliquee.is_selected(colonne):
		cliquee.select(colonne)                     # la case active reste celle du clic
	_normalisation = false
	_decrire(cliquee if cliquee.is_selected(0) else null)
	_bouton_ouvrir.disabled = noms_choisis().size() != 1


func _decrire(ligne: TreeItem) -> void:
	if ligne == null:
		_description.text = ""
		return
	var scenario: Dictionary = ligne.get_metadata(0)
	var texte := str(scenario.get("description", ""))
	_description.text = "%s (%s) — %s" % [scenario.get("titre", ""), scenario["nom"],
			texte if not texte.is_empty() else "sans description"]


## « Ouvrir » : une seule ligne choisie, sinon rien (le bouton est alors inactif).
func _ouvrir_choisie() -> void:
	var noms := noms_choisis()
	if noms.size() == 1:
		_ouvrir(noms[0])


## Double-clic : la ligne double-cliquée (Tree l'active avant que la sélection soit ramenée aux lignes entières).
func _ouvrir_activee() -> void:
	var ligne := _liste.get_selected()
	if ligne != null:
		_ouvrir(str(ligne.get_metadata(0)["nom"]))


func _ouvrir(nom: String) -> void:
	if charger.is_valid() and charger.call(nom):
		hide()


func _demander_suppression() -> void:
	_a_supprimer = noms_choisis()
	if _a_supprimer.is_empty():
		return
	var titres := []
	for scenario: Dictionary in _scenarios:
		if str(scenario["nom"]) in _a_supprimer:
			titres.append("%s (%s, %s)" % [scenario.get("titre", ""), scenario["nom"], _texte(scenario, "livre")])
	_confirmation.dialog_text = ("Supprimer %d scénario%s ?\n" % [titres.size(), "s" if titres.size() > 1 else ""]
			+ "\n".join(titres))
	_confirmation.popup_centered()
