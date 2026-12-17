# ETDEL © 2026 — scène principale de Phileas : fenêtre de cabine élève (tout-en-un, ECDIS, conning ou vue 3D)
#
# J6a (0.13.0) : Phileas est la cabine élève seulement : conduite (barre, machines, propulseurs) et affichage. La
# pause, l'accélération, l'environnement et la préparation de l'exercice appartiennent au poste instructeur
# (instructeur/instructeur.tscn), ouvert par le serveur ; le panneau E et le choix du scénario sont retirés.
# Rôle de la fenêtre (--role ; écran d'accueil sans option) : tout_en_un (défaut, disposition ci-dessous), conning
# (0.13.1, demande d'ETDEL : le pupitre en grand au centre, le conning à droite, sans le panneau de commandes), vue3d
# (passerelle 3D, pupitre vu du haut par Tab, mini-carte F4) ; radar (J20) : écran radar à la manière du BridgeMaster E
# (poste/radar/ecran_radar.gd, vidéo brute du serveur en UDP), aucun ordre au navire ; ecdis (J18, application Phileas
# ECDIS) : écran ECDIS à la manière du VisionMaster FT, voir plus bas. Le navire suivi est celui que le serveur attribue à la session (bienvenue, salle, accusé
# d'un message cabine) : --navire, sinon le premier navire attribué à une cabine ; plusieurs fenêtres peuvent suivre
# le même navire (le serveur applique leurs ordres dans l'ordre d'arrivée).
# 0.15.1 (décision d'ETDEL : « dans la vue passerelle, Tab n'a aucun intérêt ») : la fenêtre vue 3D n'a plus de
# pupitre (Tab sans effet, pupitre jamais affiché, retiré de l'aide F1 et de la table des touches F2 de ce rôle) ; la
# tout-en-un garde le sien.
# 0.13.2 (décisions d'ETDEL) : seules les fenêtres tout-en-un et conning donnent des ordres (role_conduit) ; la vue 3D
# affiche seulement : touches de conduite sans effet, pupitre (Tab) en lecture seule, marqué « AFFICHAGE », clics et
# molette sans effet ; sondeur : rôle à venir (J7), comme l'ECDIS et le radar. Une fenêtre tout-en-un est seule sur
# son navire : un refus du serveur (bonjour, ou message cabine de l'écran d'accueil) est affiché en clair, sur le
# message de connexion ou sur l'écran d'accueil rouvert. L'écran d'accueil se présente sans navire (la session n'en
# occupe aucun) et envoie navire et rôle par le message cabine. Navire libéré par l'instructeur : le serveur remet ses
# ordres à zéro, et les valeurs voulues de la fenêtre aussi, au même état publié (pas de saut au premier ordre). Bandeau : état de l'exercice
# (préparation, en cours, pause) ; commandes actives seulement exercice en cours, navire non figé ; navire figé :
# bandeau rouge avec la cause, jusqu'à sa libération par l'instructeur ; aucun navire attribué : message d'attente.
#
# Disposition tout-en-un : bandeau en haut (connexion, exercice, réception des états, retard, heure de simulation,
# touches, aide), carte à gauche (l'essentiel de l'écran), panneau repliable de manœuvre (onglet, touche M ; vitesses
# et réglages du prédicteur), panneau à droite : conning puis commandes. Indicateur du vent et du courant en vigueur dans le coin haut droit
# de la carte ; carte étroite (0.6.0, panneaux M et E ouverts dans une petite fenêtre) : indicateur descendu sous la
# flèche du Nord (centré si la carte est moins large que lui), mentions de source sur toute la largeur au-dessus de
# l'échelle. Le poste ne calcule rien (§ 3) : il affiche les états publiés par le serveur et lui transmet les ordres
# et les réglages d'environnement. Seule exception (J4, décision d'ETDEL) : le prédicteur ECDIS, symbole cinématique
# d'affichage tracé par la carte (silhouettes et vecteur courbe à vitesse fond, dérive et ROT constants, réglés au
# panneau de manœuvre ; touche V pour les silhouettes).
# Sans serveur, il le dit en clair et réessaie toutes les 2 s ; rien ne gèle.
# Clavier : tout le poste, aucun contrôle ne prend le focus ; table des touches reconfigurable
# (entrees/touches.gd, fenêtre de réglage entrees/fenetre_touches.gd ouverte par F2 ou le bouton « Touches ») :
# lettres et chiffres à leur position sur le clavier, affichés selon sa disposition (AZERTY, QWERTY) ; l'aide F1
# (lignes AIDE) donne les touches en vigueur, comme les rappels des panneaux. Échap ferme l'aide.
# Navire à plusieurs lignes d'arbres ou à propulseur (0.5.0) : leviers par ligne et propulseur au panneau de
# commandes, au conning et au pupitre vu du haut (incrustation sur la carte, masquée par défaut, Tab) ; un navire
# sans hélice nommée ni propulseur garde le poste de la 0.4.0. Pas variable, barres séparées, plusieurs propulseurs
# (0.6.0) : leviers de pas et drapeaux, un safran par cadran ; actions de la table sans touche par défaut pour chaque
# safran et chaque drapeau. J6a (demande d'ETDEL) : propulseurs d'étrave à commande commune (G H B : ordre commun ;
# N : nombre de propulseurs en service), plus aucune commande d'un propulseur seul.
# Canevas non étiré (0.6.0) : textes et panneaux gardent leur taille quand la fenêtre change, la carte prend la place
# gagnée ; échelle du texte réglable (Ctrl + + et Ctrl + − par défaut, Ctrl + 0 : celle de l'écran), gardée dans
# user://affichage.cfg (socle/echelle_texte.gd), annoncée par une notification.
# Arguments : poste/arguments.gd. Avec --quitter-apres S, le poste quitte après S s d'horloge en
# écrivant sur la sortie standard la ligne de bilan (contrat J1b § 3.6, complétée en 0.4.0) :
#   PHILEAS bilan connecte=<true|false> etats=<n> zone=<true|false> navires=<true|false> dernier_pas=<n> erreurs=<n>
# (« predictions=<n> », de la 0.4.0 à la 0.6.0, a disparu avec le message prediction en J4).
# connecte, zone, navires : session en cours au moment du bilan ; etats : états acceptés depuis le
# démarrage ; dernier_pas : −1 sans état ; erreurs : messages illisibles, erreurs et refus du serveur.
# Le journal du poste (sortie standard) préfixe chaque ligne par « PHILEAS ».
# J7 (0.14.0) : conning à onglets (poste/conning/conning_onglets.gd : Conduite, Sondeur, Feux, Signaux, Vue,
# Mouillage et Amarrage à venir), thème sombre (0.15.1 : seul thème, décision d'ETDEL). Fenêtre conning : le conning occupe toute la fenêtre (le
# pupitre dans l'onglet Conduite) ; rôles d'onglets (feux, signaux, vue, appareils) seuls ou regroupés (« fe700,feux ») :
# leurs onglets, en pleine fenêtre ; tout-en-un : carte et panneau gardés (le panneau ne défile pas à 1 600 × 900 :
# des cadrans n'y seraient pas lisibles), une barre d'onglets compacte en tête du panneau, au-dessus du conning en
# texte, et l'onglet choisi s'ouvre en grand en incrustation sur la carte (Conduite sans pupitre : les commandes restent
# dans le panneau, le pupitre par Tab) ; un second appui sur l'onglet referme l'incrustation. Sons
# (poste/conning/sons.gd) : sifflets relayés par le serveur (message son), joués atténués selon la distance, et bip
# d'alarme du sondeur. Vue 3D : le message vue relayé par le serveur (onglet Vue d'une autre fenêtre du navire) change
# son point de vue, son regard et son champ ; dans la tout-en-un, l'onglet Vue pilote sa propre passerelle 3D.
# 0.15.1 : onglet Pilote auto (rôle de fenêtre pilote, regroupable ; message pilote, état du pilote reçu par
# etat_pilote ou l'accusé) ; marques de jour envoyées par l'onglet Feux (message marques).
# J18, fenêtre ECDIS (règle 4 : la cabine lit le monde comme un vrai navire) : écran ECDIS (poste/ecdis/ecran_ecdis.gd)
# sur toute la carte, à la place de la carte 2D provisoire de la 0.15.1 (plus dessinée dans ce rôle) : cartes S-57 du
# paquet de la zone (client.vouloir_cartes_s57), navire propre tel que le donnent ses instruments (etat_carte_mesure),
# pose interpolée ; ni autres navires, ni vent et courant de l'exercice, ni panneau de manœuvre, ni anémomètre ; aucun
# ordre, ni pupitre ni panneau de droite.
# 0.15.1 (demande d'ETDEL) : la pause publiée s'affiche dans le bandeau du haut de toutes les fenêtres de cabine, par
# un badge « PAUSE » à côté de l'état de l'exercice (navire figé compris).
# 0.15.2 (remarque d'ETDEL : en pause ou navire figé, à 1600 px et 125 %, le bandeau débordait) : le bandeau tient dans
# 1280 px logiques dans tous les états (socle/bandeau_souple.gd) : badge PAUSE, heure et boutons entiers ; état de
# l'exercice (ou du navire figé), connexion, retard et réception à la largeur de leur texte tant qu'il y a la place,
# dans cet ordre, coupés sinon (texte entier en infobulle) ; espacement ramené de 12 à 8 px.
# 0.15.1, réglages de la cabine (demande d'ETDEL : « je n'ai pas vu dans la cabine où régler le niveau de détail ») :
# bouton « Réglages » du bandeau (fenêtres à vue 3D : tout-en-un, vue 3D), menu du niveau de rendu de la vue 3D
# (socle/rendu.gd), gardé dans user://rendu.cfg sauf --sans-reglages ; même moteur (standard ↔ élevé) : appliqué tout
# de suite ; autre moteur (Compatibility ↔ Forward+) : la fenêtre le dit, se relance au même rôle, sur le même navire,
# au même serveur et aux mêmes ports (Rendu.arguments_cabine), et quitte avec Rendu.CODE_SORTIE_RELANCE.
# Passerelle 3D (J12a, poste/passerelle_3d.gd) : touche F3 par défaut (table des touches, réglable par F2), la vue
# de la passerelle prend la place de la carte, sous les mêmes incrustations (indicateur du vent, bandeau d'alerte,
# notifications, mentions de source, pupitre vu du haut par Tab, masqué par défaut) ; mini-carte ECDIS en
# incrustation (F4) : une seconde carte_2d, la même que la vue 2D, fermée par défaut ; postes de vue F5 (aileron
# bâbord), F6 (timonerie), F7 (aileron tribord) ; regard : Suppr et Pg suiv (gauche, droite), Pg préc et Inser (haut,
# bas), Fin (direction par défaut du poste), souris (glisser), molette (jumelles). Le conning et les panneaux restent.
# Options --passerelle, --vue, --regard, --site, --mini-carte (arguments.gd) ; --capture FICHIER.png écrit l'image de
# la fenêtre à --capture-apres s (vérifications visuelles) ; --mesure-ips écrit les images par seconde au départ.
# 0.16.0 (J9a, consigne § 1, 3 et 4) : deux applications exportées du même projet (poste/applications.gd) : Phileas Vue
# (vue3d, vue_conning et la tout-en-un, outil d'essai signalé « OUTIL D'ESSAI » dans le bandeau ; 0.31.0 : en fenêtre,
# plein écran selon la place de cabine, F11 ; relancé sans option, il reprend le serveur, le navire et le rôle de son
# dernier embarquement) et Phileas Instruments (conning, onglets, instruments ; aucune 3D ; J18 : l'ECDIS dans Phileas
# ECDIS ; J20 : le radar dans Phileas Radar) ; chacune ne
# prend que ses rôles. La vue 3D (passerelle_3d.gd, vue3d/, navires3d/, mer) n'est plus préchargée : chargée à la
# demande (load) par les rôles qui l'affichent. Identifiant de la fenêtre : --poste (nom du PC) et --numero, annoncés au
# bonjour par le client. Rôle vue_conning (un écran) : vue 3D en haut, bande d'instruments à onglets en bas (le conning
# à onglets, sa hauteur réglable à la poignée, BANDE_DEFAUT de la fenêtre par défaut, gardée), qui conduit. Trois flux
# du serveur (contrat J9a § 4) : « etat » (vérité : tout-en-un, mode labo) sert à tout ; « monde » (vues) à la vue 3D et
# à la pose ; « instruments » (navire de la cabine : commandes, alarmes et mesures, champs NAN sans instrument) aux
# onglets, aux commandes et à l'ECDIS. Le poste branche les Callables du conning (afficheurs, AIS, prise de
# commande) ; 07/11/2026 : commande par groupe d'organes (commandes.gd, pupitre.gd) ; fenêtre spectatrice, pour le pilote seulement (ne tient pas tous les safrans, EtatNavire.aux_commandes posé par le client) :
# touches de conduite et pilote sans envoi. « On joue le vrai » : indicateur du vent et du courant de l'exercice et
# mini-carte (positions de vérité) dans la tout-en-un seulement ; ECDIS : navire
# propre tel que le donnent ses instruments (etat_carte_mesure : position GPS, cap gyro, vitesses du GPS), carte vide
# sans GPS.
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
const Accueil := preload("res://poste/accueil.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const Rendu := preload("res://socle/rendu.gd")
const IndicateurEnvironnement := preload("res://poste/indicateur_environnement.gd")
const Pupitre := preload("res://poste/pupitre.gd")
const TableTouches := preload("res://entrees/touches.gd")
const FenetreTouches := preload("res://entrees/fenetre_touches.gd")
const EchelleTexte := preload("res://socle/echelle_texte.gd")
const Android := preload("res://socle/android.gd")
## 0.17.0 (J9b) : écran de cabine piloté par le serveur (grand numéro en mode configuration, identité de l'écran).
const EcranConfiguration := preload("res://poste/ecran_configuration.gd")
const BandeauSouple := preload("res://socle/bandeau_souple.gd")
## 0.15.2 : planchers (px) des libellés souples du bandeau : état de l'exercice, connexion, retard, réception, scénario.
const PLANCHERS_BANDEAU: Array[float] = [140.0, 120.0, 80.0, 80.0, 0.0]
## 0.17.0 : planchers du bandeau sur téléphone et tablette (360 dp de large au moins).
const PLANCHERS_BANDEAU_MOBILE: Array[float] = [96.0, 48.0, 40.0, 0.0, 0.0]
## 0.16.0 : vue 3D chargée à la demande (load), jamais préchargée : Phileas Instruments ne l'embarque pas.
const CHEMIN_PASSERELLE := "res://poste/passerelle_3d.gd"
const CHEMIN_CADRE_MINI_CARTE := "res://poste/vue3d/cadre_mini_carte.gd"
const PostesVue := preload("res://socle/postes_vue.gd")
const Panorama := preload("res://socle/panorama.gd")
const Applications := preload("res://poste/applications.gd")
const PERIODE_VUE_PUBLIEE := 0.25            # s : 0.15.1, point de vue publié au plus 4 fois par seconde
const PlanPostes := preload("res://poste/plan_postes.gd")
## 0.21.0 (J11c) : carte des cabines en tuiles (grandes zones) chargées autour du navire et dans la vue.
const CarteTuilesPoste := preload("res://poste/carte_tuiles.gd")
## 0.16.0 : bande d'instruments de la fenêtre vue_conning : part de la hauteur de la fenêtre (défaut et bornes, choix
## d'affichage d'après les références d'ETDEL : docs/references_visuelles/poste_vue_avec_bande_conning_en_bas.webp,
## postes_vue_bande_conning_en_serie.png), poignée de réglage (px).
const BANDE_DEFAUT := 0.3
const BANDE_MIN := 0.2
const BANDE_MAX := 0.6
const HAUTEUR_POIGNEE := 6.0
## 0.16.0 : hauteur de la bande gardée (réglage local).
static var fichier_bande := "user://vue_conning.cfg"
const ConningOnglets := preload("res://poste/conning/conning_onglets.gd")
const Sons := preload("res://poste/conning/sons.gd")
const Palette := preload("res://poste/conning/palette.gd")
const OngletSignaux := preload("res://poste/conning/onglet_signaux.gd")
## J18 : écran ECDIS (rôle ecdis), sans 3D.
const EcranEcdis := preload("res://poste/ecdis/ecran_ecdis.gd")
## J20 (0.39.0) : écran radar (rôle radar), sans 3D.
const EcranRadar := preload("res://poste/radar/ecran_radar.gd")

## Lignes de l'aide F1 : actions de la table des touches (touches en vigueur : toutes pour une action seule, la
## première de chacune pour un groupe ; « — » sans touche) ou geste fixe, rôle, et condition éventuelle : "une" pour
## un navire à une ligne d'arbres, "lignes" pour plusieurs, "drapeaux" pour des lignes qui se mettent en drapeau,
## "safrans" pour des safrans commandés un à un, "propulseur" avec un seul propulseur d'étrave commandé,
## "propulseurs" avec plusieurs. Un
## quatrième élément vrai (groupes d'actions sans touche par défaut, que l'utilisateur peut ne régler qu'en partie)
## écrit « — » à la place de chaque action sans touche du groupe, au lieu de la sauter : la place d'une touche désigne
## toujours la même action (« —  F6 » : drapeau tribord).
const AIDE := [
	[["barre_babord_1", "barre_tribord_1"], "Barre : 1° vers bâbord, vers tribord"],
	[["barre_babord_5", "barre_tribord_5"], "Barre : 5°"],
	[["barre_zero"], "Barre à zéro"],
	[["safran_babord_babord", "safran_babord_tribord", "safran_tribord_babord", "safran_tribord_tribord"],
		"Safran bâbord seul, tribord seul : 1° vers bâbord, vers tribord", "safrans", true],
	[["safrans_synchro"], "Safrans : synchro ou chacun le sien (SYNCHRO)", "safrans", true],
	[["transmetteurs_plus", "transmetteurs_moins"], "Transmetteur : position voisine", "une"],
	[["transmetteurs_plus", "transmetteurs_moins"], "Leviers, toutes les lignes : 1 % en avant, en arrière (tenir)",
		"lignes"],
	[["transmetteur_babord_plus", "transmetteur_babord_moins"], "Levier bâbord : 1 % en avant, en arrière", "lignes"],
	[["transmetteur_tribord_plus", "transmetteur_tribord_moins"], "Levier tribord : 1 % en avant, en arrière",
		"lignes"],
	[["drapeau_babord", "drapeau_tribord"], "Ligne bâbord, tribord : mise en drapeau, ou embrayage", "drapeaux", true],
	[["propulseur_babord", "propulseur_tribord", "propulseur_zero"],
		"Propulseur d'étrave : 10 % vers bâbord, vers tribord ; zéro", "propulseur"],
	[["propulseur_babord", "propulseur_tribord", "propulseur_zero"],
		"Propulseurs d'étrave (ordre commun) : 10 % vers bâbord, vers tribord ; zéro", "propulseurs"],
	[["propulseurs_en_service"], "Propulseurs d'étrave en service : combinaison suivante", "propulseurs"],
	[["panneau_manoeuvre"], "Panneau de manœuvre : ouvrir, fermer"],
	[["silhouettes"], "Silhouettes du prédicteur : afficher, masquer"],
	[["pupitre"], "Pupitre vu du haut (leviers, barre) : afficher, masquer"],
	[["passerelle"], "Passerelle 3D ou carte"],
	[["mini_carte"], "Passerelle 3D : mini-carte en incrustation, ouvrir, fermer"],
	[["poste_babord", "poste_timonerie", "poste_tribord", "poste_arriere"],
		"Passerelle 3D : aileron bâbord, timonerie, aileron tribord, arrière de la passerelle"],
	[["yeux_avant", "yeux_arriere"], "Passerelle 3D, timonerie : s'avancer vers les vitres, reculer (touche de la "
			+ "timonerie : retour à la place de l'officier)"],
	[["poste_suivant", "poste_precedent"], "Passerelle 3D : point de vue suivant, précédent (regard gardé par point)"],
	[["regard_gauche", "regard_droite", "regard_haut", "regard_bas", "regard_defaut"],
		"Passerelle 3D : regard à gauche, à droite, en haut, en bas ; droit devant"],
	[["champ_defaut"], "Passerelle 3D : champ de vision par défaut"],
	[["navire_masque"], "Passerelle 3D : masquer le navire, pour voir le décor et le trafic"],
	["Clic sur le plan des points de vue", "Passerelle 3D : se placer à ce point (plan toujours affiché, en bas à gauche)"],
	["Bouton droit tenu, molette (passerelle 3D)", "Tourner le regard ; jumelles (champ de vision)"],
	["Molette", "Zoom autour du curseur (du navire s'il est suivi)"],
	["Molette sur une commande", "La régler (panneau, pupitre) : vers le haut, barre et propulseur vers tribord, "
			+ "machine en avant (levier d'un ferry : 1 %) ; Maj : barre de 5°"],
	[["zoom_plus", "zoom_moins"], "Zoom autour du centre de la carte"],
	["Bouton droit ou milieu", "Glisser : déplacer la carte"],
	[["suivre"], "Suivre le navire, ou vue libre"],
	[["voir_zone"], "Vue de toute la zone"],
	[["plein_ecran"], "Plein écran"],
	[["texte_plus", "texte_moins", "texte_ecran"], "Échelle du texte : plus grande, plus petite ; celle de l'écran"],
	["Bouton « Réglages » du bandeau", "Rendu de la vue 3D : compatibilité, standard, élevé (la fenêtre redémarre "
			+ "d'elle-même si le moteur de rendu change)", "rendu"],
	[["touches"], "Réglage des touches"],
	[["aide"], "Afficher, masquer cette aide"],
	["Échap", "Masquer cette aide"],
]
## J6a : actions de la table qui donnent un ordre au navire (0.13.2 : sans effet hors des fenêtres tout-en-un et
## conning).
const PREFIXES_ORDRES: Array[String] = ["barre_", "transmetteur", "propulseur", "safran_", "drapeau_"]
const DUREE_NOTIFICATION := 6.0        # s
const HAUT_BANDEAU_ALERTE := 14.0      # px du haut de la carte (poste.tscn) quand il ne coupe pas l'indicateur
const ECART_BANDEAU_ALERTE := 8.0      # px entre le bandeau d'alerte et l'indicateur de vent et de courant
const ETATS_ABSENTS := 2.0             # s sans état en session (au moins 3 périodes de publication) : signalé
const RETARD_SIGNALE := 0.5            # s de simulation de retard du serveur : signalé dans le bandeau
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
## Poste exporté (Phileas-Vue.exe, Phileas-Instruments.exe) : la marche à suivre sans serveur en dépend.
var version_exportee := OS.has_feature("template")
## 0.16.0 : application de cette fenêtre (Applications.VUE, INSTRUMENTS ; COMPLETE dans le projet).
var application := Applications.COMPLETE

@onready var _client: ClientPytheas = %Client
@onready var _carte: Carte2D = %Carte
@onready var _conning: Conning = %Conning
@onready var _commandes: Commandes = %Commandes
@onready var _manoeuvre: Manoeuvre = %Manoeuvre
@onready var _indicateur: IndicateurEnvironnement = %IndicateurEnvironnement
@onready var _bandeau_alerte: PanelContainer = %BandeauAlerte
@onready var _pupitre: Pupitre = %Pupitre
## J7 : conning à onglets (créé au besoin), incrustation des onglets sur la carte (tout-en-un), sons de la cabine.
var _onglets: ConningOnglets = null
var _incrustation: ColorRect = null
var _sons: Sons = null
var _ecdis: EcranEcdis = null         # J18 : écran ECDIS sur la carte (créé au besoin)
var _radar: EcranRadar = null         # J20 : écran radar sur la carte (créé au besoin)
var _badge_pause: Label                # 0.15.1 : « PAUSE » dans le bandeau
var _badge_verite: Label               # « VÉRITÉ » dans le bandeau : flux etat reçu (serveur en mode labo)
## 0.18.0 : identifiant de l'article « Modèles 3D téléchargés » du menu « Réglages ».
const ID_MODELES_TIERS := 110
const ID_A_PROPOS := 111
## Mention courte de la carte (la vue 3D n'en porte aucune).
const MENTION_CARTE := "Ne pas utiliser pour la navigation"
## 0.15.1 : bouton « Réglages » du bandeau et son menu (niveau de rendu de la vue 3D).
var _bouton_reglages: MenuButton
var _mentions_zone := PackedStringArray()   # sources de la zone, pour « À propos »
## 0.15.1, essais : faux : une relance choisie dans « Réglages » est seulement notée (derniere_relance), sans nouveau
## processus ni fin de la fenêtre ; permission_relance : relance permise (défaut : Rendu.relance_cabine_permise).
var relance_effective := true
var permission_relance := func() -> bool: return Rendu.relance_cabine_permise(OS.get_cmdline_user_args())
## 0.15.1 : arguments de Phileas de la dernière relance demandée par « Réglages » (vide : aucune).
var derniere_relance := PackedStringArray()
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
## J6a : salle (état de l'exercice), navire suivi par cette fenêtre, rôle de la fenêtre, écran d'accueil.
var _salle: Protocole.Salle = null
var _navire_lie := "-"                  # "-" : aucun encore lié ; "" : aucun navire attribué à la session
var _choix_envoye := ""                 # navire demandé par un message cabine pas encore accusé
var _cabine_suivie := ""                # cabine du dernier navire suivi : reprise si son navire change de nom
var _navire_refuse := ""                # 0.13.2 : navire dont le choix automatique a été refusé (pas redemandé)
var _motif_refus := ""                  # 0.13.2 : motif du dernier refus d'un choix de navire (message d'attente)
var _par_accueil := false               # 0.13.2 : fenêtre embarquée par l'écran d'accueil (rouvert sur un refus)
var role := Protocole.FENETRE_TOUT_EN_UN
## 0.15.1 : point de vue de la passerelle 3D publié (ou reçu) en dernier : [poste du protocole, regard, site, champ en
## degrés au dixième] ; vide : pas encore relevé. La fenêtre vue 3D (et la tout-en-un sur sa passerelle) publie son
## point de vue quand on le change à son clavier ou à sa souris, au plus toutes les PERIODE_VUE_PUBLIEE s.
var _vue_connue := []
var _prochaine_vue_ms := 0
var _accueil: Accueil = null
var _etat_exercice: Label
var _pause_publiee := false
var _exercice_journalise := -1         # 0.15.2 : exercice et pause du dernier état journalisé (sortie standard)
var _pause_journalisee := false
var _commandes_figees := false
var _bip_journalise := false            # 0.15.2 : dernier état du buzzer écrit au journal
var _texte_fige := ""                   # bandeau d'un navire figé, repris dans le bandeau du haut (toutes fenêtres)
var _prochaine_disposition_ms := 0
var _quitte := false
## s de simulation : l'interpolateur fige la pose à l'heure du dernier état plus EXTRAPOLATION_MAX s d'horloge
## (nulles en pause), alors que son heure affichée continue d'avancer ; les silhouettes prennent l'heure de la
## pose, bornée de même, pour ne pas dériver devant un navire figé quand les états cessent d'arriver.
var _heure_pose_max := INF
## J12a : passerelle 3D, mini-carte (seconde carte_2d en incrustation), captures et images par seconde. 0.16.0 :
## passerelle (passerelle_3d.gd) et cadre de la mini-carte (vue3d/cadre_mini_carte.gd) créés à la demande ; null tant
## qu'aucun rôle de la fenêtre ne les affiche, et toujours dans Phileas Instruments.
var _passerelle: Variant = null
var _mini_carte: Carte2D = null
var _carte_tuiles: CarteTuilesPoste = null
var _cadre_mini: Variant = null
var _plan_postes: PlanPostes = null
## 0.16.0 : badge « OUTIL D'ESSAI » (tout-en-un) du bandeau ; poignée et part de la hauteur de la bande d'instruments
## (vue_conning) ; dernière fenêtre spectatrice connue ; convergence connue (carte des fenêtres d'instruments).
var _badge_essai: Label
var _poignee: Control = null
## 0.16.0 : bande d'instruments de vue_conning : le conning à onglets sur toute la largeur, barre d'onglets en une
## rangée ; la Conduite y met cadrans et pupitre des commandes sur une seule rangée (remarque d'ETDEL : l'ancienne
## bande, onglets sur deux rangées et pupitre à part, était illisible à 1 600 × 900).
var _bande: HBoxContainer = null
var _image_utile := Vector2(0.0, 1.0)   # écran de vue : haut et bas de l'image, parts de la hauteur de la fenêtre
var fraction_bande := BANDE_DEFAUT
var _gamma_connu := 0.0
var mode_passerelle := false
var mini_carte_ouverte := false
var _capture_faite := false
var _ips_images := 0
var _ips_debut_ms := 0
var _ips_min := INF
var _ips_fin_seconde_ms := 0
var _ips_seconde := 0
## 0.17.0 (J9b) : écran de cabine piloté par le serveur (vrai : --configuration, ou choix de l'écran d'accueil, ou
## relance d'un exécutable qui l'était) ; sinon fenêtre libre (son propre rôle), annoncée « libre » au serveur, qui ne
## la pilote qu'à la demande de l'instructeur. Grand numéro en mode configuration ; écran du système suivi (annonce
## renouvelée quand la fenêtre change d'écran) ; dernière affectation appliquée.
var pilotee := false
var _ecran_conf: Control = null
var _ecran_annonce := -1
var _prochain_controle_ecran_ms := 0
var affectation := {}
## 0.31.0 : écrans de Windows couverts par la fenêtre (affectation.ecrans ; [] : son écran seul).
var _ecrans_couverts := []
## 0.31.0 : plein écran de la place dernier appliqué (null : aucun encore) ; F11 n'y touche pas.
var _plein_ecran_place: Variant = null


func _enter_tree() -> void:
	if theme == null:
		theme = Habillage.creer_theme()


func _ready() -> void:
	_debut_ms = Time.get_ticks_msec()
	Unites.a_bord = true                       # textes de bord en anglais (docs/00_cadre.md § 3)
	_arguments.lire(OS.get_cmdline_user_args())
	var adresse_gardee := Accueil.adresse_gardee() if not _arguments.serveur_donne else {}
	if not adresse_gardee.is_empty():           # adresse saisie une fois à l'accueil, reprise par toute fenêtre
		_arguments.serveur = str(adresse_gardee["adresse"])
		_arguments.port_tcp = int(adresse_gardee["port_tcp"])
	if application == Applications.COMPLETE:      # posée avant l'ajout à l'arbre par un essai : gardée
		application = Applications.courante(_arguments.application)
	if not _arguments.capture.is_empty():
		# Vérification visuelle automatique : la fenêtre ne prend pas le clavier (frappes destinées à un autre programme).
		get_window().set_flag(Window.FLAG_NO_FOCUS, true)
	ReglagesLocaux.ecriture = not _arguments.sans_reglages
	# J8 : niveau de rendu de la vue 3D (option --rendu, sinon le réglage gardé) ; si le moteur de Godot en cours ne
	# lui convient pas, Phileas se relance avec le bon (socle/rendu.gd) et cette instance s'arrête.
	var demande := _arguments.rendu if not _arguments.rendu.is_empty() else Rendu.niveau_garde()
	var moteur := RenderingServer.get_current_rendering_method()
	# 0.16.0 : Phileas Instruments n'a pas de vue 3D : jamais de relance pour le rendu.
	if Applications.avec_3d(application) and Rendu.methode(demande) != moteur \
			and Rendu.relance_permise(OS.get_cmdline_user_args()) and Rendu.relancer(demande):
		set_process(false)
		get_tree().quit()
		return
	Rendu.niveau = Rendu.niveau_effectif(demande, moteur)
	# 0.16.0 : rôle de --role s'il est admis par l'application, sinon son rôle par défaut.
	role = _arguments.role if _arguments.role_donne else Applications.role_defaut(application)
	if not Applications.role_admis(role, application):
		print("PHILEAS rôle %s : absent de %s ; rôle %s" % [role, Applications.NOMS[application],
				Applications.role_defaut(application)])
		role = Applications.role_defaut(application)

	for erreur in _arguments.erreurs:
		print("PHILEAS option ignorée : " + erreur)
	get_tree().auto_accept_quit = false
	get_window().min_size = Vector2i.ZERO if Android.mobile() else Vector2i(960, 540)
	Android.preparer()               # 0.17.0 : écran toujours allumé sur Android
	echelle_texte.charger()
	appliquer_echelle()
	get_window().size_changed.connect(appliquer_echelle)
	# 0.31.0 (§ 11.11) : en fenêtre au lancement (Phileas Vue compris) ; un écran de cabine prend le plein écran de sa
	# place à l'affectation (_sur_affectation). 0.17.0 (J9b) : écran du PC choisi (--ecran, fenêtre ouverte par le
	# lanceur) : plein écran sans bordure sur lui, sauf un écran de cabine (--configuration, sa place décide) ; --fenetre :
	# jamais en plein écran.
	if _arguments.ecran >= 0 and _arguments.ecran < DisplayServer.get_screen_count():
		get_window().current_screen = _arguments.ecran
		if not _arguments.fenetre and not _arguments.configuration:
			get_window().mode = Window.MODE_FULLSCREEN
	if _arguments.plein_ecran:
		get_window().mode = Window.MODE_FULLSCREEN

	_client.etat_connexion_change.connect(_sur_etat_connexion)
	_client.bienvenue_recue.connect(_sur_bienvenue)
	_client.zone_recue.connect(_sur_zone)
	# 0.21.0 (J11c) : tuiles de la carte (toutes les applications) ; décor 3D en tuiles pour celles qui ont la vue 3D.
	_carte_tuiles = CarteTuilesPoste.new()
	_carte_tuiles.name = "CarteTuiles"
	add_child(_carte_tuiles)
	_carte_tuiles.brancher(_client)
	_carte_tuiles.ajouter_carte(_carte)
	_client.decor3d_voulu = ResourceLoader.exists(CHEMIN_PASSERELLE) and ResourceLoader.exists(CHEMIN_CADRE_MINI_CARTE)
	_client.navires_recus.connect(_sur_navires)
	_client.etat_recu.connect(_sur_etat)
	_client.accuse_recu.connect(_sur_accuse)
	_client.erreur_recue.connect(_sur_erreur)
	_client.fin_recue.connect(_sur_fin)
	_client.salle_recue.connect(_sur_salle)
	_client.son_recu.connect(_sur_son)
	_client.vue_recue.connect(_sur_vue)
	_client.pilote_recu.connect(_sur_pilote)
	_client.acquittements_recus.connect(_sur_acquittements)
	_client.commande_recue.connect(_appliquer_commande)
	_client.affectation_recue.connect(_sur_affectation)       # 0.17.0
	_sons = Sons.new()
	_sons.name = "Sons"
	add_child(_sons)
	_client.role = Protocole.ROLE_CABINE
	_client.navire_demande = _arguments.navire
	_client.fenetre = role
	_client.vue_liee = _arguments.vue_liee                 # 0.17.0 : vue panoramique liée aux autres vues du navire
	if not _arguments.poste.is_empty():
		_client.poste_fenetre = _arguments.poste           # 0.16.0 : identifiant de la fenêtre (PC, numéro)
	if _arguments.numero > 0:
		_client.numero_fenetre = _arguments.numero
	_commandes.client = _client
	_etat_exercice = Label.new()
	_etat_exercice.name = "EtatExercice"
	_etat_exercice.theme_type_variation = &"BadgeDiscret"
	BandeauSouple.preparer(_etat_exercice)
	for nom_libelle: String in ["Connexion", "Retard", "Reception", "Scenario"]:
		BandeauSouple.preparer(get_node("%" + nom_libelle) as Label)
	(%Simulation as Container).add_child(_etat_exercice)
	_badge_pause = Label.new()
	_badge_pause.name = "BadgePause"
	_badge_pause.theme_type_variation = &"Badge"
	_badge_pause.text = "PAUSE"
	_badge_pause.tooltip_text = "Exercice mis en pause par l'instructeur"
	_badge_pause.visible = false
	var simulation := %Simulation as Control
	simulation.get_parent().add_child(_badge_pause)
	simulation.get_parent().move_child(_badge_pause, simulation.get_index())
	# § 6.1 : la vérité est signalée dans toute fenêtre qui la reçoit (mode labo du serveur) ; la tout-en-un a son
	# badge « OUTIL D'ESSAI » sur la carte.
	_badge_verite = Label.new()
	_badge_verite.name = "BadgeVerite"
	_badge_verite.theme_type_variation = &"Badge"
	_badge_verite.text = "VÉRITÉ"
	_badge_verite.tooltip_text = "Serveur en mode labo : cette fenêtre reçoit la vérité du serveur"
	_badge_verite.visible = false
	simulation.get_parent().add_child(_badge_verite)
	simulation.get_parent().move_child(_badge_verite, simulation.get_index())
	# 0.16.0 : tout-en-un, outil d'essai (vérité du serveur) : petit badge sur la carte (et la vue 3D), sous l'indicateur
	# du vent et du courant ; pas dans le bandeau, qui doit tenir dans 1280 px (0.15.2).
	_badge_essai = Label.new()
	_badge_essai.name = "BadgeEssai"
	_badge_essai.theme_type_variation = &"BadgeDiscret"
	_badge_essai.text = "OUTIL D'ESSAI"
	_badge_essai.tooltip_text = "Tout-en-un : vérité du serveur (positions, vent, courant), pour les essais"
	_badge_essai.mouse_filter = Control.MOUSE_FILTER_PASS
	_badge_essai.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_badge_essai.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_badge_essai.offset_left = -IndicateurEnvironnement.MARGE
	_badge_essai.offset_right = -IndicateurEnvironnement.MARGE
	_badge_essai.visible = false
	_carte.add_child(_badge_essai)
	_carte.move_child(_badge_essai, _bandeau_alerte.get_index())
	_charger_bande()
	_pupitre.commandes = _commandes
	_fenetre_touches.table = touches
	touches.changee.connect(_appliquer_touches)
	(%BoutonAide as Button).pressed.connect(_basculer_aide)
	(%BoutonTouches as Button).pressed.connect(ouvrir_touches)
	if Android.mobile():             # 0.17.0 : ni clavier ni F1/F2 sur un appareil, bandeau tenu en 360 dp
		(%BoutonTouches as Control).visible = false
		(%BoutonAide as Control).visible = false
	_creer_reglages()
	if _arguments.mesure_ips:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if _arguments.sans_pupitre:
		_pupitre.affiche = false          # sans l'enregistrer : le réglage gardé de l'utilisateur ne change pas
		_pupitre.visible = false
	if _arguments.pupitre and role_avec_pupitre(role):
		_pupitre.affiche = true           # sans l'enregistrer (essais)
		_pupitre.visible = true
	_appliquer_touches()
	_commandes.activer(false)
	_afficher_alertes(null)
	appliquer_role(role)

	print("PHILEAS %s — %s, fenêtre %s (PC %s, n° %d) ; serveur %s, port TCP %d ; rendu %s (%s)" % [
		ProjectSettings.get_setting("application/config/version", ""), Applications.NOMS[application], role,
		_client.poste_fenetre, _client.numero_fenetre, _arguments.serveur, _arguments.port_tcp, Rendu.niveau,
		RenderingServer.get_current_rendering_method()])
	# 0.16.0 : Phileas Vue relancé sans option (aucun clavier ni souris nécessaire) reprend son dernier embarquement.
	var garde := Accueil.choix_garde(application) if application == Applications.VUE and _arguments.aucune_option \
			and connexion_automatique else {}
	# 0.17.0 (J9b) : écran de cabine : --configuration, ou exécutable relancé sans option qui l'était (serveur gardé).
	var ecran_garde := Accueil.ecran_garde() if _arguments.aucune_option and connexion_automatique \
			and application != Applications.COMPLETE else {}
	if _arguments.configuration or not ecran_garde.is_empty():
		garde = {}
		if not ecran_garde.is_empty() and not _arguments.configuration:
			_arguments.serveur = str(ecran_garde["adresse"])
			_arguments.port_tcp = int(ecran_garde["port_tcp"])
		devenir_ecran_de_cabine()
	else:
		_annoncer_ecran(true)
	if pilotee:
		if connexion_automatique:
			_client.connecter(_arguments.serveur, _arguments.port_tcp)
	elif not garde.is_empty():
		_arguments.serveur = str(garde["adresse"])
		_arguments.port_tcp = int(garde["port_tcp"])
		_client.navire_demande = str(garde["navire"])
		appliquer_role(str(garde["role"]))
		print("PHILEAS dernier embarquement repris : %s:%d, navire %s, fenêtre %s" % [_arguments.serveur,
				_arguments.port_tcp, _client.navire_demande, role])
		_client.connecter(_arguments.serveur, _arguments.port_tcp)
	elif connexion_automatique and (_arguments.aucune_option or _arguments.accueil):
		ouvrir_accueil()
	elif connexion_automatique:
		_client.connecter(_arguments.serveur, _arguments.port_tcp)
	_rafraichir_connexion()


func _process(_delta: float) -> void:
	var maintenant := Time.get_ticks_msec()
	var pose := _interpolateur.pose(Time.get_ticks_usec() / 1e6)
	_carte.regler_predicteur(_manoeuvre.prediction_active, _manoeuvre.intervalle(), _manoeuvre.duree(),
			_manoeuvre.vecteur_courbe)
	if _mini_carte != null:
		_mini_carte.regler_predicteur(_manoeuvre.prediction_active, _manoeuvre.intervalle(), _manoeuvre.duree(),
				_manoeuvre.vecteur_courbe)
	if pose != null:
		var heure := minf(_interpolateur.heure_affichee(), _heure_pose_max)
		_carte.poser_navire(pose, heure)
		if _mini_carte != null:
			_mini_carte.poser_navire(pose, heure)
		if _ecdis != null:
			_ecdis.poser_navire(pose, heure)
		if _passerelle != null:
			_passerelle.poser(pose, _interpolateur.heure_affichee())
	_compter_images(maintenant)
	var instant_capture := maintenant - _debut_ms >= _arguments.capture_apres * 1000.0
	if not is_nan(_arguments.capture_heure):
		instant_capture = pose != null and _interpolateur.heure_affichee() >= _arguments.capture_heure
	if not _arguments.capture.is_empty() and not _capture_faite and instant_capture:
		_capture_faite = true
		_capturer(_arguments.capture)
	_placer_indicateur()
	_placer_bande()
	if _bandeau_alerte.visible:
		var opacite := Conning.opacite_alertes()
		if _bandeau_alerte.modulate.a != opacite:
			_bandeau_alerte.modulate.a = opacite
		_placer_bandeau_alerte()
	_placer_notification()
	_placer_attributions()
	ajuster_bandeau()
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
		_process_accueil()
		(%Notification as Control).visible = maintenant < _fin_notification_ms
	if _arguments.quitter_apres > 0.0 and maintenant - _debut_ms >= _arguments.quitter_apres * 1000.0:
		_quitter(true)
	_sons.bip = _onglets != null and _onglets.alarme_a_acquitter()
	if _sons.bip != _bip_journalise:
		_bip_journalise = _sons.bip             # 0.15.2 : chaque marche et arrêt du buzzer, au journal du poste
		print("PHILEAS buzzer : %s (pas %d)" % ["marche" if _sons.bip else "arrêt", _client.dernier_pas])
	_publier_vue(maintenant)
	_suivre_ecran(maintenant)


## 0.17.0 (J9b) : la fenêtre devient un écran de cabine piloté par le serveur : en fenêtre sur son écran jusqu'à son
## affectation (0.31.0 : plein écran selon sa place), aucun navire tant qu'elle n'est pas affectée (session « ecran »),
## grand numéro affiché.
func devenir_ecran_de_cabine() -> void:
	pilotee = true
	_client.fenetre = Protocole.FENETRE_ECRAN
	_client.sans_navire = true
	_client.navire_demande = ""
	_montrer_ecran_conf(true)
	_annoncer_ecran(false)


## L'utilisateur quitte le mode « écran de cabine » (sans quoi un appareil qui l'a choisi une fois y revient à chaque
## lancement) : choix gardé oublié, fenêtre libre, écran d'accueil.
func _quitter_ecran_de_cabine() -> void:
	_client.deconnecter()
	pilotee = false
	affectation = {}
	_client.derniere_affectation = {}
	_client.fenetre = role
	Accueil.garder_choix(_arguments.serveur, _arguments.port_tcp, "", "")
	_montrer_ecran_conf(false)
	_annoncer_ecran(true)
	ouvrir_accueil()


## 0.31.0 : identité stable de la fenêtre (écran affecté, sinon PC et rang), qui distingue les copies de ses afficheurs.
func identite_fenetre() -> String:
	var ident := str(affectation.get("ident", ""))
	return ident if not ident.is_empty() else "%s#%d" % [_client.poste_fenetre, _client.numero_fenetre]


## 0.17.0 : annonce de l'écran de la fenêtre (à chaque session : le client la renvoie à la reconnexion).
func _annoncer_ecran(libre: bool) -> void:
	var annonce := EcranConfiguration.annonce_fenetre(get_window(), _arguments.poste, application, libre)
	_ecran_annonce = int(annonce["ecran"])
	_client.annoncer_ecran(annonce)
	if _ecran_conf != null:
		_ecran_conf.annonce = annonce


## 0.17.0 : la fenêtre a changé d'écran (déplacée, ou écran débranché) : nouvelle annonce. Une fenêtre étendue à
## plusieurs écrans garde l'écran de sa place.
func _suivre_ecran(maintenant: int) -> void:
	if maintenant < _prochain_controle_ecran_ms or _client.annonce_ecran.is_empty() or not _ecrans_couverts.is_empty():
		return
	_prochain_controle_ecran_ms = maintenant + 1000
	if get_window().current_screen != _ecran_annonce:
		_annoncer_ecran(bool(_client.annonce_ecran.get("libre", false)) and not pilotee)
	if _ecran_conf != null and _ecran_conf.visible and not _ecran_conf.transitoire:
		_ecran_conf.connexion = "" if _client.session_etablie() else _client.message_connexion


## 0.31.0 : fenêtre étendue sans bordure au rectangle des écrans de Windows `ecrans` (le sien d'abord, une copie de
## Phileas par fenêtre) ; moins de deux : son écran seul, à la taille par défaut, puis plein écran ou fenêtre selon la
## place (_sur_affectation). La taille de la fenêtre est réannoncée.
func _couvrir_ecrans(ecrans: Array) -> void:
	if _arguments.fenetre or Android.mobile() or ecrans == _ecrans_couverts:
		return
	var fenetre := get_window()
	var rectangle := Rect2i()
	for numero: Variant in ecrans:
		if int(numero) < DisplayServer.get_screen_count():
			var r := Rect2i(DisplayServer.screen_get_position(int(numero)), DisplayServer.screen_get_size(int(numero)))
			rectangle = r if rectangle.size == Vector2i.ZERO else rectangle.merge(r)
	if ecrans.size() < 2 or rectangle.size == Vector2i.ZERO:
		if not _ecrans_couverts.is_empty():
			_ecrans_couverts = []
			fenetre.mode = Window.MODE_WINDOWED
			fenetre.borderless = false
			fenetre.size = Vector2i(ProjectSettings.get_setting("display/window/size/viewport_width"),
					ProjectSettings.get_setting("display/window/size/viewport_height")).min(
					DisplayServer.screen_get_usable_rect(_ecran_annonce).size)
			fenetre.current_screen = _ecran_annonce
			fenetre.move_to_center()
			_plein_ecran_place = null          # revenue à un seul écran : le plein écran de la place se réapplique
		return
	_ecrans_couverts = ecrans.duplicate()
	fenetre.mode = Window.MODE_WINDOWED
	fenetre.borderless = true
	fenetre.position = rectangle.position
	fenetre.size = rectangle.size
	var annonce := _client.annonce_ecran.duplicate()
	annonce["fenetre_largeur"] = rectangle.size.x
	annonce["fenetre_hauteur"] = rectangle.size.y
	_client.annoncer_ecran(annonce)
	print("PHILEAS fenêtre sur les écrans %s : %s" % [str(ecrans), str(rectangle)])


func _montrer_ecran_conf(montrer: bool) -> void:
	if montrer and _ecran_conf == null:
		_ecran_conf = EcranConfiguration.new()
		_ecran_conf.accueil_demande.connect(_quitter_ecran_de_cabine)
		add_child(_ecran_conf)
	if _ecran_conf != null:
		_ecran_conf.transitoire = false
		_ecran_conf.visible = montrer
		if montrer:
			move_child(_ecran_conf, get_child_count() - 1)


## 0.17.0 (J9b) : affectation de l'écran par le serveur (configurateur du poste instructeur). Fenêtre libre : seule
## l'identification (grand numéro un instant) la touche, jusqu'à ce que l'instructeur la prenne en main (affectation
## sans clignotement). Mode configuration : grand numéro, place et cabine. Mode simulation : rôles de la place (de
## l'application de la fenêtre : sinon le grand numéro et le motif restent), navire de la cabine (le serveur lie la
## session), vue de l'écran et panoramique de la cabine pour la vue 3D et l'onglet Vue.
func _sur_affectation(recue: Dictionary) -> void:
	var clignoter := bool(recue.get("clignoter", false))
	if not pilotee and clignoter:
		_montrer_ecran_conf(true)
		_ecran_conf.numero = int(recue["numero"])
		_ecran_conf.annonce = _client.annonce_ecran
		_ecran_conf.clignoter(true)
		return
	if not pilotee:
		pilotee = true
		_client.sans_navire = true
		_client.annonce_ecran["libre"] = false
		print("PHILEAS écran pris en main par l'instructeur")
	affectation = recue
	if _onglets != null:                        # même rôle : pas d'appliquer_role, l'identité change quand même
		_onglets.identite_fenetre = identite_fenetre()
	if _ecran_conf == null:
		_montrer_ecran_conf(true)
		_ecran_conf.visible = false
	_ecran_conf.numero = int(recue["numero"])
	_ecran_conf.nom_place = str(recue["nom"])
	_ecran_conf.cabine = str(recue["cabine"])
	_ecran_conf.annonce = _client.annonce_ecran
	_ecran_conf.message = ""
	var roles := str(recue["roles"])
	var simulation: bool = recue["mode"] == Protocole.MODE_SIMULATION and not roles.is_empty()
	# Rôle que cette application ne montre pas (essai du 17/12/2026) : alerte en grand, dès la configuration.
	var relance := motif_relance(roles, application, str(recue["nom"]))
	_ecran_conf.alerte = str(relance.get("texte", ""))
	if not relance.is_empty():
		simulation = false
	print("PHILEAS écran %d : %s%s" % [int(recue["numero"]), "simulation, " + roles if simulation else
			"configuration" + ("" if relance.is_empty() else ", " + str(relance["journal"])),
			"" if str(recue["nom"]).is_empty() else " (%s, %s)" % [recue["cabine"], recue["nom"]]])
	# 0.31.0 (§ 11.8, § 11.11) : une seule sortie son par cabine ; fenêtre étendue aux écrans de sa place.
	AudioServer.set_bus_mute(0, not bool(recue.get("son", true)))
	_couvrir_ecrans(recue.get("ecrans", []) if simulation else [])
	# 0.31.0 (§ 11.11) : plein écran ou fenêtre selon la place, appliqué quand la valeur reçue change (une affectation
	# renvoyée ne défait pas un F11) ; sans effet avec --fenetre, sur Android (toujours plein écran), écrans joints.
	var plein_ecran := bool(recue.get("plein_ecran", false))
	if plein_ecran != _plein_ecran_place and _ecrans_couverts.is_empty() and not _arguments.fenetre \
			and not Android.mobile():
		_plein_ecran_place = plein_ecran
		if plein_ecran or get_window().mode == Window.MODE_FULLSCREEN:      # une fenêtre agrandie le reste
			get_window().mode = Window.MODE_FULLSCREEN if plein_ecran else Window.MODE_WINDOWED
		print("PHILEAS écran %d : %s" % [int(recue["numero"]), "plein écran" if plein_ecran else "en fenêtre"])
	# Sens de l'écran choisi au configurateur : sous Windows, c'est Windows qui tourne l'image (un appareil Android
	# s'oriente seul, conning_onglets.gd) ; un écart est seulement signalé.
	var taille_ecran := DisplayServer.screen_get_size(get_window().current_screen)
	var portrait := bool(recue.get("portrait", false))
	if not Android.mobile() and taille_ecran != Vector2i.ZERO and portrait != (taille_ecran.y > taille_ecran.x):
		print("PHILEAS écran %d attendu en %s : Windows le donne en %s" % [int(recue["numero"]),
				"portrait" if portrait else "paysage", "paysage" if portrait else "portrait"])
	if not simulation:
		_client.fenetre = Protocole.FENETRE_ECRAN
		if mode_passerelle and _passerelle != null:
			_passerelle.visible = false
		_montrer_ecran_conf(true)
		if clignoter:
			_ecran_conf.clignoter()
		return
	_montrer_ecran_conf(false)
	_client.navire_demande = str(recue["navire"])
	if roles != role or _client.fenetre != roles:
		appliquer_role(roles)
	if mode_passerelle and _passerelle != null:
		_passerelle.visible = true
	# Vue de l'écran (panoramique : chaque écran de vue a la sienne, regards liés par le serveur) et arc de l'onglet Vue.
	var vue: Variant = recue.get("vue")
	if vue != null and _passerelle != null and _passerelle.has_method("regler_panorama"):
		var ecran_vue: Dictionary = (vue as Dictionary).duplicate()
		ecran_vue["ecran"] = get_window().current_screen
		_passerelle.regler_panorama([ecran_vue])
	_image_utile = Vector2(float(recue.get("image_haut", 0.0)), float(recue.get("image_bas", 1.0)))
	_placer_image()
	var panorama: Array = recue.get("panorama", [])
	if not panorama.is_empty() and _onglets != null and _onglets.vue != null \
			and _onglets.vue.has_method("regler_panorama"):
		_onglets.vue.regler_panorama(panorama)
	if clignoter:
		_ecran_conf.clignoter(true)


## 0.15.1 (demande d'ETDEL : l'arc de l'onglet Vue suit la vue) : la fenêtre vue 3D, et la tout-en-un sur sa
## passerelle, publient leur point de vue (message vue, relayé par le serveur aux autres fenêtres du navire) quand il
## change au clavier ou à la souris : au plus toutes les PERIODE_VUE_PUBLIEE s, le dernier état à la fin du geste, rien
## s'il est inchangé ; une vue reçue ou ordonnée par l'onglet de la fenêtre n'est pas renvoyée (_vue_connue). La
## tout-en-un montre aussi le sien dans son onglet Vue.
func _publier_vue(maintenant: int) -> void:
	if not mode_passerelle or _passerelle == null or not role_avec_3d(role) or not _client.session_etablie() \
			or _client.navire_conduit.is_empty():
		return
	var actuelle := vue_passerelle()
	# 0.31.0 : la première vue part aussi, entière (regard des vues sur la carte du poste instructeur, § 10.2).
	var premiere := _vue_connue.is_empty()
	if not premiere and (actuelle == _vue_connue or maintenant < _prochaine_vue_ms):
		return
	var nouveau_poste: String = actuelle[0] if premiere or actuelle[0] != _vue_connue[0] else ""
	_vue_connue = actuelle
	_prochaine_vue_ms = maintenant + roundi(PERIODE_VUE_PUBLIEE * 1000.0)
	_client.envoyer_vue(_client.navire_conduit, nouveau_poste, deg_to_rad(actuelle[1]), deg_to_rad(actuelle[2]),
			deg_to_rad(actuelle[3]), actuelle[4])
	if _onglets != null:
		var propre := Protocole.Vue.new()
		propre.navire = _client.navire_conduit
		propre.poste = nouveau_poste
		propre.azimut = deg_to_rad(actuelle[1])
		propre.site = deg_to_rad(actuelle[2])
		propre.champ = deg_to_rad(actuelle[3])
		propre.recul = actuelle[4]
		_onglets.afficher_vue(propre)


## 0.15.1 : point de vue de la passerelle 3D : [poste du protocole, regard, site, champ en degrés au dixième, recul (m)].
func vue_passerelle() -> Array:
	if _passerelle == null:
		return []
	return [str(PostesVue.POSTES_PROTOCOLE.get(_passerelle.poste, "")), snappedf(float(_passerelle.lacet), 0.1),
			snappedf(float(_passerelle.site), 0.1), snappedf(float(_passerelle.champ), 0.1),
			float(_passerelle.recul)]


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
	# Leviers continus (J4, ferries) : les touches des transmetteurs, d'un pour cent par appui, se répètent tenues.
	var continu := action.begins_with("transmetteur") and _commandes.leviers_continus()
	if not touche.echo or touches.repetee(action) or continu:
		executer(action)


## Exécute une action de la table des touches ; 0.13.2 : seules les fenêtres tout-en-un et conning donnent des ordres
## (vue 3D, ECDIS, onglets sans conduite, radar) ; 0.16.0 : et vue_conning ; 07/11/2026 : les ordres d'un
## groupe que la fenêtre ne tient pas ne partent pas (commandes.gd ; aucun message à l'écran) ; actions de la vue 3D sans
## effet sans elle.
func executer(action: String) -> void:
	if est_ordre(action) and not role_conduit(role):
		return
	if action in ACTIONS_3D and _passerelle == null:
		return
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
		"propulseurs_en_service":
			_commandes.en_service_suivant()
		"safran_babord_babord":
			_commandes.barre_safran_de(_commandes.safran("babord"), -1.0)
		"safran_babord_tribord":
			_commandes.barre_safran_de(_commandes.safran("babord"), 1.0)
		"safran_tribord_babord":
			_commandes.barre_safran_de(_commandes.safran("tribord"), -1.0)
		"safran_tribord_tribord":
			_commandes.barre_safran_de(_commandes.safran("tribord"), 1.0)
		"safrans_synchro":
			_commandes.basculer_synchro()
		"drapeau_babord":
			_commandes.basculer_drapeau(_commandes.ligne("babord"))
		"drapeau_tribord":
			_commandes.basculer_drapeau(_commandes.ligne("tribord"))
		"panneau_manoeuvre":
			_manoeuvre.basculer()
		"silhouettes":
			_manoeuvre.basculer_prediction()
		"pupitre":
			if not role_avec_pupitre(role):
				return                      # 0.15.1 : pas de pupitre en vue 3D (décision d'ETDEL)
			_pupitre.basculer()
			_placer_notification()
		"passerelle":
			if role == Protocole.FENETRE_TOUT_EN_UN:
				basculer_passerelle(not mode_passerelle)
		"mini_carte":
			if role_avec_mini_carte(role):
				basculer_mini_carte(not mini_carte_ouverte)
		"poste_babord":
			_choisir_poste(PostesVue.AILERON_BABORD)
		"poste_timonerie":
			if _passerelle.poste == PostesVue.TIMONERIE:       # déjà là : retour à la place de l'officier
				_passerelle.regler_recul(0.0)
			_choisir_poste(PostesVue.TIMONERIE)
		"yeux_avant", "yeux_arriere":
			if _passerelle.poste == PostesVue.TIMONERIE:
				_passerelle.regler_recul(float(_passerelle.recul) + PostesVue.PAS_RECUL * (1.0 if action == "yeux_arriere" else -1.0))
				_notifier("Passerelle 3D — " + _texte_poste())
		"poste_tribord":
			_choisir_poste(PostesVue.AILERON_TRIBORD)
		"poste_arriere":
			_choisir_poste(PostesVue.ARRIERE)
		"poste_suivant":
			_passerelle.poste_suivant(1)
			_choisir_poste(_passerelle.poste)
		"poste_precedent":
			_passerelle.poste_suivant(-1)
			_choisir_poste(_passerelle.poste)
		"champ_defaut":
			_passerelle.champ_defaut()
		"navire_masque":
			_passerelle.navire_masque = not _passerelle.navire_masque
		"regard_gauche":
			_passerelle.tourner(-float(_passerelle.PAS_REGARD), 0.0)
		"regard_droite":
			_passerelle.tourner(float(_passerelle.PAS_REGARD), 0.0)
		"regard_haut":
			_passerelle.tourner(0.0, float(_passerelle.PAS_REGARD))
		"regard_bas":
			_passerelle.tourner(0.0, -float(_passerelle.PAS_REGARD))
		"regard_defaut":
			_passerelle.regard_defaut()
		"suivre":
			_carte_active().basculer_suivi()
		"voir_zone":
			_carte_active().voir_zone()
		"zoom_plus":
			_carte_active().zoomer(Carte2D.FACTEUR_ZOOM)
		"zoom_moins":
			_carte_active().zoomer(1.0 / Carte2D.FACTEUR_ZOOM)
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


## 0.16.0 : actions de la table qui commandent la vue 3D (sans effet dans une fenêtre qui ne l'a pas).
const ACTIONS_3D: Array[String] = ["passerelle", "mini_carte", "poste_babord", "poste_timonerie", "poste_tribord",
		"poste_arriere", "poste_suivant", "poste_precedent", "champ_defaut", "regard_gauche", "regard_droite",
		"regard_haut", "regard_bas", "regard_defaut", "navire_masque", "yeux_avant", "yeux_arriere"]


## 07/11/2026 : vrai si cette fenêtre peut prendre la commande sans tenir tous les safrans : ses réglages du pilote ne
## partent pas.
func spectatrice() -> bool:
	return _onglets != null and _onglets.peut_prendre_commande and _onglets.spectatrice


## Vrai si l'action de la table donne un ordre au navire (barre, machine, propulseurs).
static func est_ordre(action: String) -> bool:
	for prefixe in PREFIXES_ORDRES:
		if action.begins_with(prefixe):
			return true
	return false


## Échelle du texte appliquée au canevas de la fenêtre (voulue, réduite si la fenêtre est trop petite) ; `annoncer` :
## notification de la nouvelle échelle.
func appliquer_echelle(annoncer := false) -> void:
	Android.appliquer_echelle(echelle_texte, get_window())     # 0.17.0 : sur PC, EchelleTexte.appliquer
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
	_activer_commandes()
	if etat == ClientPytheas.HORS_LIGNE:
		# Plus d'état publié : rien de l'ancienne session ne doit paraître actuel (la carte garde la
		# dernière position connue du navire, sous le message de connexion).
		_conning.effacer()
		_carte.oublier_etat()
		if _mini_carte != null:
			_mini_carte.oublier_etat()
		if _ecdis != null:
			_ecdis.oublier_etat()
		_manoeuvre.effacer()
		_pupitre.afficher_etat(null)
		_indicateur.regler(null, 0.0)
		_afficher_alertes(null)
		(%Heure as Label).text = "--:--:--"
		(%Retard as Control).visible = false
		(%Acceleration as Control).visible = false
		_badge_verite.visible = false
		_salle = null
		_rafraichir_exercice()
	_rafraichir_connexion()


func _sur_bienvenue(bienvenue: Protocole.Bienvenue) -> void:
	_interpolateur.periode_etats = bienvenue.periode_etats
	if _ecdis != null:
		_ecdis.regler_periode_etats(bienvenue.periode_etats)     # interpolateur propre à l'ECDIS (étape 5)
	_navire_lie = "-"
	_choix_envoye = ""
	_salle = null
	_lier_navire()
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
	if _ecdis != null:
		_ecdis.afficher_zone(zone)
	if _mini_carte != null:
		_mini_carte.afficher_zone(zone)
	if _passerelle != null:
		_passerelle.afficher_zone(zone)
	# 0.25.0 (ETDEL, 04/11/2026) : sur la carte, la seule mention courte ; sources et droits dans « À propos » (Réglages).
	_mentions_zone = PackedStringArray()
	if zone.synthetique:
		_mentions_zone.append("Zone synthétique « %s »" % zone.titre)
	_mentions_zone.append_array(zone.attributions)
	(%Attributions as Label).text = MENTION_CARTE


func _sur_navires(navires: Protocole.Navires) -> void:
	var demande := _client.navire_demande
	if not demande.is_empty() and not _client.sans_navire and navires.navire(demande) == null:
		var noms := PackedStringArray()
		for description in navires.liste:
			noms.append(description.nom)
		var texte := "Requested ship \"%s\" is not in the scenario (available: %s)" % [demande, ", ".join(noms)]
		push_error(texte)
		_notifier(texte)
	var navire_joue := _client.navire_conduit
	_carte.afficher_navires(navires, navire_joue)
	if _mini_carte != null:
		_mini_carte.afficher_navires(navires, navire_joue)
	if _passerelle != null:
		_passerelle.afficher_navires(navires, navire_joue)
		_plan_postes.afficher_navire(navires.navire(navire_joue))
	_description = navires.navire(navire_joue)
	if navire_joue.is_empty():
		_activer_commandes()
		return
	if _description == null:
		_notifier("Navire joué « %s » absent de la description des navires" % navire_joue)
		print("PHILEAS navire joué « %s » absent du message navires" % navire_joue)
		return
	_conning.afficher_navire(_description)
	if _onglets != null:
		_onglets.afficher_navire(_description)
	if _ecdis != null:
		_ecdis.afficher_description(_description)
	_commandes.afficher_navire(_description)
	_manoeuvre.afficher_navire(_description)
	_pupitre.afficher_navire(_description)
	_activer_commandes()
	if _passerelle != null and _passerelle.passerelle_estimee():
		print("PHILEAS passerelle de « %s » non déclarée dans navire.toml : vue 3D estimée" % _description.modele)
	_remplir_aide()


func _sur_etat(etat: Protocole.Etat) -> void:
	_compte_etats += 1
	if etat.exercice != _exercice_journalise or etat.pause != _pause_journalisee:
		# 0.15.2 : chaque nouvel exercice servi et chaque pause ou reprise publiés, dans le journal du poste.
		_exercice_journalise = etat.exercice
		_pause_journalisee = etat.pause
		print("PHILEAS état publié : exercice %d, pas %d, %s" % [etat.exercice, etat.pas,
				"en pause" if etat.pause else "en marche"])
	# 0.16.0 : trois flux (contrat J9a § 4). « etat » (vérité) sert à tout ; « monde » à la vue 3D et à sa pose ;
	# « instruments » (navire de la cabine : commandes, alarmes, mesures) aux onglets, aux commandes et à l'ECDIS
	# provisoire. vue_conning reçoit « monde » et « instruments » ; vue3d, « monde » seul (ou la vérité en mode labo).
	var navire := etat.navire(_client.navire_conduit) if not _client.navire_conduit.is_empty() else null
	var pour_vue := etat.flux != Protocole.INSTRUMENTS_FLUX
	var pour_cabine := etat.flux != Protocole.MONDE or role == Protocole.FENETRE_VUE3D
	var pour_pose := (pour_vue if role_avec_3d(role) else etat.flux != Protocole.MONDE) and role != Protocole.FENETRE_RADAR
	_badge_verite.visible = etat.flux == Protocole.ETAT and role != Protocole.FENETRE_TOUT_EN_UN
	if pour_pose:
		_recevoir_pose(etat, navire)
	if pour_vue and _passerelle != null:
		_passerelle.periode_etats = _client.bienvenue.periode_etats    # trafic interpolé comme le navire joué
		_passerelle.recevoir_etat(etat)
		_passerelle.regler_portes_fermees(etat.portes_fermees)   # 0.29.0 : portes d'écluse fermées (pavé gris), etat ou monde
	var changement := _pause_publiee != etat.pause
	_pause_publiee = etat.pause
	if pour_cabine:
		_recevoir_cabine(etat, navire)
		var fige := navire != null and navire.fige()
		if navire != null and _commandes_figees and not fige:
			# 0.13.2 : navire libéré par l'instructeur : ordres remis à zéro par le serveur, valeurs voulues ici aussi.
			_commandes.remettre_a_zero()
			_notifier("Navire libéré par l'instructeur : ordres remis à zéro (Stop, barre et propulseurs à zéro)")
		if fige != _commandes_figees:
			_commandes_figees = fige
			_texte_fige = texte_figeage(navire) if fige else ""
			changement = true
	if changement:
		_rafraichir_exercice()
		_activer_commandes()
	(%Heure as Label).text = Unites.texte_heure(etat.heure)
	# Accélération réglée par l'instructeur, écrite quand elle n'est pas ×1.
	(%Acceleration as Label).text = "×%s" % Unites.nombre(etat.acceleration, 0 if is_equal_approx(etat.acceleration, roundf(etat.acceleration)) else 1)
	(%Acceleration as Label).theme_type_variation = &"Badge"
	(%Acceleration as Control).visible = not is_equal_approx(etat.acceleration, 1.0)
	(%Retard as Control).visible = etat.retard > RETARD_SIGNALE
	(%Retard as Label).text = "Retard du serveur %s s" % Unites.nombre(etat.retard, 1)
	(%Retard as Label).tooltip_text = (%Retard as Label).text


## 0.16.0 : pose du navire propre et carte : l'état tel quel (vérité, monde), ou, pour une fenêtre d'instruments, ce
## que donnent ses instruments (etat_carte_mesure) ; sans position (pas de GPS), plus de navire propre sur la carte.
func _recevoir_pose(etat: Protocole.Etat, navire: Protocole.EtatNavire) -> void:
	var etat_carte := etat
	if etat.flux == Protocole.INSTRUMENTS_FLUX:
		_gamma_connu = convergence_mesuree(navire, _client.zone, _gamma_connu)
		etat_carte = etat_carte_mesure(etat, navire, _gamma_connu)
	_carte.recevoir_etat(etat_carte)
	if _mini_carte != null:
		_mini_carte.recevoir_etat(etat_carte)
	if _ecdis != null:
		_ecdis.recevoir_etat(etat_carte, navire)
	var propre := etat_carte.navire(_client.navire_conduit) if navire != null else null
	if propre != null and Carte2D.position_connue(propre):
		_interpolateur.ajouter(propre, etat.heure, etat.pause, etat.acceleration, Time.get_ticks_usec() / 1e6)
		_heure_pose_max = etat.heure + Interpolateur.EXTRAPOLATION_MAX * (0.0 if etat.pause else etat.acceleration)
		_sons.position_propre = Vector2(propre.n, propre.e)
	elif navire != null:
		_interpolateur.vider()
		_heure_pose_max = INF
		_carte.oublier_pose()
		if _mini_carte != null:
			_mini_carte.oublier_pose()
		if _ecdis != null:
			_ecdis.oublier_pose()
		_sons.position_propre = Vector2(NAN, NAN)


## 0.16.0 : partie « cabine » d'un état (vérité, ou flux instruments) : conning, onglets, pupitre, commandes, panneau
## de manœuvre, alertes, répétiteur d'anémomètre.
func _recevoir_cabine(etat: Protocole.Etat, navire: Protocole.EtatNavire) -> void:
	if navire != null and role == Protocole.FENETRE_TOUT_EN_UN:
		_conning.afficher_etat(navire)          # conning en texte de la tout-en-un (vérité)
	if _onglets != null:
		_onglets.afficher_etat(etat, navire)
	_pupitre.afficher_etat(navire)
	_manoeuvre.afficher_etat(navire)
	_commandes.afficher_etat(etat, navire)
	if _radar != null:
		_radar.afficher_navire(navire)          # J20 : HDG du gyro, SOG et COG du GPS
	# Règle 4 : indicateur du vent et du courant de l'exercice (vérité publiée) dans la tout-en-un seulement (J18 : plus
	# d'anémomètre à l'ECDIS). Rien n'est calculé ici.
	var gamma := navire.convergence() if navire != null and is_finite(navire.convergence()) else _gamma_connu
	if role_avec_environnement(role):
		_indicateur.regler(etat.environnement, gamma)
	else:
		_indicateur.regler(null, 0.0)
	_afficher_alertes(navire)


## 0.16.0 : convergence des méridiens γ (rad) du navire propre d'une fenêtre d'instruments : celle du client (cap
## vrai − cap grille, gyro) si elle est finie, sinon celle du point GPS dans la projection de la zone (socle/geo.gd),
## sinon `connue`.
static func convergence_mesuree(navire: Protocole.EtatNavire, zone: Protocole.Zone, connue: float) -> float:
	if navire == null:
		return connue
	if is_finite(navire.cap_vrai) and is_finite(navire.cap_grille):
		return navire.convergence()
	if zone != null and is_finite(navire.lat) and is_finite(navire.lon):
		return zone.convergence(navire.lat, navire.lon)
	return connue


## 0.16.0 (règle 4 : la cabine lit le monde comme un vrai navire) : état pour la carte 2D d'une fenêtre d'instruments
## (ECDIS) : le navire propre tel que le donnent ses instruments : position du GPS ; cap du gyro, à défaut la
## route fond du GPS (à défaut, Nord) ; vitesses fond du GPS rapportées au cap (vecteur et prédicteur), à défaut celles
## du loch, à défaut nulles ; giration du gyro, à défaut nulle. Sans position GPS : aucun navire (carte vide). Ni vent
## ni courant de l'exercice (environnement calme).
static func etat_carte_mesure(etat: Protocole.Etat, navire: Protocole.EtatNavire, gamma: float) -> Protocole.Etat:
	var resultat := Protocole.Etat.new()
	resultat.pas = etat.pas
	resultat.heure = etat.heure
	resultat.pause = etat.pause
	resultat.acceleration = etat.acceleration
	resultat.retard = etat.retard
	resultat.exercice = etat.exercice
	resultat.flux = etat.flux
	resultat.soleil_hauteur = etat.soleil_hauteur
	resultat.soleil_azimut = etat.soleil_azimut
	if navire == null or not Carte2D.position_connue(navire):
		return resultat
	var propre := Protocole.EtatNavire.new()
	propre.nom = navire.nom
	propre.n = navire.n
	propre.e = navire.e
	propre.lat = navire.lat
	propre.lon = navire.lon
	propre.fige_cause = navire.fige_cause
	propre.fige_objet = navire.fige_objet
	propre.alertes = navire.alertes
	propre.feux = navire.feux
	propre.marques = navire.marques
	var sog := navire.vitesse_fond
	var cog := navire.route_fond
	var cap := navire.cap_vrai
	if not is_finite(cap):
		cap = cog if is_finite(cog) else 0.0
	propre.cap_vrai = fposmod(cap, TAU)
	propre.cap_grille = fposmod(cap - (gamma if is_finite(gamma) else 0.0), TAU)
	if is_finite(sog) and (is_finite(cog) or sog < 0.01):
		var derive := cog - cap if is_finite(cog) else 0.0
		propre.u = sog * cos(derive)
		propre.v = sog * sin(derive)
	else:
		propre.u = navire.u if is_finite(navire.u) else 0.0
		propre.v = navire.v if is_finite(navire.v) else 0.0
	propre.r = navire.r if is_finite(navire.r) else 0.0
	propre.vitesse_fond = sog
	propre.route_fond = cog
	resultat.navires.append(propre)
	return resultat


func _sur_accuse(accuse: Protocole.Accuse) -> void:
	_commandes.recevoir_accuse(accuse)
	if accuse.pilote != null and _onglets != null:          # 0.15.1 : état prévu du pilote après un réglage
		_onglets.afficher_pilote(accuse.pilote)
	if not accuse.navire.is_empty():
		_choix_envoye = ""
		_lier_navire()


func _sur_erreur(erreur: Protocole.ErreurServeur) -> void:
	if not _choix_envoye.is_empty():
		# 0.13.2 : choix du navire refusé (fenêtre tout-en-un exclusive…) : dit en clair, jamais redemandé tout seul.
		_navire_refuse = _choix_envoye
		_motif_refus = erreur.message
		_choix_envoye = ""
		if _par_accueil:
			_client.sans_navire = true             # une reconnexion se présente sans navire, comme l'accueil
			_client.navire_demande = ""
			ouvrir_accueil()
			_accueil.afficher_refus(erreur.message)
		_rafraichir_connexion()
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
	connexion.tooltip_text = connexion.text           # 0.15.2 : texte entier si le bandeau le coupe
	reception.tooltip_text = reception.text

	var attente_navire := etat == ClientPytheas.ETABLIE and _client.navire_conduit.is_empty() \
			and _accueil == null
	message.visible = (etat != ClientPytheas.ETABLIE or attente_navire) \
			and not _quitte and (_accueil == null or not _accueil.visible)
	if not message.visible:
		return
	var titre := %TitreMessage as Label
	var detail := %DetailMessage as Label
	if attente_navire:
		titre.text = "En attente d'un navire" if _motif_refus.is_empty() else "Navire refusé par le serveur"
		detail.text = texte_attente_navire(_salle, _client.navire_demande)
		if not _motif_refus.is_empty():
			detail.text = "%s.

%s" % [_majuscule(_motif_refus), conseil_refus(_motif_refus)]
		return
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
		if echec.begins_with("refusé"):
			# 0.13.2 : refus du serveur (fenêtre tout-en-un exclusive…) : le motif en clair, et que faire.
			detail.text = "%s.

%s
%s ; essais toutes les %d s." % [_majuscule(echec), conseil_refus(echec), essai,
					roundi(ClientPytheas.DELAI_RECONNEXION)]
			return
		var compte := "" if _client.echecs_consecutifs < 2 else " (%d essais sans réponse)" % _client.echecs_consecutifs
		var demarrer := ("Pytheas.exe sur le poste de l'instructeur (serveur et poste instructeur)"
				if version_exportee
				else "lancer_pytheas.bat (serveur et poste instructeur),\nou python -m pytheas.serveur --instructeur")
		detail.text = "%s.\n%s ; essais toutes les %d s%s.\n\nPour démarrer un exercice : %s" % [
				_majuscule(echec), essai, roundi(ClientPytheas.DELAI_RECONNEXION), compte, demarrer]


