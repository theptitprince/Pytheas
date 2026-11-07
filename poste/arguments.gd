# ETDEL © 2026 — arguments de Phileas et du poste instructeur, après « -- » sur la ligne de commande de Godot
#
#   --serveur ADRESSE      adresse du serveur de simulation (127.0.0.1)
#   --port-tcp N           port TCP du serveur (47300)
#   --port-udp N           port UDP attendu (47301) ; le port_udp du message bienvenue fait foi
#   --plein-ecran          démarre en plein écran (0.16.0 : Phileas Vue y démarre d'office)
#   --fenetre              (0.16.0) Phileas Vue en fenêtre, pas en plein écran (essais, captures)
#   --poste NOM            (0.16.0) nom du PC annoncé au serveur (défaut : nom de l'ordinateur) : le poste instructeur
#                          liste les fenêtres par cabine et par PC
#   --numero N             (0.16.0) numéro de la fenêtre sur ce PC (défaut 1 ; plusieurs fenêtres sur un PC : 1, 2…)
#   --application NOM      (0.16.0, essais) application simulée dans le projet ouvert par l'éditeur : vue (Phileas
#                          Vue) ou instruments (Phileas Instruments) ; un exécutable exporté garde la sienne (fonction
#                          personnalisée de son préréglage d'export), que cette option ne change pas
#   --quitter-apres S      essais automatiques : quitte après S s d'horloge, avec une ligne de bilan
#   --ordres-essai         essais automatiques : envoie une barre et un régime fixes à l'ouverture de session
#   --role ROLE            (J6a) rôle de la fenêtre de cabine : tout_en_un (défaut), conning, vue3d ; radar : rôle à
#                          venir ; 0.13.2 : seuls tout_en_un et conning conduisent, vue3d affiche seulement ;
#                          tout_en_un est seule sur son navire ; J7 : sondeur, feux, signaux, vue (onglets du conning),
#                          regroupables en une fenêtre : --role sondeur,feux ; 0.15.1 : ecdis, carte 2D provisoire
#                          (navire propre seul, sans ordre) en attendant l'ECDIS de J18 ; 0.16.0 : vue_conning (vue 3D
#                          et bande d'instruments, conduit), gps, gyro, magnetique, loch, anemometre, clinometre, ais
#                          (onglets d'instruments, regroupables) ; chaque application n'admet que ses rôles (poste.gd) ;
#                          sans --role : tout_en_un dans le projet, vue3d dans Phileas Vue, conning dans Phileas
#                          Instruments
#   --navire NOM           (J6a) navire demandé au serveur (parmi ceux que l'instructeur a attribués à une cabine)
#   --pupitre              (J6a) essais : pupitre vu du haut affiché au départ, sans changer le réglage gardé
#   --accueil              (J6a) écran d'accueil même avec d'autres options (essais, captures)
#   --sans-reglages        (J6a) aucun réglage de l'utilisateur écrit dans user:// (impliqué par --capture)
#   --cle-fichier FICHIER  (J6a, poste instructeur) fichier où le serveur a écrit la clé secrète (première ligne)
#   --environnement-essai  (poste instructeur, essais automatiques) envoie un vent et un courant fixes à l'ouverture
#                          de la session (J6a : la cabine ne règle plus l'environnement)
#   --meteo-essai[=N,P]    (0.15.1, essais) poste instructeur : envoie nuages N et pluie P (0 à 1 ; défaut 0,875 et
#                          0,6) à l'ouverture ; passerelle 3D de la cabine (chantier B) : remplace la météo publiée
#   --seuil-hsq M          seuil d'alarme de la hauteur sous quille, en mètres (J5 ; défaut : 10 % du tirant d'eau,
#                          au moins 1 m, conning.gd)
#   --passerelle           (J12a) démarre sur la passerelle 3D au lieu de la carte
#   --vue POSTE            (J12a) poste de vue de la passerelle : timonerie (défaut), babord, tribord, arriere ;
#                          0.15.1 : plage_avant_babord, plage_avant_tribord, plage_arriere_babord,
#                          plage_arriere_tribord (au bordé ; plage_avant et plage_arriere de J8 : bordé tribord)
#   --regard DEG           (J12a) relèvement relatif du regard au départ (degrés, > 0 sur tribord ; défaut : celui du poste)
#   --site DEG             (J12a) site du regard au départ (degrés, > 0 vers le haut ; défaut 0)
#   --mini-carte           (J12a) mini-carte ouverte au départ
#   --capture FICHIER.png  (J12a) essais : image de la fenêtre écrite à --capture-apres s d'horloge (défaut 8)
#   --capture-apres S      (J12a) essais : instant de la capture
#   --capture-heure H      (J12a) essais : capture à la première image dont l'heure de simulation affichée atteint H s
#                          (rythme des feux) ; remplace --capture-apres
#   --mesure-ips           (J12a) essais : images par seconde (moyenne, minimum par seconde) dans la ligne de bilan
#   --onglet NOM           (J7) onglet du conning au départ : conduite, sondeur, feux, signaux, vue, mouillage, amarrage
#   --feux-essai           (J7) essais : feux de route allumés à l'ouverture de la session (message feux)
#   --vue-essai POSTE[:DEG] (J7) essais : l'onglet Vue envoie ce point de vue (et ce relèvement relatif) au départ
#   --marques-essai LETTRES (0.15.1) essais : marques de jour hissées à l'ouverture de la session (« aucune » : amenées)
#   --pilote-essai MODE[:CAP] (0.15.1) essais : pilote réglé à l'ouverture (« cap:030 », « manuel »)
#   --sans-pupitre         (J12a) essais : pupitre vu du haut masqué au départ, sans changer le réglage gardé
#   --rendu NIVEAU         (J8) niveau de rendu de la vue 3D : compatibilite, standard, eleve (socle/rendu.gd), sans
#                          changer le réglage gardé ; Phileas se relance avec le moteur de Godot du niveau au besoin
#   --relance              (J8) posée par Phileas sur la ligne de commande d'une relance (pas de seconde relance)
#   --reglages-essai[=NIVEAU] (0.15.1) essais : menu « Réglages » du bandeau ouvert au départ (fenêtres à vue 3D) ;
#                          NIVEAU (compatibilite, standard, eleve) : choisi comme par le menu au premier état du navire
#   --champ DEG            (J8) essais : champ de vision de la passerelle au départ (7 : jumelles)
#   --sondeur-essai=VALEUR (0.15.1) essais : sondeur réglé au départ, sans l'enregistrer : quille, surface ou eteint
#                          (les tirants d'eau sont mesurés par le navire, publiés par le serveur) ; forme « = »
#                          seulement (lue aussi par poste/conning/onglet_sondeur.gd)
#   --exercice-essai=SUITE (0.15.2) essais, poste instructeur : actions faites comme par ses boutons et sa carte, à
#                          leur instant (s d'horloge depuis le départ), séparées par des virgules : lancer@T,
#                          pause@T et reprendre@T (bouton Pause/Reprendre), arreter@T,
#                          deplacer:NAVIRE:N:E:CAP[:VITESSE]@T (navire choisi, cap vrai en degrés et vitesse en nœuds
#                          réglés au panneau de déplacement, puis clic sur la carte au point N, E du plan de calcul, m)
#   --acquitter-essai S    (0.15.2) essais, cabine : à S s d'horloge, appui sur le bouton ACQUITTER de l'onglet ouvert
#                          (clic à son centre, comme à la souris) ; le journal du poste dit chaque marche et arrêt du
#                          buzzer (« PHILEAS buzzer : … »)
#   --commande-essai[=BOUTONS]  (0.16.0) essais, fenêtre qui peut conduire : prise de commande au premier état ;
#                          07/11/2026 : BOUTONS, séparés par des virgules (machines, safran_babord, synchro, safran_tribord,
#                          propulseurs, barre), pressés dans cet ordre comme à la souris ; sans BOUTONS : tous les groupes
#   --ecran N              (0.17.0, J9b) écran du PC où s'ouvre la fenêtre (0 : le premier, numérotation de Windows,
#                          celle de DisplayServer), en plein écran sans bordure
#   --panorama SPEC        (0.17.0) vue panoramique : écrans de vue de ce PC, « E:AZ:G:D:B:H » séparés par « ; » :
#                          E écran du PC, AZ azimut de la normale de l'écran (degrés, > 0 sur tribord), G D B H bords
#                          gauche, droit, bas, haut de l'écran vus de l'œil (tangentes, sans dimension), calculés par le
#                          serveur (configuration de cabine) ; le premier est la fenêtre principale
#   --arc-panorama SPEC    (0.17.0) écrans de vue de toute la cabine (même forme) : arc de l'onglet Vue
#   --vue-liee             (0.17.0) vue liée aux autres vues du navire (panoramique sur plusieurs PC : point de vue,
#                          regard et jumelles changent ensemble)
#   --configuration        (0.17.0) écran de cabine piloté par le serveur : la fenêtre se met en plein écran sur son écran
#                          (--ecran, sinon celui où elle s'ouvre), s'annonce, affiche son grand numéro en mode
#                          configuration et prend la place, les rôles, le navire et la vue que l'instructeur lui donne
#                          au configurateur (mode simulation) ; sans --role ni autre option, un exécutable exporté qui
#                          a déjà été écran de cabine le redevient de lui-même (serveur gardé)
# Sans aucun argument, Phileas ouvre son écran d'accueil (adresse du serveur, navire, rôle) : `aucune_option`.
# Forme « --option=valeur » acceptée. Une option inconnue ou mal formée est signalée et ignorée : le
# poste démarre toujours, avec les valeurs par défaut pour ce qui n'a pas pu être lu.
class_name ArgumentsPoste
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
## Postes de vue de --vue (noms de Passerelle3D.POSTES ; la passerelle n'est pas préchargée ici : poste instructeur).
const POSTES_VUE_ESSAI: Array[String] = ["timonerie", "babord", "tribord", "arriere", "plage_avant_babord",
		"plage_avant_tribord", "plage_arriere_babord", "plage_arriere_tribord"]

