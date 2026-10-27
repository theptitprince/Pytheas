# ETDEL © 2026 — scène principale de Phileas : poste 2D tout-en-un (jalon J1b, prédiction de manœuvre en 0.4.0)
#
# Disposition : bandeau en haut (connexion, scénario, réception des états, retard, pause, accélération,
# heure de simulation, aide), carte à gauche (l'essentiel de l'écran), panneaux repliables de manœuvre
# (onglet, touche M) et d'environnement (onglet, touche E : vent et courant uniformes réglés sur le serveur),
# panneau à droite : conning puis commandes. Indicateur du vent et du courant en vigueur dans le coin haut droit
# de la carte. Le poste ne calcule rien (§ 3) : il affiche les états et les prédictions de manœuvre publiés par
# le serveur et lui transmet les ordres et les réglages d'environnement.
# Silhouettes prédites sur la carte : la dernière prédiction de la session, si l'utilisateur ne l'a pas
# coupée (touche V) et si elle n'est pas périmée (ClientPytheas.prediction_courante).
# Sans serveur, il le dit en clair et réessaie toutes les 2 s ; rien ne gèle.
# Clavier : tout le poste, aucun contrôle ne prend le focus (liste dans AIDE, affichée par F1) ; les
# lettres sont lues par keycode (sous Windows, la touche virtuelle suit la disposition : M de l'AZERTY).
# Arguments : poste/arguments.gd (--environnement-essai : vent et courant d'essai envoyés à l'ouverture de
# session, accusé écrit sur la sortie standard). Avec --quitter-apres S, le poste quitte après S s d'horloge en
# écrivant sur la sortie standard la ligne de bilan (contrat J1b § 3.6, complétée en 0.4.0) :
#   PHILEAS bilan connecte=<true|false> etats=<n> zone=<true|false> navires=<true|false> dernier_pas=<n> erreurs=<n>
# suivi, sur la même ligne, de « predictions=<n> » (0.4.0).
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

## Touches du poste et leur rôle (aide F1).
const AIDE := [
	["← →", "Barre : 1° vers bâbord, vers tribord"],
	["Maj + ← →", "Barre : 5°"],
	["0", "Barre à zéro"],
	["↑ ↓", "Transmetteur : position voisine"],
	["P  ou  Espace", "Pause, reprise de la simulation"],
	["1  2  3  4  5", "Accélération ×1, ×2, ×5, ×10, ×20"],
	["M", "Panneau de manœuvre : ouvrir, fermer"],
	["V", "Silhouettes prédites : afficher, masquer"],
	["E", "Panneau d'environnement (vent, courant) : ouvrir, fermer"],
	["Molette", "Zoom autour du curseur (du navire s'il est suivi)"],
	["+  −", "Zoom autour du centre de la carte"],
	["Bouton droit ou milieu", "Glisser : déplacer la carte"],
	["C", "Suivre le navire, ou vue libre"],
	["Origine", "Vue de toute la zone"],
	["F11", "Plein écran"],
	["F1", "Afficher, masquer cette aide"],
	["Échap", "Masquer cette aide"],
]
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
var _id_environnement_essai := -1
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
	_environnement.client = _client
	(%BoutonAide as Button).pressed.connect(_basculer_aide)
	_remplir_aide()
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
	if _bandeau_alerte.visible:
		var opacite := Conning.opacite_alertes()
		if _bandeau_alerte.modulate.a != opacite:
			_bandeau_alerte.modulate.a = opacite
		_placer_bandeau_alerte()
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

func _unhandled_key_input(event: InputEvent) -> void:
	var touche := event as InputEventKey
	if touche == null or not touche.pressed:
		return
	var traitee := true
	match touche.keycode:
		KEY_F1:
			_basculer_aide()
		KEY_ESCAPE:
			traitee = (%Aide as Control).visible
			(%Aide as Control).visible = false
		KEY_F11:
			var fenetre := get_window()
			fenetre.mode = Window.MODE_WINDOWED if fenetre.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
		KEY_LEFT:
			_commandes.barre_de(-5.0 if touche.shift_pressed else -1.0)
		KEY_RIGHT:
			_commandes.barre_de(5.0 if touche.shift_pressed else 1.0)
		KEY_UP:
			if not touche.echo:
				_commandes.transmetteur(1)
		KEY_DOWN:
			if not touche.echo:
				_commandes.transmetteur(-1)
		KEY_P, KEY_SPACE:
			if not touche.echo:
				_commandes.basculer_pause()
		KEY_C:
			if not touche.echo:
				_carte.basculer_suivi()
		KEY_M:
			if not touche.echo:
				_manoeuvre.basculer()
		KEY_V:
			if not touche.echo:
				_manoeuvre.basculer_prediction()
		KEY_E:
			if not touche.echo:
				_environnement.basculer()
		KEY_HOME:
			_carte.voir_zone()
		KEY_PLUS, KEY_EQUAL, KEY_KP_ADD:
			_carte.zoomer(Carte2D.FACTEUR_ZOOM)
		KEY_MINUS, KEY_KP_SUBTRACT:
			_carte.zoomer(1.0 / Carte2D.FACTEUR_ZOOM)
		_:
			# Chiffres d'abord : sous Windows, la touche 1 du tchèque porte l'étiquette KEY_PLUS. Ensuite
			# l'AZERTY sous Windows : la touche 6/- donne keycode KEY_6, seule l'étiquette vaut KEY_MINUS.
			traitee = _touche_chiffre(touche)
			if not traitee:
				if touche.key_label == KEY_MINUS:
					_carte.zoomer(1.0 / Carte2D.FACTEUR_ZOOM)
					traitee = true
				elif touche.key_label == KEY_PLUS:
					_carte.zoomer(Carte2D.FACTEUR_ZOOM)
					traitee = true
	if traitee:
		get_viewport().set_input_as_handled()


