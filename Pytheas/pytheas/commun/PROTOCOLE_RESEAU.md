<!-- ETDEL © 2026 — protocole réseau de Pytheas, version 1 : spécification normative des messages -->
# Protocole réseau de Pytheas — version 1

Ce document est la **spécification normative** du protocole entre le serveur de simulation Pytheas et ses clients
(cabines Phileas, poste instructeur, outils Python) : transport, codage, déroulement d'une session, messages, règles de lecture et forme
canonique. Les deux mises en œuvre le suivent à la lettre :

- Python : `pytheas/commun/protocole.py` (constantes, codage, `lire_message`), `pytheas/serveur/reseau.py` (serveur) ;
- GDScript : `Phileas/reseau/protocole.gd` et `Phileas/reseau/client_pytheas.gd` (poste Phileas, dépôt voisin).

Le jeu de trames d'exemple `exemples_protocole/` (§ 11) sert d'essai commun aux deux mises en œuvre : chaque trame
valide doit être lue à l'identique (même forme canonique) et chaque trame invalide refusée, des deux côtés.

Python calcule, Godot affiche : tout passe par le réseau, même sur un seul PC. Toute évolution du protocole passe par
l'agent principal ; PROTOCOLE augmente dès qu'un message existant ne se relit plus. Un ajout compatible (champ
facultatif, nouveau message) garde la version.

