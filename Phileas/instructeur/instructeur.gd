# ETDEL © 2026 — poste instructeur de Pytheas (J6a) : préparation et suivi de l'exercice, en vérité, sans conduite
#
# Application à part (scène instructeur/instructeur.tscn du projet Phileas, exportée en Pytheas-Instructeur.exe),
# ouverte par le serveur lui-même au démarrage ou lancée seule (sans clé). Le poste instructeur paramètre et suit
# l'exercice ; il ne conduit jamais un navire (aucune commande de barre, de machine ni de propulseur ; le serveur refuserait ses ordres).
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
# Entrée dans sa console) ; le bouton « Arrêter le serveur » (bandeau, à droite), après
# confirmation, demande l'arrêt du serveur (message arret_serveur) ; le poste se ferme quand le serveur s'arrête à sa
# demande. Un seul poste instructeur à la fois : un second est refusé par le serveur, et le bandeau le dit. Les
# scénarios enregistrés vont dans enregistrements/scenarios (jamais dans la bibliothèque, qu'une mise à jour remplace) ;
# tout scénario se supprime, livré ou enregistré (ETDEL, 17/12/2026), « supprimé » n'étant écrit qu'à l'accusé.
# 0.15.1 (demande d'ETDEL : « le poste instructeur devrait indiquer sa véritable IP, ce qui faciliterait la connexion
# des cabines ») : une fois connecté, le bandeau donne, bien en vue à côté du voyant, à la place de l'adresse de
# connexion du poste (127.0.0.1, gardée en infobulle), l'adresse où les cabines trouvent le serveur, publiée par le
# serveur (bienvenue.reseau) : « Cabines : 192.168.1.10 — port 47300 » (plusieurs adresses séparées par des virgules,
# la principale d'abord), ou « Cabines : local seulement — port 47300 » si le serveur n'écoute que sur ce PC.
#
# 0.15.2 (demande d'ETDEL : « on ne peut pas déplacer un navire-cabine pendant la pause ; on devrait (déséchouer un
# élève échoué par exemple) ») : exercice en pause, le panneau « Déplacer un navire » règle un cap vrai (celui du
# navire choisi quand la pause commence ou qu'on le choisit) et une vitesse (0 nœud par défaut : navire stoppé) ; un
# clic gauche sur la carte choisit le navire, bouton enfoncé et glissé le déplace (n'importe lequel : navire d'une cabine,
# non joué ou figé) à ce point, cap et vitesse gardés (message deplacer) ; « Appliquer sur place » ne change que son cap et sa vitesse. Le serveur garde les ordres de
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
# 0.16.0 (J9a, demandes d'ETDEL du 29/10/2026) :
# - déroulé en quatre temps : (1) chargement en préparation (zone, navires, cabines, positions, conditions initiales,
#   date et heure de début ; temps figé) ; (2) « Lancer l'exercice » ouvre l'exercice en pause, temps figé, pas encore
#   déclenché (salle.declenche faux) : le bandeau dit « LANCÉ, EN ATTENTE » (du déclenchement), les cabines règlent
#   instruments et commandes ; (3) « Déclencher » (message exercice declencher) ; (4) en direct : météo et courant à
#   chaud, Pause et Reprendre pour débriefer, déplacement en pause. Un seul bouton d'exercice visible à la fois
#   (Lancer, Déclencher, Pause ou Reprendre), selon l'état publié : jamais « Reprendre » avant le déclenchement.
# - heure de l'exercice, une seule horloge (ETDEL, 16/12/2026) : date et heure, ±1 h et ±10 min ; début en préparation,
#   changée à chaud ensuite (message eclairage) ; jour et nuit, marée, lune et heure à bord la suivent.
# - instruments en service par navire, réglés en préparation (cases GPS … AIS, navires[].instruments).
# - fenêtres connectées groupées par cabine puis par PC (salle.fenetres), rôles et repère de la fenêtre aux commandes.
#
# 0.17.0 (J9b, idée d'ETDEL du 30/10/2026) : sous le bandeau, deux onglets : « Exercice » (carte, environnement,
# panneau : le poste jusqu'en 0.16.0) et « Cabines » (configurateur des cabines, instructeur/configurateur/ : écrans
# annoncés par cabine et par PC, non attribués, plan de chaque cabine vu de dessus, places, rôles et onglets libres,
# instruments en service, bascule configuration ou simulation, configurations enregistrées). À droite des onglets, les
# avertissements des cabines (écrans absents ; en rouge, cabine sans écran de conduite présent), repris dans l'infobulle
# du bouton Lancer : le lancement n'est jamais bloqué. Les instruments en service réglés au configurateur s'appliquent
# aussi, en préparation, au navire de la cabine (message preparation). --onglet cabines : poste ouvert sur l'onglet
# Cabines (captures).
#
# 0.18.0 (J10) : PNJ (navires sans cabine) pilotés par une route. Le panneau de droite a deux pages, « Général » (le
# panneau jusqu'en 0.17.0) et « PNJ et routes » (instructeur/pnj/ : ajout d'un PNJ d'un clic sur la carte, modèle,
# livrée ou « Au hasard », cap et vitesse, en préparation comme en direct, message pnj ; retrait ; éditeur de la route
# du PNJ choisi, message route ; « Sans route »). Les routes de tous les PNJ sont tracées sur la carte (couche de
# Carte2D, sous les navires), point visé publié en évidence, route du PNJ choisi en orange. La copie de travail de la
# préparation garde la livrée, la route et (0.26.0) le statut de chaque navire (preparation.navires[].livree, .route,
# .statut : un message preparation ne les efface pas) ; un navire attribué à une cabine perd sa route et son statut.
# Le navire choisi peut être un PNJ ajouté en direct (absent de la préparation).
#
# 0.19.0 (J11, demande d'ETDEL du 02/11/2026) : carte marine S-57 en fond de la carte (socle/carte_s57/, commun avec l'ECDIS :
# cellules de la zone, rendues par Python (pytheas/outils/rendu_s57.py) et reçues par le paquet de la zone), sous les
# navires, les PNJ et leurs routes ; réglage en haut à droite de la carte : limites des quatre teintes des fonds,
# strictement croissantes (sans profondeur de sécurité : § 10.2), et dessous les informations affichées (cases :
# sondes, isobathes, balisage, feux, noms ; ETDEL, 14/11/2026). ETDEL, 14/11/2026 : toujours la carte S-57, en
# couleurs de jour, sans bascule ; zone sans rendu S-57 : carte de situation (carte 2D, § 11.1). Mention « Ne pas
# utiliser pour la navigation » en bas à droite de la carte, seule ; la vérité est dite au bandeau (« Vérité du
# serveur »). Distances en mètres sous 0,1 mille. Regard des vues 3D des cabines (regards_vues.gd).
# J11c (0.21.0) : grandes zones à plusieurs cellules (choix de la cellule selon l'échelle, SCAMIN, niveaux de détail :
# carte_s57.gd) ; carte de situation en tuiles (poste/carte_tuiles.gd) pour une zone sans rendu S-57.
#
# J12 (0.22.0) : environnement réel de la zone et zones de l'instructeur. Le poste demande au bonjour les messages
# champs et marees (vérité). Troisième page du panneau de droite, « Environnement » (instructeur/environnement/) :
# grandeurs locales du navire choisi (et efforts par module), zones d'environnement dessinées sur la carte (vent,
# courant, visibilité, rafales, bordure ; message zones, en préparation comme en direct), courbe de marée d'un port,
# sources. Sur la carte : couche des champs façon Windy (courant, vent, marée ; flèches), légende, valeur
# sous le curseur, zones. Panneau d'environnement : facteur de rafale sous le vent. La copie de travail de la
# préparation garde le facteur de rafale et les zones (un message preparation sans zones les effacerait).
#
# Échelle du texte (ETDEL, 15/11/2026 : « densifier ») : comme en cabine (socle/echelle_texte.gd), avec les touches de
# la table de la cabine (entrees/touches.gd) : Ctrl + et Ctrl − (ou + et − du pavé) d'un cran (75 % à 200 %), Ctrl 0
# celle de l'écran ; gardée dans user://affichage.cfg du poste instructeur ; sans effet pendant la saisie dans un champ.
#
# Arguments (poste/arguments.gd) : --serveur, --port-tcp, --port-udp, --capture, --capture-apres,
# --quitter-apres, --sans-reglages (impliqué par --capture : aucun réglage de l'utilisateur écrit dans user://),
# --meteo-essai (ciel à 7/8 et pluie modérée) ; captures : --onglet cabines, ou trafic, environnement (page du panneau
# de droite), ou exercices (fenêtre « Exercices » ouverte à la première salle), --navire NOM (navire choisi au départ).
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
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const EchelleTexte := preload("res://socle/echelle_texte.gd")
const TableTouches := preload("res://entrees/touches.gd")
const BandeauSouple := preload("res://socle/bandeau_souple.gd")
const CielCalcul := preload("res://socle/ciel.gd")
const Configurateur := preload("res://instructeur/configurateur/configurateur.gd")
const PanneauPnj := preload("res://instructeur/pnj/panneau_pnj.gd")
const RoutePnj := preload("res://instructeur/pnj/route_pnj.gd")
const CarteMarine := preload("res://socle/carte_s57/carte_s57.gd")
const PanneauEnvironnement := preload("res://instructeur/environnement/panneau_environnement.gd")
const RegardsVues := preload("res://instructeur/regards_vues.gd")
const PriseNavire := preload("res://instructeur/prise_navire.gd")
const ExplorateurScenarios := preload("res://instructeur/explorateur_scenarios.gd")

## 0.16.0 : libellés courts des instruments (cases de la préparation) et des rôles de fenêtre (liste des fenêtres).
## 0.31.0 : deux GPS et deux gyros (§ 6.5).
const LIBELLES_INSTRUMENTS := {"gps1": "GPS 1", "gps2": "GPS 2", "gyro1": "Gyro 1", "gyro2": "Gyro 2",
		"magnetique": "Compas", "loch": "Loch", "sondeur": "Sondeur", "anemometre": "Anémo", "clinometre": "Clino",
		"ais": "AIS"}
const LIBELLES_FENETRES := {"tout_en_un": "Tout-en-un", "ecdis": "ECDIS", "conning": "Conning", "vue3d": "Vue 3D",
		"radar": "Radar", "sondeur": "Sondeur", "feux": "Feux", "signaux": "Signaux", "vue": "Vue", "pilote": "Pilote",
		"vue_conning": "Vue et conning", "gps": "GPS", "gyro": "Gyro", "magnetique": "Compas", "loch": "Loch",
		"anemometre": "Anémo", "clinometre": "Clino", "ais": "AIS", "conduite": "Conduite", "mouillage": "Mouillage",
		"amarrage": "Amarrage", "ecran": "Écran en configuration"}
## 0.16.0 : états de l'exercice affichés (etat_affiche) ; pas de l'heure d'éclairage (s, boutons −1 h … +1 h).
const HORS_LIGNE := "hors_ligne"
const PREPARATION := "preparation"
const LANCE := "lance"
const EN_COURS := "en_cours"
const EN_PAUSE := "pause"
const PAS_HEURE: Array[int] = [-3600, -600, 600, 3600]

## Cabines proposées à l'attribution (rang 0 : aucune, navire non joué).
const CABINE_DEFAUT := "Cabine 1"
const ACCELERATIONS: Array[float] = [1.0, 2.0, 5.0, 10.0, 20.0]
## ESTIME : écart relatif signalé entre accélération tenue et demandée. Méthode : au-dessus de l'erreur de mesure du
## serveur (quantification d'un pas de 20 ms sur la fenêtre : 0,4 % sur 5 s, 2 % sur 1 s), sous un écart qui change
## la conduite de l'exercice (×4 demandé, ×3,8 tenu).
const ECART_ACCELERATION := 0.05
const LARGEUR_PANNEAU := 330.0
## § 10.2 : la carte a la plus grande place : polices et colonne d'environnement réduites au poste instructeur.
const TAILLE_TEXTE := 12
const TAILLE_LEGENDE := 11
const LARGEUR_ENVIRONNEMENT := 230.0
const TAILLE_ACCES := 17               # px : adresse des cabines dans le bandeau (0.15.1)
## 0.15.2 : px entre les éléments du bandeau (10 jusqu'à la 0.15.1) et planchers des libellés souples (adresse des
## cabines ou connexion, état de l'exercice) : le bandeau tient dans 1280 px logiques dans tous les états.
const SEPARATION_BANDEAU := 6
const PLANCHER_CONNEXION := 160.0
const PLANCHER_ETAT := 90.0
const DUREE_NOTIFICATION := 6.0
## Borne haute des limites des teintes des fonds (m ; ESTIME, choix d'affichage) ; autres navires, foncés sur la carte
## S-57 de jour (choix d'affichage).
const PROFONDEUR_TEINTE_MAX := 50.0
const COULEUR_NAVIRES_S57 := Color("26303a")

