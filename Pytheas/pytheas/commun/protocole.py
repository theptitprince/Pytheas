# ETDEL © 2026 — protocole réseau v1 : constantes, codage et lecture des messages du serveur et de ses clients
"""Protocole réseau v1 de Pytheas : mise en œuvre Python (v0 jusqu'à la 0.12.0 ; v1 : J6a, 0.13.0).

La spécification normative (transport, codage, déroulement d'une session, champs et unités de chaque message,
règles de lecture, forme canonique, environnement, écarts au cahier) est `PROTOCOLE_RESEAU.md`, à côté de ce
fichier ; le jeu de trames d'exemple commun à Python et à GDScript est dans `exemples_protocole/`. Ce module en donne :
- les constantes (mêmes noms et valeurs dans `Phileas/reseau/protocole.gd`) ;
- le codage et le décodage JSON des lignes TCP et des datagrammes (`encoder_ligne`, `encoder_datagramme`, `decoder`) ;
- `lire_message` : toute trame lue selon la spécification et rendue sous sa forme canonique (serveur, essais, futurs
  clients Python : supervision, passerelle Gnomon) ;
- les lecteurs des messages des clients dont se sert le serveur (`lire_bonjour`, `lire_ordres`, `lire_simulation`,
  `lire_environnement`, `lire_abonnement`), qui appliquent exactement les mêmes règles que `lire_message` ;
- le bornage des réglages d'environnement et leur forme publiée (`borner_environnement`, `message_reglages`) ;
- J6a (protocole 1) : rôles des sessions (cabine, instructeur), rôle de la fenêtre d'une cabine, messages
  de l'instructeur (preparation, exercice, liberer, scenario ; 0.13.2 : arret_serveur) et de la cabine (cabine),
  message salle du serveur, navire figé (etat.navires[].fige), propulseurs en service (commande commune des
  propulseurs d'étrave) ; 0.13.2 : fenêtres qui conduisent (FENETRES_CONDUITE), fenêtre sondeur ;
- J7 (0.14.0) : rôles de fenêtre des onglets du conning (sondeur, feux, signaux, vue), regroupables dans une fenêtre
  (`roles_fenetre`, `motif_fenetre`) ; droits par organe (FENETRES_FEUX, FENETRES_SIGNAUX, FENETRES_VUE) ; messages
  feux (feux de navigation du navire propre), signal (sifflet) et vue (point de vue de la vue extérieure) des
  cabines, son et vue relayés par le serveur ; feux décrits et allumés (navires[].feux, etat.navires[].feux),
  sifflet décrit (navires[].sifflet), plages de manœuvre avant et arrière (navires[].passerelle) ;
- 0.15.1 : marques de jour (message marques, etat.navires[].marques, accuse.marques) ; pilote automatique (message
  pilote de la cabine, etat_pilote du serveur, accuse.pilote ; rôle de fenêtre pilote, FENETRES_PILOTE) ; météo
  visuelle (nuages et pluie des réglages d'environnement, `lire_meteo`) ; propulseurs d'étrave en service au choix
  (COMMANDE_CHOIX_PROPULSEURS, etat.navires[].choisis), navires[].propulseurs_mode_requis, sondeur à deux transducteurs
  (etat.navires[].sondes ; sonde, squat et en_service plus publiés, lus encore) ; points de vue au bordé des plages de
  manœuvre (POSTES_VUE, navires[].passerelle.plage_avant.borde et plage_arriere.borde) ; adresses du serveur pour les
  cabines, publiées au poste instructeur (bienvenue.reseau) ;
- 0.15.2 : numéro de l'exercice servi (etat.exercice) ; déplacement d'un navire par l'instructeur, à tout moment, en
  pause ou non (§ 10.2 ; message deplacer, `lire_deplacer`) ; acquittement des alarmes tenu par le serveur, par navire et
  par alarme (message acquitter des fenêtres du navire qui affichent l'alarme, etat_acquittements du serveur à toutes
  ses fenêtres ; codes « genre:nom », `lire_code_alarme`, `fenetres_alarme`) ;
- les noms des commandes des navires (0.5.0 : `regime_<nom>` par ligne d'arbres, `propulseur_<nom>` par propulseur
  latéral ; 0.6.0 : `pas`, `pas_<nom>` et `drapeau_<nom>` des lignes à pas variable, `barre_<nom>` des safrans
  nommés, `propulseur` de tous les propulseurs ; J4 : `mode` et `mode_<nom>` des lignes à pas variable), les types
  d'hélice, les modes des lignes à pas variable et les alarmes de la machine ; leur liste, leur développement et leur
  bornage sont faits par le serveur (`pytheas.serveur.commandes`).
"""

from __future__ import annotations

import copy
import json
import math
from typing import Any, Callable, Mapping

from pytheas.commun.types import (
    BORDURE_ZONE_DEFAUT, NUAGES_DEFAUT, PLUIE_DEFAUT, VISIBILITE_DEFAUT, ReglagesEnvironnement, ZoneEnvironnement,
)

# --- Constantes -----------------------------------------------------------------------------------
PROTOCOLE = 1      # J6a (0.13.0) ; 0 jusqu'à la 0.12.0

# Ports par défaut du serveur (0 dans config_locale.toml : ces valeurs). Hors des ports enregistrés courants.
PORT_TCP_DEFAUT = 47300
PORT_UDP_DEFAUT = 47301

TAILLE_MAX_LIGNE = 524288        # octets, ligne TCP avec son "\n" ; 0.27.x : message navires d'une centaine de navires
                                 # (4,6 ko par E-Flexer, le plus lourd) ; 65 536 jusque-là
TAILLE_MAX_DATAGRAMME = 8192     # octets
PERIODE_ETATS = 0.1              # s d'horloge entre deux états publiés (10 Hz)
PERIODE_ABONNEMENT = 1.0         # s, renouvellement de l'abonnement UDP par le client
DUREE_ABONNEMENT = 5.0           # s sans renouvellement avant expiration
VITESSE_ROUTE_MIN = 0.01         # m/s : en dessous, la route fond n'a pas de sens (null)
# Bornes d'interface des réglages d'environnement (spécification § 8) : choix du protocole, pas des grandeurs
# physiques ; une valeur au-delà est ramenée dans ses bornes et l'accusé rend la valeur retenue.
VENT_MAX = 50.0                  # m/s, vent vrai moyen à 10 m
COURANT_MAX = 5.0                # m/s
# J12a (0.11.0) : visibilité météorologique (m), bornes d'interface ; VISIBILITE_DEFAUT (types.py) : 10 milles.
VISIBILITE_MIN = 50.0            # m : brume très épaisse
VISIBILITE_MAX = 92600.0         # m : 50 milles, au-delà de l'horizon de toute passerelle
# 0.15.1 : météo visuelle (nuages, pluie), de 0 à 1, arrondies à DECIMALES_METEO décimales (réglage et publication :
# affichage seul, budget de l'en-tête de l'état) ; publiées seulement quand elles diffèrent de leur défaut.
DECIMALES_METEO = 3
# J12 (0.22.0) : facteur de rafale (rafale de 3 s sur vent moyen de 10 min), bornes d'interface : 1 (aucune rafale) à
# RAFALES_MAX (rafale double du vent moyen, au-delà de tout facteur publié pour la mer et la côte) ; publié seulement
# quand il diffère de 1, à DECIMALES_METEO décimales.
RAFALES_MIN = 1.0
RAFALES_MAX = 2.0
# Réglage de la marée d'un monde par l'instructeur (environnement.maree) : coefficient entier, bornes de la procédure du
# monde (docs/30_monde.md § 7.7.2, comme pytheas.commun.maree.COEFFICIENT_MIN et COEFFICIENT_MAX).
COEFFICIENT_MAREE_MIN = 20
COEFFICIENT_MAREE_MAX = 120
# J12 : zones d'environnement de l'instructeur (message zones) : nombre de zones, sommets d'une zone, largeur de la
# bordure (m) ; longueur d'un nom de zone.
ZONES_MAX = 16
ZONE_POINTS_MAX = 64
BORDURE_ZONE_MAX = 20000.0
# J12 : champs de l'environnement au poste instructeur (message champs) : nombre de cases de la grille au plus (le
# serveur choisit le pas, au moins CHAMPS_PAS_MIN m) ; période d'envoi (s d'horloge) ; courbes de marée des ports
# (message marees) : pas des hauteurs (s), heures avant et après l'heure de l'exercice, période d'envoi (s de temps
# de l'exercice).
CHAMPS_CASES_MAX = 1600
CHAMPS_PAS_MIN = 500.0
PERIODE_CHAMPS = 2.0
PAS_MAREES = 600.0
MAREES_AVANT = 6 * 3600.0
MAREES_APRES = 18 * 3600.0
PERIODE_MAREES = 600.0
# Ordre d'un propulseur latéral (0.5.0) : fraction du régime maximal du propulseur, bornée à ±ORDRE_PROPULSEUR_MAX.
ORDRE_PROPULSEUR_MAX = 1.0
# Ordre « pas » d'une hélice à pas variable, borné à [ORDRE_PAS_MIN, ORDRE_PAS_MAX]. 0.6.0 : pas ordonné, fraction du
# pas maximal en avant P_D_max, de 0 à 1. J4 : machine à modes, POSITION DU LEVIER de la ligne, de −1 (arrière
# toute) à +1 (avant toute) : en mode manœuvre, pas = levier en avant (comme en 0.6.0) et levier·|pas_min| en
# arrière ; en mode combiné, entrée du combinateur. Machine sans mode à pas inversé : pas ordonné, borné à [pas_min,
# 1] (navires.helices[].pas_min). ORDRE_PAS_MIN valait 0.0 en 0.6.0.
ORDRE_PAS_MIN = -1.0
ORDRE_PAS_MAX = 1.0
ENTIER_MAX = 2**53 - 1           # plus grand entier du protocole : Godot lit les nombres JSON en flottant double
# Niveaux d'objets et de tableaux d'un message, l'objet du message compris (spécification § 4.2). Les messages en
# emploient 5 au plus ; Godot 4.7.2 refuse au-delà d'environ 1 000 niveaux, Python lit jusqu'à environ 10⁴ : une
# borne commune, bien en dessous, fait refuser les mêmes trames des deux côtés.
IMBRICATION_MAX = 32

# Types de messages.
BONJOUR = "bonjour"
BIENVENUE = "bienvenue"
REFUS = "refus"
ZONE = "zone"
NAVIRES = "navires"
ORDRES = "ordres"
SIMULATION = "simulation"
ENVIRONNEMENT = "environnement"
ACCUSE = "accuse"
ERREUR = "erreur"
AU_REVOIR = "au_revoir"
FIN = "fin"
ABONNEMENT = "abonnement"
ETAT = "etat"
# J6a (protocole 1).
CABINE = "cabine"
PREPARATION = "preparation"
EXERCICE = "exercice"
LIBERER = "liberer"
SCENARIO = "scenario"
SALLE = "salle"
# 0.13.2 : le poste instructeur demande l'arrêt du serveur (bouton « Arrêter le serveur »).
ARRET_SERVEUR = "arret_serveur"

TYPES_CLIENT_TCP = (BONJOUR, ORDRES, SIMULATION, ENVIRONNEMENT, AU_REVOIR, CABINE, PREPARATION, EXERCICE, LIBERER,
                    SCENARIO, ARRET_SERVEUR)
TYPES_SERVEUR_TCP = (BIENVENUE, REFUS, ZONE, NAVIRES, SALLE, ACCUSE, ERREUR, FIN)
# J7 (0.14.0) : feux de navigation du navire propre, signaux sonores (sifflet) et point de vue de la vue extérieure.
FEUX = "feux"
SIGNAL = "signal"
SON = "son"
VUE = "vue"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, FEUX, SIGNAL, VUE)
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, SON, VUE)
# 0.15.1 : marques de jour du navire propre (cabine), réglages du pilote automatique (cabine) et état du pilote
# (serveur, à chaque changement, aux fenêtres du navire).
MARQUES = "marques"
PILOTE = "pilote"
ETAT_PILOTE = "etat_pilote"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, MARQUES, PILOTE)
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, ETAT_PILOTE)
# 0.15.2 (demande d'ETDEL : « déséchouer un élève échoué ») : l'instructeur déplace un navire, exercice en pause ou en
# préparation.
DEPLACER = "deplacer"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, DEPLACER)
# 0.15.2 (ETDEL : « l'alarme acquittée sur une fenêtre devrait l'être sur toutes les fenêtres et stopper le buzzer ») :
# une fenêtre de cabine acquitte une alarme de son navire ; le serveur envoie l'état des acquittements du navire à
# toutes ses fenêtres (à chaque acquittement, et à l'embarquement s'il y en a).
ACQUITTER = "acquitter"
ETAT_ACQUITTEMENTS = "etat_acquittements"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, ACQUITTER)
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, ETAT_ACQUITTEMENTS)
# Messages réservés au poste instructeur (J6a) : refusés à une cabine.
# 0.16.0 (J9a) : prise de commande d'une fenêtre de conduite (poste aux commandes du navire), interrupteur d'un
# afficheur d'instrument, transpondeur AIS (en service, statut de navigation), heure d'éclairage (instructeur) ;
# flux UDP « monde » (fenêtres de vue) et « instruments » (fenêtres d'instruments et de commande, navire de la cabine).
COMMANDE = "commande"
AFFICHEUR = "afficheur"
AIS = "ais"
ECLAIRAGE = "eclairage"
MONDE = "monde"
INSTRUMENTS_FLUX = "instruments"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, COMMANDE, AFFICHEUR, AIS, ECLAIRAGE)
# J20 (0.39.0) : réglages de l'émetteur-récepteur du radar (émission, échelle, impulsion), envoyés par la fenêtre radar.
REGLAGES_RADAR = "radar"
FENETRES_RADAR = ("radar",)
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, REGLAGES_RADAR)
# Commande par groupe d'organes (ETDEL, 07/11/2026) : le poste aux commandes est tenu par groupe ; message commande de la
# cabine (`groupe` : ce qu'elle prend), état publié par etat_commande à toutes les fenêtres du navire. Groupes d'un navire :
# machines (leviers, mode, drapeaux), barre (barre commune) ou safran_<nom> (safrans commandés un à un), propulseurs (ordre
# commun et choix) ; safrans : tous les safrans (bouton synchro, touche TAKE OVER du pilote). La synchro elle-même est locale
# à la fenêtre. Règles : `pytheas.serveur.poste_commande`.
ETAT_COMMANDE = "etat_commande"
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, ETAT_COMMANDE)
GROUPE_MACHINES = "machines"
GROUPE_BARRE = "barre"
GROUPE_PROPULSEURS = "propulseurs"
PREFIXE_GROUPE_SAFRAN = "safran_"
GROUPE_SAFRANS = "safrans"
TYPES_INSTRUCTEUR = (SIMULATION, ENVIRONNEMENT, PREPARATION, EXERCICE, LIBERER, SCENARIO, ARRET_SERVEUR, DEPLACER,
                     ECLAIRAGE)
# J12 (0.22.0) : zones d'environnement de l'instructeur (vent, courant, visibilité, rafales, dessinées sur sa carte) ;
# champs de l'environnement (vérité, façon Windy : courant, vent, marée sur une grille ; navires) et courbes de marée
# des ports, du serveur au poste instructeur (et aux fenêtres de cabine en mode labo pour les champs).
ZONES = "zones"
CHAMPS = "champs"
MAREES = "marees"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, ZONES)
TYPES_INSTRUCTEUR = (*TYPES_INSTRUCTEUR, ZONES)
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, CHAMPS, MAREES)
# 0.17.0 (J9b) : écrans de cabine et configurateur du poste instructeur. Chaque fenêtre de Phileas s'annonce comme un
# écran (message ecran : PC, appareil, numéro d'écran, résolution, taille, application) ; le serveur lui donne son
# identifiant stable et son grand numéro, et lui envoie son affectation (affectation : mode configuration ou simulation,
# cabine, place, navire, rôles, vue) ; le poste instructeur dispose les écrans de chaque cabine sur un plan vu de dessus
# (configurateur) et reçoit l'état des écrans et des cabines (cabines).
ECRAN = "ecran"
AFFECTATION = "affectation"
CONFIGURATEUR = "configurateur"
CABINES = "cabines"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, ECRAN, CONFIGURATEUR)
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, AFFECTATION, CABINES)
TYPES_INSTRUCTEUR = (*TYPES_INSTRUCTEUR, CONFIGURATEUR)
# 0.18.0 (J10) : navires PNJ (sans cabine) ajoutés ou retirés par l'instructeur, en préparation comme en direct
# (message pnj), et leur route (message route : points tournants, vitesses, chronologie, fin de route ;
# `pytheas.serveur.trafic.cinematique`). Route : 1 à ROUTE_POINTS_MAX points, attente au point de 0 à ROUTE_ATTENTE_MAX s,
# fin parmi FINS_ROUTE ; phase publiée (etat.navires[].route) parmi PHASES_ROUTE ; livrée LIVREE_HASARD : tirée par le
# serveur (tirage déterministe).
PNJ = "pnj"
ROUTE = "route"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, PNJ, ROUTE)
TYPES_INSTRUCTEUR = (*TYPES_INSTRUCTEUR, PNJ, ROUTE)
# 0.19.0 (J11) : fichiers du paquet de la zone (carte complète des postes, cartes S-57 du poste instructeur) demandés
# par un poste qui ne les a pas sur son PC (message fichier : chemin publié dans zone.paquet.fichiers) ; le serveur les
# envoie en morceaux de TAILLE_MORCEAU octets au plus, codés en base64 (fichier_morceau), puis accuse la demande.
FICHIER = "fichier"
FICHIER_MORCEAU = "fichier_morceau"
TYPES_CLIENT_TCP = (*TYPES_CLIENT_TCP, FICHIER)
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, FICHIER_MORCEAU)
# 0.31.0 : efforts par module de chaque navire (vérité), publiés toutes les PERIODE_EFFORTS s d'horloge en mode labo,
# au poste instructeur et aux fenêtres de cabine qui demandent les champs (courbes en direct ; message champs : 2 s).
EFFORTS = "efforts"
TYPES_SERVEUR_TCP = (*TYPES_SERVEUR_TCP, EFFORTS)
PERIODE_EFFORTS = 0.5
TAILLE_MORCEAU = 45000            # octets d'un morceau avant base64 (60 000 caractères : une ligne TCP de moins de 64 Kio)
# Rôles des fichiers publiés (zone.paquet.fichiers[].role) : carte complète des postes (message « zone » complet,
# décor 3D compris) ; rendu d'une cellule S-57 (poste instructeur).
ROLE_FICHIER_AFFICHAGE = "affichage"
ROLE_FICHIER_CARTE_S57 = "carte_s57"
# 0.21.0 (J11c) : index du décor 3D en tuiles (decor3d/index.json) et de la carte des cabines en tuiles
# (carte/tuiles/index.json) ; les fichiers qu'ils listent (« fichiers secondaires », sous PREFIXES_SECONDAIRES) se
# demandent aussi par le message fichier, vérifiés par la taille et le SHA-256 de l'empreinte du paquet.
ROLE_FICHIER_DECOR3D = "decor3d"
ROLE_FICHIER_CARTE_TUILES = "carte_tuiles"
# 0.25.0 : index des constructions posées sur le terrain (objets3d/index.json), dont les modèles sont des fichiers secondaires.
ROLE_FICHIER_OBJETS3D = "objets3d"
# 0.28.0 : zone livrée par le projet Monde (contrat du § 7.12.1) : monde.json (projection, emprise, niveaux),
# balisage.json (balisage et feux) et index des tuiles (tuiles/index.json), dont les fichiers sont secondaires.
ROLE_FICHIER_MONDE = "monde"
ROLE_FICHIER_BALISAGE = "balisage"
ROLE_FICHIER_TUILES = "tuiles"
# 0.29.0 : catalogue de la banque 3D livrée avec le monde (banque/catalogue.json : modèles du balisage), dont les
# modèles (banque/<chemin de l'entrée>) sont secondaires.
ROLE_FICHIER_BANQUE = "banque"
# 0.29.0 : mer d'un monde en pyramide (carte/mer/index.json : masque terre-mer et cote des fonds au pas de 25 m, pour
# l'abri et la teinte de la vue 3D ; `pytheas.commun.mer`), dont les pièces (carte/mer/<colonne>_<ligne>.bin) sont
# secondaires.
ROLE_FICHIER_MER = "mer"
# 0.29.0 : plans d'eau et portes d'écluse du monde (plans_eau.json, § 7.12.1) : la vue 3D y lit la géométrie des portes
# visibles en cabine (id, segment, epaisseur, dessus) ; leur état vient de monde.portes_fermees.
ROLE_FICHIER_PLANS_EAU = "plans_eau"
# 0.29.0 : modèles des remarquables (remarquables/<modèle>.glb), que posent les placements de l'index des tuiles.
PREFIXES_SECONDAIRES = ("decor3d/", "carte/tuiles/", "objets3d/", "tuiles/", "banque/", "remarquables/", "carte/mer/")
ROUTE_POINTS_MAX = 50
FIN_CONTINUER, FIN_STOPPER, FIN_BOUCLER, FIN_DISPARAITRE, FIN_MOUILLER = (
    "continuer", "stopper", "boucler", "disparaitre", "mouiller")
