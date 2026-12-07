<!-- ETDEL © 2026 — cahier des charges de Pytheas, document 00 : cadre, principes, contraintes, architecture, conventions et déterminisme, consignes communes à tous les projets du simulateur (document de travail, non publié) -->
# Pytheas — Cadre et architecture

Tout agent lit ce document en entier avant toute tâche, puis le document de son domaine.

## Documents du cahier des charges

La numérotation des paragraphes est continue d'un document à l'autre : un renvoi « § 5.11 » désigne toujours le même paragraphe, et le code y renvoie. Un sujet vit dans un seul document ; les autres y renvoient par son §.

| Document | Paragraphes | Contenu |
|---|---|---|
| `00_cadre.md` | § 1 à § 4 | Vision, noms, principes, contraintes, architecture, arborescence des projets, conventions, déterminisme et temps réel |
| `10_physique.md` | § 5 + annexe A | Équations, modèles, estimation des coefficients, banc d'essais, performances, données KVLCC2 |
| `20_instruments.md` | § 6 | Capteurs, radar, ECDIS et son prédicteur, NMEA, pilote automatique, appareils |
| `30_monde.md` | § 7 | Monde S-57 et 3D : procédure de production, sources, marée, banque 3D, contrôles, contrat avec le moteur |
| `40_navires.md` | § 8 | Données et bibliothèque des navires, fiches, modèles 3D des navires, passerelles |
| `50_postes.md` | § 9 à § 13 | Trafic, scénarios, poste instructeur, clients Phileas, cabines, conning, vue 3D, commandes, Gnomon, matériel |
| `90_organisation.md` | § 14 à § 16 | Projets, agents, chantiers, travail avec ETDEL, feuille de route |

## 1. Vision du produit final

Pytheas est un simulateur de passerelle et de manœuvre réaliste pour navires de commerce, **inspiré dans son fonctionnement des simulateurs professionnels** (Kongsberg K-Sim Navigation notamment) : on s'inspire des fonctions, pas des noms ni des interfaces. Il sert à ETDEL, officier de la marine marchande, et à son cercle proche d'officiers : le niveau visé est celui d'un simulateur professionnel, jamais celui d'un jeu. Devise : **« on joue le vrai »**.

