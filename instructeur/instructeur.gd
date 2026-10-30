# ETDEL © 2026 — poste instructeur de Pytheas (J6a) : préparation et suivi de l'exercice, en vérité, sans conduite
#
# Application à part (scène instructeur/instructeur.tscn du projet phileas, exportée en Pytheas-Instructeur.exe),
# ouverte par le serveur lui-même au démarrage : il lui remet sa clé secrète par un fichier local (--cle-fichier), et
# seul le client qui la présente obtient le rôle instructeur. Le poste instructeur paramètre et suit l'exercice ; il ne
# conduit jamais un navire (aucune commande de barre, de machine ni de propulseur ; le serveur refuserait ses ordres).
#
# Disposition : bandeau en haut (connexion, état de l'exercice, heure de simulation, Lancer, Pause ou Reprise,
# accélération, Arrêter) ; carte 2D en vérité à gauche (poste/carte_2d.gd, la même que celle de Phileas : tous les
# navires avec leur nom et leur vecteur, navire choisi entouré, navires figés en rouge) ; panneau d'environnement
# (poste/environnement.gd, celui de Phileas jusqu'en 0.12.0 : vent, courant, visibilité, réglables aussi à chaud ;
# en dessous, date et heure de début de l'exercice, réglées pendant la préparation seulement, demande d'ETDEL) ;
# panneau de droite : exercice (zone, scénario à charger, enregistrement de la préparation), navires de la préparation
# (ajout depuis la bibliothèque, retrait, cap et vitesse initiale, cabine attribuée ; un clic gauche sur la carte place
# le navire choisi pendant la préparation), navires figés (Libérer) et cabines connectées.
# 0.13.2 (décisions d'ETDEL) : fermer ce poste n'arrête plus le serveur (l'exercice continue ; le serveur le rouvre sur
# Entrée dans sa console, avec une nouvelle clé) ; le bouton « Arrêter le serveur » (bandeau, à droite), après
# confirmation, demande l'arrêt du serveur (message arret_serveur) ; le poste se ferme quand le serveur s'arrête à sa
# demande. Un seul poste instructeur à la fois : un second est refusé par le serveur, et le bandeau le dit. Les
# scénarios enregistrés vont dans enregistrements/scenarios (jamais dans la bibliothèque, qu'une mise à jour remplace).
# 0.15.1 (demande d'ETDEL : « le poste instructeur devrait indiquer sa véritable IP, ce qui faciliterait la connexion
# des cabines ») : une fois connecté, le bandeau donne, bien en vue à côté du voyant, à la place de l'adresse de
# connexion du poste (127.0.0.1, gardée en infobulle), l'adresse où les cabines trouvent le serveur, publiée par le
# serveur (bienvenue.reseau) : « Cabines : 192.168.1.10 — port 47300 » (plusieurs adresses séparées par des virgules,
# la principale d'abord), ou « Cabines : local seulement — port 47300 » si le serveur n'écoute que sur ce PC.
#
# 0.15.2 (demande d'ETDEL : « on ne peut pas déplacer un navire-cabine pendant la pause ; on devrait (déséchouer un
# élève échoué par exemple) ») : exercice en pause, le panneau « Déplacer un navire » règle un cap vrai (celui du
# navire choisi quand la pause commence ou qu'on le choisit) et une vitesse (0 nœud par défaut : navire stoppé) ; un
# clic gauche sur la carte déplace le navire choisi (n'importe lequel : navire d'une cabine, non joué ou figé) à ce
# point (message deplacer) ; « Appliquer sur place » ne change que son cap et sa vitesse. Le serveur garde les ordres de
# la cabine, libère un navire figé (ordres remis à zéro, règles de la 0.13.2), journalise le déplacement (rejeu au bit
# près) et publie aussitôt le navire déplacé. En préparation, le clic place le navire comme avant (préparation).
# Python calcule, Godot affiche : le poste ne tient qu'une copie de la préparation du serveur (salle.preparation) ;
# chaque changement part en entier dans un message preparation (positions par n et e : le serveur calcule lat et lon) et
# la salle renvoyée par le serveur fait foi. Pendant la préparation, le serveur publie les navires à leur position de
# départ (état en pause) : la carte les montre comme pendant l'exercice.
# 0.15.2 (remarque d'ETDEL : en pause, à 1600 px et 125 %, le bandeau débordait et coupait « Arrêter le serveur ») :
# le bandeau tient dans 1280 px logiques dans tous les états (socle/bandeau_souple.gd) : boutons et heure entiers,
# adresse des cabines puis état de l'exercice à la largeur de leur texte tant qu'il y a la place, coupés sinon
# (texte entier en infobulle) ; espacement ramené de 10 à 6 px.
#
# Arguments (poste/arguments.gd) : --serveur, --port-tcp, --port-udp, --cle-fichier, --capture, --capture-apres,
# --quitter-apres, --sans-reglages (impliqué par --capture : aucun réglage de l'utilisateur écrit dans user://),
# --environnement-essai (essais : vent du 270° à 20 nd et courant portant au 090° à 1,5 nd, valeurs d'essai sans source,
# envoyés à l'ouverture de la session ; accusé écrit sur la sortie standard) ; 0.15.1 : --meteo-essai (ciel à 7/8 et
# pluie modérée) ; 0.15.2 : --exercice-essai=SUITE (lancer, pause, reprendre, arreter, deplacer, à leur instant : les
# mêmes fonctions que les boutons et la carte ; une ligne « INSTRUCTEUR essai » par action, avec l'état affiché).
# Panneau d'environnement : vent, courant, visibilité et (0.15.1) météo visuelle (nuages, pluie).
# Journal (sortie standard) : lignes préfixées par « INSTRUCTEUR ». Avec --quitter-apres S, ligne de bilan :
#   INSTRUCTEUR bilan connecte=<true|false> etats=<n> zone=<true|false> navires=<true|false> dernier_pas=<n>
#   erreurs=<n> salle=<true|false>
class_name PosteInstructeur
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")
const ArgumentsPoste := preload("res://poste/arguments.gd")
const Habillage := preload("res://poste/habillage.gd")
const Unites := preload("res://socle/unites.gd")
const Carte2D := preload("res://poste/carte_2d.gd")
const Environnement := preload("res://poste/environnement.gd")
const Manoeuvre := preload("res://poste/manoeuvre.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const EchelleTexte := preload("res://socle/echelle_texte.gd")
const BandeauSouple := preload("res://socle/bandeau_souple.gd")

## Cabines proposées à l'attribution (rang 0 : aucune, navire non joué).
const CABINES: Array[String] = ["", "Cabine 1", "Cabine 2", "Cabine 3", "Cabine 4"]
const ACCELERATIONS: Array[float] = [1.0, 2.0, 5.0, 10.0, 20.0]
const LARGEUR_PANNEAU := 430.0
const TAILLE_ACCES := 17               # px : adresse des cabines dans le bandeau (0.15.1)
## 0.15.2 : px entre les éléments du bandeau (10 jusqu'à la 0.15.1) et planchers des libellés souples (adresse des
## cabines ou connexion, état de l'exercice) : le bandeau tient dans 1280 px logiques dans tous les états.
const SEPARATION_BANDEAU := 6
const PLANCHER_CONNEXION := 160.0
const PLANCHER_ETAT := 90.0
const DUREE_NOTIFICATION := 6.0
## --environnement-essai (valeurs d'essai sans source, les mêmes que Phileas jusqu'en 0.12.0).
const VENT_ESSAI_NOEUDS := 20.0
const VENT_ESSAI_DIRECTION := 270.0     # degrés vrais, d'où il vient
const COURANT_ESSAI_NOEUDS := 1.5
const COURANT_ESSAI_DIRECTION := 90.0   # degrés vrais, vers où il porte

## Faux pour les essais : aucune connexion n'est ouverte au démarrage.
var connexion_automatique := true

var client: ClientPytheas
var carte: Carte2D
var environnement: Environnement
var arguments := ArgumentsPoste.new()
var echelle_texte := EchelleTexte.new()
## Copie de travail de la préparation (forme du message preparation) et navire choisi.
var preparation := {}
var navire_choisi := ""
var salle: Protocole.Salle = null
var dernier_etat: Protocole.Etat = null

var _debut_ms := 0
var _capture_faite := false
var _quitte := false
var _fin_notification_ms := 0
var _voyant: Label
var _connexion: Label
var _texte_connexion := ""             # 0.15.1 : dernier texte du libellé de connexion (largeur recalculée au changement)
var _etat_exercice: Label
var _heure: Label
var _bandeau: PanelContainer           # 0.15.2 : bandeau et sa ligne (largeurs ajustées, _ajuster_bandeau)
var _ligne_bandeau: HBoxContainer
var _bouton_lancer: Button
var _bouton_pause: Button
var _bouton_arreter: Button
var _bouton_arreter_serveur: Button        # 0.13.2
var _confirmation_arret: ConfirmationDialog
var _id_arret_serveur := -1
var arret_serveur_accepte := false
var _accelerations: OptionButton
var _zones: OptionButton
var _scenarios: OptionButton
var _bouton_charger: Button
var _nom_scenario: LineEdit
var _titre_scenario: LineEdit
var _remplacer: CheckBox
var _bouton_enregistrer: Button
var _modeles: OptionButton
var _bouton_ajouter: Button
var _liste_navires: ItemList
var _cap: SpinBox
var _vitesse: SpinBox
var _cabine: OptionButton
var _bouton_retirer: Button
var _aide_placement: Label
var _debut: LineEdit
var _bouton_debut: Button
var _figes: VBoxContainer
var _cabines: Label
var _texte_notification: Label
var _message_refus: Label                  # 0.13.2 : refus du serveur (second poste instructeur), sur la carte
var _id_environnement_essai := -1
var _id_meteo_essai := -1
# 0.15.2 : déplacement d'un navire pendant la pause.
var _aide_deplacement: Label
var _cap_deplacement: SpinBox
var _vitesse_deplacement: SpinBox
var _bouton_sur_place: Button
var _pause_affichee := false
var _id_deplacement := -1
var _actions_essai: Array[Dictionary] = []     # --exercice-essai : {"instant", "action", "parametres"}, dans l'ordre
var _maj_en_cours := false             # remplissage des contrôles depuis la salle : leurs signaux ne renvoient rien


func _enter_tree() -> void:
	if theme == null:
		theme = Habillage.creer_theme()


func _ready() -> void:
	_debut_ms = Time.get_ticks_msec()
	arguments.lire(OS.get_cmdline_user_args())
	ReglagesLocaux.ecriture = not arguments.sans_reglages
	if not arguments.capture.is_empty():
		get_window().set_flag(Window.FLAG_NO_FOCUS, true)
	get_tree().auto_accept_quit = false
	get_window().min_size = Vector2i(1100, 620)
	get_window().title = "Pytheas — poste instructeur"
	echelle_texte.charger()
	echelle_texte.appliquer(get_window())
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_construire()
	client = ClientPytheas.new()
	client.name = "Client"
	add_child(client)
	client.role = Protocole.ROLE_INSTRUCTEUR
	client.fenetre = Protocole.FENETRE_DEFAUT
	client.etat_connexion_change.connect(_sur_etat_connexion)
	client.zone_recue.connect(carte.afficher_zone)
	client.navires_recus.connect(func(n: Protocole.Navires) -> void: carte.afficher_navires(n, ""))
	client.etat_recu.connect(_sur_etat)
	client.salle_recue.connect(_sur_salle)
	client.accuse_recu.connect(_sur_accuse)
	client.erreur_recue.connect(_sur_erreur)
	client.fin_recue.connect(_sur_fin)
	environnement.client = client
	if connexion_automatique:
		client.cle = arguments.lire_cle()
	for erreur in arguments.erreurs:
		print("INSTRUCTEUR option ignorée : " + erreur)
	print("INSTRUCTEUR %s — serveur %s, port TCP %d" % [
		ProjectSettings.get_setting("application/config/version", ""), arguments.serveur, arguments.port_tcp])
	_actions_essai = lire_actions_essai(arguments.exercice_essai)
	if _actions_essai.is_empty() and not arguments.exercice_essai.is_empty():
		print("INSTRUCTEUR option ignorée : --exercice-essai illisible (« %s »)" % arguments.exercice_essai)
	if connexion_automatique:
		client.connecter(arguments.serveur, arguments.port_tcp)
	_rafraichir()


func _process(_delta: float) -> void:
	var maintenant := Time.get_ticks_msec()
	_rafraichir_connexion()
	_ajuster_bandeau()
	_texte_notification.visible = maintenant < _fin_notification_ms
	if not arguments.capture.is_empty() and not _capture_faite \
			and maintenant - _debut_ms >= arguments.capture_apres * 1000.0:
		_capture_faite = true
		_capturer(arguments.capture)
	while not _actions_essai.is_empty() and maintenant - _debut_ms >= float(_actions_essai[0]["instant"]) * 1000.0:
		executer_action_essai(_actions_essai.pop_front())
	if arguments.quitter_apres > 0.0 and maintenant - _debut_ms >= arguments.quitter_apres * 1000.0:
		_quitter()


## 0.15.2 : largeurs des libellés souples du bandeau (adresse des cabines ou connexion d'abord, puis état de
## l'exercice) pour qu'il tienne dans la fenêtre, boutons et heure entiers (socle/bandeau_souple.gd). Rend la largeur
## minimale du bandeau.
func ajuster_bandeau() -> float:
	_ajuster_bandeau()
	return _bandeau.get_combined_minimum_size().x


func _ajuster_bandeau() -> void:
	if _ligne_bandeau == null:
		return
	var cadre := _bandeau.get_theme_stylebox("panel")
	var largeur := get_viewport_rect().size.x - (cadre.get_minimum_size().x if cadre != null else 0.0)
	BandeauSouple.ajuster(_ligne_bandeau, largeur, [_connexion, _etat_exercice], [PLANCHER_CONNEXION, PLANCHER_ETAT])


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_WM_CLOSE_REQUEST:
		_quitter()


# --- Construction de l'interface ---------------------------------------------------------------------------

func _construire() -> void:
	var fond := Panel.new()
	fond.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fond)
	var disposition := VBoxContainer.new()
	disposition.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	disposition.add_theme_constant_override("separation", 0)
	add_child(disposition)

	# Bandeau.
	var bandeau := PanelContainer.new()
	bandeau.theme_type_variation = &"Bandeau"
	disposition.add_child(bandeau)
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", SEPARATION_BANDEAU)
	bandeau.add_child(ligne)
	_bandeau = bandeau
	_ligne_bandeau = ligne
	_voyant = _etiquette("●")
	ligne.add_child(_voyant)
	_connexion = _etiquette("Connexion…")
	# 0.13.2 : un motif long (refus) ne pousse pas les boutons hors de la fenêtre ; il est en entier sur la carte.
	# 0.15.2 : largeur donnée par _ajuster_bandeau (texte entier tant qu'il y a la place, infobulle sinon).
	BandeauSouple.preparer(_connexion)
	_connexion.custom_minimum_size = Vector2(PLANCHER_CONNEXION, 0.0)
	_connexion.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	ligne.add_child(_connexion)
	# 0.15.1 : titre raccourci (« vue en vérité » → « vérité ») pour laisser la place à l'adresse des cabines.
	var titre := _etiquette("POSTE INSTRUCTEUR — vérité")
	titre.add_theme_color_override("font_color", Habillage.ACCENT)
	ligne.add_child(titre)
	_etat_exercice = _etiquette("")
	_etat_exercice.theme_type_variation = &"Badge"
	BandeauSouple.preparer(_etat_exercice)    # titre long : coupé, jamais les boutons hors de la fenêtre
	_etat_exercice.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_etat_exercice.custom_minimum_size = Vector2(PLANCHER_ETAT, 0.0)
	ligne.add_child(_etat_exercice)
	_bouton_lancer = _bouton("Lancer l'exercice", func() -> void: _commander(Protocole.ACTION_LANCER))
	ligne.add_child(_bouton_lancer)
	_bouton_pause = _bouton("Pause", _basculer_pause)
	ligne.add_child(_bouton_pause)
	_accelerations = OptionButton.new()
	_accelerations.focus_mode = Control.FOCUS_NONE
	for valeur in ACCELERATIONS:
		_accelerations.add_item("×%d" % roundi(valeur))
	_accelerations.item_selected.connect(_choisir_acceleration)
	_accelerations.tooltip_text = "Accélération de la simulation"
	ligne.add_child(_accelerations)
	_bouton_arreter = _bouton("Arrêter", func() -> void: _commander(Protocole.ACTION_ARRETER))
	_bouton_arreter.tooltip_text = "Arrêter l'exercice : retour en préparation, navires à leur position de départ"
	ligne.add_child(_bouton_arreter)
	_heure = _etiquette("--:--:--")
	_heure.add_theme_font_size_override("font_size", 20)
	ligne.add_child(_heure)
	_bouton_arreter_serveur = _bouton("Arrêter le serveur", demander_arret_serveur)
	_bouton_arreter_serveur.tooltip_text = ("Arrêter le serveur de simulation (après confirmation). Fermer ce poste, lui, " +
			"n'arrête pas le serveur : Entrée dans la console du serveur le rouvre.")
	ligne.add_child(_bouton_arreter_serveur)
	_confirmation_arret = ConfirmationDialog.new()
	_confirmation_arret.name = "ConfirmationArret"
	_confirmation_arret.title = "Arrêter le serveur"
	_confirmation_arret.dialog_text = ("Arrêter le serveur de simulation ?\nL'exercice en cours s'arrête et toutes les " +
			"cabines sont déconnectées.")
	_confirmation_arret.ok_button_text = "Arrêter le serveur"
	_confirmation_arret.cancel_button_text = "Annuler"
	_confirmation_arret.confirmed.connect(confirmer_arret_serveur)
	add_child(_confirmation_arret)

	# Corps : carte, environnement, panneau.
	var corps := HBoxContainer.new()
	corps.size_flags_vertical = Control.SIZE_EXPAND_FILL
	corps.add_theme_constant_override("separation", 0)
	disposition.add_child(corps)
	carte = Carte2D.new()
	carte.name = "Carte"
	carte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	carte.etiquettes_navires = true
	carte.clic_carte.connect(placer_navire)
	corps.add_child(carte)
	_texte_notification = _etiquette("")
	_texte_notification.theme_type_variation = &"Badge"
	_texte_notification.visible = false
	carte.add_child(_texte_notification)
	_texte_notification.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_message_refus = _etiquette("")
	_message_refus.name = "MessageRefus"
	_message_refus.theme_type_variation = &"Badge"
	_message_refus.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_message_refus.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_message_refus.visible = false
	carte.add_child(_message_refus)
	_message_refus.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_message_refus.offset_left = 24.0
	_message_refus.offset_right = -24.0
	_message_refus.offset_top = 120.0
	_texte_notification.position.y -= 60.0
	environnement = Environnement.new()
	environnement.name = "Environnement"
	environnement.touche_panneau = ""
	corps.add_child(environnement)
	environnement.ouvert = true
	environnement._appliquer_ouverture()

	var panneau := PanelContainer.new()
	panneau.theme_type_variation = &"Panneau"
	panneau.custom_minimum_size = Vector2(LARGEUR_PANNEAU, 0.0)
	corps.add_child(panneau)
	var defilement := ScrollContainer.new()
	defilement.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panneau.add_child(defilement)
	var colonne := VBoxContainer.new()
	colonne.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	colonne.add_theme_constant_override("separation", 6)
	defilement.add_child(colonne)

	colonne.add_child(_titre("EXERCICE"))
	var ligne_zone := HBoxContainer.new()
	ligne_zone.add_child(_etiquette("Zone"))
	_zones = _liste_deroulante()
	_zones.item_selected.connect(func(_i: int) -> void: _changer_zone())
	ligne_zone.add_child(_zones)
	colonne.add_child(ligne_zone)
	var ligne_scenario := HBoxContainer.new()
	_scenarios = _liste_deroulante()
	ligne_scenario.add_child(_scenarios)
	_bouton_charger = _bouton("Charger", _charger_scenario)
	_bouton_charger.tooltip_text = "Partir d'un scénario de la bibliothèque (remplace la préparation)"
	ligne_scenario.add_child(_bouton_charger)
	colonne.add_child(ligne_scenario)
	var ligne_enregistrer := HBoxContainer.new()
	_nom_scenario = LineEdit.new()
	_nom_scenario.placeholder_text = "nom_du_scenario"
	_nom_scenario.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne_enregistrer.add_child(_nom_scenario)
	_remplacer = CheckBox.new()
	_remplacer.text = "remplacer"
	_remplacer.focus_mode = Control.FOCUS_NONE
	ligne_enregistrer.add_child(_remplacer)
	_bouton_enregistrer = _bouton("Enregistrer", _enregistrer_scenario)
	_bouton_enregistrer.tooltip_text = ("Enregistrer la situation de départ comme scénario (enregistrements/scenarios ; " +
			"jamais dans la bibliothèque, dont les noms sont refusés)")
	ligne_enregistrer.add_child(_bouton_enregistrer)
	colonne.add_child(ligne_enregistrer)
	_titre_scenario = LineEdit.new()
	_titre_scenario.placeholder_text = "Titre du scénario"
	colonne.add_child(_titre_scenario)
	_construire_debut()

	colonne.add_child(_titre("NAVIRES"))
	var ligne_ajout := HBoxContainer.new()
	_modeles = _liste_deroulante()
	ligne_ajout.add_child(_modeles)
	_bouton_ajouter = _bouton("Ajouter", ajouter_navire)
	_bouton_ajouter.tooltip_text = "Ajouter un navire de la bibliothèque au centre de la carte"
	ligne_ajout.add_child(_bouton_ajouter)
	colonne.add_child(ligne_ajout)
	_liste_navires = ItemList.new()
	_liste_navires.custom_minimum_size = Vector2(0, 130)
	_liste_navires.focus_mode = Control.FOCUS_NONE
	_liste_navires.item_selected.connect(func(i: int) -> void: choisir_navire(_nom_de_ligne(i)))
	colonne.add_child(_liste_navires)
	_aide_placement = _etiquette("Clic gauche sur la carte : place le navire choisi (préparation).")
	_aide_placement.theme_type_variation = &"Legende"
	_aide_placement.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	colonne.add_child(_aide_placement)
	var grille := GridContainer.new()
	grille.columns = 2
	colonne.add_child(grille)
	grille.add_child(_etiquette("Cap vrai (°)"))
	_cap = _spin(0.0, 359.0, 1.0)
	_cap.value_changed.connect(func(_v: float) -> void: _changer_navire())
	grille.add_child(_cap)
	grille.add_child(_etiquette("Vitesse (nd)"))
	_vitesse = _spin(0.0, 30.0, 0.5)
	_vitesse.value_changed.connect(func(_v: float) -> void: _changer_navire())
	grille.add_child(_vitesse)
	grille.add_child(_etiquette("Cabine"))
	_cabine = OptionButton.new()
	for cabine in CABINES:
		_cabine.add_item("Aucune (non joué)" if cabine.is_empty() else cabine)
	_cabine.item_selected.connect(func(_i: int) -> void: _changer_navire())
	grille.add_child(_cabine)
	_bouton_retirer = _bouton("Retirer le navire", retirer_navire)
	colonne.add_child(_bouton_retirer)

	# 0.15.2 : déplacement d'un navire pendant la pause.
	colonne.add_child(_titre("DÉPLACER UN NAVIRE (PAUSE)"))
	_aide_deplacement = _etiquette("")
	_aide_deplacement.name = "AideDeplacement"
	_aide_deplacement.theme_type_variation = &"Legende"
	_aide_deplacement.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	colonne.add_child(_aide_deplacement)
	var grille_deplacement := GridContainer.new()
	grille_deplacement.columns = 2
	colonne.add_child(grille_deplacement)
	grille_deplacement.add_child(_etiquette("Cap vrai (°)"))
	_cap_deplacement = _spin(0.0, 359.0, 1.0)
	_cap_deplacement.name = "CapDeplacement"
	grille_deplacement.add_child(_cap_deplacement)
	grille_deplacement.add_child(_etiquette("Vitesse (nd)"))
	_vitesse_deplacement = _spin(0.0, 30.0, 0.5)
	_vitesse_deplacement.name = "VitesseDeplacement"
	_vitesse_deplacement.tooltip_text = "Vitesse fond en avant après le déplacement (0 : navire stoppé)"
	grille_deplacement.add_child(_vitesse_deplacement)
	_bouton_sur_place = _bouton("Appliquer sur place (cap et vitesse)", appliquer_sur_place)
	_bouton_sur_place.name = "BoutonSurPlace"
	_bouton_sur_place.tooltip_text = "Le navire choisi garde sa position et prend le cap et la vitesse ci-dessus"
	colonne.add_child(_bouton_sur_place)

	colonne.add_child(_titre("NAVIRES FIGÉS"))
	_figes = VBoxContainer.new()
	colonne.add_child(_figes)
	colonne.add_child(_titre("CABINES"))
	_cabines = _etiquette("—")
	_cabines.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	colonne.add_child(_cabines)