## Faux pour les essais : aucune connexion n'est ouverte au démarrage.
var connexion_automatique := true

var client: ClientPytheas
var carte: Carte2D
var carte_tuiles: CarteTuiles                     # J11c : tuiles de la carte de situation (zone sans rendu S-57)
var environnement: Environnement
var arguments := ArgumentsPoste.new()
var echelle_texte := EchelleTexte.new()
var touches := TableTouches.new()           # seules texte_plus, texte_moins et texte_ecran servent ici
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
var _acceleration_tenue: Label
var _retard_abandonne: Label
var _zones: OptionButton
var _scenarios: OptionButton
var _bouton_charger: Button
var _confirmation_suppression: ConfirmationDialog
var _a_supprimer: Array[String] = []      # scénarios nommés par la confirmation ouverte
var _suppressions := {}                   # id d'un « supprimer » envoyé → nom du scénario, jusqu'à l'accusé ou au refus
var _explorateur: ExplorateurScenarios    # fenêtre « Exercices » (17/12/2026)
var _exercices_montres := false           # --onglet exercices : fenêtre ouverte une fois, à la première salle
var _nom_scenario: LineEdit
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
var _figes: VBoxContainer
var _cabines: VBoxContainer                # 0.16.0 : fenêtres connectées, par cabine puis par PC
var _colonne_panneau: VBoxContainer
var _section_cabines: VBoxContainer        # titre et liste des fenêtres : sous les navires en préparation, au-dessus
var _titre_navires: Label                  # pendant l'exercice (lancé compris)
var _texte_notification: Label
# 0.16.0 : déclenchement, heure d'éclairage, instruments en service du navire choisi.
var _bouton_declencher: Button
var _heure_exercice: Label
var _saisie_heure: LineEdit
var _bouton_heure: Button
var _boutons_pas_heure: Array[Button] = []
var _id_heure := -1
var _heure_en_attente := false     # réglage envoyé : la saisie garde l'heure visée jusqu'à la salle qui suit l'accusé
var _heure_accusee := false
var _cases_instruments := {}           # instrument → CheckBox
var _message_refus: Label                  # 0.13.2 : refus du serveur (second poste instructeur), sur la carte
var _id_meteo_essai := -1
# Déplacement d'un navire pendant l'exercice.
var _aide_deplacement: Label
var _cap_deplacement: SpinBox
var _vitesse_deplacement: SpinBox
var _bouton_sur_place: Button
var _deplacement_affiche := false
var _id_deplacement := -1
var _id_preparation := -1                # dernier envoi de la préparation, sans réponse encore
var _id_lancer := -1                     # lancement demandé, sans réponse encore
var _nom_ais: LineEdit
var _alerte_ais: Label                   # navires de même nom AIS, sur toutes les pages du panneau
var _pose_armee := false                 # « Placer » : le prochain clic sur la carte pose le navire choisi
var _maj_en_cours := false             # remplissage des contrôles depuis la salle : leurs signaux ne renvoient rien
# 0.17.0 : onglets Exercice et Cabines, configurateur des cabines, avertissements des cabines.
const ONGLET_EXERCICE := 0
const ONGLET_CABINES := 1
var configurateur: Configurateur
var onglet := ONGLET_EXERCICE
var _corps: HBoxContainer
var _boutons_onglets: Array[Button] = []
var _avertissements_cabines: HBoxContainer   # un libellé par cabine signalée
var avertissements_cabines: Array = []
# 0.18.0 : pages du panneau de droite (Général, PNJ et routes), panneau des PNJ.
const PAGE_GENERAL := 0
const PAGE_PNJ := 1
const PAGE_ENVIRONNEMENT := 2                  # 0.22.0
const NOMS_PAGES: Array[String] = ["Général", "Trafic et routes", "Environnement"]
var panneau_pnj: PanneauPnj
var panneau_environnement: PanneauEnvironnement
# 0.19.0 : carte marine S-57 en fond de la carte, et ses réglages.
var carte_marine: CarteMarine
var _reglages_carte_marine: Control        # teintes des fonds (carte S-57 seulement)
var _teintes: Array[SpinBox] = []
var regards: RegardsVues                   # regard des vues 3D des cabines
var _mention_carte: Label                  # carte de situation : la carte S-57 porte sa propre mention
var page := PAGE_GENERAL
var _pages: Array[Control] = []
var _boutons_pages: Array[Button] = []


func _enter_tree() -> void:
	if theme == null:
		theme = Habillage.creer_theme()
		theme.default_font_size = TAILLE_TEXTE
		for variation: String in ["Legende", "Titre"]:
			theme.set_font_size("font_size", variation, TAILLE_LEGENDE)
		theme.set_font_size("font_size", "Badge", TAILLE_TEXTE)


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
	appliquer_echelle()
	get_window().size_changed.connect(appliquer_echelle)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_construire()
	client = ClientPytheas.new()
	client.name = "Client"
	add_child(client)
	client.role = Protocole.ROLE_INSTRUCTEUR
	client.fenetre = Protocole.FENETRE_DEFAUT
	client.cartes_s57_voulues = true              # 0.19.0
	client.champs_voulus = true                   # 0.22.0 : messages champs et marees (vérité)
	client.carte_s57_recue.connect(recevoir_carte_s57)
	client.etat_connexion_change.connect(_sur_etat_connexion)
	client.zone_recue.connect(carte.afficher_zone)
	client.zone_recue.connect(afficher_zone_marine)
	client.navires_recus.connect(func(n: Protocole.Navires) -> void: carte.afficher_navires(n, ""))
	client.etat_recu.connect(_sur_etat)
	client.salle_recue.connect(_sur_salle)
	client.accuse_recu.connect(_sur_accuse)
	client.erreur_recue.connect(_sur_erreur)
	client.fin_recue.connect(_sur_fin)
	environnement.client = client
	configurateur.brancher(client)                # 0.17.0
	regards = RegardsVues.new()
	regards.name = "RegardsVues"
	regards.carte = carte
	carte.ajouter_couche(regards)
	carte.vue_changee.connect(regards.queue_redraw)
	client.vue_recue.connect(regards.recevoir)
	client.cabines_recues.connect(func(_etat: Dictionary) -> void: _rafraichir())   # cabines créées au configurateur
	carte_tuiles = CarteTuiles.new()              # J11c : carte de situation en tuiles (grandes zones sans S-57)
	carte_tuiles.name = "CarteTuiles"
	add_child(carte_tuiles)
	carte_tuiles.brancher(client)
	carte_tuiles.ajouter_carte(carte)
	panneau_pnj.brancher(client, carte)           # 0.18.0
	panneau_pnj.notifier = notifier
	panneau_pnj.pnj_choisi.connect(choisir_navire)
	panneau_pnj.statut_change.connect(_changer_statut)   # 0.26.0
	panneau_pnj.nom_ais_change.connect(_changer_nom_ais)
	client.navires_recus.connect(_afficher_doublons_ais)
	panneau_pnj.cap_change.connect(_changer_cap)         # ETDEL, 14/11/2026 : cap initial du trafic
	panneau_pnj.vitesse_change.connect(_changer_vitesse)
	client.navires_recus.connect(panneau_pnj.actualiser_navires)
	# 0.22.0 : page Environnement (couche des champs, zones, marée) ; ses gestes passent avant ceux des PNJ.
	panneau_environnement.brancher(client, carte)
	panneau_environnement.notifier = notifier
	var souris_pnj: Callable = carte.intercepteur_souris
	var prise := PriseNavire.new()                # clic : choisit un navire ; glissé : le déplace (préparation)
	prise.name = "PriseNavire"
	prise.actif = _prise_active
	prise.navires = _navires_prenables
	prise.plan_vers_ecran = func(plan: Vector2) -> Vector2: return carte.ecran_depuis_plan(plan.x, plan.y)
	prise.ecran_vers_plan = func(px: Vector2) -> Vector2: return carte.plan_depuis_ecran(px)
	prise.echelle = carte.echelle_px_par_m
	prise.choisi = _choisir_depuis_carte
	prise.courant = func() -> String: return navire_choisi
	prise.fini = _deposer_navire
	carte.ajouter_couche(prise)
	carte.intercepteur_souris = func(event: InputEventMouse) -> bool:
		return (_poser_au_clic(event) or panneau_environnement.souris(event) or (souris_pnj.is_valid() and bool(souris_pnj.call(event)))
				or prise.souris(event))
	if arguments.onglet == "cabines":
		choisir_onglet(ONGLET_CABINES)
	elif arguments.onglet in ["trafic", "environnement"]:
		choisir_page(PAGE_PNJ if arguments.onglet == "trafic" else PAGE_ENVIRONNEMENT)
	navire_choisi = arguments.navire
	for erreur in arguments.erreurs:
		print("INSTRUCTEUR option ignorée : " + erreur)
	print("INSTRUCTEUR %s — serveur %s, port TCP %d" % [
		ProjectSettings.get_setting("application/config/version", ""), arguments.serveur, arguments.port_tcp])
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


## Virgule décimale acceptée (ETDEL, 17/11/2026). Un nombre tapé dans un champ numérique est pris en compte au clic suivant, sans Entrée : la SpinBox de Godot
## n'applique son texte qu'à Entrée ou à la perte du focus, et boutons, listes et carte ne le prennent pas.
## Une seule ligne pour tous les champs de toutes les pages ; _input passe avant le traitement du clic.
func _input(event: InputEvent) -> void:
	var nom := get_viewport().gui_get_focus_owner() as LineEdit
	if nom != null and nom.has_meta(&"nom_ais") and event is InputEventMouseButton and event.pressed \
			and not nom.get_global_rect().has_point((event as InputEventMouseButton).position):
		nom.release_focus()                            # nom tapé : pris en compte au clic suivant, comme un nombre
	if _pose_armee and event is InputEventKey and event.pressed and (event as InputEventKey).keycode == KEY_ESCAPE:
		armer_pose(false)
		get_viewport().set_input_as_handled()
		return
	var champ := get_viewport().gui_get_focus_owner() as LineEdit
	if champ == null or not champ.get_parent() is SpinBox:
		return
	var touche := event as InputEventKey
	var entree := touche != null and touche.pressed and touche.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_TAB]
	if entree or (event is InputEventMouseButton and event.pressed):
		champ.text = champ.text.replace(",", ".")      # virgule décimale : « 2,5 » vaut « 2.5 » (ETDEL, 17/11/2026)
		(champ.get_parent() as SpinBox).apply()


## Touches de l'échelle du texte (celles de la cabine) ; un champ en cours de saisie les garde (texte tapé).
func _unhandled_key_input(event: InputEvent) -> void:
	var touche := event as InputEventKey
	var champ := get_viewport().gui_get_focus_owner() as LineEdit      # validé par Entrée, il garde le focus
	if touche == null or not touche.pressed or touche.echo or (champ != null and champ.is_editing()):
		return
	match touches.action(touche):
		"texte_plus":
			echelle_texte.changer(1)
		"texte_moins":
			echelle_texte.changer(-1)
		"texte_ecran":
			echelle_texte.par_defaut()
		_:
			return
	get_viewport().set_input_as_handled()
	appliquer_echelle(true)