var serveur := "127.0.0.1"
var port_tcp := Protocole.PORT_TCP_DEFAUT
var port_udp := Protocole.PORT_UDP_DEFAUT
var plein_ecran := false
var fenetre := false                   # 0.16.0 : Phileas Vue en fenêtre
var poste := ""                        # 0.16.0 : nom du PC ("" : celui de l'ordinateur)
var numero := 0                        # 0.16.0 : numéro de la fenêtre sur le PC (0 : défaut du client)
var application := ""                  # 0.16.0, essais : application simulée ("" : celle de l'exécutable)
var quitter_apres := 0.0               # s d'horloge ; 0 : jamais
var ordres_essai := false
var role := Protocole.FENETRE_DEFAUT    # J6a
var role_donne := false                # 0.16.0 : vrai si --role est sur la ligne de commande (et admis)
var navire := ""                       # J6a : "" : le premier navire attribué
var sans_reglages := false             # J6a
var accueil := false                   # J6a
var pupitre := false                   # J6a
var cle_fichier := ""                  # J6a, poste instructeur
var environnement_essai := false       # poste instructeur (essais)
var meteo_essai := false               # 0.15.1 : essais : nuages et pluie
var meteo_essai_valeurs := ""          # 0.15.1 : « N,P » de --meteo-essai=N,P ; "" : valeurs par défaut
## J6a : vrai si la ligne de commande ne porte aucun argument (écran d'accueil de Phileas).
var aucune_option := true
var seuil_hsq := NAN                   # m ; NAN : seuil par défaut du conning
var passerelle := false                # J12a
var vue := "timonerie"                 # J12a : timonerie, babord, tribord… (Passerelle3D.POSTES)
var regard := NAN                      # degrés ; NAN : regard par défaut du poste de vue
var site := 0.0                        # degrés
var mini_carte := false
var capture := ""                      # chemin du PNG ; "" : aucune capture
var capture_apres := 8.0               # s d'horloge
var capture_heure := NAN               # s de simulation ; NAN : capture à capture_apres
var mesure_ips := false
var sans_navire := false               # 0.26.0 : navire joué masqué, pour regarder le décor et le trafic sans ses montants
var sans_pupitre := false
var onglet := ""                       # J7 : onglet du conning au départ ("" : le dernier gardé)
var feux_essai := false                # J7
var vue_essai := ""                    # J7 : « plage_avant » ou « plage_avant:30 » ; "" : aucun
var marques_essai := ""                # 0.15.1 : « BLB », « aucune » ; "" : aucune marque envoyée
var pilote_essai := ""                 # 0.15.1 : « cap:030 » ; "" : pilote non réglé
var rendu := ""                        # J8 : niveau de rendu demandé ("" : le réglage gardé)
var relance := false                   # J8
var reglages_essai := false            # 0.15.1
var reglages_essai_niveau := ""        # 0.15.1 : niveau de --reglages-essai=NIVEAU ; "" : aucun choix
var champ := NAN                       # J8 : degrés ; NAN : champ par défaut
var sondeur_essai := ""                # 0.15.1 : « quille », « surface », « eteint » ; "" : aucun réglage
var exercice_essai := ""               # 0.15.2 : suite d'actions du poste instructeur ("" : aucune)
var acquitter_essai := NAN             # 0.15.2 : s d'horloge de l'appui sur ACQUITTER ; NAN : aucun
var commande_essai := false            # 0.16.0 : prise de commande demandée au départ (essais, captures)
var commande_essai_boutons := PackedStringArray()   # 07/11/2026 : boutons pressés, dans l'ordre ; vide : tous les groupes
## 0.17.0 (J9b) : écran du PC (−1 : celui du système) ; écrans de vue panoramique de ce PC et de toute la cabine
## ({ecran, azimut (rad), gauche, droite, bas, haut}) ; vue liée ; écran de cabine piloté par le serveur.
var ecran := -1
var panorama: Array[Dictionary] = []
var arc_panorama: Array[Dictionary] = []
var vue_liee := false
var configuration := false
## Défauts rencontrés, en clair.
var erreurs := PackedStringArray()