FINS_ROUTE = (FIN_CONTINUER, FIN_STOPPER, FIN_BOUCLER, FIN_DISPARAITRE, FIN_MOUILLER)
FIN_ROUTE_DEFAUT = FIN_CONTINUER  # § 9.2 : après le dernier point, le navire garde cap et vitesse
ROUTE_ATTENTE_MAX = 86400.0       # s : un jour
PHASES_ROUTE = ("depart", "route", "attente", "fin", "arret")   # arret (27/11/2026) : publiée seulement
ACTION_AJOUTER = "ajouter"
ACTION_RETIRER = "retirer"
ACTION_LIVREE = "livree"          # 0.26.0 : livrée d'un navire changée en place
ACTIONS_PNJ = (ACTION_AJOUTER, ACTION_RETIRER, ACTION_LIVREE)
LIVREE_HASARD = "hasard"
# 0.26.0 : statut de navigation d'un navire de trafic (§ 9.3 : feux, marques et statut AIS qui en découlent,
# `feux_navire.STATUTS`), donné à sa création et changé au passage d'un point de route ; "" : par défaut (pêche pour
# un navire de pêche, en route sinon). 0.31.0 : « a_quai » (le dernier ; décision d'ETDEL du 17/11/2026) à la création
# seulement : refusé à un point de route (STATUTS_POINT_ROUTE ; accostage en fin de route : jalon Amarrage).
STATUTS_TRAFIC = ("route", "mouillage", "non_maitre", "manoeuvre_restreinte", "tirant_eau", "peche", "echoue",
                  "a_quai")
STATUTS_POINT_ROUTE = STATUTS_TRAFIC[:-1]
MODE_CONFIGURATION = "configuration"
MODE_SIMULATION = "simulation"
MODES_ECRAN = (MODE_CONFIGURATION, MODE_SIMULATION)
ACTIONS_CONFIGURATEUR = ("disposer", "basculer", "identifier", "enregistrer", "charger", "supprimer", "renommer",
                         "exporter", "importer", "renommer_cabine", "supprimer_cabine", "supprimer_ecran")
# 0.31.0 : écrans de Windows du même PC couverts en plus par la fenêtre d'une place (une copie de Phileas par fenêtre,
# une fenêtre sur plusieurs écrans) ; copie d'un afficheur (appareil ou onglet d'une fenêtre), longueur bornée.
ECRANS_JOINTS_MAX = 8
LONGUEUR_COPIE = 80
APPLICATIONS_ECRAN = ("vue", "instruments", "")
PLACES_MAX = 16                   # places (écrans) d'une cabine
BAS_ECRAN_DEFAUT = 0.75           # m : bord bas d'un écran au-dessus du plancher (ESTIME : écran posé sur un bureau)
# Écran de vue : plus petite hauteur d'image utile (ESTIME ; part de la hauteur de l'écran) ; places de l'image (défaut : la
# première).
IMAGE_HAUTEUR_MIN = 0.3
IMAGE_POSITIONS = ("centre", "haut", "bas")
# 0.18.0 (décision 3 d'ETDEL) : pose d'un écran de cabine : debout (contre un mur ou sur pied, image verticale ;
# défaut, seule pose des configurations antérieures) ou à plat sur le pupitre (tablette, écran tactile couché : image
# horizontale, à la hauteur `bas` au-dessus du plancher ; jamais un écran de vue).
POSE_DEBOUT = "debout"
POSE_PLAT = "plat"
POSES_ECRAN = (POSE_DEBOUT, POSE_PLAT)
# 0.15.2 : vitesse fond d'un navire déplacé par l'instructeur, de 0 à VITESSE_DEPLACEMENT_MAX (m/s, 30 nœuds : la
# borne des vitesses de départ de la préparation).
VITESSE_DEPLACEMENT_MAX = 30.0 * 1852.0 / 3600.0

# Rôles d'une session (J6a, bonjour.role) : une cabine conduit un navire ; le poste instructeur (un seul connecté à la
# fois) prépare et suit l'exercice sans conduire aucun navire.
ROLE_CABINE = "cabine"
ROLE_INSTRUCTEUR = "instructeur"
ROLES = (ROLE_CABINE, ROLE_INSTRUCTEUR)
# Rôle d'une fenêtre de cabine (bonjour.fenetre) ; radar : rôle à venir, pas encore disponible ; sondeur (0.13.2,
# retiré : FENETRES_RETIREES). J7 (0.14.0) : rôles des onglets du conning (feux, signaux, vue), qu'une fenêtre peut
# regrouper (« fe700,feux » : FENETRES_ONGLETS séparés par SEPARATEUR_FENETRES) ; la tout-en-un, la vue 3D (affichage
# pur), l'ECDIS et le radar restent seuls.
FENETRE_TOUT_EN_UN = "tout_en_un"
FENETRE_CONNING = "conning"
FENETRE_FEUX = "feux"
FENETRE_SIGNAUX = "signaux"
FENETRE_VUE = "vue"
# 0.15.1 : onglet Pilote auto du conning, rôle de fenêtre regroupable comme les autres onglets.
FENETRE_VUE3D = "vue3d"
# 0.16.0 (J9a) : Phileas Vue sur un seul écran : vue 3D en haut, bande d'instruments à onglets en bas ; elle conduit.
FENETRE_VUE_CONNING = "vue_conning"
# 0.16.0 (J9a, « on joue le vrai ») : instruments d'un navire, tous en service par défaut (l'instructeur en retire au
# chargement : salle.preparation.navires[].instruments). La cabine ne voit une grandeur que par un instrument en
# service. 0.31.0 (ETDEL, 14/11/2026, § 6.5) : deux récepteurs GPS et deux gyrocompas, chacun en service ou non ;
# « gps » et « gyro » restent des sortes d'affichage (codes d'afficheur ; « gyro », rôle de fenêtre), pas des capteurs.
INSTRUMENT_GPS = "gps"
INSTRUMENT_GYRO = "gyro"
INSTRUMENT_GPS1 = "gps1"
INSTRUMENT_GPS2 = "gps2"
INSTRUMENT_GYRO1 = "gyro1"
INSTRUMENT_GYRO2 = "gyro2"
INSTRUMENT_MAGNETIQUE = "magnetique"
INSTRUMENT_LOCH = "loch"
INSTRUMENT_SONDEUR = "sondeur"
INSTRUMENT_ANEMOMETRE = "anemometre"
INSTRUMENT_CLINOMETRE = "clinometre"
INSTRUMENT_AIS = "ais"
INSTRUMENTS = (INSTRUMENT_GPS1, INSTRUMENT_GPS2, INSTRUMENT_GYRO1, INSTRUMENT_GYRO2, INSTRUMENT_MAGNETIQUE,
               INSTRUMENT_LOCH, INSTRUMENT_SONDEUR, INSTRUMENT_ANEMOMETRE, INSTRUMENT_CLINOMETRE, INSTRUMENT_AIS)
# 0.31.0 : ancien nom lu dans un scénario ou une configuration de cabine enregistrés : ses deux capteurs.
INSTRUMENTS_ANCIENS = {INSTRUMENT_GPS: (INSTRUMENT_GPS1, INSTRUMENT_GPS2),
                       INSTRUMENT_GYRO: (INSTRUMENT_GYRO1, INSTRUMENT_GYRO2)}
# 0.31.0 : codes d'afficheur (message afficheur, « instrument/copie » de afficheurs_allumes) : sortes d'affichage.
AFFICHEURS = (INSTRUMENT_GPS, INSTRUMENT_GYRO, INSTRUMENT_MAGNETIQUE, INSTRUMENT_LOCH, INSTRUMENT_SONDEUR,
              INSTRUMENT_ANEMOMETRE, INSTRUMENT_CLINOMETRE, INSTRUMENT_AIS)
# 0.31.0 : capteur attribué à une place (places[].gps, places[].gyro ; affectation) : 1 ou 2.
NUMEROS_CAPTEUR = (1, 2)
# Rôles de fenêtre des instruments OpenBridge (même nom que l'instrument) ; gyro : gyrocompas et compas magnétique sur
# une même fenêtre ; GPS, loch, AIS et anémomètre se lisent sur leur appareil Furuno (§ 6.8).
FENETRES_INSTRUMENTS = (INSTRUMENT_GYRO, INSTRUMENT_CLINOMETRE)
# 0.16.0 : source du cap du pilote automatique (choix d'ETDEL ; 0.31.0 : GYRO 1, GYRO 2 ou magnétique) ; statuts de
# navigation de l'AIS, 0 à STATUT_AIS_MAX (ITU-R M.1371-5, message 1 : 15 = non défini).
SOURCES_CAP = (INSTRUMENT_GYRO1, INSTRUMENT_GYRO2, INSTRUMENT_MAGNETIQUE)
STATUT_AIS_MAX = 15
# 0.20.0 (J11b, données de voyage du transpondeur, réglées au moniteur FA-170 ; ITU-R M.1371-5, message 5) :
# destination (au plus DESTINATION_AIS_MAX caractères de la table AIS à 6 bits, majuscules), tirant d'eau (m, 0 : non
# disponible, au plus TIRANT_AIS_MAX), heure d'arrivée prévue en UTC (« MMJJhhmm » : mois 0 à 12, jour 0 à 31, heure
# 0 à 24, minute 0 à 60, les valeurs 0, 0, 24, 60 valant « non disponible » ; "" : non disponible), personnes à bord
# (0 : non disponible, au plus PERSONNES_AIS_MAX ; ITU-R M.1371-5, message 8, IMO 289 : gardé par le serveur, non émis).
DESTINATION_AIS_MAX = 20
TIRANT_AIS_MAX = 25.5
PERSONNES_AIS_MAX = 8191
TABLE_AIS_6BITS = "@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_ !\"#$%&'()*+,-./0123456789:;<=>?"
# 0.17.0 (J9b, demande d'ETDEL : « je ne vois pas pourquoi le conning oblige à avoir tous les onglets ») : chaque onglet
# est un rôle, regroupable librement : conduite (instruments de conduite et commandes : elle conduit), mouillage et
# amarrage (à venir) ; conning reste le conning complet (tous les onglets). Écran en configuration (affiche son grand
# numéro, n'affiche rien du monde).
FENETRE_CONDUITE = "conduite"
FENETRE_MOUILLAGE = "mouillage"
FENETRE_AMARRAGE = "amarrage"
FENETRE_ECRAN = "ecran"
# 0.20.0 (J11b, demande d'ETDEL du 02/11/2026) : appareils de passerelle à l'image des appareils réels (aspect et menus
# simplifiés d'après les notices publiques, sans logo) ; chacun est un rôle de fenêtre (onglet), regroupable avec les
# autres onglets, à côté des instruments OpenBridge qui restent : AIS (FA-170), sondeur (FE-700), afficheur à distance
# (RD-50 : vent, cap, barre, giration, vitesse, fond), loch Doppler (DS-80), GPS (GP-170), pilote (NAVIPILOT 4000),
# automate de signaux sonores (Zöllner), tableau des feux (façon NL95). Droits : ceux de l'organe qu'ils commandent
# (pilote, signaux, feux). « mosaique » : les onglets de la fenêtre côte à côte sur un écran (pupitre d'appareils), sans
# barre d'onglets ; aucun droit propre.
APPAREIL_FA170 = "fa170"
APPAREIL_FE700 = "fe700"
APPAREIL_RD50 = "rd50"
APPAREIL_DS80 = "ds80"
APPAREIL_GP170 = "gp170"
APPAREIL_NAVIPILOT = "navipilot"
APPAREIL_ZOELLNER = "zoellner"
APPAREIL_NL95 = "nl95"
# 0.21.0 (ETDEL, 03/11/2026) : répétiteur d'anémomètre à l'image du Furuno RD-33 (afficheur « anemometre »).
APPAREIL_RD33 = "rd33"
# ETDEL, 14/11/2026 : indicateurs d'angle de barre (un par safran) et de giration côte à côte, comme au plafond au
# centre d'une passerelle.
APPAREIL_INDICATEURS = "indicateurs"
APPAREILS = (APPAREIL_FA170, APPAREIL_FE700, APPAREIL_RD50, APPAREIL_DS80, APPAREIL_GP170, APPAREIL_NAVIPILOT,
             APPAREIL_ZOELLNER, APPAREIL_NL95, APPAREIL_RD33, APPAREIL_INDICATEURS)
FENETRE_MOSAIQUE = "mosaique"
FENETRES = (FENETRE_TOUT_EN_UN, "ecdis", FENETRE_CONNING, FENETRE_VUE3D, "radar", FENETRE_FEUX,
            FENETRE_SIGNAUX, FENETRE_VUE, FENETRE_VUE_CONNING, *FENETRES_INSTRUMENTS,
            FENETRE_CONDUITE, FENETRE_MOUILLAGE, FENETRE_AMARRAGE, FENETRE_ECRAN, *APPAREILS, FENETRE_MOSAIQUE)
FENETRE_DEFAUT = FENETRE_TOUT_EN_UN
FENETRES_ONGLETS = (FENETRE_CONNING, FENETRE_FEUX, FENETRE_SIGNAUX, FENETRE_VUE, *FENETRES_INSTRUMENTS,
                    FENETRE_CONDUITE, FENETRE_MOUILLAGE, FENETRE_AMARRAGE, *APPAREILS,
                    FENETRE_MOSAIQUE)
SEPARATEUR_FENETRES = ","
# Rôles de fenêtre retirés (§ 6.8 : l'appareil copié d'un vrai remplace le nôtre) et le rôle qui les remplace : refusés
# avec ce motif ; remplacés à la lecture d'une cabine enregistrée (`remplacer_roles_retires`).
FENETRES_RETIREES = {INSTRUMENT_AIS: APPAREIL_FA170, INSTRUMENT_ANEMOMETRE: APPAREIL_RD33,
                     INSTRUMENT_MAGNETIQUE: INSTRUMENT_GYRO, INSTRUMENT_GPS: APPAREIL_GP170,
                     INSTRUMENT_LOCH: APPAREIL_DS80, INSTRUMENT_SONDEUR: APPAREIL_FE700, "pilote": APPAREIL_NAVIPILOT}
# 0.13.2 (décision d'ETDEL) : seules ces fenêtres donnent des ordres ; les autres (vue 3D, ECDIS, radar, sondeur) ne
# font qu'afficher. Une fenêtre tout-en-un suit seule son navire (exclusive). 0.16.0 : vue_conning aussi ; un seul
# poste aux commandes par navire (message commande), les autres fenêtres de conduite sont spectatrices.
FENETRES_CONDUITE = (FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, FENETRE_CONDUITE)
# J7 : fenêtres admises pour chaque organe (le serveur refuse les autres : erreur).
FENETRES_FEUX = (FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_FEUX, FENETRE_VUE_CONNING, APPAREIL_NL95)
FENETRES_SIGNAUX = (FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_SIGNAUX, FENETRE_VUE_CONNING, APPAREIL_ZOELLNER)
# 0.15.1 (demande d'ETDEL : l'arc de l'onglet Vue suit la vue) : la fenêtre vue 3D publie son point de vue changé à son
# clavier ou à sa souris (message vue ; relayé aux seules fenêtres du navire qui ne sont pas des vues 3D).
FENETRES_VUE = (FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE, FENETRE_VUE3D, FENETRE_VUE_CONNING)
# 0.15.1 : marques de jour (mêmes fenêtres que les feux) ; pilote automatique (organe de conduite : tout-en-un, conning
# et fenêtre pilote).
FENETRES_MARQUES = FENETRES_FEUX
FENETRES_PILOTE = (FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, APPAREIL_NAVIPILOT)
# 0.16.0 : fenêtres qui peuvent prendre la commande du navire (message commande) : celles qui conduisent et la fenêtre
# du pilote automatique (le pilote est un organe de conduite ; 0.20.0 : NAVIPILOT 4000, touche TAKE OVER).
FENETRES_COMMANDE = (*FENETRES_CONDUITE, APPAREIL_NAVIPILOT)
# 0.16.0 : flux UDP selon le rôle de la fenêtre : vérité (etat) au poste instructeur et à la tout-en-un (outil
# d'essai) ; monde aux fenêtres de vue ; instruments (et NMEA) aux autres fenêtres de cabine, et à vue_conning.
FENETRES_VERITE = (FENETRE_TOUT_EN_UN,)
FENETRES_MONDE = (FENETRE_VUE3D, FENETRE_VUE_CONNING)
# 0.15.2 : alarmes acquittables, codes « genre:nom » (nom : lettres minuscules sans accent, chiffres, « _ », de 1 à
# ALARME_NOM_MAX caractères) : genre « alerte » (etat.navires[].alertes), « machine » (alarmes_machine), « fige »
# (cause du navire figé), affichés par l'onglet Conduite ; « sondeur » (seuil du sondeur, réglé dans la fenêtre :
# « sondeur:seuil ») ; « pilote » (écart de cap : « pilote:ecart_cap »). Fenêtres admises à acquitter, par genre : celles
# qui affichent l'alarme. Au plus ACQUITTEMENTS_MAX alarmes acquittées par navire (les codes connus sont bien moins).
# 0.20.0 (J11b) : le sondeur FE-700 affiche les alarmes du sondeur (petits fonds « sondeur:seuil », fond perdu
# « sondeur:fond_perdu ») ; genre « ais » : alarmes calculées par le moniteur AIS FA-170 sur les messages reçus
# (état de navigation incohérent avec la vitesse : « ais:statut » ; ni CPA ni TCPA, ni cible perdue, § 6.10).
# Pilote : source du cap absente (« pilote:source » : instrument hors service, un afficheur éteint n'y fait rien ;
# mode AUTO et passage à cette source refusés, retour en manuel).
# J18 : genre « ecdis » : alertes calculées par l'ECDIS sur ses mesures, l'AIS reçu et sa route (§ 6.7, § 6.10).
FENETRES_ALARMES = {
    "alerte": FENETRES_CONDUITE, "machine": FENETRES_CONDUITE, "fige": FENETRES_CONDUITE,
    "sondeur": (FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, APPAREIL_FE700),
    "pilote": FENETRES_PILOTE,
    "ais": (APPAREIL_FA170,),
    "ecdis": ("ecdis",),
}
ALARME_SONDEUR = "sondeur:seuil"
ALARME_PILOTE = "pilote:ecart_cap"
ALARME_FOND_PERDU = "sondeur:fond_perdu"
ALARME_PILOTE_SOURCE = "pilote:source"
ALARME_AIS_STATUT = "ais:statut"
ALARME_NOM_MAX = 48
ACQUITTEMENTS_MAX = 64  # J18 : 14 codes avant l'ECDIS, 17 de l'ECDIS ; marge pour le radar et les appareils à venir
# 0.15.1 : marques de jour (RIPAM, annexe I § 6 ; etat.navires[].marques) : de 1 à MARQUES_MAX lettres, de haut en bas,
# absent sans marque. B boule, L losange (bicône), C cylindre, H cône pointe en haut, V cône pointe en bas.
LETTRES_MARQUES = "BLCHV"
MARQUES_MAX = 4
# 0.15.1 : modes du pilote automatique (`pytheas.serveur.pilote`) : manuel (barre à la main), cap (tenue de cap,
# changement de cap au plus court à taux de giration limité). Décision d'ETDEL (29/10/2026) : pilote basique, ni taux
# fixe, ni rayon fixe, ni barre par impulsions, ni suivi de route.
MODE_PILOTE_MANUEL = "manuel"
MODE_PILOTE_CAP = "cap"
MODES_PILOTE = (MODE_PILOTE_MANUEL, MODE_PILOTE_CAP)
# 0.20.0 (J11b, NAVIPILOT 4000 : méthode de virage du mode cap, réglage simple et réaliste fait par le serveur) :
# « taux » (RATE : taux de giration limite taux_max, comme avant) ou « rayon » (RADIUS : taux = vitesse longitudinale /
# rayon, borné aux bornes du taux limite) ; rayon par défaut et bornes (m ; ESTIME, ordre de grandeur des rayons de
# giration d'un ferry en route : 0,5 mille par défaut, de 0,05 à 10 milles).
METHODE_TAUX = "taux"
METHODE_RAYON = "rayon"
METHODES_VIRAGE = (METHODE_TAUX, METHODE_RAYON)
RAYON_PILOTE_DEFAUT = 926.0
RAYON_PILOTE_MIN = 92.6
RAYON_PILOTE_MAX = 18520.0
# J7 : actions d'un signal sonore (message signal) : un motif (durées alternées son, silence, son… en s) ; sifflet
# tenu (debut, puis fin au relâchement). Bornes d'interface : MOTIF_SIGNAL_MAX durées au plus, chacune dans
# ]0, DUREE_SIGNAL_MAX] s ; un sifflet tenu se coupe de lui-même après SIFFLET_TENU_MAX s sans fin (fenêtre perdue).
ACTION_MOTIF = "motif"
ACTION_DEBUT = "debut"
ACTION_FIN = "fin"
ACTIONS_SIGNAL = (ACTION_MOTIF, ACTION_DEBUT, ACTION_FIN)
MOTIF_SIGNAL_MAX = 20
DUREE_SIGNAL_MAX = 30.0
SIFFLET_TENU_MAX = 30.0
# J7 : points de vue de la vue extérieure (message vue) ; champ de vision borné (5° à 90°, en rad). 0.15.1 (demande
# d'ETDEL) : quatre points au bordé des plages de manœuvre à la place des deux points dans l'axe ; « plage_avant » et
# « plage_arriere » (0.14.0 à 0.15.0) restent lus (POSTES_VUE_ANCIENS) : le poste les place au bordé tribord.
POSTES_VUE = ("timonerie", "aileron_babord", "aileron_tribord", "arriere", "plage_avant_babord", "plage_avant_tribord",
              "plage_arriere_babord", "plage_arriere_tribord", "plage_avant", "plage_arriere")