## Échelle du texte appliquée au canevas (voulue, réduite si la fenêtre est trop petite : EchelleTexte.appliquee) ;
## `annoncer` : notification de la nouvelle échelle, comme en cabine (poste.gd, appliquer_echelle).
func appliquer_echelle(annoncer := false) -> void:
	echelle_texte.appliquer(get_window())
	if not annoncer:
		return
	var voulue := echelle_texte.voulue()
	var appliquee := get_window().content_scale_factor
	var texte := "Échelle du texte : " + EchelleTexte.texte(voulue)
	if is_nan(echelle_texte.reglee):
		texte += " (celle de l'écran)"
	if appliquee < voulue - 1e-6:
		texte += ", %s dans cette fenêtre trop petite" % EchelleTexte.texte(appliquee)
	notifier(texte)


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
	var titre := _etiquette("Vérité du serveur")
	titre.add_theme_color_override("font_color", Habillage.ACCENT)
	ligne.add_child(titre)
	_etat_exercice = _etiquette("")
	_etat_exercice.theme_type_variation = &"Badge"
	BandeauSouple.preparer(_etat_exercice)    # titre long : coupé, jamais les boutons hors de la fenêtre
	_etat_exercice.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_etat_exercice.custom_minimum_size = Vector2(PLANCHER_ETAT, 0.0)
	ligne.add_child(_etat_exercice)
	# 0.16.0 : un seul bouton d'exercice visible à la fois, selon l'état publié : Lancer (préparation), Déclencher
	# (lancé, temps figé), Pause ou Reprendre (temps déclenché).
	_bouton_lancer = _bouton("Lancer l'exercice", lancer)
	_bouton_lancer.name = "BoutonLancer"
	_bouton_lancer.tooltip_text = "Lancer l'exercice : il s'ouvre en pause, temps figé, jusqu'au déclenchement"
	ligne.add_child(_bouton_lancer)
	_bouton_declencher = _bouton("Déclencher", declencher)
	_bouton_declencher.name = "BoutonDeclencher"
	_bouton_declencher.theme_type_variation = &"BoutonPause"
	_bouton_declencher.tooltip_text = "Déclencher le temps de l'exercice (cabines prêtes)"
	_bouton_declencher.visible = false
	ligne.add_child(_bouton_declencher)
	_bouton_pause = _bouton("Pause", _basculer_pause)
	_bouton_pause.name = "BoutonPause"
	_bouton_pause.visible = false
	ligne.add_child(_bouton_pause)
	_accelerations = OptionButton.new()
	_accelerations.focus_mode = Control.FOCUS_NONE
	for valeur in ACCELERATIONS:
		_accelerations.add_item("×%d" % roundi(valeur))
	_accelerations.item_selected.connect(_choisir_acceleration)
	_accelerations.tooltip_text = "Accélération de la simulation"
	ligne.add_child(_accelerations)
	_acceleration_tenue = _etiquette("")
	_acceleration_tenue.name = "AccelerationTenue"
	_acceleration_tenue.visible = false
	ligne.add_child(_acceleration_tenue)
	_retard_abandonne = _etiquette("")
	_retard_abandonne.name = "RetardAbandonne"
	_retard_abandonne.visible = false
	_retard_abandonne.tooltip_text = "Retard non rattrapé après un gel du PC ou une pause, cumulé depuis le début de l'exercice"
	ligne.add_child(_retard_abandonne)
	_bouton_arreter =_bouton("Arrêter", func() -> void: _commander(Protocole.ACTION_ARRETER))
	_bouton_arreter.tooltip_text = "Arrêter l'exercice : retour en préparation, navires à leur position de départ"
	ligne.add_child(_bouton_arreter)
	_heure = _etiquette("--:--:--")
	_heure.add_theme_font_size_override("font_size", 20)
	_heure.tooltip_text = "Temps de l'exercice écoulé depuis le début"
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

	# 0.17.0 : onglets Exercice et Cabines, avertissements des cabines à droite.
	_construire_onglets(disposition)

	# Corps : carte, environnement, panneau.
	var corps := HBoxContainer.new()
	corps.size_flags_vertical = Control.SIZE_EXPAND_FILL
	corps.add_theme_constant_override("separation", 0)
	disposition.add_child(corps)
	_corps = corps
	# 0.17.0 : configurateur des cabines (onglet Cabines), à la place du corps.
	configurateur = Configurateur.new()
	configurateur.name = "Configurateur"
	configurateur.size_flags_vertical = Control.SIZE_EXPAND_FILL
	configurateur.visible = false
	configurateur.appliquer_instruments = appliquer_instruments_cabine
	configurateur.avertissements_changes.connect(_afficher_avertissements_cabines)
	disposition.add_child(configurateur)
	carte = Carte2D.new()
	carte.name = "Carte"
	carte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	carte.etiquettes_navires = true
	carte.metres_sous_dixieme = true
	corps.add_child(carte)
	_construire_carte_marine()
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
	environnement.largeur_contenu = LARGEUR_ENVIRONNEMENT
	corps.add_child(environnement)
	environnement.ouvert = true
	environnement._appliquer_ouverture()

	var panneau := PanelContainer.new()
	panneau.theme_type_variation = &"Panneau"
	panneau.custom_minimum_size = Vector2(LARGEUR_PANNEAU, 0.0)
	corps.add_child(panneau)
	# 0.18.0 : deux pages, Général et PNJ et routes.
	var pages := VBoxContainer.new()
	pages.add_theme_constant_override("separation", 6)
	panneau.add_child(pages)
	var ligne_pages := HBoxContainer.new()
	ligne_pages.name = "Pages"
	ligne_pages.add_theme_constant_override("separation", 4)
	pages.add_child(ligne_pages)
	for rang in NOMS_PAGES.size():
		var bouton_page := _bouton(NOMS_PAGES[rang], choisir_page.bind(rang))
		bouton_page.name = ["PageGeneral", "PagePnj", "PageEnvironnement"][rang]
		bouton_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ligne_pages.add_child(bouton_page)
		_boutons_pages.append(bouton_page)
	_alerte_ais = _etiquette("")
	_alerte_ais.name = "AlerteNomsAis"
	_alerte_ais.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_alerte_ais.add_theme_color_override("font_color", Habillage.AVERTISSEMENT)
	_alerte_ais.visible = false
	pages.add_child(_alerte_ais)
	var defilement := ScrollContainer.new()
	defilement.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	defilement.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pages.add_child(defilement)
	var defilement_pnj := ScrollContainer.new()
	defilement_pnj.name = "DefilementPnj"
	defilement_pnj.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	defilement_pnj.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pages.add_child(defilement_pnj)
	panneau_pnj = PanneauPnj.new()
	panneau_pnj.name = "PanneauPnj"
	panneau_pnj.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	panneau_pnj.size_flags_vertical = Control.SIZE_EXPAND_FILL      # la liste du trafic prend la hauteur de la colonne
	defilement_pnj.add_child(panneau_pnj)
	var defilement_environnement := ScrollContainer.new()
	defilement_environnement.name = "DefilementEnvironnement"
	defilement_environnement.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	defilement_environnement.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pages.add_child(defilement_environnement)
	panneau_environnement = PanneauEnvironnement.new()
	panneau_environnement.name = "PanneauEnvironnement"
	panneau_environnement.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	defilement_environnement.add_child(panneau_environnement)
	_pages.assign([defilement, defilement_pnj, defilement_environnement])
	choisir_page(PAGE_GENERAL)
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
	var supprimer := _bouton("Supprimer", func() -> void:
			if _scenarios.selected >= 0 and salle != null:
				var nom := str(salle.scenarios[_scenarios.selected]["nom"])
				_a_supprimer = [nom]
				_confirmation_suppression.dialog_text = "Supprimer le scénario « %s » ?" % nom
				_confirmation_suppression.popup_centered())
	supprimer.tooltip_text = "Supprimer le scénario choisi, livré ou enregistré"
	ligne_scenario.add_child(supprimer)
	_explorateur = ExplorateurScenarios.new()
	_explorateur.charger = charger_scenario
	_explorateur.supprimer.connect(supprimer_scenarios)
	add_child(_explorateur)
	var exercices := _bouton("Exercices…", func() -> void:
			if salle != null:
				_explorateur.montrer(salle.scenarios))
	exercices.tooltip_text = "Liste des scénarios : zone, navires, trafic, cabines ; ouvrir, supprimer en nombre"
	ligne_zone.add_child(exercices)               # la ligne des scénarios est déjà pleine
	colonne.add_child(ligne_scenario)
	_confirmation_suppression = ConfirmationDialog.new()
	_confirmation_suppression.title = "Supprimer le scénario"
	_confirmation_suppression.ok_button_text = "Supprimer"
	_confirmation_suppression.cancel_button_text = "Annuler"
	_confirmation_suppression.confirmed.connect(func() -> void: supprimer_scenarios(_a_supprimer))
	add_child(_confirmation_suppression)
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
	_construire_heure()

	_titre_navires = _titre("NAVIRES")
	colonne.add_child(_titre_navires)
	var ligne_ajout := HBoxContainer.new()
	_modeles = _liste_deroulante()
	ligne_ajout.add_child(_modeles)
	_bouton_ajouter = _bouton("Placer", func() -> void: armer_pose(not _pose_armee))
	_bouton_ajouter.name = "BoutonPlacerNavire"
	_bouton_ajouter.tooltip_text = "Un clic gauche sur la carte pose le navire à ce point ; Échap : annuler"
	ligne_ajout.add_child(_bouton_ajouter)
	colonne.add_child(ligne_ajout)
	_liste_navires = ItemList.new()
	_liste_navires.custom_minimum_size = Vector2(0, 130)
	_liste_navires.focus_mode = Control.FOCUS_NONE
	_liste_navires.item_selected.connect(func(i: int) -> void: choisir_navire(_nom_de_ligne(i)))
	colonne.add_child(_liste_navires)
	_aide_placement = _etiquette("Préparation : clic sur un navire de la carte : le choisit ; bouton enfoncé et glissé : le déplace.")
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
	grille.add_child(_etiquette("Nom (AIS)"))
	_nom_ais = champ_nom_ais()
	_nom_ais.text_submitted.connect(func(_t: String) -> void: _nom_ais.release_focus())
	_nom_ais.focus_exited.connect(func() -> void: _changer_nom_ais(navire_choisi, _nom_ais.text))
	grille.add_child(_nom_ais)
	grille.add_child(_etiquette("Cabine"))
	_cabine = OptionButton.new()
	_cabine.name = "CabineNavire"
	_cabine.focus_mode = Control.FOCUS_NONE
	_cabine.item_selected.connect(func(_i: int) -> void: _changer_navire())
	grille.add_child(_cabine)
	# 0.16.0 : instruments en service du navire choisi (tous par défaut), réglés au chargement.
	var titre_instruments := _etiquette("Instruments en service")
	titre_instruments.theme_type_variation = &"Legende"
	colonne.add_child(titre_instruments)
	var grille_instruments := GridContainer.new()
	grille_instruments.name = "Instruments"
	grille_instruments.columns = 4
	grille_instruments.add_theme_constant_override("h_separation", 4)
	colonne.add_child(grille_instruments)
	for instrument: String in Protocole.INSTRUMENTS:
		var case := CheckBox.new()
		case.name = "Instrument_" + instrument
		case.text = LIBELLES_INSTRUMENTS.get(instrument, instrument)
		case.focus_mode = Control.FOCUS_NONE
		case.button_pressed = true
		case.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		case.toggled.connect(func(_b: bool) -> void: _changer_instruments())
		grille_instruments.add_child(case)
		_cases_instruments[instrument] = case
	_bouton_retirer = _bouton("Retirer le navire", retirer_navire)
	colonne.add_child(_bouton_retirer)

	colonne.add_child(_titre("DÉPLACER UN NAVIRE"))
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
	# 0.16.0 : fenêtres connectées par cabine et par PC ; la section passe au-dessus des navires pendant l'exercice.
	_colonne_panneau = colonne
	_section_cabines = VBoxContainer.new()
	_section_cabines.name = "SectionCabines"
	_section_cabines.add_theme_constant_override("separation", 6)
	colonne.add_child(_section_cabines)
	_section_cabines.add_child(_titre("CABINES ET FENÊTRES CONNECTÉES"))
	_cabines = VBoxContainer.new()
	_cabines.name = "Cabines"
	_cabines.add_theme_constant_override("separation", 1)
	_section_cabines.add_child(_cabines)


## 0.17.0 : ligne des onglets (Exercice, Cabines) et des avertissements des cabines, sous le bandeau.
# --- Carte marine S-57 (0.19.0) -----------------------------------------------------------------------------

