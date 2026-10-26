# ETDEL © 2026 — commandes du poste : barre, transmetteur d'ordres, pause et accélération de la simulation
#
# Barre : ±barre_max du navire (message navires), curseur au degré, boutons −5, −1, 0, +1, +5 ;
# δ > 0 à tribord (§ 4.7). Transmetteur : une position par entrée du message navires, de la plus
# forte (en haut) à Stop ; le régime ordonné peut tomber entre deux positions (régime imposé par le
# scénario, ordre d'un autre poste) : aucune n'est alors allumée, le titre l'écrit (« hors position »)
# et ↑ et ↓ vont à la position voisine.
# Marche arrière : J4 (regime_min = 0 en J1b). Simulation : pause, accélération ×1 à ×20.
# Le clavier est traité par le poste, qui appelle barre_de, barre_a, transmetteur, basculer_pause
# et regler_acceleration ; aucun contrôle ne prend le focus.
#
# Ordres : envoyés au plus 10 fois par seconde (PERIODE_ENVOI), les changements intermédiaires sont
# regroupés ; seules les commandes modifiées partent. Les valeurs affichées sur les commandes sont
# celles voulues ici ; elles reprennent les ordres publiés par le serveur à l'ouverture de session,
# puis dès que ce poste n'a rien changé depuis DELAI_SYNCHRONISATION s (ordres d'un autre poste,
# bornage du serveur), à condition qu'un pas ait été calculé depuis : le serveur applique les ordres
# au début du pas suivant (§ 4.8) ; en pause il les garde, et l'état publié montre encore les anciens,
# qui ne doivent pas effacer ceux de ce poste. Tout est désactivé tant que la session n'est pas établie.
class_name Commandes
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")

const ACCELERATIONS: Array[float] = [1.0, 2.0, 5.0, 10.0, 20.0]
const PERIODE_ENVOI := 0.1             # s : 10 envois d'ordres par seconde au plus (contrat J1b § 3.6)
const DELAI_SYNCHRONISATION := 1.5     # s sans action locale avant de reprendre les ordres publiés
const DELAI_DEMANDE := 1.0             # s pendant lesquelles pause et accélération demandées font foi
const TOLERANCE_REGIME := 1e-6         # tr/s : régime égal à celui d'une position du transmetteur

## Client réseau de la session (posé par le poste).
var client: ClientPytheas = null

var _description: Protocole.DescriptionNavire = null
var _actif := false
var _synchronise := false
var _barre := 0.0                      # degrés, barre voulue
var _regime := 0.0                     # tr/s, régime voulu
var _barre_a_envoyer := false
var _regime_a_envoyer := false
var _prochain_envoi_ms := 0
var _derniere_action_ms := -1000000
var _dernier_id := -1
var _dernier_pas := -1                 # pas du dernier état publié reçu
var _pas_derniere_action := -1         # pas du dernier état publié connu lors de la dernière action locale
var _pas_pause := -1                   # pas du dernier état publié en pause
var _pause := false                    # publiée par le serveur
var _acceleration := 1.0               # publiée par le serveur
var _pause_demandee := false
var _acceleration_demandee := 1.0
var _pause_demandee_ms := -1000000
var _acceleration_demandee_ms := -1000000

var _texte_barre: Label
var _curseur_barre: HSlider
var _boutons_barre: Array[Button] = []
var _boite_transmetteur: VBoxContainer
var _boutons_transmetteur: Array[Button] = []   # même ordre que _description.transmetteur
var _texte_regime: Label
var _bouton_pause: Button
var _boutons_acceleration: Array[Button] = []