## 0.13.2 : que faire après un refus du serveur (motif du refus).
static func conseil_refus(motif: String) -> String:
	if motif.contains("tout-en-un"):
		return ("Une fenêtre tout-en-un est seule sur son navire : fermer l'autre fenêtre, ou ouvrir celle-ci dans un " +
				"autre rôle (conning, vue 3D) ou sur un autre navire.")
	return "Voir le poste de l'instructeur."


## s sans état au-delà desquelles la réception est signalée : ETATS_ABSENTS, ou 3 périodes de
## publication annoncées par bienvenue si c'est plus long (--periode-etats jusqu'à 10 s).
func _seuil_etats_absents() -> float:
	if _client.bienvenue == null:
		return ETATS_ABSENTS
	return maxf(ETATS_ABSENTS, 3.0 * _client.bienvenue.periode_etats)


func _afficher_alertes(navire: Protocole.EtatNavire) -> void:
	var bandeau := %BandeauAlerte as PanelContainer
	var texte := Conning.texte_alertes(navire) if navire != null else ""
	if navire != null and navire.fige():
		var figeage := texte_figeage(navire)
		texte = figeage if texte.is_empty() else figeage + "  ·  " + texte
	bandeau.visible = not texte.is_empty()
	if texte.is_empty():
		return
	var a_terre := navire.alertes.has(Protocole.A_TERRE) or navire.fige()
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
		if _badge_essai.visible:
			cadre = cadre.merge(_badge_essai.get_rect())   # 0.16.0 : badge « OUTIL D'ESSAI » sous l'indicateur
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
	# 0.16.0 : badge « OUTIL D'ESSAI » de la tout-en-un sous l'indicateur du vent et du courant.
	for badge: Label in [_badge_essai]:
		if badge != null and badge.visible:
			var sous := _indicateur.offset_bottom + 8.0 if _indicateur.visible else marge
			if badge.offset_top != sous:
				badge.offset_top = sous
				badge.offset_bottom = sous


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
			"propulseurs": etraves > 1, "rendu": role_avec_3d(role) and Applications.avec_3d(application)}
	var lignes := []
	for ligne: Array in AIDE:
		var condition := str(ligne[2]) if ligne.size() > 2 else ""
		if not condition.is_empty() and not conditions[condition]:
			continue
		if ligne[0] is Array and (ligne[0] as Array).has("pupitre") and not role_avec_pupitre(role):
			continue                        # 0.15.1 : pas de pupitre en vue 3D
		if role == Protocole.FENETRE_ECDIS and not ligne_aide_ecdis(ligne):
			continue                        # J18 : écran ECDIS, commandé à la souris
		if role == Protocole.FENETRE_RADAR and not ligne_aide_radar(ligne):
			continue                        # J20 : écran radar, commandé à la souris
		if ligne_aide_3d(ligne) and (not role_avec_3d(role) or (ligne[0] is Array and (ligne[0] as Array).has(
				"mini_carte") and not role_avec_mini_carte(role))):
			continue                        # 0.16.0 : vue 3D et mini-carte, seulement là où elles sont
		var texte := str(ligne[0])
		if typeof(ligne[0]) == TYPE_ARRAY:
			var ids: Array = ligne[0]
			var par_place := ligne.size() > 3 and bool(ligne[3])
			texte = touches.texte_action(ids[0]) if ids.size() == 1 else touches.texte_groupe(ids, "  ", par_place)
			if texte.is_empty():
				texte = "—"
		lignes.append([texte, ligne[1]])
	return lignes