func _construire_carte_marine() -> void:
	carte_marine = CarteMarine.new()
	carte_marine.name = "CarteMarine"
	carte_marine.carte = carte
	carte.regler_fond_externe(carte_marine)
	carte.vue_changee.connect(carte_marine.queue_redraw)
	var lignes := VBoxContainer.new()
	lignes.add_theme_constant_override("separation", 2)
	var reglages := HBoxContainer.new()
	reglages.name = "ReglagesCarteMarine"
	reglages.alignment = BoxContainer.ALIGNMENT_END
	reglages.add_theme_constant_override("separation", 6)
	lignes.add_child(reglages)
	var fond := PanelContainer.new()
	fond.theme_type_variation = &"Badge"
	fond.add_child(lignes)
	carte.add_child(fond)
	fond.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	fond.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	fond.offset_right = -8.0
	fond.offset_top = 8.0
	_reglages_carte_marine = fond
	# § 10.2 : couleurs de jour seulement, four shades réglables sans profondeur de sécurité.
	carte_marine.securite_marquee = false
	_mention_carte = _etiquette("Ne pas utiliser pour la navigation")
	_mention_carte.name = "MentionCarte"
	_mention_carte.theme_type_variation = &"Legende"
	carte.add_child(_mention_carte)
	_mention_carte.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_mention_carte.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_mention_carte.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_mention_carte.offset_right = -12.0
	_mention_carte.offset_bottom = -8.0
	var teintes := _etiquette("Teintes (m)")
	teintes.tooltip_text = "Limites des quatre teintes des fonds : faible, moyenne, grande profondeur"
	reglages.add_child(teintes)
	for champ: String in ["profondeur_faible", "profondeur_securite", "profondeur_grande"]:
		var spin := _spin(0.0, PROFONDEUR_TEINTE_MAX, 0.5)
		spin.name = "Teinte_" + champ
		spin.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		spin.custom_minimum_size = Vector2(58.0, 0.0)
		spin.value = carte_marine.get(champ)
		spin.value_changed.connect(func(valeur: float) -> void:
			carte_marine.set(champ, valeur)
			_borner_teintes())
		reglages.add_child(spin)
		_teintes.append(spin)
	_borner_teintes()
	# ETDEL, 14/11/2026 : informations affichées au choix, comme les catégories d'affichage d'un ECDIS (choix gardé par
	# la carte marine).
	var cases := HBoxContainer.new()
	cases.name = "AffichageCarteMarine"
	cases.alignment = BoxContainer.ALIGNMENT_END
	cases.add_theme_constant_override("separation", 6)
	lignes.add_child(cases)
	for categorie: Array in CarteMarine.CATEGORIES:
		var case := CheckBox.new()
		case.name = "Afficher_" + categorie[0]
		case.text = categorie[1]
		case.tooltip_text = categorie[2]
		case.focus_mode = Control.FOCUS_NONE
		case.button_pressed = carte_marine.montre(categorie[0])
		case.toggled.connect(func(oui: bool) -> void: carte_marine.montrer(categorie[0], oui))
		cases.add_child(case)
	_actualiser_carte_marine()


## ETDEL, 14/11/2026 : limites des teintes strictement croissantes : chaque champ est borné par ses voisins, au pas du
## champ (une saisie au-delà est ramenée à la borne, sans message).
func _borner_teintes() -> void:
	for k in _teintes.size():
		var spin := _teintes[k]
		spin.min_value = _teintes[k - 1].value + spin.step if k > 0 else 0.0
		spin.max_value = _teintes[k + 1].value - spin.step if k < _teintes.size() - 1 else PROFONDEUR_TEINTE_MAX


## Rendu S-57 reçu par le paquet de la zone servie.
func recevoir_carte_s57(fichier: Protocole.FichierPaquet, donnees: Dictionary) -> void:
	if client.zone == null:
		return
	carte_marine.ajouter_rendu(client.zone.nom, fichier.chemin, donnees)
	_actualiser_carte_marine()


func afficher_zone_marine(zone: Protocole.Zone) -> void:
	carte_marine.afficher_zone(zone)
	_actualiser_carte_marine()


## Carte S-57 dès que la zone en a une ; sinon carte de situation (carte 2D), jamais une carte inventée.
func _actualiser_carte_marine() -> void:
	var actif := carte_marine.a_une_carte()
	carte_marine.visible = actif
	_mention_carte.visible = not actif
	carte.fond_externe_actif = actif
	carte.couleur_autres_navires = COULEUR_NAVIRES_S57 if actif else Habillage.AUTRE_NAVIRE
	if _reglages_carte_marine != null:
		_reglages_carte_marine.visible = actif
	carte_marine.queue_redraw()


func _construire_onglets(disposition: VBoxContainer) -> void:
	var cadre := PanelContainer.new()
	cadre.name = "Onglets"
	cadre.theme_type_variation = &"Bandeau"
	disposition.add_child(cadre)
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", SEPARATION_BANDEAU)
	cadre.add_child(ligne)
	for rang in 2:
		var bouton := _bouton("Exercice" if rang == ONGLET_EXERCICE else "Cabines", choisir_onglet.bind(rang))
		bouton.name = "OngletExercice" if rang == ONGLET_EXERCICE else "OngletCabines"
		ligne.add_child(bouton)
		_boutons_onglets.append(bouton)
	# Zone sans largeur minimale (la ligne tient toujours dans la fenêtre) : les avertissements, alignés à droite,
	# sont coupés à gauche s'ils sont trop longs (texte entier en infobulle).
	var zone := Control.new()
	zone.name = "ZoneAvertissements"
	zone.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	zone.clip_contents = true
	ligne.add_child(zone)
	_avertissements_cabines = HBoxContainer.new()
	_avertissements_cabines.name = "AvertissementsCabines"
	_avertissements_cabines.add_theme_constant_override("separation", 16)
	_avertissements_cabines.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	_avertissements_cabines.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	zone.add_child(_avertissements_cabines)
	zone.custom_minimum_size = Vector2(0.0, 24.0)
	_marquer_onglet()


## 0.18.0 : page du panneau de droite (PAGE_GENERAL ou PAGE_PNJ) ; en quittant la page des PNJ, placement et traçage
## s'arrêtent.
func choisir_page(rang: int) -> void:
	page = rang
	if rang != PAGE_GENERAL and _pose_armee:
		armer_pose(false)
	for i in _pages.size():
		_pages[i].visible = i == rang
		_boutons_pages[i].theme_type_variation = &"BoutonActif" if i == rang else &""
	if rang != PAGE_PNJ and panneau_pnj != null:
		panneau_pnj.regler_placement(false)
		panneau_pnj.editeur.regler_tracer(false)
	if rang != PAGE_ENVIRONNEMENT and panneau_environnement != null and panneau_environnement.editeur.dessin_actif:
		panneau_environnement.annuler_dessin()


## 0.17.0 : onglet du poste (ONGLET_EXERCICE ou ONGLET_CABINES).
func choisir_onglet(rang: int) -> void:
	onglet = rang
	if _corps != null:
		_corps.visible = rang == ONGLET_EXERCICE
		configurateur.visible = rang == ONGLET_CABINES
	_marquer_onglet()


func _marquer_onglet() -> void:
	for rang in _boutons_onglets.size():
		_boutons_onglets[rang].theme_type_variation = &"BoutonActif" if rang == onglet else &""


## 0.17.0 : avertissements des cabines (configurateur) : à droite des onglets, un par cabine (rouge si elle n'a aucun
## écran de conduite présent, orange sinon) et dans l'infobulle du bouton Lancer (le lancement n'est jamais bloqué).
func _afficher_avertissements_cabines(liste: Array) -> void:
	avertissements_cabines = liste
	var textes := PackedStringArray()
	for a: Dictionary in liste:
		textes.append(str(a["texte"]))
	for enfant in _avertissements_cabines.get_children():
		_avertissements_cabines.remove_child(enfant)
		enfant.queue_free()
	for a: Dictionary in liste:
		var etiquette := _etiquette(str(a["texte"]))
		etiquette.add_theme_color_override("font_color", Habillage.ALERTE if bool(a["grave"]) else
				Habillage.AVERTISSEMENT)
		etiquette.tooltip_text = etiquette.text
		etiquette.mouse_filter = Control.MOUSE_FILTER_PASS
		_avertissements_cabines.add_child(etiquette)
	_bouton_lancer.tooltip_text = "Lancer l'exercice : il s'ouvre en pause, temps figé, jusqu'au déclenchement" + \
			("" if textes.is_empty() else "\n" + "\n".join(textes))


## 0.17.0 : instruments en service réglés au configurateur pour une cabine : en préparation, appliqués au navire
## attribué à cette cabine (message preparation) ; rend l'id du message, ou −1 (pas en préparation, aucun navire).
func appliquer_instruments_cabine(nom_cabine: String, instruments: Array) -> int:
	if not preparation_modifiable() or nom_cabine.is_empty():
		return -1
	var trouve := false
	for nv: Dictionary in preparation.get("navires", []):
		if str(nv["cabine"]) == nom_cabine:
			nv["instruments"] = instruments_ordonnes(instruments)
			trouve = true
	if not trouve:
		return -1
	print("INSTRUCTEUR instruments de la %s : %s" % [nom_cabine, ", ".join(PackedStringArray(instruments))])
	var id := envoyer_preparation()
	_rafraichir()
	return id


## Heure de l'exercice, la seule horloge (ETDEL, 16/12/2026) : jour et nuit, marée, lune et heure UTC à bord la suivent. En
## préparation, c'est l'heure de début ; exercice lancé, elle change à chaud (message eclairage).
func _construire_heure() -> void:
	var colonne_env := environnement._contenu.get_child(0) as VBoxContainer
	# 0.16.0 : colonne défilante (elle dépasse sur un écran de moins de 900 px à 125 %).
	var defilement := ScrollContainer.new()
	defilement.name = "DefilementEnvironnement"
	defilement.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	environnement._contenu.remove_child(colonne_env)
	environnement._contenu.add_child(defilement)
	colonne_env.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	defilement.add_child(colonne_env)
	colonne_env.add_child(_titre("HEURE DE L'EXERCICE (UTC)"))
	_heure_exercice = _etiquette("—")
	_heure_exercice.name = "HeureExercice"
	_heure_exercice.tooltip_text = "Jour et nuit, marée, lune et heure des instruments la suivent"
	colonne_env.add_child(_heure_exercice)
	var ligne_saisie := HBoxContainer.new()
	_saisie_heure = LineEdit.new()
	_saisie_heure.name = "SaisieHeure"
	_saisie_heure.placeholder_text = "2026-06-21 10:00"
	_saisie_heure.tooltip_text = "Date et heure UTC, réglables avant et pendant l'exercice"
	_saisie_heure.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_saisie_heure.text_submitted.connect(func(_t: String) -> void: appliquer_saisie_heure())
	ligne_saisie.add_child(_saisie_heure)
	_bouton_heure = _bouton("Appliquer", appliquer_saisie_heure)
	ligne_saisie.add_child(_bouton_heure)
	colonne_env.add_child(ligne_saisie)
	var ligne_pas := HBoxContainer.new()
	ligne_pas.add_theme_constant_override("separation", 4)
	for pas in PAS_HEURE:
		var signe := "+" if pas > 0 else "−"
		var texte := ("%s%d h" % [signe, roundi(absf(pas) / 3600.0)]) if absi(pas) >= 3600 \
				else ("%s%d min" % [signe, roundi(absf(pas) / 60.0)])
		var bouton := _bouton(texte, decaler_heure.bind(float(pas)))
		bouton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ligne_pas.add_child(bouton)
		_boutons_pas_heure.append(bouton)
	colonne_env.add_child(ligne_pas)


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


