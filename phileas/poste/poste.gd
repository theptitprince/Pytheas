# ETDEL © 2026 — scène principale de Phileas : poste 2D tout-en-un (jalon J1b, prédiction de manœuvre en 0.4.0)
#
# Disposition : bandeau en haut (connexion, scénario, réception des états, retard, boutons de la simulation : pause et
# accélérations, placés là par les commandes en 0.6.0, heure de simulation, touches, aide), carte à gauche
# (l'essentiel de l'écran), panneaux repliables de manœuvre (onglet, touche M ; partie « Prédiction » seulement
# quand la session en annonce une) et d'environnement (onglet, touche E : vent et courant uniformes réglés sur le serveur),
# panneau à droite : conning puis commandes. Indicateur du vent et du courant en vigueur dans le coin haut droit
# de la carte ; carte étroite (0.6.0, panneaux M et E ouverts dans une petite fenêtre) : indicateur descendu sous la
# flèche du Nord (centré si la carte est moins large que lui), mentions de source sur toute la largeur au-dessus de
# l'échelle. Le poste ne calcule rien (§ 3) : il affiche les états et les prédictions de manœuvre publiés par
# le serveur et lui transmet les ordres et les réglages d'environnement.
# Silhouettes prédites sur la carte : la dernière prédiction de la session, si l'utilisateur ne l'a pas
# coupée (touche V) et si elle n'est pas périmée (ClientPytheas.prediction_courante).
# Sans serveur, il le dit en clair et réessaie toutes les 2 s ; rien ne gèle.
# Clavier : tout le poste, aucun contrôle ne prend le focus ; table des touches reconfigurable
# (entrees/touches.gd, fenêtre de réglage entrees/fenetre_touches.gd ouverte par F2 ou le bouton « Touches ») :
# lettres et chiffres à leur position sur le clavier, affichés selon sa disposition (AZERTY, QWERTY) ; l'aide F1
# (lignes AIDE) donne les touches en vigueur, comme les rappels des panneaux. Échap ferme l'aide.
# Navire à plusieurs lignes d'arbres ou à propulseur (0.5.0) : leviers par ligne et propulseur au panneau de
# commandes, au conning et au pupitre vu du haut (incrustation sur la carte, masquée par défaut, Tab) ; un navire
# sans hélice nommée ni propulseur garde le poste de la 0.4.0. Pas variable, barres séparées, plusieurs propulseurs
# (0.6.0) : leviers de pas et drapeaux, un safran par cadran, une rangée par propulseur ; actions de la table sans
# touche par défaut pour chaque safran, chaque drapeau et chaque propulseur seul (G H B : tous les propulseurs
# d'étrave) ; un navire à pas fixe sans safran nommé et à un propulseur garde le poste de la 0.5.0.
# Canevas non étiré (0.6.0) : textes et panneaux gardent leur taille quand la fenêtre change, la carte prend la place
# gagnée ; échelle du texte réglable (Ctrl + + et Ctrl + − par défaut, Ctrl + 0 : celle de l'écran), gardée dans
# user://affichage.cfg (socle/echelle_texte.gd), annoncée par une notification.
# Arguments : poste/arguments.gd (--environnement-essai : vent et courant d'essai envoyés à l'ouverture de
# session, accusé écrit sur la sortie standard). Avec --quitter-apres S, le poste quitte après S s d'horloge en
# écrivant sur la sortie standard la ligne de bilan (contrat J1b § 3.6, complétée en 0.4.0) :
#   PHILEAS bilan connecte=<true|false> etats=<n> zone=<true|false> navires=<true|false> dernier_pas=<n> erreurs=<n>
# suivi, sur la même ligne, de « predictions=<n> » (0.4.0).
# --ordres-essai : barre et régime d'une position médiane (« ordres d'essai accusés … barre=… regime=… ») ; pour un
# navire à plusieurs lignes d'arbres (0.5.0), régime de chaque ligne (positions voisines) et propulseurs à 30 %
# vers tribord, accusés de même (« barre=… regime_babord=… regime_tribord=… propulseur_etrave=… », clés triées) ;
# à pas variable (0.6.0), pas de chaque ligne (pas_babord=… pas_tribord=…), barre commune que le serveur développe
# pour des safrans nommés (l'accusé porte alors barre_babord=… barre_tribord=…).
# connecte, zone, navires : session en cours au moment du bilan ; etats : états acceptés depuis le
# démarrage ; dernier_pas : −1 sans état ; erreurs : messages illisibles, erreurs et refus du serveur ;
# predictions : prédictions acceptées depuis le démarrage (numéros nouveaux, renvois non comptés).
# Le journal du poste (sortie standard) préfixe chaque ligne par « PHILEAS ».
class_name Poste
extends Control

