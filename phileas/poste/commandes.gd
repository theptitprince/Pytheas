# ETDEL © 2026 — commandes du poste : barre, transmetteurs d'ordres, propulseurs, pause et accélération
#
# Barre : ±barre_max du navire (message navires), curseur au degré, boutons −5, −1, 0, +1, +5 ;
# δ > 0 à tribord (§ 4.7). Transmetteur : une position par entrée du message navires, de la plus
# forte (en haut) à Stop ; le régime ordonné peut tomber entre deux positions (régime imposé par le
# scénario, ordre d'un autre poste) : aucune n'est alors allumée, le titre l'écrit (« hors position »)
# et ↑ et ↓ vont à la position voisine.
# Navire à plusieurs lignes d'arbres (0.5.0 : hélices nommées dans le message navires et commandes regime_<nom>) :
# une colonne de boutons par ligne, bâbord à gauche et tribord à droite, de part et d'autre des positions (communes
# aux lignes) ; un bouton de ligne donne la position à cette ligne, le bouton de la position la donne à toutes ;
# régime voulu de chaque ligne en tête de sa colonne (orange hors position), touches des lignes dans le titre.
# ↑ et ↓ (transmetteur) portent chaque ligne au cran voisin du sien ; transmetteur_ligne en porte une seule. Un
# ordre qui donne le même régime à toutes les lignes part en « regime » (le serveur le développe), sinon en
# regime_<nom> pour les lignes changées.
# Propulseurs latéraux (0.5.0 : commandes propulseur_<nom>) : fraction du régime maximal de −1 à +1, > 0 pousse
# l'étrave sur tribord ; curseur par crans de 10 % entre les boutons −10 et +10, bouton 0. propulseur_de déplace
# d'un cran tous les propulseurs d'étrave (x > 0) à partir du cran le plus proche. Un navire sans hélice nommée ni
# propulseur garde exactement le panneau de la 0.4.0.
# Marche arrière : J4 (regime_min = 0 en J1b). Simulation : pause, accélération ×1 à ×20.
# Le clavier est traité par le poste, qui appelle barre_de, barre_a, transmetteur, transmetteur_ligne,
# propulseur_de, propulseur_zero, basculer_pause et regler_acceleration ; aucun contrôle ne prend le focus. Les
# rappels de touches des titres sont ceux de la table des touches (regler_aides, posés par le poste).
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
const PAS_PROPULSEUR := 0.1            # cran du propulseur : 10 % de son régime maximal
const TOLERANCE_PROPULSEUR := 1e-6

## Rappels de touches des titres, ceux de la 0.4.0 par défaut (le poste les remplace par ceux de sa table).
const AIDES_DEFAUT := {
	"barre": "← →  1°   Maj  5°   0  zéro",
	"transmetteur": "↑ ↓",
	"babord": "R F",
	"tribord": "U J",
	"propulseur": "G H  10 %   B  zéro",
	"simulation": "P ou Espace  pause   1 à 5  ×1 à ×20",
	"pause": "P",
}

## Client réseau de la session (posé par le poste).
var client: ClientPytheas = null

var _description: Protocole.DescriptionNavire = null
var _actif := false
var _synchronise := false
var _barre := 0.0                      # degrés, barre voulue
var _regimes := PackedFloat64Array([0.0])   # tr/s, régime voulu de chaque ligne commandée
var _propulseurs := PackedFloat64Array()    # fraction voulue de chaque propulseur commandé
var _propulseurs_commandes: Array[Protocole.Propulseur] = []
var _barre_a_envoyer := false
var _regimes_a_envoyer: Array[bool] = [false]
var _propulseurs_a_envoyer: Array[bool] = []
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
var _aides := AIDES_DEFAUT.duplicate()