## Accélération tenue par le serveur, à côté de la demandée ; en couleur d'avertissement au-delà de ECART_ACCELERATION.
## Cachée quand le serveur ne la publie pas (pause, départ, serveur antérieur).
func _afficher_acceleration_tenue(etat: Protocole.Etat) -> void:
	_retard_abandonne.visible = etat.retard_abandonne > 0.0
	_retard_abandonne.text = "retard abandonné %s s" % Unites.nombre(etat.retard_abandonne, 1)
	_acceleration_tenue.visible = not is_nan(etat.acceleration_effective)
	if not _acceleration_tenue.visible:
		return
	_acceleration_tenue.text = "tenue ×%s" % Unites.nombre(etat.acceleration_effective, 1)
	var ecart := absf(etat.acceleration_effective / etat.acceleration - 1.0) > ECART_ACCELERATION
	if ecart:
		_acceleration_tenue.add_theme_color_override("font_color", Habillage.AVERTISSEMENT)
	else:
		_acceleration_tenue.remove_theme_color_override("font_color")
	_acceleration_tenue.tooltip_text = ("Accélération tenue par le serveur sur les 5 dernières secondes ; retard %s s" %
			Unites.nombre(etat.retard, 1))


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
	if etat == ClientPytheas.ETABLIE and arguments.meteo_essai and _id_meteo_essai < 0:
		# 0.15.1, essais : ciel couvert à 7/8, pluie modérée (valeurs d'essai sans source).
		var meteo := arguments.meteo_essai_valeurs.split(",")
		var nuages := clampf(meteo[0].to_float(), 0.0, 1.0) if meteo.size() == 2 else 0.875
		var pluie := clampf(meteo[1].to_float(), 0.0, 1.0) if meteo.size() == 2 else 0.6
		_id_meteo_essai = client.regler_environnement(null, null, NAN, nuages, pluie)
		print("INSTRUCTEUR météo d'essai envoyée (id %d)" % _id_meteo_essai)
	if etat == ClientPytheas.HORS_LIGNE:
		salle = null
		_id_preparation = -1
		_id_lancer = -1
		armer_pose(false)
		_acceleration_tenue.visible = false
		carte.oublier_etat()
		panneau_pnj.oublier()
	_rafraichir()


func _sur_etat(etat: Protocole.Etat) -> void:
	dernier_etat = etat
	carte.recevoir_etat(etat)
	environnement.afficher_etat(etat)
	_heure.text = Unites.texte_heure(etat.heure)
	_afficher_acceleration_tenue(etat)
	panneau_pnj.actualiser_etat(etat)             # 0.18.0
	panneau_environnement.actualiser_etat(etat)   # 0.22.0
	regards.navires = etat.navires
	regards.queue_redraw()
	_rafraichir_figes()
	_rafraichir_boutons()
	_rafraichir_heures()


## Salle reçue : la préparation du serveur fait foi (copie de travail remplacée), listes et contrôles remplis.
func _sur_salle(nouvelle: Protocole.Salle) -> void:
	salle = nouvelle
	_adopter_si_a_jour()
	panneau_pnj.actualiser_salle(nouvelle)        # 0.18.0
	panneau_environnement.actualiser_salle(nouvelle)   # 0.22.0
	# 0.18.0 : un PNJ ajouté en direct n'est pas dans la préparation : il reste choisi tant qu'il est publié.
	if navire_prepare(navire_choisi).is_empty() and not navire_publie(navire_choisi):
		var restants: Array = preparation["navires"]
		navire_choisi = str(restants[0]["nom"]) if not restants.is_empty() else ""
	if _heure_accusee:                       # 0.16.0 : salle qui suit l'accusé du réglage : elle fait foi
		_heure_accusee = false
		_heure_en_attente = false
	_rafraichir()


## La copie de travail prend la préparation publiée par le serveur.
func _adopter_preparation() -> void:
	preparation = preparation_depuis_salle(salle)
	_verifier_depot(salle)


## Salle publiée avant la réponse au dernier envoi : elle ne porte pas encore les derniers réglages, la copie de travail
## est gardée jusqu'à l'accusé.
func _adopter_si_a_jour() -> void:
	if _id_preparation < 0:
		_adopter_preparation()


func _sur_accuse(accuse: Protocole.Accuse) -> void:
	environnement.recevoir_accuse(accuse)
	if accuse.id == _id_preparation and _id_preparation >= 0:
		_id_preparation = -1
		if salle != null:
			_adopter_preparation()
			_rafraichir()
	if accuse.id == _id_lancer and _id_lancer >= 0:
		_id_lancer = -1
		_rafraichir()
	if accuse.id == _id_heure and _id_heure >= 0:
		_heure_accusee = true
	if accuse.id == _id_deplacement and _id_deplacement >= 0:
		print("INSTRUCTEUR déplacement accusé (id %d)" % accuse.id)
		notifier("« %s » déplacé" % navire_choisi)
	if accuse.id == _id_arret_serveur and _id_arret_serveur >= 0:
		arret_serveur_accepte = true
	if _suppressions.has(accuse.id):
		var nom: String = _suppressions[accuse.id]
		_suppressions.erase(accuse.id)
		print("INSTRUCTEUR scénario %s supprimé" % nom)
		notifier("Scénario « %s » supprimé" % nom)


func _sur_erreur(erreur: Protocole.ErreurServeur) -> void:
	environnement.recevoir_erreur(erreur)
	if erreur.id == _id_heure and _id_heure >= 0:
		_heure_en_attente = false
		_heure_accusee = false
	_depot = {}
	_suppressions.erase(erreur.id)            # le refus est notifié plus bas
	if erreur.id == _id_preparation:
		_id_preparation = -1
	if erreur.id == _id_lancer:
		_id_lancer = -1
	# 0.24.0 : la copie de travail revient à ce que le serveur a gardé (zone refusée, en cours de copie).
	if salle != null and preparation_modifiable() and _id_preparation < 0:
		preparation = preparation_depuis_salle(salle)
		_rafraichir()
	notifier("Refusé par le serveur : " + erreur.message)
	print("INSTRUCTEUR refusé par le serveur : " + erreur.message)


# --- Préparation ------------------------------------------------------------------------------------------

## Copie de travail de la préparation, sous la forme du message preparation (positions par n et e).
static func preparation_depuis_salle(s: Protocole.Salle) -> Dictionary:
	var p := s.preparation
	var navires := []
	for nv in p.navires:
		var copie := {"nom": nv.nom, "modele": nv.modele, "titre": nv.titre, "cabine": nv.cabine, "n": nv.n,
				"e": nv.e, "cap": nv.cap, "vitesse": nv.vitesse, "instruments": instruments_ordonnes(nv.instruments),
				"livree": nv.livree, "nom_ais": nv.nom_ais}
		# 0.18.0 : la route d'un navire sans cabine (PNJ) est gardée ; absente : sans route (défaut null).
		if nv.cabine.is_empty() and not nv.route.is_empty():
			copie["route"] = RoutePnj.copie(nv.route)
		if nv.cabine.is_empty() and not nv.statut.is_empty():     # 0.26.0 : statut au départ (défaut "")
			copie["statut"] = nv.statut
		navires.append(copie)
	var reglages := p.environnement
	# 0.22.0 (J12) : facteur de rafale et zones d'environnement de la préparation gardés (un message preparation sans
	# zones les effacerait).
	return {"nom": p.nom, "titre": p.titre, "zone": p.zone, "debut": p.debut,
			"environnement": {"vent": reglages.vent.message(), "courant": reglages.courant.message(),
					"visibilite": reglages.visibilite, "nuages": reglages.nuages, "pluie": reglages.pluie,
					"rafales": reglages.rafales},
			"navires": navires, "zones": p.zones.duplicate(true)}


## 0.16.0 : instruments en service dans l'ordre de Protocole.INSTRUMENTS (noms inconnus écartés), en Array (JSON).
static func instruments_ordonnes(liste: Variant) -> Array:
	var ordonnes := []
	for instrument: String in Protocole.INSTRUMENTS:
		if instrument in liste:
			ordonnes.append(instrument)
	return ordonnes


## Vrai si la préparation peut être changée : session établie, salle reçue, exercice en préparation, pas de lancement en
## cours.
func preparation_modifiable() -> bool:
	return client != null and client.session_etablie() and salle != null and not salle.en_cours() and _id_lancer < 0


## Navires de la copie de travail attribués à une cabine (liste de « Général »), dans leur ordre.
func navires_joues() -> Array:
	return (preparation.get("navires", []) as Array).filter(func(nv: Dictionary) -> bool:
		return not str(nv["cabine"]).is_empty())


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
	if id >= 0:
		_id_preparation = id
	print("INSTRUCTEUR préparation envoyée (id %d) : %d navire(s)" % [id, (preparation["navires"] as Array).size()])
	return id


## 0.31.0 : motif d'invalidité du navire `nom` publié par le serveur ("" : valide).
func _motif_navire(nom: String) -> String:
	if salle != null:
		for nv in salle.preparation.navires:
			if nv.nom == nom:
				return nv.motif
	return ""


## Nom libre pour un nouveau navire du modèle `modele` : « modele_1 », « modele_2 »…
func nom_libre(modele: String) -> String:
	var k := 1
	while not navire_prepare("%s_%d" % [modele, k]).is_empty():
		k += 1
	return "%s_%d" % [modele, k]


## Cabines créées au configurateur (message cabines) et celles de la préparation ; « Cabine 1 » sur un serveur neuf.
func noms_cabines() -> Array[String]:
	var noms: Array[String] = []
	for c: Dictionary in configurateur.etat.get("cabines", []):
		noms.append(str(c["cabine"]))
	for nv: Dictionary in preparation.get("navires", []):
		var nom := str(nv.get("cabine", ""))
		if not nom.is_empty() and not noms.has(nom):
			noms.append(nom)
	if noms.is_empty():
		noms.append(CABINE_DEFAUT)
	noms.sort_custom(func(a: String, b: String) -> bool: return a.naturalnocasecmp_to(b) < 0)   # Cabine 2 avant Cabine 10
	return noms


## Première cabine libre (aucun navire de la préparation ne l'a) ; s'il n'y en a plus, « Cabine k » nommée d'office,
## k le premier entier ≥ 1 dont le nom n'est pas pris.
func cabine_libre() -> String:
	for cabine in noms_cabines():
		var prise := false
		for nv: Dictionary in preparation.get("navires", []):
			prise = prise or nv["cabine"] == cabine
		if not prise:
			return cabine
	var k := 1
	while noms_cabines().has("Cabine %d" % k):
		k += 1
	return "Cabine %d" % k


## Point de pose d'un nouveau navire : le centre de la carte, décalé vers l'Est de L tant qu'il serait à moins de 2 L d'un
## navire de la préparation (vingt essais au plus, puis le centre). L : Lpp d'un navire publié du même modèle, sinon
## 300 m. # ESTIME : simple écart de pose, sans portée nautique (le serveur refuse tout contact au départ).
func _pose_libre(centre: Vector2, modele: String) -> Vector2:
	var longueur := 300.0
	if client != null and client.navires != null:
		for d in client.navires.liste:
			if d.modele == modele and d.Lpp > 0.0:
				longueur = d.Lpp
	for k in 21:
		var point := centre + Vector2(0.0, k * longueur)
		var libre := true
		for nv: Dictionary in preparation.get("navires", []):
			if Vector2(nv["n"], nv["e"]).distance_to(point) < 2.0 * longueur:
				libre = false
				break
		if libre:
			return point
	return centre


## « Placer » armé : le prochain clic gauche sur la carte y pose le navire choisi dans la liste (comme le trafic).
func armer_pose(actif: bool) -> void:
	_pose_armee = actif and preparation_modifiable()
	_bouton_ajouter.text = "Clic sur la carte" if _pose_armee else "Placer"
	_bouton_ajouter.theme_type_variation = &"BoutonActif" if _pose_armee else &""


## Clic de la carte pendant que « Placer » est armé ; vrai s'il est pris.
func _poser_au_clic(event: InputEventMouse) -> bool:
	var bouton := event as InputEventMouseButton
	if not _pose_armee or bouton == null or bouton.button_index != MOUSE_BUTTON_LEFT or not bouton.pressed:
		return false
	ajouter_navire("", carte.plan_depuis_ecran(bouton.position))
	armer_pose(false)
	return true


## Ajoute le navire de la bibliothèque choisi (ou `modele`) au `point` (n, e), au centre de la carte sans point, cap 000,
## stoppé, à la première cabine libre ; rend son nom ("" si rien n'est envoyé).
func ajouter_navire(modele := "", point := Vector2.INF) -> String:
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
	var centre := point if point.is_finite() else _pose_libre(carte.centre_plan(), modele)
	var nom := nom_libre(modele)
	var d_office := cabine_libre() not in noms_cabines()
	var cabine := cabine_libre()
	(preparation["navires"] as Array).append({"nom": nom, "modele": modele, "titre": titre, "cabine": cabine,
			"n": centre.x, "e": centre.y, "cap": 0.0, "vitesse": 0.0, "instruments": instruments_ordonnes(Protocole.INSTRUMENTS)})
	if d_office:
		notifier("« %s » en attente de cabine (%s)" % [nom, cabine])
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