POSTES_VUE_ANCIENS = {"plage_avant": "plage_avant_tribord", "plage_arriere": "plage_arriere_tribord"}
CHAMP_MIN = 0.0872664626               # rad, 5°
CHAMP_MAX = 1.5707963268               # rad, 90°
RECUL_VUE_MAX = 5.0                    # m : recul relayé, en valeur absolue ; la vue le borne à sa timonerie (ESTIME)
# État de l'exercice (salle.etat), actions de l'instructeur (exercice.action, scenario.action).
EXERCICE_PREPARATION = "preparation"
EXERCICE_EN_COURS = "en_cours"
ETATS_EXERCICE = (EXERCICE_PREPARATION, EXERCICE_EN_COURS)
ACTION_LANCER = "lancer"
ACTION_ARRETER = "arreter"
# 0.16.0 (J9a, déroulé en quatre temps) : « lancer » ouvre l'exercice en pause, temps figé (les cabines règlent
# instruments et commandes) ; « declencher » déclenche le temps (une fois ; ensuite, pause et reprise par simulation).
ACTION_DECLENCHER = "declencher"
ACTIONS_EXERCICE = (ACTION_LANCER, ACTION_ARRETER, ACTION_DECLENCHER)
# 0.16.0 : transition de l'heure d'éclairage changée par l'instructeur (s ; ESTIME, choix d'affichage : quelques
# secondes, le temps de voir le jour se lever sans à-coup) et borne de la transition demandée.
TRANSITION_ECLAIRAGE_DEFAUT = 5.0
TRANSITION_ECLAIRAGE_MAX = 60.0
ACTION_CHARGER = "charger"
ACTION_ENREGISTRER = "enregistrer"
ACTION_SUPPRIMER = "supprimer"            # 0.31.0 : scénario de la liste, livré ou enregistré (ETDEL, 17/12/2026)
ACTIONS_SCENARIO = (ACTION_CHARGER, ACTION_ENREGISTRER, ACTION_SUPPRIMER)
# Causes du figeage d'un navire par un contact (etat.navires[].fige.cause ; docs/10 § 5.10).
CAUSES_FIGEAGE = ("echouage", "abordage", "defense", "ouvrage")
TYPES_UDP = (ABONNEMENT, ETAT, MONDE, INSTRUMENTS_FLUX)
# J7 : couleurs des feux de navigation d'un navire (navires[].feux[].couleur) ; « projecteur » : éclairage des ponts
# (RIPAM, règle 30 c), sans secteur ni portée.
COULEURS_FEUX_NAVIRE = ("blanc", "rouge", "vert", "projecteur")

# Commandes des navires (message ordres, spécification § 5). Un ordre sans suffixe vaut pour toutes les pièces
# nommées de sa famille, et le serveur le développe dès la réception en un ordre suffixé par pièce : « regime » en
# « regime_<nom> » (hélices nommées à pas fixe, 0.5.0) ; « barre » en « barre_<nom> » (safrans nommés, 0.6.0) ;
# « pas » en « pas_<nom> » (hélices à pas variable, 0.6.0) ; « propulseur » en « propulseur_<nom> » (navire à
# plusieurs propulseurs latéraux, 0.6.0). « drapeau_<nom> » (0.6.0) : ligne <nom> débrayée, hélice en drapeau (0 ou
# 1), sans ordre commun. Noms des pièces : message navires (helices, safrans, propulseurs).
COMMANDE_BARRE = "barre"
COMMANDE_REGIME = "regime"
COMMANDE_PAS = "pas"
COMMANDE_PROPULSEUR = "propulseur"
PREFIXE_REGIME = "regime_"
PREFIXE_PROPULSEUR = "propulseur_"
PREFIXE_PAS = "pas_"
PREFIXE_DRAPEAU = "drapeau_"
PREFIXE_BARRE = "barre_"
# J4 : mode des lignes à pas variable.
COMMANDE_MODE = "mode"
PREFIXE_MODE = "mode_"
# J6a : commande commune des propulseurs d'étrave (demande d'ETDEL) : nombre de propulseurs en service (entier, de 1
# au nombre de propulseurs ; navire à deux propulseurs ou plus). L'ordre commun « propulseur » s'applique aux k premiers
# propulseurs, les autres sont ramenés à 0 (`pytheas.serveur.commandes.regrouper_propulseurs`, appliqué par le monde).
COMMANDE_EN_SERVICE = "propulseurs_en_service"
# 0.15.1 (demande d'ETDEL : « on devrait pouvoir choisir lesquels on veut (ils n'ont pas le même effet vu qu'ils ne
# sont pas placés au même endroit) ») : propulseurs d'étrave en service au choix, masque de bits (entier : le bit i,
# valeur 2^i, vaut 1 quand le propulseur i de navires[].propulseurs est en service ; de 0, aucun, à 2^n − 1, tous).
# L'ordre commun « propulseur » va aux propulseurs choisis, les autres sont ramenés à 0. Remplace
# COMMANDE_EN_SERVICE, que le serveur ne prend plus des cabines ; le monde la lit encore (k premiers propulseurs) pour
# rejouer au bit près les sessions de la 0.13.0 à la 0.15.0.
COMMANDE_CHOIX_PROPULSEURS = "propulseurs_choisis"

# Modes d'une ligne à pas variable (J4, `pytheas.serveur.physique.machine`) : code de l'ordre « mode_<nom> » (indice
# dans MODES_PAS_VARIABLE) et nom publié dans etat.modes. Combiné (0) : le combinateur tire régime et pas du levier ;
# manœuvre (1) : régime constant, le levier donne le pas (comportement de la 0.6.0 en avant). Sans ordre, le mode par
# défaut du navire (navire.toml).
MODE_COMBINE = 0.0
MODE_MANOEUVRE = 1.0
MODES_PAS_VARIABLE = ("combine", "manoeuvre")

# Types d'hélice (message navires, helices[i].type, 0.6.0) : pas fixe (défaut), pas variable.
HELICE_PAS_FIXE = "FPP"
HELICE_PAS_VARIABLE = "CPP"

# Balisage AISM, région A (§ 7) : couleurs et voyants sont dessinés par les clients. bateau_feu : bateau-feu ou feu
# flottant (S-57 LITVES, LITFLT ; 0.29.0).
GENRES_BALISES = (
    "laterale_babord", "laterale_tribord",
    "cardinale_nord", "cardinale_est", "cardinale_sud", "cardinale_ouest",
    "danger_isole", "eaux_saines", "speciale", "bateau_feu",
)

# Zone, décor de la vue 3D (J12a, 0.11.0). Couleurs des feux (un nom inconnu est lu tel quel : feu blanc) ; altitude
# par défaut d'une terre sans altitude déclarée (m au-dessus du zéro hydrographique ; ESTIME, choix de conception :
# relief bas, visible de la passerelle).
COULEURS_FEUX = ("blanc", "rouge", "vert", "jaune", "violet")     # violet : 0.23.0, feux de direction de Dunkerque (SHOM)
ALTITUDE_TERRE_DEFAUT = 10.0
# Décimales de la hauteur et de l'azimut du soleil dans l'état (rad ; 1e-4 rad ≈ 0,006°).
DECIMALES_SOLEIL = 4

# Alertes d'un navire dans l'état publié.
A_TERRE = "a_terre"        # un point de la carène est dans un polygone de terre (pas d'échouement physique en J1b)
HORS_ZONE = "hors_zone"    # le milieu du navire est hors de l'emprise de la zone
ECHOUAGE = "echouage"      # (0.10.0) hauteur sous quille négative (squat compris) ; pas de contact physique avant J7
ALERTES = (A_TERRE, HORS_ZONE, ECHOUAGE)
# État publié en petits fonds (0.10.0) : sonde, hauteur sous quille et squat arrondis au centimètre (budget de trame).
DECIMALES_FOND = 2
# Alarmes de la machine d'un navire dans l'état publié (J4, alarmes_machine).
AIR_BAS = "air_bas"                       # pression d'air de lancement sous le seuil d'alarme
LANCEMENT_REFUSE = "lancement_refuse"     # lancement refusé (pression sous le minimum) ou échoué
ALARMES_MACHINE = (AIR_BAS, LANCEMENT_REFUSE)


_LONGUEUR_CITATION = 40   # caractères d'une valeur du client citée dans un motif d'erreur
_HEXADECIMAL = frozenset("0123456789abcdefABCDEF")


class ErreurProtocole(ValueError):
    """Message mal formé, trop long ou non conforme au protocole."""


