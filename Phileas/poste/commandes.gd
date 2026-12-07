# ETDEL © 2026 — commandes du poste : barre, transmetteurs d'ordres, propulseurs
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
# Pas variable (0.6.0 : commandes pas et pas_<nom>, positions du transmetteur avec leur pas) : les mêmes leviers
# ordonnent le pas de chaque ligne (fraction de P_D_max, affichée en %) au régime constant de la ligne ; « pas » pour
# toutes les lignes au même pas, pas_<nom> sinon ; un bouton « Drapeau » par ligne qui accepte drapeau_<nom> (ligne
# débrayée, hélice en drapeau : 1 ; embrayée : 0). Pas de position en arrière avant J4.
# Safrans nommés (0.6.0 : barres séparées, commandes barre_<nom>) : la barre commune (curseur, boutons, ← →) porte
# chaque safran du même pas ; une rangée par safran (curseur et valeur) le règle seul ; « séparées » s'affiche quand
# ils diffèrent. Un ordre qui donne la même barre à tous part en « barre » (développé par le serveur), sinon en
# barre_<nom> pour les safrans changés.
# Commande par groupe d'organes (ETDEL, 07/11/2026, remplace le poste aux commandes global et le couplage des safrans de la
# 0.15.1) : le serveur tient qui commande quoi (etat_commande, repris par afficher_commande) ; cette fenêtre ne donne que les
# ordres des groupes qu'elle tient (tient, tient_safran : rien ne part sinon, et leurs valeurs voulues suivent aussitôt les
# ordres publiés). Boutons lumineux (presser, posés par le pupitre près des organes) : machines, chaque safran, synchro,
# propulseurs. Un appui prend toujours la commande, rien ne bascule, on ne la rend pas : un bouton ne s'éteint que lorsqu'elle
# est prise ailleurs.
# Synchro (ETDEL, 07/11/2026, « fonctionnement à bord ») : locale à la fenêtre, comme au pupitre : SYNCHRO et le bouton du
# safran tribord s'excluent, ils disent où va la commande du safran tribord. SYNCHRO prend aussi le safran bâbord (les deux
# allumés), et le tribord suit la commande du bâbord : les deux safrans reçoivent la même valeur, chacun par son ordre, et le
# serveur n'en sait rien. Le bouton du tribord en sort, le bâbord reste allumé. Une autre fenêtre prend le bâbord : ici, le
# bouton du bâbord s'éteint, la synchro reste, et le cadran du bâbord commande le seul tribord. Une autre prend le tribord : la
# synchro cesse ici. Le pilote automatique commande toujours les safrans ensemble. Tout-en-un (par_groupe faux, défaut :
# exclusive sur son navire) : tous les groupes, seule la synchro change quelque chose.
# Propulseurs d'étrave (J6a, demande d'ETDEL : commande commune, jamais un propulseur seul) : un seul ordre, fraction
# du régime maximal de −1 à +1 au pour cent (> 0 pousse l'étrave sur tribord) ; curseur au pour cent entre les boutons
# −10 et +10, bouton 0 ; propulseur_de déplace l'ordre de 10 % (touches G H, molette, boutons) à partir de la dizaine
# la plus proche. Un navire à un propulseur l'envoie sous son nom (propulseur_<nom>) ; à deux propulseurs ou plus, en
# « propulseur » (ordre commun, que le serveur développe). 0.15.1 (demande d'ETDEL : « on devrait pouvoir choisir
# lesquels on veut (ils n'ont pas le même effet vu qu'ils ne sont pas placés au même endroit) ») : propulseurs en service
# au choix (propulseurs_choisis, masque de bits, à la place du nombre en service de J6a) : un bouton lumineux par
# propulseur, placé sur un petit plan de l'avant du navire (vu du dessus, étrave à droite, le plus avancé à droite ;
# éclairé : en service, sombre : arrêté ; pas de mot d'état), qui le met en service ou l'arrête ; touche N : combinaison
# suivante
# (masque + 1, en boucle de 0, aucun, à tous). L'ordre reste commun aux propulseurs en service ; il part avec chaque
# changement de choix (le serveur le reprend du premier propulseur en service, et le perd quand aucun ne l'est). Hors
# du mode de la machine qui les alimente (navires[].propulseurs_mode_requis : E-Flexer, mode manœuvre, générateurs
# attelés), boutons sombres et sans effet, curseur grisé (l'ordre commun reste réglable et enregistré, sans effet tant
# que la machine n'est pas dans ce mode). Un navire sans hélice nommée ni propulseur garde exactement le panneau de la
# 0.4.0, un navire à pas fixe sans safran nommé et à un propulseur celui de la 0.5.0.
# Marche arrière (J4) : le KVLCC2 garde ses crans (positions du transmetteur, en avant et en arrière, régimes négatifs
# en arrière ; bornes regime_min < 0 et regime_max). Les navires à plusieurs lignes d'arbres (ferries) ont des leviers
# continus, un par ligne, de −100 % (arrière toute) à +100 % (avant toute) par pas de 1 % (boutons −1 et +1, curseur,
# touches des transmetteurs, molette ; vers le haut : vers l'avant) : à pas fixe (ferry d'Hiroshima), le levier ordonne
# le régime de la ligne (regime_<nom>) en fraction de regime_max en avant et de −regime_min en arrière ; à pas variable
# (E-Flexer), machine à modes (mode_<nom> parmi les commandes) : pas_<nom> est la position du levier elle-même (de −1 à
# +1 ; le serveur en tire le pas en mode manœuvre, régime et pas par le combinateur en mode combiné) ; machine sans mode :
# pas_<nom> est le pas (fraction de P_D_max en avant, du pas arrière maximal pas_min en arrière). Sélecteur de mode
# (commande mode, mode_<nom> : MODE_COMBINE, MODE_MANOEUVRE) pour toutes les lignes ; le changement de mode part avec
# le levier de chaque ligne. Les crans du transmetteur ne servent plus aux leviers continus. J6a : plus de pause ni
# d'accélération à la cabine (la simulation appartient au poste instructeur) ; l'état publié (pause) reste lu pour la
# synchronisation des ordres.
# Molette (0.6.0, sens validé par ETDEL) : au-dessus d'une commande, un cran la règle comme le clavier (mêmes ordres,
# même bornage) ; vers le haut, la barre et le propulseur vers tribord, le levier de machine vers l'avant : barre 1°
# (Maj : 5°) sur la case de la barre, un safran seul sur sa rangée ; levier de machine d'un cran du transmetteur (pas
# fixe) ou de PAS_MOLETTE (pas variable) : toutes les lignes sur la case, une ligne sur sa colonne (boutons, levier
# voulu, drapeau) ; un propulseur seul sur sa rangée. Les curseurs ne se règlent plus eux-mêmes à la molette. Panneau
# trop haut pour la fenêtre (petits écrans) : il défile par sa barre de défilement ou hors des commandes ; un
# défilement en cours (dernier cran depuis moins de DELAI_DEFILEMENT, crans en butée compris) se poursuit quand une
# commande passe sous le pointeur, qui ne donne alors aucun ordre.
# Le clavier est traité par le poste, qui appelle barre_de, barre_a, barre_safran_de, transmetteur,
# transmetteur_ligne, basculer_drapeau, propulseur_de, propulseur_zero et en_service_suivant (0.15.1 : combinaison
# suivante des propulseurs en service) ; aucun contrôle ne
# prend le focus. Les rappels de touches des titres sont ceux de la table des
# touches (regler_aides, posés par le poste).
#
# Ordres : envoyés au plus 10 fois par seconde (PERIODE_ENVOI), les changements intermédiaires sont
# regroupés ; seules les commandes modifiées partent. Les valeurs affichées sur les commandes sont
# celles voulues ici ; elles reprennent les ordres publiés par le serveur à l'ouverture de session,
# puis dès que ce poste n'a rien changé depuis DELAI_SYNCHRONISATION s (ordres d'un autre poste,
# bornage du serveur), à condition qu'un pas ait été calculé depuis : le serveur applique les ordres
# au début du pas suivant (§ 4.8) ; en pause il les garde, et l'état publié montre encore les anciens,
# qui ne doivent pas effacer ceux de ce poste. Tout est désactivé tant que la session n'est pas établie. 0.13.2 : navire
# libéré par l'instructeur : valeurs voulues remises à zéro (remettre_a_zero), comme les ordres par le serveur.
class_name Commandes
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")

const PERIODE_ENVOI := 0.1             # s : 10 envois d'ordres par seconde au plus (contrat J1b § 3.6)
const DELAI_SYNCHRONISATION := 1.5     # s sans action locale avant de reprendre les ordres publiés
## Levier égal à une position du transmetteur : à 1e-6 tr/s près (régime), ou à 1e-6 de P_D_max près (pas).
const TOLERANCE_LEVIER := 1e-6
const PAS_PROPULSEUR := 0.1            # cran du propulseur (touches, boutons, molette) : 10 % de son régime maximal
const PAS_FIN_PROPULSEUR := 0.01       # J6a : résolution de l'ordre commun, au pour cent (curseur)
const TOLERANCE_PROPULSEUR := 1e-6
const TOLERANCE_BARRE := 1e-9          # degrés : safrans à la même barre
const SEPARATION := 2                  # px entre deux rangées (0.6.0 : panneau compact)
const LARGEUR_VALEUR := 80.0           # px, barre ou ordre voulu (« 35,0° Td », « 100 % Td » en chasse fixe de 15 px)
const PAS_MOLETTE := 0.01              # fraction de P_D_max : un cran de molette sur un levier de pas (1 %)
const PAS_LEVIER := 0.01               # levier continu (J4) : 1 % par appui, par cran de molette, par bouton
const DELAI_DEFILEMENT := 0.5          # s : un défilement du panneau à la molette se poursuit sur les commandes
const DELAI_CUMUL_MOLETTE := 1.0       # s : fractions de cran d'un pavé tactile additionnées dans ce délai

## Rappels de touches des titres, ceux de la 0.4.0 par défaut (le poste les remplace par ceux de sa table).
const AIDES_DEFAUT := {
	"barre": "← →  1°   Maj  5°   0  zéro",
	"transmetteur": "↑ ↓",
	"babord": "R F",
	"tribord": "U J",
	"propulseur": "G H  10 %   B  zéro",
	"en_service": "N",
}

## Plus rien n'est gardé dans ce fichier depuis la commande par groupe ; les essais y écrivent encore leur chemin.
static var fichier_reglages := "user://commandes.cfg"
## Demande de commande non publiée : le bord du bouton clignote au plus ce temps (ms).
const ATTENTE_COMMANDE_MS := 5000
## Bouton SYNCHRO (local à la fenêtre : au serveur, il prend tous les safrans).
const BOUTON_SYNCHRO := "synchro"

## Client réseau de la session (posé par le poste).
var client: ClientPytheas = null
## Commande par groupe : vrai dans une fenêtre qui prend la commande bouton par bouton (posé par le poste) ; faux : tout-en-un.
var par_groupe := false

var _description: Protocole.DescriptionNavire = null
var _actif := false
var _synchronise := false
var _pas_variable := false             # les leviers des lignes ordonnent un pas (fraction de P_D_max)
var _continu := false                  # leviers continus de −1 à +1 (J4, navire à plusieurs lignes d'arbres)
var _modes := PackedFloat64Array([1.0])      # mode voulu de chaque ligne à pas variable (J4) : Protocole.MODE_*
var _modes_a_envoyer: Array[bool] = [false]
var _barres := PackedFloat64Array([0.0])     # degrés, barre voulue de chaque safran commandé (un : barre commune)
var _safrans_commandes: Array[Protocole.Safran] = []   # safrans commandés un à un (au moins deux), vide sinon
var _leviers := PackedFloat64Array([0.0])    # levier voulu de chaque ligne : régime (tr/s) ou pas (fraction)
var _drapeaux: Array[bool] = [false]         # ligne voulue en drapeau (débrayée)
var _propulseur := 0.0                       # J6a : ordre commun voulu des propulseurs (fraction de −1 à +1)
var _propulseurs_commandes: Array[Protocole.Propulseur] = []
var _choisis := 0                            # 0.15.1 : propulseurs en service voulus (masque, bit i : propulseur i)
var _choix_commande := false                 # 0.15.1 : le navire a la commande propulseurs_choisis
var _etat_navire: Protocole.EtatNavire = null    # 0.15.1 : dernier état publié (alimentation des propulseurs)
var _barres_a_envoyer: Array[bool] = [false]
var _leviers_a_envoyer: Array[bool] = [false]
var _drapeaux_a_envoyer: Array[bool] = [false]
var _propulseur_a_envoyer := false
var _choisis_a_envoyer := false
var _prochain_envoi_ms := 0
var _derniere_action_ms := -1000000
var _dernier_id := -1
var _dernier_pas := -1                 # pas du dernier état publié reçu
var _pas_derniere_action := -1         # pas du dernier état publié connu lors de la dernière action locale
var _pas_pause := -1                   # pas du dernier état publié en pause
var _exercice := 0                    # 0.15.2 : numéro de l'exercice du dernier état publié
var _pause := false                    # publiée par le serveur
var _aides := AIDES_DEFAUT.duplicate()