## La carte peut prendre un navire, en préparation comme en exercice : un clic choisit, un glissé déplace (aucun mode armé :
## placement d'un PNJ, traçage, dessin de zone).
func _prise_active() -> bool:
	return ((preparation_modifiable() or deplacement_possible()) and not panneau_pnj.placement
			and not panneau_pnj.editeur.tracer and not panneau_environnement.editeur.dessin_actif)


## Navires pour la prise sur la carte : nom, position, cap, longueur (inconnue : 0, rayon minimal) ; ceux de la préparation,
## en exercice ceux du dernier état publié.
func _navires_prenables() -> Array:
	var liste := []
	if deplacement_possible():
		if dernier_etat == null:                # exercice lancé, aucun état reçu encore : rien à prendre
			return liste
		for etat: Protocole.EtatNavire in dernier_etat.navires:
			var d = client.navires.navire(etat.nom) if client.navires != null else null
			liste.append({"nom": etat.nom, "n": etat.n, "e": etat.e, "cap": etat.cap_vrai, "lpp": d.Lpp if d != null else 0.0})
		return liste
	for nv: Dictionary in preparation.get("navires", []):
		var description = client.navires.navire(str(nv["nom"])) if client != null and client.navires != null else null
		var lpp: float = description.Lpp if description != null else 0.0     # même source que Carte2D (Protocole.Navires)
		liste.append({"nom": nv["nom"], "n": nv["n"], "e": nv["e"], "cap": nv["cap"], "lpp": lpp})
	return liste


## Clic sur un navire de la carte : il devient le navire choisi, et la page qui le règle (Général pour un navire joué,
## Trafic et routes pour le trafic) s'affiche si l'une des deux est ouverte.
func _choisir_depuis_carte(nom: String) -> void:
	choisir_navire(nom)
	if page == PAGE_ENVIRONNEMENT:
		return
	var voulue := PAGE_GENERAL if not str(navire_prepare(nom).get("cabine", "")).is_empty() else PAGE_PNJ
	if page != voulue:
		choisir_page(voulue)


var _depot := {}                       # dernier dépôt par glissé, en attente de la préparation publiée : {nom, avant, apres}


## Préparation publiée après un dépôt par glissé : si le serveur y marque le navire invalide, il revient à sa position
## d'avant le glissé (second envoi) et le motif est notifié. Une salle qui n'a pas encore la position déposée attend.
func _verifier_depot(publiee: Protocole.Salle) -> void:
	if _depot.is_empty():
		return
	var nv := publiee.preparation.navire(str(_depot["nom"]))
	if nv == null:
		_depot = {}
		return
	if Vector2(nv.n, nv.e).distance_to(_depot["apres"]) > 1.0:
		return
	var depot := _depot
	_depot = {}
	if nv.motif.is_empty() or not preparation_modifiable():
		return
	var copie := navire_prepare(nv.nom)
	if copie.is_empty():
		return
	copie["n"] = (depot["avant"] as Vector2).x
	copie["e"] = (depot["avant"] as Vector2).y
	notifier("Déplacement annulé : " + nv.motif)
	envoyer_preparation()


## Glissé relâché sur la carte : la position du navire part au serveur, une fois (cap et vitesse inchangés).
func _deposer_navire(nom: String, plan: Vector2) -> void:
	if deplacement_possible():                 # exercice : le navire glissé garde son cap et sa vitesse (dernier état publié), pas le panneau
		if dernier_etat == null:                # aucun état reçu encore : rien à déposer
			return
		choisir_navire(nom)
		var etat := dernier_etat.navire(nom)
		if etat != null:
			# vitesse en avant bornée à [0, max] comme l'exige le serveur (salle.py) ; la dérive v n'est pas transmise
			client.deplacer(nom, plan.x, plan.y, etat.cap_vrai, clampf(etat.u, 0.0, Protocole.VITESSE_DEPLACEMENT_MAX))
			print("INSTRUCTEUR navire %s glissé en n=%.1f e=%.1f (cap et vitesse gardés)" % [nom, plan.x, plan.y])
		return
	var nv := navire_prepare(nom)
	if nv.is_empty() or not preparation_modifiable():
		return
	_depot = {"nom": nom, "avant": Vector2(nv["n"], nv["e"]), "apres": plan}
	nv["n"] = plan.x
	nv["e"] = plan.y
	print("INSTRUCTEUR navire %s placé en n=%.1f e=%.1f" % [nom, plan.x, plan.y])
	envoyer_preparation()


func choisir_navire(nom: String) -> void:
	navire_choisi = nom
	if panneau_environnement != null:
		panneau_environnement.choisir_navire(nom)
	_initialiser_deplacement()
	_rafraichir()


## 0.18.0 : vrai si le navire `nom` est publié par le serveur (description des navires ou dernier état), PNJ ajouté
## en direct compris.
func navire_publie(nom: String) -> bool:
	if nom.is_empty():
		return false
	if client != null and client.navires != null and client.navires.navire(nom) != null:
		return true
	return dernier_etat != null and dernier_etat.navire(nom) != null


# --- Déplacement pendant l'exercice ---------------------------------------------------------------------

## Vrai si un navire peut être déplacé : session établie, exercice en cours, en pause ou non (§ 10.2).
func deplacement_possible() -> bool:
	return client != null and client.session_etablie() and salle != null and salle.en_cours()


## Exercice en cours : déplace le navire choisi au point (n, e) (m, plan de calcul), au cap et à la vitesse du panneau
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


## 0.16.0 : instruments en service du navire choisi, depuis ses cases (préparation seulement).
func _changer_instruments() -> void:
	if _maj_en_cours or not preparation_modifiable():
		return
	var nv := navire_prepare(navire_choisi)
	if nv.is_empty():
		return
	var en_service := []
	for instrument: String in Protocole.INSTRUMENTS:
		if (_cases_instruments[instrument] as CheckBox).button_pressed:
			en_service.append(instrument)
	nv["instruments"] = en_service
	print("INSTRUCTEUR instruments de %s : %s" % [navire_choisi, ", ".join(PackedStringArray(en_service))])
	envoyer_preparation()
	_rafraichir()


## Cap, vitesse et cabine du navire joué choisi, depuis les contrôles (un navire de trafic se règle dans sa page).
func _changer_navire() -> void:
	if _maj_en_cours or not preparation_modifiable():
		return
	var nv := navire_prepare(navire_choisi)
	if nv.is_empty() or str(nv["cabine"]).is_empty():
		return
	nv["cap"] = deg_to_rad(_cap.value)
	nv["vitesse"] = _vitesse.value * Unites.METRES_PAR_SECONDE_PAR_NOEUD
	var cabine := _cabine.get_item_text(_cabine.selected) if _cabine.selected > 0 else ""
	# Une cabine ne conduit qu'un navire : celui qui l'avait prend l'ancienne cabine du navire choisi (échange).
	if not cabine.is_empty():
		for autre: Dictionary in preparation["navires"]:
			if autre["nom"] != navire_choisi and autre["cabine"] == cabine:
				autre["cabine"] = nv["cabine"]
		nv.erase("route")                      # 0.18.0 : un navire de cabine n'a pas de route (PNJ seulement)
		nv.erase("statut")                     # 0.26.0 : ni de statut de trafic
	elif not str(nv["cabine"]).is_empty():
		notifier("« %s » passe au trafic (page « Trafic et routes »)" % navire_choisi)
	nv["cabine"] = cabine
	envoyer_preparation()


## 0.26.0 : statut au départ d'un navire de trafic de la préparation ("" : par défaut), page « Trafic et routes ».
func _changer_statut(nom: String, statut: String) -> void:
	var nv := navire_prepare(nom)
	if nv.is_empty() or not preparation_modifiable() or not str(nv["cabine"]).is_empty():
		return
	nv["statut"] = statut
	print("INSTRUCTEUR statut de %s au départ : %s" % [nom, RoutePnj.texte_statut(statut)])
	envoyer_preparation()


## ETDEL, 14/11/2026 : cap vrai initial (rad) d'un navire de trafic de la préparation, page « Trafic et routes ».
func _changer_cap(nom: String, cap: float) -> void:
	var nv := navire_prepare(nom)
	if nv.is_empty() or not preparation_modifiable() or not str(nv["cabine"]).is_empty():
		return
	nv["cap"] = cap
	print("INSTRUCTEUR cap initial de %s : %03d°" % [nom, roundi(rad_to_deg(cap)) % 360])
	envoyer_preparation()


## Vitesse (m/s) d'un navire de trafic sans route, page « Trafic et routes » : vitesse de départ en préparation ; en
## exercice, message deplacer sur place (position et cap publiés, la vitesse change).
func _changer_vitesse(nom: String, vitesse: float) -> void:
	if deplacement_possible():
		var etat := dernier_etat.navire(nom) if dernier_etat != null else null
		if etat != null:
			client.deplacer(nom, etat.n, etat.e, etat.cap_vrai, vitesse)
			print("INSTRUCTEUR vitesse de %s : %s nd (sur place)" % [nom, Unites.nombre(vitesse / Unites.METRES_PAR_SECONDE_PAR_NOEUD, 1)])
		return
	var nv := navire_prepare(nom)
	if nv.is_empty() or not preparation_modifiable() or not str(nv["cabine"]).is_empty():
		return
	nv["vitesse"] = vitesse
	print("INSTRUCTEUR vitesse de %s au départ : %s nd" % [nom, Unites.nombre(vitesse / Unites.METRES_PAR_SECONDE_PAR_NOEUD, 1)])
	envoyer_preparation()


## Champ de saisie du nom d'un navire dans l'exercice (ETDEL, 16/12/2026), vingt caractères comme le message AIS 5.
static func champ_nom_ais() -> LineEdit:
	var champ := LineEdit.new()
	champ.name = "NomAis"
	champ.max_length = 20
	champ.placeholder_text = "Nom AIS : celui du modèle"
	champ.tooltip_text = "Nom du navire dans cet exercice, émis à l'AIS ; vide : celui du modèle (préparation)"
	champ.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	champ.set_meta(&"nom_ais", true)
	return champ


## Nom propre à l'exercice du navire `nom` de la préparation ("" : celui du modèle).
func _changer_nom_ais(nom: String, texte: String) -> void:
	var nv := navire_prepare(nom)
	if nv.is_empty() or not preparation_modifiable() or texte.strip_edges() == str(nv.get("nom_ais", "")):
		return
	nv["nom_ais"] = texte.strip_edges()
	print("INSTRUCTEUR nom AIS de %s : %s" % [nom, nv["nom_ais"]])
	envoyer_preparation()


## Navires qui émettent le même nom à l'AIS : « FERRY 215 M : a, b » par nom ; admis, mais signalés.
static func doublons_ais(navires: Protocole.Navires) -> PackedStringArray:
	var par_nom := {}
	for d in navires.liste if navires != null else []:
		if not d.nom_ais.is_empty():
			par_nom[d.nom_ais] = par_nom.get(d.nom_ais, []) + [d.nom]
	var lignes := PackedStringArray()
	for nom: String in par_nom:
		if (par_nom[nom] as Array).size() > 1:
			lignes.append("%s : %s" % [nom, ", ".join(PackedStringArray(par_nom[nom]))])
	return lignes


func _afficher_doublons_ais(navires: Protocole.Navires) -> void:
	var lignes := doublons_ais(navires)
	_alerte_ais.visible = not lignes.is_empty()
	_alerte_ais.text = "Même nom à l'AIS — " + " ; ".join(lignes)


func _changer_zone() -> void:
	if _maj_en_cours or not preparation_modifiable() or _zones.selected < 0:
		return
	preparation["zone"] = str(salle.zones[_zones.selected]["nom"])
	envoyer_preparation()


func _charger_scenario() -> void:
	if preparation_modifiable() and _scenarios.selected >= 0:
		charger_scenario(str(salle.scenarios[_scenarios.selected]["nom"]))


