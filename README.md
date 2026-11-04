<!-- ETDEL © 2026 — présentation de Pytheas (français, fait foi) -->
<div align="center">

# Pytheas — simulateur de passerelle et de manœuvre

**La physique d'abord : un navire qui répond comme le vrai, puis la passerelle autour.**

![Version](https://img.shields.io/badge/version-0.23.0-2ea44f)
![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![Godot](https://img.shields.io/badge/Godot-4.7-478CBF?logo=godotengine&logoColor=white)
![numpy](https://img.shields.io/badge/numpy-RK4%206DDL-013243?logo=numpy&logoColor=white)
![Plateforme](https://img.shields.io/badge/plateforme-Windows%2010%2F11-4a4a4a)
![Licence](https://img.shields.io/badge/licence-%C3%A0%20d%C3%A9finir-lightgrey)
![Statut](https://img.shields.io/badge/statut-J1b%20clos-2ea44f)

</div>

**Français** · [English](README.en.md)

---

> [!NOTE]
> **Jalon J1b (poste 2D minimal) clos : les navires se conduisent au clavier et à la souris sur une carte 2D**,
> dans une zone d'essai fictive, à travers le réseau, même sur un seul PC, avec un vent et un courant uniformes
> réglables à chaud. La physique du KVLCC2
> est celle du jalon J1 (modèle MMG : coque, hélice, safran ; 18 grandeurs sur 20 dans les tolérances des
> valeurs publiées, tous les critères OMI tenus), plus les efforts du vent (Fujiwara et al., 2005). Deux autres
> navires : un ferry bi-hélice de 100 m à propulseur d'étrave (0.5.0), conforme au calcul publié de ses auteurs,
> et un ferry classe E-Flexer estimé (0.6.0) à pas variable. **Depuis la 0.7.0 (jalon J4), les trois navires battent
> en arrière** : hélice en quatre quadrants, coque de basse vitesse, machines dynamiques (inversion du KVLCC2 à l'air de
> lancement, pas variable en modes combiné et manœuvre) ; le poste trace un prédicteur ECDIS. Pas encore de petits
> fonds ni de vraie zone : ils arrivent aux jalons suivants.

Pytheas est un simulateur de passerelle et de manœuvre pour navires de commerce, inspiré dans son
fonctionnement des simulateurs professionnels (fonctions, pas noms ni interfaces). Un **serveur de
simulation sans écran**, écrit en Python, calcule tout : physique du navire, environnement, capteurs,
radar, prédicteurs de manœuvre, scénarios. Des **clients d'affichage**, écrits avec Godot 4, montrent la
passerelle et transmettent les commandes, sur un ou plusieurs écrans, sur un ou plusieurs PC.

Principe technique : **Python calcule, Godot affiche.** Tout passe par le réseau, même sur un seul PC.

Version actuelle : 0.23.0 — l'historique des livraisons est dans [CHANGELOG.md](CHANGELOG.md).

| Passerelle 3D de l'E-Flexer, force 3, ferry et pétrolier en vue | Force 7, ciel couvert et pluie |
|---|---|
| ![Vue de la timonerie de l'E-Flexer par force 3, un ferry et le KVLCC2 au loin](illustrations/passerelle_jour.png) | ![Vue de la timonerie par force 7 sous la pluie, moutons et traînées d'écume](illustrations/passerelle_force7_pluie.png) |

| Nuit : feux de route vus de l'aileron | Ferry classe E-Flexer (modèle 3D du simulateur) |
|---|---|
| ![Vue de nuit depuis l'aileron bâbord, feux de route des autres navires](illustrations/passerelle_nuit_feux.png) | ![Ferry classe E-Flexer vu de trois quarts avant](illustrations/eflexer.png) |

| Conning : onglet Conduite | Conning : onglet Feux et marques de jour |
|---|---|
| ![Conning : cap, giration, vitesses, régimes et pas, leviers, safrans et propulseurs d'étrave](illustrations/conning_conduite.png) | ![Conning : feux sur le navire vu de dessus, mât de signalisation, programmes et marques de jour](illustrations/conning_feux.png) |

| Poste instructeur : préparation de l'exercice | |
|---|---|
| ![Poste instructeur : environnement, heure de début, navires placés et attribués aux cabines](illustrations/poste_instructeur.png) | |

*Captures de la version 0.15.1 sur la zone d'essai, entièrement fictive (Port de la Rade), niveau de rendu standard.*

## Sommaire

- [1. Les composants](#1-les-composants)
- [2. Avancement](#2-avancement)
- [3. Prérequis](#3-prérequis)
- [4. Installation](#4-installation)
- [5. Utilisation](#5-utilisation)
- [6. Architecture](#6-architecture)
- [7. Conventions](#7-conventions)
- [8. Déterminisme et temps réel](#8-déterminisme-et-temps-réel)
- [9. Données, sources et attributions](#9-données-sources-et-attributions)
- [10. Marques citées](#10-marques-citées)
- [11. Licence](#11-licence)
- [Références](#références)

## 1. Les composants

| Nom | Rôle | Origine du nom |
|---|---|---|
| **Pytheas** | La suite et son serveur de simulation (Python, dossier `pytheas/`) | Pythéas le Massaliote, navigateur grec, le premier à relier les marées à la Lune |
| **Phileas** | Le poste de conduite (Godot 4, dossier `phileas/`) : vue passerelle, ECDIS, radar, conning, commandes | Phileas Fogg, le voyageur de Jules Verne : celui qui est à la manœuvre |
| **Gnomon** | Le pupitre matériel (barre, leviers, servomoteurs, firmware), dans un dépôt séparé | L'instrument avec lequel Pythéas mesurait la latitude |

Première zone prévue : Calais. Navire de validation : KVLCC2. Premier navire joué : ferry classe E-Flexer.

## 2. Avancement

| Jalon | Contenu | État |
|---|---|---|
| **J0 Fondations** | État 6DDL, contrat des modules, RK4, boucle temps réel, géodésie, format `navire.toml`, squelette Godot | **livré (0.1.0)** |
| **J1 KVLCC2 en eau profonde** | Coque MMG, hélice, safran ; giration et zig-zag comparés aux valeurs publiées | **livré (0.2.1)** : 18/20 dans les tolérances, 2 écarts consignés |
| **J1b Poste 2D minimal** | Protocole réseau v0, poste tout-en-un 2D, zone d'essai synthétique, lanceur, exécutables ; vent et courant réglables, prédicteur de manœuvre, journaux de session et rejeu | **livré (0.3.0), complété (0.4.0)**, à valider |
| Bi-hélice (hors jalon) | Ferry bi-hélice de 100 m (Okuda et al., université d'Hiroshima) : deux lignes d'arbres, safran équivalent, propulseur d'étrave ; touches reconfigurables, pupitre vu du haut | **livré (0.5.0)** : giration et zig-zags conformes au calcul publié |
| E-Flexer (avance sur J5) | Ferry classe E-Flexer estimé : deux hélices à pas variable (série B), safrans séparés à volet, trois propulseurs d'étrave, machine limitée à 12 600 kW par ligne, résistance de Holtrop et Mennen calée sur 22,4 nœuds | **livré (0.6.0)**, marche arrière en 0.7.0 ; sans petits fonds |
| **J4 Marche arrière et basse vitesse** | Hélice en quatre quadrants, coque de basse vitesse raccordée au MMG, machines dynamiques (KVLCC2 réversible à air de lancement, inversion du ferry d'Hiroshima, E-Flexer en modes combiné et manœuvre), leviers continus ; prédicteur ECDIS tracé par le poste | **livré (0.7.0)**, 4 écarts consignés, à valider |
| **J2 Banc d'essais complet** | Rapport complet par une seule commande (tous navires, essais J1 et J4 : trajectoires, séries, conformité, références) ; diagnostic de l'écart de giration sur tribord | **livré (0.8.0)** : 0 non-conformité, 10 écarts consignés ; cause de l'écart tribord établie (sillage de l'hélice en giration), consignée comme limite de reproduction |
| **J3 Roulis 4DDL** | Roulis couplé (Okuda et al. 2019) : gîte en giration et sous le vent, effet de la gîte sur la manœuvre (ferry d'Hiroshima), gîte au conning ; banc : extinction, giration, vent de travers | **livré (0.9.0)**, à valider : gîte en giration du bon côté, période cohérente avec GM, maquette du ferry à −0,72° pour −0,73° publiés |
| **J5 Petits fonds** | Corrections h/d de la coque, du sillage, de la succion et de la résistance (Kijima, Ankudinov, Amin et Hasegawa, Lackenby), squat de Barrass ; zone d'essai : chenal dragué balisé et petits fonds ; sonde, hauteur sous quille et squat au conning, isobathes et sondes sur la carte | **livré (0.10.0)**, à valider : KVLCC2 plus stable de route et au diamètre tactique doublé à h/T = 1,2, giration du ferry d'Hiroshima en petits fonds à ±10 % du calcul publié ; écart consigné sur la perte de vitesse |
| **J12a Passerelle 3D (zone d'essai)** | Vue 3D de la timonerie et des ailerons, regard sur 360°, jour, crépuscule, nuit, brume ; feux selon leur rythme et leur portée, bouées, amers, alignement ; port fictif de la zone d'essai ; mini-carte et pupitre en incrustation | **livré (0.11.0)**, à valider |
| **J5b Fiches des navires** | Une fiche PDF de manœuvre par navire joué (KVLCC2, ferry d'Hiroshima, E-Flexer), générée par le banc d'essais : résumé façon affiche de timonerie, puis livret de manœuvre (vitesses par position, machine, girations, arrêts, zig-zags, petits fonds, squat) ; valeurs du simulateur, estimations marquées | **livré (0.12.0)**, à valider ; vent de travers limite non calculé |
| **J6a Poste instructeur et cabines** | Pytheas (serveur et poste instructeur qu'il ouvre lui-même, avec une clé secrète) séparé de Phileas (cabine élève) ; l'instructeur choisit la zone, place les navires d'un clic sur la carte, les attribue aux cabines, règle l'environnement et l'heure de début, lance, met en pause, arrête, enregistre ou charge un scénario ; plusieurs navires joués, une cabine par navire, plusieurs fenêtres par cabine (tout-en-un, conning, vue 3D ; ECDIS et radar à venir) ; contacts : échouage, abordage, défense surchargée ou ouvrage heurté figent le navire, libéré par l'instructeur ; défenses physiques, ducs-d'Albe et bassin d'évitage au Port de la Rade ; propulseurs d'étrave à commande commune ; construction en deux dossiers | **livré (0.13.0)**, à valider |
| **J7 Conning et onglets** | Conning compact à cadrans ronds (cap sur rose, giration, régime et pas de chaque ligne, jauge de charge), rangée d'états et d'alarmes et commandes du pupitre, thème sombre et thème clair ; onglets Sondeur (profondeurs, historique du fond, alarmes réglées par l'élève), Feux (tableau des feux de navigation, état publié par le serveur), Signaux (sifflet et signaux du RIPAM, entendus par toutes les cabines selon la distance), Vue (point de vue et regard de la vue 3D, même sur un autre PC), Mouillage et Amarrage à venir ; chaque onglet est aussi une fenêtre, et une fenêtre peut en regrouper plusieurs ; plages de manœuvre avant et arrière | **livré (0.14.0)**, à valider |
| **J8 Navires réalistes et vue 3D améliorée** | Navires générés à l'échelle de leur description (coque à formes réelles, superstructures, cheminées, mâts, apparaux, fenêtres) : E-Flexer, KVLCC2, ferry de 100 m, aux couleurs de livrées sans nom ni logo ; feux de navigation des navires en 3D (secteurs, portée, feu de manœuvre avec le sifflet) ; trois niveaux de rendu (compatibilité par défaut, standard, élevé) ; mer refaite, sillage, ciel à nuages, lune et étoiles ; relief, quais, bâtiments et amers détaillés ; balisage AISM à taille réelle ; jumelles ; mini-carte déplaçable ; timonerie meublée | **livré (0.15.0)**, à valider |
| Retouches de J7 et J8 | Ferry classe E-Flexer refait d'après la classe réelle (ailerons fermés), noms et logos retirés des navires, marques de jour en 3D, cohérence des modèles revue pièce par pièce ; eau par spectre selon le vent et le courant (océan FFT aux niveaux standard et élevé), moutons, écume, couleur selon le temps, pluie ; conning en synoptique (boutons lumineux sans texte, alarmes par onglet), onglet Feux refait, pilote automatique, propulseurs d'étrave au choix (en mode manœuvre seulement sur l'E-Flexer), safrans couplés ou découplés, sondeur avant et arrière ; ECDIS provisoire (carte 2D du navire propre) ; points de vue au bordé des plages de manœuvre ; réglages de rendu dans la cabine ; adresse du serveur au poste instructeur | **livré (0.15.1)**, à valider |
| **J9a Instruments et commandes séparés de la vue** | Deux flux du serveur : « monde » pour les vues, « instruments » (commandes, alarmes) et NMEA 0183 au format IEC 61162-450 (mesures des seuls instruments en service, AIS) pour les fenêtres d'instruments, qui ne reçoivent jamais la vérité ; deux applications, **Phileas Vue** (3D, plein écran ; rôle vue + conning sur un écran) et **Phileas Instruments** (conning, onglets, instruments, ECDIS provisoire, sans 3D) ; nouveaux instruments GPS, loch Doppler, anémomètre, gyrocompas, compas magnétique (déclinaison et déviation), clinomètre, transpondeur AIS, chacun avec son interrupteur, dans le langage d'OpenBridge ; instruments en service par navire ; poste aux commandes et prise de commande ; déroulé en quatre temps (chargement, lancement en pause, déclenchement, en direct) ; heure d'éclairage réglable à chaud ; pilote sur gyro ou compas, consigne au dixième, loi revue ; ECDIS provisoire par OpenCPN sur cartes S-57 de la zone d'essai | **livré (0.16.0)**, à valider |
| **J9b Cabine dessinée, panoramique, Android** | Phileas lancé sur chaque écran de la cabine s'annonce et affiche son grand numéro ; au poste instructeur, onglet Cabines : plan de la cabine vu de dessus, écrans placés, nommés, rôles et onglets au choix, bascule en simulation ; configurations enregistrées par cabine et type de navire (export, import) ; écrans reconnus d'une séance à l'autre ; vue panoramique raccordée (azimut et champ déduits de la place de l'écran, regards et jumelles liés) ; onglets libres (Conduite seule, ou n'importe quels onglets) ; commandes redessinées dans le langage d'OpenBridge ; Phileas Instruments sur Android (tablette, téléphone) | **livré (0.17.0)**, à valider |
| **J10 Navires PNJ à trajectoires** | Au poste instructeur, navires sans cabine (PNJ) ajoutés ou retirés en préparation comme en direct (modèle, livrée au choix ou au hasard, position d'un clic, cap, vitesse) ; route tracée sur la carte (points tournants, vitesse par segment, départ à une heure donnée, attente à un point, rayon ou angle de barre de giration, fin : stopper, boucler, disparaître), modifiable en direct ; PNJ cinématiques (segments et arcs, vitesse fond, accélérations douces, mouvements illustratifs selon la mer ; ni barre ni hélice : allègement du processeur), figés par un abordage ; feux et marques des PNJ tenus par le serveur (nuit, visibilité réduite, échoué) ; plusieurs livrées par modèle ; chalutier de 16 m jouable et PNJ ; carte du poste instructeur plus fine ; écrans à plat au configurateur ; chaîne d'import des modèles 3D téléchargés (glTF, Collada), nos modèles en secours | **livré (0.18.0)**, à valider |
| **J11 Calais schématique** | Zone de Calais (ancien port et Calais Port 2015, chenal d'accès, Ridens, approches) construite par l'**atelier de zones** (`python -m pytheas.outils.construire_zone --zone calais`) depuis un extrait figé d'OpenStreetMap / OpenSeaMap (trait de côte, bassins, jetées, bâtiments du port, balisage et feux) et le MNT TANDEM du SHOM (fonds au zéro hydrographique par les RAM du SHOM) : physique (fonds, terres, ouvrages), cellule S-57 pour OpenCPN, carte des cabines et décor 3D simple tirés du même extrait ; marée à une hauteur fixe (zone ou scénario) ; **carte marine S-57 au poste instructeur** (lecteur S-57, rendu dans l'esprit S-52 jour, crépuscule et nuit, traits fins, sondes, balisage, feux et secteurs, canevas) ; deux scénarios d'exemple ; ne pas utiliser pour la navigation | **livré (0.19.0)**, à valider |
| **J11b Instruments à l'image des appareils réels** | Appareils de passerelle redessinés d'après leur description publique (façade, touches, écran, menus simplifiés ; sans logo) : AIS Furuno FA-170 (traceur, listes des cibles et des cibles dangereuses, CPA et TCPA calculés par l'appareil sur les messages reçus, données de voyage), sondeur FE-700, afficheur à distance RD-50 (vent, cap, barre, giration, vitesse, fond), loch Doppler DS-80, GPS GP-170 (MOB, trace), pilote Sperry Marine NAVIPILOT 4000 (cap au bouton rotatif, préaffichage, virage au taux ou au rayon, TAKE OVER) et son sélecteur de barre, automate de signaux sonores à la manière de Zöllner (règles 34 et 35, automatique, SOS), tableau des feux à la manière du Glamox / Aqua Signal NL95 ; gradation jour, crépuscule, nuit ; alarmes de l'appareil ; chaque appareil est un onglet au choix à côté des instruments OpenBridge, plusieurs appareils côte à côte sur un écran (pupitre d'exemple) | **livré (0.20.0)**, à valider |
| **J11c Zones Pas-de-Calais et baie de Seine** | Deux grandes zones réelles construites par l'atelier de zones en données ouvertes : **Pas-de-Calais** (de 10 milles au Nord de Dunkerque à 10 milles au Sud du cap Blanc-Nez, de Folkestone à la frontière belge : Dunkerque Est et Ouest, Gravelines, Calais, Douvres, Folkestone, DST du détroit) et **baie de Seine** (de 10 milles au Nord d'Antifer à Deauville : Antifer, Le Havre et Port 2000, Honfleur, Trouville-Deauville, l'estuaire et la Seine jusqu'en amont de Port-Jérôme) ; fonds de plusieurs MNT fusionnés par priorité (SHOM TANDEM, HOMONIM et Litto3D, EMODnet, IGN), sondes au zéro hydrographique de chaque port, chenal de la Seine à sa cote publiée ; plusieurs cellules S-57 (côtière, approches, ports) pour OpenCPN et le poste instructeur (niveaux de détail, SCAMIN) ; carte des cabines et **décor 3D réel en tuiles** (relief et falaises du RGE ALTI et du LiDAR de l'Environment Agency, orthophoto, bâtiments de la BD TOPO, ponts de Normandie et de Tancarville, phares et amers) chargées autour du navire, transmises par le réseau à la demande ; chaîne d'import des scènes de Microsoft Flight Simulator déposées par l'utilisateur ; scénarios d'exemple ; ne pas utiliser pour la navigation | **livré (0.21.0)**, à valider |
| **J12 Environnement** | **Marée prédite** à la date de l'exercice (constantes harmoniques des marégraphes REFMAR et BODC, interpolées entre les ports ; propagation dans la Seine jusqu'à Caudebec, retard et déformation de l'onde), **courants de marée** des atlas du SHOM, **zones de vent, de courant, de visibilité et de rafales dessinées par l'instructeur** (en préparation et en direct), **rafales** (facteur réglable), **effet de berge**, eau de la Seine saumâtre puis douce, Lune du serveur ; poste instructeur : champs façon Windy, courbes de marée, efforts par module ; vue 3D : niveau de la mer qui suit la marée, brume locale ; atelier : `construire_zone --parties maree` ; ne pas utiliser pour la navigation | **livré (0.22.0)**, à valider |
| **Cartes S-57 des ports** (0.23.0) | Le Havre, Port 2000, Honfleur, Trouville-Deauville, Antifer, Calais, Gravelines, Dunkerque Est et Ouest refaits : terres et fonds des bassins corrigés d'après les cartes SHOM, écluses toutes ouvertes (l'instructeur joue avec la marée), noms des bassins et des quais, balisage et épaves du SHOM, chenal de la Seine sur son tracé |
| J13 et au-delà | Dans l'ordre : J13 houle, tangage et pilonnement ; J14 mouillage ; J15 amarrage ; J16 capteurs ; J17 rejeu complet ; J18 Calais réel et ECDIS ; J19 vue 3D de Calais ; J20 radar ; J21 trafic ; J22 station instructeur complète ; J23 bibliothèques ; J24 évaluation ; J25 joysticks | à venir |

Chaque jalon livre une version utilisable et testée ; la physique est validée par des essais chiffrés
avant toute évolution de l'affichage.

## 3. Prérequis

- Windows 10 ou 11, 64 bits (le code Python tourne aussi sous Linux, hors fonctions propres à Windows).
- **Python 3.13 ou plus récent, 64 bits** (développé sous Python 3.14).
- **Godot 4.7.2**, version standard (GDScript) : installée par le script fourni (§ 4).
- Git.

## 4. Installation

**Le plus simple** — Python installé, double-cliquer sur `installation\installer_dependances.bat`. Le script
crée l'environnement `.venv` à la racine du dépôt, y installe le paquet `pytheas` (extras `serveur`, `banc`,
`dev`, `construction`), puis installe Godot. Il peut être relancé sans risque. Arguments, à combiner :
`outils` (atelier de zones), `modeles` (modèles d'export de Godot, environ 1 Go), `sans_pause`, `a_blanc`
(affiche ce qui serait fait, sans rien installer).

**Python, à la main** — depuis la racine du dépôt :

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -e ".[serveur,outils,banc,gnomon,dev,construction]"
```

Les dépendances sont déclarées par usage dans `pyproject.toml` : `serveur` (simulation), `outils`
(atelier de zones : rasterio, pyogrio, pyproj, shapely, requests, laspy), `banc` (graphiques des rapports),
`gnomon` (port série du pupitre), `dev` (outils de développement), `construction` (PyInstaller). Le cœur
n'utilise que numpy.

**Godot, à la main** — double-cliquer sur `installation\installer_godot.bat`, ou :

```powershell
installation\installer_godot.bat
```

Le script télécharge Godot 4.7.2 depuis la page officielle de publication (github.com/godotengine/godot),
vérifie son empreinte SHA-512, l'installe dans `%LOCALAPPDATA%\Programs\Godot\` sans droits
administrateur, crée la commande `godot`, la variable d'utilisateur `GODOT_PYTHEAS` et un raccourci dans
le menu Démarrer. Il peut être relancé sans risque. `installer_godot.bat modeles` installe en plus les
modèles d'export de Godot (environ 1 Go), nécessaires pour construire les exécutables.

**Exécutables** — aucune version publiée ne contient de fichier compilé ; ils se construisent sur place :

```powershell
installation\installer_godot.bat modeles
installation\construire.bat
```

`construire.bat` produit **deux dossiers**, chacun autonome et copiable tel quel sur un autre PC Windows, sans Python
ni Godot :
- `dist\Pytheas\` (PC de l'instructeur) : `Pytheas.exe` (lanceur, serveur, banc d'essais et rejeu, construit par
  PyInstaller), `Pytheas-Instructeur.exe` (poste instructeur, exporté par Godot), la bibliothèque et les fiches des
  navires ; un `config_locale.toml` et un dossier `enregistrements\` déjà présents y sont gardés d'une construction à
  l'autre ;
- `dist\Phileas\` (une cabine par PC, ou le même PC) : `Phileas-Vue.exe` (vue 3D, et la tout-en-un d'essai) et
  `Phileas-Instruments.exe` (conning, onglets, instruments, ECDIS provisoire ; sans 3D), et leur notice.
Les deux exécutables Godot demandent les modèles d'export de Godot (`installer_godot.bat modeles`).

## 5. Utilisation

**Préparer l'exercice : le poste instructeur** (0.13.0) — double-cliquer sur `lancer_pytheas.bat` (ou
`dist\Pytheas\Pytheas.exe`) : le serveur démarre et ouvre lui-même le **poste instructeur**, qui reçoit de lui une
clé secrète (aucune autre fenêtre ne peut prendre ce rôle). L'instructeur paramètre et suit l'exercice, en vérité
(tous les navires) ; il ne conduit aucun navire :
- **zone** ; **navires** de la bibliothèque ajoutés, placés **d'un clic sur la carte**, cap et vitesse initiale,
  **attribués à une cabine** (Cabine 1 à 4) ou laissés sans cabine ; retirés ;
- **environnement** (vent, courant, visibilité) et **date et heure de début** (UTC, réglées avant le lancement) ;
- **Lancer**, **Pause**, accélération ×1 à ×20, **Arrêter** (retour à la situation de départ) ; vent, courant et
  visibilité se règlent aussi à chaud pendant l'exercice ;
- **charger** un scénario (bibliothèque, ou scénarios enregistrés dans `enregistrements\scenarios`), **enregistrer**
  la préparation comme scénario ;
- **libérer** un navire figé (voir Contacts) : il repart à Stop, barre et propulseurs à zéro ; liste des cabines et de
  leurs fenêtres connectées.

Un seul poste instructeur à la fois. Le fermer n'arrête pas le serveur : l'exercice continue, et **Entrée** dans la
console de Pytheas le rouvre. Pour tout arrêter : bouton **Arrêter le serveur** du poste instructeur, ou Ctrl+C dans la
console.

```powershell
lancer_pytheas.bat --scenario accostage_rade      préparation de départ : le scénario d'accostage, pas encore lancé
lancer_pytheas.bat --liste                        scénarios de la bibliothèque
lancer_pytheas.bat --cabine                       essai sur un seul PC : ouvre aussi une cabine tout-en-un
```

**Conduire un navire : les cabines** (0.16.0 : deux applications) — **Phileas Vue** (`Phileas-Vue.exe`) montre la vue
3D (rôles vue 3D, et vue + conning sur un seul écran), en plein écran, sans clavier ni souris nécessaires, lançable
plusieurs fois sur plusieurs PC ; **Phileas Instruments** (`Phileas-Instruments.exe`) montre le conning, les onglets,
les instruments et l'ECDIS provisoire, sans 3D. Le serveur n'envoie à une fenêtre que ce que voit ou mesure son poste :
la vue reçoit le monde ; les instruments ne reçoivent que les mesures (NMEA 0183, IEC 61162-450) des instruments en
service de leur navire et l'état des commandes, jamais la vérité. Chaque fenêtre s'annonce avec son PC (`--poste`) et
son rang sur ce PC (`--numero`) ; le poste instructeur les liste par cabine et par PC. Un seul poste aux commandes par
navire : bouton COMMANDE pour la prendre, les autres fenêtres sont spectatrices (feux, signaux et instruments restent
utilisables partout). La tout-en-un reste un outil d'essai, signalé. Chaque élève lance donc ces applications (dossier
`dist\Phileas`, sur ce PC ou un autre). Sans option, un écran d'accueil demande l'adresse du serveur (127.0.0.1 sur le même PC) et son port, puis le
**navire** (parmi ceux que l'instructeur a attribués aux cabines) et le **rôle de la fenêtre** : **tout-en-un**
(carte, conning, commandes, passerelle 3D par F3 ; barre des onglets en tête du panneau, onglets ouverts sur la
carte), **conduite** (onglet Conduite seul ; il conduit), **conning** (conning complet : tous les onglets ; il conduit), **vue 3D** (passerelle
seule, pilotée par l'onglet Vue ; niveau de rendu par le bouton Réglages du bandeau), **ECDIS** (provisoire : carte
2D du navire propre seul, panneau de manœuvre et répétiteur d'anémomètre, en attendant le vrai ECDIS en J18),
**sondeur**, **feux**, **signaux**, **pilote**, **vue** (un onglet chacun), ou plusieurs de ces onglets dans une
fenêtre (« Plusieurs onglets », `--role sondeur,feux`) ; radar : à venir. Seules les fenêtres tout-en-un et conning conduisent ; les feux se commandent aussi depuis une fenêtre feux,
les signaux depuis une fenêtre signaux, la vue 3D depuis une fenêtre vue. En ligne de commande :

```powershell
Phileas-Vue.exe -- --serveur 192.168.1.10 --navire eflexer --role vue3d --poste PONT-1 --numero 2
Phileas-Vue.exe -- --serveur 192.168.1.10 --navire eflexer --role vue_conning
Phileas-Instruments.exe -- --serveur 192.168.1.10 --navire eflexer --role conning
Phileas-Instruments.exe -- --serveur 192.168.1.10 --navire eflexer --role gps,loch,anemometre
godot --path phileas -- --navire eflexer --role conning      (développement)
```

**Écrans de cabine et configurateur** (0.17.0) — sur chaque écran de la cabine, lancer Phileas Vue (écran de vue) ou
Phileas Instruments (conduite, instruments), puis « Écran de cabine » à l'écran d'accueil (ou
`--configuration --ecran N`) : la fenêtre passe en plein écran sur son écran et affiche un **grand numéro**. Au poste
instructeur, onglet **Cabines** : l'instructeur place chaque écran sur le plan de la cabine vu de dessus (œil de
l'officier, distance, orientation, taille), lui donne un nom (« vue centre », « conning »…) et ses rôles (vue 3D, vue
+ conning, ou onglets au choix), coche les instruments en service, puis **bascule** la cabine en simulation : chaque
fenêtre prend sa place d'elle-même ; les écrans de vue forment un **panoramique** raccordé (azimut et champ déduits de
leur place, regards et jumelles liés). Un clic sur un écran du plan fait clignoter son numéro sur le vrai écran. La
configuration est gardée par le serveur (`enregistrements/cabines`), enregistrable par cabine et type de navire,
exportable : à la séance suivante, chaque écran reconnu (nom du PC, écran, résolution ; jamais l'adresse IP) reprend
sa place. Un écran absent ne bloque rien (avertissement par cabine, en rouge sans écran de conduite).

**Navires PNJ** (0.18.0) — au poste instructeur, page **PNJ et routes** du panneau de droite : choisir le modèle, la livrée (« Au hasard » par défaut : deux PNJ du même modèle ne se ressemblent pas), le cap et la vitesse, puis **Placer sur la carte** et cliquer : le PNJ est ajouté à la préparation, ou en direct pendant l'exercice (établi en route droite à sa vitesse, en quelques secondes). **Tracer** : chaque clic pose un point tournant (glisser pour le déplacer, Suppr pour le retirer) ; réglages de la route (vitesse du premier segment, départ à une heure d'exercice, fin : stopper, boucler, disparaître, mouiller en J14) et du point choisi (nouvelle vitesse, attente, giration automatique, au rayon ou à l'angle de barre) ; **Appliquer** envoie la route, **Sans route** laisse le PNJ à son cap et à sa vitesse. Le serveur déplace chaque PNJ cinématiquement (route en segments et arcs, vitesse fond, accélérations douces, roulis et tangage illustratifs selon la mer ; un abordage le fige comme un autre navire) et allume ses feux de route de nuit et par visibilité réduite. Scénario d'essai : `essai_pnj` (E-Flexer et trois PNJ).

**Appareils réels** (0.20.0) — au configurateur (onglets au choix) ou à l'écran d'accueil, chaque appareil est un
onglet : `navipilot`, `rd50`, `fe700`, `ds80`, `gp170`, `fa170`, `rd33` (0.21.0 : anémomètre à l'image du
RD-33), `zoellner`, `nl95` (rôles regroupables, comme
`--role fa170,gp170`) ; avec `mosaique`, les appareils de la fenêtre sont côte à côte sur l'écran, sans barre
d'onglets (configuration d'exemple `exemple_pupitre_appareils` : vue 3D, pupitre de conduite et pupitre de
navigation, tablette de conduite). Chaque appareil s'utilise par ses propres touches (touche de gradation pour le
fonctionnement de nuit) ; ce qui change le monde (données de voyage AIS, pilote, feux, signaux) part au serveur,
journalisé et rejoué ; les réglages d'affichage restent dans la cabine.

**Calais schématique et atelier de zones** (0.19.0) — le paquet de la zone se construit une fois sur le PC du
serveur : sources téléchargées et figées dans `donnees/telechargements/` (extrait OpenStreetMap / OpenSeaMap par
l'API Overpass, MNT TANDEM du SHOM, Références Altimétriques Maritimes ; liens et licences dans chaque `source.toml`),
puis `python -m pytheas.outils.construire_zone --zone calais` (quelques minutes ; `--parties carte` pour ne refaire que
la carte, `--forcer` pour tout refaire ; `--zone essai` : carte S-57 de la zone d'essai). Le paquet
(`bibliotheque/zones/calais/paquet/`, jamais versionné) contient les fonds au zéro hydrographique, les éléments tirés de
l'extrait, la cellule S-57 (`ecdis/ENC_ROOT/XX5CALAI.000`, et le fragment de configuration d'OpenCPN), la carte S-57
du poste instructeur, la carte complète des cabines et du décor 3D, le rapport (`rapport.txt` : ce qui a été tiré de
l'extrait, valeurs ESTIME, ce qui manque) et l'empreinte. Le serveur publie ces fichiers aux postes : un poste du même
PC les lit sur place, un poste d'un autre PC (ou une tablette) les reçoit du serveur à la connexion et les garde en
cache. Zone `calais` au choix du poste instructeur ; scénarios d'exemple `calais_approche_eflexer` (E-Flexer à 12
nœuds dans le chenal d'accès) et `calais_ferry_a_quai` (E-Flexer au poste 10, prêt à appareiller) ; marée fixe au
niveau moyen (4,03 m au-dessus du zéro hydrographique), réglable par `[environnement] maree_m` d'un scénario.

**Zones Pas-de-Calais et baie de Seine** (0.21.0) — sources figées dans `donnees/telechargements/` (extraits
OpenStreetMap des deux zones tirés des extraits régionaux de Geofabrik par `python -m pytheas.outils.osm_pbf`, MNT
HOMONIM et Litto3D du SHOM, EMODnet, décor de l'IGN et de l'Environment Agency par
`python -m pytheas.outils.telecharger_decor --zone <zone>`), puis `python -m pytheas.outils.construire_zone --zone
pas_de_calais` et `--zone baie_de_seine` (quelques minutes chacune ; `--parties physique,carte,decor`). Paquets de 0,8
et 1,5 Go (décor 3D compris), à copier sur chaque PC (un poste d'un autre PC reçoit sinon les tuiles du serveur au fil
du trajet, plus lentement). Plusieurs cellules S-57 par zone (`ecdis/ENC_ROOT/`), carte des cabines et décor 3D en
tuiles chargées autour du navire. Scènes de Microsoft Flight Simulator téléchargées soi-même : à déposer telles
quelles dans `modeles_tiers/decor_msfs/<nom>/`, puis `python -m pytheas.outils.decor_msfs --zone <zone> --inventaire`
et `python -m pytheas.outils.construire_zone --zone <zone> --parties decor`. Scénarios d'exemple
`pas_de_calais_calais_douvres`, `pas_de_calais_arrivee_douvres`, `pas_de_calais_approche_dunkerque`,
`baie_de_seine_approche_antifer`, `baie_de_seine_approche_le_havre`, `baie_de_seine_montee_port_jerome`,
`baie_de_seine_quai_port_jerome`.

**Ports** (0.23.0) — balisage (`shom_balisage`), informations portuaires (`shom_ports`) et épaves (`shom_epaves`) du SHOM, téléchargés
une fois dans `donnees/telechargements/`, puis `python -m pytheas.outils.vectoriel_shom` ; cartes raster de la collection
personnelle (`modeles_tiers/Shom`, facultatif, jamais publié) : `python -m pytheas.outils.raster_shom --zone <zone>`. Tout ce qui en
dérive reste dans `donnees/shom_extraits/` ; sans ce dossier, l'atelier construit la zone d'OpenStreetMap et des MNT seuls.

**Marée et courants** (0.22.0) — observations des marégraphes REFMAR du SHOM et du BODC (Douvres), atlas de courants
de marée 2D du SHOM, téléchargés une fois dans `donnees/telechargements/` (`shom_refmar`, `bodc_douvres`,
`shom_atlas_courants_2d` ; sans compte), puis `python -m pytheas.outils.construire_zone --zone
<zone> --parties maree` (quelques secondes ; constantes harmoniques, atlas et rapport de validation dans
`paquet/maree/`). La marée suit alors la date de l'exercice (`[simulation] debut`, ou `--debut`) ; un scénario qui écrit
`[environnement] maree_m` garde une marée fixe. Nouveaux réglages d'un scénario : `[environnement] rafales` (facteur
de rafale, 1,23 par défaut ; 1 : aucune rafale) et des zones `[[environnement.zones]]` (nom, `points` en [lat, lon],
`vent_noeuds`/`vent_direction_deg`, `courant_noeuds`/`courant_direction_deg`, `visibilite_milles`, `rafales`,
`bordure_m`), que le poste instructeur dessine aussi sur sa carte. Scénarios d'exemple `pas_de_calais_douvres_flot_ve`,
`baie_de_seine_montee_flot`, `pas_de_calais_brume_detroit`.
**Carte marine S-57 au poste instructeur** : en fond de la carte, sous les navires et les routes ; en haut à droite :
carte S-57 ou carte simple, palette jour, crépuscule ou nuit, profondeur de sécurité. Toute ENC ouverte posée dans
`donnees/cartes/` est convertie par l'atelier (`--parties carte`) et affichée avec la nôtre.

**Modèles 3D téléchargés** (0.18.0) — rien n'est téléchargé sans l'accord d'ETDEL ; un modèle validé se pose dans `modeles_tiers/<navire>/` (hors dépôt) avec sa fiche `source.toml` (titre, auteur, lien, licence, date ; exemple dans `bibliotheque/modeles_tiers_exemple/`), puis `python -m pytheas.outils.importer_modele <navire>` le nettoie, le met à l'échelle de navire.toml, l'oriente, le pose à son tirant d'eau, le réduit (niveaux de détail), repère ses feux et remplace sa passerelle par celle de Phileas (navires pilotables). Phileas Vue le prend s'il est installé (menu « Réglages », « Modèles 3D téléchargés » ; `--modeles-tiers oui|non`), sinon ses modèles générés.

**Installer une cabine sur plusieurs PC** : (1) copier le dossier `dist\Phileas` sur chaque PC de la cabine ; (2)
pare-feu de Windows : autoriser Phileas, et Pytheas sur le PC du serveur, sur les **réseaux privés** (le réseau de la
cabine doit être « privé ») ; (3) l'adresse du serveur est affichée au poste instructeur (« Cabines : 192.168.x.y —
port N ») ; (4) démarrage automatique **proposé, pas installé** : adapter `ecran_cabine.bat` (une ligne par écran du
PC) et en déposer un raccourci dans `shell:startup` ; un PC de vue n'a alors besoin ni de clavier ni de souris ; (5) si
le serveur n'est pas là, chaque fenêtre attend et se reconnecte d'elle-même. Tablettes et téléphones Android :
Phileas Instruments seulement, notice `installation/NOTICE_ANDROID.md`.

**ECDIS provisoire par OpenCPN** (0.16.0) : le serveur émet le NMEA de chaque cabine vers son adresse (section `[nmea]`
de `config_locale.toml`, port 10110 + n − 1 pour la cabine n) ; OpenCPN 5.14.2 (installé à part, https://opencpn.org)
l'écoute en UDP et affiche les cartes vectorielles S-57 de la zone produites par
`python -m pytheas.outils.carte_s57 --zone essai` ; notice : `installation/NOTICE_OPENCPN.md`.

En développement, sur un clone neuf, importer une fois les ressources de Godot (shaders de l'océan FFT compris) :
`godot --headless --path phileas --import` ; `construire.bat` le fait de lui-même.

**Conning et onglets** (0.14.0, revu en 0.15.1) — le conning se dessine à la taille de sa fenêtre (cibles tactiles),
en thème sombre, comme le synoptique d'un équipement réel : boutons lumineux (éclairés en service, sombres coupés,
sans mot d'état), titres d'un mot, aucun texte d'aide ; une alarme fait clignoter le titre de son onglet et sonner un
buzzer jusqu'à l'acquittement. **Conduite** : cadrans du cap (cap seul), de la giration, du régime et du pas de
chaque ligne, jauges de charge, vitesses, puis les leviers, la barre (safrans couplés ou découplés : SYNCHRO) et les
propulseurs d'étrave, choisis un par un sur un plan de l'avant (ordre commun). **Sondeur** : profondeur à l'avant et
à l'arrière, sous la quille ou sous la surface, un seuil d'alarme, alimentation. **Feux** : le navire vu de dessus avec
chaque feu et son secteur, le mât de signalisation, un bouton lumineux par feu, programmes en un appui, marques de
jour. **Pilote** : modes MANUEL et CAP, cap à suivre (±1, ±10, ENTRÉE), réglages de gouverne. **Signaux** : sifflet (bouton tenu), sons bref et prolongé, signaux du RIPAM et
signaux de brume automatiques ; chaque cabine entend le sifflet des autres navires, atténué et retardé selon la
distance. **Vue** : point de vue (passerelle, ailerons, plages de manœuvre avant et arrière au bordé, bâbord et
tribord), regard (secteurs de
45°, site), jumelles, pour les vues 3D du navire, même sur un autre PC.

Plusieurs fenêtres peuvent suivre le même navire (vue 3D sur un écran, conning sur un autre) : celles qui conduisent
donnent des ordres, le dernier reçu l'emporte. Chaque cabine voit les autres navires (carte et vue 3D). Les ordres ne sont
acceptés qu'une fois l'exercice lancé ; la pause, l'accélération et l'environnement ne se règlent plus depuis une
cabine.

| Scénario | Situation |
|---|---|
| `essai_libre` | KVLCC2 à 7,5 nœuds au 000, machine En avant toute, en eau libre : il prend de l'erre ; giration, zig-zag, changements d'allure, arrêt |
| `essai_chenal` | KVLCC2 à 6 nœuds au 090, dans l'axe de la passe balisée, 1,5 mille avant la première porte |
| `essai_arret` | KVLCC2 stoppé au 270 dans la rade |
| `essai_ferry_libre` | Ferry bi-hélice de 100 m à 15,6 nœuds, en eau libre : giration, une seule ligne d'arbres |
| `essai_ferry_arret` | Ferry bi-hélice stoppé dans la rade : propulseur d'étrave, machines séparées |
| `essai_eflexer_libre` | Ferry classe E-Flexer à 22 nœuds au 000, en eau libre |
| `essai_eflexer_arret` | Ferry classe E-Flexer stoppé dans la rade, pas nul : trois propulseurs d'étrave |
| `essai_eflexer_une_ligne` | Ferry classe E-Flexer sur une ligne d'arbres, l'autre hélice en drapeau |
| `essai_chenal_petits_fonds` | KVLCC2 à 8 nœuds dans le chenal dragué à 30 m (h/T = 1,44), 1,5 km avant la passe ; échoué hors du chenal |
| `essai_eflexer_petits_fonds` | Ferry classe E-Flexer à 12 nœuds dans la rade, en route sur la Basse de la Rade (7,7 m : h/T = 1,2) |
| `accostage_rade` | Accostage au Port de la Rade (0.13.0) : E-Flexer (Cabine 1) et ferry de 100 m (Cabine 2) à 6 nœuds dans l'alignement d'entrée au 090, pour le Poste 1 et le Poste 2 sur ducs-d'Albe |

| Touche | Effet |
|---|---|
| ← → (Maj : par 5°), 0 | Barre par 1° vers bâbord ou tribord, barre à zéro |
| ↑ ↓ | KVLCC2 : transmetteur, position voisine (En arrière toute à En avant toute) ; ferries : leviers de toutes les lignes, 1 % par appui, répété touche tenue |
| R F ; U J | Levier bâbord seul ; tribord seul (ferries) |
| G H ; B | Propulseurs d'étrave, commande commune : 10 % vers bâbord ou tribord ; à zéro |
| N | Nombre de propulseurs d'étrave en service (E-Flexer : 1, 2 ou 3, en boucle) |
| M | Panneau de manœuvre : vitesses transversales à l'avant et à l'arrière, réglages du prédicteur ECDIS |
| V | Silhouettes du prédicteur : afficher, masquer |
| Tab | Pupitre vu du haut : leviers, barre, propulseurs et sélecteur de mode de l'E-Flexer, à la souris aussi (masqué par défaut) |
| F2 | Réglage des touches |
| Ctrl + + − 0 | Taille du texte : plus grand, plus petit, taille par défaut |
| Molette sur une commande | Barre 1° (Maj : 5°), propulseur 10 %, transmetteur d'un cran, levier de 1 % ; vers le haut = vers l'avant, vers tribord |
| Molette ; + − | Zoom autour du curseur (du navire s'il est suivi) ; zoom autour du centre de la carte |
| Bouton droit ou milieu | Glisser : déplacer la carte |
| C, Origine | Suivre le navire ; voir toute la zone |
| F11, F1 | Plein écran ; aide |

La zone d'essai est fictive (46° N, 6° W) : passe balisée au 090 en région A, îles, côte, plateau rocheux et
ses cardinales, chenal dragué et petits fonds (0.10.0), Port de la Rade avec quais, défenses, ducs-d'Albe et bassin
d'évitage (0.13.0). Le poste signale `À TERRE`, `HORS ZONE` et `ÉCHOUAGE`.

**Contacts** (0.13.0) — un contact qui abîmerait réellement le navire le **fige**, comme on arrête l'exercice sur un
vrai simulateur : échouage (un point de carène sous le fond, squat et gîte compris, à toute vitesse), abordage
entre deux navires (les deux sont figés), défense chargée au-delà de son énergie nominale, quai nu, musoir ou
duc-d'Albe sans défense heurté. Le navire figé garde sa position et son cap, ses ordres sont refusés, sa cabine
affiche la cause ; le reste du monde continue. L'instructeur le **libère** (il repart de sa position, vitesses
nulles). Les défenses sont physiques (réaction élastique et amortie, frottement) : un accostage normal les écrase sans
dommage. Une bouée heurtée est seulement journalisée. Pas de modèle d'avarie.

**Propulseurs d'étrave** (0.13.0) — une seule commande pour tous les propulseurs **en service** (−100 à +100 %, au
pour cent), et un sélecteur du nombre en service (E-Flexer : 1, 2 ou 3 ; ferry de 100 m : 1) ; ceux hors service ne
poussent pas. Le conning affiche l'ordre commun, le nombre en service et la poussée totale.

**Touches reconfigurables** — F2 ouvre la table des touches : choisir une action (souris, ou ↑ ↓ ← → et Entrée),
presser la nouvelle touche ; un conflit est signalé ; Ctrl + Retour arrière deux fois remet les touches par défaut.
Les lettres sont prises par leur place sur le clavier (AZERTY comme QWERTY). La table est gardée dans les données
de Phileas (`touches.cfg`), comme l'état du pupitre vu du haut (`pupitre.cfg`).

**Machine et leviers** — sur tous les navires, le régime suit l'ordre avec la dynamique de la machine ; régimes et
pas sont signés (côté arrière en orange au conning), le réel à côté de l'ordonné.
- **KVLCC2** : deux-temps lent réversible à prise directe, transmetteur à crans d'En arrière toute à En avant toute.
  Pour inverser, la machine stoppe, l'hélice passe au moulinet, l'air de freinage la ralentit sous 30 % du régime
  nominal, puis l'air de lancement la relance dans l'autre sens. Le conning affiche la **pression de l'air de
  lancement** en bar (bouteilles à 30 bar, alarme à 15 bar, lancement refusé sous 10 bar ; 12 lancements depuis les
  bouteilles pleines, machine à l'arrêt) et la marche des compresseurs, qui les rechargent ; alarmes `AIR BAS` et `LANCEMENT REFUSÉ`
  au conning et dans le bandeau de la carte.
- **Ferries** : un **levier continu** par ligne d'arbres, de −100 % (arrière toute) à +100 % (avant toute) par pas
  de 1 % (touches, molette, curseur ou boutons ±1). Ferry d'Hiroshima : le levier ordonne le régime, inversé selon
  la loi d'Okuda. E-Flexer : en **mode combiné**, le combinateur tire du levier le régime et le pas ; en **mode
  manœuvre**, le régime de ligne reste constant et le levier donne le pas (pas inversé en arrière) ; sélecteur de
  mode au pupitre (Tab) ; drapeau en 90 s ; la charge est limitée par le couple disponible.

**Roulis** (0.9.0) — les navires joués (KVLCC2, ferry d'Hiroshima, E-Flexer) roulent : gîte vers l'intérieur au
moment de la barre puis vers l'extérieur en giration, gîte sous le vent de travers, retour amorti sur la période
propre du navire. Le conning donne la **gîte** à côté du taux de giration (« gîte 3,2° Td »). Modèle d'Okuda et al.
(2019) ; données de stabilité du KVLCC2 (SIMMAN 2008) et du ferry d'Hiroshima publiées, E-Flexer estimé.

**Petits fonds** (0.10.0) — en petits fonds, le navire tient mieux sa route et tourne plus difficilement : dérivées de coque, sillage, succion et résistance sont corrigés selon la hauteur d'eau sous la coque (formules de Kijima, d'Ankudinov, d'Amin et Hasegawa et de Lackenby), à partir de quatre tirants d'eau ; au-delà, rien ne change. Le squat est calculé par la formule de Barrass. Le conning montre la **sonde**, la **hauteur sous quille** (orange sous le seuil d'alarme, 10 % du tirant d'eau et au moins 1 m, réglable par `--seuil-hsq`) et le **squat** ; une hauteur sous quille négative déclenche l'alerte `ÉCHOUAGE`. La carte teinte les petits fonds, trace les isobathes, le chenal dragué et les sondes. La zone d'essai a maintenant une bathymétrie entièrement fictive : seuil de la passe à 18 m, Chenal de la Rade dragué à 30 m, rade à 32 m, bancs et basses pour chaque navire.

**Passerelle 3D** (0.11.0) — F3 passe de la carte à la passerelle du navire joué : vues fixes de la timonerie et des
deux ailerons (F5, F6, F7), regard orientable sur 360° à la souris ou au clavier, molette pour les jumelles. La
timonerie est vitrée (montants, pupitre), les ailerons ouverts ; l'avant du navire se lit par les vitres (gaillard,
mât, pont). Mer, ciel et soleil suivent l'heure de l'exercice (jour, crépuscule, nuit), la brume suit la visibilité
réglée au panneau d'environnement ; les feux des bouées, des jetées, de l'alignement et du phare clignotent selon leur
caractère et ne sont vus qu'à leur portée. Une mini-carte (la carte 2D, F4) et le pupitre vu du haut (Tab) s'ouvrent
en incrustation ; le conning reste à droite. La zone d'essai a un port fictif (bassin, quais, défenses, alignement
d'entrée). Option `--rendu compatibilite` du lanceur pour une carte graphique modeste.

**Navires réalistes et vue 3D améliorée** (0.15.0) — les navires sont générés par le code à l'échelle de leur
description (aucun modèle tiers) : coque à formes réelles, superstructures, cheminée, mâts, embarcations, apparaux et
fenêtres ; ferry classe E-Flexer, pétrolier KVLCC2 et ferry de 100 m, aux couleurs de livrées sans nom de navire, de
compagnie ni logo (0.15.1), réglées dans la section `[apparence]` de leur navire.toml. Leurs feux de navigation
s'allument selon l'état publié, vus dans leur secteur et à leur portée ; le feu de manœuvre s'allume avec le sifflet.
Trois niveaux de rendu au choix sur l'écran d'accueil ou par `--rendu` : `compatibilite` (défaut, tout PC), `standard`
et `eleve` (ombres, reflets ; Phileas se relance alors une fois avec le moteur Forward+). Mer refaite (vagues,
reflets, petits fonds), écume du sillage, ciel à nuages, lune à sa phase et étoiles ; relief, jetées, quais, bâtiments
et amers détaillés ; bouées AISM à leur taille réelle ; icône des jumelles ; mini-carte déplaçable et
redimensionnable ; timonerie meublée, éclairée en rouge la nuit.

**Prédicteur ECDIS** — le serveur simule le monde réel en direct et ne calcule aucune prédiction en accéléré. Le
poste trace le prédicteur d'un ECDIS : silhouettes du navire extrapolées à vitesse fond, dérive et taux de giration
constants, sur 3 min toutes les 30 s par défaut ; durée, intervalle et **vecteur courbe** (coupé par défaut) se
règlent dans le panneau de manœuvre (M), la touche V montre ou masque les silhouettes. Comme sur un ECDIS réel, il ne
voit un ordre de barre ou de machine qu'une fois que le navire y répond. La carte garde le vecteur fond droit de
6 min ; le panneau de manœuvre donne aussi les vitesses transversales à l'avant et à l'arrière.

**Vent et courant** — uniformes sur la zone, réglés à chaud au poste instructeur (panneau d'environnement) ou dès le
départ par la section `[environnement]` du scénario : vent par la direction d'où il vient, courant par la
direction vers où il porte, directions vraies. Un changement fait au poste s'applique progressivement, sur 60 s
de temps simulé (on entre dans un courant, il n'apparaît pas d'un coup) ; l'indicateur en haut à droite de la
carte rappelle les valeurs en vigueur.

**Journaux de session et rejeu** — chaque exercice lancé par le lanceur ou par `--scenario` écrit un dossier
`enregistrements\sessions\AAAA-MM-JJ_hhmmss_<scénario>\` (30 sessions gardées) : `session.json` (versions,
empreintes, réglages), copie du scénario, `journal_ordres.jsonl` (ordres et réglages d'environnement avec leur
numéro de pas), `trace_etats.csv` (une ligne par seconde), `anomalies.jsonl` (calcul non fini, exceptions,
retards du temps réel, messages refusés, alertes), `serveur.log`, `lanceur.log` et `poste.log`. La session se
rejoue au bit près, et le moindre écart est situé :

```powershell
python -m pytheas.outils.rejouer derniere
```

**Serveur seul** — pour les essais, ou un poste instructeur ouvert à la main :

```powershell
python -m pytheas.serveur --preparation accostage_rade --instructeur     ce que fait le lanceur
python -m pytheas.serveur --scenario essai_chenal                        exercice lancé d'office, sans instructeur
python -m pytheas.serveur --scenario essai_libre --port-tcp 0 --port-udp 0 --acceleration 5 --pause
```

Le serveur écrit `PRET tcp=<port> udp=<port>` quand il accepte les postes (ports 47300 et 47301 par défaut,
0 : port libre) et s'arrête par Ctrl+C. Codes de sortie : 0 normal, 1 boucle physique en erreur, 2 options,
scénario ou port invalides. `--preparation [scénario]` : exercice en préparation, que le poste instructeur prépare et
lance ; `--instructeur` : le serveur ouvre le poste instructeur avec sa clé et s'arrête quand il se ferme. Sans
`--scenario`, `--preparation` ni `--instructeur`, il garde le mode du jalon J0 (monde d'essai et tenue du pas).
`--sans-journaux` n'écrit aucun dossier de session.
Il n'écoute que ce PC (127.0.0.1) ; pour des postes sur le réseau, `--ecoute 0.0.0.0`, et Windows demande
alors l'autorisation d'ouvrir ces ports dans son pare-feu. Le poste se lance à part :

```powershell
python -m pytheas.serveur --preparation --instructeur --ecoute 0.0.0.0
godot --path phileas -- --serveur 192.168.1.20 --navire eflexer
```

L'adresse du serveur et les ports par défaut de chaque PC se règlent dans `config_locale.toml` (copie de
`config_locale.exemple.toml`, jamais versionnée).

**Banc d'essais** — giration et zig-zag du KVLCC2 (maquette L7 et échelle réelle), comparés aux valeurs
publiées et aux critères OMI, avec un rapport et ses graphiques dans `enregistrements/banc_essais/` :

```powershell
python -m pytheas.banc_essais --navire kvlcc2 kvlcc2_l7 --rapport --tracer
```

Rapport complet : tous les navires de la bibliothèque, essais de manœuvre et essais du jalon J4 (arrêts,
marche arrière, machines et air de lancement, modes du pas variable, évitage, basse vitesse), en un seul rapport
Markdown (synthèse, tableaux de conformité, trajectoires et séries, références). La progression s'affiche ;
`--navire` et `--essais` restreignent la campagne (ex. `--navire kvlcc2 --essais arret machine`) :

```powershell
python -m pytheas.banc_essais --complet --rapport --tracer --sortie donnees/rapports/banc_j2
```

**Fiches des navires** (0.12.0) — une fiche PDF de manœuvre de quatre pages A4 par navire joué, dans l'esprit des
documents de manœuvrabilité de l'OMI (fiche du pilote, affiche de timonerie, livret de manœuvre, Rés. A.601(15)) :
page 1 en résumé (dimensions, silhouettes et zone masquée sur l'avant, vitesses, girations, arrêts), puis vitesses
par position du transmetteur ou du levier, temps de réponse et d'inversion de la machine, air de lancement, safrans
et propulseurs, girations à la vitesse de service et de manœuvre, arrêt d'urgence et arrêt en erre, zig-zags 10°/10°
et 20°/20°, petits fonds (h/T = 2 ; 1,5 ; 1,2) et squat. Toutes les valeurs sont recalculées par le simulateur à
chaque génération ; les estimations sont marquées ESTIME, et la fiche du ferry E-Flexer l'est en entier. Valeurs du
simulateur, zone fictive : **ne pas utiliser pour la navigation**. Fichiers `fiche_<navire>.pdf` (quelques minutes
de calcul pour les trois navires) ; `installation\construire.bat` les produit aussi dans `dist\Pytheas\fiches\` :

```powershell
python -m pytheas.banc_essais --fiches --sortie enregistrements/fiches             # les trois navires
python -m pytheas.banc_essais --fiches --navire ferry_eflexer --sortie enregistrements/fiches
Pytheas.exe banc_essais --fiches                                                     # depuis l'exécutable
```

## 6. Architecture

```
        SERVEUR DE SIMULATION (Python, sans écran)
  scénario · environnement · navires (modules de forces → RK4 6DDL)
  capteurs · radar (processus séparé) · enregistreur
                         │  TCP (commandes) · UDP (états, mesures, vidéo radar)
     ┌───────────────┬───┴───────────┬────────────────┬──────────────┐
  Phileas         Phileas         Station         Supervision    Passerelle
  tout-en-un      vue 3D,         instructeur     (Python)       Gnomon
  (1 écran)       instruments     et rejeu                       (Python)
     └──────── clients Godot (projet phileas/) ────┘
```

| Dossier | Contenu |
|---|---|
| `pytheas/commun/` | Types (`EtatNavire`, `Commandes`, `Efforts`, `EnvironnementLocal`, contrat des modules), géodésie (`geo.py`), protocole réseau (`protocole.py`, spécification `PROTOCOLE_RESEAU.md`, trames d'exemple `exemples_protocole/`), bibliothèque, zone, configuration locale, chemins |
| `pytheas/serveur/` | Intégrateur RK4, monde, boucle temps réel, réseau (`reseau.py`) et publication des états, journaux de session (`journaux.py`) ; `physique/` : registre et modules de forces (dont `machine.py`, hélice en quatre quadrants `quatre_quadrants.py`, `vent.py`) ; `environnement/` : vent et courant uniformes ; `scenario/` : exercice chargé depuis un scénario |
| `pytheas/serveur/navire.py` | Assemblage d'un navire (masses, masses ajoutées, modules) à partir de `navire.toml` |
| `pytheas/lanceur/` | Lanceur : serveur, puis poste ; `python -m pytheas` aiguille vers lanceur, serveur ou banc |
| `pytheas/banc_essais/` | Manœuvres scriptées (giration, zig-zag ; arrêts, marche arrière, basse vitesse et air de lancement du jalon J4, `arriere.py`), grandeurs OMI, rapport, rapport complet (`rapport_complet.py`, `essais_j4.py`), fiches des navires en PDF (`fiches.py`, `fiches_pdf.py`) |
| `pytheas/outils/`, `pytheas/passerelle_gnomon/` | Atelier de zones (générateur de la zone d'essai), rejeu d'une session (`rejouer.py`), passerelle du pupitre (à venir) |
| `phileas/` | Projet Godot 4.7 : `socle/` (`repere.gd`, seule conversion de repère ; `unites.gd` ; prédicteur ECDIS `predicteur_ecdis.gd`), `reseau/` (client du protocole, lecteur JSON strict `json_strict.gd`), `poste/` (carte 2D, conning, commandes, panneaux de manœuvre et d'environnement) |
| `bibliotheque/` | Navires (`navires/<navire>/navire.toml`), zones (`zones/<zone>/zone.toml`), scénarios, postes |
| `installation/` | Installation des dépendances et de Godot, construction des exécutables |

**Protocole réseau v0.** Une session TCP (port 47300, une ligne JSON par message) porte la présentation, la
description du monde, les ordres et les réglages d'environnement, chacun accusé par son id ; les états partent
en UDP (port 47301, un datagramme JSON) vers chaque poste abonné, les états à 10 Hz. La
spécification fait foi dans `pytheas/commun/PROTOCOLE_RESEAU.md` ; ses trames d'exemple sont lues au bit près
de la même façon par le serveur et par Phileas.

**Contrat des modules de forces.** Tout ce qui évolue est dans l'état du navire (`eta`, `nu`,
`actionneurs`, `discrets`, `aleas`), jamais dans un module ; un module fournit des fonctions pures
(`derivees`, `efforts`, `maj_discrete`) et publie ses grandeurs intermédiaires dans un contexte lu par les
modules suivants. L'ordre d'évaluation est fixé par le registre : petits fonds, machine, hélices, safrans,
coque, propulseurs latéraux, vent, mouillage, contacts.

**Équations du mouvement.** Corps rigide sur la vitesse fond ν, masse ajoutée et efforts hydrodynamiques
sur la vitesse relative à l'eau ν_r = ν − ν_c :
M_RB·ν̇ + C_RB(ν)·ν + M_A·ν̇_r + C_A\*(ν_r)·ν_r = τ, avec C_A\* réduit aux termes du MMG (pas de moment
de Munk explicite). L'état est en 6DDL dès le départ ; les degrés de liberté non activés (3DDL d'abord)
sont gelés exactement à zéro.

## 7. Conventions

- **Unités :** SI en interne ; affichage marin (nœuds, degrés, milles et décimales de mille ; mètres pour le tirant d'eau, la sonde et la distance au quai ; pas d'encablures).
- **Positions :** WGS84 pour toute position visible, saisie ou échangée (degrés et minutes décimales).
- **Plan de calcul :** transverse de Mercator locale propre à chaque zone (centre de la zone, facteur
  d'échelle 1, GRS80), série de Krüger d'ordre 6. La convergence des méridiens γ est appliquée :
  cap grille ψ_g = ψ − γ, γ > 0 quand le Nord grille est à l'Est du Nord vrai.
- **Repères :** origine O au milieu de Lpp, dans le plan diamétral, à la flottaison au repos ; repère
  navire x avant, y tribord, z bas ; repère de calcul Nord grille–Est–Bas ; angles d'Euler zyx.
- **Signes :** K > 0 gîte sur tribord ; M > 0 cabrage ; N > 0 et r > 0 abattée sur tribord ;
  barre δ > 0 à tribord.
- **Godot :** X = Est, Y = haut, Z = Sud ; `rotation.y = −ψ_g` ; conversion écrite une seule fois.
- **Références verticales :** sondes et marée au zéro hydrographique ; altitudes en NGF-IGN69.

## 8. Déterminisme et temps réel

- Pas fixe de 20 ms, Runge-Kutta d'ordre 4 ; heure de simulation = numéro du pas × 20 ms.
- Chaque commande est appliquée au début d'un pas et journalisée avec son numéro.
- Un générateur aléatoire par sous-système et par navire, dérivé de la graine du scénario ; son état fait
  partie de l'état sauvegardé. Mêmes conditions et mêmes commandes donnent la même trajectoire au bit près.
- Boucle physique dans un thread dédié, cadencée sur l'horloge haute résolution, avec rattrapage des pas en
  retard : l'heure de simulation ne dérive pas. Accélération de ×1 à ×20, pause.

## 9. Données, sources et attributions

Pytheas n'utilise que des données ouvertes : IGN (Licence Ouverte 2.0), SHOM en Licence Ouverte 2.0,
OpenStreetMap (ODbL, © contributeurs OpenStreetMap) et des mesures propres. **Aucune donnée tierce n'est
versionnée** : les paquets de zone sont construits localement par l'atelier de zones, à partir des sources
téléchargées. Aucun produit SHOM commercial n'est utilisé. Les mentions de source sont affichées par les
clients.

Les caractéristiques de navire ont toutes une source citée dans leur fichier ; une valeur non publiée est
marquée `ESTIME` avec sa méthode.

Instruments de la cabine dessinés dans le langage visuel d'OpenBridge Design System — OpenBridge Web Components
v1.0.1 (OpenBridge Components AS, Ocean Industries Concept Lab / AHO), licence Apache-2.0,
https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents ; redessinés en Godot, aucun fichier repris.

Mer (océan FFT) : extension GodotOceanWaves d'Ethan Truong (2Retr0), licence MIT,
https://github.com/2Retr0/GodotOceanWaves — reprise et adaptée dans `phileas/addons/godot_ocean_waves` (avec la FFT
de Stockham d'OTFFT, Takuya Okahisa, licence MIT).

**Calais schématique** (0.19.0) : construit localement par l'atelier de zones, jamais versionné ni publié. Sources
figées dans `donnees/telechargements/` (chacune avec son `source.toml` : lien, licence, date, taille, empreinte) :
© contributeurs OpenStreetMap, données sous ODbL (extrait OpenSeaMap du 03/11/2026, API Overpass) ; SHOM, 2016. MNT
topo-bathymétrique côtier à 20 m du détroit du Pas-de-Calais (Projet TANDEM), Licence Ouverte (Etalab) ; SHOM —
Références Altimétriques Maritimes, édition 2025, Licence Ouverte 2.0 (Etalab). Cote de dragage du nouveau bassin :
Calais Port 2015, dossier du débat public (2009). Carte et décor schématiques : **ne pas utiliser pour la
navigation**.

**Pas-de-Calais et baie de Seine** (0.21.0) : construits localement, jamais versionnés ni publiés. © contributeurs
OpenStreetMap, ODbL (extraits Geofabrik du 02/11/2026) ; SHOM — MNT TANDEM, MNT de façade HOMONIM, Litto3D partie
maritime (avec l'IGN), Références Altimétriques Maritimes 2025, Licence Ouverte 2.0 (Etalab) ; EMODnet Bathymetry
Consortium, DTM, CC-BY 4.0 ; IGN — RGE ALTI, BD ORTHO, BD TOPO, Licence Ouverte 2.0 ; Environment Agency — LIDAR
Composite DTM/DSM, Open Government Licence v3.0 ; EOX — Sentinel-2 cloudless 2024, CC BY-NC-SA 4.0 ; National
Oceanography Centre (NTSLF) — zéro des cartes de Douvres. Cotes publiées citées dans zone.toml (Artelia pour le GPMH,
2017 ; SHOM, Grande commission nautique de Rouen, 2011 ; GIP Seine-Aval, 2010). **Ne pas utiliser pour la
navigation.**

**Ports** (0.23.0) : Shom, 2026, Balisage maritime, https://dx.doi.org/10.17183/DOI_BALISAGE_MARITIME, Licence Ouverte 2.0 ; Shom, 2021,
Informations portuaires, Licence Ouverte 2.0 ; ©Shom, Épaves et obstructions, révision du 17/02/2026,
https://dx.doi.org/10.17183/EPAVES_OBSTRUCTIONS, CC BY-SA 4.0 ; ports relevés sur les cartes SHOM en raster, collection figée, fichiers du
11/11/2025 (rien de ce qui en dérive n'est publié). **Ne pas utiliser pour la navigation.**

**Marée et courants** (0.22.0) : REFMAR, https://dx.doi.org/10.17183/REFMAR (RONIM et marégraphes partenaires),
Licence Ouverte 2.0 ; Shom, 2026, Atlas de courants de marée 2D, https://dx.doi.org/10.17183/ATLASCOURANTS2D_NETCDF,
Licence Ouverte 2.0 ; contains public sector information licensed under the
Open Government Licence v3.0 : UK National Tide Gauge Network, BODC ; HAROPA PORT, marégraphes de la Seine (Hub'Eau
Hydrométrie, données ouvertes) ; GIP Seine-Aval (salinités, marée dans l'estuaire) ; Grand Port Maritime de Dunkerque
(niveau des bassins). **Prédictions de marée et de courant calculées par Pytheas : ne pas utiliser pour la
navigation.**

La zone d'essai (`bibliotheque/zones/essai/`) est entièrement fictive, produite par
`python -m pytheas.outils.zone_essai` : elle ne représente aucun lieu réel et ne sert pas à la navigation.

## 10. Marques citées

Kongsberg, K-Sim, Furuno (FA-170, FE-700, RD-50, DS-80, GP-170), Sperry Marine (NAVIPILOT), Zöllner, Glamox, Aqua
Signal, Wärtsilä, ISSIMS, Google, Stena et DFDS sont cités comme références ; ces noms sont des marques de leurs
propriétaires respectifs. Les appareils simulés reproduisent l'aspect et la logique d'interface d'appareils réels,
redessinés, sans logo ni marquage d'homologation. Pytheas n'utilise aucun logo ni aucune livrée de
compagnie réelle ; ses navires portent des noms génériques (« Ferry classe E-Flexer »).

## 11. Licence

La licence de Pytheas n'est pas encore choisie. En attendant, le dépôt ne contient pas de fichier
`LICENSE` : le code reste protégé par le droit d'auteur (ETDEL, tous droits réservés).

## Références

### Documents utilisés
- Yasukawa H., Yoshimura Y. (2015). *Introduction of MMG standard method for ship maneuvering predictions.* J Mar Sci Technol 20:37–52.
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control.* Wiley.
- Karney C. F. F. (2011). *Transverse Mercator with an accuracy of a few nanometers.* Journal of Geodesy 85.
- Moritz H. (1980). *Geodetic Reference System 1980.* Bulletin Géodésique 54.
- Fujiwara T., Ueno M., Ikeda Y. (2005). *A new estimation method of wind forces and moments acting on ships on the basis of physical component models.* J. JASNAOE 2:243–255.
- Smogeli Ø. N. (2006). *Control of Marine Propellers: From Normal to Extreme Conditions.* Thèse, NTNU (hélice en quatre quadrants).
- Yoshimura Y., Nakao I., Ishibashi A. (2009). *Unified mathematical model for ocean and harbour manoeuvring.* MARSIM 2009.
- Okuda R., Yasukawa H. et al. (2019, 2021). Ferry bi-hélice de 100 m : coefficients MMG et essais libres (modèle à safran unique équivalent ; roulis couplé à 4DDL, 29:477–482). Conf. Proc. JASNAOE 28:511–516, 29:477–482, 32:479–484.
- SIMMAN 2008 — *MOERI Tanker KVLCC2, Geometry and Conditions* (GM, rayon de giration en roulis). FORCE Technology.
- Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). Efforts de manœuvre d'un navire bi-hélice bi-safran à propulseur d'étrave. J. Japan Inst. Navig. 125:209–219.
- Kijima K., Nakiri Y., Tsutsui Y., Matsunaga M. (1990). *Prediction method of ship manoeuvrability in deep and shallow waters.* MARSIM & ICSM 90 ; Ankudinov V. et al. (1990), même congrès ; Amin O. M., Hasegawa K. (2010), JASNAOE (corrections de petits fonds).
- Taimuri G., Matusiak J., Mikkola T., Kujala P., Hirdaris S. (2020). *A 6-DoF maneuvering model for the rapid estimation of hydrodynamic actions in deep and shallow waters.* Ocean Engineering 218, 108103.
- Barrass C. B. (2004). *Ship Squat and Interaction* ; Serban P. S., Panaitescu V. N. (2016), *Comparison between formulas of maximum ship squat*, Scientific Bulletin of Naval Academy XIX(1):105–111.
- Lackenby H. (1963). *The effect of shallow water on ship speed.* Shipbuilder and Marine Engine-Builder 70 (forme des procédures de l'ITTC).
- Godot Engine — documentation et publications officielles. https://docs.godotengine.org · https://github.com/godotengine/godot/releases
- NMEA — *NMEA 0183 Interface Standard*, v4.11 ; CEI — IEC 61162-450 éd. 2 (2018), *Maritime navigation and
  radiocommunication equipment and systems – Digital interfaces – Part 450: Multiple talkers and multiple listeners –
  Ethernet interconnection* (format des datagrammes NMEA du serveur).
- UIT — Recommandation ITU-R M.1371-5 (2014), *Technical characteristics for an automatic identification system* (messages
  AIS 1 et 5).
- OHI — S-57 éd. 3.1, *IHO Transfer Standard for Digital Hydrographic Data* (cartes vectorielles de la zone d'essai) ;
  ISO/IEC 8211.
- OpenBridge Design System — OpenBridge Web Components v1.0.1, Apache-2.0.
  https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents
- OpenCPN 5.14.2 — logiciel libre de navigation (GPL-2.0), https://opencpn.org (ECDIS provisoire, installé à part).

- OMI — RIPAM/COLREG 1972, règles 20 à 30 (feux et marques des PNJ, 0.18.0) ; Khronos Group — *glTF 2.0 Specification* (2021) ; ISO/PAS 17506:2012 (COLLADA 1.5) (chaîne d'import des modèles 3D, 0.18.0).
- OHI — S-57 éd. 3.1, *IHO Transfer Standard for Digital Hydrographic Data* (structure, catalogue d'objets) ; OHI — S-52, *Specifications for Chart Content and Display Aspects of ECDIS* (couleurs jour, crépuscule, nuit, lues dans s57data/chartsymbols.xml d'OpenCPN 5.14.2) (0.19.0).
- SHOM — MNT TANDEM du détroit du Pas-de-Calais ; Références Altimétriques Maritimes 2025 ; OpenStreetMap — balisage OpenSeaMap (https://wiki.openstreetmap.org/wiki/Seamarks) ; Mapbox — earcut (triangulation, licence ISC, algorithme récrit) ; Calais Port 2015 — dossier du débat public (2009) (0.19.0).
- Furuno — notices *FA-170* (OME-44900-G), *FE-700* (OME-23660-U2), *RD-50* (OME-44530-D6), *DS-80* (OME-72470-R), guide *GP-170* (OSE-44820-C) ; Sperry Marine — *NAVIPILOT 4000 Heading Control System, Installation and Operation Manual* (5001916 Rev B, 2010) ; ZÖLLNER Signal GmbH — fiches *Signal Automaton 10+SGA* et *6+S* ; Glamox / Aqua Signal — fiche *NL95 Navigation Light Control* : aspect et logique d'interface résumés, rien n'est recopié (0.20.0).

### Documents utiles
- OMI — Résolution MSC.137(76), *Normes de manœuvrabilité des navires* ; MSC/Circ.1053.
- Kongsberg — *K-Sim Navigation*, brochure.
- ISSIMS GmbH (Rostock-Warnemünde) — planification de manœuvre par simulation accélérée : vitesses transversales à
  l'avant et à l'arrière dans un panneau de manœuvre.
- Benedict K. et al. (2014). *Simulation Augmented Manoeuvring Design and Monitoring – a New Method for Advanced Ship Handling.* TransNav 8(1).
- SHOM — *Références Altimétriques Maritimes*, Licence Ouverte 2.0. https://www.data.gouv.fr/datasets/references-altimetriques-maritimes
- IGN — LiDAR HD, BD TOPO, BD ORTHO, Licence Ouverte 2.0. https://geoservices.ign.fr
- OpenStreetMap — balisage `seamark:*`, ODbL. https://www.openstreetmap.org/copyright
- DNV-ST-0033 — *Maritime simulator systems.*
- IACS — UR M61, *Starting arrangements of internal combustion engines* (nombre de lancements à l'air).
- OMI — Résolution MSC.232(82), *Normes de fonctionnement des ECDIS*.

- Fossen T. I. (2021). *Handbook of Marine Craft Hydrodynamics and Motion Control*, 2e éd., Wiley, ch. 10 et 12 (guidage par ligne de visée) ; PythonVehicleSimulator (T. I. Fossen, MIT), relu sans reprise de code.

---

*Pytheas — ETDEL 2026 — licence à définir*