var _aide_barre: Label
var _texte_barre: Label
var _curseur_barre: HSlider
var _boutons_barre: Array[Button] = []
var _case_barre: VBoxContainer
var _rangees_safrans: Array[Dictionary] = []    # par safran séparé : {"rangee", "curseur" : HSlider, "texte" : Label}
var _groupes := {}                     # groupe → fenêtre qui le tient (etat_commande) ; "" ou absent : vacant
var _synchro := false                  # synchro voulue ici : le tribord suit la commande du bâbord (local à la fenêtre)
var _a_aligner := false                # synchro qui commence : le tribord prend la valeur du bâbord dès qu'il est tenu
var _fenetre_id := ""                  # identifiant de cette fenêtre
var _demandes := {}                    # bouton pressé → heure (ms), jusqu'à sa publication
var _bouton_couplage: Button = null
var _titre_transmetteur: Label
var _boite_transmetteur: VBoxContainer
var _boutons_transmetteur: Array[Button] = []   # même ordre que _description.transmetteur
var _texte_regime: Label
var _grille_lignes: GridContainer               # plusieurs lignes d'arbres
var _boutons_lignes: Array = []                 # [ligne][position] : Button
var _boutons_positions: Array[Button] = []      # bouton central de chaque position (toutes les lignes)
var _regimes_lignes: Array[Label] = []          # levier voulu de chaque ligne, en tête de sa colonne
var _rangee_drapeaux: HBoxContainer            # sous la grille : drapeau de chaque ligne (pas variable)
var _boite_leviers: VBoxContainer               # leviers continus (J4) : une rangée par ligne, puis Stop et mode
var _rangees_leviers: Array[Dictionary] = []    # par ligne : {"curseur" : HSlider, "texte" : Label}
var _boutons_toutes: Array[Button] = []         # −1, Stop, +1 de toutes les lignes
var _rangee_mode: HBoxContainer
var _boutons_mode: Array[Button] = []           # manœuvre, combiné
var _boutons_drapeaux: Array[Button] = []       # par ligne (null si elle n'a pas de drapeau), dans l'ordre des lignes
var _section_propulseurs: VBoxContainer
var _aide_propulseurs: Label
var _curseurs_propulseurs: Array[HSlider] = []  # J6a : un seul, l'ordre commun
var _textes_propulseurs: Array[Label] = []
var _boutons_propulseurs: Array[Button] = []    # −10, 0, +10
var _plan_propulseurs: PlanPropulseurs = null    # 0.15.1 : boutons lumineux des propulseurs sur le plan de l'avant
var _rangee_propulseurs: HBoxContainer = null   # curseur et boutons de l'ordre commun (grisés sans puissance)
var _dernier_defilement_ms := -1000000
var _defilement: ScrollContainer = null         # panneau qui contient les commandes
var _cumul_molette := 0.0                       # fractions de cran pas encore données (pavé tactile)
var _derniere_molette_ms := -1000000


func _ready() -> void:
	add_theme_constant_override("separation", SEPARATION)

	# Barre : curseur et valeur voulue, puis boutons ; rangées des safrans séparés, construites avec le navire.
	var titre_barre := _titre("BARRE", _aides["barre"])
	_aide_barre = titre_barre.get_child(1) as Label
	add_child(titre_barre)
	var barre := _case()
	_case_barre = barre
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
	_texte_barre.custom_minimum_size = Vector2(LARGEUR_VALEUR, 0.0)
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
	_brancher_molette(barre.get_parent() as Control, _molette_barre)
	_brancher_molette(_curseur_barre, _molette_barre)

	# Transmetteur : une position par ligne, la plus forte en haut ; régime voulu dans le titre. Plusieurs lignes
	# d'arbres : grille (bâbord, position, tribord), construite avec le navire.
	var titre_transmetteur := _titre("TRANSMETTEUR", "")
	_titre_transmetteur = titre_transmetteur.get_child(0) as Label
	_texte_regime = titre_transmetteur.get_child(1) as Label
	add_child(titre_transmetteur)
	var case_transmetteur := _case()
	_boite_transmetteur = VBoxContainer.new()
	_boite_transmetteur.add_theme_constant_override("separation", SEPARATION)
	case_transmetteur.add_child(_boite_transmetteur)
	_grille_lignes = GridContainer.new()
	_grille_lignes.columns = 3
	_grille_lignes.add_theme_constant_override("h_separation", 4)
	_grille_lignes.add_theme_constant_override("v_separation", SEPARATION)
	_grille_lignes.visible = false
	case_transmetteur.add_child(_grille_lignes)
	_boite_leviers = VBoxContainer.new()
	_boite_leviers.add_theme_constant_override("separation", SEPARATION)
	_boite_leviers.visible = false
	case_transmetteur.add_child(_boite_leviers)
	_rangee_drapeaux = HBoxContainer.new()
	_rangee_drapeaux.add_theme_constant_override("separation", 4)
	_rangee_drapeaux.visible = false
	case_transmetteur.add_child(_rangee_drapeaux)
	_brancher_molette(case_transmetteur.get_parent() as Control, _molette_levier.bind(-1))

	# Propulseurs latéraux : construits avec le navire, absents sinon.
	_section_propulseurs = VBoxContainer.new()
	_section_propulseurs.add_theme_constant_override("separation", SEPARATION)
	_section_propulseurs.visible = false
	add_child(_section_propulseurs)

	_rafraichir()
	var parent := get_parent()
	while parent != null and not parent is ScrollContainer:
		parent = parent.get_parent()
	_defilement = parent as ScrollContainer
	if _defilement != null:
		_defilement.get_v_scroll_bar().value_changed.connect(_sur_defilement)
		_defilement.gui_input.connect(_sur_molette_panneau)


func _process(_delta: float) -> void:
	if _a_envoyer() and Time.get_ticks_msec() >= _prochain_envoi_ms:
		_envoyer()


# --- Interface du poste -----------------------------------------------------------------------------

## Navire joué : bornes de la barre, safrans séparés, positions du transmetteur, lignes d'arbres (pas fixe ou
## variable, drapeaux) et propulseurs commandés.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	if _description == null or description == null or description.nom != _description.nom:
		_synchro = false                 # le même navire redécrit garde la sienne
	_description = description
	_oublier_session()
	var barre_max := rad_to_deg(description.barre_max)
	_curseur_barre.set_block_signals(true)   # changer les bornes ne doit pas donner d'ordre
	_curseur_barre.min_value = -barre_max
	_curseur_barre.max_value = barre_max
	_curseur_barre.tick_count = floori(2.0 * barre_max / 5.0) + 1
	_curseur_barre.set_block_signals(false)
	_safrans_commandes.clear()
	if description.safrans.size() >= 2:
		for safran in description.safrans:
			if description.commandes.has(Protocole.PREFIXE_BARRE + safran.nom):
				_safrans_commandes.append(safran)
		if _safrans_commandes.size() != description.safrans.size():
			_safrans_commandes.clear()
	var safrans := maxi(_safrans_commandes.size(), 1)
	_barres.resize(safrans)
	_barres.fill(0.0)
	_barres_a_envoyer.resize(safrans)
	_barres_a_envoyer.fill(false)
	var lignes := nombre_lignes()
	_pas_variable = a_pas_variable(description)
	_continu = lignes > 1
	_leviers.resize(lignes)
	_leviers.fill(0.0)
	_leviers_a_envoyer.resize(lignes)
	_leviers_a_envoyer.fill(false)
	_modes.resize(lignes)
	_modes.fill(Protocole.MODE_MANOEUVRE)   # jusqu'au premier état (mode par défaut du navire)
	_modes_a_envoyer.resize(lignes)
	_modes_a_envoyer.fill(false)
	_drapeaux.resize(lignes)
	_drapeaux.fill(false)
	_drapeaux_a_envoyer.resize(lignes)
	_drapeaux_a_envoyer.fill(false)
	_propulseurs_commandes.clear()
	for propulseur in description.propulseurs:
		if description.commandes.has(Protocole.PREFIXE_PROPULSEUR + propulseur.nom):
			_propulseurs_commandes.append(propulseur)
	_propulseur = 0.0
	_propulseur_a_envoyer = false
	_choix_commande = description.commandes.has(Protocole.COMMANDE_CHOIX_PROPULSEURS)
	_choisis = masque_tous(_propulseurs_commandes.size()) if _choix_commande else 0
	_choisis_a_envoyer = false
	_etat_navire = null
	_construire_safrans()
	_construire_transmetteur()
	_construire_propulseurs()
	_rafraichir()


## Lignes d'arbres commandées séparément : une par hélice nommée quand le navire en a plusieurs et accepte
## regime_<nom> (pas fixe) ou pas_<nom> (pas variable) pour chacune ; une seule sinon (commande regime ou pas).
func nombre_lignes() -> int:
	if _description == null or _description.helices.size() < 2:
		return 1
	for helice in _description.helices:
		if not _description.commandes.has(Protocole.PREFIXE_REGIME + helice.nom) \
				and not _description.commandes.has(Protocole.PREFIXE_PAS + helice.nom):
			return 1
	return _description.helices.size()


## Vrai pour un navire à pas variable : les leviers des lignes ordonnent un pas (fraction de P_D_max).
func pas_variable() -> bool:
	return _pas_variable


## Vrai pour un navire à pas variable : il accepte la commande pas, ou pas_<nom> pour sa première hélice nommée.
static func a_pas_variable(description: Protocole.DescriptionNavire) -> bool:
	if description == null:
		return false
	return description.commandes.has(Protocole.COMMANDE_PAS) or (not description.helices.is_empty()
			and description.commandes.has(Protocole.PREFIXE_PAS + description.helices[0].nom))


## Safrans commandés un à un (barres séparées, au moins deux) ; 1 pour une barre commune.
func nombre_safrans() -> int:
	return _barres.size()


## Session établie (true) ou non : commandes actives ou grisées.
func activer(actif: bool) -> void:
	_actif = actif
	if not actif:
		_oublier_session()
		_barres_a_envoyer.fill(false)
		_leviers_a_envoyer.fill(false)
		_drapeaux_a_envoyer.fill(false)
		_modes_a_envoyer.fill(false)
		_propulseur_a_envoyer = false
		_choisis_a_envoyer = false
	_rafraichir()


## 0.13.2 (décision d'ETDEL) : navire libéré par l'instructeur : le serveur a remis ses ordres à zéro au pas de la
## libération ; les valeurs voulues de ce poste aussi, sans rien envoyer (pas de saut au premier ordre suivant) :
## barre et safrans à 0, leviers à 0 (Stop, levier ou pas nul), propulseurs à 0 ; mode, drapeaux et propulseurs en
## service inchangés.
func remettre_a_zero() -> void:
	_barres.fill(0.0)
	_leviers.fill(0.0)
	_propulseur = 0.0
	_barres_a_envoyer.fill(false)
	_leviers_a_envoyer.fill(false)
	_propulseur_a_envoyer = false
	_rafraichir()


## Rappels de touches des titres (clés de AIDES_DEFAUT), tirés de la table des touches par le poste.
func regler_aides(aides: Dictionary) -> void:
	for cle: String in aides:
		_aides[cle] = aides[cle]
	if _aide_barre == null:
		return
	_ecrire(_aide_barre, _aides["barre"])
	if _aide_propulseurs != null:
		_ecrire(_aide_propulseurs, _texte_aide_propulseurs())
	_rafraichir()