## Le scénario `nom` devient la préparation (« Charger », fenêtre « Exercices »).
func charger_scenario(nom: String) -> bool:
	if not preparation_modifiable():
		notifier("Exercice en cours : l'arrêter avant d'ouvrir un scénario")
		return false
	client.commander_scenario(Protocole.ACTION_CHARGER, nom)
	print("INSTRUCTEUR scénario %s chargé" % nom)
	return true


func _enregistrer_scenario() -> void:
	var nom := _nom_scenario.text.strip_edges()
	if nom.is_empty() or salle == null:
		notifier("Nom du scénario à enregistrer : lettres minuscules, chiffres et _")
		return
	# ETDEL, 14/11/2026 : titre vide, le serveur prend le nom d'enregistrement (la liste montre le nom seul).
	client.commander_scenario(Protocole.ACTION_ENREGISTRER, nom, "", _remplacer.button_pressed)
	print("INSTRUCTEUR préparation enregistrée comme scénario %s" % nom)


## Un « supprimer » par scénario nommé, livré ou enregistré (ETDEL, 17/12/2026) ; « supprimé » est écrit à l'accusé
## (`_sur_accuse`), le refus du serveur sinon (`_sur_erreur`).
func supprimer_scenarios(noms: Array) -> void:
	for nom in noms:
		var id := client.commander_scenario(Protocole.ACTION_SUPPRIMER, str(nom))
		if id >= 0:
			_suppressions[id] = str(nom)
			print("INSTRUCTEUR suppression du scénario %s demandée (id %d)" % [nom, id])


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

func _commander(action: String) -> int:
	var id := client.commander_exercice(action)
	if id >= 0:
		print("INSTRUCTEUR exercice : %s" % action)
	return id


## « Lancer l'exercice » : l'exercice s'ouvre en pause, temps figé, pas encore déclenché (0.16.0) ; rend l'id, ou −1.
## La construction des navires dure quelques secondes : d'ici la réponse, préparation et bouton sont inactifs.
func lancer() -> int:
	if _id_lancer >= 0:
		return -1
	_id_lancer = _commander(Protocole.ACTION_LANCER)
	if not avertissements_cabines.is_empty():      # 17/12/2026 : écran absent ou à relancer, signalé sans bloquer
		notifier("Lancé avec : " + " ; ".join(PackedStringArray(avertissements_cabines.map(
				func(a: Dictionary) -> String: return str(a["texte"])))))
	armer_pose(false)
	_rafraichir()
	return _id_lancer


## 0.16.0 : « Déclencher » : le temps de l'exercice lancé part ; rend l'id, ou −1 (exercice non lancé ou déjà
## déclenché : rien n'est envoyé).
func declencher() -> int:
	if etat_affiche() != LANCE:
		return -1
	return _commander(Protocole.ACTION_DECLENCHER)


## 0.16.0 : état de l'exercice affiché, d'après la salle et le dernier état publiés : HORS_LIGNE, PREPARATION, LANCE
## (lancé en pause, temps pas encore déclenché : salle.declenche faux), EN_COURS ou EN_PAUSE (temps déclenché).
func etat_affiche() -> String:
	if client == null or not client.session_etablie() or salle == null:
		return HORS_LIGNE
	if not salle.en_cours():
		return PREPARATION
	if not salle.declenche:
		return LANCE
	return EN_PAUSE if dernier_etat != null and dernier_etat.pause else EN_COURS


func _basculer_pause() -> void:
	var en_pause := dernier_etat != null and dernier_etat.pause
	client.regler_simulation(not en_pause)


func _choisir_acceleration(indice: int) -> void:
	if _maj_en_cours:
		return
	client.regler_simulation(null, ACCELERATIONS[indice])


## Vrai si l'heure de l'exercice peut être réglée : session établie, salle reçue (préparation, pause ou en direct).
func heure_reglable() -> bool:
	return preparation_modifiable() or (client != null and client.session_etablie() and salle != null and salle.en_cours())


## Secondes Unix de l'heure de l'exercice : début de la préparation + temps écoulé du dernier état + changement d'heure en
## cours ; NAN sans salle ou si le début est illisible.
func heure_exercice_unix() -> float:
	if salle == null:
		return NAN
	if not salle.en_cours():
		return CielCalcul.secondes_unix(str(preparation.get("debut", salle.preparation.debut)))
	var debut := CielCalcul.secondes_unix(salle.preparation.debut)
	return debut + (dernier_etat.heure + dernier_etat.eclairage_decalage if dernier_etat != null else 0.0)


## « 2026-06-21T21:00:00Z » (secondes Unix, UTC, à la seconde) ; "" si NAN.
static func texte_iso(secondes: float) -> String:
	if not is_finite(secondes):
		return ""
	var d := Time.get_datetime_dict_from_unix_time(floori(secondes))
	return "%04d-%02d-%02dT%02d:%02d:%02dZ" % [d["year"], d["month"], d["day"], d["hour"], d["minute"], d["second"]]


## « 21/06/2026 21:00:00 » (secondes Unix, UTC) ; « — » si NAN.
static func texte_date_heure(secondes: float) -> String:
	if not is_finite(secondes):
		return "—"
	var d := Time.get_datetime_dict_from_unix_time(floori(secondes))
	return "%02d/%02d/%04d %02d:%02d:%02d" % [d["day"], d["month"], d["year"], d["hour"], d["minute"], d["second"]]


## Date et heure saisies (« 2026-06-21 10:00 », secondes facultatives, ou ISO 8601 ; UTC sans fuseau) ; NAN si illisible.
static func lire_instant(texte: String) -> float:
	var t := texte.strip_edges().replace(" ", "T")
	if t.length() == 16:
		t += ":00"
	return CielCalcul.secondes_unix(t if t.ends_with("Z") or (t.length() > 19) else t + "Z")


## « 2026-06-21 10:00:00 » (secondes Unix, UTC) ; "" si NAN.
static func texte_instant(secondes: float) -> String:
	return texte_iso(secondes).replace("T", " ").trim_suffix("Z")


## Règle l'heure de l'exercice à `secondes` (Unix, UTC) : début de la préparation, ou changement à chaud ; rend l'id du
## message, ou −1.
func regler_heure(secondes: float) -> int:
	if not heure_reglable() or not is_finite(secondes):
		return -1
	var texte := texte_iso(secondes)
	_saisie_heure.text = texte_instant(secondes)
	print("INSTRUCTEUR heure de l'exercice : %s" % texte)
	if preparation_modifiable():
		preparation["debut"] = texte
		return envoyer_preparation()
	var id := client.regler_eclairage(texte)
	if id < 0:
		return -1
	_id_heure = id
	_heure_en_attente = true
	_heure_accusee = false
	return id


## Boutons ±1 h, ±10 min : heure visée (réglage en route), sinon heure de l'exercice, décalée de `secondes`.
func decaler_heure(secondes: float) -> int:
	return regler_heure((lire_instant(_saisie_heure.text) if _heure_en_attente else heure_exercice_unix()) + secondes)


## « Appliquer » (ou Entrée) : date et heure saisies.
func appliquer_saisie_heure() -> int:
	var heure := lire_instant(_saisie_heure.text)
	if not is_finite(heure):
		notifier("Heure de l'exercice : date et heure UTC attendues (2026-06-21 21:00)")
		return -1
	_saisie_heure.release_focus()
	return regler_heure(heure)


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
		if not _zone_listee():    # 0.24.0 : rien de choisi : toute zone de la liste peut être prise
			_zones.select(-1)
		_remplir(_scenarios, salle.scenarios, "nom", "titre", str(preparation.get("nom", "")))
		if _explorateur.visible:
			_explorateur.actualiser(salle.scenarios)
		elif arguments.onglet == "exercices" and not _exercices_montres:
			_exercices_montres = true
			_explorateur.montrer(salle.scenarios)
		_remplir(_modeles, salle.modeles, "modele", "titre", _modeles.get_item_text(_modeles.selected)
				if _modeles.selected >= 0 else "")
	# Navires joués de la préparation (ETDEL, 14/11/2026 : le trafic n'est que dans « Trafic et routes »).
	_liste_navires.clear()
	for nv: Dictionary in navires_joues():
		var hors_service := instruments_hors_service(nv.get("instruments", Protocole.INSTRUMENTS))
		_liste_navires.add_item("%s — %s  [%s]  ·  %03d°  %s nd%s" % [nv["nom"], nv["titre"], nv["cabine"],
				roundi(rad_to_deg(float(nv["cap"]))) % 360,
				Unites.nombre(float(nv["vitesse"]) / Unites.METRES_PAR_SECONDE_PAR_NOEUD, 1),
				"  ·  sans " + ", ".join(hors_service) if not hors_service.is_empty() else ""])
		_liste_navires.set_item_tooltip(_liste_navires.item_count - 1, _liste_navires.get_item_text(
				_liste_navires.item_count - 1))
		# 0.31.0 : navire invalide, gardé sans être construit : en rouge, motif en infobulle.
		var motif := _motif_navire(str(nv["nom"]))
		if not motif.is_empty():
			_liste_navires.set_item_custom_fg_color(_liste_navires.item_count - 1, Habillage.ALERTE)
			_liste_navires.set_item_tooltip(_liste_navires.item_count - 1, "Invalide, non chargé : " + motif)
		if nv["nom"] == navire_choisi:
			_liste_navires.select(_liste_navires.item_count - 1)
	var choisi := navire_prepare(navire_choisi)
	# Les réglages de « Général » ne valent que pour un navire joué ; un navire de trafic y est montré grisé et se
	# règle dans « Trafic et routes ».
	var joue := not str(choisi.get("cabine", "")).is_empty()
	if not choisi.is_empty():
		_cap.value = fposmod(roundf(rad_to_deg(float(choisi["cap"]))), 360.0)
		_vitesse.value = float(choisi["vitesse"]) / Unites.METRES_PAR_SECONDE_PAR_NOEUD
		_remplir_cabines(str(choisi["cabine"]))
		if not _nom_ais.has_focus():
			_nom_ais.text = str(choisi.get("nom_ais", "")) if joue else ""
	var en_service: Variant = choisi.get("instruments", Protocole.INSTRUMENTS)
	for instrument: String in Protocole.INSTRUMENTS:
		(_cases_instruments[instrument] as CheckBox).set_pressed_no_signal(instrument in en_service)
	carte.navire_choisi = navire_choisi
	panneau_pnj.choisir(navire_choisi)            # 0.18.0 : le PNJ choisi suit le navire choisi
	if panneau_environnement.navire != navire_choisi:
		panneau_environnement.choisir_navire(navire_choisi)   # 0.22.0 : grandeurs locales du navire choisi
	for controle: Control in [_zones, _scenarios, _bouton_charger, _modeles, _bouton_ajouter]:
		_activer(controle, modifiable)
	for controle: Control in [_cap, _vitesse, _nom_ais, _cabine, _bouton_retirer]:
		_activer(controle, modifiable and joue)
	for case: CheckBox in _cases_instruments.values():
		_activer(case, modifiable and joue)
	_activer(_bouton_enregistrer, salle != null and client.session_etablie())
	_activer(_bouton_arreter_serveur, client.session_etablie())
	_rafraichir_cabines()
	_maj_en_cours = false
	_rafraichir_boutons()
	_rafraichir_figes()
	_rafraichir_heures()


## 0.16.0 : libellés courts des instruments retirés du service (ordre de Protocole.INSTRUMENTS).
static func instruments_hors_service(en_service: Variant) -> PackedStringArray:
	var retires := PackedStringArray()
	for instrument: String in Protocole.INSTRUMENTS:
		if not instrument in en_service:
			retires.append(LIBELLES_INSTRUMENTS[instrument])
	return retires


## 0.16.0 : heures de l'exercice et d'éclairage, réglages de l'heure d'éclairage (actifs à tout moment en session).
## Liste des cabines du navire choisi (« Aucune » d'abord), `cabine` choisie.
func _remplir_cabines(cabine: String) -> void:
	_cabine.clear()
	_cabine.add_item("Aucune (non joué)")
	for nom in noms_cabines():
		_cabine.add_item(nom)
		if nom == cabine:
			_cabine.select(_cabine.item_count - 1)
	if cabine.is_empty():
		_cabine.select(0)


