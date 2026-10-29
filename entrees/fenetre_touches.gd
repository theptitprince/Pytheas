# ETDEL © 2026 — fenêtre de réglage des touches du poste : cliquer une touche d'une action, presser la nouvelle
#
# Ouverte par sa touche (F2 par défaut) ou le bouton « Touches » du bandeau ; fermée par Échap, la même touche ou
# le bouton « Fermer ». Toutes les actions de la table (entrees/touches.gd), par groupe sur deux colonnes, chacune
# avec ses TOUCHES_PAR_ACTION touches ; une action réglée autrement que par défaut a son intitulé en bleu.
# Réglage : un clic sur une touche, puis l'appui de la nouvelle (modificateurs Maj, Ctrl, Alt compris ; un
# modificateur seul ne compte pas) ; Échap annule, Retour arrière vide la place (ni l'une ni l'autre ne s'affecte).
# Conflit : une touche déjà prise par une autre action (celle que le poste lui donnerait, caractère porté compris)
# est signalée, rien n'est changé ; la presser une seconde fois la retire à l'autre action et la donne à celle-ci.
# Bouton « Retour aux défauts » : toute la table. Chaque changement est enregistré aussitôt (user://touches.cfg) et
# le poste met à jour l'aide F1 et ses rappels. Clavier seul (poste sans souris) : ↑ ↓ choisissent l'action, ← →
# la place, Entrée (Pavé Entrée, Espace) lance le réglage de la touche choisie, encadrée ; Ctrl + Retour arrière,
# pressé deux fois de suite, remet toutes les touches par défaut.
# Tant qu'elle est ouverte, la fenêtre prend tout le clavier (le navire ne reçoit aucun ordre) et la souris hors
# d'elle (fond assombri) ; la simulation continue.
# La liste des actions défile (molette, ou choix au clavier, qui la fait suivre) quand elle ne tient pas dans la
# hauteur de l'écran (0.6.0 : barres séparées, drapeaux et propulseurs un à un ; les actions sans touche montrent
# « — »).
class_name FenetreTouches
extends Control

const TableTouches := preload("res://entrees/touches.gd")
const Habillage := preload("res://poste/habillage.gd")

## Fenêtre fermée.
signal fermee

## Groupes de chaque colonne de la fenêtre.
const COLONNES: Array[Array] = [["Barre", "Machine", "Passerelle 3D"],
		["Propulseurs", "Panneaux et carte", "Fenêtres"]]
const LARGEUR_TOUCHE := 120.0          # px, bouton d'une touche (« Ctrl + Pavé − »)
const MARGE_ECRAN := 16.0              # px entre la fenêtre et le bord de l'écran, en haut et en bas
const HAUTEUR_LISTE_MIN := 160.0       # px, liste des actions sur un écran très bas

## Table réglée (posée par le poste avant la première ouverture).
var table: TableTouches = null
## 0.15.1 : actions masquées pour le rôle de la fenêtre (vue 3D : « pupitre », sans effet) ; lignes cachées.
var masquees: Array = []