## État publié : pause et accélération ; ordres publiés repris à l'ouverture de session, puis quand
## ils sont à jour des actions de ce poste (_ordres_publies_a_jour).
func afficher_etat(etat: Protocole.Etat, etat_navire: Protocole.EtatNavire) -> void:
	_pause = etat.pause
	if etat.exercice != _exercice:
		# 0.15.2 : nouvel exercice servi (arrêt, lancement) : son pas repart de 0, les pas retenus sont oubliés.
		_exercice = etat.exercice
		_pas_derniere_action = -1
		_pas_pause = -1
	_dernier_pas = etat.pas
	_etat_navire = etat_navire
	if etat.pause:
		_pas_pause = etat.pas
	if etat_navire != null:
		# Commande par groupe : un groupe que cette fenêtre ne tient pas suit aussitôt les ordres publiés (ordres d'un autre
		# poste), même quand elle agit sur ses propres organes.
		var tout := not _synchronise or _ordres_publies_a_jour(etat)
		var safrans := _barres.size()
		for i in safrans:
			if tout or not tient_safran(i):
				_barres[i] = rad_to_deg(etat_navire.barres_ordonnees[i] if safrans > 1
						and etat_navire.barres_ordonnees.size() == safrans else etat_navire.barre_ordonnee)
		if tout or not tient(Protocole.GROUPE_MACHINES):
			var lignes := _leviers.size()
			for i in lignes:
				if i < etat_navire.modes.size():
					_modes[i] = mode_de(etat_navire.modes[i])
				if _continu:
					var fraction := fraction_publiee(etat_navire, i)
					if not is_nan(fraction):
						_leviers[i] = fraction
				elif _pas_variable:
					if i < etat_navire.pas_ordonnes.size():
						_leviers[i] = etat_navire.pas_ordonnes[i]
				else:
					_leviers[i] = etat_navire.regimes_ordonnes[i] \
							if lignes > 1 and etat_navire.regimes_ordonnes.size() == lignes else etat_navire.regime_ordonne
				if etat_navire.drapeaux.size() == lignes:
					_drapeaux[i] = etat_navire.drapeaux[i]
		if not _propulseurs_commandes.is_empty() and (tout or not tient(Protocole.GROUPE_PROPULSEURS)):
			# Ordre commun : celui du premier propulseur dont l'ordre n'est pas nul (comme le serveur, 0.15.1), 0 sinon ;
			# un seul propulseur : le sien.
			_propulseur = ordre_commun_publie(etat_navire)
			if _choix_commande:
				_choisis = etat_navire.choisis if etat_navire.choisis >= 0 \
						else masque_tous(_propulseurs_commandes.size())
		if tout:
			_synchronise = true
	_rafraichir()


## Accusé du serveur : les valeurs retenues (bornées) du dernier envoi remplacent les valeurs voulues,
## sauf si ce poste en a changé depuis.
func recevoir_accuse(accuse: Protocole.Accuse) -> void:
	if accuse.id != _dernier_id:
		return
	for i in _barres.size():
		var valeur := _retenue(accuse.ordres, commande_safran(i), Protocole.COMMANDE_BARRE)
		if not _barres_a_envoyer[i] and not is_nan(valeur):
			_barres[i] = rad_to_deg(valeur)
	for i in _leviers.size():
		var mode := _retenue(accuse.ordres, commande_mode(i), Protocole.COMMANDE_MODE)
		if not _modes_a_envoyer[i] and not is_nan(mode):
			_modes[i] = mode
		var valeur := _retenue(accuse.ordres, commande_ligne(i), _commande_toutes_lignes())
		if _continu:
			valeur = _fraction_retenue(accuse.ordres, i)
		if not _leviers_a_envoyer[i] and not is_nan(valeur):
			_leviers[i] = valeur
		var drapeau := _retenue(accuse.ordres, commande_drapeau(i), "")
		if not _drapeaux_a_envoyer[i] and not is_nan(drapeau):
			_drapeaux[i] = drapeau >= 0.5
	if not _propulseurs_commandes.is_empty():
		var valeur := _retenue(accuse.ordres, Protocole.PREFIXE_PROPULSEUR + _propulseurs_commandes[0].nom,
				Protocole.COMMANDE_PROPULSEUR)
		if not _propulseur_a_envoyer and not is_nan(valeur):
			_propulseur = valeur
		var choisis := _retenue(accuse.ordres, Protocole.COMMANDE_CHOIX_PROPULSEURS, "")
		if _choix_commande and not _choisis_a_envoyer and not is_nan(choisis):
			_choisis = roundi(choisis)
	_rafraichir()


## Barre changée de `pas` degrés (> 0 : vers tribord), chaque safran tenu à partir du degré entier le plus proche du sien.
func barre_de(pas: float) -> void:
	var tenus := _safrans_tenus()
	if not _barre_permise() or tenus.is_empty():
		_rafraichir()
		return
	for i: int in tenus:
		_regler_barre(i, roundf(_barres[i]) + pas)
	_action()


## Barre à `degres` (> 0 : tribord), bornée à ±barre_max, pour tous les safrans tenus.
func barre_a(degres: float) -> void:
	var tenus := _safrans_tenus()
	if not _barre_permise() or tenus.is_empty():
		_rafraichir()
		return
	for i: int in tenus:
		_regler_barre(i, degres)
	_action()


## Safran `indice` (barres séparées) changé de `pas` degrés, à partir du degré entier le plus proche du sien ; sous synchro, le
## bâbord commande ce qui est tenu, à partir de ce que ce poste a ordonné.
func barre_safran_de(indice: int, pas: float) -> void:
	if indice < 0 or indice >= _barres.size():
		return
	var base := _barres[indice]
	if indice == 0 and synchro() and not tient_safran(0):
		base = _barres[1]
	barre_safran_a(indice, roundf(base) + pas)


## Safran `indice` (barres séparées) à `degres`, borné à ±barre_max ; sans effet sur un safran que la fenêtre ne commande pas ;
## sous synchro : le bâbord donne la même valeur à tout ce qui est tenu, le tribord est sans effet.
func barre_safran_a(indice: int, degres: float) -> void:
	if indice < 0 or indice >= _barres.size() or _safrans_commandes.is_empty() or not _barre_permise() \
			or not safran_actif(indice):
		_rafraichir()
		return
	if synchro():
		for i: int in _safrans_tenus():
			_regler_barre(i, degres)
	else:
		_regler_barre(indice, degres)
	_action()


# --- Commande par groupe d'organes (07/11/2026) ---------------------------------------------------------------------

## Poste aux commandes publié par le serveur (etat_commande, repris par le poste) ; `fenetre_id` : cette fenêtre. Une autre
## fenêtre prend le tribord : la synchro cesse ici. Une demande de synchro aboutie : le tribord s'aligne sur le bâbord.
func afficher_commande(groupes: Dictionary, fenetre_id: String) -> void:
	var tenait_tribord := synchro_permise() and tient_safran(1)
	_groupes = groupes
	_fenetre_id = fenetre_id
	if _synchro and tenait_tribord and not tient_safran(1):
		_synchro = false
	if _a_aligner and synchro():
		_aligner_safrans()
	_rafraichir()


## Vrai si cette fenêtre tient le groupe `groupe` (ordres permis). Tout-en-un (par_groupe faux) : tous.
func tient(groupe: String) -> bool:
	if not par_groupe:
		return true
	return not _fenetre_id.is_empty() and str(_groupes.get(groupe, "")) == _fenetre_id


## Groupe du safran `indice` : safran_<nom> pour des safrans commandés un à un, barre pour une barre commune.
func groupe_safran(indice: int) -> String:
	if indice >= 0 and indice < _safrans_commandes.size():
		return Protocole.PREFIXE_GROUPE_SAFRAN + _safrans_commandes[indice].nom
	return Protocole.GROUPE_BARRE


func tient_safran(indice: int) -> bool:
	return tient(groupe_safran(indice))


## Vrai si le cadran du safran `indice` répond dans cette fenêtre : le safran est tenu ; sous synchro, le cadran du bâbord seul,
## même bâbord perdu (il commande alors le seul tribord).
func safran_actif(indice: int) -> bool:
	if synchro():
		return indice == 0
	return tient_safran(indice)


## Vrai sous synchro pour le tribord : il suit la commande du bâbord, sans commande propre.
func safran_suit(indice: int) -> bool:
	return indice > 0 and synchro()


## Vrai si le safran tribord suit ici la commande du bâbord (bouton SYNCHRO allumé) : voulue, et tribord tenu.
func synchro() -> bool:
	return _synchro and synchro_permise() and tient_safran(1)


## Vrai si le navire a au moins deux safrans commandés un à un (bouton synchro).
func synchro_permise() -> bool:
	return _safrans_commandes.size() >= 2


## Vrai si le bouton `bouton` (un groupe, ou BOUTON_SYNCHRO) est allumé sur cette fenêtre : SYNCHRO et le bouton du tribord
## s'excluent.
func bouton_allume(bouton: String) -> bool:
	if bouton == BOUTON_SYNCHRO:
		return synchro()
	if synchro_permise() and bouton == groupe_safran(1) and synchro():
		return false
	return tient(bouton)


## Bouton pressé : un appui prend toujours la commande ; sans effet s'il est déjà allumé (rien ne bascule, elle ne se rend pas).
## SYNCHRO : tous les safrans au serveur, le tribord sur la commande du bâbord ; le bouton du tribord : synchro finie ici.
func presser(bouton: String) -> void:
	if client == null or _description == null or not _actif or bouton_allume(bouton):
		return
	var demande := bouton
	if bouton == BOUTON_SYNCHRO:
		_synchro = true
		_a_aligner = true
		demande = Protocole.GROUPE_SAFRANS
		if tient_safran(0) and tient_safran(1):
			demande = ""
			_aligner_safrans()
	else:
		if synchro_permise() and bouton == groupe_safran(1):
			_synchro = false
		if tient(bouton):
			demande = ""
	if not demande.is_empty() and client.prendre_commande(_description.nom, demande) >= 0:
		_demandes[bouton] = Time.get_ticks_msec()
	_rafraichir()


## Synchro qui commence : le tribord prend la valeur du bâbord ; rien ne part s'il l'a déjà (un ordre de barre ferait repasser
## le pilote automatique en manuel).
func _aligner_safrans() -> void:
	_a_aligner = false
	var change := false
	for i in range(1, _barres.size()):
		if tient_safran(i) and _barres[i] != _barres[0]:
			_regler_barre(i, _barres[0])
			change = true
	if change:
		_action()


## Vrai si ce bouton vient d'être pressé et que sa prise n'est pas encore publiée (bord qui clignote).
func demande_en_cours(bouton: String) -> bool:
	return not bouton_allume(bouton) and Time.get_ticks_msec() - int(_demandes.get(bouton, -ATTENTE_COMMANDE_MS)) \
			< ATTENTE_COMMANDE_MS


## Touche et bouton SYNCHRO du panneau de la tout-en-un : synchro si elle n'y est pas, sinon le bouton du second safran.
func basculer_synchro() -> void:
	if synchro_permise():
		presser(groupe_safran(1) if synchro() else BOUTON_SYNCHRO)


## Valeurs du poste aux commandes (le pupitre se redessine quand elles changent).
func valeurs_commande() -> Array:
	return [par_groupe, _groupes, _synchro, _fenetre_id]


## Indices des safrans que cette fenêtre commande (une barre commune : l'indice 0).
func _safrans_tenus() -> Array[int]:
	var tenus: Array[int] = []
	for i in _barres.size():
		if tient_safran(i):
			tenus.append(i)
	return tenus


## Toutes les lignes au cran voisin de celui de chacune : sens > 0 vers la marche avant la plus forte, sens < 0
## vers Stop. Une ligne déjà au bout ne bouge pas.
func transmetteur(sens: int) -> void:
	if _continu:
		levier_de(-1, sens)
		return
	if not _lignes_permises() or _description.transmetteur.is_empty():
		return
	var change := false
	for i in _leviers.size():
		var voisin := _cran_voisin(_leviers[i], sens)
		if not is_nan(voisin):
			_leviers[i] = _borner_levier(voisin)
			_leviers_a_envoyer[i] = true
			change = true
	if change:
		_action()


## Ligne `ligne` (0 : bâbord, 1 : tribord pour un bi-hélice) au cran voisin du sien.
func transmetteur_ligne(ligne: int, sens: int) -> void:
	if _continu:
		if ligne >= 0:
			levier_de(ligne, sens)
		return
	if ligne < 0 or ligne >= _leviers.size() or nombre_lignes() < 2 or not _lignes_permises() \
			or _description.transmetteur.is_empty():
		return
	var voisin := _cran_voisin(_leviers[ligne], sens)
	if not is_nan(voisin):
		levier_a(ligne, voisin)


## Levier `valeur` (régime en tr/s, ou pas en fraction de P_D_max) à toutes les lignes, borné.
func leviers_a(valeur: float) -> void:
	if not _lignes_permises():
		return
	for i in _leviers.size():
		_leviers[i] = _borner_levier(valeur)
		_leviers_a_envoyer[i] = true
	_action()


## Levier `valeur` (régime en tr/s, ou pas en fraction de P_D_max) à la ligne `ligne`, borné.
func levier_a(ligne: int, valeur: float) -> void:
	if ligne < 0 or ligne >= _leviers.size() or not _lignes_permises():
		return
	_leviers[ligne] = _borner_levier(valeur)
	_leviers_a_envoyer[ligne] = true
	_action()


