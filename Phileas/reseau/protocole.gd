# ETDEL © 2026 — protocole réseau v1 côté Phileas : constantes, messages du client, lecture contrôlée des messages
#
# Pendant GDScript de pytheas/commun/protocole.py. La spécification normative est
# pytheas/commun/PROTOCOLE_RESEAU.md (transport, codage, déroulement, champs, unités, règles de lecture, forme
# canonique) : ce fichier la suit à la lettre et n'y ajoute aucun message. Les constantes portent les mêmes noms et
# valeurs.
#
# Lecture, en deux niveaux :
#   1. lire_message(trame) : la trame est validée selon le § 4 de la spécification (JSON strict en UTF-8, taille,
#      type parmi ceux du protocole, champs obligatoires, types et contraintes, champs inconnus ignorés) puis rendue sous
#      sa forme canonique (champs documentés seulement, facultatifs absents à leur défaut, nombres en flottants,
#      zéro négatif ramené à +0.0, null conservé), la même que lire_message de Python : le jeu de trames d'exemple
#      pytheas/commun/exemples_protocole/ le vérifie (outils/verifier_protocole.gd).
#   2. lire_bienvenue, lire_zone… : le même contrôle (forme canonique), puis un objet typé (Bienvenue, Zone,
#      Etat…) pour le poste. Un message non conforme est écarté en entier avec son motif, jamais appliqué à moitié.
#      Règle propre au poste, que la spécification permet : un état dont un nombre est null (calcul divergent) est
#      illisible et écarté, sauf route_fond, v_avant et v_arriere (null : sans objet, ou non publiées par un serveur
#      0.3.0), qui deviennent NAN, comme profondeur ; les régimes ordonnés par hélice et l'ordre et le réel des
#      propulseurs (0.5.0), les pas, les puissances et les barres ordonnées par safran (0.6.0) sont des nombres de
#      l'état comme les autres.
# Bi-hélice (0.5.0, ajouts compatibles) : navires.helices (hélices nommées, commandes regime_<nom>),
# navires.propulseurs (propulseurs latéraux, commandes propulseur_<nom>), etat.regimes_ordonnes, etat.propulseurs ;
# tous facultatifs, à leur défaut pour un serveur 0.4.0 ou un navire à une hélice.
# Pas variable (0.6.0, ajouts compatibles) : navires.helices[i].type (« FPP », « CPP »), P_D_max et regime ;
# navires.safrans (safrans nommés : barres séparées, commandes barre_<nom>) ; pas des positions du transmetteur ;
# etat.pas_ordonnes, etat.pas, etat.puissances, etat.barres_ordonnees, etat.drapeaux ; commandes pas, pas_<nom>,
# drapeau_<nom>, barre_<nom>, propulseur. Tous facultatifs : un navire à pas fixe garde les trames de la 0.5.0.
# J4 (marche arrière, ajouts compatibles) : navires.helices[i].pas_min (pas arrière maximal), navires.air_lancement
# (pressions maximale, minimale de lancement et d'alarme) ; etat.leviers, etat.modes (« manoeuvre », « combine »),
# etat.pression_air, etat.compresseurs_air, etat.alarmes_machine ; commandes mode, mode_<nom> (machine à modes : pas et
# pas_<nom> y sont la position du levier, de −1 à +1) ; pas ordonnés négatifs (ORDRE_PAS_MIN) ; transmetteur à
# positions en arrière (régimes ou pas négatifs).
# J3 (0.9.0, ajouts compatibles) : etat.gite (rad, > 0 sur tribord) et etat.p (rad/s), publiés pour un navire en
# 4DDL ; défaut 0 (navire en 3DDL, serveur antérieur).
# J5 (0.10.0, ajouts compatibles) : zone.bathymetrie (grille de cotes au zéro hydrographique, chenaux dragués,
# isobathes ; défaut null) ; etat.sonde, etat.hsq, etat.squat (m ; défaut null, NAN pour le poste : eau profonde) ;
# alerte « echouage ».
# Le motif d'un défaut donne le chemin du champ (« navires[0].u : champ absent »).
# Le texte JSON est lu par reseau/json_strict.gd, pas par la classe JSON de Godot : syntaxe stricte de la RFC 8259
# et nombres arrondis au plus près, donc les mêmes doubles que Python, au bit près (la classe JSON de Godot admet
# plus que la RFC et lit une part des nombres à quelques unités du dernier rang du double le plus proche : mesures
# dans json_strict.gd). Tous les nombres sont des flottants : les entiers du protocole (pas, id, numéros, ports)
# sont vérifiés entiers de 0 à ENTIER_MAX, puis convertis.
# J6a (0.13.0, protocole 1, incompatible) : rôles (cabine, instructeur), navire demandé et rôle
# de la fenêtre dans bonjour ; bienvenue.role ; messages cabine, preparation, exercice, liberer, scenario (client) et
# salle (serveur) ; accuse.navire ; etat.navires[].fige (navire figé par un contact : cause et objet touché).
# J7 (0.14.0, ajouts compatibles) : rôles de fenêtre des onglets du conning (sondeur, feux, signaux, vue), regroupables
# (« sondeur,feux » : roles_fenetre, motif_fenetre, fenetre_admise) ; messages feux, signal et vue de la cabine, son
# et vue relayés par le serveur ; accuse.feux ; navires[].feux (feux décrits), navires[].sifflet, plages de manœuvre
# de la passerelle ; etat.navires[].feux (feux allumés, entier : bit i = feu i).
# 0.15.1 (ajouts compatibles) : marques de jour (message marques, etat.navires[].marques, accuse.marques) ; pilote
# automatique (message pilote de la cabine, etat_pilote du serveur, accuse.pilote ; rôle de fenêtre pilote) ; météo
# visuelle (nuages et pluie des réglages d'environnement, facultatifs : défauts 0,4 et 0) ; propulseurs d'étrave en
# service au choix (commande propulseurs_choisis, masque ; etat.navires[].choisis, défaut null) ;
# navires[].propulseurs_mode_requis (défaut "") ; sondeur à deux transducteurs (etat.navires[].sondes, défaut []) ;
# tirants d'eau mesurés (navires[].tirants, défaut []) ;
# sonde, squat et en_service ne sont plus publiés (lus encore).
# 0.15.1 (ajouts compatibles) : points de vue au bordé des plages (POSTES_VUE, POSTES_VUE_ANCIENS ;
# navires[].passerelle.plage_avant.borde et plage_arriere.borde, défaut null) ; accès des cabines au poste instructeur
# (bienvenue.reseau, défaut null).
# 0.15.2 (ajouts compatibles) : numéro de l'exercice servi (etat.exercice, entier, défaut 0 : le pas repart de 0 à
# chaque préparation, lancement ou arrêt) ; message deplacer de l'instructeur (navire déplacé en pause ou en
# préparation : n, e, cap vrai, vitesse fond de 0 à VITESSE_DEPLACEMENT_MAX, défaut 0) ; acquittement des alarmes
# tenu par le serveur : message acquitter de la cabine (navire, code « genre:nom »), message etat_acquittements du
# serveur (alarmes acquittées du navire et pas de leur dernier acquittement ; lire_etat_acquittements).
# 0.16.0 (J9a, ajouts compatibles) : identité de la fenêtre (bonjour.poste et numero, bienvenue.fenetre_id,
# salle.fenetres) ; déroulé en quatre temps (exercice « declencher », salle.declenche, etat.declenche) ; heure
# d'éclairage (message eclairage de l'instructeur, salle.eclairage, etat.eclairage) ; instruments en service
# (preparation.navires[].instruments) ; source du cap du pilote (pilote.source, etat_pilote.pilote.source) ; messages
# commande, afficheur et ais de la cabine ; flux UDP monde (vues : lire_monde) et instruments (navire de la cabine,
# sans mesure : lire_instruments ; les mesures arrivent en NMEA, reseau/nmea.gd, assemblées par le client).
# 0.17.0 (J9b, ajouts compatibles) : écrans de cabine (ecran, affectation) et configurateur (configurateur, cabines).
# 0.18.0 (J10, ajouts compatibles) : PNJ et routes : messages pnj (ajouter, retirer) et route de l'instructeur ;
# preparation.navires[].livree et .route ; salle.routes ; salle.bibliotheque.navires[].livrees ; navires[].livree et
# apparence.livrees ; etat.navires[].route ({point, phase}) ; découpage des datagrammes etat et monde (partie,
# parties), réassemblés par le client (reseau/client_pytheas.gd).
# 0.22.0 (J12, ajouts compatibles) : facteur de rafale (environnement.rafales, réglages publiés) ; message zones de
# l'instructeur (zones d'environnement dessinées : le jeu complet), accuse.zones, preparation.zones ; messages champs
# (champs de l'environnement, vérité : lire_champs) et marees (courbes de marée des ports : lire_marees) du serveur,
# demandés par bonjour.champs ; Lune publiée (etat, monde, instruments : lune) ; marée et visibilité locales des
# navires du flux monde (navires[].maree, navires[].visibilite).
# 0.26.0 (ajouts compatibles) : statut de navigation du trafic (STATUTS_TRAFIC) : preparation.navires[].statut,
# pnj.navire.statut, statut d'un point de route (absent quand il est null), etat.navires[].statut (vérité) ; action
# livree du message pnj (champ livree : livrée changée en place).
# J20 (0.39.0, ajout compatible) : antennes radar de chaque navire (navires[].radars, défaut []), point de référence
# commun de l'ARPA (MSC.192(79) § 5.9) ; message radar (réglages du radar de la fenêtre, port_video : port UDP de sa
# vidéo, de 1 à 65535, null : PORT_VIDEO_DEFAUT), lu sous sa forme canonique comme par Python.
# Un type de message inconnu reçu par le client est ignoré (ajout compatible d'un serveur plus récent).
# Unités : SI, radians, tr/s ; positions (n, e) du plan de calcul en m, WGS84 en degrés.
class_name Protocole
extends RefCounted

# --- Constantes (mêmes noms et valeurs que pytheas/commun/protocole.py) ----------------------
const PROTOCOLE := 1
const PORT_TCP_DEFAUT := 47300
const PORT_UDP_DEFAUT := 47301
const TAILLE_MAX_LIGNE := 524288        # octets, ligne TCP avec son "\n" (65536 jusqu'à la 0.27.0)
const TAILLE_MAX_DATAGRAMME := 8192     # octets
const PERIODE_ETATS := 0.1              # s d'horloge entre deux états publiés (10 Hz)
const PERIODE_ABONNEMENT := 1.0         # s, renouvellement de l'abonnement UDP par le client
const DUREE_ABONNEMENT := 5.0           # s sans renouvellement avant expiration
const VITESSE_ROUTE_MIN := 0.01         # m/s : en dessous, la route fond vaut null
const VENT_MAX := 50.0                  # m/s, vitesse maximale du vent réglé (message environnement)
const COURANT_MAX := 5.0                # m/s, vitesse maximale du courant réglé (message environnement)
## J12a (0.11.0) : visibilité météorologique (m) ; défaut d'un état ou d'un accusé qui ne la donne pas : 10 milles.
const VISIBILITE_DEFAUT := 18520.0
const VISIBILITE_MIN := 50.0
const VISIBILITE_MAX := 92600.0
## 0.15.1 : météo visuelle (couverture du ciel et pluie, 0 à 1 ; défauts d'un état ou d'un accusé qui ne les donne
## pas), arrondie au millième par le serveur.
const NUAGES_DEFAUT := 0.4
const PLUIE_DEFAUT := 0.0
const DECIMALES_METEO := 3
## 0.22.0 (J12) : facteur de rafale (rafale de 3 s sur vent moyen de 10 min) : bornes, 1 : aucune rafale.
const RAFALES_MIN := 1.0
const RAFALES_MAX := 2.0
## 0.22.0 : zones d'environnement de l'instructeur : zones au plus, sommets au plus d'une zone, bordure de raccord la
## plus large (m), bordure par défaut (m, ESTIME du serveur).
const ZONES_MAX := 16
const ZONE_POINTS_MAX := 64
const BORDURE_ZONE_MAX := 20000.0
const BORDURE_ZONE_DEFAUT := 500.0
## 0.22.0 : message champs : cases au plus de la grille, pas le plus fin (m), période d'envoi (s d'horloge).
const CHAMPS_CASES_MAX := 1600
const CHAMPS_PAS_MIN := 500.0
const PERIODE_CHAMPS := 2.0
## 0.22.0 : message marees : pas des hauteurs (s), étendue avant et après l'heure de l'exercice (s), période d'envoi (s
## de temps de l'exercice).
const PAS_MAREES := 600.0
const MAREES_AVANT := 21600.0
const MAREES_APRES := 64800.0
const PERIODE_MAREES := 600.0
## J12a : couleurs des feux, altitude d'une terre sans altitude (m au-dessus du zéro hydrographique), décimales du
## soleil dans l'état.
const COULEURS_FEUX: Array[String] = ["blanc", "rouge", "vert", "jaune", "violet"]
const ALTITUDE_TERRE_DEFAUT := 10.0
const DECIMALES_SOLEIL := 4
const ENTIER_MAX := 9007199254740991    # 2⁵³ − 1 : plus grand entier du protocole (entier : un littéral
                                        # flottant de GDScript n'est pas lu au plus près)
const IMBRICATION_MAX := 32             # niveaux d'objets et de tableaux d'une trame, l'objet du message compris

## Accélération maximale acceptée par le serveur (ACCELERATION_MAX de pytheas/serveur/boucle.py).
const ACCELERATION_MAX := 20.0
## Ordre d'un propulseur latéral (0.5.0) : fraction de son régime maximal, bornée à ±ORDRE_PROPULSEUR_MAX.
const ORDRE_PROPULSEUR_MAX := 1.0
## Ordre « pas » d'une hélice à pas variable, borné à [ORDRE_PAS_MIN, ORDRE_PAS_MAX]. 0.6.0 : pas ordonné, fraction
## du pas maximal en avant P_D_max, de 0 à 1. J4, machine à modes (mode_<nom> parmi les commandes) : position du
## levier de la ligne, de −1 (arrière toute) à +1 (avant toute) ; machine sans mode à pas inversé : pas ordonné, de
## navires.helices[].pas_min à 1.
const ORDRE_PAS_MIN := -1.0
const ORDRE_PAS_MAX := 1.0

## Commandes des navires (message ordres) : regime ordonne toutes les lignes d'arbres ; regime_<nom> une ligne d'un
## navire à hélices nommées, propulseur_<nom> un propulseur latéral (0.5.0). Pas variable (0.6.0) : pas (fraction de
## P_D_max) de toutes les lignes, pas_<nom> d'une ligne, drapeau_<nom> (0 ou 1 : ligne débrayée, hélice en drapeau) ;
## barre_<nom> d'un safran nommé (barres séparées) ; propulseur, tous les propulseurs latéraux. Un ordre sans suffixe
## est développé par le serveur pour toutes les pièces nommées.
const COMMANDE_BARRE := "barre"
const COMMANDE_REGIME := "regime"
const COMMANDE_PAS := "pas"
const COMMANDE_PROPULSEUR := "propulseur"
## J6a : commande commune des propulseurs d'étrave : nombre de propulseurs en service (entier, navire à deux
## propulseurs ou plus) ; l'ordre commun « propulseur » va aux k premiers, les autres restent à 0.
const COMMANDE_EN_SERVICE := "propulseurs_en_service"
## 0.15.1 (demande d'ETDEL : choisir lesquels) : propulseurs d'étrave en service au choix, masque de bits (bit i :
## propulseur i de DescriptionNavire.propulseurs ; de 0 à 2^n − 1) ; remplace COMMANDE_EN_SERVICE (refusée par le
## serveur depuis la 0.15.1). L'ordre reste commun aux propulseurs en service.
const COMMANDE_CHOIX_PROPULSEURS := "propulseurs_choisis"
const PREFIXE_REGIME := "regime_"
const PREFIXE_PROPULSEUR := "propulseur_"
const PREFIXE_PAS := "pas_"
const PREFIXE_DRAPEAU := "drapeau_"
const PREFIXE_BARRE := "barre_"
## J4 : mode des lignes à pas variable.
const COMMANDE_MODE := "mode"
const PREFIXE_MODE := "mode_"

## Modes d'une ligne à pas variable (J4) : code de l'ordre mode_<nom> (indice dans MODES_PAS_VARIABLE) et nom publié
## dans etat.modes. Combiné : le combinateur tire régime et pas du levier ; manœuvre : régime constant, le levier donne
## le pas.
const MODE_COMBINE := 0.0
const MODE_MANOEUVRE := 1.0
const MODES_PAS_VARIABLE: Array[String] = ["combine", "manoeuvre"]

## Types d'hélice (message navires, helices[i].type, 0.6.0) : pas fixe (défaut), pas variable.
const HELICE_PAS_FIXE := "FPP"
const HELICE_PAS_VARIABLE := "CPP"

const BONJOUR := "bonjour"
const BIENVENUE := "bienvenue"
const REFUS := "refus"
const ZONE := "zone"
const NAVIRES := "navires"
const ORDRES := "ordres"
const SIMULATION := "simulation"
const ENVIRONNEMENT := "environnement"
const ACCUSE := "accuse"
const ERREUR := "erreur"
const AU_REVOIR := "au_revoir"
const FIN := "fin"
const ABONNEMENT := "abonnement"
const ETAT := "etat"
## J6a (protocole 1).
const CABINE := "cabine"
const PREPARATION := "preparation"
const EXERCICE := "exercice"
const LIBERER := "liberer"
const SCENARIO := "scenario"
const SALLE := "salle"
## 0.13.2 : le poste instructeur demande l'arrêt du serveur (bouton « Arrêter le serveur »).
const ARRET_SERVEUR := "arret_serveur"
# J7 : feux de navigation, signaux sonores, point de vue de la vue extérieure (vue : client et serveur).
const FEUX := "feux"
const SIGNAL := "signal"
const SON := "son"
const VUE := "vue"

## Types de messages selon leur transport (spécification § 5 à 7).
# 0.15.1 : marques de jour, réglages du pilote automatique (cabine), état du pilote (serveur).
const MARQUES := "marques"
const PILOTE := "pilote"
const ETAT_PILOTE := "etat_pilote"
## 0.15.2 : l'instructeur déplace un navire (exercice en pause ou en préparation).
const DEPLACER := "deplacer"
## 0.15.2 : m/s, vitesse fond au plus d'un navire déplacé (30 nœuds, comme les vitesses de départ de la préparation).
const VITESSE_DEPLACEMENT_MAX := 15.433333333333334
## 0.15.2 : acquittement d'une alarme du navire (cabine) ; état des acquittements du navire (serveur, à ses fenêtres).
const ACQUITTER := "acquitter"
const ETAT_ACQUITTEMENTS := "etat_acquittements"
## 0.16.0 (J9a) : prise de commande, interrupteur d'un afficheur, transpondeur AIS (cabine) ; heure d'éclairage
## (instructeur) ; flux UDP « monde » (vues) et « instruments » (fenêtres d'instruments et de commande).
const COMMANDE := "commande"
## Commande par groupe d'organes (ETDEL, 07/11/2026) : état du poste aux commandes d'un navire (serveur) ; groupes
## d'organes ; message commande : tous les safrans.
const ETAT_COMMANDE := "etat_commande"
const GROUPE_MACHINES := "machines"
const GROUPE_BARRE := "barre"
const GROUPE_PROPULSEURS := "propulseurs"
const PREFIXE_GROUPE_SAFRAN := "safran_"
const GROUPE_SAFRANS := "safrans"
const AFFICHEUR := "afficheur"
const AIS := "ais"
const ECLAIRAGE := "eclairage"
const MONDE := "monde"
const INSTRUMENTS_FLUX := "instruments"
## 0.16.0 : en-tête d'un datagramme NMEA au format IEC 61162-450 (« UdPbC » suivi d'un octet nul).
const ENTETE_NMEA_450 := "UdPbC"
## 0.17.0 (J9b) : écrans de cabine (annonce, affectation par le serveur) et configurateur du poste instructeur (actions,
## état des écrans et des cabines).
const ECRAN := "ecran"
const AFFECTATION := "affectation"
const CONFIGURATEUR := "configurateur"
const CABINES := "cabines"
const MODE_CONFIGURATION := "configuration"
const MODE_SIMULATION := "simulation"
const MODES_ECRAN: Array[String] = [MODE_CONFIGURATION, MODE_SIMULATION]
const ACTIONS_CONFIGURATEUR: Array[String] = ["disposer", "basculer", "identifier", "enregistrer", "charger",
		"supprimer", "renommer", "exporter", "importer", "renommer_cabine", "supprimer_cabine", "supprimer_ecran"]
## 0.31.0 : écrans de Windows du même PC couverts en plus par la fenêtre d'une place ; longueur d'une copie d'afficheur.
const ECRANS_JOINTS_MAX := 8
const LONGUEUR_COPIE := 80
const APPLICATIONS_ECRAN: Array[String] = ["vue", "instruments", ""]
const PLACES_MAX := 16
const BAS_ECRAN_DEFAUT := 0.75
## Écran de vue : plus petite hauteur d'image utile (ESTIME ; part de la hauteur de l'écran), places de l'image (la première par
## défaut).
const IMAGE_HAUTEUR_MIN := 0.3
const IMAGE_POSITIONS: Array[String] = ["centre", "haut", "bas"]
## 0.18.0 (décision 3 d'ETDEL) : pose d'un écran de cabine : debout (défaut, seule pose des configurations antérieures)
## ou à plat sur le pupitre (tablette, écran tactile couché ; jamais un écran de vue : refus du serveur).
const POSE_DEBOUT := "debout"
const POSE_PLAT := "plat"
const POSES_ECRAN: Array[String] = [POSE_DEBOUT, POSE_PLAT]
## 0.18.0 (J10) : PNJ (navires sans cabine) ajoutés ou retirés par l'instructeur (message pnj) et leur route (message
## route) ; route d'un PNJ : 1 à ROUTE_POINTS_MAX points tournants, fin parmi FINS_ROUTE, attente au point de 0 à
## ROUTE_ATTENTE_MAX s ; phase publiée (etat.navires[].route.phase) parmi PHASES_ROUTE ; livrée tirée par le serveur.
const PNJ := "pnj"
const ROUTE := "route"
const ROUTE_POINTS_MAX := 50
const FINS_ROUTE: Array[String] = ["continuer", "stopper", "boucler", "disparaitre", "mouiller"]
const FIN_ROUTE_DEFAUT := "continuer"
const ROUTE_ATTENTE_MAX := 86400.0
const PHASES_ROUTE: Array[String] = ["depart", "route", "attente", "fin", "arret"]   # arret : 27/11/2026
const ACTION_AJOUTER := "ajouter"
const ACTION_RETIRER := "retirer"
## 0.19.0 (J11) : fichiers publiés du paquet de la zone, demandés au serveur (fichier) et reçus en morceaux base64
## (fichier_morceau) ; rôles des fichiers publiés.
const FICHIER := "fichier"
const FICHIER_MORCEAU := "fichier_morceau"
const ROLE_FICHIER_AFFICHAGE := "affichage"
const ROLE_FICHIER_CARTE_S57 := "carte_s57"
## 0.21.0 (J11c) : index du décor 3D en tuiles et de la carte des cabines en tuiles ; les fichiers qu'ils listent
## (fichiers secondaires, sous PREFIXES_SECONDAIRES) se demandent aussi par le message fichier.
const ROLE_FICHIER_DECOR3D := "decor3d"
const ROLE_FICHIER_CARTE_TUILES := "carte_tuiles"
## 0.25.0 : index des constructions posées sur le terrain, dont les modèles sont des fichiers secondaires.
const ROLE_FICHIER_OBJETS3D := "objets3d"
## 0.28.0 : zone livrée par le projet Monde : monde.json (projection, emprise, niveaux), balisage.json et index des
## tuiles (tuiles/index.json), dont les fichiers sont secondaires.
const ROLE_FICHIER_MONDE := "monde"
const ROLE_FICHIER_BALISAGE := "balisage"
const ROLE_FICHIER_TUILES := "tuiles"
## 0.29.0 : catalogue de la banque 3D livrée avec le monde (banque/catalogue.json), dont les modèles sont secondaires.
const ROLE_FICHIER_BANQUE := "banque"
## 0.29.0 : mer d'un monde en pyramide (carte/mer/index.json : masque terre-mer et cote des fonds au pas de 25 m, pour
## l'abri et la teinte de la vue 3D), dont les pièces (carte/mer/<colonne>_<ligne>.bin) sont secondaires.
const ROLE_FICHIER_MER := "mer"
## 0.29.0 : plans d'eau et portes d'écluse du monde (plans_eau.json) : géométrie des portes visibles en cabine pour la vue 3D.
const ROLE_FICHIER_PLANS_EAU := "plans_eau"
## 0.29.0 : modèles des remarquables (remarquables/<modèle>.glb), que posent les placements de l'index des tuiles.
const PREFIXES_SECONDAIRES: Array[String] = ["decor3d/", "carte/tuiles/", "objets3d/", "tuiles/", "banque/", "remarquables/",
		"carte/mer/"]
## 0.26.0 : livrée d'un navire changée en place (message pnj, action livree) ; statuts de navigation d'un navire de
## trafic (au départ et au passage d'un point de route ; "" : par défaut, en pêche pour un navire de pêche, en route
## sinon).
const ACTION_LIVREE := "livree"
const ACTIONS_PNJ: Array[String] = [ACTION_AJOUTER, ACTION_RETIRER, ACTION_LIVREE]
const LIVREE_HASARD := "hasard"
## 0.31.0 : « a_quai » (le dernier) à la création seulement, refusé à un point de route (STATUTS_POINT_ROUTE).
const STATUTS_TRAFIC: Array[String] = ["route", "mouillage", "non_maitre", "manoeuvre_restreinte", "tirant_eau", "peche",
		"echoue", "a_quai"]
const STATUTS_POINT_ROUTE: Array[String] = ["route", "mouillage", "non_maitre", "manoeuvre_restreinte", "tirant_eau",
		"peche", "echoue"]
## 0.22.0 (J12) : zones d'environnement de l'instructeur (client) ; champs de l'environnement et courbes de marée
## (serveur, au poste qui les demande par bonjour.champs).
const ZONES := "zones"
const CHAMPS := "champs"
const MAREES := "marees"
## 0.31.0 : efforts par module (vérité, mode labo), toutes les PERIODE_EFFORTS s d'horloge (courbes en direct).
const EFFORTS := "efforts"
const PERIODE_EFFORTS := 0.5
## J20 (0.39.0) : réglages de l'émetteur-récepteur du radar (émission, échelle, impulsion), envoyés par la fenêtre radar ;
## vidéo brute en UDP vers l'adresse de la session et port_video, PORT_VIDEO_DEFAUT s'il est null (PROTOCOLE_RESEAU.md
## § 7, « vidéo radar »).
const REGLAGES_RADAR := "radar"
const PORT_VIDEO_DEFAUT := 47302
const TYPES_CLIENT_TCP: Array[String] = [BONJOUR, ORDRES, SIMULATION, ENVIRONNEMENT, AU_REVOIR, CABINE, PREPARATION,
		EXERCICE, LIBERER, SCENARIO, ARRET_SERVEUR, FEUX, SIGNAL, VUE, MARQUES, PILOTE, DEPLACER, ACQUITTER,
		COMMANDE, AFFICHEUR, AIS, ECLAIRAGE, ECRAN, CONFIGURATEUR, PNJ, ROUTE, FICHIER, ZONES, REGLAGES_RADAR]
const TYPES_SERVEUR_TCP: Array[String] = [BIENVENUE, REFUS, ZONE, NAVIRES, SALLE, ACCUSE, ERREUR, FIN, SON, VUE,
		ETAT_PILOTE, ETAT_ACQUITTEMENTS, ETAT_COMMANDE, AFFECTATION, CABINES, FICHIER_MORCEAU, CHAMPS, MAREES, EFFORTS]
const TYPES_UDP: Array[String] = [ABONNEMENT, ETAT, MONDE, INSTRUMENTS_FLUX]

## Balisage AISM, région A (§ 7) ; bateau_feu : bateau-feu ou feu flottant (S-57 LITVES, LITFLT ; 0.29.0).
const GENRES_BALISES: Array[String] = [
	"laterale_babord", "laterale_tribord",
	"cardinale_nord", "cardinale_est", "cardinale_sud", "cardinale_ouest",
	"danger_isole", "eaux_saines", "speciale", "bateau_feu",
]

const A_TERRE := "a_terre"       # un point de la carène est dans un polygone de terre
const HORS_ZONE := "hors_zone"   # le milieu du navire est hors de l'emprise de la zone
const ECHOUAGE := "echouage"     # (0.10.0) hauteur sous quille négative, squat compris
const ALERTES: Array[String] = [A_TERRE, HORS_ZONE, ECHOUAGE]
const DECIMALES_FOND := 2        # (0.10.0) décimales de sonde, hsq et squat dans l'état
## Alarmes de la machine (J4, etat.alarmes_machine).
const AIR_BAS := "air_bas"                       # pression d'air de lancement sous le seuil d'alarme
const LANCEMENT_REFUSE := "lancement_refuse"     # lancement refusé (pression sous le minimum) ou échoué
const ALARMES_MACHINE: Array[String] = [AIR_BAS, LANCEMENT_REFUSE]

## Identité de ce client dans le message bonjour.
const CLIENT := "phileas"
## J6a : rôles d'une session (bonjour.role) ; le poste instructeur n'a pas de clé (§ 4.4 : serveur jamais exposé).
const ROLE_CABINE := "cabine"
const ROLE_INSTRUCTEUR := "instructeur"
const ROLES: Array[String] = [ROLE_CABINE, ROLE_INSTRUCTEUR]
## J6a : rôles d'une fenêtre de cabine (bonjour.fenetre) ; radar (J20, 0.39.0) : client radar Phileas Radar.
const FENETRE_TOUT_EN_UN := "tout_en_un"
const FENETRE_ECDIS := "ecdis"
const FENETRE_CONNING := "conning"
const FENETRE_VUE3D := "vue3d"
const FENETRE_RADAR := "radar"
const FENETRE_FEUX := "feux"
const FENETRE_SIGNAUX := "signaux"
const FENETRE_VUE := "vue"
## 0.16.0 (J9a) : Phileas Vue sur un seul écran : vue 3D en haut, bande d'instruments à onglets en bas ; elle conduit.
const FENETRE_VUE_CONNING := "vue_conning"
## 0.17.0 (J9b, demande d'ETDEL) : chaque onglet est un rôle regroupable librement : conduite (instruments de conduite
## et commandes : elle conduit), mouillage et amarrage (à venir) ; conning reste le conning complet (tous les onglets) ;
## écran en mode configuration (grand numéro, rien du monde).
const FENETRE_CONDUITE := "conduite"
const FENETRE_MOUILLAGE := "mouillage"
const FENETRE_AMARRAGE := "amarrage"
const FENETRE_ECRAN := "ecran"
## 0.20.0 (J11b) : appareils à l'image des appareils réels (aspect et menus simplifiés d'après les notices publiques,
## sans logo), chacun rôle de fenêtre (onglet) regroupable, à côté des instruments OpenBridge : AIS FA-170, sondeur
## FE-700, afficheur à distance RD-50, loch Doppler DS-80, GPS GP-170, pilote NAVIPILOT 4000, automate de signaux
## sonores Zöllner, tableau des feux (façon NL95) ; « mosaique » : onglets de la fenêtre côte à côte (pupitre).
const APPAREIL_FA170 := "fa170"
const APPAREIL_FE700 := "fe700"
const APPAREIL_RD50 := "rd50"
const APPAREIL_DS80 := "ds80"
const APPAREIL_GP170 := "gp170"
const APPAREIL_NAVIPILOT := "navipilot"
const APPAREIL_ZOELLNER := "zoellner"
const APPAREIL_NL95 := "nl95"
## 0.21.0 : répétiteur d'anémomètre à l'image du Furuno RD-33.
const APPAREIL_RD33 := "rd33"
## ETDEL, 14/11/2026 : indicateurs d'angle de barre (un par safran) et de giration côte à côte, comme au plafond au
## centre d'une passerelle.
const APPAREIL_INDICATEURS := "indicateurs"
const APPAREILS: Array[String] = [APPAREIL_FA170, APPAREIL_FE700, APPAREIL_RD50, APPAREIL_DS80, APPAREIL_GP170,
		APPAREIL_NAVIPILOT, APPAREIL_ZOELLNER, APPAREIL_NL95,
		APPAREIL_RD33, APPAREIL_INDICATEURS]