# --- Codage ---------------------------------------------------------------------------------------
def encoder(message: Mapping[str, Any]) -> bytes:
    """Message → JSON UTF-8 compact, sans fin de ligne. NaN et infinis refusés (ErreurProtocole), ainsi que les
    chaînes que la règle 1 interdit (NUL, demi-codet isolé) : le serveur n'émet jamais ce qu'il refuserait de lire."""
    if not isinstance(message.get("type"), str):
        raise ErreurProtocole("message sans champ « type »")
    motif = _chaine_interdite(dict(message))
    if motif is not None:
        raise ErreurProtocole(f"message « {message.get('type')} » non codable : {motif}")
    try:
        texte = json.dumps(message, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    except (TypeError, ValueError) as erreur:
        raise ErreurProtocole(f"message « {message.get('type')} » non codable : {erreur}") from erreur
    return texte.encode("utf-8")


def encoder_ligne(message: Mapping[str, Any]) -> bytes:
    """Message TCP : JSON suivi de "\\n", TAILLE_MAX_LIGNE octets au plus."""
    ligne = encoder(message) + b"\n"
    if len(ligne) > TAILLE_MAX_LIGNE:
        raise ErreurProtocole(f"ligne de {len(ligne)} octets (maximum {TAILLE_MAX_LIGNE})")
    return ligne


def encoder_datagramme(message: Mapping[str, Any]) -> bytes:
    """Message UDP : JSON seul, TAILLE_MAX_DATAGRAMME octets au plus."""
    donnees = encoder(message)
    if len(donnees) > TAILLE_MAX_DATAGRAMME:
        raise ErreurProtocole(f"datagramme de {len(donnees)} octets (maximum {TAILLE_MAX_DATAGRAMME})")
    return donnees


def decouper_datagrammes(message: Mapping[str, Any]) -> list[bytes]:
    """0.18.0 : datagrammes d'un message etat ou monde. Un seul s'il tient dans TAILLE_MAX_DATAGRAMME
    (trame inchangée, sans « partie » ni « parties ») ; sinon plusieurs, de même en-tête, chacun avec une partie des
    navires (dans leur ordre) et les champs partie (0 à parties − 1) et parties. ErreurProtocole si un navire seul ne
    tient pas dans un datagramme."""
    donnees = encoder(message)
    if len(donnees) <= TAILLE_MAX_DATAGRAMME:
        return [donnees]
    navires = list(message["navires"])
    # En-tête : le message sans navire, avec la place des champs de découpage (« ,"partie":999,"parties":999 »).
    entete = len(encoder({**message, "navires": []})) + 32
    groupes: list[list[Any]] = [[]]
    taille = entete
    for navire in navires:
        longueur = len(encoder({"type": "x", "n": navire})) - 13 + 1     # le navire et sa virgule
        if entete + longueur > TAILLE_MAX_DATAGRAMME:
            raise ErreurProtocole(f"navire « {navire.get('nom', '?')} » trop grand pour un datagramme")
        if groupes[-1] and taille + longueur > TAILLE_MAX_DATAGRAMME:
            groupes.append([])
            taille = entete
        groupes[-1].append(navire)
        taille += longueur
    return [encoder_datagramme({**message, "navires": groupe, "partie": indice, "parties": len(groupes)})
            for indice, groupe in enumerate(groupes)]


def decoder(donnees: bytes | str) -> dict[str, Any]:
    """Ligne TCP (avec ou sans "\\n") ou datagramme → message. ErreurProtocole s'il est mal formé."""
    if isinstance(donnees, bytes):
        try:
            donnees = donnees.decode("utf-8")
        except UnicodeDecodeError as erreur:
            raise ErreurProtocole("message qui n'est pas en UTF-8") from erreur
    try:
        message = json.loads(donnees, parse_constant=_constante_interdite, parse_float=_flottant_fini,
                             parse_int=_entier_fini)
    except json.JSONDecodeError as erreur:
        raise ErreurProtocole(f"JSON invalide : {erreur.msg} (colonne {erreur.colno})") from erreur
    except ErreurProtocole:
        raise
    except ValueError as erreur:
        # Entier de plus de 4300 chiffres : limite de conversion des entiers de Python.
        raise ErreurProtocole("nombre démesuré") from erreur
    except RecursionError as erreur:
        # Imbrication au-delà de ce que tient l'analyseur JSON (quelques 10⁴ niveaux, sous TAILLE_MAX_LIGNE).
        raise ErreurProtocole("message trop imbriqué") from erreur
    if not isinstance(message, dict):
        raise ErreurProtocole("un message est un objet JSON")
    if _trop_imbrique(message):
        raise ErreurProtocole(f"message trop imbriqué (plus de {IMBRICATION_MAX} niveaux d'objets et de tableaux)")
    motif = _chaine_interdite(message)
    if motif is not None:
        raise ErreurProtocole(motif)
    if not isinstance(message.get("type"), str):
        raise ErreurProtocole("message sans champ « type »")
    return message


def _trop_imbrique(message: dict) -> bool:
    """Vrai si des objets ou tableaux sont imbriqués sur plus de IMBRICATION_MAX niveaux (le message : niveau 1).
    Parcours sans récursion : la valeur lue peut être bien plus profonde que la pile d'appels."""
    pile: list[tuple[Any, int]] = [(message, 1)]
    while pile:
        valeur, niveau = pile.pop()
        for enfant in (valeur.values() if isinstance(valeur, dict) else valeur):
            if isinstance(enfant, (dict, list)):
                if niveau + 1 > IMBRICATION_MAX:
                    return True
                pile.append((enfant, niveau + 1))
    return False


def _chaine_interdite(message: dict) -> str | None:
    """Motif du refus d'une clé ou d'une chaîne du message que la règle 1 de la spécification interdit, None si toutes
    sont admises :
    - sans forme UTF-8 : un échappement JSON de D800 à DFFF qui ne forme pas une paire de demi-codets donne un
      demi-codet isolé, que json garde ;
    - avec le caractère NUL (U+0000, qui ne s'écrit en JSON que par l'échappement \\u0000) : une chaîne de Godot ne
      peut pas le contenir (String.chr(0) y donne U+FFFD), Phileas ne lirait donc pas la même chaîne."""
    pile: list[Any] = [message]
    while pile:
        valeur = pile.pop()
        textes = [*valeur.keys(), *valeur.values()] if isinstance(valeur, dict) else valeur
        for element in textes:
            if isinstance(element, str):
                if "\x00" in element:
                    return "chaîne qui contient le caractère NUL (U+0000, écrit \\u0000)"
                try:
                    element.encode("utf-8")
                except UnicodeEncodeError:
                    return ("chaîne qui n'est pas de l'UTF-8 (demi-codet UTF-16 isolé, écrit par un échappement "
                            "de D800 à DFFF)")
            elif isinstance(element, (dict, list)):
                pile.append(element)
    return None


def _constante_interdite(nom: str) -> Any:
    raise ErreurProtocole(f"constante {nom} interdite (NaN et infinis ne sont pas du JSON)")


def _flottant_fini(texte: str) -> float:
    # json lit 1e400 comme un infini : refusé comme les constantes Infinity et NaN.
    valeur = float(texte)
    if not math.isfinite(valeur):
        raise ErreurProtocole(f"nombre {texte[:20]} hors des flottants")
    return valeur


def _entier_fini(texte: str) -> int:
    # Un entier écrit sans point ni exposant n'a pas de borne pour json (int de Python) : au-delà des flottants
    # doubles (10³⁰⁹ environ), refusé comme 1e400, partout dans la trame (règle 1 de la spécification).
    if not math.isfinite(float(texte)):
        raise ErreurProtocole(f"nombre {texte[:20]}… hors des flottants")
    return int(texte)


# --- Lecture canonique (spécification § 4) ----------------------------------------------------------------
def lire_message(trame: bytes | str) -> dict[str, Any]:
    """Trame (ligne TCP sans sa fin de ligne, ou datagramme) → forme canonique ; ErreurProtocole sinon.

    Règles de lecture et forme canonique de la spécification (§ 4) : JSON en UTF-8 sans NaN ni infini ; taille
    bornée selon le transport du type ; type connu ; champs obligatoires présents, champs présents du type documenté,
    contraintes tenues ; champs inconnus retirés, champs facultatifs absents complétés par leur défaut, nombres en
    flottants, null conservé. Le motif d'une ErreurProtocole cite le chemin du champ fautif.
    """
    if isinstance(trame, bytes):
        try:
            trame = trame.decode("utf-8")
        except UnicodeDecodeError as erreur:
            raise ErreurProtocole("trame qui n'est pas en UTF-8") from erreur
    if trame.endswith("\n"):
        trame = trame[:-2] if trame.endswith("\r\n") else trame[:-1]
    try:
        taille = len(trame.encode("utf-8"))
    except UnicodeEncodeError as erreur:
        raise ErreurProtocole("trame qui n'est pas en UTF-8") from erreur
    message = decoder(trame)
    type_message = message["type"]
    lecteur = _LECTEURS.get(type_message)
    if lecteur is None:
        raise ErreurProtocole(f"type de message inconnu : « {_abreger(type_message)} »")
    limite = TAILLE_MAX_DATAGRAMME if type_message in TYPES_UDP else TAILLE_MAX_LIGNE - 1
    if taille > limite:
        raise ErreurProtocole(f"{type_message} : trame de {taille} octets (maximum {limite})")
    return {"type": type_message, **lecteur(message)}


def lire_zone_complete(texte: bytes | str) -> dict[str, Any]:
    """0.19.0 (J11) : carte complète d'une zone (fichier publié du paquet, rôle « affichage » : message « zone »
    complet, trop long pour une ligne TCP) → forme canonique ; mêmes règles que `lire_message`, sans borne de taille."""
    if isinstance(texte, bytes):
        try:
            texte = texte.decode("utf-8")
        except UnicodeDecodeError as erreur:
            raise ErreurProtocole("fichier qui n'est pas en UTF-8") from erreur
    message = decoder(texte)
    if message["type"] != ZONE:
        raise ErreurProtocole(f"carte complète : message « {ZONE} » attendu, « {_abreger(message['type'])} » lu")
    return {"type": ZONE, **_LECTEURS[ZONE](message)}


_OBLIGATOIRE = object()      # présence d'un champ sans valeur par défaut

Lecteur = Callable[[Any, str], Any]       # (valeur JSON, chemin du champ) → valeur canonique ; ErreurProtocole sinon


class _Comme:
    """Défaut d'un champ facultatif : la valeur canonique d'un autre champ du même objet (titre → nom)."""

    def __init__(self, cle: str) -> None:
        self.cle = cle


class _Calcule:
    """Défaut d'un champ facultatif calculé à partir des autres champs canoniques du même objet (regimes_ordonnes :
    le regime_ordonne répété autant de fois que regimes a d'éléments)."""

    def __init__(self, calcul: Callable[[dict[str, Any]], Any]) -> None:
        self.calcul = calcul


def _defaut(lieu: str, motif: str) -> ErreurProtocole:
    return ErreurProtocole(f"{lieu} : {motif}" if lieu else motif)


def _champs(objet: Mapping[str, Any], lieu: str, schema: Mapping[str, tuple[Lecteur, Any]]) -> dict[str, Any]:
    """Champs documentés d'un objet JSON lus selon `schema` (nom → (lecteur, défaut)), sous forme canonique ;
    les champs inconnus sont laissés de côté."""
    prefixe = f"{lieu}." if lieu else ""
    lus: dict[str, Any] = {}
    renvois: list[tuple[str, _Comme | _Calcule]] = []
    for cle, (lire, defaut) in schema.items():
        if cle in objet:
            lus[cle] = lire(objet[cle], prefixe + cle)
        elif defaut is _OBLIGATOIRE:
            raise _defaut(prefixe + cle, "champ absent")
        elif isinstance(defaut, (_Comme, _Calcule)):
            renvois.append((cle, defaut))
        else:
            lus[cle] = copy.deepcopy(defaut)
    for cle, defaut in renvois:
        lus[cle] = lus[defaut.cle] if isinstance(defaut, _Comme) else defaut.calcul(lus)
    return lus


def _objet(schema: Mapping[str, tuple[Lecteur, Any]],
           verifier: Callable[[dict[str, Any], str], None] | None = None) -> Lecteur:
    """Lecteur d'un objet documenté, avec ses contraintes entre champs (`verifier`)."""
    def lire(valeur: Any, lieu: str) -> dict[str, Any]:
        if not isinstance(valeur, dict):
            raise _defaut(lieu, "objet attendu")
        lus = _champs(valeur, lieu, schema)
        if verifier is not None:
            verifier(lus, lieu)
        return lus
    return lire


def _flottant(valeur: int | float) -> float:
    """Nombre de la forme canonique : en flottant, un zéro négatif (« -0.0 », ou « -0 » lu en entier) ramené à +0.0
    (spécification § 4.3 ; + 0.0 en arrondi au plus près, IEEE 754)."""
    return float(valeur) + 0.0


def _nombre(valeur: Any, lieu: str) -> float:
    if not est_nombre(valeur):
        raise _defaut(lieu, "nombre fini attendu")
    return _flottant(valeur)


def _nombre_positif(valeur: Any, lieu: str) -> float:
    nombre = _nombre(valeur, lieu)
    if nombre <= 0.0:
        raise _defaut(lieu, "nombre > 0 attendu")
    return nombre


def _nombre_non_negatif(valeur: Any, lieu: str) -> float:
    nombre = _nombre(valeur, lieu)
    if nombre < 0.0:
        raise _defaut(lieu, "nombre ≥ 0 attendu")
    return nombre


def _entier(valeur: Any, lieu: str) -> float:
    # Comparaison exacte à ENTIER_MAX : un entier Python est comparé sans arrondi, un flottant l'est exactement.
    if not (est_nombre(valeur) and float(valeur).is_integer() and 0 <= valeur <= ENTIER_MAX):
        raise _defaut(lieu, f"entier de 0 à {ENTIER_MAX} attendu")
    return _flottant(valeur)


def _entier_relatif(valeur: Any, lieu: str) -> float:
    """J12 : entier de −ENTIER_MAX à ENTIER_MAX (composantes des champs, en cm/s ou dm/s ; marée en cm)."""
    if not (est_nombre(valeur) and float(valeur).is_integer() and -ENTIER_MAX <= valeur <= ENTIER_MAX):
        raise _defaut(lieu, f"entier de −{ENTIER_MAX} à {ENTIER_MAX} attendu")
    return _flottant(valeur)


def _chaine(valeur: Any, lieu: str) -> str:
    if not isinstance(valeur, str):
        raise _defaut(lieu, "chaîne attendue")
    return valeur


def _chaine_non_vide(valeur: Any, lieu: str) -> str:
    if not _chaine(valeur, lieu):
        raise _defaut(lieu, "chaîne non vide attendue")
    return valeur


def _booleen(valeur: Any, lieu: str) -> bool:
    if not isinstance(valeur, bool):
        raise _defaut(lieu, "true ou false attendu")
    return valeur


def _ou_null(lire: Lecteur) -> Lecteur:
    def lire_ou_null(valeur: Any, lieu: str) -> Any:
        return None if valeur is None else lire(valeur, lieu)
    return lire_ou_null


def _tableau(lire: Lecteur, minimum: int = 0) -> Lecteur:
    def lire_tableau(valeur: Any, lieu: str) -> list[Any]:
        if not isinstance(valeur, list):
            raise _defaut(lieu, "tableau attendu")
        if len(valeur) < minimum:
            raise _defaut(lieu, f"au moins {minimum} élément(s) attendu(s)")
        return [lire(element, f"{lieu}[{indice}]") for indice, element in enumerate(valeur)]
    return lire_tableau


def _uplet_de_nombres(taille: int) -> Lecteur:
    """Tableau d'exactement `taille` nombres (point [n, e] d'une terre)."""
    def lire(valeur: Any, lieu: str) -> list[float]:
        if not isinstance(valeur, list) or len(valeur) != taille:
            raise _defaut(lieu, f"tableau de {taille} nombres attendu")
        return [_nombre(element, f"{lieu}[{indice}]") for indice, element in enumerate(valeur)]
    return lire


def _table_de_nombres(non_vide: bool) -> Lecteur:
    """Table libre nom → nombre (ordres) : toutes les entrées sont gardées."""
    def lire(valeur: Any, lieu: str) -> dict[str, float]:
        if not isinstance(valeur, dict):
            raise _defaut(lieu, "objet attendu")
        if non_vide and not valeur:
            raise _defaut(lieu, "objet non vide attendu")
        return {nom: _nombre(nombre, f"{lieu}.{nom}") for nom, nombre in valeur.items()}
    return lire


def _table_de_listes(valeur: Any, lieu: str) -> dict[str, list[float]]:
    """J12 : table libre nom → tableau de nombres (efforts par module : [X, Y, N])."""
    if not isinstance(valeur, dict):
        raise _defaut(lieu, "objet attendu")
    return {nom: _tableau(_nombre)(liste, f"{lieu}.{nom}") for nom, liste in valeur.items()}


def _champs_coherents(lus: dict[str, Any], lieu: str) -> None:
    """J12 : message champs : courant et vent de 2 × lignes × colonnes entiers, marée de lignes × colonnes (ou vides)."""
    cases = int(lus["grille"]["lignes"]) * int(lus["grille"]["colonnes"])
    for cle, par_case in (("courant", 2), ("vent", 2), ("maree", 1)):
        if lus[cle] and len(lus[cle]) != par_case * cases:
            raise _defaut(f"{lieu}.{cle}", f"{par_case * cases} nombres attendus (grille de {cases} cases)")


def _apparence(valeur: Any, lieu: str, livrees: bool = True) -> dict[str, Any]:
    """J8 : table libre nom → chaîne ou nombre fini (navires[].apparence) : toutes les entrées sont gardées, les nombres
    sous leur forme canonique. 0.18.0 : seul objet imbriqué admis, « livrees » (nom de la livrée → table de chaînes et
    de nombres)."""
    if not isinstance(valeur, dict):
        raise _defaut(lieu, "objet attendu")
    lus: dict[str, Any] = {}
    for nom, element in valeur.items():
        if livrees and nom == "livrees":
            if not isinstance(element, dict):
                raise _defaut(f"{lieu}.livrees", "objet attendu")
            lus[nom] = {livree: _apparence(table, f"{lieu}.livrees.{livree}", livrees=False)
                        for livree, table in element.items()}
        elif isinstance(element, str):
            lus[nom] = element
        elif est_nombre(element):
            lus[nom] = _flottant(element)
        else:
            raise _defaut(f"{lieu}.{nom}", "chaîne ou nombre fini attendu")
    return lus


def _protocole(valeur: Any, lieu: str) -> float:
    # Motif repris dans le refus du serveur : la valeur du client y est citée sans être parcourue (_citer).
    if not est_nombre(valeur) or valeur != PROTOCOLE:
        raise ErreurProtocole(f"{lieu} {_citer(valeur)} non pris en charge (serveur : protocole {PROTOCOLE})")
    return _flottant(valeur)


def _jeton(valeur: Any, lieu: str) -> str:
    if not (isinstance(valeur, str) and len(valeur) == 32 and set(valeur) <= _HEXADECIMAL):
        raise _defaut(lieu, "jeton de 32 chiffres hexadécimaux attendu")
    return valeur


def _port(valeur: Any, lieu: str) -> float:
    port = _entier(valeur, lieu)
    if not 1.0 <= port <= 65535.0:
        raise _defaut(lieu, "port de 1 à 65535 attendu")
    return port


def _au_moins_un(*cles: str) -> Callable[[dict[str, Any], str], None]:
    def verifier(lus: dict[str, Any], lieu: str) -> None:
        if all(lus[cle] is None for cle in cles):
            raise _defaut(lieu, "ni " + " ni ".join(f"« {cle} »" for cle in cles))
    return verifier


def _vue_complete(lus: dict[str, Any], lieu: str) -> None:
    """Message vue (J7) : au moins l'un de poste, azimut, site, champ, recul."""
    if all(lus[cle] is None for cle in ("poste", "azimut", "site", "champ", "recul")):
        raise _defaut(lieu, "ni « poste » ni « azimut » ni « site » ni « champ » ni « recul »")


def _visibilite(valeur: Any, lieu: str) -> float:
    return _nombre_positif(valeur, lieu)


def _rafales(valeur: Any, lieu: str) -> float:
    """J12 : facteur de rafale publié, de RAFALES_MIN à RAFALES_MAX."""
    nombre = _nombre(valeur, lieu)
    if not RAFALES_MIN <= nombre <= RAFALES_MAX:
        raise _defaut(lieu, f"nombre de {RAFALES_MIN:g} à {RAFALES_MAX:g} attendu")
    return nombre


def _coefficient_maree(valeur: Any, lieu: str) -> float:
    nombre = _entier(valeur, lieu)
    if not COEFFICIENT_MAREE_MIN <= nombre <= COEFFICIENT_MAREE_MAX:
        raise _defaut(lieu, f"entier de {COEFFICIENT_MAREE_MIN} à {COEFFICIENT_MAREE_MAX} attendu")
    return nombre


def _latitude(valeur: Any, lieu: str) -> float:
    nombre = _nombre(valeur, lieu)
    if not -90.0 <= nombre <= 90.0:
        raise _defaut(lieu, "latitude de −90 à 90 attendue")
    return nombre


def _point_wgs84(valeur: Any, lieu: str) -> list[float]:
    """J12 : sommet [lat, lon] (degrés WGS84) d'une zone d'environnement."""
    lus = _uplet_de_nombres(2)(valeur, lieu)
    _latitude(lus[0], lieu)
    if not -180.0 <= lus[1] <= 180.0:
        raise _defaut(lieu, "longitude de −180 à 180 attendue")
    return lus


def _zone_coherente(lus: dict[str, Any], lieu: str) -> None:
    """J12 : zone d'environnement : de 3 à ZONE_POINTS_MAX sommets, au moins un réglage, bordure dans ses bornes."""
    if len(lus["points"]) > ZONE_POINTS_MAX:
        raise _defaut(f"{lieu}.points", f"au plus {ZONE_POINTS_MAX} sommets")
    if all(lus[cle] is None for cle in ("vent", "courant", "visibilite", "rafales")):
        raise _defaut(lieu, "ni « vent » ni « courant » ni « visibilite » ni « rafales »")
    if not 0.0 <= lus["bordure"] <= BORDURE_ZONE_MAX:
        raise _defaut(f"{lieu}.bordure", f"de 0 à {BORDURE_ZONE_MAX:g} m attendue")


def _zones_coherentes(lus: dict[str, Any], lieu: str) -> None:
    """J12 : message zones : au plus ZONES_MAX zones, noms distincts."""
    zones = lus["zones"]
    if len(zones) > ZONES_MAX:
        raise _defaut(f"{lieu}.zones", f"au plus {ZONES_MAX} zones")
    if len({z["nom"] for z in zones}) != len(zones):
        raise _defaut(f"{lieu}.zones", "noms de zones en double")


def _fraction(valeur: Any, lieu: str) -> float:
    """0.15.1 : nombre de 0 à 1 (nuages, pluie publiés)."""
    nombre = _nombre(valeur, lieu)
    if not 0.0 <= nombre <= 1.0:
        raise _defaut(lieu, "nombre de 0 à 1 attendu")
    return nombre


def _marques(valeur: Any, lieu: str) -> str:
    """0.15.1 : marques de jour, de 0 à MARQUES_MAX lettres parmi LETTRES_MARQUES ("" : aucune)."""
    texte = _chaine(valeur, lieu)
    if len(texte) > MARQUES_MAX or any(lettre not in LETTRES_MARQUES for lettre in texte):
        raise _defaut(lieu, f"de 0 à {MARQUES_MAX} lettres parmi {LETTRES_MARQUES} attendues")
    return texte


def lire_code_alarme(valeur: Any, lieu: str = "alarme") -> str:
    """0.15.2 : code d'alarme « genre:nom » (genre parmi FENETRES_ALARMES, nom de 1 à ALARME_NOM_MAX caractères parmi
    a–z, 0–9 et « _ ») ; ErreurProtocole sinon."""
    texte = _chaine(valeur, lieu)
    genre, separateur, nom = texte.partition(":")
    if (not separateur or genre not in FENETRES_ALARMES or not 1 <= len(nom) <= ALARME_NOM_MAX
            or any(caractere not in "abcdefghijklmnopqrstuvwxyz0123456789_" for caractere in nom)):
        raise _defaut(lieu, "code d'alarme « genre:nom » attendu (genres : " + ", ".join(FENETRES_ALARMES) + ")")
    return texte


def fenetres_alarme(code: str) -> tuple[str, ...]:
    """0.15.2 : fenêtres admises à acquitter l'alarme `code` (celles qui l'affichent) ; () pour un genre inconnu."""
    return FENETRES_ALARMES.get(code.partition(":")[0], ())


def lire_instruments(noms: Any) -> list[str]:
    """0.31.0 : liste d'instruments lue d'un scénario ou d'une configuration de cabine enregistrés : un ancien nom
    (INSTRUMENTS_ANCIENS) vaut ses deux capteurs, doublons retirés, ordre gardé ; un nom inconnu reste tel quel (refusé
    ou écarté par l'appelant). Une liste écrite ne porte que les noms de INSTRUMENTS."""
    lus: list[Any] = []
    for nom in noms:
        for capteur in INSTRUMENTS_ANCIENS.get(nom, (nom,)) if isinstance(nom, str) else (nom,):
            if capteur not in lus:
                lus.append(capteur)
    return lus


def _numero_capteur(valeur: Any, lieu: str) -> float:
    """0.31.0 : capteur attribué à une place (GPS ou gyro), l'un de NUMEROS_CAPTEUR."""
    numero = _entier(valeur, lieu)
    if numero not in NUMEROS_CAPTEUR:
        raise _defaut(lieu, f"l'un de {', '.join(map(str, NUMEROS_CAPTEUR))} attendu")
    return numero


def _acquittements(valeur: Any, lieu: str) -> dict[str, float]:
    """0.15.2 : alarmes acquittées d'un navire (code → pas de son dernier acquittement, entier), au plus
    ACQUITTEMENTS_MAX."""
    if not isinstance(valeur, dict):
        raise _defaut(lieu, "objet attendu")
    if len(valeur) > ACQUITTEMENTS_MAX:
        raise _defaut(lieu, f"au plus {ACQUITTEMENTS_MAX} alarmes attendues")
    return {lire_code_alarme(code, f"{lieu}.{code}"): _entier(pas, f"{lieu}.{code}") for code, pas in valeur.items()}


def _groupes_commande(valeur: Any, lieu: str) -> dict[str, str]:
    """Commande par groupe (07/11/2026) : groupes d'organes d'un navire (groupe → fenêtre qui le tient, "" : vacant)."""
    if not isinstance(valeur, dict):
        raise _defaut(lieu, "objet attendu")
    return {_chaine_non_vide(groupe, f"{lieu}.{groupe}"): _chaine(poste, f"{lieu}.{groupe}")
            for groupe, poste in valeur.items()}


def _pilote_complet(lus: dict[str, Any], lieu: str) -> None:
    """Message pilote (0.15.1) : au moins un réglage."""
    if all(lus[cle] is None for cle in CHAMPS_PILOTE):
        raise _defaut(lieu, "aucun réglage du pilote (" + ", ".join(CHAMPS_PILOTE) + ")")


def _phases_paires(lus: dict[str, Any], lieu: str) -> None:
    """Phases d'un feu (J12a) : vide (feu fixe) ou un nombre pair de durées, lumière puis obscurité."""
    if len(lus["phases"]) % 2:
        raise _defaut((f"{lieu}." if lieu else "") + "phases",
                      "nombre pair de durées attendu (lumière, obscurité, …), ou aucune (feu fixe)")


def _rectangle(lus: dict[str, Any], lieu: str) -> None:
    if not (lus["n_min"] < lus["n_max"] and lus["e_min"] < lus["e_max"]):
        raise _defaut(lieu, "rectangle vide (n_min < n_max et e_min < e_max attendus)")


def _grille_complete(lus: dict[str, Any], lieu: str) -> None:
    prefixe = f"{lieu}." if lieu else ""
    if lus["lignes"] < 2 or lus["colonnes"] < 2:
        raise _defaut(prefixe + "lignes", "au moins 2 lignes et 2 colonnes attendues")
    if len(lus["cotes"]) != lus["lignes"] * lus["colonnes"]:
        raise _defaut(prefixe + "cotes", "lignes × colonnes cotes attendues")


def _pressions_ordonnees(lus: dict[str, Any], lieu: str) -> None:
    if not lus["pression_min"] <= lus["pression_alarme"] <= lus["pression_max"]:
        raise _defaut(lieu, "pression_min ≤ pression_alarme ≤ pression_max attendu")


def _navire_coherent(lus: dict[str, Any], lieu: str) -> None:
    prefixe = f"{lieu}." if lieu else ""
    if lus["Lpp"] <= 0.0 or lus["B"] <= 0.0:
        raise _defaut(prefixe + "Lpp", "dimensions Lpp et B > 0 attendues")
    if lus["barre_max"] < 0.0:
        raise _defaut(prefixe + "barre_max", "nombre ≥ 0 attendu")
    if lus["regime_min"] > lus["regime_max"]:
        raise _defaut(prefixe + "regime_min", "regime_min ≤ regime_max attendu")
    regimes = [position["regime"] for position in lus["transmetteur"]]
    if any(suivant < precedent for precedent, suivant in zip(regimes, regimes[1:])):
        raise _defaut(prefixe + "transmetteur", "régimes non décroissants attendus")


# Objets communs à plusieurs messages.
_ID = (_ou_null(_entier), None)


def _entier_non_negatif(valeur: Any, lieu: str) -> float:
    nombre = _entier(valeur, lieu)
    if nombre < 0.0:
        raise _defaut(lieu, "entier ≥ 0 attendu")
    return nombre


def _sha256(valeur: Any, lieu: str) -> str:
    """0.19.0 : empreinte SHA-256 en 64 caractères hexadécimaux minuscules."""
    texte = _chaine(valeur, lieu)
    if len(texte) != 64 or any(c not in "0123456789abcdef" for c in texte):
        raise _defaut(lieu, "empreinte SHA-256 attendue (64 caractères hexadécimaux minuscules)")
    return texte


def _terre_coherente(lus: dict[str, Any], lieu: str) -> None:
    """0.19.0 : triangles des terres à trous : indices par trois, dans les sommets du contour puis des trous."""
    triangles = lus["triangles"]
    if len(triangles) % 3:
        raise _defaut(f"{lieu}.triangles", "indices par trois attendus")
    sommets = len(lus["points"]) + sum(len(trou) for trou in lus["trous"])
    if any(i >= sommets for i in triangles):
        raise _defaut(f"{lieu}.triangles", f"indice hors des {sommets} sommets du contour et des trous")


def _morceau_coherent(lus: dict[str, Any], lieu: str) -> None:
    """0.19.0 : morceau d'un fichier : au moins un morceau, rang < nombre."""
    if lus["nombre"] < 1.0:
        raise _defaut(lieu, "nombre : au moins un morceau")
    if lus["rang"] >= lus["nombre"]:
        raise _defaut(lieu, "rang < nombre attendu")


# 0.19.0 (J11) : fichier publié du paquet de la zone (zone.paquet.fichiers).
_FICHIER_PAQUET = _objet({"chemin": (_chaine_non_vide, _OBLIGATOIRE), "role": (_chaine, _OBLIGATOIRE),
                          "taille": (_entier_non_negatif, _OBLIGATOIRE), "sha256": (_sha256, _OBLIGATOIRE),
                          "titre": (_chaine, ""), "echelle": (_entier_non_negatif, 0.0)})
_PAQUET_ZONE = _objet({"empreinte": (_chaine, ""), "chemin": (_chaine, ""),
                       "fichiers": (_tableau(_FICHIER_PAQUET), [])})
_VECTEUR = _objet({"vitesse": (_nombre, _OBLIGATOIRE), "direction": (_nombre, _OBLIGATOIRE)})
_REGLAGES = _objet({"vent": (_VECTEUR, _OBLIGATOIRE), "courant": (_VECTEUR, _OBLIGATOIRE),
                    "visibilite": (_visibilite, VISIBILITE_DEFAUT),
                    # 0.15.1 : météo visuelle (0 à 1), facultative.
                    "nuages": (_fraction, NUAGES_DEFAUT), "pluie": (_fraction, PLUIE_DEFAUT),
                    # J12 : facteur de rafale, facultatif (1 : aucune rafale).
                    "rafales": (_rafales, RAFALES_MIN)})
# Réglage de la marée d'un monde (message environnement) : coefficient, instant (ISO 8601 avec fuseau, contrôlé par le
# serveur) d'une pleine mer au port de référence (ETDEL, 16/12/2026).
_REGLAGE_MAREE = _objet({"coefficient": (_coefficient_maree, _OBLIGATOIRE), "pm": (_chaine_non_vide, _OBLIGATOIRE)})
_CALME = {"vent": {"vitesse": 0.0, "direction": 0.0}, "courant": {"vitesse": 0.0, "direction": 0.0},
          "visibilite": VISIBILITE_DEFAUT, "nuages": NUAGES_DEFAUT, "pluie": PLUIE_DEFAUT, "rafales": RAFALES_MIN}
# J12 (0.22.0) : zone d'environnement de l'instructeur : nom, polygone (sommets [lat, lon] WGS84), réglages facultatifs
# en SI (vent : vitesse m/s, direction vraie d'où il vient ; courant : vitesse m/s, direction vraie vers où il porte ;
# visibilité m ; facteur de rafale), largeur de la bordure de raccord (m).
_ZONE_ENVIRONNEMENT = _objet({"nom": (_chaine_non_vide, _OBLIGATOIRE),
                              "points": (_tableau(_point_wgs84, minimum=3), _OBLIGATOIRE),
                              "vent": (_ou_null(_VECTEUR), None), "courant": (_ou_null(_VECTEUR), None),
                              "visibilite": (_ou_null(_visibilite), None), "rafales": (_ou_null(_rafales), None),
                              "bordure": (_nombre_non_negatif, BORDURE_ZONE_DEFAUT)}, _zone_coherente)
_LUNE = _objet({"hauteur": (_nombre, _OBLIGATOIRE), "azimut": (_nombre, _OBLIGATOIRE),
                "fraction": (_fraction, _OBLIGATOIRE), "croissante": (_booleen, True)})
_VECTEUR_OU_NULL = _ou_null(_VECTEUR)
_GRILLE_CHAMPS = _objet({"n_min": (_nombre, _OBLIGATOIRE), "e_min": (_nombre, _OBLIGATOIRE),
                         "pas": (_nombre_positif, _OBLIGATOIRE), "lignes": (_entier, _OBLIGATOIRE),
                         "colonnes": (_entier, _OBLIGATOIRE)})
_NOMBRE_OU_NULL = _ou_null(_nombre)
_POINTS_2 = _tableau(_uplet_de_nombres(2), minimum=2)
_POINTS_3 = _tableau(_uplet_de_nombres(2), minimum=3)


def _segment_porte(valeur: Any, lieu: str) -> list[list[float]]:
    """Segment d'une porte d'écluse : exactement deux points [n, e]."""
    if isinstance(valeur, list) and len(valeur) != 2:
        raise _defaut(lieu, "deux points attendus")
    return _tableau(_uplet_de_nombres(2))(valeur, lieu)

# J12a (0.11.0) : décor de la zone (vue 3D et carte).
_FEU = _objet({
    "nom": (_chaine, _OBLIGATOIRE),
    "n": (_nombre, _OBLIGATOIRE),
    "e": (_nombre, _OBLIGATOIRE),
    "hauteur": (_nombre, _OBLIGATOIRE),
    "caractere": (_chaine, ""),
    "couleur": (_chaine, _OBLIGATOIRE),
    "phases": (_tableau(_nombre_positif), []),
    "portee": (_nombre_positif, _OBLIGATOIRE),
    "secteurs": (_tableau(_objet({"debut": (_nombre, _OBLIGATOIRE), "fin": (_nombre, _OBLIGATOIRE),
                                  "couleur": (_chaine, _OBLIGATOIRE)})), []),
    "support": (_chaine, ""),
    "balise": (_chaine, ""),
}, _phases_paires)
_DECOR = _objet({
    "feux": (_tableau(_FEU), []),
    "amers": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "genre": (_chaine, _OBLIGATOIRE),
                               "n": (_nombre, _OBLIGATOIRE), "e": (_nombre, _OBLIGATOIRE),
                               "base": (_nombre, 0.0), "hauteur": (_nombre_positif, _OBLIGATOIRE)})), []),
    "batiments": (_tableau(_objet({"nom": (_chaine, ""), "genre": (_chaine, ""), "base": (_nombre, 0.0),
                                   "hauteur": (_nombre_positif, _OBLIGATOIRE), "points": (_POINTS_3, _OBLIGATOIRE)})),
                  []),
    "ouvrages": (_tableau(_objet({"nom": (_chaine, ""), "genre": (_chaine, _OBLIGATOIRE), "base": (_nombre, 0.0),
                                  "hauteur": (_nombre_positif, _OBLIGATOIRE),
                                  "largeur": (_nombre_positif, _OBLIGATOIRE), "points": (_POINTS_2, _OBLIGATOIRE)})),
                 []),
    "alignements": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "avant": (_chaine, _OBLIGATOIRE),
                                     "arriere": (_chaine, _OBLIGATOIRE), "direction": (_nombre, _OBLIGATOIRE)})), []),
})
# J7 : plage de manœuvre (m) ; 0.15.1 : borde, yeux des points de vue au bordé.
_PLAGE = _objet({"x": (_nombre, _OBLIGATOIRE), "hauteur_oeil": (_nombre_positif, _OBLIGATOIRE),
                 "borde": (_ou_null(_objet({"x": (_nombre, _OBLIGATOIRE), "y": (_nombre_non_negatif, _OBLIGATOIRE)})),
                           None)})