## Molette sur un levier de machine : ligne `ligne` (−1 : toutes) d'un cran du transmetteur (pas fixe, comme ↑ ↓ et les
## touches des lignes) ou de PAS_MOLETTE à partir du pour cent entier le plus proche (pas variable), sens > 0 vers
## l'avant ; borné comme au clavier.
func levier_molette(ligne: int, sens: int) -> void:
	if not _lignes_permises() or sens == 0:
		return
	if _continu:
		levier_de(ligne, sens)
		return
	if not _pas_variable:
		if ligne < 0 or nombre_lignes() < 2:
			transmetteur(sens)
		else:
			transmetteur_ligne(ligne, sens)
		return
	var change := false
	for i in _leviers.size():
		if ligne >= 0 and i != ligne:
			continue
		var centiemes := roundi(_leviers[i] / PAS_MOLETTE) + signi(sens)
		var voulu := _borner_levier(centiemes * PAS_MOLETTE)
		if voulu != _leviers[i]:
			_leviers[i] = voulu
			_leviers_a_envoyer[i] = true
			change = true
	if change:
		_action()


## Levier continu (J4) de la ligne `ligne` (−1 : toutes) déplacé de `sens` pour cent (PAS_LEVIER), chacun à partir du
## pour cent entier le plus proche du sien, borné à ±1 ; sens > 0 vers l'avant.
func levier_de(ligne: int, sens: int) -> void:
	if not _continu or not _lignes_permises() or sens == 0:
		return
	var change := false
	for i in _leviers.size():
		if ligne >= 0 and i != ligne:
			continue
		var voulu := _borner_levier((roundi(_leviers[i] / PAS_LEVIER) + sens) * PAS_LEVIER)
		if voulu != _leviers[i]:
			_leviers[i] = voulu
			_leviers_a_envoyer[i] = true
			change = true
	if change:
		_action()


## Mode (J4) de toutes les lignes à pas variable qui l'acceptent : Protocole.MODE_MANOEUVRE ou MODE_COMBINE ; l'ordre de
## chaque ligne part avec lui, dans le nouveau mode.
func regler_mode(mode: float) -> void:
	if not modes_permis() or not _actif or client == null or not tient(Protocole.GROUPE_MACHINES):
		return
	var change := false
	for i in _modes.size():
		if not commande_mode(i).is_empty() and _modes[i] != mode:
			_modes[i] = mode
			_modes_a_envoyer[i] = true
			_leviers_a_envoyer[i] = true
			change = true
	if change:
		_action()
	else:
		_rafraichir()


## Mode suivant (combiné ↔ manœuvre) de toutes les lignes, d'après la première.
func basculer_mode() -> void:
	if modes_permis():
		regler_mode(Protocole.MODE_MANOEUVRE if _modes[0] == Protocole.MODE_COMBINE else Protocole.MODE_COMBINE)


## Ligne `ligne` mise en drapeau (débrayée) ou embrayée, si elle accepte drapeau_<nom>.
func basculer_drapeau(ligne: int) -> void:
	if not drapeau_permis(ligne) or not _actif or client == null or not tient(Protocole.GROUPE_MACHINES):
		return
	_drapeaux[ligne] = not _drapeaux[ligne]
	_drapeaux_a_envoyer[ligne] = true
	_action()


## Ordre commun des propulseurs déplacé de PAS_PROPULSEUR (> 0 : l'étrave vers tribord), à partir de la dizaine la
## plus proche.
func propulseur_de(sens: float) -> void:
	if _propulseurs_commandes.is_empty():
		return
	propulseur_a(roundf(_propulseur / PAS_PROPULSEUR) * PAS_PROPULSEUR + signf(sens) * PAS_PROPULSEUR)


## Ordre commun des propulseurs à zéro.
func propulseur_zero() -> void:
	propulseur_a(0.0)


## Ordre commun des propulseurs à `fraction` du régime maximal, bornée à [−1, 1] et arrondie au pour cent.
func propulseur_a(fraction: float) -> void:
	if _propulseurs_commandes.is_empty() or not _actif or client == null or not tient(Protocole.GROUPE_PROPULSEURS):
		_rafraichir()
		return
	var borne := Protocole.ORDRE_PROPULSEUR_MAX
	_propulseur = clampf(roundf(fraction / PAS_FIN_PROPULSEUR) * PAS_FIN_PROPULSEUR, -borne, borne) + 0.0
	_propulseur_a_envoyer = true
	_action()


## 0.15.1 : propulseurs en service voulus, masque (bit i : propulseur i de propulseurs_commandes), navire à deux
## propulseurs ou plus ; borné de 0 (aucun) à tous. L'ordre commun part avec (le serveur le reprend du premier
## propulseur en service). Sans effet hors du mode qui alimente les propulseurs (boutons sombres).
func regler_choisis(masque: int) -> void:
	if not _choix_commande or not _actif or client == null or not propulseurs_alimentes() \
			or not tient(Protocole.GROUPE_PROPULSEURS):
		_rafraichir()
		return
	_choisis = clampi(masque, 0, masque_tous(_propulseurs_commandes.size()))
	_choisis_a_envoyer = true
	_propulseur_a_envoyer = true
	_action()


## 0.15.1 : met en service ou arrête le propulseur `indice` (bouton lumineux).
func basculer_propulseur(indice: int) -> void:
	if indice >= 0 and indice < _propulseurs_commandes.size():
		regler_choisis(_choisis ^ (1 << indice))


## 0.15.1 : combinaison suivante des propulseurs en service (touche N) : masque + 1, de tous on revient à aucun.
func en_service_suivant() -> void:
	if _choix_commande:
		regler_choisis((_choisis + 1) % (masque_tous(_propulseurs_commandes.size()) + 1))


## 0.15.1 : propulseurs en service voulus (masque) ; −1 : sans objet (navire à moins de deux propulseurs).
func choisis_voulus() -> int:
	return _choisis if _choix_commande else -1


## 0.15.1 : vrai si le propulseur `indice` est voulu en service (toujours pour un navire sans choix).
func propulseur_choisi(indice: int) -> bool:
	return not _choix_commande or (_choisis >> indice) & 1 == 1


## 0.15.1 : vrai si le navire a la commande des propulseurs en service (deux propulseurs ou plus).
func choix_commande() -> bool:
	return _choix_commande


## 0.15.1 : vrai si les propulseurs ont leur puissance d'après le dernier état publié (mode requis de la machine).
func propulseurs_alimentes() -> bool:
	return _description == null or _description.propulseurs_alimentes(_etat_navire)


## Masque de `nombre` propulseurs tous en service.
static func masque_tous(nombre: int) -> int:
	return (1 << nombre) - 1


## 0.15.1 : ordre commun publié : celui du premier propulseur dont l'ordre n'est pas nul, 0 sinon (règle du serveur).
func ordre_commun_publie(etat_navire: Protocole.EtatNavire) -> float:
	if etat_navire == null:
		return 0.0
	for propulseur in _propulseurs_commandes:
		var publie := etat_navire.propulseur(propulseur.nom)
		if publie != null and publie.ordre != 0.0:
			return publie.ordre
	return 0.0


## 0.15.1 : indice du propulseur dont le pupitre montre le régime réel : le premier en service, sinon le premier.
func propulseur_montre() -> int:
	for i in _propulseurs_commandes.size():
		if propulseur_choisi(i):
			return i
	return 0


## 0.15.1 : boutons des propulseurs sur le plan de l'avant (vu du dessus, étrave à droite, comme un plan de navire)
## dans le cadre `cadre` : rectangles dans l'ordre de `propulseurs`, sur l'axe, rangés de droite à gauche du plus
## avancé (x le plus grand) au moins avancé ; même place au panneau et au pupitre. Plan schématique : l'ordre est
## celui du navire, les écarts ne sont pas à l'échelle (trois propulseurs en 8 m sur l'E-Flexer).
static func rectangles_plan(propulseurs: Array[Protocole.Propulseur], cadre: Rect2) -> Array[Rect2]:
	var rangs := range(propulseurs.size())
	rangs.sort_custom(func(a: int, b: int) -> bool: return propulseurs[a].x > propulseurs[b].x)
	var nombre := maxi(propulseurs.size(), 1)
	var ecart := 6.0
	var droite := cadre.position.x + cadre.size.x * 0.74
	var gauche := cadre.position.x + 8.0
	var largeur := minf(58.0, (droite - gauche - (nombre - 1) * ecart) / nombre)
	var hauteur := minf(30.0, cadre.size.y * 0.66)
	var y := cadre.get_center().y - hauteur * 0.5
	var rects: Array[Rect2] = []
	rects.resize(propulseurs.size())
	for rang in rangs.size():
		var i: int = rangs[rang]
		rects[i] = Rect2(droite - (rang + 1) * largeur - rang * ecart, y, largeur, hauteur)
	return rects


## 0.15.1 : contour de l'avant du navire vu du dessus (étrave à droite), ouvert vers l'arrière (à gauche), dans
## `cadre` : premier et dernier points sur la coupe arrière.
static func contour_plan(cadre: Rect2) -> PackedVector2Array:
	var points := PackedVector2Array([Vector2(cadre.position.x, cadre.position.y)])
	var epaule := cadre.position.x + cadre.size.x * 0.58
	var demi := cadre.size.y * 0.5
	for k in range(-8, 9):
		var t := k / 8.0                       # −1 bâbord (en haut), +1 tribord (en bas)
		points.append(Vector2(epaule + (cadre.size.x * 0.42) * (1.0 - t * t), cadre.get_center().y + demi * t))
	points.append(Vector2(cadre.position.x, cadre.end.y))
	return points


# --- Valeurs voulues (pupitre vu du haut) --------------------------------------------------------------

## Vrai si la session est établie avec un navire décrit.
func actif() -> bool:
	return _actif and _description != null


## Barre commune voulue (degrés, > 0 : tribord) : celle des safrans, leur moyenne s'ils diffèrent.
func barre_voulue() -> float:
	var somme := 0.0
	for barre in _barres:
		somme += barre
	return somme / _barres.size()


## Barre voulue du safran `indice` (degrés) ; NAN hors des safrans commandés.
func barre_safran_voulue(indice: int) -> float:
	return _barres[indice] if indice >= 0 and indice < _barres.size() else NAN


## Vrai si les safrans commandés un à un n'ont pas tous la même barre voulue.
func barres_separees() -> bool:
	for barre in _barres:
		if absf(barre - _barres[0]) > TOLERANCE_BARRE:
			return true
	return false


## Safrans commandés un à un (barres séparées), dans l'ordre du navire ; vide pour une barre commune.
func safrans_commandes() -> Array[Protocole.Safran]:
	return _safrans_commandes


## Vrai pour des leviers continus (J4, navire à plusieurs lignes d'arbres) : levier_voulu est une fraction de −1 à +1.
func leviers_continus() -> bool:
	return _continu


## Vrai si les lignes à pas variable acceptent un mode (commande mode_<nom>, J4).
func modes_permis() -> bool:
	if _description == null:
		return false
	for i in nombre_lignes():
		if not commande_mode(i).is_empty():
			return true
	return false


## Mode voulu de la ligne `ligne` (Protocole.MODE_COMBINE ou MODE_MANOEUVRE) ; NAN hors des lignes.
func mode_voulu(ligne: int) -> float:
	return _modes[ligne] if ligne >= 0 and ligne < _modes.size() else NAN


## Mode publié (« combine », « manoeuvre ») → code de l'ordre (son indice dans MODES_PAS_VARIABLE) ; un nom inconnu :
## manœuvre.
static func mode_de(nom: String) -> float:
	return Protocole.MODE_COMBINE if nom == Protocole.MODES_PAS_VARIABLE[int(Protocole.MODE_COMBINE)] \
			else Protocole.MODE_MANOEUVRE


## Levier voulu de la ligne `ligne` : régime (tr/s), ou pas (fraction de P_D_max) d'un navire à pas variable ; levier
## continu (J4) : fraction de −1 à +1.
func levier_voulu(ligne: int) -> float:
	return _leviers[ligne] if ligne >= 0 and ligne < _leviers.size() else NAN


## Vrai si la ligne `ligne` est voulue en drapeau (débrayée).
func drapeau_voulu(ligne: int) -> bool:
	return ligne >= 0 and ligne < _drapeaux.size() and _drapeaux[ligne]


## Vrai si la ligne `ligne` accepte drapeau_<nom> (ligne nommée d'un navire qui l'annonce dans ses commandes).
func drapeau_permis(ligne: int) -> bool:
	return not commande_drapeau(ligne).is_empty() and _description.commandes.has(commande_drapeau(ligne))


## Valeur d'une position du transmetteur pour les leviers : son pas (pas variable) ou son régime.
func valeur_position(position_transmetteur: Protocole.PositionTransmetteur) -> float:
	return position_transmetteur.pas if _pas_variable else position_transmetteur.regime


## Propulseurs commandés, dans l'ordre du navire.
func propulseurs_commandes() -> Array[Protocole.Propulseur]:
	return _propulseurs_commandes


## Ordre commun voulu des propulseurs (fraction de −1 à +1) ; NAN sans propulseur.
func propulseur_voulu() -> float:
	return _propulseur if not _propulseurs_commandes.is_empty() else NAN