const FENETRE_MOSAIQUE := "mosaique"
## 0.16.0 (J9a) : instruments d'un navire ; « gps » et « gyro » sont des sortes d'affichage (codes d'afficheur ;
## « gyro » est aussi un rôle de fenêtre) ; 0.31.0 (ETDEL, 14/11/2026, § 6.5) : deux récepteurs GPS et deux gyrocompas,
## chacun en service ou non (INSTRUMENTS).
const INSTRUMENT_GPS := "gps"
const INSTRUMENT_GYRO := "gyro"
const INSTRUMENT_GPS1 := "gps1"
const INSTRUMENT_GPS2 := "gps2"
const INSTRUMENT_GYRO1 := "gyro1"
const INSTRUMENT_GYRO2 := "gyro2"
const INSTRUMENT_MAGNETIQUE := "magnetique"
const INSTRUMENT_LOCH := "loch"
const INSTRUMENT_SONDEUR := "sondeur"
const INSTRUMENT_ANEMOMETRE := "anemometre"
const INSTRUMENT_CLINOMETRE := "clinometre"
const INSTRUMENT_AIS := "ais"
const INSTRUMENTS: Array[String] = [INSTRUMENT_GPS1, INSTRUMENT_GPS2, INSTRUMENT_GYRO1, INSTRUMENT_GYRO2,
		INSTRUMENT_MAGNETIQUE, INSTRUMENT_LOCH, INSTRUMENT_SONDEUR, INSTRUMENT_ANEMOMETRE, INSTRUMENT_CLINOMETRE,
		INSTRUMENT_AIS]
## 0.31.0 : codes d'afficheur (message afficheur, « instrument/copie » de afficheurs_allumes) : sortes d'affichage.
const AFFICHEURS: Array[String] = [INSTRUMENT_GPS, INSTRUMENT_GYRO, INSTRUMENT_MAGNETIQUE, INSTRUMENT_LOCH,
		INSTRUMENT_SONDEUR, INSTRUMENT_ANEMOMETRE, INSTRUMENT_CLINOMETRE, INSTRUMENT_AIS]
## 0.31.0 : capteur attribué à une place (places[].gps, places[].gyro ; affectation) : 1 ou 2.
const NUMEROS_CAPTEUR: Array[int] = [1, 2]
## Rôles de fenêtre des instruments OpenBridge (même nom que l'instrument) ; gyro : gyrocompas et compas magnétique sur
## une même fenêtre ; GPS, loch, AIS et anémomètre se lisent sur leur appareil Furuno (docs/20_instruments.md § 6.8).
const FENETRES_INSTRUMENTS: Array[String] = [INSTRUMENT_GYRO, INSTRUMENT_CLINOMETRE]
## 0.16.0 : source du cap du pilote automatique (choix d'ETDEL ; 0.31.0 : GYRO 1, GYRO 2 ou compas magnétique).
const SOURCES_CAP: Array[String] = [INSTRUMENT_GYRO1, INSTRUMENT_GYRO2, INSTRUMENT_MAGNETIQUE]
const FENETRES: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_ECDIS, FENETRE_CONNING, FENETRE_VUE3D, FENETRE_RADAR,
		FENETRE_FEUX, FENETRE_SIGNAUX, FENETRE_VUE, FENETRE_VUE_CONNING,
		INSTRUMENT_GYRO, INSTRUMENT_CLINOMETRE, FENETRE_CONDUITE, FENETRE_MOUILLAGE,
		FENETRE_AMARRAGE, FENETRE_ECRAN,
		APPAREIL_FA170, APPAREIL_FE700, APPAREIL_RD50, APPAREIL_DS80, APPAREIL_GP170, APPAREIL_NAVIPILOT,
		APPAREIL_ZOELLNER, APPAREIL_NL95, APPAREIL_RD33, APPAREIL_INDICATEURS, FENETRE_MOSAIQUE]
## J7 : rôles qu'une fenêtre peut regrouper en onglets, séparés par SEPARATEUR_FENETRES (« fe700,feux ») ; 0.16.0 :
## avec les instruments.
const FENETRES_ONGLETS: Array[String] = [FENETRE_CONNING, FENETRE_FEUX, FENETRE_SIGNAUX, FENETRE_VUE,
		INSTRUMENT_GYRO, INSTRUMENT_CLINOMETRE, FENETRE_CONDUITE,
		FENETRE_MOUILLAGE, FENETRE_AMARRAGE, APPAREIL_FA170, APPAREIL_FE700, APPAREIL_RD50, APPAREIL_DS80, APPAREIL_GP170,
		APPAREIL_NAVIPILOT, APPAREIL_ZOELLNER, APPAREIL_NL95, APPAREIL_RD33, APPAREIL_INDICATEURS, FENETRE_MOSAIQUE]
const SEPARATEUR_FENETRES := ","
## J7 : fenêtres admises pour les messages feux, signal et vue.
const FENETRES_FEUX: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_FEUX, FENETRE_VUE_CONNING,
		APPAREIL_NL95]
const FENETRES_SIGNAUX: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_SIGNAUX, FENETRE_VUE_CONNING,
		APPAREIL_ZOELLNER]
## 0.15.1 : la fenêtre vue 3D publie son point de vue changé à son clavier ou à sa souris (relayé aux fenêtres du
## navire qui ne sont pas des vues 3D).
const FENETRES_VUE: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE, FENETRE_VUE3D,
		FENETRE_VUE_CONNING]
## 0.15.1 : fenêtres admises pour les marques de jour (celles des feux) et le pilote automatique.
const FENETRES_MARQUES: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_FEUX, FENETRE_VUE_CONNING,
		APPAREIL_NL95]
const FENETRES_PILOTE: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING,
		APPAREIL_NAVIPILOT]
## 0.16.0 : fenêtres qui peuvent prendre la commande du navire (message commande) ; fenêtres qui reçoivent la vérité
## (etat) et le monde (monde) ; les autres fenêtres de cabine reçoivent instruments et NMEA.
const FENETRES_COMMANDE: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, FENETRE_CONDUITE,
		APPAREIL_NAVIPILOT]
const FENETRES_VERITE: Array[String] = [FENETRE_TOUT_EN_UN]
const FENETRES_MONDE: Array[String] = [FENETRE_VUE3D, FENETRE_VUE_CONNING]
## 0.16.0 : statut de navigation AIS maximal ; fondu de l'heure d'éclairage (s, défaut et borne).
const STATUT_AIS_MAX := 15
## 0.20.0 (J11b) : données de voyage du transpondeur (destination en caractères AIS à 6 bits, tirant d'eau en m,
## heure d'arrivée « MMJJhhmm » en UTC, personnes à bord) : bornes.
const DESTINATION_AIS_MAX := 20
const TIRANT_AIS_MAX := 25.5
const PERSONNES_AIS_MAX := 8191
const TRANSITION_ECLAIRAGE_DEFAUT := 5.0
const TRANSITION_ECLAIRAGE_MAX := 60.0
## 0.15.2 : genres des codes d'alarme (« genre:nom ») et fenêtres admises à les acquitter (celles qui les affichent) ;
## codes des alarmes du sondeur et du pilote ; caractères au plus d'un nom ; alarmes acquittées au plus par navire.
const FENETRES_ALARMES := {
	"alerte": [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, FENETRE_CONDUITE],
	"machine": [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, FENETRE_CONDUITE],
	"fige": [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, FENETRE_CONDUITE],
	"sondeur": [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, APPAREIL_FE700],
	"pilote": [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING, APPAREIL_NAVIPILOT],
	"ais": [APPAREIL_FA170],
	# J18 : alertes calculées par l'ECDIS sur ses mesures, l'AIS reçu et sa route (§ 6.7, § 6.10).
	"ecdis": [FENETRE_ECDIS],
}
const ALARME_SONDEUR := "sondeur:seuil"
const ALARME_PILOTE := "pilote:ecart_cap"
## Source du cap du pilote absente (instrument hors service ; un afficheur éteint n'y fait rien) :
## etat_pilote.pilote.source_absente.
const ALARME_PILOTE_SOURCE := "pilote:source"
## 0.20.0 (J11b) : fond perdu (sondeur FE-700) et statut incohérent (moniteur AIS FA-170).
const ALARME_FOND_PERDU := "sondeur:fond_perdu"
const ALARME_AIS_STATUT := "ais:statut"
const ALARME_NOM_MAX := 48
const ACQUITTEMENTS_MAX := 64                  # J18 : alertes de l'ECDIS en plus (serveur : même borne)
## 0.15.1 : marques de jour (RIPAM, annexe I § 6) : de 0 à MARQUES_MAX lettres, de haut en bas : B boule, L losange
## (bicône), C cylindre, H cône pointe en haut, V cône pointe en bas.
const LETTRES_MARQUES := "BLCHV"
const MARQUES_MAX := 4
## 0.15.1 : modes du pilote automatique (décision d'ETDEL : pilote basique, manuel et tenue de cap seulement).
const MODE_PILOTE_MANUEL := "manuel"
const MODE_PILOTE_CAP := "cap"
const MODES_PILOTE: Array[String] = [MODE_PILOTE_MANUEL, MODE_PILOTE_CAP]
## Réglages d'un message pilote (null ou absent : inchangé), dans l'ordre de la spécification.
const CHAMPS_PILOTE: Array[String] = ["mode", "cap", "gain", "contre_barre", "limite", "taux_max", "ecart_alarme",
		"source", "methode", "rayon"]
## 0.20.0 (J11b, NAVIPILOT 4000) : méthode de virage du mode cap (taux limite ou rayon) ; rayon en m (défaut, bornes).
const METHODE_TAUX := "taux"
const METHODE_RAYON := "rayon"
const METHODES_VIRAGE: Array[String] = [METHODE_TAUX, METHODE_RAYON]
const RAYON_PILOTE_DEFAUT := 926.0
const RAYON_PILOTE_MIN := 92.6
const RAYON_PILOTE_MAX := 18520.0
## J7 : signal sonore : motif (durées alternées son, silence… en s), sifflet tenu (début, fin) ; bornes d'interface.
const ACTION_MOTIF := "motif"
const ACTION_DEBUT := "debut"
const ACTION_FIN := "fin"
const ACTIONS_SIGNAL: Array[String] = [ACTION_MOTIF, ACTION_DEBUT, ACTION_FIN]
const MOTIF_SIGNAL_MAX := 20
const DUREE_SIGNAL_MAX := 30.0
const SIFFLET_TENU_MAX := 30.0
## J7 : points de vue de la vue extérieure (message vue), champ de vision borné (rad : 5° à 90°). 0.15.1 (demande
## d'ETDEL) : quatre points au bordé des plages de manœuvre à la place des deux points dans l'axe ; « plage_avant » et
## « plage_arriere » (0.14.0 à 0.15.0) restent lus : le poste les place au bordé tribord (POSTES_VUE_ANCIENS).
const POSTES_VUE: Array[String] = ["timonerie", "aileron_babord", "aileron_tribord", "arriere", "plage_avant_babord",
		"plage_avant_tribord", "plage_arriere_babord", "plage_arriere_tribord", "plage_avant", "plage_arriere"]
const POSTES_VUE_ANCIENS := {"plage_avant": "plage_avant_tribord", "plage_arriere": "plage_arriere_tribord"}
const CHAMP_MIN := 0.0872664626
const CHAMP_MAX := 1.5707963268
## J7 : couleurs des feux de navigation d'un navire (« projecteur » : éclairage des ponts).
const COULEURS_FEUX_NAVIRE: Array[String] = ["blanc", "rouge", "vert", "projecteur"]
const FENETRE_DEFAUT := FENETRE_TOUT_EN_UN
## 0.13.2 (décision d'ETDEL) : seules ces fenêtres donnent des ordres ; la tout-en-un est exclusive sur son navire.
## 0.16.0 : et vue_conning ; un seul poste aux commandes par navire (message commande), les autres spectatrices.
const FENETRES_CONDUITE: Array[String] = [FENETRE_TOUT_EN_UN, FENETRE_CONNING, FENETRE_VUE_CONNING,
		FENETRE_CONDUITE]
## J6a : état de l'exercice (salle.etat), actions de l'instructeur, causes du figeage d'un navire.
const EXERCICE_PREPARATION := "preparation"
const EXERCICE_EN_COURS := "en_cours"
const ETATS_EXERCICE: Array[String] = [EXERCICE_PREPARATION, EXERCICE_EN_COURS]
const ACTION_LANCER := "lancer"
const ACTION_ARRETER := "arreter"
## 0.16.0 : déroulé en quatre temps : « lancer » ouvre l'exercice en pause, temps figé ; « declencher » le fait partir.
const ACTION_DECLENCHER := "declencher"
const ACTIONS_EXERCICE: Array[String] = [ACTION_LANCER, ACTION_ARRETER, ACTION_DECLENCHER]
const ACTION_CHARGER := "charger"
const ACTION_ENREGISTRER := "enregistrer"
const ACTION_SUPPRIMER := "supprimer"
const ACTIONS_SCENARIO: Array[String] = [ACTION_CHARGER, ACTION_ENREGISTRER, ACTION_SUPPRIMER]
const CAUSES_FIGEAGE: Array[String] = ["echouage", "abordage", "defense", "ouvrage"]

const JsonStrict := preload("res://reseau/json_strict.gd")
const Geo := preload("res://socle/geo.gd")


# --- Messages lus ----------------------------------------------------------------------------

## bienvenue : ouverture de session.
class Bienvenue:
	var protocole := 0
	var serveur := ""
	var version := ""
	var session := ""              # jeton : 32 caractères hexadécimaux
	var port_udp := 0              # port UDP du serveur, qui fait foi pour l'abonnement
	var dt := 0.0                  # s, pas de la simulation
	var periode_etats := 0.0       # s d'horloge entre deux états publiés
	var scenario_nom := ""
	var scenario_titre := ""
	var navire_joue := ""          # navire conduit par la session ; "" : aucun (instructeur, cabine en attente)
	var role := ROLE_CABINE        # J6a : rôle accordé par le serveur
	## 0.15.1 : accès des cabines au serveur (poste instructeur seulement) ; reseau_publie faux : non publié.
	var reseau_publie := false
	var reseau_adresses: Array[String] = []   # IPv4 de réseau local du serveur, la principale d'abord
	var reseau_port_tcp := 0
	var reseau_local := false                 # le serveur n'écoute que sur la boucle locale
	## 0.16.0 : identifiant de cette fenêtre (rappelé dans instruments.navire.commande quand elle est aux commandes).
	var fenetre_id := ""


## Polygone de terre simple, fermé implicitement, sens quelconque.
class Terre:
	var nom := ""
	var n := PackedFloat64Array()  # m, Nord grille
	var e := PackedFloat64Array()  # m, Est
	var genre := ""                # (J12a) « cote », « ile », « roche », « jetee », « terre_plein »…
	var altitude := ALTITUDE_TERRE_DEFAUT   # (J12a) m au-dessus du zéro hydrographique : relief de la vue 3D
	## (0.19.0) bassins enclos : anneaux [n, e] (PackedFloat64Array n, puis e) ; triangles du dessus (indices dans les
	## sommets du contour puis des trous), vides : triangulés par le poste.
	var trous_n: Array[PackedFloat64Array] = []
	var trous_e: Array[PackedFloat64Array] = []
	var triangles := PackedInt32Array()


## Feu de navigation (J12a, zone.decor.feux) : d'une balise ou à terre.
class Feu:
	var nom := ""
	var n := 0.0
	var e := 0.0
	var hauteur := 0.0             # m au-dessus du zéro hydrographique (foyer)
	var caractere := ""            # texte du Livre des feux (« Fl(2) R 6s »)
	var couleur := ""              # un de COULEURS_FEUX
	var phases := PackedFloat64Array()   # s : lumière, obscurité, … ; vide : feu fixe
	var portee := 0.0              # m, portée nominale
	var secteurs: Array = []       # [debut, fin, couleur] : relèvements vrais depuis le large (rad) ; vide : tout l'horizon
	var support := ""              # « balise », « phare », « tourelle », « mat », ou ""
	var balise := ""               # nom de la balise qui le porte, ou ""


## Amer (J12a, zone.decor.amers) : château d'eau, clocher, cheminée, grue…
class Amer:
	var nom := ""
	var genre := ""
	var n := 0.0
	var e := 0.0
	var base := 0.0                # m au-dessus du ZH (pied)
	var hauteur := 0.0             # m


## Bâtiment ou ouvrage (J12a, zone.decor.batiments et ouvrages) : polygone (bâtiment) ou ligne (ouvrage).
class Volume:
	var nom := ""
	var genre := ""
	var base := 0.0                # m au-dessus du ZH
	var hauteur := 0.0             # m
	var largeur := 0.0             # m (ouvrage) ; 0 pour un bâtiment
	var n := PackedFloat64Array()
	var e := PackedFloat64Array()


## Alignement (J12a) : deux feux et la route d'approche (relèvement vrai de l'arrière depuis l'avant, rad).
class Alignement:
	var nom := ""
	var avant := ""
	var arriere := ""
	var direction := 0.0


## Décor de la zone (J12a) : vue 3D et carte.
class Decor:
	var feux: Array[Feu] = []
	var amers: Array[Amer] = []
	var batiments: Array[Volume] = []
	var ouvrages: Array[Volume] = []
	var alignements: Array[Alignement] = []

	func feu(nom: String) -> Feu:
		for f in feux:
			if f.nom == nom:
				return f
		return null


## Marque de balisage.
class Balise:
	var nom := ""
	var genre := ""                # un de GENRES_BALISES (un genre inconnu est gardé : symbole générique)
	var n := 0.0
	var e := 0.0
	var lat := 0.0
	var lon := 0.0
	var forme := ""                # (0.19.0) forme selon la source (« charpente », « tourelle »…), "" : celle du genre
	var couleurs := ""             # (0.19.0) couleurs de haut en bas (« noir,jaune »), "" : celles du genre


## Fichier publié du paquet de la zone (0.19.0, zone.paquet.fichiers).
class FichierPaquet:
	var chemin := ""               # relatif au paquet de la zone
	var role := ""                 # ROLE_FICHIER_AFFICHAGE ou ROLE_FICHIER_CARTE_S57
	var taille := 0
	var sha256 := ""
	var titre := ""
	var echelle := 0


## Paquet de la zone (0.19.0) : empreinte, dossier sur le PC du serveur, fichiers publiés.
class PaquetZone:
	var empreinte := ""
	var chemin := ""
	var fichiers: Array[FichierPaquet] = []


## zone : géographie de l'exercice dans le plan de calcul.
class Zone:
	var nom := ""
	var titre := ""
	var synthetique := false
	var centre_lat := 0.0
	var centre_lon := 0.0
	var n_min := 0.0
	var n_max := 0.0
	var e_min := 0.0
	var e_max := 0.0
	var profondeur := NAN          # m ; NAN : eau profonde partout, ou bathymétrie
	var bathymetrie: Bathymetrie = null    # (0.10.0) null : pas de bathymétrie
	var terres: Array[Terre] = []
	var balises: Array[Balise] = []
	var attributions := PackedStringArray()
	var decor: Decor = null        # (J12a) null : aucun décor
	var maree := 0.0               # (0.19.0) m au-dessus du zéro hydrographique : marée fixe de l'exercice
	var paquet: PaquetZone = null  # (0.19.0) null : pas de paquet publié
	var plan_nom := ""             # (0.28.0) nom du plan de calcul (« Lambert Manche »)
	var plan_proj := ""            # (0.28.0) sa définition PROJ (obligatoire dans le message)
	var complete := false          # (0.19.0) vrai : carte complète lue dans le paquet (sinon message allégé)

	## (0.28.0) Conversions du plan de calcul, en doubles : Lambert Manche (n = y, e = x), le même pour toutes les
	## zones. Latitude, longitude WGS84 (degrés) → [n, e] (m).
	func plan_depuis_wgs84(lat: float, lon: float) -> PackedFloat64Array:
		var xy := Geo.geo_vers_monde(lat, lon)
		return PackedFloat64Array([xy[1], xy[0]])

	## [n, e] (m) → [latitude, longitude] WGS84 (degrés).
	func wgs84_depuis_plan(n: float, e: float) -> PackedFloat64Array:
		return Geo.monde_vers_geo(e, n)

	## Convergence des méridiens γ (rad) au point WGS84 (degrés) ; cap grille = cap vrai − γ.
	func convergence(lat: float, lon: float) -> float:
		var xy := Geo.geo_vers_monde(lat, lon)
		return Geo.convergence_monde(xy[0], xy[1])

	## Convergence des méridiens γ (rad) au point (n, e) du plan.
	func convergence_plan(n: float, e: float) -> float:
		return Geo.convergence_monde(e, n)

	## (0.28.0) Vrai pour une zone livrée par le projet Monde : son paquet publie monde.json (rôle ROLE_FICHIER_MONDE).
	func du_monde() -> bool:
		if paquet != null:
			for fichier in paquet.fichiers:
				if fichier.role == ROLE_FICHIER_MONDE:
					return true
		return false


## Chenal dragué (zone.bathymetrie.chenaux, 0.10.0) : contour du plafond dans le plan de calcul.
class Chenal:
	var nom := ""
	var cote := 0.0                # m, cote de dragage au zéro hydrographique
	var largeur := 0.0             # m, au plafond
	var n := PackedFloat64Array()  # m
	var e := PackedFloat64Array()  # m


## Bathymétrie de la zone (0.10.0) : grille de cotes (m, positives vers le bas, zéro hydrographique), pour l'affichage.
class Bathymetrie:
	var n_min := 0.0
	var e_min := 0.0
	var pas := 0.0                 # m
	var lignes := 0                # selon n
	var colonnes := 0              # selon e
	var cotes := PackedFloat64Array()      # cotes[i·colonnes + j] au point (n_min + i·pas, e_min + j·pas)
	var chenaux: Array[Chenal] = []
	var isobathes := PackedFloat64Array()  # cotes des isobathes à tracer, croissantes

	func cote(i: int, j: int) -> float:
		return cotes[i * colonnes + j]


## Position du transmetteur d'ordres.
class PositionTransmetteur:
	var position := ""             # identifiant (« stop »)
	var libelle := ""              # texte affiché (« Stop »)
	var regime := 0.0              # tr/s
	var pas := NAN                 # fraction de P_D_max (pas variable, 0.6.0) ; NAN : navire à pas fixe


## Hélice nommée d'un navire à plusieurs lignes d'arbres (message navires, champ helices).
class Helice:
	var nom := ""                  # « babord », « tribord » : commande regime_<nom> (pas_<nom> à pas variable)
	var y := 0.0                   # m, ordonnée de l'hélice (> 0 : tribord)
	var type := HELICE_PAS_FIXE    # « FPP » (pas fixe) ou « CPP » (pas variable, 0.6.0)
	var P_D_max := NAN             # pas maximal en avant (rapport pas/diamètre), pas variable ; NAN : sans objet
	var regime := NAN              # tr/s, régime constant de la ligne embrayée, pas variable ; NAN : sans objet
	var pas_min := NAN             # pas arrière maximal (fraction de P_D_max, ≤ 0), pas variable (J4) ; NAN : inconnu

	func pas_variable() -> bool:
		return type == HELICE_PAS_VARIABLE


## Safran nommé (message navires, champ safrans, 0.6.0) : barres séparées, commande barre_<nom>.
class Safran:
	var nom := ""                  # « babord », « tribord »
	var y := 0.0                   # m, ordonnée du safran (> 0 : tribord)


## Propulseur latéral (message navires, champ propulseurs).
class Propulseur:
	var nom := ""                  # « etrave » : commande propulseur_<nom>
	var x := 0.0                   # m, abscisse (> 0 : sur l'avant du milieu)
	var poussee_max := 0.0         # N


## Description d'un navire de l'exercice (une entrée du message navires).
class DescriptionNavire:
	var nom := ""
	var modele := ""
	var titre := ""
	var type_navire := ""
	var joue := false
	var Lpp := 0.0                 # m
	var B := 0.0                   # m
	var d := 0.0                   # m
	var nombre_safrans := 0
	var barre_max := 0.0           # rad
	var vitesse_barre := 0.0       # rad/s
	var nombre_helices := 0
	var regime_min := 0.0          # tr/s
	var regime_max := 0.0          # tr/s
	var transmetteur: Array[PositionTransmetteur] = []   # régime croissant
	var commandes := PackedStringArray()
	## Hélices nommées (bi-hélice) ; vide : une hélice sans nom, commandée par regime (serveur 0.4.0 compris).
	var helices: Array[Helice] = []
	## Propulseurs latéraux, dans l'ordre du navire ; vide : aucun.
	var propulseurs: Array[Propulseur] = []
	## Safrans nommés, dans l'ordre de barres et de barres_ordonnees de l'état (0.6.0) ; vide : barre commune.
	var safrans: Array[Safran] = []
	## Air de lancement (J4) ; null : non modélisé.
	var air_lancement: AirLancement = null
	## Passerelle et silhouette (J12a) ; null : non déclarées (la vue 3D les estime).
	var passerelle: Passerelle = null
	## (J7) feux de navigation, dans l'ordre des bits de EtatNavire.feux ; vide : navire sans feux décrits.
	var feux: Array[FeuNavire] = []
	## (J7) sifflet : fréquence fondamentale (Hz) et portée d'audibilité (m) ; NAN : non décrit.
	var sifflet_frequence := NAN
	var sifflet_portee := NAN
	## (J7) puissance maximale d'une ligne d'arbres (kW) ; NAN : non donnée.
	var puissance_max := NAN
	## (J8) apparence du modèle 3D (section [apparence] de navire.toml : gabarit, livrée, nom peint…), chaînes et
	## nombres ; {} : livrée neutre du gabarit (navires3d/livree.gd).
	var apparence := {}
	## (0.15.1) mode de la machine (MODES_PAS_VARIABLE) sans lequel les propulseurs n'ont pas de puissance ; "" :
	## alimentés en tout mode.
	var propulseurs_mode_requis := ""
	## (0.15.1) tirants d'eau avant et arrière mesurés par les capteurs du navire (m) ; vide : non publiés (le poste
	## prend alors `d` aux deux, tirant_eau_mesure).
	var tirants := PackedFloat64Array()
	## (0.18.0) livrée nommée appliquée à ce navire (table apparence.livrees[livree]), résolue par le serveur (jamais
	## LIVREE_HASARD) ; "" : livrée par défaut du modèle ([apparence]).
	var livree := ""
	## Nom émis à l'AIS (message 5), tel qu'un récepteur le lit.
	var nom_ais := ""
	## (J20, 0.39.0) antennes radar TX A puis TX B : {"bande", "x", "y", "hauteur"} (m, repère navire depuis O,
	## hauteur au-dessus de la flottaison au repos) ; vide : non publiées (serveur ancien).
	var radars: Array[Dictionary] = []

	## (0.15.1) Tirant d'eau mesuré à l'avant (0) ou à l'arrière (1), m ; `d` s'il n'est pas publié.
	func tirant_eau_mesure(indice: int) -> float:
		return tirants[indice] if indice < tirants.size() else d

	## (0.15.1) Vrai si les propulseurs ont leur puissance d'après l'état publié : pas de mode requis, ou toutes les
	## lignes publiées (EtatNavire.modes) dans ce mode (règle de la physique du serveur, rappelée pour l'affichage).
	func propulseurs_alimentes(etat: EtatNavire) -> bool:
		if propulseurs_mode_requis.is_empty() or etat == null:
			return true
		for mode in etat.modes:
			if mode != propulseurs_mode_requis:
				return false
		return true

	## Indice du feu `nom` (bit de EtatNavire.feux), −1 s'il n'existe pas.
	func indice_feu(nom_feu: String) -> int:
		for i in feux.size():
			if feux[i].nom == nom_feu:
				return i
		return -1


## (J7) Feu de navigation d'un navire : position (m, repère navire : x avant depuis le milieu de Lpp, y tribord, z
## au-dessus de la flottaison), secteur relatif à l'avant (rad, de debut à fin dans le sens des aiguilles d'une
## montre ; debut = fin : tout l'horizon), portée (m ; 0 : projecteur).
class FeuNavire:
	var nom := ""
	var libelle := ""
	var couleur := ""
	var x := 0.0
	var y := 0.0
	var z := 0.0
	var debut := 0.0
	var fin := 0.0
	var portee := 0.0


## Passerelle et silhouette d'un navire (J12a, message navires) : m, repère navire.
class Passerelle:
	var x := 0.0                   # timonerie, depuis le milieu de Lpp, > 0 vers l'avant
	var y_aileron := 0.0           # postes des ailerons à ±y_aileron
	var hauteur_oeil := 0.0        # au-dessus de la flottaison
	var L_OA := 0.0
	var franc_bord := 0.0
	var chateau_arriere := 0.0
	var chateau_avant := 0.0
	var chateau_hauteur := 0.0     # au-dessus du pont
	## (J7) plages de manœuvre avant et arrière ; NAN : non déclarées (le poste les estime).
	var plage_avant_x := NAN
	var plage_avant_hauteur := NAN
	var plage_arriere_x := NAN
	var plage_arriere_hauteur := NAN
	## (0.15.1) yeux des points de vue au bordé des plages : x depuis le milieu de Lpp, y ≥ 0 (bâbord à −y, tribord à
	## +y) ; NAN : non publiés (serveur antérieur, navire qui ne les déclare pas) : au droit de la plage, à la
	## demi-largeur de la coque du modèle 3D.
	var plage_avant_borde_x := NAN
	var plage_avant_borde_y := NAN
	var plage_arriere_borde_x := NAN
	var plage_arriere_borde_y := NAN


## Air de lancement d'un navire (message navires, J4) : pressions en Pa.
class AirLancement:
	var pression_max := 0.0        # pression de service des bouteilles
	var pression_min := 0.0        # au-dessous, lancement refusé
	var pression_alarme := 0.0     # au-dessous, alarme de basse pression


## navires : tous les navires de l'exercice.
class Navires:
	var liste: Array[DescriptionNavire] = []

	## Description du navire `nom`, null s'il n'est pas dans l'exercice.
	func navire(nom: String) -> DescriptionNavire:
		for description in liste:
			if description.nom == nom:
				return description
		return null