## J18 : vrai si la ligne de l'aide vaut pour l'écran ECDIS (commandé à la souris) : plein écran, texte, touches, aide.
static func ligne_aide_ecdis(ligne: Array) -> bool:
	if ligne[0] is Array:
		for action: String in ligne[0]:
			if action in ["plein_ecran", "texte_plus", "touches", "aide"]:
				return true
	return str(ligne[0]) == "Échap"


## J20 : vrai si la ligne de l'aide vaut pour l'écran radar (commandé à la souris) : plein écran, texte, touches, aide.
static func ligne_aide_radar(ligne: Array) -> bool:
	if ligne[0] is Array:
		for action: String in ligne[0]:
			if action in ["plein_ecran", "texte_plus", "touches", "aide"]:
				return true
	return str(ligne[0]) == "Échap"


## 0.16.0 : vrai si la ligne de l'aide concerne la vue 3D (passerelle, mini-carte, points de vue, regard).
static func ligne_aide_3d(ligne: Array) -> bool:
	if ligne[0] is Array:
		for action: String in ligne[0]:
			if action in ACTIONS_3D:
				return true
	var geste := str(ligne[0])
	return str(ligne[1]).begins_with("Passerelle 3D") or geste.begins_with("Bouton droit tenu") \
			or geste.begins_with("Clic sur le plan")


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
	_commandes.regler_aides({
		"barre": "%s  1°   %s  5°   %s  zéro" % [barre_1, barre_5, touches.texte_groupe(["barre_zero"])],
		"transmetteur": touches.texte_groupe(["transmetteurs_plus", "transmetteurs_moins"], " "),
		"babord": touches.texte_groupe(["transmetteur_babord_plus", "transmetteur_babord_moins"], " "),
		"tribord": touches.texte_groupe(["transmetteur_tribord_plus", "transmetteur_tribord_moins"], " "),
		"propulseur": "%s  10 %%   %s  zéro" % [touches.texte_groupe(["propulseur_babord", "propulseur_tribord"], " "),
				touches.texte_groupe(["propulseur_zero"])],
		"en_service": touches.texte_groupe(["propulseurs_en_service"]),
	})
	_manoeuvre.regler_touches(touches.texte_groupe(["panneau_manoeuvre"]), touches.texte_groupe(["silhouettes"]))
	_carte.regler_touche_suivi(touches.texte_groupe(["suivre"]))
	if _mini_carte != null:
		_mini_carte.regler_touche_suivi(touches.texte_groupe(["suivre"]))
	_pupitre.touche = touches.texte_groupe(["pupitre"])
	var aide := touches.texte_groupe(["aide"])
	(%BoutonAide as Button).text = "Aide" + (" (%s)" % aide if not aide.is_empty() else "")
	(get_node("Aide/Colonne/Pied") as Label).text = "Les commandes sont actives quand la session est établie (voyant " \
			+ "vert).  %s : fermer." % (aide + " ou Échap" if not aide.is_empty() else "Échap")
	var reglage := touches.texte_groupe(["touches"])
	(%BoutonTouches as Button).text = "Touches" + (" (%s)" % reglage if not reglage.is_empty() else "")
	if _fenetre_touches.visible:
		_fenetre_touches.rafraichir()