## Date et heure de début de l'exercice (demande d'ETDEL) : dans le panneau d'environnement, réglées pendant la
## préparation seulement (grisées pendant l'exercice : l'heure n'y change pas).
func _construire_debut() -> void:
	var colonne_env := environnement._contenu.get_child(0) as VBoxContainer
	colonne_env.add_child(_titre("DÉBUT DE L'EXERCICE (UTC)"))
	var ligne_debut := HBoxContainer.new()
	_debut = LineEdit.new()
	_debut.placeholder_text = "2026-06-21T10:00:00Z"
	_debut.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_debut.text_submitted.connect(func(_t: String) -> void: _changer_debut())
	ligne_debut.add_child(_debut)
	_bouton_debut = _bouton("Appliquer", _changer_debut)
	ligne_debut.add_child(_bouton_debut)
	colonne_env.add_child(ligne_debut)
	var legende := _etiquette("Date et heure UTC, ISO 8601 ; réglées avant le lancement, fixes pendant l'exercice")
	legende.theme_type_variation = &"Legende"
	legende.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	legende.custom_minimum_size = Vector2(Manoeuvre.LARGEUR_CONTENU - 30.0, 0.0)
	colonne_env.add_child(legende)


## Liste déroulante qui tient dans le panneau : texte coupé, largeur indépendante des éléments.
func _liste_deroulante() -> OptionButton:
	var liste := OptionButton.new()
	liste.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	liste.clip_text = true
	liste.fit_to_longest_item = false
	liste.custom_minimum_size = Vector2(80.0, 0.0)
	return liste