## État publié d'un navire.
class EtatNavire:
	var nom := ""
	var n := 0.0                   # m
	var e := 0.0                   # m
	var lat := 0.0                 # degrés
	var lon := 0.0                 # degrés
	var cap_grille := 0.0          # rad, [0, 2π[
	var cap_vrai := 0.0            # rad, [0, 2π[
	var u := 0.0                   # m/s, vitesses fond dans le repère navire
	var v := 0.0                   # m/s
	var r := 0.0                   # rad/s, > 0 : abattée sur tribord
	var vitesse_fond := 0.0        # m/s
	var route_fond := NAN          # rad vraie ; NAN sous VITESSE_ROUTE_MIN
	var vitesse_surface := 0.0     # m/s
	var v_avant := NAN             # m/s, vitesse fond transversale à ±Lpp/2 (> 0 : vers tribord) ;
	var v_arriere := NAN           # NAN : non publiée (serveur 0.3.0)
	var gite := 0.0                # rad, > 0 sur tribord (J3, navire en 4DDL ; 0 sinon)
	var p := 0.0                   # rad/s, vitesse de roulis (J3)
	## 0.18.0 : tangage (rad, > 0 l'avant se lève) et pilonnement (m, > 0 vers le haut) illustratifs d'un PNJ (0 sinon).
	var tangage := 0.0
	var pilonnement := 0.0
	## 0.22.0 (J12, flux monde) : hauteur de la marée au navire au-dessus du ZH de référence de la zone (m ; NAN : marée
	## fixe de la zone, zone.maree) et visibilité locale (m ; NAN : celle de l'environnement).
	var maree := NAN
	var visibilite := NAN
	## Orientation du ciel étoilé vue du navire : du repère équatorial J2000 au repère local (Est, Nord, haut) ; x NAN :
	## non publiée (PNJ, serveur antérieur).
	var ciel := Quaternion(NAN, NAN, NAN, NAN)
	var barre_ordonnee := 0.0      # rad
	var barres := PackedFloat64Array()     # rad, barre réelle de chaque safran
	var regime_ordonne := 0.0      # tr/s (moyenne des régimes ordonnés de plusieurs hélices)
	var regimes := PackedFloat64Array()    # tr/s, régime réel de chaque hélice
	## tr/s, régime ordonné de chaque hélice (défaut : regime_ordonne pour chacune de regimes).
	var regimes_ordonnes := PackedFloat64Array()
	var propulseurs: Array[EtatPropulseur] = []   # dans l'ordre de la description du navire
	## Pas variable (0.6.0), par hélice dans l'ordre de regimes : pas ordonné et réel (fraction de P_D_max ; vides
	## pour un navire à pas fixe), puissance absorbée (kW ; vide si elle n'est pas publiée), ligne en drapeau.
	var pas_ordonnes := PackedFloat64Array()
	var pas := PackedFloat64Array()
	var puissances := PackedFloat64Array()
	var drapeaux: Array[bool] = []
	## rad, barre ordonnée de chaque safran (0.6.0 ; défaut : barre_ordonnee pour chacun de barres).
	var barres_ordonnees := PackedFloat64Array()
	## J4, par hélice dans l'ordre de regimes : levier ordonné (ordre pas_<nom> d'une machine à modes, −1 à +1 ; NAN :
	## sans objet) et mode (« combine », « manoeuvre ») des lignes à pas variable ; vides sans objet.
	var leviers := PackedFloat64Array()
	var modes := PackedStringArray()
	var pression_air := NAN        # Pa, air de lancement (J4) ; NAN : non modélisé
	var compresseurs_air := false  # compresseurs d'air en marche
	var alarmes_machine := PackedStringArray()
	## Petits fonds (0.10.0), m : hauteur d'eau au milieu, hauteur sous quille (squat compris), squat ; NAN : eau
	## profonde (champ absent) ; squat NAN aussi quand il est nul (champ omis : le poste affiche 0 avec une sonde).
	## 0.15.1 : sonde et squat ne sont plus publiés (NAN).
	var sonde := NAN
	var hsq := NAN
	var squat := NAN
	## (0.15.1) sondeur : distance du transducteur avant, puis arrière, au fond (m, profondeur sous la quille) ; vide :
	## non publiée (eau profonde, serveur antérieur) ; NAN : valeur non finie.
	var sondes := PackedFloat64Array()
	var alertes := PackedStringArray()
	## J6a : navire figé par un contact (échouage, abordage, défense, ouvrage) ; "" : il ne l'est pas.
	var fige_cause := ""
	var fige_objet := ""
	## J6a : nombre de propulseurs latéraux en service (commande commune) ; −1 : non publié (navire à moins de deux
	## propulseurs, serveur antérieur).
	var en_service := -1
	## (0.15.1) propulseurs d'étrave en service, au choix : masque (bit i : propulseur i) ; −1 : non publié (navire à
	## moins de deux propulseurs, serveur antérieur, qui publiait en_service).
	var choisis := -1
	## (J7) feux de navigation allumés : bit i = feu i de DescriptionNavire.feux ; 0 : tous éteints.
	var feux := 0
	## (0.15.1) marques de jour hissées, de haut en bas (LETTRES_MARQUES) ; "" : aucune.
	var marques := ""
	## 0.16.0 (J9a, fenêtres d'instruments : flux « instruments » et NMEA) : mesures des instruments en service
	## (instrument → dictionnaire de ses grandeurs, SI ; absent : rien reçu), instruments en service sur le navire,
	## afficheurs allumés (0.31.0 : « instrument/copie » → true, tous éteints au départ, publiés par le flux instruments
	## seulement : `afficheurs_publies`), transpondeur AIS (en service, statut de navigation),
	## fenêtre aux commandes du navire (identifiant ; "" : commande vacante) et vrai si c'est cette fenêtre.
	var mesures := {}
	## Vitesse longitudinale vraie par rapport à l'eau (m/s, > 0 en avant), flux vérité `etat` seulement ; NAN sinon.
	var u_eau_verite := NAN
	## Vitesse longitudinale par rapport à l'eau (m/s, > 0 en avant) : mesure du loch, à défaut (poste tout-en-un, flux
	## vérité) le champ `u_eau` de l'état ; NAN sans l'un ni l'autre. La cabine n'a que le loch (flux instruments).
	func u_eau() -> float:
		var loch := float((mesures.get(INSTRUMENT_LOCH, {}) as Dictionary).get("u_eau", NAN))
		return u_eau_verite if is_nan(loch) else loch
	var instruments := PackedStringArray(INSTRUMENTS)
	## 0.31.0 (§ 6.5) : capteur montré par la fenêtre pour chaque sorte d'affichage (AFFICHEURS « gps », « gyro ») : GPS
	## et gyro de sa place, posés par le client (affectation ; GPS 1 et GYRO 1 sans place et sur la vérité).
	var capteurs := {INSTRUMENT_GPS: INSTRUMENT_GPS1, INSTRUMENT_GYRO: INSTRUMENT_GYRO1}
	var afficheurs := {}
	var afficheurs_publies := false
	var ais_en_service := true
	var ais_statut := 0
	## 0.20.0 (J11b) : données de voyage du transpondeur publiées (destination, tirant d'eau en m, heure d'arrivée
	## « MMJJhhmm » en UTC, personnes à bord ; "" et 0 : non disponibles) ; cibles AIS reçues par la fenêtre (MMSI →
	## messages 1, 2, 3 et 5 décodés, « recu_ms » : heure de simulation de la dernière réception), navire propre (VDO) :
	## rien que ce qu'un moniteur AIS reçoit (règle 4), remplis par client_pytheas.assembler_mesures.
	var ais_destination := ""
	var ais_tirant := 0.0
	var ais_eta := ""
	var ais_personnes := 0
	var cibles_ais := {}
	var ais_propre := {}
	## Posé par le client : cette fenêtre tient tous les safrans du navire (le pilote automatique les demande).
	var aux_commandes := false
	## 0.18.0 (J10, vérité : poste instructeur et tout-en-un) : route d'un PNJ, {"point": int (indice du point visé),
	## "phase": String (PHASES_ROUTE)} ; {} : navire sans route.
	var route := {}
	## 0.26.0 (vérité) : statut de navigation en vigueur d'un navire de trafic (STATUTS_TRAFIC) ; "" : navire de cabine.
	var statut := ""

	## Vrai si le navire est figé (contact qui l'a arrêté, en attente de sa libération par l'instructeur).
	func fige() -> bool:
		return not fige_cause.is_empty()

	## 0.31.0 (§ 6.5) : afficheur `instrument` de la copie `copie` allumé ; sans flux instruments (vérité : tout-en-un,
	## labo), allumé.
	func afficheur_allume(instrument: String, copie: String) -> bool:
		return not afficheurs_publies or afficheurs.has("%s/%s" % [instrument, copie.left(LONGUEUR_COPIE)])

	## 0.31.0 : clé des mesures et de `instruments` pour `nom` : le capteur de la fenêtre pour une sorte d'affichage
	## (« gps » → « gps2 »…), `nom` lui-même pour un capteur (« gyro2 », « loch »…).
	func capteur(nom: String) -> String:
		return capteurs.get(nom, nom)

	## Convergence des méridiens γ = cap vrai − cap grille, ramenée dans ]−π, π].
	func convergence() -> float:
		return wrapf(cap_vrai - cap_grille, -PI, PI)

	## État publié du propulseur `nom`, null s'il ne l'est pas.
	func propulseur(nom: String) -> EtatPropulseur:
		for etat in propulseurs:
			if etat.nom == nom:
				return etat
		return null


## État publié d'un propulseur latéral : fractions du régime maximal, de −1 à +1 (> 0 : l'étrave vers tribord), et
## poussée réelle calculée par le serveur.
class EtatPropulseur:
	var nom := ""
	var ordre := 0.0               # ordonnée
	var reel := 0.0                # réelle (montée du propulseur)
	var poussee := NAN             # N, effort latéral appliqué, > 0 vers tribord ; NAN : non publiée (null)


## Vent ou courant uniforme, en convention marine : vitesse (m/s) et direction vraie (rad) ; le vent par la
## direction d'où il vient (vent vrai moyen à 10 m), le courant par la direction vers où il porte (spécification § 8).
class Fluide:
	var vitesse := 0.0
	var direction := 0.0

	func _init(vitesse_fluide := 0.0, direction_fluide := 0.0) -> void:
		vitesse = vitesse_fluide
		direction = direction_fluide

	func egal(autre: Fluide) -> bool:
		return autre != null and vitesse == autre.vitesse and direction == autre.direction

	## Forme du protocole (vecteur) : {"vitesse": m/s, "direction": rad}.
	func message() -> Dictionary:
		return {"vitesse": vitesse, "direction": direction}


## Réglages d'environnement : vent et courant uniformes de l'exercice (J1b), tous deux présents dans l'état et
## dans un accusé ; l'un ou l'autre (null : inchangé) dans un message environnement. Visibilité (J12a, m) : toujours
## présente dans l'état et un accusé ; NAN : inchangée (message environnement).
class ReglagesEnvironnement:
	var vent: Fluide = null
	var courant: Fluide = null
	var visibilite := VISIBILITE_DEFAUT
	## 0.15.1 : météo visuelle (0 à 1) ; NAN : inchangée (message environnement).
	var nuages := NUAGES_DEFAUT
	var pluie := PLUIE_DEFAUT
	## 0.22.0 (J12) : facteur de rafale (RAFALES_MIN à RAFALES_MAX ; 1 : aucune rafale) ; NAN : inchangé (message).
	var rafales := RAFALES_MIN

	func _init(vent_reglage: Fluide = null, courant_reglage: Fluide = null,
			visibilite_reglage := VISIBILITE_DEFAUT, nuages_reglage := NUAGES_DEFAUT,
			pluie_reglage := PLUIE_DEFAUT, rafales_reglage := RAFALES_MIN) -> void:
		vent = vent_reglage
		courant = courant_reglage
		visibilite = visibilite_reglage
		nuages = nuages_reglage
		pluie = pluie_reglage
		rafales = rafales_reglage

	func egal(autre: ReglagesEnvironnement) -> bool:
		if autre == null:
			return false
		var vents_egaux := vent.egal(autre.vent) if vent != null else autre.vent == null
		var courants_egaux := courant.egal(autre.courant) if courant != null else autre.courant == null
		var visibilites_egales := visibilite == autre.visibilite or (is_nan(visibilite) and is_nan(autre.visibilite))
		var nuages_egaux := nuages == autre.nuages or (is_nan(nuages) and is_nan(autre.nuages))
		var pluies_egales := pluie == autre.pluie or (is_nan(pluie) and is_nan(autre.pluie))
		var rafales_egales := rafales == autre.rafales or (is_nan(rafales) and is_nan(autre.rafales))
		return vents_egaux and courants_egaux and visibilites_egales and nuages_egaux and pluies_egales \
				and rafales_egales


## etat : état de la simulation publié en UDP.
class Etat:
	var pas := 0
	var heure := 0.0               # s de simulation (pas × dt)
	var pause := false
	var acceleration := 1.0
	var retard := 0.0              # s de simulation en retard sur l'horloge
	## Accélération tenue par la boucle du serveur (fenêtre glissante) ; NAN : inconnue (pause, départ, serveur
	## antérieur). Flux etat seulement (poste instructeur, tout_en_un, mode labo).
	var acceleration_effective := NAN
	## Cumul (s de simulation) du retard abandonné par le serveur après un gel ou une pause ; 0 : rien d'abandonné, ou
	## serveur antérieur.
	var retard_abandonne := 0.0
	## 0.15.2 : numéro de l'exercice servi (0 : premier exercice servi, ou serveur antérieur) ; le pas repart de 0 à
	## chaque nouvel exercice servi (préparation, lancement, arrêt).
	var exercice := 0
	var navires: Array[EtatNavire] = []
	## Vent et courant en vigueur au pas publié (calmes si un serveur antérieur ne les publie pas).
	var environnement := ReglagesEnvironnement.new(Fluide.new(), Fluide.new())
	## (J12a) hauteur et azimut vrais du soleil au centre de la zone (rad) ; NAN : non publiés.
	var soleil_hauteur := NAN
	var soleil_azimut := NAN
	## 0.22.0 (J12, question 90) : Lune calculée par le serveur : hauteur et azimut vrais (rad ; NAN : non publiée,
	## serveur antérieur), fraction éclairée (0 à 1), croissante.
	var lune_hauteur := NAN
	var lune_azimut := NAN
	var lune_fraction := NAN
	var lune_croissante := true
	## 0.16.0 : flux dont vient cet état (ETAT : vérité ; MONDE : vues ; INSTRUMENTS_FLUX : navire de la cabine, mesures
	## par NMEA) ; temps déclenché ; heure d'éclairage (décalage sur l'heure de l'exercice, s ; durée du fondu, s ;
	## numéro du dernier changement par l'instructeur, 0 : jamais).
	var flux := ETAT
	var declenche := true
	var eclairage_decalage := 0.0
	var eclairage_transition := TRANSITION_ECLAIRAGE_DEFAUT
	var eclairage_changement := 0
	## 0.18.0 : partie de ce datagramme (0 à parties − 1) et nombre de parties de l'état (un état trop grand part en
	## plusieurs datagrammes de même pas, chacun avec une partie des navires) ; le client publie l'état réassemblé
	## (partie 0, parties 1).
	var partie := 0
	var parties := 1
	## 0.29.0 (flux etat et monde) : id des portes d'écluse fermées visibles en cabine (vide : aucune).
	var portes_fermees: Array = []

	## État du navire `nom`, null s'il n'est pas publié.
	func navire(nom: String) -> EtatNavire:
		for etat in navires:
			if etat.nom == nom:
				return etat
		return null


## accuse : réponse à un message ordres, simulation ou environnement.
class Accuse:
	var id := -1                   # −1 : le message accepté n'avait pas d'id (null)
	var ordres := {}               # nom de commande → valeur retenue ; vide hors réponse à ordres
	## Vent et courant retenus (après bornage) en réponse à un message environnement ; null sinon.
	var environnement: ReglagesEnvironnement = null
	## J6a : navire retenu en réponse à un message cabine ; "" sinon.
	var navire := ""
	## J7 : feux retenus (nom → 0.0 ou 1.0) en réponse à un message feux ; vide sinon.
	var feux := {}
	## 0.15.1 : marques retenues en réponse à un message marques (null : sans objet) ; état prévu du pilote en
	## réponse à un message pilote (null sinon).
	var marques: Variant = null
	var pilote: EtatPilote = null
	## 0.22.0 (J12) : zones d'environnement retenues en réponse à un message zones (formes canoniques) ; null sinon.
	var zones: Variant = null


## 0.15.1 : état du pilote automatique d'un navire (etat_pilote du serveur, accuse.pilote) : mode, cap à suivre (rad
## vrai), gain, contre-barre, limite de barre et écart d'alarme (rad), taux limite (rad/s), alarme d'écart de cap,
## changement de cap en cours.
class EtatPilote:
	var navire := ""
	var mode := MODE_PILOTE_MANUEL
	var cap := 0.0
	var gain := 0.0
	var contre_barre := 0.0
	var limite := 0.0
	var taux_max := 0.0
	var ecart_alarme := 0.0
	var alarme := false
	var virage := false
	## 0.16.0 : source du cap tenu (SOURCES_CAP ; « magnetique » : le cap à suivre est alors un cap compas).
	var source := INSTRUMENT_GYRO1
	## Alarme « pilote:source » : source du cap en vigueur absente (mode cap refusé ou pilote revenu en manuel).
	var source_absente := false
	## 0.20.0 : méthode de virage (METHODES_VIRAGE) et rayon des virages en méthode « rayon » (m).
	var methode := METHODE_TAUX
	var rayon := RAYON_PILOTE_DEFAUT

	## Vrai si le pilote tient un cap.
	func en_tenue() -> bool:
		return mode == MODE_PILOTE_CAP

	static func depuis(c: Dictionary, nom_navire := "") -> EtatPilote:
		var p := EtatPilote.new()
		p.navire = nom_navire
		p.mode = c["mode"]
		p.cap = c["cap"]
		p.gain = c["gain"]
		p.contre_barre = c["contre_barre"]
		p.limite = c["limite"]
		p.taux_max = c["taux_max"]
		p.ecart_alarme = c["ecart_alarme"]
		p.alarme = c["alarme"]
		p.virage = c["virage"]
		p.source = c.get("source", SOURCES_CAP[0])
		p.source_absente = c.get("source_absente", false)
		p.methode = c.get("methode", METHODE_TAUX)
		p.rayon = c.get("rayon", RAYON_PILOTE_DEFAUT)
		return p


## J7, son : signal sonore d'un navire relayé par le serveur à toutes les cabines.
class Son:
	var navire := ""
	var action := ""
	var motif := PackedFloat64Array()   # s, durées alternées son, silence…
	var n := 0.0                         # m, position de la source (plan de calcul)
	var e := 0.0
	var frequence := 0.0                 # Hz
	var portee := 0.0                    # m, portée d'audibilité
	var heure := 0.0                     # s de simulation


## J7, vue : point de vue de la vue extérieure relayé par le serveur (NAN ou "" : inchangé).
class Vue:
	var navire := ""
	var poste := ""
	var azimut := NAN                    # rad, relatif à l'avant, > 0 vers tribord
	var site := NAN                      # rad
	var champ := NAN                     # rad
	var recul := NAN                     # m : yeux de la timonerie en arrière (> 0) de la place de l'officier
	var panorama: Variant = null         # écrans de vue placés ouverts du navire (tableau ; null : inchangé)


## J6a : navire de la préparation de l'exercice (salle.preparation.navires) : position de départ (WGS84 et plan de
## calcul), cap vrai (rad), vitesse (m/s), cabine attribuée ("" : navire non joué).
class NavirePrepare:
	var nom := ""
	var modele := ""
	var titre := ""
	var cabine := ""
	var lat := 0.0
	var lon := 0.0
	var n := 0.0
	var e := 0.0
	var cap := 0.0
	var vitesse := 0.0
	## 0.16.0 : instruments en service sur le navire (INSTRUMENTS par défaut), réglés au chargement.
	var instruments := PackedStringArray(INSTRUMENTS)
	## 0.18.0 (J10) : livrée demandée ("" : par défaut du modèle ; nom d'une livrée du modèle ; LIVREE_HASARD : tirée par
	## le serveur) ; route d'un navire sans cabine (forme canonique, nombres en float ; {} : sans route).
	var livree := ""
	var route := {}
	## 0.26.0 : statut de navigation au départ d'un navire sans cabine (STATUTS_TRAFIC ; "" : par défaut).
	var statut := ""
	## Nom propre à l'exercice, émis à l'AIS ("" : celui du modèle).
	var nom_ais := ""
	## 0.31.0 : motif d'un navire invalide, gardé dans la préparation sans être construit ("" : valide).
	var motif := ""


## J6a : préparation de l'exercice (situation de départ) telle que la tient le serveur.
class Preparation:
	var nom := ""
	var titre := ""
	var zone := ""
	var debut := ""                 # ISO 8601
	var environnement := ReglagesEnvironnement.new(Fluide.new(), Fluide.new())
	var navires: Array[NavirePrepare] = []
	## 0.22.0 (J12) : zones d'environnement de l'instructeur rangées dans la préparation (formes canoniques du message
	## zones : {nom, points [[lat, lon]…], vent, courant, visibilite, rafales, bordure}).
	var zones: Array = []

	func navire(nom_navire: String) -> NavirePrepare:
		for prepare in navires:
			if prepare.nom == nom_navire:
				return prepare
		return null


## J6a : navire attribué à une cabine, et nombre de fenêtres connectées qui le suivent.
class CabineSalle:
	var navire := ""
	var cabine := ""
	var fenetres := 0


## J6a : salle : état de l'exercice, préparation, cabines, bibliothèque ; `navire` : celui de cette session.
class Salle:
	var etat := EXERCICE_PREPARATION
	var navire := ""
	var preparation := Preparation.new()
	var cabines: Array[CabineSalle] = []
	var zones: Array[Dictionary] = []          # {"nom", "titre"}
	var modeles: Array[Dictionary] = []        # {"modele", "titre", "livrees" (0.18.0, PackedStringArray)}
	var scenarios: Array[Dictionary] = []      # {"nom", "titre", "zone", "description", "navires_joues", "trafic", "cabines", "livre"}
	## 0.16.0 : temps déclenché (faux en préparation et après un lancement, jusqu'au déclenchement) ; heure
	## d'éclairage changée ({"heure", "decalage", "transition"}, {} : heure de l'exercice) ; fenêtres de cabine
	## connectées ({"id", "navire", "cabine", "fenetre", "poste", "numero", "adresse", "commande"}).
	var declenche := false
	var eclairage := {}
	var fenetres: Array[Dictionary] = []
	## 0.18.0 (J10) : routes en vigueur pendant l'exercice en cours (nom du navire → route canonique) ; {} en préparation
	## (les routes sont alors dans preparation.navires[].route).
	var routes := {}

	func en_cours() -> bool:
		return etat == EXERCICE_EN_COURS

	## Cabine attribuée au navire `nom`, null s'il n'est pas attribué.
	func cabine(nom: String) -> CabineSalle:
		for c in cabines:
			if c.navire == nom:
				return c
		return null


## erreur : message refusé par le serveur.
class ErreurServeur:
	var id := -1                   # −1 : le message fautif n'avait pas d'id (null)
	var message := ""


# --- Lecture contrôlée -----------------------------------------------------------------------

## Lecteur des champs d'un message selon les types de la spécification (§ 4.1) : chaque fonction lit un champ
## de `source`, le contrôle et le rend sous sa forme canonique ; le premier défaut rencontré est retenu avec le
## chemin du champ (« navires[0].Lpp : nombre fini attendu ») ; après un défaut, les lectures rendent des valeurs
## neutres. Un champ « ou null » admet null ; un champ facultatif absent prend sa valeur par défaut.
class Lecteur:
	var erreur := ""

	## Nombre JSON fini (les booléens n'en sont pas).
	static func est_nombre(valeur: Variant) -> bool:
		var genre := typeof(valeur)
		if genre == TYPE_INT:
			return true
		return genre == TYPE_FLOAT and is_finite(valeur)

	## Nombre de la forme canonique : en flottant, un zéro négatif (« -0 », « -0.0 ») ramené à +0.0 (spécification
	## § 4.3 ; + 0.0 en arrondi au plus près, IEEE 754), comme protocole._flottant de Python.
	static func nombre_canonique(valeur: Variant) -> float:
		return float(valeur) + 0.0

	func valide() -> bool:
		return erreur.is_empty()

	## Consigne un défaut (seul le premier est gardé).
	func echouer(chemin: String, motif: String) -> void:
		if erreur.is_empty():
			erreur = "%s : %s" % [chemin, motif]

	## Valeur du champ `cle` de `source` ; défaut « champ absent » s'il manque.
	func _brut(source: Dictionary, cle: String, chemin: String) -> Variant:
		if not source.has(cle):
			echouer(chemin + cle, "champ absent")
			return null
		return source[cle]

	## Nombre, obligatoire.
	func nombre(source: Dictionary, cle: String, chemin := "") -> float:
		var valeur: Variant = _brut(source, cle, chemin)
		if not est_nombre(valeur):
			if source.has(cle):
				echouer(chemin + cle, "nombre fini attendu")
			return 0.0
		return nombre_canonique(valeur)

	## Nombre strictement positif, obligatoire.
	func nombre_positif(source: Dictionary, cle: String, chemin := "") -> float:
		var valeur := nombre(source, cle, chemin)
		if valide() and valeur <= 0.0:
			echouer(chemin + cle, "nombre > 0 attendu")
		return valeur

	## Nombre ou null, obligatoire : flottant ou null.
	func nombre_ou_null(source: Dictionary, cle: String, chemin := "") -> Variant:
		if not source.has(cle):
			echouer(chemin + cle, "champ absent")
			return null
		return _nombre_ou_null(source[cle], chemin + cle)

	## Nombre ou null, facultatif (défaut null).
	func nombre_ou_null_facultatif(source: Dictionary, cle: String, chemin := "") -> Variant:
		return _nombre_ou_null(source.get(cle), chemin + cle)

	func _nombre_ou_null(valeur: Variant, chemin: String) -> Variant:
		if valeur == null:
			return null
		if not est_nombre(valeur):
			echouer(chemin, "nombre ou null attendu")
			return null
		return nombre_canonique(valeur)

	## Entier de 0 à ENTIER_MAX (nombre JSON de valeur entière), obligatoire.
	func entier(source: Dictionary, cle: String, chemin := "") -> int:
		var valeur := nombre(source, cle, chemin)
		if not valide():
			return 0
		if not _entier_valide(valeur):
			echouer(chemin + cle, "entier de 0 à 2⁵³ − 1 attendu")
			return 0
		return int(valeur)

	## Entier ou null, facultatif (défaut null) : flottant ou null.
	func entier_ou_null_facultatif(source: Dictionary, cle: String, chemin := "") -> Variant:
		var valeur: Variant = source.get(cle)
		if valeur == null:
			return null
		if not est_nombre(valeur) or not _entier_valide(float(valeur)):
			echouer(chemin + cle, "entier de 0 à 2⁵³ − 1, ou null, attendu")
			return null
		return nombre_canonique(valeur)

	static func _entier_valide(valeur: float) -> bool:
		return valeur == floorf(valeur) and valeur >= 0.0 and valeur <= float(ENTIER_MAX)

	## Chaîne, obligatoire.
	func texte(source: Dictionary, cle: String, chemin := "") -> String:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_STRING:
			if source.has(cle):
				echouer(chemin + cle, "chaîne attendue")
			return ""
		return valeur

	## Chaîne, facultative : `defaut` si elle manque ; présente, ce doit être une chaîne (null est refusé).
	func texte_facultatif(source: Dictionary, cle: String, defaut: String, chemin := "") -> String:
		if not source.has(cle):
			return defaut
		return texte(source, cle, chemin)

	## Booléen, obligatoire.
	func booleen(source: Dictionary, cle: String, chemin := "") -> bool:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_BOOL:
			if source.has(cle):
				echouer(chemin + cle, "true ou false attendu")
			return false
		return valeur

	## Booléen ou null, facultatif (défaut null).
	func booleen_ou_null_facultatif(source: Dictionary, cle: String, chemin := "") -> Variant:
		var valeur: Variant = source.get(cle)
		if valeur != null and typeof(valeur) != TYPE_BOOL:
			echouer(chemin + cle, "true, false ou null attendu")
			return null
		return valeur

	## Objet JSON, obligatoire.
	func objet(source: Dictionary, cle: String, chemin := "") -> Dictionary:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_DICTIONARY:
			if source.has(cle):
				echouer(chemin + cle, "objet attendu")
			return {}
		return valeur

	## Tableau JSON, obligatoire.
	func tableau(source: Dictionary, cle: String, chemin := "") -> Array:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_ARRAY:
			if source.has(cle):
				echouer(chemin + cle, "tableau attendu")
			return []
		return valeur

	## Tableau de nombres ou null, obligatoire : éléments flottants ou null.
	func nombres_ou_null(source: Dictionary, cle: String, chemin := "") -> Array:
		var resultat := []
		var elements := tableau(source, cle, chemin)
		for i in elements.size():
			resultat.append(_nombre_ou_null(elements[i], "%s%s[%d]" % [chemin, cle, i]))
			if not valide():
				return []
		return resultat

	## Tableau de booléens, obligatoire.
	func booleens(source: Dictionary, cle: String, chemin := "") -> Array:
		var resultat := []
		var elements := tableau(source, cle, chemin)
		for i in elements.size():
			if typeof(elements[i]) != TYPE_BOOL:
				echouer("%s%s[%d]" % [chemin, cle, i], "true ou false attendu")
				return []
			resultat.append(elements[i])
		return resultat

	## Tableau de chaînes, obligatoire.
	func textes(source: Dictionary, cle: String, chemin := "") -> Array:
		var resultat := []
		var elements := tableau(source, cle, chemin)
		for i in elements.size():
			if typeof(elements[i]) != TYPE_STRING:
				echouer("%s%s[%d]" % [chemin, cle, i], "chaîne attendue")
				return []
			resultat.append(elements[i])
		return resultat

	## Élément `i` d'un tableau, qui doit être un objet JSON.
	func element_objet(elements: Array, i: int, chemin: String) -> Dictionary:
		if typeof(elements[i]) != TYPE_DICTIONARY:
			echouer("%s[%d]" % [chemin, i], "objet attendu")
			return {}
		return elements[i]

	## Vecteur {"vitesse": nombre, "direction": nombre}, obligatoire.
	func vecteur(source: Dictionary, cle: String, chemin := "") -> Dictionary:
		var objet_lu := objet(source, cle, chemin)
		var sous_chemin := chemin + cle + "."
		return {"vitesse": nombre(objet_lu, "vitesse", sous_chemin), "direction": nombre(objet_lu, "direction", sous_chemin)}

	## Vecteur ou null, facultatif (défaut null).
	func vecteur_ou_null_facultatif(source: Dictionary, cle: String, chemin := "") -> Variant:
		if source.get(cle) == null:
			return null
		return vecteur(source, cle, chemin)

	## Réglages {"vent": vecteur, "courant": vecteur, "visibilite": nombre > 0 (J12a, facultatif, VISIBILITE_DEFAUT)},
	## obligatoires dans `source`.
	func reglages(source: Dictionary, cle: String, chemin := "") -> Dictionary:
		var objet_lu := objet(source, cle, chemin)
		var sous_chemin := chemin + cle + "."
		var lus := {"vent": vecteur(objet_lu, "vent", sous_chemin), "courant": vecteur(objet_lu, "courant", sous_chemin),
				"visibilite": nombre_positif(objet_lu, "visibilite", sous_chemin) if objet_lu.has("visibilite")
						else VISIBILITE_DEFAUT}
		# 0.15.1 : nuages et pluie, de 0 à 1, facultatifs.
		for cle_meteo: String in ["nuages", "pluie"]:
			var defaut := NUAGES_DEFAUT if cle_meteo == "nuages" else PLUIE_DEFAUT
			lus[cle_meteo] = fraction(objet_lu, cle_meteo, sous_chemin) if objet_lu.has(cle_meteo) else defaut
		# 0.22.0 : facteur de rafale, de RAFALES_MIN à RAFALES_MAX, facultatif (RAFALES_MIN : aucune rafale).
		lus["rafales"] = rafales(objet_lu, "rafales", sous_chemin) if objet_lu.has("rafales") else RAFALES_MIN
		return lus

	## 0.22.0 : facteur de rafale publié, de RAFALES_MIN à RAFALES_MAX.
	func rafales(source: Dictionary, cle: String, chemin := "") -> float:
		var valeur := nombre(source, cle, chemin)
		if valide() and (valeur < RAFALES_MIN or valeur > RAFALES_MAX):
			echouer(chemin + cle, "nombre de %s à %s attendu" % [RAFALES_MIN, RAFALES_MAX])
		return valeur

	## 0.15.1 : nombre de 0 à 1.
	func fraction(source: Dictionary, cle: String, chemin := "") -> float:
		var valeur := nombre(source, cle, chemin)
		if valide() and (valeur < 0.0 or valeur > 1.0):
			echouer(chemin + cle, "nombre de 0 à 1 attendu")
		return valeur

	## 0.15.1 : marques de jour, de 0 à MARQUES_MAX lettres parmi LETTRES_MARQUES.
	func marques(source: Dictionary, cle: String, chemin := "") -> String:
		var texte_lu := texte(source, cle, chemin)
		# Même règle que marques_valides() (pas de renvoi au class_name : démarrage sans cache des classes).
		var lettres_admises := texte_lu.length() <= MARQUES_MAX
		for lettre in texte_lu:
			lettres_admises = lettres_admises and LETTRES_MARQUES.contains(lettre)
		if valide() and not lettres_admises:
			echouer(chemin + cle, "de 0 à %d lettres parmi %s attendues" % [MARQUES_MAX, LETTRES_MARQUES])
		return texte_lu

	## 0.15.2 : code d'alarme valide (Protocole.code_alarme_valide ; ici pour le lecteur, sans renvoi au class_name).
	static func _code_alarme_valide(code: String) -> bool:
		var separateur := code.find(":")
		if separateur < 0 or not FENETRES_ALARMES.has(code.substr(0, separateur)):
			return false
		var nom := code.substr(separateur + 1)
		if nom.is_empty() or nom.length() > ALARME_NOM_MAX:
			return false
		for caractere in nom:
			if not "abcdefghijklmnopqrstuvwxyz0123456789_".contains(caractere):
				return false
		return true

	## 0.15.2 : code d'alarme « genre:nom » (code_alarme_valide), obligatoire.
	func code_alarme(source: Dictionary, cle: String, chemin := "") -> String:
		var texte_lu := texte(source, cle, chemin)
		if valide() and not _code_alarme_valide(texte_lu):
			echouer(chemin + cle, _MOTIF_CODE_ALARME)
		return texte_lu

	## 0.15.2 : alarmes acquittées (code → entier), au plus ACQUITTEMENTS_MAX ; nombres sous forme canonique.
	## Commande par groupe (07/11/2026) : groupes d'un navire, groupe → fenêtre qui le tient ("" : vacant).
	func groupes_commande(source: Dictionary, cle: String, chemin := "") -> Dictionary:
		var o := objet(source, cle, chemin)
		var resultat := {}
		if not valide():
			return resultat
		for groupe: Variant in o:
			if str(groupe).is_empty():
				echouer(chemin + cle, "groupe vide")
				return {}
			resultat[str(groupe)] = texte(o, str(groupe), chemin + cle + ".")
		return resultat

	func acquittements(source: Dictionary, cle: String, chemin := "") -> Dictionary:
		var o := objet(source, cle, chemin)
		var resultat := {}
		if not valide():
			return resultat
		if o.size() > ACQUITTEMENTS_MAX:
			echouer(chemin + cle, "au plus %d alarmes attendues" % ACQUITTEMENTS_MAX)
			return resultat
		for code: Variant in o:
			var lieu := chemin + cle + "." + str(code)
			if not _code_alarme_valide(str(code)):
				echouer(lieu, _MOTIF_CODE_ALARME)
				return {}
			var valeur: Variant = o[code]
			if not est_nombre(valeur) or not _entier_valide(float(valeur)):
				echouer(lieu, "entier de 0 à 2⁵³ − 1 attendu")
				return {}
			resultat[code] = nombre_canonique(valeur)
		return resultat

	## 0.15.1 : état complet du pilote (forme canonique).
	func pilote(source: Dictionary, cle: String, chemin := "") -> Dictionary:
		var o := objet(source, cle, chemin)
		var ch := chemin + cle + "."
		var c := {"mode": texte(o, "mode", ch), "cap": nombre(o, "cap", ch), "gain": nombre_positif(o, "gain", ch)}
		c["contre_barre"] = nombre(o, "contre_barre", ch)
		for champ: String in ["limite", "taux_max", "ecart_alarme"]:
			c[champ] = nombre_positif(o, champ, ch)
		c["alarme"] = booleen(o, "alarme", ch) if o.has("alarme") else false
		c["virage"] = booleen(o, "virage", ch) if o.has("virage") else false
		# 0.16.0 : source du cap tenu (chaîne, défaut SOURCES_CAP[0]).
		c["source"] = texte_facultatif(o, "source", SOURCES_CAP[0], ch)
		c["source_absente"] = booleen(o, "source_absente", ch) if o.has("source_absente") else false
		# 0.20.0 : méthode de virage (chaîne, défaut METHODE_TAUX) et rayon (m, nombre positif, défaut).
		c["methode"] = texte_facultatif(o, "methode", METHODE_TAUX, ch)
		c["rayon"] = nombre_positif(o, "rayon", ch) if o.has("rayon") else RAYON_PILOTE_DEFAUT
		return c