var _aide_barre: Label
var _texte_barre: Label
var _curseur_barre: HSlider
var _boutons_barre: Array[Button] = []
var _titre_transmetteur: Label
var _boite_transmetteur: VBoxContainer
var _boutons_transmetteur: Array[Button] = []   # même ordre que _description.transmetteur
var _texte_regime: Label
var _grille_lignes: GridContainer               # plusieurs lignes d'arbres
var _boutons_lignes: Array = []                 # [ligne][position] : Button
var _boutons_positions: Array[Button] = []      # bouton central de chaque position (toutes les lignes)
var _regimes_lignes: Array[Label] = []          # régime voulu de chaque ligne, en tête de sa colonne
var _section_propulseurs: VBoxContainer
var _aide_propulseurs: Label
var _curseurs_propulseurs: Array[HSlider] = []
var _textes_propulseurs: Array[Label] = []
var _boutons_propulseurs: Array[Button] = []
var _aide_simulation: Label
var _bouton_pause: Button
var _boutons_acceleration: Array[Button] = []


func _ready() -> void:
	add_theme_constant_override("separation", 5)

	# Barre : curseur et valeur voulue, puis boutons.
	var titre_barre := _titre("BARRE", _aides["barre"])
	_aide_barre = titre_barre.get_child(1) as Label
	add_child(titre_barre)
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

	# Transmetteur : une position par ligne, la plus forte en haut ; régime voulu dans le titre. Plusieurs lignes
	# d'arbres : grille (bâbord, position, tribord), construite avec le navire.
	var titre_transmetteur := _titre("TRANSMETTEUR", "")
	_titre_transmetteur = titre_transmetteur.get_child(0) as Label
	_texte_regime = titre_transmetteur.get_child(1) as Label
	add_child(titre_transmetteur)
	var case_transmetteur := _case()
	_boite_transmetteur = VBoxContainer.new()
	_boite_transmetteur.add_theme_constant_override("separation", 3)
	case_transmetteur.add_child(_boite_transmetteur)
	_grille_lignes = GridContainer.new()
	_grille_lignes.columns = 3
	_grille_lignes.add_theme_constant_override("h_separation", 4)
	_grille_lignes.add_theme_constant_override("v_separation", 3)
	_grille_lignes.visible = false
	case_transmetteur.add_child(_grille_lignes)

	# Propulseurs latéraux : construits avec le navire, absents sinon.
	_section_propulseurs = VBoxContainer.new()
	_section_propulseurs.add_theme_constant_override("separation", 5)
	_section_propulseurs.visible = false
	add_child(_section_propulseurs)

	# Simulation : pause et accélérations sur une ligne.
	var titre_simulation := _titre("SIMULATION", _aides["simulation"])
	_aide_simulation = titre_simulation.get_child(1) as Label
	add_child(titre_simulation)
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
	if _a_envoyer() and Time.get_ticks_msec() >= _prochain_envoi_ms:
		_envoyer()


# --- Interface du poste -----------------------------------------------------------------------------

## Navire joué : bornes de la barre, positions du transmetteur, lignes d'arbres et propulseurs commandés.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_description = description
	_oublier_session()
	var barre_max := rad_to_deg(description.barre_max)
	_curseur_barre.set_block_signals(true)   # changer les bornes ne doit pas donner d'ordre
	_curseur_barre.min_value = -barre_max
	_curseur_barre.max_value = barre_max
	_curseur_barre.tick_count = floori(2.0 * barre_max / 5.0) + 1
	_curseur_barre.set_block_signals(false)
	var lignes := nombre_lignes()
	_regimes.resize(lignes)
	_regimes.fill(0.0)
	_regimes_a_envoyer.resize(lignes)
	_regimes_a_envoyer.fill(false)
	_propulseurs_commandes.clear()
	for propulseur in description.propulseurs:
		if description.commandes.has(Protocole.PREFIXE_PROPULSEUR + propulseur.nom):
			_propulseurs_commandes.append(propulseur)
	_propulseurs.resize(_propulseurs_commandes.size())
	_propulseurs.fill(0.0)
	_propulseurs_a_envoyer.resize(_propulseurs_commandes.size())
	_propulseurs_a_envoyer.fill(false)
	_construire_transmetteur()
	_construire_propulseurs()
	_rafraichir()


## Lignes d'arbres commandées séparément : une par hélice nommée quand le navire en a plusieurs et accepte
## regime_<nom> pour chacune ; une seule sinon (commande regime, comme en 0.4.0).
func nombre_lignes() -> int:
	if _description == null or _description.helices.size() < 2:
		return 1
	for helice in _description.helices:
		if not _description.commandes.has(Protocole.PREFIXE_REGIME + helice.nom):
			return 1
	return _description.helices.size()