## Lit les arguments utilisateur (OS.get_cmdline_user_args()).
func lire(arguments: PackedStringArray) -> void:
	# J8 : --rendu et --relance (posés par une relance de Phileas) ne comptent pas : l'écran d'accueil reste ouvert.
	aucune_option = true
	var k := 0
	while k < arguments.size():
		if arguments[k] == "--relance" or arguments[k].begins_with("--rendu="):
			k += 1
		elif arguments[k] == "--rendu":
			k += 2
		else:
			aucune_option = false
			break
	var i := 0
	while i < arguments.size():
		var option := arguments[i]
		var valeur := ""
		var valeur_jointe := false
		var egal := option.find("=")
		if option.begins_with("--") and egal > 2:
			valeur = option.substr(egal + 1)
			option = option.substr(0, egal)
			valeur_jointe = true
		i += 1
		match option:
			"--plein-ecran":
				plein_ecran = true
			"--fenetre":
				fenetre = true
			"--commande-essai":
				commande_essai = true
				commande_essai_boutons = valeur.split(",", false)
			"--vue-liee":
				vue_liee = true
			"--configuration":
				configuration = true
			"--ordres-essai":
				ordres_essai = true
			"--sans-reglages":
				sans_reglages = true
			"--environnement-essai":
				environnement_essai = true
			"--meteo-essai":
				meteo_essai = true
				meteo_essai_valeurs = valeur
			"--accueil":
				accueil = true
			"--pupitre":
				pupitre = true
			"--passerelle":
				passerelle = true
			"--mini-carte":
				mini_carte = true
			"--mesure-ips":
				mesure_ips = true
			"--sans-navire":
				sans_navire = true
			"--sans-pupitre":
				sans_pupitre = true
			"--feux-essai":
				feux_essai = true
			"--relance":
				relance = true
			"--sondeur-essai":
				if not valeur_jointe:
					erreurs.append("--sondeur-essai : forme --sondeur-essai=quille|surface|eteint attendue")
				elif not sondeur_essai_valide(valeur):
					erreurs.append("--sondeur-essai : quille, surface ou eteint attendu (reçu « %s »)"
							% valeur)
				else:
					sondeur_essai = valeur
			"--exercice-essai":
				if not valeur_jointe:
					if i >= arguments.size() or arguments[i].begins_with("--"):
						erreurs.append("--exercice-essai : valeur manquante")
						continue
					valeur = arguments[i]
					i += 1
				exercice_essai = valeur.strip_edges()
			"--reglages-essai":
				reglages_essai = true
				if not valeur.is_empty() and valeur not in ["compatibilite", "standard", "eleve"]:
					erreurs.append("--reglages-essai : compatibilite, standard ou eleve attendu (reçu « %s »)" % valeur)
				else:
					reglages_essai_niveau = valeur
			"--serveur", "--port-tcp", "--port-udp", "--quitter-apres", "--seuil-hsq", "--vue", "--regard", "--site", \
					"--capture", "--capture-apres", "--capture-heure", "--role", "--navire", "--cle-fichier", "--onglet", 					"--vue-essai", "--rendu", "--champ", "--marques-essai", "--pilote-essai", "--acquitter-essai", \
					"--poste", "--numero", "--application", "--ecran", "--panorama", "--arc-panorama":
				if not valeur_jointe:
					if i >= arguments.size() or arguments[i].begins_with("--"):
						erreurs.append("%s : valeur manquante" % option)
						continue
					valeur = arguments[i]
					i += 1
				_appliquer(option, valeur.strip_edges())
			_:
				erreurs.append("option inconnue : %s" % option)