## 0.19.0 : demande d'un fichier publié du paquet de la zone.
static func fichier(id: int, chemin: String) -> Dictionary:
	return {"type": FICHIER, "id": id, "chemin": chemin}


## Découpe du flux TCP en lignes (un message par ligne, "\n" final, TAILLE_MAX_LIGNE octets au plus).
class TamponLignes:
	var erreur := ""               # renseignée si une ligne dépasse la taille maximale
	var _octets := PackedByteArray()

	## Ajoute des octets reçus.
	func ajouter(donnees: PackedByteArray) -> void:
		_octets.append_array(donnees)

	## Lignes complètes reçues, sans leur "\n". Une ligne trop longue vide le tampon et renseigne
	## `erreur` : le découpage du flux n'est plus sûr, la session doit être fermée.
	func extraire() -> Array[PackedByteArray]:
		var lignes: Array[PackedByteArray] = []
		var debut := 0
		var fin := _octets.find(10, debut)
		while fin != -1:
			if fin - debut + 1 > TAILLE_MAX_LIGNE:
				return _rejeter(fin - debut + 1)
			lignes.append(_octets.slice(debut, fin))
			debut = fin + 1
			fin = _octets.find(10, debut)
		_octets = _octets.slice(debut)
		if _octets.size() >= TAILLE_MAX_LIGNE:
			return _rejeter(_octets.size())
		return lignes

	## Octets en attente d'une fin de ligne.
	func en_attente() -> int:
		return _octets.size()

	## Oublie tout (nouvelle session).
	func vider() -> void:
		_octets.clear()
		erreur = ""

	func _rejeter(taille: int) -> Array[PackedByteArray]:
		erreur = "ligne TCP de plus de %d octets (au moins %d)" % [TAILLE_MAX_LIGNE, taille]
		_octets.clear()
		return []


# --- Codage -----------------------------------------------------------------------------------

## Nombre JSON fini (les booléens n'en sont pas).
static func est_nombre(valeur: Variant) -> bool:
	return Lecteur.est_nombre(valeur)


## Message → JSON UTF-8 compact, sans fin de ligne ; tableau vide si une valeur n'est pas codable
## (NaN et infinis interdits, comme protocole.encoder).
static func encoder(message: Dictionary) -> PackedByteArray:
	if typeof(message.get("type")) != TYPE_STRING or not _codable(message):
		return PackedByteArray()
	return JSON.stringify(message, "", false, true).to_utf8_buffer()


## Message TCP : JSON suivi de "\n", TAILLE_MAX_LIGNE octets au plus ; tableau vide sinon.
static func encoder_ligne(message: Dictionary) -> PackedByteArray:
	var octets := encoder(message)
	if octets.is_empty() or octets.size() + 1 > TAILLE_MAX_LIGNE:
		return PackedByteArray()
	octets.append(10)
	return octets


## Message UDP : JSON seul, TAILLE_MAX_DATAGRAMME octets au plus ; tableau vide sinon.
static func encoder_datagramme(message: Dictionary) -> PackedByteArray:
	var octets := encoder(message)
	if octets.size() > TAILLE_MAX_DATAGRAMME:
		return PackedByteArray()
	return octets


## Trame (ligne TCP, avec ou sans son "\n", ou datagramme) → message : objet JSON strict (spécification § 4.2,
## règle 1 ; reseau/json_strict.gd) qui a un "type" chaîne. En cas de défaut, le lecteur le consigne et le
## message rendu est vide.
static func decoder(octets: PackedByteArray, lecteur: Lecteur) -> Dictionary:
	var json := JsonStrict.new()
	var donnees: Variant = json.lire(octets, IMBRICATION_MAX)
	if not json.erreur.is_empty():
		lecteur.echouer("JSON", json.erreur)
		return {}
	if typeof(donnees) != TYPE_DICTIONARY:
		lecteur.echouer("message", "un message est un objet JSON")
		return {}
	var message: Dictionary = donnees
	if typeof(message.get("type")) != TYPE_STRING:
		lecteur.echouer("type", "message sans champ « type »")
		return {}
	return message


# --- Messages du client ------------------------------------------------------------------------

## bonjour : premier message de la session (J6a : rôle, navire demandé, rôle de la fenêtre) ;
## 0.13.2 : `sans_navire` envoie navire "" (écran d'accueil : aucun navire avant le choix par le message cabine).
## 0.16.0 : identité de la fenêtre : `poste` (nom du PC, envoyé s'il n'est pas vide) et `numero` (rang de la fenêtre
## sur ce PC, envoyé s'il n'est pas le défaut 1 : le serveur lit les mêmes défauts).
static func bonjour(version: String, role := ROLE_CABINE, navire := "", fenetre := FENETRE_DEFAUT,
		sans_navire := false, poste := "", numero := 1, vue_liee := false, champs := false) -> Dictionary:
	var message := {"type": BONJOUR, "protocole": PROTOCOLE, "client": CLIENT, "version": version, "role": role,
			"fenetre": fenetre}
	if not navire.is_empty():
		message["navire"] = navire
	elif sans_navire:
		message["navire"] = ""
	if not poste.is_empty():
		message["poste"] = poste
	if numero != 1:
		message["numero"] = maxi(numero, 0)
	if vue_liee:
		message["vue_liee"] = true          # 0.17.0 : vue panoramique liée
	if champs:
		message["champs"] = true            # 0.22.0 : messages champs et marees demandés (poste instructeur)
	return message


## J6a, cabine : la session conduit désormais le navire `navire` (attribué à une cabine) ; 0.13.2 : avec le rôle de
## la fenêtre s'il est donné (écran d'accueil).
static func cabine(id: int, navire: String, fenetre := "") -> Dictionary:
	var message := {"type": CABINE, "id": id, "navire": navire}
	if not fenetre.is_empty():
		message["fenetre"] = fenetre
	return message


## 0.16.0 : prise de commande du navire par cette fenêtre ; 07/11/2026 : `groupe`, ce qu'elle prend (GROUPE_*, safran_<nom>) ;
## "" : tout ce qu'elle peut tenir.
static func commande(id: int, navire: String, groupe := "") -> Dictionary:
	if groupe.is_empty():
		return {"type": COMMANDE, "id": id, "navire": navire}
	return {"type": COMMANDE, "id": id, "navire": navire, "groupe": groupe}


## J20 (0.39.0) : réglages de l'émetteur-récepteur du radar ; emetteur (0 : TX A, 1 : TX B), afc (bool), accord (0 à 1,
## commande manuelle) ; null : inchangé ; port_video : port UDP où la fenêtre attend la vidéo (null : PORT_VIDEO_DEFAUT).
static func radar(id: int, navire: String, emission: Variant, portee: Variant, impulsion: Variant, emetteur: Variant = null,
		afc: Variant = null, accord: Variant = null, port_video: Variant = null) -> Dictionary:
	return {"type": REGLAGES_RADAR, "id": id, "navire": navire, "emission": emission, "portee": portee,
			"impulsion": impulsion, "emetteur": emetteur, "afc": afc, "accord": accord, "port_video": port_video}


## 0.16.0 : interrupteur de l'afficheur d'un instrument (INSTRUMENTS) ; 0.31.0 : de sa copie `copie` (appareil ou
## onglet et fenêtre, § 6.5), bornée comme par le serveur.
static func afficheur(id: int, navire: String, instrument: String, marche: bool, copie := "") -> Dictionary:
	return {"type": AFFICHEUR, "id": id, "navire": navire, "instrument": instrument, "marche": marche,
			"copie": copie.left(LONGUEUR_COPIE)}


## 0.16.0 : transpondeur AIS (en_service : bool ou null ; statut : entier de 0 à STATUT_AIS_MAX ou null).
## 0.20.0 (J11b) : `voyage` : données de voyage réglées au moniteur FA-170 (clés destination : String, tirant : float,
## eta : String « MMJJhhmm », personnes : int ; absentes : inchangées).
static func ais(id: int, navire: String, en_service: Variant, statut: Variant, voyage := {}) -> Dictionary:
	var message := {"type": AIS, "id": id, "navire": navire}
	if en_service != null:
		message["en_service"] = bool(en_service)
	if statut != null:
		message["statut"] = int(statut)
	for cle: String in ["destination", "tirant", "eta", "personnes"]:
		if voyage.has(cle) and voyage[cle] != null:
			message[cle] = voyage[cle]
	return message


## 0.16.0, instructeur : heure d'éclairage (ISO 8601 avec fuseau ; "" : retour à l'heure de l'exercice), fondu en s.
static func eclairage(id: int, heure: String, transition := TRANSITION_ECLAIRAGE_DEFAUT) -> Dictionary:
	return {"type": ECLAIRAGE, "id": id, "heure": null if heure.is_empty() else heure, "transition": transition}


## J7 : feux de navigation (nom du feu → 0 ou 1).
static func feux(id: int, navire: String, valeurs: Dictionary) -> Dictionary:
	return {"type": FEUX, "id": id, "navire": navire, "feux": valeurs}


## 0.15.1 : marques de jour (lettres de haut en bas ; "" : aucune).
static func marques(id: int, navire: String, lettres: String) -> Dictionary:
	return {"type": MARQUES, "id": id, "navire": navire, "marques": lettres}


## 0.15.1 : réglages du pilote automatique (clés parmi CHAMPS_PILOTE ; absentes : inchangées).
static func pilote(id: int, navire: String, reglages: Dictionary) -> Dictionary:
	var message := {"type": PILOTE, "id": id, "navire": navire}
	for cle: String in reglages:
		message[cle] = reglages[cle]
	return message


## J7 : signal sonore (motif : durées alternées son, silence… en s ; sans motif : sifflet tenu, debut ou fin).
static func signal_sonore(id: int, navire: String, action: String, motif := PackedFloat64Array()) -> Dictionary:
	var message := {"type": SIGNAL, "id": id, "navire": navire, "action": action}
	if action == ACTION_MOTIF:
		message["motif"] = Array(motif)
	return message


## J7 : point de vue de la vue extérieure (poste "" et nombres NAN : inchangés).
static func vue(id: int, navire: String, poste := "", azimut := NAN, site := NAN, champ := NAN,
		recul := NAN) -> Dictionary:
	var message := {"type": VUE, "id": id, "navire": navire}
	if not poste.is_empty():
		message["poste"] = poste
	if not is_nan(azimut):
		message["azimut"] = azimut
	if not is_nan(site):
		message["site"] = site
	if not is_nan(champ):
		message["champ"] = champ
	if not is_nan(recul):
		message["recul"] = recul
	return message


## J7 : rôles d'une fenêtre : un rôle, ou plusieurs rôles d'onglets séparés par SEPARATEUR_FENETRES ; un rôle répété
## ne compte qu'une fois (ordre gardé).
static func roles_fenetre(fenetre_cabine: String) -> PackedStringArray:
	var roles := PackedStringArray()
	for role_fenetre in fenetre_cabine.split(SEPARATEUR_FENETRES):
		if not roles.has(role_fenetre):
			roles.append(role_fenetre)
	return roles


## J7 : motif du refus d'un regroupement de rôles ("" s'il est admis) : seuls FENETRES_ONGLETS se regroupent.
static func motif_fenetre(fenetre_cabine: String) -> String:
	var roles := roles_fenetre(fenetre_cabine)
	if roles.size() <= 1:
		return ""
	for role_fenetre in roles:
		if not FENETRES_ONGLETS.has(role_fenetre):
			return "rôle de fenêtre « %s » refusé : seuls %s se regroupent dans une fenêtre (onglets)" % [
					fenetre_cabine, ", ".join(FENETRES_ONGLETS)]
	return ""


## J7 : vrai si l'un des rôles de la fenêtre est parmi `admises`.
static func fenetre_admise(fenetre_cabine: String, admises: Array[String]) -> bool:
	for role_fenetre in roles_fenetre(fenetre_cabine):
		if admises.has(role_fenetre):
			return true
	return false


## 0.13.2, instructeur : demande l'arrêt du serveur.
static func arret_serveur(id: int) -> Dictionary:
	return {"type": ARRET_SERVEUR, "id": id}


## J6a, instructeur : préparation de l'exercice (objet de salle.preparation ; navires par lat et lon, ou n et e).
static func preparation(id: int, contenu: Dictionary) -> Dictionary:
	return {"type": PREPARATION, "id": id, "preparation": contenu}


## J6a, instructeur : lancer ou arrêter l'exercice (ACTIONS_EXERCICE).
static func exercice(id: int, action: String) -> Dictionary:
	return {"type": EXERCICE, "id": id, "action": action}


## J6a, instructeur : libérer un navire figé.
static func liberer(id: int, navire: String) -> Dictionary:
	return {"type": LIBERER, "id": id, "navire": navire}


## 0.15.2, instructeur : déplacer un navire (exercice en pause ou en préparation) : position (n, e, m, plan de calcul),
## cap vrai (rad), vitesse fond (m/s, 0 par défaut).
static func deplacer(id: int, navire: String, n: float, e: float, cap: float, vitesse := 0.0) -> Dictionary:
	return {"type": DEPLACER, "id": id, "navire": navire, "n": n, "e": e, "cap": cap, "vitesse": vitesse}


## 0.18.0 (J10), instructeur : ajouter un PNJ (`navire_ou_nom` : dictionnaire {nom, modele, titre, n, e, cap,
## vitesse, livree, route, statut}, envoyé tel quel) ou en retirer un (`navire_ou_nom` : son nom) ; 0.26.0 : changer sa
## livrée en place (`navire_ou_nom` : son nom ; `livree` : "", une livrée du modèle ou LIVREE_HASARD).
static func pnj(id: int, action: String, navire_ou_nom: Variant, livree := "") -> Dictionary:
	var message := {"type": PNJ, "id": id, "action": action}
	if action == ACTION_AJOUTER:
		message["navire"] = navire_ou_nom
	else:
		message["nom"] = str(navire_ou_nom)
	if action == ACTION_LIVREE:
		message["livree"] = livree
	return message


## 0.18.0 (J10), instructeur : route d'un PNJ (forme canonique), ou null : sans route.
static func route(id: int, navire: String, route_ou_null: Variant) -> Dictionary:
	return {"type": ROUTE, "id": id, "navire": navire, "route": route_ou_null}


## J6a, instructeur : charger un scénario de la bibliothèque, ou y enregistrer la préparation (ACTIONS_SCENARIO).
static func scenario(id: int, action: String, nom: String, titre := "", remplacer := false) -> Dictionary:
	return {"type": SCENARIO, "id": id, "action": action, "nom": nom, "titre": titre, "remplacer": remplacer}


## ordres : seules les commandes présentes changent (valeurs SI : barre en rad, régimes en tr/s, propulseurs en
## fraction de −1 à +1).
static func ordres(id: int, navire: String, valeurs: Dictionary) -> Dictionary:
	return {"type": ORDRES, "id": id, "navire": navire, "ordres": valeurs}


## simulation : pause et accélération, champs facultatifs (null : absent du message).
static func simulation(id: int, pause: Variant, acceleration: Variant) -> Dictionary:
	var message := {"type": SIMULATION, "id": id}
	if pause != null:
		message["pause"] = bool(pause)
	if acceleration != null:
		message["acceleration"] = float(acceleration)
	return message


## environnement : vent et courant uniformes de l'exercice (vitesses en m/s, directions vraies en rad, le vent
## d'où il vient, le courant vers où il porte) ; null pour ne pas changer l'un des deux ; visibilité (J12a, m), NAN
## pour ne pas la changer (au moins un des trois présent).
static func environnement(id: int, vent: Fluide, courant: Fluide, visibilite := NAN, nuages := NAN,
		pluie := NAN, rafales := NAN, maree := {}, portes_forcees = null) -> Dictionary:
	var message := {"type": ENVIRONNEMENT, "id": id}
	if vent != null:
		message["vent"] = vent.message()
	if courant != null:
		message["courant"] = courant.message()
	if not is_nan(visibilite):
		message["visibilite"] = visibilite
	# 0.15.1 : météo visuelle (NAN : inchangée).
	if not is_nan(nuages):
		message["nuages"] = nuages
	if not is_nan(pluie):
		message["pluie"] = pluie
	# 0.22.0 : facteur de rafale (NAN : inchangé ; borné par le serveur).
	if not is_nan(rafales):
		message["rafales"] = rafales
	# Marée du monde, objet facultatif au niveau du message : {coefficient (20 à 120), pm (ISO 8601 : une PM du port de référence)}.
	if not maree.is_empty():
		message["maree"] = maree
	# 0.29.0 : jeu complet des portes d'écluse forcées fermées (Array d'id ; [] lève tout ; null : inchangé).
	if portes_forcees != null:
		message["portes_forcees"] = portes_forcees
	return message


## 0.22.0 (J12), instructeur : zones d'environnement, le jeu complet (chaque zone sous la forme du message zones :
## {nom, points [[lat, lon]…], vent, courant (vecteurs ou null), visibilite, rafales (nombres ou null), bordure}) ;
## [] : aucune zone.
static func zones(id: int, liste: Array) -> Dictionary:
	return {"type": ZONES, "id": id, "zones": liste}


## au_revoir : fin de session demandée par le client.
static func au_revoir() -> Dictionary:
	return {"type": AU_REVOIR}


## abonnement : datagramme UDP qui porte le jeton de session.
static func abonnement(session: String) -> Dictionary:
	return {"type": ABONNEMENT, "session": session}


# --- Lecture : forme canonique (spécification § 4 à 7) ------------------------------------------

## Trame → forme canonique du message (pendant de protocole.lire_message), ou {} avec le défaut consigné dans le
## lecteur. La trame est la ligne TCP (sa fin de ligne finale admise) ou le datagramme, en UTF-8.
static func lire_message(octets: PackedByteArray, l: Lecteur) -> Dictionary:
	var message := decoder(octets, l)
	if not l.valide():
		return {}
	var nature: String = message["type"]
	# Taille sans la fin de ligne finale ("\n", ou "\r\n" comme le compte protocole.lire_message).
	var taille := octets.size()
	if taille > 0 and octets[taille - 1] == 10:
		taille -= 2 if taille > 1 and octets[taille - 2] == 13 else 1
	var udp := TYPES_UDP.has(nature)
	var maximum := TAILLE_MAX_DATAGRAMME if udp else TAILLE_MAX_LIGNE - 1
	if (udp or TYPES_CLIENT_TCP.has(nature) or TYPES_SERVEUR_TCP.has(nature)) and taille > maximum:
		l.echouer("trame", "%d octets pour un message %s (au plus %d)" % [taille, "UDP" if udp else "TCP", maximum])
		return {}
	var canonique := forme_canonique(message, l)
	return canonique if l.valide() else {}


## Message décodé (objet JSON qui a un "type" chaîne) → forme canonique selon son type, ou {} avec le défaut
## consigné ; un type inconnu est un défaut.
static func forme_canonique(m: Dictionary, l: Lecteur) -> Dictionary:
	var resultat := {}
	match str(m.get("type")):
		BONJOUR:
			resultat = _canonique_bonjour(m, l)
		ORDRES:
			resultat = _canonique_ordres(m, l)
		SIMULATION:
			resultat = _canonique_simulation(m, l)
		ENVIRONNEMENT:
			resultat = _canonique_environnement(m, l)
		AU_REVOIR:
			resultat = {"type": AU_REVOIR}
		BIENVENUE:
			resultat = _canonique_bienvenue(m, l)
		REFUS:
			resultat = {"type": REFUS, "message": l.texte_facultatif(m, "message", "")}
		ZONE:
			resultat = _canonique_zone(m, l)
		NAVIRES:
			resultat = _canonique_navires(m, l)
		ACCUSE:
			resultat = _canonique_accuse(m, l)
		ERREUR:
			resultat = {"type": ERREUR, "id": l.entier_ou_null_facultatif(m, "id"), "message": l.texte(m, "message")}
		FIN:
			resultat = {"type": FIN, "message": l.texte_facultatif(m, "message", "")}
		ABONNEMENT:
			resultat = {"type": ABONNEMENT, "session": l.texte(m, "session")}
		ETAT:
			resultat = _canonique_etat(m, l)
		MONDE:
			resultat = _canonique_monde(m, l)
		INSTRUMENTS_FLUX:
			resultat = _canonique_instruments(m, l)
		COMMANDE:
			resultat = {"type": COMMANDE, "id": l.entier_ou_null_facultatif(m, "id"),
					"navire": _texte_non_vide(m, "navire", l), "groupe": l.texte_facultatif(m, "groupe", "")}
		ETAT_COMMANDE:
			resultat = {"type": ETAT_COMMANDE, "navire": _texte_non_vide(m, "navire", l),
					"groupes": l.groupes_commande(m, "groupes")}
		FICHIER:
			resultat = {"type": FICHIER, "id": l.entier_ou_null_facultatif(m, "id"),
					"chemin": _texte_non_vide(m, "chemin", l)}
		FICHIER_MORCEAU:
			resultat = _canonique_morceau(m, l)
		AFFICHEUR:
			resultat = {"type": AFFICHEUR, "id": l.entier_ou_null_facultatif(m, "id"),
					"navire": _texte_non_vide(m, "navire", l), "instrument": l.texte(m, "instrument"),
					"marche": l.booleen(m, "marche"), "copie": l.texte_facultatif(m, "copie", "")}
		AIS:
			var id_ais: Variant = l.entier_ou_null_facultatif(m, "id")
			var navire_ais := _texte_non_vide(m, "navire", l)
			var en_service: Variant = l.booleen_ou_null_facultatif(m, "en_service")
			var statut: Variant = l.entier_ou_null_facultatif(m, "statut")
			# 0.20.0 (J11b) : données de voyage (null : inchangées).
			var destination: Variant = _texte_ou_null(m, "destination", l)
			var tirant: Variant = l.nombre_ou_null_facultatif(m, "tirant")
			var eta: Variant = _texte_ou_null(m, "eta", l)
			var personnes: Variant = l.entier_ou_null_facultatif(m, "personnes")
			if l.valide() and en_service == null and statut == null and destination == null and tirant == null \
					and eta == null and personnes == null:
				l.echouer("ais", "ni « en_service » ni « statut » ni données de voyage")
			resultat = {"type": AIS, "id": id_ais, "navire": navire_ais, "en_service": en_service, "statut": statut,
					"destination": destination, "tirant": tirant, "eta": eta, "personnes": personnes}
		REGLAGES_RADAR:
			var id_radar: Variant = l.entier_ou_null_facultatif(m, "id")
			var navire_radar := _texte_non_vide(m, "navire", l)
			var reglages := {"emission": l.booleen_ou_null_facultatif(m, "emission"),
					"portee": l.nombre_ou_null_facultatif(m, "portee"),
					"impulsion": l.nombre_ou_null_facultatif(m, "impulsion"),
					"emetteur": l.entier_ou_null_facultatif(m, "emetteur"), "afc": l.booleen_ou_null_facultatif(m, "afc"),
					"accord": l.nombre_ou_null_facultatif(m, "accord")}
			var port_video: Variant = l.entier_ou_null_facultatif(m, "port_video")
			if l.valide() and reglages["accord"] != null and (reglages["accord"] < 0.0 or reglages["accord"] > 1.0):
				l.echouer("accord", "nombre de 0 à 1 attendu")
			if l.valide() and port_video != null and (port_video < 1.0 or port_video > 65535.0):
				l.echouer("port_video", "port de 1 à 65535 attendu")
			# port_video seul ne suffit pas (comme Python).
			if l.valide() and reglages.values().all(func(v: Variant) -> bool: return v == null):
				l.echouer("radar", "ni « emission » ni « portee » ni « impulsion » ni « emetteur » ni « afc » ni « accord »")
			resultat = {"type": REGLAGES_RADAR, "id": id_radar, "navire": navire_radar, "port_video": port_video}
			resultat.merge(reglages)
		ECLAIRAGE:
			var id_eclairage: Variant = l.entier_ou_null_facultatif(m, "id")
			var heure: Variant = _texte_ou_null(m, "heure", l)
			resultat = {"type": ECLAIRAGE, "id": id_eclairage, "heure": heure,
					"transition": _non_negatif_facultatif(m, "transition", TRANSITION_ECLAIRAGE_DEFAUT, "", l)}
		CABINE:
			resultat = {"type": CABINE, "id": l.entier_ou_null_facultatif(m, "id"),
					"navire": _texte_non_vide(m, "navire", l), "fenetre": _texte_ou_null(m, "fenetre", l)}
		ARRET_SERVEUR:
			resultat = {"type": ARRET_SERVEUR, "id": l.entier_ou_null_facultatif(m, "id")}
		PREPARATION:
			var id_preparation: Variant = l.entier_ou_null_facultatif(m, "id")
			resultat = {"type": PREPARATION, "id": id_preparation,
					"preparation": _canonique_preparation(l.objet(m, "preparation"), "preparation.", false, l)}
		EXERCICE:
			resultat = {"type": EXERCICE, "id": l.entier_ou_null_facultatif(m, "id"), "action": l.texte(m, "action")}
		LIBERER:
			resultat = {"type": LIBERER, "id": l.entier_ou_null_facultatif(m, "id"),
					"navire": _texte_non_vide(m, "navire", l)}
		DEPLACER:
			var id_deplacer: Variant = l.entier_ou_null_facultatif(m, "id")
			var navire_deplace := _texte_non_vide(m, "navire", l)
			var vitesse_deplacee := l.nombre(m, "vitesse") if m.has("vitesse") else 0.0
			if l.valide() and vitesse_deplacee < 0.0:
				l.echouer("vitesse", "nombre ≥ 0 attendu")
			resultat = {"type": DEPLACER, "id": id_deplacer, "navire": navire_deplace, "n": l.nombre(m, "n"),
					"e": l.nombre(m, "e"), "cap": l.nombre(m, "cap"), "vitesse": vitesse_deplacee}
		SCENARIO:
			resultat = _canonique_scenario(m, l)
		SALLE:
			resultat = _canonique_salle(m, l)
		FEUX:
			var id_feux: Variant = l.entier_ou_null_facultatif(m, "id")
			var navire_feux := _texte_non_vide(m, "navire", l)
			var valeurs := l.objet(m, "feux")
			if l.valide() and valeurs.is_empty():
				l.echouer("feux", "objet non vide attendu")
			resultat = {"type": FEUX, "id": id_feux, "navire": navire_feux, "feux": _table_nombres(valeurs, "feux.", l)}
		SIGNAL:
			resultat = {"type": SIGNAL, "id": l.entier_ou_null_facultatif(m, "id"),
					"navire": _texte_non_vide(m, "navire", l), "action": l.texte(m, "action"),
					"motif": _positifs_facultatifs(m, "motif", l)}
		VUE:
			resultat = _canonique_vue(m, l)
		MARQUES:
			resultat = {"type": MARQUES, "id": l.entier_ou_null_facultatif(m, "id"),
					"navire": _texte_non_vide(m, "navire", l), "marques": l.marques(m, "marques")}
		PILOTE:
			resultat = _canonique_pilote(m, l)
		ETAT_PILOTE:
			resultat = {"type": ETAT_PILOTE, "navire": _texte_non_vide(m, "navire", l), "pilote": l.pilote(m, "pilote")}
		ACQUITTER:
			resultat = {"type": ACQUITTER, "id": l.entier_ou_null_facultatif(m, "id"),
					"navire": _texte_non_vide(m, "navire", l), "alarme": l.code_alarme(m, "alarme")}
		ETAT_ACQUITTEMENTS:
			resultat = {"type": ETAT_ACQUITTEMENTS, "navire": _texte_non_vide(m, "navire", l),
					"acquittements": l.acquittements(m, "acquittements")}
		ECRAN:
			resultat = _canonique_ecran(m, l)
		AFFECTATION:
			resultat = _canonique_affectation(m, l)
		CONFIGURATEUR:
			resultat = _canonique_configurateur(m, l)
		CABINES:
			resultat = _canonique_cabines(m, l)
		PNJ:
			resultat = _canonique_pnj(m, l)
		ROUTE:
			var id_route: Variant = l.entier_ou_null_facultatif(m, "id")
			var navire_route := _texte_non_vide(m, "navire", l)
			if l.valide() and not m.has("route"):
				l.echouer("route", "champ absent")
			resultat = {"type": ROUTE, "id": id_route, "navire": navire_route, "route": _route_ou_null(m, "route", "", l)}
		ZONES:
			resultat = {"type": ZONES, "id": l.entier_ou_null_facultatif(m, "id"),
					"zones": _zones_environnement(m, "zones", "", true, l)}
		CHAMPS:
			resultat = _canonique_champs(m, l)
		MAREES:
			resultat = _canonique_marees(m, l)
		EFFORTS:
			resultat = _canonique_efforts(m, l)
		SON:
			resultat = {"type": SON, "navire": _texte_non_vide(m, "navire", l), "action": l.texte(m, "action"),
					"motif": _positifs_facultatifs(m, "motif", l), "n": l.nombre(m, "n"), "e": l.nombre(m, "e"),
					"frequence": l.nombre_positif(m, "frequence"), "portee": l.nombre_positif(m, "portee"),
					"heure": l.nombre(m, "heure")}
		_:
			l.echouer("type", "type de message inconnu : « %s »" % str(m.get("type")))
	return resultat if l.valide() else {}


# --- 0.22.0 (J12) : environnement : zones de l'instructeur, champs, marées ------------------------------------------

## Zones d'environnement (tableau obligatoire `cle` de `o`) sous leur forme canonique ; `message` vrai (message zones) :
## au plus ZONES_MAX zones, noms distincts (preparation.zones et accuse.zones ne le vérifient pas, comme Python).
static func _zones_environnement(o: Dictionary, cle: String, chemin: String, message: bool, l: Lecteur) -> Array:
	var resultat := []
	var elements := l.tableau(o, cle, chemin)
	for i in elements.size():
		var element := l.element_objet(elements, i, chemin + cle)
		if not l.valide():
			return []
		resultat.append(_canonique_zone_environnement(element, "%s%s[%d]." % [chemin, cle, i], l))
		if not l.valide():
			return []
	if message and l.valide():
		if resultat.size() > ZONES_MAX:
			l.echouer(chemin + cle, "au plus %d zones" % ZONES_MAX)
		var noms := {}
		for zone: Dictionary in resultat:
			noms[zone["nom"]] = true
		if l.valide() and noms.size() != resultat.size():
			l.echouer(chemin + cle, "noms de zones en double")
	return resultat if l.valide() else []