## Session établie (true) ou non : commandes actives ou grisées.
func activer(actif: bool) -> void:
	_actif = actif
	if not actif:
		_oublier_session()
		_barre_a_envoyer = false
		_regimes_a_envoyer.fill(false)
		_propulseurs_a_envoyer.fill(false)
	_rafraichir()


## Rappels de touches des titres (clés de AIDES_DEFAUT), tirés de la table des touches par le poste.
func regler_aides(aides: Dictionary) -> void:
	for cle: String in aides:
		_aides[cle] = aides[cle]
	if _aide_barre == null:
		return
	_ecrire(_aide_barre, _aides["barre"])
	_ecrire(_aide_simulation, _aides["simulation"])
	if _aide_propulseurs != null:
		_ecrire(_aide_propulseurs, _aides["propulseur"])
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
		var lignes := _regimes.size()
		for i in lignes:
			_regimes[i] = etat_navire.regimes_ordonnes[i] \
					if lignes > 1 and etat_navire.regimes_ordonnes.size() == lignes else etat_navire.regime_ordonne
		for i in _propulseurs_commandes.size():
			var publie := etat_navire.propulseur(_propulseurs_commandes[i].nom)
			if publie != null:
				_propulseurs[i] = publie.ordre
		_synchronise = true
	_rafraichir()


## Accusé du serveur : les valeurs retenues (bornées) du dernier envoi remplacent les valeurs voulues,
## sauf si ce poste en a changé depuis.
func recevoir_accuse(accuse: Protocole.Accuse) -> void:
	if accuse.id != _dernier_id:
		return
	if accuse.ordres.has(Protocole.COMMANDE_BARRE) and not _barre_a_envoyer:
		_barre = rad_to_deg(float(accuse.ordres[Protocole.COMMANDE_BARRE]))
	for i in _regimes.size():
		if _regimes_a_envoyer[i]:
			continue
		var nom := commande_ligne(i)
		if accuse.ordres.has(nom):
			_regimes[i] = float(accuse.ordres[nom])
		elif accuse.ordres.has(Protocole.COMMANDE_REGIME):
			_regimes[i] = float(accuse.ordres[Protocole.COMMANDE_REGIME])
	for i in _propulseurs_commandes.size():
		var nom := Protocole.PREFIXE_PROPULSEUR + _propulseurs_commandes[i].nom
		if accuse.ordres.has(nom) and not _propulseurs_a_envoyer[i]:
			_propulseurs[i] = float(accuse.ordres[nom])
	_rafraichir()


## Barre changée de `pas` degrés (> 0 : vers tribord), à partir du degré entier le plus proche.
func barre_de(pas: float) -> void:
	barre_a(roundf(_barre) + pas)


## Barre à `degres` (> 0 : tribord), bornée à ±barre_max.
func barre_a(degres: float) -> void:
	if not _commande_permise(Protocole.COMMANDE_BARRE):
		_rafraichir()
		return
	var barre_max := rad_to_deg(_description.barre_max)
	_barre = clampf(degres, -barre_max, barre_max)
	_barre_a_envoyer = true
	_action()


## Toutes les lignes au cran voisin de celui de chacune : sens > 0 vers la marche avant la plus forte, sens < 0
## vers Stop. Une ligne déjà au bout ne bouge pas.
func transmetteur(sens: int) -> void:
	if not _lignes_permises() or _description.transmetteur.is_empty():
		return
	var change := false
	for i in _regimes.size():
		var voisin := _cran_voisin(_regimes[i], sens)
		if not is_nan(voisin):
			_regimes[i] = clampf(voisin, _description.regime_min, _description.regime_max)
			_regimes_a_envoyer[i] = true
			change = true
	if change:
		_action()


## Ligne `ligne` (0 : bâbord, 1 : tribord pour un bi-hélice) au cran voisin du sien.
func transmetteur_ligne(ligne: int, sens: int) -> void:
	if ligne < 0 or ligne >= _regimes.size() or nombre_lignes() < 2 or not _lignes_permises() \
			or _description.transmetteur.is_empty():
		return
	var voisin := _cran_voisin(_regimes[ligne], sens)
	if not is_nan(voisin):
		regime_ligne_a(ligne, voisin)