## Ligne d'arbres de l'hélice `nom` ; à défaut, la première pour « babord », la dernière sinon.
func ligne(nom: String) -> int:
	if _description != null and nombre_lignes() > 1:
		for i in _description.helices.size():
			if _description.helices[i].nom == nom:
				return i
	return 0 if nom == "babord" else nombre_lignes() - 1


## Safran commandé un à un nommé `nom` ; −1 s'il n'y en a pas (barre commune).
func safran(nom: String) -> int:
	for i in _safrans_commandes.size():
		if _safrans_commandes[i].nom == nom:
			return i
	return -1


## Commande du mode d'une ligne à pas variable : mode_<nom> s'il est accepté (J4) ; "" sinon.
func commande_mode(indice: int) -> String:
	if _description == null or not _pas_variable or indice < 0 or indice >= _description.helices.size():
		return ""
	var commande := Protocole.PREFIXE_MODE + _description.helices[indice].nom
	return commande if _description.commandes.has(commande) else ""


## Vrai si la ligne `indice` est d'une machine à modes (J4 : mode_<nom> accepté) : pas_<nom> y est le levier.
func ligne_a_modes(indice: int) -> bool:
	return not commande_mode(indice).is_empty()


## Ordre d'un levier continu (J4) de la ligne `indice` à la fraction `fraction` : {commande: valeur SI}. Pas fixe :
## regime_<nom> (regime_ligne) ; pas variable : pas_<nom>, le levier lui-même pour une machine à modes, sinon le pas
## (pas_ligne).
func ordre_continu(indice: int, fraction: float) -> Dictionary:
	if _pas_variable and ligne_a_modes(indice):
		return {commande_ligne(indice): fraction}
	if _pas_variable:
		return {commande_ligne(indice): pas_ligne(indice, fraction)}
	return {commande_ligne(indice): regime_ligne(fraction)}


## Régime ordonné (tr/s) d'un levier continu à pas fixe : fraction de regime_max en avant, de −regime_min en arrière.
func regime_ligne(fraction: float) -> float:
	return fraction * (_description.regime_max if fraction >= 0.0 else -minf(_description.regime_min, 0.0))


## Pas ordonné (fraction de P_D_max) d'un levier continu en mode manœuvre : fraction de ORDRE_PAS_MAX en avant, du pas
## arrière maximal de la ligne (pas_min, 0 s'il n'est pas publié) en arrière.
func pas_ligne(indice: int, fraction: float) -> float:
	return fraction * (Protocole.ORDRE_PAS_MAX if fraction >= 0.0 else -_pas_min(indice))


## Fraction d'un levier continu tirée d'un régime (tr/s) ou d'un pas : réciproques de regime_ligne et pas_ligne, bornées à
## ±1 ; NAN si la valeur ne se ramène pas à un levier (pas arrière sans pas_min, par exemple).
func fraction_regime(regime: float) -> float:
	var echelle := _description.regime_max if regime >= 0.0 else -minf(_description.regime_min, 0.0)
	return clampf(regime / echelle, -1.0, 1.0) if echelle > 0.0 else (0.0 if regime == 0.0 else NAN)


func fraction_pas(indice: int, pas: float) -> float:
	var echelle := Protocole.ORDRE_PAS_MAX if pas >= 0.0 else -_pas_min(indice)
	return clampf(pas / echelle, -1.0, 1.0) if echelle > 0.0 else (0.0 if pas == 0.0 else NAN)


## Fraction du levier continu publiée par l'état pour la ligne `indice` : levier (machine à modes), sinon tirée du pas
## (pas variable) ou du régime ordonnés ; NAN sans valeur publiée.
func fraction_publiee(etat_navire: Protocole.EtatNavire, indice: int) -> float:
	if _pas_variable:
		if ligne_a_modes(indice) and indice < etat_navire.leviers.size() and not is_nan(etat_navire.leviers[indice]):
			return clampf(etat_navire.leviers[indice], -1.0, 1.0)
		return fraction_pas(indice, etat_navire.pas_ordonnes[indice]) \
				if indice < etat_navire.pas_ordonnes.size() else NAN
	if indice < etat_navire.regimes_ordonnes.size():
		return fraction_regime(etat_navire.regimes_ordonnes[indice])
	return fraction_regime(etat_navire.regime_ordonne)


## Fraction réelle d'une ligne pour le pupitre : pas réel (pas variable) ou régime réel ramenés au levier ; NAN sinon.
func fraction_reelle(etat_navire: Protocole.EtatNavire, indice: int) -> float:
	if etat_navire == null:
		return NAN
	if _pas_variable:
		return fraction_pas(indice, etat_navire.pas[indice]) if indice < etat_navire.pas.size() else NAN
	return fraction_regime(etat_navire.regimes[indice]) if indice < etat_navire.regimes.size() else NAN


## Pas arrière maximal de la ligne (fraction de P_D_max, ≤ 0) ; 0 s'il n'est pas publié.
func _pas_min(indice: int) -> float:
	if _description == null or indice < 0 or indice >= _description.helices.size():
		return 0.0
	var pas_min := _description.helices[indice].pas_min
	return minf(pas_min, 0.0) if not is_nan(pas_min) else 0.0


## Commande d'une ligne : regime_<nom> ou pas_<nom> pour un navire à plusieurs lignes, regime ou pas sinon.
func commande_ligne(indice: int) -> String:
	if nombre_lignes() > 1:
		return (Protocole.PREFIXE_PAS if _pas_variable else Protocole.PREFIXE_REGIME) + _description.helices[indice].nom
	return _commande_toutes_lignes()


## Commande du drapeau d'une ligne nommée : drapeau_<nom> ; "" sans ligne nommée.
func commande_drapeau(indice: int) -> String:
	if _description == null or nombre_lignes() < 2 or indice < 0 or indice >= _description.helices.size():
		return ""
	return Protocole.PREFIXE_DRAPEAU + _description.helices[indice].nom


## Commande d'un safran : barre_<nom> pour des safrans commandés un à un, barre sinon.
func commande_safran(indice: int) -> String:
	if not _safrans_commandes.is_empty():
		return Protocole.PREFIXE_BARRE + _safrans_commandes[indice].nom
	return Protocole.COMMANDE_BARRE


## Nom affiché d'un propulseur : « d'étrave » pour « etrave », « d'étrave 2 » pour « etrave_2 », sinon son nom.
static func nom_propulseur(nom: String) -> String:
	if nom == "etrave":
		return "d'étrave"
	if nom.begins_with("etrave_"):
		return "d'étrave " + nom.substr(7)
	return nom.replace("_", " ").replace("arriere", "arrière")


## Nom court d'un propulseur dans une liste de plusieurs : « 2 » pour « etrave_2 », sinon le nom affiché.
static func nom_court_propulseur(nom: String) -> String:
	if nom.begins_with("etrave_"):
		return nom.substr(7)
	return nom_propulseur(nom)


## Ligne d'arbres (ou safran) affichée, en anglais comme à bord : « PORT » et « STBD » pour babord et tribord, sinon
## le nom.
static func nom_ligne(nom: String) -> String:
	match nom:
		"babord":
			return "PORT"
		"tribord":
			return "STBD"
	return nom.capitalize()


## Texte d'un levier : régime en tr/min (« 54,0 tr/min », ou « 54,0 » sans unité), ou pas en % (« 75 % », « 75 ») ;
## levier continu (J4) : « +45 % », « −100 % », « 0 % ».
func texte_levier(valeur: float, avec_unite := true) -> String:
	if _continu:
		return texte_fraction(valeur)
	if _pas_variable:
		return Unites.texte_pas(valeur) if avec_unite else Unites.pour_cent(valeur)
	return Unites.texte_regime(valeur) if avec_unite else Unites.nombre(Unites.tours_par_minute(valeur), 1)


## Levier continu : « +45 % », « −100 % », « 0 % » ; NAN : « --- % ».
static func texte_fraction(fraction: float) -> String:
	if is_nan(fraction):
		return "--- %"
	var centiemes := roundi(fraction * 100.0)
	if centiemes == 0:
		return "0 %"
	return ("+%d %%" if centiemes > 0 else "−%d %%") % absi(centiemes)


# --- Envoi ---------------------------------------------------------------------------------------------

func _barre_permise() -> bool:
	if not _actif or client == null or _description == null:
		return false
	return _description.commandes.has(Protocole.COMMANDE_BARRE) or not _safrans_commandes.is_empty()


func _lignes_permises() -> bool:
	if not _actif or client == null or _description == null or not tient(Protocole.GROUPE_MACHINES):
		return false
	return _description.commandes.has(_commande_toutes_lignes()) or nombre_lignes() > 1


## Commande de toutes les lignes : regime (pas fixe) ou pas (pas variable).
func _commande_toutes_lignes() -> String:
	return Protocole.COMMANDE_PAS if _pas_variable else Protocole.COMMANDE_REGIME


func _a_envoyer() -> bool:
	return _barres_a_envoyer.has(true) or _leviers_a_envoyer.has(true) or _drapeaux_a_envoyer.has(true) \
			or _modes_a_envoyer.has(true) or _propulseur_a_envoyer or _choisis_a_envoyer


func _regler_barre(indice: int, degres: float) -> void:
	var barre_max := rad_to_deg(_description.barre_max)
	_barres[indice] = clampf(degres, -barre_max, barre_max)
	_barres_a_envoyer[indice] = true


## Levier borné comme le borne le serveur : régime dans [regime_min, regime_max], pas dans [ORDRE_PAS_MIN,
## ORDRE_PAS_MAX] (fraction de P_D_max) ; levier continu (J4) : au pour cent, dans [−1, 1].
func _borner_levier(valeur: float) -> float:
	if _continu:
		return clampf(roundf(valeur / PAS_LEVIER) * PAS_LEVIER, -1.0, 1.0) + 0.0
	if not _pas_variable:
		return clampf(valeur, _description.regime_min, _description.regime_max)
	return clampf(valeur, Protocole.ORDRE_PAS_MIN, Protocole.ORDRE_PAS_MAX)


## Fraction d'un levier continu retenue par l'accusé pour la ligne `indice` (pas ou régime, suffixés ou communs) ;
## NAN si l'accusé n'en porte pas.
func _fraction_retenue(ordres: Dictionary, indice: int) -> float:
	var valeur := _retenue(ordres, commande_ligne(indice), _commande_toutes_lignes())
	if is_nan(valeur):
		return NAN
	if _pas_variable and ligne_a_modes(indice):
		return clampf(valeur, -1.0, 1.0)
	return fraction_pas(indice, valeur) if _pas_variable else fraction_regime(valeur)


## Valeur retenue par l'accusé pour `commande`, ou pour `commande_commune` (ordre sans suffixe) ; NAN sinon.
static func _retenue(ordres: Dictionary, commande: String, commande_commune: String) -> float:
	if not commande.is_empty() and ordres.has(commande):
		return float(ordres[commande])
	if not commande_commune.is_empty() and ordres.has(commande_commune):
		return float(ordres[commande_commune])
	return NAN


## Cran voisin de `valeur` : le premier au-dessus (sens > 0) ou au-dessous (sens < 0) ; NAN s'il n'y en a pas.
func _cran_voisin(valeur: float, sens: int) -> float:
	var positions := _description.transmetteur
	if sens > 0:
		for position_transmetteur in positions:
			if valeur_position(position_transmetteur) > valeur + TOLERANCE_LEVIER:
				return valeur_position(position_transmetteur)
	elif sens < 0:
		for i in range(positions.size() - 1, -1, -1):
			if valeur_position(positions[i]) < valeur - TOLERANCE_LEVIER:
				return valeur_position(positions[i])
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
	# Commande perdue entre l'action et l'envoi : les ordres des groupes qu'elle ne tient plus ne partent pas (le serveur
	# refuserait le message entier).
	for i in _barres_a_envoyer.size():
		_barres_a_envoyer[i] = _barres_a_envoyer[i] and tient_safran(i)
	if not tient(Protocole.GROUPE_MACHINES):
		_leviers_a_envoyer.fill(false)
		_drapeaux_a_envoyer.fill(false)
		_modes_a_envoyer.fill(false)
	if not tient(Protocole.GROUPE_PROPULSEURS):
		_propulseur_a_envoyer = false
		_choisis_a_envoyer = false
	var ordres := {}
	# Barre : « barre » quand tous les safrans changent pour la même valeur (ou barre commune), barre_<nom> sinon.
	var barres := _a_regrouper(_barres, _barres_a_envoyer, Protocole.COMMANDE_BARRE)
	for i: int in barres:
		ordres[Protocole.COMMANDE_BARRE if i < 0 else commande_safran(i)] = deg_to_rad(_barres[maxi(i, 0)])
	# Lignes : « regime » (« pas ») quand toutes changent pour la même valeur, regime_<nom> (pas_<nom>) sinon ; leviers
	# continus (J4) : l'ordre de chaque ligne changée dans son mode (ordre_continu), « mode » quand toutes changent pour
	# le même mode, mode_<nom> sinon.
	if _continu:
		for i in _leviers.size():
			if _leviers_a_envoyer[i]:
				ordres.merge(ordre_continu(i, _leviers[i]), true)
		for i: int in _a_regrouper(_modes, _modes_a_envoyer, Protocole.COMMANDE_MODE):
			ordres[Protocole.COMMANDE_MODE if i < 0 else commande_mode(i)] = _modes[maxi(i, 0)]
	else:
		for i: int in _a_regrouper(_leviers, _leviers_a_envoyer, _commande_toutes_lignes()):
			ordres[_commande_toutes_lignes() if i < 0 else commande_ligne(i)] = _leviers[maxi(i, 0)]
	for i in _drapeaux.size():
		if _drapeaux_a_envoyer[i]:
			ordres[commande_drapeau(i)] = 1.0 if _drapeaux[i] else 0.0
	if _propulseur_a_envoyer and not _propulseurs_commandes.is_empty():
		var commande := Protocole.COMMANDE_PROPULSEUR if _propulseurs_commandes.size() > 1 \
				else Protocole.PREFIXE_PROPULSEUR + _propulseurs_commandes[0].nom
		ordres[commande] = _propulseur
	if _choisis_a_envoyer and _choix_commande:
		ordres[Protocole.COMMANDE_CHOIX_PROPULSEURS] = float(_choisis)
	_barres_a_envoyer.fill(false)
	_leviers_a_envoyer.fill(false)
	_drapeaux_a_envoyer.fill(false)
	_modes_a_envoyer.fill(false)
	_propulseur_a_envoyer = false
	_choisis_a_envoyer = false
	if client == null or _description == null or ordres.is_empty():
		return
	var id := client.envoyer_ordres(_description.nom, ordres)
	if id >= 0:
		_dernier_id = id
		_prochain_envoi_ms = Time.get_ticks_msec() + roundi(PERIODE_ENVOI * 1000.0)