# --- Fin ---------------------------------------------------------------------------------------------

func _quitter(avec_bilan: bool) -> void:
	if _quitte:
		return
	_quitte = true
	if _arguments.mesure_ips and _ips_images > 0:
		var duree := (Time.get_ticks_msec() - _ips_debut_ms) / 1000.0
		print("PHILEAS images par seconde : moyenne %.1f, minimum sur une seconde %d (%d images en %.1f s, %s, %s)" % [
				_ips_images / maxf(duree, 0.001), int(_ips_min) if is_finite(_ips_min) else 0, _ips_images, duree,
				"passerelle 3D" if mode_passerelle else ("ECDIS" if _ecdis != null and _ecdis.visible else "carte 2D"),
				RenderingServer.get_current_rendering_method()])
	if avec_bilan:
		print("PHILEAS bilan connecte=%s etats=%d zone=%s navires=%s dernier_pas=%d erreurs=%d" % [
			str(_client.session_etablie()), _client.etats_recus, str(_client.zone != null),
			str(_client.navires != null), _client.dernier_pas, _client.erreurs])
	_client.deconnecter()
	# Tous les sons (buzzer de l'ECDIS compris) arrêtés avant le démontage : un générateur encore lu à sa libération
	# fait planter la sortie (0xC0000005).
	get_tree().call_group("sons", "arreter")
	# Arbre en pause (aucun son relancé) et sortie après le prochain mixage : le mixeur relâche les générateurs arrêtés.
	get_tree().paused = true
	await get_tree().create_timer(AudioServer.get_time_to_next_mix() + AudioServer.get_output_latency(), true, false,
			true).timeout
	get_tree().quit(0)