func _titre(texte: String) -> Label:
	var etiquette := _etiquette(texte)
	etiquette.add_theme_color_override("font_color", Habillage.ACCENT)
	return etiquette


## 0.15.1 : texte de l'accès des cabines (bienvenue.reseau) : « Cabines : 192.168.1.10 — port 47300 » ; "" si le
## serveur ne le publie pas (serveur antérieur). Même texte que la console du serveur (pytheas/serveur/adresses.py).
static func texte_acces(bienvenue: Protocole.Bienvenue) -> String:
	if bienvenue == null or not bienvenue.reseau_publie:
		return ""
	if bienvenue.reseau_local:
		return "Cabines : local seulement — port %d" % bienvenue.reseau_port_tcp
	var adresses := ", ".join(bienvenue.reseau_adresses) if not bienvenue.reseau_adresses.is_empty() \
			else "aucune adresse réseau"
	return "Cabines : %s — port %d" % [adresses, bienvenue.reseau_port_tcp]


func _etiquette(texte: String) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	return etiquette


func _bouton(texte: String, action: Callable) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.pressed.connect(action)
	return bouton


func _spin(minimum: float, maximum: float, pas: float) -> SpinBox:
	var spin := SpinBox.new()
	spin.min_value = minimum
	spin.max_value = maximum
	spin.step = pas
	spin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return spin