## Indices à envoyer : [−1] (commande commune `commune`) si toutes les pièces changent pour la même valeur et que
## le navire accepte `commune`, sinon les indices des pièces changées.
func _a_regrouper(valeurs: PackedFloat64Array, a_envoyer: Array[bool], commune: String) -> Array[int]:
	var indices: Array[int] = []
	for i in valeurs.size():
		if a_envoyer[i]:
			indices.append(i)
	if indices.is_empty():
		return indices
	var toutes_egales := indices.size() == valeurs.size()
	for i in indices:
		toutes_egales = toutes_egales and valeurs[i] == valeurs[0]
	if toutes_egales and _description != null and _description.commandes.has(commune):
		return [-1]
	return indices


# --- Construction selon le navire -------------------------------------------------------------------------

## Safrans commandés un à un : une rangée chacun sous la barre commune (nom, curseur au degré, barre voulue).
func _construire_safrans() -> void:
	for rangee in _rangees_safrans:
		(rangee["rangee"] as Control).queue_free()
	_rangees_safrans.clear()
	if _bouton_couplage == null:
		# 0.15.1 : bouton lumineux du couplage des safrans (éclairé : couplés), au bout des boutons de la barre (le
		# panneau ne grandit pas).
		_bouton_couplage = _bouton("SYNCHRO")
		_bouton_couplage.size_flags_stretch_ratio = 2.0
		_bouton_couplage.pressed.connect(basculer_synchro)
		_boutons_barre[0].get_parent().add_child(_bouton_couplage)
	_bouton_couplage.visible = not _safrans_commandes.is_empty()
	for i in _safrans_commandes.size():
		var nom := _safrans_commandes[i].nom
		var rangee := HBoxContainer.new()
		rangee.add_theme_constant_override("separation", 8)
		_case_barre.add_child(rangee)
		var etiquette := _etiquette("Safran " + nom_ligne(nom), &"Legende")
		etiquette.custom_minimum_size = Vector2(64.0, 0.0)
		etiquette.add_theme_color_override("font_color", _couleur_ligne_nommee(nom))
		rangee.add_child(etiquette)
		var curseur := HSlider.new()
		curseur.focus_mode = Control.FOCUS_NONE
		curseur.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		curseur.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		curseur.step = 1.0
		curseur.min_value = _curseur_barre.min_value
		curseur.max_value = _curseur_barre.max_value
		curseur.tick_count = _curseur_barre.tick_count
		curseur.ticks_on_borders = true
		curseur.tooltip_text = "Safran %s seul" % ("bâbord" if nom == "babord" else ("tribord" if nom == "tribord" else nom))
		curseur.value_changed.connect(func(valeur: float) -> void: barre_safran_a(i, valeur))
		rangee.add_child(curseur)
		var texte := _etiquette("", &"ValeurMoyenne")
		texte.custom_minimum_size = Vector2(LARGEUR_VALEUR, 0.0)
		texte.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		rangee.add_child(texte)
		_rangees_safrans.append({"rangee": rangee, "curseur": curseur, "texte": texte})
		_brancher_molette(rangee, _molette_safran.bind(i))
		_brancher_molette(curseur, _molette_safran.bind(i))


## Boutons du transmetteur : une colonne (une ligne d'arbres, comme en 0.4.0), ou la grille bâbord, position,
## tribord (plusieurs lignes, rangées de la plus forte position en haut, leviers voulus en tête, drapeaux en bas).
func _construire_transmetteur() -> void:
	for bouton in _boutons_transmetteur:
		bouton.queue_free()
	_boutons_transmetteur.clear()
	for enfant in _grille_lignes.get_children():
		enfant.queue_free()
	_boutons_lignes.clear()
	_boutons_positions.clear()
	_regimes_lignes.clear()
	for enfant in _rangee_drapeaux.get_children():
		enfant.queue_free()
	_boutons_drapeaux.clear()
	_rangee_drapeaux.visible = false
	for enfant in _boite_leviers.get_children():
		enfant.queue_free()
	_rangees_leviers.clear()
	_boutons_toutes.clear()
	_boutons_mode.clear()
	_rangee_mode = null
	var lignes := nombre_lignes()
	_boite_transmetteur.visible = lignes == 1
	_grille_lignes.visible = lignes > 1 and not _continu
	_boite_leviers.visible = _continu
	_grille_lignes.columns = lignes + 1
	_ecrire(_titre_transmetteur, "TRANSMETTEUR" if lignes == 1 else ("LEVIERS" if _continu else "TRANSMETTEURS"))
	if lignes == 1:
		for i in _description.transmetteur.size():
			var position_transmetteur := _description.transmetteur[i]
			var bouton := _bouton_position(position_transmetteur)
			bouton.pressed.connect(leviers_a.bind(valeur_position(position_transmetteur)))
			_boutons_transmetteur.append(bouton)
			_boite_transmetteur.add_child(bouton)
			_boite_transmetteur.move_child(bouton, 0)   # la position la plus forte en haut
		return
	if _continu:
		_construire_leviers_continus()
	else:
		_construire_grille_lignes()
	_construire_drapeaux()


## Plusieurs lignes à crans (navire décrit sans leviers continus) : colonne de la première ligne, positions, puis les
## autres lignes (bâbord, positions, tribord pour un bi-hélice) ; en tête, le levier voulu de chaque ligne.
func _construire_grille_lignes() -> void:
	var lignes := nombre_lignes()
	for ligne_grille in lignes:
		_boutons_lignes.append([])
	var colonnes := _colonnes_grille(lignes)
	for colonne: int in colonnes:
		if colonne < 0:
			var legende := _etiquette("pas voulu, %" if _pas_variable else "régime voulu, tr/min", &"Legende")
			legende.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			legende.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			_grille_lignes.add_child(legende)
			continue
		var regime := _etiquette("", &"ValeurMoyenne")
		regime.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		regime.mouse_filter = Control.MOUSE_FILTER_PASS
		_brancher_molette(regime, _molette_levier.bind(colonne))
		_grille_lignes.add_child(regime)
		_regimes_lignes.append(regime)
	for i in range(_description.transmetteur.size() - 1, -1, -1):
		var position_transmetteur := _description.transmetteur[i]
		var valeur := valeur_position(position_transmetteur)
		for colonne: int in colonnes:
			if colonne < 0:
				var centre := _bouton_position(position_transmetteur, false)
				centre.tooltip_text = "Toutes les lignes : " + position_transmetteur.libelle
				centre.pressed.connect(leviers_a.bind(valeur))
				_grille_lignes.add_child(centre)
				_boutons_positions.append(centre)
				continue
			var bouton := _bouton(nom_ligne(_description.helices[colonne].nom))
			bouton.size_flags_horizontal = Control.SIZE_FILL
			bouton.custom_minimum_size = Vector2(56.0, 0.0)
			bouton.add_theme_color_override("font_color", _couleur_ligne(colonne))
			bouton.tooltip_text = "Ligne %s : %s" % [nom_ligne(_description.helices[colonne].nom),
					position_transmetteur.libelle]
			bouton.pressed.connect(levier_a.bind(colonne, valeur))
			_brancher_molette(bouton, _molette_levier.bind(colonne))
			_grille_lignes.add_child(bouton)
			(_boutons_lignes[colonne] as Array).append(bouton)
	_boutons_positions.reverse()
	for ligne_grille in lignes:
		(_boutons_lignes[ligne_grille] as Array).reverse()   # même ordre que _description.transmetteur


## Leviers continus (J4) : une rangée par ligne (nom, −1, curseur de −100 à +100 %, +1, levier voulu), puis une rangée
## pour toutes les lignes (−1, Stop, +1) et, à pas variable avec modes, le sélecteur manœuvre ou combiné.
func _construire_leviers_continus() -> void:
	for i in nombre_lignes():
		var nom := _description.helices[i].nom
		var rangee := HBoxContainer.new()
		rangee.add_theme_constant_override("separation", 4)
		_boite_leviers.add_child(rangee)
		var etiquette := _etiquette(nom_ligne(nom), &"Legende")
		etiquette.custom_minimum_size = Vector2(22.0, 0.0)
		etiquette.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		etiquette.add_theme_color_override("font_color", _couleur_ligne_nommee(nom))
		rangee.add_child(etiquette)
		var moins := _bouton_pas_levier("−1", i, -1)
		rangee.add_child(moins)
		var curseur := HSlider.new()
		curseur.focus_mode = Control.FOCUS_NONE
		curseur.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		curseur.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		curseur.min_value = -100.0
		curseur.max_value = 100.0
		curseur.step = PAS_LEVIER * 100.0
		curseur.tick_count = 5
		curseur.ticks_on_borders = true
		curseur.tooltip_text = "Levier %s : de −100 %% (arrière toute) à +100 %% (avant toute)" % nom_ligne(nom)
		curseur.value_changed.connect(func(valeur: float) -> void: levier_a(i, valeur / 100.0))
		rangee.add_child(curseur)
		rangee.add_child(_bouton_pas_levier("+1", i, 1))
		var texte := _etiquette("", &"ValeurMoyenne")
		texte.custom_minimum_size = Vector2(64.0, 0.0)
		texte.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		rangee.add_child(texte)
		_rangees_leviers.append({"curseur": curseur, "texte": texte})
		_brancher_molette(rangee, _molette_levier.bind(i))
		_brancher_molette(curseur, _molette_levier.bind(i))
	var toutes := HBoxContainer.new()
	toutes.add_theme_constant_override("separation", 4)
	_boite_leviers.add_child(toutes)
	var legende := _etiquette("Toutes", &"Legende")
	legende.custom_minimum_size = Vector2(22.0, 0.0)
	legende.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	toutes.add_child(legende)
	var moins_toutes := _bouton_pas_levier("−1", -1, -1)
	var stop := _bouton("Stop")
	stop.tooltip_text = "Toutes les lignes à 0 %"
	stop.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	stop.custom_minimum_size = Vector2(64.0, 0.0)
	stop.pressed.connect(leviers_a.bind(0.0))
	_brancher_molette(stop, _molette_levier.bind(-1))
	var plus_toutes := _bouton_pas_levier("+1", -1, 1)
	_boutons_toutes = [moins_toutes, stop, plus_toutes]
	for bouton in _boutons_toutes:
		toutes.add_child(bouton)
	_brancher_molette(toutes, _molette_levier.bind(-1))
	if not modes_permis():
		return
	# Sélecteur de mode sur la même rangée (panneau compact : E-Flexer sans défilement à 1600 × 900).
	_rangee_mode = toutes
	var separateur := VSeparator.new()
	toutes.add_child(separateur)
	for mode: float in [Protocole.MODE_MANOEUVRE, Protocole.MODE_COMBINE]:
		var bouton := _bouton("Manœuvre" if mode == Protocole.MODE_MANOEUVRE else "Combiné")
		bouton.tooltip_text = "Mode manœuvre : régime constant, le levier ordonne le pas" \
				if mode == Protocole.MODE_MANOEUVRE else "Mode combiné : le levier ordonne régime et pas (combinateur)"
		bouton.pressed.connect(regler_mode.bind(mode))
		_rangee_mode.add_child(bouton)
		_boutons_mode.append(bouton)