# --- Cabine (J6a) : salle, navire suivi, rôle de la fenêtre, écran d'accueil -----------------------------------

## Salle reçue : état de l'exercice, navire attribué à la session ; sans navire, choix automatique (--navire, sinon le
## premier navire attribué), ou liste de l'écran d'accueil.
func _sur_salle(salle: Protocole.Salle) -> void:
	_salle = salle
	if _passerelle != null:
		_passerelle.regler_debut(salle.preparation.debut)   # J8 : lune de la vue 3D
	_lier_navire()
	if salle.cabine(_client.navire_conduit) != null:
		_cabine_suivie = salle.cabine(_client.navire_conduit).cabine
	if _accueil != null and _accueil.visible:
		_accueil.afficher_salle(salle)
	elif _client.navire_conduit.is_empty() and _choix_envoye.is_empty():
		var voulu := navire_automatique(salle, _client.navire_demande, _cabine_suivie)
		if not voulu.is_empty() and voulu != _navire_refuse and not _client.sans_navire:
			_choix_envoye = voulu
			_client.choisir_navire(voulu)
	_rafraichir_exercice()
	_activer_commandes()
	_rafraichir_connexion()


## Navire à demander sans écran d'accueil : `demande` s'il est attribué à une cabine, sinon le navire qu'a maintenant la
## cabine suivie jusque-là (`cabine`), sinon le premier navire attribué si aucun n'est demandé ; "" sinon (attente).
static func navire_automatique(salle: Protocole.Salle, demande: String, cabine := "") -> String:
	if salle == null:
		return ""
	if not demande.is_empty():
		if salle.cabine(demande) != null:
			return demande
		for c in salle.cabines:
			if not cabine.is_empty() and c.cabine == cabine:
				return c.navire
		return ""
	return salle.cabines[0].navire if not salle.cabines.is_empty() else ""