# --- Messages du serveur ----------------------------------------------------------------------------------

func _sur_etat_connexion(etat: String, _message: String) -> void:
	environnement.activer(etat == ClientPytheas.ETABLIE)
	if etat == ClientPytheas.ETABLIE and arguments.environnement_essai and _id_environnement_essai < 0:
		var noeud := Unites.METRES_PAR_SECONDE_PAR_NOEUD
		_id_environnement_essai = client.regler_environnement(
				Protocole.Fluide.new(VENT_ESSAI_NOEUDS * noeud, deg_to_rad(VENT_ESSAI_DIRECTION)),
				Protocole.Fluide.new(COURANT_ESSAI_NOEUDS * noeud, deg_to_rad(COURANT_ESSAI_DIRECTION)))
		print("INSTRUCTEUR environnement d'essai envoyé (id %d)" % _id_environnement_essai)
	if etat == ClientPytheas.ETABLIE and arguments.meteo_essai and _id_meteo_essai < 0:
		# 0.15.1, essais : ciel couvert à 7/8, pluie modérée (valeurs d'essai sans source).
		var meteo := arguments.meteo_essai_valeurs.split(",")
		var nuages := clampf(meteo[0].to_float(), 0.0, 1.0) if meteo.size() == 2 else 0.875
		var pluie := clampf(meteo[1].to_float(), 0.0, 1.0) if meteo.size() == 2 else 0.6
		_id_meteo_essai = client.regler_environnement(null, null, NAN, nuages, pluie)
		print("INSTRUCTEUR météo d'essai envoyée (id %d)" % _id_meteo_essai)
	if etat == ClientPytheas.HORS_LIGNE:
		salle = null
		carte.oublier_etat()
	_rafraichir()