## Zone d'environnement : {nom (non vide), points (3 à ZONE_POINTS_MAX sommets [lat, lon] WGS84), vent, courant
## (vecteurs ou null), visibilite (> 0 ou null), rafales (RAFALES_MIN à RAFALES_MAX ou null), bordure (0 à
## BORDURE_ZONE_MAX, défaut BORDURE_ZONE_DEFAUT)} ; au moins un réglage.
static func _canonique_zone_environnement(o: Dictionary, ch: String, l: Lecteur) -> Dictionary:
	var c := {"nom": _texte_non_vide(o, "nom", l, ch)}
	var points := []
	var elements := l.tableau(o, "points", ch)
	if l.valide() and elements.size() < 3:
		l.echouer(ch + "points", "au moins 3 élément(s) attendu(s)")
	for i in elements.size():
		if not l.valide():
			break
		var lieu := "%spoints[%d]" % [ch, i]
		var point: Variant = elements[i]
		if typeof(point) != TYPE_ARRAY or (point as Array).size() != 2 or not est_nombre(point[0]) \
				or not est_nombre(point[1]):
			l.echouer(lieu, "tableau de 2 nombres attendu")
			break
		var lat := Lecteur.nombre_canonique(point[0])
		var lon := Lecteur.nombre_canonique(point[1])
		if lat < -90.0 or lat > 90.0:
			l.echouer(lieu, "latitude de −90 à 90 attendue")
		elif lon < -180.0 or lon > 180.0:
			l.echouer(lieu, "longitude de −180 à 180 attendue")
		points.append([lat, lon])
	c["points"] = points
	c["vent"] = l.vecteur_ou_null_facultatif(o, "vent", ch) if l.valide() else null
	c["courant"] = l.vecteur_ou_null_facultatif(o, "courant", ch) if l.valide() else null
	c["visibilite"] = l.nombre_ou_null_facultatif(o, "visibilite", ch) if l.valide() else null
	if l.valide() and c["visibilite"] != null and float(c["visibilite"]) <= 0.0:
		l.echouer(ch + "visibilite", "nombre > 0 attendu")
	c["rafales"] = null
	if l.valide() and o.get("rafales") != null:
		c["rafales"] = l.rafales(o, "rafales", ch)
	c["bordure"] = _non_negatif_facultatif(o, "bordure", BORDURE_ZONE_DEFAUT, ch, l)
	if l.valide() and points.size() > ZONE_POINTS_MAX:
		l.echouer(ch + "points", "au plus %d sommets" % ZONE_POINTS_MAX)
	if l.valide() and c["vent"] == null and c["courant"] == null and c["visibilite"] == null and c["rafales"] == null:
		l.echouer(ch.trim_suffix("."), "ni « vent » ni « courant » ni « visibilite » ni « rafales »")
	if l.valide() and float(c["bordure"]) > BORDURE_ZONE_MAX:
		l.echouer(ch + "bordure", "de 0 à %s m attendue" % BORDURE_ZONE_MAX)
	return c


## Tableau facultatif (défaut []) d'entiers relatifs (−ENTIER_MAX à ENTIER_MAX), en flottants.
static func _entiers_relatifs(o: Dictionary, cle: String, chemin: String, obligatoire: bool, l: Lecteur) -> Array:
	var resultat := []
	if not l.valide() or (not obligatoire and not o.has(cle)):
		return resultat
	var elements := l.tableau(o, cle, chemin)
	for i in elements.size():
		var valeur: Variant = elements[i]
		if not est_nombre(valeur) or float(valeur) != floorf(float(valeur)) \
				or absf(float(valeur)) > float(ENTIER_MAX):
			l.echouer("%s%s[%d]" % [chemin, cle, i], "entier de −%d à %d attendu" % [ENTIER_MAX, ENTIER_MAX])
			return []
		resultat.append(Lecteur.nombre_canonique(valeur))
	return resultat