func _appliquer(option: String, valeur: String) -> void:
	match option:
		"--serveur":
			if valeur.is_empty():
				erreurs.append("--serveur : adresse vide")
			else:
				serveur = valeur
		"--port-tcp", "--port-udp":
			if not valeur.is_valid_int() or valeur.to_int() < 1 or valeur.to_int() > 65535:
				erreurs.append("%s : port entier de 1 à 65535 attendu (reçu « %s »)" % [option, valeur])
			elif option == "--port-tcp":
				port_tcp = valeur.to_int()
			else:
				port_udp = valeur.to_int()
		"--poste":
			if valeur.is_empty():
				erreurs.append("--poste : nom vide")
			else:
				poste = valeur
		"--numero":
			if not valeur.is_valid_int() or valeur.to_int() < 1 or valeur.to_int() > 99:
				erreurs.append("--numero : entier de 1 à 99 attendu (reçu « %s »)" % valeur)
			else:
				numero = valeur.to_int()
		"--ecran":
			if not valeur.is_valid_int() or valeur.to_int() < 0 or valeur.to_int() > 15:
				erreurs.append("--ecran : entier de 0 à 15 attendu (reçu « %s »)" % valeur)
			else:
				ecran = valeur.to_int()
		"--panorama", "--arc-panorama":
			var lus := lire_panorama(valeur)
			if lus.is_empty():
				erreurs.append("%s : « E:AZ:G:D:B:H » séparés par « ; » attendus (reçu « %s »)" % [option, valeur])
			elif option == "--panorama":
				panorama = lus
			else:
				arc_panorama = lus
		"--application":
			if valeur not in ["vue", "instruments"]:
				erreurs.append("--application : vue ou instruments attendu (reçu « %s »)" % valeur)
			else:
				application = valeur
		"--acquitter-essai":
			if not valeur.is_valid_float() or valeur.to_float() < 0.0:
				erreurs.append("--acquitter-essai : instant en secondes attendu (reçu « %s »)" % valeur)
			else:
				acquitter_essai = valeur.to_float()
		"--seuil-hsq":
			if not valeur.is_valid_float() or valeur.to_float() <= 0.0:
				erreurs.append("--seuil-hsq : hauteur positive en mètres attendue (reçu « %s »)" % valeur)
			else:
				seuil_hsq = valeur.to_float()
		"--vue":
			# 0.15.1 : points au bordé des plages ; les anciens points dans l'axe donnent le bordé tribord.
			var nom: String = Protocole.POSTES_VUE_ANCIENS.get(valeur, valeur)
			if nom not in POSTES_VUE_ESSAI:
				erreurs.append("--vue : %s attendu (reçu « %s »)" % [", ".join(POSTES_VUE_ESSAI), valeur])
			else:
				vue = nom
		"--regard", "--site":
			if not valeur.is_valid_float():
				erreurs.append("%s : angle en degrés attendu (reçu « %s »)" % [option, valeur])
			elif option == "--regard":
				regard = valeur.to_float()
			else:
				site = valeur.to_float()
		"--capture":
			if not valeur.to_lower().ends_with(".png"):
				erreurs.append("--capture : fichier .png attendu (reçu « %s »)" % valeur)
			else:
				capture = valeur
				sans_reglages = true
		"--role":
			var connus := true
			for partie in Protocole.roles_fenetre(valeur):
				connus = connus and Protocole.FENETRES.has(partie)
			if not connus or valeur.is_empty():
				erreurs.append("--role : %s attendu, ou des rôles d'onglets séparés par « , » (reçu « %s »)" % [
						", ".join(Protocole.FENETRES), valeur])
			elif not Protocole.motif_fenetre(valeur).is_empty():
				erreurs.append("--role : " + Protocole.motif_fenetre(valeur))
			else:
				role = valeur
				role_donne = true
		"--onglet":
			onglet = valeur
		"--vue-essai":
			vue_essai = valeur
		"--marques-essai":
			if valeur != "aucune" and (valeur.is_empty() or not Protocole.marques_valides(valeur)):
				erreurs.append("--marques-essai : lettres parmi %s (%d au plus) ou « aucune » attendues (reçu « %s »)"
						% [Protocole.LETTRES_MARQUES, Protocole.MARQUES_MAX, valeur])
			else:
				marques_essai = valeur
		"--pilote-essai":
			if not Protocole.MODES_PILOTE.has(valeur.split(":")[0]):
				erreurs.append("--pilote-essai : %s attendu, suivi de « :CAP » (reçu « %s »)" % [
						", ".join(Protocole.MODES_PILOTE), valeur])
			else:
				pilote_essai = valeur
		"--champ":
			if not valeur.is_valid_float() or valeur.to_float() <= 0.0:
				erreurs.append("--champ : angle positif en degrés attendu (reçu « %s »)" % valeur)
			else:
				champ = valeur.to_float()
		"--rendu":
			if valeur not in ["compatibilite", "standard", "eleve", "forward_plus"]:
				erreurs.append("--rendu : compatibilite, standard ou eleve attendu (reçu « %s »)" % valeur)
			else:
				rendu = "standard" if valeur == "forward_plus" else valeur
		"--navire":
			if valeur.is_empty():
				erreurs.append("--navire : nom vide")
			else:
				navire = valeur
		"--cle-fichier":
			if valeur.is_empty():
				erreurs.append("--cle-fichier : chemin vide")
			else:
				cle_fichier = valeur
		"--capture-heure":
			if not valeur.is_valid_float() or valeur.to_float() < 0.0:
				erreurs.append("--capture-heure : heure de simulation en secondes attendue (reçu « %s »)" % valeur)
			else:
				capture_heure = valeur.to_float()
		"--capture-apres":
			if not valeur.is_valid_float() or valeur.to_float() <= 0.0:
				erreurs.append("--capture-apres : durée positive en secondes attendue (reçu « %s »)" % valeur)
			else:
				capture_apres = valeur.to_float()
		"--quitter-apres":
			if not valeur.is_valid_float() or valeur.to_float() <= 0.0:
				erreurs.append("--quitter-apres : durée positive en secondes attendue (reçu « %s »)" % valeur)
			else:
				quitter_apres = valeur.to_float()