func _sur_etat(etat: Protocole.Etat) -> void:
	dernier_etat = etat
	carte.recevoir_etat(etat)
	environnement.afficher_etat(etat)
	_heure.text = Unites.texte_heure(etat.heure)
	_rafraichir_figes()
	_rafraichir_boutons()


## Salle reçue : la préparation du serveur fait foi (copie de travail remplacée), listes et contrôles remplis.
func _sur_salle(nouvelle: Protocole.Salle) -> void:
	salle = nouvelle
	preparation = preparation_depuis_salle(nouvelle)
	if nouvelle.preparation.navire(navire_choisi) == null:
		navire_choisi = nouvelle.preparation.navires[0].nom if not nouvelle.preparation.navires.is_empty() else ""
	_rafraichir()


func _sur_accuse(accuse: Protocole.Accuse) -> void:
	environnement.recevoir_accuse(accuse)
	if accuse.id == _id_deplacement and _id_deplacement >= 0:
		print("INSTRUCTEUR déplacement accusé (id %d)" % accuse.id)
		notifier("« %s » déplacé" % navire_choisi)
	if accuse.id == _id_arret_serveur and _id_arret_serveur >= 0:
		arret_serveur_accepte = true
	if accuse.id == _id_environnement_essai and accuse.environnement != null:
		var r := accuse.environnement
		print("INSTRUCTEUR environnement d'essai accusé (id %d) : vent=%.6f/%.6f courant=%.6f/%.6f" % [accuse.id,
				r.vent.vitesse, r.vent.direction, r.courant.vitesse, r.courant.direction])


func _sur_erreur(erreur: Protocole.ErreurServeur) -> void:
	environnement.recevoir_erreur(erreur)
	notifier("Refusé par le serveur : " + erreur.message)
	print("INSTRUCTEUR refusé par le serveur : " + erreur.message)


# --- Préparation ------------------------------------------------------------------------------------------

## Copie de travail de la préparation, sous la forme du message preparation (positions par n et e).
static func preparation_depuis_salle(s: Protocole.Salle) -> Dictionary:
	var p := s.preparation
	var navires := []
	for nv in p.navires:
		navires.append({"nom": nv.nom, "modele": nv.modele, "titre": nv.titre, "cabine": nv.cabine, "n": nv.n,
				"e": nv.e, "cap": nv.cap, "vitesse": nv.vitesse})
	var reglages := p.environnement
	return {"nom": p.nom, "titre": p.titre, "zone": p.zone, "debut": p.debut,
			"environnement": {"vent": reglages.vent.message(), "courant": reglages.courant.message(),
					"visibilite": reglages.visibilite, "nuages": reglages.nuages, "pluie": reglages.pluie},
			"navires": navires}


## Vrai si la préparation peut être changée : session établie, salle reçue, exercice en préparation.
func preparation_modifiable() -> bool:
	return client != null and client.session_etablie() and salle != null and not salle.en_cours()


## Navire de la copie de travail par son nom ({} s'il n'y est pas).
func navire_prepare(nom: String) -> Dictionary:
	for nv: Dictionary in preparation.get("navires", []):
		if nv["nom"] == nom:
			return nv
	return {}


## Envoie la copie de travail au serveur ; rend l'id du message, ou −1.
func envoyer_preparation() -> int:
	if not preparation_modifiable():
		return -1
	var id := client.envoyer_preparation(preparation)
	print("INSTRUCTEUR préparation envoyée (id %d) : %d navire(s)" % [id, (preparation["navires"] as Array).size()])
	return id


## Nom libre pour un nouveau navire du modèle `modele` : « modele_1 », « modele_2 »…
func nom_libre(modele: String) -> String:
	var k := 1
	while not navire_prepare("%s_%d" % [modele, k]).is_empty():
		k += 1
	return "%s_%d" % [modele, k]


## Première cabine libre (aucun navire de la préparation ne l'a), "" s'il n'y en a plus.
func cabine_libre() -> String:
	for cabine in CABINES:
		if cabine.is_empty():
			continue
		var prise := false
		for nv: Dictionary in preparation.get("navires", []):
			prise = prise or nv["cabine"] == cabine
		if not prise:
			return cabine
	return ""