## Navire suivi par la fenêtre : celui que le serveur attribue à la session (client.navire_conduit) ; un changement
## repart d'une vue neuve (sillage, interpolation, panneaux) et reprend la description du navire.
func _lier_navire() -> void:
	var nom := _client.navire_conduit
	if nom == _navire_lie:
		return
	_navire_lie = nom
	_vue_connue = []                        # vue publiée entière à chaque session et à chaque navire
	if not nom.is_empty():
		_motif_refus = ""
		_navire_refuse = ""
	_commandes_figees = false
	_texte_fige = ""
	_interpolateur.vider()
	_heure_pose_max = INF
	_carte.nouvelle_session(nom)
	if _mini_carte != null:
		_mini_carte.nouvelle_session(nom)
	if _passerelle != null:
		_passerelle.nouvelle_session()
	if _ecdis != null:
		_ecdis.nouvelle_session()
	_description = null
	_conning.effacer()
	_manoeuvre.effacer()
	_pupitre.afficher_etat(null)
	if _onglets != null:
		_onglets.afficher_navire(null)
		_onglets.afficher_etat(null, null)
	_sons.position_propre = Vector2(NAN, NAN)
	_afficher_alertes(null)
	if _client.navires != null:
		_sur_navires(_client.navires)
	if not nom.is_empty():
		print("PHILEAS navire suivi : %s (fenêtre %s)" % [nom, role])
		_notifier("Navire « %s » — %s" % [nom, texte_role(role)])
	_rafraichir_exercice()


## Commandes actives : session établie, navire décrit, exercice en cours (salle ; un serveur sans salle compte comme
## en cours) et navire non figé ; 0.13.2 : seulement dans une fenêtre qui conduit (tout-en-un, conning).
func _activer_commandes() -> void:
	var en_cours := _salle == null or _salle.en_cours()
	_commandes.activer(_client.session_etablie() and _description != null and en_cours and not _commandes_figees
			and role_conduit(role))
	_appliquer_commande()
	if _onglets != null:
		# J7 : feux et signaux exercice en cours (navire figé compris : feux d'un navire échoué) ; vue en session.
		var session := _client.session_etablie() and _description != null
		_onglets.activer(session and en_cours, session, _salle != null and not _salle.en_cours())


## État de l'exercice dans le bandeau : préparation, en cours, pause ; navire suivi et sa cabine.
func _rafraichir_exercice() -> void:
	if _etat_exercice == null:
		return
	# 0.15.1 : la pause a son propre badge (« PAUSE »), visible aussi navire figé.
	_etat_exercice.text = texte_exercice(_salle, false, _client.navire_conduit)
	if not _texte_fige.is_empty():
		_etat_exercice.text = _texte_fige        # visible aussi sans carte (fenêtre conning)
	_etat_exercice.tooltip_text = _etat_exercice.text
	_etat_exercice.visible = _client.session_etablie()
	_etat_exercice.theme_type_variation = &"Badge" if not _texte_fige.is_empty() or (_salle != null
			and not _salle.en_cours()) else &"BadgeDiscret"
	# 0.15.2 : pas de badge PAUSE en préparation (l'état publié y est toujours en pause : rien ne tourne).
	_badge_pause.visible = _client.session_etablie() and _pause_publiee and (_salle == null or _salle.en_cours())


## 0.15.2 : largeurs des libellés souples du bandeau pour qu'il tienne dans la fenêtre (socle/bandeau_souple.gd) ;
## rend la largeur minimale du bandeau.
func ajuster_bandeau() -> float:
	var bandeau := get_node("Disposition/Bandeau") as PanelContainer
	var cadre := bandeau.get_theme_stylebox("panel")
	var largeur := get_viewport_rect().size.x - (cadre.get_minimum_size().x if cadre != null else 0.0)
	BandeauSouple.ajuster(bandeau.get_node("Contenu") as BoxContainer, largeur,
			[_etat_exercice, %Connexion, %Retard, %Reception, %Scenario],
			PLANCHERS_BANDEAU_MOBILE if Android.mobile() else PLANCHERS_BANDEAU)
	return bandeau.get_combined_minimum_size().x


## Texte de l'état de l'exercice pour le bandeau.
static func texte_exercice(salle: Protocole.Salle, pause: bool, navire: String) -> String:
	var texte := "Exercice en cours"
	if salle != null and not salle.en_cours():
		texte = "Exercice en préparation"
	elif pause:
		texte = "Exercice en PAUSE"
	if not navire.is_empty():
		var cabine := salle.cabine(navire) if salle != null else null
		texte += " — " + navire + (" (%s)" % cabine.cabine if cabine != null and not cabine.cabine.is_empty() else "")
	return texte


## Message d'attente d'une fenêtre sans navire.
static func texte_attente_navire(salle: Protocole.Salle, demande: String) -> String:
	if salle == null:
		return "Le serveur n'a pas encore décrit l'exercice."
	if not demande.is_empty() and salle.cabine(demande) == null:
		return ("Le navire « %s » n'est attribué à aucune cabine (ou a été retiré de l'exercice).\n" % demande +
				"L'instructeur l'attribue depuis son poste ; la fenêtre le prendra aussitôt.")
	if salle.cabines.is_empty():
		return ("L'instructeur n'a encore attribué aucun navire à une cabine.\n" +
				"La fenêtre prendra le premier navire attribué.")
	return "Choix du navire en cours…"


## Bandeau d'un navire figé : cause et objet touché.
static func texte_figeage(navire: Protocole.EtatNavire) -> String:
	var causes := {"echouage": "échouage", "abordage": "abordage", "defense": "défense écrasée au-delà de son énergie",
			"ouvrage": "choc sur un ouvrage"}
	var cause: String = causes.get(navire.fige_cause, navire.fige_cause)
	var objet := "" if navire.fige_objet.is_empty() else " (%s)" % navire.fige_objet
	return "NAVIRE FIGÉ — %s%s : en attente de l'instructeur" % [cause, objet]


## Rôles `roles` d'une place que l'application `application` de cette fenêtre ne montre pas : {"attendue" (application
## qui les montre), "texte" (alerte de l'écran de configuration), "journal" (motif de la ligne journalisée)} ; {} si
## elle les montre ou si la place n'a pas de rôle.
static func motif_relance(roles: String, application: String, nom_place: String) -> Dictionary:
	if roles.is_empty() or Applications.role_admis(roles, application):
		return {}
	var sienne := Applications.INSTRUMENTS
	for autre: String in [Applications.VUE, Applications.RADAR, Applications.ECDIS]:
		if Applications.role_admis(roles, autre):
			sienne = autre
	var lancee: String = Applications.NOMS[application]
	var attendue: String = Applications.NOMS[sienne]
	return {"attendue": sienne,
			"texte": "%s lancé ici — la place « %s » (%s) attend %s : fermer et lancer %s sur cet écran" % [lancee,
					nom_place, texte_role(roles), attendue, attendue],
			"journal": "%s lancé, %s attendu" % [lancee, attendue]}


static func texte_role(nom_role: String) -> String:
	if Protocole.roles_fenetre(nom_role).size() > 1:
		var parties := PackedStringArray()
		for partie in Protocole.roles_fenetre(nom_role):
			parties.append(texte_role(partie))
		return " + ".join(parties)
	if Applications.LIBELLES_APPAREILS.has(nom_role):
		return str(Applications.LIBELLES_APPAREILS[nom_role])
	match nom_role:
		Protocole.FENETRE_MOSAIQUE:
			return "côte à côte"
		Protocole.FENETRE_ECDIS:
			return "ECDIS"
		Protocole.FENETRE_CONNING:
			return "conning"
		Protocole.FENETRE_VUE3D:
			return "vue 3D"
		Protocole.FENETRE_RADAR:
			return "radar"
		Protocole.FENETRE_FEUX:
			return "feux"
		Protocole.FENETRE_SIGNAUX:
			return "signaux sonores"
		Protocole.FENETRE_VUE:
			return "vue (pilote de la vue 3D)"
		Protocole.FENETRE_VUE_CONNING:
			return "vue 3D et bande d'instruments"
		Protocole.INSTRUMENT_GYRO:
			return "gyrocompas et compas magnétique"
		Protocole.INSTRUMENT_CLINOMETRE:
			return "clinomètre"
		Protocole.FENETRE_CONDUITE:
			return "conduite"
		Protocole.FENETRE_MOUILLAGE:
			return "mouillage (à venir)"
		Protocole.FENETRE_AMARRAGE:
			return "amarrage (à venir)"
		Protocole.FENETRE_ECRAN:
			return "écran de cabine"
	return "tout-en-un"


## 0.15.1 (décision d'ETDEL) : faux pour la fenêtre vue 3D, qui n'a pas de pupitre (Tab sans effet), et pour l'ECDIS
## (aucun ordre, ni pupitre ni panneaux) ; la tout-en-un et les autres rôles le gardent. 0.16.0 : faux aussi
## pour vue_conning, dont le pupitre est toujours affiché dans la bande d'instruments (Tab sans effet) ; J20 : et radar.
static func role_avec_pupitre(nom_role: String) -> bool:
	return nom_role != Protocole.FENETRE_VUE3D and nom_role != Protocole.FENETRE_ECDIS \
			and nom_role != Protocole.FENETRE_VUE_CONNING and nom_role != Protocole.FENETRE_RADAR


## 0.15.1 : vrai pour les fenêtres qui affichent la vue 3D (tout-en-un, vue 3D ; 0.16.0 : vue_conning) : bouton
## « Réglages » (niveau de rendu).
static func role_avec_3d(nom_role: String) -> bool:
	return Applications.ROLES_VUE.has(nom_role)


## 0.15.1 (règle 4) : faux pour l'ECDIS, sans indicateur du vent et du courant de l'exercice (vent et courant ne se
## lisent qu'aux instruments). 0.16.0 : vrai pour la tout-en-un
## seulement (outil d'essai, vérité) : ni la vue 3D ni la vue + conning ne montrent le vent ou le courant de l'exercice.
static func role_avec_environnement(nom_role: String) -> bool:
	return nom_role == Protocole.FENETRE_TOUT_EN_UN


## 0.16.0 (règle 4) : mini-carte en incrustation sur la vue 3D (F4 ; positions de vérité) dans la tout-en-un seulement.
static func role_avec_mini_carte(nom_role: String) -> bool:
	return nom_role == Protocole.FENETRE_TOUT_EN_UN


## 0.13.2 (décision d'ETDEL) : vrai pour une fenêtre qui donne des ordres (tout-en-un, conning) ; les autres
## affichent seulement.
static func role_conduit(nom_role: String) -> bool:
	return Protocole.fenetre_admise(nom_role, Protocole.FENETRES_CONDUITE)


## Disposition selon le rôle de la fenêtre : tout_en_un (tout), conning (pupitre en grand dans la console, conning à
## droite, sans panneau de commandes), vue3d (passerelle 3D seule, mini-carte par F4) ; ecdis (J18) : écran ECDIS sur
## toute la carte, carte 2D non dessinée, sans indicateur du vent ni pupitre ni panneaux ; radar (J20) : écran radar sur
## toute la carte, sans pupitre ni panneaux.
func appliquer_role(nom_role: String) -> void:
	role = nom_role
	_client.fenetre = nom_role
	var panneau := get_node("Disposition/Corps/Panneau") as Control
	var tout_en_un := nom_role == Protocole.FENETRE_TOUT_EN_UN
	# 0.16.0 : vue_conning : vue 3D en haut, bande d'instruments à onglets en bas.
	var bande := nom_role == Protocole.FENETRE_VUE_CONNING
	# J7 : conning et rôles d'onglets (seuls ou regroupés) : le conning à onglets occupe toute la fenêtre.
	var pleine := not tout_en_un and not bande and not ConningOnglets.onglets_des_roles(nom_role).is_empty()
	# 0.16.0 : vue 3D chargée à la demande, par les rôles qui l'affichent, dans une application qui l'embarque.
	if role_avec_3d(nom_role) and Applications.avec_3d(application) and _passerelle == null:
		_creer_passerelle()
	_carte.visible = not pleine
	_afficher_radar(nom_role == Protocole.FENETRE_RADAR)
	_manoeuvre.visible = tout_en_un
	panneau.visible = tout_en_un
	_conning.visible = tout_en_un          # J7 : conning en texte de la tout-en-un (fenêtre conning : à onglets)
	_commandes.visible = tout_en_un
	_commandes.par_groupe = role_conduit(nom_role) and not tout_en_un
	_pupitre.lecture_seule = not role_conduit(nom_role)
	_installer_onglets(nom_role, tout_en_un, pleine, bande)
	_placer_pupitre(pleine or bande, not role_avec_pupitre(nom_role))
	_fenetre_touches.masquees = [] if role_avec_pupitre(nom_role) else ["pupitre"]
	_remplir_aide()
	_charger_son(nom_role)
	if (nom_role == Protocole.FENETRE_VUE3D or bande) and not mode_passerelle:
		basculer_passerelle(true)
	elif not role_avec_3d(nom_role) and mode_passerelle:
		basculer_passerelle(false)
	basculer_mini_carte(mini_carte_ouverte)      # 0.16.0 : mini-carte dans la tout-en-un seulement
	_carte.etiquettes_navires = true
	if _mini_carte != null:
		_mini_carte.etiquettes_navires = true
	# J18 : écran ECDIS sur la carte, carte 2D non dessinée dessous.
	var ecdis := nom_role == Protocole.FENETRE_ECDIS
	_carte.autres_navires = not ecdis
	# J18 : l'écran ECDIS occupe toute la fenêtre, comme l'appareil (F1 et F2 restent actifs, en surimpression).
	(get_node("Disposition/Bandeau") as Control).visible = not ecdis
	if not role_avec_environnement(nom_role):
		_indicateur.regler(null, 0.0)
	_afficher_ecdis(ecdis)
	_carte.regler_dessin(not ecdis and not mode_passerelle)
	_bouton_reglages.visible = role_avec_3d(nom_role) and Applications.avec_3d(application)
	_badge_essai.visible = tout_en_un
	get_window().title = "%s — %s" % [Applications.NOMS[application], texte_role(nom_role)]
	_activer_commandes()


## J18 : écran ECDIS sur la carte et ses incrustations (rôle ecdis) ; le bandeau d'alerte, les notifications et le
## message de connexion restent au-dessus. Il reçoit la zone, les cartes S-57 du paquet et la description déjà connues.
func _afficher_ecdis(afficher: bool) -> void:
	if afficher and _ecdis == null:
		_ecdis = EcranEcdis.new()
		_ecdis.name = "EcranEcdis"
		_ecdis.essai = _arguments.ecdis_essai
		if _client.bienvenue != null:
			_ecdis.regler_periode_etats(_client.bienvenue.periode_etats)
		_carte.add_child(_ecdis)
		_carte.move_child(_ecdis, (%BandeauAlerte as Control).get_index())
		_client.carte_s57_recue.connect(func(fichier: Protocole.FichierPaquet, donnees: Dictionary) -> void:
			if _client.zone != null:
				_ecdis.ajouter_rendu(_client.zone.nom, fichier.chemin, donnees))
		if _client.zone != null:
			_ecdis.afficher_zone(_client.zone)
		if _description != null:
			_ecdis.afficher_description(_description)
		# J18, étape 4 : alertes de l'ECDIS (« ecdis:… ») acquittées au serveur, pour toutes ses fenêtres du navire.
		_ecdis.regler_envoi_acquittement(func(alarme: String) -> int:
			return _client.envoyer_acquittement(_client.navire_conduit, alarme))
		_client.vouloir_cartes_s57()
	if _ecdis != null:
		_ecdis.visible = afficher
		_ecdis.set_process(afficher)


## J20 : écran radar sur la carte et ses incrustations (rôle radar) ; le bandeau d'alerte, les notifications et le
## message de connexion restent au-dessus. Hors du rôle radar, masqué et arrêté.
func _afficher_radar(afficher: bool) -> void:
	if afficher and _radar == null:
		_radar = EcranRadar.new()
		_radar.name = "EcranRadar"
		_radar.client = _client
		_radar.port_video = _arguments.port_radar
		_radar.essai = _arguments.radar_essai
		_carte.add_child(_radar)
		_carte.move_child(_radar, (%BandeauAlerte as Control).get_index())
	if _radar != null:
		_radar.visible = afficher
		_radar.set_process(afficher)


## Pupitre : dans l'onglet Conduite du conning à onglets (fenêtre conning : placé et mis à l'échelle par l'onglet,
## aux couleurs du conning), sinon sur la carte (Tab, thème sombre) ; masqué pour les rôles sans pupitre et les fenêtres
## d'onglets sans conduite. 0.16.0 : vue_conning : dans la Conduite de la bande d'instruments, à droite des cadrans
## (Tab sans effet).
func _placer_pupitre(pleine: bool, sans_pupitre: bool) -> void:
	var conduite := _onglets.conduite if _onglets != null and pleine else null
	if conduite != null and conduite.pupitre == _pupitre:
		if _pupitre.get_parent() != conduite:
			_pupitre.reparent(conduite, false)
		_pupitre.place_par_parent = true
		_pupitre.plein = role == Protocole.FENETRE_VUE_CONNING
		_pupitre.bande = role == Protocole.FENETRE_VUE_CONNING
		_pupitre.titre = "COMMAND"
		_pupitre.palette = _onglets.palette
		_pupitre.visible = _onglets.onglet_choisi() == ConningOnglets.CONDUITE
		conduite.placer_pupitre()
	else:
		if _pupitre.get_parent() != _carte:
			_pupitre.reparent(_carte, false)
		_pupitre.place_par_parent = false
		_pupitre.plein = false
		_pupitre.bande = false
		_pupitre.titre = "CONTROLS"
		_pupitre.palette = Palette.new()
		_pupitre.visible = _pupitre.affiche and not sans_pupitre and not pleine
		_pupitre.placer()
	_placer_notification()