## Bouton −1 ou +1 d'un levier continu (`ligne` −1 : toutes les lignes).
func _bouton_pas_levier(texte: String, ligne: int, sens: int) -> Button:
	var bouton := _bouton(texte)
	bouton.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	bouton.custom_minimum_size = Vector2(34.0, 0.0)
	bouton.tooltip_text = ("Toutes les lignes" if ligne < 0 else "Levier") + " : 1 %% vers %s" % (
			"l'avant" if sens > 0 else "l'arrière")
	bouton.pressed.connect(levier_de.bind(ligne, sens))
	_brancher_molette(bouton, _molette_levier.bind(ligne))
	return bouton


## Drapeaux (pas variable) : sous la grille ou les leviers, un bouton par ligne qui l'accepte, dans l'ordre des
## colonnes de la grille.
func _construire_drapeaux() -> void:
	var lignes := nombre_lignes()
	var colonnes := _colonnes_grille(lignes)
	var avec_drapeau := false
	for ligne_grille in lignes:
		_boutons_drapeaux.append(null)
		avec_drapeau = avec_drapeau or drapeau_permis(ligne_grille)
	if not avec_drapeau:
		return
	_rangee_drapeaux.visible = true
	for colonne: int in colonnes:
		if colonne < 0:
			var legende := _etiquette("ligne débrayée", &"Legende")
			legende.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			legende.tooltip_text = legende.text
			legende.mouse_filter = Control.MOUSE_FILTER_PASS
			legende.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			legende.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			legende.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			_rangee_drapeaux.add_child(legende)
			continue
		if not drapeau_permis(colonne):
			continue
		var nom := nom_ligne(_description.helices[colonne].nom)
		var drapeau := _bouton("Drapeau " + nom)
		drapeau.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		drapeau.tooltip_text = "Ligne %s : mise en drapeau (débrayée), ou embrayage" % nom
		drapeau.pressed.connect(basculer_drapeau.bind(colonne))
		_brancher_molette(drapeau, _molette_levier.bind(colonne))
		_rangee_drapeaux.add_child(drapeau)
		_boutons_drapeaux[colonne] = drapeau


## Colonnes de la grille : la première ligne, les positions (−1), puis les autres lignes.
static func _colonnes_grille(lignes: int) -> Array[int]:
	var colonnes: Array[int] = [0, -1]
	for ligne_grille in range(1, lignes):
		colonnes.append(ligne_grille)
	return colonnes


## Bouton d'une position du transmetteur : libellé à gauche, régime (ou pas) à droite (sans son unité dans la grille
## de plusieurs lignes, où elle est en tête et où la colonne est plus étroite).
func _bouton_position(position_transmetteur: Protocole.PositionTransmetteur, avec_unite := true) -> Button:
	var bouton := _bouton(position_transmetteur.libelle)
	bouton.alignment = HORIZONTAL_ALIGNMENT_LEFT
	var regime := _etiquette(texte_levier(valeur_position(position_transmetteur), avec_unite), &"Legende")
	regime.mouse_filter = Control.MOUSE_FILTER_IGNORE
	regime.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	regime.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	bouton.add_child(regime)
	regime.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	regime.offset_right = -10.0
	return bouton


## Propulseurs commandés (J6a : commande commune) : une section, titre « PROPULSEUR D'ÉTRAVE » (un seul) ou
## « PROPULSEURS D'ÉTRAVE » (plusieurs) ; curseur au pour cent, boutons −10, 0, +10, ordre voulu ; plusieurs (0.15.1) :
## plan de l'avant du navire et un bouton lumineux par propulseur (en service ou arrêté, au choix).
func _construire_propulseurs() -> void:
	for enfant in _section_propulseurs.get_children():
		enfant.queue_free()
	_curseurs_propulseurs.clear()
	_textes_propulseurs.clear()
	_boutons_propulseurs.clear()
	_plan_propulseurs = null
	_rangee_propulseurs = null
	_aide_propulseurs = null
	_section_propulseurs.visible = not _propulseurs_commandes.is_empty()
	if _propulseurs_commandes.is_empty():
		return
	var plusieurs := _propulseurs_commandes.size() > 1
	var tous_d_etrave := true
	for propulseur in _propulseurs_commandes:
		tous_d_etrave = tous_d_etrave and propulseur.x > 0.0
	var titre_texte := ("PROPULSEURS D'ÉTRAVE" if tous_d_etrave else "PROPULSEURS") if plusieurs \
			else "PROPULSEUR " + nom_propulseur(_propulseurs_commandes[0].nom).to_upper()
	var titre := _titre(titre_texte, _texte_aide_propulseurs())
	_aide_propulseurs = titre.get_child(1) as Label
	_section_propulseurs.add_child(titre)
	var boite := PanelContainer.new()
	boite.theme_type_variation = &"Case"
	_section_propulseurs.add_child(boite)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", SEPARATION)
	boite.add_child(colonne)
	var glissiere := HBoxContainer.new()
	glissiere.add_theme_constant_override("separation", 6)
	colonne.add_child(glissiere)
	_rangee_propulseurs = glissiere
	var boutons := {}
	for pas: float in [-1.0, 0.0, 1.0]:
		var bouton := _bouton("0" if pas == 0.0 else ("−10" if pas < 0.0 else "+10"))
		bouton.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		bouton.custom_minimum_size = Vector2(46.0 if pas != 0.0 else 34.0, 0.0)
		if pas != 0.0:
			bouton.add_theme_color_override("font_color", Habillage.TRIBORD if pas > 0.0 else Habillage.BABORD)
			bouton.tooltip_text = "10 %% vers %s" % ("tribord" if pas > 0.0 else "bâbord")
			bouton.pressed.connect(propulseur_de.bind(pas))
		else:
			bouton.tooltip_text = "Propulseurs à zéro" if plusieurs else "Propulseur à zéro"
			bouton.pressed.connect(propulseur_zero)
		boutons[pas] = bouton
		_boutons_propulseurs.append(bouton)
	glissiere.add_child(boutons[-1.0])
	var curseur := HSlider.new()
	curseur.focus_mode = Control.FOCUS_NONE
	curseur.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	curseur.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	curseur.min_value = -100.0
	curseur.max_value = 100.0
	curseur.step = PAS_FIN_PROPULSEUR * 100.0
	curseur.tick_count = 21
	curseur.ticks_on_borders = true
	curseur.value_changed.connect(func(valeur: float) -> void: propulseur_a(valeur / 100.0))
	glissiere.add_child(curseur)
	_curseurs_propulseurs.append(curseur)
	glissiere.add_child(boutons[1.0])
	glissiere.add_child(boutons[0.0])
	var texte := _etiquette("", &"ValeurMoyenne")
	texte.custom_minimum_size = Vector2(LARGEUR_VALEUR, 0.0)
	texte.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	glissiere.add_child(texte)
	_textes_propulseurs.append(texte)
	_brancher_molette(glissiere, _molette_propulseur)
	_brancher_molette(curseur, _molette_propulseur)
	if not _choix_commande:
		return
	_plan_propulseurs = PlanPropulseurs.new()
	_plan_propulseurs.commandes = self
	_plan_propulseurs.custom_minimum_size = Vector2(0.0, 44.0)
	colonne.add_child(_plan_propulseurs)


## Rappel des touches de la ligne : « R F Bd » (touches de la table pour babord et tribord).
func _texte_aide_ligne(indice: int) -> String:
	if _description == null or indice >= _description.helices.size():
		return ""
	var nom := _description.helices[indice].nom
	var touches := str(_aides.get(nom, ""))
	return "" if touches.is_empty() else touches + " " + nom_ligne(nom)


static func _couleur_ligne(indice: int) -> Color:
	return Habillage.BABORD if indice == 0 else (Habillage.TRIBORD if indice == 1 else Habillage.TEXTE)


static func _couleur_ligne_nommee(nom: String) -> Color:
	return Habillage.BABORD if nom == "babord" else (Habillage.TRIBORD if nom == "tribord" else Habillage.TEXTE)


# --- Affichage ------------------------------------------------------------------------------------------

func _rafraichir() -> void:
	if _texte_barre == null:
		return
	var avec_navire := _actif and _description != null
	var barre_permise := avec_navire and _barre_permise()
	var regime_permis := avec_navire and _lignes_permises()
	_curseur_barre.editable = barre_permise
	for bouton in _boutons_barre:
		bouton.disabled = not barre_permise
	var barre := barre_voulue()
	_curseur_barre.set_value_no_signal(barre)
	if avec_navire and barres_separees():
		_ecrire(_texte_barre, "séparées")
		_colorer(_texte_barre, Habillage.AVERTISSEMENT)
	else:
		_ecrire(_texte_barre, Unites.texte_barre(deg_to_rad(barre)) if avec_navire else "--°")
		var couleur_barre := Habillage.TEXTE_FORT
		if absf(barre) >= 0.05:
			couleur_barre = Habillage.TRIBORD if barre > 0.0 else Habillage.BABORD
		_colorer(_texte_barre, couleur_barre if avec_navire else Habillage.TEXTE_ATTENUE)
	if _bouton_couplage != null:
		_bouton_couplage.theme_type_variation = &"BoutonActif" if synchro() else &""
	for i in _rangees_safrans.size():
		var curseur := _rangees_safrans[i]["curseur"] as HSlider
		curseur.editable = barre_permise and safran_actif(i)
		curseur.set_value_no_signal(_barres[i])
		var texte := _rangees_safrans[i]["texte"] as Label
		_ecrire(texte, Unites.texte_barre(deg_to_rad(_barres[i])) if avec_navire else "--°")
		var couleur := Habillage.TEXTE_FORT
		if absf(_barres[i]) >= 0.05:
			couleur = Habillage.TRIBORD if _barres[i] > 0.0 else Habillage.BABORD
		_colorer(texte, couleur if avec_navire else Habillage.TEXTE_ATTENUE)

	if _boite_transmetteur.visible:
		_rafraichir_une_ligne(avec_navire, regime_permis)
	elif _continu:
		_rafraichir_leviers(avec_navire, regime_permis)
	else:
		_rafraichir_lignes(avec_navire, regime_permis)
	_rafraichir_propulseurs(avec_navire)


## Une ligne d'arbres : boutons du transmetteur, levier voulu dans le titre (0.4.0).
func _rafraichir_une_ligne(avec_navire: bool, regime_permis: bool) -> void:
	var sur_une_position := false
	if _description != null:
		for i in _boutons_transmetteur.size():
			var allume := avec_navire \
					and absf(valeur_position(_description.transmetteur[i]) - _leviers[0]) <= TOLERANCE_LEVIER
			sur_une_position = sur_une_position or allume
			_boutons_transmetteur[i].disabled = not regime_permis
			_boutons_transmetteur[i].theme_type_variation = &"BoutonActif" if allume else &""
	var texte_regime := str(_aides["transmetteur"]) + "   "
	if avec_navire:
		texte_regime += ("ordre " if sur_une_position else "hors position ") + texte_levier(_leviers[0])
	_ecrire(_texte_regime, texte_regime)
	_colorer(_texte_regime, Habillage.AVERTISSEMENT if avec_navire and not sur_une_position else Habillage.TEXTE_ATTENUE)


## Leviers continus (J4) : curseurs, leviers voulus (orange en arrière), modes, drapeaux.
func _rafraichir_leviers(avec_navire: bool, regime_permis: bool) -> void:
	for i in _rangees_leviers.size():
		var curseur := _rangees_leviers[i]["curseur"] as HSlider
		curseur.editable = regime_permis
		curseur.set_value_no_signal(_leviers[i] * 100.0)
		var texte := _rangees_leviers[i]["texte"] as Label
		_ecrire(texte, texte_fraction(_leviers[i]) if avec_navire else "--- %")
		var couleur := Habillage.TEXTE_FORT
		if _leviers[i] < -0.0049:
			couleur = Habillage.AVERTISSEMENT
		_colorer(texte, couleur if avec_navire else Habillage.TEXTE_ATTENUE)
	for bouton in _boutons_toutes:
		bouton.disabled = not regime_permis
	for parent: Control in _rangees_leviers.map(func(r: Dictionary) -> Control: return (r["curseur"] as Control).get_parent()):
		for enfant in parent.get_children():
			if enfant is Button:
				(enfant as Button).disabled = not regime_permis
	for k in _boutons_mode.size():
		var mode := Protocole.MODE_MANOEUVRE if k == 0 else Protocole.MODE_COMBINE
		var tous := avec_navire
		for i in _modes.size():
			tous = tous and (commande_mode(i).is_empty() or _modes[i] == mode)
		_boutons_mode[k].disabled = not avec_navire
		_boutons_mode[k].theme_type_variation = &"BoutonActif" if tous else &""
	_rafraichir_drapeaux(avec_navire)
	var rappels := PackedStringArray()
	if not str(_aides["transmetteur"]).is_empty():
		rappels.append(str(_aides["transmetteur"]) + " toutes")
	for indice in _leviers.size():
		var rappel := _texte_aide_ligne(indice)
		if not rappel.is_empty():
			rappels.append(rappel)
	_ecrire(_texte_regime, "   ".join(rappels) + ("   1 %" if not rappels.is_empty() else ""))
	_colorer(_texte_regime, Habillage.TEXTE_ATTENUE)