# J12a : passerelle et silhouette du navire (vue 3D), m, repère navire (x avant depuis le milieu de Lpp).
_PASSERELLE = _objet({
    "x": (_nombre, _OBLIGATOIRE),
    "y_aileron": (_nombre, _OBLIGATOIRE),
    "hauteur_oeil": (_nombre, _OBLIGATOIRE),
    "L_OA": (_nombre_positif, _OBLIGATOIRE),
    "franc_bord": (_nombre_positif, _OBLIGATOIRE),
    "chateau_arriere": (_nombre, _OBLIGATOIRE),
    "chateau_avant": (_nombre, _OBLIGATOIRE),
    "chateau_hauteur": (_nombre_positif, _OBLIGATOIRE),
    # J7 : plages de manœuvre avant et arrière (yeux : x depuis le milieu de Lpp, hauteur au-dessus de la flottaison ;
    # null : non déclarées, le poste les estime). 0.15.1 : borde, yeux des points de vue au bordé (x depuis le milieu
    # de Lpp ; y ≥ 0, bâbord à −y, tribord à +y ; null : non déclarés, le poste les place au droit de la plage, à la
    # demi-largeur de la coque de son modèle 3D).
    "plage_avant": (_ou_null(_PLAGE), None),
    "plage_arriere": (_ou_null(_PLAGE), None),
})
# J7 : feu de navigation d'un navire (navires[].feux) : position (m, repère navire : x avant depuis le milieu de Lpp,
# y tribord, z au-dessus de la flottaison), secteur relatif à l'avant (rad, de debut à fin dans le sens des aiguilles
# d'une montre ; debut = fin : tout l'horizon), portée (m ; 0 pour un projecteur).
_FEU_NAVIRE = _objet({
    "nom": (_chaine_non_vide, _OBLIGATOIRE),
    "libelle": (_chaine, _Comme("nom")),
    "couleur": (_chaine, _OBLIGATOIRE),
    "x": (_nombre, _OBLIGATOIRE),
    "y": (_nombre, _OBLIGATOIRE),
    "z": (_nombre, _OBLIGATOIRE),
    "debut": (_nombre, 0.0),
    "fin": (_nombre, 0.0),
    "portee": (_nombre, 0.0),
})

# 0.15.1 : état complet du pilote automatique (etat_pilote du serveur, accuse.pilote) ; cap vrai, limite et écart
# d'alarme en rad, taux limite en rad/s ; alarme d'écart de cap ; virage : changement de cap en cours.
_PILOTE = _objet({
    "mode": (_chaine, _OBLIGATOIRE),
    "cap": (_nombre, _OBLIGATOIRE),
    "gain": (_nombre_positif, _OBLIGATOIRE),
    "contre_barre": (_nombre, _OBLIGATOIRE),
    "limite": (_nombre_positif, _OBLIGATOIRE),
    "taux_max": (_nombre_positif, _OBLIGATOIRE),
    "ecart_alarme": (_nombre_positif, _OBLIGATOIRE),
    "alarme": (_booleen, False),
    "virage": (_booleen, False),
    # 0.16.0 : source du cap tenu (SOURCES_CAP) ; source_absente : alarme « pilote:source ».
    "source": (_chaine, SOURCES_CAP[0]),
    "source_absente": (_booleen, False),
    # 0.20.0 : méthode de virage (METHODES_VIRAGE) et rayon des virages en méthode « rayon » (m).
    "methode": (_chaine, METHODE_TAUX),
    "rayon": (_nombre_positif, RAYON_PILOTE_DEFAUT),
})
# Réglages d'un message pilote de la cabine (null ou absent : inchangé). 0.16.0 : source (chaîne). 0.20.0 : methode
# (chaîne), rayon (nombre).
CHAMPS_PILOTE = ("mode", "cap", "gain", "contre_barre", "limite", "taux_max", "ecart_alarme", "source", "methode",
                 "rayon")

# J6a : préparation de l'exercice (salle.preparation, message preparation de l'instructeur).
_CHAINE_OU_NULL = _ou_null(_chaine)


def _position_complete(lus: dict[str, Any], lieu: str) -> None:
    """Navire du message preparation : lat et lon, ou n et e, donnés (l'autre paire est calculée par le serveur)."""
    if not ((lus["lat"] is not None and lus["lon"] is not None) or (lus["n"] is not None and lus["e"] is not None)):
        raise _defaut((f"{lieu}." if lieu else "") + "lat", "position attendue : lat et lon, ou n et e")


# 0.18.0 (J10) : route d'un PNJ (`pytheas.serveur.trafic.cinematique`) : points tournants (n, e du plan de calcul ; vitesse du
# segment qui part du point, null : inchangée ; attente au point ; rayon ou angle de barre de la giration, null :
# automatique), vitesse du premier segment, heure de départ (s d'exercice, null : aussitôt), fin de route.
def _nombre_non_negatif_ou_null(valeur: Any, lieu: str) -> float | None:
    return None if valeur is None else _nombre_non_negatif(valeur, lieu)


def _nombre_positif_ou_null(valeur: Any, lieu: str) -> float | None:
    if valeur is None:
        return None
    nombre = _nombre(valeur, lieu)
    if nombre <= 0.0:
        raise _defaut(lieu, "nombre > 0, ou null, attendu")
    return nombre


def _attente(valeur: Any, lieu: str) -> float:
    nombre = _nombre(valeur, lieu)
    if not 0.0 <= nombre <= ROUTE_ATTENTE_MAX:
        raise _defaut(lieu, f"nombre de 0 à {ROUTE_ATTENTE_MAX:g} attendu")
    return nombre


def _fin_route(valeur: Any, lieu: str) -> str:
    texte = _chaine(valeur, lieu)
    if texte not in FINS_ROUTE:
        raise _defaut(lieu, f"fin de route parmi {', '.join(FINS_ROUTE)} attendue")
    return texte


def _phase_route(valeur: Any, lieu: str) -> str:
    texte = _chaine(valeur, lieu)
    if texte not in PHASES_ROUTE:
        raise _defaut(lieu, f"phase parmi {', '.join(PHASES_ROUTE)} attendue")
    return texte


def _bande_radar(valeur: Any, lieu: str) -> str:
    texte = _chaine(valeur, lieu)
    if texte not in ("X", "S"):
        raise _defaut(lieu, "bande \"X\" ou \"S\" attendue")
    return texte


def _statut_trafic(valeur: Any, lieu: str) -> str:
    texte = _chaine(valeur, lieu)
    if texte not in ("", *STATUTS_TRAFIC):
        raise _defaut(lieu, f"statut parmi {', '.join(STATUTS_TRAFIC)}, ou \"\" (par défaut), attendu")
    return texte


def _statut_au_point(valeur: Any, lieu: str) -> str | None:
    if valeur is not None and valeur not in STATUTS_POINT_ROUTE:
        raise _defaut(lieu, f"statut parmi {', '.join(STATUTS_POINT_ROUTE)}, ou null, attendu")
    return valeur


def _point_coherent(lus: dict[str, Any], lieu: str) -> None:
    if lus["rayon"] is not None and lus["barre"] is not None:
        raise _defaut((f"{lieu}." if lieu else "") + "barre", "rayon ou barre, pas les deux")
    if lus["statut"] is None:            # absent : inchangé ; une route sans statut garde sa forme canonique
        del lus["statut"]


_POINT_ROUTE = _objet({"n": (_nombre, _OBLIGATOIRE), "e": (_nombre, _OBLIGATOIRE),
                       "vitesse": (_nombre_non_negatif_ou_null, None), "attente": (_attente, 0.0),
                       "rayon": (_nombre_positif_ou_null, None), "barre": (_nombre_positif_ou_null, None),
                       # 0.26.0 : statut pris par le navire quand il passe ce point.
                       "statut": (_statut_au_point, None)},
                      _point_coherent)


def _points_route(valeur: Any, lieu: str) -> list[dict[str, Any]]:
    if not isinstance(valeur, list):
        raise _defaut(lieu, "tableau attendu")
    if not 1 <= len(valeur) <= ROUTE_POINTS_MAX:
        raise _defaut(lieu, f"de 1 à {ROUTE_POINTS_MAX} points attendus")
    return [_POINT_ROUTE(point, f"{lieu}[{indice}]") for indice, point in enumerate(valeur)]


LIRE_ROUTE = _objet({"points": (_points_route, _OBLIGATOIRE), "vitesse": (_nombre_non_negatif, _OBLIGATOIRE),
                     "depart": (_nombre_non_negatif_ou_null, None), "fin": (_fin_route, FIN_ROUTE_DEFAUT)})
_ROUTE_OU_NULL = _ou_null(LIRE_ROUTE)


def lire_route(valeur: Any, lieu: str = "route") -> dict[str, Any]:
    """0.18.0 : route d'un PNJ sous sa forme canonique (scénarios, essais) ; ErreurProtocole sinon."""
    return LIRE_ROUTE(valeur, lieu)


def _route_sans_cabine(lus: dict[str, Any], lieu: str) -> None:
    for cle in ("route", "statut"):
        if lus[cle] and lus["cabine"]:
            raise _defaut((f"{lieu}." if lieu else "") + cle, f"{cle} seulement pour un navire sans cabine")


def _schema_navire_prepare(serveur: bool) -> dict[str, tuple[Lecteur, Any]]:
    position = {cle: ((_nombre, _OBLIGATOIRE) if serveur else (_NOMBRE_OU_NULL, None))
                for cle in ("lat", "lon", "n", "e")}
    return {"nom": (_chaine_non_vide, _OBLIGATOIRE), "modele": (_chaine, _OBLIGATOIRE),
            "titre": (_chaine, _Comme("modele")), "cabine": (_chaine, ""), **position,
            "cap": (_nombre, _OBLIGATOIRE), "vitesse": (_nombre, _OBLIGATOIRE),
            # 0.16.0 : instruments en service sur le navire (INSTRUMENTS par défaut).
            "instruments": (_tableau(_chaine), list(INSTRUMENTS)),
            # 0.18.0 : livrée ("" : par défaut du modèle ; LIVREE_HASARD : tirée par le serveur) ; route (sans cabine).
            "livree": (_chaine, ""), "route": (_ROUTE_OU_NULL, None),
            # 0.26.0 : statut de navigation au départ (sans cabine).
            "statut": (_statut_trafic, ""),
            # Nom du navire propre à l'exercice, émis à l'AIS ("" : celui du modèle ; ETDEL, 16/12/2026).
            "nom_ais": (_chaine, ""),
            # 0.31.0 : navire invalide gardé dans la préparation sans être construit (motif ; "" : valide).
            **({"motif": (_chaine, "")} if serveur else {})}


def _navire_prepare_client(lus: dict[str, Any], lieu: str) -> None:
    _position_complete(lus, lieu)
    _route_sans_cabine(lus, lieu)


def _schema_preparation(serveur: bool) -> dict[str, tuple[Lecteur, Any]]:
    navire = _objet(_schema_navire_prepare(serveur), _route_sans_cabine if serveur else _navire_prepare_client)
    return {"nom": (_chaine, _OBLIGATOIRE), "titre": (_chaine, _Comme("nom")), "zone": (_chaine, _OBLIGATOIRE),
            "debut": (_chaine, _OBLIGATOIRE), "environnement": (_REGLAGES, _OBLIGATOIRE),
            "navires": (_tableau(navire), _OBLIGATOIRE),
            # J12 : zones d'environnement de l'instructeur rangées dans le scénario préparé.
            "zones": (_tableau(_ZONE_ENVIRONNEMENT), [])}


_PREPARATION_CLIENT = _objet(_schema_preparation(serveur=False))
_PREPARATION_SERVEUR = _objet(_schema_preparation(serveur=True))
_NOM_TITRE = _objet({"nom": (_chaine, _OBLIGATOIRE), "titre": (_chaine, _Comme("nom"))})
_BIBLIOTHEQUE = _objet({"zones": (_tableau(_NOM_TITRE), []),
                        "navires": (_tableau(_objet({"modele": (_chaine, _OBLIGATOIRE),
                                                     "titre": (_chaine, _Comme("modele")),
                                                     # 0.18.0 : livrées nommées du modèle.
                                                     "livrees": (_tableau(_chaine), [])})), []),
                        # 17/12/2026 (explorateur d'exercices), ajout compatible : résumé de chaque scénario.
                        "scenarios": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE),
                                                       "titre": (_chaine, _Comme("nom")), "zone": (_chaine, ""),
                                                       "description": (_chaine, ""),
                                                       "navires_joues": (_entier, 0.0), "trafic": (_entier, 0.0),
                                                       "cabines": (_tableau(_chaine), []),
                                                       "livre": (_booleen, False)})), [])})


def _regimes_ordonnes_par_defaut(lus: dict[str, Any]) -> list[float | None]:
    """regimes_ordonnes absent (mono-hélice, serveur antérieur à 0.5.0) : regime_ordonne pour chaque hélice."""
    return [lus["regime_ordonne"]] * len(lus["regimes"])


def _barres_ordonnees_par_defaut(lus: dict[str, Any]) -> list[float | None]:
    """barres_ordonnees absent (barre commune, serveur antérieur à 0.6.0) : barre_ordonnee pour chaque safran."""
    return [lus["barre_ordonnee"]] * len(lus["barres"])


_SCHEMA_NAVIRE_ETAT = {
    "nom": (_chaine, _OBLIGATOIRE),
    **{cle: (_NOMBRE_OU_NULL, _OBLIGATOIRE)
       for cle in ("n", "e", "lat", "lon", "cap_grille", "cap_vrai", "u", "v", "r", "vitesse_fond", "route_fond",
                   "vitesse_surface")},
    "u_eau": (_NOMBRE_OU_NULL, None),     # 0.31.0 : u_r signée (m/s, > 0 en avant), vérité du poste tout-en-un
    # Marée au navire et visibilité locale, comme monde.navires[] (vue 3D de la fenêtre tout_en_un).
    "maree": (_NOMBRE_OU_NULL, None),
    "visibilite": (_ou_null(_visibilite), None),
    # Orientation du ciel étoilé vue du navire (comme monde.navires[].ciel).
    "ciel": (_ou_null(_uplet_de_nombres(4)), None),
    "v_avant": (_NOMBRE_OU_NULL, None),
    "v_arriere": (_NOMBRE_OU_NULL, None),
    # J3 (0.9.0) : gîte φ (rad, > 0 sur tribord) et vitesse de roulis p (rad/s) d'un navire en 4DDL ; 0 sinon.
    "gite": (_NOMBRE_OU_NULL, 0.0),
    "p": (_NOMBRE_OU_NULL, 0.0),
    # 0.18.0 : tangage (rad, > 0 l'avant se lève) et pilonnement (m, > 0 vers le haut) illustratifs d'un PNJ.
    "tangage": (_NOMBRE_OU_NULL, 0.0),
    "pilonnement": (_NOMBRE_OU_NULL, 0.0),
    "barre_ordonnee": (_NOMBRE_OU_NULL, _OBLIGATOIRE),
    "barres": (_tableau(_NOMBRE_OU_NULL), _OBLIGATOIRE),
    "barres_ordonnees": (_tableau(_NOMBRE_OU_NULL), _Calcule(_barres_ordonnees_par_defaut)),
    "regime_ordonne": (_NOMBRE_OU_NULL, _OBLIGATOIRE),
    "regimes": (_tableau(_NOMBRE_OU_NULL), _OBLIGATOIRE),
    "regimes_ordonnes": (_tableau(_NOMBRE_OU_NULL), _Calcule(_regimes_ordonnes_par_defaut)),
    "pas_ordonnes": (_tableau(_NOMBRE_OU_NULL), []),
    "pas": (_tableau(_NOMBRE_OU_NULL), []),
    "drapeaux": (_tableau(_booleen), []),
    "puissances": (_tableau(_NOMBRE_OU_NULL), []),
    # « poussee » : effort latéral réel du propulseur (N, repère navire, > 0 vers tribord), calculé par le serveur.
    "propulseurs": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "ordre": (_NOMBRE_OU_NULL, _OBLIGATOIRE),
                                     "reel": (_NOMBRE_OU_NULL, _OBLIGATOIRE), "poussee": (_NOMBRE_OU_NULL, None)})),
                    []),
    # J4 : leviers (ordres « pas_<nom> » d'une machine à modes) et modes des lignes à pas variable, air de lancement
    # et alarmes de la machine.
    "leviers": (_tableau(_NOMBRE_OU_NULL), []),
    "modes": (_tableau(_chaine), []),
    "pression_air": (_NOMBRE_OU_NULL, None),
    "compresseurs_air": (_booleen, False),
    "alarmes_machine": (_tableau(_chaine), []),
    # J5 (0.10.0) : petits fonds (m) ; absents en eau profonde. 0.15.1 : « sonde » et « squat » ne sont plus publiés
    # (lus encore) ; « sondes » : distance du transducteur avant, puis arrière, au fond (sondeur à deux transducteurs).
    "sonde": (_NOMBRE_OU_NULL, None),
    "hsq": (_NOMBRE_OU_NULL, None),
    "squat": (_NOMBRE_OU_NULL, None),
    "sondes": (_tableau(_NOMBRE_OU_NULL), []),
    "alertes": (_tableau(_chaine), _OBLIGATOIRE),
    # J6a : navire figé par un contact (cause, objet touché) ; propulseurs d'étrave en service (commande commune).
    "fige": (_ou_null(_objet({"cause": (_chaine, _OBLIGATOIRE), "objet": (_chaine, _OBLIGATOIRE)})), None),
    "en_service": (_ou_null(_entier), None),
    # 0.15.1 : propulseurs d'étrave choisis en service (masque, bit i : propulseur i ; remplace « en_service », lu
    # encore).
    "choisis": (_ou_null(_entier), None),
    # J7 : feux de navigation allumés (bit i : feu i de navires[].feux) ; 0 : tous éteints.
    "feux": (_entier, 0.0),
    # 0.15.1 : marques de jour hissées, de haut en bas ("" : aucune).
    "marques": (_marques, ""),
    # 0.18.0 : route d'un PNJ (point visé, phase ; null : sans route), vérité du poste instructeur.
    "route": (_ou_null(_objet({"point": (_entier, _OBLIGATOIRE), "phase": (_phase_route, _OBLIGATOIRE)})), None),
    # 0.26.0 : statut de navigation en vigueur d'un navire de trafic, vérité ("" : navire de cabine).
    "statut": (_statut_trafic, ""),
}