## Chiffres : 0 barre à zéro, 1 à 5 accélération. Rangée du haut (aussi en AZERTY, par la position
## physique de la touche) ou pavé numérique.
func _touche_chiffre(touche: InputEventKey) -> bool:
	var chiffre := -1
	if touche.keycode >= KEY_0 and touche.keycode <= KEY_9:
		chiffre = touche.keycode - KEY_0
	elif touche.keycode >= KEY_KP_0 and touche.keycode <= KEY_KP_9:
		chiffre = touche.keycode - KEY_KP_0
	elif touche.physical_keycode >= KEY_0 and touche.physical_keycode <= KEY_9:
		chiffre = touche.physical_keycode - KEY_0
	if chiffre == 0:
		_commandes.barre_a(0.0)
		return true
	if chiffre >= 1 and chiffre <= Commandes.ACCELERATIONS.size():
		if not touche.echo:
			_commandes.regler_acceleration(Commandes.ACCELERATIONS[chiffre - 1])
		return true
	return false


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
		_indicateur.regler(null, 0.0)
		_afficher_alertes(null)
		(%Heure as Label).text = "--:--:--"
		(%Pause as Control).visible = false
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


func _sur_etat(etat: Protocole.Etat) -> void:
	_compte_etats += 1
	_carte.recevoir_etat(etat)
	var navire := etat.navire(_client.bienvenue.navire_joue) if _client.bienvenue != null else null
	if navire != null:
		_interpolateur.ajouter(navire, etat.heure, etat.pause, etat.acceleration, Time.get_ticks_usec() / 1e6)
		_heure_pose_max = etat.heure + Interpolateur.EXTRAPOLATION_MAX * (0.0 if etat.pause else etat.acceleration)
		_conning.afficher_etat(navire)
	_manoeuvre.afficher_etat(navire)
	_commandes.afficher_etat(etat, navire)
	_environnement.afficher_etat(etat)
	_indicateur.regler(etat.environnement, navire.convergence() if navire != null else 0.0)
	_afficher_alertes(navire)
	(%Heure as Label).text = Unites.texte_heure(etat.heure)
	(%Pause as Control).visible = etat.pause
	(%Acceleration as Label).text = "×%s" % Unites.nombre(etat.acceleration, 0 if is_equal_approx(etat.acceleration, roundf(etat.acceleration)) else 1)
	(%Acceleration as Label).theme_type_variation = &"BadgeDiscret" if is_equal_approx(etat.acceleration, 1.0) else &"Badge"
	(%Acceleration as Control).visible = true
	(%Retard as Control).visible = etat.retard > RETARD_SIGNALE
	(%Retard as Label).text = "Retard du serveur %s s" % Unites.nombre(etat.retard, 1)


func _sur_prediction(_prediction: Protocole.Prediction) -> void:
	_manoeuvre.regler_statut(_statut_prediction())


func _sur_accuse(accuse: Protocole.Accuse) -> void:
	_commandes.recevoir_accuse(accuse)
	_environnement.recevoir_accuse(accuse)
	if accuse.id == _id_ordres_essai:
		print("PHILEAS ordres d'essai accusés (id %d) : barre=%.6f regime=%.6f" % [
			accuse.id, float(accuse.ordres.get("barre", NAN)), float(accuse.ordres.get("regime", NAN))])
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


func _basculer_aide() -> void:
	var aide := %Aide as Control
	aide.visible = not aide.visible


func _remplir_aide() -> void:
	var grille := %GrilleAide as GridContainer
	for ligne: Array in AIDE:
		var touche := Label.new()
		touche.text = str(ligne[0])
		touche.theme_type_variation = &"Touche"
		grille.add_child(touche)
		var role := Label.new()
		role.text = str(ligne[1])
		grille.add_child(role)


# --- Essais et fin -----------------------------------------------------------------------------------

## --ordres-essai : une barre et un régime fixes, envoyés à l'ouverture de la session.
func _envoyer_ordres_essai() -> void:
	if not _arguments.ordres_essai or _description == null or _id_ordres_essai >= 0:
		return
	var regime := 0.5 * _description.regime_max
	if not _description.transmetteur.is_empty():
		regime = _description.transmetteur[floori(_description.transmetteur.size() / 2.0)].regime
	var barre := deg_to_rad(minf(BARRE_ESSAI, rad_to_deg(_description.barre_max)))
	_id_ordres_essai = _client.envoyer_ordres(_description.nom, {"barre": barre, "regime": regime})
	print("PHILEAS ordres d'essai envoyés (id %d) : barre=%.6f regime=%.6f" % [_id_ordres_essai, barre, regime])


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