## Latitude (nombre de −90 à 90), obligatoire.
static func _latitude(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> float:
	var valeur := l.nombre(o, cle, chemin)
	if l.valide() and (valeur < -90.0 or valeur > 90.0):
		l.echouer(chemin + cle, "latitude de −90 à 90 attendue")
	return valeur


## Message champs (serveur, vérité) : grille, courant et vent (2 entiers par case), marée (1 par case), coefficient,
## ports, navires (grandeurs locales, efforts par module), sources, zones en vigueur (forme du message zones).
## Efforts par module d'un navire (champs.navires[].efforts, efforts.navires[].efforts) : module → [X, Y, N].
static func _efforts_par_module(o: Dictionary, ch: String, l: Lecteur) -> Dictionary:
	var efforts := {}
	if l.valide() and o.has("efforts"):
		var e := l.objet(o, "efforts", ch)
		for module: Variant in e:
			if not l.valide():
				break
			var lieu := "%sefforts.%s" % [ch, module]
			if typeof(e[module]) != TYPE_ARRAY:
				l.echouer(lieu, "tableau attendu")
				break
			var valeurs := []
			for j in (e[module] as Array).size():
				var valeur: Variant = e[module][j]
				if not est_nombre(valeur):
					l.echouer("%s[%d]" % [lieu, j], "nombre fini attendu")
					break
				valeurs.append(Lecteur.nombre_canonique(valeur))
			efforts[module] = valeurs
	return efforts


## 0.31.0 : efforts par module de chaque navire (mode labo).
static func _canonique_efforts(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": EFFORTS, "pas": float(l.entier(m, "pas")), "heure": l.nombre(m, "heure")}
	c["navires"] = _objets_facultatifs(m, "navires", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			return {"nom": l.texte(o, "nom", ch), "efforts": _efforts_par_module(o, ch, l)})
	return c


## 0.31.0 : efforts → forme canonique ; défaut consigné dans le lecteur ({} alors).
static func lire_efforts(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := _canonique_efforts(m, l)
	return c if l.valide() else {}


static func _canonique_champs(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": CHAMPS, "pas": float(l.entier(m, "pas")), "heure": l.nombre(m, "heure"),
			"utc": l.texte_facultatif(m, "utc", "")}
	var g := l.objet(m, "grille")
	var chg := "grille."
	c["grille"] = {"n_min": l.nombre(g, "n_min", chg), "e_min": l.nombre(g, "e_min", chg),
			"pas": l.nombre_positif(g, "pas", chg), "lignes": float(l.entier(g, "lignes", chg)),
			"colonnes": float(l.entier(g, "colonnes", chg))}
	for cle: String in ["courant", "vent", "maree"]:
		c[cle] = _entiers_relatifs(m, cle, "", false, l)
	c["coefficient"] = l.nombre_ou_null_facultatif(m, "coefficient")
	c["pm"] = l.texte_facultatif(m, "pm", "")      # instant (ISO 8601) de la pleine mer réglée au port de référence
	c["ports"] = _objets_facultatifs(m, "ports", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			return {"nom": l.texte(o, "nom", ch), "lat": _latitude(o, "lat", ch, l), "lon": l.nombre(o, "lon", ch),
					"hauteur": l.nombre(o, "hauteur", ch),
					"montante": l.booleen(o, "montante", ch) if o.has("montante") else true})
	c["navires"] = _objets_facultatifs(m, "navires", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			var nv := {"nom": l.texte(o, "nom", ch), "courant": l.vecteur_ou_null_facultatif(o, "courant", ch),
					"vent": l.vecteur_ou_null_facultatif(o, "vent", ch),
					"rafale": l.nombre_ou_null_facultatif(o, "rafale", ch),
					"maree": l.nombre_ou_null_facultatif(o, "maree", ch),
					"visibilite": l.nombre_ou_null_facultatif(o, "visibilite", ch),
					"masse_volumique": l.nombre_ou_null_facultatif(o, "masse_volumique", ch)}
			if l.valide() and nv["visibilite"] != null and float(nv["visibilite"]) <= 0.0:
				l.echouer(ch + "visibilite", "nombre > 0 attendu")
			nv["efforts"] = _efforts_par_module(o, ch, l)
			return nv)
	c["sources"] = l.textes(m, "sources") if m.has("sources") else []
	c["zones"] = _zones_environnement(m, "zones", "", false, l) if m.has("zones") else []
	if m.has("portes"):    # facultatif, absent sans portes : {id, nom, ouverte, segment [[n, e], [n, e]]} (m, Lambert)
		c["portes"] = _objets_facultatifs(m, "portes", "", l, func(o: Dictionary, ch: String) -> Dictionary:
				var pts := []
				var seg := l.tableau(o, "segment", ch)
				if l.valide() and seg.size() != 2:
					l.echouer(ch + "segment", "deux points attendus")
				for i in seg.size() if l.valide() else 0:
					var xy: Variant = seg[i]
					if typeof(xy) != TYPE_ARRAY or (xy as Array).size() != 2 or not est_nombre(xy[0]) or not est_nombre(xy[1]):
						l.echouer("%ssegment[%d]" % [ch, i], "point [n, e] attendu")
						break
					pts.append([Lecteur.nombre_canonique(xy[0]), Lecteur.nombre_canonique(xy[1])])
				return {"id": l.texte(o, "id", ch), "nom": l.texte(o, "nom", ch),
						"ouverte": l.booleen(o, "ouverte", ch), "segment": pts,
						# 0.29.0 : forcée fermée par l'instructeur (absent = faux)
						"forcee": l.booleen(o, "forcee", ch) if o.has("forcee") else false})
	if l.valide():
		var cases := int(c["grille"]["lignes"]) * int(c["grille"]["colonnes"])
		for cle: String in ["courant", "vent", "maree"]:
			var par_case := 1 if cle == "maree" else 2
			if not (c[cle] as Array).is_empty() and (c[cle] as Array).size() != par_case * cases:
				l.echouer(cle, "%d nombres attendus (grille de %d cases)" % [par_case * cases, cases])
				break
	return c


## Message marees (serveur) : courbes de marée des ports (hauteurs en cm au-dessus du ZH du port), pleines et basses
## mers, coefficients.
static func _canonique_marees(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": MAREES, "heure_debut": l.nombre(m, "heure_debut"), "pas": l.nombre_positif(m, "pas")}
	if l.valide() and not m.has("ports"):
		l.echouer("ports", "champ absent")
	c["ports"] = _objets_facultatifs(m, "ports", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			var port := {"nom": l.texte(o, "nom", ch), "lat": _latitude(o, "lat", ch, l), "lon": l.nombre(o, "lon", ch),
					"zh_ign69": l.nombre_ou_null_facultatif(o, "zh_ign69", ch),
					"hauteurs": _entiers_relatifs(o, "hauteurs", ch, true, l)}
			port["extremes"] = _objets_facultatifs(o, "extremes", ch, l,
					func(x: Dictionary, chx: String) -> Dictionary:
						return {"heure": l.nombre(x, "heure", chx), "hauteur": l.nombre(x, "hauteur", chx),
								"pleine": l.booleen(x, "pleine", chx)})
			return port)
	c["coefficients"] = _objets_facultatifs(m, "coefficients", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			return {"heure": l.nombre(o, "heure", ch), "coefficient": l.nombre(o, "coefficient", ch)})
	c["port_coefficient"] = l.texte_facultatif(m, "port_coefficient", "")
	c["sources"] = l.textes(m, "sources") if m.has("sources") else []
	return c


## 0.22.0 : champs → forme canonique (zones comprises) ; défaut consigné dans le lecteur ({} alors).
static func lire_champs(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := _canonique_champs(m, l)
	return c if l.valide() else {}


## 0.22.0 : marees → forme canonique ; défaut consigné dans le lecteur ({} alors).
static func lire_marees(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := _canonique_marees(m, l)
	return c if l.valide() else {}


## 0.22.0 : courant (ou vent) d'une case (i, j) d'un message champs canonique : [composante vers le Nord vrai,
## composante vers l'Est vrai] en m/s (le courant est publié en cm/s, le vent en dm/s, « vers où va le fluide ») ;
## [] si la grille ne le porte pas.
static func champ_case(champs_lus: Dictionary, cle: String, i: int, j: int) -> PackedFloat64Array:
	var valeurs: Array = champs_lus.get(cle, [])
	var colonnes := int(champs_lus["grille"]["colonnes"])
	var k := 2 * (i * colonnes + j)
	if valeurs.is_empty() or k + 1 >= valeurs.size() or i < 0 or j < 0 or j >= colonnes:
		return PackedFloat64Array()
	var echelle := 0.01 if cle == "courant" else 0.1
	return PackedFloat64Array([float(valeurs[k]) * echelle, float(valeurs[k + 1]) * echelle])


# --- 0.17.0 (J9b) : écrans de cabine et configurateur ---------------------------------------------------------------

## Entier facultatif (défaut `defaut`), en flottant.
static func _entier_facultatif(o: Dictionary, cle: String, defaut: float, chemin: String, l: Lecteur) -> float:
	return float(l.entier(o, cle, chemin)) if o.has(cle) else defaut


## 0.31.0 : capteur attribué à une place (GPS ou gyro), l'un de NUMEROS_CAPTEUR (défaut 1), en flottant.
static func _numero_capteur(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> float:
	var numero := _entier_facultatif(o, cle, 1.0, chemin, l)
	if l.valide() and not NUMEROS_CAPTEUR.has(int(numero)):
		l.echouer(chemin + cle, "l'un de 1, 2 attendu")
	return numero



## 0.31.0 : tableau d'entiers facultatif (défaut []), en flottants.
static func _entiers_facultatifs(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> Array:
	var resultat := []
	if not o.has(cle) or not l.valide():
		return resultat
	var elements := l.tableau(o, cle, chemin)
	for i in elements.size():
		if not Lecteur.est_nombre(elements[i]) or not Lecteur._entier_valide(float(elements[i])):
			l.echouer("%s%s[%d]" % [chemin, cle, i], "entier de 0 à 2⁵³ − 1 attendu")
			return []
		resultat.append(float(elements[i]))
	return resultat


## Nombre facultatif (défaut `defaut`).
static func _nombre_facultatif(o: Dictionary, cle: String, defaut: float, chemin: String, l: Lecteur) -> float:
	return l.nombre(o, cle, chemin) if o.has(cle) else defaut


## Booléen facultatif (défaut `defaut`).
static func _booleen_facultatif(o: Dictionary, cle: String, defaut: bool, chemin: String, l: Lecteur) -> bool:
	return l.booleen(o, cle, chemin) if o.has(cle) else defaut


## Vue d'un écran {azimut, gauche, droite, bas, haut} (gauche < droite, bas < haut).
static func _canonique_vue_ecran(o: Dictionary, chemin: String, l: Lecteur) -> Dictionary:
	var v := {}
	for cle: String in ["azimut", "gauche", "droite", "bas", "haut"]:
		v[cle] = l.nombre(o, cle, chemin)
	if l.valide() and not (v["gauche"] < v["droite"] and v["bas"] < v["haut"]):
		l.echouer(chemin.trim_suffix("."), "bords attendus dans l'ordre : gauche < droite, bas < haut")
	return v


## Vue d'un écran ou null, facultative (défaut null).
static func _vue_ecran_ou_null(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> Variant:
	if not l.valide() or o.get(cle) == null:
		return null
	return _canonique_vue_ecran(l.objet(o, cle, chemin), chemin + cle + ".", l)


## Place d'une cabine (configurateur) ; 0.18.0 : pose parmi POSES_ECRAN (défaut POSE_DEBOUT).
static func _canonique_place(o: Dictionary, ch: String, l: Lecteur) -> Dictionary:
	var c := {"nom": l.texte_facultatif(o, "nom", "", ch), "ident": l.texte_facultatif(o, "ident", "", ch),
			"roles": l.texte_facultatif(o, "roles", "", ch), "x": l.nombre(o, "x", ch), "y": l.nombre(o, "y", ch),
			"orientation": _nombre_facultatif(o, "orientation", 0.0, ch, l)}
	for cle: String in ["largeur", "hauteur"]:
		c[cle] = l.nombre_positif(o, cle, ch)
	c["bas"] = _nombre_facultatif(o, "bas", BAS_ECRAN_DEFAUT, ch, l)
	c["pose"] = l.texte_facultatif(o, "pose", POSE_DEBOUT, ch)
	if l.valide() and not POSES_ECRAN.has(c["pose"]):
		l.echouer(ch + "pose", "pose parmi %s attendue" % ", ".join(POSES_ECRAN))
	c["vue"] = _vue_ecran_ou_null(o, "vue", ch, l)
	# 0.31.0 : écrans de Windows couverts en plus par la fenêtre ; sortie son de la cabine ; écran tourné en portrait.
	c["ecrans"] = _entiers_facultatifs(o, "ecrans", ch, l)
	c["son"] = _booleen_facultatif(o, "son", false, ch, l)
	c["portrait"] = _booleen_facultatif(o, "portrait", false, ch, l)
	# 0.31.0 : GPS et gyro dont la fenêtre de la place montre les mesures (GPS 1 ou 2, GYRO 1 ou 2).
	c["gps"] = _numero_capteur(o, "gps", ch, l)
	c["gyro"] = _numero_capteur(o, "gyro", ch, l)
	# 0.31.0 (ETDEL, 15/11/2026) : fenêtre de la place en plein écran (faux : en fenêtre).
	c["plein_ecran"] = _booleen_facultatif(o, "plein_ecran", false, ch, l)
	# Écran de vue (ETDEL, 16/12/2026) : hauteur d'image utile (part de la hauteur de l'écran) et sa place.
	c["image_hauteur"] = _nombre_facultatif(o, "image_hauteur", 1.0, ch, l)
	if l.valide() and (c["image_hauteur"] < IMAGE_HAUTEUR_MIN or c["image_hauteur"] > 1.0):
		l.echouer(ch + "image_hauteur", "part de %s à 1 attendue" % IMAGE_HAUTEUR_MIN)
	c["image_position"] = l.texte_facultatif(o, "image_position", IMAGE_POSITIONS[0], ch)
	if l.valide() and not IMAGE_POSITIONS.has(c["image_position"]):
		l.echouer(ch + "image_position", "position parmi %s attendue" % ", ".join(IMAGE_POSITIONS))
	return c


## Disposition d'une cabine (configurateur) ; `chemin` : préfixe des défauts (« disposition. »).
static func _canonique_disposition(o: Dictionary, chemin: String, l: Lecteur) -> Dictionary:
	var oeil := l.objet(o, "oeil", chemin)
	var c := {"oeil": {"x": _nombre_facultatif(oeil, "x", 0.0, chemin + "oeil.", l),
			"y": _nombre_facultatif(oeil, "y", 0.0, chemin + "oeil.", l),
			"hauteur": l.nombre_positif(oeil, "hauteur", chemin + "oeil.")}}
	c["places"] = _objets_facultatifs(o, "places", chemin, l, func(p: Dictionary, ch: String) -> Dictionary:
			return _canonique_place(p, ch, l))
	c["instruments"] = l.textes(o, "instruments", chemin) if o.has("instruments") else _instruments_defaut()
	c["type_navire"] = l.texte_facultatif(o, "type_navire", "", chemin)
	c["nom"] = l.texte_facultatif(o, "nom", "", chemin)
	return c


static func _canonique_ecran(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": ECRAN, "id": l.entier_ou_null_facultatif(m, "id"), "appareil": l.texte_facultatif(m, "appareil", ""),
			"poste": _texte_non_vide(m, "poste", l), "ecran": _entier_facultatif(m, "ecran", 0.0, "", l),
			"largeur": float(l.entier(m, "largeur")), "hauteur": float(l.entier(m, "hauteur")),
			"largeur_mm": _non_negatif_facultatif(m, "largeur_mm", 0.0, "", l),
			"hauteur_mm": _non_negatif_facultatif(m, "hauteur_mm", 0.0, "", l),
			"application": l.texte_facultatif(m, "application", ""), "plateforme": l.texte_facultatif(m, "plateforme", ""),
			"libre": _booleen_facultatif(m, "libre", false, "", l),
			"fenetre_largeur": _entier_facultatif(m, "fenetre_largeur", 0.0, "", l),
			"fenetre_hauteur": _entier_facultatif(m, "fenetre_hauteur", 0.0, "", l),
			"reprise": l.texte_facultatif(m, "reprise", "")}
	return c


static func _canonique_affectation(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": AFFECTATION, "ident": _texte_non_vide(m, "ident", l), "numero": float(l.entier(m, "numero")),
			"mode": l.texte(m, "mode"), "nom": l.texte_facultatif(m, "nom", ""), "cabine": l.texte_facultatif(m, "cabine", ""),
			"navire": l.texte_facultatif(m, "navire", ""), "roles": l.texte_facultatif(m, "roles", "")}
	c["vue"] = _vue_ecran_ou_null(m, "vue", "", l)
	var panorama := []
	if l.valide() and m.has("panorama"):
		var elements := l.tableau(m, "panorama")
		for i in elements.size():
			var o := l.element_objet(elements, i, "panorama")
			if not l.valide():
				break
			panorama.append(_canonique_vue_ecran(o, "panorama[%d]." % i, l))
	c["panorama"] = panorama
	c["clignoter"] = _booleen_facultatif(m, "clignoter", false, "", l)
	c["ecrans"] = _entiers_facultatifs(m, "ecrans", "", l)
	c["son"] = _booleen_facultatif(m, "son", true, "", l)
	c["portrait"] = _booleen_facultatif(m, "portrait", false, "", l)
	c["gps"] = _numero_capteur(m, "gps", "", l)
	c["gyro"] = _numero_capteur(m, "gyro", "", l)
	c["plein_ecran"] = _booleen_facultatif(m, "plein_ecran", false, "", l)
	c["image_haut"] = _nombre_facultatif(m, "image_haut", 0.0, "", l)
	c["image_bas"] = _nombre_facultatif(m, "image_bas", 1.0, "", l)
	return c


static func _canonique_configurateur(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": CONFIGURATEUR, "id": l.entier_ou_null_facultatif(m, "id"), "action": l.texte(m, "action")}
	for cle: String in ["cabine", "ident", "mode", "nom", "nouveau_nom", "archive"]:
		c[cle] = l.texte_facultatif(m, cle, "")
	c["remplacer"] = _booleen_facultatif(m, "remplacer", false, "", l)
	c["disposition"] = null
	if l.valide() and m.get("disposition") != null:
		c["disposition"] = _canonique_disposition(l.objet(m, "disposition"), "disposition.", l)
	return c


static func _canonique_cabines(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": CABINES}
	c["ecrans"] = _objets_facultatifs(m, "ecrans", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			var e := {"ident": _texte_non_vide(o, "ident", l, ch), "numero": float(l.entier(o, "numero", ch)),
					"poste": l.texte_facultatif(o, "poste", "", ch)}
			for cle: String in ["ecran", "largeur", "hauteur", "fenetre_largeur", "fenetre_hauteur"]:
				e[cle] = _entier_facultatif(o, cle, 0.0, ch, l)
			for cle: String in ["largeur_mm", "hauteur_mm"]:
				e[cle] = _non_negatif_facultatif(o, cle, 0.0, ch, l)
			for cle: String in ["application", "plateforme"]:
				e[cle] = l.texte_facultatif(o, cle, "", ch)
			for cle: String in ["present", "libre"]:
				e[cle] = _booleen_facultatif(o, cle, false, ch, l)
			for cle: String in ["adresse", "fenetre_id", "cabine", "place"]:
				e[cle] = l.texte_facultatif(o, cle, "", ch)
			e["mode"] = l.texte_facultatif(o, "mode", MODE_CONFIGURATION, ch)
			return e)
	c["cabines"] = _objets_facultatifs(m, "cabines", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			var e := {"cabine": _texte_non_vide(o, "cabine", l, ch), "navire": l.texte_facultatif(o, "navire", "", ch),
					"type_navire": l.texte_facultatif(o, "type_navire", "", ch)}
			e["disposition"] = _canonique_disposition(l.objet(o, "disposition", ch), ch + "disposition.", l)
			e["absents"] = l.textes(o, "absents", ch) if o.has("absents") else []
			# Places dont l'écran présent fait tourner une autre application que celle de ses rôles (à relancer).
			e["a_relancer"] = _objets_facultatifs(o, "a_relancer", ch, l, func(r: Dictionary, chr: String) -> Dictionary:
					return {"place": l.texte_facultatif(r, "place", "", chr),
							"application": l.texte_facultatif(r, "application", "", chr),
							"attendue": l.texte_facultatif(r, "attendue", "", chr)})
			e["conduite"] = _booleen_facultatif(o, "conduite", false, ch, l)
			return e)
	c["enregistrees"] = _objets_facultatifs(m, "enregistrees", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			return {"nom": _texte_non_vide(o, "nom", l, ch), "cabine": l.texte_facultatif(o, "cabine", "", ch),
					"type_navire": l.texte_facultatif(o, "type_navire", "", ch),
					"places": _entier_facultatif(o, "places", 0.0, ch, l),
					"exemple": _booleen_facultatif(o, "exemple", false, ch, l)})
	c["archives"] = l.textes(m, "archives") if m.has("archives") else []
	c["archive"] = l.texte_facultatif(m, "archive", "")
	return c


## 0.17.0 : affectation → forme canonique (dictionnaire) ; défaut consigné dans le lecteur.
static func lire_affectation(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := _canonique_affectation(m, l)
	return c if l.valide() else {}


## 0.17.0 : cabines (état des écrans et des cabines, poste instructeur) → forme canonique ; défaut consigné.
static func lire_cabines(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := _canonique_cabines(m, l)
	return c if l.valide() else {}


## 0.17.0, fenêtre de cabine : annonce de l'écran (forme canonique du message, champs facultatifs à leur défaut) ;
## `reprise` (27/11/2026) : identifiant de la dernière affectation reçue ("" : aucune).
static func ecran(id: int, poste: String, appareil: String, numero_ecran: int, largeur: int, hauteur: int,
		largeur_mm := 0.0, hauteur_mm := 0.0, application := "", plateforme := "", libre := false,
		fenetre := Vector2i.ZERO, reprise := "") -> Dictionary:
	return {"type": ECRAN, "id": id, "appareil": appareil, "poste": poste, "ecran": maxi(numero_ecran, 0),
			"largeur": maxi(largeur, 0), "hauteur": maxi(hauteur, 0), "largeur_mm": maxf(largeur_mm, 0.0),
			"hauteur_mm": maxf(hauteur_mm, 0.0), "application": application, "plateforme": plateforme, "libre": libre,
			"fenetre_largeur": maxi(fenetre.x, 0), "fenetre_hauteur": maxi(fenetre.y, 0), "reprise": reprise}


## 0.17.0, poste instructeur : action du configurateur (`champs` : cabine, ident, mode, nom, nouveau_nom, archive,
## remplacer, disposition).
static func configurateur(id: int, action: String, champs := {}) -> Dictionary:
	var message := {"type": CONFIGURATEUR, "id": id, "action": action}
	for cle: String in ["cabine", "ident", "mode", "nom", "nouveau_nom", "archive", "remplacer", "disposition"]:
		if champs.has(cle) and champs[cle] != null:
			message[cle] = champs[cle]
	return message


static func _canonique_bonjour(m: Dictionary, l: Lecteur) -> Dictionary:
	var protocole := l.entier(m, "protocole")
	if l.valide() and protocole != PROTOCOLE:
		l.echouer("protocole", "protocole %d non pris en charge (protocole %d attendu)" % [protocole, PROTOCOLE])
	return {"type": BONJOUR, "protocole": float(protocole), "client": l.texte_facultatif(m, "client", ""),
			"version": l.texte_facultatif(m, "version", ""), "role": l.texte_facultatif(m, "role", ROLE_CABINE),
			"navire": _texte_ou_null(m, "navire", l),
			"fenetre": l.texte_facultatif(m, "fenetre", FENETRE_DEFAUT),
			# 0.16.0 : identité de la fenêtre (PC, rang sur ce PC).
			"poste": l.texte_facultatif(m, "poste", ""),
			"numero": float(l.entier(m, "numero")) if m.has("numero") else 1.0,
			# 0.17.0 : vue panoramique liée aux autres vues du navire.
			"vue_liee": l.booleen(m, "vue_liee") if m.has("vue_liee") else false,
			# 0.22.0 : messages champs et marees demandés.
			"champs": l.booleen(m, "champs") if m.has("champs") else false}


## Nombre ≥ 0, facultatif (`defaut` s'il manque).
static func _non_negatif_facultatif(m: Dictionary, cle: String, defaut: float, chemin: String, l: Lecteur) -> float:
	if not m.has(cle):
		return defaut
	var valeur := l.nombre(m, cle, chemin)
	if l.valide() and valeur < 0.0:
		l.echouer(chemin + cle, "nombre ≥ 0 attendu")
	return valeur


## J7 : tableau facultatif (défaut []) de nombres > 0 (motif d'un signal).
static func _positifs_facultatifs(m: Dictionary, cle: String, l: Lecteur) -> Array:
	var resultat := []
	if not m.has(cle) or not l.valide():
		return resultat
	var elements := l.tableau(m, cle)
	for i in elements.size():
		if not Lecteur.est_nombre(elements[i]) or float(elements[i]) <= 0.0:
			l.echouer("%s[%d]" % [cle, i], "nombre > 0 attendu")
			return []
		resultat.append(Lecteur.nombre_canonique(elements[i]))
	return resultat


## J7 : message vue (client, ou relayé par le serveur) ; au moins l'un de poste, azimut, site, champ.
## 0.15.1 : réglages du pilote (chaque champ : null ou absent, inchangé ; au moins un).
static func _canonique_pilote(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": PILOTE, "id": l.entier_ou_null_facultatif(m, "id"), "navire": _texte_non_vide(m, "navire", l),
			"mode": _texte_ou_null(m, "mode", l)}
	var present := c["mode"] != null
	for champ: String in CHAMPS_PILOTE:
		if champ == "mode":
			continue
		# 0.16.0 : source du cap tenu (chaîne ou null) ; 0.20.0 : méthode de virage (chaîne ou null) ; les autres
		# réglages sont des nombres ou null.
		c[champ] = _texte_ou_null(m, champ, l) if champ in ["source", "methode"] \
				else l.nombre_ou_null_facultatif(m, champ)
		present = present or c[champ] != null
	if l.valide() and not present:
		l.echouer("pilote", "aucun réglage du pilote (" + ", ".join(CHAMPS_PILOTE) + ")")
	return c


## 0.15.2 : acquittement d'une alarme du navire (code « genre:nom », code_alarme_valide).
static func acquitter(id: int, navire: String, alarme: String) -> Dictionary:
	return {"type": ACQUITTER, "id": id, "navire": navire, "alarme": alarme}


const _MOTIF_CODE_ALARME := "code d'alarme « genre:nom » attendu (genres : alerte, machine, fige, sondeur, pilote, ais, ecdis)"


## 0.15.2 : code d'alarme valide : « genre:nom », genre parmi FENETRES_ALARMES, nom de 1 à ALARME_NOM_MAX caractères
## parmi a–z, 0–9 et « _ ».
static func code_alarme_valide(code: String) -> bool:
	return Lecteur._code_alarme_valide(code)


## 0.15.2 : fenêtres admises à acquitter l'alarme `code` ([] pour un genre inconnu).
static func fenetres_alarme(code: String) -> Array:
	var separateur := code.find(":")
	return FENETRES_ALARMES.get(code.substr(0, separateur), []) if separateur >= 0 else []


## 0.15.1 : marques de jour valides (de 0 à MARQUES_MAX lettres parmi LETTRES_MARQUES).
static func marques_valides(texte_marques: String) -> bool:
	if texte_marques.length() > MARQUES_MAX:
		return false
	for lettre in texte_marques:
		if not LETTRES_MARQUES.contains(lettre):
			return false
	return true


static func _canonique_vue(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": VUE, "id": l.entier_ou_null_facultatif(m, "id"), "navire": _texte_non_vide(m, "navire", l),
			"poste": _texte_ou_null(m, "poste", l), "azimut": l.nombre_ou_null_facultatif(m, "azimut"),
			"site": l.nombre_ou_null_facultatif(m, "site"), "champ": l.nombre_ou_null_facultatif(m, "champ"),
			"recul": l.nombre_ou_null_facultatif(m, "recul"),
			"panorama": null if m.get("panorama") == null else _objets_facultatifs(m, "panorama", "", l,
					func(o: Dictionary, ch: String) -> Dictionary: return _canonique_vue_ecran(o, ch, l))}
	if l.valide() and c["champ"] != null and float(c["champ"]) <= 0.0:
		l.echouer("champ", "nombre > 0 attendu")
	if l.valide() and c["poste"] == null and c["azimut"] == null and c["site"] == null and c["champ"] == null \
			and c["recul"] == null:
		l.echouer("vue", "ni « poste » ni « azimut » ni « site » ni « champ » ni « recul »")
	return c


## Chaîne ou null, facultative (défaut null).
static func _texte_ou_null(m: Dictionary, cle: String, l: Lecteur, chemin := "") -> Variant:
	var valeur: Variant = m.get(cle)
	if valeur == null:
		return null
	if typeof(valeur) != TYPE_STRING:
		l.echouer(chemin + cle, "chaîne ou null attendue")
		return null
	return valeur


## Chaîne non vide, obligatoire.
static func _texte_non_vide(m: Dictionary, cle: String, l: Lecteur, chemin := "") -> String:
	var texte := l.texte(m, cle, chemin)
	if l.valide() and texte.is_empty():
		l.echouer(chemin + cle, "chaîne non vide attendue")
	return texte


static func _canonique_scenario(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": SCENARIO, "id": l.entier_ou_null_facultatif(m, "id"), "action": l.texte(m, "action"),
			"nom": _texte_non_vide(m, "nom", l), "titre": l.texte_facultatif(m, "titre", "")}
	c["remplacer"] = l.booleen(m, "remplacer") if m.has("remplacer") else false
	return c


## Préparation (J6a) : celle de salle (`serveur` vrai : positions complètes) ou celle du message preparation de
## l'instructeur (chaque navire par lat et lon, ou par n et e ; l'autre paire null).
static func _canonique_preparation(p: Dictionary, chemin: String, serveur: bool, l: Lecteur) -> Dictionary:
	var c := {}
	if not l.valide():
		return c
	var nom := l.texte(p, "nom", chemin)
	c["nom"] = nom
	c["titre"] = l.texte_facultatif(p, "titre", nom, chemin)
	c["zone"] = l.texte(p, "zone", chemin)
	c["debut"] = l.texte(p, "debut", chemin)
	c["environnement"] = l.reglages(p, "environnement", chemin)
	var navires := []
	var elements := l.tableau(p, "navires", chemin)
	for i in elements.size():
		var ch := "%snavires[%d]." % [chemin, i]
		var o := l.element_objet(elements, i, chemin + "navires")
		if not l.valide():
			return {}
		var nv := {}
		nv["nom"] = _texte_non_vide(o, "nom", l, ch)
		var modele := l.texte(o, "modele", ch)
		nv["modele"] = modele
		nv["titre"] = l.texte_facultatif(o, "titre", modele, ch)
		nv["cabine"] = l.texte_facultatif(o, "cabine", "", ch)
		if serveur:
			for cle: String in ["lat", "lon", "n", "e"]:
				nv[cle] = l.nombre(o, cle, ch)
		else:
			for cle: String in ["lat", "lon", "n", "e"]:
				nv[cle] = l.nombre_ou_null_facultatif(o, cle, ch)
			var wgs: bool = nv["lat"] != null and nv["lon"] != null
			var plan: bool = nv["n"] != null and nv["e"] != null
			if l.valide() and not wgs and not plan:
				l.echouer(ch + "lat", "position attendue : lat et lon, ou n et e")
		nv["cap"] = l.nombre(o, "cap", ch)
		nv["vitesse"] = l.nombre(o, "vitesse", ch)
		# 0.16.0 : instruments en service (tableau de chaînes, défaut INSTRUMENTS).
		nv["instruments"] = l.textes(o, "instruments", ch) if o.has("instruments") else _instruments_defaut()
		# 0.18.0 : livrée (chaîne, défaut "") ; route (objet ou null, défaut null), seulement sans cabine.
		nv["livree"] = l.texte_facultatif(o, "livree", "", ch)
		nv["route"] = _route_ou_null(o, "route", ch, l)
		nv["statut"] = _statut_trafic(o, ch, l)                     # 0.26.0 : statut au départ, seulement sans cabine
		nv["nom_ais"] = l.texte_facultatif(o, "nom_ais", "", ch)    # nom propre à l'exercice, émis à l'AIS
		if serveur:
			nv["motif"] = l.texte_facultatif(o, "motif", "", ch)    # 0.31.0 : navire invalide, gardé sans être construit
		if l.valide() and nv["route"] != null and not str(nv["cabine"]).is_empty():
			l.echouer(ch + "route", "route seulement pour un navire sans cabine")
		if l.valide() and not str(nv["statut"]).is_empty() and not str(nv["cabine"]).is_empty():
			l.echouer(ch + "statut", "statut seulement pour un navire sans cabine")
		if not l.valide():
			return {}
		navires.append(nv)
	c["navires"] = navires
	# 0.22.0 : zones d'environnement de l'instructeur rangées dans la préparation (défaut []).
	c["zones"] = _zones_environnement(p, "zones", chemin, false, l) if p.has("zones") else []
	return c


static func _canonique_salle(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": SALLE, "etat": l.texte(m, "etat"), "navire": l.texte_facultatif(m, "navire", "")}
	c["preparation"] = _canonique_preparation(l.objet(m, "preparation"), "preparation.", true, l)
	c["cabines"] = _objets_facultatifs(m, "cabines", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			return {"navire": l.texte(o, "navire", ch), "cabine": l.texte(o, "cabine", ch),
					"fenetres": float(l.entier(o, "fenetres", ch))})
	var bibliotheque := {"zones": [], "navires": [], "scenarios": []}
	if l.valide() and m.has("bibliotheque"):
		var b := l.objet(m, "bibliotheque")
		bibliotheque["zones"] = _objets_facultatifs(b, "zones", "bibliotheque.", l,
				func(o: Dictionary, ch: String) -> Dictionary:
					var nom := l.texte(o, "nom", ch)
					return {"nom": nom, "titre": l.texte_facultatif(o, "titre", nom, ch)})
		bibliotheque["navires"] = _objets_facultatifs(b, "navires", "bibliotheque.", l,
				func(o: Dictionary, ch: String) -> Dictionary:
					var modele := l.texte(o, "modele", ch)
					# 0.18.0 : livrées nommées du modèle (tableau de chaînes, défaut []).
					return {"modele": modele, "titre": l.texte_facultatif(o, "titre", modele, ch),
							"livrees": l.textes(o, "livrees", ch) if o.has("livrees") else []})
		bibliotheque["scenarios"] = _objets_facultatifs(b, "scenarios", "bibliotheque.", l,
				func(o: Dictionary, ch: String) -> Dictionary:
					var nom := l.texte(o, "nom", ch)
					# 17/12/2026 (explorateur d'exercices) : résumé du scénario, chaque champ facultatif.
					return {"nom": nom, "titre": l.texte_facultatif(o, "titre", nom, ch),
							"zone": l.texte_facultatif(o, "zone", "", ch),
							"description": l.texte_facultatif(o, "description", "", ch),
							"navires_joues": float(l.entier(o, "navires_joues", ch)) if o.has("navires_joues") else 0.0,
							"trafic": float(l.entier(o, "trafic", ch)) if o.has("trafic") else 0.0,
							"cabines": l.textes(o, "cabines", ch) if o.has("cabines") else [],
							"livre": l.booleen(o, "livre", ch) if o.has("livre") else false})
	c["bibliotheque"] = bibliotheque
	# 0.16.0 : temps déclenché (défaut faux), heure d'éclairage changée (objet ou null), fenêtres de cabine connectées.
	c["declenche"] = l.booleen(m, "declenche") if m.has("declenche") else false
	c["eclairage"] = null
	if l.valide() and m.get("eclairage") != null:
		var e := l.objet(m, "eclairage")
		c["eclairage"] = {"heure": l.texte(e, "heure", "eclairage."),
				"decalage": l.nombre(e, "decalage", "eclairage.") if e.has("decalage") else 0.0,
				"transition": _non_negatif_facultatif(e, "transition", TRANSITION_ECLAIRAGE_DEFAUT, "eclairage.", l)}
	c["fenetres"] = _objets_facultatifs(m, "fenetres", "", l, func(o: Dictionary, ch: String) -> Dictionary:
			var f := {"id": l.texte(o, "id", ch)}
			for cle: String in ["navire", "cabine", "fenetre", "poste", "adresse"]:
				f[cle] = l.texte_facultatif(o, cle, "", ch)
			f["numero"] = float(l.entier(o, "numero", ch)) if o.has("numero") else 1.0
			f["commande"] = l.booleen(o, "commande", ch) if o.has("commande") else false
			f["groupes"] = l.textes(o, "groupes", ch) if o.has("groupes") else []
			return f)
	# 0.18.0 : routes en vigueur (objet nom du navire → route, défaut {}).
	var routes := {}
	if l.valide() and m.has("routes"):
		var o_routes := l.objet(m, "routes")
		for nom: Variant in o_routes:
			if not l.valide():
				break
			routes[nom] = _canonique_route(l.objet(o_routes, str(nom), "routes."), "routes.%s." % nom, l)
	c["routes"] = routes
	return c


## 0.18.0 (J10) : route d'un PNJ (`r`, objet ; `chemin` : préfixe des défauts, « route. ») sous sa forme canonique :
## {"points": [{"n", "e", "vitesse" (≥ 0 ou null), "attente" (0 à ROUTE_ATTENTE_MAX, défaut 0), "rayon" (> 0 ou null),
## "barre" (> 0 ou null ; pas avec rayon)}, …] (1 à ROUTE_POINTS_MAX), "vitesse" (≥ 0), "depart" (≥ 0 ou null, défaut
## null), "fin" (FINS_ROUTE, défaut FIN_ROUTE_DEFAUT)}.
static func _canonique_route(r: Dictionary, chemin: String, l: Lecteur) -> Dictionary:
	var points := []
	var elements := l.tableau(r, "points", chemin)
	if l.valide() and (elements.is_empty() or elements.size() > ROUTE_POINTS_MAX):
		l.echouer(chemin + "points", "de 1 à %d points attendus" % ROUTE_POINTS_MAX)
	for i in elements.size():
		if not l.valide():
			return {}
		var ch := "%spoints[%d]." % [chemin, i]
		var o := l.element_objet(elements, i, chemin + "points")
		var p := {"n": l.nombre(o, "n", ch), "e": l.nombre(o, "e", ch)}
		p["vitesse"] = _non_negatif_ou_null(o, "vitesse", ch, l)
		p["attente"] = _non_negatif_facultatif(o, "attente", 0.0, ch, l)
		if l.valide() and float(p["attente"]) > ROUTE_ATTENTE_MAX:
			l.echouer(ch + "attente", "nombre de 0 à %s attendu" % ROUTE_ATTENTE_MAX)
		for cle: String in ["rayon", "barre"]:
			p[cle] = l.nombre_ou_null_facultatif(o, cle, ch)
			if l.valide() and p[cle] != null and float(p[cle]) <= 0.0:
				l.echouer(ch + cle, "nombre > 0, ou null, attendu")
		if l.valide() and p["rayon"] != null and p["barre"] != null:
			l.echouer(ch + "barre", "rayon ou barre, pas les deux")
		# 0.26.0 : statut pris au passage du point ; null ou absent : inchangé, absent de la forme canonique.
		var statut: Variant = o.get("statut")
		if l.valide() and statut != null:
			if typeof(statut) != TYPE_STRING or not STATUTS_POINT_ROUTE.has(statut):
				l.echouer(ch + "statut", "statut parmi %s, ou null, attendu" % ", ".join(STATUTS_POINT_ROUTE))
			else:
				p["statut"] = statut
		points.append(p)
	var c := {"points": points}
	c["vitesse"] = l.nombre(r, "vitesse", chemin)
	if l.valide() and float(c["vitesse"]) < 0.0:
		l.echouer(chemin + "vitesse", "nombre ≥ 0 attendu")
	c["depart"] = _non_negatif_ou_null(r, "depart", chemin, l)
	c["fin"] = l.texte_facultatif(r, "fin", FIN_ROUTE_DEFAUT, chemin)
	if l.valide() and not FINS_ROUTE.has(c["fin"]):
		l.echouer(chemin + "fin", "fin de route parmi %s attendue" % ", ".join(FINS_ROUTE))
	return c if l.valide() else {}


## 0.18.0 : route ou null, facultative (défaut null) ; `chemin` : préfixe du champ.
static func _route_ou_null(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> Variant:
	if not l.valide() or o.get(cle) == null:
		return null
	return _canonique_route(l.objet(o, cle, chemin), chemin + cle + ".", l)


## 0.26.0 : statut de navigation d'un navire de trafic (chaîne, défaut "" : par défaut ; sinon l'un de STATUTS_TRAFIC).
static func _statut_trafic(o: Dictionary, chemin: String, l: Lecteur) -> String:
	var statut := l.texte_facultatif(o, "statut", "", chemin)
	if l.valide() and not statut.is_empty() and not STATUTS_TRAFIC.has(statut):
		l.echouer(chemin + "statut", "statut parmi %s, ou \"\" (par défaut), attendu" % ", ".join(STATUTS_TRAFIC))
	return statut


## 0.18.0 : nombre ≥ 0 ou null, facultatif (défaut null).
static func _non_negatif_ou_null(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> Variant:
	var valeur: Variant = l.nombre_ou_null_facultatif(o, cle, chemin)
	if l.valide() and valeur != null and float(valeur) < 0.0:
		l.echouer(chemin + cle, "nombre ≥ 0, ou null, attendu")
	return valeur


## 0.18.0 : navire d'un message pnj « ajouter » : nom (non vide), modele, titre (défaut modele), n, e, cap (vrai, rad),
## vitesse (m/s, ≥ 0), livree (défaut ""), route (défaut null), statut (0.26.0, défaut "").
static func _canonique_navire_pnj(o: Dictionary, chemin: String, l: Lecteur) -> Dictionary:
	var nv := {"nom": _texte_non_vide(o, "nom", l, chemin)}
	var modele := _texte_non_vide(o, "modele", l, chemin)
	nv["modele"] = modele
	nv["titre"] = l.texte_facultatif(o, "titre", modele, chemin)
	for cle: String in ["n", "e", "cap", "vitesse"]:
		nv[cle] = l.nombre(o, cle, chemin)
	if l.valide() and float(nv["vitesse"]) < 0.0:
		l.echouer(chemin + "vitesse", "nombre ≥ 0 attendu")
	nv["livree"] = l.texte_facultatif(o, "livree", "", chemin)
	nv["route"] = _route_ou_null(o, "route", chemin, l)
	nv["statut"] = _statut_trafic(o, chemin, l)
	nv["nom_ais"] = l.texte_facultatif(o, "nom_ais", "", chemin)
	return nv


## 0.18.0 : message pnj de l'instructeur : « ajouter » (navire) ou « retirer » (nom) ; 0.26.0 : « livree » (nom, livree).
static func _canonique_pnj(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": PNJ, "id": l.entier_ou_null_facultatif(m, "id"), "action": l.texte(m, "action"), "navire": null,
			"nom": null, "livree": null}
	if not l.valide():
		return c
	match str(c["action"]):
		ACTION_AJOUTER:
			c["navire"] = _canonique_navire_pnj(l.objet(m, "navire"), "navire.", l)
		ACTION_RETIRER:
			c["nom"] = _texte_non_vide(m, "nom", l)
		ACTION_LIVREE:
			c["nom"] = _texte_non_vide(m, "nom", l)
			c["livree"] = l.texte(m, "livree")
		_:
			l.echouer("action", "action parmi %s attendue" % ", ".join(ACTIONS_PNJ))
	return c


## 0.16.0 : instruments en service par défaut (tous), tableau non typé de la forme canonique.
static func _instruments_defaut() -> Array:
	var liste := []
	liste.append_array(INSTRUMENTS)
	return liste


static func _canonique_ordres(m: Dictionary, l: Lecteur) -> Dictionary:
	var id: Variant = l.entier_ou_null_facultatif(m, "id")
	var navire := l.texte(m, "navire")
	if l.valide() and navire.is_empty():
		l.echouer("navire", "chaîne non vide attendue")
	var valeurs := l.objet(m, "ordres")
	if l.valide() and valeurs.is_empty():
		l.echouer("ordres", "objet non vide attendu")
	return {"type": ORDRES, "id": id, "navire": navire, "ordres": _table_nombres(valeurs, "ordres.", l)}


static func _canonique_simulation(m: Dictionary, l: Lecteur) -> Dictionary:
	var id: Variant = l.entier_ou_null_facultatif(m, "id")
	var pause: Variant = l.booleen_ou_null_facultatif(m, "pause")
	var acceleration: Variant = l.nombre_ou_null_facultatif(m, "acceleration")
	if l.valide() and acceleration != null and float(acceleration) <= 0.0:
		l.echouer("acceleration", "nombre > 0, ou null, attendu")
	if l.valide() and pause == null and acceleration == null:
		l.echouer("simulation", "ni « pause » ni « acceleration »")
	return {"type": SIMULATION, "id": id, "pause": pause, "acceleration": acceleration}


static func _canonique_environnement(m: Dictionary, l: Lecteur) -> Dictionary:
	var id: Variant = l.entier_ou_null_facultatif(m, "id")
	var vent: Variant = l.vecteur_ou_null_facultatif(m, "vent")
	var courant: Variant = l.vecteur_ou_null_facultatif(m, "courant")
	# J12a : visibilité (m), nombre > 0 ou null, facultative.
	var visibilite: Variant = l.nombre_ou_null_facultatif(m, "visibilite")
	if l.valide() and visibilite != null and float(visibilite) <= 0.0:
		l.echouer("visibilite", "nombre > 0, ou null, attendu")
	# 0.15.1 : nuages et pluie (nombres ou null, bornés par le serveur).
	var nuages: Variant = l.nombre_ou_null_facultatif(m, "nuages")
	var pluie: Variant = l.nombre_ou_null_facultatif(m, "pluie")
	# 0.22.0 : facteur de rafale (nombre ou null, borné par le serveur).
	var rafales: Variant = l.nombre_ou_null_facultatif(m, "rafales")
	# Marée du monde : coefficient entier de 20 à 120, pm (instant ISO 8601 d'une PM du port de référence).
	var maree: Variant = null
	if m.get("maree") != null:
		var o := l.objet(m, "maree")
		var coefficient := l.entier(o, "coefficient", "maree.")
		var pm := l.texte(o, "pm", "maree.")
		if l.valide() and (coefficient < 20 or coefficient > 120):
			l.echouer("maree.coefficient", "entier de 20 à 120 attendu")
		if l.valide() and pm.is_empty():
			l.echouer("maree.pm", "instant non vide attendu")
		maree = {"coefficient": float(coefficient), "pm": pm}
	# 0.29.0 : portes d'écluse forcées fermées (jeu complet d'id ; [] lève tout ; null ou absent : inchangé).
	var portes_forcees: Variant = null
	if m.get("portes_forcees") != null:
		portes_forcees = l.textes(m, "portes_forcees")
	if l.valide() and vent == null and courant == null and visibilite == null and nuages == null and pluie == null \
			and rafales == null and maree == null and portes_forcees == null:
		l.echouer("environnement",
				"ni « vent » ni « courant » ni « visibilite » ni « nuages » ni « pluie » ni « rafales » ni « maree » ni « portes_forcees »")
	return {"type": ENVIRONNEMENT, "id": id, "vent": vent, "courant": courant, "visibilite": visibilite,
			"nuages": nuages, "pluie": pluie, "rafales": rafales, "maree": maree, "portes_forcees": portes_forcees}


static func _canonique_bienvenue(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": BIENVENUE}
	var protocole := l.entier(m, "protocole")
	if l.valide() and protocole != PROTOCOLE:
		l.echouer("protocole", "protocole %d non pris en charge (Phileas : protocole %d)" % [protocole, PROTOCOLE])
	c["protocole"] = float(protocole)
	c["serveur"] = l.texte_facultatif(m, "serveur", "")
	c["version"] = l.texte_facultatif(m, "version", "")
	var session := l.texte(m, "session")
	if l.valide() and not _jeton_valide(session):
		l.echouer("session", "jeton de 32 caractères hexadécimaux attendu")
	c["session"] = session
	var port := l.entier(m, "port_udp")
	if l.valide() and (port < 1 or port > 65535):
		l.echouer("port_udp", "port %d hors de [1, 65535]" % port)
	c["port_udp"] = float(port)
	c["dt"] = l.nombre_positif(m, "dt")
	c["periode_etats"] = l.nombre_positif(m, "periode_etats")
	var scenario := l.objet(m, "scenario")
	var nom := l.texte(scenario, "nom", "scenario.")
	c["scenario"] = {"nom": nom, "titre": l.texte_facultatif(scenario, "titre", nom, "scenario.")}
	c["navire_joue"] = l.texte(m, "navire_joue")
	c["role"] = l.texte(m, "role")
	# 0.15.1 : accès des cabines (poste instructeur seulement), facultatif (défaut null).
	c["reseau"] = null
	if l.valide() and m.get("reseau") != null:
		var r := l.objet(m, "reseau")
		var adresses := []
		if r.has("adresses"):
			adresses = l.textes(r, "adresses", "reseau.")
			for i in adresses.size():
				if l.valide() and str(adresses[i]).is_empty():
					l.echouer("reseau.adresses[%d]" % i, "chaîne non vide attendue")
		var port_tcp := l.entier(r, "port_tcp", "reseau.")
		if l.valide() and (port_tcp < 1 or port_tcp > 65535):
			l.echouer("reseau.port_tcp", "port %d hors de [1, 65535]" % port_tcp)
		var local := l.booleen(r, "local", "reseau.") if r.has("local") else false
		c["reseau"] = {"adresses": adresses, "port_tcp": float(port_tcp), "local": local}
	# 0.16.0 : identifiant de la fenêtre (défaut "").
	c["fenetre_id"] = l.texte_facultatif(m, "fenetre_id", "")
	return c


## 0.19.0 : morceau d'un fichier du paquet (fichier_morceau) sous sa forme canonique.
static func _canonique_morceau(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": FICHIER_MORCEAU, "id": l.entier_ou_null_facultatif(m, "id"),
			"chemin": _texte_non_vide(m, "chemin", l)}
	for cle: String in ["rang", "nombre", "taille"]:
		var valeur := l.entier(m, cle)
		if l.valide() and valeur < 0:
			l.echouer(cle, "entier ≥ 0 attendu")
		c[cle] = float(valeur)
	var empreinte := l.texte(m, "sha256")
	if l.valide() and not sha256_valide(empreinte):
		l.echouer("sha256", "empreinte SHA-256 attendue (64 caractères hexadécimaux minuscules)")
	c["sha256"] = empreinte
	c["donnees"] = l.texte(m, "donnees")
	if l.valide() and float(c["nombre"]) < 1.0:
		l.echouer("fichier_morceau", "nombre : au moins un morceau")
	if l.valide() and float(c["rang"]) >= float(c["nombre"]):
		l.echouer("fichier_morceau", "rang < nombre attendu")
	return c


static func _canonique_zone(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": ZONE}
	var nom := l.texte(m, "nom")
	c["nom"] = nom
	c["titre"] = l.texte_facultatif(m, "titre", nom)
	c["synthetique"] = l.booleen(m, "synthetique")
	var centre := l.objet(m, "centre")
	c["centre"] = {"lat": l.nombre(centre, "lat", "centre."), "lon": l.nombre(centre, "lon", "centre.")}
	var emprise := l.objet(m, "emprise")
	var cadre := {}
	for cle: String in ["n_min", "n_max", "e_min", "e_max"]:
		cadre[cle] = l.nombre(emprise, cle, "emprise.")
	if l.valide() and (float(cadre["n_min"]) >= float(cadre["n_max"]) or float(cadre["e_min"]) >= float(cadre["e_max"])):
		l.echouer("emprise", "rectangle vide (n_min < n_max et e_min < e_max attendus)")
	c["emprise"] = cadre
	c["profondeur"] = l.nombre_ou_null(m, "profondeur")
	# J5 (0.10.0) : bathymétrie, facultative (défaut null).
	c["bathymetrie"] = null
	if m.get("bathymetrie") != null:
		c["bathymetrie"] = _canonique_bathymetrie(l.objet(m, "bathymetrie"), l)
		if not l.valide():
			return {}
	var terres := []
	var elements := l.tableau(m, "terres")
	for i in elements.size():
		var chemin := "terres[%d]" % i
		var t := l.element_objet(elements, i, "terres")
		var nom_terre := l.texte_facultatif(t, "nom", "", chemin + ".")
		var genre_terre := l.texte_facultatif(t, "genre", "", chemin + ".")
		var altitude: float = l.nombre(t, "altitude", chemin + ".") if t.has("altitude") else ALTITUDE_TERRE_DEFAUT
		var points := l.tableau(t, "points", chemin + ".")
		if l.valide() and points.size() < 3:
			l.echouer(chemin + ".points", "au moins 3 sommets attendus")
		var sommets := []
		for j in points.size():
			var point: Variant = points[j]
			if not l.valide():
				break
			if typeof(point) != TYPE_ARRAY or (point as Array).size() != 2 \
					or not est_nombre(point[0]) or not est_nombre(point[1]):
				l.echouer("%s.points[%d]" % [chemin, j], "[n, e] attendu (deux nombres finis)")
				break
			sommets.append([Lecteur.nombre_canonique(point[0]), Lecteur.nombre_canonique(point[1])])
		if not l.valide():
			return {}
		# 0.19.0 : bassins enclos et triangles du dessus (carte complète des postes).
		var trous := []
		if t.has("trous"):
			var anneaux := l.tableau(t, "trous", chemin + ".")
			for k in anneaux.size():
				if typeof(anneaux[k]) != TYPE_ARRAY:
					l.echouer("%s.trous[%d]" % [chemin, k], "tableau de points attendu")
					return {}
				trous.append(_points({"points": anneaux[k]}, "%s.trous[%d]." % [chemin, k], 3, l))
				if not l.valide():
					return {}
		var triangles := []
		if t.has("triangles"):
			var indices := l.tableau(t, "triangles", chemin + ".")
			var sommets_total := sommets.size()
			for anneau: Array in trous:
				sommets_total += anneau.size()
			if indices.size() % 3 != 0:
				l.echouer(chemin + ".triangles", "indices par trois attendus")
				return {}
			for k in indices.size():
				var indice: Variant = indices[k]
				if not est_nombre(indice) or float(indice) < 0.0 or float(indice) != floorf(float(indice)) \
						or float(indice) >= sommets_total:
					l.echouer("%s.triangles[%d]" % [chemin, k], "indice entier de sommet attendu")
					return {}
				triangles.append(float(indice))
		terres.append({"nom": nom_terre, "points": sommets, "genre": genre_terre, "altitude": altitude,
				"trous": trous, "triangles": triangles})
	c["terres"] = terres
	var balises := []
	elements = l.tableau(m, "balises")
	for i in elements.size():
		var chemin := "balises[%d]." % i
		var b := l.element_objet(elements, i, "balises")
		balises.append({"nom": l.texte(b, "nom", chemin), "genre": l.texte(b, "genre", chemin),
				"n": l.nombre(b, "n", chemin), "e": l.nombre(b, "e", chemin),
				"lat": l.nombre(b, "lat", chemin), "lon": l.nombre(b, "lon", chemin),
				"forme": l.texte_facultatif(b, "forme", "", chemin),
				"couleurs": l.texte_facultatif(b, "couleurs", "", chemin)})
		if not l.valide():
			return {}
	c["balises"] = balises
	c["attributions"] = l.textes(m, "attributions") if m.has("attributions") else []
	# J12a : décor, facultatif (défaut null).
	c["decor"] = null
	if l.valide() and m.get("decor") != null:
		c["decor"] = _canonique_decor(l.objet(m, "decor"), l)
		if not l.valide():
			return {}
	# 0.19.0 (J11) : marée fixe (défaut 0) ; paquet de la zone (défaut null).
	c["maree"] = l.nombre(m, "maree") if m.has("maree") else 0.0
	c["paquet"] = null
	if l.valide() and m.get("paquet") != null:
		c["paquet"] = _canonique_paquet(l.objet(m, "paquet"), l)
		if not l.valide():
			return {}
	# 0.28.0 : plan de calcul de la zone (Lambert Manche, le même pour toutes les zones), obligatoire.
	var plan := l.objet(m, "plan")
	if not l.valide():
		return {}
	c["plan"] = {"nom": l.texte_facultatif(plan, "nom", "", "plan."), "proj": _texte_non_vide(plan, "proj", l, "plan.")}
	if not l.valide():
		return {}
	return c


## 0.19.0 : vrai pour une empreinte SHA-256 en 64 caractères hexadécimaux minuscules.
static func sha256_valide(texte: String) -> bool:
	if texte.length() != 64:
		return false
	for i in texte.length():
		var code := texte.unicode_at(i)
		if not ((code >= 48 and code <= 57) or (code >= 97 and code <= 102)):
			return false
	return true


## 0.19.0 : paquet de la zone sous sa forme canonique.
static func _canonique_paquet(p: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"empreinte": l.texte_facultatif(p, "empreinte", "", "paquet."),
			"chemin": l.texte_facultatif(p, "chemin", "", "paquet."), "fichiers": []}
	if not p.has("fichiers"):
		return c
	var elements := l.tableau(p, "fichiers", "paquet.")
	for i in elements.size():
		var chemin := "paquet.fichiers[%d]." % i
		var f := l.element_objet(elements, i, "paquet.fichiers")
		if not l.valide():
			return {}
		var nom := l.texte(f, "chemin", chemin)
		if l.valide() and nom.is_empty():
			l.echouer(chemin + "chemin", "chaîne non vide attendue")
		var role := l.texte(f, "role", chemin)
		var taille := l.entier(f, "taille", chemin)
		var empreinte := l.texte(f, "sha256", chemin)
		if l.valide() and taille < 0:
			l.echouer(chemin + "taille", "entier ≥ 0 attendu")
		if l.valide() and not sha256_valide(empreinte):
			l.echouer(chemin + "sha256", "empreinte SHA-256 attendue (64 caractères hexadécimaux minuscules)")
		var echelle := l.entier(f, "echelle", chemin) if f.has("echelle") else 0
		if l.valide() and echelle < 0:
			l.echouer(chemin + "echelle", "entier ≥ 0 attendu")
		if not l.valide():
			return {}
		c["fichiers"].append({"chemin": nom, "role": role, "taille": float(taille), "sha256": empreinte,
				"titre": l.texte_facultatif(f, "titre", "", chemin), "echelle": float(echelle)})
	return c


## Points [[n, e], …] d'un objet du décor (au moins `minimum`), canoniques ; défaut consigné dans le lecteur.
static func _points(o: Dictionary, chemin: String, minimum: int, l: Lecteur) -> Array:
	var points := l.tableau(o, "points", chemin)
	if l.valide() and points.size() < minimum:
		l.echouer(chemin + "points", "au moins %d points attendus" % minimum)
	var sommets := []
	for j in points.size():
		var point: Variant = points[j]
		if not l.valide():
			break
		if typeof(point) != TYPE_ARRAY or (point as Array).size() != 2 \
				or not est_nombre(point[0]) or not est_nombre(point[1]):
			l.echouer("%spoints[%d]" % [chemin, j], "[n, e] attendu (deux nombres finis)")
			break
		sommets.append([Lecteur.nombre_canonique(point[0]), Lecteur.nombre_canonique(point[1])])
	return sommets


## Décor de la zone (J12a) sous sa forme canonique.
static func _canonique_decor(d: Dictionary, l: Lecteur) -> Dictionary:
	var ch := "decor."
	var feux := _objets_facultatifs(d, "feux", ch, l, func(f: Dictionary, chemin: String) -> Dictionary:
			var lu := {"nom": l.texte(f, "nom", chemin), "n": l.nombre(f, "n", chemin), "e": l.nombre(f, "e", chemin),
					"hauteur": l.nombre(f, "hauteur", chemin),
					"caractere": l.texte_facultatif(f, "caractere", "", chemin),
					"couleur": l.texte(f, "couleur", chemin)}
			var phases := []
			if f.has("phases"):
				var valeurs := l.tableau(f, "phases", chemin)
				for i in valeurs.size():
					if not est_nombre(valeurs[i]) or float(valeurs[i]) <= 0.0:
						l.echouer("%sphases[%d]" % [chemin, i], "nombre > 0 attendu")
						break
					phases.append(Lecteur.nombre_canonique(valeurs[i]))
			if l.valide() and phases.size() % 2 == 1:
				l.echouer(chemin + "phases", "nombre pair de durées attendu (lumière, obscurité, …), ou aucune")
			lu["phases"] = phases
			lu["portee"] = l.nombre_positif(f, "portee", chemin)
			lu["secteurs"] = _objets_facultatifs(f, "secteurs", chemin, l, func(s: Dictionary, cs: String) -> Dictionary:
					return {"debut": l.nombre(s, "debut", cs), "fin": l.nombre(s, "fin", cs),
							"couleur": l.texte(s, "couleur", cs)})
			lu["support"] = l.texte_facultatif(f, "support", "", chemin)
			lu["balise"] = l.texte_facultatif(f, "balise", "", chemin)
			return lu)
	var amers := _objets_facultatifs(d, "amers", ch, l, func(a: Dictionary, chemin: String) -> Dictionary:
			return {"nom": l.texte(a, "nom", chemin), "genre": l.texte(a, "genre", chemin),
					"n": l.nombre(a, "n", chemin), "e": l.nombre(a, "e", chemin),
					"base": l.nombre(a, "base", chemin) if a.has("base") else 0.0,
					"hauteur": l.nombre_positif(a, "hauteur", chemin)})
	var batiments := _objets_facultatifs(d, "batiments", ch, l, func(b: Dictionary, chemin: String) -> Dictionary:
			return {"nom": l.texte_facultatif(b, "nom", "", chemin), "genre": l.texte_facultatif(b, "genre", "", chemin),
					"base": l.nombre(b, "base", chemin) if b.has("base") else 0.0,
					"hauteur": l.nombre_positif(b, "hauteur", chemin), "points": _points(b, chemin, 3, l)})
	var ouvrages := _objets_facultatifs(d, "ouvrages", ch, l, func(o: Dictionary, chemin: String) -> Dictionary:
			return {"nom": l.texte_facultatif(o, "nom", "", chemin), "genre": l.texte(o, "genre", chemin),
					"base": l.nombre(o, "base", chemin) if o.has("base") else 0.0,
					"hauteur": l.nombre_positif(o, "hauteur", chemin), "largeur": l.nombre_positif(o, "largeur", chemin),
					"points": _points(o, chemin, 2, l)})
	var alignements := _objets_facultatifs(d, "alignements", ch, l, func(a: Dictionary, chemin: String) -> Dictionary:
			return {"nom": l.texte(a, "nom", chemin), "avant": l.texte(a, "avant", chemin),
					"arriere": l.texte(a, "arriere", chemin), "direction": l.nombre(a, "direction", chemin)})
	return {"feux": feux, "amers": amers, "batiments": batiments, "ouvrages": ouvrages, "alignements": alignements}


static func _canonique_bathymetrie(b: Dictionary, l: Lecteur) -> Dictionary:
	var g := l.objet(b, "grille", "bathymetrie.")
	var ch := "bathymetrie.grille."
	var grille := {"n_min": l.nombre(g, "n_min", ch), "e_min": l.nombre(g, "e_min", ch),
			"pas": l.nombre_positif(g, "pas", ch), "lignes": float(l.entier(g, "lignes", ch)),
			"colonnes": float(l.entier(g, "colonnes", ch))}
	var cotes := []
	var elements := l.tableau(g, "cotes", ch)
	for i in elements.size():
		if not l.valide():
			break
		if not est_nombre(elements[i]):
			l.echouer("%scotes[%d]" % [ch, i], "nombre fini attendu")
			break
		cotes.append(Lecteur.nombre_canonique(elements[i]))
	if l.valide() and (float(grille["lignes"]) < 2.0 or float(grille["colonnes"]) < 2.0):
		l.echouer(ch + "lignes", "au moins 2 lignes et 2 colonnes attendues")
	if l.valide() and cotes.size() != int(grille["lignes"]) * int(grille["colonnes"]):
		l.echouer(ch + "cotes", "lignes × colonnes cotes attendues")
	grille["cotes"] = cotes
	var chenaux := _objets_facultatifs(b, "chenaux", "bathymetrie.", l, func(o: Dictionary, chemin: String) -> Dictionary:
			var points := l.tableau(o, "points", chemin)
			if l.valide() and points.size() < 3:
				l.echouer(chemin + "points", "au moins 3 sommets attendus")
			var sommets := []
			for j in points.size():
				var point: Variant = points[j]
				if not l.valide():
					break
				if typeof(point) != TYPE_ARRAY or (point as Array).size() != 2 \
						or not est_nombre(point[0]) or not est_nombre(point[1]):
					l.echouer("%spoints[%d]" % [chemin, j], "[n, e] attendu (deux nombres finis)")
					break
				sommets.append([Lecteur.nombre_canonique(point[0]), Lecteur.nombre_canonique(point[1])])
			return {"nom": l.texte_facultatif(o, "nom", "", chemin), "cote": l.nombre(o, "cote", chemin),
					"largeur": l.nombre(o, "largeur", chemin), "points": sommets})
	var isobathes := []
	if b.has("isobathes"):
		var valeurs := l.tableau(b, "isobathes", "bathymetrie.")
		for i in valeurs.size():
			if not est_nombre(valeurs[i]):
				l.echouer("bathymetrie.isobathes[%d]" % i, "nombre fini attendu")
				break
			isobathes.append(Lecteur.nombre_canonique(valeurs[i]))
	return {"grille": grille, "chenaux": chenaux, "isobathes": isobathes}


static func _canonique_navires(m: Dictionary, l: Lecteur) -> Dictionary:
	var liste := []
	var elements := l.tableau(m, "navires")
	for i in elements.size():
		var chemin := "navires[%d]." % i
		var o := l.element_objet(elements, i, "navires")
		var nv := {}
		var nom := l.texte(o, "nom", chemin)
		nv["nom"] = nom
		nv["modele"] = l.texte_facultatif(o, "modele", "", chemin)
		nv["titre"] = l.texte_facultatif(o, "titre", nom, chemin)
		nv["type_navire"] = l.texte_facultatif(o, "type_navire", "", chemin)
		nv["joue"] = l.booleen(o, "joue", chemin)
		nv["Lpp"] = l.nombre_positif(o, "Lpp", chemin)
		nv["B"] = l.nombre_positif(o, "B", chemin)
		nv["d"] = l.nombre(o, "d", chemin)
		nv["nombre_safrans"] = float(l.entier(o, "nombre_safrans", chemin))
		nv["barre_max"] = l.nombre(o, "barre_max", chemin)
		if l.valide() and float(nv["barre_max"]) < 0.0:
			l.echouer(chemin + "barre_max", "nombre ≥ 0 attendu")
		nv["vitesse_barre"] = l.nombre(o, "vitesse_barre", chemin)
		nv["nombre_helices"] = float(l.entier(o, "nombre_helices", chemin))
		nv["regime_min"] = l.nombre(o, "regime_min", chemin)
		nv["regime_max"] = l.nombre(o, "regime_max", chemin)
		if l.valide() and float(nv["regime_min"]) > float(nv["regime_max"]):
			l.echouer(chemin + "regime_min", "regime_min ≤ regime_max attendu")
		var transmetteur := []
		var positions := l.tableau(o, "transmetteur", chemin)
		for j in positions.size():
			var chemin_position := "%stransmetteur[%d]." % [chemin, j]
			var p := l.element_objet(positions, j, chemin + "transmetteur")
			var position := l.texte(p, "position", chemin_position)
			var regime := l.nombre(p, "regime", chemin_position)
			var libelle := l.texte_facultatif(p, "libelle", position, chemin_position)
			# Pas variable (0.6.0) : pas de la position, fraction de P_D_max, facultatif (null : pas fixe).
			var pas: Variant = l.nombre_ou_null_facultatif(p, "pas", chemin_position)
			if l.valide() and not transmetteur.is_empty() and regime < float(transmetteur[-1]["regime"]):
				l.echouer(chemin + "transmetteur", "positions attendues par régime croissant")
			if not l.valide():
				return {}
			transmetteur.append({"position": position, "libelle": libelle, "regime": regime, "pas": pas})
		nv["transmetteur"] = transmetteur
		nv["commandes"] = l.textes(o, "commandes", chemin)
		# Bi-hélice (0.5.0) : hélices nommées et propulseurs latéraux, facultatifs (défaut : aucun) ; pas variable
		# (0.6.0) : type, P_D_max et regime de chaque hélice (défauts : « FPP », null, null), safrans nommés.
		nv["helices"] = _objets_facultatifs(o, "helices", chemin, l, func(h: Dictionary, ch: String) -> Dictionary:
				return {"nom": l.texte(h, "nom", ch), "y": l.nombre(h, "y", ch),
						"type": l.texte_facultatif(h, "type", HELICE_PAS_FIXE, ch),
						"P_D_max": l.nombre_ou_null_facultatif(h, "P_D_max", ch),
						"regime": l.nombre_ou_null_facultatif(h, "regime", ch),
						"pas_min": l.nombre_ou_null_facultatif(h, "pas_min", ch)})
		nv["propulseurs"] = _objets_facultatifs(o, "propulseurs", chemin, l,
				func(p: Dictionary, ch: String) -> Dictionary:
					return {"nom": l.texte(p, "nom", ch), "x": l.nombre(p, "x", ch),
							"poussee_max": l.nombre(p, "poussee_max", ch)})
		# 0.15.1 : mode requis des propulseurs (chaîne, défaut "") ; tirants d'eau mesurés (nombres, défaut []).
		nv["propulseurs_mode_requis"] = l.texte_facultatif(o, "propulseurs_mode_requis", "", chemin)
		nv["tirants"] = l.nombres_ou_null(o, "tirants", chemin) if o.has("tirants") else []
		if l.valide() and (nv["tirants"] as Array).has(null):
			l.echouer(chemin + "tirants", "nombres attendus")
		nv["safrans"] = _objets_facultatifs(o, "safrans", chemin, l, func(s: Dictionary, ch: String) -> Dictionary:
				return {"nom": l.texte(s, "nom", ch), "y": l.nombre(s, "y", ch)})
		# J20 (0.39.0) : antennes radar TX A, TX B (bande « X » ou « S », x, y depuis O, hauteur > 0 ; défaut []).
		nv["radars"] = _objets_facultatifs(o, "radars", chemin, l, func(r: Dictionary, ch: String) -> Dictionary:
				var bande := l.texte(r, "bande", ch)
				if l.valide() and bande != "X" and bande != "S":
					l.echouer(ch + "bande", "bande \"X\" ou \"S\" attendue")
				return {"bande": bande, "x": l.nombre(r, "x", ch), "y": l.nombre(r, "y", ch),
						"hauteur": l.nombre_positif(r, "hauteur", ch)})
		# J4 : air de lancement, facultatif (défaut null : non modélisé).
		nv["air_lancement"] = null
		if l.valide() and o.get("air_lancement") != null:
			var air := l.objet(o, "air_lancement", chemin)
			var ch_air := chemin + "air_lancement."
			var lu := {}
			for cle: String in ["pression_max", "pression_min", "pression_alarme"]:
				lu[cle] = l.nombre_positif(air, cle, ch_air)
			if l.valide() and not (float(lu["pression_min"]) <= float(lu["pression_alarme"])
					and float(lu["pression_alarme"]) <= float(lu["pression_max"])):
				l.echouer(chemin + "air_lancement", "pression_min ≤ pression_alarme ≤ pression_max attendu")
			nv["air_lancement"] = lu
		# J12a : passerelle et silhouette, facultatives (défaut null).
		nv["passerelle"] = null
		if l.valide() and o.get("passerelle") != null:
			var p := l.objet(o, "passerelle", chemin)
			var ch_p := chemin + "passerelle."
			var lue := {}
			for cle: String in ["x", "y_aileron", "hauteur_oeil", "chateau_arriere", "chateau_avant"]:
				lue[cle] = l.nombre(p, cle, ch_p)
			for cle: String in ["L_OA", "franc_bord", "chateau_hauteur"]:
				lue[cle] = l.nombre_positif(p, cle, ch_p)
			# J7 : plages de manœuvre avant et arrière, facultatives (défaut null).
			for plage: String in ["plage_avant", "plage_arriere"]:
				lue[plage] = null
				if l.valide() and p.get(plage) != null:
					var o_plage := l.objet(p, plage, ch_p)
					var ch_plage := ch_p + plage + "."
					lue[plage] = {"x": l.nombre(o_plage, "x", ch_plage),
							"hauteur_oeil": l.nombre_positif(o_plage, "hauteur_oeil", ch_plage),
							"borde": null}
					# 0.15.1 : yeux des points de vue au bordé (objet {x, y}, y ≥ 0, ou null ; défaut null).
					if l.valide() and o_plage.get("borde") != null:
						var o_borde := l.objet(o_plage, "borde", ch_plage)
						var borde := {"x": l.nombre(o_borde, "x", ch_plage + "borde."),
								"y": l.nombre(o_borde, "y", ch_plage + "borde.")}
						if l.valide() and float(borde["y"]) < 0.0:
							l.echouer(ch_plage + "borde.y", "nombre ≥ 0 attendu")
						lue[plage]["borde"] = borde
			nv["passerelle"] = lue
		# J7 : feux de navigation (défaut []) et sifflet (défaut null).
		nv["feux"] = _objets_facultatifs(o, "feux", chemin, l, func(f: Dictionary, ch: String) -> Dictionary:
				var nom_feu := _texte_non_vide(f, "nom", l, ch)
				return {"nom": nom_feu, "libelle": l.texte_facultatif(f, "libelle", nom_feu, ch),
						"couleur": l.texte(f, "couleur", ch), "x": l.nombre(f, "x", ch), "y": l.nombre(f, "y", ch),
						"z": l.nombre(f, "z", ch),
						"debut": l.nombre(f, "debut", ch) if f.has("debut") else 0.0,
						"fin": l.nombre(f, "fin", ch) if f.has("fin") else 0.0,
						"portee": l.nombre(f, "portee", ch) if f.has("portee") else 0.0})
		nv["puissance_max"] = null
		if l.valide() and o.get("puissance_max") != null:
			nv["puissance_max"] = l.nombre_positif(o, "puissance_max", chemin)
		nv["sifflet"] = null
		if l.valide() and o.get("sifflet") != null:
			var s := l.objet(o, "sifflet", chemin)
			nv["sifflet"] = {"frequence": l.nombre_positif(s, "frequence", chemin + "sifflet."),
					"portee": l.nombre_positif(s, "portee", chemin + "sifflet.")}
		# J8 : apparence du modèle 3D, table de chaînes et de nombres (défaut {}) ; 0.18.0 : avec l'objet imbriqué
		# « livrees » (nom → table de chaînes et de nombres).
		nv["apparence"] = {}
		if l.valide() and o.has("apparence"):
			nv["apparence"] = _apparence(l.objet(o, "apparence", chemin), chemin + "apparence.", l)
		# 0.18.0 : livrée appliquée (chaîne, défaut "").
		nv["livree"] = l.texte_facultatif(o, "livree", "", chemin)
		nv["nom_ais"] = l.texte_facultatif(o, "nom_ais", "", chemin)
		if not l.valide():
			return {}
		liste.append(nv)
	return {"type": NAVIRES, "navires": liste}


## Tableau facultatif d'objets (défaut []) : chaque élément est lu par `lire(objet, chemin de l'élément)`.
static func _objets_facultatifs(o: Dictionary, cle: String, chemin: String, l: Lecteur, lire: Callable) -> Array:
	var resultat := []
	if not o.has(cle) or not l.valide():
		return resultat
	var elements := l.tableau(o, cle, chemin)
	for j in elements.size():
		var element := l.element_objet(elements, j, chemin + cle)
		if not l.valide():
			return []
		resultat.append(lire.call(element, "%s%s[%d]." % [chemin, cle, j]))
		if not l.valide():
			return []
	return resultat


static func _canonique_accuse(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": ACCUSE, "id": l.entier_ou_null_facultatif(m, "id"), "ordres": null, "environnement": null,
			"navire": null, "zones": null, "feux": null, "marques": null, "pilote": null}
	if l.valide() and m.get("ordres") != null:
		c["ordres"] = _table_nombres(l.objet(m, "ordres"), "ordres.", l)
	if l.valide() and m.get("environnement") != null:
		c["environnement"] = l.reglages(m, "environnement")
	if l.valide():
		c["navire"] = _texte_ou_null(m, "navire", l)
	# 0.22.0 : zones d'environnement retenues (réponse à zones).
	if l.valide() and m.get("zones") != null:
		c["zones"] = _zones_environnement(m, "zones", "", false, l)
	if l.valide() and m.get("feux") != null:
		c["feux"] = _table_nombres(l.objet(m, "feux"), "feux.", l)
	if l.valide() and m.get("marques") != null:
		c["marques"] = l.marques(m, "marques")
	if l.valide() and m.get("pilote") != null:
		c["pilote"] = l.pilote(m, "pilote")
	return c


## Champs numériques d'un état de navire, dans l'ordre de la spécification : nombres ou null, obligatoires.
const _NOMBRES_NAVIRE: Array[String] = [
	"n", "e", "lat", "lon", "cap_grille", "cap_vrai", "u", "v", "r", "vitesse_fond", "route_fond", "vitesse_surface",
]


static func _canonique_etat(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": ETAT}
	c["pas"] = float(l.entier(m, "pas"))
	c["heure"] = l.nombre(m, "heure")
	c["pause"] = l.booleen(m, "pause")
	c["acceleration"] = l.nombre(m, "acceleration")
	c["retard"] = l.nombre(m, "retard")
	c["acceleration_effective"] = l.nombre_ou_null_facultatif(m, "acceleration_effective")
	c["retard_abandonne"] = _nombre_facultatif(m, "retard_abandonne", 0.0, "", l)
	var navires := []
	var elements := l.tableau(m, "navires")
	for i in elements.size():
		var chemin := "navires[%d]." % i
		var o := l.element_objet(elements, i, "navires")
		var nv := {"nom": l.texte(o, "nom", chemin)}
		for cle in _NOMBRES_NAVIRE:
			nv[cle] = l.nombre_ou_null(o, cle, chemin)
		nv["u_eau"] = l.nombre_ou_null_facultatif(o, "u_eau", chemin)
		# Marée au navire et visibilité locale, comme le flux monde (vue 3D de tout_en_un ; défaut null).
		nv["maree"] = l.nombre_ou_null_facultatif(o, "maree", chemin)
		nv["visibilite"] = l.nombre_ou_null_facultatif(o, "visibilite", chemin)
		if l.valide() and nv["visibilite"] != null and float(nv["visibilite"]) <= 0.0:
			l.echouer(chemin + "visibilite", "nombre > 0, ou null, attendu")
		nv["ciel"] = _ciel_facultatif(o, chemin, l)
		nv["v_avant"] = l.nombre_ou_null_facultatif(o, "v_avant", chemin)
		nv["v_arriere"] = l.nombre_ou_null_facultatif(o, "v_arriere", chemin)
		# J3 : gîte et vitesse de roulis, facultatives (défaut 0 : navire en 3DDL ou serveur antérieur).
		# 0.18.0 : tangage et pilonnement illustratifs d'un PNJ (défaut 0).
		for cle: String in ["gite", "p", "tangage", "pilonnement"]:
			nv[cle] = l.nombre_ou_null(o, cle, chemin) if o.has(cle) else 0.0
		_canonique_commandes(o, chemin, nv, l)
		# J5 : petits fonds (défaut null : eau profonde, serveur antérieur).
		for cle: String in ["sonde", "hsq", "squat"]:
			nv[cle] = l.nombre_ou_null_facultatif(o, cle, chemin)
		# 0.15.1 : sondes des deux transducteurs (défaut []).
		nv["sondes"] = l.nombres_ou_null(o, "sondes", chemin) if o.has("sondes") else []
		# J6a : propulseurs latéraux en service (entier ou null, défaut null).
		nv["en_service"] = l.entier_ou_null_facultatif(o, "en_service", chemin)
		# 0.18.0 : route d'un PNJ (objet {point, phase}, défaut null : sans route).
		nv["route"] = _etat_route(o, chemin, l)
		nv["statut"] = _statut_trafic(o, chemin, l)        # 0.26.0 : statut en vigueur du trafic (défaut "")
		if not l.valide():
			return {}
		navires.append(nv)
	c["navires"] = navires
	c["environnement"] = _environnement_facultatif(m, l)
	c["soleil"] = _soleil_facultatif(m, l)
	c["lune"] = _lune_facultative(m, l)
	# 0.15.2 : numéro de l'exercice servi (entier, défaut 0).
	c["exercice"] = float(l.entier(m, "exercice")) if m.has("exercice") else 0.0
	# 0.16.0 : temps déclenché (défaut vrai) ; heure d'éclairage (décalage, transition, changement).
	c["declenche"] = l.booleen(m, "declenche") if m.has("declenche") else true
	c["eclairage"] = _eclairage_flux(m, l)
	_parties(m, c, l)
	# 0.29.0 : comme monde.portes_fermees (fenêtre tout_en_un, mode labo ; absent = aucune).
	c["portes_fermees"] = l.textes(m, "portes_fermees") if m.has("portes_fermees") else []
	return c


## 0.18.0 : route publiée d'un navire de l'état ({"point": entier, "phase": PHASES_ROUTE}), facultative (null).
static func _etat_route(o: Dictionary, chemin: String, l: Lecteur) -> Variant:
	if not l.valide() or o.get("route") == null:
		return null
	var r := l.objet(o, "route", chemin)
	var ch := chemin + "route."
	var c := {"point": float(l.entier(r, "point", ch)), "phase": l.texte(r, "phase", ch)}
	if l.valide() and not PHASES_ROUTE.has(c["phase"]):
		l.echouer(ch + "phase", "phase parmi %s attendue" % ", ".join(PHASES_ROUTE))
	return c


## 0.18.0 : découpage d'un datagramme etat ou monde : partie (entier, défaut 0) et parties (entier ≥ 1, défaut 1),
## partie < parties ; rangés dans `c`.
static func _parties(m: Dictionary, c: Dictionary, l: Lecteur) -> void:
	c["partie"] = _entier_facultatif(m, "partie", 0.0, "", l)
	c["parties"] = _entier_facultatif(m, "parties", 1.0, "", l)
	if l.valide() and float(c["parties"]) < 1.0:
		l.echouer("parties", "entier ≥ 1 attendu")
	if l.valide() and float(c["partie"]) >= float(c["parties"]):
		l.echouer("partie", "entier de 0 à parties − 1 attendu")


## Champs de l'état des commandes d'un navire (CHAMPS_ETAT_COMMANDES de protocole.py : barres, régimes, pas, leviers,
## modes, propulseurs, puissances, drapeaux, air, alarmes machine, alertes, fige, choisis, feux, marques), communs à
## etat.navires[] et à instruments.navire (0.16.0), lus dans `o` et rangés dans `nv`.
static func _canonique_commandes(o: Dictionary, chemin: String, nv: Dictionary, l: Lecteur) -> void:
	nv["barre_ordonnee"] = l.nombre_ou_null(o, "barre_ordonnee", chemin)
	nv["barres"] = l.nombres_ou_null(o, "barres", chemin)
	nv["regime_ordonne"] = l.nombre_ou_null(o, "regime_ordonne", chemin)
	nv["regimes"] = l.nombres_ou_null(o, "regimes", chemin)
	# Bi-hélice (0.5.0) : régime ordonné de chaque hélice, facultatif (défaut : regime_ordonne répété autant de
	# fois que regimes) ; propulseurs latéraux, facultatifs (défaut []).
	if o.has("regimes_ordonnes"):
		nv["regimes_ordonnes"] = l.nombres_ou_null(o, "regimes_ordonnes", chemin)
	else:
		var repetes := []
		for _helice in (nv["regimes"] as Array).size():
			repetes.append(nv["regime_ordonne"])
		nv["regimes_ordonnes"] = repetes
	nv["propulseurs"] = _objets_facultatifs(o, "propulseurs", chemin, l,
			func(p: Dictionary, ch: String) -> Dictionary:
				return {"nom": l.texte(p, "nom", ch), "ordre": l.nombre_ou_null(p, "ordre", ch),
						"reel": l.nombre_ou_null(p, "reel", ch),
						"poussee": l.nombre_ou_null_facultatif(p, "poussee", ch)})
	# Pas variable (0.6.0) : pas ordonnés et réels, puissances (défaut : [], navire à pas fixe ou serveur
	# antérieur), drapeaux (défaut : []) ; barres ordonnées par safran (défaut : barre_ordonnee répétée autant de
	# fois que barres).
	for cle: String in ["pas_ordonnes", "pas", "puissances"]:
		nv[cle] = l.nombres_ou_null(o, cle, chemin) if o.has(cle) else []
	nv["drapeaux"] = l.booleens(o, "drapeaux", chemin) if o.has("drapeaux") else []
	if o.has("barres_ordonnees"):
		nv["barres_ordonnees"] = l.nombres_ou_null(o, "barres_ordonnees", chemin)
	else:
		var barres := []
		for _safran in (nv["barres"] as Array).size():
			barres.append(nv["barre_ordonnee"])
		nv["barres_ordonnees"] = barres
	# J4 : leviers et modes des lignes à pas variable, air de lancement et alarmes de la machine (défauts : [],
	# [], null, false, []).
	nv["leviers"] = l.nombres_ou_null(o, "leviers", chemin) if o.has("leviers") else []
	nv["modes"] = l.textes(o, "modes", chemin) if o.has("modes") else []
	nv["pression_air"] = l.nombre_ou_null_facultatif(o, "pression_air", chemin)
	nv["compresseurs_air"] = l.booleen(o, "compresseurs_air", chemin) if o.has("compresseurs_air") else false
	nv["alarmes_machine"] = l.textes(o, "alarmes_machine", chemin) if o.has("alarmes_machine") else []
	nv["alertes"] = l.textes(o, "alertes", chemin)
	# 0.15.1 : propulseurs choisis en service (masque, entier ou null, défaut null).
	nv["choisis"] = l.entier_ou_null_facultatif(o, "choisis", chemin)
	# J6a : navire figé par un contact (défaut null).
	nv["fige"] = null
	if l.valide() and o.get("fige") != null:
		var f := l.objet(o, "fige", chemin)
		nv["fige"] = {"cause": l.texte(f, "cause", chemin + "fige."), "objet": l.texte(f, "objet", chemin + "fige.")}
	# J7 : feux allumés (entier, défaut 0).
	nv["feux"] = float(l.entier(o, "feux", chemin)) if o.has("feux") else 0.0
	# 0.15.1 : marques de jour (défaut "").
	nv["marques"] = l.marques(o, "marques", chemin) if o.has("marques") else ""


## Réglages d'environnement facultatifs d'un flux (calme et défauts de la météo s'ils manquent).
static func _environnement_facultatif(m: Dictionary, l: Lecteur) -> Dictionary:
	if m.has("environnement"):
		return l.reglages(m, "environnement")
	return {"vent": {"vitesse": 0.0, "direction": 0.0}, "courant": {"vitesse": 0.0, "direction": 0.0},
			"visibilite": VISIBILITE_DEFAUT, "nuages": NUAGES_DEFAUT, "pluie": PLUIE_DEFAUT, "rafales": RAFALES_MIN}


## J12a : soleil, facultatif (défaut null).
static func _soleil_facultatif(m: Dictionary, l: Lecteur) -> Variant:
	if not l.valide() or m.get("soleil") == null:
		return null
	var s := l.objet(m, "soleil")
	return {"hauteur": l.nombre(s, "hauteur", "soleil."), "azimut": l.nombre(s, "azimut", "soleil.")}


## 0.22.0 (J12) : Lune, facultative (défaut null) : {hauteur, azimut (rad), fraction (0 à 1), croissante (défaut vrai)}.
static func _lune_facultative(m: Dictionary, l: Lecteur) -> Variant:
	if not l.valide() or m.get("lune") == null:
		return null
	var s := l.objet(m, "lune")
	return {"hauteur": l.nombre(s, "hauteur", "lune."), "azimut": l.nombre(s, "azimut", "lune."),
			"fraction": l.fraction(s, "fraction", "lune."),
			"croissante": l.booleen(s, "croissante", "lune.") if s.has("croissante") else true}


## Orientation du ciel étoilé vue du navire, facultative (défaut null) : quatre nombres (quaternion x, y, z, w).
static func _ciel_facultatif(o: Dictionary, chemin: String, l: Lecteur) -> Variant:
	if not l.valide() or o.get("ciel") == null:
		return null
	var q := l.nombres_ou_null(o, "ciel", chemin)
	if l.valide() and (q.size() != 4 or q.has(null)):
		l.echouer(chemin + "ciel", "tableau de 4 nombres attendu")
	return q


## 0.16.0 : heure d'éclairage d'un flux (etat, monde) : {decalage (s, défaut 0), transition (s ≥ 0, défaut
## TRANSITION_ECLAIRAGE_DEFAUT), changement (entier, défaut 0)}, objet entier par défaut s'il manque.
static func _eclairage_flux(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"decalage": 0.0, "transition": TRANSITION_ECLAIRAGE_DEFAUT, "changement": 0.0}
	if not l.valide() or not m.has("eclairage"):
		return c
	var e := l.objet(m, "eclairage")
	if e.has("decalage"):
		c["decalage"] = l.nombre(e, "decalage", "eclairage.")
	c["transition"] = _non_negatif_facultatif(e, "transition", TRANSITION_ECLAIRAGE_DEFAUT, "eclairage.", l)
	if e.has("changement"):
		c["changement"] = float(l.entier(e, "changement", "eclairage."))
	return c


## 0.16.0 : flux monde (fenêtres de vue) : par navire, ce qui se voit de l'extérieur (spécification § 7).
static func _canonique_monde(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": MONDE}
	c["pas"] = float(l.entier(m, "pas"))
	c["heure"] = l.nombre(m, "heure")
	c["pause"] = l.booleen(m, "pause")
	c["exercice"] = float(l.entier(m, "exercice")) if m.has("exercice") else 0.0
	c["declenche"] = l.booleen(m, "declenche") if m.has("declenche") else true
	var navires := []
	var elements := l.tableau(m, "navires")
	for i in elements.size():
		var chemin := "navires[%d]." % i
		var o := l.element_objet(elements, i, "navires")
		var nv := {"nom": l.texte(o, "nom", chemin)}
		for cle: String in ["n", "e", "cap_grille", "cap_vrai", "u", "v", "r"]:
			nv[cle] = l.nombre_ou_null(o, cle, chemin)
		for cle: String in ["gite", "p", "tangage", "pilonnement", "vitesse_surface"]:
			nv[cle] = l.nombre_ou_null(o, cle, chemin) if o.has(cle) else 0.0
		for cle: String in ["regimes", "pas"]:
			nv[cle] = l.nombres_ou_null(o, cle, chemin) if o.has(cle) else []
		nv["feux"] = float(l.entier(o, "feux", chemin)) if o.has("feux") else 0.0
		nv["marques"] = l.marques(o, "marques", chemin) if o.has("marques") else ""
		# 0.22.0 : marée au navire (m au-dessus du ZH de référence, nombre ou null) ; visibilité locale (> 0 ou null).
		nv["maree"] = l.nombre_ou_null_facultatif(o, "maree", chemin)
		nv["visibilite"] = l.nombre_ou_null_facultatif(o, "visibilite", chemin)
		if l.valide() and nv["visibilite"] != null and float(nv["visibilite"]) <= 0.0:
			l.echouer(chemin + "visibilite", "nombre > 0, ou null, attendu")
		nv["ciel"] = _ciel_facultatif(o, chemin, l)
		if not l.valide():
			return {}
		navires.append(nv)
	c["navires"] = navires
	c["environnement"] = _environnement_facultatif(m, l)
	c["soleil"] = _soleil_facultatif(m, l)
	c["lune"] = _lune_facultative(m, l)
	c["eclairage"] = _eclairage_flux(m, l)
	_parties(m, c, l)
	# 0.29.0 : id des portes d'écluse fermées visibles en cabine (absent = aucune).
	c["portes_fermees"] = l.textes(m, "portes_fermees") if m.has("portes_fermees") else []
	return c


## 0.16.0 : flux instruments (fenêtres d'instruments et de commande) : le navire de la cabine, état des commandes,
## instruments en service, afficheurs éteints, AIS, fenêtre aux commandes ; aucune mesure (spécification § 7).
static func _canonique_instruments(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := {"type": INSTRUMENTS_FLUX}
	c["pas"] = float(l.entier(m, "pas"))
	c["heure"] = l.nombre(m, "heure")
	c["pause"] = l.booleen(m, "pause")
	c["exercice"] = float(l.entier(m, "exercice")) if m.has("exercice") else 0.0
	c["declenche"] = l.booleen(m, "declenche") if m.has("declenche") else true
	var o := l.objet(m, "navire")
	if not l.valide():
		return {}
	var ch := "navire."
	var nv := {"nom": l.texte(o, "nom", ch)}
	_canonique_commandes(o, ch, nv, l)
	nv["instruments"] = l.textes(o, "instruments", ch) if o.has("instruments") else _instruments_defaut()
	nv["afficheurs_allumes"] = l.textes(o, "afficheurs_allumes", ch) if o.has("afficheurs_allumes") else []
	nv["ais"] = {"en_service": true, "statut": 0.0, "destination": "", "tirant": 0.0, "eta": "", "personnes": 0.0}
	if l.valide() and o.has("ais"):
		var a := l.objet(o, "ais", ch)
		var cha := ch + "ais."
		nv["ais"] = {"en_service": l.booleen(a, "en_service", cha) if a.has("en_service") else true,
				"statut": float(l.entier(a, "statut", cha)) if a.has("statut") else 0.0,
				# 0.20.0 (J11b) : données de voyage (défauts : non disponibles).
				"destination": l.texte_facultatif(a, "destination", "", cha),
				"tirant": l.nombre(a, "tirant", cha) if a.has("tirant") else 0.0,
				"eta": l.texte_facultatif(a, "eta", "", cha),
				"personnes": float(l.entier(a, "personnes", cha)) if a.has("personnes") else 0.0}
		if l.valide() and float(nv["ais"]["tirant"]) < 0.0:
			l.echouer(cha + "tirant", "nombre positif ou nul attendu")
	if not l.valide():
		return {}
	c["navire"] = nv
	c["soleil"] = _soleil_facultatif(m, l)
	c["lune"] = _lune_facultative(m, l)
	return c


## Table libre nom → nombre (ordres) : toutes les entrées, valeurs en flottants.
## J8 : table libre nom → chaîne ou nombre fini (navires[].apparence), nombres sous leur forme canonique.
static func _table_chaines_nombres(valeurs: Dictionary, chemin: String, l: Lecteur) -> Dictionary:
	var resultat := {}
	for nom: Variant in valeurs:
		var valeur: Variant = valeurs[nom]
		if typeof(valeur) == TYPE_STRING:
			resultat[nom] = valeur
		elif est_nombre(valeur):
			resultat[nom] = Lecteur.nombre_canonique(valeur)
		else:
			l.echouer(chemin + str(nom), "chaîne ou nombre fini attendu")
			return {}
	return resultat


## 0.18.0 : apparence d'un navire (navires[].apparence) : table de chaînes et de nombres, et l'objet imbriqué
## « livrees » (nom de la livrée → table de chaînes et de nombres, tables [apparence.livrees.<nom>] de navire.toml).
static func _apparence(valeurs: Dictionary, chemin: String, l: Lecteur) -> Dictionary:
	var simples := valeurs.duplicate()
	simples.erase("livrees")
	var resultat := _table_chaines_nombres(simples, chemin, l)
	if l.valide() and valeurs.has("livrees"):
		var livrees := l.objet(valeurs, "livrees", chemin)
		var lues := {}
		for nom: Variant in livrees:
			if not l.valide():
				break
			var ch := "%slivrees.%s" % [chemin, nom]
			if typeof(livrees[nom]) != TYPE_DICTIONARY:
				l.echouer(ch, "objet attendu")
				break
			lues[nom] = _table_chaines_nombres(livrees[nom], ch + ".", l)
		resultat["livrees"] = lues
	return resultat if l.valide() else {}


static func _table_nombres(valeurs: Dictionary, chemin: String, l: Lecteur) -> Dictionary:
	var resultat := {}
	for nom: Variant in valeurs:
		if not est_nombre(valeurs[nom]):
			l.echouer(chemin + str(nom), "nombre fini attendu")
			return {}
		resultat[nom] = Lecteur.nombre_canonique(valeurs[nom])
	return resultat


## Jeton de session : exactement 32 chiffres hexadécimaux (0–9, a–f, A–F), sans signe ni préfixe.
static func _jeton_valide(jeton: String) -> bool:
	if jeton.length() != 32:
		return false
	for i in jeton.length():
		var code := jeton.unicode_at(i)
		var chiffre := code >= 48 and code <= 57
		var lettre := (code >= 97 and code <= 102) or (code >= 65 and code <= 70)
		if not chiffre and not lettre:
			return false
	return true


# --- Lecture : objets typés du poste ------------------------------------------------------------

## bienvenue → Bienvenue ; défaut consigné dans le lecteur.
static func lire_bienvenue(m: Dictionary, l: Lecteur) -> Bienvenue:
	var b := Bienvenue.new()
	var c := _canonique_bienvenue(m, l)
	if not l.valide():
		return b
	b.protocole = int(c["protocole"])
	b.serveur = c["serveur"]
	b.version = c["version"]
	b.session = c["session"]
	b.port_udp = int(c["port_udp"])
	b.dt = c["dt"]
	b.periode_etats = c["periode_etats"]
	b.scenario_nom = c["scenario"]["nom"]
	b.scenario_titre = c["scenario"]["titre"]
	b.role = c["role"]
	b.navire_joue = c["navire_joue"]
	b.fenetre_id = c["fenetre_id"]
	if c["reseau"] != null:
		b.reseau_publie = true
		for adresse: Variant in c["reseau"]["adresses"]:
			b.reseau_adresses.append(str(adresse))
		b.reseau_port_tcp = int(c["reseau"]["port_tcp"])
		b.reseau_local = c["reseau"]["local"]
	return b


## zone → Zone ; défaut consigné dans le lecteur.
static func lire_zone(m: Dictionary, l: Lecteur) -> Zone:
	var z := Zone.new()
	var c := _canonique_zone(m, l)
	if not l.valide():
		return z
	z.nom = c["nom"]
	z.titre = c["titre"]
	z.synthetique = c["synthetique"]
	z.centre_lat = c["centre"]["lat"]
	z.centre_lon = c["centre"]["lon"]
	z.n_min = c["emprise"]["n_min"]
	z.n_max = c["emprise"]["n_max"]
	z.e_min = c["emprise"]["e_min"]
	z.e_max = c["emprise"]["e_max"]
	z.profondeur = NAN if c["profondeur"] == null else float(c["profondeur"])
	if c["bathymetrie"] != null:
		var b: Dictionary = c["bathymetrie"]
		var bathymetrie := Bathymetrie.new()
		bathymetrie.n_min = b["grille"]["n_min"]
		bathymetrie.e_min = b["grille"]["e_min"]
		bathymetrie.pas = b["grille"]["pas"]
		bathymetrie.lignes = int(b["grille"]["lignes"])
		bathymetrie.colonnes = int(b["grille"]["colonnes"])
		bathymetrie.cotes = PackedFloat64Array(b["grille"]["cotes"])
		for o: Dictionary in b["chenaux"]:
			var chenal := Chenal.new()
			chenal.nom = o["nom"]
			chenal.cote = o["cote"]
			chenal.largeur = o["largeur"]
			for point: Array in o["points"]:
				chenal.n.append(point[0])
				chenal.e.append(point[1])
			bathymetrie.chenaux.append(chenal)
		bathymetrie.isobathes = PackedFloat64Array(b["isobathes"])
		z.bathymetrie = bathymetrie
	for t: Dictionary in c["terres"]:
		var terre := Terre.new()
		terre.nom = t["nom"]
		terre.genre = t["genre"]
		terre.altitude = t["altitude"]
		for point: Array in t["points"]:
			terre.n.append(point[0])
			terre.e.append(point[1])
		for anneau: Array in t["trous"]:
			var tn := PackedFloat64Array()
			var te := PackedFloat64Array()
			for point: Array in anneau:
				tn.append(point[0])
				te.append(point[1])
			terre.trous_n.append(tn)
			terre.trous_e.append(te)
		for indice: Variant in t["triangles"]:
			terre.triangles.append(int(indice))
		z.terres.append(terre)
	for b: Dictionary in c["balises"]:
		var balise := Balise.new()
		balise.nom = b["nom"]
		balise.genre = b["genre"]
		balise.n = b["n"]
		balise.e = b["e"]
		balise.lat = b["lat"]
		balise.lon = b["lon"]
		balise.forme = b["forme"]
		balise.couleurs = b["couleurs"]
		z.balises.append(balise)
	z.attributions = PackedStringArray(c["attributions"])
	if c["decor"] != null:
		z.decor = _lire_decor(c["decor"])
	z.maree = c["maree"]
	if c["paquet"] != null:
		var paquet := PaquetZone.new()
		paquet.empreinte = c["paquet"]["empreinte"]
		paquet.chemin = c["paquet"]["chemin"]
		for f: Dictionary in c["paquet"]["fichiers"]:
			var fichier := FichierPaquet.new()
			fichier.chemin = f["chemin"]
			fichier.role = f["role"]
			fichier.taille = int(f["taille"])
			fichier.sha256 = f["sha256"]
			fichier.titre = f["titre"]
			fichier.echelle = int(f["echelle"])
			paquet.fichiers.append(fichier)
		z.paquet = paquet
	z.plan_nom = c["plan"]["nom"]
	z.plan_proj = c["plan"]["proj"]
	return z


## 0.19.0 (J11) : carte complète d'une zone (fichier publié du paquet, rôle « affichage » : message « zone » complet,
## trop long pour une ligne TCP) → Zone ; défaut consigné dans le lecteur. Lecture par la classe JSON de Godot
## (rapide ; positions d'affichage au centimètre, sans comparaison au bit près).
static func lire_zone_complete(texte: String, l: Lecteur) -> Zone:
	var valeur: Variant = JSON.parse_string(texte)
	if typeof(valeur) != TYPE_DICTIONARY or str((valeur as Dictionary).get("type", "")) != ZONE:
		l.echouer("carte complète", "message « zone » attendu")
		return Zone.new()
	var z := lire_zone(valeur as Dictionary, l)
	z.complete = l.valide()
	return z


## 0.19.0 : fichier_morceau → Dictionary canonique ; défaut consigné dans le lecteur.
static func lire_morceau(m: Dictionary, l: Lecteur) -> Dictionary:
	return _canonique_morceau(m, l)


static func _lire_decor(d: Dictionary) -> Decor:
	var decor := Decor.new()
	for f: Dictionary in d["feux"]:
		var feu := Feu.new()
		for cle: String in ["nom", "n", "e", "hauteur", "caractere", "couleur", "portee", "support", "balise"]:
			feu.set(cle, f[cle])
		feu.phases = PackedFloat64Array(f["phases"])
		for s: Dictionary in f["secteurs"]:
			feu.secteurs.append([float(s["debut"]), float(s["fin"]), str(s["couleur"])])
		decor.feux.append(feu)
	for a: Dictionary in d["amers"]:
		var amer := Amer.new()
		for cle: String in ["nom", "genre", "n", "e", "base", "hauteur"]:
			amer.set(cle, a[cle])
		decor.amers.append(amer)
	for section: String in ["batiments", "ouvrages"]:
		for o: Dictionary in d[section]:
			var volume := Volume.new()
			for cle: String in ["nom", "genre", "base", "hauteur"]:
				volume.set(cle, o[cle])
			volume.largeur = float(o.get("largeur", 0.0))
			for point: Array in o["points"]:
				volume.n.append(point[0])
				volume.e.append(point[1])
			(decor.batiments if section == "batiments" else decor.ouvrages).append(volume)
	for a: Dictionary in d["alignements"]:
		var alignement := Alignement.new()
		for cle: String in ["nom", "avant", "arriere", "direction"]:
			alignement.set(cle, a[cle])
		decor.alignements.append(alignement)
	return decor


## navires → Navires ; défaut consigné dans le lecteur.
static func lire_navires(m: Dictionary, l: Lecteur) -> Navires:
	var resultat := Navires.new()
	var c := _canonique_navires(m, l)
	if not l.valide():
		return resultat
	for o: Dictionary in c["navires"]:
		var nv := DescriptionNavire.new()
		nv.nom = o["nom"]
		nv.modele = o["modele"]
		nv.titre = o["titre"]
		nv.type_navire = o["type_navire"]
		nv.joue = o["joue"]
		nv.Lpp = o["Lpp"]
		nv.B = o["B"]
		nv.d = o["d"]
		nv.nombre_safrans = int(o["nombre_safrans"])
		nv.barre_max = o["barre_max"]
		nv.vitesse_barre = o["vitesse_barre"]
		nv.nombre_helices = int(o["nombre_helices"])
		nv.regime_min = o["regime_min"]
		nv.regime_max = o["regime_max"]
		for p: Dictionary in o["transmetteur"]:
			var position := PositionTransmetteur.new()
			position.position = p["position"]
			position.libelle = p["libelle"]
			position.regime = p["regime"]
			position.pas = NAN if p["pas"] == null else float(p["pas"])
			nv.transmetteur.append(position)
		nv.commandes = PackedStringArray(o["commandes"])
		for h: Dictionary in o["helices"]:
			var helice := Helice.new()
			helice.nom = h["nom"]
			helice.y = h["y"]
			helice.type = h["type"]
			helice.P_D_max = NAN if h["P_D_max"] == null else float(h["P_D_max"])
			helice.regime = NAN if h["regime"] == null else float(h["regime"])
			helice.pas_min = NAN if h["pas_min"] == null else float(h["pas_min"])
			nv.helices.append(helice)
		for s: Dictionary in o["safrans"]:
			var safran := Safran.new()
			safran.nom = s["nom"]
			safran.y = s["y"]
			nv.safrans.append(safran)
		for p: Dictionary in o["propulseurs"]:
			var propulseur := Propulseur.new()
			propulseur.nom = p["nom"]
			propulseur.x = p["x"]
			propulseur.poussee_max = p["poussee_max"]
			nv.propulseurs.append(propulseur)
		nv.propulseurs_mode_requis = o["propulseurs_mode_requis"]
		nv.tirants = PackedFloat64Array(o["tirants"])
		if o["air_lancement"] != null:
			nv.air_lancement = AirLancement.new()
			nv.air_lancement.pression_max = o["air_lancement"]["pression_max"]
			nv.air_lancement.pression_min = o["air_lancement"]["pression_min"]
			nv.air_lancement.pression_alarme = o["air_lancement"]["pression_alarme"]
		if o["passerelle"] != null:
			var p: Dictionary = o["passerelle"]
			nv.passerelle = Passerelle.new()
			for cle: String in ["x", "y_aileron", "hauteur_oeil", "L_OA", "franc_bord", "chateau_arriere",
					"chateau_avant", "chateau_hauteur"]:
				nv.passerelle.set(cle, float(p[cle]))
			if p["plage_avant"] != null:
				nv.passerelle.plage_avant_x = p["plage_avant"]["x"]
				nv.passerelle.plage_avant_hauteur = p["plage_avant"]["hauteur_oeil"]
				if p["plage_avant"]["borde"] != null:
					nv.passerelle.plage_avant_borde_x = p["plage_avant"]["borde"]["x"]
					nv.passerelle.plage_avant_borde_y = p["plage_avant"]["borde"]["y"]
			if p["plage_arriere"] != null:
				nv.passerelle.plage_arriere_x = p["plage_arriere"]["x"]
				nv.passerelle.plage_arriere_hauteur = p["plage_arriere"]["hauteur_oeil"]
				if p["plage_arriere"]["borde"] != null:
					nv.passerelle.plage_arriere_borde_x = p["plage_arriere"]["borde"]["x"]
					nv.passerelle.plage_arriere_borde_y = p["plage_arriere"]["borde"]["y"]
		for f: Dictionary in o["feux"]:
			var feu := FeuNavire.new()
			for cle: String in ["nom", "libelle", "couleur"]:
				feu.set(cle, str(f[cle]))
			for cle: String in ["x", "y", "z", "debut", "fin", "portee"]:
				feu.set(cle, float(f[cle]))
			nv.feux.append(feu)
		nv.puissance_max = NAN if o["puissance_max"] == null else float(o["puissance_max"])
		nv.apparence = (o["apparence"] as Dictionary).duplicate(true)
		nv.livree = o["livree"]
		nv.nom_ais = o["nom_ais"]
		nv.radars.assign(o["radars"])
		if o["sifflet"] != null:
			nv.sifflet_frequence = o["sifflet"]["frequence"]
			nv.sifflet_portee = o["sifflet"]["portee"]
		resultat.liste.append(nv)
	return resultat


## etat → Etat ; défaut consigné dans le lecteur. Un nombre null d'un navire (calcul divergent) rend l'état
## illisible pour le poste (« navires[0].n : nombre fini attendu »), sauf route_fond, v_avant et v_arriere (NAN).
static func lire_etat(m: Dictionary, l: Lecteur) -> Etat:
	var etat := Etat.new()
	var c := _canonique_etat(m, l)
	if not l.valide():
		return etat
	_lire_entete_flux(c, etat)
	etat.flux = ETAT
	etat.acceleration = c["acceleration"]
	etat.retard = c["retard"]
	etat.acceleration_effective = NAN if c["acceleration_effective"] == null else float(c["acceleration_effective"])
	etat.retard_abandonne = c["retard_abandonne"]
	var navires: Array = c["navires"]
	for i in navires.size():
		var o: Dictionary = navires[i]
		var chemin := "navires[%d]." % i
		var en := EtatNavire.new()
		en.nom = o["nom"]
		en.n = _fini(o, "n", chemin, l)
		en.e = _fini(o, "e", chemin, l)
		en.lat = _fini(o, "lat", chemin, l)
		en.lon = _fini(o, "lon", chemin, l)
		en.cap_grille = _fini(o, "cap_grille", chemin, l)
		en.cap_vrai = _fini(o, "cap_vrai", chemin, l)
		en.u = _fini(o, "u", chemin, l)
		en.v = _fini(o, "v", chemin, l)
		en.r = _fini(o, "r", chemin, l)
		en.vitesse_fond = _fini(o, "vitesse_fond", chemin, l)
		en.route_fond = NAN if o["route_fond"] == null else float(o["route_fond"])
		en.vitesse_surface = _fini(o, "vitesse_surface", chemin, l)
		en.u_eau_verite = NAN if o["u_eau"] == null else float(o["u_eau"])
		en.maree = NAN if o["maree"] == null else float(o["maree"])
		en.visibilite = NAN if o["visibilite"] == null else float(o["visibilite"])
		if o["ciel"] != null:
			en.ciel = Quaternion(o["ciel"][0], o["ciel"][1], o["ciel"][2], o["ciel"][3])
		en.v_avant = NAN if o["v_avant"] == null else float(o["v_avant"])
		en.v_arriere = NAN if o["v_arriere"] == null else float(o["v_arriere"])
		en.gite = _fini(o, "gite", chemin, l)
		en.p = _fini(o, "p", chemin, l)
		en.tangage = _fini(o, "tangage", chemin, l)
		en.pilonnement = _fini(o, "pilonnement", chemin, l)
		_lire_commandes(o, chemin, en, l)
		en.sonde = NAN if o["sonde"] == null else float(o["sonde"])
		en.hsq = NAN if o["hsq"] == null else float(o["hsq"])
		en.squat = NAN if o["squat"] == null else float(o["squat"])
		for sonde: Variant in o["sondes"]:
			en.sondes.append(NAN if sonde == null else float(sonde))
		en.en_service = -1 if o["en_service"] == null else int(o["en_service"])
		if o["route"] != null:
			en.route = {"point": int(o["route"]["point"]), "phase": str(o["route"]["phase"])}
		en.statut = o["statut"]
		if not l.valide():
			return etat
		etat.navires.append(en)
	etat.environnement = _reglages(c["environnement"])
	_lire_eclairage(c, etat)
	etat.portes_fermees = c["portes_fermees"]
	return etat


## 0.16.0 : monde → Etat (flux MONDE) : tous les navires, pose et mouvement (n, e, caps, u, v, r, gîte, p, vitesse
## surface), régimes et pas réels, feux et marques ; les autres champs de chaque EtatNavire restent à leur défaut
## (aucune commande, aucune mesure). Un nombre null (calcul divergent) rend l'état illisible, comme lire_etat.
static func lire_monde(m: Dictionary, l: Lecteur) -> Etat:
	var etat := Etat.new()
	var c := _canonique_monde(m, l)
	if not l.valide():
		return etat
	_lire_entete_flux(c, etat)
	etat.flux = MONDE
	var navires: Array = c["navires"]
	for i in navires.size():
		var o: Dictionary = navires[i]
		var chemin := "navires[%d]." % i
		var en := EtatNavire.new()
		en.nom = o["nom"]
		for cle: String in ["n", "e", "cap_grille", "cap_vrai", "u", "v", "r", "gite", "p", "tangage", "pilonnement",
				"vitesse_surface"]:
			en.set(cle, _fini(o, cle, chemin, l))
		en.regimes = _finis(o, "regimes", chemin, l)
		en.pas = _finis(o, "pas", chemin, l)
		en.feux = int(o["feux"])
		en.marques = o["marques"]
		# 0.22.0 : marée au navire et visibilité locale (NAN : non publiées).
		en.maree = NAN if o["maree"] == null else float(o["maree"])
		en.visibilite = NAN if o["visibilite"] == null else float(o["visibilite"])
		if o["ciel"] != null:
			en.ciel = Quaternion(o["ciel"][0], o["ciel"][1], o["ciel"][2], o["ciel"][3])
		if not l.valide():
			return etat
		etat.navires.append(en)
	etat.environnement = _reglages(c["environnement"])
	_lire_eclairage(c, etat)
	etat.portes_fermees = c["portes_fermees"]
	return etat


## 0.16.0 : instruments → Etat (flux INSTRUMENTS_FLUX) au seul navire de la cabine : état des commandes rempli,
## grandeurs mesurées à NAN (n, e, lat, lon, caps, u, v, r, vitesses fond et surface, route, v_avant, v_arriere, gîte ;
## sondes vides), instruments en service, afficheurs allumés (« instrument/copie » → true), AIS (en service, statut),
## fenêtre aux commandes. Le client y range ensuite les mesures reçues en NMEA (ClientPytheas.assembler_mesures).
static func lire_instruments(m: Dictionary, l: Lecteur) -> Etat:
	var etat := Etat.new()
	var c := _canonique_instruments(m, l)
	if not l.valide():
		return etat
	_lire_entete_flux(c, etat)
	etat.flux = INSTRUMENTS_FLUX
	var o: Dictionary = c["navire"]
	var en := EtatNavire.new()
	en.nom = o["nom"]
	for cle: String in ["n", "e", "lat", "lon", "cap_grille", "cap_vrai", "u", "v", "r", "vitesse_fond", "route_fond",
			"vitesse_surface", "v_avant", "v_arriere", "gite"]:
		en.set(cle, NAN)
	en.p = 0.0
	_lire_commandes(o, "navire.", en, l)
	en.instruments = PackedStringArray(o["instruments"])
	en.afficheurs_publies = true
	for cle: Variant in o["afficheurs_allumes"]:
		en.afficheurs[str(cle)] = true
	en.ais_en_service = o["ais"]["en_service"]
	en.ais_statut = int(o["ais"]["statut"])
	en.ais_destination = str(o["ais"].get("destination", ""))
	en.ais_tirant = float(o["ais"].get("tirant", 0.0))
	en.ais_eta = str(o["ais"].get("eta", ""))
	en.ais_personnes = int(o["ais"].get("personnes", 0.0))
	if not l.valide():
		return etat
	etat.navires.append(en)
	return etat


## En-tête commun des flux (etat, monde, instruments) : pas, exercice, heure, pause, soleil, temps déclenché.
static func _lire_entete_flux(c: Dictionary, etat: Etat) -> void:
	etat.pas = int(c["pas"])
	etat.partie = int(c.get("partie", 0.0))
	etat.parties = int(c.get("parties", 1.0))
	etat.exercice = int(c["exercice"])
	etat.heure = c["heure"]
	etat.pause = c["pause"]
	etat.declenche = c["declenche"]
	if c["soleil"] != null:
		etat.soleil_hauteur = c["soleil"]["hauteur"]
		etat.soleil_azimut = c["soleil"]["azimut"]
	# 0.22.0 : Lune calculée par le serveur (NAN : non publiée).
	if c.get("lune") != null:
		etat.lune_hauteur = c["lune"]["hauteur"]
		etat.lune_azimut = c["lune"]["azimut"]
		etat.lune_fraction = c["lune"]["fraction"]
		etat.lune_croissante = c["lune"]["croissante"]


## 0.16.0 : heure d'éclairage d'un flux (etat, monde).
static func _lire_eclairage(c: Dictionary, etat: Etat) -> void:
	etat.eclairage_decalage = c["eclairage"]["decalage"]
	etat.eclairage_transition = c["eclairage"]["transition"]
	etat.eclairage_changement = int(c["eclairage"]["changement"])


## État des commandes d'un navire (forme canonique de _canonique_commandes) → EtatNavire ; un nombre null (hors
## leviers et pression d'air, qui deviennent NAN) rend l'état illisible.
static func _lire_commandes(o: Dictionary, chemin: String, en: EtatNavire, l: Lecteur) -> void:
	en.barre_ordonnee = _fini(o, "barre_ordonnee", chemin, l)
	en.barres = _finis(o, "barres", chemin, l)
	en.regime_ordonne = _fini(o, "regime_ordonne", chemin, l)
	en.regimes = _finis(o, "regimes", chemin, l)
	en.regimes_ordonnes = _finis(o, "regimes_ordonnes", chemin, l)
	var propulseurs: Array = o["propulseurs"]
	for j in propulseurs.size():
		var p: Dictionary = propulseurs[j]
		var chemin_propulseur := "%spropulseurs[%d]." % [chemin, j]
		var ep := EtatPropulseur.new()
		ep.nom = p["nom"]
		ep.ordre = _fini(p, "ordre", chemin_propulseur, l)
		ep.reel = _fini(p, "reel", chemin_propulseur, l)
		ep.poussee = NAN if p["poussee"] == null else float(p["poussee"])
		en.propulseurs.append(ep)
	en.pas_ordonnes = _finis(o, "pas_ordonnes", chemin, l)
	en.pas = _finis(o, "pas", chemin, l)
	en.puissances = _finis(o, "puissances", chemin, l)
	en.drapeaux.assign(o["drapeaux"])
	en.barres_ordonnees = _finis(o, "barres_ordonnees", chemin, l)
	# Leviers (J4) : null d'une ligne qui n'en a pas (mode manœuvre, ligne en drapeau) → NAN ; pression null → NAN.
	for levier: Variant in o["leviers"]:
		en.leviers.append(NAN if levier == null else float(levier))
	en.modes = PackedStringArray(o["modes"])
	en.pression_air = NAN if o["pression_air"] == null else float(o["pression_air"])
	en.compresseurs_air = o["compresseurs_air"]
	en.alarmes_machine = PackedStringArray(o["alarmes_machine"])
	en.alertes = PackedStringArray(o["alertes"])
	en.choisis = -1 if o["choisis"] == null else int(o["choisis"])
	en.feux = int(o["feux"])
	en.marques = o["marques"]
	if o["fige"] != null:
		en.fige_cause = o["fige"]["cause"]
		en.fige_objet = o["fige"]["objet"]


## accuse → Accuse ; défaut consigné dans le lecteur.
static func lire_accuse(m: Dictionary, l: Lecteur) -> Accuse:
	var accuse := Accuse.new()
	var c := _canonique_accuse(m, l)
	if not l.valide():
		return accuse
	accuse.id = -1 if c["id"] == null else int(c["id"])
	if c["ordres"] != null:
		accuse.ordres = c["ordres"]
	if c["environnement"] != null:
		accuse.environnement = _reglages(c["environnement"])
	if c["navire"] != null:
		accuse.navire = c["navire"]
	if c["feux"] != null:
		accuse.feux = c["feux"]
	accuse.marques = c["marques"]
	accuse.zones = c["zones"]
	if c["pilote"] != null:
		accuse.pilote = EtatPilote.depuis(c["pilote"])
	return accuse


## 0.15.1 : etat_pilote → EtatPilote (navire compris) ; défaut consigné dans le lecteur.
static func lire_etat_pilote(m: Dictionary, l: Lecteur) -> EtatPilote:
	var c := forme_canonique(m, l)
	if not l.valide() or c.get("type") != ETAT_PILOTE:
		if l.valide():
			l.echouer("type", "etat_pilote attendu")
		return EtatPilote.new()
	return EtatPilote.depuis(c["pilote"], c["navire"])


## 0.15.2 : etat_acquittements → {"navire": nom, "acquittements": {code : pas (int)}} ; défaut consigné dans le
## lecteur ({} alors).
static func lire_etat_acquittements(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := forme_canonique(m, l)
	if not l.valide() or c.get("type") != ETAT_ACQUITTEMENTS:
		if l.valide():
			l.echouer("type", "etat_acquittements attendu")
		return {}
	var acquittements := {}
	for code: String in c["acquittements"]:
		acquittements[code] = int(c["acquittements"][code])
	return {"navire": c["navire"], "acquittements": acquittements}


## Commande par groupe (07/11/2026) : etat_commande → {"navire": nom, "groupes": {groupe : fenêtre}} ;
## défaut consigné dans le lecteur ({} alors).
static func lire_etat_commande(m: Dictionary, l: Lecteur) -> Dictionary:
	var c := forme_canonique(m, l)
	if not l.valide() or c.get("type") != ETAT_COMMANDE:
		if l.valide():
			l.echouer("type", "etat_commande attendu")
		return {}
	return {"navire": c["navire"], "groupes": c["groupes"]}


## J7 : son → Son ; défaut consigné dans le lecteur.
static func lire_son(m: Dictionary, l: Lecteur) -> Son:
	var son := Son.new()
	var c := forme_canonique(m, l)
	if not l.valide() or c.get("type") != SON:
		if l.valide():
			l.echouer("type", "son attendu")
		return son
	son.navire = c["navire"]
	son.action = c["action"]
	son.motif = PackedFloat64Array(c["motif"])
	son.n = c["n"]
	son.e = c["e"]
	son.frequence = c["frequence"]
	son.portee = c["portee"]
	son.heure = c["heure"]
	return son


## J7 : vue (relayée par le serveur) → Vue ; défaut consigné dans le lecteur.
static func lire_vue(m: Dictionary, l: Lecteur) -> Vue:
	var vue_lue := Vue.new()
	var c := forme_canonique(m, l)
	if not l.valide() or c.get("type") != VUE:
		if l.valide():
			l.echouer("type", "vue attendue")
		return vue_lue
	vue_lue.navire = c["navire"]
	vue_lue.poste = "" if c["poste"] == null else str(c["poste"])
	vue_lue.azimut = NAN if c["azimut"] == null else float(c["azimut"])
	vue_lue.site = NAN if c["site"] == null else float(c["site"])
	vue_lue.champ = NAN if c["champ"] == null else float(c["champ"])
	vue_lue.recul = NAN if c["recul"] == null else float(c["recul"])
	vue_lue.panorama = c["panorama"]
	return vue_lue


## J6a : salle → Salle ; défaut consigné dans le lecteur.
static func lire_salle(m: Dictionary, l: Lecteur) -> Salle:
	var salle := Salle.new()
	var c := _canonique_salle(m, l)
	if not l.valide():
		return salle
	salle.etat = c["etat"]
	salle.navire = c["navire"]
	var p: Dictionary = c["preparation"]
	salle.preparation.nom = p["nom"]
	salle.preparation.titre = p["titre"]
	salle.preparation.zone = p["zone"]
	salle.preparation.debut = p["debut"]
	salle.preparation.environnement = _reglages(p["environnement"])
	for o: Dictionary in p["navires"]:
		var np := NavirePrepare.new()
		np.nom = o["nom"]
		np.modele = o["modele"]
		np.titre = o["titre"] if str(o["nom_ais"]).is_empty() else o["nom_ais"]     # le nom donné prime partout où il s'affiche
		np.cabine = o["cabine"]
		np.lat = o["lat"]
		np.lon = o["lon"]
		np.n = o["n"]
		np.e = o["e"]
		np.cap = o["cap"]
		np.vitesse = o["vitesse"]
		np.instruments = PackedStringArray(o["instruments"])
		np.livree = o["livree"]
		np.nom_ais = o["nom_ais"]
		np.route = {} if o["route"] == null else (o["route"] as Dictionary).duplicate(true)
		np.statut = o["statut"]
		np.motif = str(o.get("motif", ""))
		salle.preparation.navires.append(np)
	salle.preparation.zones = (p["zones"] as Array).duplicate(true)
	for o: Dictionary in c["cabines"]:
		var cs := CabineSalle.new()
		cs.navire = o["navire"]
		cs.cabine = o["cabine"]
		cs.fenetres = int(o["fenetres"])
		salle.cabines.append(cs)
	salle.zones.assign(c["bibliotheque"]["zones"])
	for o: Dictionary in c["bibliotheque"]["navires"]:
		var modele := o.duplicate()
		modele["livrees"] = PackedStringArray(o["livrees"])
		salle.modeles.append(modele)
	salle.scenarios.assign(c["bibliotheque"]["scenarios"])
	# 0.16.0 : temps déclenché, heure d'éclairage ({} : heure de l'exercice), fenêtres connectées (numero en entier).
	salle.declenche = c["declenche"]
	salle.eclairage = {} if c["eclairage"] == null else (c["eclairage"] as Dictionary).duplicate()
	for o: Dictionary in c["fenetres"]:
		var fenetre_salle := o.duplicate()
		fenetre_salle["numero"] = int(o["numero"])
		salle.fenetres.append(fenetre_salle)
	salle.routes = (c["routes"] as Dictionary).duplicate(true)
	return salle


## erreur → ErreurServeur ; défaut consigné dans le lecteur.
static func lire_erreur(m: Dictionary, l: Lecteur) -> ErreurServeur:
	var resultat := ErreurServeur.new()
	var id: Variant = l.entier_ou_null_facultatif(m, "id")
	var message := l.texte(m, "message")
	if not l.valide():
		return resultat
	resultat.message = message
	resultat.id = -1 if id == null else int(id)
	return resultat


## Texte d'un message refus ou fin (champ « message », facultatif : "") ; défaut consigné si ce n'est pas une chaîne.
static func lire_motif(m: Dictionary, l: Lecteur) -> String:
	return l.texte_facultatif(m, "message", "")


## Nombre canonique non null d'un état de navire (le poste écarte l'état sinon).
static func _fini(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> float:
	if o[cle] == null:
		l.echouer(chemin + cle, "nombre fini attendu")
		return 0.0
	return o[cle]


static func _finis(o: Dictionary, cle: String, chemin: String, l: Lecteur) -> PackedFloat64Array:
	var resultat := PackedFloat64Array()
	var valeurs: Array = o[cle]
	for i in valeurs.size():
		if valeurs[i] == null:
			l.echouer("%s%s[%d]" % [chemin, cle, i], "nombre fini attendu")
			return PackedFloat64Array()
		resultat.append(valeurs[i])
	return resultat


## Réglages canoniques {"vent": {vitesse, direction}, "courant": {…}} → ReglagesEnvironnement.
static func _reglages(c: Dictionary) -> ReglagesEnvironnement:
	return ReglagesEnvironnement.new(Fluide.new(c["vent"]["vitesse"], c["vent"]["direction"]),
			Fluide.new(c["courant"]["vitesse"], c["courant"]["direction"]), float(c.get("visibilite", VISIBILITE_DEFAUT)),
			float(c.get("nuages", NUAGES_DEFAUT)), float(c.get("pluie", PLUIE_DEFAUT)),
			float(c.get("rafales", RAFALES_MIN)))


# --- Aides ---------------------------------------------------------------------------------------

## Vrai si toutes les valeurs (récursivement) sont codables en JSON strict : pas de NaN ni d'infini.
static func _codable(valeur: Variant) -> bool:
	match typeof(valeur):
		TYPE_FLOAT:
			return is_finite(valeur)
		TYPE_DICTIONARY:
			var dictionnaire: Dictionary = valeur
			for cle: Variant in dictionnaire:
				if typeof(cle) != TYPE_STRING or not _codable(dictionnaire[cle]):
					return false
			return true
		TYPE_ARRAY:
			for element: Variant in valeur:
				if not _codable(element):
					return false
			return true
		TYPE_NIL, TYPE_BOOL, TYPE_INT, TYPE_STRING:
			return true
	return false