## J7 : conning à onglets selon le rôle : barre compacte en tête du panneau de la tout-en-un (onglets en incrustation
## sur la carte), en pleine fenêtre pour le conning et les rôles d'onglets, absent sinon ; 0.16.0 : en bande sous la vue
## 3D (`bande`, vue_conning), avec sa poignée.
func _installer_onglets(nom_role: String, tout_en_un: bool, pleine: bool, bande := false) -> void:
	if _poignee != null:
		_poignee.visible = bande
	if _bande != null:
		_bande.visible = bande
	if not tout_en_un and not pleine and not bande:
		if _onglets != null:
			_onglets.visible = false
		if _incrustation != null:
			_incrustation.visible = false
		return
	if _onglets == null:
		_onglets = ConningOnglets.new()
		_onglets.name = "ConningOnglets"
	if tout_en_un and _incrustation == null:
		_incrustation = ColorRect.new()
		_incrustation.name = "IncrustationOnglets"
		_incrustation.mouse_filter = Control.MOUSE_FILTER_STOP
		_incrustation.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_incrustation.offset_left = 12.0
		_incrustation.offset_top = 12.0
		_incrustation.offset_right = -12.0
		_incrustation.offset_bottom = -56.0
		_incrustation.visible = false
		_carte.add_child(_incrustation)
		_carte.move_child(_incrustation, (%BandeauAlerte as Control).get_index())
	if bande:
		_creer_bande()
		_bande.visible = true
		_poignee.visible = true
	var parent: Node = get_node("Disposition/Corps/Panneau/Defilement/Colonne") if tout_en_un \
			else _bande if bande else get_node("Disposition/Corps")
	if _onglets.get_parent() != parent:
		if _onglets.get_parent() != null:
			_onglets.get_parent().remove_child(_onglets)
		parent.add_child(_onglets)
	parent.move_child(_onglets, 0)
	_onglets.visible = true
	_onglets.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_onglets.size_flags_vertical = Control.SIZE_FILL if tout_en_un or bande else Control.SIZE_EXPAND_FILL
	_onglets.custom_minimum_size = Vector2.ZERO
	_onglets.incrustation = _incrustation if tout_en_un else null
	_onglets.bande = bande
	_onglets.configurer(nom_role, tout_en_un, _pupitre if pleine or bande else null, _commandes, _sons)
	# 0.16.0 : Callables du poste (contrat J9a § 5) : afficheurs, transpondeur AIS, prise de commande.
	_onglets.identite_fenetre = identite_fenetre()
	_onglets.envoyer_afficheur = func(instrument: String, marche: bool, copie: String) -> int:
		return _client.envoyer_afficheur(_client.navire_conduit, instrument, marche, copie)
	_onglets.envoyer_ais = func(en_service: Variant, statut: Variant) -> int:
		return _client.envoyer_ais(_client.navire_conduit, en_service, statut)
	_onglets.prendre_commande = func() -> int:
		return _client.prendre_commande(_client.navire_conduit, Protocole.GROUPE_SAFRANS)
	# 0.20.0 (J11b) : Callables des appareils réels (données de voyage AIS du FA-170, pilote du NAVIPILOT 4000, feux du
	# tableau NL95, signaux de l'automate Zöllner) ; le serveur contrôle droits et bornes comme pour les onglets.
	_onglets.envoyer_voyage_ais = func(voyage: Dictionary) -> int:
		return _client.envoyer_ais(_client.navire_conduit, null, null, voyage)
	_onglets.envoyer_pilote = func(reglages: Dictionary) -> int:
		return _client.envoyer_pilote(_client.navire_conduit, reglages)
	_onglets.envoyer_feux = func(ordre: Dictionary) -> int:
		return _client.envoyer_feux(_client.navire_conduit, ordre)
	_onglets.envoyer_signal = func(action: String, motif: PackedFloat64Array) -> int:
		return _client.envoyer_signal(_client.navire_conduit, action, motif)
	_placer_bande()
	for appareil: Control in _onglets.appareils.values():
		if "seuil_option" in appareil:
			appareil.set("seuil_option", _arguments.seuil_hsq)    # --seuil-hsq : seuil par défaut du sondeur
	if _onglets.feux != null:
		_onglets.feux.envoyer = func(ordre: Dictionary) -> int:
			return _client.envoyer_feux(_client.navire_conduit, ordre)
		_onglets.feux.envoyer_marques = func(lettres: String) -> int:
			return _client.envoyer_marques(_client.navire_conduit, lettres)
	if _onglets.pilote != null:
		_onglets.pilote.envoyer = func(reglages: Dictionary) -> int:
			if spectatrice():
				return -1                   # 07/11/2026 : la fenêtre ne tient pas tous les safrans : rien n'est envoyé
			return _client.envoyer_pilote(_client.navire_conduit, reglages)
	if _onglets.signaux != null:
		_onglets.signaux.cle_son = "actif_" + nom_role
		_onglets.signaux.envoyer = func(action: String, motif: PackedFloat64Array) -> int:
			return _client.envoyer_signal(_client.navire_conduit, action, motif)
	if _onglets.vue != null:
		_onglets.vue.envoyer = _envoyer_vue
		# 0.17.0 (J9b) : arc de l'onglet Vue sur l'ensemble des écrans de vue de la cabine.
		var arc := _arguments.arc_panorama if not _arguments.arc_panorama.is_empty() else _arguments.panorama
		if not arc.is_empty() and _onglets.vue.has_method("regler_panorama"):
			_onglets.vue.regler_panorama(arc)
	# 0.15.2 : acquittement d'une alarme, au serveur (toutes les fenêtres du navire).
	_onglets.alarmes.envoyer = func(alarme: String) -> int:
		return _client.envoyer_acquittement(_client.navire_conduit, alarme)
	if not _arguments.onglet.is_empty():
		_onglets.choisir_onglet(_arguments.onglet)
	if _description != null:
		_onglets.afficher_navire(_description)
	_activer_commandes()


## J7 : ordre de l'onglet Vue (poste du protocole, degrés ; "" et NAN : inchangés) : envoyé au serveur, qui le relaie
## aux fenêtres vue 3D du navire ; dans la tout-en-un, appliqué aussi à sa propre passerelle 3D.
func _envoyer_vue(poste_vue: String, azimut: float, site: float, champ: float, recul := NAN) -> int:
	if role_avec_3d(role) and role != Protocole.FENETRE_VUE3D and _passerelle != null:   # tout-en-un, vue_conning
		if not mode_passerelle:
			basculer_passerelle(true)
		appliquer_vue(poste_vue, azimut, site, champ, recul)
		_noter_vue(recul)                   # 0.15.1 : ordre de l'onglet, pas un changement à republier
	return _client.envoyer_vue(_client.navire_conduit, poste_vue, NAN if is_nan(azimut) else deg_to_rad(azimut),
			NAN if is_nan(site) else deg_to_rad(site), NAN if is_nan(champ) else deg_to_rad(champ), recul)


## Vue ordonnée ou reçue : rien à republier, sauf un recul que la timonerie a borné (les autres fenêtres le sauront).
func _noter_vue(recul: float) -> void:
	_vue_connue = vue_passerelle()
	if not is_nan(recul):
		_vue_connue[4] = recul


## J7 : point de vue appliqué à la passerelle 3D (poste du protocole, degrés ; "" et NAN : inchangés).
func appliquer_vue(poste_vue: String, azimut: float, site: float, champ: float, recul := NAN) -> void:
	if _passerelle == null:
		return
	var interne := PostesVue.poste_du_protocole(poste_vue)
	if not interne.is_empty():
		_choisir_poste(interne)
	if not is_nan(azimut) or not is_nan(site):
		_passerelle.regler_regard(float(_passerelle.lacet) if is_nan(azimut) else azimut,
				float(_passerelle.site) if is_nan(site) else site)
	if not is_nan(champ):
		_passerelle.regler_champ(champ)
	if not is_nan(recul):
		_passerelle.regler_recul(recul)


## 0.15.1 : état du pilote automatique d'un navire (serveur) : affiché par l'onglet Pilote auto s'il s'agit du navire
## suivi.
func _sur_pilote(etat_pilote: Protocole.EtatPilote) -> void:
	if _onglets != null and etat_pilote.navire == _client.navire_conduit:
		_onglets.afficher_pilote(etat_pilote)


## Commande par groupe (07/11/2026) : qui tient quoi sur le navire conduit, repris par les commandes (pupitre compris).
func _appliquer_commande() -> void:
	_commandes.afficher_commande(_client.commande_navire.get("groupes", {}),
			_client.bienvenue.fenetre_id if _client.bienvenue != null else "")


## 0.15.2 : alarmes acquittées d'un navire (serveur) : reprises par les onglets s'il s'agit du navire suivi (buzzer
## coupé et titre éclairé fixe dans toutes les fenêtres du navire).
func _sur_acquittements(navire: String, acquittements: Dictionary) -> void:
	if _onglets != null and navire == _client.navire_conduit:
		_onglets.afficher_acquittements(acquittements)
	if _ecdis != null and navire == _client.navire_conduit:
		_ecdis.afficher_acquittements(acquittements)


## J7 : point de vue relayé par le serveur (onglet Vue d'une autre fenêtre du navire) : appliqué par une vue 3D (et une
## tout-en-un sur sa passerelle) ; le dernier ordre reçu l'emporte sur le clavier et la souris.
func _sur_vue(vue: Protocole.Vue) -> void:
	if not (_arguments.arc_panorama + _arguments.panorama).is_empty():
		vue.panorama = null                 # écrans de la ligne de commande : inconnus du serveur
	if _onglets != null and vue.navire == _client.navire_conduit:
		_onglets.afficher_vue(vue)
	if vue.navire != _client.navire_conduit or not mode_passerelle:
		return
	appliquer_vue(vue.poste, NAN if is_nan(vue.azimut) else rad_to_deg(vue.azimut),
			NAN if is_nan(vue.site) else rad_to_deg(vue.site), NAN if is_nan(vue.champ) else rad_to_deg(vue.champ),
			vue.recul)
	_noter_vue(vue.recul)                   # 0.15.1 : vue reçue, pas renvoyée
	_notifier("Vue pilotée par l'onglet Vue — " + _texte_poste())


## J7 : signal sonore d'un navire relayé par le serveur : joué atténué selon la distance (sons.gd).
func _sur_son(son: Protocole.Son) -> void:
	_sons.jouer(son)


## J7 : son de cette fenêtre (réglage local par rôle, user://signaux.cfg) ; défaut : en service pour les fenêtres qui
## voient ou conduisent le navire (tout-en-un, vue 3D, conning, signaux), coupé pour les autres.
func _charger_son(nom_role: String) -> void:
	var defaut := false
	for partie in Protocole.roles_fenetre(nom_role):
		defaut = defaut or partie in [Protocole.FENETRE_TOUT_EN_UN, Protocole.FENETRE_VUE3D, Protocole.FENETRE_CONNING,
				Protocole.FENETRE_SIGNAUX, Protocole.FENETRE_VUE_CONNING, Protocole.APPAREIL_ZOELLNER]
	_sons.actif = defaut
	var fichier := ConfigFile.new()
	if fichier.load(OngletSignaux.fichier_reglages) == OK:
		var valeur: Variant = fichier.get_value("son", "actif_" + nom_role, defaut)
		if typeof(valeur) == TYPE_BOOL:
			_sons.actif = valeur


# --- Réglages de la cabine (0.15.1) : niveau de rendu de la vue 3D ---------------------------------------------

## Bouton « Réglages » du bandeau, avant « Touches » : menu du niveau de rendu de la vue 3D (fenêtres à vue 3D).
func _creer_reglages() -> void:
	_bouton_reglages = MenuButton.new()
	_bouton_reglages.name = "BoutonReglages"
	_bouton_reglages.text = "Réglages"
	_bouton_reglages.flat = false
	_bouton_reglages.focus_mode = Control.FOCUS_NONE
	_bouton_reglages.tooltip_text = "Niveau de rendu de la vue 3D"
	var touches_bouton := %BoutonTouches as Control
	touches_bouton.get_parent().add_child(_bouton_reglages)
	touches_bouton.get_parent().move_child(_bouton_reglages, touches_bouton.get_index())
	var menu := _bouton_reglages.get_popup()
	menu.name = "MenuReglages"
	menu.id_pressed.connect(func(id: int) -> void:
		if id >= 0 and id < Rendu.NIVEAUX.size():
			choisir_rendu(Rendu.NIVEAUX[id])
		elif id == ID_MODELES_TIERS:
			choisir_modeles_tiers(not Rendu.modeles_tiers_permis())
		elif id == ID_A_PROPOS:
			ouvrir_a_propos())
	_bouton_reglages.about_to_popup.connect(_rafraichir_reglages)
	_rafraichir_reglages()


## Menu « Réglages » : niveau en vigueur coché, moteur de rendu en cours, ce qu'un changement de moteur entraîne.
func _rafraichir_reglages() -> void:
	var menu := _bouton_reglages.get_popup()
	menu.clear()
	menu.add_separator("Rendu de la vue 3D")
	for i in Rendu.NIVEAUX.size():
		menu.add_radio_check_item(str(Rendu.LIBELLES[Rendu.NIVEAUX[i]]), i)
		menu.set_item_checked(menu.get_item_index(i), Rendu.NIVEAUX[i] == Rendu.niveau)
	# 0.18.0 : modèles 3D téléchargés (modeles_tiers/, chaîne d'import), nos modèles générés en secours.
	menu.add_check_item("Modèles 3D téléchargés", ID_MODELES_TIERS)
	menu.set_item_checked(menu.get_item_index(ID_MODELES_TIERS), Rendu.modeles_tiers_permis())
	menu.add_separator()
	var moteur := RenderingServer.get_current_rendering_method()
	menu.add_item("Moteur en cours : " + Rendu.texte_moteur(
			Rendu.COMPATIBILITE if moteur == Rendu.METHODE_COMPATIBILITE else Rendu.STANDARD), 100)
	menu.set_item_disabled(menu.get_item_index(100), true)
	menu.add_item("Autre moteur : la fenêtre redémarre (même rôle, même navire)", 101)
	menu.set_item_disabled(menu.get_item_index(101), true)
	if not ReglagesLocaux.ecriture_permise():
		menu.add_item("Choix non gardé (--sans-reglages)", 102)
		menu.set_item_disabled(menu.get_item_index(102), true)
	menu.add_separator()
	menu.add_item("À propos", ID_A_PROPOS)


## 0.18.0 : modèles 3D téléchargés permis ou non (réglage gardé, sauf --sans-reglages) ; les navires de la vue 3D
## sont reconstruits aussitôt.
func choisir_modeles_tiers(oui: bool) -> void:
	Rendu.regler_modeles_tiers(oui, ReglagesLocaux.ecriture_permise())
	if _passerelle != null and _client != null and _client.navires != null:
		_passerelle.afficher_navires(_client.navires, _client.navire_conduit)
	_rafraichir_reglages()
	_notifier("Modèles 3D téléchargés : %s" % ("oui" if oui else "non (modèles générés)"))


## 0.25.0 : « À propos » : version, sources et droits de la zone chargée (ils ne sont plus sur les vues ni sur les cartes).
func ouvrir_a_propos() -> void:
	var texte := "Pytheas %s — ETDEL © 2026\n\nSources de la zone :\n" % str(ProjectSettings.get_setting("application/config/version", ""))
	for mention in _mentions_zone:
		texte += "• %s\n" % mention
	if _mentions_zone.is_empty():
		texte += "• aucune zone chargée\n"
	texte += ("\nÉtoiles : HYG Database v4.4, David Nash (astronexus), codeberg.org/astronexus/hyg, CC BY-SA 4.0 "
			+ "(creativecommons.org/licenses/by-sa/4.0) ; extrait jusqu'à la magnitude 6, sous la même licence.\n")
	var dialogue := AcceptDialog.new()
	dialogue.title = "À propos"
	dialogue.dialog_text = texte
	dialogue.dialog_autowrap = true
	dialogue.min_size = Vector2i(720, 0)
	dialogue.confirmed.connect(dialogue.queue_free)
	dialogue.canceled.connect(dialogue.queue_free)
	add_child(dialogue)
	dialogue.popup_centered()


## Niveau de rendu choisi dans « Réglages » : gardé (sauf --sans-reglages) ; même moteur : appliqué à la vue 3D tout de
## suite (« a_chaud ») ; autre moteur : relance de la fenêtre au même rôle et sur le même navire (« relance »), ou, si
## elle n'est pas permise (capture, essai automatique), au prochain démarrage (« prochain_demarrage ») ; "" : niveau
## inconnu ou inchangé.
func choisir_rendu(nom: String) -> String:
	if not Rendu.est_niveau(nom) or nom == Rendu.niveau:
		return ""
	Rendu.garder(nom)
	if Rendu.methode(nom) == RenderingServer.get_current_rendering_method():
		Rendu.niveau = nom
		if _passerelle != null:
			_passerelle.appliquer_rendu()
		_rafraichir_reglages()
		_notifier("Rendu de la vue 3D : %s" % Rendu.LIBELLES[nom])
		return "a_chaud"
	derniere_relance = arguments_relance_cabine(nom)
	if not permission_relance.call():
		_notifier("Rendu « %s » : pris en compte au prochain démarrage." % Rendu.LIBELLES[nom])
		return "prochain_demarrage"
	_notifier("Rendu « %s » : la fenêtre redémarre avec le moteur %s (même rôle, même navire)…" % [
			Rendu.LIBELLES[nom], Rendu.texte_moteur(nom)])
	print("PHILEAS rendu %s choisi dans la cabine : relance de la fenêtre %s" % [nom, " ".join(derniere_relance)])
	if relance_effective:
		get_tree().create_timer(1.5).timeout.connect(_relancer.bind(nom, derniere_relance))
	return "relance"