func _ready() -> void:
	add_theme_constant_override("separation", 5)

	# Barre : curseur et valeur voulue, puis boutons.
	add_child(_titre("BARRE", "← →  1°   Maj  5°   0  zéro"))
	var barre := _case()
	var glissiere := HBoxContainer.new()
	glissiere.add_theme_constant_override("separation", 8)
	barre.add_child(glissiere)
	var babord := _etiquette("Bd", &"Legende")
	babord.add_theme_color_override("font_color", Habillage.BABORD)
	glissiere.add_child(babord)
	_curseur_barre = HSlider.new()
	_curseur_barre.focus_mode = Control.FOCUS_NONE
	_curseur_barre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_curseur_barre.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_curseur_barre.step = 1.0
	_curseur_barre.ticks_on_borders = true
	_curseur_barre.value_changed.connect(barre_a)
	glissiere.add_child(_curseur_barre)
	var tribord := _etiquette("Td", &"Legende")
	tribord.add_theme_color_override("font_color", Habillage.TRIBORD)
	glissiere.add_child(tribord)
	_texte_barre = _etiquette("", &"ValeurMoyenne")
	_texte_barre.custom_minimum_size = Vector2(96.0, 0.0)
	_texte_barre.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	glissiere.add_child(_texte_barre)
	var boutons := HBoxContainer.new()
	boutons.add_theme_constant_override("separation", 4)
	barre.add_child(boutons)
	for pas: float in [-5.0, -1.0, 0.0, 1.0, 5.0]:
		var bouton := _bouton("0" if pas == 0.0 else "%+d" % roundi(pas))
		bouton.text = bouton.text.replace("-", "−")
		if pas != 0.0:
			bouton.add_theme_color_override("font_color", Habillage.TRIBORD if pas > 0.0 else Habillage.BABORD)
			bouton.pressed.connect(barre_de.bind(pas))
		else:
			bouton.pressed.connect(barre_a.bind(0.0))
		boutons.add_child(bouton)
		_boutons_barre.append(bouton)

	# Transmetteur : une position par ligne, la plus forte en haut ; régime voulu dans le titre.
	var titre_transmetteur := _titre("TRANSMETTEUR", "")
	_texte_regime = titre_transmetteur.get_child(1) as Label
	add_child(titre_transmetteur)
	_boite_transmetteur = VBoxContainer.new()
	_boite_transmetteur.add_theme_constant_override("separation", 3)
	_case().add_child(_boite_transmetteur)

	# Simulation : pause et accélérations sur une ligne.
	add_child(_titre("SIMULATION", "P ou Espace  pause   1 à 5  ×1 à ×20"))
	var simulation := HBoxContainer.new()
	simulation.add_theme_constant_override("separation", 4)
	_case().add_child(simulation)
	_bouton_pause = _bouton("")
	_bouton_pause.size_flags_stretch_ratio = 2.6
	_bouton_pause.pressed.connect(basculer_pause)
	simulation.add_child(_bouton_pause)
	for valeur in ACCELERATIONS:
		var bouton := _bouton("×%d" % roundi(valeur))
		bouton.pressed.connect(regler_acceleration.bind(valeur))
		simulation.add_child(bouton)
		_boutons_acceleration.append(bouton)
	_rafraichir()


func _process(_delta: float) -> void:
	if (_barre_a_envoyer or _regime_a_envoyer) and Time.get_ticks_msec() >= _prochain_envoi_ms:
		_envoyer()


# --- Interface du poste -----------------------------------------------------------------------------

## Navire joué : bornes de la barre, positions du transmetteur.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_description = description
	_oublier_session()
	var barre_max := rad_to_deg(description.barre_max)
	_curseur_barre.set_block_signals(true)   # changer les bornes ne doit pas donner d'ordre
	_curseur_barre.min_value = -barre_max
	_curseur_barre.max_value = barre_max
	_curseur_barre.tick_count = floori(2.0 * barre_max / 5.0) + 1
	_curseur_barre.set_block_signals(false)
	for bouton in _boutons_transmetteur:
		bouton.queue_free()
	_boutons_transmetteur.clear()
	for i in description.transmetteur.size():
		var position_transmetteur := description.transmetteur[i]
		var bouton := _bouton(position_transmetteur.libelle)
		bouton.alignment = HORIZONTAL_ALIGNMENT_LEFT
		bouton.pressed.connect(regime_a.bind(position_transmetteur.regime))
		var regime := _etiquette(Unites.texte_regime(position_transmetteur.regime), &"Legende")
		regime.mouse_filter = Control.MOUSE_FILTER_IGNORE
		regime.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		regime.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		bouton.add_child(regime)
		regime.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		regime.offset_right = -10.0
		_boutons_transmetteur.append(bouton)
		_boite_transmetteur.add_child(bouton)
		_boite_transmetteur.move_child(bouton, 0)   # la position la plus forte en haut
	_rafraichir()


## Session établie (true) ou non : commandes actives ou grisées.
func activer(actif: bool) -> void:
	_actif = actif
	if not actif:
		_oublier_session()
		_barre_a_envoyer = false
		_regime_a_envoyer = false
	_rafraichir()