## Régime `regime` tr/s à toutes les lignes, borné à [regime_min, regime_max].
func regime_a(regime: float) -> void:
	if not _lignes_permises():
		return
	for i in _regimes.size():
		_regimes[i] = clampf(regime, _description.regime_min, _description.regime_max)
		_regimes_a_envoyer[i] = true
	_action()


## Régime `regime` tr/s à la ligne `ligne`, borné à [regime_min, regime_max].
func regime_ligne_a(ligne: int, regime: float) -> void:
	if ligne < 0 or ligne >= _regimes.size() or not _lignes_permises():
		return
	_regimes[ligne] = clampf(regime, _description.regime_min, _description.regime_max)
	_regimes_a_envoyer[ligne] = true
	_action()


## Propulseurs d'étrave (x > 0) déplacés d'un cran de PAS_PROPULSEUR (> 0 : l'étrave vers tribord), à partir du
## cran le plus proche de leur ordre.
func propulseur_de(sens: float) -> void:
	for i in _propulseurs_commandes.size():
		if _propulseurs_commandes[i].x > 0.0:
			propulseur_a(i, roundf(_propulseurs[i] / PAS_PROPULSEUR) * PAS_PROPULSEUR + signf(sens) * PAS_PROPULSEUR)


## Propulseurs d'étrave (x > 0) à zéro.
func propulseur_zero() -> void:
	for i in _propulseurs_commandes.size():
		if _propulseurs_commandes[i].x > 0.0:
			propulseur_a(i, 0.0)


## Propulseur `indice` (ordre des propulseurs commandés) à `fraction` du régime maximal, bornée à [−1, 1] et
## arrondie au cran.
func propulseur_a(indice: int, fraction: float) -> void:
	if indice < 0 or indice >= _propulseurs_commandes.size() or not _actif or client == null:
		_rafraichir()
		return
	var borne := Protocole.ORDRE_PROPULSEUR_MAX
	_propulseurs[indice] = clampf(roundf(fraction / PAS_PROPULSEUR) * PAS_PROPULSEUR, -borne, borne) + 0.0
	_propulseurs_a_envoyer[indice] = true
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


# --- Valeurs voulues (pupitre vu du haut) --------------------------------------------------------------

## Vrai si la session est établie avec un navire décrit.
func actif() -> bool:
	return _actif and _description != null


## Barre voulue (degrés, > 0 : tribord).
func barre_voulue() -> float:
	return _barre


## Régime voulu de la ligne `ligne` (tr/s).
func regime_voulu(ligne: int) -> float:
	return _regimes[ligne] if ligne >= 0 and ligne < _regimes.size() else NAN


## Propulseurs commandés, dans l'ordre du navire.
func propulseurs_commandes() -> Array[Protocole.Propulseur]:
	return _propulseurs_commandes


## Ordre voulu du propulseur `indice` (fraction de −1 à +1).
func propulseur_voulu(indice: int) -> float:
	return _propulseurs[indice] if indice >= 0 and indice < _propulseurs.size() else NAN


## Ligne d'arbres de l'hélice `nom` ; à défaut, la première pour « babord », la dernière sinon.
func ligne(nom: String) -> int:
	if _description != null and nombre_lignes() > 1:
		for i in _description.helices.size():
			if _description.helices[i].nom == nom:
				return i
	return 0 if nom == "babord" else nombre_lignes() - 1


## Commande d'une ligne : regime_<nom> pour un navire à plusieurs lignes, regime sinon.
func commande_ligne(ligne: int) -> String:
	if nombre_lignes() > 1:
		return Protocole.PREFIXE_REGIME + _description.helices[ligne].nom
	return Protocole.COMMANDE_REGIME


## Nom affiché d'un propulseur : « d'étrave » pour « etrave », « d'étrave 2 » pour « etrave_2 », sinon son nom.
static func nom_propulseur(nom: String) -> String:
	if nom == "etrave":
		return "d'étrave"
	if nom.begins_with("etrave_"):
		return "d'étrave " + nom.substr(7)
	return nom.replace("_", " ").replace("arriere", "arrière")