_SCHEMA_DESCRIPTION_NAVIRE = {
    "nom": (_chaine, _OBLIGATOIRE),
    "modele": (_chaine, ""),
    "titre": (_chaine, _Comme("nom")),
    "type_navire": (_chaine, ""),
    "joue": (_booleen, _OBLIGATOIRE),
    "Lpp": (_nombre, _OBLIGATOIRE),
    "B": (_nombre, _OBLIGATOIRE),
    "d": (_nombre, _OBLIGATOIRE),
    "nombre_safrans": (_entier, _OBLIGATOIRE),
    "barre_max": (_nombre, _OBLIGATOIRE),
    "vitesse_barre": (_nombre, _OBLIGATOIRE),
    "nombre_helices": (_entier, _OBLIGATOIRE),
    "regime_min": (_nombre, _OBLIGATOIRE),
    "regime_max": (_nombre, _OBLIGATOIRE),
    "transmetteur": (_tableau(_objet({"position": (_chaine, _OBLIGATOIRE), "libelle": (_chaine, _Comme("position")),
                                      "regime": (_nombre, _OBLIGATOIRE), "pas": (_NOMBRE_OU_NULL, None)})),
                     _OBLIGATOIRE),
    "commandes": (_tableau(_chaine), _OBLIGATOIRE),
    "helices": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "y": (_nombre, _OBLIGATOIRE),
                                 "type": (_chaine, HELICE_PAS_FIXE), "P_D_max": (_NOMBRE_OU_NULL, None),
                                 "regime": (_NOMBRE_OU_NULL, None), "pas_min": (_NOMBRE_OU_NULL, None)})), []),
    "safrans": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "y": (_nombre, _OBLIGATOIRE)})), []),
    "propulseurs": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "x": (_nombre, _OBLIGATOIRE),
                                     "poussee_max": (_nombre, _OBLIGATOIRE)})), []),
    # 0.15.1 : mode de la machine sans lequel les propulseurs d'étrave n'ont pas de puissance (l'un de
    # MODES_PAS_VARIABLE ; "" : propulseurs alimentés en tout mode).
    "propulseurs_mode_requis": (_chaine, ""),
    # 0.15.1 : tirants d'eau avant et arrière mesurés par les capteurs du navire (m ; [] : non publiés).
    "tirants": (_tableau(_nombre), []),
    # J20 : antennes radar TX A, TX B (m, repère navire depuis O ; hauteur au-dessus de la flottaison au repos) : point
    # de référence commun de l'ARPA (MSC.192(79) § 5.9) ; [] : non publiées.
    "radars": (_tableau(_objet({"bande": (_bande_radar, _OBLIGATOIRE), "x": (_nombre, _OBLIGATOIRE),
                                "y": (_nombre, _OBLIGATOIRE), "hauteur": (_nombre_positif, _OBLIGATOIRE)})), []),
    # J4 : air de lancement (null : pas d'air de lancement modélisé).
    "air_lancement": (_ou_null(_objet({cle: (_nombre_positif, _OBLIGATOIRE)
                                       for cle in ("pression_max", "pression_min", "pression_alarme")},
                                      _pressions_ordonnees)), None),
    # J12a : passerelle et silhouette (null : non déclarées dans navire.toml).
    "passerelle": (_ou_null(_PASSERELLE), None),
    # J7 : feux de navigation du navire (ordre des bits de etat.navires[].feux) et sifflet (null : non décrit).
    "feux": (_tableau(_FEU_NAVIRE), []),
    "sifflet": (_ou_null(_objet({"frequence": (_nombre_positif, _OBLIGATOIRE),
                                 "portee": (_nombre_positif, _OBLIGATOIRE)})), None),
    # J7 : puissance maximale d'une ligne d'arbres (kW ; null : non donnée), jauge de charge du conning.
    "puissance_max": (_ou_null(_nombre_positif), None),
    # J8 : apparence du modèle 3D (section [apparence] de navire.toml, telle quelle : gabarit, livrée, nom peint…).
    "apparence": (_apparence, {}),
    # 0.18.0 : livrée nommée appliquée ("" : celle de [apparence]), résolue par le serveur.
    "livree": (_chaine, ""),
    # Nom émis à l'AIS (message 5), tel qu'un récepteur le lit.
    "nom_ais": (_chaine, ""),
}

# 0.16.0 (J9a) : flux « monde » : par navire, ce qui se voit de l'extérieur (pose, mouvement pour l'interpolation,
# régimes et pas pour le remous, feux et marques), nombres arrondis à la précision de l'affichage.
_SCHEMA_NAVIRE_MONDE = {
    "nom": (_chaine, _OBLIGATOIRE),
    **{cle: (_NOMBRE_OU_NULL, _OBLIGATOIRE) for cle in ("n", "e", "cap_grille", "cap_vrai", "u", "v", "r")},
    "gite": (_NOMBRE_OU_NULL, 0.0),
    "p": (_NOMBRE_OU_NULL, 0.0),
    "tangage": (_NOMBRE_OU_NULL, 0.0),
    "pilonnement": (_NOMBRE_OU_NULL, 0.0),
    "vitesse_surface": (_NOMBRE_OU_NULL, 0.0),
    "regimes": (_tableau(_NOMBRE_OU_NULL), []),
    "pas": (_tableau(_NOMBRE_OU_NULL), []),
    "feux": (_entier, 0.0),
    "marques": (_marques, ""),
    # J12 : hauteur de la marée au navire au-dessus du ZH de référence de la zone (m ; null : marée fixe de la zone,
    # zone.maree) et visibilité locale (m ; null : celle de l'environnement), zones de l'instructeur comprises.
    "maree": (_NOMBRE_OU_NULL, None),
    "visibilite": (_ou_null(_visibilite), None),
    # Orientation du ciel étoilé vue du navire, à l'heure de l'exercice : quaternion (x, y, z, w) du repère équatorial
    # J2000 au repère local (Est, Nord, haut), `pytheas.commun.etoiles` ; null : non publiée (PNJ cinématique, exercice
    # sans date).
    "ciel": (_ou_null(_uplet_de_nombres(4)), None),
}
# 0.16.0 : flux « instruments » : le navire de la cabine, sans aucune grandeur mesurée (position, cap, vitesses,
# giration, gîte, sondes partent en NMEA, des seuls instruments en service) : état des commandes (barres ordonnées et
# réelles : axiomètre de barre ; régimes et pas : indicateurs de la machine), alarmes, réglages de la cabine.
CHAMPS_ETAT_COMMANDES = ("barre_ordonnee", "barres", "barres_ordonnees", "regime_ordonne", "regimes",
                         "regimes_ordonnes", "pas_ordonnes", "pas", "drapeaux", "puissances", "propulseurs", "leviers",
                         "modes", "pression_air", "compresseurs_air", "alarmes_machine", "alertes", "fige", "choisis",
                         "feux", "marques")
_SCHEMA_NAVIRE_INSTRUMENTS = {
    "nom": (_chaine, _OBLIGATOIRE),
    **{cle: _SCHEMA_NAVIRE_ETAT[cle] for cle in CHAMPS_ETAT_COMMANDES},
    "instruments": (_tableau(_chaine), list(INSTRUMENTS)),
    # 0.31.0 : afficheurs allumés, un par copie (« instrument/copie ») ; tous éteints au départ (§ 6.5).
    "afficheurs_allumes": (_tableau(_chaine), []),
    "ais": (_objet({"en_service": (_booleen, True), "statut": (_entier, 0.0),
                    # 0.20.0 (J11b) : données de voyage (défauts : non disponibles).
                    "destination": (_chaine, ""), "tirant": (_nombre_non_negatif, 0.0), "eta": (_chaine, ""),
                    "personnes": (_entier, 0.0)}),
            {"en_service": True, "statut": 0.0, "destination": "", "tirant": 0.0, "eta": "", "personnes": 0.0}),
}
_ECLAIRAGE_FLUX = _objet({"decalage": (_nombre, 0.0), "transition": (_nombre_non_negatif, TRANSITION_ECLAIRAGE_DEFAUT),
                          "changement": (_entier, 0.0)})
_ECLAIRAGE_DEFAUT = {"decalage": 0.0, "transition": TRANSITION_ECLAIRAGE_DEFAUT, "changement": 0.0}
_ECLAIRAGE_SALLE = _objet({"heure": (_chaine, _OBLIGATOIRE), "decalage": (_nombre, 0.0),
                           "transition": (_nombre_non_negatif, TRANSITION_ECLAIRAGE_DEFAUT)})
_FENETRE_SALLE = _objet({"id": (_chaine, _OBLIGATOIRE), "navire": (_chaine, ""), "cabine": (_chaine, ""),
                         "fenetre": (_chaine, ""), "poste": (_chaine, ""), "numero": (_entier, 1.0),
                         "adresse": (_chaine, ""), "commande": (_booleen, False),
                         # Commande par groupe (07/11/2026) : groupes tenus par la fenêtre.
                         "groupes": (_tableau(_chaine), [])})

# 0.17.0 (J9b) : écrans de cabine et configurateur. Vue d'un écran (calculée par le serveur depuis la cabine dessinée) :
# azimut de sa normale vu de l'œil (rad, > 0 sur tribord) ; bords gauche, droit, bas, haut de l'écran en projection
# décentrée sur son plan, à distance unité de l'œil (tangentes, sans dimension ; gauche < droite, bas < haut).
def _vue_ecran_ordonnee(lus: dict[str, Any], lieu: str) -> None:
    if not (lus["gauche"] < lus["droite"] and lus["bas"] < lus["haut"]):
        raise _defaut(lieu, "bords attendus dans l'ordre : gauche < droite, bas < haut")


_VUE_ECRAN = _objet({cle: (_nombre, _OBLIGATOIRE) for cle in ("azimut", "gauche", "droite", "bas", "haut")},
                    _vue_ecran_ordonnee)
# Place d'une cabine (écran sur le plan vu de dessus, repère de la cabine : x vers tribord, y vers l'avant, m) : nom
# lisible, écran qui l'occupe ("" : place libre), rôles de la fenêtre ("" : aucun), centre, orientation (direction du
# regard de l'officier vers l'écran, rad, > 0 sur tribord), taille de l'image (m), bord bas au-dessus du plancher (m) ;
# vue calculée par le serveur pour un écran de vue (ignorée à l'entrée). 0.18.0 : pose parmi POSES_ECRAN (défaut
# POSE_DEBOUT) ; écran à plat : `hauteur` est la profondeur de l'image sur le pupitre (le long de la normale, haut de
# l'image du côté opposé à l'officier), `bas` la hauteur de l'image au-dessus du plancher.
def _pose_ecran(valeur: Any, lieu: str) -> str:
    texte = _chaine(valeur, lieu)
    if texte not in POSES_ECRAN:
        raise _defaut(lieu, f"pose parmi {', '.join(POSES_ECRAN)} attendue")
    return texte


def _image_hauteur(valeur: Any, lieu: str) -> float:
    part = _nombre(valeur, lieu)
    if not IMAGE_HAUTEUR_MIN <= part <= 1.0:
        raise _defaut(lieu, f"part de {IMAGE_HAUTEUR_MIN} à 1 attendue")
    return part


def _image_position(valeur: Any, lieu: str) -> str:
    texte = _chaine(valeur, lieu)
    if texte not in IMAGE_POSITIONS:
        raise _defaut(lieu, f"position parmi {', '.join(IMAGE_POSITIONS)} attendue")
    return texte


_PLACE = _objet({
    # Écran de vue (ETDEL, 16/12/2026) : hauteur d'image utile (part de la hauteur de l'écran) et sa place.
    "image_hauteur": (_image_hauteur, 1.0), "image_position": (_image_position, IMAGE_POSITIONS[0]),
    "nom": (_chaine, ""), "ident": (_chaine, ""), "roles": (_chaine, ""),
    "x": (_nombre, _OBLIGATOIRE), "y": (_nombre, _OBLIGATOIRE), "orientation": (_nombre, 0.0),
    "largeur": (_nombre_positif, _OBLIGATOIRE), "hauteur": (_nombre_positif, _OBLIGATOIRE),
    "bas": (_nombre, BAS_ECRAN_DEFAUT), "pose": (_pose_ecran, POSE_DEBOUT), "vue": (_ou_null(_VUE_ECRAN), None),
    # 0.31.0 : écrans de Windows du même PC couverts en plus par la fenêtre ; sortie son de la cabine ; écran d'un PC
    # tourné en portrait (faux : paysage ; un appareil Android s'oriente seul).
    "ecrans": (_tableau(_entier), []), "son": (_booleen, False), "portrait": (_booleen, False),
    # 0.31.0 : GPS et gyro dont la fenêtre de la place montre les mesures (GPS 1 ou 2, GYRO 1 ou 2).
    "gps": (_numero_capteur, 1.0), "gyro": (_numero_capteur, 1.0),
    # 0.31.0 (ETDEL, 15/11/2026) : fenêtre de la place en plein écran (faux : en fenêtre ; Android et écrans joints :
    # sans effet).
    "plein_ecran": (_booleen, False),
})
# Disposition d'une cabine : œil de l'officier (m, hauteur au-dessus du plancher), places, instruments en service de
# la configuration, type de navire et nom de la configuration enregistrée dont elle vient ("" : aucune).
_DISPOSITION = _objet({
    "oeil": (_objet({"x": (_nombre, 0.0), "y": (_nombre, 0.0), "hauteur": (_nombre_positif, _OBLIGATOIRE)}),
             _OBLIGATOIRE),
    "places": (_tableau(_PLACE), []),
    "instruments": (_tableau(_chaine), list(INSTRUMENTS)),
    "type_navire": (_chaine, ""),
    "nom": (_chaine, ""),
})
_ECRAN_ETAT = _objet({
    "ident": (_chaine_non_vide, _OBLIGATOIRE), "numero": (_entier, _OBLIGATOIRE), "poste": (_chaine, ""),
    "ecran": (_entier, 0.0), "largeur": (_entier, 0.0), "hauteur": (_entier, 0.0),
    "largeur_mm": (_nombre_non_negatif, 0.0), "hauteur_mm": (_nombre_non_negatif, 0.0),
    "application": (_chaine, ""), "plateforme": (_chaine, ""), "present": (_booleen, False),
    "fenetre_largeur": (_entier, 0.0), "fenetre_hauteur": (_entier, 0.0),
    "libre": (_booleen, False), "adresse": (_chaine, ""), "fenetre_id": (_chaine, ""),
    "cabine": (_chaine, ""), "place": (_chaine, ""), "mode": (_chaine, MODE_CONFIGURATION),
})
_CABINE_ETAT = _objet({
    "cabine": (_chaine_non_vide, _OBLIGATOIRE), "navire": (_chaine, ""), "type_navire": (_chaine, ""),
    "disposition": (_DISPOSITION, _OBLIGATOIRE), "absents": (_tableau(_chaine), []),
    # Places dont l'écran présent fait tourner une autre application que celle de ses rôles (à relancer).
    "a_relancer": (_tableau(_objet({"place": (_chaine, ""), "application": (_chaine, ""),
                                    "attendue": (_chaine, "")})), []),
    "conduite": (_booleen, False),
})
_ENREGISTREE = _objet({"nom": (_chaine_non_vide, _OBLIGATOIRE), "cabine": (_chaine, ""),
                       "type_navire": (_chaine, ""), "places": (_entier, 0.0), "exemple": (_booleen, False)})


# 0.18.0 (J10) : découpage des datagrammes etat et monde ; message pnj ; routes de la salle.
def _parties_coherentes(lus: dict[str, Any], lieu: str) -> None:
    if lus["parties"] < 1.0:
        raise _defaut("parties", "entier ≥ 1 attendu")
    if lus["partie"] >= lus["parties"]:
        raise _defaut("partie", "entier de 0 à parties − 1 attendu")


def _vitesse_pnj(valeur: Any, lieu: str) -> float:
    return _nombre_non_negatif(valeur, lieu)


_NAVIRE_PNJ = _objet({"nom": (_chaine_non_vide, _OBLIGATOIRE), "modele": (_chaine_non_vide, _OBLIGATOIRE),
                      "titre": (_chaine, _Comme("modele")), "n": (_nombre, _OBLIGATOIRE), "e": (_nombre, _OBLIGATOIRE),
                      "cap": (_nombre, _OBLIGATOIRE), "vitesse": (_vitesse_pnj, _OBLIGATOIRE),
                      "livree": (_chaine, ""), "route": (_ROUTE_OU_NULL, None),
                      "statut": (_statut_trafic, ""), "nom_ais": (_chaine, "")})


def _pnj_complet(lus: dict[str, Any], lieu: str) -> None:
    if lus["action"] == ACTION_AJOUTER:
        if lus["navire"] is None:
            raise _defaut("navire", "champ absent")
        lus["nom"] = lus["livree"] = None
    elif lus["action"] in (ACTION_RETIRER, ACTION_LIVREE):
        if not lus["nom"]:
            raise _defaut("nom", "chaîne non vide attendue")
        if lus["action"] == ACTION_LIVREE and lus["livree"] is None:
            raise _defaut("livree", "chaîne attendue")
        lus["navire"] = None
        if lus["action"] == ACTION_RETIRER:
            lus["livree"] = None
    else:
        raise _defaut("action", f"action parmi {', '.join(ACTIONS_PNJ)} attendue")


def _table_de_routes(valeur: Any, lieu: str) -> dict[str, Any]:
    if not isinstance(valeur, dict):
        raise _defaut(lieu, "objet attendu")
    return {nom: LIRE_ROUTE(route, f"{lieu}.{nom}") for nom, route in valeur.items()}