## État publié : pause et accélération ; ordres publiés repris à l'ouverture de session, puis quand
## ils sont à jour des actions de ce poste (_ordres_publies_a_jour).
func afficher_etat(etat: Protocole.Etat, etat_navire: Protocole.EtatNavire) -> void:
	_pause = etat.pause
	_acceleration = etat.acceleration
	_dernier_pas = etat.pas
	if etat.pause:
		_pas_pause = etat.pas
	if etat_navire != null and (not _synchronise or _ordres_publies_a_jour(etat)):
		_barre = rad_to_deg(etat_navire.barre_ordonnee)
		_regime = etat_navire.regime_ordonne
		_synchronise = true
	_rafraichir()


## Accusé du serveur : les valeurs retenues (bornées) du dernier envoi remplacent les valeurs voulues,
## sauf si ce poste en a changé depuis.
func recevoir_accuse(accuse: Protocole.Accuse) -> void:
	if accuse.id != _dernier_id:
		return
	if accuse.ordres.has("barre") and not _barre_a_envoyer:
		_barre = rad_to_deg(float(accuse.ordres["barre"]))
	if accuse.ordres.has("regime") and not _regime_a_envoyer:
		_regime = float(accuse.ordres["regime"])
	_rafraichir()


## Barre changée de `pas` degrés (> 0 : vers tribord), à partir du degré entier le plus proche.
func barre_de(pas: float) -> void:
	barre_a(roundf(_barre) + pas)


## Barre à `degres` (> 0 : tribord), bornée à ±barre_max.
func barre_a(degres: float) -> void:
	if not _commande_permise("barre"):
		_rafraichir()
		return
	var barre_max := rad_to_deg(_description.barre_max)
	_barre = clampf(degres, -barre_max, barre_max)
	_barre_a_envoyer = true
	_action()


## Transmetteur à la position voisine : sens > 0 vers la marche avant la plus forte, sens < 0 vers Stop.
func transmetteur(sens: int) -> void:
	if not _commande_permise("regime") or _description.transmetteur.is_empty():
		return
	var positions := _description.transmetteur
	if sens > 0:
		for position_transmetteur in positions:
			if position_transmetteur.regime > _regime + TOLERANCE_REGIME:
				regime_a(position_transmetteur.regime)
				return
	elif sens < 0:
		for i in range(positions.size() - 1, -1, -1):
			if positions[i].regime < _regime - TOLERANCE_REGIME:
				regime_a(positions[i].regime)
				return


## Régime à `regime` tr/s, borné à [regime_min, regime_max].
func regime_a(regime: float) -> void:
	if not _commande_permise("regime"):
		return
	_regime = clampf(regime, _description.regime_min, _description.regime_max)
	_regime_a_envoyer = true
	_action()


## Pause ou reprise de la simulation.
func basculer_pause() -> void:
	if not _actif or client == null:
		return
	var voulue := not _pause_affichee()
	if client.regler_simulation(voulue) >= 0:
		_pause_demandee = voulue
		_pause_demandee_ms = Time.get_ticks_msec()
	_rafraichir()


## Accélération de la simulation (×1 à ×20).
func regler_acceleration(valeur: float) -> void:
	if not _actif or client == null:
		return
	if client.regler_simulation(null, valeur) >= 0:
		_acceleration_demandee = valeur
		_acceleration_demandee_ms = Time.get_ticks_msec()
	_rafraichir()


# --- Envoi ---------------------------------------------------------------------------------------------

func _commande_permise(nom: String) -> bool:
	return _actif and client != null and _description != null and _description.commandes.has(nom)


func _action() -> void:
	_derniere_action_ms = Time.get_ticks_msec()
	_pas_derniere_action = _dernier_pas
	if Time.get_ticks_msec() >= _prochain_envoi_ms:
		_envoyer()
	_rafraichir()


## Vrai si les ordres publiés peuvent remplacer les valeurs voulues ici : rien à envoyer, aucune action
## locale depuis DELAI_SYNCHRONISATION s, simulation en marche, et au moins un pas calculé depuis la
## dernière action et depuis la dernière pause (les ordres reçus entre-temps sont alors appliqués).
func _ordres_publies_a_jour(etat: Protocole.Etat) -> bool:
	return not _barre_a_envoyer and not _regime_a_envoyer \
			and Time.get_ticks_msec() - _derniere_action_ms > DELAI_SYNCHRONISATION * 1000.0 \
			and not etat.pause and etat.pas > _pas_derniere_action and etat.pas > _pas_pause


## Nouvelle session ou fin de session : les ordres publiés seront repris au premier état, et les pas
## retenus, propres à la session (un autre serveur recompte depuis 0), sont oubliés.
func _oublier_session() -> void:
	_synchronise = false
	_dernier_pas = -1
	_pas_derniere_action = -1
	_pas_pause = -1