var _boutons := {}                     # id → Array[Button], une place par bouton
var _intitules := {}                   # id → Label
var _cadre: PanelContainer
var _defilement: ScrollContainer
var _colonnes: HBoxContainer
var _statut: Label
var _disposition: Label
var _capture_id := ""
var _capture_place := -1
var _conflit: TableTouches.Touche = null
var _ordre: Array[String] = []         # ids des actions dans l'ordre d'affichage (colonne de gauche, puis de droite)
var _curseur_id := ""                  # touche choisie au clavier : action et place
var _curseur_place := 0
var _defauts_demandes := false         # Ctrl + Retour arrière pressé une fois


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	visible = false
	var fond := ColorRect.new()
	fond.color = Color(0.0, 0.0, 0.0, 0.45)
	fond.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fond.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fond)
	var centre := CenterContainer.new()
	centre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	centre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	_cadre = PanelContainer.new()
	_cadre.theme_type_variation = &"Aide"
	centre.add_child(_cadre)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 10)
	_cadre.add_child(colonne)

	var titre := Label.new()
	titre.text = "Phileas — réglage des touches"
	titre.theme_type_variation = &"TitreMessage"
	colonne.add_child(titre)
	var explication := Label.new()
	explication.theme_type_variation = &"Legende"
	explication.text = ("Cliquez une touche, puis pressez la nouvelle (Maj, Ctrl, Alt compris). Échap : annuler ; "
			+ "Retour arrière : vider la place. Au clavier : ↑ ↓ ← → pour choisir, Entrée pour régler ; "
			+ "Ctrl + Retour arrière deux fois : retour aux défauts. Lettres et chiffres sont pris à leur place sur "
			+ "le clavier et affichés selon sa disposition (AZERTY, QWERTY). Enregistré aussitôt.")
	explication.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	explication.custom_minimum_size = Vector2(1200.0, 0.0)
	colonne.add_child(explication)
	_disposition = Label.new()
	_disposition.theme_type_variation = &"Legende"
	colonne.add_child(_disposition)

	_defilement = ScrollContainer.new()
	_defilement.focus_mode = Control.FOCUS_NONE
	_defilement.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	colonne.add_child(_defilement)
	_colonnes = HBoxContainer.new()
	_colonnes.add_theme_constant_override("separation", 40)
	_defilement.add_child(_colonnes)
	for groupes: Array in COLONNES:
		var grille := GridContainer.new()
		grille.columns = 1 + TableTouches.TOUCHES_PAR_ACTION
		grille.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		grille.add_theme_constant_override("h_separation", 6)
		grille.add_theme_constant_override("v_separation", 4)
		_colonnes.add_child(grille)
		for groupe: String in groupes:
			var entete := Label.new()
			entete.text = groupe.to_upper()
			entete.theme_type_variation = &"Titre"
			grille.add_child(entete)
			for _place in TableTouches.TOUCHES_PAR_ACTION:
				grille.add_child(Control.new())
			for action in TableTouches.ACTIONS:
				if action["groupe"] != groupe:
					continue
				var id: String = action["id"]
				_ordre.append(id)
				var intitule := Label.new()
				intitule.text = str(action["titre"])
				intitule.size_flags_vertical = Control.SIZE_SHRINK_CENTER
				grille.add_child(intitule)
				_intitules[id] = intitule
				var boutons: Array[Button] = []
				for place in TableTouches.TOUCHES_PAR_ACTION:
					var bouton := Button.new()
					bouton.focus_mode = Control.FOCUS_NONE
					bouton.custom_minimum_size = Vector2(LARGEUR_TOUCHE, 0.0)
					bouton.pressed.connect(_commencer_capture.bind(id, place))
					grille.add_child(bouton)
					boutons.append(bouton)
				_boutons[id] = boutons

	_statut = Label.new()
	_statut.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_statut.custom_minimum_size = Vector2(1200.0, 0.0)
	colonne.add_child(_statut)
	var pied := HBoxContainer.new()
	pied.add_theme_constant_override("separation", 10)
	pied.alignment = BoxContainer.ALIGNMENT_END
	colonne.add_child(pied)
	var defauts := Button.new()
	defauts.text = "Retour aux défauts"
	defauts.focus_mode = Control.FOCUS_NONE
	defauts.pressed.connect(retour_aux_defauts)
	pied.add_child(defauts)
	var fermer_bouton := Button.new()
	fermer_bouton.text = "Fermer (Échap)"
	fermer_bouton.focus_mode = Control.FOCUS_NONE
	fermer_bouton.pressed.connect(fermer)
	pied.add_child(fermer_bouton)
	get_viewport().size_changed.connect(_ajuster_hauteur)


# --- Interface du poste -------------------------------------------------------------------------------

## Ouvre la fenêtre sur la table en vigueur.
func ouvrir() -> void:
	_annuler_capture()
	_defauts_demandes = false
	if _curseur_id.is_empty() and not _ordre.is_empty():
		_curseur_id = _ordre[0]
		_curseur_place = 0
	_ecrire_statut("", Habillage.TEXTE)
	if table != null and not table.cedees.is_empty():
		_ecrire_statut("Vos réglages priment : " + " ; ".join(table.cedees) + ".", Habillage.AVERTISSEMENT)
	visible = true
	rafraichir()
	_ajuster_hauteur()