# Préchargés : le poste démarre même sans le cache des classes globales (dossier .godot absent).
const Protocole := preload("res://reseau/protocole.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")
const ArgumentsPoste := preload("res://poste/arguments.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const Habillage := preload("res://poste/habillage.gd")
const Unites := preload("res://socle/unites.gd")
const Carte2D := preload("res://poste/carte_2d.gd")
const Conning := preload("res://poste/conning.gd")
const Commandes := preload("res://poste/commandes.gd")
const Manoeuvre := preload("res://poste/manoeuvre.gd")
const Environnement := preload("res://poste/environnement.gd")
const IndicateurEnvironnement := preload("res://poste/indicateur_environnement.gd")
const Pupitre := preload("res://poste/pupitre.gd")
const TableTouches := preload("res://entrees/touches.gd")
const FenetreTouches := preload("res://entrees/fenetre_touches.gd")
const EchelleTexte := preload("res://socle/echelle_texte.gd")

## Lignes de l'aide F1 : actions de la table des touches (touches en vigueur : toutes pour une action seule, la
## première de chacune pour un groupe ; « — » sans touche) ou geste fixe, rôle, et condition éventuelle : "une" pour
## un navire à une ligne d'arbres, "lignes" pour plusieurs, "drapeaux" pour des lignes qui se mettent en drapeau,
## "safrans" pour des safrans commandés un à un, "propulseur" avec un seul propulseur d'étrave commandé,
## "propulseurs" avec plusieurs, "prediction" quand la session annonce une prédiction de manœuvre (0.6.0). Un
## quatrième élément vrai (groupes d'actions sans touche par défaut, que l'utilisateur peut ne régler qu'en partie)
## écrit « — » à la place de chaque action sans touche du groupe, au lieu de la sauter : la place d'une touche désigne
## toujours la même action (« —  F6 » : drapeau tribord).
const AIDE := [
	[["barre_babord_1", "barre_tribord_1"], "Barre : 1° vers bâbord, vers tribord"],
	[["barre_babord_5", "barre_tribord_5"], "Barre : 5°"],
	[["barre_zero"], "Barre à zéro"],
	[["safran_babord_babord", "safran_babord_tribord", "safran_tribord_babord", "safran_tribord_tribord"],
		"Safran bâbord seul, tribord seul : 1° vers bâbord, vers tribord", "safrans", true],
	[["transmetteurs_plus", "transmetteurs_moins"], "Transmetteur : position voisine", "une"],
	[["transmetteurs_plus", "transmetteurs_moins"], "Transmetteurs, toutes les lignes : cran voisin", "lignes"],
	[["transmetteur_babord_plus", "transmetteur_babord_moins"], "Transmetteur bâbord : un cran en avant, en arrière",
		"lignes"],
	[["transmetteur_tribord_plus", "transmetteur_tribord_moins"],
		"Transmetteur tribord : un cran en avant, en arrière", "lignes"],
	[["drapeau_babord", "drapeau_tribord"], "Ligne bâbord, tribord : mise en drapeau, ou embrayage", "drapeaux", true],
	[["propulseur_babord", "propulseur_tribord", "propulseur_zero"],
		"Propulseur d'étrave : 10 % vers bâbord, vers tribord ; zéro", "propulseur"],
	[["propulseur_babord", "propulseur_tribord", "propulseur_zero"],
		"Propulseurs d'étrave, tous : 10 % vers bâbord, vers tribord ; zéro", "propulseurs"],
	[["propulseur_1_babord", "propulseur_1_tribord", "propulseur_1_zero", "propulseur_2_babord",
		"propulseur_2_tribord", "propulseur_2_zero", "propulseur_3_babord", "propulseur_3_tribord", "propulseur_3_zero"],
		"Propulseur 1, 2, 3 seul : 10 % vers bâbord, vers tribord ; zéro", "propulseurs", true],
	[["pause"], "Pause, reprise de la simulation"],
	[["acceleration_1", "acceleration_2", "acceleration_5", "acceleration_10", "acceleration_20"],
		"Accélération ×1, ×2, ×5, ×10, ×20"],
	[["panneau_manoeuvre"], "Panneau de manœuvre : ouvrir, fermer"],
	[["silhouettes"], "Silhouettes prédites : afficher, masquer", "prediction"],
	[["panneau_environnement"], "Panneau d'environnement (vent, courant) : ouvrir, fermer"],
	[["pupitre"], "Pupitre vu du haut (leviers, barre) : afficher, masquer"],
	["Molette", "Zoom autour du curseur (du navire s'il est suivi)"],
	["Molette sur une commande", "La régler (panneau, pupitre) : vers le haut, barre et propulseur vers tribord, "
			+ "machine en avant ; Maj : barre de 5°"],
	[["zoom_plus", "zoom_moins"], "Zoom autour du centre de la carte"],
	["Bouton droit ou milieu", "Glisser : déplacer la carte"],
	[["suivre"], "Suivre le navire, ou vue libre"],
	[["voir_zone"], "Vue de toute la zone"],
	[["plein_ecran"], "Plein écran"],
	[["texte_plus", "texte_moins", "texte_ecran"], "Échelle du texte : plus grande, plus petite ; celle de l'écran"],
	[["touches"], "Réglage des touches"],
	[["aide"], "Afficher, masquer cette aide"],
	["Échap", "Masquer cette aide"],
]
## Actions d'accélération de la table et leur facteur.
const ACCELERATIONS := {
	"acceleration_1": 1.0, "acceleration_2": 2.0, "acceleration_5": 5.0, "acceleration_10": 10.0,
	"acceleration_20": 20.0,
}
const PROPULSEUR_ESSAI := 0.3           # fraction, propulseurs d'essai (--ordres-essai), vers tribord
const DUREE_NOTIFICATION := 6.0        # s
const HAUT_BANDEAU_ALERTE := 14.0      # px du haut de la carte (poste.tscn) quand il ne coupe pas l'indicateur
const ECART_BANDEAU_ALERTE := 8.0      # px entre le bandeau d'alerte et l'indicateur de vent et de courant
const ETATS_ABSENTS := 2.0             # s sans état en session (au moins 3 périodes de publication) : signalé
const RETARD_SIGNALE := 0.5            # s de simulation de retard du serveur : signalé dans le bandeau
const BARRE_ESSAI := 10.0              # degrés, ordre d'essai (--ordres-essai)
## Vent et courant d'essai (--environnement-essai), valeurs d'essai sans source : vent du 270° à 20 nd (10,29 m/s),
## courant portant au 090° à 1,5 nd (0,77 m/s).
const VENT_ESSAI_NOEUDS := 20.0
const VENT_ESSAI_DIRECTION := 270.0     # degrés vrais, d'où il vient
const COURANT_ESSAI_NOEUDS := 1.5
const COURANT_ESSAI_DIRECTION := 90.0   # degrés vrais, vers où il porte
const HAUT_NOTIFICATION := 36.0         # px, notification en bas de la carte (poste.tscn)
const BAS_NOTIFICATION := 48.0          # px du bas de la carte, sans pupitre
## Carte étroite (0.6.0 : canevas non étiré, panneaux M et E ouverts dans une fenêtre de moins de 1 500 px de large
## environ) : mentions de source et indicateur de vent et de courant replacés (_placer_attributions,
## _placer_indicateur). Géométrie de la carte : carte_2d.gd (_dessiner_echelle, _dessiner_nord) et poste.tscn.
const GAUCHE_ATTRIBUTIONS := 264.0      # px du bord gauche de la carte (poste.tscn) : à droite de l'échelle
const MARGE_ATTRIBUTIONS := 12.0        # px du bord droit (poste.tscn), et du bord gauche sur une carte étroite
const BAS_ATTRIBUTIONS := 8.0           # px du bas de la carte (poste.tscn)
const LARGEUR_MIN_ATTRIBUTIONS := 200.0 # px : en dessous, mentions sur toute la largeur, au-dessus de l'échelle
const HAUT_ECHELLE := 44.0              # px du bas de la carte : haut du fond de l'échelle graphique
const LARGEUR_NORD := 190.0             # px du bord gauche : flèche du Nord et ses trois lignes de texte
const BAS_NORD := 66.0                  # px du haut de la carte : sous la troisième ligne du Nord

## Faux pour les essais : aucune connexion n'est ouverte au démarrage.
var connexion_automatique := true
## Poste exporté (Phileas.exe à côté de Pytheas.exe) : la marche à suivre sans serveur en dépend.
var version_exportee := OS.has_feature("template")

@onready var _client: ClientPytheas = %Client
@onready var _carte: Carte2D = %Carte
@onready var _conning: Conning = %Conning
@onready var _commandes: Commandes = %Commandes
@onready var _manoeuvre: Manoeuvre = %Manoeuvre
@onready var _environnement: Environnement = %Environnement
@onready var _indicateur: IndicateurEnvironnement = %IndicateurEnvironnement
@onready var _bandeau_alerte: PanelContainer = %BandeauAlerte
@onready var _pupitre: Pupitre = %Pupitre
@onready var _fenetre_touches: FenetreTouches = %FenetreTouches

## Table des touches du poste (relue de user://touches.cfg au démarrage).
var touches := TableTouches.new()
## Échelle du texte (relue de user://affichage.cfg au démarrage).
var echelle_texte := EchelleTexte.new()
var _arguments := ArgumentsPoste.new()
var _interpolateur := Interpolateur.new()
var _description: Protocole.DescriptionNavire = null
var _debut_ms := 0
var _prochaine_maj_ms := 0
var _fin_notification_ms := 0
var _compte_etats := 0
var _etats_par_seconde := 0
var _fin_seconde_ms := 0
var _id_ordres_essai := -1
var _ordres_essai := {}                 # ordres d'essai envoyés (journal de l'accusé)
var _id_environnement_essai := -1
var _prochaine_disposition_ms := 0
var _quitte := false
## s de simulation : l'interpolateur fige la pose à l'heure du dernier état plus EXTRAPOLATION_MAX s d'horloge
## (nulles en pause), alors que son heure affichée continue d'avancer ; les silhouettes prennent l'heure de la
## pose, bornée de même, pour ne pas dériver devant un navire figé quand les états cessent d'arriver.
var _heure_pose_max := INF


func _enter_tree() -> void:
	if theme == null:
		theme = Habillage.creer_theme()


func _ready() -> void:
	_debut_ms = Time.get_ticks_msec()
	_arguments.lire(OS.get_cmdline_user_args())
	for erreur in _arguments.erreurs:
		print("PHILEAS option ignorée : " + erreur)
	get_tree().auto_accept_quit = false
	get_window().min_size = Vector2i(960, 540)
	echelle_texte.charger()
	appliquer_echelle()
	get_window().size_changed.connect(appliquer_echelle)
	if _arguments.plein_ecran:
		get_window().mode = Window.MODE_FULLSCREEN

	_client.etat_connexion_change.connect(_sur_etat_connexion)
	_client.bienvenue_recue.connect(_sur_bienvenue)
	_client.zone_recue.connect(_sur_zone)
	_client.navires_recus.connect(_sur_navires)
	_client.etat_recu.connect(_sur_etat)
	_client.prediction_recue.connect(_sur_prediction)
	_client.accuse_recu.connect(_sur_accuse)
	_client.erreur_recue.connect(_sur_erreur)
	_client.fin_recue.connect(_sur_fin)
	_commandes.client = _client
	_commandes.placer_simulation(%Simulation)
	_environnement.client = _client
	_pupitre.commandes = _commandes
	_fenetre_touches.table = touches
	touches.changee.connect(_appliquer_touches)
	(%BoutonAide as Button).pressed.connect(_basculer_aide)
	(%BoutonTouches as Button).pressed.connect(ouvrir_touches)
	_appliquer_touches()
	_commandes.activer(false)
	_environnement.activer(false)
	_afficher_alertes(null)

	print("PHILEAS %s — serveur %s, port TCP %d" % [
		ProjectSettings.get_setting("application/config/version", ""), _arguments.serveur, _arguments.port_tcp])
	if connexion_automatique:
		_client.connecter(_arguments.serveur, _arguments.port_tcp)
	_rafraichir_connexion()


func _process(_delta: float) -> void:
	var maintenant := Time.get_ticks_msec()
	var pose := _interpolateur.pose(Time.get_ticks_usec() / 1e6)
	_carte.regler_prediction(_prediction_a_montrer(), _manoeuvre.intervalle(), _manoeuvre.duree())
	if pose != null:
		_carte.poser_navire(pose, minf(_interpolateur.heure_affichee(), _heure_pose_max))
	_placer_indicateur()
	if _bandeau_alerte.visible:
		var opacite := Conning.opacite_alertes()
		if _bandeau_alerte.modulate.a != opacite:
			_bandeau_alerte.modulate.a = opacite
		_placer_bandeau_alerte()
	_placer_notification()
	_placer_attributions()
	if maintenant >= _prochaine_disposition_ms:
		_prochaine_disposition_ms = maintenant + 1000
		touches.verifier_disposition()
	if maintenant >= _fin_seconde_ms:
		_etats_par_seconde = _compte_etats
		_compte_etats = 0
		_fin_seconde_ms = maintenant + 1000
	if maintenant >= _prochaine_maj_ms:
		_prochaine_maj_ms = maintenant + 250
		_rafraichir_connexion()
		_manoeuvre.regler_statut(_statut_prediction())
		(%Notification as Control).visible = maintenant < _fin_notification_ms
	if _arguments.quitter_apres > 0.0 and maintenant - _debut_ms >= _arguments.quitter_apres * 1000.0:
		_quitter(true)


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_WM_CLOSE_REQUEST:
		_quitter(false)


# --- Clavier ---------------------------------------------------------------------------------------

## Appui d'une touche : son action dans la table des touches (une touche tenue ne répète que les actions qui
## l'admettent) ; Échap masque l'aide. La fenêtre de réglage des touches, ouverte, prend le clavier avant le poste.
func _unhandled_key_input(event: InputEvent) -> void:
	var touche := event as InputEventKey
	if touche == null or not touche.pressed:
		return
	if touche.keycode == KEY_ESCAPE or touche.physical_keycode == KEY_ESCAPE:
		if (%Aide as Control).visible:
			(%Aide as Control).visible = false
			get_viewport().set_input_as_handled()
		return
	var action := touches.action(touche)
	if action.is_empty():
		return
	get_viewport().set_input_as_handled()
	if not touche.echo or touches.repetee(action):
		executer(action)


## Exécute une action de la table des touches.
func executer(action: String) -> void:
	match action:
		"barre_babord_1":
			_commandes.barre_de(-1.0)
		"barre_tribord_1":
			_commandes.barre_de(1.0)
		"barre_babord_5":
			_commandes.barre_de(-5.0)
		"barre_tribord_5":
			_commandes.barre_de(5.0)
		"barre_zero":
			_commandes.barre_a(0.0)
		"transmetteurs_plus":
			_commandes.transmetteur(1)
		"transmetteurs_moins":
			_commandes.transmetteur(-1)
		"transmetteur_babord_plus":
			_commandes.transmetteur_ligne(_commandes.ligne("babord"), 1)
		"transmetteur_babord_moins":
			_commandes.transmetteur_ligne(_commandes.ligne("babord"), -1)
		"transmetteur_tribord_plus":
			_commandes.transmetteur_ligne(_commandes.ligne("tribord"), 1)
		"transmetteur_tribord_moins":
			_commandes.transmetteur_ligne(_commandes.ligne("tribord"), -1)
		"propulseur_babord":
			_commandes.propulseur_de(-1.0)
		"propulseur_tribord":
			_commandes.propulseur_de(1.0)
		"propulseur_zero":
			_commandes.propulseur_zero()
		"safran_babord_babord":
			_commandes.barre_safran_de(_commandes.safran("babord"), -1.0)
		"safran_babord_tribord":
			_commandes.barre_safran_de(_commandes.safran("babord"), 1.0)
		"safran_tribord_babord":
			_commandes.barre_safran_de(_commandes.safran("tribord"), -1.0)
		"safran_tribord_tribord":
			_commandes.barre_safran_de(_commandes.safran("tribord"), 1.0)
		"drapeau_babord":
			_commandes.basculer_drapeau(_commandes.ligne("babord"))
		"drapeau_tribord":
			_commandes.basculer_drapeau(_commandes.ligne("tribord"))
		"pause":
			_commandes.basculer_pause()
		"panneau_manoeuvre":
			_manoeuvre.basculer()
		"silhouettes":
			_manoeuvre.basculer_prediction()
		"panneau_environnement":
			_environnement.basculer()
		"pupitre":
			_pupitre.basculer()
			_placer_notification()
		"suivre":
			_carte.basculer_suivi()
		"voir_zone":
			_carte.voir_zone()
		"zoom_plus":
			_carte.zoomer(Carte2D.FACTEUR_ZOOM)
		"zoom_moins":
			_carte.zoomer(1.0 / Carte2D.FACTEUR_ZOOM)
		"plein_ecran":
			var fenetre := get_window()
			fenetre.mode = Window.MODE_WINDOWED if fenetre.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
		"texte_plus":
			echelle_texte.changer(1)
			appliquer_echelle(true)
		"texte_moins":
			echelle_texte.changer(-1)
			appliquer_echelle(true)
		"texte_ecran":
			echelle_texte.par_defaut()
			appliquer_echelle(true)
		"touches":
			ouvrir_touches()
		"aide":
			_basculer_aide()
		_:
			if ACCELERATIONS.has(action):
				_commandes.regler_acceleration(float(ACCELERATIONS[action]))
			elif action.begins_with("propulseur_"):
				_executer_propulseur_seul(action)


## Action d'un propulseur seul, « propulseur_<n>_<babord|tribord|zero> » : le n-ième propulseur commandé, dans
## l'ordre du navire.
func _executer_propulseur_seul(action: String) -> void:
	var parties := action.split("_")
	if parties.size() != 3 or not parties[1].is_valid_int():
		return
	var indice := parties[1].to_int() - 1
	match parties[2]:
		"babord":
			_commandes.propulseur_indice_de(indice, -1.0)
		"tribord":
			_commandes.propulseur_indice_de(indice, 1.0)
		"zero":
			_commandes.propulseur_a(indice, 0.0)


## Échelle du texte appliquée au canevas de la fenêtre (voulue, réduite si la fenêtre est trop petite) ; `annoncer` :
## notification de la nouvelle échelle.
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
	_notifier(texte)


## Ouvre la fenêtre de réglage des touches (l'aide se ferme).
func ouvrir_touches() -> void:
	(%Aide as Control).visible = false
	_fenetre_touches.ouvrir()


# --- Messages du client ------------------------------------------------------------------------------

func _sur_etat_connexion(etat: String, _message: String) -> void:
	var etablie := etat == ClientPytheas.ETABLIE
	_commandes.activer(etablie)
	_environnement.activer(etablie)
	if etablie:
		_envoyer_ordres_essai()
		_envoyer_environnement_essai()
	elif etat == ClientPytheas.HORS_LIGNE:
		# Plus d'état publié : rien de l'ancienne session ne doit paraître actuel (la carte garde la
		# dernière position connue du navire, sous le message de connexion).
		_conning.effacer()
		_manoeuvre.effacer()
		_pupitre.afficher_etat(null)
		_indicateur.regler(null, 0.0)
		_afficher_alertes(null)
		(%Heure as Label).text = "--:--:--"
		(%Retard as Control).visible = false
		(%Acceleration as Control).visible = false
	_rafraichir_connexion()
	_manoeuvre.regler_statut(_statut_prediction())


func _sur_bienvenue(bienvenue: Protocole.Bienvenue) -> void:
	_interpolateur.vider()
	_interpolateur.periode_etats = bienvenue.periode_etats
	_heure_pose_max = INF
	_carte.nouvelle_session(bienvenue.navire_joue)
	_manoeuvre.regler_horizon(bienvenue.prediction.horizon if bienvenue.prediction != null else NAN)
	_description = null
	_id_ordres_essai = -1
	_ordres_essai = {}
	_id_environnement_essai = -1
	var scenario := bienvenue.scenario_titre
	if bienvenue.scenario_titre != bienvenue.scenario_nom:
		scenario += "  (%s)" % bienvenue.scenario_nom
	(%Scenario as Label).text = scenario
	(%Scenario as Label).tooltip_text = "Serveur %s %s — pas %s s, états toutes les %s s" % [
		bienvenue.serveur, bienvenue.version, Unites.nombre(bienvenue.dt, 3), Unites.nombre(bienvenue.periode_etats, 2)]
	if bienvenue.port_udp != _arguments.port_udp:
		print("PHILEAS port UDP annoncé par le serveur : %d (option : %d) ; le serveur fait foi"
				% [bienvenue.port_udp, _arguments.port_udp])


func _sur_zone(zone: Protocole.Zone) -> void:
	_carte.afficher_zone(zone)
	var mentions := PackedStringArray()
	if zone.synthetique:
		mentions.append("Zone synthétique « %s »" % zone.titre)
	mentions.append_array(zone.attributions)
	(%Attributions as Label).text = "  ·  ".join(mentions)


func _sur_navires(navires: Protocole.Navires) -> void:
	var navire_joue := _client.bienvenue.navire_joue if _client.bienvenue != null else ""
	_carte.afficher_navires(navires, navire_joue)
	_description = navires.navire(navire_joue)
	if _description == null:
		_notifier("Navire joué « %s » absent de la description des navires" % navire_joue)
		print("PHILEAS navire joué « %s » absent du message navires" % navire_joue)
		return
	_conning.afficher_navire(_description)
	_commandes.afficher_navire(_description)
	_manoeuvre.afficher_navire(_description)
	_pupitre.afficher_navire(_description)
	_remplir_aide()


func _sur_etat(etat: Protocole.Etat) -> void:
	_compte_etats += 1
	_carte.recevoir_etat(etat)
	var navire := etat.navire(_client.bienvenue.navire_joue) if _client.bienvenue != null else null
	if navire != null:
		_interpolateur.ajouter(navire, etat.heure, etat.pause, etat.acceleration, Time.get_ticks_usec() / 1e6)
		_heure_pose_max = etat.heure + Interpolateur.EXTRAPOLATION_MAX * (0.0 if etat.pause else etat.acceleration)
		_conning.afficher_etat(navire)
	_pupitre.afficher_etat(navire)
	_manoeuvre.afficher_etat(navire)
	_commandes.afficher_etat(etat, navire)
	_environnement.afficher_etat(etat)
	_indicateur.regler(etat.environnement, navire.convergence() if navire != null else 0.0)
	_afficher_alertes(navire)
	(%Heure as Label).text = Unites.texte_heure(etat.heure)
	# Accélération publiée hors des boutons de la simulation (réglée par un autre client) : écrite à côté d'eux.
	var acceleration_hors_boutons := true
	for valeur in Commandes.ACCELERATIONS:
		acceleration_hors_boutons = acceleration_hors_boutons and not is_equal_approx(etat.acceleration, valeur)
	(%Acceleration as Label).text = "×%s" % Unites.nombre(etat.acceleration, 0 if is_equal_approx(etat.acceleration, roundf(etat.acceleration)) else 1)
	(%Acceleration as Label).theme_type_variation = &"Badge"
	(%Acceleration as Control).visible = acceleration_hors_boutons
	(%Retard as Control).visible = etat.retard > RETARD_SIGNALE
	(%Retard as Label).text = "Retard du serveur %s s" % Unites.nombre(etat.retard, 1)


func _sur_prediction(_prediction: Protocole.Prediction) -> void:
	_manoeuvre.regler_statut(_statut_prediction())


func _sur_accuse(accuse: Protocole.Accuse) -> void:
	_commandes.recevoir_accuse(accuse)
	_environnement.recevoir_accuse(accuse)
	if accuse.id == _id_ordres_essai:
		if _ordres_essai.has("regime"):
			print("PHILEAS ordres d'essai accusés (id %d) : barre=%.6f regime=%.6f" % [
				accuse.id, float(accuse.ordres.get("barre", NAN)), float(accuse.ordres.get("regime", NAN))])
		else:
			print("PHILEAS ordres d'essai accusés (id %d) : %s" % [accuse.id, _texte_ordres(accuse.ordres)])
	if accuse.id == _id_environnement_essai and accuse.environnement != null:
		print("PHILEAS environnement d'essai accusé (id %d) : %s" % [accuse.id, _texte_reglages(accuse.environnement)])


func _sur_erreur(erreur: Protocole.ErreurServeur) -> void:
	_environnement.recevoir_erreur(erreur)
	_notifier("Message refusé par le serveur : " + erreur.message)


func _sur_fin(message: String) -> void:
	_notifier("Serveur arrêté" + ("" if message.is_empty() else " : " + message))


# --- Affichage ---------------------------------------------------------------------------------------

## Bandeau (voyant, connexion, réception) et message sur la carte hors session.
func _rafraichir_connexion() -> void:
	var etat := _client.etat_connexion
	var voyant := %Voyant as Label
	var connexion := %Connexion as Label
	var reception := %Reception as Label
	var message := %MessageConnexion as Control
	var cible := "%s:%d" % [_arguments.serveur, _arguments.port_tcp]
	# Entre deux essais qui échouent, le voyant reste rouge (pas de clignotement rouge-orange).
	if etat == ClientPytheas.ETABLIE:
		_colorer(voyant, Habillage.SUCCES)
		connexion.text = "Connecté — " + cible
	elif etat == ClientPytheas.PRESENTATION or _client.dernier_echec.is_empty():
		_colorer(voyant, Habillage.AVERTISSEMENT)
		connexion.text = "Connexion — " + cible
	else:
		_colorer(voyant, Habillage.ALERTE)
		connexion.text = "Hors ligne — " + cible

	reception.visible = etat == ClientPytheas.ETABLIE
	if etat == ClientPytheas.ETABLIE:
		var age := _client.age_dernier_etat()
		var absence := _seuil_etats_absents()
		# Des états arrivent mais sont écartés : le réseau n'y est pour rien.
		if _client.age_dernier_etat_illisible() <= absence:
			reception.text = "États reçus illisibles (calcul divergent ?)"
			_colorer(reception, Habillage.ALERTE)
		elif is_inf(age):
			reception.text = "En attente des états (UDP)…"
			_colorer(reception, Habillage.AVERTISSEMENT)
		elif age > absence:
			reception.text = "Aucun état depuis %d s (UDP bloqué ?)" % floori(age)
			_colorer(reception, Habillage.AVERTISSEMENT)
		else:
			reception.text = "%d états/s" % _etats_par_seconde
			_colorer(reception, Habillage.TEXTE_ATTENUE)

	message.visible = etat != ClientPytheas.ETABLIE and not _quitte
	if not message.visible:
		return
	var titre := %TitreMessage as Label
	var detail := %DetailMessage as Label
	var echec := _client.dernier_echec
	if etat == ClientPytheas.PRESENTATION:
		titre.text = "Ouverture de la session…"
		detail.text = _majuscule(_client.message_connexion) + "."
	elif echec.is_empty():
		titre.text = "Connexion au serveur de simulation…"
		detail.text = _majuscule(_client.message_connexion) + "."
	else:
		if echec.begins_with("serveur arrêté"):
			titre.text = "Le serveur de simulation s'est arrêté"
		elif echec.begins_with("refusé"):
			titre.text = "Connexion refusée par le serveur"
		else:
			titre.text = "Pas de serveur de simulation"
		var essai := "Essai de connexion en cours"
		var attente := ceili(_client.secondes_avant_essai())
		if etat == ClientPytheas.HORS_LIGNE and attente > 0:
			essai = "Nouvel essai dans %d s" % attente
		var compte := "" if _client.echecs_consecutifs < 2 else " (%d essais sans réponse)" % _client.echecs_consecutifs
		var demarrer := ("Pytheas.exe (serveur et poste),\nou Pytheas.exe serveur --scenario essai_libre"
				if version_exportee
				else "lancer_pytheas.bat (serveur et poste),\nou python -m pytheas.serveur --scenario essai_libre")
		detail.text = "%s.\n%s ; essais toutes les %d s%s.\n\nPour démarrer un exercice : %s" % [
				_majuscule(echec), essai, roundi(ClientPytheas.DELAI_RECONNEXION), compte, demarrer]


## Prédiction à dessiner : celle du client (session établie, non périmée), si l'utilisateur ne l'a pas coupée.
func _prediction_a_montrer() -> Protocole.Prediction:
	return _client.prediction_courante() if _manoeuvre.prediction_active else null


## État de la prédiction pour le panneau de manœuvre.
func _statut_prediction() -> int:
	if not _client.session_etablie():
		return Manoeuvre.HORS_SESSION
	if _client.bienvenue.prediction == null:
		return Manoeuvre.SANS_PREDICTION
	if _client.derniere_prediction == null:
		return Manoeuvre.ATTENTE
	if _client.prediction_perimee():
		return Manoeuvre.PERIMEE
	return Manoeuvre.A_JOUR


## s sans état au-delà desquelles la réception est signalée : ETATS_ABSENTS, ou 3 périodes de
## publication annoncées par bienvenue si c'est plus long (--periode-etats jusqu'à 10 s).
func _seuil_etats_absents() -> float:
	if _client.bienvenue == null:
		return ETATS_ABSENTS
	return maxf(ETATS_ABSENTS, 3.0 * _client.bienvenue.periode_etats)


func _afficher_alertes(navire: Protocole.EtatNavire) -> void:
	var bandeau := %BandeauAlerte as PanelContainer
	var texte := Conning.texte_alertes(navire) if navire != null else ""
	bandeau.visible = not texte.is_empty()
	if texte.is_empty():
		return
	var a_terre := navire.alertes.has(Protocole.A_TERRE)
	bandeau.theme_type_variation = &"AlerteRouge" if a_terre else &"AlerteOrange"
	var etiquette := %TexteAlerte as Label
	etiquette.text = texte
	etiquette.theme_type_variation = &"AlerteTexte" if a_terre else &"AlerteTexteSombre"
	_placer_bandeau_alerte()


## Bandeau d'alerte centré en haut de la carte ; descendu sous l'indicateur de vent et de courant (coin haut droit)
## quand il le couperait : carte étroite (panneaux de manœuvre et d'environnement ouverts), texte long (À TERRE et
## HORS ZONE). Le navire est justement en difficulté : ni le bandeau ni la flèche du vent ne doivent être cachés.
## Recalculé à chaque image tant qu'il est visible (taille du texte, de la carte et de l'indicateur).
func _placer_bandeau_alerte() -> void:
	_placer_indicateur()
	var haut := HAUT_BANDEAU_ALERTE
	if _indicateur.visible:
		var cadre := _indicateur.get_rect()                # dans la carte, comme le bandeau
		var droite_bandeau := 0.5 * (_carte.size.x + _bandeau_alerte.size.x)
		if droite_bandeau + ECART_BANDEAU_ALERTE > cadre.position.x:
			haut = cadre.end.y + ECART_BANDEAU_ALERTE
	if _bandeau_alerte.offset_top != haut:
		_bandeau_alerte.offset_top = haut
		_bandeau_alerte.offset_bottom = haut


## Message passager en bas de la carte (le client journalise déjà ce qui vient du serveur).
func _notifier(texte: String) -> void:
	(%TexteNotification as Label).text = texte
	(%Notification as Control).visible = true
	_fin_notification_ms = Time.get_ticks_msec() + roundi(DUREE_NOTIFICATION * 1000.0)


## Notification en bas de la carte, remontée au-dessus du pupitre vu du haut quand il est affiché ; la carte
## réserve la hauteur du pupitre (centre de la vue au milieu de la partie libre).
func _placer_notification() -> void:
	var notification := %Notification as Control
	var bas := BAS_NOTIFICATION
	var pupitre := _pupitre.rectangle_sur_la_carte()
	_carte.regler_marge_basse(_carte.size.y - pupitre.position.y if pupitre.has_area() else 0.0)
	if pupitre.has_area():
		bas = _carte.size.y - pupitre.position.y + 8.0
	if notification.offset_bottom != -bas:
		notification.offset_bottom = -bas
		notification.offset_top = -bas - HAUT_NOTIFICATION


## Indicateur de vent et de courant dans le coin haut droit de la carte ; carte trop étroite pour le loger à droite
## de la flèche du Nord et de ses lignes : descendu sous elles (rien n'est caché), et centré si la carte est moins
## large que lui et ses marges. Avant _placer_bandeau_alerte, qui en tient compte.
func _placer_indicateur() -> void:
	var marge := IndicateurEnvironnement.MARGE
	var largeur := IndicateurEnvironnement.LARGEUR
	var haut := marge
	if _carte.size.x - marge - largeur < LARGEUR_NORD:
		haut = BAS_NORD
	var gauche := -marge - largeur                       # décalages depuis le bord droit (ancres en haut à droite)
	if _carte.size.x < largeur + 2.0 * marge:
		gauche = -0.5 * (_carte.size.x + largeur)
	if _indicateur.offset_top != haut or _indicateur.offset_left != gauche:
		var hauteur := _indicateur.offset_bottom - _indicateur.offset_top
		_indicateur.offset_top = haut
		_indicateur.offset_bottom = haut + hauteur
		_indicateur.offset_left = gauche
		_indicateur.offset_right = gauche + largeur


## Mentions de source en bas à droite de la carte, à droite de l'échelle graphique ; carte étroite (moins de
## LARGEUR_MIN_ATTRIBUTIONS px à droite de l'échelle) : sur toute la largeur de la carte, au-dessus de l'échelle et du
## pupitre vu du haut, plutôt qu'en colonne de quelques caractères par ligne.
func _placer_attributions() -> void:
	var etiquette := %Attributions as Label
	var gauche := GAUCHE_ATTRIBUTIONS
	var bas := BAS_ATTRIBUTIONS
	if _carte.size.x - GAUCHE_ATTRIBUTIONS - MARGE_ATTRIBUTIONS < LARGEUR_MIN_ATTRIBUTIONS:
		gauche = MARGE_ATTRIBUTIONS
		bas = HAUT_ECHELLE + 4.0
		var pupitre := _pupitre.rectangle_sur_la_carte()
		if pupitre.has_area():
			bas = maxf(bas, _carte.size.y - pupitre.position.y + 4.0)
	if etiquette.offset_left != gauche or etiquette.offset_bottom != -bas:
		var hauteur := etiquette.offset_bottom - etiquette.offset_top
		etiquette.offset_left = gauche
		etiquette.offset_bottom = -bas
		etiquette.offset_top = -bas - hauteur


func _basculer_aide() -> void:
	var aide := %Aide as Control
	aide.visible = not aide.visible


## Lignes de l'aide F1, avec les touches en vigueur ; celles du bi-hélice et du propulseur seulement pour un navire
## qui en a (une seule ligne d'arbres hors session).
func _remplir_aide() -> void:
	var grille := %GrilleAide as GridContainer
	for enfant in grille.get_children():
		grille.remove_child(enfant)
		enfant.queue_free()
	for ligne: Array in lignes_aide():
		var touche := Label.new()
		touche.text = str(ligne[0])
		touche.theme_type_variation = &"Touche"
		grille.add_child(touche)
		var role := Label.new()
		role.text = str(ligne[1])
		grille.add_child(role)


## [touches, rôle] de chaque ligne de l'aide F1 pour le navire joué.
func lignes_aide() -> Array:
	var plusieurs := _commandes.nombre_lignes() > 1
	var etraves := 0
	for propulseur in _commandes.propulseurs_commandes():
		etraves += 1 if propulseur.x > 0.0 else 0
	var drapeaux := false
	for indice in _commandes.nombre_lignes():
		drapeaux = drapeaux or _commandes.drapeau_permis(indice)
	var conditions := {"une": not plusieurs, "lignes": plusieurs, "drapeaux": drapeaux,
			"safrans": not _commandes.safrans_commandes().is_empty(), "propulseur": etraves == 1,
			"propulseurs": etraves > 1,
			"prediction": _client.bienvenue != null and _client.bienvenue.prediction != null}
	var lignes := []
	for ligne: Array in AIDE:
		var condition := str(ligne[2]) if ligne.size() > 2 else ""
		if not condition.is_empty() and not conditions[condition]:
			continue
		var texte := str(ligne[0])
		if typeof(ligne[0]) == TYPE_ARRAY:
			var ids: Array = ligne[0]
			var par_place := ligne.size() > 3 and bool(ligne[3])
			texte = touches.texte_action(ids[0]) if ids.size() == 1 else touches.texte_groupe(ids, "  ", par_place)
			if texte.is_empty():
				texte = "—"
		lignes.append([texte, ligne[1]])
	return lignes


## Touches changées (réglage, retour aux défauts, disposition du clavier) : aide F1, rappels des panneaux, de la
## carte, du pupitre et des boutons du bandeau.
func _appliquer_touches() -> void:
	_remplir_aide()
	var barre_1 := touches.texte_groupe(["barre_babord_1", "barre_tribord_1"], " ")
	var barre_5 := touches.texte_groupe(["barre_babord_5", "barre_tribord_5"], " ")
	var avec_maj := true
	for paire: Array in [["barre_babord_1", "barre_babord_5"], ["barre_tribord_1", "barre_tribord_5"]]:
		var une := touches.premiere(paire[0])
		var cinq := touches.premiere(paire[1])
		if une == null or cinq == null:
			avec_maj = false
			continue
		var attendue := une.copie()
		attendue.maj = true
		avec_maj = avec_maj and not une.maj and cinq.egale(attendue)
	if avec_maj:
		barre_5 = "Maj"
	var vitesses := touches.texte_groupe(["acceleration_1"])
	var derniere := touches.texte_groupe(["acceleration_20"])
	if not vitesses.is_empty() and not derniere.is_empty():
		vitesses = "%s à %s" % [vitesses, derniere]
	else:
		vitesses = touches.texte_groupe(ACCELERATIONS.keys(), " ")
	_commandes.regler_aides({
		"barre": "%s  1°   %s  5°   %s  zéro" % [barre_1, barre_5, touches.texte_groupe(["barre_zero"])],
		"transmetteur": touches.texte_groupe(["transmetteurs_plus", "transmetteurs_moins"], " "),
		"babord": touches.texte_groupe(["transmetteur_babord_plus", "transmetteur_babord_moins"], " "),
		"tribord": touches.texte_groupe(["transmetteur_tribord_plus", "transmetteur_tribord_moins"], " "),
		"propulseur": "%s  10 %%   %s  zéro" % [touches.texte_groupe(["propulseur_babord", "propulseur_tribord"], " "),
				touches.texte_groupe(["propulseur_zero"])],
		"simulation": "%s  pause   %s  ×1 à ×20" % [touches.texte_action("pause", " ou "), vitesses],
		"pause": touches.texte_groupe(["pause"]),
	})
	_manoeuvre.regler_touches(touches.texte_groupe(["panneau_manoeuvre"]), touches.texte_groupe(["silhouettes"]))
	_environnement.regler_touche(touches.texte_groupe(["panneau_environnement"]))
	_carte.regler_touche_suivi(touches.texte_groupe(["suivre"]))
	_pupitre.touche = touches.texte_groupe(["pupitre"])
	var aide := touches.texte_groupe(["aide"])
	(%BoutonAide as Button).text = "Aide" + (" (%s)" % aide if not aide.is_empty() else "")
	(get_node("Aide/Colonne/Pied") as Label).text = "Les commandes sont actives quand la session est établie (voyant " \
			+ "vert).  %s : fermer." % (aide + " ou Échap" if not aide.is_empty() else "Échap")
	var reglage := touches.texte_groupe(["touches"])
	(%BoutonTouches as Button).text = "Touches" + (" (%s)" % reglage if not reglage.is_empty() else "")
	if _fenetre_touches.visible:
		_fenetre_touches.rafraichir()


# --- Essais et fin -----------------------------------------------------------------------------------

## --ordres-essai : une barre et un régime fixes, envoyés à l'ouverture de la session ; pour un navire à plusieurs
## lignes d'arbres, la position médiane à la première ligne, la position au-dessous aux autres (leur pas pour un
## navire à pas variable), et les propulseurs commandés à PROPULSEUR_ESSAI vers tribord.
func _envoyer_ordres_essai() -> void:
	if not _arguments.ordres_essai or _description == null or _id_ordres_essai >= 0:
		return
	var regime := 0.5 * _description.regime_max
	var milieu := floori(_description.transmetteur.size() / 2.0)
	if not _description.transmetteur.is_empty():
		regime = _description.transmetteur[milieu].regime
	var barre := deg_to_rad(minf(BARRE_ESSAI, rad_to_deg(_description.barre_max)))
	if _commandes.nombre_lignes() < 2 and _commandes.propulseurs_commandes().is_empty() \
			and not _commandes.pas_variable():
		_ordres_essai = {"barre": barre, "regime": regime}
		_id_ordres_essai = _client.envoyer_ordres(_description.nom, _ordres_essai)
		print("PHILEAS ordres d'essai envoyés (id %d) : barre=%.6f regime=%.6f" % [_id_ordres_essai, barre, regime])
		return
	_ordres_essai = {"barre": barre}
	for ligne in _commandes.nombre_lignes():
		var position := maxi(milieu - (0 if ligne == 0 else 1), 0)
		var levier := regime if _description.transmetteur.is_empty() \
				else _commandes.valeur_position(_description.transmetteur[position])
		_ordres_essai[_commandes.commande_ligne(ligne)] = levier
	for propulseur in _commandes.propulseurs_commandes():
		_ordres_essai[Protocole.PREFIXE_PROPULSEUR + propulseur.nom] = PROPULSEUR_ESSAI
	_id_ordres_essai = _client.envoyer_ordres(_description.nom, _ordres_essai)
	print("PHILEAS ordres d'essai envoyés (id %d) : %s" % [_id_ordres_essai, _texte_ordres(_ordres_essai)])


## Ordres en SI pour le journal, clés triées : « barre=0.174533 propulseur_etrave=0.300000 regime_babord=… ».
static func _texte_ordres(ordres: Dictionary) -> String:
	var cles := ordres.keys()
	cles.sort()
	var parties := PackedStringArray()
	for cle: Variant in cles:
		parties.append("%s=%.6f" % [cle, float(ordres[cle])])
	return " ".join(parties)


## --environnement-essai : vent et courant fixes (VENT_ESSAI_*, COURANT_ESSAI_*), envoyés à l'ouverture de la session.
func _envoyer_environnement_essai() -> void:
	if not _arguments.environnement_essai or _id_environnement_essai >= 0:
		return
	var reglages := Protocole.ReglagesEnvironnement.new(
			Protocole.Fluide.new(VENT_ESSAI_NOEUDS * Unites.METRES_PAR_SECONDE_PAR_NOEUD, deg_to_rad(VENT_ESSAI_DIRECTION)),
			Protocole.Fluide.new(COURANT_ESSAI_NOEUDS * Unites.METRES_PAR_SECONDE_PAR_NOEUD,
					deg_to_rad(COURANT_ESSAI_DIRECTION)))
	_id_environnement_essai = _client.regler_environnement(reglages.vent, reglages.courant)
	print("PHILEAS environnement d'essai envoyé (id %d) : %s" % [_id_environnement_essai, _texte_reglages(reglages)])


## Réglages d'environnement en SI pour le journal : « vent=10.288889/4.712389 courant=0.771667/1.570796 »
## (vitesse en m/s / direction en rad).
static func _texte_reglages(reglages: Protocole.ReglagesEnvironnement) -> String:
	var parties := PackedStringArray()
	if reglages.vent != null:
		parties.append("vent=%.6f/%.6f" % [reglages.vent.vitesse, reglages.vent.direction])
	if reglages.courant != null:
		parties.append("courant=%.6f/%.6f" % [reglages.courant.vitesse, reglages.courant.direction])
	return " ".join(parties)


func _quitter(avec_bilan: bool) -> void:
	if _quitte:
		return
	_quitte = true
	if avec_bilan:
		print("PHILEAS bilan connecte=%s etats=%d zone=%s navires=%s dernier_pas=%d erreurs=%d predictions=%d" % [
			str(_client.session_etablie()), _client.etats_recus, str(_client.zone != null),
			str(_client.navires != null), _client.dernier_pas, _client.erreurs, _client.predictions_recues])
	_client.deconnecter()
	get_tree().quit(0)


## Couleur du texte d'une étiquette, changée seulement si elle diffère (chaque changement la redessine).
static func _colorer(etiquette: Label, couleur: Color) -> void:
	if etiquette.get_theme_color("font_color") != couleur:
		etiquette.add_theme_color_override("font_color", couleur)


static func _majuscule(texte: String) -> String:
	if texte.is_empty():
		return texte
	return texte[0].to_upper() + texte.substr(1)