## 0.17.0 : écrans de vue de --panorama (« E:AZ:G:D:B:H;… ») : [{ecran (entier), azimut (rad), gauche, droite, bas,
## haut (tangentes)}] ; [] si la valeur est mal formée (écran entier ≥ 0, gauche < droite, bas < haut).
static func lire_panorama(valeur: String) -> Array[Dictionary]:
	var resultat: Array[Dictionary] = []
	for morceau in valeur.split(";", false):
		var champs := morceau.strip_edges().split(":")
		if champs.size() != 6 or not champs[0].is_valid_int() or champs[0].to_int() < 0:
			return []
		for k in range(1, 6):
			if not champs[k].is_valid_float():
				return []
		var ecran_vue := {"ecran": champs[0].to_int(), "azimut": deg_to_rad(champs[1].to_float()),
				"gauche": champs[2].to_float(), "droite": champs[3].to_float(), "bas": champs[4].to_float(),
				"haut": champs[5].to_float()}
		if ecran_vue["gauche"] >= ecran_vue["droite"] or ecran_vue["bas"] >= ecran_vue["haut"]:
			return []
		resultat.append(ecran_vue)
	return resultat


## 0.17.0 : forme --panorama d'écrans de vue ({ecran, azimut (rad), gauche, droite, bas, haut}) : réciproque de
## lire_panorama (azimut en degrés à 1e-4 près, tangentes à 1e-5 près).
static func ecrire_panorama(ecrans: Array) -> String:
	var morceaux := PackedStringArray()
	for e: Dictionary in ecrans:
		morceaux.append("%d:%.4f:%.5f:%.5f:%.5f:%.5f" % [int(e.get("ecran", 0)), rad_to_deg(float(e["azimut"])),
				float(e["gauche"]), float(e["droite"]), float(e["bas"]), float(e["haut"])])
	return ";".join(morceaux)


## 0.15.1 : valeur de --sondeur-essai : « quille », « surface » ou « eteint » (plus de tirant d'eau saisi : il est
## mesuré par le navire et publié par le serveur, navires[].tirants).
static func sondeur_essai_valide(valeur: String) -> bool:
	return valeur in ["quille", "eteint", "surface"]


## J6a : clé secrète de l'instructeur, première ligne du fichier --cle-fichier (espaces retirés) ; "" si elle n'a pas
## pu être lue (le motif est ajouté aux erreurs).
func lire_cle() -> String:
	if cle_fichier.is_empty():
		erreurs.append("--cle-fichier absent : le serveur refusera le rôle instructeur")
		return ""
	var fichier := FileAccess.open(cle_fichier, FileAccess.READ)
	if fichier == null:
		erreurs.append("--cle-fichier %s illisible (erreur %d)" % [cle_fichier, FileAccess.get_open_error()])
		return ""
	var cle := fichier.get_line().strip_edges()
	if cle.is_empty():
		erreurs.append("--cle-fichier %s : clé vide" % cle_fichier)
	return cle