## Hauteur de la liste des actions : toute la liste si elle tient dans l'écran avec le reste de la fenêtre, sinon
## la place qui reste (elle défile).
func _ajuster_hauteur() -> void:
	if _defilement == null:
		return
	var contenu := _colonnes.get_combined_minimum_size()
	var reste := _cadre.get_combined_minimum_size().y - _defilement.get_combined_minimum_size().y
	var disponible := get_viewport_rect().size.y - 2.0 * MARGE_ECRAN - reste
	_defilement.custom_minimum_size = Vector2(contenu.x, clampf(contenu.y, minf(HAUTEUR_LISTE_MIN, contenu.y),
			maxf(disponible, HAUTEUR_LISTE_MIN)))


## Ferme la fenêtre (une capture en cours est annulée).
func fermer() -> void:
	if not visible:
		return
	_annuler_capture()
	visible = false
	fermee.emit()


## Toute la table reprend ses touches par défaut.
func retour_aux_defauts() -> void:
	_annuler_capture()
	_defauts_demandes = false
	table.retour_aux_defauts()
	_ecrire_statut("Toutes les touches par défaut.", Habillage.TEXTE)
	rafraichir()


## Vrai pendant l'attente de la nouvelle touche d'une action.
func en_capture() -> bool:
	return not _capture_id.is_empty()


## Textes des boutons : touches en vigueur, place en attente, intitulés des actions réglées en bleu.
func rafraichir() -> void:
	if table == null:
		return
	var nom := table.nom_disposition()
	_disposition.text = "Clavier : " + (nom if not nom.is_empty() else "disposition inconnue, QWERTY supposé")
	for action in TableTouches.ACTIONS:
		var id: String = action["id"]
		var touches := table.touches(id)
		var boutons: Array[Button] = []
		boutons.assign(_boutons[id])
		var montree := not masquees.has(id)
		if _intitules.has(id):
			(_intitules[id] as Label).visible = montree
		for bouton_ligne: Button in boutons:
			bouton_ligne.visible = montree
		for place in boutons.size():
			var bouton := boutons[place]
			if id == _capture_id and place == _capture_place:
				bouton.text = "… pressez"
				bouton.theme_type_variation = &"BoutonPause"
			else:
				bouton.text = table.texte_touche(touches[place]) if touches[place] != null else "—"
				var choisie := not en_capture() and id == _curseur_id and place == _curseur_place
				bouton.theme_type_variation = &"BoutonActif" if choisie else &""
		var intitule := _intitules[id] as Label
		var couleur := Habillage.ACCENT if table.modifiee(id) else Habillage.TEXTE
		if intitule.get_theme_color("font_color") != couleur:
			intitule.add_theme_color_override("font_color", couleur)


## Appui pendant la capture (public pour les essais) : rend vrai s'il a été pris.
func appui_capture(appui: InputEventKey) -> bool:
	if not en_capture() or not appui.pressed or appui.echo:
		return false
	var code := appui.physical_keycode if appui.physical_keycode != KEY_NONE else appui.keycode
	if code in TableTouches.MODIFICATEURS:
		return true   # modificateur seul : on attend la touche
	var intitule := _titre(_capture_id)
	if code == KEY_ESCAPE or appui.keycode == KEY_ESCAPE:
		_annuler_capture()
		_ecrire_statut("Réglage annulé.", Habillage.TEXTE_ATTENUE)
		rafraichir()
		return true
	if code == KEY_BACKSPACE:
		table.affecter(_capture_id, _capture_place, null)
		_ecrire_statut("« %s » : place vidée." % intitule, Habillage.TEXTE)
		_annuler_capture()
		rafraichir()
		return true
	var touche := TableTouches.Touche.depuis_appui(appui)
	# Conflit cherché sur l'appui tel que le poste le lira (caractère porté compris : le « − » de la touche 6 de
	# l'AZERTY), puis sur la touche elle-même.
	var autre := table.prise_par(appui, _capture_id)
	if autre.is_empty():
		autre = table.utilisee_par(touche, _capture_id)
	if not autre.is_empty():
		if _conflit == null or not _conflit.egale(touche):
			_conflit = touche
			var sienne := table.texte_touche(table.touches(autre[0])[autre[1]])
			var nommee := table.texte_touche(touche)
			_ecrire_statut(("La touche « %s » sert déjà à « %s »%s : pressez-la de nouveau pour la lui retirer et la "
					+ "donner à « %s », ")
					% [nommee, _titre(autre[0]), "" if sienne == nommee else " (« %s »)" % sienne, intitule]
					+ "ou pressez une autre touche (Échap : annuler).", Habillage.AVERTISSEMENT)
			return true
		table.retirer(autre[0], autre[1])
		_ecrire_statut("« %s » : touche « %s », retirée à « %s »." % [intitule, table.texte_touche(touche),
				_titre(autre[0])],
				Habillage.TEXTE)
	else:
		_ecrire_statut("« %s » : touche « %s »." % [intitule, table.texte_touche(touche)], Habillage.TEXTE)
	table.affecter(_capture_id, _capture_place, touche)
	_annuler_capture()
	rafraichir()
	return true