func _rafraichir_heures() -> void:
	if _heure_exercice == null:
		return
	var exercice := heure_exercice_unix()
	_heure_exercice.text = texte_date_heure(exercice)
	if not _saisie_heure.has_focus() and not _heure_en_attente:
		_saisie_heure.text = texte_instant(exercice)
	var reglable := heure_reglable() and is_finite(exercice)
	for controle: Control in [_saisie_heure, _bouton_heure]:
		_activer(controle, reglable)
	for bouton in _boutons_pas_heure:
		_activer(bouton, reglable)


## 0.16.0 : fenêtres de cabine connectées (salle.fenetres) groupées par cabine puis par PC : tableau de {"cabine",
## "navire", "postes"} ; "postes" : tableau de {"poste", "adresse", "fenetres"} (fenêtres de ce PC, par numéro). Cabines
## dans l'ordre de salle.cabines (celles sans fenêtre comprises), puis les autres cabines des fenêtres dans leur ordre
## d'arrivée, puis les fenêtres sans cabine (cabine "" : navire non attribué ou pas encore choisi).
static func fenetres_par_cabine(s: Protocole.Salle) -> Array[Dictionary]:
	var groupes: Array[Dictionary] = []
	if s == null:
		return groupes
	var index := {}
	for c in s.cabines:
		if not index.has(c.cabine):
			index[c.cabine] = groupes.size()
			groupes.append({"cabine": c.cabine, "navire": c.navire, "postes": []})
	for passe in 2:                             # cabines nommées d'abord, fenêtres sans cabine ensuite
		for rang in s.fenetres.size():
			var f: Dictionary = s.fenetres[rang]
			var cabine := str(f.get("cabine", ""))
			if cabine.is_empty() != (passe == 1):
				continue
			if not index.has(cabine):
				index[cabine] = groupes.size()
				groupes.append({"cabine": cabine, "navire": str(f.get("navire", "")), "postes": []})
			var postes: Array = groupes[index[cabine]]["postes"]
			var poste := str(f.get("poste", ""))
			var adresse := str(f.get("adresse", ""))
			var cle := poste if not poste.is_empty() else "@" + adresse
			var groupe_pc: Dictionary = {}
			for p: Dictionary in postes:
				if p["cle"] == cle:
					groupe_pc = p
			if groupe_pc.is_empty():
				groupe_pc = {"cle": cle, "poste": poste, "adresse": adresse, "fenetres": []}
				postes.append(groupe_pc)
			var fenetre := f.duplicate()
			fenetre["rang"] = rang
			(groupe_pc["fenetres"] as Array).append(fenetre)
	for groupe in groupes:
		for p: Dictionary in groupe["postes"]:
			(p["fenetres"] as Array).sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
				var na := int(a.get("numero", 1))
				var nb := int(b.get("numero", 1))
				return na < nb or (na == nb and int(a["rang"]) < int(b["rang"])))
	return groupes


## Rôles d'une fenêtre en clair (« conning,sondeur » → « Conning, Sondeur »).
static func texte_roles(fenetre: String) -> String:
	var roles := PackedStringArray()
	for role in fenetre.split(Protocole.SEPARATEUR_FENETRES, false):
		var nom := role.strip_edges()
		roles.append(str(LIBELLES_FENETRES.get(nom, Configurateur.Modele.LIBELLES_ONGLETS.get(nom, nom))))
	return ", ".join(roles) if not roles.is_empty() else "—"


## Nom d'un PC de la liste des fenêtres : « PC passerelle-1 · 192.168.1.21 », « PC 192.168.1.21 », « PC inconnu ».
static func texte_poste(poste: String, adresse: String) -> String:
	if poste.is_empty():
		return "PC " + adresse if not adresse.is_empty() else "PC inconnu"
	return "PC %s · %s" % [poste, adresse] if not adresse.is_empty() else "PC " + poste


## Liste des fenêtres connectées, par cabine puis par PC (reconstruite seulement quand elle change).
func _rafraichir_cabines() -> void:
	var groupes := fenetres_par_cabine(salle)
	var signature := var_to_str(groupes)
	if _cabines.get_meta("signature", "-") == signature:
		return
	_cabines.set_meta("signature", signature)
	for enfant in _cabines.get_children():
		_cabines.remove_child(enfant)
		enfant.queue_free()
	if groupes.is_empty():
		var vide := _etiquette("Aucune cabine ni fenêtre connectée.")
		vide.theme_type_variation = &"Legende"
		_cabines.add_child(vide)
		return
	for groupe in groupes:
		var cabine := str(groupe["cabine"])
		var navire := str(groupe["navire"])
		var nombre := 0
		for p: Dictionary in groupe["postes"]:
			nombre += (p["fenetres"] as Array).size()
		var entete := _etiquette("%s%s" % [cabine if not cabine.is_empty() else "Sans cabine",
				(" — " + navire) if not navire.is_empty() else ""])
		entete.add_theme_color_override("font_color", Habillage.TEXTE_FORT)
		_cabines.add_child(entete)
		if nombre == 0:
			var aucune := _etiquette("    aucune fenêtre connectée")
			aucune.theme_type_variation = &"Legende"
			_cabines.add_child(aucune)
			continue
		for p: Dictionary in groupe["postes"]:
			var pc := _etiquette("    " + texte_poste(str(p["poste"]), str(p["adresse"])))
			pc.add_theme_color_override("font_color", Habillage.ACCENT)
			_cabines.add_child(pc)
			for f: Dictionary in p["fenetres"]:
				# Repère de la fenêtre aux commandes : pastille verte à gauche, ligne en vert, groupes d'organes tenus.
				var commande := bool(f.get("commande", false))
				var organes := ", ".join(PackedStringArray(f.get("groupes", []))).replace("_", " ")
				var tenue := ""
				if commande:
					tenue = " — aux commandes" + ("" if organes.is_empty() else " : " + organes)
				var ligne := HBoxContainer.new()
				ligne.add_theme_constant_override("separation", 4)
				var repere := _etiquette("●" if commande else "")
				repere.custom_minimum_size = Vector2(44.0, 0.0)
				repere.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
				ligne.add_child(repere)
				var texte := _etiquette("%d · %s%s" % [int(f.get("numero", 1)), texte_roles(str(f.get("fenetre", ""))),
						tenue])
				texte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				texte.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				texte.tooltip_text = "Fenêtre %s" % str(f.get("id", ""))
				ligne.add_child(texte)
				if commande:
					repere.name = "AuxCommandes"
					for etiquette: Label in [repere, texte]:
						etiquette.add_theme_color_override("font_color", Habillage.SUCCES)
				_cabines.add_child(ligne)


func _rafraichir_boutons() -> void:
	var etablie := client != null and client.session_etablie() and salle != null
	var en_cours := etablie and salle.en_cours()
	# 0.16.0 : un seul bouton d'exercice visible, celui de l'action possible dans l'état publié.
	var affiche := etat_affiche()
	_bouton_lancer.visible = affiche == HORS_LIGNE or affiche == PREPARATION
	_bouton_lancer.disabled = affiche != PREPARATION or _id_lancer >= 0 or (preparation.get("navires", []) as Array).is_empty()
	_bouton_lancer.text = "Lancement…" if _id_lancer >= 0 else "Lancer l'exercice"
	_bouton_declencher.visible = affiche == LANCE
	_bouton_pause.visible = affiche == EN_COURS or affiche == EN_PAUSE
	_bouton_arreter.disabled = not en_cours
	_bouton_pause.disabled = not _bouton_pause.visible
	_bouton_pause.text = "Reprendre" if affiche == EN_PAUSE else "Pause"
	_bouton_pause.theme_type_variation = &"BoutonPause" if affiche == EN_PAUSE else &""
	_accelerations.disabled = not en_cours
	_placer_section_cabines(en_cours)
	if dernier_etat != null:
		var indice := ACCELERATIONS.find(dernier_etat.acceleration)
		if indice >= 0 and _accelerations.selected != indice:
			_maj_en_cours = true
			_accelerations.select(indice)
			_maj_en_cours = false
	var texte := "Hors ligne"
	if etablie:
		texte = {PREPARATION: "EN PRÉPARATION", LANCE: "LANCÉ, EN ATTENTE", EN_COURS: "EN COURS",
				EN_PAUSE: "EN PAUSE"}.get(affiche, "")
		texte += " — " + str(preparation.get("titre", ""))
	_etat_exercice.text = texte
	_etat_exercice.tooltip_text = texte
	var deplacement := deplacement_possible()
	if deplacement and not _deplacement_affiche:
		_initialiser_deplacement()              # l'exercice commence : cap du navire choisi, vitesse 0
	_deplacement_affiche = deplacement
	for controle: Control in [_cap_deplacement, _vitesse_deplacement, _bouton_sur_place]:
		_activer(controle, deplacement)
	if preparation_modifiable():
		_aide_placement.text = "Clic sur un navire de la carte : le choisit ; bouton enfoncé et glissé : le déplace."
	elif deplacement and affiche == LANCE:
		_aide_placement.text = ("Exercice lancé, temps figé : clic sur un navire de la carte : le choisit, glissé : le déplace " +
				"(cap et vitesse gardés) ; Déclencher pour faire partir le temps.")
	elif deplacement:
		_aide_placement.text = ("Exercice en cours : clic sur un navire de la carte : le choisit, glissé : le déplace " +
				"(cap et vitesse gardés) ; Arrêter pour changer la préparation.")
	else:
		_aide_placement.text = "La préparation n'est pas modifiable."
	_aide_deplacement.text = ("Glissé d'un navire sur la carte : il y est déplacé, cap et vitesse gardés ; « Appliquer sur place » " +
			"règle son cap et sa vitesse ci-dessous ; les ordres de sa cabine ne changent pas ; un navire figé est libéré (ordres remis à zéro)."
			if deplacement else "Exercice en cours seulement, n'importe quel navire, figé compris.")


## 0.16.0 : section des cabines et fenêtres juste au-dessus des navires pendant l'exercice, en dernier sinon.
func _placer_section_cabines(en_cours: bool) -> void:
	var rang := _titre_navires.get_index() if en_cours else _colonne_panneau.get_child_count() - 1
	if en_cours and _section_cabines.get_index() < rang:
		rang -= 1
	if _section_cabines.get_index() != rang:
		_colonne_panneau.move_child(_section_cabines, rang)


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
	var alerte := _alerte_bibliotheque()
	_message_refus.visible = refuse or not alerte.is_empty()
	if refuse:
		_message_refus.text = "Poste instructeur %s." % client.dernier_echec
		if client.dernier_echec.contains("déjà connecté"):
			_message_refus.text += ("
Un seul poste instructeur à la fois : fermer l'autre poste ; celui-ci se " +
					"connectera dès qu'il sera libre.")
	elif not alerte.is_empty():
		_message_refus.text = alerte


## 0.24.0 : le poste dit quoi faire tant qu'il manque une zone ou un navire ; "" si rien ne manque.
func _alerte_bibliotheque() -> String:
	if salle == null:
		return ""
	if salle.zones.is_empty() or salle.modeles.is_empty():
		return ("Aucune zone ou aucun navire installé : poser un dossier dans « monde » ou « navires », " +
				"à côté de Pytheas.exe (NOTICE_ZONES_NAVIRES.md). Il apparaîtra ici en quelques secondes.")
	var zone := str(preparation.get("zone", ""))
	if _zone_listee() or zone.ends_with(".toml"):
		return ""
	if zone.is_empty():
		return "Aucune zone choisie : en prendre une dans la liste."
	return "Zone « %s » absente : préparation gardée. Remettre son dossier, ou choisir une autre zone." % zone


func _zone_listee() -> bool:
	var zone := str(preparation.get("zone", ""))
	return salle != null and salle.zones.any(func(element: Dictionary) -> bool: return str(element["nom"]) == zone)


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
	var navires := navires_joues()
	return str(navires[indice]["nom"]) if indice >= 0 and indice < navires.size() else ""


func notifier(texte: String) -> void:
	if onglet == ONGLET_CABINES:                # la carte, qui porte la notification, est cachée sous cet onglet
		configurateur.montrer_message(texte)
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
	print("INSTRUCTEUR bilan connecte=%s etats=%d zone=%s navires=%s dernier_pas=%d erreurs=%d salle=%s" % [
			str(client.session_etablie()), client.etats_recus, str(client.zone != null), str(client.navires != null),
			client.dernier_pas, client.erreurs, str(salle != null)])
	client.deconnecter()
	get_tree().quit(0)