## Ligne d'arbres affichée : « Bd » et « Td » pour babord et tribord, sinon le nom.
static func nom_ligne(nom: String) -> String:
	match nom:
		"babord":
			return "Bd"
		"tribord":
			return "Td"
	return nom.capitalize()


# --- Envoi ---------------------------------------------------------------------------------------------

func _commande_permise(nom: String) -> bool:
	return _actif and client != null and _description != null and _description.commandes.has(nom)


func _lignes_permises() -> bool:
	if not _actif or client == null or _description == null:
		return false
	return _description.commandes.has(Protocole.COMMANDE_REGIME) or nombre_lignes() > 1


func _a_envoyer() -> bool:
	return _barre_a_envoyer or _regimes_a_envoyer.has(true) or _propulseurs_a_envoyer.has(true)


## Cran voisin de `regime` : le premier au-dessus (sens > 0) ou au-dessous (sens < 0) ; NAN s'il n'y en a pas.
func _cran_voisin(regime: float, sens: int) -> float:
	var positions := _description.transmetteur
	if sens > 0:
		for position_transmetteur in positions:
			if position_transmetteur.regime > regime + TOLERANCE_REGIME:
				return position_transmetteur.regime
	elif sens < 0:
		for i in range(positions.size() - 1, -1, -1):
			if positions[i].regime < regime - TOLERANCE_REGIME:
				return positions[i].regime
	return NAN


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
	return not _a_envoyer() \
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
		ordres[Protocole.COMMANDE_BARRE] = deg_to_rad(_barre)
	var lignes: Array[int] = []
	for i in _regimes.size():
		if _regimes_a_envoyer[i]:
			lignes.append(i)
	var toutes_egales := lignes.size() == _regimes.size()
	for i in lignes:
		toutes_egales = toutes_egales and _regimes[i] == _regimes[0]
	if toutes_egales and _description != null and _description.commandes.has(Protocole.COMMANDE_REGIME):
		ordres[Protocole.COMMANDE_REGIME] = _regimes[0]
	else:
		for i in lignes:
			ordres[commande_ligne(i)] = _regimes[i]
	for i in _propulseurs_commandes.size():
		if _propulseurs_a_envoyer[i]:
			ordres[Protocole.PREFIXE_PROPULSEUR + _propulseurs_commandes[i].nom] = _propulseurs[i]
	_barre_a_envoyer = false
	_regimes_a_envoyer.fill(false)
	_propulseurs_a_envoyer.fill(false)
	if client == null or _description == null or ordres.is_empty():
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


# --- Construction selon le navire -------------------------------------------------------------------------