# --- Clavier -------------------------------------------------------------------------------------------

## Ouverte, la fenêtre prend tout le clavier : capture, Échap ou sa propre touche pour fermer, rien d'autre.
func _input(event: InputEvent) -> void:
	if not visible:
		return
	var appui := event as InputEventKey
	if appui == null:
		return
	get_viewport().set_input_as_handled()
	if not appui.pressed or appui.echo:
		return
	if appui_capture(appui):
		return
	if appui_navigation(appui):
		return
	if appui.keycode == KEY_ESCAPE or appui.physical_keycode == KEY_ESCAPE or table.action(appui) == "touches":
		fermer()


## Appui hors capture (public pour les essais) : choix de la touche au clavier, réglage, retour aux défauts (voir
## l'en-tête) ; rend vrai s'il a été pris. Les autres touches (Échap, celle de la fenêtre) restent à _input.
func appui_navigation(appui: InputEventKey) -> bool:
	if en_capture() or not appui.pressed or appui.echo or _ordre.is_empty():
		return false
	var code := appui.physical_keycode if appui.physical_keycode != KEY_NONE else appui.keycode
	if code == KEY_BACKSPACE and appui.ctrl_pressed and not appui.alt_pressed and not appui.shift_pressed:
		if _defauts_demandes:
			retour_aux_defauts()
		else:
			_defauts_demandes = true
			_ecrire_statut("Pressez de nouveau Ctrl + Retour arrière pour remettre toutes les touches par défaut "
					+ "(une autre touche : annuler).", Habillage.AVERTISSEMENT)
		return true
	if code in TableTouches.MODIFICATEURS:
		return true   # modificateur seul (Ctrl relâché puis repressé entre les deux appuis) : la demande tient
	if _defauts_demandes:
		_defauts_demandes = false
		_ecrire_statut("Retour aux défauts annulé.", Habillage.TEXTE_ATTENUE)
	if appui.ctrl_pressed or appui.alt_pressed or appui.shift_pressed:
		return false
	if _curseur_id.is_empty():
		_curseur_id = _ordre[0]
	match code:
		KEY_UP, KEY_DOWN:
			var indice := clampi(_ordre.find(_curseur_id) + (1 if code == KEY_DOWN else -1), 0, _ordre.size() - 1)
			_curseur_id = _ordre[indice]
		KEY_LEFT, KEY_RIGHT:
			_curseur_place = clampi(_curseur_place + (1 if code == KEY_RIGHT else -1), 0,
					TableTouches.TOUCHES_PAR_ACTION - 1)
		KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			_commencer_capture(_curseur_id, _curseur_place)
			return true
		_:
			return false
	_ecrire_statut("« %s », touche n° %d : Entrée pour la régler." % [_titre(_curseur_id), _curseur_place + 1],
			Habillage.TEXTE)
	rafraichir()
	_defilement.ensure_control_visible(_boutons[_curseur_id][_curseur_place] as Control)
	return true


func _commencer_capture(id: String, place: int) -> void:
	_capture_id = id
	_capture_place = place
	_curseur_id = id
	_curseur_place = place
	_defauts_demandes = false
	_conflit = null
	_ecrire_statut("Pressez la nouvelle touche de « %s » (Échap : annuler ; Retour arrière : vider la place)."
			% _titre(id), Habillage.ACCENT)
	rafraichir()


func _annuler_capture() -> void:
	_capture_id = ""
	_capture_place = -1
	_conflit = null


func _ecrire_statut(texte: String, couleur: Color) -> void:
	if _statut == null:
		return
	_statut.text = texte
	_statut.add_theme_color_override("font_color", couleur)


static func _titre(id: String) -> String:
	for action in TableTouches.ACTIONS:
		if action["id"] == id:
			return str(action["titre"])
	return id