## Ajoute le navire de la bibliothèque choisi (ou `modele`), au centre de la carte, cap 000, stoppé, à la première
## cabine libre ; rend son nom ("" si rien n'est envoyé).
func ajouter_navire(modele := "") -> String:
	if not preparation_modifiable():
		return ""
	if modele.is_empty():
		if _modeles.selected < 0 or salle.modeles.is_empty():
			return ""
		modele = str(salle.modeles[_modeles.selected]["modele"])
	var titre := modele
	for m: Dictionary in salle.modeles:
		if m["modele"] == modele:
			titre = m["titre"]
	var centre := carte.centre_plan()
	var nom := nom_libre(modele)
	(preparation["navires"] as Array).append({"nom": nom, "modele": modele, "titre": titre, "cabine": cabine_libre(),
			"n": centre.x, "e": centre.y, "cap": 0.0, "vitesse": 0.0})
	navire_choisi = nom
	envoyer_preparation()
	_rafraichir()
	return nom


## Retire le navire choisi de la préparation.
func retirer_navire() -> void:
	if not preparation_modifiable() or navire_choisi.is_empty():
		return
	var navires: Array = preparation["navires"]
	for i in navires.size():
		if navires[i]["nom"] == navire_choisi:
			navires.remove_at(i)
			break
	navire_choisi = navires[0]["nom"] if not navires.is_empty() else ""
	envoyer_preparation()
	_rafraichir()


## Clic gauche sur la carte (n, e en m) : pendant la préparation, place le navire choisi à ce point ; 0.15.2 : exercice
## en pause, l'y déplace (deplacer_navire).
func placer_navire(n: float, e: float) -> void:
	if deplacement_possible():
		deplacer_navire(n, e)
		return
	if not preparation_modifiable() or navire_choisi.is_empty():
		return
	var nv := navire_prepare(navire_choisi)
	if nv.is_empty():
		return
	nv["n"] = n
	nv["e"] = e
	print("INSTRUCTEUR navire %s placé en n=%.1f e=%.1f" % [navire_choisi, n, e])
	envoyer_preparation()


func choisir_navire(nom: String) -> void:
	navire_choisi = nom
	_initialiser_deplacement()
	_rafraichir()


# --- Déplacement pendant la pause (0.15.2) ---------------------------------------------------------------------

## Vrai si un navire peut être déplacé : session établie, exercice en cours et en pause (dernier état publié).
func deplacement_possible() -> bool:
	return client != null and client.session_etablie() and salle != null and salle.en_cours() \
			and dernier_etat != null and dernier_etat.pause


## Exercice en pause : déplace le navire choisi au point (n, e) (m, plan de calcul), au cap et à la vitesse du panneau
## « Déplacer un navire » ; rend l'id du message, ou −1.
func deplacer_navire(n: float, e: float) -> int:
	if not deplacement_possible() or navire_choisi.is_empty():
		return -1
	var cap := deg_to_rad(_cap_deplacement.value)
	var vitesse := _vitesse_deplacement.value * Unites.METRES_PAR_SECONDE_PAR_NOEUD
	_id_deplacement = client.deplacer(navire_choisi, n, e, cap, vitesse)
	if _id_deplacement >= 0:
		print("INSTRUCTEUR navire %s déplacé (id %d) en n=%.1f e=%.1f, cap %03d°, %s nd" % [navire_choisi,
				_id_deplacement, n, e, roundi(_cap_deplacement.value) % 360, Unites.nombre(_vitesse_deplacement.value, 1)])
	return _id_deplacement


## « Appliquer sur place » : le navire choisi garde sa position publiée, prend le cap et la vitesse du panneau.
func appliquer_sur_place() -> void:
	var etat := dernier_etat.navire(navire_choisi) if dernier_etat != null else null
	if etat != null:
		deplacer_navire(etat.n, etat.e)


## Cap du panneau de déplacement : celui du navire choisi au dernier état publié ; vitesse remise à 0 (navire stoppé).
func _initialiser_deplacement() -> void:
	if _cap_deplacement == null:
		return
	var etat := dernier_etat.navire(navire_choisi) if dernier_etat != null else null
	if etat != null:
		_cap_deplacement.value = fposmod(roundf(rad_to_deg(etat.cap_vrai)), 360.0)
	_vitesse_deplacement.value = 0.0


# --- Essais : --exercice-essai (0.15.2) -------------------------------------------------------------------------

## Suite d'actions de --exercice-essai (« lancer@3,pause@12,deplacer:a:-300:8300:90:0@15,reprendre@20 ») : liste
## triée par instant de {"instant", "action", "parametres"} ; vide si une action est illisible.
static func lire_actions_essai(texte: String) -> Array[Dictionary]:
	var actions: Array[Dictionary] = []
	var vide: Array[Dictionary] = []
	for morceau in texte.split(",", false):
		var parties := morceau.strip_edges().split("@")
		if parties.size() != 2 or not parties[1].is_valid_float():
			return vide
		var champs := parties[0].split(":")
		var action := champs[0]
		if not action in ["lancer", "pause", "reprendre", "arreter", "deplacer"]:
			return vide
		if action == "deplacer" and not (champs.size() in [5, 6]):
			return vide
		if action != "deplacer" and champs.size() != 1:
			return vide
		actions.append({"instant": parties[1].to_float(), "action": action, "parametres": Array(champs.slice(1))})
	actions.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["instant"]) < float(b["instant"]))
	return actions


## Une action de --exercice-essai, faite par les mêmes fonctions que les boutons et la carte.
func executer_action_essai(action: Dictionary) -> void:
	var avant := "%s ; bouton %s" % [_etat_exercice.text, _bouton_pause.text]
	match str(action["action"]):
		"lancer":
			_commander(Protocole.ACTION_LANCER)
		"arreter":
			_commander(Protocole.ACTION_ARRETER)
		"pause", "reprendre":
			_basculer_pause()
		"deplacer":
			var p: Array = action["parametres"]
			choisir_navire(str(p[0]))
			_cap_deplacement.value = str(p[3]).to_float()
			_vitesse_deplacement.value = str(p[4]).to_float() if p.size() > 4 else 0.0
			placer_navire(str(p[1]).to_float(), str(p[2]).to_float())
	print("INSTRUCTEUR essai : %s %s à %.1f s (avant : %s ; dernier exercice %d, dernier pas %d)" % [action["action"],
			":".join(PackedStringArray(action["parametres"])), (Time.get_ticks_msec() - _debut_ms) / 1000.0, avant,
			client.dernier_exercice, client.dernier_pas])


## Cap, vitesse et cabine du navire choisi, depuis les contrôles.
func _changer_navire() -> void:
	if _maj_en_cours or not preparation_modifiable():
		return
	var nv := navire_prepare(navire_choisi)
	if nv.is_empty():
		return
	nv["cap"] = deg_to_rad(_cap.value)
	nv["vitesse"] = _vitesse.value * Unites.METRES_PAR_SECONDE_PAR_NOEUD
	var cabine := CABINES[maxi(_cabine.selected, 0)]
	# Une cabine ne conduit qu'un navire : celui qui l'avait la perd.
	if not cabine.is_empty():
		for autre: Dictionary in preparation["navires"]:
			if autre["nom"] != navire_choisi and autre["cabine"] == cabine:
				autre["cabine"] = ""
	nv["cabine"] = cabine
	envoyer_preparation()