## Boutons du transmetteur : une colonne (une ligne d'arbres, comme en 0.4.0), ou la grille bâbord, position,
## tribord (plusieurs lignes, rangées de la plus forte position en haut, régimes voulus en bas).
func _construire_transmetteur() -> void:
	for bouton in _boutons_transmetteur:
		bouton.queue_free()
	_boutons_transmetteur.clear()
	for enfant in _grille_lignes.get_children():
		enfant.queue_free()
	_boutons_lignes.clear()
	_boutons_positions.clear()
	_regimes_lignes.clear()
	var lignes := nombre_lignes()
	_boite_transmetteur.visible = lignes == 1
	_grille_lignes.visible = lignes > 1
	_grille_lignes.columns = lignes + 1
	_ecrire(_titre_transmetteur, "TRANSMETTEUR" if lignes == 1 else "TRANSMETTEURS")
	if lignes == 1:
		for i in _description.transmetteur.size():
			var position_transmetteur := _description.transmetteur[i]
			var bouton := _bouton_position(position_transmetteur)
			bouton.pressed.connect(regime_a.bind(position_transmetteur.regime))
			_boutons_transmetteur.append(bouton)
			_boite_transmetteur.add_child(bouton)
			_boite_transmetteur.move_child(bouton, 0)   # la position la plus forte en haut
		return
	# Plusieurs lignes : colonne de la première ligne, positions, puis les autres lignes (bâbord, positions,
	# tribord pour un bi-hélice) ; en tête, le régime voulu de chaque ligne.
	for ligne in lignes:
		_boutons_lignes.append([])
	var colonnes := _colonnes_grille(lignes)
	for colonne: int in colonnes:
		if colonne < 0:
			var legende := _etiquette("régime voulu, tr/min", &"Legende")
			legende.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			legende.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			_grille_lignes.add_child(legende)
			continue
		var regime := _etiquette("", &"ValeurMoyenne")
		regime.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_grille_lignes.add_child(regime)
		_regimes_lignes.append(regime)
	for i in range(_description.transmetteur.size() - 1, -1, -1):
		var position_transmetteur := _description.transmetteur[i]
		for colonne: int in colonnes:
			if colonne < 0:
				var centre := _bouton_position(position_transmetteur, false)
				centre.tooltip_text = "Toutes les lignes : " + position_transmetteur.libelle
				centre.pressed.connect(regime_a.bind(position_transmetteur.regime))
				_grille_lignes.add_child(centre)
				_boutons_positions.append(centre)
				continue
			var bouton := _bouton(nom_ligne(_description.helices[colonne].nom))
			bouton.size_flags_horizontal = Control.SIZE_FILL
			bouton.custom_minimum_size = Vector2(56.0, 0.0)
			bouton.add_theme_color_override("font_color", _couleur_ligne(colonne))
			bouton.tooltip_text = "Ligne %s : %s" % [nom_ligne(_description.helices[colonne].nom),
					position_transmetteur.libelle]
			bouton.pressed.connect(regime_ligne_a.bind(colonne, position_transmetteur.regime))
			_grille_lignes.add_child(bouton)
			(_boutons_lignes[colonne] as Array).append(bouton)
	_boutons_positions.reverse()
	for ligne in lignes:
		(_boutons_lignes[ligne] as Array).reverse()   # même ordre que _description.transmetteur


## Colonnes de la grille : la première ligne, les positions (−1), puis les autres lignes.
static func _colonnes_grille(lignes: int) -> Array[int]:
	var colonnes: Array[int] = [0, -1]
	for ligne in range(1, lignes):
		colonnes.append(ligne)
	return colonnes


## Bouton d'une position du transmetteur : libellé à gauche, régime à droite (sans son unité dans la grille de
## plusieurs lignes, où elle est en tête et où la colonne est plus étroite).
func _bouton_position(position_transmetteur: Protocole.PositionTransmetteur, avec_unite := true) -> Button:
	var bouton := _bouton(position_transmetteur.libelle)
	bouton.alignment = HORIZONTAL_ALIGNMENT_LEFT
	var texte := Unites.texte_regime(position_transmetteur.regime) if avec_unite 			else Unites.nombre(Unites.tours_par_minute(position_transmetteur.regime), 1)
	var regime := _etiquette(texte, &"Legende")
	regime.mouse_filter = Control.MOUSE_FILTER_IGNORE
	regime.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	regime.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	bouton.add_child(regime)
	regime.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	regime.offset_right = -10.0
	return bouton