## Arguments de Phileas d'une relance au niveau `nom` : même rôle, même navire, même serveur et mêmes ports (le port
## UDP annoncé par le serveur fait foi).
func arguments_relance_cabine(nom: String) -> PackedStringArray:
	var port_udp := _client.bienvenue.port_udp if _client.bienvenue != null else _arguments.port_udp
	return Rendu.arguments_cabine(OS.get_cmdline_user_args(), nom, _arguments.serveur, _arguments.port_tcp, port_udp,
			_client.navire_conduit, role, _par_accueil)


func _relancer(nom: String, arguments: PackedStringArray) -> void:
	if _quitte:
		return
	if not Rendu.relancer_cabine(nom, arguments):
		_notifier("Relance impossible : rendu « %s » pris en compte au prochain démarrage." % Rendu.LIBELLES[nom])
		return
	_quitte = true
	_client.deconnecter()
	_sons.arreter()
	get_tree().quit(Rendu.CODE_SORTIE_RELANCE)


## Écran d'accueil (Phileas lancé sans option) : adresse du serveur, puis navire et rôle.
func ouvrir_accueil() -> void:
	_par_accueil = true
	if _accueil == null:
		_accueil = Accueil.new()
		_accueil.name = "Accueil"
		_accueil.application = application      # 0.16.0 : seuls les rôles de l'application
		add_child(_accueil)
		_accueil.connexion_demandee.connect(_sur_connexion_demandee)
		_accueil.configuration_demandee.connect(_sur_configuration_demandee)      # 0.17.0
		_accueil.embarquement_demande.connect(_sur_embarquement)
		_accueil.rendu_change.connect(func(_niveau: String) -> void:
			if _passerelle != null:
				_passerelle.appliquer_rendu())
	_accueil.ouvrir(_arguments.serveur, _arguments.port_tcp, _arguments.accueil)
	_accueil.choisir_role(role)
	if _client.session_etablie():
		# Rouvert après un refus : session ouverte, étape du navire et du rôle directement.
		if _salle != null:
			_accueil.afficher_salle(_salle)
	else:
		# 0.13.2 : session sans navire jusqu'à l'embarquement (aucun navire occupé, aucun refus à l'arrivée).
		_client.sans_navire = true
		_client.navire_demande = ""
		if _arguments.accueil and connexion_automatique:
			_sur_connexion_demandee(_arguments.serveur, _arguments.port_tcp)    # --accueil : connecté d'office (essais)
	_rafraichir_connexion()


func _sur_connexion_demandee(adresse: String, port: int) -> void:
	_arguments.serveur = adresse
	_arguments.port_tcp = port
	_client.connecter(adresse, port)


## 0.17.0 : choix « Écran de cabine » de l'écran d'accueil : la fenêtre se signale au serveur et attend son affectation.
func _sur_configuration_demandee(adresse: String, port: int) -> void:
	_arguments.serveur = adresse
	_arguments.port_tcp = port
	if _accueil != null:
		_accueil.visible = false
		_accueil.queue_free()
		_accueil = null
	_par_accueil = false
	devenir_ecran_de_cabine()
	_client.deconnecter()
	_client.connecter(adresse, port)


func _sur_embarquement(navire: String, nom_role: String) -> void:
	appliquer_role(nom_role)
	_accueil.visible = false
	_accueil.queue_free()
	_accueil = null
	if navire.is_empty():
		return
	_motif_refus = ""
	_navire_refuse = ""
	# 0.13.2 : navire et rôle de la fenêtre partent ensemble (message cabine) ; le serveur applique la règle de la
	# fenêtre tout-en-un exclusive et peut refuser (écran d'accueil rouvert, avec le motif).
	_choix_envoye = navire
	_client.choisir_navire(navire, nom_role)
	_rafraichir_connexion()


func _process_accueil() -> void:
	if _accueil != null and _accueil.visible:
		_accueil.afficher_connexion(_client.etat_connexion, _client.message_connexion, _client.dernier_echec)


# --- Passerelle 3D (J12a) -------------------------------------------------------------------------------

## Vue 3D sous les incrustations de la carte, et mini-carte (seconde carte_2d) dans un cadre en haut à gauche. 0.16.0 :
## créées à la demande (load : rien de la 3D n'est préchargé par le poste), à la première fenêtre qui les affiche ; ce
## que le client sait déjà (zone, navires, salle) leur est donné, puis les options de départ (--passerelle, --vue…).
func _creer_passerelle() -> void:
	var script_passerelle := load(CHEMIN_PASSERELLE) as Script if ResourceLoader.exists(CHEMIN_PASSERELLE) else null
	var script_cadre := load(CHEMIN_CADRE_MINI_CARTE) as Script if ResourceLoader.exists(CHEMIN_CADRE_MINI_CARTE) \
			else null
	if script_passerelle == null or script_cadre == null:
		print("PHILEAS vue 3D absente de %s" % Applications.NOMS[application])
		return
	_passerelle = script_passerelle.new()
	_passerelle.name = "Passerelle3D"
	_passerelle.brancher_decor3d(_client)          # 0.21.0 (J11c) : décor 3D en tuiles
	_passerelle.draw.connect(func() -> void:            # hors de l'image utile : noir
		_passerelle.draw_rect(Rect2(0.0, -_passerelle.position.y, _carte.size.x, _passerelle.position.y), Color.BLACK)
		_passerelle.draw_rect(Rect2(0.0, _passerelle.size.y, _carte.size.x,
				_carte.size.y - _passerelle.position.y - _passerelle.size.y), Color.BLACK))
	_carte.resized.connect(_placer_image)
	_passerelle.visible = false
	_carte.add_child(_passerelle)
	_carte.move_child(_passerelle, 0)
	_placer_image()
	# J8 : cadre déplaçable et redimensionnable (vue3d/cadre_mini_carte.gd), place gardée ; la mini-carte y glisse
	# aussi au bouton gauche (le fond se déplace, la vue 3D ne tourne pas).
	_cadre_mini = script_cadre.new()
	_cadre_mini.name = "CadreMiniCarte"
	_cadre_mini.visible = false
	_carte.add_child(_cadre_mini)
	_carte.move_child(_cadre_mini, 1)
	_mini_carte = Carte2D.new()
	_mini_carte.name = "MiniCarte"
	if _carte_tuiles != null:
		_carte_tuiles.ajouter_carte(_mini_carte)
	_mini_carte.clip_contents = true
	_mini_carte.glisser_gauche = true
	_mini_carte.etiquettes_navires = true
	_cadre_mini.porter(_mini_carte)
	_cadre_mini.bouton_suivre.pressed.connect(func() -> void:
		if not _mini_carte.est_suivi():
			_mini_carte.basculer_suivi())
	# Plan des points de vue : enfant de la passerelle (visible avec elle), en bas à gauche.
	_plan_postes = PlanPostes.new()
	_plan_postes.name = "PlanPostes"
	_plan_postes.passerelle = _passerelle
	_passerelle.add_child(_plan_postes)
	_plan_postes.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_plan_postes.poste_choisi.connect(_choisir_poste)
	_placer_mini_carte()
	_mini_carte.regler_touche_suivi(touches.texte_groupe(["suivre"]))
	_mini_carte.nouvelle_session(_client.navire_conduit)
	if _client.zone != null:
		_mini_carte.afficher_zone(_client.zone)
		_passerelle.afficher_zone(_client.zone)
	if _client.navires != null:
		_mini_carte.afficher_navires(_client.navires, _client.navire_conduit)
		_passerelle.afficher_navires(_client.navires, _client.navire_conduit)
		_plan_postes.afficher_navire(_client.navires.navire(_client.navire_conduit))
	if _salle != null:
		_passerelle.regler_debut(_salle.preparation.debut)
	if _arguments.passerelle:
		basculer_passerelle(true)
	_passerelle.choisir_poste(_arguments.vue)
	if not is_nan(_arguments.regard) or _arguments.site != 0.0:
		_passerelle.regler_regard(_arguments.regard if not is_nan(_arguments.regard) else float(_passerelle.lacet),
				_arguments.site)
	if _arguments.mini_carte:
		basculer_mini_carte(true)
	if not is_nan(_arguments.champ):
		_passerelle.regler_champ(_arguments.champ)
	if _arguments.sans_navire:
		_passerelle.navire_masque = true
	# 0.17.0 (J9b) : vue panoramique : écrans de vue de ce PC (le premier : cette fenêtre ; les autres : fenêtres de la
	# passerelle, même monde 3D), azimuts et champs calculés par le serveur depuis la cabine dessinée.
	if not _arguments.panorama.is_empty() and _passerelle.has_method("regler_panorama"):
		_passerelle.regler_panorama(_arguments.panorama)


## Vue 3D posée dans l'image utile de l'écran (configurateur des cabines, « Hauteur utile »).
func _placer_image() -> void:
	if _passerelle == null:
		return
	var image: Rect2 = Panorama.image_utile(_image_utile.x, _image_utile.y, get_viewport_rect().size.y,
			_carte.get_global_rect())
	_passerelle.position = image.position
	_passerelle.size = image.size
	_passerelle.queue_redraw()
	_placer_mini_carte()


## Passerelle 3D (vrai) ou carte 2D : la carte garde ses incrustations ; son dessin est masqué sous la vue 3D. 0.16.0 :
## sans vue 3D (Phileas Instruments, rôle sans 3D), la carte reste.
func basculer_passerelle(passerelle: bool) -> void:
	if passerelle and _passerelle == null and Applications.avec_3d(application):
		_creer_passerelle()
	if _passerelle == null:
		mode_passerelle = false
		_carte.regler_dessin(true)
		return
	mode_passerelle = passerelle
	_passerelle.visible = passerelle
	(%Attributions as Label).visible = not passerelle   # 0.25.0 : rien sur la vue 3D
	_carte.regler_dessin(not passerelle)
	basculer_mini_carte(mini_carte_ouverte)
	_notifier("Passerelle 3D — %s" % _texte_poste() if passerelle else "Carte")


## Mini-carte en incrustation sur la passerelle 3D (ouverte : vrai) ; gardée pour le prochain passage en 3D ; 0.16.0 :
## affichée dans la tout-en-un seulement (positions de vérité).
func basculer_mini_carte(ouverte: bool) -> void:
	mini_carte_ouverte = ouverte
	if _cadre_mini != null:
		_cadre_mini.visible = mode_passerelle and ouverte and role_avec_mini_carte(role)


func _choisir_poste(nom: String) -> void:
	if _passerelle == null:
		return
	_passerelle.choisir_poste(nom)
	if mode_passerelle:
		_notifier("Passerelle 3D — " + _texte_poste())


func _texte_poste() -> String:
	if _passerelle == null:
		return ""
	var nom := str(PostesVue.NOMS_POSTES.get(_passerelle.poste, "timonerie"))
	var recul := float(_passerelle.recul)
	if _passerelle.poste != PostesVue.TIMONERIE or is_zero_approx(recul):
		return nom
	return ("%s, yeux %.2f m en %s" % [nom, absf(recul), "arrière" if recul > 0.0 else "avant"]).replace(".", ",")


## Carte que commandent les touches de la carte : la mini-carte sur la passerelle, la carte sinon.
func _carte_active() -> Carte2D:
	return _mini_carte if mode_passerelle and _mini_carte != null else _carte


## Mini-carte : place gardée (J8 ; défaut : 38 % de la largeur et 45 % de la hauteur de la zone de la carte, en haut
## à gauche) ; plan des points de vue en bas à gauche.
func _placer_mini_carte() -> void:
	if _cadre_mini == null:
		return
	_cadre_mini.placer(_carte.size)
	if _plan_postes != null:
		_plan_postes.size = PlanPostes.TAILLE
		_plan_postes.position = Vector2(12.0, _passerelle.size.y - PlanPostes.TAILLE.y - 60.0)
		_passerelle.placer_jumelles()


# --- Bande d'instruments de vue_conning (0.16.0) ------------------------------------------------------------------

## Bande d'instruments (sous la poignée, en bas de la fenêtre) : le conning à onglets, sur toute la largeur.
func _creer_bande() -> void:
	if _bande != null:
		return
	_creer_poignee()
	_bande = HBoxContainer.new()
	_bande.name = "BandeInstruments"
	_bande.add_theme_constant_override("separation", 0)
	_bande.size_flags_vertical = Control.SIZE_FILL
	get_node("Disposition").add_child(_bande)


## Poignée entre la vue 3D et la bande : glisser vers le haut ou le bas règle la hauteur de la bande (gardée).
func _creer_poignee() -> void:
	if _poignee != null:
		return
	_poignee = Control.new()
	_poignee.name = "PoigneeBande"
	_poignee.custom_minimum_size = Vector2(0.0, HAUTEUR_POIGNEE)
	_poignee.mouse_default_cursor_shape = Control.CURSOR_VSIZE
	_poignee.mouse_filter = Control.MOUSE_FILTER_STOP
	_poignee.draw.connect(func() -> void:
		_poignee.draw_rect(Rect2(Vector2.ZERO, _poignee.size), Habillage.FOND)
		var milieu := _poignee.size * 0.5
		_poignee.draw_line(milieu - Vector2(24.0, 0.0), milieu + Vector2(24.0, 0.0), Habillage.BORDURE, 2.0))
	_poignee.gui_input.connect(_sur_poignee)
	get_node("Disposition").add_child(_poignee)


func _sur_poignee(evenement: InputEvent) -> void:
	var mouvement := evenement as InputEventMouseMotion
	if mouvement != null and (mouvement.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
		regler_bande(fraction_bande - mouvement.relative.y / maxf(get_viewport_rect().size.y, 1.0))
	var bouton := evenement as InputEventMouseButton
	if bouton != null and bouton.button_index == MOUSE_BUTTON_LEFT and not bouton.pressed:
		_garder_bande()


## Part de la hauteur de la fenêtre prise par la bande d'instruments (bornée).
func regler_bande(fraction: float) -> void:
	fraction_bande = clampf(fraction, BANDE_MIN, BANDE_MAX)
	_placer_bande()


## Hauteur de la bande d'instruments (vue_conning) selon la fenêtre.
func _placer_bande() -> void:
	if role != Protocole.FENETRE_VUE_CONNING or _bande == null:
		return
	var hauteur := roundf(clampf(fraction_bande, BANDE_MIN, BANDE_MAX) * get_viewport_rect().size.y)
	if _bande.custom_minimum_size.y != hauteur:
		_bande.custom_minimum_size = Vector2(0.0, hauteur)


func _charger_bande() -> void:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_bande) == OK:
		var valeur: Variant = fichier.get_value("bande", "fraction", BANDE_DEFAUT)
		if typeof(valeur) == TYPE_FLOAT and is_finite(valeur):
			fraction_bande = clampf(valeur, BANDE_MIN, BANDE_MAX)


func _garder_bande() -> void:
	if not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_bande)
	fichier.set_value("bande", "fraction", fraction_bande)
	fichier.save(fichier_bande)


## Images par seconde (moyenne et minimum sur une seconde), pour --mesure-ips.
func _compter_images(maintenant: int) -> void:
	if not _arguments.mesure_ips:
		return
	if _ips_debut_ms == 0:
		_ips_debut_ms = maintenant
		_ips_fin_seconde_ms = maintenant + 1000
		return
	_ips_images += 1
	_ips_seconde += 1
	if maintenant >= _ips_fin_seconde_ms:
		# La première seconde (chargement, compilation des shaders) n'entre pas dans le minimum.
		if maintenant - _ips_debut_ms > 2000:
			_ips_min = minf(_ips_min, _ips_seconde)
		if int((maintenant - _ips_debut_ms) / 1000.0) % 10 == 0:
			print("PHILEAS mesure t=%d s ips=%d triangles=%d memoire_video=%d Mo" % [(maintenant - _ips_debut_ms) / 1000, _ips_seconde,
					RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
					RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576])
		_ips_seconde = 0
		_ips_fin_seconde_ms = maintenant + 1000


## Image de la fenêtre écrite en PNG (vérifications visuelles), après le dessin de l'image courante.
func _capturer(chemin: String) -> void:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	var dossier := chemin.get_base_dir()
	if not dossier.is_empty():
		DirAccess.make_dir_recursive_absolute(dossier)
	var erreur := image.save_png(chemin)
	print("PHILEAS capture %s : %s (%d × %d)" % ["écrite" if erreur == OK else "non écrite (erreur %d)" % erreur,
			chemin, image.get_width(), image.get_height()])
	# 0.17.0 (J9b) : vue panoramique : images des fenêtres de vue secondaires et image assemblée, de la même image.
	if _passerelle != null and _passerelle.has_method("capturer_panorama"):
		_passerelle.capturer_panorama(chemin, image)


## Couleur du texte d'une étiquette, changée seulement si elle diffère (chaque changement la redessine).
static func _colorer(etiquette: Label, couleur: Color) -> void:
	if etiquette.get_theme_color("font_color") != couleur:
		etiquette.add_theme_color_override("font_color", couleur)


static func _majuscule(texte: String) -> String:
	if texte.is_empty():
		return texte
	return texte[0].to_upper() + texte.substr(1)