func _changer_zone() -> void:
	if _maj_en_cours or not preparation_modifiable() or _zones.selected < 0:
		return
	preparation["zone"] = str(salle.zones[_zones.selected]["nom"])
	envoyer_preparation()


func _changer_debut() -> void:
	if not preparation_modifiable():
		return
	preparation["debut"] = _debut.text.strip_edges()
	envoyer_preparation()


func _charger_scenario() -> void:
	if not preparation_modifiable() or _scenarios.selected < 0:
		return
	var nom := str(salle.scenarios[_scenarios.selected]["nom"])
	client.commander_scenario(Protocole.ACTION_CHARGER, nom)
	print("INSTRUCTEUR scénario %s chargé" % nom)


func _enregistrer_scenario() -> void:
	var nom := _nom_scenario.text.strip_edges()
	if nom.is_empty() or salle == null:
		notifier("Nom du scénario à enregistrer : lettres minuscules, chiffres et _")
		return
	client.commander_scenario(Protocole.ACTION_ENREGISTRER, nom, _titre_scenario.text.strip_edges(),
			_remplacer.button_pressed)
	print("INSTRUCTEUR préparation enregistrée comme scénario %s" % nom)


# --- Arrêt du serveur (0.13.2) -------------------------------------------------------------------------------

## Bouton « Arrêter le serveur » : demande de confirmation.
func demander_arret_serveur() -> void:
	if not client.session_etablie():
		return
	_confirmation_arret.popup_centered()


## Confirmé : le serveur est prié de s'arrêter (accusé, puis fin à tous les clients).
func confirmer_arret_serveur() -> void:
	_id_arret_serveur = client.arreter_serveur()
	if _id_arret_serveur >= 0:
		print("INSTRUCTEUR arrêt du serveur demandé")
		notifier("Arrêt du serveur demandé…")


func _sur_fin(motif: String) -> void:
	notifier("Serveur arrêté" + ("" if motif.is_empty() else " : " + motif))
	if arret_serveur_accepte:
		print("INSTRUCTEUR serveur arrêté à la demande du poste : fermeture")
		_quitter()


# --- Exercice ---------------------------------------------------------------------------------------------

func _commander(action: String) -> void:
	if client.commander_exercice(action) >= 0:
		print("INSTRUCTEUR exercice : %s" % action)


func _basculer_pause() -> void:
	var en_pause := dernier_etat != null and dernier_etat.pause
	client.regler_simulation(not en_pause)


func _choisir_acceleration(indice: int) -> void:
	if _maj_en_cours:
		return
	client.regler_simulation(null, ACCELERATIONS[indice])


## Libère un navire figé.
func liberer(nom: String) -> void:
	if client.liberer(nom) >= 0:
		print("INSTRUCTEUR navire %s libéré" % nom)


## Navires figés du dernier état publié : nom → cause.
func navires_figes() -> Dictionary:
	var figes := {}
	if dernier_etat != null:
		for nv in dernier_etat.navires:
			if nv.fige():
				figes[nv.nom] = nv.fige_cause + ("" if nv.fige_objet.is_empty() else " (%s)" % nv.fige_objet)
	return figes


# --- Affichage -------------------------------------------------------------------------------------------

func _rafraichir() -> void:
	_maj_en_cours = true
	var modifiable := preparation_modifiable()
	# Listes de la bibliothèque.
	if salle != null:
		_remplir(_zones, salle.zones, "nom", "titre", str(preparation.get("zone", "")))
		_remplir(_scenarios, salle.scenarios, "nom", "titre", str(preparation.get("nom", "")))
		_remplir(_modeles, salle.modeles, "modele", "titre", _modeles.get_item_text(_modeles.selected)
				if _modeles.selected >= 0 else "")
		if not _debut.has_focus():
			_debut.text = str(preparation.get("debut", ""))
		if _titre_scenario.text.is_empty():
			_titre_scenario.text = str(preparation.get("titre", ""))
	# Navires de la préparation.
	_liste_navires.clear()
	for nv: Dictionary in preparation.get("navires", []):
		var cabine := str(nv["cabine"])
		_liste_navires.add_item("%s — %s%s  ·  %03d°  %s nd" % [nv["nom"], nv["titre"],
				"  [%s]" % cabine if not cabine.is_empty() else "  [non joué]",
				roundi(rad_to_deg(float(nv["cap"]))) % 360,
				Unites.nombre(float(nv["vitesse"]) / Unites.METRES_PAR_SECONDE_PAR_NOEUD, 1)])
		if nv["nom"] == navire_choisi:
			_liste_navires.select(_liste_navires.item_count - 1)
	var choisi := navire_prepare(navire_choisi)
	if not choisi.is_empty():
		_cap.value = fposmod(roundf(rad_to_deg(float(choisi["cap"]))), 360.0)
		_vitesse.value = float(choisi["vitesse"]) / Unites.METRES_PAR_SECONDE_PAR_NOEUD
		_cabine.select(maxi(CABINES.find(str(choisi["cabine"])), 0))
	carte.navire_choisi = navire_choisi
	for controle: Control in [_zones, _scenarios, _bouton_charger, _modeles, _bouton_ajouter, _cap, _vitesse,
			_cabine, _bouton_retirer, _debut, _bouton_debut]:
		_activer(controle, modifiable)
	_activer(_bouton_enregistrer, salle != null and client.session_etablie())
	_activer(_bouton_arreter_serveur, client.session_etablie())
	# Cabines.
	var lignes := PackedStringArray()
	if salle != null:
		for c in salle.cabines:
			lignes.append("%s : %s — %d fenêtre(s) connectée(s)" % [c.cabine, c.navire, c.fenetres])
	_cabines.text = "\n".join(lignes) if not lignes.is_empty() else "Aucun navire attribué à une cabine."
	_maj_en_cours = false
	_rafraichir_boutons()
	_rafraichir_figes()