# Schéma de chaque type de message (hors "type") et contraintes entre ses champs.
_SCHEMAS: dict[str, tuple[dict[str, tuple[Lecteur, Any]], Callable[[dict[str, Any], str], None] | None]] = {
    BONJOUR: ({"protocole": (_protocole, _OBLIGATOIRE), "client": (_chaine, ""), "version": (_chaine, ""),
               "role": (_chaine, ROLE_CABINE), "navire": (_CHAINE_OU_NULL, None),
               "fenetre": (_chaine, FENETRE_DEFAUT),
               # 0.16.0 : identité de la fenêtre : nom du PC qui la porte, numéro de la fenêtre sur ce PC.
               "poste": (_chaine, ""), "numero": (_entier, 1.0),
               # 0.17.0 : vue panoramique liée aux autres vues du navire (regard et jumelles relayés entre elles).
               "vue_liee": (_booleen, False),
               # J12 (0.22.0) : le poste demande les champs de l'environnement et les courbes de marée (messages champs
               # et marees : poste instructeur ; fenêtres de cabine en mode labo seulement).
               "champs": (_booleen, False)}, None),
    # 0.13.2 : fenetre (null : inchangée) : rôle de la fenêtre choisi après le bonjour (écran d'accueil de Phileas).
    CABINE: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "fenetre": (_CHAINE_OU_NULL, None)}, None),
    PREPARATION: ({"id": _ID, "preparation": (_PREPARATION_CLIENT, _OBLIGATOIRE)}, None),
    EXERCICE: ({"id": _ID, "action": (_chaine, _OBLIGATOIRE)}, None),
    LIBERER: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE)}, None),
    # 0.15.2 : navire déplacé par l'instructeur : position (n, e, plan de calcul), cap vrai, vitesse fond (défaut 0).
    DEPLACER: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "n": (_nombre, _OBLIGATOIRE),
                "e": (_nombre, _OBLIGATOIRE), "cap": (_nombre, _OBLIGATOIRE),
                "vitesse": (_nombre_non_negatif, 0.0)}, None),
    SCENARIO: ({"id": _ID, "action": (_chaine, _OBLIGATOIRE), "nom": (_chaine_non_vide, _OBLIGATOIRE),
                "titre": (_chaine, ""), "remplacer": (_booleen, False)}, None),
    ARRET_SERVEUR: ({"id": _ID}, None),
    # J7 : feux de navigation (nom du feu → 0 éteint, 1 allumé), signal sonore, point de vue de la vue extérieure (le
    # même message, id null, relayé par le serveur aux fenêtres du navire), son relayé à toutes les cabines.
    FEUX: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE),
            "feux": (_table_de_nombres(non_vide=True), _OBLIGATOIRE)}, None),
    SIGNAL: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "action": (_chaine, _OBLIGATOIRE),
              "motif": (_tableau(_nombre_positif), [])}, None),
    VUE: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "poste": (_CHAINE_OU_NULL, None),
           "azimut": (_NOMBRE_OU_NULL, None), "site": (_NOMBRE_OU_NULL, None),
           "champ": (_ou_null(_nombre_positif), None),
           # ETDEL, 16/12/2026 : yeux de la timonerie en arrière (> 0) de la place de l'officier (m).
           "recul": (_NOMBRE_OU_NULL, None),
           # Écrans de vue placés ouverts sur le navire, joints par le serveur à la vue relayée (secteurs vus).
           "panorama": (_ou_null(_tableau(_VUE_ECRAN)), None)}, _vue_complete),
    # 0.15.1 : marques de jour ("" : aucune) ; réglages du pilote automatique (null : inchangé) ; état du pilote,
    # envoyé par le serveur aux fenêtres du navire à chaque changement.
    MARQUES: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "marques": (_marques, _OBLIGATOIRE)}, None),
    PILOTE: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "mode": (_CHAINE_OU_NULL, None),
              **{cle: (_NOMBRE_OU_NULL, None) for cle in CHAMPS_PILOTE[1:7]},
              "source": (_CHAINE_OU_NULL, None), "methode": (_CHAINE_OU_NULL, None),
              "rayon": (_NOMBRE_OU_NULL, None)}, _pilote_complet),
    # 0.16.0 (J9a) : prise de commande du navire par une fenêtre de conduite ; interrupteur d'un afficheur ; transpondeur
    # AIS (en service, statut de navigation, au moins l'un) ; heure d'éclairage de l'instructeur (date et heure ISO
    # 8601 avec fuseau, null : retour à l'heure de l'exercice ; transition en s).
    # 07/11/2026 : `groupe`, ce que la fenêtre prend (absent : tout ce qu'elle peut tenir).
    COMMANDE: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "groupe": (_chaine, "")}, None),
    ETAT_COMMANDE: ({"navire": (_chaine_non_vide, _OBLIGATOIRE), "groupes": (_groupes_commande, _OBLIGATOIRE)}, None),
    AFFICHEUR: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "instrument": (_chaine, _OBLIGATOIRE),
                 "marche": (_booleen, _OBLIGATOIRE),
                 # 0.31.0 : copie de l'afficheur (appareil ou onglet et fenêtre ; "" : copie commune).
                 "copie": (_chaine, "")}, None),
    AIS: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "en_service": (_ou_null(_booleen), None),
           "statut": (_ou_null(_entier), None),
           # 0.20.0 (J11b) : données de voyage (null : inchangées), bornées par le serveur.
           "destination": (_CHAINE_OU_NULL, None), "tirant": (_NOMBRE_OU_NULL, None),
           "eta": (_CHAINE_OU_NULL, None), "personnes": (_ou_null(_entier), None)},
          _au_moins_un("en_service", "statut", "destination", "tirant", "eta", "personnes")),
    # J20 : portée en m (une des échelles du radar), impulsion en s (0 : choisie selon l'échelle) ; émetteur choisi
    # (0 : TX A, 1 : TX B), accord automatique (afc) ou position de la commande manuelle (accord, 0 à 1) ; null : inchangé.
    # Port UDP où la fenêtre attend la vidéo (null : PORT_VIDEO_DEFAUT de capteurs/radar/video.py, 47302).
    REGLAGES_RADAR: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "emission": (_ou_null(_booleen), None),
                      "portee": (_NOMBRE_OU_NULL, None), "impulsion": (_NOMBRE_OU_NULL, None),
                      "emetteur": (_ou_null(_entier), None), "afc": (_ou_null(_booleen), None),
                      "accord": (_ou_null(_fraction), None), "port_video": (_ou_null(_port), None)},
                     _au_moins_un("emission", "portee", "impulsion", "emetteur", "afc", "accord")),
    ECLAIRAGE: ({"id": _ID, "heure": (_CHAINE_OU_NULL, None),
                 "transition": (_nombre_non_negatif, TRANSITION_ECLAIRAGE_DEFAUT)}, None),
    ETAT_PILOTE: ({"navire": (_chaine_non_vide, _OBLIGATOIRE), "pilote": (_PILOTE, _OBLIGATOIRE)}, None),
    # 0.17.0 (J9b) : annonce d'un écran (fenêtre de Phileas) ; affectation de l'écran par le serveur ; actions du
    # configurateur du poste instructeur ; état des écrans et des cabines, au poste instructeur.
    ECRAN: ({"id": _ID, "appareil": (_chaine, ""), "poste": (_chaine_non_vide, _OBLIGATOIRE), "ecran": (_entier, 0.0),
             "largeur": (_entier, _OBLIGATOIRE), "hauteur": (_entier, _OBLIGATOIRE),
             "largeur_mm": (_nombre_non_negatif, 0.0), "hauteur_mm": (_nombre_non_negatif, 0.0),
             "application": (_chaine, ""), "plateforme": (_chaine, ""), "libre": (_booleen, False),
             # 0.31.0 : taille de la fenêtre (px ; 0 : inconnue).
             "fenetre_largeur": (_entier, 0.0), "fenetre_hauteur": (_entier, 0.0),
             # 27/11/2026 : identifiant de la dernière affectation reçue par la fenêtre, gardé d'une connexion à
             # l'autre ("" : aucune) ; la fenêtre reconnectée reprend son écran.
             "reprise": (_chaine, "")}, None),
    AFFECTATION: ({"ident": (_chaine_non_vide, _OBLIGATOIRE), "numero": (_entier, _OBLIGATOIRE),
                   "mode": (_chaine, _OBLIGATOIRE), "nom": (_chaine, ""), "cabine": (_chaine, ""),
                   "navire": (_chaine, ""), "roles": (_chaine, ""), "vue": (_ou_null(_VUE_ECRAN), None),
                   "panorama": (_tableau(_VUE_ECRAN), []), "clignoter": (_booleen, False),
                   # 0.31.0 : écrans de Windows couverts par la fenêtre (le sien d'abord ; [] : le sien seul) ; sortie
                   # son de la cabine (faux : fenêtre muette).
                   "ecrans": (_tableau(_entier), []), "son": (_booleen, True),
                   # 0.31.0 : écran de la place tourné en portrait (faux : paysage) ; GPS et gyro de la place.
                   "portrait": (_booleen, False), "gps": (_numero_capteur, 1.0), "gyro": (_numero_capteur, 1.0),
                   # 0.31.0 : fenêtre de la place en plein écran (faux : en fenêtre).
                   "plein_ecran": (_booleen, False),
                   # Zone d'image d'un écran de vue : bords haut et bas, en part de la hauteur depuis le haut.
                   "image_haut": (_nombre, 0.0), "image_bas": (_nombre, 1.0)},
                  None),
    CONFIGURATEUR: ({"id": _ID, "action": (_chaine, _OBLIGATOIRE), "cabine": (_chaine, ""), "ident": (_chaine, ""),
                     "mode": (_chaine, ""), "nom": (_chaine, ""), "nouveau_nom": (_chaine, ""),
                     "archive": (_chaine, ""), "remplacer": (_booleen, False),
                     "disposition": (_ou_null(_DISPOSITION), None)}, None),
    CABINES: ({"ecrans": (_tableau(_ECRAN_ETAT), []), "cabines": (_tableau(_CABINE_ETAT), []),
               "enregistrees": (_tableau(_ENREGISTREE), []), "archives": (_tableau(_chaine), []),
               "archive": (_chaine, "")}, None),
    # 0.15.2 : acquittement d'une alarme du navire (fenêtre de cabine) ; état des acquittements du navire (serveur, à
    # toutes ses fenêtres).
    ACQUITTER: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "alarme": (lire_code_alarme, _OBLIGATOIRE)},
                None),
    ETAT_ACQUITTEMENTS: ({"navire": (_chaine_non_vide, _OBLIGATOIRE),
                          "acquittements": (_acquittements, _OBLIGATOIRE)}, None),
    SON: ({"navire": (_chaine_non_vide, _OBLIGATOIRE), "action": (_chaine, _OBLIGATOIRE),
           "motif": (_tableau(_nombre_positif), []), "n": (_nombre, _OBLIGATOIRE), "e": (_nombre, _OBLIGATOIRE),
           "frequence": (_nombre_positif, _OBLIGATOIRE), "portee": (_nombre_positif, _OBLIGATOIRE),
           "heure": (_nombre, _OBLIGATOIRE)}, None),
    SALLE: ({"etat": (_chaine, _OBLIGATOIRE), "navire": (_chaine, ""),
             "preparation": (_PREPARATION_SERVEUR, _OBLIGATOIRE),
             "cabines": (_tableau(_objet({"navire": (_chaine, _OBLIGATOIRE), "cabine": (_chaine, _OBLIGATOIRE),
                                          "fenetres": (_entier, _OBLIGATOIRE)})), []),
             "bibliotheque": (_BIBLIOTHEQUE, {"zones": [], "navires": [], "scenarios": []}),
             # 0.16.0 : temps déclenché (déroulé en quatre temps) ; heure d'éclairage ; fenêtres connectées.
             "declenche": (_booleen, False), "eclairage": (_ou_null(_ECLAIRAGE_SALLE), None),
             "fenetres": (_tableau(_FENETRE_SALLE), []),
             # 0.18.0 : routes en vigueur pendant l'exercice en cours (nom du navire → route).
             "routes": (_table_de_routes, {})}, None),
    # 0.18.0 (J10) : PNJ ajouté (navire) ou retiré (nom) par l'instructeur ; route d'un PNJ (null : sans route).
    # 0.26.0 : action livree : livrée du navire `nom` changée en place.
    PNJ: ({"id": _ID, "action": (_chaine, _OBLIGATOIRE), "navire": (_ou_null(_NAVIRE_PNJ), None),
           "nom": (_CHAINE_OU_NULL, None), "livree": (_CHAINE_OU_NULL, None)}, _pnj_complet),
    ROUTE: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE), "route": (_ROUTE_OU_NULL, _OBLIGATOIRE)}, None),
    ORDRES: ({"id": _ID, "navire": (_chaine_non_vide, _OBLIGATOIRE),
              "ordres": (_table_de_nombres(non_vide=True), _OBLIGATOIRE)}, None),
    SIMULATION: ({"id": _ID, "pause": (_ou_null(_booleen), None), "acceleration": (_ou_null(_nombre_positif), None)},
                 _au_moins_un("pause", "acceleration")),
    ENVIRONNEMENT: ({"id": _ID, "vent": (_ou_null(_VECTEUR), None), "courant": (_ou_null(_VECTEUR), None),
                     "visibilite": (_ou_null(_visibilite), None),
                     # 0.15.1 : météo visuelle (nombres, bornés par le serveur à [0, 1]).
                     "nuages": (_NOMBRE_OU_NULL, None), "pluie": (_NOMBRE_OU_NULL, None),
                     # J12 : facteur de rafale (nombre, borné par le serveur à [RAFALES_MIN, RAFALES_MAX]).
                     "rafales": (_NOMBRE_OU_NULL, None),
                     # Marée d'un monde réglée par l'instructeur (au niveau du message : une seule marée, pas par zone).
                     "maree": (_ou_null(_REGLAGE_MAREE), None),
                     # 0.29.0 : portes d'écluse forcées fermées (le jeu complet d'id ; [] lève tout ; null : inchangé).
                     "portes_forcees": (_ou_null(_tableau(_chaine)), None)},
                    _au_moins_un("vent", "courant", "visibilite", "nuages", "pluie", "rafales", "maree",
                                 "portes_forcees")),
    # 0.31.0 : efforts X, Y, N (N, N·m) de chaque module, par navire (mode labo).
    EFFORTS: ({"pas": (_entier, _OBLIGATOIRE), "heure": (_nombre, _OBLIGATOIRE),
               "navires": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "efforts": (_table_de_listes, {})})),
                           [])}, None),
    # J12 (0.22.0) : zones d'environnement de l'instructeur (le jeu complet, qui remplace le précédent).
    ZONES: ({"id": _ID, "zones": (_tableau(_ZONE_ENVIRONNEMENT), _OBLIGATOIRE)}, _zones_coherentes),
    # J12 : champs de l'environnement (vérité) au poste instructeur, façon Windy : grille dans le plan de calcul,
    # courant et vent (cm/s et dm/s entiers, composantes Nord vrai puis Est vrai, « vers où » : case par case),
    # marée (cm au-dessus du ZH de référence), ports, navires (grandeurs locales et efforts par module).
    CHAMPS: ({"pas": (_entier, _OBLIGATOIRE), "heure": (_nombre, _OBLIGATOIRE), "utc": (_chaine, ""),
              "grille": (_GRILLE_CHAMPS, _OBLIGATOIRE),
              "courant": (_tableau(_entier_relatif), []), "vent": (_tableau(_entier_relatif), []),
              "maree": (_tableau(_entier_relatif), []),
              "coefficient": (_NOMBRE_OU_NULL, None),
              "pm": (_chaine, ""),            # instant (ISO 8601) de la pleine mer réglée, au port de référence
              "ports": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "lat": (_latitude, _OBLIGATOIRE),
                                          "lon": (_nombre, _OBLIGATOIRE), "hauteur": (_nombre, _OBLIGATOIRE),
                                          "montante": (_booleen, True)})), []),
              "navires": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "courant": (_VECTEUR_OU_NULL, None),
                                            "vent": (_VECTEUR_OU_NULL, None), "rafale": (_NOMBRE_OU_NULL, None),
                                            "maree": (_NOMBRE_OU_NULL, None),
                                            "visibilite": (_ou_null(_visibilite), None),
                                            "masse_volumique": (_NOMBRE_OU_NULL, None),
                                            "efforts": (_table_de_listes, {})})), []),
              "sources": (_tableau(_chaine), []),
              "zones": (_tableau(_ZONE_ENVIRONNEMENT), []),
              # 0.29.0 : portes d'écluse (vérité) ; segment = deux points [n, e] du plan de calcul (m).
              "portes": (_tableau(_objet({"id": (_chaine, _OBLIGATOIRE), "nom": (_chaine, _OBLIGATOIRE),
                                          "ouverte": (_booleen, _OBLIGATOIRE),
                                          "forcee": (_booleen, False),
                                          "segment": (_segment_porte, _OBLIGATOIRE)})), [])}, _champs_coherents),
    # J12 : courbes de marée des ports de la zone (hauteurs au-dessus du ZH de chaque port, cm, au pas `pas` s à partir
    # de `heure_debut`, s de l'exercice), pleines et basses mers, coefficients.
    MAREES: ({"heure_debut": (_nombre, _OBLIGATOIRE), "pas": (_nombre_positif, _OBLIGATOIRE),
              "ports": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "lat": (_latitude, _OBLIGATOIRE),
                                          "lon": (_nombre, _OBLIGATOIRE), "zh_ign69": (_NOMBRE_OU_NULL, None),
                                          "hauteurs": (_tableau(_entier_relatif), _OBLIGATOIRE),
                                          "extremes": (_tableau(_objet({"heure": (_nombre, _OBLIGATOIRE),
                                                                        "hauteur": (_nombre, _OBLIGATOIRE),
                                                                        "pleine": (_booleen, _OBLIGATOIRE)})), [])})),
                        _OBLIGATOIRE),
              "coefficients": (_tableau(_objet({"heure": (_nombre, _OBLIGATOIRE),
                                                "coefficient": (_nombre, _OBLIGATOIRE)})), []),
              "port_coefficient": (_chaine, ""), "sources": (_tableau(_chaine), [])}, None),
    AU_REVOIR: ({}, None),
    BIENVENUE: ({
        "protocole": (_protocole, _OBLIGATOIRE),
        "serveur": (_chaine, ""),
        "version": (_chaine, ""),
        "session": (_jeton, _OBLIGATOIRE),
        "port_udp": (_port, _OBLIGATOIRE),
        "dt": (_nombre_positif, _OBLIGATOIRE),
        "periode_etats": (_nombre_positif, _OBLIGATOIRE),
        "scenario": (_objet({"nom": (_chaine, _OBLIGATOIRE), "titre": (_chaine, _Comme("nom"))}), _OBLIGATOIRE),
        "navire_joue": (_chaine, _OBLIGATOIRE),
        "role": (_chaine, _OBLIGATOIRE),
        # 0.15.1 (demande d'ETDEL) : accès des cabines au serveur, publié au poste instructeur seulement.
        "reseau": (_ou_null(_objet({"adresses": (_tableau(_chaine_non_vide), []), "port_tcp": (_port, _OBLIGATOIRE),
                                    "local": (_booleen, False)})), None),
        # 0.16.0 : identifiant de la fenêtre (rappelé dans instruments.navire.commande et salle.fenetres).
        "fenetre_id": (_chaine, ""),
    }, None),
    REFUS: ({"message": (_chaine, "")}, None),
    ZONE: ({
        "nom": (_chaine, _OBLIGATOIRE),
        "titre": (_chaine, _Comme("nom")),
        "synthetique": (_booleen, _OBLIGATOIRE),
        "centre": (_objet({"lat": (_nombre, _OBLIGATOIRE), "lon": (_nombre, _OBLIGATOIRE)}), _OBLIGATOIRE),
        "emprise": (_objet({cle: (_nombre, _OBLIGATOIRE) for cle in ("n_min", "n_max", "e_min", "e_max")},
                           _rectangle), _OBLIGATOIRE),
        "profondeur": (_NOMBRE_OU_NULL, _OBLIGATOIRE),
        # J5 (0.10.0) : bathymétrie (cotes au zéro hydrographique), pour l'affichage.
        "bathymetrie": (_ou_null(_objet({
            "grille": (_objet({"n_min": (_nombre, _OBLIGATOIRE), "e_min": (_nombre, _OBLIGATOIRE),
                               "pas": (_nombre_positif, _OBLIGATOIRE), "lignes": (_entier, _OBLIGATOIRE),
                               "colonnes": (_entier, _OBLIGATOIRE), "cotes": (_tableau(_nombre), _OBLIGATOIRE)},
                              _grille_complete), _OBLIGATOIRE),
            "chenaux": (_tableau(_objet({"nom": (_chaine, ""), "cote": (_nombre, _OBLIGATOIRE),
                                         "largeur": (_nombre, _OBLIGATOIRE),
                                         "points": (_tableau(_uplet_de_nombres(2), minimum=3), _OBLIGATOIRE)})),
                        []),
            "isobathes": (_tableau(_nombre), []),
        })), None),
        "terres": (_tableau(_objet({"nom": (_chaine, ""),
                                    "points": (_tableau(_uplet_de_nombres(2), minimum=3), _OBLIGATOIRE),
                                    # J12a : genre (côte, île, jetée…) et altitude du relief (m au-dessus du ZH).
                                    "genre": (_chaine, ""), "altitude": (_nombre, ALTITUDE_TERRE_DEFAUT),
                                    # 0.19.0 : bassins enclos (anneaux) et triangles du dessus (carte complète).
                                    "trous": (_tableau(_POINTS_3), []),
                                    "triangles": (_tableau(_entier_non_negatif), [])}, _terre_coherente)),
                   _OBLIGATOIRE),
        "balises": (_tableau(_objet({"nom": (_chaine, _OBLIGATOIRE), "genre": (_chaine, _OBLIGATOIRE),
                                     **{cle: (_nombre, _OBLIGATOIRE) for cle in ("n", "e", "lat", "lon")},
                                     # 0.19.0 : forme et couleurs de la marque selon la source ("" : celles du genre).
                                     "forme": (_chaine, ""), "couleurs": (_chaine, "")})),
                    _OBLIGATOIRE),
        "attributions": (_tableau(_chaine), []),
        # J12a : décor (feux, amers, bâtiments, ouvrages, alignements) ; null : aucun.
        "decor": (_ou_null(_DECOR), None),
        # 0.19.0 (J11) : hauteur de la marée fixe (m au-dessus du zéro hydrographique) ; paquet de la zone (empreinte,
        # dossier local, fichiers publiés : carte complète des postes, cartes S-57 du poste instructeur) ou null.
        "maree": (_nombre, 0.0),
        "paquet": (_ou_null(_PAQUET_ZONE), None),
        # 0.28.0 : plan de calcul de la zone (nom et définition PROJ : Lambert Manche, § 7.3.1), le même pour toutes
        # les zones, toujours envoyé.
        "plan": (_objet({"nom": (_chaine, ""), "proj": (_chaine_non_vide, _OBLIGATOIRE)}), _OBLIGATOIRE),
    }, None),
    # 0.19.0 (J11) : demande d'un fichier publié du paquet de la zone ; morceau de ce fichier (base64).
    FICHIER: ({"id": _ID, "chemin": (_chaine_non_vide, _OBLIGATOIRE)}, None),
    FICHIER_MORCEAU: ({"id": _ID, "chemin": (_chaine_non_vide, _OBLIGATOIRE), "rang": (_entier_non_negatif, _OBLIGATOIRE),
                       "nombre": (_entier_non_negatif, _OBLIGATOIRE), "taille": (_entier_non_negatif, _OBLIGATOIRE),
                       "sha256": (_sha256, _OBLIGATOIRE), "donnees": (_chaine, _OBLIGATOIRE)}, _morceau_coherent),
    NAVIRES: ({"navires": (_tableau(_objet(_SCHEMA_DESCRIPTION_NAVIRE, _navire_coherent)), _OBLIGATOIRE)}, None),
    ACCUSE: ({"id": _ID, "ordres": (_ou_null(_table_de_nombres(non_vide=False)), None),
              "environnement": (_ou_null(_REGLAGES), None), "navire": (_CHAINE_OU_NULL, None),
              # J12 : zones d'environnement retenues (réponse à zones).
              "zones": (_ou_null(_tableau(_ZONE_ENVIRONNEMENT)), None),
              "feux": (_ou_null(_table_de_nombres(non_vide=False)), None),
              # 0.15.1 : marques retenues (réponse à marques), réglages retenus du pilote (réponse à pilote).
              "marques": (_ou_null(_marques), None), "pilote": (_ou_null(_PILOTE), None)}, None),
    ERREUR: ({"id": _ID, "message": (_chaine, _OBLIGATOIRE)}, None),
    FIN: ({"message": (_chaine, "")}, None),
    ABONNEMENT: ({"session": (_chaine, _OBLIGATOIRE)}, None),
    ETAT: ({
        "pas": (_entier, _OBLIGATOIRE),
        "heure": (_nombre, _OBLIGATOIRE),
        "pause": (_booleen, _OBLIGATOIRE),
        "acceleration": (_nombre, _OBLIGATOIRE),
        "retard": (_nombre, _OBLIGATOIRE),
        # Accélération tenue par la boucle (temps simulé / temps d'horloge hors pause, fenêtre glissante) ; null :
        # inconnue (pause, fenêtre trop courte) ou serveur antérieur.
        "acceleration_effective": (_NOMBRE_OU_NULL, None),
        # Cumul (s de simulation) du retard abandonné après un gel ou une pause ; absent s'il est nul.
        "retard_abandonne": (_nombre, 0.0),
        "navires": (_tableau(_objet(_SCHEMA_NAVIRE_ETAT)), _OBLIGATOIRE),
        "environnement": (_REGLAGES, _CALME),
        # J12a : hauteur et azimut vrais du soleil au centre de la zone (rad) ; null : non publiés.
        "soleil": (_ou_null(_objet({"hauteur": (_nombre, _OBLIGATOIRE), "azimut": (_nombre, _OBLIGATOIRE)})), None),
        # J12 : Lune (hauteur et azimut vrais, rad ; fraction éclairée ; croissante) calculée par le serveur ; null.
        "lune": (_ou_null(_LUNE), None),
        # 0.15.2 : numéro de l'exercice servi (le pas repart de 0 à chaque préparation, lancement ou arrêt) ; 0 :
        # premier exercice servi, ou serveur antérieur.
        "exercice": (_entier, 0.0),
        # 0.16.0 : temps déclenché (faux : exercice lancé en pause, avant le déclenchement) ; heure d'éclairage.
        "declenche": (_booleen, True),
        "eclairage": (_ECLAIRAGE_FLUX, _ECLAIRAGE_DEFAUT),
        # 0.18.0 : découpage d'un état trop grand pour un datagramme (partie de 0 à parties − 1).
        "partie": (_entier, 0.0), "parties": (_entier, 1.0),
        "portes_fermees": (_tableau(_chaine), []),       # 0.29.0 : comme monde.portes_fermees (fenêtre tout_en_un)
    }, _parties_coherentes),
    # 0.16.0 (J9a) : flux « monde » (fenêtres de vue : pose de tous les navires, mer, météo visible, éclairage) et
    # « instruments » (navire de la cabine : commandes, alarmes, instruments en service ; aucune mesure, qui part en
    # NMEA).
    MONDE: ({
        "pas": (_entier, _OBLIGATOIRE),
        "heure": (_nombre, _OBLIGATOIRE),
        "pause": (_booleen, _OBLIGATOIRE),
        "exercice": (_entier, 0.0),
        "declenche": (_booleen, True),
        "navires": (_tableau(_objet(_SCHEMA_NAVIRE_MONDE)), _OBLIGATOIRE),
        "environnement": (_REGLAGES, _CALME),
        "soleil": (_ou_null(_objet({"hauteur": (_nombre, _OBLIGATOIRE), "azimut": (_nombre, _OBLIGATOIRE)})), None),
        "lune": (_ou_null(_LUNE), None),
        "eclairage": (_ECLAIRAGE_FLUX, _ECLAIRAGE_DEFAUT),
        "partie": (_entier, 0.0), "parties": (_entier, 1.0),
        "portes_fermees": (_tableau(_chaine), []),       # 0.29.0 : portes visibles en cabine et fermées (id, triés)
    }, _parties_coherentes),
    INSTRUMENTS_FLUX: ({
        "pas": (_entier, _OBLIGATOIRE),
        "heure": (_nombre, _OBLIGATOIRE),
        "pause": (_booleen, _OBLIGATOIRE),
        "exercice": (_entier, 0.0),
        "declenche": (_booleen, True),
        "navire": (_objet(_SCHEMA_NAVIRE_INSTRUMENTS), _OBLIGATOIRE),
        "soleil": (_ou_null(_objet({"hauteur": (_nombre, _OBLIGATOIRE), "azimut": (_nombre, _OBLIGATOIRE)})), None),
        "lune": (_ou_null(_LUNE), None),
    }, None),
}