Le produit final comporte :
- un **serveur de simulation sans écran**, qui est le **monde réel simulé en direct** : moteur physique, environnement, trafic, capteurs, radar (antenne et émetteur-récepteur), enregistrement. Il est lancé une fois et laissé ouvert ; il démarre sans zone et le poste instructeur y charge puis décharge le monde et les navires ;
- des **clients** sur un ou plusieurs PC : **Phileas** (vues passerelle 3D, conning, appareils, ECDIS, radar, commandes), lancé une fois par fenêtre et gardé d'un exercice à l'autre ; le **poste instructeur** ; les éditeurs ;
- le **monde** : un seul monde rangé en tuiles, toute la Manche en base et des zones fines, l'embouchure de la Seine d'abord (Le Havre), cartes S-57 et 3D tirées des mêmes maîtres (§ 7) ; et les **navires**, un dossier par navire. Zones et navires se posent à côté du programme, livré sans zone ni navire dans le dépôt (le dossier d'essai les reçoit à la construction). Les scénarios sont créés par l'instructeur ; les scénarios d'essai sont livrés dans `bibliotheque\scenarios` ;
- un **poste instructeur** (« maître du jeu ») : chargement du monde et des navires, disposition des cabines, météo, marée et courants en direct, trafic à trajectoires, pannes, pause et retour arrière, sessions archivées, rejeu et débriefing ;
- des **instruments réalistes** à l'image des appareils réels : radar calculé physiquement depuis son antenne et ARPA sur sa vidéo, ECDIS et son prédicteur, GNSS, gyrocompas, compas magnétique, loch, sondeur, anémomètre, AIS, pilote automatique ;
- des **cabines** au nombre d'écrans variable, sur un ou plusieurs PC, avec tablettes et téléphones Android pour les instruments, et le **pupitre maison Gnomon**.

Le moteur physique est le socle de tout le reste (principe 1) ; la priorité du travail est le réalisme du monde (principe 10).

### 1.1 Noms et dépôts

| Nom | Rôle | Origine |
|---|---|---|
| **Pytheas** | La suite complète et son serveur de simulation (Python) | Pythéas le Massaliote, navigateur grec, le premier à relier les marées à la Lune |
| **Phileas** | Le poste de conduite (Godot 4) : vue passerelle, conning, appareils, ECDIS, radar, commandes, en une fenêtre ou réparti sur plusieurs écrans | Phileas Fogg, le voyageur de Jules Verne : celui qui est à la manœuvre |
| **Gnomon** | Le pupitre matériel : joystick USB fait maison (leviers sur servomoteurs, boutons lumineux de prise de commande), électronique et firmware (§ 12) | L'instrument avec lequel Pythéas mesurait la latitude |

Les autres programmes gardent un nom descriptif :
- **Phileas Vue**, **Phileas Instruments** et **Phileas Radar** (client radar, J20) : les applications exportées du projet Phileas (§ 11) ; Phileas Instruments existe aussi pour Android ; **Phileas ECDIS** les rejoindra avec l'ECDIS définitif (J18) ;
- **Pytheas Instructeur** : le poste instructeur, scène Godot du projet Phileas ;
- **Pytheas Éditeurs** : éditeurs de navires et de scénarios (J23, § 15) ;
- **Pytheas Supervision** : console de supervision facultative (Python, § 4.2) ;
- **Monde** : la production du monde S-57 et 3D et son outillage Python (§ 7) ;
- **banc d'essais** : `python -m pytheas.banc_essais` (§ 5.13).

**Dépôts git**, un par projet, côte à côte dans `D:\CLAUDE_CODE\_SIMU`, jamais l'un dans l'autre : `Pytheas` (serveur, outils des navires, banc d'essais, données exploitables), `Phileas` (projet Godot), `Monde` (production du monde, local, jamais diffusé) et `Gnomon` (électronique et firmware du pupitre). `Pytheas` et `Gnomon` sont privés, sur le compte GitHub d'ETDEL (`theptitprince`). La création, la visibilité et la publication des dépôts reviennent à ETDEL ; rien n'est poussé sans sa demande. Rien n'est publié sur PyPI.

## 2. Principes directeurs

**Principe fondateur : le serveur est le monde réel, simulé en direct ; tous les instruments s'en déduisent.** Le serveur fait vivre la mer, le temps, les navires et leurs machines à l'heure de la simulation. Il ne calcule rien à l'avance, hors ce que livre le monde (§ 7), et ne simule jamais en accéléré pendant un exercice. Les instruments observent ce monde comme à bord : capteurs et radar mesurent l'état courant depuis leur antenne, et chaque navire joué voit le monde depuis sa propre antenne ; le prédicteur de l'ECDIS extrapole les mouvements observés (§ 6.4) ; aucun instrument ne lit l'avenir. Accélérer l'horloge du monde entier (tous les navires et tous les instruments ensemble, ×1 à ×20) n'est pas une prédiction. Seul le banc d'essais calcule en accéléré, hors exercice.

1. **Physique d'abord.** Le banc d'essais et les tests passent avant toute évolution de l'affichage ; la physique est validée par des essais chiffrés (§ 5.13). Les tests de la physique et le banc d'essais en sont la garde ; on vérifie aussi par lancement réel. La physique n'est jamais réglée « à l'œil » sans que ce soit signalé ; aucun coefficient publié n'est retouché pour faire passer un essai.
2. **Python calcule, Godot affiche.** Tout calcul (physique, environnement, marée, soleil et lune, capteurs, radar avec ses échos calculés depuis l'antenne, trafic, scénarios, production du monde) est en Python, dans le serveur ou les outils. Pytheas détient le monde vrai et le calcule : le module géo et la marée tournent dans le serveur ; Monde livre les données du monde (harmoniques de marée, liste des ports de marée… ; § 7.12) et emploie le même module géo. Les clients Godot affichent ce que le serveur envoie et lui envoient les commandes ; ils ne calculent pas de physique. Seules exceptions : l'interpolation entre deux états reçus ; les **calculs propres à l'ECDIS et au radar** (ETDEL, 15/11/2026 : pour jouer le vrai) : tout ce que l'appareil réel calcule lui-même sur ce qu'il reçoit (mesures et AIS en NMEA, vidéo brute du radar), par exemple le prédicteur, extrapolation cinématique à u, v, r constants (§ 6.4), le CPA et le TCPA sur l'AIS reçu, le courant (Set and Drift) déduit des vitesses fond et eau mesurées (§ 6.7), le traitement d'affichage de la vidéo (gain, STC, FTC, rémanence) et l'ARPA, une par écran radar (§ 6.3) ; jamais sur la vérité du serveur, ni avec un modèle physique du navire ou du monde. Tout passe par le protocole réseau, même sur un seul PC (§ 4.4).
3. **Serveur sans écran.** Le cœur de `pytheas/serveur/` et `pytheas/commun/` n'importe aucune bibliothèque graphique. La console de supervision (Tkinter) est un client observateur dans un processus séparé (§ 4.2) ; le poste instructeur est un client Godot.
4. **Vérité et mesure : on joue le vrai.** Chaque instrument montre ce que montrerait l'instrument réel d'un vrai navire, rien de plus. Le serveur connaît la vérité physique ; **la cabine lit le monde comme un vrai navire** : le navire subit le vent, le courant et les fonds, mais celui qui conduit n'en connaît que ce que montrent les instruments en service de sa cabine (GPS, loch, sondeur, anémomètre, compas, radar, AIS…) et la vue par les fenêtres. Les instruments n'affichent que des **mesures** produites par les modèles de capteurs du serveur, à partir des instruments en service de la cabine ; leurs défauts (bruit, biais, pannes) font l'objet de J16 (§ 6.2, § 15). Le radar calcule ses échos à partir du monde, jamais à partir d'une liste de cibles ; le prédicteur de l'ECDIS travaille comme celui d'un équipement réel. Aucune vérité n'est affichée en cabine : le poste instructeur, le mode labo et la fenêtre tout-en-un (outil d'essai) l'affichent, signalée comme telle (§ 11.10).
5. **Déterminisme.** Mêmes conditions initiales et mêmes commandes donnent la même trajectoire, au bit près (§ 4.8).
6. **Données.** Les sources du monde sont celles de la procédure (§ 7.4) : données ouvertes (OSM, OpenSeaMap, IGN, SHOM, UKHO, Copernicus…), publications officielles (cartes SHOM, NGA) en contrôle seulement, jamais extraites. Les données non ouvertes fournies par ETDEL (ses maquettes 3D des ports, la collection raster du SHOM) s'emploient comme le prévoit la procédure du monde (§ 7.4), jamais diffusées. Aucun achat. Aucune donnée tierce ni livrable du monde n'est versionné dans Pytheas ni publié ; Monde, jamais diffusé, versionne ses maîtres (§ 7.11.2). Seules les mesures propres d'ETDEL sont versionnées dans Pytheas, jamais ce qui vient d'une carte ou d'une ENC.
7. **Progressivité.** Chaque jalon livre une version réelle qu'ETDEL essaie dans son dossier d'essai, reconstruit depuis Pytheas à chaque jalon clos (`installation\construire.bat`, § 14.4) : livrer tôt, itérer. ETDEL essaie le simulateur tel qu'il est conçu, sans lanceur fait pour l'occasion. Le contenu de chaque jalon est validé avec ETDEL avant de commencer (§ 15).
8. **Rien n'est inventé.** Aucune donnée géographique ni caractéristique de navire n'est reconstituée de mémoire ; aucun port ni navire n'est reconstitué de mémoire. Toute valeur a une source citée en commentaire, vient d'une mesure d'ETDEL ou est marquée `# ESTIME` avec sa méthode. Les mesures, positions et données navire d'ETDEL priment sur toute autre source.
9. **Simulateur sans missions.** Pytheas fournit le monde et les navires simulés, comme un simulateur de vol, sans mission : pas d'objectifs, de scores ni de textes de mission. L'instructeur définit les exercices à l'oral et agit en direct sur le monde (environnement, trafic, pannes). Un scénario n'est qu'une situation de départ : zone, navires, positions, vitesses, environnement, trafic (§ 10.1).
10. **Priorité au réalisme.** Une manœuvre ne se juge pas sans un environnement fidèle : un défaut de carte ou de décor n'est pas reporté à un jalon lointain. Chaque visuel et chaque instrument se juge avec l'œil d'un marin professionnel ; en cas de doute, on suit ce que fait une vraie passerelle ou K-Sim.
11. **Réutiliser l'existant.** Avant de coder, on cherche des ressources libres réutilisables à licence compatible : ciel, météo, mer, navires, matériaux, sons (relevé : `docs/recherches/ressources_libres.md`). Le décor, lui, est modélisé de zéro selon la charte du § 7.9.3 ; ce qui se répète vient de la banque commune. Licences admises : § 3.

## 3. Contraintes

| Contrainte | Exigence |
|---|---|
| Plateformes | Windows 10/11 64 bits pour l'utilisation ; Phileas Instruments aussi sur Android (tablettes, téléphones). Le code Python (`commun`, `serveur`, outils, banc d'essais) tourne aussi sous Linux ; le code propre à Windows est isolé derrière `sys.platform`. Validation finale sur les PC d'ETDEL |
| Matériel | Serveur sur un PC puissant (calcul, mémoire) ; clients sur PC moyens ; la vue 3D demande une carte graphique correcte. Matériel d'ETDEL et répartition : § 13 |
| Langages | **Python 3.13 64 bits minimum** pour tout le calcul (`requires-python = ">=3.13"` ; PC de développement en 3.15). **Godot 4.7.2** figé, version standard, installé et vérifié (SHA-512) par `installation/installer_godot.bat` de Pytheas ; langage **GDScript** pour tous les clients Godot (Phileas, instructeur, éditeurs) |
| Structure | Un paquet Python `pytheas/` (sous-paquets `commun`, `serveur`, `lanceur`, `outils`, `banc_essais`), dépendances déclarées par usage dans `pyproject.toml` : extras `serveur`, `outils`, `banc`, `dev`, `construction` (installation habituelle : `installation\installer_dependances.bat`). Un projet Godot, le dépôt `Phileas`, avec plusieurs applications exportées (§ 4.3) |
| Dépendances serveur | `numpy` (cœur commun), `tomli-w` (écriture des fichiers de bibliothèque) ; réseau, processus et configuration en bibliothèque standard (`asyncio`, `socket`, `json`, `multiprocessing`, `threading`, `tomllib`). `scipy` seulement si justifié ; `numba` seulement si les mesures de performance l'exigent (§ 5.14), sans `parallel` ni `fastmath` |
| Dépendances des outils | Pillow pour le fardage d'`estimer_navire.py` (extra `outils`) ; l'import des modèles (`importer_modele.py`) n'utilise ni bibliothèque d'images ni Blender. Monde a son propre outillage (§ 7) |
| Dépendances banc, tests et construction | `matplotlib` (graphiques et fiches du banc d'essais, extra `banc`) ; `pytest` (tests, extra `dev`) ; `pyinstaller` (`Pytheas.exe`, extra `construction`). Gnomon est lu par Phileas, sans dépendance Python (§ 4.3) |
| Clients Godot | Aucune dépendance externe obligatoire. Extensions (`Phileas/addons/`) seulement sous licence compatible (MIT, BSD, zlib), versionnées (mer : GodotOceanWaves, MIT) |
| Fichiers de bibliothèque | Zones, navires, scénarios et configurations de cabines en **TOML**, lisibles et commentables à la main (sources des coefficients, `# ESTIME`). Seul Python lit et écrit ces fichiers ; les clients Godot les reçoivent et les modifient **par le protocole** (le serveur valide et enregistre) |
| Diffusion | Dépôt GitHub **privé**, usage réservé à ETDEL et à son cercle proche. `installation/construire.bat` produit `_SIMU_ESSAI\Pytheas` (`Pytheas.exe` par PyInstaller : lanceur, serveur, banc d'essais, rejeu ; `Pytheas-Instructeur.exe` ; `monde\` et `navires\` vides), `_SIMU_ESSAI\Phileas` (`Phileas-Vue.exe`, `Phileas-Instruments.exe`, depuis le dépôt voisin `Phileas`) et, si le JDK et le SDK Android sont là, `_SIMU_ESSAI\Phileas-Android` (`Phileas-Instruments.apk`). Le monde est chargé à l'exécution depuis `monde\<zone>\` ; l'outillage de Monde n'est pas livré |
| Publication | Un dépôt publié ne contient que ce qui construit ou fait marcher le programme. Aucun fichier publié ni message de commit ne nomme l'outil de développement ni le prénom de l'utilisateur : ses mesures s'écrivent « mesure ETDEL ». Ce qui ne part jamais sur GitHub, crochet `commit-msg` : § 14.5 |
| Navires et marques | Noms, logos et livrées réels de navires et de compagnies admis pour cet usage privé. Modèles 3D tiers admis selon leur licence pour cet usage privé (3D Warehouse, CC-BY-NC…), source et licence notées pour chacun (`source.toml`, § 8). Les marques citées restent celles de leurs propriétaires (README, section « Marques citées ») |
| Licences des données | Données tierces : principe 6. **Décor** modélisé de zéro, sans photoplacage, d'après les sources du § 7.4 ; Google Earth sert à regarder et à comparer, jamais à décalquer ni à texturer ; ses captures se rangent dans `captures\<sujet>\google_earth\`, jamais publiées (§ 7.4.1 ; ETDEL, 19/11/2026). L'agent ne crée aucun compte et ne se connecte à aucun service. Mentions de source regroupées dans l'écran « À propos » ; sur les vues 3D et les cartes ne reste que « Ne pas utiliser pour la navigation » |
| Licence du code | Choisie par ETDEL, jamais à sa place. Aucun fichier `LICENSE` ; binaires et sources partagés avec son cercle proche. Aucun code GPL repris. OpenBridge (AGPL-3.0 pendant 180 jours, puis Apache-2.0) : seulement des versions de plus de 180 jours, redessinées en Godot, aucun fichier repris |
| Langue | Commentaires et documentation en français. **Tout ce qui est à bord est en anglais**, comme à bord : instruments, appareils et leurs menus, conning et ses onglets, TAKE COMMAND ; l'accueil, les menus propres à Phileas et le poste instructeur restent en français. README en français (fait foi) et en anglais (`README.en.md`) |
| Temps réel | Pas fixe 20 ms (RK4), découplé de l'affichage ; accélération ×1 à ×20 (`ACCELERATION_MAX`) ; pause. Banc d'essais sans limite d'accélération ; aucune simulation en accéléré pendant un exercice (§ 2) |
| Copyright | « ETDEL © 2026 » dans l'écran « À propos » et en tête de chaque fichier écrit à la main, en commentaire du langage (`#` en Python, GDScript et TOML, `//` en C++, commentaire HTML en Markdown) : « ETDEL © 2026 — <rôle du fichier> ». Pas d'en-tête dans les fichiers JSON ni dans les fichiers générés par l'éditeur Godot (`.tscn`, `.tres`). Exception : les `.bat` sont en ASCII pur (cmd lit mal un `.bat` accentué) et portent « ETDEL (c) 2026 - <rôle> » |
| Documents produits | Tout document technique produit (protocoles, rapports du banc, README, notices, nomenclatures de Gnomon) se termine par une liste de **références** : documents utilisés, puis documents utiles |

## 4. Architecture

### 4.1 Vue d'ensemble

```
┌──────────────────────── SERVEUR DE SIMULATION (sans écran) ─────────────────────────┐
│  Salle ──► préparation, exercice (chargé, lancé, déclenché, en pause), cabines      │
│  Environnement ──► vent et rafales, marée et courants, zones de l'instructeur,      │
│                    visibilité, nuages et pluie, soleil et lune                      │
│  Monde simulé ──► navires joués : modules de forces → intégrateur RK4 6DDL          │
│                   navires de trafic : cinématiques (§ 9) ; contacts                 │
│  Capteurs ──► mesures des instruments en service, NMEA 0183, AIS                    │
│  Processus séparé ──► radar : échos depuis chaque antenne, vidéo brute (J20)        │
│  Journaux ──► commandes et événements par numéro de pas → rejeu au bit près         │
│  Réseau ──► TCP (session, ordres, description du monde)                             │
│             UDP (etat, monde, instruments, NMEA)                                    │
└──────────────────────────────────────────┬──────────────────────────────────────────┘
                                           │ réseau local ou localhost
     ┌──────────────┬───────────────┬──────┴────────┬──────────────┬──────────────┐
     ▼              ▼               ▼               ▼              ▼              ▼
 Phileas Vue    Phileas         Pytheas         OpenCPN        Supervision    Client radar
 (vue 3D,       Instruments     Instructeur     (ECDIS         (Python,       (un par écran
 vue conning,   (conning,       (carte, salle,  provisoire,    facultative)   radar, J20)
 tout-en-un     appareils,      cabines,        NMEA)
 d'essai)       commandes ;     trafic,
                Windows et      environnement)
                Android)
 └──────────── clients Godot (projet Phileas) ───────┘

 Gnomon : joystick USB lu par Phileas (§ 12)
```

### 4.2 Serveur
- Lancé une fois et laissé ouvert, il démarre sans zone, physique préchargée ; le poste instructeur y charge, lance et décharge le monde et les navires (§ 10.2) ; la fermeture d'un poste ne l'arrête jamais, la cabine d'essai de `--cabine` comprise.
- Sert un exercice : une zone (`monde/<zone>/`), des navires (`navires/<id>/`) et une préparation ou un scénario (§ 10). Il regarde ses dossiers de zones, de navires et de scénarios toutes les 2 s : un dossier ajouté, retiré ou fini de copier est vu au poste instructeur sans relancer. Une zone abîmée n'empêche pas le démarrage ; sans zone, le monde est une étendue d'eau vierge. Une préparation avec navires n'est jamais effacée quand sa zone disparaît.
- Fait avancer le monde à pas fixe dans un **thread dédié** (§ 4.8). Chaque commande reçue est appliquée au début du pas suivant et journalisée avec le numéro de ce pas.
- Le **radar** tourne dans un **processus séparé** (`multiprocessing`) : il lit des instantanés de l'état et ne rétroagit jamais sur la physique (§ 6.3). Aucun prédicteur ne tourne sur le serveur : le prédicteur de l'ECDIS est tracé par le poste (§ 6.4).
- Calcule les mesures des instruments en service de chaque cabine et publie à chaque fenêtre le flux de son rôle : vérité, monde, instruments, NMEA (§ 4.4, § 11.10). Calcule et diffuse l'AIS. Redistribue les pistes ARPA des clients radar (§ 6.3).
- Gère les rôles et les droits : une **cabine** commande un navire, avec une ou plusieurs fenêtres dont le rôle fixe les droits (§ 11.8) ; la commande des organes du navire est tenue par le serveur, par groupe d'organes (`pytheas/serveur/poste_commande.py`, § 11.12) ; le **poste instructeur** (`Pytheas-Instructeur.exe`) se lance seul, sur le PC du serveur ou un autre, avec l'adresse du serveur mémorisée ; un seul poste actif à la fois ; il prépare et suit l'exercice et ne prend jamais la commande d'un navire conduit par une cabine (§ 10.2) ; un **observateur** (supervision) ne commande rien. Le **mode labo** (`--labo`) envoie la vérité à toutes les fenêtres, signalée comme telle.
- Archive le journal de chaque exercice (commandes, ordres de l'instructeur, événements, par numéro de pas, avec l'édition et l'empreinte de la zone et des navires) : rejeu au bit près pour débriefer et pour reproduire un bug, avec un message si le monde a changé ; pas d'archivage durable, l'instructeur supprime une session quand il le souhaite (§ 10.3, J17).
- Peut tourner sans aucun client (essais, banc d'essais, accéléré).
- Écoute sur une adresse numérique (`--ecoute`) : `python -m pytheas.serveur` seul écoute sur 127.0.0.1 (ce PC seulement), le lanceur (`python -m pytheas`, `Pytheas.exe`) sur 0.0.0.0 (cabines des autres PC), réglable par `[serveur] ecoute` de `config_locale.toml`.
- **Console de supervision facultative** (`pytheas/serveur/supervision/`, Tkinter) : client **observateur** dans un processus séparé, jamais dans le thread physique. Elle affiche l'état du serveur (zone, exercice, heure de simulation, accélération), les clients connectés et leur rôle, la charge (durée du pas, marge temps réel, retard), le journal et des courbes au choix ; commandes démarrage, pause, arrêt. Lancée par `--supervision` ; elle n'est pas écrite (Questions ouvertes, 2).
- **Lanceur** (`pytheas/lanceur/`, point d'entrée unique `python -m pytheas` et `Pytheas.exe`, sous-commandes `lanceur`, `serveur`, `banc_essais`, `rejouer`) : démarre le serveur et le poste instructeur, et une cabine d'essai sur demande (`--cabine`).

### 4.3 Clients
- **Clients Godot** (projet `Phileas`) : Phileas et Pytheas Instructeur. Socle commun (`Phileas/socle/`, `Phileas/reseau/`) : connexion au serveur, protocole et lecteur JSON strict, conversion de repère (§ 4.7), unités, prédicteur ECDIS, rendu, feux, ciel ; interpolation entre deux états : `Phileas/poste/interpolateur.gd`. Godot gère nativement plusieurs fenêtres sur plusieurs écrans.
- **Phileas** s'ouvre en une ou plusieurs fenêtres, sur un ou plusieurs PC ; chaque fenêtre a un rôle (tout-en-un, conning et ses onglets, vue 3D, vue conning, instruments, appareils, écran de configuration…), regroupable en onglets, dont la liste et les droits sont au § 11 et dans `PROTOCOLE_RESEAU.md`. Applications exportées : **Phileas Vue** (vue 3D, vue conning, tout-en-un d'essai), **Phileas Instruments** (conning, onglets, appareils et ECDIS provisoire, sans 3D ; Windows et Android), **Phileas Radar** (client radar, J20, sans 3D) et, avec l'ECDIS définitif (J18), **Phileas ECDIS** (sans 3D).
- **Pytheas Instructeur** (`Pytheas-Instructeur.exe`, même projet) : carte de la zone en vérité, préparation et exercice, environnement, trafic, configurateur des cabines (§ 10.2, § 11.11).
- **Client radar** (Phileas Radar, `Phileas-Radar.exe`) : un par écran radar, sur le PC qui porte cet écran ; il traite la vidéo brute reçue et fait l'ARPA (§ 6.3, § 11.4).
- **Récepteur NMEA** : OpenCPN reçoit la sortie NMEA 0183 de chaque cabine et sert d'ECDIS provisoire (§ 11.7, § 6).
- **Clients Python** : console de supervision.
- **Gnomon** : joystick USB lu par Phileas ; la prise de commande passe par Phileas, qui renvoie au pupitre par le même câble ce qu'il tient (§ 12). Aucune passerelle Python.

### 4.4 Réseau et protocole (`pytheas/commun/PROTOCOLE_RESEAU.md`)
- `PROTOCOLE_RESEAU.md` est la spécification normative, suivie à la lettre par les deux mises en œuvre : Python (`pytheas/commun/protocole.py`, `pytheas/serveur/reseau.py`) et GDScript (`Phileas/reseau/protocole.gd`, `Phileas/reseau/client_pytheas.gd`). Le jeu de trames d'exemple versionné (`pytheas/commun/exemples_protocole/`) est lu à l'identique des deux côtés (forme canonique) ; toute trame invalide est refusée des deux côtés. Toute évolution du protocole passe par l'agent principal.
- **TCP**, messages JSON (RFC 8259, UTF-8) ligne par ligne : présentation et rôle, description du monde, ordres, messages de l'instructeur, accusés et erreurs, un accusé par message, dans l'ordre. Fiable et ordonné.
- **UDP**, un message par datagramme : états publiés toutes les `PERIODE_ETATS` (0,1 s, 10 Hz) sur abonnement renouvelé du client ; flux selon le rôle de la fenêtre : `etat` (vérité), `monde` (pose des navires, mer, météo visible, éclairage), `instruments` (navire de la cabine, commandes, alarmes, instruments en service, aucune mesure) en JSON, et datagrammes **NMEA 0183 au format IEC 61162-450** (mesures des instruments en service, AIS). Un état trop grand part en plusieurs datagrammes réunis par le client. Le client interpole et tolère les pertes. La vidéo radar brute ira du serveur aux seuls clients radar (J20).
- **Horloges** : une seule heure de simulation, celle du serveur (numéro du pas × dt) : le **temps de l'exercice** (journal, rejeu, machines ; l'heure UTC du GPS est la date de début de l'exercice plus ce temps). L'**heure-marée** (temps depuis la PM de Brest, § 7.7.1) part de la valeur fixée par l'instructeur et avance avec l'exercice. L'**heure d'éclairage** (soleil, lune, nuit, feux à terre) part de la date de début et avance avec l'exercice ; l'instructeur peut la changer à tout moment, sans effet sur la physique.
- **Version du protocole** (`PROTOCOLE`, 1) vérifiée à la connexion ; un ajout compatible (champ facultatif, nouveau message) garde la version, un message existant qui ne se relit plus la fait monter. **Empreinte du paquet de zone** : chaque fichier publié porte sa taille et son SHA-256, vérifié par le poste qui le lit ou le reçoit.
- **Données décrites par le serveur** : à la connexion, le serveur envoie en JSON `bienvenue`, puis la zone, les navires et la salle (description du navire, des postes de vue, des feux, de la zone et des parties du paquet). Les clients Godot ne lisent jamais les fichiers TOML. Un poste du PC du serveur lit les fichiers du paquet de zone directement ; un poste d'un autre PC les demande au serveur (`fichier`, `fichier_morceau`).
- **Ports** : TCP 47300 et UDP 47301 par défaut (`PORT_TCP_DEFAUT`, `PORT_UDP_DEFAUT`), adresse du serveur dans `config_locale.toml` ; le poste instructeur affiche l'adresse où les cabines trouvent le serveur. Le serveur n'est jamais exposé sur Internet. Le pare-feu de Windows doit laisser passer Pytheas et Phileas sur les réseaux privés (README). Le même code fonctionne sur un PC (localhost) ou en réseau.

### 4.5 Contrat des modules de forces

**État complet d'un navire (`pytheas/commun/types.py`) :** tout ce qui évolue dans le temps est dans l'état, jamais caché dans un module, pour que la copie, l'empreinte, la sauvegarde (retour arrière), le rejeu et la vectorisation voient tout.

```python
@dataclass
class EtatNavire:
    eta: ndarray         # (n, e, d, phi, theta, psi_g) : position dans le plan de calcul
                         # Nord grille–Est–Bas (§ 4.7) et angles d'Euler zyx
    nu: ndarray          # (u, v, w, p, q, r) : vitesses fond dans le repère navire
    actionneurs: ndarray # variables continues déclarées par les modules, intégrées par le même RK4 :
                         # barre réelle, pas et régime de chaque ligne, poussée des propulseurs,
                         # pression d'air de lancement, longueur de chaîne filée…
    discrets: dict       # états discrets : séquence de la machine, ancre crochée, contact, navire figé…
    aleas: dict          # états des générateurs aléatoires de ce navire (§ 4.8)
```

L'état est en **6DDL dès le départ** ; les degrés de liberté s'activent progressivement (3DDL, puis roulis, puis pilonnement et tangage, § 5.1) et un DDL gelé reste exactement nul.

**Module de forces :**

```python
class ModuleForces(Protocol):
    nom: str
    variables: tuple[str, ...]   # composantes de `actionneurs` qu'il possède
    a_des_discrets: bool         # faux : maj_discrete n'est pas appelée

    def derivees(self, etat, cmd, ctx) -> ndarray:
        """Dérivées de ses variables, intégrées par le même RK4 que le mouvement."""

    def efforts(self, etat, env, cmd, ctx) -> Efforts:
        """Efforts (X, Y, Z, K, M, N) en N et N·m, repère navire, origine O (§ 4.7).
        Publie ses grandeurs intermédiaires dans ctx (ex. n, J_P, K_T de l'hélice)."""

    def maj_discrete(self, etat, cmd, ctx) -> dict:
        """Une fois par pas, après l'intégration : fonction pure qui renvoie
        les nouveaux états discrets."""
```

- **Fonctions pures :** `derivees`, `efforts` et `maj_discrete` ne modifient pas l'état ; un module ne garde dans `self` que ses paramètres, jamais d'état évolutif.
- **Ordre d'évaluation fixé** par le registre des modules (`pytheas/serveur/physique/__init__.py`, propriété de l'agent principal). L'environnement local de chaque navire est calculé par le monde avant les modules ; ensuite : petits fonds (facteurs de correction) → machine → hélices → safrans → coque → berge → propulseurs latéraux → vent → roulis → mouillage → contacts. Chaque module lit dans `ctx` les grandeurs publiées par ceux qui le précèdent (le safran lit n, J_P et K_T de l'hélice ; l'hélice lit les corrections de petits fonds ; le roulis lit les efforts latéraux de la coque, des safrans et des propulseurs). À chaque évaluation de l'intégrateur, tous les modules publient d'abord leurs efforts, puis leurs dérivées : `derivees` peut lire ce que publient les modules suivants.
- Chaque fichier de module définit `creer(donnees) -> ModuleForces | None`, qui construit le module depuis le `navire.toml` lu (None si le navire n'a pas cet équipement) ; `pytheas.serveur.navire` les assemble.
- **`EnvironnementLocal`**, calculé par le monde pour chaque navire : hauteurs d'eau sous plusieurs points de la carène, courant à l'avant, au milieu et à l'arrière, vent vrai à 10 m et rafale, distances aux berges, profil de berge, obstacles proches (défenses, ouvrages, bouées), nature du fond, masse volumique de l'eau. Vecteurs dans le repère de calcul, sens « vers où va le fluide ».
- Chaque module peut être désactivé au lancement, jamais à chaud : option `--sans-module <module>` du serveur (répétable), notée dans la session et reprise par le rejeu ; le banc a ses propres réglages (essais, débogage, mode labo).
- **Test obligatoire :** sauvegarde puis restauration de l'état en cours de route, suite identique au bit près.

### 4.6 Arborescence

Chaque projet a son dossier dans `D:\CLAUDE_CODE\_SIMU`. Pytheas ne contient que ce qui est validé et exploitable ; le monde se produit dans Monde, dont les livrables validés par ETDEL entrent dans `Pytheas\monde\<zone>\`.

```
D:\CLAUDE_CODE\_SIMU\
├── CLAUDE.md, LISEZMOI.md         # règles lues par toutes les sessions ; plan du dossier (hors dépôt)
├── docs\                          # consignes et décisions communes à tous les projets : 00 à 90,
│                                  # recherches\, references_visuelles\ (hors dépôt)
├── Pytheas\                       # serveur de simulation, dépôt git, exploitation seulement (détail ci-dessous)
├── Phileas\                       # poste de conduite Godot, dépôt git (détail ci-dessous)
├── Monde\                         # production du monde S-57 et 3D, dépôt git local (créé au socle), outillage Python ;
│                                  # sources\ hors git (détail : § 7.11.1)
├── Gnomon\                        # dépôt du pupitre : README, NOMENCLATURE.md, electronique\ (§ 12)
├── chantiers\<nom>\               # copie de travail git temporaire d'un agent ; vide hors travail parallèle
├── chantier.py, nouveau_chantier.bat   # création et retrait des chantiers (§ 14.3)
├── captures\<sujet>\              # toutes les captures d'écran de travail, de tous les projets (hors dépôt)
└── outils\                        # blender\, jdk-17…\ et android-sdk\ (construction d'Android)
```

```
Pytheas\                           # dépôt GitHub « Pytheas » (privé)
├── README.md, README.en.md        # présentation, installation, pare-feu, attributions, marques
├── CHANGELOG.md                   # historique des versions
├── pyproject.toml                 # paquet pytheas ; extras serveur, outils, banc, dev, construction
├── config_locale.exemple.toml     # modèle versionné ; config_locale.toml reste hors git
├── lancer_pytheas.bat
├── .gitignore, .gitattributes     # fichiers jamais versionnés ; fins de ligne (CRLF pour .bat, .cmd, .ps1)
├── .claude\agents\                # fiches des agents de développement (§ 14.1) (hors git)
├── installation\                  # installer_godot, installer_dependances, construire (dossier d'essai _SIMU_ESSAI), notices
├── pytheas\
│   ├── __init__.py                # __version__ (source unique) ; OPENBLAS_NUM_THREADS=1 avant numpy
│   ├── __main__.py                # point d'entrée unique : lanceur, serveur, banc_essais, rejouer
│   ├── lanceur\                   # serveur + poste instructeur (+ cabine d'essai)
│   ├── commun\                    # PROTOCOLE_RESEAU.md, exemples_protocole\, exemples_nmea\, protocole.py,
│   │                              # types.py, geo.py, chemins.py, config.py, bibliotheque.py, zone.py,
│   │                              # bathymetrie.py, maree.py, soleil.py, lune.py, nmea.py, aleas.py, systeme.py
│   ├── serveur\                   # boucle.py (thread physique), integrateur.py, monde.py, reseau.py,
│   │   │                          # publication.py, journaux.py, salle.py, cabines.py, poste_commande.py,
│   │   │                          # poste_instructeur.py, pilote.py, contacts.py, commandes.py…
│   │   ├── physique\              # un fichier par module (§ 5) + registre dans __init__.py
│   │   ├── environnement\         # champs, vent et courant, rafales
│   │   ├── capteurs\              # mesures des instruments
│   │   ├── trafic\                # navires de trafic cinématiques (§ 9)
│   │   ├── scenario\              # exercice chargé depuis un scénario (§ 10)
│   │   └── supervision\           # console facultative (processus séparé)
│   ├── outils\                    # zone_essai, lecture et rendu S-57 (instructeur), opencpn, import et
│   │                              # estimation des navires, rejouer, mesure_charge : python -m pytheas.outils.…
│   └── banc_essais\               # essais, rapports, fiches de manœuvre : python -m pytheas.banc_essais
├── monde\<zone>\                  # zones validées, livrables de Monde (contrat du § 7.12, § 7.16), hors git ;
│                                  # essai : zone synthétique, zone.toml versionné (zone_essai.py), paquet\ hors git,
│                                  # gardée jusqu'à la validation du Havre, puis retirée
├── navires\<id>\                  # navire.toml (versionné) ; modele_importe.glb, manifeste.json,
│                                  # vue_*.png, vues.json (hors git, § 8)
├── modeles_tiers\                 # hors git, chaque élément avec son source.toml : passerelles\<console>\
│                                  # (consoles de timonerie), navires_recus\<navire>\ (fichiers reçus, § 8)
├── bibliotheque\                  # cabines\ (configurations d'exemple), modeles_tiers_exemple\ (source.toml)
└── enregistrements\               # hors git : sessions\, scenarios\ (instructeur), cabines\, banc_essais\,
                                   # fiches\, rapports\
```

```
Phileas\                           # dépôt git du projet Godot 4.7.2 : Phileas et Pytheas Instructeur
├── project.godot                  # numéro de version de Pytheas
├── socle\                         # repere.gd (seule conversion de repère), geo.gd, unites.gd,
│                                  # predicteur_ecdis.gd, rendu, ciel, feux…
├── reseau\                        # client_pytheas.gd, protocole.gd, json_strict.gd, nmea.gd, paquet_zone.gd
├── poste\                         # cabine : conning\, appareils\, instruments\, vue3d\, carte, commandes…
├── instructeur\                   # poste instructeur : carte marine, configurateur, environnement, trafic
├── navires3d\                     # modèles 3D des navires, livrées, vitrine (vues des fiches)
├── entrees\, outils\
└── addons\                        # godot_ocean_waves (versionné)
```

- Racine du code Python (`pytheas/commun/chemins.py`) : le dépôt en développement, le dossier de `Pytheas.exe` une fois construit (`RACINE`, `RACINE_ZONES` = `monde\`, `RACINE_NAVIRES` = `navires\`). Phileas cherche les modèles importés des navires et les consoles dans `..\Pytheas`, à côté de son projet ou de son exécutable.
- Dossiers partagés entre chantiers par des liens : § 14.3.
- **Fichiers au plus juste :** un fichier converti n'est jamais recopié dans un second dossier, on y renvoie ; les fichiers peuvent être renommés pour être compréhensibles.
- Chaque sous-paquet Python lançable a un `__main__.py` ; les outils se lancent par `python -m pytheas.outils.…`. Les clients Godot se lancent depuis l'éditeur, par la ligne de commande (`godot --path Phileas` depuis `_SIMU`, options après `--`) ou par les exécutables exportés.

### 4.7 Conventions

**Unités :** SI en interne. Affichage marin : nœuds, degrés, milles avec décimales ; mètres pour le tirant d'eau, la sonde et la distance au quai ; jamais d'encablures. L'affichage marin est fait par les clients.

**Géodésie — WGS84 pour tout ce qui sort :** scénarios, relevés, `zone.toml`, GNSS (projection inverse de la position du navire), NMEA, AIS, cellules S-57, OpenCPN et journaux sont en latitude et longitude WGS84 (affichage en degrés et minutes décimales).

**Plan de calcul — Lambert Manche** (définition PROJ et emprise : § 7.3.1) : le moteur, le radar et le monde calculent dans un seul plan pour toute la Manche. Coordonnées en mètres, x vers l'Est, y vers le Nord grille, positives sur toute la région. Altération ≤ 0,03 % sur l'emprise ; convergence de −3,9° aux Scilly à +2,8° à Dunkerque, +1,1° au Havre (PROJ).
- **Module géo unique**, `pytheas/commun/geo.py` (§ 7.12.2) : il tourne dans le serveur et Monde l'emploie, sans copie ; en numpy pur comme tout le cœur commun (§ 3), vérifié contre PROJ ; son pendant GDScript pour l'affichage est `Phileas/socle/geo.gd`.
- **Caps :** convergence γ > 0 quand le Nord grille est à l'Est du Nord vrai (à l'Est du méridien 1°20′ O) ; cap grille ψ_g = ψ − γ, ψ cap vrai, signe fixé et testé par le module. Cap compas = ψ − variation (WMM à la date de l'exercice) − déviation (propre au navire).

**Repères :**
- **Origine O du navire :** milieu de Lpp, plan diamétral, flottaison au repos. Centre de gravité G = (x_G, 0, z_G), déclaré dans `navire.toml`. Toutes les positions (hélices, safrans, propulseurs, écubiers, antennes, postes de vue, feux) sont données dans ce repère.
- **Repère navire :** x avant, y tribord, z bas.
- **Repère de calcul :** Nord grille–Est–Bas (n, e, d), avec (n, e) = (y, x) du Lambert Manche. Angles d'Euler zyx (ψ_g, θ, φ) entre ce repère et le repère navire (Fossen 2011, chap. 2). Le repère E, N, z haut ne sert qu'au module géo et à l'affichage (z_haut = −d).
- **Signes :** K > 0 = gîte sur tribord ; M > 0 = cabrage (l'avant se lève) ; N > 0 et r > 0 = abattée sur tribord ; barre δ > 0 = barre à tribord (abattée sur tribord). Pilonnement positif vers le bas.
- **Cinématique horizontale :** ṅ = u·cos ψ_g − v·sin ψ_g ; ė = u·sin ψ_g + v·cos ψ_g ; ψ̇_g = r (à plat). Le moteur intègre le cap grille sans bornes (normalisé à l'affichage seulement) ; le cap vrai ψ = ψ_g + γ en est déduit pour le gyro et l'affichage.
- **Tests de signes** obligatoires pour chaque module (§ 14.2).
- **Repère d'affichage Godot** (Y vers le haut, repère direct, l'avant d'un objet vers −Z) : X_godot = e (Est), Y_godot = −d (haut), −Z_godot = n (Nord). Un navire modélisé l'avant vers −Z reçoit une rotation de lacet `rotation.y = −ψ_g`. Le roulis et le tangage passent par la même conversion : la matrice C = [[0, 1, 0], [0, 0, −1], [−1, 0, 0]] (det C = +1) envoie à la fois (n, e, d) sur (X, Y, Z) Godot et les axes navire (x avant, y tribord, z bas) sur les axes locaux du modèle (avant −Z, tribord +X, haut +Y) ; la base Godot du navire vaut donc **B = C·R·Cᵀ**, R = Rz(ψ_g)·Ry(θ)·Rx(φ), qui se réduit à `rotation.y = −ψ_g` à plat. Godot standard calcule en simple précision : la vue 3D garde le navire joué à l'origine de la scène et déplace le monde (origine flottante). Cette conversion est écrite **une seule fois** (`Phileas/socle/repere.gd`) et vérifiée sur des cas connus (navire au Nord, à l'Est, gîté sur tribord, cabré).

**Vitesses :** corps rigide sur la vitesse fond ν ; masses ajoutées et efforts hydrodynamiques sur la vitesse relative à l'eau ν_r = ν − ν_c (courant exprimé dans le repère navire). Équations complètes au § 5.2.

**Références verticales** (§ 7.3.4) : le moteur compte les cotes (terrain, fond, ouvrages) depuis le **niveau moyen** (NM), zéro du monde 3D ; profondeur = niveau de la mer − cote du fond. Sondes S-57 sous le **ZH** (BM du coefficient 120) ; trait de côte et hauteurs des feux, amers et ponts sur la **PM du coefficient 95** ; altitudes nationales ramenées au NM par le module.

**Code :** identifiants en français sans accents, notations MMG conservées (X_H, Y_R, N_P, v_m…). En-têtes : § 3.

**Libellés :** tout ce qui est à bord en anglais, avec le point décimal des appareils ; accueil, menus propres à Phileas et poste instructeur en français (§ 3).

**Scripts `.bat` :** ASCII pur, commentaires `rem` en français sans accents, `setlocal`, chemins pris depuis `%~dp0`, Python appelé par `py -3` puis `python`, `pause` à la fin, sauf avec l'argument `sans_pause` (appel depuis un autre script). En-tête : § 3.

**Numéro de version :** `X.Y.Z` ; Z monte pour une correction, Y pour une fonction ou un comportement nouveau et au moins à chaque jalon livré, X quand les fichiers de bibliothèque, les enregistrements ou le protocole d'une version précédente ne se relisent plus (`0.x` tant que le simulateur n'est pas jouable). Le numéro vit à un seul endroit, `__version__` dans `pytheas/__init__.py`, recopié dans `Phileas/project.godot`, les deux README et `CHANGELOG.md`.

### 4.8 Déterminisme et temps réel

**Déterminisme :**
- Pas fixe de 20 ms (`PAS_NOMINAL`), intégration RK4.
- Chaque commande est appliquée au début d'un pas et journalisée avec le numéro de ce pas.
- **Un générateur aléatoire par sous-système et par navire** (`numpy.random.SeedSequence` dérivé de la graine, du navire et du sous-système, `pytheas/commun/aleas.py`), jamais de générateur partagé : ajouter un capteur ne change pas les rafales. Les états des générateurs font partie de l'état sauvegardé.
- Chaque balayage radar est calculé sur l'instantané d'un numéro de pas donné, avec un générateur dérivé de (graine, numéro de balayage). Le radar ne rétroagit jamais sur la physique ; aucun prédicteur ne simule en accéléré.
- Pas de `parallel` ni de `fastmath` dans le cœur physique.
- Rejeu identique au bit près sur la même machine, avec les mêmes versions de Python et des bibliothèques : c'est ce qui rend possible le retour arrière et le rejeu des sessions archivées (§ 10.3).
- Phase d'essai (ETDEL, 14/11/2026) : une session archivée par une version antérieure n'a pas à se rejouer au bit près quand on modifie ou retire quelque chose ; pas de code de compatibilité ajouté pour elle (ceux de `pytheas/outils/rejouer.py` restent).

**Temps réel sous Windows :**
- Boucle physique dans un **thread dédié** (`pytheas/serveur/boucle.py`), hors asyncio, cadencée par `time.sleep` (minuterie haute résolution sous Windows) et `time.perf_counter`, avec accumulateur. En surcharge ordinaire, la boucle rattrape par tours d'au plus 0,1 s d'horloge et relit pause et accélération à chaque tour, sans sauter ni réordonner aucun pas ; le retard courant est mesuré et publié, jamais masqué (bandeau de la cabine au-delà de 0,5 s). Après un gel de la machine (saut d'horloge de plus de 1 s entre deux tours, seuil `# ESTIME`) ou à la sortie de pause, le temps non calculé est abandonné, pas rattrapé : l'heure de simulation reprend là où elle s'était arrêtée (ETDEL, 01/12/2026) ; le temps abandonné est cumulé, publié (`etat.retard_abandonne`) et affiché au poste instructeur. Le rejeu au bit près n'en dépend pas : le journal porte les numéros de pas. asyncio sert uniquement au réseau.
- Points d'entrée protégés par `if __name__ == "__main__":` et `multiprocessing.freeze_support()` (processus lancés en mode « spawn » sous Windows et dans les exécutables).
- `OPENBLAS_NUM_THREADS=1` (et `MKL_NUM_THREADS`, `OMP_NUM_THREADS`, `NUMEXPR_NUM_THREADS`) fixé avant l'import de numpy, dans `pytheas/__init__.py`, donc dans le serveur et ses sous-processus.
- Dès son démarrage, le serveur se retire du bridage d'exécution que Windows impose aux processus d'arrière-plan (EcoQoS : vitesse d'exécution et résolution de minuterie ; `pytheas/commun/systeme.py`, `soustraire_au_bridage(BRIDAGE_SERVEUR)`). Un refus du système (Windows antérieur à 10 version 1709) est sans conséquence ; le réglage ne passe pas aux sous-processus.

## À faire

### 0.25.0 — Réorganisation
- `.gitignore` de Pytheas : retirer `donnees/` et `bibliotheque/zones/*/paquet/`.
- `README.md` et `README.en.md`, § 9 et § 10, en accord avec le § 3 : noms, logos et livrées réels admis ; données non ouvertes d'ETDEL jamais publiées ; décor modélisé de zéro ; sans nommer de fichier non publié (reste du README : document 90).
- Commentaires qui citent `docs/questions_en_attente.md`, à repointer vers le § ou la question ouverte du document de domaine, ou à retirer si la question est close : `navires/ferry_eflexer/navire.toml:73`, `navires/peche_chalutier/navire.toml:96`, `Phileas/navires3d/gabarits.gd:1319`, `pytheas/banc_essais/fiches.py:32`, `pytheas/commun/types.py:155`.
- `PROTOCOLE_RESEAU.md`, § 12 : ne garder que les écarts au § 4.4 en vigueur (rôle observateur, diffusion de présence non planifiée).
- Message et aide de `--supervision` (`pytheas/serveur/__main__.py`) : console non écrite, sans renvoi au jalon J6.

### 0.28.0 — Monde, phase 0 : socle
- Côté moteur (§ 7.13.1, étapes 3 et 7) : le Lambert Manche est écrit dans `pytheas/commun/geo.py` (`PlanMonde`, sous l'interface de `PlanCalcul`) et dans `Phileas/socle/geo.gd`, contrôlé contre PROJ dans les deux sens, sur les branches de chantier `chantier/geo_monde` et `chantier/monde`, à fusionner. Reste : une zone au contrat du monde, repérée par son `monde.json`, chargée et calculée dans ce plan à côté du format actuel ; la zone d'essai garde son plan local jusqu'à son retrait (§ 7.16), pour que le banc d'essais ne change pas ; cotes au NM et marée VE/ME dans `maree.py`, `bathymetrie.py` et `zone.py` (§ 4.7).

### 0.29.0 — Monde, phase 1 : Le Havre pilote
- Protocole : description de la zone et fichiers transmis aux postes d'après le contrat du monde (§ 4.4, § 7.12.1).

## Questions ouvertes

1. **Licence du code** : choix d'ETDEL. Défaut : aucun fichier `LICENSE` ; binaires et sources partagés avec son cercle proche ; badge « licence à définir » dans les README.
2. **Console de supervision et rôle observateur** : aucune version de la feuille de route ne les porte. Défaut : la console reste facultative et non planifiée ; `--supervision` signale qu'elle n'est pas écrite.
3. **Codage des flux UDP** : JSON à 10 Hz (§ 4.4). Un codage binaire est-il à prévoir pour le trafic en nombre ? Défaut : JSON.
4. **Police embarquée** (Noto Sans, OFL) pour les accents et les symboles ° ′ ″ : faut-il l'embarquer dans Phileas ? Défaut : police par défaut de Godot et polices du système (`SystemFont`, `Phileas/poste/habillage.gd`), aucune police embarquée.
5. **Message TCP qui ne se code pas** (ligne au-delà de `TAILLE_MAX_LIGNE`, 512 Kio : environ 110 E-Flexer) : la préparation, le lancement ou l'ajout en direct sont déjà appliqués quand le serveur le découvre ; le poste reçoit une erreur alors que l'exercice a changé. Défaut : laissé tel quel, hors d'atteinte d'un trafic réaliste ; à rendre atomique (message codé avant d'appliquer) si un cas réel l'atteint.
6. **Zone `essai` en Lambert Manche** (fait le 15/11/2026) : à 46° N, hors de l'emprise, elle garde ses positions WGS84 ; cap grille décalé de 3,56°, distances vraies en 1/k (−0,196 %) ; ses anciennes sessions ne se rejouent plus. Défaut : gardée ainsi jusqu'à son retrait (§ 7.16).
7. **Facteur d'échelle du plan dans le moteur** : la vitesse fond est intégrée dans le plan sans le facteur k de la projection (écart de distance d'au plus ±0,013 % dans la Manche, −0,196 % sur la zone `essai`). Défaut : non appliqué, comme aujourd'hui sur les zones du monde ; l'appliquer serait une décision de physique (règle 1), à prendre par ETDEL.

## Références

### Documents utilisés
- Règles du projet, `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` : règles absolues, conventions, ce qui ne part jamais sur GitHub.
- Décisions d'ETDEL en vigueur : projets séparés (Pytheas, Phileas, Monde, Gnomon), monde repris de zéro selon la procédure, géodésie en Lambert Manche, références verticales et marée de la procédure, décor modélisé de zéro, tests à refaire, feuille de route 0.25.0 à 0.45.0 ; mémoire du projet (serveur monde réel en direct, public et devise, simulateur sans missions, réutiliser l'existant, GitHub : le résultat seulement, aucun fichier publié ne nomme l'outil, fichiers au plus juste, dépôts privés sur le compte `theptitprince`, Gnomon joystick USB).
- ETDEL — *Procédure de référence — Monde de simulation S-57 et 3D* : Lambert Manche, GPS et caps, repères 3D, référentiel vertical, marée, sources, interfaces avec le moteur.
- `docs/90_organisation.md` (§ 14.1, § 14.3 à § 14.5, À faire) et `CHANGELOG.md`.
- `pytheas/commun/PROTOCOLE_RESEAU.md` (protocole 1) et `pytheas/commun/protocole.py` (constantes).
- Code relevé : `pyproject.toml`, `.gitignore`, `.git/info/exclude`, `.git/hooks/commit-msg`, `pytheas/__init__.py`, `pytheas/__main__.py`, `pytheas/commun/chemins.py`, `geo.py`, `maree.py`, `bibliotheque.py`, `pytheas/serveur/__main__.py`, `pytheas/outils/estimer_navire.py`, `installation/construire.ps1`, `installer_godot.ps1`, `installer_dependances.bat`, `config_locale.exemple.toml`, `monde/essai/zone.toml`, `Phileas/project.godot`, `Phileas/.gitignore`, `Phileas/socle/geo.gd`, `Phileas/socle/repere.gd`, `Phileas/navires3d/modele_tiers.gd`, `Phileas/navires3d/vitrine.gd`, `chantier.py`, `.venv/pyvenv.cfg` (Python 3.15.0) ; arborescences de `_SIMU`, `Pytheas`, `Phileas`, `Monde`, `Gnomon` et `outils` ; dépôts distants de chaque projet.
- Calculs PROJ (pyproj) sur le Lambert Manche : altération et convergence sur une grille de l'emprise, au Havre, à Dunkerque, aux Scilly et au centre de la zone d'essai.
- `docs/recherches/ressources_libres.md` : licences des ressources reprises, OpenBridge (AGPL-3.0 pendant 180 jours puis Apache-2.0).

### Documents utiles
- Kongsberg — *K-Sim Navigation*, *K-Sim Instructor System* : source d'inspiration (fonctions, § 1).
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control*. Wiley.
- Snyder J. P. (1987). *Map Projections — A Working Manual*. USGS Professional Paper 1395 (conique conforme de Lambert, convergence). https://pubs.usgs.gov/publication/pp1395
- NOAA NCEI et BGS — *World Magnetic Model*. https://www.ncei.noaa.gov/products/world-magnetic-model
- PROJ — *Lambert Conformal Conic*. https://proj.org/en/stable/operations/projections/lcc.html
- SHOM — *Références Altimétriques Maritimes*, Licence Ouverte 2.0. https://www.data.gouv.fr/datasets/references-altimetriques-maritimes
- SHOM — *Les références verticales maritimes* (CNIG). https://cnig.gouv.fr/IMG/documents_wordpress/2015/03/Les-references-verticales-maritimes.pdf
- IETF — RFC 8259, *The JavaScript Object Notation (JSON) Data Interchange Format*, 2017. https://www.rfc-editor.org/rfc/rfc8259
- IEC 61162-450, *Maritime navigation and radiocommunication equipment and systems — Digital interfaces — Multiple talkers and multiple listeners — Ethernet interconnection*.
- Python — documentation de `time`, `threading`, `multiprocessing` (mode « spawn ») et `asyncio`. https://docs.python.org/3/
- Godot Engine — documentation (repère 3D, fenêtres multiples, réseau UDP/TCP, chargement glTF à l'exécution, export Windows et Android). https://docs.godotengine.org
- DNV-ST-0033 — *Maritime simulator systems*.