func _envoyer() -> void:
	var ordres := {}
	if _barre_a_envoyer:
		ordres["barre"] = deg_to_rad(_barre)
	if _regime_a_envoyer:
		ordres["regime"] = _regime
	_barre_a_envoyer = false
	_regime_a_envoyer = false
	if client == null or _description == null:
		return
	var id := client.envoyer_ordres(_description.nom, ordres)
	if id >= 0:
		_dernier_id = id
		_prochain_envoi_ms = Time.get_ticks_msec() + roundi(PERIODE_ENVOI * 1000.0)


func _pause_affichee() -> bool:
	if Time.get_ticks_msec() - _pause_demandee_ms < DELAI_DEMANDE * 1000.0:
		return _pause_demandee
	return _pause


func _acceleration_affichee() -> float:
	if Time.get_ticks_msec() - _acceleration_demandee_ms < DELAI_DEMANDE * 1000.0:
		return _acceleration_demandee
	return _acceleration


# --- Affichage ------------------------------------------------------------------------------------------

func _rafraichir() -> void:
	if _texte_barre == null:
		return
	var avec_navire := _actif and _description != null
	var barre_permise := avec_navire and _description.commandes.has("barre")
	var regime_permis := avec_navire and _description.commandes.has("regime")
	_curseur_barre.editable = barre_permise
	for bouton in _boutons_barre:
		bouton.disabled = not barre_permise
	_curseur_barre.set_value_no_signal(_barre)
	_ecrire(_texte_barre, Unites.texte_barre(deg_to_rad(_barre)) if avec_navire else "--,-°")
	var couleur_barre := Habillage.TEXTE_FORT
	if absf(_barre) >= 0.05:
		couleur_barre = Habillage.TRIBORD if _barre > 0.0 else Habillage.BABORD
	_colorer(_texte_barre, couleur_barre if avec_navire else Habillage.TEXTE_ATTENUE)

	var sur_une_position := false
	if _description != null:
		for i in _boutons_transmetteur.size():
			var allume := avec_navire and absf(_description.transmetteur[i].regime - _regime) <= TOLERANCE_REGIME
			sur_une_position = sur_une_position or allume
			_boutons_transmetteur[i].disabled = not regime_permis
			_boutons_transmetteur[i].theme_type_variation = &"BoutonActif" if allume else &""
	var texte_regime := "↑ ↓   "
	if avec_navire:
		texte_regime += ("ordre " if sur_une_position else "hors position ") + Unites.texte_regime(_regime)
	_ecrire(_texte_regime, texte_regime)
	_colorer(_texte_regime, Habillage.AVERTISSEMENT if avec_navire and not sur_une_position else Habillage.TEXTE_ATTENUE)

	var en_pause := _pause_affichee()
	_bouton_pause.disabled = not _actif
	_bouton_pause.text = "EN PAUSE (P)" if en_pause and _actif else "Pause (P)"
	_bouton_pause.theme_type_variation = &"BoutonPause" if en_pause and _actif else &""
	var acceleration := _acceleration_affichee()
	for i in ACCELERATIONS.size():
		_boutons_acceleration[i].disabled = not _actif
		var choisie := _actif and absf(ACCELERATIONS[i] - acceleration) < 1e-6
		_boutons_acceleration[i].theme_type_variation = &"BoutonActif" if choisie else &""


# --- Construction ---------------------------------------------------------------------------------------

func _titre(texte: String, touches: String) -> HBoxContainer:
	var ligne := HBoxContainer.new()
	ligne.add_child(_etiquette(texte, &"Titre"))
	var aide := _etiquette(touches, &"Legende")
	aide.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	aide.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	ligne.add_child(aide)
	return ligne


func _case() -> VBoxContainer:
	var boite := PanelContainer.new()
	boite.theme_type_variation = &"Case"
	add_child(boite)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 5)
	boite.add_child(colonne)
	return colonne


func _etiquette(texte: String, variation: StringName) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = variation
	return etiquette


func _bouton(texte: String) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return bouton


## Couleur du texte d'une étiquette, changée seulement si elle diffère (chaque changement la redessine).
static func _colorer(etiquette: Label, couleur: Color) -> void:
	if etiquette.get_theme_color("font_color") != couleur:
		etiquette.add_theme_color_override("font_color", couleur)


static func _ecrire(etiquette: Label, texte: String) -> void:
	if etiquette.text != texte:
		etiquette.text = texte