def _lecteur_de(type_message: str) -> Callable[[Mapping[str, Any]], dict[str, Any]]:
    schema, verifier = _SCHEMAS[type_message]

    def lire(message: Mapping[str, Any]) -> dict[str, Any]:
        lus = _champs(message, "", schema)
        if verifier is not None:
            verifier(lus, type_message)
        return lus
    return lire


_LECTEURS = {type_message: _lecteur_de(type_message) for type_message in _SCHEMAS}


# --- Lecture des messages des clients (serveur) ----------------------------------------------------------
def est_nombre(valeur: Any) -> bool:
    """Nombre JSON fini (les booléens, que Python range parmi les entiers, n'en sont pas)."""
    if not isinstance(valeur, (int, float)) or isinstance(valeur, bool):
        return False
    try:
        return math.isfinite(valeur)
    except OverflowError:  # entier au-delà des flottants
        return False


def lire_id(message: Mapping[str, Any]) -> int | None:
    """Identifiant d'un message client : entier ≥ 0 (un flottant entier, venu de Godot, est accepté), sinon None."""
    valeur = message.get("id")
    if est_nombre(valeur) and valeur >= 0 and float(valeur).is_integer():
        return int(valeur)
    return None


def _lire_client(message: Mapping[str, Any], type_message: str) -> dict[str, Any]:
    """Message client décodé, lu selon le schéma de son type (mêmes règles que lire_message)."""
    if message.get("type") != type_message:
        raise ErreurProtocole(f"message « {type_message} » attendu")
    return _LECTEURS[type_message](message)


def lire_bonjour(message: Mapping[str, Any]) -> tuple[str, str]:
    """(client, role) d'un bonjour conforme ; ErreurProtocole (motif du refus) sinon."""
    lu = lire_bonjour_complet(message)
    return lu["client"], lu["role"]


def lire_bonjour_complet(message: Mapping[str, Any]) -> dict[str, Any]:
    """Forme canonique d'un bonjour conforme (J6a : role, navire, fenetre) ; ErreurProtocole sinon."""
    if message.get("type") != BONJOUR:
        raise ErreurProtocole(f"premier message attendu : {BONJOUR}")
    return _lire_client(message, BONJOUR)


def lire_client(message: Mapping[str, Any], type_message: str) -> dict[str, Any]:
    """Message client décodé du type donné (J6a : cabine, preparation, exercice, liberer, scenario), forme canonique
    sans le champ type ; ErreurProtocole sinon."""
    return _lire_client(message, type_message)


def lire_ordres(message: Mapping[str, Any]) -> tuple[str, dict[str, float]]:
    """(navire, ordres) d'un message ordres ; noms et bornes sont vérifiés par le serveur, qui connaît les navires."""
    lu = _lire_client(message, ORDRES)
    return lu["navire"], lu["ordres"]


def lire_simulation(message: Mapping[str, Any]) -> tuple[bool | None, float | None]:
    """(pause, acceleration) d'un message simulation, None pour un champ absent ou null ; le maximum de
    l'accélération est vérifié par le serveur."""
    lu = _lire_client(message, SIMULATION)
    return lu["pause"], lu["acceleration"]


Vecteur = tuple[float, float]      # (vitesse en m/s, direction vraie en rad)


def lire_environnement(message: Mapping[str, Any]) -> tuple[Vecteur | None, Vecteur | None, float | None]:
    """(vent, courant, visibilité) d'un message environnement : vent et courant (vitesse, direction), visibilité (m,
    J12a), chacun None s'il est inchangé ; valeurs telles que reçues, à borner par `borner_environnement`."""
    lu = _lire_client(message, ENVIRONNEMENT)
    vent, courant = lu["vent"], lu["courant"]
    return (None if vent is None else (vent["vitesse"], vent["direction"]),
            None if courant is None else (courant["vitesse"], courant["direction"]), lu["visibilite"])


def lire_rafales(message: Mapping[str, Any]) -> float | None:
    """J12 : facteur de rafale d'un message environnement (None : inchangé), à borner par `borner_environnement`."""
    return _lire_client(message, ENVIRONNEMENT)["rafales"]


def lire_maree(message: Mapping[str, Any]) -> dict[str, Any] | None:
    """Réglage de la marée d'un monde d'un message environnement ({coefficient, pm}), None : inchangée ;
    l'instant est contrôlé par le serveur."""
    return _lire_client(message, ENVIRONNEMENT)["maree"]


def lire_portes_forcees(message: Mapping[str, Any]) -> list[str] | None:
    """0.29.0 : jeu complet des portes forcées d'un message environnement (`[]` : tout levé), None : inchangé ; les id
    sont contrôlés par le serveur."""
    return _lire_client(message, ENVIRONNEMENT)["portes_forcees"]


def lire_zones(message: Mapping[str, Any]) -> list[dict[str, Any]]:
    """J12 : zones d'un message zones, forme canonique (SI : m/s, rad, m)."""
    return _lire_client(message, ZONES)["zones"]


def zones_retenues(zones: list[Mapping[str, Any]]) -> tuple[ZoneEnvironnement, ...]:
    """J12 : zones lues (`lire_zones`) bornées comme les réglages d'environnement : vitesses dans [0, VENT_MAX] et
    [0, COURANT_MAX], directions dans [0, 2π[, visibilité dans [VISIBILITE_MIN, VISIBILITE_MAX], facteur de rafale
    dans [RAFALES_MIN, RAFALES_MAX] (déjà vérifié), bordure arrondie au mètre."""
    retenues = []
    for zone in zones:
        vent, courant = zone["vent"], zone["courant"]
        visibilite = zone["visibilite"]
        retenues.append(ZoneEnvironnement(
            nom=str(zone["nom"]), points=tuple((float(lat), float(lon)) for lat, lon in zone["points"]),
            vent_vitesse=None if vent is None else _borner(vent["vitesse"], VENT_MAX),
            vent_direction=None if vent is None else _direction(vent["direction"]),
            courant_vitesse=None if courant is None else _borner(courant["vitesse"], COURANT_MAX),
            courant_direction=None if courant is None else _direction(courant["direction"]),
            visibilite=None if visibilite is None else min(max(float(visibilite), VISIBILITE_MIN), VISIBILITE_MAX),
            facteur_rafale=None if zone["rafales"] is None else float(zone["rafales"]),
            bordure=float(round(zone["bordure"]))))
    return tuple(retenues)


def message_zone_environnement(zone: ZoneEnvironnement) -> dict[str, Any]:
    """J12 : forme publiée d'une zone d'environnement (accusé, salle) ; réglages absents : null."""
    return {"nom": zone.nom, "points": [[lat, lon] for lat, lon in zone.points],
            "vent": None if zone.vent_vitesse is None else {"vitesse": zone.vent_vitesse,
                                                            "direction": zone.vent_direction or 0.0},
            "courant": None if zone.courant_vitesse is None else {"vitesse": zone.courant_vitesse,
                                                                  "direction": zone.courant_direction or 0.0},
            "visibilite": zone.visibilite, "rafales": zone.facteur_rafale, "bordure": zone.bordure}


def lire_meteo(message: Mapping[str, Any]) -> tuple[float | None, float | None]:
    """0.15.1 : (nuages, pluie) d'un message environnement, None pour un champ absent ou null ; valeurs telles que
    reçues, à borner par `borner_environnement`."""
    lu = _lire_client(message, ENVIRONNEMENT)
    return lu["nuages"], lu["pluie"]


def lire_abonnement(message: Mapping[str, Any]) -> str:
    """Jeton de session d'un datagramme d'abonnement."""
    session = message.get("session")
    if message.get("type") != ABONNEMENT or not isinstance(session, str):
        raise ErreurProtocole("abonnement attendu, avec son jeton « session »")
    return session


def lire_voyage_ais(lu: Mapping[str, Any]) -> dict[str, Any]:
    """0.20.0 (J11b) : données de voyage d'un message ais lu (`lire_client`), vérifiées (ErreurProtocole) : destination
    d'au plus DESTINATION_AIS_MAX caractères de TABLE_AIS_6BITS (sans « @ », blancs de fin retirés), tirant de 0 à
    TIRANT_AIS_MAX m arrondi au décimètre (champ du message 5), eta « MMJJhhmm » (mois 0 à 12, jour 0 à 31, heure 0 à 24,
    minute 0 à 60) ou "", personnes de 0 à PERSONNES_AIS_MAX. Rend les champs donnés (les autres absents)."""
    voyage: dict[str, Any] = {}
    destination = lu.get("destination")
    if destination is not None:
        texte = str(destination).rstrip()
        if len(texte) > DESTINATION_AIS_MAX or any(c not in TABLE_AIS_6BITS or c == "@" for c in texte):
            raise ErreurProtocole(f"ais : destination « {_abreger(texte)} » : au plus {DESTINATION_AIS_MAX} caractères "
                                  "AIS (majuscules, chiffres, ponctuation)")
        voyage["destination"] = texte
    tirant = lu.get("tirant")
    if tirant is not None:
        if not 0.0 <= float(tirant) <= TIRANT_AIS_MAX:
            raise ErreurProtocole(f"ais : tirant d'eau {float(tirant):g} m hors de 0 à {TIRANT_AIS_MAX:g} m")
        voyage["tirant"] = round(float(tirant) * 10.0) / 10.0
    eta = lu.get("eta")
    if eta is not None:
        texte = str(eta)
        if texte and not (len(texte) == 8 and texte.isascii() and texte.isdigit()
                          and int(texte[0:2]) <= 12 and int(texte[2:4]) <= 31 and int(texte[4:6]) <= 24
                          and int(texte[6:8]) <= 60):
            raise ErreurProtocole(f"ais : heure d'arrivée « {_abreger(texte)} » : « MMJJhhmm » attendu (mois ≤ 12, "
                                  "jour ≤ 31, heure ≤ 24, minute ≤ 60) ou vide")
        voyage["eta"] = texte
    personnes = lu.get("personnes")
    if personnes is not None:
        if not 0 <= personnes <= PERSONNES_AIS_MAX:
            raise ErreurProtocole(f"ais : personnes à bord {personnes:g} hors de 0 à {PERSONNES_AIS_MAX}")
        voyage["personnes"] = int(personnes)
    return voyage


def roles_fenetre(fenetre: str) -> tuple[str, ...]:
    """J7 : rôles d'une fenêtre de cabine (bonjour.fenetre, cabine.fenetre) : un rôle seul (« conning »), ou plusieurs
    rôles d'onglets séparés par SEPARATEUR_FENETRES (« fe700,feux »), sans blancs ; un rôle répété ne compte qu'une
    fois. L'ordre est gardé (ordre des onglets)."""
    roles: list[str] = []
    for role in fenetre.split(SEPARATEUR_FENETRES):
        if role not in roles:
            roles.append(role)
    return tuple(roles)


def remplacer_roles_retires(fenetre: str) -> str:
    """Rôles d'une place enregistrée, les rôles retirés remplacés par leur appareil (FENETRES_RETIREES), sans doublon."""
    return SEPARATEUR_FENETRES.join(dict.fromkeys(FENETRES_RETIREES.get(role, role) for role in roles_fenetre(fenetre)))


def motif_fenetre(fenetre: str) -> str:
    """J7 : motif du refus d'un rôle de fenêtre regroupé, "" s'il est admis. Un rôle seul est toujours admis (un rôle
    inconnu est lu tel quel et n'affiche que, comme en 0.13.2) ; plusieurs rôles ne se regroupent que parmi
    FENETRES_ONGLETS (ni la tout-en-un, ni la vue 3D, affichage pur, ni l'ECDIS, ni le radar). Un rôle retiré
    (FENETRES_RETIREES) est refusé, seul ou regroupé."""
    roles = roles_fenetre(fenetre)
    for role in roles:
        if role in FENETRES_RETIREES:
            return f"rôle de fenêtre « {role} » retiré : prendre « {FENETRES_RETIREES[role]} »"
    if len(roles) <= 1:
        return ""
    autres = [role for role in roles if role not in FENETRES_ONGLETS]
    if autres:
        return (f"rôle de fenêtre « {_abreger(fenetre)} » refusé : seuls {', '.join(FENETRES_ONGLETS)} se regroupent "
                "dans une fenêtre (onglets)")
    return ""


def fenetre_admise(fenetre: str, admises: tuple[str, ...]) -> bool:
    """J7 : vrai si l'un des rôles de la fenêtre est parmi `admises` (droits par organe : FENETRES_CONDUITE,
    FENETRES_FEUX, FENETRES_SIGNAUX, FENETRES_VUE)."""
    return any(role in admises for role in roles_fenetre(fenetre))


def _citer(valeur: Any) -> str:
    """Valeur d'un client citée dans un motif d'erreur : forme JSON d'un nombre, d'une chaîne, de true, false ou null
    (bornée à _LONGUEUR_CITATION caractères), sinon seulement « objet » ou « tableau ».

    Jamais repr() d'une valeur quelconque : json lit des tableaux imbriqués sur plus de niveaux que repr n'en
    parcourt (RecursionError).
    """
    if valeur is not None and not isinstance(valeur, (str, int, float)):     # bool est un int
        return "objet" if isinstance(valeur, Mapping) else "tableau"
    texte = json.dumps(valeur, ensure_ascii=False)
    return _abreger(texte)


def _abreger(texte: str) -> str:
    return texte if len(texte) <= _LONGUEUR_CITATION else texte[:_LONGUEUR_CITATION - 1] + "…"


# --- Environnement (spécification § 8) ----------------------------------------------------------------------
def borner_environnement(precedents: ReglagesEnvironnement, vent: Vecteur | None,
                         courant: Vecteur | None, visibilite: float | None = None, nuages: float | None = None,
                         pluie: float | None = None, rafales: float | None = None) -> ReglagesEnvironnement:
    """Réglages retenus : `precedents` où le vent, le courant et la visibilité donnés (non None) remplacent les leurs,
    vitesses ramenées dans [0, VENT_MAX] et [0, COURANT_MAX], directions dans [0, 2π[, visibilité dans
    [VISIBILITE_MIN, VISIBILITE_MAX] (J12a) ; 0.15.1 : nuages et pluie ramenés dans [0, 1] et arrondis à
    DECIMALES_METEO décimales."""
    vent_vitesse, vent_direction = precedents.vent_vitesse, precedents.vent_direction
    courant_vitesse, courant_direction = precedents.courant_vitesse, precedents.courant_direction
    if vent is not None:
        vent_vitesse, vent_direction = _borner(vent[0], VENT_MAX), _direction(vent[1])
    if courant is not None:
        courant_vitesse, courant_direction = _borner(courant[0], COURANT_MAX), _direction(courant[1])
    retenue = precedents.visibilite
    if visibilite is not None:
        retenue = min(max(float(visibilite), VISIBILITE_MIN), VISIBILITE_MAX)
    meteo = {"nuages": precedents.nuages, "pluie": precedents.pluie}
    for cle, valeur in (("nuages", nuages), ("pluie", pluie)):
        if valeur is not None:
            meteo[cle] = round(min(max(float(valeur), 0.0), 1.0), DECIMALES_METEO) + 0.0
    facteur = precedents.facteur_rafale
    if rafales is not None:                    # J12
        facteur = round(min(max(float(rafales), RAFALES_MIN), RAFALES_MAX), DECIMALES_METEO) + 0.0
    return ReglagesEnvironnement(vent_vitesse, vent_direction, courant_vitesse, courant_direction, retenue,
                                 meteo["nuages"], meteo["pluie"], facteur)


def _borner(vitesse: float, maximum: float) -> float:
    return min(max(float(vitesse), 0.0), maximum) + 0.0       # + 0.0 : jamais « -0.0 »


def _direction(direction: float) -> float:
    return angle_0_2pi(float(direction)) + 0.0


def message_reglages(reglages: ReglagesEnvironnement) -> dict[str, Any]:
    """Forme publiée des réglages (accusé, état) : {"vent": {vitesse, direction}, "courant": {vitesse, direction},
    "visibilite": m} (visibilité : J12a, 0.11.0) ; 0.15.1 : "nuages" et "pluie" (0 à 1, DECIMALES_METEO décimales)
    seulement quand ils diffèrent de leur défaut (trames de la 0.15.0 inchangées sous le temps par défaut)."""
    message = {"vent": {"vitesse": float(reglages.vent_vitesse), "direction": float(reglages.vent_direction)},
               "courant": {"vitesse": float(reglages.courant_vitesse),
                           "direction": float(reglages.courant_direction)},
               "visibilite": float(reglages.visibilite)}
    message.update(champs_meteo(reglages))
    facteur = round(float(reglages.facteur_rafale), DECIMALES_METEO) + 0.0
    if facteur != RAFALES_MIN:                 # J12 : facteur de rafale, publié seulement s'il y a des rafales
        message["rafales"] = facteur
    return message


def champs_meteo(reglages: ReglagesEnvironnement) -> dict[str, float]:
    """0.15.1 : nuages et pluie arrondis à DECIMALES_METEO décimales, seulement ceux qui diffèrent de leur défaut."""
    champs = {}
    for cle, defaut in (("nuages", NUAGES_DEFAUT), ("pluie", PLUIE_DEFAUT)):
        valeur = round(min(max(float(getattr(reglages, cle)), 0.0), 1.0), DECIMALES_METEO) + 0.0
        if valeur != defaut:
            champs[cle] = valeur
    return champs


# --- Aides à la construction des messages du serveur ------------------------------------------------
def angle_0_2pi(angle: float) -> float:
    """Angle ramené dans [0, 2π[ (caps et routes publiés)."""
    resultat = math.fmod(angle, 2.0 * math.pi)
    if resultat < 0.0:
        resultat += 2.0 * math.pi
    return 0.0 if resultat >= 2.0 * math.pi else resultat


def erreur(message: str, id_message: int | None = None) -> dict[str, Any]:
    return {"type": ERREUR, "id": id_message, "message": message}


def refus(message: str) -> dict[str, Any]:
    return {"type": REFUS, "message": message}