## Drapeaux allumés (orange) des lignes voulues en drapeau.
func _rafraichir_drapeaux(avec_navire: bool) -> void:
	for indice in _boutons_drapeaux.size():
		var drapeau := _boutons_drapeaux[indice]
		if drapeau == null:
			continue
		drapeau.disabled = not avec_navire
		var en_drapeau := avec_navire and _drapeaux[indice]
		var nom := nom_ligne(_description.helices[indice].nom)
		# 0.15.1 : libellé fixe ; l'état se lit au bouton éclairé (orange), pas à un mot.
		_ecrire_bouton(drapeau, "Drapeau " + nom)
		drapeau.theme_type_variation = &"BoutonPause" if en_drapeau else &""


## Plusieurs lignes : bouton de chaque ligne allumé à sa position, bouton central quand toutes y sont ; levier
## voulu de chaque ligne en tête de sa colonne (orange hors position) ; drapeaux allumés (orange) en drapeau.
func _rafraichir_lignes(avec_navire: bool, regime_permis: bool) -> void:
	for indice in _boutons_lignes.size():
		var sur_une_position := false
		var boutons: Array = _boutons_lignes[indice]
		for i in boutons.size():
			var allume := avec_navire \
					and absf(valeur_position(_description.transmetteur[i]) - _leviers[indice]) <= TOLERANCE_LEVIER
			sur_une_position = sur_une_position or allume
			(boutons[i] as Button).disabled = not regime_permis
			(boutons[i] as Button).theme_type_variation = &"BoutonActif" if allume else &""
		if indice < _regimes_lignes.size():
			var texte := texte_levier(_leviers[indice], false) if avec_navire else ("---" if _pas_variable else "--,-")
			_ecrire(_regimes_lignes[indice], texte)
			_colorer(_regimes_lignes[indice], (Habillage.TEXTE_FORT if sur_une_position else Habillage.AVERTISSEMENT)
					if avec_navire else Habillage.TEXTE_ATTENUE)
	for i in _boutons_positions.size():
		var toutes := avec_navire
		for indice in _leviers.size():
			toutes = toutes and absf(valeur_position(_description.transmetteur[i]) - _leviers[indice]) <= TOLERANCE_LEVIER
		_boutons_positions[i].disabled = not regime_permis
		_boutons_positions[i].theme_type_variation = &"BoutonActif" if toutes else &""
	_rafraichir_drapeaux(avec_navire)
	var rappels := PackedStringArray()
	if not str(_aides["transmetteur"]).is_empty():
		rappels.append(str(_aides["transmetteur"]) + " toutes")
	for indice in _leviers.size():
		var rappel := _texte_aide_ligne(indice)
		if not rappel.is_empty():
			rappels.append(rappel)
	_ecrire(_texte_regime, "   ".join(rappels))
	_colorer(_texte_regime, Habillage.TEXTE_ATTENUE)


func _rafraichir_propulseurs(avec_navire: bool) -> void:
	for i in _curseurs_propulseurs.size():
		_curseurs_propulseurs[i].editable = avec_navire
		_curseurs_propulseurs[i].set_value_no_signal(_propulseur * 100.0)
		_ecrire(_textes_propulseurs[i], Unites.texte_propulseur(_propulseur) if avec_navire else "--- %")
		var couleur := Habillage.TEXTE_FORT
		if absf(_propulseur) >= 0.005:
			couleur = Habillage.TRIBORD if _propulseur > 0.0 else Habillage.BABORD
		_colorer(_textes_propulseurs[i], couleur if avec_navire else Habillage.TEXTE_ATTENUE)
	for bouton in _boutons_propulseurs:
		bouton.disabled = not avec_navire
	# 0.15.1 : sans puissance (mode requis de la machine), curseur et boutons grisés, plan sombre.
	if _rangee_propulseurs != null:
		var grise := Color(1.0, 1.0, 1.0, 0.4) if avec_navire and not propulseurs_alimentes() else Color.WHITE
		if _rangee_propulseurs.modulate != grise:
			_rangee_propulseurs.modulate = grise
	if _plan_propulseurs != null:
		_plan_propulseurs.queue_redraw()


# --- Molette --------------------------------------------------------------------------------------------

## La molette au-dessus de `controle` (ou de ce qu'il contient qui la laisse passer) appelle `action(sens, maj)` :
## sens +1 pour un cran vers le haut, −1 vers le bas ; maj : Maj tenue.
func _brancher_molette(controle: Control, action: Callable) -> void:
	controle.gui_input.connect(_sur_molette.bind(controle, action))


## Cran de molette sur une commande, pris avant le traitement du curseur lui-même : donné à son action en session ;
## pendant un défilement en cours, il fait défiler le panneau (du pas de défilement de Godot : un huitième de page) et
## prolonge ce défilement, même en butée où l'ascenseur ne bouge plus.
func _sur_molette(evenement: InputEvent, controle: Control, action: Callable) -> void:
	var bouton := evenement as InputEventMouseButton
	if bouton == null or not bouton.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		return
	controle.accept_event()
	var sens := 1 if bouton.button_index == MOUSE_BUTTON_WHEEL_UP else -1
	if Time.get_ticks_msec() - _dernier_defilement_ms < DELAI_DEFILEMENT * 1000.0:
		if bouton.pressed and _defilement != null:
			_dernier_defilement_ms = Time.get_ticks_msec()
			var ascenseur := _defilement.get_v_scroll_bar()
			ascenseur.value -= sens * ascenseur.page / 8.0 * bouton.factor
		return
	if bouton.pressed and actif():
		var crans := crans_molette(bouton)
		for i in absi(crans):
			action.call(signi(crans), bouton.shift_pressed)


## Crans entiers d'un appui de molette (> 0 vers le haut) : un par cran d'une souris ; les fractions d'un pavé tactile
## (factor < 1) s'additionnent jusqu'au cran entier, oubliées au changement de sens ou après DELAI_CUMUL_MOLETTE s.
func crans_molette(bouton: InputEventMouseButton) -> int:
	var sens := 1.0 if bouton.button_index == MOUSE_BUTTON_WHEEL_UP else -1.0
	var maintenant := Time.get_ticks_msec()
	if signf(_cumul_molette) != sens or maintenant - _derniere_molette_ms > DELAI_CUMUL_MOLETTE * 1000.0:
		_cumul_molette = 0.0
	_derniere_molette_ms = maintenant
	_cumul_molette += sens * (bouton.factor if bouton.factor > 0.0 else 1.0)
	var crans := int(_cumul_molette + sens * 1e-6)   # partie entière, vers zéro
	_cumul_molette -= crans
	return crans


## Le panneau a défilé (molette hors des commandes, barre de défilement) : les crans qui suivent le font défiler.
func _sur_defilement(_valeur: float) -> void:
	_dernier_defilement_ms = Time.get_ticks_msec()


## Cran de molette reçu par le panneau hors des commandes, quand il peut défiler : défilement en cours, même en butée
## où l'ascenseur ne bouge plus (sans quoi les crans suivants d'un même geste donneraient des ordres une fois
## DELAI_DEFILEMENT écoulé). Un panneau qui tient sans défiler ne compte pas.
func _sur_molette_panneau(evenement: InputEvent) -> void:
	var bouton := evenement as InputEventMouseButton
	if bouton == null or not bouton.pressed or not bouton.button_index in [MOUSE_BUTTON_WHEEL_UP,
			MOUSE_BUTTON_WHEEL_DOWN]:
		return
	var ascenseur := _defilement.get_v_scroll_bar()
	if ascenseur.max_value - ascenseur.page > 0.0:
		_dernier_defilement_ms = Time.get_ticks_msec()


func _molette_barre(sens: int, maj: bool) -> void:
	barre_de(sens * (5.0 if maj else 1.0))


func _molette_safran(sens: int, maj: bool, indice: int) -> void:
	barre_safran_de(indice, sens * (5.0 if maj else 1.0))


func _molette_levier(sens: int, _maj: bool, ligne: int) -> void:
	levier_molette(ligne, sens)


## Rappel des touches des propulseurs : ordre commun, et nombre en service s'il se commande (J6a).
func _texte_aide_propulseurs() -> String:
	var texte := str(_aides["propulseur"])
	var en_service := str(_aides.get("en_service", ""))
	if _choix_commande and not en_service.is_empty():
		texte += "   %s  en service" % en_service
	return texte


func _molette_propulseur(sens: int, _maj: bool) -> void:
	propulseur_de(sens)


# --- Construction ---------------------------------------------------------------------------------------

func _titre(texte: String, touches: String) -> HBoxContainer:
	var rangee := HBoxContainer.new()
	rangee.add_child(_etiquette(texte, &"Titre"))
	var aide := _etiquette(touches, &"Legende")
	aide.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	aide.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	rangee.add_child(aide)
	return rangee


func _case() -> VBoxContainer:
	var boite := PanelContainer.new()
	boite.theme_type_variation = &"Case"
	add_child(boite)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", SEPARATION)
	boite.add_child(colonne)
	return colonne


func _etiquette(texte: String, variation: StringName) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = variation
	return etiquette


## 0.15.1 : plan de l'avant du navire (étrave à droite) et boutons lumineux des propulseurs, dessinés dans les couleurs
## du poste : éclairé (accent) quand le propulseur est voulu en service, sombre sinon ; sans puissance ou hors session,
## tous sombres et sans effet. Un clic sur un bouton le bascule (Commandes.basculer_propulseur).
class PlanPropulseurs extends Control:
	const HabillagePlan := preload("res://poste/habillage.gd")
	# Fonctions statiques du plan, par le fichier (pas par le class_name : démarrage sans cache des classes).
	const _Plan := preload("res://poste/commandes.gd")
	var commandes: Commandes = null

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		focus_mode = Control.FOCUS_NONE

	func _cadre() -> Rect2:
		var largeur := minf(size.x - 4.0, 250.0)
		return Rect2((size.x - largeur) * 0.5, 2.0, largeur, size.y - 4.0)

	func _actif() -> bool:
		return commandes != null and commandes.actif() and commandes.propulseurs_alimentes()

	func _draw() -> void:
		if commandes == null:
			return
		var cadre := _cadre()
		var contour := _Plan.contour_plan(cadre)
		draw_colored_polygon(contour, HabillagePlan.CASE)
		draw_polyline(contour, HabillagePlan.BORDURE, 1.5, true)
		draw_dashed_line(contour[0], contour[-1], HabillagePlan.BORDURE, 1.0, 4.0)
		var propulseurs := commandes.propulseurs_commandes()
		var rects := _Plan.rectangles_plan(propulseurs, cadre)
		var actif := _actif()
		var police := get_theme_default_font()
		for i in rects.size():
			var allume := actif and commandes.propulseur_choisi(i)
			var rect := rects[i]
			var style := StyleBoxFlat.new()
			style.set_corner_radius_all(5)
			style.set_border_width_all(1)
			style.bg_color = HabillagePlan.ACCENT if allume else HabillagePlan.FOND
			style.border_color = HabillagePlan.ACCENT.lightened(0.35) if allume else HabillagePlan.BORDURE
			draw_style_box(style, rect)
			if not allume:
				draw_rect(Rect2(rect.position.x + 5.0, rect.end.y - 5.0, rect.size.x - 10.0, 2.0),
						Color(HabillagePlan.ACCENT, 0.45 if actif else 0.2))
			var libelle := _Plan.nom_court_propulseur(propulseurs[i].nom)
			var largeur := police.get_string_size(libelle, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
			draw_string(police, Vector2(rect.get_center().x - largeur * 0.5, rect.get_center().y + 5.0), libelle,
					HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("101418") if allume
					else (HabillagePlan.TEXTE if actif else HabillagePlan.TEXTE_ATTENUE))

	func _gui_input(event: InputEvent) -> void:
		var bouton := event as InputEventMouseButton
		if bouton == null or bouton.button_index != MOUSE_BUTTON_LEFT or not bouton.pressed:
			return
		accept_event()
		if not _actif():
			return
		var rects := _Plan.rectangles_plan(commandes.propulseurs_commandes(), _cadre())
		for i in rects.size():
			if rects[i].grow(2.0).has_point(bouton.position):
				commandes.basculer_propulseur(i)
				queue_redraw()
				return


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


static func _ecrire_bouton(bouton: Button, texte: String) -> void:
	if bouton.text != texte:
		bouton.text = texte