## Propulseurs commandés : titre, curseur par crans de 10 %, boutons −10, 0, +10, ordre voulu.
func _construire_propulseurs() -> void:
	for enfant in _section_propulseurs.get_children():
		enfant.queue_free()
	_curseurs_propulseurs.clear()
	_textes_propulseurs.clear()
	_boutons_propulseurs.clear()
	_aide_propulseurs = null
	_section_propulseurs.visible = not _propulseurs_commandes.is_empty()
	for i in _propulseurs_commandes.size():
		var propulseur := _propulseurs_commandes[i]
		var titre := _titre("PROPULSEUR " + nom_propulseur(propulseur.nom).to_upper(),
				_aides["propulseur"] if propulseur.x > 0.0 else "")
		if propulseur.x > 0.0 and _aide_propulseurs == null:
			_aide_propulseurs = titre.get_child(1) as Label
		_section_propulseurs.add_child(titre)
		var boite := PanelContainer.new()
		boite.theme_type_variation = &"Case"
		_section_propulseurs.add_child(boite)
		var colonne := VBoxContainer.new()
		colonne.add_theme_constant_override("separation", 5)
		boite.add_child(colonne)
		var glissiere := HBoxContainer.new()
		glissiere.add_theme_constant_override("separation", 6)
		colonne.add_child(glissiere)
		var boutons := {}
		for pas: float in [-1.0, 0.0, 1.0]:
			var bouton := _bouton("0" if pas == 0.0 else ("−10" if pas < 0.0 else "+10"))
			bouton.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			bouton.custom_minimum_size = Vector2(46.0 if pas != 0.0 else 34.0, 0.0)
			if pas != 0.0:
				bouton.add_theme_color_override("font_color", Habillage.TRIBORD if pas > 0.0 else Habillage.BABORD)
				bouton.tooltip_text = "10 %% vers %s" % ("tribord" if pas > 0.0 else "bâbord")
				bouton.pressed.connect(func() -> void:
					propulseur_a(i, roundf(_propulseurs[i] / PAS_PROPULSEUR) * PAS_PROPULSEUR + pas * PAS_PROPULSEUR))
			else:
				bouton.tooltip_text = "Propulseur à zéro"
				bouton.pressed.connect(propulseur_a.bind(i, 0.0))
			boutons[pas] = bouton
			_boutons_propulseurs.append(bouton)
		glissiere.add_child(boutons[-1.0])
		var curseur := HSlider.new()
		curseur.focus_mode = Control.FOCUS_NONE
		curseur.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		curseur.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		curseur.min_value = -100.0
		curseur.max_value = 100.0
		curseur.step = PAS_PROPULSEUR * 100.0
		curseur.tick_count = 21
		curseur.ticks_on_borders = true
		curseur.value_changed.connect(func(valeur: float) -> void: propulseur_a(i, valeur / 100.0))
		glissiere.add_child(curseur)
		_curseurs_propulseurs.append(curseur)
		glissiere.add_child(boutons[1.0])
		glissiere.add_child(boutons[0.0])
		var texte := _etiquette("", &"ValeurMoyenne")
		texte.custom_minimum_size = Vector2(84.0, 0.0)
		texte.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		glissiere.add_child(texte)
		_textes_propulseurs.append(texte)


## Rappel des touches de la ligne : « R F Bd » (touches de la table pour babord et tribord).
func _texte_aide_ligne(ligne: int) -> String:
	if _description == null or ligne >= _description.helices.size():
		return ""
	var nom := _description.helices[ligne].nom
	var touches := str(_aides.get(nom, ""))
	return "" if touches.is_empty() else touches + " " + nom_ligne(nom)


static func _couleur_ligne(ligne: int) -> Color:
	return Habillage.BABORD if ligne == 0 else (Habillage.TRIBORD if ligne == 1 else Habillage.TEXTE)


# --- Affichage ------------------------------------------------------------------------------------------

func _rafraichir() -> void:
	if _texte_barre == null:
		return
	var avec_navire := _actif and _description != null
	var barre_permise := avec_navire and _description.commandes.has(Protocole.COMMANDE_BARRE)
	var regime_permis := avec_navire and _lignes_permises()
	_curseur_barre.editable = barre_permise
	for bouton in _boutons_barre:
		bouton.disabled = not barre_permise
	_curseur_barre.set_value_no_signal(_barre)
	_ecrire(_texte_barre, Unites.texte_barre(deg_to_rad(_barre)) if avec_navire else "--,-°")
	var couleur_barre := Habillage.TEXTE_FORT
	if absf(_barre) >= 0.05:
		couleur_barre = Habillage.TRIBORD if _barre > 0.0 else Habillage.BABORD
	_colorer(_texte_barre, couleur_barre if avec_navire else Habillage.TEXTE_ATTENUE)

	if _boite_transmetteur.visible:
		_rafraichir_une_ligne(avec_navire, regime_permis)
	else:
		_rafraichir_lignes(avec_navire, regime_permis)
	_rafraichir_propulseurs(avec_navire)

	var en_pause := _pause_affichee()
	_bouton_pause.disabled = not _actif
	var touche_pause := str(_aides["pause"])
	var rappel := " (%s)" % touche_pause if not touche_pause.is_empty() else ""
	_bouton_pause.text = ("EN PAUSE" if en_pause and _actif else "Pause") + rappel
	_bouton_pause.theme_type_variation = &"BoutonPause" if en_pause and _actif else &""
	var acceleration := _acceleration_affichee()
	for i in ACCELERATIONS.size():
		_boutons_acceleration[i].disabled = not _actif
		var choisie := _actif and absf(ACCELERATIONS[i] - acceleration) < 1e-6
		_boutons_acceleration[i].theme_type_variation = &"BoutonActif" if choisie else &""