func _rafraichir_boutons() -> void:
	var etablie := client != null and client.session_etablie() and salle != null
	var en_cours := etablie and salle.en_cours()
	var pause := dernier_etat != null and dernier_etat.pause
	_bouton_lancer.disabled = not etablie or en_cours or (preparation.get("navires", []) as Array).is_empty()
	_bouton_arreter.disabled = not en_cours
	_bouton_pause.disabled = not en_cours
	_bouton_pause.text = "Reprendre" if en_cours and pause else "Pause"
	_bouton_pause.theme_type_variation = &"BoutonPause" if en_cours and pause else &""
	_accelerations.disabled = not en_cours
	if dernier_etat != null:
		var indice := ACCELERATIONS.find(dernier_etat.acceleration)
		if indice >= 0 and _accelerations.selected != indice:
			_maj_en_cours = true
			_accelerations.select(indice)
			_maj_en_cours = false
	var texte := "Hors ligne"
	if etablie:
		texte = "EN COURS" if en_cours else "EN PRÉPARATION"
		if en_cours and pause:
			texte = "EN PAUSE"
		texte += " — " + str(preparation.get("titre", ""))
	_etat_exercice.text = texte
	_etat_exercice.tooltip_text = texte
	# 0.15.2 : déplacement d'un navire pendant la pause.
	var deplacement := deplacement_possible()
	if deplacement and not _pause_affichee:
		_initialiser_deplacement()              # la pause commence : cap du navire choisi, vitesse 0
	_pause_affichee = deplacement
	for controle: Control in [_cap_deplacement, _vitesse_deplacement, _bouton_sur_place]:
		_activer(controle, deplacement)
	if preparation_modifiable():
		_aide_placement.text = "Clic gauche sur la carte : place le navire choisi."
	elif deplacement:
		_aide_placement.text = "Exercice en pause : clic gauche sur la carte : déplace le navire choisi (ci-dessous)."
	else:
		_aide_placement.text = ("Exercice en cours : la préparation est figée (Pause pour déplacer un navire, " +
				"Arrêter pour changer la préparation).")
	_aide_deplacement.text = ("Clic gauche sur la carte : le navire choisi y est déplacé, au cap et à la vitesse " +
			"ci-dessous ; les ordres de sa cabine ne changent pas ; un navire figé est libéré (ordres remis à zéro)."
			if deplacement else "Exercice en pause seulement (bouton Pause), n'importe quel navire, figé compris.")


func _rafraichir_figes() -> void:
	var figes := navires_figes()
	var noms := figes.keys()
	noms.sort()
	var signature := ",".join(PackedStringArray(noms))
	if _figes.get_meta("signature", "-") == signature:
		return
	_figes.set_meta("signature", signature)
	for enfant in _figes.get_children():
		enfant.queue_free()
	if figes.is_empty():
		_figes.add_child(_etiquette("Aucun navire figé."))
		return
	for nom: String in noms:
		var ligne := HBoxContainer.new()
		var texte := _etiquette("%s : %s" % [nom, figes[nom]])
		texte.add_theme_color_override("font_color", Habillage.ALERTE)
		texte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		texte.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ligne.add_child(texte)
		ligne.add_child(_bouton("Libérer", liberer.bind(nom)))
		_figes.add_child(ligne)


func _rafraichir_connexion() -> void:
	if client == null:
		return
	var cible := "%s:%d" % [arguments.serveur, arguments.port_tcp]
	var acces := ""
	if client.etat_connexion == ClientPytheas.ETABLIE:
		_voyant.add_theme_color_override("font_color", Habillage.SUCCES)
		_connexion.text = "Connecté — " + cible
		acces = texte_acces(client.bienvenue)        # 0.15.1 : adresse pour les cabines, à la place
	elif client.dernier_echec.is_empty():
		_voyant.add_theme_color_override("font_color", Habillage.AVERTISSEMENT)
		_connexion.text = "Connexion — " + cible
	else:
		_voyant.add_theme_color_override("font_color", Habillage.ALERTE)
		_connexion.text = "Hors ligne — " + client.dernier_echec
	_connexion.tooltip_text = _connexion.text
	if not acces.is_empty():
		_connexion.text = acces
		_connexion.tooltip_text = acces + "
" + _connexion.tooltip_text
	if _connexion.text != _texte_connexion:
		_texte_connexion = _connexion.text
		# 0.15.1 : l'adresse des cabines s'écrit en clair, plus grande ; 0.15.2 : la largeur suit le texte tant que le
		# bandeau tient dans la fenêtre (_ajuster_bandeau ; au-delà, coupée, en entier dans l'infobulle).
		if acces.is_empty():
			_connexion.remove_theme_font_size_override("font_size")
			_connexion.remove_theme_color_override("font_color")
		else:
			_connexion.add_theme_font_size_override("font_size", TAILLE_ACCES)
			_connexion.add_theme_color_override("font_color", Habillage.TEXTE_FORT)
	var refuse := client.etat_connexion != ClientPytheas.ETABLIE and client.dernier_echec.begins_with("refusé")
	_message_refus.visible = refuse
	if refuse:
		_message_refus.text = "Poste instructeur %s." % client.dernier_echec
		if client.dernier_echec.contains("déjà connecté"):
			_message_refus.text += ("
Un seul poste instructeur à la fois : fermer l'autre poste ; celui-ci se " +
					"connectera dès qu'il sera libre.")


static func _remplir(liste: OptionButton, elements: Array[Dictionary], cle: String, cle_titre: String,
		choisi: String) -> void:
	liste.clear()
	for i in elements.size():
		var element := elements[i]
		var titre := str(element.get(cle_titre, element[cle]))
		liste.add_item(titre if titre == str(element[cle]) else "%s (%s)" % [titre, element[cle]])
		if str(element[cle]) == choisi or liste.get_item_text(i) == choisi:
			liste.select(i)
	if liste.selected < 0 and liste.item_count > 0:
		liste.select(0)


static func _activer(controle: Control, actif: bool) -> void:
	if controle is BaseButton:
		(controle as BaseButton).disabled = not actif
	elif controle is LineEdit:
		(controle as LineEdit).editable = actif
	elif controle is SpinBox:
		(controle as SpinBox).editable = actif


func _nom_de_ligne(indice: int) -> String:
	var navires: Array = preparation.get("navires", [])
	return str(navires[indice]["nom"]) if indice >= 0 and indice < navires.size() else ""


func notifier(texte: String) -> void:
	_texte_notification.text = "  %s  " % texte
	_texte_notification.visible = true
	_fin_notification_ms = Time.get_ticks_msec() + roundi(DUREE_NOTIFICATION * 1000.0)


func _capturer(chemin: String) -> void:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	var dossier := chemin.get_base_dir()
	if not dossier.is_empty():
		DirAccess.make_dir_recursive_absolute(dossier)
	var erreur := image.save_png(chemin)
	print("INSTRUCTEUR capture %s : %s (%d × %d)" % ["écrite" if erreur == OK else "non écrite (erreur %d)" % erreur,
			chemin, image.get_width(), image.get_height()])


func _quitter() -> void:
	if _quitte:
		return
	_quitte = true
	if not arguments.exercice_essai.is_empty():
		print("INSTRUCTEUR état affiché : %s ; bouton %s ; dernier exercice %d, dernier pas %d" % [_etat_exercice.text,
				_bouton_pause.text, client.dernier_exercice, client.dernier_pas])
	print("INSTRUCTEUR bilan connecte=%s etats=%d zone=%s navires=%s dernier_pas=%d erreurs=%d salle=%s" % [
			str(client.session_etablie()), client.etats_recus, str(client.zone != null), str(client.navires != null),
			client.dernier_pas, client.erreurs, str(salle != null)])
	client.deconnecter()
	get_tree().quit(0)