| Version de Pytheas | Contenu du protocole (0 jusqu'à la 0.12.0, 1 depuis la 0.13.0) |
|---|---|
| 0.3.0 (J1b) | Session, description du monde, ordres, simulation, états |
| 0.4.0 | Prédiction de manœuvre (`bienvenue.prediction`, `v_avant`, `v_arriere`, message `prediction`) ; vent et courant uniformes (message `environnement`, `accuse.environnement`, `etat.environnement`) ; forme canonique et trames d'exemple |
| 0.5.0 | Navires à plusieurs lignes d'arbres et propulseurs latéraux : `navires.helices`, `navires.propulseurs`, commandes `regime_<nom>` et `propulseur_<nom>` (développement de `regime`, bornage à ±`ORDRE_PROPULSEUR_MAX`), `etat.regimes_ordonnes`, `etat.propulseurs` ; un navire sans hélice nommée ni propulseur garde les trames de la 0.4.0 |
| 0.6.0 | Navires à hélices à pas variable, safrans séparés et propulseurs multiples : règle générale de développement des ordres sans suffixe (`barre`, `regime`, `pas`, `propulseur`) ; commandes `barre_<nom>`, `pas`, `pas_<nom>`, `drapeau_<nom>`, `propulseur` (bornage du pas à [`ORDRE_PAS_MIN`, `ORDRE_PAS_MAX`], drapeau à 0 ou 1) ; `navires.helices[].type`, `P_D_max` et `regime`, `navires.safrans`, `navires.transmetteur[].pas` ; `etat.barres_ordonnees`, `etat.pas_ordonnes`, `etat.pas`, `etat.drapeaux`, `etat.puissances` ; un navire à pas fixe sans safran nommé garde les trames de la 0.5.0, à l'octet près ; vent et courant réglés atteints en 60 s de temps simulé (rampe, § 8) : `etat.environnement` porte les valeurs effectives, `accuse.environnement` la cible ; prédiction coupée sans `--horizon-prediction` (`bienvenue.prediction` null), messages inchangés |
| 0.7.0 (J4) | Marche arrière et machine : régimes signés (> 0 en avant, < 0 en arrière ; `navires.regime_min` < 0 pour un navire qui a de l'arrière ; crans arrière dans `navires.transmetteur`, régimes négatifs en tête) ; pas inversé (`navires.helices[].pas_min`, `ORDRE_PAS_MIN` −1) ; machine à modes des lignes à pas variable : `pas_<nom>` y est la position du levier, de −1 à +1, commandes `mode`, `mode_<nom>` (`MODE_COMBINE` 0, `MODE_MANOEUVRE` 1) ; `navires.air_lancement` ; `etat.regimes` = régime réel de la machine (plus de régime instantané), `etat.regimes_ordonnes` et `etat.pas_ordonnes` = consignes de la machine, `etat.leviers`, `etat.modes`, `etat.pression_air`, `etat.compresseurs_air`, `etat.alarmes_machine` ; un navire en marche avant garde les trames de la 0.6.0 aux champs ajoutés près ; prédiction de manœuvre supprimée (message `prediction`, `bienvenue.prediction`, `--horizon-prediction`, constantes de la prédiction ; décision d'ETDEL du 27/10/2026) |
| 0.9.0 (J3) | Roulis couplé (4DDL) : `etat.gite` (rad, > 0 sur tribord) et `etat.p` (rad/s, vitesse de roulis), facultatifs (défaut 0), publiés seulement pour un navire intégré en 4DDL ; un navire en 3DDL garde les trames de la 0.8.0 ; repère des vitesses horizontal en 4DDL (u, v, r, vitesse surface : repère qui suit le cap, pas la gîte) |
| 0.10.0 (J5) | Petits fonds : `zone.bathymetrie` (grille de cotes au zéro hydrographique, chenaux dragués, isobathes ; facultatif, `null` sans bathymétrie) ; `etat.sonde`, `etat.hsq` et `etat.squat` (m, arrondis au centimètre ; facultatifs, `null` ; absents en eau profonde, `squat` absent quand il est nul) ; alerte `echouage` (hauteur sous quille négative) ; un navire dans une zone sans bathymétrie garde les trames de la 0.9.0 ; budget par navire porté à 1 250 octets (§ 12) |
| 0.11.0 (J12a) | Passerelle 3D, ajouts compatibles (PROTOCOLE reste 0 : un champ facultatif ne change pas la version) : `environnement.visibilite` (m, visibilité météorologique, facultative, `null` : inchangée ; au moins l'un de `vent`, `courant`, `visibilite`), `visibilite` dans les réglages de `accuse.environnement` et `etat.environnement` (défaut `VISIBILITE_DEFAUT`) ; `etat.soleil` (`{hauteur, azimut}` vrais en rad, ou `null`) ; `zone.decor` (feux, amers, bâtiments, ouvrages, alignements ; `null` : aucun) ; `zone.terres[].genre` et `altitude` ; `navires[].passerelle` (postes de vue et silhouette ; `null`) ; budget d'en-tête de l'état porté à 380 octets (§ 12) |

| 0.13.0 (J6a) | **Protocole 1** (incompatible : PROTOCOLE passe à 1, un client ou un serveur du protocole 0 est refusé) : rôles des sessions, `cabine` ou `instructeur` (`bonjour.role`), clé secrète du poste instructeur (`bonjour.cle`), navire demandé et rôle de la fenêtre d'une cabine (`bonjour.navire`, `bonjour.fenetre`), rôle accordé (`bienvenue.role`), `bienvenue.navire_joue` vide pour l'instructeur ou une cabine sans navire ; messages de l'instructeur `preparation`, `exercice`, `liberer`, `scenario` (et `simulation`, `environnement`, désormais réservés à lui) ; message `cabine` (choix du navire d'une cabine) et `accuse.navire` ; message `salle` du serveur (état de l'exercice, préparation, cabines, bibliothèque) ; refus des messages d'instructeur aux cabines et des ordres au poste instructeur (§ 3.1) ; `etat.navires[].fige` (navire figé par un contact : cause et objet) ; commande commune des propulseurs d'étrave : commande `propulseurs_en_service` et `etat.navires[].en_service` (§ 5, ordres) |
| 0.13.2 | Corrections de J6a (décisions d'ETDEL), ajouts compatibles (PROTOCOLE reste 1) : rôle de fenêtre `sondeur` (affichage seul, à venir) ; **seules les fenêtres `tout_en_un` et `conning` donnent des ordres** (`FENETRES_CONDUITE` ; les autres : `erreur`) ; **fenêtre tout-en-un exclusive** sur son navire (`refus` au bonjour, `erreur` au message `cabine`) ; **un seul poste instructeur** connecté à la fois ; clé renouvelée à chaque réouverture du poste instructeur ; message `arret_serveur` ; `cabine.fenetre` (rôle choisi après le bonjour) et `bonjour.navire` `""` (aucun navire avant le choix) (le poste instructeur demande l'arrêt du serveur) ; navire libéré : ordres remis à zéro, journalisés ; scénarios enregistrés dans `<enregistrements>/scenarios` ; `etat.sonde`, `hsq`, `squat` publiés à toute profondeur dès que la zone a des fonds |
| 0.14.0 (J7) | Conning et onglets, ajouts compatibles (PROTOCOLE reste 1) : rôles de fenêtre `sondeur` (livré), `feux`, `signaux`, `vue`, regroupables en onglets dans une fenêtre (`fenetre` « sondeur,feux » : `FENETRES_ONGLETS` séparés par `SEPARATEUR_FENETRES` ; autre regroupement : `refus` ou `erreur`) ; droits par organe (`FENETRES_FEUX`, `FENETRES_SIGNAUX`, `FENETRES_VUE`) ; messages `feux` (feux de navigation du navire propre), `signal` (sifflet : motif, ou tenu), `vue` (point de vue de la vue extérieure) des cabines ; `son` (signal relayé à toutes les cabines, avec la position de la source) et `vue` (relayée aux fenêtres du navire) du serveur ; `accuse.feux` ; `navires[].feux` (feux décrits : position, secteur, portée), `navires[].sifflet` (fréquence, portée), `navires[].passerelle.plage_avant` et `plage_arriere` ; `etat.navires[].feux` (feux allumés, entier, absent quand tous sont éteints) |
| 0.15.1 | Feux, marques de jour, pilote automatique et météo visuelle, ajouts compatibles (PROTOCOLE reste 1) : message `marques` de la cabine (marques de jour, lettres de haut en bas, `LETTRES_MARQUES`), `accuse.marques`, `etat.navires[].marques` (absent sans marque) ; rôle de fenêtre `pilote` (onglet Pilote auto, regroupable) ; message `pilote` de la cabine (réglages du pilote automatique, `FENETRES_PILOTE`), `accuse.pilote` (état prévu), message `etat_pilote` du serveur (état du pilote, aux fenêtres du navire, à chaque changement) ; `environnement.nuages` et `pluie` (0 à 1, facultatifs, `null` : inchangés ; au moins l'un des cinq réglages) et dans les réglages de `accuse.environnement`, `etat.environnement`, `salle.preparation.environnement` (défauts `NUAGES_DEFAUT` 0,4 et `PLUIE_DEFAUT` 0 ; publiés seulement hors défaut, au millième) ; budgets portés à 1 280 octets par navire et 400 octets d'en-tête (§ 12) ; propulseurs d'étrave en service au choix (demande d'ETDEL) : commande `propulseurs_choisis` (masque, `COMMANDE_CHOIX_PROPULSEURS`) à la place de `propulseurs_en_service` (refusée aux cabines, relue au rejeu des sessions antérieures), `etat.navires[].choisis` à la place de `en_service` (lu encore) ; `navires[].propulseurs_mode_requis` (propulseurs sans puissance hors de ce mode de la machine : E-Flexer, mode manœuvre ; règle de la physique, absente au rejeu d'une session antérieure) ; sondeur à deux transducteurs : `etat.navires[].sondes` (avant, arrière : distance de chaque transducteur au fond) et `navires[].tirants` (tirants d'eau avant et arrière mesurés) ; `sonde` et `squat` ne sont plus publiés (lus encore) ; points de vue au bordé des plages de manœuvre (demande d'ETDEL) : `POSTES_VUE` `plage_avant_babord`, `plage_avant_tribord`, `plage_arriere_babord`, `plage_arriere_tribord` à la place des points dans l'axe (`plage_avant`, `plage_arriere` lus encore, `POSTES_VUE_ANCIENS` : bordé tribord), `navires[].passerelle.plage_avant.borde` et `plage_arriere.borde` (yeux au bordé ; `null` : le poste les place au droit de la plage, au bordé de la coque) ; accès des cabines au poste instructeur (demande d'ETDEL) : `bienvenue.reseau` (adresses IPv4 de réseau local du serveur, port TCP, écoute locale) ; fenêtre `vue3d` admise pour le message `vue` (`FENETRES_VUE`) : elle publie son point de vue quand on le change à son clavier ou à sa souris (au plus quatre fois par seconde, rien s'il est inchangé), relayé aux autres fenêtres du navire sauf aux `vue3d` (l'onglet Vue le suit) |
| 0.15.0 (J8) | Navires réalistes et scène 3D, ajout compatible (PROTOCOLE reste 1) : `navires[].apparence` (section `[apparence]` de navire.toml publiée telle quelle : gabarit du modèle 3D, livrée, nom peint, port d'attache, compagnie ; objet de chaînes et de nombres, facultatif, `{}` ; publié seulement pour un navire qui en a une) ; message `navires` seulement (TCP), la trame d'état n'a pas changé |
| 0.16.0 (J9a) | Instruments et commandes séparés de la vue, ajouts compatibles (PROTOCOLE reste 1) : **flux selon le rôle de la fenêtre** (§ 7) : `etat` (vérité) au poste instructeur et à la tout-en-un (outil d'essai) ; `monde` (nouveau datagramme : pose de tous les navires, mer, météo visible, éclairage) aux fenêtres de vue `vue3d` et `vue_conning` ; `instruments` (nouveau datagramme : navire de la cabine, état des commandes, alarmes, instruments en service, afficheurs éteints, AIS, fenêtre aux commandes ; aucune mesure) et **datagrammes NMEA 0183 au format IEC 61162-450** (mesures des instruments en service, AIS) aux autres fenêtres de cabine et à `vue_conning` ; serveur `--labo` : vérité à toutes les fenêtres (mode labo) ; rôles de fenêtre `vue_conning` (conduit) et des instruments `gps`, `gyro`, `magnetique`, `loch`, `anemometre`, `clinometre`, `ais` (`FENETRES_INSTRUMENTS`, regroupables) ; `INSTRUMENTS`, `navires[].instruments` de la préparation (instruments en service, tous par défaut) ; identité des fenêtres : `bonjour.poste` (PC), `bonjour.numero` (rang sur ce PC), `bienvenue.fenetre_id`, `salle.fenetres` ; **poste aux commandes** (un par navire, message `commande`, `FENETRES_COMMANDE` ; ordres et pilote d'une fenêtre spectatrice refusés) ; messages `afficheur` (interrupteur d'un afficheur) et `ais` (transpondeur : en service, statut) des cabines ; **déroulé en quatre temps** : `exercice` `lancer` ouvre l'exercice en pause, temps pas encore déclenché (`salle.declenche`, `etat.declenche`), action `declencher` (ou reprise de la simulation) ; réglage d'environnement accepté au pas 0 sans rampe (condition initiale) ; **heure d'éclairage** : message `eclairage` de l'instructeur, `etat.eclairage`, `monde.eclairage`, `salle.eclairage` (le soleil publié suit l'heure d'éclairage) ; pilote : réglage `source` (`SOURCES_CAP` : gyrocompas ou compas magnétique), `etat_pilote.pilote.source` |
| 0.17.0 (J9b) | Cabine dessinée, panoramique, onglets libres, ajouts compatibles (PROTOCOLE reste 1) : **écrans de cabine** : message `ecran` d'une fenêtre de cabine (annonce : PC, identifiant d'appareil, écran, résolution, taille, application ; `libre` : fenêtre à rôle propre), message `affectation` du serveur (identifiant stable de l'écran, grand numéro, mode `configuration` ou `simulation`, place, cabine, navire, rôles, vue de l'écran et panoramique de la cabine ; `clignoter`) ; **configurateur** du poste instructeur : message `configurateur` (actions `ACTIONS_CONFIGURATEUR` : disposer une cabine, basculer des écrans, identifier un écran, enregistrer, charger, supprimer, renommer, exporter, importer des configurations ; réservé au poste instructeur, `TYPES_INSTRUCTEUR`) et message `cabines` du serveur (écrans connus et présents, dispositions, absents, écran de conduite présent, configurations enregistrées, archives) ; rôle de fenêtre `ecran` (écran en configuration : ne suit aucun navire) ; **onglets libres** (demande d'ETDEL) : rôles `conduite` (onglet Conduite seul : il conduit, `FENETRES_CONDUITE`, `FENETRES_COMMANDE`, alarmes de conduite), `mouillage`, `amarrage` (à venir), regroupables avec tous les autres onglets (`FENETRES_ONGLETS`), `conning` restant le conning complet ; **vues liées** : `bonjour.vue_liee` (vue panoramique sur plusieurs PC) : le point de vue d'une vue liée (ou d'un écran de vue affecté en simulation) est relayé aussi aux autres vues liées du navire |
| 0.18.0 (J10) | Navires PNJ à trajectoires et livrées, ajouts compatibles (PROTOCOLE reste 1) : messages de l'instructeur **`pnj`** (PNJ ajouté ou retiré, en préparation ou **en direct**, journalisé et rejoué) et **`route`** (route d'un PNJ : points tournants, vitesse par segment, attente, rayon ou angle de barre de giration, départ différé, fin de route ; en préparation ou en direct) ; objet **route** (§ 4.1) ; `preparation.navires[].livree` et `.route` ; `salle.routes` (routes de l'exercice en cours) ; `salle.bibliotheque.navires[].livrees` ; `navires[].livree` (livrée appliquée, résolue par le serveur) et `navires[].apparence.livrees` (objet imbriqué : la table de la livrée appliquée) ; `etat.navires[].route` (point visé, phase ; vérité) ; **PNJ cinématiques** (décision d'ETDEL du 02/11/2026 : ni barre, ni hélice, ni modèle de manœuvre ; roulis, tangage et pilonnement illustratifs : `gite`, `p`, `tangage`, `pilonnement` dans `etat` et `monde`) ; feux et marques des PNJ tenus par le serveur (état publié comme pour les cabines) ; **découpage des datagrammes** `etat` et `monde` trop grands (`partie`, `parties`) ; `ROUTE_POINTS_MAX`, `FINS_ROUTE`, `FIN_ROUTE_DEFAUT`, `ROUTE_ATTENTE_MAX`, `PHASES_ROUTE`, `ACTIONS_PNJ`, `LIVREE_HASARD` ; **pose des écrans de cabine** (décision 3 d'ETDEL) : champ de place `pose` (message `configurateur`, `cabines.cabines[].disposition`) parmi `POSES_ECRAN` : `debout` (défaut : les places et configurations antérieures se lisent debout) ou `plat` (écran posé sur le pupitre : tablette, écran tactile couché) ; un écran de vue à plat fait refuser la disposition (`erreur`) |
| 0.20.0 (J11b) | Appareils à l'image des appareils réels, ajouts compatibles (PROTOCOLE reste 1) : rôles de fenêtre des appareils `fa170`, `fe700`, `rd50`, `ds80`, `gp170`, `navipilot`, `zoellner`, `nl95` (`APPAREILS`) et `mosaique` (onglets côte à côte), tous regroupables (`FENETRES_ONGLETS`) ; droits : `navipilot` dans `FENETRES_PILOTE` et `FENETRES_COMMANDE`, `zoellner` dans `FENETRES_SIGNAUX`, `nl95` dans `FENETRES_FEUX` (et donc `FENETRES_MARQUES`) ; alarmes : `fe700` admis pour le genre `sondeur` (nouveau code `sondeur:fond_perdu`, `ALARME_FOND_PERDU`), genre `ais` (fenêtre `fa170` : `ais:cpa`, `ais:perdue`, `ais:statut`) ; message `ais` : données de voyage `destination`, `tirant`, `eta`, `personnes` (bornes `DESTINATION_AIS_MAX`, `TIRANT_AIS_MAX`, `PERSONNES_AIS_MAX`, table `TABLE_AIS_6BITS`), publiées dans `instruments.navire.ais` et émises dans le message AIS 5 (réémis aussitôt à leur changement) ; message `pilote` et `etat_pilote.pilote` : méthode de virage `methode` (`METHODES_VIRAGE` : `taux`, `rayon`) et `rayon` (m, `RAYON_PILOTE_DEFAUT`, bornes `RAYON_PILOTE_MIN`, `RAYON_PILOTE_MAX`) |
| 0.21.0 | Ajout compatible (PROTOCOLE reste 1) : rôle de fenêtre `rd33` (`APPAREILS`, `FENETRES_ONGLETS`) : répétiteur d'anémomètre à l'image du Furuno RD-33 (demande d'ETDEL du 03/11/2026), afficheur de l'instrument `anemometre` ; aucun droit propre. J11c (zones Pas-de-Calais et baie de Seine) : rôles de fichier publié `decor3d` (index du décor 3D en tuiles, `decor3d/index.json`) et `carte_tuiles` (index de la carte des cabines en tuiles, `carte/tuiles/index.json`) dans `zone.paquet.fichiers` ; **fichiers secondaires** : tout fichier du paquet sous `decor3d/` ou `carte/tuiles/` listé dans l'empreinte du paquet (`PREFIXES_SECONDAIRES` ; les index en donnent chemin, taille et SHA-256) se demande par le message `fichier` et arrive en `fichier_morceau`, comme un fichier publié ; un poste d'avant J11c ignore ces rôles (règle 5) et garde la carte complète |
| 0.22.0 (J12) | Environnement, ajouts compatibles (PROTOCOLE reste 1) : facteur de rafale `environnement.rafales` (bornes `RAFALES_MIN`, `RAFALES_MAX`) et dans les réglages publiés (`accuse.environnement`, `etat.environnement`, `monde.environnement`, `salle.preparation.environnement` ; publié hors défaut seulement, défaut 1 : aucune rafale) ; message **`zones`** de l'instructeur (zones d'environnement dessinées : vent, courant, visibilité, rafales ; le jeu complet ; en préparation ou en direct, rampe de 60 s, journalisé et rejoué), `accuse.zones`, `salle.preparation.zones` et `preparation.zones` ; messages **`champs`** (champs de l'environnement façon Windy : courant, vent, marée sur une grille, ports, navires et efforts par module, zones en vigueur ; vérité) et **`marees`** (courbes de marée des ports, pleines et basses mers, coefficients) du serveur, envoyés au poste instructeur (et aux fenêtres de cabine en mode labo pour `champs`) qui les demande par **`bonjour.champs`** ; **`lune`** (hauteur, azimut, fraction éclairée, croissante) dans `etat`, `monde` et `instruments` (la Lune est calculée par le serveur) ; `monde.navires[].maree` (hauteur de la marée au navire au-dessus du ZH de référence de la zone, marée prédite) et `monde.navires[].visibilite` (visibilité locale d'une zone de l'instructeur) |
| 0.25.0 | Ajout compatible (PROTOCOLE reste 1) : rôle de fichier publié `objets3d` (`ROLE_FICHIER_OBJETS3D`, `objets3d/index.json` : constructions posées sur le terrain) ; ses modèles sont des fichiers secondaires (`PREFIXES_SECONDAIRES`). Un poste antérieur ignore ce rôle. `etat.navires[].propulseurs[].poussee` (et `instruments.navire.propulseurs[].poussee`) : effort latéral réel de chaque propulseur (N, repère navire, > 0 vers tribord, efficacité selon la vitesse comprise ; facultatif, `null`), calculé par le serveur : le poste l'affiche sans rien recalculer. Fin de route `continuer` (`FINS_ROUTE`), devenue `FIN_ROUTE_DEFAUT` à la place de `stopper` : après le dernier point, le navire garde cap et vitesse (§ 9.2) ; une route sans `fin` se lit désormais `continuer`. |
| En cours (07/11/2026) | **Commande par groupe d'organes** (ETDEL, mêmes boutons que le pupitre Gnomon), PROTOCOLE reste 1, poste et serveur vont ensemble : message `commande` : champ `groupe`, ce que la fenêtre prend ; nouveau message `etat_commande` du serveur à toutes les fenêtres du navire ; `instruments.navire.commande` retiré ; `salle.fenetres[].groupes` ; poste aux commandes vacant au départ (tout-en-un exceptée) ; la synchro des safrans est locale à la fenêtre. |
| 0.26.0 | Statut et livrée du trafic, ajouts compatibles (PROTOCOLE reste 1) : statut de navigation d'un navire de trafic (`STATUTS_TRAFIC`) au départ (`preparation.navires[].statut`, `pnj.navire.statut` ; refusé pour un navire de cabine) et à un point de route (`statut` d'un point de l'objet route : pris au passage du point) ; feux, marques et état de navigation AIS (message 1) qui en découlent ; `etat.navires[].statut` (statut en vigueur, vérité) ; action `livree` du message `pnj` (`ACTIONS_PNJ`, champ `livree`) : livrée changée en place, en préparation ou en direct, publiée par le message `navires` qui suit ; trafic changé en direct (ajout, retrait, livrée) : les postes ouverts reçoivent `navires` seul, sans `zone` (inchangée), ceux qui arrivent la description entière |
| 0.27.0 | Appareils, PROTOCOLE reste 1, poste et serveur vont ensemble : rôles de fenêtre `ais`, `anemometre`, `magnetique` retirés (`FENETRES_RETIREES` : refusés avec `fa170`, `rd33`, `gyro`), codes `ais:cpa` et `ais:perdue` retirés (le FA-170 ne calcule ni CPA ni TCPA ; l'alerte de cible perdue ne vaut que pour une cible dangereuse) ; pilote : source du cap absente, code `pilote:source` (`ALARME_PILOTE_SOURCE`), `etat_pilote.pilote.source_absente` |
| 0.28.0 | PROTOCOLE reste 1 ; ajouts compatibles sauf un, signalé ; zone livrée par le projet Monde : champ `zone.plan` (`{nom, proj}` : plan de calcul Lambert Manche) ; **Lambert Manche seul** (décision d'ETDEL du 15/11/2026), poste et serveur vont ensemble : `zone.plan` obligatoire, le même pour toutes les zones, plus de `null` (la transverse de Mercator locale est retirée), `zone.emprise` d'une zone `zone.toml` comptée dans ce plan ; rôles de fichier publié `monde` (`monde.json`), `balisage` (`balisage.json`) et `tuiles` (`tuiles/index.json`) dans `zone.paquet.fichiers` ; les fichiers des tuiles, sous `tuiles/`, sont des fichiers secondaires (`PREFIXES_SECONDAIRES`). Un poste antérieur ignore le champ et ces rôles : il ne sait pas afficher une telle zone. |
| 0.29.0 | Ajout compatible (PROTOCOLE reste 1), zone livrée par le projet Monde : rôle de fichier publié `banque` (`ROLE_FICHIER_BANQUE`, `banque/catalogue.json` : `{"format": 1, "modeles": {identifiant: entrée}}`, les modèles de la banque 3D que désigne le champ `modele` des objets de `balisage.json`) dans `zone.paquet.fichiers` ; les modèles (`banque/<chemin de l'entrée>`, .glb) sont des fichiers secondaires (`PREFIXES_SECONDAIRES` reçoit `banque/`). Un poste antérieur ignore ce rôle : il affiche la zone sans son balisage 3D. Mer d'un monde en pyramide (ajout compatible) : rôle de fichier publié `mer` (`ROLE_FICHIER_MER`, `carte/mer/index.json`, absent des anciennes zones et de la zone `essai`) : en-tête commun (`format` 1, `monde` : version du monde, `pas_m` 25, `cellules` 512, `taille_m` 12 800, `type` uint8, `compression` zlib, `ordre_lignes` du Sud vers le Nord, `codes` : `terre` 0, `hors_monde` 255, eau de 1 à 254, cote au ZH = `cote_origine` + (code − 1) × `pas_cote`, `reference`) et `pieces` `[{x, y, chemin, taille, sha256}]` (coin sud-ouest en m Lambert Manche, multiple de `taille_m`) ; les pièces (`carte/mer/<colonne>_<ligne>.bin`, flux zlib de 512 × 512 octets) sont des fichiers secondaires (`PREFIXES_SECONDAIRES` reçoit `carte/mer/`), dans l'empreinte du paquet. Un poste antérieur ignore ce rôle : mer du large partout, comme avant. Plans d'eau et portes d'écluse (ajout compatible) : rôle de fichier publié `plans_eau` (`ROLE_FICHIER_PLANS_EAU`, `plans_eau.json` du monde tel que livré, quand il en livre un ; déjà compté dans l'empreinte du paquet parmi les fichiers du serveur) : la vue 3D y lit la géométrie des portes à `cabine` vrai (`id`, `segment` `[[x, y], [x, y]]` en m Lambert Manche, x = e, y = n, `epaisseur` m, `dessus` m NM) ; leur état vient seulement de `monde.portes_fermees`. Un poste antérieur ignore ce rôle : aucune porte dessinée. Portes fermées dans le flux `etat` (ajout compatible) : `etat.portes_fermees`, même liste que `monde.portes_fermees`, pour la fenêtre `tout_en_un` et le mode labo ; champ absent = `[]` ; un poste antérieur l'ignore. |
| 0.31.0 (en cours) | Instructeur et cabines, PROTOCOLE reste 1 ; ajouts compatibles sauf un, signalé : **`instruments.navire.afficheurs_eteints` est remplacé par `afficheurs_allumes`** (un interrupteur par copie d'afficheur, tous éteints au départ, § 6.5 : un poste antérieur lit tout allumé) ; `afficheur.copie` ; `scenario` action `supprimer` : tout scénario, livré compris (17/12/2026) ; `salle.bibliotheque.scenarios[]` : `zone`, `description`, `navires_joues`, `trafic`, `cabines`, `livre` ; `cabines.cabines[].a_relancer` ; `configurateur` actions `renommer_cabine`, `supprimer_cabine`, `supprimer_ecran` ; places : `ecrans` (fenêtre sur plusieurs écrans du PC), `son` (sortie son de la cabine) et `portrait` (écran tourné en portrait), relayés dans `affectation.ecrans`, `affectation.son` et `affectation.portrait` ; `ecran.fenetre_largeur`, `fenetre_hauteur` (et dans `cabines.ecrans[]`) ; `salle.preparation.navires[].motif` (navire invalide gardé, non construit ; la préparation n'est plus refusée en bloc pour lui) ; message `vue` relayé aussi au poste instructeur, avec `panorama` (écrans de vue placés ouverts, ajout compatible) ; (16/12/2026) places : `image_hauteur`, `image_position` (écran de vue : hauteur d'image utile), relayés en `affectation.image_haut` et `image_bas` (ajout compatible) ; `vue.recul` (ajout compatible) ; nouveau message `efforts` du serveur (mode labo, toutes les `PERIODE_EFFORTS` s) ; **`navires[].feux` sans feu `manoeuvre`** (retiré : les feux suivants remontent d'un rang dans les bits de `etat.navires[].feux` ; un ordre `feux` qui le nomme est refusé) ; rôle de fenêtre `indicateurs` (`APPAREIL_INDICATEURS`) ; **deux GPS et deux gyros** (ETDEL, 14/11/2026, § 6.5 du cahier), poste et serveur vont ensemble (un poste antérieur ne connaît pas les nouveaux noms) : `INSTRUMENTS` devient `gps1`, `gps2`, `gyro1`, `gyro2`, `magnetique`, `loch`, `sondeur`, `anemometre`, `clinometre`, `ais`, mêmes noms pour les clés des mesures ; dans un scénario ou une configuration de cabine enregistrés, ancien nom lu par le serveur (`INSTRUMENTS_ANCIENS`, `lire_instruments`) : `gps` vaut `gps1` et `gps2`, `gyro` vaut `gyro1` et `gyro2` ; une liste écrite ne porte que les nouveaux noms ; `gps` et `gyro` restent des rôles de fenêtre et des codes d'afficheur (`AFFICHEURS`, message `afficheur`, `afficheurs_allumes`) ; `SOURCES_CAP` : `gyro1`, `gyro2`, `magnetique` (défaut `gyro1` ; `gyro` est refusé comme toute source inconnue) ; places : `gps` et `gyro` (1 ou 2, `NUMEROS_CAPTEUR`, défaut 1 : GPS et gyro montrés par la fenêtre de la place), relayés dans `affectation.gps` et `affectation.gyro` ; `places[].plein_ecran` (défaut faux : fenêtre de la place en plein écran, ETDEL, 15/11/2026), relayé dans `affectation.plein_ecran` ; NMEA : sources `GP0002` (GPS 2) et `HE0002` (GYRO 2), absentes de la forme 0183 brute ; **trafic à quai** (ETDEL, 17/11/2026), poste et serveur vont ensemble (un poste antérieur refuse un `etat` qui le porte) : statut `a_quai` en dernier de `STATUTS_TRAFIC` (aucun feu de navigation, éclairage des ponts, AIS 5), au départ seulement (`preparation.navires[].statut`, `pnj.navire.statut`, `etat.navires[].statut`) ; refusé à un point de route (`STATUTS_POINT_ROUTE`) ; (27/11/2026) `ecran.reprise` (écran repris par la fenêtre reconnectée, ajout compatible) ; **phase `arret`** en dernier de `PHASES_ROUTE`, poste et serveur vont ensemble (un poste antérieur refuse un `etat` qui la porte) ; (28/11/2026) `etat.navires[].maree` et `visibilite`, comme `monde.navires[]` (vue 3D de la fenêtre `tout_en_un`, ajout compatible : un poste antérieur les ignore) |
| En cours (16/12/2026) | Ajout compatible (PROTOCOLE reste 1) : `monde.navires[].ciel` et `etat.navires[].ciel` (quatre nombres ou null, défaut null), orientation du ciel étoilé vue du navire ; un poste antérieur ignore le champ |
| En cours (16/12/2026) | PROTOCOLE reste 1, poste et serveur vont ensemble : rôles de fenêtre `gps`, `loch`, `sondeur`, `pilote` retirés (`FENETRES_RETIREES` : `gp170`, `ds80`, `fe700`, `navipilot`), remplacés dans une disposition de cabine ; l'exercice lancé, tout écran placé passe en `simulation` |
| En cours (02/12/2026) | Ajout compatible (PROTOCOLE reste 1) : `etat.retard_abandonne` (nombre, défaut 0, absent s'il est nul), cumul des s de simulation dont le retard a été abandonné après un gel du PC ou à la sortie de pause (le retard n'est plus rattrapé) ; un poste antérieur ignore le champ |
| En cours (30/11/2026) | Ajout compatible (PROTOCOLE reste 1) : `etat.acceleration_effective` (nombre ou null, défaut null), accélération tenue par la boucle ; `etat.retard` mesuré à la publication, temps de rattrapage compris (il restait sous un pas) ; un poste antérieur ignore le champ |
| En cours (17/11/2026) | Poste instructeur sans clé (décision d'ETDEL), PROTOCOLE reste 1 : champ `bonjour.cle` retiré, et `LONGUEUR_CLE` ; tout bonjour d'instructeur est admis quand aucun autre poste instructeur n'est connecté ; un poste antérieur qui envoie encore `cle` est admis (champ inconnu ignoré, règle 5) ; un nouveau poste est refusé par un serveur antérieur |
| 0.15.2 | Ajouts compatibles (PROTOCOLE reste 1) : `etat.exercice`, numéro de l'exercice servi (entier, facultatif, défaut 0), augmenté à chaque préparation, lancement ou arrêt, où le pas repart de 0 : un client accepte l'état d'un exercice plus récent quel que soit son pas et écarte celui d'un exercice plus ancien (§ 7) ; message `deplacer` de l'instructeur (navire déplacé exercice en cours ou en préparation, journalisé et rejoué), `VITESSE_DEPLACEMENT_MAX` ; acquittement des alarmes tenu par le serveur (ETDEL : « l'alarme acquittée sur une fenêtre devrait l'être sur toutes les fenêtres et stopper le buzzer ») : message `acquitter` d'une fenêtre de cabine (navire, code d'alarme « genre:nom »), message `etat_acquittements` du serveur aux fenêtres du navire (alarmes acquittées et pas de leur dernier acquittement), `FENETRES_ALARMES`, `ALARME_SONDEUR`, `ALARME_PILOTE`, `ALARME_NOM_MAX`, `ACQUITTEMENTS_MAX` ; propulseurs d'étrave d'un navire à `propulseurs_mode_requis` (ETDEL : « le mode manœuvre ne doit pas allumer les propulseurs ; il doit permettre de les allumer ») : aucun en service au départ (`choisis` 0), mise en service refusée hors du mode requis (`erreur`), déclenchés au passage dans un autre mode (règle du monde, absente au rejeu d'une session antérieure) |

## 1. Transport

- **TCP**, port `PORT_TCP_DEFAUT` du serveur : une session par client. Messages fiables et ordonnés dans les deux
  sens : présentation, description du monde, ordres, réglages de la simulation et de l'environnement, accusés et
  erreurs.
- **UDP**, port `PORT_UDP_DEFAUT` du serveur : états publiés toutes les `periode_etats` secondes d'horloge (perte
  tolérée, rien n'est renvoyé à la demande). Le client s'abonne en envoyant depuis sa socket UDP un datagramme
  `abonnement` qui porte son jeton de session, vers le port UDP du serveur ; le serveur envoie les états à l'adresse
  source de ce datagramme. Le client renouvelle l'abonnement toutes les
  `PERIODE_ABONNEMENT` secondes ; sans renouvellement pendant `DUREE_ABONNEMENT` secondes, il expire et le
  serveur coupe la session (poste parti sans fermer : PC coupé net, connexion TCP à moitié ouverte ; ses groupes de
  commande sont vacants, § 5 `commande`). Il prend fin avec la session TCP.
- **Horloge** : une seule heure de simulation, celle du serveur (`heure` = `pas` × `dt` : journal, rejeu, machines). Une
  seule **heure de l'exercice** (ETDEL, 16/12/2026) : date de début plus `heure`, plus le changement que l'instructeur fait à
  tout moment (message `eclairage`, `eclairage.decalage`) ; soleil, lune, nuit, feux à terre, marée, courants de marée et
  heure UTC du GPS la suivent.
- **Flux UDP** (0.16.0, § 7) : sur la même socket, le serveur envoie à chaque abonné les datagrammes du flux de son
  rôle : `etat` (vérité), `monde`, `instruments` (JSON) et des datagrammes NMEA 0183 au format IEC 61162-450 (texte
  ASCII commençant par les six octets `UdPbC\0`, jamais du JSON : un client les reconnaît à cet en-tête avant de lire
  un JSON).
- Les ports par défaut valent 0 dans `config_locale.toml` ; le pare-feu de Windows doit laisser passer les deux.
- Écoute (0.15.1) : TCP et UDP sur une même adresse numérique (`--ecoute`) ; `python -m pytheas.serveur` seul écoute
  sur 127.0.0.1 (ce PC seulement), le lanceur (Pytheas.exe) sur 0.0.0.0 (toutes les interfaces : cabines des autres
  PC ; `--ecoute 127.0.0.1` ou `[serveur] ecoute` de `config_locale.toml` pour rester local). Le poste instructeur
  reçoit les adresses où les cabines trouvent le serveur (`bienvenue.reseau`).

## 2. Codage

- Un message est un objet JSON (RFC 8259) en UTF-8, qui a un champ `"type"` (chaîne).
- TCP : un message par ligne, terminé par `"\n"` ; une ligne fait au plus `TAILLE_MAX_LIGNE` octets, fin de ligne
  comprise.
- UDP : un message par datagramme, au plus `TAILLE_MAX_DATAGRAMME` octets.
- Nombres : NaN et infinis interdits (ni constantes `NaN`, `Infinity`, ni nombre hors des flottants doubles comme
  `1e400`). Une grandeur sans objet ou infinie (profondeur en eau profonde, route fond à l'arrêt) vaut `null`, de
  même qu'un nombre non fini de l'état (calcul divergent : voir `etat`). Les entiers (pas, id, numéros) restent sous
  2⁵³ : Godot lit tous les nombres JSON en flottant double.
- Unités SI ; angles en radians ; caps, routes et directions publiés dans [0, 2π[ ; positions dans le plan de calcul
  de la zone (`n` vers le Nord grille, `e` vers l'Est, en m ; cahier § 4.7) et en WGS84 (`lat`, `lon` en degrés
  décimaux, positifs au Nord et à l'Est). Régimes en tr/s, signés (0.7.0 : > 0 en avant, < 0 en arrière) ; pas des
  hélices à pas variable en fraction de leur pas maximal `P_D_max` (négatif en pas inversé, 0.7.0) ; puissances en kW
  (0.6.0) ; pressions en Pa (0.7.0). L'affichage marin (nœuds, degrés et minutes, tr/min, pas en %) est
  fait par les clients.
- Objets et tableaux imbriqués sur `IMBRICATION_MAX` niveaux au plus.
- Un champ inconnu est ignoré (ajout compatible) ; un `"type"` inconnu reçu par le serveur vaut une erreur.

## 3. Déroulement d'une session

```
1. client → serveur, TCP   bonjour (rôle : cabine ou instructeur)
2. serveur → client, TCP   bienvenue, puis zone, puis navires, puis salle        (ou refus, puis fermeture)
3. client → serveur, UDP   abonnement, puis toutes les PERIODE_ABONNEMENT s
   serveur → client, UDP   etat, toutes les periode_etats s, tant que l'abonnement vit
4. cabine → serveur, TCP   ordres, cabine ; (J7) feux, signal, vue ; (0.15.1) marques, pilote ; (0.15.2) acquitter
   instructeur → serveur   simulation, environnement, preparation, exercice, liberer, scenario, arret_serveur ;
                           (0.15.2) deplacer ; (0.18.0) pnj, route
   serveur → client, TCP   accuse ou erreur, un par message, dans l'ordre ; à chaque changement de la salle
                           (préparation, lancement, arrêt, fenêtre de cabine qui arrive ou part), salle à toutes les
                           sessions, précédé de zone et navires quand l'exercice servi change ; (J7) son à toutes les
                           cabines à chaque signal sonore, vue aux autres fenêtres du navire à chaque ordre de vue ;
                           (0.15.1) etat_pilote aux fenêtres du navire à chaque changement de son pilote ;
                           (0.15.2) etat_acquittements aux fenêtres du navire à chaque acquittement d'une alarme ;
                           (07/11/2026) etat_commande aux fenêtres du navire à chaque changement de poste aux commandes ;
                           (0.17.0) affectation à l'écran d'une fenêtre à chaque changement de son affectation,
                           cabines au poste instructeur à chaque changement des écrans ou des cabines
   cabine → serveur, TCP   (0.17.0) ecran (annonce de l'écran, à chaque session) ; instructeur : configurateur
5. client → serveur, TCP   au_revoir, ou simple fermeture ; à son arrêt, le serveur envoie fin à chaque client.
```

`"id"` : entier ≥ 0 choisi par le client dans `ordres`, `simulation`, `environnement`, `cabine`, `preparation`,
`exercice`, `liberer`, `scenario`, `arret_serveur`, (J7) `feux`, `signal`, `vue`, (0.15.1) `marques`, `pilote`,
(0.15.2) `deplacer` et `acquitter`, (0.17.0) `ecran` et `configurateur`, (0.18.0) `pnj` et `route`,
rendu dans l'accusé ou l'erreur (`null` si le message n'en avait pas). Un message
salle, zone ou navires envoyé par le serveur entre deux peut précéder l'accusé : le client le lit comme tout message.

### 3.1 Rôles (J6a, protocole 1)

- **Poste instructeur** (`instructeur`) : ouvert par le serveur lui-même (`--instructeur`) ou lancé seul, sur ce PC
  ou un autre ; aucune clé (17/11/2026, décision d'ETDEL : le serveur n'est jamais exposé sur Internet). Le poste
  instructeur règle la simulation et l'environnement, prépare, lance,
  met en pause et arrête l'exercice, libère un navire figé, charge et enregistre les scénarios, demande l'arrêt du
  serveur (0.13.2, `arret_serveur`) ; **il ne conduit aucun navire** : ses ordres sont refusés (`erreur` « le poste
  instructeur ne conduit aucun navire »). 0.13.2 : **un seul poste instructeur connecté à la fois** ; un second
  bonjour d'instructeur vaut `refus` tant que le premier est connecté (« un poste instructeur est déjà connecté à ce
  serveur : un seul à la fois »). Fermer le poste instructeur n'arrête pas le serveur : l'exercice continue, et un
  poste se reconnecte quand on veut (le serveur ouvert avec `--instructeur` le rouvre aussi sur Entrée dans sa
  console).
- **Cabine** (`cabine`, défaut) : une fenêtre de Phileas qui conduit un navire **attribué à une cabine** par
  l'instructeur (`salle.cabines`) : celui demandé au bonjour (`navire`) ou par le message `cabine`, sinon (`navire`
  null) le premier attribué. Un navire demandé qui n'est pas attribué n'est pas refusé : `navire_joue` vaut `""` et la
  cabine attend (le serveur la lie au navire dès qu'il est attribué, et le dit dans `salle.navire`). Plusieurs
  fenêtres peuvent suivre le même navire (une par rôle de fenêtre, ou plusieurs PC).
  **Seules les fenêtres de conduite (`FENETRES_CONDUITE` : `tout_en_un`, `conning`, `vue_conning`, `conduite`) donnent
  des ordres**, pour les groupes d'organes qu'elles tiennent (§ 5 `commande`), appliqués dans l'ordre d'arrivée, le
  dernier reçu l'emportant commande par commande ; `vue3d`, `ecdis`, `radar`, `sondeur` (et tout autre rôle)
  affichent seulement : leurs ordres sont refusés (« ordres refusés : la fenêtre « vue3d » affiche seulement
  (fenêtres de conduite : tout_en_un, conning, vue_conning, conduite) »). **Une fenêtre `tout_en_un` est exclusive** :
  elle suit seule son navire, hors les fenêtres `ecdis` et `radar` (appareils à part, admis à côté d'elle). Une tout-en-un qui demande un navire déjà suivi par une autre fenêtre, ou toute fenêtre
  qui demande un navire suivi par une tout-en-un, est refusée : `refus` au bonjour (puis fermeture), `erreur` au
  message `cabine` (la session garde son navire) ; le motif le dit en clair (« fenêtre tout-en-un refusée : le navire
  « eflexer » est déjà suivi par 1 autre(s) fenêtre(s) (conning) ; une fenêtre tout-en-un doit être seule sur son
  navire »). Sans navire demandé (`navire` null), la fenêtre prend le premier navire attribué qu'elle peut suivre, et
  n'est refusée que si elle n'en peut suivre aucun. Quand les attributions changent, le serveur relie les fenêtres
  dans l'ordre de leur arrivée : une fenêtre qui ne peut plus suivre son navire attend (`salle.navire` `""`) qu'il se
  libère. Refus (`erreur`) : `simulation`, `environnement`, `preparation`, `exercice`, `liberer`, `scenario` et
  `arret_serveur` (« réservé au poste instructeur ») ; ordres pour un autre navire que le sien, ordres pendant la
  préparation (« exercice en préparation »), ordres pour un navire figé (« navire figé (<cause>) : ordres ignorés
  jusqu'à sa libération »).
- **Onglets du conning** (J7, 0.14.0) : rôles de fenêtre `conning` (tous les onglets : Conduite, Sondeur, Feux,
  Signaux, Vue, Mouillage et Amarrage à venir), `feux`, `signaux`, `vue` (un onglet chacun). Une fenêtre
  peut **regrouper plusieurs de ces rôles** (`FENETRES_ONGLETS`) en onglets : `fenetre` est alors leurs noms séparés
  par `SEPARATEUR_FENETRES`, sans blancs (« fe700,feux » ; ordre des onglets ; un rôle répété ne compte qu'une
  fois). Un regroupement qui contient un autre rôle (`tout_en_un`, `vue3d` — vue extérieure, affichage pur, sans
  onglets —, `ecdis`, `radar`, ou un rôle inconnu) est refusé : `refus` au bonjour, `erreur` au message `cabine`
  (« rôle de fenêtre « vue3d,feux » refusé : seuls conning, feux, signaux, vue se regroupent… »). Un rôle
  seul inconnu reste lu tel quel et n'affiche que (0.13.2). Un rôle retiré (`FENETRES_RETIREES`, § 9),
  seul ou regroupé, est refusé avec le rôle qui le remplace ; dans une disposition de cabine, il est remplacé. **Droits par organe** : une fenêtre a les droits de
  chacun de ses rôles ; ordres de conduite (`ordres`) : `tout_en_un`, `conning`, `vue_conning`, `conduite` (`FENETRES_CONDUITE`) ; feux de
  navigation (`feux`) : `tout_en_un`, `conning`, `feux` (`FENETRES_FEUX`) ; signaux sonores (`signal`) :
  `tout_en_un`, `conning`, `signaux` (`FENETRES_SIGNAUX`) ; point de vue de la vue extérieure (`vue`) : `tout_en_un`,
  `conning`, `vue`, et (0.15.1) `vue3d` qui publie son propre point de vue (`FENETRES_VUE`) ; toute autre fenêtre
  reçoit `erreur` (« feux refusé : la fenêtre « fe700 » n'a pas le tableau des feux (fenêtres admises : tout_en_un, conning, feux) »). La règle de la tout-en-un exclusive
  (0.13.2) reste. 0.15.1 : marques de jour
  (`marques`) : `tout_en_un`, `conning`, `feux` (`FENETRES_MARQUES`, celles des feux) ; pilote automatique (`pilote`) :
  `tout_en_un`, `conning`, `navipilot` (`FENETRES_PILOTE`). Une fenêtre `navipilot` règle le pilote mais ne donne pas
  d'ordres de conduite (`ordres` : `FENETRES_CONDUITE` seulement).
- **Onglets libres** (0.17.0, demande d'ETDEL : « je ne vois pas pourquoi le conning oblige à avoir tous les
  onglets ») : chaque onglet est un rôle de fenêtre, regroupable librement avec les autres (`FENETRES_ONGLETS`) :
  `conduite` (onglet Conduite : instruments de conduite et commandes ; il conduit : `FENETRES_CONDUITE`, prise de
  commande, alarmes de conduite), les instruments et les appareils, `feux`, `signaux`, `vue`, `mouillage` et
  `amarrage` (à venir) ; `conning` reste le conning complet (tous les onglets), pour qui le veut et pour la
  compatibilité. Droits inchangés : une fenêtre a les droits de chacun de ses rôles, la conduite exige le poste aux
  commandes.
- **Appareils réels** (0.20.0, J11b, demande d'ETDEL du 02/11/2026) : chaque appareil à l'image d'un appareil de
  passerelle réel est un rôle de fenêtre (onglet), regroupable avec tous les autres onglets (`APPAREILS`) : `fa170`
  (moniteur AIS), `fe700` (sondeur), `rd50` (afficheur à distance), `ds80` (loch Doppler), `gp170` (GPS), `navipilot`
  (pilote automatique), `zoellner` (automate de signaux sonores), `nl95` (tableau des feux), `rd33` (0.21.0 :
  répétiteur d'anémomètre à l'image du RD-33, afficheur `anemometre`), `indicateurs` (indicateurs d'angle de barre et
  de giration) ; `mosaique` (aucun droit)
  met les onglets de la fenêtre côte à côte sur l'écran, sans barre d'onglets (pupitre d'appareils). Le conning complet
  n'en a pas : les configurations enregistrées se relisent telles quelles. Droits de l'organe commandé : `navipilot`
  règle le pilote (`FENETRES_PILOTE`) et peut prendre la commande (`FENETRES_COMMANDE`, touche TAKE OVER) ;
  `zoellner` donne les signaux sonores (`FENETRES_SIGNAUX`) ; `nl95` règle les feux (`FENETRES_FEUX`, donc aussi les
  marques, qu'il ne propose pas) ; `fa170` règle le transpondeur AIS (message `ais`, admis de toute fenêtre de cabine
  comme depuis la 0.16.0) et acquitte les alarmes du genre `ais` ; `fe700` acquitte celles du genre `sondeur`. Les
  autres réglages des appareils (gradation, pages, unités, seuils de l'élève, totalisateurs) restent dans la cabine.
- **Écrans de cabine** (0.17.0, idée d'ETDEL du 30/10/2026) : Phileas est lancé sur chaque écran de la cabine
  (Phileas Vue pour une vue, Phileas Instruments pour des instruments ou des commandes). Chaque fenêtre s'annonce
  (message `ecran`) ; le serveur lui donne un **identifiant stable** (nom du PC, numéro d'écran de Windows,
  résolution : « GROS-PC#1@1920x1080 » ; jamais l'adresse IP, qui change ; deux PC du même nom se distinguent par
  l'identifiant d'appareil que Phileas tire à son premier lancement et garde : « ~3f2a1c » ; une seconde fenêtre sur
  le même écran : « /2 ») et un **grand numéro**, gardés d'une séance à l'autre (`<enregistrements>/cabines`) ; une
  fenêtre qui se réannonce depuis un autre écran du même PC garde, pendant sa session, son identifiant, donc son grand
  numéro et sa place (0.31.0) ; une fenêtre qui
  s'ouvre prend d'abord, sur son écran, une place de son application ; un appareil Android garde son identifiant dans
  les deux sens. Un
  écran jamais vu est **non attribué** : en mode `configuration`, sa session ne suit aucun navire (rôle `ecran`) et
  la fenêtre affiche son grand numéro. Le **configurateur** du poste instructeur dispose les écrans de chaque cabine
  sur un plan vu de dessus (places : nom lisible, écran, rôles, position, orientation, taille, hauteur) ; le serveur
  calcule la **vue** de chaque écran de vue (projection décentrée exacte depuis l'œil de l'officier : panoramique
  raccordé d'office, écrans de tailles différentes compris) ; l'instructeur **bascule** les écrans en `simulation`
  (un écran, une cabine ou tous) ou les remet en `configuration` ; l'exercice lancé,
  tout écran placé passe en `simulation`, comme celui qui s'annonce ensuite ; en simulation, le serveur lie lui-même la session
  à sa place (rôles de la place, navire attribué à sa cabine) et la fenêtre suit son affectation, sans relance à la
  main (elle se relance elle-même si son moteur de rendu doit changer). Un écran placé qui se présente reprend
  aussitôt sa place et son mode ; un écran qui se déconnecte devient **absent** sans arrêter l'exercice (son poste
  aux commandes devient vacant, règle de la 0.16.0) ; le lancement n'est jamais bloqué. Une fenêtre lancée avec son
  propre rôle (`ecran.libre` : ligne de commande, écran d'accueil, essais) est listée mais n'est affectée qu'à la
  demande de l'instructeur (bascule, identification, ou placée par lui avant qu'elle ait un navire ; placée une fois
  embarquée, elle garde son rôle et son navire jusqu'à une bascule ou au prochain lancement, 16/12/2026).
- **Arrêt et lancement** (ETDEL, 16/12/2026) : l'arrêt d'un exercice passe les écrans placés en `configuration`, le lancement
  en `simulation` ; une fenêtre libre dont la place a des rôles de son application est alors prise en main. Chaque écran le
  reçoit par `affectation`.
- **Vues liées** (0.17.0) : une vue panoramique s'étend sur plusieurs fenêtres de vue, sur un ou plusieurs PC ; leur
  point de vue, leur regard et leurs jumelles changent ensemble : une vue `vue3d` liée (`bonjour.vue_liee`, ou écran
  de vue affecté en simulation) qui publie son point de vue le voit relayé aux autres vues liées du navire (et
  toujours aux autres fenêtres qui ne sont pas des vues 3D) ; chaque fenêtre y ajoute l'azimut de son écran.
- **Exercice** : `preparation` (aucune physique ; l'état publié montre les navires de la préparation à leur
  position de départ, `pause` vrai, vitesses de départ, régimes nuls : un aperçu) ou `en_cours` (physique en marche ;
  la pause est celle de la simulation). `exercice` `lancer` : de la préparation à l'exercice en cours (navires
  établis à leur vitesse, journaux de session ouverts, simulation hors pause) ; `arreter` : retour en préparation,
  navires ramenés à leur position de départ. Le serveur lancé avec un scénario (`--scenario`, essais) démarre en
  cours ; lancé pour le poste instructeur (`--instructeur`, `--preparation`), en préparation.

## 4. Lecture des messages et forme canonique

Une **trame** est le texte d'un message : la ligne TCP sans sa fin de ligne, ou le datagramme. Lire une trame, c'est
la valider selon ce document puis la rendre sous sa **forme canonique**, la même des deux côtés. Python :
`protocole.lire_message(trame)` (forme canonique, ou `ErreurProtocole` avec le motif) ; GDScript : son pendant dans
`Phileas/reseau/protocole.gd`.

### 4.1 Types des champs

| Type | Valeur JSON admise |
|---|---|
| nombre | nombre JSON fini ; `true` et `false` ne sont pas des nombres |
| entier | nombre de valeur entière, de 0 à 2⁵³ − 1 (9 007 199 254 740 991) ; s'écrit `12`, `12.0` ou `1.2e1` |
| chaîne | chaîne JSON (UTF-8) |
| booléen | `true` ou `false` |
| objet, tableau | objet JSON, tableau JSON |
| réglages | objet `{"vent": vecteur, "courant": vecteur, "visibilite": nombre > 0, "nuages": nombre, "pluie": nombre}`, `vent` et `courant` obligatoires, `visibilite` facultative (défaut `VISIBILITE_DEFAUT`, 0.11.0), `nuages` et `pluie` facultatifs, de 0 à 1 (défauts `NUAGES_DEFAUT`, `PLUIE_DEFAUT`, 0.15.1) |
| vecteur | objet `{"vitesse": nombre, "direction": nombre}`, les deux obligatoires |
| route | (0.18.0) objet `{"points": [...], "vitesse": nombre ≥ 0, "depart": nombre ≥ 0 ou null, "fin": chaîne}` : route d'un PNJ (`pytheas/serveur/trafic/cinematique.py` : PNJ cinématique). `points` : tableau de 1 à `ROUTE_POINTS_MAX` objets `{"n", "e", "vitesse", "attente", "rayon", "barre", "statut"}` : `n`, `e` (nombres, obligatoires) : m, point tournant dans le plan de calcul ; `vitesse` (nombre ≥ 0 ou null, défaut null : inchangée) : m/s, vitesse fond du segment qui part de ce point ; `attente` (nombre de 0 à `ROUTE_ATTENTE_MAX`, défaut 0) : s, arrêt au point avant de repartir ; `rayon` (nombre > 0 ou null, défaut null) : m, rayon de la giration au point ; `barre` (nombre > 0 ou null, défaut null) : rad, angle de barre de la giration ; au plus l'un des deux (les deux null : rayon automatique, celui de 10° de barre) ; le rayon d'un PNJ cinématique est au moins 1,5 fois sa longueur ; (0.26.0) `statut` (l'une de `STATUTS_POINT_ROUTE` : `STATUTS_TRAFIC` sans `a_quai` (0.31.0), ou null ; absent de la forme canonique quand il est null) : statut de navigation que le navire prend quand il passe ce point (feux, marques et état AIS suivent ; événement `statut` au journal). `vitesse` (obligatoire) : m/s, vitesse du premier segment (de la position du navire au point 0). `depart` (défaut null : aussitôt) : s d'exercice (`heure`) du départ ; avant, le navire casse son erre et attend, cap tenu. `fin` (défaut `FIN_ROUTE_DEFAUT`) : l'une de `FINS_ROUTE` : `continuer` (cap et vitesse gardés après le dernier point ; (27/11/2026) la `vitesse` du dernier point, s'il en porte une, s'applique à partir de ce point, 0 l'y arrête), `stopper` (arrêt au dernier point, cap tenu), `boucler` (retour au point 0 ; une route d'un seul point finit comme `stopper`), `disparaitre` (navire retiré du monde), `mouiller` (J14 ; comme `stopper` en attendant) |
| X ou null | X, ou `null` |

### 4.2 Règles de lecture

Une trame est **valide** si toutes ces conditions sont remplies ; sinon elle est refusée en entier, jamais lue à
moitié.

1. Texte JSON (RFC 8259, syntaxe stricte) en UTF-8 (RFC 3629), un seul objet (des blancs JSON peuvent l'entourer,
   une fin de ligne finale comprise) ; ni NaN, ni infini, ni nombre hors des flottants doubles, qu'il soit écrit
   avec un point, un exposant ou en entier (`1e400`, ou 1 suivi de 400 zéros), **nulle part dans la trame** (champs
   inconnus compris) ; chaînes en UTF-8 après échappements (un échappement `\uD800` à `\uDFFF` doit former une
   paire de demi-codets : un demi-codet isolé est refusé) ; aucune chaîne ni clé ne contient le caractère NUL
   (U+0000, qui ne s'écrit que `\u0000` : une chaîne de Godot ne peut pas le contenir), là non plus nulle part
   dans la trame ; objets et tableaux imbriqués sur `IMBRICATION_MAX` niveaux au plus, l'objet du message étant le
   niveau 1 (`{"type": "x", "a": [[1]]}` a 3 niveaux). Tout autre caractère est gardé tel quel, partout : un U+FEFF
   (marque d'ordre des octets), écrit `\ufeff` ou en octets `EF BB BF`, en tête d'une chaîne ou d'une clé en fait
   partie (`"\ufefftype"` n'est pas la clé `"type"`).
2. Taille de la trame, sans fin de ligne finale : au plus `TAILLE_MAX_LIGNE` − 1 octets pour un message TCP, au plus
   `TAILLE_MAX_DATAGRAMME` octets pour un message UDP (`abonnement`, `etat`).
3. `"type"` présent : l'une des trente et une chaînes des § 5 à 7 (quatorze jusqu'à la 0.12.0, vingt en 0.13.0 et
   0.13.1, vingt et une en 0.13.2 ; J7 : `feux`, `signal`, `son`, `vue`, ce dernier envoyé dans les deux sens ;
   0.15.1 : `marques`, `pilote`, `etat_pilote` ; 0.15.2 : `deplacer`, `acquitter`, `etat_acquittements`)
   (`prediction`, retiré en 0.7.0, est un type inconnu) ; 0.16.0 : trente-sept, avec `commande`, `afficheur`,
   `ais`, `eclairage` (TCP, client) et `monde`, `instruments` (UDP, serveur) ; 0.17.0 : quarante et une, avec `ecran`,
   `configurateur` (TCP, client), `affectation` et `cabines` (TCP, serveur) ; 0.18.0 : quarante-trois, avec `pnj` et
   `route` (TCP, instructeur) ; 07/11/2026 : `etat_commande` (TCP, serveur) ; 0.31.0 : cinquante, avec `efforts` (TCP,
   serveur).
4. Chaque champ **obligatoire** est présent ; chaque champ présent, obligatoire ou facultatif, a le type documenté ;
   `null` n'est admis que pour un champ « ou null » ; les contraintes documentées sont tenues.
5. Les champs inconnus, à tout niveau d'un objet documenté, sont ignorés.

### 4.3 Forme canonique

La forme canonique d'une trame valide est un objet JSON :

- qui contient `"type"` et exactement les champs documentés de chaque objet (champs inconnus retirés) ;
- où chaque champ facultatif absent prend sa **valeur par défaut** documentée (`null` pour un champ « ou null ») ;
- où **tous les nombres sont des flottants**, entiers compris (`12` se lit 12.0), et où `null` est conservé ;
- où zéro est toujours +0.0 : un zéro négatif (`-0`, `-0.0`, `-0e5`), dans un champ nombre comme dans un champ
  entier, se lit 0.0 ;
- où les tableaux gardent leur ordre, et où les tables libres (`ordres` : nom de commande → valeur) gardent toutes
  leurs entrées ;
- **trié** quand il est écrit : clés dans l'ordre de leurs points de code, à tout niveau (fichiers d'exemple).

Deux formes canoniques sont égales si elles ont les mêmes clés, les mêmes chaînes et booléens, les mêmes `null` et
les mêmes nombres au bit près (comparaison exacte des flottants doubles, aucune tolérance, signe de zéro compris :
la comparaison porte sur le motif binaire IEEE 754, pas sur l'égalité des nombres, pour laquelle −0.0 = +0.0).

### 4.4 Précision des nombres

Un nombre JSON se lit au flottant double le plus proche (IEEE 754, arrondi au plus près). Python le fait (`json`).
Phileas le fait aussi, avec son propre lecteur JSON (`Phileas/reseau/json_strict.gd` : syntaxe stricte de la
RFC 8259, UTF-8 vérifié, chemin rapide de Clinger (1990), sinon correction exacte en entiers) : il lit chaque trame
au bit près comme Python, y compris les nombres de 17 chiffres significatifs que le serveur publie dans l'état
(vérifié sur 60 000 nombres).

La classe `JSON` de Godot 4.7.2 ne lit pas toujours au plus près. Mesure sur 24 000 nombres tirés au hasard
(version 0.4.0) : elle lit exactement tout nombre écrit avec au plus 15 chiffres significatifs D et une échelle de
10^−22 à 10^22 (valeur D·10^k, |k| ≤ 22 : le « chemin rapide » de Clinger) et tout entier écrit sans point ni
exposant jusqu'à 2⁵³, mais s'écarte jusqu'à 7·10² ulps (écart relatif d'environ 2·10⁻¹³) au-delà, et
`9007199254740991.0` devient 9007199254740990 ; elle admet aussi des écritures que la RFC 8259 refuse (virgule
finale, `01`, `1.`). Un client Godot ne lit donc pas le protocole avec elle. Les trames d'exemple (§ 11) n'emploient
de toute façon que des nombres qu'elle lit exactement (au plus 15 chiffres significatifs et une échelle dans
[10^−22, 10^22], ou un entier sans point ni exposant jusqu'à 2⁵³), hors les nombres hors
des flottants des trames invalides.

## 5. Messages TCP du client

### bonjour

```json
{"type": "bonjour", "protocole": 1, "client": "phileas", "version": "0.13.0", "role": "cabine", "navire": "eflexer", "fenetre": "ecdis"}
{"type": "bonjour", "protocole": 1, "client": "phileas", "version": "0.13.0", "role": "instructeur"}
```

Premier message obligatoire. Un autre premier message, ou une version de protocole différente, vaut `refus` puis
fermeture.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| protocole | entier, égal à `PROTOCOLE` | obligatoire | version du protocole parlée par le client |
| client | chaîne | facultatif (`""`) | nom du programme client |
| version | chaîne | facultatif (`""`) | version du programme client |
| role | chaîne | facultatif (`"cabine"`) | (J6a) rôle demandé, l'un de `ROLES` : `"cabine"` ou `"instructeur"` ; tout autre rôle vaut `refus` (§ 3.1) ; `"poste"` jusqu'à la 0.12.0 |
| navire | chaîne ou null | facultatif (`null`) | (J6a) cabine : navire demandé ; `null` : le premier navire attribué à une cabine ; (0.13.2) `""` : aucun pour l'instant, la fenêtre choisira par le message `cabine` (écran d'accueil de Phileas : la session n'occupe aucun navire avant ce choix) |
| fenetre | chaîne | facultatif (`FENETRE_DEFAUT`) | (J6a) rôle de la fenêtre d'une cabine, l'un de `FENETRES` (J20 : `radar`, Phileas Radar, un radar du serveur par fenêtre, message `radar`) ; 0.13.2 : seules `tout_en_un` et `conning` donnent des ordres, et `tout_en_un` est exclusive (§ 3.1) ; un rôle inconnu est lu tel quel et n'affiche que ; (J7) ou plusieurs rôles d'onglets regroupés (« fe700,feux », § 3.1) ; 0.16.0 : `vue_conning` (Phileas Vue sur un écran, conduit) et rôles des instruments (`FENETRES_INSTRUMENTS`, regroupables) |
| poste | chaîne | facultatif (`""`) | (0.16.0) nom du PC qui porte la fenêtre (identité de la fenêtre, liste des fenêtres par PC du poste instructeur) |
| numero | entier | facultatif (`1`) | (0.16.0) rang de la fenêtre sur ce PC (plusieurs Phileas Vue sur un même PC) |
| vue_liee | booléen | facultatif (`false`) | (0.17.0) vue panoramique liée aux autres vues liées du navire (§ 3.1, message `vue`) |
| champs | booléen | facultatif (`false`) | (0.22.0, J12) le poste demande les messages `champs` et `marees` (poste instructeur ; fenêtre de cabine d'un serveur en mode labo pour `champs` seulement) ; ignoré des autres |

### ordres

```json
{"type": "ordres", "id": 12, "navire": "propre", "ordres": {"barre": 0.17, "regime": 1.2}}
{"type": "ordres", "id": 31, "navire": "propre", "ordres": {"pas": 0.75, "drapeau_tribord": 1, "barre_babord": 0.1, "barre_tribord": 0.05, "propulseur": -0.5}}
{"type": "ordres", "id": 40, "navire": "propre", "ordres": {"mode": 0, "pas": -0.6}}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de l'exercice |
| ordres | objet non vide : nom de commande → nombre | obligatoire | seules les commandes présentes changent |

Commandes connues : celles de la liste `commandes` du navire (message `navires`) :

| Commande | Unité | Sens |
|---|---|---|
| `"barre"` | rad | barre ordonnée, > 0 à tribord ; tous les safrans du même angle |
| `"barre_<nom>"` | rad | (0.6.0) barre ordonnée du seul safran `<nom>` ; n'existe que pour un navire à safrans nommés (`safrans` du message `navires` : safrans séparés, braqués un à un) |
| `"regime"` | tr/s, signé | régime ordonné de toutes les lignes d'arbres à pas fixe ; (0.7.0) > 0 en avant, < 0 en arrière, de `regime_min` à `regime_max` (message `navires`) ; c'est la consigne de la machine, que le régime réel (`etat.regimes`) suit avec sa dynamique (inversion, air de lancement, programme de charge) ; un navire à pas variable n'en a pas |
| `"regime_<nom>"` | tr/s, signé | (0.5.0) régime ordonné de la seule ligne d'arbres `<nom>` ; n'existe que pour un navire à hélices nommées à pas fixe (`helices` du message `navires`) |
| `"pas"` | fraction de `P_D_max`, ou levier | (0.6.0) pas ordonné de toutes les lignes à pas variable (`helices` du message `navires`, `type` `"CPP"`) : fraction du pas maximal en avant `P_D_max` de chaque hélice, de 0 à 1 ; (0.7.0) machine à modes (`mode_<nom>` parmi les `commandes`) : position du levier de chaque ligne, de −1 (arrière toute) à +1 (avant toute), voir `pas_<nom>` ; machine sans mode à pas inversé : négatif jusqu'au `pas_min` de la ligne |
| `"pas_<nom>"` | fraction de `P_D_max`, ou levier | (0.6.0) pas ordonné de la seule ligne à pas variable `<nom>`, de 0 à 1 ; (0.7.0) machine à modes : **position du levier** de la ligne, de −1 à +1 : en mode manœuvre, le pas ordonné vaut le levier en avant (comme en 0.6.0) et levier·\|`pas_min`\| en arrière, au régime constant ; en mode combiné, le combinateur de la machine tire du levier la consigne de régime et de pas ; machine sans mode : pas ordonné, de `pas_min` (0 sans pas inversé) à 1 |
| `"drapeau_<nom>"` | 0 ou 1 | (0.6.0) 1 : ligne à pas variable `<nom>` débrayée, hélice en drapeau ; 0 : embrayée, à son régime constant ; sans ordre commun (aucun `"drapeau"`) |
| `"mode"` | 0 ou 1 | (0.7.0) mode de toutes les lignes d'une machine à modes (`mode_<nom>` parmi les `commandes`) |
| `"mode_<nom>"` | 0 ou 1 | (0.7.0) mode de commande de la ligne à pas variable `<nom>` : `MODE_COMBINE` (0 : combinateur, régime et pas tirés du levier) ou `MODE_MANOEUVRE` (1 : régime constant, le levier donne le pas) ; sans ordre, le mode par défaut de la machine du navire (publié dans `etat.modes`) ; le levier `pas_<nom>` garde sa position d'un mode à l'autre |
| `"propulseur"` | sans dimension, de −1 à +1 | (0.6.0) ordre de tous les propulseurs latéraux ; n'existe que pour un navire à deux propulseurs ou plus |
| `"propulseurs_choisis"` | entier, masque de bits, de 0 à 2^n − 1 | (0.15.1, demande d'ETDEL : « on devrait pouvoir choisir lesquels on veut (ils n'ont pas le même effet vu qu'ils ne sont pas placés au même endroit) ») **propulseurs d'étrave en service, au choix**, navire à deux propulseurs ou plus (`COMMANDE_CHOIX_PROPULSEURS`) : le bit i (valeur 2^i) vaut 1 quand le propulseur i (ordre de `propulseurs` du message `navires`) est en service ; borné à [0, 2^n − 1] puis arrondi à l'entier ; 0 : aucun. L'ordre reste **commun** à tous les propulseurs en service (règle d'ETDEL inchangée) : le monde, au début du pas où l'ordre s'applique, donne l'ordre commun aux propulseurs choisis et ramène les autres à 0 ; l'ordre commun est le premier ordre non nul des propulseurs (après un regroupement, chacun vaut l'ordre commun ou 0 ; un `propulseur` du même message les met tous à sa valeur), 0 s'il n'y en a pas : une cabine envoie donc `propulseur` avec chaque changement de choix. Publié dans `etat.navires[].choisis`. Tant qu'aucun choix n'a été donné, tous sont en service. Remplace `propulseurs_en_service` : le dernier reçu des deux l'emporte. 0.15.2 (ETDEL : « le mode manœuvre ne doit pas allumer les propulseurs ; il doit permettre de les allumer ») : un navire à `navires[].propulseurs_mode_requis` (E-Flexer) part **sans propulseur en service** (`choisis` 0) ; hors du mode requis (une ligne au moins dans un autre mode, d'après les ordres en cours et ceux du message), une mise en service (`propulseurs_choisis` non nul) est **refusée** (`erreur` « propulseurs d'étrave : mise en service refusée hors du mode manœuvre de la machine ») ; repasser en mode combiné **déclenche** les propulseurs en service (`propulseurs_choisis` ramené à 0, leurs ordres à 0, au pas où le mode s'applique) ; au retour dans le mode requis, ils restent arrêtés jusqu'à leur remise en service. Le passage en mode manœuvre et la mise en service peuvent partir dans le même message. Règle du monde, journalisée par les ordres et refaite au rejeu ; absente au rejeu d'une session antérieure à la 0.15.2 |
| `"propulseurs_en_service"` | entier, de 1 au nombre de propulseurs | (J6a à 0.15.0 ; **plus accepté des cabines depuis la 0.15.1**, `propulseurs_choisis` le remplace ; le monde le lit encore pour rejouer au bit près les journaux de la 0.13.0 à la 0.15.0) **commande commune des propulseurs d'étrave** d'un navire à deux propulseurs ou plus (`ORDRE_COMMUN_PROPULSEURS`) : nombre de propulseurs en service, borné puis arrondi à l'entier ; avec lui, le serveur (le monde, au début du pas où l'ordre s'applique, de façon déterministe et donc rejouée) donne aux k premiers propulseurs (ordre de `propulseurs` du message `navires`) l'ordre du premier, c'est-à-dire l'ordre commun `propulseur`, et ramène les autres à 0 : un propulseur hors service ne pousse pas ; publié dans `etat.navires[].en_service`. Tant qu'il n'a pas été donné, tous les propulseurs sont en service et les ordres de la 0.12.0 s'appliquent tels quels. Une cabine ne commande jamais un propulseur seul : elle envoie `propulseur` (ou `propulseur_<nom>` pour un navire à un seul propulseur) et `propulseurs_en_service` ; l'accusé rend l'ordre commun développé par propulseur, avant le regroupement |
| `"propulseur_<nom>"` | sans dimension, de −1 à +1 | (0.5.0) ordre du propulseur latéral `<nom>` (`propulseurs` du message `navires`) : fraction de son régime maximal ; > 0 pousse vers tribord (pour un propulseur sur l'avant, l'avant abat sur tribord) ; la poussée suit ordre·\|ordre\| |

Un nom de navire ou de commande inconnu fait refuser tout le message par le serveur (`erreur`, rien n'est
appliqué). **Développement** (règle générale de la 0.6.0 ; `regime` seul en 0.5.0) : un ordre sans suffixe vaut pour
toutes les pièces nommées de sa famille, et le serveur le **développe** dès la réception en un ordre suffixé par
pièce, de même valeur ; un ordre suffixé présent dans le même message l'emporte sur ce développement
(`{"regime": 1.5, "regime_tribord": 0.0}` donne `regime_babord` 1,5 et `regime_tribord` 0). Familles : `barre` en
`barre_<nom>` (safrans nommés), `regime` en `regime_<nom>` (hélices nommées à pas fixe), `pas` en `pas_<nom>` (hélices
à pas variable), `mode` en `mode_<nom>` (0.7.0, machine à modes),
`propulseur` en `propulseur_<nom>` (deux propulseurs ou plus). Les ordres en cours, l'accusé, le
journal et le rejeu ne portent alors que des ordres suffixés pour ces familles. Un navire sans pièce nommée n'a que
`barre` et `regime` (comportement de la 0.4.0) ; un navire à un seul propulseur n'a que `propulseur_<nom>` (0.5.0).
**Bornage** : une valeur hors limites est bornée (barres, `barre` comme `barre_<nom>`, à ±`barre_max` ; régimes,
`regime` comme `regime_<nom>`, à [`regime_min`, `regime_max`] ; pas de chaque ligne à [`ORDRE_PAS_MIN`,
`ORDRE_PAS_MAX`] pour une machine à modes (levier, 0.7.0), sinon à [`pas_min` de la ligne, `ORDRE_PAS_MAX`] ([0, 1]
sans pas inversé) ; propulseurs à ±`ORDRE_PROPULSEUR_MAX`) ; un drapeau ou un mode est ramené à 0 ou 1 (borné à [0, 1], puis 1 dès 0,5) ; l'accusé rend
les valeurs retenues, après développement et bornage. Appliqués au début du pas suivant et journalisés avec son numéro
(cahier § 4.8).

J6a : accepté d'une cabine seulement, pour le navire qu'elle conduit (`bienvenue.navire_joue`, `salle.navire`),
exercice en cours et navire non figé (§ 3.1) ; jamais du poste instructeur ; d'une fenêtre de conduite seulement
(`FENETRES_CONDUITE`), pour les groupes d'organes qu'elle tient (message `commande`).

### simulation

```json
{"type": "simulation", "id": 13, "pause": true, "acceleration": 5.0}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| pause | booléen ou null | facultatif (`null` : inchangée) | pause de la simulation |
| acceleration | nombre > 0, ou null | facultatif (`null` : inchangée) | facteur d'accélération du temps réel |

Au moins l'un de `pause` et `acceleration` n'est pas `null`. Le serveur refuse (`erreur`) une accélération
au-delà de son maximum (20, ×1 à ×20 au cahier § 3). J6a : réservé au poste instructeur ; en préparation,
l'accélération est gardée pour le lancement, la pause est sans objet (l'exercice démarre hors pause).

### environnement

```json
{"type": "environnement", "id": 14, "vent": {"vitesse": 10.0, "direction": 4.712389}, "courant": {"vitesse": 0.5, "direction": 1.570796}}
```

Vent et courant uniformes de l'exercice (0.4.0), voir § 8. J6a : réservé au poste instructeur ; en préparation, le
réglage devient l'environnement de départ de la préparation (sans rampe au lancement), à chaud en cours d'exercice.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| vent | vecteur ou null | facultatif (`null` : inchangé) | vent vrai moyen à 10 m : vitesse (m/s), direction vraie **d'où il vient** (rad) |
| courant | vecteur ou null | facultatif (`null` : inchangé) | courant : vitesse (m/s), direction vraie **vers où il porte** (rad) |
| visibilite | nombre > 0 ou null | facultatif (`null` : inchangée) | (0.11.0) visibilité météorologique (m) ; bornée à [`VISIBILITE_MIN`, `VISIBILITE_MAX`] ; rampe de 60 s sur 1/V (§ 8) ; sans effet sur la physique |
| nuages | nombre ou null | facultatif (`null` : inchangé) | (0.15.1) couverture du ciel, de 0 (clair) à 1 (couvert) ; bornée à [0, 1] et arrondie au millième (`DECIMALES_METEO`) ; rampe linéaire de 60 s ; affichage seul |
| pluie | nombre ou null | facultatif (`null` : inchangée) | (0.15.1) intensité de la pluie : 0 aucune, 0,3 faible, 0,6 modérée, 1 forte ; mêmes bornes, arrondi et rampe ; affichage seul (la pluie ne réduit pas la visibilité d'elle-même : l'instructeur règle les deux) |
| rafales | nombre ou null | facultatif (`null` : inchangé) | (0.22.0, J12) facteur de rafale : rafale de 3 s sur vent moyen de 10 min (OMM) ; borné à [`RAFALES_MIN`, `RAFALES_MAX`] et arrondi au millième ; 1 : aucune rafale ; rampe linéaire de 60 s ; agit sur le vent de chaque navire (rafales tirées de la graine du navire, reproductibles au bit près, § 8) |
| maree | objet ou null | facultatif (`null` : inchangée) | marée d'un monde réglée par l'instructeur, avant ou pendant l'exercice (une seule marée, pas par zone) : `coefficient` (entier de `COEFFICIENT_MAREE_MIN` 20 à `COEFFICIENT_MAREE_MAX` 120), `pm` (chaîne ISO 8601 avec fuseau : instant d'une pleine mer au port de référence, Le Havre ; remplace `port` et `pm_h` le 16/12/2026), obligatoires ; le serveur refuse (`erreur`, avec le motif, rien du message n'est appliqué) un instant illisible, un exercice à marée fixe et des cours d'eau trop espacés au nouveau coefficient ; la même marée revient toutes les 12 h 25 depuis cet instant ; appliquée au début du pas suivant, journalisée et rejouée ; `champs.coefficient` et `marees` suivent |
| portes_forcees | tableau de chaînes ou null | facultatif (`null` : inchangé) | (0.29.0) portes d'écluse forcées fermées par l'instructeur, avant ou pendant l'exercice : le **jeu complet** des id de `champs.portes` (il remplace le précédent ; `[]` lève tout forçage) ; une porte forcée est fermée quel que soit l'état dérivé de la marée ; le serveur refuse (`erreur`, avec le motif, rien du message n'est appliqué) un id inconnu et une zone sans portes ; en exercice, appliqué au début du pas suivant, journalisé et rejoué ; en préparation, retenu pour l'aperçu et écrit au scénario (`[environnement] portes_forcees`, tableau de chaînes) |

```json
{"type": "environnement", "id": 47, "nuages": 0.875, "pluie": 0.6}
```

Au moins l'un de `vent`, `courant`, `visibilite`, `nuages`, `pluie`, `rafales`, `maree` et `portes_forcees` n'est pas `null` ; un vecteur présent remplace à la fois la vitesse et la
direction. Hors bornes, une valeur est ramenée dans ses bornes et l'accusé rend les valeurs retenues : vitesse du
vent dans [0, `VENT_MAX`], du courant dans [0, `COURANT_MAX`], direction quelconque ramenée dans [0, 2π[.
Accepté au début du pas suivant et journalisé (la cible) avec son numéro, comme les ordres. Depuis la 0.6.0, ce
n'est plus un échelon : le vent et le courant effectifs vont de leur valeur à ce pas vers la cible en 60 s de temps
simulé (rampe, § 8) ; l'accusé rend la cible retenue, l'état publie les valeurs effectives.

### zones

```json
{"type": "zones", "id": 61, "zones": [{"nom": "Brume du détroit", "points": [[51.02, 1.45], [51.06, 1.55], [51.0, 1.62], [50.96, 1.52]], "vent": null, "courant": null, "visibilite": 370.4, "rafales": null, "bordure": 800.0}]}
```

(0.22.0, J12 ; souhait d'ETDEL du 26/10/2026) Zones d'environnement dessinées par l'instructeur sur sa carte : le
**jeu complet**, qui remplace le précédent (`[]` : aucune zone). Réservé au poste instructeur (`TYPES_INSTRUCTEUR`). En
préparation, elles deviennent les zones de départ de la préparation (rangées dans le scénario, `[[environnement.zones]]`,
jamais dans zone.toml ni dans le paquet) ; en cours d'exercice, elles sont acceptées au début du pas suivant,
journalisées avec son numéro (genre `zones` du journal des ordres) et rejouées au bit près. Rampe de 60 s de temps
simulé (§ 8) : une zone retirée ou changée disparaît, une zone nouvelle ou changée apparaît.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| zones | tableau d'objets zone (au plus `ZONES_MAX`, noms distincts) | obligatoire | zones d'environnement |

Objet zone :

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| nom | chaîne non vide | obligatoire | nom de la zone (unique dans le message) |
| points | tableau de [lat, lon] (degrés WGS84), de 3 à `ZONE_POINTS_MAX` | obligatoire | polygone simple, fermé implicitement |
| vent | vecteur ou null | facultatif (`null` : la zone ne change pas le vent) | vent vrai moyen à 10 m dans la zone : vitesse (m/s), direction vraie d'où il vient (rad) ; remplace celui de l'exercice |
| courant | vecteur ou null | facultatif (`null`) | courant réglé dans la zone : vitesse (m/s), direction vraie vers où il porte (rad) ; remplace le courant réglé de l'exercice et s'ajoute, comme lui, au courant de marée |
| visibilite | nombre > 0 ou null | facultatif (`null`) | visibilité météorologique dans la zone (m), bornée comme celle du message `environnement` |
| rafales | nombre ou null | facultatif (`null`) | facteur de rafale dans la zone, de `RAFALES_MIN` à `RAFALES_MAX` |
| bordure | nombre ≥ 0 | facultatif (`BORDURE_ZONE_DEFAUT`, 500) | m : largeur de la bordure intérieure où les réglages de la zone se raccordent linéairement à ceux du dehors (au plus `BORDURE_ZONE_MAX`) |

Au moins l'un de `vent`, `courant`, `visibilite`, `rafales` n'est pas `null`. Bornage comme le message `environnement`
(vitesses, directions, visibilité) ; l'accusé (`accuse.zones`) rend les zones retenues. Composition (§ 8) : dans
l'ordre des zones, poids = intensité (rampe) × raccord de bordure ; la position du milieu du navire décide.

### cabine

```json
{"type": "cabine", "id": 3, "navire": "eflexer"}
{"type": "cabine", "id": 4, "navire": "eflexer", "fenetre": "conning"}
```

(J6a) Une cabine choisit le navire qu'elle conduit, parmi ceux attribués à une cabine (`salle.cabines`) ; accusé
`{"type": "accuse", "id": 3, "navire": "eflexer"}`, puis salle à toutes les sessions (une fenêtre de plus). 0.13.2 :
`erreur` si la fenêtre ne peut pas suivre ce navire (tout-en-un exclusive, § 3.1) ; elle garde alors son navire.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire à conduire ; non attribué : `erreur` |
| fenetre | chaîne ou null | facultatif (`null` : inchangée) | (0.13.2) nouveau rôle de la fenêtre (l'un de `FENETRES`), choisi après le bonjour (écran d'accueil) ; la règle de la tout-en-un exclusive s'applique avec lui ; refusé : la session garde son navire et son rôle |

### preparation

```json
{"type": "preparation", "id": 21, "preparation": {"nom": "accostage_rade", "titre": "Accostage", "zone": "essai", "debut": "2026-10-28T19:00:00Z", "environnement": {"vent": {...}, "courant": {...}, "visibilite": 18520.0}, "navires": [{"nom": "eflexer", "modele": "ferry_215", "cabine": "Cabine 1", "n": -300.0, "e": 8300.0, "cap": 1.5708, "vitesse": 3.0867}]}}
```

(J6a, instructeur) Préparation complète de l'exercice (situation de départ) : remplace la précédente, exercice en
préparation seulement (sinon `erreur`). Le serveur la vérifie (zone et modèles de la bibliothèque, noms, une cabine
par navire, position dans l'emprise, pas à terre, pas échoué, aucun contact au départ), construit l'aperçu, accuse
(`{"type": "accuse", "id": 21}`), puis envoie à toutes les sessions zone, navires et salle.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| preparation | objet (ci-dessous) | obligatoire | situation de départ |

Objet `preparation` (le même dans `salle.preparation`, où les quatre coordonnées sont toujours données) :

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| nom | chaîne | obligatoire | nom de la préparation (lettres minuscules, chiffres et `_`), celui du scénario écrit |
| titre | chaîne | facultatif (la valeur de `nom`) | titre lisible |
| zone | chaîne | obligatoire | zone de la bibliothèque (`salle.bibliotheque.zones`) |
| debut | chaîne | obligatoire | date et heure UTC du début de l'exercice, ISO 8601 avec fuseau (éclairage des vues) ; réglée en préparation seulement, l'exercice en cours n'en change pas |
| environnement | réglages | obligatoire | vent, courant et visibilité de départ (§ 8) |
| navires | tableau d'objets `{nom, modele, titre, cabine, lat, lon, n, e, cap, vitesse, instruments, livree, route}` | obligatoire | `nom` : chaîne non vide (1 à 40 lettres sans accent, chiffres, `_` ou `-`) ; `modele` : navire de la bibliothèque ; `titre` : chaîne, facultatif (la valeur de `modele`) ; `cabine` : chaîne, facultatif (`""` : navire non joué), au plus une cabine par navire et un navire par cabine ; `lat`, `lon` (degrés WGS84) et `n`, `e` (m, plan de calcul) : nombres ou null, facultatifs (`null`) dans ce message, l'une des deux paires au moins (l'autre est calculée par le serveur ; les deux données : `n`, `e` font foi) ; `cap` : nombre, cap vrai (rad) ; `vitesse` : nombre, vitesse de départ (m/s, de 0 à 30 nœuds), le navire étant établi en route droite au lancement ; (0.16.0) `instruments` ; (0.31.0, `salle.preparation` seulement) `motif` : chaîne, `""` : navire valide ; sinon navire gardé dans la préparation mais jamais construit (modèle inconnu, hors de l'emprise, à terre, contact au départ…), le reste de la préparation est accepté ; (0.18.0) `livree` : chaîne, facultatif (`""` : celle de `[apparence]` ; le nom d'une livrée du modèle ; `LIVREE_HASARD` : tirée par le serveur, déterministe, deux navires du même modèle n'ayant pas la même tant qu'il en reste) ; `route` : route ou null, facultatif (`null`), **seulement pour un navire sans cabine** (sinon la trame est refusée) ; (0.26.0) `statut` : chaîne, facultatif (`""` : par défaut, en pêche pour un navire de pêche, en route sinon), l'une de `STATUTS_TRAFIC`, **seulement pour un navire sans cabine** (sinon la trame est refusée) ; `peche` pour un navire sans feux de pêche : navire gardé avec son motif |

### exercice

```json
{"type": "exercice", "id": 22, "action": "lancer"}
```

(J6a, instructeur) `action` (chaîne, obligatoire) : `lancer` (préparation → en cours ; préparation sans navire :
`erreur`) ou `arreter` (en cours → préparation) ; autre valeur : `erreur`. 0.16.0 (déroulé en quatre temps, ETDEL) :
`lancer` ouvre l'exercice **en pause, temps figé et pas encore déclenché** (`salle.declenche` faux) : les cabines
règlent instruments et commandes (ordres, pilote, feux, afficheurs, AIS), qui prennent effet au premier pas, et les
voient aussitôt ; `declencher` déclenche le temps (une fois ; `erreur` hors d'un exercice lancé ou déjà déclenché) ;
une reprise de la simulation (`simulation` `pause` faux) avant le déclenchement le déclenche aussi. Ensuite, pause et
reprise pour débriefer par `simulation`. Un réglage d'environnement accepté au pas 0 (avant le déclenchement) est une
condition initiale, appliquée sans rampe. Accusé, puis zone, navires et salle à toutes
les sessions. Le lancement établit les navires à leur vitesse (quelques secondes pour l'E-Flexer, pendant lesquelles
le serveur continue de servir).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| action | chaîne | obligatoire | l'une de `ACTIONS_EXERCICE` |

### liberer

```json
{"type": "liberer", "id": 23, "navire": "ferry_100m"}
```

(J6a, instructeur) Libère un navire figé par un contact (`etat.navires[].fige`) : la libération s'applique au début du
pas suivant et est journalisée avec son numéro (rejeu au bit près) ; le navire repart de sa position, vitesses
nulles ; 0.13.2 (décision d'ETDEL) : au même pas, **ses ordres sont remis à zéro** (barre et safrans à 0, régime au
Stop, levier ou pas à 0, propulseurs à 0 ; nombre de propulseurs en service, mode et drapeaux inchangés), ordres
journalisés comme les autres (ordres suffixés de ces familles, à 0) et rendus par l'état ; un poste remet ses valeurs
voulues à zéro quand `fige` disparaît. Un contact déjà présent ne le refige pas tant qu'il dure (dégagement, docs/10
§ 5.10). Navire inconnu, non figé, ou exercice en préparation : `erreur`.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire à libérer |

### deplacer

```json
{"type": "deplacer", "id": 31, "navire": "ferry_215_1", "n": -300.0, "e": 8300.0, "cap": 1.5708, "vitesse": 0.0}
```

(instructeur ; demande d'ETDEL : déséchouer un élève échoué, par exemple) Déplace un navire, n'importe lequel (navire
d'une cabine, navire non joué, navire figé), **exercice en cours, en pause ou non**, ou **en préparation**. Le poste
instructeur l'envoie au clic sur la carte, avec le cap et la vitesse réglés à son panneau.

- **En cours** : le navire est placé, au début du pas suivant (en pause : celui de la reprise), le milieu en (`n`, `e`), au cap
  vrai `cap`, à plat (gîte, assiette et pilonnement nuls), à la vitesse fond `vitesse` en avant (vitesse
  transversale et giration nulles) ; ses actionneurs (barre, machines, pas, propulseurs), **ses ordres** (ceux de la
  cabine), ses feux, ses marques et son pilote ne changent pas ; les contacts suivis à l'ancienne position sont
  oubliés. Un **navire figé est libéré** au même pas, selon les règles de `liberer` (0.13.2 : ses ordres sont remis à
  zéro, journalisés comme ordres ; le poste remet ses valeurs voulues à zéro quand `fige` disparaît). Le déplacement
  est journalisé avec le numéro de ce pas (`journal_ordres.jsonl` : `{"pas", "genre": "deplacement", "navire", "n",
  "e", "cap_grille", "vitesse"}`) et redéposé par le rejeu, au bit près. En pause, en attendant la reprise, l'état publié
  montre déjà le navire déplacé (et libéré), au même pas : un état est envoyé aussitôt à tous les abonnés.
- **En préparation** : la préparation change (position, cap vrai et vitesse de départ de ce navire), comme par un
  message `preparation` : accusé, puis zone, navires et salle à toutes les sessions.

Contrôles (`erreur`) : navire inconnu ; position hors de l'emprise de la zone, à terre ou échouée (milieu, étrave,
arrière et flancs ; hauteur d'eau sous le tirant d'eau, à la marée du moment) ; vitesse hors de [0, `VITESSE_DEPLACEMENT_MAX`] ; message
d'une cabine (« réservé au poste instructeur »). Accusé : `{"type": "accuse", "id": 31}`.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire à déplacer |
| n, e | nombre | obligatoires | m, position du milieu du navire dans le plan de calcul (le poste la tire du clic sur sa carte) |
| cap | nombre | obligatoire | rad, cap vrai (le serveur en tire le cap grille par la convergence au point, § 4.7 du cahier) |
| vitesse | nombre ≥ 0 | facultatif (`0.0`) | m/s, vitesse fond en avant après le déplacement (le poste instructeur propose 0 : navire stoppé) |

### pnj

```json
{"type": "pnj", "id": 7, "action": "ajouter", "navire": {"nom": "kvlcc2_1", "modele": "kvlcc2", "n": -500.0, "e": -6200.0, "cap": 3.1416, "vitesse": 5.14, "livree": "hasard", "route": {...}}}
{"type": "pnj", "id": 8, "action": "retirer", "nom": "kvlcc2_1"}
{"type": "pnj", "id": 11, "action": "livree", "nom": "kvlcc2_1", "livree": "hasard"}
```

(0.18.0, instructeur : PNJ ajoutés ou retirés en direct) Un **PNJ** est un navire sans cabine.
- **En préparation** : la préparation change (navire ajouté sans cabine, ou retiré), comme par un message
  `preparation` (mêmes contrôles) : accusé, puis zone, navires et salle à toutes les sessions.
- **Exercice en cours** (en pause ou non) : `ajouter` pose le PNJ, cinématique (décision d'ETDEL du 02/11/2026 :
  ni barre, ni hélice, ni modèle de manœuvre ; quelques millisecondes), à son cap et à sa vitesse fond, puis le dépose ; il entre au monde **au début du pas suivant** (en pause : au pas de la
  reprise ; l'état publié le montre aussitôt), avec sa route s'il en a une. `retirer` ôte un navire sans cabine au
  début du pas suivant. Ajout et retrait sont journalisés avec le numéro de ce pas (`journal_ordres.jsonl` :
  `{"pas", "genre": "pnj", "action", "description"}`, l'état de départ complet pour un ajout) et rejoués au bit près.
  Accusé, puis zone, navires et salle à toutes les sessions.
- Livrée : `""` (celle de `[apparence]`), le nom d'une livrée du modèle (`salle.bibliotheque.navires[].livrees`), ou
  `LIVREE_HASARD` : tirage déterministe (graine de l'exercice, nom du navire) parmi les livrées que n'ont pas les autres
  navires du même modèle ; la livrée appliquée est publiée dans `navires[].livree`.
- (0.26.0) **Livrée changée en place** (`livree`) : le navire `nom` garde sa place, son état et sa route ; en
  préparation, la livrée de la préparation change ; en cours, la livrée appliquée change aussitôt (`hasard` : tirée
  parmi celles que n'ont ni lui ni les autres navires du même modèle), notée aux événements du journal
  (`anomalies.jsonl` : `{"genre": "route", "quoi": "livree", "livree"}`), sans effet sur le monde. Accusé, puis
  zone, navires (livrée nouvelle) et salle à toutes les sessions.
- (0.26.0) **Statut** (`navire.statut`) : statut de navigation au départ (`STATUTS_TRAFIC` ; `""` : par défaut), gardé
  dans l'état du navire (rejoué au bit près) ; il change au passage d'un point de route qui en porte un.

Contrôles (`erreur`) : action inconnue ; nom déjà pris ou mal formé (comme la préparation) ; modèle ou livrée
inconnus ; vitesse hors de [0, 30 nœuds] ; position hors de l'emprise, à terre ou échouée ; route hors de l'emprise ;
retrait d'un navire inconnu ou attribué à une cabine ; (0.26.0) statut inconnu, `peche` pour un navire sans feux de
pêche ; livrée d'un navire inconnu ou livrée inconnue du modèle ; message d'une cabine (« réservé au poste
instructeur »).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| action | chaîne | obligatoire | l'une de `ACTIONS_PNJ` |
| navire | objet ou null | obligatoire pour `ajouter` (ignoré sinon, `null` dans la forme canonique) | `nom` (chaîne non vide), `modele` (chaîne non vide, navire de la bibliothèque), `titre` (chaîne, défaut : `modele`), `n`, `e` (nombres, m, plan de calcul : le poste les tire du clic sur sa carte), `cap` (nombre, rad, cap vrai), `vitesse` (nombre ≥ 0, m/s : vitesse fond dans l'axe), `livree` (chaîne, défaut `""`), `route` (route ou null, défaut null), (0.26.0) `statut` (chaîne, défaut `""` : par défaut ; sinon l'une de `STATUTS_TRAFIC`) |
| nom | chaîne ou null | obligatoire (non vide) pour `retirer` et `livree` (`null` dans la forme canonique d'un ajout) | navire à retirer, ou dont la livrée change |
| livree | chaîne ou null | obligatoire pour `livree` (`null` dans la forme canonique d'un ajout ou d'un retrait) | (0.26.0) `""` (celle de `[apparence]`), le nom d'une livrée du modèle, ou `LIVREE_HASARD` |

### route

```json
{"type": "route", "id": 9, "navire": "kvlcc2_1", "route": {"points": [{"n": -5500.0, "e": -3200.0}, {"n": -3500.0, "e": -2500.0, "vitesse": 4.63, "attente": 120.0}], "vitesse": 6.17, "depart": 60.0, "fin": "boucler"}}
{"type": "route", "id": 10, "navire": "kvlcc2_1", "route": null}
```

(0.18.0, instructeur) Route d'un PNJ (objet route, § 4.1), ou `null` : **sans route** (il garde cap et vitesse). En préparation : la route de la préparation
(`preparation.navires[].route`) ; exercice en cours : en direct, appliquée au début du pas suivant (le suivi repart
du point 0), journalisée (`{"pas", "genre": "route", "navire", "route"}`) et rejouée. Le serveur déplace le PNJ **cinématiquement**
(segments et arcs de cercle tangents aux deux segments, rayon fonction de la vitesse et de la taille ; accélération et
décélération douces ; ni vent ni courant sur la trajectoire, qui reste un objet du monde : contacts, petits fonds,
AIS ; navire figé : route suspendue ; roulis, tangage et pilonnement illustratifs selon le vent) ; il publie le point
visé et la phase dans `etat.navires[].route`. Contrôles (`erreur`) : navire inconnu ou attribué à une cabine ; point
hors de l'emprise ; vitesses hors de [0, 30 nœuds] ; (0.26.0) statut `peche` à un point pour un navire sans feux de pêche ;
message d'une cabine. Accusé `{"type": "accuse", "id": 9}`, puis
salle (et, en préparation, zone et navires).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | PNJ |
| route | route ou null | obligatoire (`null` admis) | nouvelle route ; `null` : sans route |

### scenario

```json
{"type": "scenario", "id": 25, "action": "enregistrer", "nom": "mon_accostage", "titre": "Mon accostage", "remplacer": true}
```

(J6a, instructeur) `charger` : le scénario `nom` de la bibliothèque ou des scénarios enregistrés devient la
préparation (en préparation seulement) ; `enregistrer` : la préparation est écrite (format des scénarios ; un
scénario enregistré existant n'est remplacé qu'avec `remplacer`), relue avant d'être enregistrée. 0.13.2 : les
scénarios de l'instructeur sont écrits dans `<enregistrements>/scenarios/<nom>.toml` (à côté de `sessions/` ;
`[chemins] enregistrements` de `config_locale.toml`), **jamais dans `bibliotheque/scenarios`**, que remplace une mise à
jour du dossier de Pytheas : un nom de la bibliothèque est refusé (`erreur`), un scénario de la bibliothèque n'est
jamais écrasé. 0.31.0 : `supprimer` : le scénario `nom` est effacé, livré ou enregistré (ETDEL, 17/12/2026 : aucun
n'est imposé ; un nom inconnu ou un fichier qui ne s'efface pas : `erreur`) ; c'est le fichier servi sous ce nom qui part,
un scénario enregistré qu'il masquait revient ; la liste `salle.bibliotheque.scenarios` suit. `salle.bibliotheque.scenarios` réunit les deux dossiers ; un nom présent dans les deux désigne le
scénario de la bibliothèque.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| action | chaîne | obligatoire | l'une de `ACTIONS_SCENARIO` |
| nom | chaîne non vide | obligatoire | nom du scénario (lettres minuscules sans accent, chiffres, `_`) |
| titre | chaîne | facultatif (`""`) | titre du scénario enregistré (`""` : celui de la préparation) |
| remplacer | booléen | facultatif (`false`) | remplacer un scénario existant |

### arret_serveur

```json
{"type": "arret_serveur", "id": 30}
```

(0.13.2, instructeur) Le poste instructeur demande l'arrêt du serveur (bouton « Arrêter le serveur », après
confirmation) : accusé `{"type": "accuse", "id": 30}`, puis arrêt normal du serveur (exercice en cours arrêté et
journaux fermés, `fin` à chaque client). Refusé à une cabine (« réservé au poste instructeur »).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |

### feux

```json
{"type": "feux", "id": 40, "navire": "eflexer", "feux": {"mat_avant": 1, "mat_arriere": 1, "cote_babord": 1, "cote_tribord": 1, "poupe": 1}}
```

(J7, cabine) Feux de navigation du navire de la cabine : seuls les feux nommés changent (0 : éteint, 1 : allumé ; une
valeur est ramenée à 0 ou 1, allumé dès 0,5). Noms : ceux de `navires[].feux` (§ 6). Le serveur dépose l'ordre dans le
monde : il s'applique au début du pas suivant, entre dans l'état discret du navire, est journalisé avec le numéro de
ce pas et rejoué au bit près ; aucun effet physique. Accusé `{"type": "accuse", "id": 40, "feux": {nom: 0.0 ou 1.0}}`
(valeurs retenues) ; l'état publie ensuite les feux allumés (`etat.navires[].feux`). Refus (`erreur`) : fenêtre hors
de `FENETRES_FEUX`, autre navire que le sien, exercice en préparation, feu inconnu (navire sans feux décrits : tous) ;
un navire figé garde ses feux et en reçoit les ordres (feux d'un navire échoué).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| feux | objet non vide : nom du feu → nombre | obligatoire | 0 : éteint, 1 : allumé |

### signal

```json
{"type": "signal", "id": 41, "navire": "eflexer", "action": "motif", "motif": [1, 1, 1]}
{"type": "signal", "id": 42, "navire": "eflexer", "action": "debut"}
```

(J7, cabine) Signal sonore du sifflet du navire de la cabine : `motif` (durées alternées son, silence, son… en s :
un son bref, `[1]` ; trois sons brefs, `[1, 1, 1, 1, 1]`), ou sifflet tenu : `debut` à l'appui, `fin` au relâchement.
Le serveur relaie aussitôt le son à **toutes** les fenêtres de cabine (message `son`, § 6, avec la position du navire
au dernier état), le journalise (événement des cabines, au début du pas suivant ; sans effet sur le monde, le rejeu
le lit sans le redéposer) et accuse (`{"type": "accuse", "id": 41}`). Un sifflet tenu dont la fenêtre se ferme est
coupé par le serveur (son `fin`) ; chaque fenêtre coupe aussi d'elle-même un sifflet tenu au bout de
`SIFFLET_TENU_MAX` s sans `fin`. Refus (`erreur`) : fenêtre hors de `FENETRES_SIGNAUX`, autre navire, exercice en
préparation, action hors de `ACTIONS_SIGNAL`, motif vide ou de plus de `MOTIF_SIGNAL_MAX` durées, durée au-delà de
`DUREE_SIGNAL_MAX` s. Un motif donné avec `debut` ou `fin` est ignoré.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| action | chaîne | obligatoire | l'une de `ACTIONS_SIGNAL` : `motif`, `debut`, `fin` |
| motif | tableau de nombres > 0 | facultatif (`[]`) | s, durées alternées son, silence, son… (`motif` seulement) |

### vue

```json
{"type": "vue", "id": 43, "navire": "eflexer", "poste": "plage_avant", "azimut": 0.0, "site": 0.0}
```

(J7, cabine) Point de vue de la vue extérieure du navire (onglet Vue du conning) : poste parmi `POSTES_VUE`
(timonerie, ailerons, arrière de la passerelle ; 0.15.1 : plages de manœuvre avant et arrière au bordé, bâbord et
tribord, à la place des points dans l'axe des plages ; les anciens noms `plage_avant` et `plage_arriere` restent
acceptés et relayés tels quels, et le poste les place au bordé tribord, `POSTES_VUE_ANCIENS`), azimut du regard relatif à
l'avant (rad, > 0 vers tribord), site (rad, > 0 vers le haut), champ de vision horizontal (rad ; jumelles : environ
7°) ; un champ `null` ne change pas. Le serveur borne (azimut ramené dans [0, 2π[, site à ±π/2, champ à [`CHAMP_MIN`,
`CHAMP_MAX`]), **relaie** aussitôt le message (même type, `id` null, valeurs bornées) aux autres fenêtres de cabine du
même navire, le journalise en cours d'exercice (événement des cabines, comme `signal`) et accuse (`{"type": "accuse",
"id": 43}`). Une fenêtre `vue3d` qui le reçoit prend ce point de vue ; son clavier et sa souris restent utilisables :
le dernier ordre de vue reçu l'emporte. 0.15.1 : une fenêtre `vue3d` publie elle-même son point de vue quand on le
change à son clavier ou à sa souris (au plus quatre fois par seconde, le dernier état à la fin du geste, rien s'il est
inchangé ; une vue reçue n'est pas renvoyée) ; le serveur le relaie aux autres fenêtres du navire **sauf aux `vue3d`**
(deux vues 3D d'un même navire ne se recopient pas) : l'onglet Vue le montre. Accepté aussi en préparation (non
journalisé). Refus (`erreur`) : fenêtre hors de `FENETRES_VUE`, autre navire, poste inconnu. 0.17.0 : le point de vue
d'une vue liée (`bonjour.vue_liee`, ou écran de vue affecté en simulation) est relayé aussi aux autres vues liées du
navire (panoramique : regards et jumelles liés) ; deux vues 3D non liées ne se recopient toujours pas. 0.31.0 (§ 10.2) :
le point de vue va aussi au poste instructeur (regard des vues sur sa carte), complet (champs `null` repris du
précédent) ; le dernier de chaque navire lui est envoyé à son arrivée, et aux fenêtres de cabine sans vue 3D à la leur. Le
serveur joint à la vue relayée les écrans de vue placés ouverts sur le navire (`panorama`), et la renvoie quand ils changent (gardés tant qu'aucune vue n'est ouverte) :
l'onglet Vue d'une fenêtre libre et la carte de l'instructeur dessinent ainsi le secteur réellement vu. La première
publication d'une vue liée, à chaque session et à chaque navire, n'est pas relayée si d'autres vues liées du navire ont déjà
publié : le serveur lui répond par leur dernier point de vue, complet, et elle le prend.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur ; `null` dans le message relayé |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| poste | chaîne ou null | facultatif (`null` : inchangé) | l'un de `POSTES_VUE` |
| azimut | nombre ou null | facultatif (`null` : inchangé) | rad, relèvement relatif du regard |
| site | nombre ou null | facultatif (`null` : inchangé) | rad, site du regard |
| champ | nombre > 0 ou null | facultatif (`null` : inchangé) | rad, champ de vision vertical de la caméra de la vue 3D (0.15.1 : texte corrigé, c'est ce que Phileas envoie et applique depuis J7 ; 7° : jumelles) ; vue libre : champ vertical en 16:9, l'ouverture horizontale qui en résulte est tenue dans toute fenêtre |
| recul | nombre ou null | facultatif (`null` : inchangé) | m, yeux de la timonerie en arrière (> 0) ou en avant de la place de l'officier, debout derrière le pupitre (0) ; relayé borné à ±`RECUL_VUE_MAX` ; chaque vue le borne à sa timonerie et republie alors la valeur tenue. Sans effet aux autres postes de vue ; non journalisé |
| panorama | tableau de vues d'écran ou null | facultatif (`null` : inchangé) | du serveur seulement (ignoré d'un client) : écrans de vue placés ouverts sur le navire, forme d'`affectation.panorama` ; `[]` : vues libres |

Au moins l'un de `poste`, `azimut`, `site`, `champ` et `recul` n'est pas `null`.

### marques

```json
{"type": "marques", "id": 41, "navire": "eflexer", "marques": "BLB"}
```

(0.15.1, cabine) Marques de jour hissées par le navire de la cabine (onglet Feux), de haut en bas, une lettre par
marque (`LETTRES_MARQUES`, RIPAM annexe I § 6) : `B` boule, `L` losange (deux cônes base contre base), `C` cylindre,
`H` cône pointe en haut, `V` cône pointe en bas ; `""` : toutes amenées. Exemples : non maître de sa manœuvre « BB »,
capacité de manœuvre restreinte « BLB », mouillage « B », échoué « BBB », handicapé par son tirant d'eau « C », pêche
« VH » (deux cônes réunis par la pointe). Le serveur dépose les marques dans le monde (`Monde.regler_marques`) :
appliquées au début du pas suivant, journalisées avec le numéro de ce pas et rejouées au bit près ; aucun effet
physique. Accusé `{"type": "accuse", "id": 41, "marques": "BLB"}` ; l'état publie ensuite `etat.navires[].marques`.
Refus (`erreur`) : fenêtre hors de `FENETRES_MARQUES`, autre navire que le sien, exercice en préparation ; une chaîne
de plus de `MARQUES_MAX` lettres ou une autre lettre est un message non conforme.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| marques | chaîne de 0 à `MARQUES_MAX` lettres parmi `LETTRES_MARQUES` | obligatoire | de haut en bas ; `""` : aucune |

### pilote

```json
{"type": "pilote", "id": 43, "navire": "eflexer", "mode": "cap", "cap": 0.5236}
{"type": "pilote", "id": 45, "navire": "eflexer", "mode": "manuel"}
```

(0.15.1, cabine) Réglages du pilote automatique du navire de la cabine (onglet Pilote auto). Le pilote est calculé
par le serveur (`pytheas/serveur/pilote.py`) : un régulateur de cap (gain, contre-barre, intégrale bornée, limite de
barre) qui suit un cap de référence produit par un générateur de consigne (changement de cap toujours au plus court
— à 180° pile, par tribord —, au taux de giration limite, avec une accélération angulaire limitée) ; pilote basique
(décision d'ETDEL du 29/10/2026) : deux modes, `manuel` et `cap`, ni barre par impulsions, ni suivi de route
(0.20.0 : en mode `cap`, virages au taux limite ou au rayon, réglage `methode`) ; sa barre devient l'ordre de barre du navire
(développé par safran nommé), non journalisée (recalculée au rejeu). Chaque champ `null` ou absent est inchangé ; au
moins un réglage. Le serveur borne (`pilote.borner_reglage`), dépose le réglage dans le monde
(`Monde.regler_pilote` : appliqué au début du pas suivant, avant les ordres du pas, journalisé, rejoué au bit près) et
accuse avec l'état prévu du pilote après ce réglage (`accuse.pilote`, forme de `etat_pilote.pilote`). **Tout ordre
de barre** (`barre`, `barre_<nom>`) appliqué au navire, d'une fenêtre de conduite ou de la remise à zéro d'une
libération, **remet le pilote en manuel**. Passage en mode `cap` depuis le manuel : cap à suivre = `cap` s'il est
donné, sinon le cap vrai mesuré ; en manuel, un `cap` donné est retenu pour l'engagement suivant. Refus (`erreur`) :
fenêtre hors de `FENETRES_PILOTE`, autre navire, exercice en préparation, navire figé, mode inconnu (`taux`,
`rayon`, `nfu`, `route` compris), réglage inconnu (un champ non documenté est ignoré par la lecture, règle 5).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| mode | chaîne ou null | facultatif (`null` : inchangé) | l'un de `MODES_PILOTE` : `manuel`, `cap` |
| cap | nombre ou null | facultatif | cap à suivre (rad, vrai), ramené dans [0, 2π[ |
| gain | nombre ou null | facultatif | barre par écart de cap (sans dimension), borné à [0,1, 10] |
| contre_barre | nombre ou null | facultatif | contre-barre (sans dimension : T_d / T, T = L/U), bornée à [0, 10] |
| limite | nombre ou null | facultatif | rad, barre maximale du pilote, bornée à [1°, barre maximale du navire] |
| taux_max | nombre ou null | facultatif | rad/s, taux de giration limite des changements de cap, borné à [1, 300] °/min |
| ecart_alarme | nombre ou null | facultatif | rad, écart de cap (au cap de référence) qui déclenche l'alarme, borné à [1°, 90°] |
| source | chaîne ou null | facultatif | (0.16.0) source du cap tenu, l'une de `SOURCES_CAP` : (0.31.0) `gyro1` ou `gyro2` (gyrocompas 1 ou 2, cap vrai) ou `magnetique` (compas magnétique : le cap à suivre est un cap compas) ; source hors service : passage refusé (`pilote:source`) ; au changement de source, le cap à suivre et la consigne repartent du cap mesuré par la nouvelle source (reprise sans à-coup) |
| methode | chaîne ou null | facultatif | (0.20.0, NAVIPILOT 4000) méthode de virage du mode cap, l'une de `METHODES_VIRAGE` : `taux` (défaut : taux de giration limite `taux_max`) ou `rayon` (taux de giration visé = vitesse longitudinale / `rayon`, borné à [1, 300] °/min) ; une autre valeur : `erreur` |
| rayon | nombre ou null | facultatif | (0.20.0) m, rayon des virages en méthode `rayon`, borné à [`RAYON_PILOTE_MIN`, `RAYON_PILOTE_MAX`] (0,05 à 10 milles ; défaut `RAYON_PILOTE_DEFAUT`, 0,5 mille) |

0.20.0 : la méthode de virage change le taux visé par le générateur de consigne dès le pas suivant (sans saut du taux
de référence) ; la limite de barre (RUD LIM), le gain (RUDDER), la contre-barre (COUNTER RUDDER) et l'écart d'alarme
(OFF HDG) existaient déjà. Un pilote jamais réglé en méthode garde un état sans champ `methode` (rejeu au bit près des
sessions antérieures) ; il est publié `taux`.

Source du cap absente (instrument de la source hors service ; un afficheur éteint ne la retire pas) : au pas où le
réglage s'applique, le passage en mode `cap` et le passage à cette source sont refusés (le reste du réglage
s'applique) ; le mode `cap` refusé lève l'alarme `pilote:source` (`etat_pilote.pilote.source_absente`) ; si la source
en vigueur disparaît en mode `cap`, le pilote repasse en manuel avec la même alarme ; elle tombe quand la source
revient ou qu'on en choisit une présente. L'accusé donne l'état prévu.

0.16.0 : le cap à suivre est transmis, retenu, publié et journalisé tel quel (radians, sans arrondi ; saisie au
dixième de degré dans l'onglet Pilote). Le pilote d'une fenêtre qui ne tient pas tous les safrans du navire (message
`commande`) est refusé (`erreur`) ; la fenêtre `navipilot` peut les prendre (bouton `safrans`).

### commande

```json
{"type": "commande", "id": 50, "navire": "eflexer", "groupe": "machines"}
```

(0.16.0, cabine ; 07/11/2026 : par groupe d'organes, décision d'ETDEL) **Prise de commande**. Le poste aux commandes est tenu
par le serveur, **par navire et par groupe d'organes** : plusieurs fenêtres peuvent se partager un navire, chacune sait par
`etat_commande` ce qu'elle tient et allume ses voyants en conséquence. Transfert direct, sans accord. Règles réunies dans
`pytheas/serveur/poste_commande.py`.

Groupes d'un navire, seulement ceux qu'il a : `machines` (leviers ou régime, pas, mode, drapeaux), un groupe par safran
commandé un à un, `safran_<nom>` (navire à au moins deux safrans), ou `barre` (barre commune), `propulseurs` (ordre
commun et choix des propulseurs en service).

| `groupe` | Effet |
|---|---|
| un groupe du navire | la fenêtre le prend |
| `safrans` | tous les safrans du navire (bouton SYNCHRO du conning, touche TAKE OVER du pilote automatique) |
| absent ou `""` | tout ce que la fenêtre peut tenir (essais) |

Prendre ce qu'on tient déjà ne change rien : la commande ne se rend pas par un bouton. Elle se perd quand un autre poste la
prend ; la fenêtre rend ses groupes (vacants, ordres en cours gardés) quand elle se ferme, part sans fermer (abonnement UDP
expiré, § 7), passe à un autre navire (message `cabine`, attribution changée) ou passe à un rôle qui ne commande pas (hors de
`FENETRES_COMMANDE`). **Au départ, tout est vacant** : aucune fenêtre ne conduit avant
d'avoir pris un groupe (`poste_commande.PREMIER_POSTE_PREND_TOUT`). La tout-en-un, exclusive, tient tout dès qu'elle est liée
au navire.

Les `ordres` d'un groupe que la fenêtre ne tient pas sont refusés en entier (`erreur` « ordres refusés : fenêtre spectatrice
pour machines (commande vacante) ; prendre la commande d'abord », ou « (tenu par un autre poste) ») ; le `pilote` demande tous
les safrans (« pilote refusés : fenêtre spectatrice pour … »). **La synchro des safrans n'est pas dans le protocole** : elle est locale à la fenêtre,
qui donne la même valeur à ses safrans ; le serveur ne voit que leurs ordres. Feux, marques, signaux, vue, acquittements,
afficheurs et AIS restent permis à toute fenêtre admise.

Journalisé (événement des cabines `commande`, sans effet sur le monde : `fenetre`, poste qui a pris, `""` s'il en part un ;
`groupes`) ; publié par `etat_commande` et dans `salle.fenetres[]`. Fenêtres admises : `FENETRES_COMMANDE` (les fenêtres
de conduite `tout_en_un`, `conning`, `vue_conning`, `conduite`, et `navipilot` ; sinon `erreur` « commande refusé :
la fenêtre « fe700 » n'a pas la prise de commande (fenêtres admises : …) ») ; celle qui ne conduit pas
(`navipilot`) ne prend que les safrans (sinon `erreur` « commande refusé : la fenêtre « navipilot » ne peut prendre que les
safrans (bouton « safrans ») »). Groupe que le navire n'a pas : `erreur` (« commande : bouton « … » inconnu sur « eflexer »
(boutons : …) »).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| groupe | chaîne | facultatif (`""`) | ce que la fenêtre prend, voir ci-dessus |

### afficheur

```json
{"type": "afficheur", "id": 51, "navire": "eflexer", "instrument": "gps", "marche": false}
```

(0.16.0, cabine) Interrupteur marche/arrêt d'un afficheur d'instrument du navire (toute fenêtre de cabine du navire).
Éteint : écran noir, pas d'alarme ; le capteur continue de mesurer (le NMEA part toujours, vers les fenêtres et
OpenCPN). Exercice lancé seulement (`erreur` en préparation) ; noté aussitôt (aussi en pause) et journalisé
(`Monde.regler_afficheur`), publié dans `instruments.navire.afficheurs_allumes`. 0.31.0 (§ 6.5) : un interrupteur par
copie (`copie` : appareil ou onglet et fenêtre, choisi par le poste), toutes éteintes au premier lancement
d'une cabine, puis laissées d'un exercice au suivant comme à l'arrêt, jusqu'à la relance du serveur (ETDEL, 16/12/2026) ;
l'information n'est perdue que si toutes les copies d'un instrument sont éteintes.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| instrument | chaîne | obligatoire | code d'afficheur, l'un de `AFFICHEURS` (sinon `erreur`) ; (0.31.0) `gps` et `gyro` sont les afficheurs du GPS et du gyro, quel que soit le capteur (1 ou 2) qu'ils montrent |
| marche | booléen | obligatoire | `true` : allumé |
| copie | chaîne | facultatif (`""`) | (0.31.0) copie de l'afficheur, au plus `LONGUEUR_COPIE` caractères imprimables ; `""` : copie commune |

### ais

```json
{"type": "ais", "id": 52, "navire": "eflexer", "en_service": true, "statut": 5}
{"type": "ais", "id": 60, "navire": "eflexer", "statut": 0, "destination": "DOVER", "tirant": 6.4, "eta": "11031530", "personnes": 412}
```

(0.16.0, cabine) Transpondeur AIS du navire : la cabine n'émet rien elle-même ; elle règle seulement le transpondeur en
service ou non, et le statut de navigation (ITU-R M.1371-5, message 1 : 0 en route au moteur… 15 non défini). En
service, le serveur diffuse les messages AIS du navire (1 : position, à la période de la classe A selon la vitesse ;
5 : données statiques, toutes les 6 min) aux autres cabines (VDM) et à la sienne (VDO), dans leur NMEA (§ 7). Au moins
l'un des deux champs ; exercice lancé seulement ; noté aussitôt et journalisé (`Monde.regler_ais`), publié dans
`instruments.navire.ais`.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| en_service | booléen ou null | facultatif (`null` : inchangé) | transpondeur en service |
| statut | entier ou null | facultatif (`null` : inchangé) | statut de navigation, de 0 à `STATUT_AIS_MAX` (sinon `erreur`) |
| destination | chaîne ou null | facultatif (`null` : inchangée) | (0.20.0) au plus `DESTINATION_AIS_MAX` caractères de `TABLE_AIS_6BITS` sans « @ » (majuscules, chiffres, ponctuation ; blancs de fin retirés ; sinon `erreur`) ; `""` : non disponible |
| tirant | nombre ou null | facultatif (`null` : inchangé) | (0.20.0) m, tirant d'eau du voyage, de 0 (non disponible) à `TIRANT_AIS_MAX`, arrondi au décimètre (sinon `erreur`) ; 0 : le message 5 porte le tirant de la fiche du navire |
| eta | chaîne ou null | facultatif (`null` : inchangée) | (0.20.0) heure d'arrivée prévue en UTC, « MMJJhhmm » (mois ≤ 12, jour ≤ 31, heure ≤ 24, minute ≤ 60 ; 0, 0, 24, 60 : non disponible) ou `""` (sinon `erreur`) |
| personnes | entier ou null | facultatif (`null` : inchangé) | (0.20.0) personnes à bord, de 0 (non disponible) à `PERSONNES_AIS_MAX` (sinon `erreur`) ; gardé par le serveur, publié, non émis (ITU-R M.1371-5 : message 8 IMO 289, non simulé) |

0.20.0 (J11b, moniteur FA-170) : au moins l'un des six champs ; destination, tirant et ETA entrent dans le message AIS 5
du navire, réémis aussitôt à leur changement (ITU-R M.1371-5 : à chaque changement et toutes les 6 min) ; les données
de voyage sont publiées dans `instruments.navire.ais` (absentes : non disponibles) et journalisées avec le réglage
« ais » de la cabine (rejeu : redéposé tel quel).

### radar

```json
{"type": "radar", "id": 70, "navire": "propre", "emission": true, "portee": 11112.0, "impulsion": 0,
 "emetteur": 1, "afc": false, "accord": 0.48, "port_video": 47303}
```

(J20, 0.39.0, cabine, fenêtre `radar` : `FENETRES_RADAR`) Réglages de l'émetteur-récepteur du radar de la fenêtre
(§ 6.3 des consignes) : appliqués par le processus radar au rayon suivant ; accusé, ou `erreur` (échelle, impulsion ou
émetteur inconnu, port vidéo hors de 1 à 65535). Au moins l'un des six réglages (`port_video` seul ne suffit pas).
**Un radar par fenêtre radar**, comme deux radars sur une passerelle : le serveur lance le processus radar de la
fenêtre au premier message avec `emission` vrai, pour le navire de la cabine, vidéo vers l'adresse de la session TCP
et `port_video` ; en veille, il ne calcule rien et garde le processus, pour un retour immédiat en émission ; il
l'arrête à la fermeture de la session et quand la cabine change de navire. Réglages reçus en veille avant le premier
démarrage : gardés et appliqués au démarrage ; oubliés au changement de navire. Non journalisés pour le rejeu (à
venir). La vidéo part en UDP (§ 7, « vidéo radar »). Deux émetteurs-récepteurs par navire (TX A, TX B :
`[[radars]]` de la fiche, sinon bande X puis bande S) : le serveur ne calcule que celui choisi (interswitch) ; à la
bascule, l'autre s'arrête et le nouveau part au lot suivant (0,1 s simulée au plus) avec l'échelle et l'impulsion en
cours. Accord (TUNE, AFC/MAN) : en AFC, désaccord ramené à zéro en 2,5 s ; en MAN, désaccord de
(`accord` − 0,5) × 60 MHz ; perte appliquée aux échos (indicateur dans l'octet 7 de la vidéo).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| emission | booléen ou null | facultatif (`null` : inchangée) | vrai : émission ; faux : veille, plus aucun rayon |
| portee | nombre ou null | facultatif (`null` : inchangée) | m, une des échelles du radar (0,25 à 24 NM ; ramenée en milles au millième) |
| impulsion | nombre ou null | facultatif (`null` : inchangée) | s, une des impulsions de l'antenne ; 0 : choisie selon l'échelle |
| emetteur | entier ou null | facultatif (`null` : inchangé) | émetteur-récepteur calculé : 0 TX A, 1 TX B (au-delà des émetteurs du navire : `erreur`) |
| afc | booléen ou null | facultatif (`null` : inchangé) | vrai : accord automatique (AFC) ; faux : manuel (MAN) ; vrai au départ |
| accord | nombre ou null | facultatif (`null` : inchangé) | position de la commande manuelle TUNE, de 0 à 1 (0,5 : accordé) ; sans effet en AFC, sauf comme point de départ de l'AFC |
| port_video | entier ou null | facultatif (`null` : 47302, `PORT_VIDEO_DEFAUT`) | port UDP où la fenêtre attend la vidéo (`--port-radar` de Phileas), de 1 à 65535 ; lu au démarrage du radar de la fenêtre |

### eclairage

```json
{"type": "eclairage", "id": 53, "heure": "2026-06-21T12:00:00Z", "transition": 5.0}
{"type": "eclairage", "id": 54, "heure": null}
```

(0.16.0, instructeur) **Heure de l'exercice** (depuis le 16/12/2026 ; jusque-là, de l'éclairage seul) : date et heure (ISO
8601 avec fuseau) ; jour et nuit, lune, marée, courants de marée et heure UTC du GPS la suivent ; `null` : retour à début +
temps écoulé. À tout moment. Le serveur en tient le décalage sur début + temps écoulé ; il le publie aussitôt (flux et
`salle.eclairage`, en pause aussi ; la marée publiée aussi) et le journalise au début du pas suivant, avec son numéro
(`Monde.regler_eclairage`, entrée marquée `horloge` : une session antérieure se rejoue sans effet sur la marée), où la
physique le prend. Le poste instructeur l'envoie exercice lancé ; en préparation, il change `preparation.debut`. Les vues
passent à la nouvelle heure en `transition` s. Accusé, puis salle à toutes les sessions.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| heure | chaîne ou null | facultatif (`null`) | heure de l'exercice, ISO 8601 avec fuseau ; `null` : début + temps écoulé |
| transition | nombre ≥ 0 | facultatif (`TRANSITION_ECLAIRAGE_DEFAUT`) | s, durée du passage à la nouvelle heure dans les vues, bornée à `TRANSITION_ECLAIRAGE_MAX` |

### acquitter

```json
{"type": "acquitter", "id": 47, "navire": "eflexer", "alarme": "alerte:echouage"}
```

(0.15.2, cabine ; ETDEL : « l'alarme acquittée sur une fenêtre devrait l'être sur toutes les fenêtres et stopper le
buzzer ») Acquittement d'une alarme du navire de la cabine (bouton ACQUITTER d'un onglet). Code d'alarme
« genre:nom » : `alerte:<alerte>` (`ALERTES`), `machine:<alarme>` (`ALARMES_MACHINE`), `fige:<cause>`
(`CAUSES_FIGEAGE`) de l'onglet Conduite ; `sondeur:seuil` (`ALARME_SONDEUR` : valeur affichée sous le seuil réglé
dans la fenêtre) ; `pilote:ecart_cap` (`ALARME_PILOTE` : `etat_pilote.pilote.alarme`) ; `pilote:source` (`ALARME_PILOTE_SOURCE` : `etat_pilote.pilote.source_absente`) ; (0.20.0) `sondeur:fond_perdu` (`ALARME_FOND_PERDU`, sondeur FE-700 : fond perdu), `ais:statut` (`ALARME_AIS_STATUT` : alerte calculée par le moniteur FA-170 sur les messages AIS reçus : état de navigation incohérent avec la vitesse ; ni CPA ni TCPA, ni cible perdue) ; nom de 1 à `ALARME_NOM_MAX`
caractères parmi `a`–`z`, `0`–`9`, `_`. Le serveur ne juge pas de la présence de l'alarme ; il note aussitôt (même en
pause, sans attendre le pas suivant) le numéro du pas en cours pour ce navire et cette alarme
(`Monde.acquitter`), journalisé et rejoué (sans effet physique), accuse (`{"type": "accuse", "id": 47}`), puis envoie
`etat_acquittements` à toutes les fenêtres du navire, celle-ci comprise. Refus (`erreur`) : fenêtre qui n'affiche
pas l'alarme (hors de `FENETRES_ALARMES` de son genre), autre navire que le sien, exercice en préparation, plus de
`ACQUITTEMENTS_MAX` alarmes acquittées pour le navire ; un code mal formé ou d'un genre inconnu est un message non
conforme.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| navire | chaîne non vide | obligatoire | navire de la cabine |
| alarme | chaîne « genre:nom » | obligatoire | genre parmi les clés de `FENETRES_ALARMES` |

### ecran

```json
{"type": "ecran", "id": 70, "appareil": "3f2a1c9e5b7d40a1", "poste": "GROS-PC", "ecran": 1, "largeur": 1920, "hauteur": 1080, "largeur_mm": 597.0, "hauteur_mm": 336.0, "application": "vue", "plateforme": "windows", "libre": false}
```

(0.17.0, cabine) **Annonce de l'écran** d'une fenêtre de Phileas, à chaque session établie et quand la fenêtre change
d'écran ou de résolution. Le serveur en tire l'identifiant stable de l'écran et son grand numéro (§ 3.1), accuse
(`{"type": "accuse", "id": 70}`), puis envoie l'affectation de l'écran (sauf à une fenêtre `libre`), le message salle,
et l'état des cabines au poste instructeur. Refus (`erreur`) : poste instructeur.

(16/12/2026) **Contrôle de vie.** Un poste qui n'a rien reçu depuis 5 s (TCP ou UDP) renvoie la même annonce : le serveur
l'accuse, sans journal ni diffusion ; sans réponse en 20 s, ou si la connexion se révèle fermée, le poste ouvre une nouvelle
session. Ni message ni champ nouveau.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| appareil | chaîne | facultatif (`""`) | identifiant d'appareil tiré par Phileas à son premier lancement et gardé dans ses réglages locaux (distingue deux PC du même nom) |
| poste | chaîne non vide | obligatoire | nom du PC (ou de l'appareil Android) |
| ecran | entier | facultatif (`0`) | numéro de l'écran de Windows où est la fenêtre (0 : le premier) |
| largeur, hauteur | entiers | obligatoires | px, résolution de l'écran |
| largeur_mm, hauteur_mm | nombres ≥ 0 | facultatifs (`0`) | mm, taille de l'image si le système la donne (0 : inconnue) |
| application | chaîne | facultatif (`""`) | `vue` (Phileas Vue), `instruments` (Phileas Instruments), `""` (projet complet) |
| plateforme | chaîne | facultatif (`""`) | `windows`, `android`… |
| libre | booléen | facultatif (`false`) | fenêtre à rôle propre (ligne de commande, écran d'accueil) : listée, affectée seulement à la demande de l'instructeur |
| fenetre_largeur, fenetre_hauteur | entiers | facultatifs (`0`) | (0.31.0) px, taille de la fenêtre (0 : inconnue) |
| reprise | chaîne | facultatif (`""`) | (27/11/2026) identifiant (`affectation.ident`) de la dernière affectation reçue par la fenêtre, gardé d'une connexion à l'autre du même processus (`""` : aucune, premier lancement). Si une autre session tient cet écran, elle n'est coupée que si elle est du même poste et du même `appareil` (non vide) et n'a rien envoyé (ligne TCP ou abonnement UDP) depuis `DELAI_REPRISE` (1,5 × `PERIODE_ABONNEMENT`, soit 1,5 s, `reseau.py`) ; l'écran libre, la fenêtre le reprend (identifiant, grand numéro, place). Sinon, ou sans le champ, rien ne change (deux fenêtres vivantes : la seconde reste « /2 ») |

### configurateur

```json
{"type": "configurateur", "id": 80, "action": "disposer", "cabine": "Cabine 1", "disposition": {"oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": [{"nom": "vue centre", "ident": "GROS-PC#1@1920x1080", "roles": "vue3d", "x": 0.0, "y": 0.7, "largeur": 0.598, "hauteur": 0.336, "bas": 1.03}]}}
{"type": "configurateur", "id": 81, "action": "basculer", "mode": "simulation", "cabine": "Cabine 1"}
```

(0.17.0, instructeur, `TYPES_INSTRUCTEUR`) Configurateur des cabines. Accusé simple, puis affectations aux écrans
touchés, salle, et état des cabines (message `cabines`) au poste instructeur. La disposition des cabines est figée
pendant que le monde est chargé : `disposer`, `charger` et `basculer` rendent `erreur` tant que la salle est
`en_cours` (« configurateur : « disposer » refusé : la disposition des cabines est figée pendant que le monde est
chargé (la changer après Décharger) ») ; les autres actions restent admises. Actions (`ACTIONS_CONFIGURATEUR`) :

| Action | Champs | Effet |
|---|---|---|
| `disposer` | `cabine`, `disposition` | disposition de la cabine (places, œil, instruments, type de navire) ; un écran placé ici quitte sa place d'une autre cabine ; un écran retiré redevient non attribué (en configuration) ; un écran posé sur la place d'un autre en prend les réglages (remplacement). Vues des écrans calculées par le serveur (`vue` reçue ignorée). Refus : plus de `PLACES_MAX` places, rôles refusés (inconnus, `tout_en_un`, `ecran`, regroupement non admis), même écran deux fois (deux fenêtres du même écran de Windows, « /2 », sont admises), écran déjà couvert par une fenêtre à écrans joints, œil derrière un écran de vue, (0.18.0) écran de vue à plat (« un écran de vue ne se pose pas à plat ») |
| `basculer` | `mode`, `ident` ou `cabine` (les deux `""` : tous les écrans attribués) | écrans en `simulation` ou en `configuration` (`MODES_ECRAN`) ; un écran non attribué reste en configuration |
| `identifier` | `ident` | l'écran fait clignoter son grand numéro (affectation avec `clignoter` vrai), même une fenêtre libre |
| `enregistrer` | `cabine`, `nom`, `remplacer` | disposition de la cabine enregistrée sous `nom` (`[a-z0-9_]`, 40 au plus), avec le type du navire attribué à la cabine |
| `charger` | `cabine`, `nom` | configuration enregistrée appliquée à la cabine (comme `disposer`) |
| `supprimer`, `renommer` | `nom` ; `nouveau_nom` | configuration enregistrée supprimée, renommée |
| `renommer_cabine` | `cabine`, `nouveau_nom` | (0.31.0) cabine renommée (disposition gardée) ; les navires de la préparation attribués à cette cabine la suivent ; refusé si le nom est déjà pris |
| `supprimer_cabine` | `cabine` | (0.31.0) cabine supprimée : ses écrans redeviennent non attribués (en configuration), ses navires n'ont plus de cabine |
| `supprimer_ecran` | `ident` | (0.31.0) écran oublié (grand numéro libéré) ; refusé s'il est présent ou placé ; une fenêtre qui revient sur lui est un écran jamais vu |
| `exporter` | `nom` (`""` : toutes) | archive zip dans `<enregistrements>/cabines/archives` (son nom : `cabines.archive`) |
| `importer` | `archive`, `remplacer` | configurations d'une archive de ce dossier ajoutées aux enregistrées (refusée en entier si l'une est illisible, ou déjà enregistrée sans `remplacer`) |

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans l'accusé ou l'erreur |
| action | chaîne | obligatoire | l'une de `ACTIONS_CONFIGURATEUR` |
| cabine, ident, mode, nom, nouveau_nom, archive | chaînes | facultatifs (`""`) | selon l'action |
| remplacer | booléen | facultatif (`false`) | écraser une configuration enregistrée du même nom |
| disposition | objet ou null | facultatif (`null`) | `{oeil, places, instruments, type_navire, nom}` : `oeil` (objet `{x, y, hauteur}`, obligatoire : m dans le repère de la cabine vue de dessus, x vers tribord, y vers l'avant ; `hauteur` > 0 au-dessus du plancher, obligatoire ; `x`, `y` défaut 0) ; `places` (tableau, défaut `[]`) d'objets `{nom, ident, roles, x, y, orientation, largeur, hauteur, bas, pose, vue}` : nom lisible (chaîne, `""`), écran qui l'occupe (chaîne, `""` : place libre), rôles de la fenêtre (chaîne, `""`), centre de l'écran (nombres, obligatoires, m), orientation (nombre, défaut 0 : direction du regard de l'officier qui fait face à l'écran, rad, > 0 vers tribord), taille de l'image (nombres > 0, obligatoires, m), bord bas au-dessus du plancher (nombre, défaut `BAS_ECRAN_DEFAUT`), (0.18.0) `pose` (chaîne parmi `POSES_ECRAN`, défaut `debout` : écran debout, image verticale ; `plat` : écran posé à plat sur le pupitre, image horizontale à la hauteur `bas`, `hauteur` étant sa profondeur le long de la normale, haut de l'image du côté opposé à l'officier ; jamais pour un écran de vue, refusé par le serveur), `vue` (vue d'écran ou null, défaut null, calculée par le serveur pour un écran de vue), (0.31.0) `ecrans` (tableau d'entiers, défaut `[]` : écrans de Windows du même PC couverts en plus par la fenêtre de la place, au plus `ECRANS_JOINTS_MAX`, seulement pour une place qui a son écran ; un même écran couvert par deux places est refusé), `son` (booléen, défaut faux : sortie son de la cabine, une seule place par cabine), (0.31.0) `portrait` (booléen, défaut faux : écran d'un PC tourné en portrait, Windows réglé de même ; un appareil Android s'oriente seul), (0.31.0) `gps` et `gyro` (entiers, l'un de `NUMEROS_CAPTEUR`, défaut 1 : GPS et gyro dont la fenêtre de la place montre les mesures ; le configurateur les propose aux places qui montrent un GPS ou un cap), (0.31.0) `plein_ecran` (booléen, défaut faux : fenêtre de la place en plein écran ; sans effet sur Android et pour une place à écrans joints) ; `instruments` (tableau de chaînes, défaut `INSTRUMENTS` ; nom inconnu écarté par le serveur ; une configuration enregistrée aux anciens noms `gps`, `gyro` se lit avec leurs deux capteurs) ; `type_navire`, `nom` (chaînes, défaut `""`) ; places d'un écran de vue : `image_hauteur` (nombre, défaut 1 : part de la hauteur de l'écran où la vue est montrée, de `IMAGE_HAUTEUR_MIN` = 0,3 à 1) et `image_position` (`IMAGE_POSITIONS` : `centre` par défaut, `haut`, `bas`) |

Vue d'un écran (objet `{azimut, gauche, droite, bas, haut}`, nombres obligatoires) : azimut de la normale de l'écran
vu de l'œil (rad, > 0 vers tribord) ; bords gauche, droit, bas, haut de l'image en projection décentrée sur le plan de
l'écran, à distance unité de l'œil le long de la normale (tangentes ; `gauche` < `droite`, `bas` < `haut` ; 0 : la
normale, à hauteur de l'œil). Avec d = (C − E)·n, s = (C − E)·r (n = (sin θ, cos θ), r = (cos θ, −sin θ), θ
l'orientation) : `gauche` = (s − L/2)/d, `droite` = (s + L/2)/d, `bas` = (bas − h_œil)/d, `haut` = (bas + H − h_œil)/d.

### fichier

```json
{"type": "fichier", "id": 31, "chemin": "carte/rendu_s57/XX5CALAI.json"}
```

(0.19.0, J11) Demande d'un fichier publié du paquet de la zone servie (`zone.paquet.fichiers`), par un poste qui ne
l'a pas intact sur son PC (dossier `zone.paquet.chemin`, puis son cache). Le serveur envoie le fichier en messages
`fichier_morceau` (même `id`), puis un `accuse` (même `id`) ; un chemin qui n'est pas publié, ou un fichier illisible
sur le serveur, donne une `erreur`. Admis de toute session (cabine ou instructeur). (0.21.0, J11c) Aussi un **fichier
secondaire** du paquet : chemin sous `decor3d/`, `carte/tuiles/`, `objets3d/` (0.28.0, zone du monde : `<dossier>/<fichier>` de chaque tuile de l'index) `tuiles/` ou (0.29.0, zone du monde : `banque/<chemin>` de chaque modèle du catalogue) `banque/` (`PREFIXES_SECONDAIRES`) listé dans l'empreinte du
paquet ; le poste le connaît par l'index publié (rôle `decor3d`, `carte_tuiles` ou `objets3d`), qui en donne la taille et le
SHA-256, et le vérifie comme un fichier publié. Un poste ne demande que les tuiles dont il a besoin (autour du navire,
dans la vue) : le transfert d'une grande zone se fait en morceaux, à la demande.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | rendu dans les morceaux, l'accusé ou l'erreur |
| chemin | chaîne non vide | obligatoire | chemin publié (`zone.paquet.fichiers[].chemin`) ou (0.21.0) chemin secondaire listé par un index |

### au_revoir

```json
{"type": "au_revoir"}
```

Aucun champ (un champ présent, `id` compris, même mal formé, est un champ inconnu, ignoré : règle 5). Le serveur
ferme la session, sans réponse.

## 6. Messages TCP du serveur

### bienvenue

```json
{"type": "bienvenue", "protocole": 1, "serveur": "pytheas", "version": "0.13.0", "session": "<32 chiffres hexadécimaux>", "port_udp": 47301, "dt": 0.02, "periode_etats": 0.1, "scenario": {"nom": "essai_libre", "titre": "..."}, "navire_joue": "propre", "role": "cabine"}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| protocole | entier, égal à `PROTOCOLE` | obligatoire | |
| serveur | chaîne | facultatif (`""`) | nom du serveur |
| version | chaîne | facultatif (`""`) | version du serveur |
| session | chaîne de 32 chiffres hexadécimaux (`0`–`9`, `a`–`f`, `A`–`F`, sans signe ni préfixe) | obligatoire | jeton de session, secret partagé, porté par l'abonnement UDP |
| port_udp | entier dans [1, 65535] | obligatoire | port UDP du serveur, qui fait foi pour l'abonnement |
| dt | nombre > 0 | obligatoire | s, pas de la simulation |
| periode_etats | nombre > 0 | obligatoire | s d'horloge entre deux états publiés |
| scenario | objet `{nom, titre}` | obligatoire | `nom` : chaîne, obligatoire ; `titre` : chaîne, facultatif (défaut : la valeur de `nom`) |
| navire_joue | chaîne | obligatoire | navire commandé par la session ; (J6a) `""` : aucun (poste instructeur, ou cabine sans navire attribué) |
| role | chaîne | obligatoire | (J6a) rôle accordé (`cabine` ou `instructeur`) |
| fenetre_id | chaîne | facultatif (`""`) | (0.16.0) identifiant de la fenêtre (cabine : rappelé dans `etat_commande.groupes` pour les groupes qu'elle tient, et dans `salle.fenetres`) |
| reseau | objet `{adresses, port_tcp, local}` ou null | facultatif (`null`) | (0.15.1) accès des cabines au serveur, au poste instructeur seulement : `adresses` (tableau de chaînes non vides, facultatif, `[]`) : adresses IPv4 du serveur sur le réseau local (hors boucle locale 127.0.0.0/8 et liaison locale 169.254.0.0/16), la principale d'abord ; `[]` : aucune (écoute locale, ou PC sans réseau) ; `port_tcp` (entier dans [1, 65535], obligatoire) : port TCP ouvert ; `local` (booléen, facultatif, `false`) : le serveur n'écoute que sur la boucle locale (cabines de ce PC seulement) ; `null` : non publié (cabine, serveur antérieur) |

J6a : `scenario` donne le nom et le titre de la préparation ou de l'exercice en cours.

0.15.1 (demande d'ETDEL : « le poste instructeur devrait indiquer sa véritable IP ») : le serveur établit ses
adresses à l'ouverture des sockets (bibliothèque standard : adresse source de la route par défaut, par une socket UDP
« connectée » sans envoi, puis adresses du nom du PC) et ne les publie qu'au poste instructeur, qui les affiche dans
son bandeau (« Cabines : 192.168.1.10 — port 47300 », ou « Cabines : local seulement — port 47300 »).

```json
{"type": "bienvenue", "protocole": 1, "serveur": "pytheas", "version": "0.15.1", "session": "<32 chiffres hexadécimaux>", "port_udp": 47301, "dt": 0.02, "periode_etats": 0.1, "scenario": {"nom": "accostage_rade", "titre": "..."}, "navire_joue": "", "role": "instructeur", "reseau": {"adresses": ["192.168.1.10"], "port_tcp": 47300, "local": false}}
```

Le champ `prediction` (objet `{horizon, echantillon}` ou null) des serveurs 0.4.0 à 0.6.0 est retiré en 0.7.0 avec le
prédicteur dynamique (décision d'ETDEL du 27/10/2026 : le serveur est le monde réel simulé en direct ; le prédicteur
ECDIS est tracé par le poste à partir de l'état) : d'un ancien serveur, c'est un champ inconnu, ignoré (règle 5).

### refus

```json
{"type": "refus", "message": "protocole 1 non pris en charge (serveur : protocole 0)"}
```

| message | chaîne | facultatif (`""`) | motif ; le serveur ferme ensuite |
|---|---|---|---|

Envoyé pour une version de protocole différente, ou un premier message qui n'est pas un `bonjour` conforme ; J6a :
rôle inconnu ; 0.13.2 : poste instructeur déjà connecté, fenêtre refusée par
l'exclusivité de la fenêtre tout-en-un (§ 3.1).

### zone

```
{"type": "zone", "nom": "essai", "titre": "...", "synthetique": true, "centre": {"lat": deg, "lon": deg}, "emprise": {"n_min": m, "n_max": m, "e_min": m, "e_max": m}, "profondeur": null, "bathymetrie": {"grille": {"n_min": m, "e_min": m, "pas": m, "lignes": 81, "colonnes": 81, "cotes": [m, ...]}, "chenaux": [{"nom": "...", "cote": m, "largeur": m, "points": [[n, e], ...]}], "isobathes": [m, ...]}, "terres": [{"nom": "...", "points": [[n, e], ...]}], "balises": [{"nom": "...", "genre": "cardinale_nord", "n": m, "e": m, "lat": deg, "lon": deg}], "attributions": ["..."], "maree": m, "paquet": {"empreinte": "...", "chemin": "...", "fichiers": [{"chemin": "carte/zone_affichage.json", "role": "affichage", "taille": 1169357, "sha256": "...", "titre": "...", "echelle": 0}]}, "plan": {"nom": "Lambert Manche", "proj": "+proj=lcc ..."}}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| nom | chaîne | obligatoire | dossier de la zone dans la bibliothèque |
| titre | chaîne | facultatif (la valeur de `nom`) | titre lisible |
| synthetique | booléen | obligatoire | zone fictive (aucune donnée tierce) |
| centre | objet `{lat, lon}`, deux nombres | obligatoire | centre de la zone (degrés WGS84) : soleil, lune ; sans effet sur le plan de calcul |
| emprise | objet `{n_min, n_max, e_min, e_max}`, quatre nombres, `n_min` < `n_max` et `e_min` < `e_max` | obligatoire | rectangle du plan de calcul couvert (m, Lambert Manche) |
| profondeur | nombre ou null | obligatoire | m ; `null` : eau profonde partout (J1b), ou bathymétrie (0.10.0) |
| bathymetrie | objet `{grille, chenaux, isobathes}` ou null | facultatif (`null`) | (0.10.0) cotes au zéro hydrographique, m, positives vers le bas (marée nulle : hauteur d'eau = cote) ; `grille` : objet `{n_min, e_min, pas, lignes, colonnes, cotes}`, nombres, `lignes` et `colonnes` entiers ≥ 2, `cotes` tableau de `lignes` × `colonnes` nombres, ligne par ligne (n croissant), colonne par colonne (e croissant), au décimètre : cote au point (n_min + i·pas, e_min + j·pas) = `cotes[i·colonnes + j]` ; échantillonnage du champ du serveur, pour l'affichage seulement (isobathes, teintes, sondes) ; `chenaux` : tableau d'objets `{nom, cote, largeur, points}` (chenaux dragués : cote de dragage et largeur au plafond en m, contour du plafond `[[n, e], ...]`, `nom` facultatif `""`) ; `isobathes` : tableau de cotes (m) à tracer, croissantes |
| terres | tableau d'objets `{nom, points, genre, altitude, trous, triangles}` | obligatoire | polygones simples, fermés implicitement, sens quelconque ; `nom` : chaîne, facultatif (`""`) ; `points` : tableau d'au moins 3 points `[n, e]` (tableaux de exactement deux nombres) ; (0.11.0) `genre` : chaîne, facultatif (`""`) ; `altitude` : nombre, facultatif (`ALTITUDE_TERRE_DEFAUT`), m au-dessus du zéro hydrographique (relief de la vue 3D) ; (0.19.0) `trous` : tableau, facultatif (`[]`), d'anneaux d'au moins 3 points `[n, e]` (bassins enclos : règle pair-impair sur tous les anneaux) ; `triangles` : tableau, facultatif (`[]`), d'entiers ≥ 0 par trois, indices dans les sommets de `points` puis de chaque trou (dessus de la terre, calculé à la production de la zone ; vide : triangulé par le poste) |
| balises | tableau d'objets `{nom, genre, n, e, lat, lon, forme, couleurs}` | obligatoire | `nom`, `genre` : chaînes ; `n`, `e` (m), `lat`, `lon` (degrés) : nombres ; `genre` : l'un de `GENRES_BALISES` (balisage AISM, région A) ; un genre inconnu est lu tel quel (symbole générique) ; (0.19.0) `forme`, `couleurs` : chaînes facultatives (`""`) : forme de la marque selon sa source (`charpente`, `cylindrique`, `conique`, `spherique`, `espar`, `tonne`, `tourelle`, `pieu`, `perche`…) et couleurs de haut en bas séparées par des virgules (`noir,jaune`) ; `""` : celles du genre |
| attributions | tableau de chaînes | facultatif (`[]`) | mentions de source à afficher |
| decor | objet `{feux, amers, batiments, ouvrages, alignements}` ou null | facultatif (`null`) | (0.11.0) décor de la vue 3D et de la carte, chaque tableau facultatif (`[]`) ; `feux` : `{nom, n, e, hauteur, caractere, couleur, phases, portee, secteurs, support, balise}` : `nom`, `couleur` (une de `COULEURS_FEUX` ; un nom inconnu est lu tel quel), `n`, `e`, `hauteur` (m au-dessus du zéro hydrographique), `portee` (> 0, m, portée nominale) obligatoires ; `caractere`, `support`, `balise` (nom de la balise qui porte le feu) chaînes facultatives (`""`) ; `phases` tableau de nombres > 0 (s : lumière, obscurité, … ; nombre pair ; `[]` : feu fixe) ; `secteurs` tableau de `{debut, fin, couleur}` (relèvements vrais du feu depuis le large, rad, de `debut` à `fin` dans le sens des aiguilles d'une montre ; `[]` : tout l'horizon) ; `amers` : `{nom, genre, n, e, base, hauteur}` (`base` facultative, 0 ; `hauteur` > 0) ; `batiments` : `{nom, genre, base, hauteur, points}` (`nom`, `genre` facultatifs `""`, au moins 3 points `[n, e]`) ; `ouvrages` : `{nom, genre, base, hauteur, largeur, points}` (`genre` obligatoire : `defense`, `quai`… ; `hauteur`, `largeur` > 0 ; au moins 2 points) ; `alignements` : `{nom, avant, arriere, direction}` (noms des feux ; direction : relèvement vrai de l'arrière depuis l'avant, rad) |
| maree | nombre | facultatif (`0`) | (0.19.0) m au-dessus du zéro hydrographique : hauteur de la marée fixe de l'exercice (zone ou scénario) ; hauteur d'eau = cote + marée |
| paquet | objet `{empreinte, chemin, fichiers}` ou null | facultatif (`null`) | (0.19.0) paquet de la zone, fait à sa production : `empreinte` (chaîne, `""`), `chemin` (chaîne, `""` : dossier du paquet sur le PC du serveur, lu directement par un poste du même PC), `fichiers` (tableau, `[]`) d'objets `{chemin, role, taille, sha256, titre, echelle}` : chemin relatif au paquet (chaîne non vide), rôle (chaîne : `affichage`, carte complète des postes et décor 3D, le message `zone` complet en JSON ; `carte_s57`, rendu d'une cellule S-57 pour le poste instructeur ; un rôle inconnu est lu tel quel), taille (entier ≥ 0, octets), SHA-256 (64 caractères hexadécimaux minuscules), titre (chaîne, `""`), échelle de compilation (entier ≥ 0, `0`). Un poste vérifie le SHA-256 du fichier qu'il lit ou reçoit (`fichier`) |
| plan | objet `{nom, proj}` | obligatoire | (0.28.0) plan de calcul, le même pour toutes les zones : `nom` (chaîne, `""` : `Lambert Manche`) et `proj` (chaîne non vide, obligatoire : définition PROJ du plan, `+proj=lcc +lat_0=49.75 +lon_0=-1.3333333333 +lat_1=48.8333333333 +lat_2=50.6666666667 +x_0=500000 +y_0=500000 +datum=WGS84 +units=m +no_defs`). n = y et e = x du Lambert Manche (m), partout où le protocole dit « plan de calcul ». Zone livrée par le projet Monde (`paquet.fichiers` porte le rôle `monde`) : `centre` est le centre de l'emprise ; `terres` est vide (le relief est dans les tuiles) ; `synthetique` vaut `false` ; `bathymetrie.grille` reste en cotes au zéro hydrographique, positives vers le bas ; `balises[].nom` est l'identifiant du monde (`ESS-BOYLAT-0001`), clé de `balisage.json` ; `paquet.chemin` est le dossier de la zone (`monde\<zone>\`) et `paquet.fichiers` porte les rôles `monde` (`monde.json` : projection, emprise, niveaux `zh` et `pm95` au-dessus du niveau moyen), `balisage` (`balisage.json` : balisage, feux et leurs séquences) et `tuiles` (`tuiles/index.json`), aux formats du contrat du monde (`"format": 1`, x, y en m Lambert Manche, cotes en m au-dessus du niveau moyen) ; `paquet.empreinte` couvre tous les fichiers que le serveur emploie et publie |

Zone produite avec son paquet (0.19.0) : le message `zone` est **allégé** pour tenir dans une ligne
(terres simplifiées sans trous, décor sans bâtiments ni ouvrages, grille au pas du message) ; la carte complète est
le fichier publié de rôle `affichage`, au format du message `zone` (même schéma, même lecture, sans borne de taille),
que le poste lit ou demande (`fichier`) et qui remplace le message allégé à son arrivée.

### navires

```
{"type": "navires", "navires": [{"nom": "propre", "modele": "kvlcc2", "titre": "KVLCC2", "type_navire": "...", "joue": true, "Lpp": m, "B": m, "d": m, "nombre_safrans": 1, "barre_max": rad, "vitesse_barre": rad/s, "nombre_helices": 1, "regime_min": tr/s, "regime_max": tr/s, "transmetteur": [{"position": "stop", "libelle": "Stop", "regime": tr/s}, ...], "commandes": ["barre", "regime"]}]}
```

Navire à deux lignes d'arbres nommées et un propulseur d'étrave (0.5.0), champs ajoutés :

```
{..., "commandes": ["barre", "regime", "regime_babord", "regime_tribord", "propulseur_etrave"], "helices": [{"nom": "babord", "y": -3.0}, {"nom": "tribord", "y": 3.0}], "propulseurs": [{"nom": "etrave", "x": 40.0, "poussee_max": 100000.0}]}
```

Navire à deux lignes à pas variable, deux safrans séparés et trois propulseurs d'étrave (0.6.0), champs ajoutés ou
complétés (0.7.0 : `pas_min` des hélices, `mode`, `mode_<nom>` parmi les commandes, crans arrière du
transmetteur en levier négatif) :

```
{..., "transmetteur": [{"position": "stop", "libelle": "Stop", "regime": 2.5, "pas": 0.0}, {"position": "demi_avant", "libelle": "Demi en avant", "regime": 2.5, "pas": 0.5}, ...], "commandes": ["barre", "barre_babord", "barre_tribord", "pas", "pas_babord", "pas_tribord", "drapeau_babord", "drapeau_tribord", "propulseur", "propulseur_etrave_1", "propulseur_etrave_2", "propulseur_etrave_3"], "helices": [{"nom": "babord", "y": -5.0, "type": "CPP", "P_D_max": 1.2, "regime": 2.5}, {"nom": "tribord", "y": 5.0, "type": "CPP", "P_D_max": 1.2, "regime": 2.5}], "safrans": [{"nom": "babord", "y": -5.0}, {"nom": "tribord", "y": 5.0}], "propulseurs": [{"nom": "etrave_1", "x": 88.0, "poussee_max": 288000.0}, ...]}
```

Navire réversible à crans arrière et air de lancement (0.7.0, KVLCC2), champs ajoutés ou complétés :

```
{..., "regime_min": -1.145, "regime_max": 1.2717, "transmetteur": [{"position": "arriere_toute", "libelle": "En arrière toute", "regime": -1.145}, ..., {"position": "stop", "libelle": "Stop", "regime": 0.0}, ...], "air_lancement": {"pression_max": 3000000.0, "pression_min": 1000000.0, "pression_alarme": 1500000.0}}
```

`navires` : tableau d'objets, un par navire de l'exercice, dans l'ordre du scénario.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| nom | chaîne | obligatoire | identifiant dans l'exercice |
| modele | chaîne | facultatif (`""`) | navire de la bibliothèque |
| titre | chaîne | facultatif (la valeur de `nom`) | titre lisible |
| type_navire | chaîne | facultatif (`""`) | |
| joue | booléen | obligatoire | navire joué |
| Lpp, B | nombres > 0 | obligatoires | m |
| d | nombre | obligatoire | m, tirant d'eau |
| nombre_safrans, nombre_helices | entiers | obligatoires | |
| barre_max | nombre ≥ 0 | obligatoire | rad |
| vitesse_barre | nombre | obligatoire | rad/s |
| regime_min, regime_max | nombres, `regime_min` ≤ `regime_max` | obligatoires | tr/s, bornes des ordres de régime ; `regime_min` vaut 0 sans marche arrière (J1b à 0.6.0) et est négatif (0.7.0) pour un navire qui a de l'arrière (régime d'En arrière toute, ou fin de course du levier en arrière) ; un navire à pas variable n'a pas d'ordre `regime` : ces bornes encadrent alors le régime constant de ses lignes (`regime_min` 0, la marche arrière se faisant au pas) |
| transmetteur | tableau d'objets `{position, libelle, regime, pas}`, régimes non décroissants | obligatoire | positions du transmetteur d'ordres, communes à toutes les lignes d'arbres ; `position` : chaîne, obligatoire ; `libelle` : chaîne, facultatif (la valeur de `position`) ; `regime` : nombre (tr/s), obligatoire ; `pas` : nombre ou null, facultatif (`null`) : (0.6.0) navire à pas variable, valeur de l'ordre `pas` à la position (pas, fraction de `P_D_max` ; levier d'une machine à modes, 0.7.0), `regime` y étant le régime constant des lignes ; `null` : navire à pas fixe. (0.7.0) Crans arrière : régimes négatifs (pas fixe) ou pas négatifs (pas variable), avant le Stop, l'arrière toute en tête |
| commandes | tableau de chaînes | obligatoire | commandes que le navire accepte dans `ordres` (§ 5) |
| helices | tableau d'objets `{nom, y, type, P_D_max, regime, pas_min}` | facultatif (`[]`) | (0.5.0) lignes d'arbres nommées, dans l'ordre des tableaux de régimes de l'état : `nom` (chaîne, obligatoire) donne la commande `regime_<nom>` (`pas_<nom>` et `drapeau_<nom>` à pas variable) ; `y` (nombre, obligatoire) : m, position transversale de l'hélice, > 0 à tribord ; (0.6.0) `type` (chaîne, facultatif, `"FPP"`) : `"FPP"` (`HELICE_PAS_FIXE`) ou `"CPP"` (`HELICE_PAS_VARIABLE`), un autre type étant lu tel quel ; `P_D_max` (nombre ou null, facultatif, `null`) : pas maximal en avant d'une hélice à pas variable (rapport pas/diamètre), unité des ordres de pas ; `regime` (nombre ou null, facultatif, `null`) : tr/s, régime constant de la ligne embrayée d'une hélice à pas variable (mode manœuvre) ; (0.7.0) `pas_min` (nombre ou null, facultatif, `null`) : pas arrière maximal d'une hélice à pas variable, fraction de `P_D_max`, de `ORDRE_PAS_MIN` à 0 : pas au levier −1 en mode manœuvre (machine à modes), sinon borne basse de ses ordres de pas (`null` : pas inversé impossible). `[]` : hélice(s) sans nom, commandées par `regime` seulement |
| safrans | tableau d'objets `{nom, y}` | facultatif (`[]`) | (0.6.0) safrans nommés (séparés, braqués un à un), dans l'ordre de `barres` et de `barres_ordonnees` de l'état : `nom` (chaîne, obligatoire) donne la commande `barre_<nom>` ; `y` (nombre, obligatoire) : m, position transversale du safran, > 0 à tribord. `[]` : barre commune, commandée par `barre` seulement |
| propulseurs | tableau d'objets `{nom, x, poussee_max}` | facultatif (`[]`) | (0.5.0) propulseurs latéraux commandables : `nom` (chaîne, obligatoire) donne la commande `propulseur_<nom>` ; `x` (nombre, obligatoire) : m, position longitudinale depuis le milieu de Lpp, > 0 vers l'avant ; `poussee_max` (nombre, obligatoire) : N, poussée à l'ordre ±1, navire stoppé |
| tirants | tableau de nombres | facultatif (`[]`) | (0.15.1, correction d'ETDEL : « les tirants d'eau sont connus par le bateau lui-même (il y a des sondes qui les mesurent) ») m, tirants d'eau avant et arrière mesurés par les capteurs de tirant d'eau du navire : le tirant d'eau `d` de navire.toml aux deux tant que le navire n'a ni assiette ni chargement variable (squat non compris : tirant d'eau statique) ; constants pendant un exercice, donc publiés ici et non dans l'état ; le sondeur des cabines s'en sert pour passer de la profondeur sous la quille à la profondeur sous la surface ; `[]` (serveur antérieur) : le poste prend `d` aux deux |
| radars | tableau d'objets `{bande, x, y, hauteur}` | facultatif (`[]`) | (J20, 0.39.0, ajout compatible : PROTOCOLE reste 1) antennes des émetteurs-récepteurs radar du navire, dans l'ordre TX A, TX B : `bande` (chaîne, obligatoire, `"X"` ou `"S"`) ; `x`, `y` (nombres, obligatoires) : m, position de l'antenne dans le repère du navire depuis le point de référence O (milieu de Lpp), `x` > 0 vers l'avant, `y` > 0 vers tribord ; `hauteur` (nombre > 0, obligatoire) : m, au-dessus de la flottaison au repos. Celles du processus radar (`antennes_du_navire` : `[[radars]]` de la fiche, sinon bande X puis bande S aux positions ESTIME), pour tout navire. Réglage d'installation du radar : l'ARPA rapporte ses mesures, prises à l'antenne, au point de référence commun (CCRP, MSC.192(79) § 5.9), où sont aussi la position GNSS et les vitesses. Constantes pendant un exercice ; `[]` : serveur antérieur, ou fiche illisible pour le radar (signalé dans la console du serveur) |
| propulseurs_mode_requis | chaîne | facultatif (`""`) | (0.15.1, observation d'ETDEL : production d'électricité en mode manœuvre) mode de la machine, l'un de `MODES_PAS_VARIABLE`, sans lequel les propulseurs n'ont pas de puissance : hors de ce mode (une ligne de `etat.modes` au moins dans un autre), leur poussée redescend à zéro avec leur temps de montée, leur ordre reste en cours (publié tel quel) et reprend son effet au retour ; `""` : alimentés en tout mode. Publié seulement quand il y en a un (E-Flexer : `"manoeuvre"`). 0.15.2 : de plus, aucun propulseur en service au départ, ni mis ou gardé en service hors de ce mode (commande `propulseurs_choisis`) |
| passerelle | objet `{x, y_aileron, hauteur_oeil, L_OA, franc_bord, chateau_arriere, chateau_avant, chateau_hauteur, plage_avant, plage_arriere}` ou null | facultatif (`null`) | (0.11.0) postes de vue et silhouette du navire pour la vue 3D (m, repère navire) : yeux en timonerie à `x` du milieu de Lpp, ailerons à ±`y_aileron`, `hauteur_oeil` au-dessus de la flottaison ; `L_OA`, `franc_bord`, `chateau_hauteur` > 0 ; abscisses du château ; `null` : non déclarés (le poste les estime) ; (J7) `plage_avant`, `plage_arriere` : objets `{x, hauteur_oeil, borde}` (`hauteur_oeil` > 0) ou null, facultatifs (`null` : non déclarées, le poste les estime) : yeux sur les plages de manœuvre avant et arrière ; (0.15.1) `borde` : objet `{x, y}` (deux nombres, `y` ≥ 0) ou null, facultatif (`null`) : yeux des points de vue au bordé de la plage, à `x` du milieu de Lpp, bâbord à −`y` et tribord à +`y` (à l'écart des apparaux de la plage ; navire.toml `x_borde_plage_avant`, `y_borde_plage_avant`, `x_borde_plage_arriere`, `y_borde_plage_arriere`, ESTIME : 0,3 m en dedans du bordé) ; `null` (serveur antérieur, navire qui ne les déclare pas) : le poste les place au droit de la plage, 0,3 m en dedans du livet de la coque de son modèle 3D |
| feux | tableau d'objets `{nom, libelle, couleur, x, y, z, debut, fin, portee}` | facultatif (`[]`) | (J7) feux de navigation du navire, dans l'ordre des bits de `etat.navires[].feux` : `nom` (chaîne non vide, nom des ordres `feux`), `libelle` (chaîne, facultatif : la valeur de `nom`), `couleur` (chaîne, l'une de `COULEURS_FEUX_NAVIRE` ; « projecteur » : éclairage des ponts ; une autre est lue telle quelle), position `x`, `y`, `z` (m, repère navire, `z` au-dessus de la flottaison), secteur relatif à l'avant de `debut` à `fin` (rad, sens des aiguilles d'une montre ; facultatifs, 0 ; `debut` = `fin` : tout l'horizon), `portee` (m, facultative, 0 : projecteur) ; positions ESTIME d'après l'annexe I du RIPAM (`pytheas/serveur/feux_navire.py`) ; `[]` : navire sans passerelle déclarée, sans feux |
| puissance_max | nombre > 0 ou null | facultatif (`null`) | (J7) kW, puissance maximale d'une ligne d'arbres (navire.toml [machine.dynamique], puissance_max_kW ou puissance_MCR_kW) : jauge de charge du conning |
| sifflet | objet `{frequence, portee}` ou null | facultatif (`null`) | (J7) sifflet du navire : fréquence fondamentale (Hz) et portée d'audibilité (m), annexe III du RIPAM selon la longueur (fréquence ESTIME) |
| apparence | objet de chaînes et de nombres | facultatif (`{}`) | (J8) apparence du modèle 3D du navire : section `[apparence]` de navire.toml, publiée telle quelle (clés lues par `Phileas/navires3d/livree.gd` : `gabarit` — `petrolier`, `ferry_215`, `ferry_108` —, couleurs `couleur_*` en « #rrggbb », hauteurs en m `limite_coque_ar`, `limite_coque_av`, `ligne_carene`, `bande_epaisseur`, `liseret`, rubans `vagues*`, `salissure` ; depuis la 0.15.1, aucun nom, port, compagnie ni logo : les clés `nom_peint`, `port_attache`, `compagnie`, `inscription_coque`, `logo` de la 0.15.0 sont ignorées par le poste) ; chaque valeur est une chaîne ou un nombre fini (un autre type est refusé), une clé inconnue est gardée telle quelle ; `{}` : livrée neutre du gabarit déduit de `modele` et de `type_navire`. Sans effet sur la physique ; message TCP envoyé une fois par exercice (environ 1 ko par navire) |
| nom_ais | chaîne | facultatif (`""`) | nom émis au message AIS 5, tel qu'un récepteur le lit (majuscules sans accent, 20 caractères) ; `titre` et `apparence.nom` portent aussi le nom donné par l'instructeur |
| livree | chaîne | facultatif (`""`) | (0.18.0) livrée nommée appliquée à ce navire (résolue par le serveur, jamais `LIVREE_HASARD`) ; `""` : celle de `[apparence]` ; publiée seulement si elle n'est pas vide |
| air_lancement | objet `{pression_max, pression_min, pression_alarme}` ou null | facultatif (`null`) | (0.7.0) bouteilles d'air de lancement de la machine : trois nombres > 0, Pa, `pression_min` ≤ `pression_alarme` ≤ `pression_max` : pression des bouteilles pleines, pression sous laquelle un lancement est refusé, seuil de l'alarme de basse pression ; `null` : pas d'air de lancement modélisé (etat.pression_air toujours null) |

Les ajouts de la 0.7.0 (`pas_min`, `air_lancement`) ne sont publiés que pour un navire qui en a ; les crans arrière
changent les valeurs de `regime_min` et de `transmetteur`, pas la forme. Un navire sans hélice nommée ni propulseur est décrit sans les champs `helices` et `propulseurs` : sa description
est celle de la 0.4.0. Un navire à pas fixe sans safran nommé est décrit sans les ajouts de la 0.6.0 (`type`,
`P_D_max` et `regime` de ses hélices, `safrans`, `pas` de son transmetteur) : sa description est celle de la 0.5.0, à
l'octet près.

### salle

```json
{"type": "salle", "etat": "preparation", "navire": "eflexer", "preparation": {...}, "cabines": [{"navire": "eflexer", "cabine": "Cabine 1", "fenetres": 2}], "bibliotheque": {"zones": [{"nom": "essai", "titre": "..."}], "navires": [{"modele": "ferry_215", "titre": "..."}], "scenarios": [{"nom": "accostage_rade", "titre": "...", "zone": "essai", "description": "...", "navires_joues": 1, "trafic": 1, "cabines": ["Cabine 1"], "livre": true}]}}
```

(J6a) État de la salle, vu par la session qui le reçoit : à l'ouverture (après navires), puis à toutes les sessions à
chaque changement (préparation, scénario chargé, lancement, arrêt, choix ou départ d'une fenêtre de cabine).

Le poste instructeur reçoit tout. **Une fenêtre de cabine ne reçoit que ce que son poste connaît** : `etat`,
`navire`, `cabines`, `declenche`, et une `preparation` réduite : `nom`, `titre`, `zone`, `debut` (ciel des vues),
les seuls navires attribués à une cabine (`nom`, `modele`, `titre`, `cabine`) ; ce que l'instructeur prépare n'y est
pas : l'environnement part neutre (calme) et les position, cap et vitesse de départ à zéro (champs obligatoires de
la forme), sans trafic ni `zones`. `bibliotheque`, `eclairage` (il est dans les flux), `routes` et `fenetres` ne lui
sont pas envoyés.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| etat | chaîne | obligatoire | état de l'exercice, l'un de `ETATS_EXERCICE` (`preparation`, `en_cours`) |
| navire | chaîne | facultatif (`""`) | navire conduit par cette session (cabine) ; `""` : aucun |
| preparation | objet (voir le message `preparation`, les quatre coordonnées obligatoires) | obligatoire | préparation en vigueur : situation de départ de l'exercice en préparation ou en cours |
| cabines | tableau d'objets `{navire, cabine, fenetres}` | facultatif (`[]`) | navires attribués à une cabine, dans l'ordre de la préparation : `navire`, `cabine` (chaînes, obligatoires), `fenetres` (entier, obligatoire : fenêtres de cabine connectées qui le suivent) |
| bibliotheque | objet `{zones, navires, scenarios}` | facultatif (trois tableaux vides) | pour le poste instructeur : `zones` et `scenarios` : `{nom, titre}` (`titre` facultatif, la valeur de `nom`) ; (17/12/2026, explorateur d'exercices, ajout compatible : un poste antérieur les ignore) chaque scénario porte en plus, chacun facultatif : `zone` (chaîne, `""`), `description` (`[identite] description`, 500 caractères au plus, `""`), `navires_joues` (entier, navires joués, chacun avec sa cabine, `0`), `trafic` (entier, les autres navires, `0`), `cabines` (tableau des noms de cabine distincts, `[]`), `livre` (booléen : scénario livré, de `bibliotheque/scenarios` ou de `PYTHEAS_SCENARIOS`, plutôt qu'enregistré, `false`) ; `navires`, les navires joués seulement (pas les maquettes du banc d'essais) : `{modele, titre, livrees}` (`titre` facultatif, la valeur de `modele` ; (0.18.0) `livrees` : tableau de chaînes, facultatif `[]` : livrées nommées du modèle) ; chaque tableau facultatif (`[]`) |
| declenche | booléen | facultatif (`false`) | (0.16.0) temps de l'exercice déclenché (faux en préparation et après un lancement, jusqu'au déclenchement) |
| eclairage | objet `{heure, decalage, transition}` ou null | facultatif (`null`) | (0.16.0) heure d'éclairage changée par l'instructeur : `heure` (chaîne ISO 8601, obligatoire : heure d'éclairage au dernier état), `decalage` (nombre, s, défaut 0 : sur l'heure de l'exercice), `transition` (nombre ≥ 0, s) ; `null` : heure de l'exercice |
| routes | objet (nom du navire → route) | facultatif (`{}`) | (0.18.0) routes des PNJ en vigueur pendant l'exercice en cours (dépôts en attente compris) ; `{}` en préparation (les routes sont dans `preparation.navires[].route`) |
| fenetres | tableau d'objets | facultatif (`[]`) | (0.16.0) fenêtres de cabine connectées, dans l'ordre de leur arrivée : `id` (chaîne, obligatoire : `bienvenue.fenetre_id`), `navire`, `cabine`, `fenetre` (rôles), `poste` (PC), `adresse` (IP) (chaînes, défaut `""`), `numero` (entier, défaut 1 : rang sur le PC), `commande` (booléen, défaut faux : tient au moins un groupe de son navire), `groupes` (tableau de chaînes, défaut `[]` : groupes qu'elle tient) ; le poste instructeur les liste par cabine et par PC |

0.16.0 : `preparation.navires[].instruments` (tableau de chaînes parmi `INSTRUMENTS`, facultatif : tous) : instruments
en service du navire, réglés par l'instructeur au chargement (message `preparation`, scénario : `[[navires]]
instruments`) ; la cabine ne voit une grandeur que par un instrument en service. 0.31.0 : GPS 1 et GPS 2, GYRO 1 et
GYRO 2 chacun en service ou non ; un nom hors de `INSTRUMENTS` reçu dans ce message rend le navire invalide (`motif`) ;
les anciens noms d'un scénario enregistré (`gps`, `gyro`) sont lus comme leurs deux capteurs (`lire_instruments`).

### accuse

```json
{"type": "accuse", "id": 12, "ordres": {"barre": 0.17, "regime": 1.2}}
{"type": "accuse", "id": 14, "environnement": {"vent": {"vitesse": 10.0, "direction": 4.712389}, "courant": {"vitesse": 0.5, "direction": 1.570796}}}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | id du message accepté |
| ordres | objet (nom de commande → nombre) ou null | facultatif (`null`) | en réponse à `ordres` : valeurs retenues après développement des ordres sans suffixe (navire à pièces nommées : § 5) et bornage, telles qu'elles s'appliqueront |
| environnement | réglages ou null | facultatif (`null`) | en réponse à `environnement` : vent et courant retenus après bornage, tous deux : la cible, que les valeurs effectives de l'état atteignent en 60 s de temps simulé (0.6.0, § 8) |
| navire | chaîne ou null | facultatif (`null`) | (J6a) en réponse à `cabine` : le navire désormais conduit |
| feux | objet (nom du feu → nombre) ou null | facultatif (`null`) | (J7) en réponse à `feux` : valeurs retenues (0.0 ou 1.0) |
| marques | chaîne (marques) ou null | facultatif (`null`) | (0.15.1) en réponse à `marques` : marques retenues |
| pilote | objet (état du pilote, comme `etat_pilote.pilote`) ou null | facultatif (`null`) | (0.15.1) en réponse à `pilote` : état prévu du pilote après le réglage (le réglage s'applique au pas suivant ; `etat_pilote` confirme) |

J6a : `preparation`, `exercice`, `liberer`, `scenario` (et, 0.13.2, `arret_serveur` ; J7 : `signal`, `vue`) sont
accusés par `{"type": "accuse", "id": …}` seul.

### son

```json
{"type": "son", "navire": "eflexer", "action": "motif", "motif": [1.0, 1.0, 1.0, 1.0, 1.0], "n": -300.0, "e": 8300.0, "frequence": 118.0, "portee": 3704.0, "heure": 125.4}
```

(J7) Signal sonore d'un navire (message `signal` d'une de ses fenêtres), relayé à **toutes** les fenêtres de cabine,
de tous les navires. Chaque fenêtre le joue (son généré par le poste, à la fréquence donnée) atténué selon sa distance
à la source (position de son propre navire), retardé du temps de parcours du son, et muet au-delà de la portée ; un
sifflet tenu (`debut`) dure jusqu'à la `fin` relayée, `SIFFLET_TENU_MAX` s au plus.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| navire | chaîne non vide | obligatoire | navire qui siffle |
| action | chaîne | obligatoire | l'une de `ACTIONS_SIGNAL` |
| motif | tableau de nombres > 0 | facultatif (`[]`) | s, durées alternées son, silence… (`motif`) |
| n, e | nombres | obligatoires | m, plan de calcul : position du navire au dernier état du serveur |
| frequence | nombre > 0 | obligatoire | Hz, fréquence fondamentale du sifflet (`navires[].sifflet`) |
| portee | nombre > 0 | obligatoire | m, portée d'audibilité (annexe III du RIPAM) |
| heure | nombre | obligatoire | s de simulation du dernier état (`etat.heure`) |

Le serveur relaie aussi le message `vue` (§ 5) aux autres fenêtres du navire, sous la même forme, `id` null.

### etat_pilote

```json
{"type": "etat_pilote", "navire": "eflexer", "pilote": {"mode": "cap", "cap": 0.5236, "gain": 1.5, "contre_barre": 3.0, "limite": 0.349066, "taux_max": 0.008727, "ecart_alarme": 0.174533, "alarme": false, "virage": true}}
{"type": "etat_pilote", "navire": "eflexer", "pilote": {"mode": "manuel", "cap": 0.5236, "gain": 3.0, "contre_barre": 3.0, "limite": 0.349066, "taux_max": 0.008727, "ecart_alarme": 0.174533, "source": "gyro1", "source_absente": true}}
```

(0.15.1) État du pilote automatique d'un navire, envoyé à ses fenêtres de cabine à l'embarquement (après bienvenue, ou
après un message `cabine`) s'il a déjà été réglé, puis à chaque changement de cet état relevé à la publication des
états (réglage appliqué, reprise en manuel par un ordre de barre, fin d'un virage, alarme d'écart de cap). Un navire
dont le pilote n'a jamais été réglé est en manuel, aux réglages par défaut du serveur (les échanges d'une cabine qui
ne touche pas au pilote sont ceux de la 0.15.0). Le cap de référence et la barre du pilote ne sont pas publiés ici : la
barre est la barre ordonnée de l'état (`etat.navires[].barre_ordonnee`, `barres_ordonnees`).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| navire | chaîne non vide | obligatoire | navire |
| pilote | objet | obligatoire | `mode` (chaîne, obligatoire, l'un de `MODES_PILOTE`) ; `cap` (nombre, obligatoire : cap à suivre, rad vrai) ; `gain`, `limite`, `taux_max`, `ecart_alarme` (nombres > 0, obligatoires) ; `contre_barre` (nombre, obligatoire) ; `alarme` (booléen, facultatif, false : écart de cap au-delà de l'écart d'alarme, hystérésis à 80 %) ; `virage` (booléen, facultatif, false : changement de cap en cours) ; (0.16.0) `source` (chaîne, facultative, `gyro1` depuis la 0.31.0 : l'une de `SOURCES_CAP`) ; `source_absente` (booléen, facultatif, false : alarme `pilote:source`, la source du cap en vigueur est absente) ; (0.20.0) `methode` (chaîne, facultative, `taux`), `rayon` (nombre > 0, facultatif, `RAYON_PILOTE_DEFAUT`) ; unités du message `pilote` |

### etat_commande

```json
{"type": "etat_commande", "navire": "eflexer", "groupes": {"machines": "f2", "safran_babord": "f3", "safran_tribord": "f3", "propulseurs": ""}}
```

(07/11/2026) Poste aux commandes d'un navire (message `commande`), envoyé à toutes ses fenêtres de cabine à chaque
changement, et à l'embarquement (après bienvenue, après un message `cabine`, ou après le message `salle` qui change son
navire) si quelqu'un tient quelque chose ; sans ce message, tout est vacant. Rien à la tout-en-un, qui tient tout. Un poste
compare `groupes` à son `bienvenue.fenetre_id` : le bouton d'un groupe est allumé quand il le tient.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| navire | chaîne non vide | obligatoire | navire de la cabine |
| groupes | objet (groupe → chaîne) | obligatoire | groupes du navire, dans l'ordre du navire → `fenetre_id` du poste qui le tient, `""` : vacant |

### etat_acquittements

```json
{"type": "etat_acquittements", "navire": "eflexer", "acquittements": {"alerte:echouage": 1501, "sondeur:seuil": 1490}}
```

(0.15.2) Alarmes acquittées d'un navire et numéro du pas de leur dernier acquittement, envoyé à toutes ses fenêtres de
cabine à chaque acquittement (message `acquitter` de l'une d'elles), et à l'embarquement (après bienvenue, ou après un
message `cabine`) s'il y en a déjà (sinon les échanges d'une cabine sont ceux de la 0.15.1). Chaque fenêtre suit
elle-même les occurrences des alarmes qu'elle affiche : une occurrence commence au pas du premier état où l'alarme
est présente et dure tant qu'elle n'est pas à la fois passée et acquittée ; elle est **acquittée** si le pas de
l'acquittement de son code n'est pas inférieur à son début. Ainsi l'acquittement fait dans une fenêtre coupe le
buzzer et le clignotement de l'onglet dans toutes les fenêtres du navire (titre éclairé fixe tant que l'alarme dure),
et une alarme qui cesse puis revient après l'acquittement est une nouvelle alarme, à acquitter. Une fenêtre qui arrive
alors qu'une alarme est déjà présente tient pour acquittée cette alarme si elle a un acquittement (début inconnu).
Le monde de chaque exercice servi repart sans acquittement.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| navire | chaîne non vide | obligatoire | navire |
| acquittements | objet : code « genre:nom » → entier | obligatoire | au plus `ACQUITTEMENTS_MAX` entrées ; pas du dernier acquittement de chaque alarme |

### affectation

```json
{"type": "affectation", "ident": "GROS-PC#1@1920x1080", "numero": 3, "mode": "simulation", "nom": "vue centre", "cabine": "Cabine 1", "navire": "eflexer", "roles": "vue3d", "vue": {"azimut": 0.0, "gauche": -0.427, "droite": 0.427, "bas": -0.243, "haut": 0.237}, "panorama": [{"azimut": 0.0, "gauche": -0.427, "droite": 0.427, "bas": -0.243, "haut": 0.237}], "clignoter": false}
```

(0.17.0) Affectation de l'écran d'une fenêtre de cabine (§ 3.1), envoyée après son annonce (message `ecran`), puis à
chaque changement (disposition, bascule, navire attribué à sa cabine), après le message salle qui la lie à son navire ;
avec `clignoter` vrai quand l'instructeur identifie l'écran. Une fenêtre libre ne la reçoit qu'à la demande de
l'instructeur (et suit dès lors ses affectations, sauf une simple identification).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| ident | chaîne non vide | obligatoire | identifiant stable de l'écran |
| numero | entier | obligatoire | grand numéro de l'écran (affiché en mode configuration) |
| mode | chaîne | obligatoire | `configuration` (grand numéro, rien du monde) ou `simulation` (`MODES_ECRAN`) |
| nom | chaîne | facultatif (`""`) | nom lisible de la place (« vue centre », « conning ») ; `""` : non attribué |
| cabine, navire | chaînes | facultatifs (`""`) | cabine de la place ; navire attribué à cette cabine (`""` : aucun pour l'instant) |
| roles | chaîne | facultatif (`""`) | rôles de la fenêtre à cette place (comme `bonjour.fenetre`) |
| vue | vue d'écran ou null | facultatif (`null`) | écran de vue : sa vue (message `configurateur`) |
| panorama | tableau de vues d'écran | facultatif (`[]`) | vues de tous les écrans de vue de la cabine (arc de l'onglet Vue) |
| clignoter | booléen | facultatif (`false`) | faire clignoter le grand numéro (identification) |
| ecrans | tableau d'entiers | facultatif (`[]`) | (0.31.0) écrans de Windows que couvre la fenêtre, le sien d'abord (`[]` : le sien seul) ; la fenêtre s'étend sur leur rectangle |
| son | booléen | facultatif (`true`) | (0.31.0) sortie son de la cabine (faux : fenêtre muette) : la place choisie, sinon la première vue 3D, vue + conning, conning, signaux |
| gps, gyro | entiers | facultatifs (1) | (0.31.0) GPS (1 ou 2) et gyro (1 ou 2) de la place (`places[].gps`, `places[].gyro`) : tout ce que la fenêtre montre d'un GPS (position, route et vitesse fond, heure) vient de son GPS (source `GP0001` ou `GP0002`), tout ce qu'elle montre d'un gyro (cap vrai, giration) de son gyro (`HE0001` ou `HE0002`) ; capteur hors service : afficheur noir. Fenêtre sans place (ligne de commande) : GPS 1, GYRO 1 |
| plein_ecran | booléen | facultatif (`false`) | (0.31.0) fenêtre de la place en plein écran (`places[].plein_ecran`), sinon en fenêtre sur son écran ; appliqué à chaque changement de la valeur (une affectation renvoyée ne défait pas un F11) ; sans effet sur Android (toujours plein écran) et pour une fenêtre étendue à plusieurs écrans (`ecrans`) |
| image_haut, image_bas | nombres | facultatifs (0, 1) | écran de vue : bords haut et bas de l'image, en part de la hauteur de la fenêtre depuis le haut ; le reste noir. Calculés par le serveur d'après `places[].image_hauteur` et `image_position` (l'horizon reste dans l'image) |
| portrait | booléen | facultatif (`false`) | (0.31.0) écran de la place tourné en portrait (`places[].portrait`) ; sous Windows, l'orientation de l'écran est celle de Windows (la fenêtre signale un écart dans son journal) ; un appareil Android prend seul l'orientation qui montre l'instrument le plus grand |

### cabines

(0.17.0) État des écrans et des cabines, au poste instructeur (configurateur) : à son arrivée s'il y a déjà des écrans
ou des dispositions, puis à chaque changement (écran annoncé ou parti, disposition, bascule, configuration enregistrée,
attributions des navires). Exemple : `exemples_protocole/cabines.json`.

```json
{"type": "cabines", "ecrans": [...], "cabines": [...], "enregistrees": [...], "archives": [], "archive": ""}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| ecrans | tableau d'objets | facultatif (`[]`) | écrans connus, par grand numéro : `ident` (chaîne non vide), `numero` (entier) obligatoires ; `poste`, `application`, `plateforme`, `adresse` (IP de la fenêtre présente, pour la joindre seulement), `fenetre_id`, `cabine`, `place` (chaînes, `""`), `ecran`, `largeur`, `hauteur` (entiers, 0), `largeur_mm`, `hauteur_mm` (nombres ≥ 0, 0), (0.31.0) `fenetre_largeur`, `fenetre_hauteur` (entiers, 0), `present`, `libre` (booléens, faux), `mode` (chaîne, `configuration`) ; un écran sans `cabine` est non attribué |
| cabines | tableau d'objets | facultatif (`[]`) | cabines qui ont un navire attribué ou une disposition : `cabine` (chaîne non vide, obligatoire), `navire`, `type_navire` (chaînes, `""` ; type du navire : premier mot de `[identite] type` de navire.toml, sans accents : `ferry`, `petrolier`), `disposition` (obligatoire, forme du message `configurateur`, vues calculées), `absents` (tableau des noms des places dont l'écran n'est pas connecté, `[]`), `a_relancer` (tableau d'objets, `[]` : places dont l'écran présent, piloté (non libre : une fenêtre libre garde son rôle), fait tourner une autre application de Phileas que celle de ses rôles, et reste donc à son écran de configuration : `place` (nom de la place), `application` (application annoncée par l'écran), `attendue` (application qui affiche les rôles de la place) ; chaînes `vue`, `instruments`, `radar` ou `ecdis`, `""` par défaut ; un écran sans application annoncée, projet ouvert dans l'éditeur, admet tous les rôles et n'y figure jamais), `conduite` (booléen, faux ; vrai : la cabine a au moins un écran de conduite présent, une place à relancer n'en étant pas un ; faux : elle ne pourra pas manœuvrer) |
| enregistrees | tableau d'objets | facultatif (`[]`) | configurations enregistrées, puis exemples de la bibliothèque (`bibliotheque/cabines`, places sans écran) : `nom` (chaîne non vide), `cabine`, `type_navire` (chaînes, `""`), `places` (entier, 0), `exemple` (booléen, faux : exemple de la bibliothèque, chargeable, jamais écrasé) |
| archives | tableau de chaînes | facultatif (`[]`) | archives de `<enregistrements>/cabines/archives` |
| archive | chaîne | facultatif (`""`) | dernière archive écrite par `exporter` |

### fichier_morceau

```json
{"type": "fichier_morceau", "id": 31, "chemin": "carte/rendu_s57/XX5CALAI.json", "rang": 0, "nombre": 48, "taille": 2126676, "sha256": "...", "donnees": "eyJjZWxsdWxlIjoi..."}
```

(0.19.0, J11) Morceau d'un fichier publié du paquet de la zone, en réponse à `fichier` (même `id`) : morceaux de
`TAILLE_MORCEAU` octets au plus, dans l'ordre, codés en base64 (RFC 4648, alphabet standard, avec remplissage). Le
poste assemble les `nombre` morceaux, vérifie la taille et le SHA-256 du fichier entier, et le range dans son cache.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | celui de la demande |
| chemin | chaîne non vide | obligatoire | chemin publié |
| rang, nombre | entiers ≥ 0, `rang` < `nombre`, `nombre` ≥ 1 | obligatoires | rang du morceau, nombre de morceaux |
| taille | entier ≥ 0 | obligatoire | octets du fichier entier |
| sha256 | chaîne, 64 caractères hexadécimaux minuscules | obligatoire | SHA-256 du fichier entier |
| donnees | chaîne | obligatoire | octets du morceau en base64 |

### champs

```json
{"type": "champs", "pas": 1500, "heure": 30.0, "utc": "2026-06-21T10:00:30Z", "grille": {"n_min": -3000.0, "e_min": -4000.0, "pas": 2000.0, "lignes": 3, "colonnes": 4}, "courant": [52, 61, ...], "vent": [-31, 92, ...], "maree": [512, ...], "coefficient": 78.0, "ports": [...], "navires": [...], "sources": [...], "zones": [...]}
```

(0.22.0, J12) Champs de l'environnement de l'exercice, **vérité**, pour l'affichage façon Windy du poste instructeur
(et des fenêtres de cabine d'un serveur en mode labo) : envoyé toutes les `PERIODE_CHAMPS` s d'horloge aux sessions
qui l'ont demandé (`bonjour.champs`), en préparation comme en exercice ; absent d'un exercice rejoué d'une session
antérieure (environnement uniforme). Jamais aux cabines hors mode labo (règle 4 : la vérité ne va pas aux cabines).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| pas, heure | entier, nombre | obligatoires | pas et heure (s) de l'instantané |
| utc | chaîne | facultatif (`""`) | date et heure UTC de l'exercice (ISO 8601) : instant de la marée |
| grille | objet `{n_min, e_min, pas, lignes, colonnes}` | obligatoire | grille régulière du plan de calcul couvrant l'emprise : case (i, j) en (n_min + i·pas, e_min + j·pas) ; au plus `CHAMPS_CASES_MAX` cases, pas d'au moins `CHAMPS_PAS_MIN` m |
| courant | tableau d'entiers | facultatif (`[]`) | 2 × lignes × colonnes : par case (ligne par ligne), courant vers le Nord vrai puis vers l'Est vrai (cm/s, sens « vers où il porte ») : courant de marée des atlas, plus le courant réglé, zones comprises |
| vent | tableau d'entiers | facultatif (`[]`) | même forme : vent moyen à 10 m (dm/s, composantes vers le Nord vrai puis l'Est vrai, sens « vers où va l'air »), zones comprises |
| maree | tableau d'entiers | facultatif (`[]` : marée fixe) | lignes × colonnes : hauteur de la marée (cm) au-dessus du zéro hydrographique de référence de la zone |
| coefficient | nombre ou null | facultatif (`null`) | coefficient de la marée (échelle des atlas du SHOM : 45 morte-eau moyenne, 95 vive-eau moyenne) |
| pm | chaîne | facultatif (`""`) | instant (ISO 8601) de la pleine mer réglée, au port de référence |
| ports | tableau d'objets `{nom, lat, lon, hauteur, montante}` | facultatif (`[]`) | port de référence de la marée d'un monde : hauteur de la marée au-dessus du ZH du port (m), marée montante |
| navires | tableau d'objets | facultatif (`[]`) | par navire : `nom` ; `courant`, `vent` (vecteurs ou null : courant vers où il porte, vent d'où il vient, au navire) ; `rafale` (m/s, vent instantané, rafale comprise) ; `maree` (m au-dessus du ZH de référence) ; `visibilite` (m, locale) ; `masse_volumique` (kg/m³) ; `efforts` (objet : module → [X, Y, N] en N et N·m, repère navire : mode labo et contrôle de la physique) |
| sources | tableau de chaînes | facultatif (`[]`) | mentions de source des données de marée et de courant (à afficher, avec « Ne pas utiliser pour la navigation ») |
| zones | tableau d'objets zone | facultatif (`[]`) | zones d'environnement en vigueur (ou déposées), forme du message `zones` |
| portes | tableau d'objets `{id, nom, ouverte, forcee, segment}` | facultatif (`[]`) | (0.29.0) portes d'écluse de la zone (`plans_eau.json`, clé `portes`), **vérité** : `id`, `nom` chaînes ; `ouverte` booléen, état effectif à l'instant de l'instantané (dérivé de la marée ET non forcé) (docs/10_physique.md § 5.8 : ouverte si tout plan tenu de ses côtés a sa marée libre, à sa porte de référence, strictement au-dessus de sa cote) ; `segment` : deux points `[n, e]` du plan de calcul (m) ; `forcee` booléen facultatif (`false`), écrit seulement quand l'instructeur force la porte fermée |

### efforts

```json
{"type": "efforts", "pas": 1500, "heure": 30.0, "navires": [{"nom": "eflexer", "efforts": {"coque": [-152000.0, 3400.0, -81000.0], "helices": [160000.0, 0.0, 0.0]}}]}
```

(0.31.0, mode labo) Efforts par module de chaque navire joué (**vérité**), aux destinataires du message `champs` (poste
instructeur, fenêtres de cabine qui demandent les champs), toutes les `PERIODE_EFFORTS` s d'horloge, rien tant que le
pas ne change pas : courbes en direct (le message `champs` ne passe que toutes les `PERIODE_CHAMPS` s).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| pas, heure | entier, nombre | obligatoires | pas et heure de l'exercice des efforts (comme `etat`) |
| navires | tableau d'objets `{nom, efforts}` | facultatif (`[]`) | `efforts` : module → `[X, Y, N]` (N, N·m, repère du navire), comme `champs.navires[].efforts` |

### marees

```json
{"type": "marees", "heure_debut": -21600.0, "pas": 600.0, "ports": [{"nom": "Port A", "lat": 50.97, "lon": 1.86, "zh_ign69": -3.459, "hauteurs": [180, 240, ...], "extremes": [{"heure": 2400.0, "hauteur": 6.95, "pleine": true}]}], "coefficients": [{"heure": 2100.0, "coefficient": 78.0}], "port_coefficient": "Brest", "sources": [...]}
```

(0.22.0, J12) Courbes de marée des ports de la zone (constantes harmoniques du paquet, rôle « hauteurs ») pour le
poste instructeur qui les demande (`bonjour.champs`) : au lancement et à chaque tranche de `PERIODE_MAREES` s de temps
de l'exercice ; de `MAREES_AVANT` s avant à `MAREES_APRES` s après l'heure de l'exercice.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| heure_debut | nombre | obligatoire | s depuis la date de début, à l'heure de l'exercice (changement d'heure compris), de la première hauteur |
| pas | nombre > 0 | obligatoire | s entre deux hauteurs (`PAS_MAREES`) |
| ports | tableau d'objets | obligatoire | `nom`, `lat`, `lon`, `zh_ign69` (cote IGN69 du ZH du port ou null), `hauteurs` (entiers, cm au-dessus du ZH du port), `extremes` (`{heure, hauteur, pleine}` : s de l'exercice, m, pleine mer ou basse mer) |
| coefficients | tableau d'objets `{heure, coefficient}` | facultatif (`[]`) | coefficient de chaque pleine mer du port du coefficient (échelle des atlas) |
| port_coefficient | chaîne | facultatif (`""`) | port dont les pleines mers donnent le coefficient |
| sources | tableau de chaînes | facultatif (`[]`) | mentions de source |

### erreur

```json
{"type": "erreur", "id": 12, "message": "navire inconnu : « autre » (navires : propre)"}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| id | entier ou null | facultatif (`null`) | id du message fautif, `null` s'il n'en avait pas ou s'il était illisible |
| message | chaîne | obligatoire | motif |

### fin

```json
{"type": "fin", "message": "arrêt du serveur"}
```

| message | chaîne | facultatif (`""`) | arrêt du serveur ; il ferme ensuite |
|---|---|---|---|

## 7. Messages UDP

### abonnement (client → serveur)

```json
{"type": "abonnement", "session": "<jeton>"}
```

| session | chaîne | obligatoire | jeton de bienvenue ; un jeton inconnu est ignoré sans réponse |
|---|---|---|---|

Une session abonnée qui ne renouvelle plus son abonnement pendant `DUREE_ABONNEMENT` s est coupée par le serveur
(connexion TCP fermée sans message `fin`) : le poste est parti sans fermer, ses groupes de commande sont vacants et
la salle est rediffusée. Une session qui ne s'est jamais abonnée n'est pas concernée.

### etat (serveur → client)

```
{"type": "etat", "pas": 1234, "heure": 24.68, "pause": false, "acceleration": 1.0, "retard": 0.0, "navires": [{"nom": "propre", "n": m, "e": m, "lat": deg, "lon": deg, "cap_grille": rad, "cap_vrai": rad, "u": m/s, "v": m/s, "r": rad/s, "vitesse_fond": m/s, "route_fond": rad, "vitesse_surface": m/s, "v_avant": m/s, "v_arriere": m/s, "barre_ordonnee": rad, "barres": [rad], "regime_ordonne": tr/s, "regimes": [tr/s], "alertes": []}], "environnement": {"vent": {"vitesse": m/s, "direction": rad}, "courant": {"vitesse": m/s, "direction": rad}}}
```

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| pas | entier | obligatoire | numéro du pas publié |
| heure | nombre | obligatoire | s de simulation, `pas` × `dt` |
| pause | booléen | obligatoire | |
| acceleration | nombre | obligatoire | |
| retard | nombre | obligatoire | s de simulation en retard sur l'horloge, à l'instant de la publication (temps de rattrapage compris : `BouclePhysique.retard_actuel`) |
| retard_abandonne | nombre | facultatif (0) | cumul, en s de simulation depuis le début de l'exercice, du retard abandonné et non rattrapé : sortie de pause (temps dû rabattu sur l'heure atteinte) et gel de la machine (saut d'horloge de plus de `SEUIL_GEL` (1) s entre deux tours de boucle) ; absent s'il est nul (`BouclePhysique.retard_abandonne`) |
| acceleration_effective | nombre ou null | facultatif (`null`) | accélération tenue par la boucle : heure de simulation gagnée / temps d'horloge écoulé hors pause, sur les `FENETRE_CADENCE` (5) dernières s d'horloge (`BouclePhysique.acceleration_effective`) ; absent en pause, pendant la première seconde après un départ, une reprise ou un changement d'accélération, et d'un serveur antérieur ; flux `etat` seulement (poste instructeur, tout_en_un, mode labo) |
| navires | tableau d'objets (ci-dessous) | obligatoire | navires de l'exercice, dans l'ordre du scénario |
| environnement | réglages | facultatif (calme : les quatre nombres à 0.0) | vent et courant **effectifs au pas publié** (0.4.0 ; depuis la 0.6.0, en rampe vers la cible du dernier réglage, § 8 ; absent d'un serveur antérieur) ; (0.11.0) avec la visibilité effective ; (0.15.1) avec `nuages` et `pluie` effectifs, au millième, publiés seulement hors de leur défaut (§ 8) |
| exercice | entier | facultatif (`0`) | (0.15.2) numéro de l'exercice servi depuis le démarrage du serveur, augmenté à chaque préparation changée, lancement et arrêt (le pas y repart de 0) ; publié seulement s'il n'est pas nul |
| partie, parties | entiers | facultatifs (`0`, `1`) | (0.18.0) état découpé : un état qui ne tient pas dans `TAILLE_MAX_DATAGRAMME` part en `parties` datagrammes de même pas et de même en-tête, chacun avec une partie des navires, dans leur ordre (`partie` de 0 à `parties` − 1 ; `partie` ≥ `parties` : trame refusée) ; le client réunit les parties d'un même (`exercice`, `pas`) et ne publie l'état qu'une fois toutes reçues ; une partie d'un pas plus ancien que le dernier publié est écartée, des parties incomplètes d'un pas dépassé sont abandonnées. Un état qui tient dans un datagramme part sans ces champs (trames de la 0.17.0 inchangées) |
| portes_fermees | tableau de chaînes | facultatif (`[]`) | (0.29.0) même liste que `monde.portes_fermees`, de la même fonction du serveur (`portes_fermees_cabine`), pour la fenêtre `tout_en_un` et le mode labo, qui ne reçoivent que ce flux ; absent quand il n'y en a aucune |
| soleil | objet `{hauteur, azimut}` ou null | facultatif (`null`) | (0.11.0) hauteur (géométrique) et azimut vrais du soleil au centre de la zone, rad, à `DECIMALES_SOLEIL` décimales : date de début de l'exercice plus l'heure de simulation (algorithme de la NOAA) ; éclairage des vues |
| lune | objet `{hauteur, azimut, fraction, croissante}` ou null | facultatif (`null`) | (0.22.0, J12) Lune au centre de la zone à l'heure de l'exercice, calée sur la marée réglée dans un monde à marée (`position_lune_maree`) : hauteur topocentrique et azimut vrais (rad, `DECIMALES_SOLEIL`), fraction éclairée du disque (0 à 1, au millième), lune croissante (booléen, défaut vrai) ; formules de faible précision de l'*Astronomical Almanac* (`pytheas/commun/lune.py`) ; aussi dans `monde` et `instruments` |

Ordre des états (client) : dans un même exercice (`exercice`), un état dont le `pas` est inférieur au dernier
accepté est un datagramme déréglé, écarté ; un pas égal est normal en pause. 0.15.2 : un état d'un exercice plus
récent est accepté quel que soit son pas (le pas repart de 0 à chaque préparation, lancement ou arrêt), un état d'un
exercice plus ancien (datagramme en retard sur l'arrêt ou le lancement) est écarté. Jusqu'à la 0.15.1, le client
n'écartait que sur le pas : après une pause, Arrêter puis Lancer, il écartait tous les états du nouvel exercice tant
que leur pas n'avait pas rejoint celui de l'arrêt (cabines figées sur la pause, « Aucun état depuis N s »).

Navire à deux lignes d'arbres nommées et un propulseur d'étrave (0.5.0), champs ajoutés à chaque navire :

```
{..., "regime_ordonne": 1.25, "regimes": [2.0, 0.5], "regimes_ordonnes": [2.0, 0.5], "propulseurs": [{"nom": "etrave", "ordre": -0.6, "reel": -0.25, "poussee": -1562.5}], "alertes": []}
```

Navire à deux lignes à pas variable, deux safrans séparés et trois propulseurs (0.6.0), champs ajoutés à chaque
navire (ligne tribord en drapeau) :

```
{..., "barre_ordonnee": 0.075, "barres": [0.07, 0.05], "barres_ordonnees": [0.1, 0.05], "regime_ordonne": 1.25, "regimes": [2.5, 0.0], "regimes_ordonnes": [2.5, 0.0], "pas_ordonnes": [0.75, 0.75], "pas": [0.72, 0.75], "drapeaux": [false, true], "puissances": [9500.0, 0.0], "propulseurs": [...], "alertes": []}
```

Navire réversible à air de lancement (0.7.0, KVLCC2 en inversion), champs ajoutés à chaque navire :

```
{..., "regime_ordonne": -0.6333, "regimes": [0.21], "pression_air": 2833000.0, "compresseurs_air": false, "alarmes_machine": [], "alertes": []}
```

Navire en 4DDL (0.9.0, ferry d'Hiroshima en giration sur tribord), champs ajoutés à chaque navire :

```
{..., "v_avant": 0.5044, "v_arriere": -2.7208, "gite": -0.06298, "p": -0.000714, "barre_ordonnee": 0.6109, ...}
```

Navire en petits fonds (0.10.0, KVLCC2 dans le chenal dragué de la zone d'essai), champs ajoutés à chaque navire :

```
{..., "regimes": [0.599], "sonde": 30.0, "hsq": 8.68, "squat": 0.52, "alertes": []}
```

Navire à pas variable, machine à modes, en mode combiné (0.7.0), champs ajoutés ou complétés :

```
{..., "regimes_ordonnes": [2.0154, 2.0154], "regimes": [1.98, 2.01], "pas_ordonnes": [-0.62, -0.62], "pas": [-0.4, -0.41], "leviers": [-0.6, -0.6], "modes": ["combine", "combine"], "alertes": []}
```

Chaque navire :

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| nom | chaîne | obligatoire | |
| n, e | nombres ou null | obligatoires | m, plan de calcul |
| lat, lon | nombres ou null | obligatoires | degrés WGS84 |
| cap_grille, cap_vrai | nombres ou null | obligatoires | rad, [0, 2π[ ; cap vrai = cap grille + γ (convergence des méridiens) |
| u, v, r | nombres ou null | obligatoires | vitesses fond, repère navire : m/s, m/s, rad/s (r > 0 : abattée sur tribord) |
| vitesse_fond | nombre ou null | obligatoire | m/s |
| route_fond | nombre ou null | obligatoire | rad, vraie ; `null` sous `VITESSE_ROUTE_MIN` |
| vitesse_surface | nombre ou null | obligatoire | m/s, norme de la vitesse relative à l'eau (u_r, v_r) |
| u_eau | nombre ou null | facultatif | m/s, vitesse longitudinale relative à l'eau (u_r), > 0 en avant |
| maree, visibilite | nombres ou null | facultatifs (`null`) | (0.31.0) mêmes valeurs que `monde.navires[].maree` et `visibilite`, de la même fonction du serveur (`champs_locaux_monde`), au même pas : hauteur de la marée au navire au-dessus du ZH de référence de la zone (m, au centimètre ; marée variable seulement, `null` : marée fixe du message `zone`) et visibilité locale (m ; seulement quand une zone de l'instructeur la change, `null` : celle de `environnement`) ; pour la vue 3D de la fenêtre `tout_en_un` et du mode labo, qui ne reçoivent que ce flux ; un poste antérieur les ignore |
| ciel | tableau de 4 nombres ou null | facultatif (`null`) | orientation du ciel étoilé vue du navire, à l'heure de l'exercice (changement d'heure compris) : quaternion unitaire (x, y, z, w), à 6 décimales, qui tourne une direction du repère équatorial J2000 (x vers l'équinoxe, z vers le pôle Nord céleste) en direction locale (Est, Nord vrai, haut) : temps sidéral local et précession (`pytheas/commun/etoiles.py`) ; absent pour un PNJ cinématique et pour un exercice sans date ; la vue 3D oriente sa voûte sans calcul d'astronomie et ne montre aucune étoile sans lui ; aussi dans `monde.navires[]` |
| v_avant, v_arriere | nombres ou null | facultatifs (`null`) | m/s, vitesses fond transversales (0.4.0), voir ci-dessous |
| gite | nombre ou null | facultatif (`0.0`) | (0.9.0) rad, gîte φ, > 0 sur tribord ; publiée pour un navire en 4DDL (roulis couplé) seulement ; (0.18.0) et pour tout PNJ (roulis illustratif, avec `p`) |
| tangage, pilonnement | nombres ou null | facultatifs (`0.0`) | (0.18.0) PNJ cinématique : tangage (rad, > 0 l'avant se lève) et pilonnement (m, > 0 vers le haut) illustratifs, pseudo-aléatoires selon le vent (vue 3D) ; publiés seulement s'ils ne sont pas nuls. Un PNJ publie aussi `barre_ordonnee` et `regime_ordonne` nuls, `barres` et `regimes` vides (ni barre ni hélice) |
| p | nombre ou null | facultatif (`0.0`) | (0.9.0) rad/s, vitesse de roulis, > 0 quand la gîte augmente sur tribord ; même navire |
| barre_ordonnee | nombre ou null | obligatoire | rad ; navire à safrans nommés : moyenne des barres ordonnées de ses safrans |
| barres | tableau de (nombre ou null) | obligatoire | rad, barre réelle de chaque safran |
| barres_ordonnees | tableau de (nombre ou null) | facultatif (`barre_ordonnee` répétée autant de fois que `barres` a d'éléments) | (0.6.0) rad, barre ordonnée de chaque safran, dans l'ordre de `barres` (et de `safrans` du message `navires`) ; publié pour un navire à safrans nommés |
| regime_ordonne | nombre ou null | obligatoire | tr/s ; navire à hélices nommées : moyenne des régimes ordonnés de ses lignes d'arbres |
| regimes | tableau de (nombre ou null) | obligatoire | tr/s, régime réel de chaque hélice ; (0.7.0) signé, > 0 en avant, < 0 en arrière ; celui de la machine dynamique, qui suit la consigne (plus de régime instantané) |
| regimes_ordonnes | tableau de (nombre ou null) | facultatif (`regime_ordonne` répété autant de fois que `regimes` a d'éléments) | (0.5.0) tr/s, régime ordonné de chaque hélice, dans l'ordre de `regimes` (et de `helices` du message `navires`) ; publié pour un navire à hélices nommées ; à pas variable (0.6.0) : régime constant de la ligne embrayée, 0 pour une ligne en drapeau ; (0.7.0) consigne de régime de la machine : l'ordre (pas fixe), le régime constant (mode manœuvre) ou celui du combinateur (mode combiné) |
| pas_ordonnes, pas | tableaux de (nombre ou null) | facultatifs (`[]`) | (0.6.0) navire à pas variable, par hélice dans l'ordre de `regimes` : pas ordonné et pas réel, fractions de `P_D_max` (le pas réel est le pas effectif, réduit au besoin par le limiteur de charge de la machine) ; (0.7.0) négatifs en pas inversé ; machine à modes : le pas ordonné est la consigne de pas de la machine (tirée du levier par le mode manœuvre ou par le combinateur), le levier étant publié dans `leviers` |
| drapeaux | tableau de booléens | facultatif (`[]`) | (0.6.0) navire à pas variable, par hélice dans l'ordre de `regimes` : `true` pour une ligne débrayée, hélice en drapeau (ordre `drapeau_<nom>`) |
| puissances | tableau de (nombre ou null) | facultatif (`[]`) | (0.6.0) navire à pas variable ; (0.26.0) aussi à pas fixe à machine dynamique dont la puissance maximale de ligne est connue (deux-temps), par hélice dans l'ordre de `regimes` : kW, puissance absorbée par l'hélice (2π·n·Q) ; absent si le modèle ne la calcule pas |
| propulseurs | tableau d'objets `{nom, ordre, reel, poussee}` | facultatif (`[]`) | (0.5.0) propulseurs latéraux, dans l'ordre de `propulseurs` du message `navires` : `nom` (chaîne, obligatoire) ; `ordre` (nombre ou null, obligatoire) : ordre en cours, de −1 à +1 ; `reel` (nombre ou null, obligatoire) : ordre réel, qui suit l'ordre avec la montée de la poussée ; `poussee` (nombre ou null, facultatif, `null` : non publiée par un serveur antérieur, ou calcul divergent) : (0.25.0) N, effort latéral réel du propulseur dans le repère navire (> 0 vers tribord), celui que le modèle physique applique au navire : poussée selon l'ordre réel, réduite par l'efficacité selon la vitesse du navire ; nulle propulseur arrêté ; sans puissance (`navires[].propulseurs_mode_requis`), elle retombe à zéro avec `reel` |
| leviers | tableau de (nombre ou null) | facultatif (`[]`) | (0.7.0) navire à pas variable à machine à modes, par ligne dans l'ordre des lignes qui ont un mode (`mode_<nom>` parmi les commandes, ordre de `helices`) : position du levier (ordre `pas_<nom>`), de −1 à +1 |
| modes | tableau de chaînes | facultatif (`[]`) | (0.7.0) même navire, mêmes lignes : mode en vigueur, parmi `MODES_PAS_VARIABLE` (`"combine"`, `"manoeuvre"`) ; un autre mode est lu tel quel |
| pression_air | nombre ou null | facultatif (`null`) | (0.7.0) Pa, pression des bouteilles d'air de lancement ; `null` : pas d'air de lancement modélisé (`navires.air_lancement` null) |
| compresseurs_air | booléen | facultatif (`false`) | (0.7.0) compresseurs d'air de lancement en marche |
| alarmes_machine | tableau de chaînes | facultatif (`[]`) | (0.7.0) alarmes de la machine en cours, parmi `ALARMES_MACHINE` (`"air_bas"` : pression d'air sous `pression_alarme` ; `"lancement_refuse"` : lancement refusé, pression sous `pression_min`, ou échoué) ; une autre alarme est lue telle quelle ; vide en temps normal |
| sonde | nombre ou null | facultatif (`null`) | (0.10.0 à 0.15.0) m, hauteur d'eau au milieu du navire (sonde + marée ; marée nulle en 0.10.0), au centimètre ; absent dans une zone sans bathymétrie ni profondeur ; 0.13.2 : publié à toute profondeur dès que la zone a des fonds ; **plus publié depuis la 0.15.1** (lu encore) |
| hsq | nombre ou null | facultatif (`null`) | (0.10.0) m, hauteur sous quille : plus petite hauteur d'eau aux cinq points de carène (avant, milieu, arrière, flancs) moins le tirant d'eau du navire et le squat ; négative : navire échoué (alerte `echouage`) ; au centimètre ; absent dans une zone sans fonds (comme `sonde`) |
| squat | nombre ou null | facultatif (`null`) | (0.10.0 à 0.15.0) m, enfoncement de squat (Barrass), au centimètre ; absent dans une zone sans fonds et quand il est nul à cette précision ; **plus publié depuis la 0.15.1** (lu encore) |
| sondes | tableau de (nombre ou null) | facultatif (`[]`) | (0.15.1, sondeur à deux transducteurs, « on joue le vrai ») m, au centimètre : distance du transducteur avant, puis arrière, au fond, c'est-à-dire la profondeur sous la quille mesurée à chaque transducteur (navire.toml `[sondeur]` : `x_avant`, `x_arriere`, dans le plan diamétral, au ras de la quille) : hauteur d'eau de la zone au transducteur (moins l'enfoncement du navire en eau moins dense que celle de la zone) moins le tirant d'eau et le squat ; négative sur un fond plus haut que la quille ; `null` si elle n'est pas finie ; publié comme `hsq` (zone qui a des fonds). Le poste en tire l'affichage sous la surface en y ajoutant le tirant d'eau mesuré (`navires[].tirants`) |
| alertes | tableau de chaînes | obligatoire | parmi `ALERTES` ; vide en temps normal |
| fige | objet `{cause, objet}` ou null | facultatif (`null`) | (J6a) navire figé par un contact (docs/10 § 5.10) : `cause` (chaîne, l'une de `CAUSES_FIGEAGE` : `echouage`, `abordage`, `defense` (défense chargée au-delà de son énergie nominale), `ouvrage` (ouvrage sans défense heurté) ; une autre cause est lue telle quelle), `objet` (chaîne : navire, défense ou ouvrage touché) ; publié seulement pour un navire figé, qui garde sa position et son cap, vitesses nulles, ordres refusés, jusqu'à sa libération par l'instructeur |
| en_service | entier ou null | facultatif (`null`) | (J6a à 0.15.0) nombre de propulseurs d'étrave en service (commande commune `propulseurs_en_service`) ; publié pour un navire à deux propulseurs ou plus seulement (tous en service tant qu'aucun ordre n'a été donné) ; **remplacé par `choisis` en 0.15.1** (lu encore) |
| choisis | entier ou null | facultatif (`null`) | (0.15.1) propulseurs d'étrave en service, masque de `propulseurs_choisis` (bit i : propulseur i de `navires[].propulseurs`) ; tous tant qu'aucun choix n'a été donné (0.15.2 : aucun au départ pour un navire à `navires[].propulseurs_mode_requis`) ; publié pour un navire à deux propulseurs ou plus seulement (12 octets au plus, « ,"choisis":7 ») |
| feux | entier | facultatif (`0`) | (J7) feux de navigation allumés : le bit i (valeur 2^i) vaut 1 quand le feu i de `navires[].feux` est allumé ; publié seulement quand il n'est pas nul (12 octets au plus, « ,"feux":8191 ») |
| marques | chaîne de 0 à `MARQUES_MAX` lettres parmi `LETTRES_MARQUES` | facultatif (`""`) | (0.15.1) marques de jour hissées, de haut en bas (message `marques`) ; publié seulement quand il y en a (17 octets au plus, « ,"marques":"BLBV" ») ; (0.18.0) d'un PNJ : tenues par le serveur (échoué : trois boules ; non maître de sa manœuvre : deux boules) |
| route | objet `{point, phase}` ou null | facultatif (`null`) | (0.18.0) PNJ qui suit une route : `point` (entier) : indice du point visé ; `phase` (l'une de `PHASES_ROUTE` : `depart` attente de l'heure de départ, `route` en route, `attente` arrêt à un point, `fin` route finie ; (27/11/2026) `arret` arrêté par une vitesse de segment nulle, en route ou après le dernier point d'une route qui continue, point visé inchangé) ; absent sans route (36 octets au plus) ; publié dans `etat` seulement (vérité) |
| statut | chaîne | facultatif (`""`) | (0.26.0) navire de trafic : statut de navigation en vigueur, l'une de `STATUTS_TRAFIC` (celui qu'il a reçu, sinon le statut par défaut ; figé par un contact : `echoue` ou `non_maitre`) ; feux, marques et état de navigation AIS en découlent ; `""` pour un navire de cabine. Vérité : publié dans `etat` seulement |

- Le client écarte un état dont le pas est inférieur au dernier reçu (datagrammes déréglés) ; un pas égal est normal
  en pause.
- `v_avant`, `v_arriere` : vitesse fond transversale (repère navire, > 0 vers tribord) aux perpendiculaires avant et
  arrière, à ±Lpp/2 du milieu : v_avant = v + r·Lpp/2, v_arriere = v − r·Lpp/2.
- Si le calcul diverge, un nombre non fini de l'état d'un navire (position, cap, vitesse, barre, régime…) est publié
  `null`, et l'état part quand même : la trame est valide, et un poste peut écarter cet état et le signaler comme
  illisible.
- `environnement` : vent et courant effectifs au pas publié (la vitesse surface est calculée avec eux) ; après un
  réglage, ils vont de leur valeur vers la cible en 60 s de temps simulé (0.6.0, § 8). Un réglage accepté en pause
  ne fait rien bouger avant la reprise (il est accepté au début du pas suivant) ; l'accusé rend la cible aussitôt.
- `regimes_ordonnes`, `propulseurs` (0.5.0) : le serveur ne publie `regimes_ordonnes` que pour un navire à hélices
  nommées, et `propulseurs` que pour un navire qui en a ; un navire sans hélice nommée ni propulseur publie
  exactement l'état de la 0.4.0. La forme canonique les complète toujours de leur défaut.
- `sonde`, `hsq`, `squat` (0.10.0) : publiés seulement pour un navire dans une zone qui a une profondeur ou une
  bathymétrie (hauteurs d'eau finies) ; un navire dans une zone sans fond publie exactement l'état de la 0.9.0.
  Jusqu'à la 0.13.1, ils n'étaient publiés que sous quatre tirants d'eau (h/T < 4) ; 0.13.2 (décision d'ETDEL, pour le
  sondeur des cabines, J7) : à toute profondeur, calcul inchangé (squat de Barrass compris). Le
  squat est une grandeur calculée (formule de Barrass), sans pilonnement réel avant J13 ; un navire échoué (`hsq` < 0,
  alerte `echouage`) n'est pas arrêté physiquement avant le modèle de contact (J7). La forme canonique les complète de
  leur défaut `null`. 0.15.1 (« on joue le vrai » : aucune vérité affichée en cabine, le sondeur ne mesure que sous
  ses transducteurs) : `sonde` et `squat` ne sont plus publiés, `sondes` (avant, arrière) l'est dans les mêmes
  conditions que `hsq`, gardée pour l'alerte `echouage` et le poste instructeur.
- `gite`, `p` (0.9.0) : publiés seulement pour un navire intégré en 4DDL (navire.toml `[roulis] ddl = 4` : KVLCC2,
  ferry d'Hiroshima, E-Flexer) ; un navire en 3DDL publie exactement l'état de la 0.8.0. La forme canonique les
  complète toujours de leur défaut 0.0. En 4DDL, `u`, `v`, `r`, `v_avant`, `v_arriere` et `vitesse_surface` sont
  exprimés dans le repère navire horizontal (qui suit le cap, pas la gîte), celui du modèle de manœuvre à 4DDL.
- `barres_ordonnees`, `pas_ordonnes`, `pas`, `drapeaux`, `puissances` (0.6.0) : le serveur ne publie
  `barres_ordonnees` que pour un navire à safrans nommés, les quatre autres que pour un navire à pas variable
  (`puissances` seulement si le modèle physique la calcule ; 0.26.0 : aussi pour un pas fixe, voir le tableau) ; un navire à pas fixe sans safran nommé publie exactement
  l'état de la 0.5.0. La forme canonique les complète toujours de leur défaut.
- `leviers`, `modes`, `pression_air`, `compresseurs_air`, `alarmes_machine` (0.7.0) : le serveur ne publie `leviers`
  et `modes` que pour un navire à pas variable dont la machine a des modes, `pression_air`, `compresseurs_air` et
  `alarmes_machine` que pour un navire à air de lancement ; un navire en
  marche avant garde l'état de la 0.6.0 aux champs ajoutés près (les régimes réels suivent maintenant la dynamique de
  la machine). La forme canonique les complète toujours de leur défaut.

Champs ajoutés en 0.16.0 :

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| declenche | booléen | facultatif (`true`) | (0.16.0) faux : exercice lancé en pause, temps pas encore déclenché ; publié seulement faux |
| eclairage | objet `{decalage, transition, changement}` | facultatif (`decalage` 0, `transition` `TRANSITION_ECLAIRAGE_DEFAUT`, `changement` 0) | (0.16.0) heure d'éclairage = heure de l'exercice + `decalage` (s) ; `transition` (s, ≥ 0) : durée du fondu dans les vues ; `changement` (entier) : numéro du dernier réglage de l'instructeur (une vue fond l'éclairage quand il change) ; publié seulement après un premier réglage |

0.16.0 : `soleil` est calculé à l'**heure d'éclairage** (début de l'exercice + `heure` + `eclairage.decalage`). Le
message `etat` (vérité complète) ne va plus qu'au poste instructeur et aux fenêtres `tout_en_un` (outil d'essai) ; un
serveur lancé en mode labo (`--labo`) l'envoie à toutes les fenêtres de cabine, comme jusqu'à la 0.15.2.

### monde (serveur → fenêtres de vue, 0.16.0)

```json
{"type": "monde", "pas": 1500, "heure": 30.0, "pause": false, "navires": [{"nom": "eflexer", "n": -5980.67, "e": -7499.98, "cap_grille": 0.01834, "cap_vrai": 0.01713, "u": 4.038, "v": -0.078, "r": 0.001126, "gite": 0.00123, "p": 0.0, "vitesse_surface": 4.038, "regimes": [2.0, 2.0], "pas": [0.5, 0.5], "feux": 7}], "environnement": {...}, "soleil": {"hauteur": 1.0, "azimut": 3.0}}
```

Fenêtres de vue (`FENETRES_MONDE` : `vue3d`, `vue_conning`) : ce qui se voit du monde, rien de ce que lisent les
instruments ni l'état des commandes. Nombres arrondis à la précision de l'affichage (positions au centimètre, angles
au 1/100 000 de rad, vitesses au mm/s, giration au µrad/s, régimes et pas au millième).

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| pas, heure, pause | comme `etat` | obligatoires | |
| exercice, declenche, environnement, soleil, eclairage, lune | comme `etat` | facultatifs (mêmes défauts) | (`lune` : 0.22.0) |
| partie, parties | comme `etat` | facultatifs (`0`, `1`) | (0.18.0) découpage d'un monde trop grand pour un datagramme, même règle que `etat` |
| navires | tableau d'objets | obligatoire | tous les navires : `nom` (chaîne) ; `n`, `e`, `cap_grille`, `cap_vrai`, `u`, `v`, `r` (nombres ou null, obligatoires, mêmes sens que `etat`) ; `gite`, `p` (défaut 0, navire en 4DDL ou PNJ) ; (0.18.0) `tangage`, `pilonnement` (défaut 0, PNJ) ; `vitesse_surface` (défaut 0) ; `regimes`, `pas` (tableaux de nombres ou null, défaut `[]` : régimes et pas réels, remous) ; `feux` (entier, défaut 0), `marques` (défaut `""`) ; (0.22.0) `maree` (nombre ou null, défaut null : marée fixe du message `zone`) : hauteur de la marée au navire au-dessus du zéro hydrographique de référence de la zone (m, au centimètre ; niveau de la mer de la vue 3D, décor à la bonne hauteur relative) ; `visibilite` (nombre ou null, défaut null : celle de `environnement`) : visibilité locale au navire, quand une zone de l'instructeur la change (brume à la position de la caméra) ; `ciel` (comme `etat`) |
| portes_fermees | tableau de chaînes | facultatif (`[]`) | (0.29.0) id triés des portes d'écluse **visibles en cabine** (clé `cabine` de leur entrée de `plans_eau.json`) et **fermées** (état effectif) ; absent quand il n'y en a aucune ; la cabine en déduit les feux des mâts ; ni segment ni drapeau de forçage (la vérité reste au poste instructeur) |

### instruments (serveur → fenêtres d'instruments et de commande, 0.16.0)

```json
{"type": "instruments", "pas": 1500, "heure": 30.0, "pause": false, "navire": {"nom": "eflexer", "barre_ordonnee": 0.0, "barres": [0.0, 0.0], "regime_ordonne": 2.0, "regimes": [2.0, 2.0], "alertes": [], "afficheurs_allumes": ["gyro/conning@GROS-PC#2"], "ais": {"en_service": true, "statut": 0}}, "soleil": {...}}
```

Fenêtres de cabine autres que les vues (conning, onglets, instruments, ECDIS provisoire) et `vue_conning` : le seul
navire de la cabine, **sans aucune grandeur mesurée** (position, cap, vitesses, giration, gîte, sondes) : celles-ci
arrivent par les datagrammes NMEA des instruments en service (ci-dessous). Pas de message tant que la fenêtre n'a pas
de navire.

| Champ | Type | Présence (défaut) | Sens |
|---|---|---|---|
| pas, heure, pause | comme `etat` | obligatoires | |
| exercice, declenche, soleil, lune | comme `etat` | facultatifs (mêmes défauts) | `soleil` : à l'heure d'éclairage (le jour et la nuit se voient de la passerelle) ; `lune` : 0.22.0 |
| navire | objet | obligatoire | `nom` ; les champs d'état des commandes de `etat.navires[]` (`CHAMPS_ETAT_COMMANDES` : barres ordonnées et réelles, régimes, pas, leviers, modes, propulseurs, puissances, drapeaux, air, alarmes machine, alertes, fige, choisis, feux, marques ; mêmes types, présences et défauts) ; `instruments` (tableau de chaînes, défaut `INSTRUMENTS`) : instruments en service (0.31.0 : capteurs, `gps1`…) ; (0.31.0) `afficheurs_allumes` (tableau de chaînes « instrument/copie », instrument : code d'afficheur de `AFFICHEURS`, défaut `[]` : tous éteints) ; `ais` (objet `{en_service: booléen, défaut vrai ; statut: entier, défaut 0}`, défaut en service, statut 0 ; (0.20.0) données de voyage `destination` (chaîne, défaut `""`), `tirant` (nombre ≥ 0, défaut 0), `eta` (chaîne, défaut `""`), `personnes` (entier, défaut 0), publiées seulement si elles ont été réglées) |

### Datagrammes NMEA (serveur → fenêtres d'instruments, 0.16.0)

Les capteurs du serveur (`pytheas/serveur/capteurs/`) mesurent, pour chaque navire, ce que mesurerait chaque
instrument en service (valeurs publiées, sans bruit ni panne avant J16), et le serveur émet les phrases NMEA 0183
correspondantes (`pytheas/commun/nmea.py`, note `docs/recherches/j9a_capteurs_nmea.md`) au format **IEC 61162-450**
(éd. 2, 2018) : un datagramme commence par l'en-tête `UdPbC` suivi d'un octet nul, puis chaque phrase est précédée de
son bloc d'étiquette `\s:<source>,n:<ligne>*hh\` (source : talker et numéro, `GP0001` et `GP0002` GPS 1 et 2,
`HE0001` et `HE0002` gyrocompas 1 et 2 (0.31.0 ; mêmes phrases, chaque capteur n'émet que s'il est en service),
`HC0001` compas magnétique, `VD0001` loch, `SD0001` et `SD0002` sondeur avant et arrière, `WI0001` anémomètre,
`II0001` barre et clinomètre, `AI0001` AIS ; `n` de 1 à 999, cyclique ; `g:` pour un message AIS en plusieurs phrases)
et suivie de CR LF. Phrases : GGA, RMC, VTG, ZDA (1 Hz) ; HDT, ROT (10 Hz) ; HDG (10 Hz) ; VBW (2 Hz) ; DPT, DBT
(1 Hz) ; MWV R et T (2 Hz), MWD (1 Hz) ; RSA (10 Hz), XDR (5 Hz) ; AIS : !AIVDO (navire propre), !AIVDM (autres
navires dont le transpondeur est en service), pour un navire dont l'instrument `ais` est en service seulement. Les
datagrammes d'une publication sont les mêmes pour toutes les fenêtres du navire et pour l'adresse de sa cabine (`n`
sans saut). Les périodes, AIS compris, se comptent en temps simulé (pas de simulation) : une publication porte une
fois chaque phrase due depuis la précédente, avec la mesure de son pas ; en pause, aucune phrase ne part. Une phrase
ne sort pas plus souvent qu'une publication (`periode_etats` s d'horloge, soit 2 s simulées à ×20) ; un afficheur
éteint ne coupe pas le NMEA. Ce ne sont pas des trames JSON : elles ne
sont pas lues par `lire_message` ; Phileas les lit (`Phileas/reseau/nmea.gd`) et remplit les mesures de ses
instruments. Le même NMEA part de chaque cabine vers l'adresse de la cabine (section `[nmea]` de config_locale.toml :
port 10110 + n − 1 pour la cabine n, format 450 ou brut, multidiffusion 239.192.0.n), pour OpenCPN
(installation/NOTICE_OPENCPN.md). La forme 0183 brute, sans source, ne porte ni `SD0002`, ni `GP0002`, ni `HE0002`
(GPS 1, GYRO 1 et le transducteur avant seuls) ; un lecteur lit une phrase sans source comme celle du capteur 1.
Clés des mesures lues : noms de `INSTRUMENTS` (`gps1`, `gps2`, `gyro1`, `gyro2`…), trames d'exemple communes dans
`pytheas/commun/exemples_nmea/` (`gps2_450`, `gyro2_450` : GPS 2 et GYRO 2).

### prediction (retiré en 0.7.0)

Le message UDP `prediction` (prédiction de manœuvre du navire joué, calculée par simulation accélérée dans un
processus ouvrier du serveur lancé avec `--horizon-prediction`, de la 0.4.0 à la 0.6.0) est retiré en 0.7.0, avec
l'option, le champ `bienvenue.prediction` et les constantes `HORIZON_PREDICTION_DEFAUT`, `ECHANTILLON_PREDICTION` et
`PERIODE_PREDICTION` (décision d'ETDEL du 27/10/2026). Reçu d'un ancien serveur, c'est un type inconnu : la trame est
refusée et le datagramme ignoré (§ 10). Le prédicteur ECDIS (arc à vitesse et taux de giration constants) est tracé
par le poste à partir de `u`, `v`, `r` et du cap de l'état.

### vidéo radar (processus radar → client radar)

(J20, 0.39.0) Vidéo brute du radar d'une fenêtre radar, calculée depuis l'antenne (§ 6.3 des consignes), en UDP vers
l'adresse de sa session TCP et le `port_video` de son message `radar` (47302 par défaut, `PORT_VIDEO_DEFAUT`), hors
abonnement : un rayon par
datagramme de 1 072 octets (sous 1 400 : pas de fragmentation ; un rayon perdu reste celui du tour précédent chez le
client), binaire petit-boutiste, codé et décodé par `pytheas/serveur/capteurs/radar/video.py` (`coder`, `decoder`).
8 bits par case : 0,88 Mo/s par radar à 24 tr/min (réseau filaire). Cases de l'antenne vers la portée ; valeur d'une
case en dB au-dessus du bruit = `zero + code × pas_db` (vidéo brute, avant gain, STC et FTC, faits par le client).

| Octets | Type | Champ | Contenu |
|---|---|---|---|
| 0–3 | 4 car. | magique | `PYRV` |
| 4 | u8 | version | 1 |
| 5 | u8 | bits | bits par case (8) |
| 6 | u8 | radar | émetteur-récepteur calculé : 0 TX A, 1 TX B |
| 7 | u8 | accord | indicateur d'accord, 0 à 255 = round(255 × puissance reçue relative à l'accord parfait) ; 255 : accordé |
| 8–11 | u32 | balayage | numéro du tour d'antenne depuis le début de l'exercice |
| 12–15 | u32 | pas | numéro du pas de l'instantané du calcul |
| 16–23 | f64 | heure | heure de simulation de cet instantané (s) |
| 24–25 | u16 | gisement | premier gisement, en 1/2 048 de tour depuis l'avant, sens horaire |
| 26–27 | u16 | rayons | nombre de rayons du datagramme (1) |
| 28–31 | f32 | cap | cap vrai du navire à cet instantané (rad, [0, 2π[) |
| 32–35 | f32 | portée | bord extérieur de la dernière case (m) |
| 36–37 | u16 | cases | cases par rayon (1 024) |
| 38–39 | u16 | impulsion | durée d'impulsion (ns) |
| 40–43 | f32 | zéro | dB au-dessus du bruit du code 0 (−10) |
| 44–47 | f32 | pas_db | dB par code (0,375) |
| 48– | u8 × n | cases | rayons × cases |

## 8. Environnement : réglages, marée, courants, zones et rafales

- Vent et courant **réglés** sont uniformes dans toute la zone (cahier § 11.1, jalon J1b) ; après un réglage, ils vont
  vers leur cible en 60 s de temps simulé, puis restent constants jusqu'au réglage suivant.
- **J12 (0.22.0)** : le serveur y ajoute l'environnement réel de la zone (`pytheas/serveur/environnement/champs.py`) :
  **marée** prédite à la date de l'exercice (constantes harmoniques des marégraphes, interpolées entre les ports ;
  hauteurs d'eau, sondeurs et décor 3D la suivent), **courant de marée** (atlas du SHOM) ajouté au courant réglé,
  **zones de l'instructeur** (message `zones`) qui remplacent dans leur polygone le vent, le courant réglé, la
  visibilité ou le facteur de rafale, et **rafales** (facteur réglé : spectres NPD et Kaimal, phases tirées de la
  graine de chaque navire, fonction du temps : rejeu au bit près). Rien de cela ne part vers les cabines autrement que
  par leurs instruments (anémomètre au vent local rafale comprise, sondeur à la hauteur d'eau réelle, loch) et par la
  vue (`monde.navires[].maree`, `visibilite`, et les mêmes dans `etat` pour la fenêtre `tout_en_un`) ; la vérité va au poste instructeur (`champs`, `marees`). Une session
  antérieure à la 0.22.0 se rejoue avec l'environnement uniforme et la marée fixe, comme alors.
- **Vent** : vitesse du vent vrai moyen à 10 m au-dessus de la mer (m/s) et direction vraie **d'où il vient** (rad ;
  3π/2 : vent d'Ouest). **Courant** : vitesse (m/s) et direction vraie **vers où il porte** (rad ; π/2 : courant
  portant à l'Est). C'est la convention marine ; le serveur en tire, pour chaque navire, des vecteurs du repère de
  calcul orientés vers où va le fluide, par la convergence des méridiens à la position du navire (cahier § 4.7 :
  ψ_g = ψ − γ).
- Bornes (bornes d'interface du protocole, pas des grandeurs physiques) : vent de 0 à `VENT_MAX` m/s, courant de 0 à
  `COURANT_MAX` m/s. Une valeur hors bornes est ramenée dans ses bornes, une direction ramenée dans [0, 2π[ ; l'accusé
  rend les valeurs retenues.
- Réglages initiaux : section `[environnement]` du scénario (calme par défaut), en vigueur dès le départ, sans
  rampe. Un réglage accepté (la cible) entre au début du pas suivant, k₀, dans le journal de l'environnement du
  monde avec le numéro de ce pas (cahier § 4.8, format inchangé).
- **Rampe** (0.6.0, choix d'ETDEL du 27/10/2026 ; `RAMPE_ENVIRONNEMENT_S` = 60.0 de `pytheas.serveur.monde`) : un
  réglage n'est plus appliqué en échelon. Le vent et le courant effectifs vont de leur valeur au pas k₀ vers la
  cible en 60 s de **temps simulé** (N = 60/`dt` pas, 3 000 au pas de 20 ms ; la même durée de simulation en pause,
  où rien ne bouge, et en accéléré), par interpolation linéaire des **vecteurs** (composantes Nord et Est vraies de
  vitesse·(cos direction, sin direction)), pas des angles : au pas k, valeur = départ + (cible − départ)·(k − k₀)/N,
  et la cible exactement à partir du pas k₀ + N. Un vent qui passe de 20 nœuds du 090 à 20 nœuds du 270 faiblit,
  tombe à zéro à mi-rampe et forcit du 270, sans passer par le Nord ni par le Sud. Une vitesse effective nulle en
  cours de rampe prend la direction de la cible ; est nulle toute vitesse effective sous `RESIDU_RAMPE` (10⁻¹²)
  fois la plus grande des vitesses de départ et de cible, résidu d'arrondi des composantes à mi-rampe d'un
  renversement exact (publiée 0, avec la direction de la cible).
- Vent et courant ont chacun leur rampe : un réglage qui laisse inchangée la cible du vent (ou du courant), par
  exemple un message qui ne porte que le courant, ne touche pas à sa rampe en cours ; un nouveau réglage pendant une
  rampe repart de la valeur effective au pas où il est accepté. Un réglage égal à la cible en vigueur ne change rien.
- Publication : l'état (`etat.environnement`, et la vitesse surface) porte les valeurs effectives au pas publié ;
  l'accusé (`accuse.environnement`) rend la cible retenue.
- Déterminisme : la rampe ne dépend que du numéro de pas, de la valeur de départ et de la cible ; le rejeu, qui
  redépose les cibles du journal avant leur pas, la retrouve au bit près, et l'instantané du monde (sauvegarde,
  retour arrière) porte les rampes en cours.
- J6a (protocole 1) : seul le poste instructeur règle l'environnement (§ 3.1) ; en préparation, son réglage devient
  l'environnement de départ (sans rampe au lancement).
- **Météo visuelle** (0.15.1) : couverture du ciel `nuages` (0 clair à 1 couvert, défaut `NUAGES_DEFAUT` 0,4) et
  intensité de la pluie `pluie` (0 aucune, 0,3 faible, 0,6 modérée, 1 forte ; défaut `PLUIE_DEFAUT` 0), réglées avec le
  vent, le courant et la visibilité (message `environnement`, section `[environnement]` du scénario : clés `nuages` et
  `pluie`, de 0 à 1), bornées à [0, 1] et arrondies au millième (`DECIMALES_METEO`) ; rampe linéaire de 60 s de temps
  simulé chacune, comme la visibilité ; journalisées (hors défaut seulement : un journal sous le temps par défaut
  garde les lignes de la 0.15.0) et rejouées. **Aucun effet physique** (rendu du ciel, de la mer et de la pluie par
  les vues) ; la pluie ne réduit pas la visibilité d'elle-même : l'instructeur règle les deux. Publiées (état, accusé,
  préparation) seulement quand elles diffèrent de leur défaut ; un lecteur rend leur défaut quand elles sont absentes.

## 9. Constantes

| Nom | Valeur | Sens |
|---|---|---|
| PROTOCOLE | 1 | version du protocole (0 jusqu'à la 0.12.0) |
| ROLES | `cabine`, `instructeur` | rôles d'une session (J6a, `ROLE_CABINE`, `ROLE_INSTRUCTEUR`) |
| FENETRES, FENETRE_DEFAUT | `tout_en_un`, `ecdis`, `conning`, `vue3d`, `radar`, `feux`, `signaux`, `vue`, `vue_conning`, `gyro`, `clinometre`, `conduite`, `mouillage`, `amarrage`, `ecran`, `fa170`, `fe700`, `rd50`, `ds80`, `gp170`, `navipilot`, `zoellner`, `nl95`, `rd33`, `indicateurs`, `mosaique` ; `tout_en_un` | rôles de la fenêtre d'une cabine (J6a ; `radar` à venir ; `feux`, `signaux`, `vue` : J7 ; `vue_conning` et instruments : 0.16.0 ; `conduite`, `mouillage`, `amarrage` (à venir), `ecran` (écran en configuration) : 0.17.0 ; `APPAREILS` et `mosaique` : 0.20.0, `rd33` : 0.21.0) |
| FENETRES_CONDUITE | `tout_en_un`, `conning`, `vue_conning`, `conduite` | fenêtres qui donnent des ordres (0.13.2 ; `vue_conning` : 0.16.0, quand elles sont aux commandes ; `conduite` : 0.17.0) ; `tout_en_un` est exclusive sur son navire |
| FENETRES_ONGLETS, SEPARATEUR_FENETRES | `conning`, `feux`, `signaux`, `vue`, `gyro`, `clinometre`, `conduite`, `mouillage`, `amarrage`, `fa170`, `fe700`, `rd50`, `ds80`, `gp170`, `navipilot`, `zoellner`, `nl95`, `rd33`, `indicateurs`, `mosaique` ; `,` | (J7) rôles qu'une fenêtre peut regrouper en onglets, et leur séparateur dans `fenetre` (instruments : 0.16.0 ; `conduite`, `mouillage`, `amarrage` : 0.17.0 ; `APPAREILS` et `mosaique` : 0.20.0, `rd33` : 0.21.0) |
| MODES_ECRAN, ACTIONS_CONFIGURATEUR | `configuration`, `simulation` ; `disposer`, `basculer`, `identifier`, `enregistrer`, `charger`, `supprimer`, `renommer`, `exporter`, `importer`, `renommer_cabine`, `supprimer_cabine`, `supprimer_ecran` (0.31.0) | (0.17.0) modes d'un écran de cabine ; actions du configurateur |
| APPLICATIONS_ECRAN, PLACES_MAX, BAS_ECRAN_DEFAUT | `vue`, `instruments`, `""` ; 16 ; 0.75 | (0.17.0) applications d'un écran annoncé ; places au plus par cabine ; m, bord bas d'un écran au-dessus du plancher par défaut (ESTIME : écran posé sur un bureau) |
| POSES_ECRAN | `debout`, `plat` | (0.18.0) pose d'un écran de cabine (`place.pose`, défaut `debout`) : debout, ou à plat sur le pupitre (jamais un écran de vue) |
| IMAGE_HAUTEUR_MIN, IMAGE_POSITIONS | 0.3 ; `centre`, `haut`, `bas` | écran de vue : plus petite hauteur d'image utile (ESTIME, part de la hauteur de l'écran) ; places de l'image |
| FENETRES_ALARMES | `alerte`, `machine`, `fige` : `tout_en_un`, `conning`, `vue_conning`, `conduite` ; `sondeur` : `tout_en_un`, `conning`, `vue_conning`, `fe700` ; `pilote` : `tout_en_un`, `conning`, `vue_conning`, `navipilot` ; `ais` : `fa170` | (0.15.2) genres des codes d'alarme et fenêtres admises à les acquitter (celles qui les affichent ; `vue_conning` : 0.16.0 ; `fe700`, `navipilot` et genre `ais` : 0.20.0) |
| ALARME_SONDEUR, ALARME_PILOTE, ALARME_PILOTE_SOURCE | `sondeur:seuil` ; `pilote:ecart_cap` ; `pilote:source` | (0.15.2) codes des alarmes du sondeur et du pilote automatique (`pilote:source` : source du cap absente) |
| ALARME_NOM_MAX, ACQUITTEMENTS_MAX | 48 ; 32 | (0.15.2) caractères au plus du nom d'une alarme ; alarmes acquittées au plus par navire |
| FENETRES_MARQUES, FENETRES_PILOTE | `tout_en_un`, `conning`, `feux`, `vue_conning`, `nl95` ; `tout_en_un`, `conning`, `vue_conning`, `navipilot` | (0.15.1) fenêtres admises pour les messages `marques` et `pilote` (`vue_conning` : 0.16.0 ; `nl95`, `navipilot` : 0.20.0) |
| LETTRES_MARQUES, MARQUES_MAX | `BLCHV` ; 4 | (0.15.1) marques de jour : boule, losange, cylindre, cône pointe en haut, cône pointe en bas ; marques au plus |
| MODES_PILOTE | `manuel`, `cap` | (0.15.1) modes du pilote automatique (pilote basique, décision d'ETDEL) |
| CHAMPS_PILOTE | `mode`, `cap`, `gain`, `contre_barre`, `limite`, `taux_max`, `ecart_alarme`, `source`, `methode`, `rayon` | (0.15.1) réglages d'un message `pilote` (`source` : 0.16.0 ; `methode`, `rayon` : 0.20.0) |
| RAFALES_MIN, RAFALES_MAX | 1.0 ; 2.0 | (0.22.0) bornes du facteur de rafale (1 : aucune rafale) |
| ZONES_MAX, ZONE_POINTS_MAX, BORDURE_ZONE_MAX, BORDURE_ZONE_DEFAUT | 16 ; 64 ; 20000.0 ; 500.0 | (0.22.0) zones d'environnement au plus, sommets au plus d'une zone, bordure de raccord la plus large (m), bordure par défaut (m, ESTIME) |
| CHAMPS_CASES_MAX, CHAMPS_PAS_MIN, PERIODE_CHAMPS | 1600 ; 500.0 ; 2.0 | (0.22.0) cases au plus de la grille du message `champs`, pas le plus fin (m), période d'envoi (s d'horloge) |
| PERIODE_EFFORTS, ECRANS_JOINTS_MAX, LONGUEUR_COPIE | 0.5 ; 8 ; 80 | (0.31.0) période du message `efforts` (s d'horloge, mode labo) ; écrans joints d'une place ; longueur de `afficheur.copie` |
| PAS_MAREES, MAREES_AVANT, MAREES_APRES, PERIODE_MAREES | 600.0 ; 21600.0 ; 64800.0 ; 600.0 | (0.22.0) message `marees` : pas des hauteurs (s), étendue avant et après l'heure de l'exercice (s), période d'envoi (s de temps de l'exercice) |
| TAILLE_MORCEAU | 45000 | (0.19.0) octets au plus d'un morceau de fichier (`fichier_morceau`) avant base64 (60 000 caractères) |
| ROLE_FICHIER_AFFICHAGE, ROLE_FICHIER_CARTE_S57 | `affichage` ; `carte_s57` | (0.19.0) rôles des fichiers publiés du paquet de la zone |
| ROLE_FICHIER_DECOR3D, ROLE_FICHIER_CARTE_TUILES | `decor3d` ; `carte_tuiles` | (0.21.0) rôles des index du décor 3D en tuiles et de la carte des cabines en tuiles |
| ROLE_FICHIER_OBJETS3D | `objets3d` | (0.25.0) rôle de l'index des constructions posées sur le terrain |
| ROLE_FICHIER_MONDE, ROLE_FICHIER_BALISAGE, ROLE_FICHIER_TUILES | `monde` ; `balisage` ; `tuiles` | (0.28.0) rôles des fichiers publiés d'une zone livrée par le projet Monde : `monde.json`, `balisage.json`, `tuiles/index.json` |
| ROLE_FICHIER_BANQUE | `banque` | (0.29.0) rôle du catalogue de la banque 3D livrée avec le monde, `banque/catalogue.json` |
| ROLE_FICHIER_MER | `mer` | (0.29.0) rôle de l'index de la mer d'un monde en pyramide, `carte/mer/index.json` (masque terre-mer et cote des fonds au pas de 25 m, par pièces) |
| ROLE_FICHIER_PLANS_EAU | `plans_eau` | (0.29.0) rôle des plans d'eau et portes d'écluse du monde, `plans_eau.json` (géométrie des portes visibles en cabine pour la vue 3D ; l'état est `monde.portes_fermees`) |
| PREFIXES_SECONDAIRES | `decor3d/`, `carte/tuiles/`, `objets3d/`, `tuiles/`, `banque/`, `remarquables/`, `carte/mer/` | (0.21.0, 0.25.0, 0.28.0, 0.29.0) dossiers du paquet dont les fichiers listés par l'empreinte se demandent par `fichier` ; `remarquables/` : modèles des remarquables d'une zone du monde, posés par les `mobilier.json` des tuiles ; `carte/mer/` : pièces de la mer d'un monde |
| NUAGES_DEFAUT, PLUIE_DEFAUT, DECIMALES_METEO | 0.4, 0.0 ; 3 | (0.15.1) météo visuelle par défaut, décimales publiées |
| FENETRES_FEUX, FENETRES_SIGNAUX, FENETRES_VUE | `tout_en_un`, `conning`, `feux`, `vue_conning`, `nl95` ; `tout_en_un`, `conning`, `signaux`, `vue_conning`, `zoellner` ; `tout_en_un`, `conning`, `vue`, `vue3d`, `vue_conning` | (J7) fenêtres admises pour les messages `feux`, `signal` et `vue` (0.15.1 : `vue3d`, son propre point de vue ; 0.16.0 : `vue_conning` ; 0.20.0 : `nl95`, `zoellner`) |
| ACTIONS_SIGNAL | `motif`, `debut`, `fin` | (J7) actions d'un signal sonore |
| MOTIF_SIGNAL_MAX, DUREE_SIGNAL_MAX, SIFFLET_TENU_MAX | 20 ; 30.0 ; 30.0 | (J7) durées d'un motif au plus ; s, durée maximale de chacune ; s, durée maximale d'un sifflet tenu sans `fin` |
| RECUL_VUE_MAX | 5.0 | m, recul relayé au plus, en valeur absolue (ESTIME) |
| POSTES_VUE | `timonerie`, `aileron_babord`, `aileron_tribord`, `arriere`, `plage_avant_babord`, `plage_avant_tribord`, `plage_arriere_babord`, `plage_arriere_tribord`, `plage_avant`, `plage_arriere` | (J7) points de vue de la vue extérieure (message `vue`) ; 0.15.1 : quatre points au bordé des plages, les deux derniers noms (0.14.0 à 0.15.0, points dans l'axe) lus encore |
| POSTES_VUE_ANCIENS | `plage_avant` → `plage_avant_tribord`, `plage_arriere` → `plage_arriere_tribord` | (0.15.1) point au bordé où le poste place un ancien nom |
| CHAMP_MIN, CHAMP_MAX | 0.0872664626, 1.5707963268 | (J7) rad, bornes du champ de vision (5° et 90°) |
| COULEURS_FEUX_NAVIRE | `blanc`, `rouge`, `vert`, `projecteur` | (J7) couleurs des feux de navigation d'un navire |
| ETATS_EXERCICE | `preparation`, `en_cours` | état de l'exercice (`salle.etat`, J6a) |
| ACTIONS_EXERCICE, ACTIONS_SCENARIO | `lancer`, `arreter`, `declencher` ; `charger`, `enregistrer`, `supprimer` (0.31.0) | actions de l'instructeur (J6a ; `declencher` : 0.16.0) |
| CAUSES_FIGEAGE | `echouage`, `abordage`, `defense`, `ouvrage` | causes du figeage d'un navire (`etat.navires[].fige.cause`, J6a) |
| COMMANDE_EN_SERVICE | `propulseurs_en_service` | commande commune des propulseurs d'étrave : nombre en service (J6a ; refusée aux cabines depuis la 0.15.1, relue au rejeu) |
| COMMANDE_CHOIX_PROPULSEURS | `propulseurs_choisis` | (0.15.1) propulseurs d'étrave en service, au choix : masque de bits |
| TYPES_INSTRUCTEUR | `simulation`, `environnement`, `preparation`, `exercice`, `liberer`, `scenario`, `arret_serveur`, `deplacer`, `eclairage`, `zones`, `configurateur`, `pnj`, `route` | messages réservés au poste instructeur (J6a ; `arret_serveur` : 0.13.2 ; `deplacer` : 0.15.2 ; `eclairage` : 0.16.0 ; `configurateur` : 0.17.0 ; `pnj`, `route` : 0.18.0 ; `zones` : 0.22.0) |
| INSTRUMENTS | `gps1`, `gps2`, `gyro1`, `gyro2`, `magnetique`, `loch`, `sondeur`, `anemometre`, `clinometre`, `ais` | (0.16.0) instruments d'un navire (tous en service par défaut) ; (0.31.0) deux GPS et deux gyros (`INSTRUMENT_GPS1`, `INSTRUMENT_GPS2`, `INSTRUMENT_GYRO1`, `INSTRUMENT_GYRO2`) |
| INSTRUMENTS_ANCIENS | `gps` : `gps1`, `gps2` ; `gyro` : `gyro1`, `gyro2` | (0.31.0) ancien nom d'instrument d'un scénario ou d'une configuration de cabine enregistrés, lu comme ses deux capteurs (`lire_instruments`) |
| AFFICHEURS, NUMEROS_CAPTEUR | `gps`, `gyro`, `magnetique`, `loch`, `sondeur`, `anemometre`, `clinometre`, `ais` ; 1, 2 | (0.31.0) codes d'afficheur (`INSTRUMENT_GPS`, `INSTRUMENT_GYRO` : sortes d'affichage, pas des capteurs) ; GPS et gyro d'une place |
| FENETRES_INSTRUMENTS, FENETRE_VUE_CONNING | `gyro`, `clinometre` ; `vue_conning` | (0.16.0) rôles de fenêtre des instruments (`gyro` : gyrocompas et compas magnétique) ; vue 3D et bande d'instruments sur un écran |
| FENETRES_RETIREES | `ais` : `fa170` ; `anemometre` : `rd33` ; `magnetique` : `gyro` ; `gps` : `gp170` ; `loch` : `ds80` ; `sondeur` : `fe700` ; `pilote` : `navipilot` | rôles de fenêtre retirés, refusés avec le rôle qui les remplace ; remplacés dans une disposition de cabine reçue ou enregistrée |
| FENETRES_COMMANDE | `tout_en_un`, `conning`, `vue_conning`, `conduite`, `navipilot` | (0.16.0) fenêtres qui peuvent prendre la commande (`conduite` : 0.17.0 ; `navipilot` : 0.20.0) ; celles qui ne conduisent pas ne prennent que les safrans (07/11/2026) |
| GROUPE_MACHINES, GROUPE_BARRE, GROUPE_PROPULSEURS, PREFIXE_GROUPE_SAFRAN | `machines`, `barre`, `propulseurs`, `safran_` | (07/11/2026) groupes d'organes d'un navire |
| GROUPE_SAFRANS | `safrans` | (07/11/2026) message `commande` : tous les safrans |
| FENETRES_VERITE, FENETRES_MONDE | `tout_en_un` ; `vue3d`, `vue_conning` | (0.16.0) fenêtres de cabine qui reçoivent `etat` (vérité) ; qui reçoivent `monde` |
| SOURCES_CAP, STATUT_AIS_MAX | `gyro1`, `gyro2`, `magnetique` ; 15 | (0.16.0) sources du cap du pilote (0.31.0 : GYRO 1, GYRO 2) ; statut de navigation AIS maximal |
| ACTION_DECLENCHER | `declencher` | (0.16.0) action du message `exercice` : déclenchement du temps |
| TRANSITION_ECLAIRAGE_DEFAUT, TRANSITION_ECLAIRAGE_MAX | 5.0 ; 60.0 | (0.16.0) s : fondu de l'heure d'éclairage dans les vues (ESTIME, choix d'affichage), borne |
| VITESSE_DEPLACEMENT_MAX | 15.433333333333334 | (0.15.2) m/s, vitesse fond au plus d'un navire déplacé par l'instructeur (30 nœuds, comme les vitesses de départ de la préparation) |
| PORT_TCP_DEFAUT, PORT_UDP_DEFAUT | 47300, 47301 | ports par défaut du serveur |
| TAILLE_MAX_LIGNE | 524288 | octets d'une ligne TCP, `"\n"` compris (65536 jusqu'à la 0.27.0) |
| TAILLE_MAX_DATAGRAMME | 8192 | octets d'un datagramme |
| PERIODE_ETATS | 0.1 | s d'horloge entre deux états (10 Hz) |
| PERIODE_ABONNEMENT, DUREE_ABONNEMENT | 1.0, 5.0 | s : renouvellement, expiration de l'abonnement UDP |
| VITESSE_ROUTE_MIN | 0.01 | m/s : en dessous, la route fond vaut `null` |
| VENT_MAX | 50.0 | m/s, vitesse maximale du vent réglé |
| VISIBILITE_DEFAUT, VISIBILITE_MIN, VISIBILITE_MAX | 18520.0, 50.0, 92600.0 | m : visibilité par défaut (10 milles), bornes du réglage (0.11.0) |
| COULEURS_FEUX | `blanc`, `rouge`, `vert`, `jaune`, `violet` | couleurs des feux du décor (0.11.0 ; `violet` 0.23.0) |
| ALTITUDE_TERRE_DEFAUT | 10.0 | m, altitude d'une terre qui n'en donne pas (0.11.0) |
| DECIMALES_SOLEIL | 4 | décimales de `etat.soleil` (rad, 0.11.0) |
| COURANT_MAX | 5.0 | m/s, vitesse maximale du courant réglé |
| ORDRE_PROPULSEUR_MAX | 1.0 | ordre d'un propulseur latéral (fraction de son régime maximal), borné à ±ORDRE_PROPULSEUR_MAX (0.5.0) |
| ORDRE_PAS_MIN, ORDRE_PAS_MAX | -1.0, 1.0 | bornes de l'ordre `pas` d'une hélice à pas variable : levier d'une machine à modes ; sinon pas ordonné (fraction de `P_D_max`), borné à [`pas_min`, ORDRE_PAS_MAX], `pas_min` dans [ORDRE_PAS_MIN, 0] (0.7.0 ; ORDRE_PAS_MIN valait 0.0 en 0.6.0) |
| MODE_COMBINE, MODE_MANOEUVRE | 0.0, 1.0 | codes de l'ordre `mode_<nom>` (0.7.0) |
| MODES_PAS_VARIABLE | `combine`, `manoeuvre` | noms des modes (`etat.modes`), dans l'ordre de leur code (0.7.0) |
| HELICE_PAS_FIXE, HELICE_PAS_VARIABLE | `FPP`, `CPP` | types d'hélice (`helices[].type` du message `navires`, 0.6.0) |
| ENTIER_MAX | 9007199254740991 | 2⁵³ − 1 : plus grand entier du protocole |
| IMBRICATION_MAX | 32 | niveaux d'objets et de tableaux d'une trame, l'objet du message compris (les messages en emploient 5 au plus ; Godot 4.7.2 refuse au-delà d'environ 1 000, Python lit jusqu'à environ 10⁴) |
| GENRES_BALISES | `laterale_babord`, `laterale_tribord`, `cardinale_nord`, `cardinale_est`, `cardinale_sud`, `cardinale_ouest`, `danger_isole`, `eaux_saines`, `speciale`, `bateau_feu` | balisage AISM, région A ; `bateau_feu` : bateau-feu ou feu flottant (S-57 LITVES, LITFLT ; 0.29.0) |
| ALERTES | `a_terre`, `hors_zone`, `echouage` | un point de la carène est dans une terre ; le milieu est hors de l'emprise ; hauteur sous quille négative (0.10.0) |
| DECIMALES_FOND | 2 | décimales de `sonde`, `hsq` et `squat` dans l'état (0.10.0) |
| PNJ, ROUTE | `pnj` ; `route` | (0.18.0) messages de l'instructeur (PNJ ajouté ou retiré ; route d'un PNJ), dans `TYPES_INSTRUCTEUR` |
| ROUTE_POINTS_MAX, ROUTE_ATTENTE_MAX | 50 ; 86400.0 | (0.18.0) points tournants au plus d'une route ; s, attente au plus à un point (un jour) |
| FINS_ROUTE, FIN_ROUTE_DEFAUT | `continuer`, `stopper`, `boucler`, `disparaitre`, `mouiller` ; `continuer` | (0.18.0) comportements en fin de route (`continuer` : cap et vitesse gardés, 0.25.0 ; `mouiller` : J14, comme `stopper` en attendant) |
| PHASES_ROUTE | `depart`, `route`, `attente`, `fin`, `arret` | (0.18.0) phases du suivi de route publiées (`etat.navires[].route.phase`) ; (27/11/2026) `arret`, posée à la publication seulement |
| ACTIONS_PNJ, LIVREE_HASARD | `ajouter`, `retirer`, `livree` ; `hasard` | (0.18.0) actions du message `pnj` (0.26.0 : `livree`, livrée changée en place) ; livrée tirée par le serveur |
| STATUTS_TRAFIC | `route`, `mouillage`, `non_maitre`, `manoeuvre_restreinte`, `tirant_eau`, `peche`, `echoue`, `a_quai` | (0.26.0) statuts de navigation d'un navire de trafic : en route au moteur (RIPAM r. 23 ; AIS 0), au mouillage (r. 30 ; AIS 1), non maître de sa manœuvre (r. 27 a ; AIS 2), à capacité de manœuvre restreinte (r. 27 b ; AIS 3), handicapé par son tirant d'eau (r. 28 ; AIS 4), en pêche (r. 26 ; AIS 7), échoué (r. 30 d ; AIS 6) ; (0.31.0) à quai (aucun feu de navigation, éclairage des ponts, aucune marque ; AIS 5), à la création seulement |
| STATUTS_POINT_ROUTE | `STATUTS_TRAFIC` sans `a_quai` | (0.31.0) statuts admis à un point de route |
| ALARMES_MACHINE | `air_bas`, `lancement_refuse` | pression d'air de lancement sous le seuil d'alarme ; lancement refusé ou échoué (0.7.0) |
| APPAREILS, FENETRE_MOSAIQUE | `fa170`, `fe700`, `rd50`, `ds80`, `gp170`, `navipilot`, `zoellner`, `nl95`, `rd33`, `indicateurs` ; `mosaique` | (0.20.0 ; `rd33` : 0.21.0 ; `indicateurs` : en cours) rôles de fenêtre des appareils réels et onglets côte à côte (§ 3.1) |
| ALARME_FOND_PERDU, ALARME_AIS_STATUT | `sondeur:fond_perdu` ; `ais:statut` | (0.20.0) codes d'alarme des appareils (message `acquitter`) |
| DESTINATION_AIS_MAX, TIRANT_AIS_MAX, PERSONNES_AIS_MAX | 20 ; 25.5 ; 8191 | (0.20.0) bornes des données de voyage AIS (ITU-R M.1371-5, message 5 ; personnes : message 8 IMO 289) |
| TABLE_AIS_6BITS | `@A…Z[\]^_ !"#$%&'()*+,-./0…9:;<=>?` | (0.20.0) caractères AIS à 6 bits (ITU-R M.1371-5, tableau 47) |
| METHODES_VIRAGE, RAYON_PILOTE_DEFAUT, RAYON_PILOTE_MIN, RAYON_PILOTE_MAX | `taux`, `rayon` ; 926.0 ; 92.6 ; 18520.0 | (0.20.0) méthode de virage du pilote ; m, rayon des virages (0,5 mille ; 0,05 à 10 milles, ESTIME) |

## 10. Bornes et contrôles du serveur

Ce que vérifie le serveur au-delà de la lecture (§ 4.2) : rôle (bonjour, § 3.1 : `refus`), poste instructeur
unique et fenêtre tout-en-un exclusive (0.13.2 : `refus` au bonjour, `erreur` au message `cabine`), rôles regroupés
(J7 : onglets seulement), droits par organe (J7 : `feux`, `signal`, `vue` : fenêtre admise, navire de la cabine ;
feux connus du navire et ramenés à 0 ou 1 ; action et motif d'un signal ; poste, azimut, site et champ d'une vue
bornés ; feux et signaux en cours d'exercice seulement ; 0.15.1 : `marques` et `pilote` : fenêtre admise, navire
de la cabine, exercice en cours, navire non figé pour le pilote ; réglages du pilote bornés, mode connu et disponible),
droits du rôle
(messages d'instructeur, ordres d'une cabine pour son seul navire, d'une fenêtre qui conduit (0.13.2), exercice en
cours, navire non figé : `erreur`),
préparation (zone et modèles connus, noms, cabines, position, départ sans contact : `erreur`), déplacement d'un
navire (0.15.2 : exercice en pause ou en préparation, navire connu, position dans l'emprise, ni à terre ni échouée,
vitesse bornée : `erreur`), PNJ et routes (0.18.0 : nom libre et bien formé, modèle et livrée connus, vitesses bornées,
position et points tournants dans l'emprise, navire sans cabine : `erreur`), acquittement d'une alarme (0.15.2 : fenêtre qui l'affiche, navire de la cabine, exercice
en cours, `ACQUITTEMENTS_MAX` : `erreur`), configurateur (0.17.0 : action connue, disposition vérifiée — places,
rôles, écrans uniques, œil devant chaque écran de vue, (0.18.0) aucun écran de vue à plat —, noms des configurations, archives : `erreur`), nom de navire et
commandes connus (`ordres`, après le
développement des ordres sans suffixe pour un navire à pièces nommées), accélération au plus 20 (`simulation`),
bornage des valeurs (`ordres` : barres, régimes, pas, drapeaux, modes, propulseurs ; `environnement`), jeton
connu
(`abonnement`). Une trame
invalide ou refusée par ces contrôles vaut `erreur` (avec l'`id` du message s'il est lisible), et la session
continue ; une ligne trop longue vaut `erreur` puis fermeture (la suite du flux ne se resynchronise pas) ; un
datagramme invalide est ignoré sans réponse.

## 11. Trames d'exemple

Dossier `pytheas/commun/exemples_protocole/` (versionné) : un fichier JSON par cas.

- **Trames valides** (`exemples_protocole/*.json`) : `{"description": "...", "trame": "<la trame exacte, en texte>",
  "lu": {forme canonique}}`.
- **Trames invalides** (`exemples_protocole/invalides/*.json`) : `{"description": "...", "trame": "...", "motif":
  "..."}` ; les deux mises en œuvre doivent les refuser (le motif décrit la règle enfreinte ; le texte exact de
  l'erreur est libre).

Chaque type de message y figure au moins une fois. Les trames tirées du serveur (état, description du navire) y ont
leurs nombres arrondis à 12 chiffres significatifs (§ 4.4). Les ajouts de la 0.5.0 ont les leurs.
`navires_bihelice` est le message `navires` du serveur pour le scénario `essai_ferry_libre` (navire
`ferry_108`), au champ inconnu `sens` près, à 12 chiffres significatifs : il est à régénérer à chaque
changement de `navires/ferry_108/navire.toml` qui touche la description du navire (dimensions,
transmetteur, hélices, propulseurs, dont `poussee_max_N`). Les refus
`navires_helice*` et `navires_propulseur*` en dérivent (une seule règle enfreinte chacun) : à régénérer avec lui
pour rester lisibles, leur refus n'en dépend pas. Les autres ajouts (`etat_bihelice`, `etat_bihelice_par_defaut`,
`etat_propulseur_divergent`, `ordres_bihelice`, `ordres_regime_et_ligne`, `accuse_ordres_bihelice` ; refus
`etat_regimes_ordonnes_*`, `etat_propulseur*`) ont des valeurs d'illustration. Ajouts de la 0.6.0 :
`navires_pas_variable` est le message `navires` du serveur pour le scénario `essai_eflexer_libre` (navire
`ferry_215` : deux lignes à pas variable, deux safrans séparés, trois propulseurs d'étrave),
`accuse_ordres_pas_variable` son accusé des ordres d'illustration `ordres_pas_variable`, et `etat_pas_variable`
l'état qu'il publie 1 500 pas (30 s) après ces ordres, tous à 12 chiffres significatifs : ils sont à régénérer à
chaque changement de `navires/ferry_215/navire.toml` ou de sa physique. `etat_pas_variable_divergent` (nuls d'illustration) et les refus
`navires_helice_type_nombre`, `navires_helice_p_d_max_chaine`, `navires_helice_regime_booleen`,
`navires_safrans_objet`, `navires_safran_sans_nom`, `navires_safran_y_null`, `navires_transmetteur_pas_chaine`,
`etat_pas_ordonnes_objet`, `etat_pas_chaine`, `etat_drapeaux_nombre`, `etat_drapeaux_null`,
`etat_puissances_booleen`, `etat_barres_ordonnees_null` en dérivent (une seule règle enfreinte chacun) : à
régénérer avec eux pour rester lisibles, leur refus n'en dépend pas. Les formes canoniques des
trames antérieures ont gagné les défauts des champs de la 0.6.0 (§ 4.3) : leurs `lu` sont complétés, leurs trames
n'ont pas changé. Ajouts de la 0.7.0 (valeurs du serveur réel au moment de leur création, de
l'illustration ensuite) : `navires_air_lancement` (KVLCC2 : crans arrière,
`regime_min` négatif, `air_lancement`), `etat_machine` (KVLCC2 en inversion : régime réel négatif, `pression_air`,
`compresseurs_air`, `alarmes_machine`), `ordres_mode`, `accuse_ordres_mode` et `etat_modes` (E-Flexer en mode
combiné, levier en arrière : `leviers`, `modes`, consignes du combinateur) ; refus `etat_pression_air_chaine`,
`etat_compresseurs_air_nombre`, `etat_alarmes_machine_objet`, `etat_modes_nombre`, `etat_leviers_booleen`,
`navires_air_lancement_ordre`, `navires_air_lancement_sans_pression_min`, `navires_helice_pas_min_chaine` ;
`prediction_type_retire` (message `prediction` d'un ancien serveur, refusé) ; `bienvenue_serveur_avec_prediction`
(champ `prediction` d'un ancien serveur, ignoré). `navires_bihelice`, `navires_pas_variable`, `etat_pas_variable` et
`etat_pas_variable_divergent` sont régénérés avec la machine réelle (0.7.0) ; un nombre si petit que son écriture à 12
chiffres sortirait du domaine de lecture exacte (§ 4.4) y est écrit avec moins de chiffres. Les formes canoniques des
trames antérieures ont gagné les défauts des champs de la 0.7.0. Ajouts de la 0.9.0 : `etat_roulis` (état du serveur
réel, scénario `essai_ferry_libre`, 30 s après un ordre de barre de 35° à tribord : `gite`, `p` ; valeurs
d'illustration ensuite, non régénérées) et le refus `etat_gite_chaine` ; `etat_pas_variable` est régénéré (E-Flexer en
4DDL) ; les formes canoniques des trames antérieures ont gagné les défauts `gite` et `p`. Ajouts de la 0.10.0 :
`etat_petits_fonds` (état du serveur réel, scénario `essai_chenal_petits_fonds` : `sonde`, `hsq`, `squat` ; valeurs
d'illustration ensuite), `etat_echouage` (alerte `echouage`, `hsq` négative, sans `squat` : valeurs d'illustration),
`zone_bathymetrie` (zone d'illustration à grille de 3 × 3, un chenal) ; refus `etat_sonde_chaine`,
`zone_bathymetrie_cotes_incompletes`, `zone_bathymetrie_grille_chaine` ; les formes canoniques des trames antérieures
ont gagné les défauts `sonde`, `hsq`, `squat` (null) et `bathymetrie` (null). Protocole 1 (0.13.0, J6a) : toutes les
trames de `bonjour` et de `bienvenue` passent au protocole 1 (`bienvenue` avec `role`), `bonjour_protocole_0` et
`bienvenue_protocole_0` (anciens clients et serveurs) et `bonjour_protocole_zero_negatif` (protocole 0 écrit −0.0)
deviennent des refus ; ajouts valides `bonjour_instructeur`, `bonjour_cabine`, `bienvenue_instructeur`, `salle`,
`salle_minimale`, `cabine`, `accuse_cabine`, `preparation`, `exercice_lancer`, `exercice_arreter`, `liberer`,
`scenario_charger`, `scenario_enregistrer`, `ordres_propulseurs_en_service`, `etat_fige` (valeurs d'illustration) ;
refus `preparation_navire_sans_position`, `salle_sans_preparation`, `salle_navire_sans_position`,
`salle_fenetres_negatif`, `cabine_navire_vide`, `scenario_sans_nom`, `exercice_action_nombre`, `liberer_sans_navire`,
`bonjour_cle_nombre`, `bienvenue_sans_role`, `etat_fige_sans_cause`, `etat_en_service_non_entier` ;
`navires_pas_variable` et `etat_pas_variable` régénérés (commande `propulseurs_en_service`, champ `en_service`) ; les
formes canoniques des trames antérieures ont gagné les défauts `accuse.navire`, `etat.navires[].fige` et `en_service`
(null), et ceux de `bonjour` (`cle`, `navire`, `fenetre`). 0.13.2 : ajouts valides `arret_serveur`,
`bonjour_sondeur`, `refus_tout_en_un`, `erreur_ordres_vue3d` et `cabine_fenetre` (valeurs d'illustration), refus
`arret_serveur_id_chaine` et `cabine_fenetre_nombre` ; la forme canonique de `cabine` a gagné le défaut `fenetre`
(null) ; `etat_pas_variable` régénéré (`sonde` et `hsq` publiés à toute profondeur dans la zone
d'essai). 0.14.0 (J7) : ajouts valides `feux`, `accuse_feux`, `signal_motif`, `signal_debut`, `son`, `son_fin`,
`vue`, `vue_relayee`, `bonjour_onglets`, `etat_feux` (valeurs d'illustration) ; refus `feux_vide`,
`feux_valeur_chaine`, `feux_sans_navire`, `signal_sans_action`, `signal_motif_nul`, `vue_vide`, `vue_champ_negatif`,
`son_sans_position`, `accuse_feux_chaine`, `etat_feux_negatif`, `navires_feu_sans_nom`,
`navires_passerelle_plage_chaine`. Les trames tirées du serveur `navires_bihelice` et `navires_pas_variable` sont
régénérées en 0.14.0 (feux, sifflet, plages de manœuvre, puissance maximale) ; les formes canoniques des trames antérieures ont gagné les défauts `accuse.feux` (null), `navires[].puissance_max` (null),
`navires[].feux` ([]), `navires[].sifflet` (null), `passerelle.plage_avant` et `plage_arriere` (null) et
`etat.navires[].feux` (0). 0.15.0 (J8) : `navires_bihelice` et `navires_pas_variable` régénérés (`apparence` des
navire.toml du ferry de 100 m et de l'E-Flexer) ; refus `navires_apparence_tableau` et `navires_apparence_booleen` (dérivés
de `navires_pas_variable`) ; les formes canoniques des autres trames `navires` ont gagné le défaut `apparence` (`{}`).
0.15.1 : ajouts valides `marques`, `marques_aucune`, `accuse_marques`, `pilote`, `pilote_reglages`, `pilote_manuel`,
`etat_pilote`, `etat_pilote_minimal`, `accuse_pilote`, `etat_marques_meteo`,
`environnement_meteo`, `bonjour_pilote` (valeurs d'illustration) ; refus `marques_lettre_inconnue`,
`marques_trop_longues`, `marques_absentes`, `pilote_sans_reglage`, `pilote_cap_chaine`, `etat_pilote_sans_mode`,
`etat_marques_nombre`, `etat_nuages_hors_bornes`, `environnement_pluie_chaine` ; les formes canoniques des trames
antérieures ont gagné les défauts `accuse.marques` et `accuse.pilote` (null), `etat.navires[].marques` (`""`),
`nuages` et `pluie` des réglages (0.4 et 0.0), et `environnement.nuages`, `environnement.pluie` (null). Trames tirées
du serveur : `navires_bihelice` et `navires_pas_variable` régénérées en 0.15.1 (`[apparence]` sans nom ni logo) ; refus
`navires_apparence_booleen` et `navires_apparence_tableau` dérivés de la nouvelle `navires_pas_variable`. Propulseurs
et sondeur (0.15.1) : ajout valide `ordres_propulseurs_choisis` (valeurs d'illustration) ; `navires_pas_variable`
(commande `propulseurs_choisis`, `propulseurs_mode_requis`) et `etat_pas_variable` (`choisis`, `sondes`, sans `sonde`
ni `squat`) régénérées du serveur réel ; refus `etat_choisis_non_entier`, `etat_choisis_negatif`,
`etat_sondes_chaine`, `etat_sondes_chaine_element` (dérivés de `etat_pas_variable`) et `navires_mode_requis_nombre`
(dérivé de `navires_pas_variable`) ; les formes canoniques des trames antérieures ont gagné les défauts
`etat.navires[].choisis` (null), `sondes` (`[]`), `navires[].propulseurs_mode_requis` (`""`) et `navires[].tirants`
(`[]`). Les trames tirées du serveur `navires_pas_variable` et `navires_bihelice` portent en plus `tirants` (tirants
d'eau mesurés, 0.15.1).
Points de vue au bordé et accès des cabines (0.15.1) : ajouts valides `vue_plage_borde`,
`bienvenue_instructeur_reseau`, `bienvenue_instructeur_local` (valeurs choisies pour l'exemple). Trames tirées du
serveur `navires_bihelice` et `navires_pas_variable` régénérées en 0.15.1 (`borde` des plages) ; refus `bienvenue_reseau_port_nul`,
`bienvenue_reseau_adresse_nombre` (dérivés de `bienvenue_instructeur_reseau`) et `navires_plage_borde_y_negatif`
(dérivé de `navires_pas_variable`) ; les formes canoniques des trames antérieures ont gagné les défauts
`bienvenue.reseau` (null) et `passerelle.plage_avant.borde`, `plage_arriere.borde` (null). `vue` garde l'ancien nom `plage_avant` (lu encore).
0.15.2 : ajouts valides `etat_exercice` (état du troisième exercice servi, pas 0), `deplacer` et
`deplacer_sans_vitesse` (valeurs d'illustration) ; refus `deplacer_sans_position`, `deplacer_vitesse_negative`,
`deplacer_navire_vide`, `etat_exercice_negatif`, `etat_exercice_chaine` ; les formes canoniques des trames `etat`
antérieures ont gagné le défaut `exercice` (0). Acquittement des alarmes (0.15.2) : ajouts valides `acquitter`,
`acquitter_sondeur`, `etat_acquittements`, `etat_acquittements_vide` (valeurs d'illustration) ; refus
`acquitter_genre_inconnu`, `acquitter_sans_alarme`, `acquitter_nom_majuscule`, `etat_acquittements_pas_negatif`,
`etat_acquittements_code_invalide`. Commande par groupe (07/11/2026) : ajouts valides `commande_groupe`, `commande_safrans`,
`etat_commande`, `etat_commande_une_barre` (valeurs d'illustration) ; refus
`commande_groupe_nombre`, `etat_commande_sans_groupes`, `etat_commande_poste_nombre` ; `commande` a gagné le défaut `groupe`,
`salle_fenetres` le champ `groupes`, et `instruments`, `instruments_minimal`, `instruments_voyage` ont perdu `commande`.
0.18.0 (J10) : ajouts valides `pnj_ajouter`, `pnj_ajouter_minimal`, `pnj_retirer`, `route`, `route_null`,
`preparation_pnj`, `salle_routes`, `navires_livree`, `etat_route`, `etat_partie`, `monde_partie`,
`monde_pnj_mouvements` (valeurs d'illustration) ; refus `monde_tangage_chaine` ; refus `route_sans_point`, `route_rayon_et_barre`, `route_fin_inconnue`, `route_sans_champ_route`,
`route_attente_negative`, `pnj_action_inconnue`, `pnj_retirer_sans_nom`, `pnj_vitesse_negative`,
`preparation_route_cabine`, `etat_partie_hors`, `etat_route_phase_inconnue` ; les formes canoniques des trames
antérieures ont gagné les défauts `preparation.navires[].livree` (`""`) et `route` (null), `salle.routes` (`{}`),
`salle.bibliotheque.navires[].livrees` (`[]`), `navires[].livree` (`""`), `etat.navires[].route` (null), `tangage` et `pilonnement` (0)
des navires de `etat` et `monde`, `partie` (0) et `parties` (1) de `etat` et `monde`.
0.22.0 (J12) : ajouts valides `zones`, `zones_vide`, `accuse_zones`, `environnement_rafales`, `champs`, `marees`,
`monde_maree`, `etat_lune_rafales` (valeurs synthétiques : aucune donnée tierce dans les trames versionnées) ; refus
`zones_deux_points`, `zones_sans_reglage`, `zones_noms_doubles`, `zones_latitude`, `environnement_rafales_chaine`,
`champs_courant_incomplet`, `marees_sans_ports` ; les formes canoniques des trames antérieures ont gagné les défauts
`rafales` (1) des réglages, `lune` (null) de `etat`, `monde` et `instruments`, `maree` et `visibilite` (null) des navires
de `monde`, `zones` (`[]`) de la préparation, `champs` (faux) du bonjour.
0.25.0 : `poussee` des propulseurs dans les trames `etat_bihelice`, `etat_pas_variable`, `etat_modes`, `instruments`
(valeurs du modèle des navires), `etat_pas_variable_divergent` et `etat_propulseur_divergent` (null) ; les `lu` de
`etat_fige` et `etat_roulis`, trames inchangées, ont gagné son défaut (null).

0.29.0 : ajouts valides `environnement_portes_forcees`, `environnement_portes_levees`, `monde_portes_fermees` ; refus `environnement_portes_forcees_nombre`, `environnement_portes_forcees_chaine`, `champs_porte_forcee_chaine`, `monde_portes_fermees_objet` ; puis ajout valide `etat_portes_fermees`, refus `etat_portes_fermees_objet`, et les `lu` des trames `etat*`, inchangées, ont gagné le défaut `portes_fermees` (`[]`) ; `champs` porte une porte `forcee` ; les `lu` des trames `environnement*` et `monde*`, inchangées, ont gagné les défauts `portes_forcees` (null) et `portes_fermees` (`[]`).
16/12/2026 : ajouts valides `monde_ciel`, `etat_ciel` ; refus `monde_ciel_court`, `monde_ciel_null` ; les `lu` des trames `etat*` et `monde*`, inchangées, ont gagné le défaut `navires[].ciel` (null).

0.31.0 : ajouts valides `afficheur_copie`, `scenario_supprimer`, `configurateur_renommer_cabine`,
`configurateur_supprimer_cabine`, `affectation_ecrans_joints`, `ecran_fenetre`, `efforts` ; `instruments` porte
`afficheurs_allumes` ; les `lu` des trames `afficheur`, `ecran`, `affectation`, `cabines`, `configurateur`, `salle` et
`instruments`, inchangées, ont gagné les défauts des nouveaux champs. Deux GPS et deux gyros : ajouts valides
`affectation_capteurs`, `configurateur_disposer_capteurs`, `pilote_gyro2` ; refus `affectation_gps_3`,
`configurateur_place_gyro_0` ; trames `instruments`, `cabines`, `configurateur_disposer`, `configurateur_ecran_a_plat`
aux nouveaux noms des instruments, `etat_pilote_rayon` et `etat_pilote_source_absente` à la source `gyro1` ; les `lu`
des trames `accuse_pilote`, `etat_pilote`, `etat_pilote_minimal` (source par défaut `gyro1`), `instruments_minimal`,
`instruments_voyage`, `preparation`, `preparation_pnj`, `salle`, `salle_routes` (instruments par défaut),
`affectation_*`, `cabines` et `configurateur_*` (`gps` et `gyro` des places, 1), inchangées, ont gagné les nouveaux
défauts. Marée et visibilité au navire dans `etat` : ajout valide `etat_maree`, refus `etat_maree_chaine` ; les `lu`
des trames `etat*` à navires, inchangées, ont gagné les défauts `maree` et `visibilite` (null) des navires.

0.26.0 : ajouts valides `pnj_livree`, `pnj_ajouter_statut`, `route_statut`, `etat_statut` (valeurs d'illustration) ;
refus `pnj_livree_sans_livree`, `pnj_statut_inconnu`, `route_statut_inconnu`, `preparation_statut_cabine` ; les `lu`
des trames antérieures, inchangées, ont gagné les défauts `etat.navires[].statut` et `preparation.navires[].statut`
(`""`), `pnj.navire.statut` (`""`) et `pnj.livree` (null).

0.39.0 (J20) : ajout valide `navires_radars` (antennes du KVLCC2 calculées par le serveur) ; refus
`navires_radar_bande_inconnue`, `navires_radar_sans_hauteur`, `navires_radars_objet` ; les `lu` des trames `navires`
antérieures, inchangées, ont gagné le défaut `navires[].radars` (`[]`). Ajout valide `radar` (réglages et
`port_video`) ; refus `radar_port_video_zero`.

0.31.0 (trafic à quai) : ajouts valides `pnj_ajouter_a_quai`, `etat_statut_a_quai` (valeurs d'illustration) ; refus
`route_statut_a_quai` ; `pnj_statut_inconnu` porte le statut `ancre` (`a_quai` est désormais connu).

17/11/2026 (poste instructeur sans clé) : champ `bonjour.cle` retiré ; les `lu` des trames `bonjour*` ont perdu son
défaut, `bonjour_instructeur` sa clé ; refus `bonjour_cle_nombre` supprimé (sans le champ, la trame est valide).

27/11/2026 (écran repris, phase `arret`) : ajouts valides `ecran_reprise`, `etat_route_arret` ; refus
`ecran_reprise_nombre` ; les `lu` des trames `ecran*` ont gagné le défaut `reprise` (`""`).

## 12. Écarts au cahier des charges

| Cahier (§ 4.4) | Protocole 0 | Suite |
|---|---|---|
| UDP en paquets binaires (`struct`) à 20–50 Hz | UDP en JSON à 10 Hz (`PERIODE_ETATS`) : un seul codage, lisible et testé des deux côtés par les mêmes trames ; le poste 2D interpole entre deux états. Un état fait environ 650 octets par navire (850 au plus pour un navire à deux lignes d'arbres et un propulseur, 0.5.0 ; 1 200 au plus pour un navire à deux lignes à pas variable, deux safrans séparés et trois propulseurs, 0.6.0 ; 0.7.0 : environ 80 octets de plus pour l'air de lancement et les alarmes, 90 pour les leviers et les modes de deux lignes ; 0.10.0 : 38 octets au plus pour `sonde`, `hsq` et `squat`, arrondis au centimètre pour cela, `squat` omis quand il est nul ; le ferry classe E-Flexer, à 1 189 octets en 0.9.0, atteint 1 216 octets en petits fonds : budget porté à 1 250 octets par navire, six navires de ce genre tiennent toujours dans un datagramme, 280 + 6 × 1 251 = 7 786 octets ; 0.11.0 : visibilité et soleil dans l'en-tête, 366 octets au plus mesurés, budget d'en-tête porté à 380 octets : 380 + 6 × 1 251 = 7 886 octets ; 0.14.0 : feux allumés, 12 octets au plus, publiés seulement quand il y en a : l'E-Flexer, à 1 231 octets au plus en 0.13.2, en fait 1 243 au plus, sous le budget de 1 250 ; 0.15.1 : marques de jour, 17 octets au plus, publiées seulement quand il y en a : l'E-Flexer
en petits fonds, tous feux allumés et quatre marques hissées, fait 1 260 octets au plus : budget porté à 1 280 octets
par navire ; nuages et pluie dans l'en-tête, 29 octets au plus, publiés hors défaut seulement : budget d'en-tête porté à
400 octets ; 400 + 6 × 1 281 = 8 086 octets : six navires de ce genre tiennent toujours dans un datagramme ; le pilote
automatique n'ajoute rien à l'état : son état part en TCP, message `etat_pilote` (de même, 0.15.2, l'état des
acquittements des alarmes, message `etat_acquittements`) ; 0.15.1, propulseurs et sondeur :
`choisis` (12 octets au plus) remplace `en_service` (15), `sondes` (26 octets au plus) remplace `sonde` et `squat`
(28 au plus ; 11 de plus que `sonde` seule quand le squat est nul) : l'E-Flexer en petits fonds, tous feux allumés et
quatre marques hissées, fait 1 252 octets au plus, sous le budget de 1 280) : au-delà d'une douzaine de navires
(six de ces derniers), il ne tient plus dans un datagramme ; 0.18.0 (PNJ) : `route` (36 octets au plus,
PNJ seulement) ; un état ou un monde trop grand **part en plusieurs datagrammes** (`partie`, `parties`), réunis par le
client : plus de limite au nombre de navires de ce côté ; 16/12/2026 : `ciel`, 47 octets mesurés par navire sauf PNJ ; 0.25.0 : `propulseurs[].poussee`, 30 octets au plus par propulseur (nombre à 17 chiffres significatifs) : l'E-Flexer, à trois propulseurs, passe le budget de 1 280 octets par navire de 90 octets au plus (72 mesurés en service, deux propulseurs en poussée), sans conséquence depuis ce découpage | choix de la version 0, à revoir avec le protocole enrichi du jalon J6 |
| Empreinte du paquet de zone vérifiée pour chaque client | Pas de paquet de zone en J1b : la zone synthétique est décrite en entier par le message `zone` | avec le premier paquet de zone (Calais) |
| Description du navire : dimensions, postes de vue, feux | Dimensions, commandes et transmetteur seulement ; hélices nommées et propulseurs latéraux (0.5.0) ; type et pas des hélices, safrans nommés (0.6.0) ; pas inversé, air de lancement (0.7.0) | postes de vue et feux avec la vue 3D |
| Rôles : passerelle (un navire), instructeur (tous droits), observateur | J6a (protocole 1) : cabine (un navire attribué par l'instructeur, plusieurs fenêtres possibles), poste instructeur, un seul connecté à la fois (paramètre et suit l'exercice, ne conduit aucun navire) ; pas encore d'observateur (supervision) | observateur avec la console de supervision |
| Mesures des capteurs, vidéo radar | Absentes : le poste affiche la vérité (avant J8) | jalons J8 et suivants |
| Diffusion de présence sur le réseau local (option) | Absente : adresse dans `config_locale.toml` | option non planifiée |

## Références

### Documents utilisés
- Demandes d'ETDEL du 29/10/2026 (0.15.1) : points de vue sur les côtés des plages de manœuvre plutôt qu'au centre ;
  adresse réelle du serveur au poste instructeur. Note `docs/recherches/0151_plages_adresse.md`.
- Python — modules `socket` (`getaddrinfo`, `gethostname`, socket UDP « connectée ») et `ipaddress`.
  https://docs.python.org/3/library/socket.html ; https://docs.python.org/3/library/ipaddress.html
- IETF — RFC 5737, *IPv4 Address Blocks Reserved for Documentation*, 2010 (adresse de sonde) ; RFC 3927,
  *Dynamic Configuration of IPv4 Link-Local Addresses*, 2005 (169.254.0.0/16 exclues).
  https://www.rfc-editor.org/rfc/rfc5737 ; https://www.rfc-editor.org/rfc/rfc3927
- Décisions d'ETDEL du 28/10/2026 (contenu de J6a) : séparation de Pytheas (serveur et poste instructeur ouvert par le
  serveur, avec une clé secrète) et de Phileas (cabines élèves), plusieurs navires joués, contacts qui figent un
  navire et libération par l'instructeur, commande commune des propulseurs d'étrave avec sélecteur du nombre en
  service, heure de début réglée au poste instructeur pendant la préparation seulement.
- Python — module `secrets` (jetons de session). https://docs.python.org/3/library/secrets.html
- Demandes d'ETDEL du 29/10/2026 (0.15.1) : propulseurs d'étrave en service au choix (« ils n'ont pas le même effet vu
  qu'ils ne sont pas placés au même endroit »), propulseurs seulement en mode manœuvre (production d'électricité),
  sondeur réduit à ce que donne un vrai sondeur (deux transducteurs). Note `docs/recherches/0151_propulseurs_sondeur.md`.
- Retour d'ETDEL du 29/10/2026 (0.15.1) : onglet Feux avec la forme du navire et le mât de signalisation, marques de
  jour, pilote automatique oublié ; références visuelles d'un tableau de feux et d'un panneau de barre (inspiration).
- RIPAM (COLREG 1972), règles 26 à 30 et annexe I § 6 (marques : boule, losange, cylindre, cône ; dimensions et
  écart) : marques de jour (0.15.1).
- IMO, résolution MSC.64(67), annexe 3, *Performance standards for heading control systems* (pilotes de cap : réglages
  de gouverne, limite de barre, alarme d'écart de cap), et ISO 11674 (heading control systems) : pilote automatique
  (0.15.1).
- Convention sur le règlement international pour prévenir les abordages en mer (COLREG 1972, RIPAM), règles 21 à 23,
  27, 28, 30, 32 à 35, annexes I (position des feux) et III (sifflets) : feux, signaux sonores et sifflet (J7).
- Demande d'ETDEL du 28/10/2026 (J7, conning et onglets) : onglets Sondeur, Feux, Signaux, Vue, chacun aussi fenêtre
  seule ou regroupé ; feux publiés par le serveur, son relayé avec la position de la source, vue extérieure pilotée
  depuis le conning, même sur un autre PC.
- Réponses d'ETDEL sur J6a (0.13.2) : seules les fenêtres conning et tout-en-un donnent des ordres, tout-en-un
  exclusive, navire libéré remis à zéro, poste instructeur rouvrable et seul, bouton « Arrêter le serveur »,
  scénarios de l'instructeur hors de la bibliothèque, sonde publiée à toute profondeur.

- Cahier des charges de Pytheas (ETDEL, 2026) : § 3 (contraintes), § 4.4 (réseau et protocole), § 4.7 (conventions,
  repères et signes), § 4.8 (déterminisme), § 5.2 (courant), § 5.4 (plusieurs lignes d'arbres, hélices à pas
  variable et position en drapeau), § 5.5 (safrans), § 5.6 (propulseurs latéraux), § 5.7 (vent), § 5.8 (courant et
  marée), § 11.1 (poste tout-en-un 2D), § 15 (jalons J1b et J5).
- IETF — RFC 8259, *The JavaScript Object Notation (JSON) Data Interchange Format*, 2017.
  https://www.rfc-editor.org/rfc/rfc8259
- IETF — RFC 3629, *UTF-8, a transformation format of ISO 10646*, 2003. https://www.rfc-editor.org/rfc/rfc3629
- IEEE 754-2019, *Standard for Floating-Point Arithmetic* (flottants doubles : entiers exacts jusqu'à 2⁵³).
- Python — module `json` (lecture des nombres, `parse_constant`). https://docs.python.org/3/library/json.html
- Godot Engine — classe `JSON` (nombres lus en flottants). https://docs.godotengine.org/en/stable/classes/class_json.html
- Clinger W. D. (1990). *How to Read Floating Point Numbers Accurately*. Proceedings of the ACM SIGPLAN Conference on
  Programming Language Design and Implementation (PLDI '90), p. 92–101.
- Note de construction du jalon J4 (ETDEL, 27/10/2026, `docs/recherches/j4_arriere_basse_vitesse.md`) : machine,
  séquence d'inversion et air de lancement (§ 4), modes et pas inversé (§ 5), valeurs par navire (§ 6) ; réponses
  d'ETDEL du 27/10/2026 : leviers des ferries continus de −100 à +100 %.
- Décisions d'ETDEL du 27/10/2026 (0.6.0) : réglages d'environnement atteints en 60 s de temps simulé par une rampe
  des vecteurs (§ 8) ; prédicteur dynamique coupé par défaut, supprimé en 0.7.0 (`bienvenue.prediction`).
- Mesures faites pour Pytheas 0.4.0 : lecture de 24 000 nombres tirés au hasard (6 à 17 chiffres significatifs, de
  10⁻⁶ à 10⁶) par la classe JSON de Godot 4.7.2 et par Python 3.15, comparée au bit près ; lecture de 60 000 nombres
  et de 35 cas limites par `json_strict.gd`, sans aucun écart ; profondeur d'imbrication admise par chacun ; revue de
  la fin de J1b : `PackedByteArray.get_string_from_utf8` de Godot 4.7.2 retire un U+FEFF en tête des octets qu'on lui
  donne, `String.chr(0)` y donne U+FFFD (d'où la règle 1 sur le NUL), et −0.0 == 0.0 y est vrai (d'où la
  comparaison des motifs binaires).
- OMI — RIPAM/COLREG 1972, règles 20, 22, 23, 26, 27 et 30 (feux et marques des PNJ et du navire de pêche, 0.18.0) ;
  Fossen T. I. (2011), *Handbook of Marine Craft Hydrodynamics and Motion Control*, § 7.2 (rayon de giration des PNJ
  cinématiques, 0.18.0).
- Meeus J. (1998), *Astronomical Algorithms*, 2e éd., éq. 12.4 et 21.3 : temps sidéral et précession (`navires[].ciel`).
- Furuno, *FA-170 Operator's Manual* (OME-44900-G) ; Sperry Marine, *NAVIPILOT 4000 Installation and Operation Manual* (5001916 Rev B) : données de voyage du moniteur AIS, méthodes de virage du pilote (0.20.0).

### Documents utiles

- IETF — RFC 768, *User Datagram Protocol*, 1980. https://www.rfc-editor.org/rfc/rfc768
- IETF — RFC 9293, *Transmission Control Protocol (TCP)*, 2022. https://www.rfc-editor.org/rfc/rfc9293
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control*. Wiley (repères et vitesse
  relative au courant).
- Python — module `asyncio` (serveur réseau). https://docs.python.org/3/library/asyncio.html