## Une ligne d'arbres : boutons du transmetteur, régime voulu dans le titre (0.4.0).
func _rafraichir_une_ligne(avec_navire: bool, regime_permis: bool) -> void:
	var sur_une_position := false
	if _description != null:
		for i in _boutons_transmetteur.size():
			var allume := avec_navire and absf(_description.transmetteur[i].regime - _regimes[0]) <= TOLERANCE_REGIME
			sur_une_position = sur_une_position or allume
			_boutons_transmetteur[i].disabled = not regime_permis
			_boutons_transmetteur[i].theme_type_variation = &"BoutonActif" if allume else &""
	var texte_regime := str(_aides["transmetteur"]) + "   "
	if avec_navire:
		texte_regime += ("ordre " if sur_une_position else "hors position ") + Unites.texte_regime(_regimes[0])
	_ecrire(_texte_regime, texte_regime)
	_colorer(_texte_regime, Habillage.AVERTISSEMENT if avec_navire and not sur_une_position else Habillage.TEXTE_ATTENUE)


## Plusieurs lignes : bouton de chaque ligne allumé à sa position, bouton central quand toutes y sont ; régime
## voulu de chaque ligne sous sa colonne (orange hors position).
func _rafraichir_lignes(avec_navire: bool, regime_permis: bool) -> void:
	for ligne in _boutons_lignes.size():
		var sur_une_position := false
		var boutons: Array = _boutons_lignes[ligne]
		for i in boutons.size():
			var allume := avec_navire and absf(_description.transmetteur[i].regime - _regimes[ligne]) <= TOLERANCE_REGIME
			sur_une_position = sur_une_position or allume
			(boutons[i] as Button).disabled = not regime_permis
			(boutons[i] as Button).theme_type_variation = &"BoutonActif" if allume else &""
		if ligne < _regimes_lignes.size():
			var texte := Unites.nombre(Unites.tours_par_minute(_regimes[ligne]), 1) if avec_navire else "--,-"
			_ecrire(_regimes_lignes[ligne], texte)
			_colorer(_regimes_lignes[ligne], (Habillage.TEXTE_FORT if sur_une_position else Habillage.AVERTISSEMENT)
					if avec_navire else Habillage.TEXTE_ATTENUE)
	for i in _boutons_positions.size():
		var toutes := avec_navire
		for ligne in _regimes.size():
			toutes = toutes and absf(_description.transmetteur[i].regime - _regimes[ligne]) <= TOLERANCE_REGIME
		_boutons_positions[i].disabled = not regime_permis
		_boutons_positions[i].theme_type_variation = &"BoutonActif" if toutes else &""
	var rappels := PackedStringArray()
	if not str(_aides["transmetteur"]).is_empty():
		rappels.append(str(_aides["transmetteur"]) + " toutes")
	for ligne in _regimes.size():
		var rappel := _texte_aide_ligne(ligne)
		if not rappel.is_empty():
			rappels.append(rappel)
	_ecrire(_texte_regime, "   ".join(rappels))
	_colorer(_texte_regime, Habillage.TEXTE_ATTENUE)


func _rafraichir_propulseurs(avec_navire: bool) -> void:
	for i in _curseurs_propulseurs.size():
		_curseurs_propulseurs[i].editable = avec_navire
		_curseurs_propulseurs[i].set_value_no_signal(_propulseurs[i] * 100.0)
		_ecrire(_textes_propulseurs[i], Unites.texte_propulseur(_propulseurs[i]) if avec_navire else "--- %")
		var couleur := Habillage.TEXTE_FORT
		if absf(_propulseurs[i]) >= 0.005:
			couleur = Habillage.TRIBORD if _propulseurs[i] > 0.0 else Habillage.BABORD
		_colorer(_textes_propulseurs[i], couleur if avec_navire else Habillage.TEXTE_ATTENUE)
	for bouton in _boutons_propulseurs:
		bouton.disabled = not avec_navire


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
