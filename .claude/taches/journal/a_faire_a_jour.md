<!-- ETDEL © 2026 — compte rendu : sections « À faire » des consignes remises à jour (17/12/2026) -->
# Sections « À faire » des consignes remises à jour (17/12/2026)

Chantier `a_faire`, branche `chantier/a_faire`. Lecture et rédaction seulement : aucun test, aucun serveur.
Classement de chaque entrée d'origine : **faite** (preuve), **dépassée** (dépôt, chantier, zone ou découpage disparus,
ou décision d'ETDEL qui l'a remplacée), **encore due**, **attend ETDEL**, **doute**.

## Avant tout : le jalon 0.29.0 est-il clos ?

Les sources se contredisent ; rien n'est tranché ici :
- `Pytheas/CHANGELOG.md` porte « ## 0.29.0 — 29/11/2026 — Monde de la Manche », avec « Jalon clos », et `__version__` vaut `0.29.0` (`pytheas/__init__.py`, `Phileas/project.godot`) ;
- `CLAUDE.md` (« Jalon en cours ») dit 0.29.0 en cours et la 0.27.0 dernière version livrée ;
- `docs/90_organisation.md` § 15, « État », dit encore la 0.28.0 en cours sur des chantiers disparus (`3D`, `geo_monde`, `radar`, `radar_phileas`, `ecdis_phileas`). Ce paragraphe est du corps : non touché.

La liste ci-dessous suit les critères de sortie de la 0.29.0 (document 30) et les « À faire 0.29.0 » des documents, comme si le jalon était ouvert.

## (d) Ce qui reste dû pour clore le jalon 0.29.0

### Critères de sortie (document 30)
1. Cellules U5 et U4 du Havre lisibles dans OpenCPN, avec la U3 : **attend ETDEL** (`XX5LEHAV` relue par lui avant la passe des éditions du 10/12/2026, à relire depuis : journal `monde_passe_editions.md` l. 86).
2. Concordance maître ↔ cellule ↔ 3D à moins de 5 cm, superposition à moins de 1 m : **rempli** (recette conforme et preuve 27 sur 27, 10/12/2026 ; `recette.py`, tolérance 0,05 m).
3. Navire de test au bon endroit dans OpenCPN par NMEA : **attend ETDEL** (contrôle en direct du § 6.7, jamais consigné).
4. Tenue du plein visible au Havre en VE : **attend ETDEL** (aucun essai consigné).
5. Fluidité au moins égale à la cible sur la machine de référence : **attend ETDEL** (mesure sur ses PC ; une seule mesure, en maquette grise, le 17/11/2026).
6. Budgets de la banque fixés : **à faire par les agents** (cases non cochées au § 7.13).

### Ce qui bloque aussi le jalon
- **Agents** : couche de séance (monde, instruments, postes) ; Phileas au contrat du monde pour ses cartes (document 50) ; `obstacles.json` testé dans les contacts (document 10) ; données que le moteur attend (nature du fond, masse volumique par endroit, défenses, berges) et alerte du bord du monde ; AIS AtoN ; LOD, collisions et compression des textures de Phileas exporté ; tuiles de 15 listées et non construites (Honfleur, S03, S05, sas de Tancarville) et maître du chenal d'approche ; carte 2D de la cabine sur les tuiles de carte du monde. Le reste de l'« À faire 0.29.0 » (contrôles, outils, banque, consignes à écrire) ne conditionne pas un critère.
- **ETDEL** : essai d'entrée du Havre au flot (berge, courant traversier) ; aspect de l'habillage ; points à trancher sur Le Havre, son édition 4, Port 2000, le relief, l'embouchure, Antifer et ses modèles ; validation du Havre, qui ouvre le retrait de la zone d'essai. Repris de `CLAUDE.md` : gel 4 de `seine_aval`, un nouvel essai (version compilée, Android), les questions ouvertes des chantiers.

## Compte des entrées

Entrées de premier rang des sections « À faire » (puces et points numérotés), avant et après :

| Document | Avant | Après | Taille de la section |
|---|---|---|---|
| 00 Cadre | 7 | 4 | 1 841 → 1 168 octets |
| 10 Physique | 22 | 19 | 5 473 → 4 188 octets |
| 20 Instruments | 31 | 24 | 8 052 → 4 819 octets |
| 30 Monde | 56 | 48 | 35 633 → 14 853 octets |
| 40 Navires | 10 | 9 | 3 504 → 1 119 octets |
| 50 Postes | 64 | 60 | 16 137 → 13 074 octets |
| 90 Organisation | 9 | 1 | 1 594 → 309 octets |

Depuis (17/12/2026, chantier `variation_wmm`) : l'entrée de la variation WMM est retirée de 20 et de 30, une de moins dans chacun ; la section 0.28.0 du document 30 ne garde que ses critères de sortie.

Le nombre baisse peu dans 10, 20 et 50 : la plupart de leurs entrées portent sur des jalons à venir (0.33.0 et suivants), encore dus et seulement raccourcis. Dans 30, les sous-points de la pyramide et les points « à trancher » sont regroupés sous « À faire par les agents » et « Attend ETDEL ».

## (a) Entrées d'origine, classement et preuve

### Document 90 — Organisation

| # | Entrée d'origine (jalon) | Classement | Preuve |
|---|---|---|---|
| 1 | Définitions d'agents réécrites d'après le § 14.1 (0.25.0) | faite | `.claude/agents/` : 15 définitions, agents `monde_*` présents, ni `zones` ni agents de port |
| 2 | `CLAUDE.md` aligné sur les documents (0.25.0) | faite | `CLAUDE.md` décrit le dépôt unique, les documents à lire, les commandes à jour |
| 3 | `LISEZMOI.md` : projets et dossiers communs (0.25.0) | faite | `LISEZMOI.md` à la racine, tableau des projets et des dossiers |
| 4 | `chantier.py` : liens réduits à ce que git ne suit pas (0.25.0) | faite | `chantier.py` : copie du dépôt entier, liens vers `.venv`, `enregistrements`, `config_locale.toml` seulement (`LISEZMOI.md` l. 25, § 14.3) |
| 5 | Mémoires de projet alignées (0.25.0) | faite | `.claude/memoire/` : 33 notes, dont « Dépôt unique GitHub » qui remplace les anciennes |
| 6 | Crochet `commit-msg` dans Phileas et Gnomon (0.25.0) | dépassée en partie, **encore due** pour le reste | Phileas n'est plus un dépôt (dépôt unique, ETDEL 07/12/2026) ; mais aucun crochet `commit-msg` dans `_SIMU\.git\hooks` ni `Gnomon\.git\hooks` (seuls les `.sample`), alors que le § 14.5 dit qu'un crochet local refuse ces messages : gardée, réécrite |
| 7 | README et `CHANGELOG.md` de Pytheas, README de Phileas (0.25.0) | dépassée | dépôt unique : `README.md` à la racine, `Pytheas/README.md` et `README.en.md`, `Pytheas/CHANGELOG.md` tenus ; plus de README de Phileas à part |
| 8 | Commit, push, clôture de la 0.25.0 (0.25.0) | faite | `Pytheas/CHANGELOG.md` : « 0.25.0 — 11/11/2026 » |
| 9 | Dépôt git local de Monde, périmètres des agents Monde (0.28.0) | dépassée | dépôt unique depuis le 07/12/2026 (Monde dans `Pytheas\monde_production`) ; définitions `monde_socle`, `monde_s57`, `monde_3d`, `monde_recette` écrites |

### Document 00 — Cadre

| # | Entrée d'origine (jalon) | Classement | Preuve |
|---|---|---|---|
| 1 | `.gitignore` de Pytheas : retirer `donnees/` et `bibliotheque/zones/*/paquet/` (0.25.0) | faite | `Pytheas/.gitignore` ne porte plus aucune des deux lignes |
| 2 | README § 9 et § 10 en accord avec le § 3 (0.25.0) | **encore due**, critères d'origine gardés | `Pytheas/README.md` § 9 : « Aucune donnée tierce n'est versionnée », modèles reçus « jamais versionnés », « projet Monde » ; `README.en.md` l. 521 et 527 de même ; § 10 déjà conforme (livrées réelles citées comme marques). Hors de l'entrée : `README.en.md` l. 241 et 471 parlent encore de `zone.toml` et de `paquet/` |
| 3 | Commentaires qui citent `docs/questions_en_attente.md` (0.25.0) | **encore due** (réduite) | une seule mention reste : `pytheas/commun/types.py:158` ; les quatre autres fichiers n'en portent plus |
| 4 | `PROTOCOLE_RESEAU.md` § 12 : écarts en vigueur seulement (0.25.0) | **encore due** | § 12 (l. 2182–2203) garde les lignes des protocoles 0 et J1b (UDP binaire, empreinte, description du navire, mesures) |
| 5 | Message et aide de `--supervision` sans renvoi à J6 (0.25.0) | **encore due** | `pytheas/serveur/__main__.py` l. 160 et 175 : « à partir de J6 », « disponible à partir du jalon J6 » |
| 6 | Lambert Manche dans le moteur, zone au contrat du monde, cotes au NM, marée VE/ME (0.28.0) | faite ; la partie « zone d'essai garde son plan local » est dépassée | `pytheas/commun/geo.py` (Lambert Manche), `maree.py` (scénarios VE et ME) ; `CHANGELOG.md` « Module géo Lambert Manche », « Zone livrée par la production du monde » ; « Lambert Manche seul » (décision d'ETDEL du 15/11/2026, § 4.7 et Questions ouvertes 6) remplace le plan local de la zone d'essai |
| 7 | Protocole : zone et fichiers d'après le contrat du monde (0.29.0) | faite | `PROTOCOLE_RESEAU.md` journal des versions 0.28.0 et 0.29.0 : rôles `monde`, `balisage`, `tuiles`, `banque`, `mer`, `plans_eau` ; constantes `ROLE_FICHIER_*` |

### Document 40 — Navires

| # | Entrée d'origine (jalon) | Classement | Preuve |
|---|---|---|---|
| 1 | Relevé de l'essai du chalutier de 20 m du 18/11/2026 : recherche du Pytheas voisin, gabarit `peche`, fiches `chalutier_20` et `chalutier_24` calées sur leur modèle reçu, réimport (0.30.0) | faite | l'entrée le disait déjà « corrigé et dans `main` » ; `navires/chalutier_20/navire.toml` : d = 2.11, D_P = 0.99 ; `navires/chalutier_24/navire.toml` : d = 1.94, D_P = 1.25, chacun avec « décision d'ETDEL du 18/11/2026 » en commentaire ; `CHANGELOG.md` « Chalutiers de 20 m et usé calés sur leur modèle reçu » |
| 2 | Modèles reçus et consoles demandés au serveur (0.30.0) | **encore due** | `Phileas/navires3d/modele_tiers.gd` l. 16 : « Chaque cabine lit ses propres fichiers » ; § 8.5 renvoie à cette entrée |
| 3 | Assistant navires (0.42.0) | **encore due** | aucun client Godot d'édition de fiche |
| 4 | KCS (0.42.0) | **encore due** | pas de dossier `navires/kcs*` |
| 5 | Vraquier Supramax (0.42.0) | **encore due** | pas de dossier de vraquier |
| 6 | Petites unités (pilotine) (0.42.0) | **encore due** | pas de dossier de pilotine |
| 7 | Autres modèles physiques (0.42.0) | **encore due** | — |
| 8 | Cas de chargement par navire (0.42.0) | **encore due** | un seul chargement par fiche |
| 9 | Remorqueur ASD (0.45.0) | **encore due** | — |
| 10 | Antennes radar animées (0.45.0) | **encore due** | — |

### Document 10 — Physique

| # | Entrée d'origine (jalon) | Classement | Preuve |
|---|---|---|---|
| 1 | Plan de calcul Lambert Manche (0.28.0) | faite | `pytheas/commun/geo.py` ; `CHANGELOG.md` « Module géo Lambert Manche », « Lambert Manche seul » |
| 2 | Marée et courant VE/ME, plans d'eau, porte d'écluse et ses signaux (0.28.0) | faite ; règle déplacée | `CHANGELOG.md` 0.29.0 « Marée d'un monde », « Portes d'écluse » ; feux des mâts dessinés par `Phileas/poste/vue3d/decor_portes.gd` (3 rouges ou 3 verts) ; la règle « ni prédiction harmonique datée, ni atlas, ni interpolation entre ports » n'était écrite qu'ici : déplacée au § 5.8 (voir b) |
| 3 | Courant aux trois points de la coque dans les efforts (0.28.0) | **encore due** | `pytheas/serveur/integrateur.py` l. 243 et 256 : `env.courant_milieu` seul |
| 4 | Fond synthétique propre au banc (0.29.0) | **encore due** | `banc_essais/essais_j5.py` : E5-4 sur le scénario `essai_chenal_petits_fonds` de la zone d'essai |
| 5 | Livrables du monde lus par le moteur (0.29.0) | en partie faite, **encore due** pour le reste | grille et `plans_eau.json` lus (`zone.py`, `maree_monde.py`) ; faces d'ouvrages (`CHANGELOG.md` « Contacts du monde ») ; `obstacles.json` chargé dans `zone.obstacles_monde` (`zone.py` l. 793) mais absent de `obstacles_zone` (`physique/contact.py` l. 489) ; nature du fond, masse volumique par endroit (`MASSE_VOLUMIQUE_MONDE` unique), défenses, berges, bord du monde : non livrés |
| 6 | Essai d'entrée du Havre, berge et courant traversier jugés (0.29.0) | **attend ETDEL** | Questions ouvertes 1 et 3 ouvertes ; dérive de 170 m : cause non établie (aucun journal ne la conclut) |
| 7 | Quatre-temps en manœuvre, loi MaK (0.30.0) | faite ; reste **attend ETDEL** | `CHANGELOG.md` « Quatre-temps en mode combiné » (banc complet, E4-18) ; § 5.4 décrit la loi ; question 9 fermée le 27/11/2026, question 10 ouverte. `loi_inversion` et mode manœuvre « gardés tels quels » (ETDEL, 17/11/2026) : le § 5.4 les décrit déjà tels quels |
| 8 | Heure de PM, régime ou coefficient saisis par l'instructeur (0.30.0) | faite | `CHANGELOG.md` 0.29.0 : « coefficient, port de référence et heure de PM réglables au poste instructeur » ; § 5.8 (pleine mer datée, ETDEL 16/12/2026) |
| 9 | Marée figeable (0.30.0) | **encore due** | aucun code (`maree_figee`, `figer` absents de `pytheas` et `Phileas`) |
| 10 | 6DDL, houle, squat dynamique (0.33.0) | **encore due** | jalon à venir |
| 11 | Module `mouillage` (0.34.0) | **encore due** | jalon à venir |
| 12 | Amarres, treuils, bollards (0.35.0) | **encore due** | jalon à venir |
| 13 | Défenses de quai activables (0.35.0) | **attend ETDEL** | choix à lui poser avant de coder ; étude `.claude/taches/journal/defenses_quais_etude.md` présente |
| 14 | Élément « ligne » générique (0.35.0) | **encore due** | jalon à venir |
| 15 | Retour arrière (0.37.0) | **encore due** | jalon à venir |
| 16 | Pannes de machine (0.41.0) | **encore due** | jalon à venir |
| 17 | Homme à la mer et objets à la dérive (0.41.0) | **encore due** | jalon à venir |
| 18 | Propulsion azimutale (0.45.0+) | **encore due** | jalon à venir |
| 19 | Interactions navire-navire (0.45.0+) | **encore due** | jalon à venir |
| 20 | Remorqueurs (0.45.0+) | **encore due** | jalon à venir |

### Document 20 — Instruments

| # | Entrée d'origine (jalon) | Classement | Preuve |
|---|---|---|---|
| 1 | Instruments sur le module géo : moteur en Lambert Manche, GPS par projection inverse, cap vrai par la convergence (0.28.0) | faite | `pytheas/commun/geo.py` ; `serveur/publication.py` l. 774–775 (`vers_wgs84`, γ) ; `tests/noyau/test_lambert_seul.py` |
| 1b | … variation WMM à la date de la séance (0.28.0) | faite (17/12/2026, chantier `variation_wmm`, commit `8a607c2`) ; entrée retirée, règle au § 6.2 | `geo.declinaison_wmm`, `pytheas/commun/wmm2025.py` (WMM.COF officiel) ; `exercice.VariationZone` (nœud de 1 km, date du début de l'exercice) ; `tests/capteurs/test_variation_wmm.py` (valeurs d'essai NOAA, BGS au Havre et à Douvres, compas sur `manche`) ; questions 65 à 68 du document 20 |
| 2 | Essais à refaire : GPS par projection inverse, convergence, cap compas (0.28.0) | convergence et cap compas faits ; **encore due** pour le GPS | `tests/noyau/test_lambert_seul.py:37`, `tests/scenarios/test_scenario.py:45`, `tests/capteurs/test_compas.py` ; aucun test de la chaîne position → lat, lon |
| 3 | NMEA vers OpenCPN sur U5 et U4 du Havre avec la U3 (0.29.0) | **attend ETDEL** | cellules `XX5LEHAV`, `XX4LHAPP` livrées ; contrôle en direct du § 6.7 jamais consigné ; validation dans OpenCPN : la sienne (§ 14.6) |
| 4 | `balisage.json` lu par les instruments : AIS AtoN ; RACON (0.29.0) | **encore due** | aucun message 21 dans `pytheas/` ; `balisage.json` sans clé `mmsi`/`ais` ; RACON hors calcul (`capteurs/radar/echos.py:25`) |
| 5 | Couche de séance appliquée aux instruments (0.29.0) | **encore due** | aucun code de couche de séance dans `pytheas/` ni `Phileas/` |
| 6 | Essais NMEA et AIS (0.29.0) | Python fait ; **encore due** en GDScript et pour le recodage | `tests/capteurs/test_capteurs_doubles.py:124-143` rejoue `exemples_nmea` ; aucun test GDScript ; aucun recodage des messages 1 et 5 comparé au caractère |
| 7 | OpenCPN dans une cabine : cellules, fichiers de séance GRIB et .tcd (0.31.0) | cellules et sortie faites ; **encore due** pour GRIB et .tcd | `pytheas/outils/opencpn.py`, `installation/NOTICE_OPENCPN.md` ; ni `grib` ni `tcd` |
| 8 | ECDIS provisoire : cellules S-57, symboles, navire propre qui disparaît, GPS lissé, milles (0.31.0) | cellules et milles faits ; symboles : question 6 ; **doute** sur le navire propre et le lissage, gardés | `socle/carte_s57/carte_s57.gd` ; `poste/ecdis/ecran_ecdis.gd:224-236` (NM) ; journal `defauts_ecdis_manche.md` § 3 (correctif partiel) ; aucun lissage trouvé |
| 9 | Un interrupteur par appareil, onglet et copie (0.31.0) | faite | `serveur/monde.py:900-914` (`regler_afficheur`, « instrument/copie ») ; `protocole.py` `AFFICHEURS`, `afficheurs_allumes` |
| 10 | Afficheurs éteints au premier lancement, gardés d'un exercice au suivant (0.31.0) | faite | `serveur/salle.py:620-623, 773-786` ; `CHANGELOG.md` « Retour des postes » (16/12/2026). La phrase sur l'onglet ECHO SOUNDER décrivait le défaut d'alors : `appareil_fe700.gd:70-72` et le § 6.8 font repartir seuils et alarmes des défauts |
| 11 | Essais du prédicteur (0.31.0) | **encore due** | aucun test du prédicteur (`Phileas/tests/` : deux scripts sans rapport) |
| 12 | WEATHER et ADAPTIVE (0.33.0) | **encore due** | `appareil_navipilot.gd:27` |
| 13–17 | Capteurs sur mesures, bras de levier, pannes, pilote et prédicteur sur mesures (0.36.0) | **encore due** | `capteurs/mesures.py:6` « sans bruit, biais, latence ni panne » ; `monde.py:720` `mesures_pilote` |
| 18 | ECDIS définitif (0.38.0) | faite ; **attend ETDEL** (jugement) | `Phileas/poste/ecdis/ecran_ecdis.gd` ; question 1 réglée |
| 19 | Préparation et contrôle de la route (0.38.0) | faite | `poste/ecdis/routes_ecdis.gd`, `route_ecdis.gd`, `dangers_ecdis.gd` |
| 20 | Alarmes de l'ECDIS (0.38.0) | faite | `poste/ecdis/alertes_ecdis.gd:53-59` (Crossing Safety Contour, Chart Dangers, Off Track) |
| 21 | Première version de Phileas Radar (0.39.0) | faite ; règle déplacée | `poste/radar/ecran_radar.gd`, `arpa.gd`, `traitement_radar.gdshaderinc` ; `CHANGELOG.md` « Phileas Radar », « ARPA » ; décisions du 14/11/2026 portées au § 6.3 ; le « reste du § 6.3 » (manœuvre d'essai, zones de garde, route en haut, RACON et SART) : **encore due** |
| 22 | Pas de faux magnétron ni d'afficheur externe ; processus radar, client (0.39.0) | faite ; règle déplacée | `capteurs/radar/processus.py`, `video.py`, `poste/radar/video_radar.gd` ; contrôle de superposition radar/carte : **doute**, gardé |
| 23 | Deux émetteurs X et S, TUNE et AFC (0.39.0) | faite ; règle déplacée | `ecran_radar.gd:202-205` `EMETTEURS` ; `processus.py:47-51` ; `CHANGELOG.md` « Radar (J20, en cours) » |
| 24 | Cap et vitesse de l'écran radar (0.39.0) | faite ; règle déplacée | `ecran_radar.gd:201, 211-212, 538-541, 692-716` |
| 25 | Échos du relief par « horizon courant » (0.39.0) | faite ; règle déplacée | `capteurs/radar/echos.py:8-15, 130-135` |
| 26 | Grille radar par tuile de niveau 9, voie (c) (0.39.0) | **encore due** | `capteurs/radar/grille.py`, `processus.py:36-45` : fenêtres de 5 et 20 m, aucune tuile de niveau 9 |
| 27 | Chaîne de réception, RACON et SART (0.39.0) | STC, FTC, gain faits ; **doute** sur les lois sourcées ; RACON et SART **encore dus** | `traitement_radar.gdshaderinc` ; question 24 ouverte ; `echos.py:25` |
| 28 | Pistes ARPA en TTM vers OpenCPN (0.39.0) | **encore due** | aucune phrase TTM dans `pytheas/` ni `Phileas/` |
| 29 | Trafic en nombre au radar, message `navires`, classe B (0.40.0) | message `navires` fait ; le reste **encore dû** | `protocole.py:59` `TAILLE_MAX_LIGNE` ; pas de message 18 dans `commun/nmea.py` |
| 30 | Pannes d'instruments par l'instructeur (0.41.0) | **encore due** | aucun message de panne dans `protocole.py` |
| 31 | ARPA avancé (0.45.0+) | **encore due** | — |

### Document 50 — Postes

| # | Entrée d'origine (jalon) | Classement | Preuve |
|---|---|---|---|
| 1 | Phileas lit le contrat du monde à la place du paquet de zone (0.29.0) | vue 3D faite ; cartes : **doute**, gardées ; retrait du paquet : **encore dû** (avec la zone d'essai) | `poste/vue3d/decor_tuiles.gd` (`charger_monde`, index format 2), `decor_balisage.gd` ; `poste/carte_tuiles.gd` lit `carte/tuiles/` ; `reseau/paquet_zone.gd`, `decor_objets.gd` lisent `decor3d/`, `objets3d/` |
| 2 | Couche de séance (0.29.0) | **encore due** | aucun code |
| 3 | Vue 3D : tuiles par niveau autour de chaque caméra (0.29.0) | faite autour du navire joué ; **doute** pour plusieurs caméras | `decor_tuiles.gd` `RAYONS_NIVEAUX` |
| 4 | LOD, collisions, compression des textures sur le monde (0.29.0) | **doute**, gardée | `project.godot` : `import_etc2_astc` seul ; aucune vérification consignée |
| 5 | Fluidité sur la machine de référence (0.29.0) | **attend ETDEL** | mesure sur ses PC |
| 6 | Tests GDScript (0.29.0) | **encore due** | `Phileas/tests/` : deux scripts |
| 7 | Déroulé du § 10.2 (0.30.0) | Lancer en pause et « Déclencher » faits ; Charger, Décharger, « Philéas » **encore dus** ; serveur sans monde et rôle sans relance : **doute** | `serveur/salle.py:837-903` (`lancer`, `declencher`) ; aucune action « décharger » ; aucun « Philéas » |
| 8 | Tout modifiable à tout moment (0.30.0) | faite pour l'essentiel ; la règle vit au § 10.2 | `CHANGELOG.md` 0.29.0 (marée avant et pendant), `salle.py` (`deplacer`, `ajouter_pnj`, `regler_route`) |
| 9 | Changement de modèle : vitesse et régime bornés (0.30.0) | **doute**, gardée | rien trouvé dans `salle.py` ; la règle vit au § 10.2 |
| 10 | Bord du monde : alerte à l'instructeur seul (0.30.0) | eau profonde faite ; alerte **encore due** | `zone.py:699-701` `cote_hors_monde` ; `HORS_ZONE` encore publié (`protocole.py`) et affiché au conning |
| 11 | Monde demandé au serveur, cache disque retiré (0.30.0) | **encore due** | `reseau/paquet_zone.gd:16` `DOSSIER_CACHE := "user://paquets"` |
| 12 | Marée au poste instructeur ; vue 3D niveau, estran, balises, écluses, lune (0.30.0) | faite sauf le niveau figeable (**encore dû**) | `protocole.py` `_REGLAGE_MAREE` (coefficient, PM) ; `decor_balisage.gd` (flottants) ; `CHANGELOG.md` 0.29.0 « Portes d'écluse » ; `commun/lune.py`, lune calée sur la marée (16/12/2026) |
| 13 | Remarque du 16/11/2026 : trafic, vérification d'ensemble (0.31.0) | **attend ETDEL** | défauts à lui montrer avant correction ; pas faite |
| 14 | Place pour la carte, traits fins (0.31.0) | polices réduites faites ; colonne repliable et comparaison au raster **encore dues** | `instructeur.gd:152-156` ; aucun repli ; chemin `instructeur/carte_marine/` disparu, code dans `socle/carte_s57/carte_s57.gd` |
| 15 | Carte de l'instructeur selon le § 10.2 (0.31.0) | faite | `instructeur.gd:826-828` (couleurs de jour seules), `:576` (mètres sous 0,1 mille), `instructeur/regards_vues.gd` |
| 16 | Mentions (0.31.0) | **encore due** | `instructeur.gd:493` « Vérité du serveur » en toutes lettres ; texte de la vue 3D non trouvé |
| 17 | Mode labo : vecteurs d'efforts et courbes (0.31.0) | faite | `instructeur/environnement/efforts_modules.gd` ; `protocole.py` `EFFORTS` |
| 18 | Trafic : création, placement, suppression d'un scénario (0.31.0) | suppression faite ; revalidation **attend ETDEL** ; le reste **doute**, gardé | `protocole.py` `ACTION_SUPPRIMER` |
| 19 | Créateur de cabine (0.31.0) | fait en grande partie ; règle déplacée | `instructeur/configurateur/configurateur.gd` (magnétisme, Cabine 1, sortie son, portrait, plein écran) ; orientation (ETDEL, 11/11/2026) portée au § 11.11 ; doublons, répartition par PC, informations de fenêtre : **doute**, gardés |
| 20 | Prise de commande par organe (0.31.0) | **attend ETDEL** | code fait (`serveur/poste_commande.py`) ; question 3 |
| 21 | Vue 3D : plein écran par place ; dézoom ; hauteur d'œil (0.31.0) | plein écran fait ; dézoom **doute** ; hauteur d'œil **encore due** (le recul est fait) | `CHANGELOG.md` « Plein écran choisi par place » ; `poste/vue3d/timonerie.gd` |
| 22 | Défauts de l'essai des exe du 23/11/2026 (0.31.0) | navire inconnu fait ; radar d'essai et ECDIS **encore dus** (sur demande d'ETDEL) | `CHANGELOG.md` 0.29.0 « message d'erreur pour un navire demandé absent du scénario » |
| 23 | Android (0.31.0) | mise à l'échelle faite ; essai **attend ETDEL** | `socle/android.gd` |
| 24 | Fenêtre de cabine, reconnexion (0.31.0) | faite ; défaut « /2 » accepté, **attend ETDEL** | `CHANGELOG.md` « Retour des postes » |
| 25 | Essais réels jamais faits (0.31.0) | **attend ETDEL** | « Port 2000 » et « Le Havre » s'entendent comme scénarios du monde `manche` |
| 26 | Adresse du serveur ; bandeau « navire figé » (0.31.0) | **doute**, gardée | `accueil.gd` : adresse gardée par poste ; infobulle non cherchée |
| 27 | ECDIS sur S-57 et essai d'OpenCPN (0.31.0) | **attend ETDEL** | § 6.7 |
| 28 | Brume et pluie de loin (0.32.0) | **encore due** | rien dans `poste/vue3d/` |
| 29 | Feux éteints le jour (0.32.0) | code fait ; règle du balisage déplacée ; écran et `exhibition` **attend ETDEL** ; ponts du trafic **doute** | `feux_navire.py:321-324` `HAUTEUR_COUCHER` ; `socle/feux.gd:32-37, 110-113` |
| 30 | Lumières selon portée et distance (0.32.0) | feux faits ; villes **encore dues** | `socle/feux.gd:14-17` |
| 31 | Nuit sans lune (0.32.0) | **attend ETDEL** | — |
| 32 | Remous des propulseurs d'étrave (0.32.0) | **encore due** | `sillages.gd` sans propulseur |
| 33 | Moutons ; mer près des côtes (0.32.0) | **attend ETDEL** | jugement à l'écran |
| 34 | Sons du bord (0.32.0) | **encore due** | `poste/conning/sons.gd` : aucun fichier son |
| 35 | Signaux sonores du trafic et du balisage (0.32.0) | trafic fait ; balisage **encore dû** | `sons.gd` ; § 9.3 ; document 30 l. 667 |
| 36–40 | Houle, tangage, sillage, houle réglée, origine flottante (0.33.0) | **encore due** ; sillage : **doute** (bras de Kelvin et remous d'hélices déjà dans `sillages.gd`, à rejuger ; l'entrée le dit) | `passerelle_3d.gd:10` « pas encore simulés (J13) » ; `trafic/cinematique.py:12` |
| 41 | Onglet Mouillage (0.34.0) | **encore due** | `conning_onglets.gd` : ANCHOR `OngletAVenir` |
| 42 | Onglet Amarrage (0.35.0) | **encore due** | `onglet_a_venir.gd` |
| 43 | Défenses activables (0.35.0) | **attend ETDEL** | étude présente, choix à lui poser |
| 44–46 | Retour arrière, sessions archivées, rejeu (0.37.0) | **encore due** | seul `pytheas.outils.rejouer` en ligne de commande |
| 47 | Application Phileas ECDIS (0.38.0) | faite | `installation/export_presets.modele.cfg` « Phileas ECDIS » ; `construire.ps1` `Phileas-ECDIS.exe` |
| 48 | Reste de l'ECDIS : cartes de toutes les zones, Nord vrai, loxodromie, RTZ, Mercator retirée ; RPM, TRD, Day Black, double précision (0.38.0) | faits sauf RPM, TRD, Day Black, RTZ (**encore dus** ; RTZ : routes en JSON simple, `route_ecdis.gd` l. 15, question 35 du document 20) et double précision (**doute**) | `carte_s57.gd` `choisir_cellules` ; `socle/geo.gd:83` `rotation_nord_vrai` ; `calculs_ecdis.gd:49-54` ; `ecran_ecdis.gd:3720` « faute de phrases RPM et TRD du serveur » ; décisions des 15 et 30/11/2026 au § 11.3 et dans `CLAUDE.md` |
| 49 | Reste de l'écran radar : message `radar`, `radar.json`, `--port-radar`, deux émetteurs (0.39.0) | faits sauf la lecture canonique (**doute**) | `exemples_protocole/radar.json`, `installation/NOTICE_RADAR.md`, `poste/arguments.gd` ; `ecran_radar.gd` `EMETTEURS` |
| 50 | Application Phileas Radar ; radar et ECDIS côte à côte (0.39.0) | application faite ; côte à côte **encore dû** | préréglage « Phileas Radar », `construire.ps1` ; § 11.3 « à venir » |
| 51–52 | Trafic réactif, crabe (0.40.0) | **encore due** | `trafic/cinematique.py` |
| 53–55 | Pannes, messages, homme à la mer (0.41.0) | **encore due** | aucune action de panne dans `protocole.py` |
| 56–57 | Débriefing (0.43.0) | **attend ETDEL** puis **encore due** | à revoir avec lui |
| 58–59 | Gnomon, manettes HID (0.44.0) | **encore due** | — |
| 60–63 | Options (0.45.0+) | **encore due** | aucun écran « À propos » isolé ; aucune VHF |

### Document 30 — Monde

| # | Entrée d'origine (jalon) | Classement | Preuve |
|---|---|---|---|
| 1 | 3. Variation WMM dans `geo.py` (0.28.0) | faite (17/12/2026, commit `8a607c2`) ; entrée retirée ; `magnetisme/` du contrat non livré (question 68 du document 20) | `geo.py` `declinaison_wmm`, `champ_wmm` (§ 7.12.2) ; coefficients dans `pytheas/commun/wmm2025.py` ; `exporteur.py:20` « Hors champ : MAGVAR » reste vrai pour les cellules |
| 2 | 7. Ports de marée, module `maree.py` (0.28.0) | faite | `monde/manche/maree/ports.json`, `fleuves.json`, `VE`, `ME` ; `pytheas/commun/maree.py` |
| 3 | 8. Tuile de niveau 9 de la baie de Seine, cellule U3 (0.28.0) | faite | tuiles 9/255/175 et 9/256/175 dans l'index ; `XX3SEINE.000` |
| 4 | Critères de sortie de la 0.28.0 | remplis | `maree.py` l. 20-23 (somme d'harmoniques, interpolation entre ME et VE), `tests/environnement/test_horloge_maree.py` ; cellule vue et validée par ETDEL dans OpenCPN (journal `monde_base_baie_de_seine.md` l. 64 et 78). Un agent l'avait d'abord classée « attend ETDEL » (SCAMIN à lire, `monde_base_cellule.md:229`) : la validation consignée l'emporte. Ligne gardée : elle définit le jalon |
| 5 | Pyramide : étape 2, T2 à T12 (0.29.0) | faite | index au format 2 (435 tuiles) ; `bathymetrie.py:442` `BathymetrieNiveaux` branchée (`zone.py:725`) ; recette conforme 574 contrôles, preuve 27/27 (commits `a7df5ad`, `3cd14a2`) ; monde distribué (`c84fc6d`), scénarios repointés (`b685422`), dossier d'essai (16/12/2026) |
| 6 | Décisions du 17/11 au soir : essai en maquette grise, éditions 3 puis 4, eau profonde hors du monde, rien d'affiché hors du monde ; carte 2D de la cabine (18/11) (0.29.0) | essai dépassé ; eau profonde faite, règle déplacée ; carte 2D de la cabine **encore due** ; éditions : **doute** | `zone.py:699-701` `cote_hors_monde` ; `monde/manche/carte` sans `tuiles` ; aucun usage 2D du code 255 de `carte/mer` |
| 7 | Restes avant la bascule : habillage à valider, dérivés de l'estuaire, fonds de la base, points à regarder (0.29.0) | dérivés et fonds faits ; habillage et points à regarder **attend ETDEL** | `XX5SESTU`, `XX4SEAPP` ; règle « carte jamais plus profonde que le fond » déjà au corps (§ 7.6, l. 438 et 714 ; question 34) ; recette conforme le 10/12/2026 |
| 8 | Premier essai du 17/11 : bajoyers du sas Quinette, talus du chenal (0.29.0) | **attend ETDEL** ; bajoyers : **doute** (les contacts du 16/12 couvrent les murs sans face, non vérifié pour les bajoyers) | `CHANGELOG.md` « Contacts du monde » |
| 9 | T3 à T12 détaillés ; étapes 3, 5, 6 (0.29.0) | faites, sauf les tronçons de Seine suivants (**encore dus**) | `config/zones/base_seine_aval.toml`, `XX3SAVAL.000` ; 44 rendus `carte/rendu_s57` ; maîtres `antifer`, `seine_aval` |
| 10 | Découpage de l'embouchure (0.29.0) | fait ; règles déplacées | `config/monde.toml` (l. 172-245) ; règles du 17/11 portées au § 7.5.2, règle 6, canal du Havre à Tancarville au 13 compris (la question 69, lue en entier, le garde : « le canal reste au niveau 13 ») |
| 11 | Honfleur : quai et urbanisme visible (0.29.0) | quai fait ; urbanisme **encore dû** | 15/16406/11193 dans l'index ; 16404/11195, 16404/11196, 16405/11196, 16406/11196 listées, non écrites |
| 12 | Quais de Seine (0.29.0) | S02, S06, S07, S10 à S15 faits ; S03, S05, sas de Tancarville, S18 à S20 **encore dus** ; S08 **attend ETDEL** (même sort que Radicatel et Port-Jérôme) ; profondeurs : question 71 | S06 et S07 construits (tuiles 15/16427 à 16430/11185-11186 dans `monde/manche/tuiles`) ; tuiles 16412-16413/11192-11193, 16424-16427/11186-11188 listées, non écrites |
| 13 | Chenal d'accès à l'ouest (0.29.0) | variante A faite (règle déjà au § 7.5.2) ; maître du chenal **encore dû** ; limite Sud **attend ETDEL** | `monde.toml` l. 245 ; aucun maître d'approche |
| 14 | Bassins hors de tout maître (0.29.0) | dépassée | question 65 (24/11/2026) : maître `havre_bassins`, rang 101 |
| 15 | Seine à l'est de 0°30′ E (0.29.0) | dépassée | marquée telle ; maître `seine_aval` livré |
| 16 | Douteux ou non mesuré (0.29.0) | un seul ZH : dépassé (question 58) ; mosaïque mesurée (§ 7.5, 68,5 Mo) ; le reste **doute**, gardé avec son défaut | journaux `monde_pyramide_contrat.md:111`, `monde_pyramide_cellules.md:7` ; S08 : non vérifié |
| 17 | Ligne au journal de `PROTOCOLE_RESEAU.md` (format 2) (0.29.0) | **encore due** | aucune mention du format 2 au journal des versions |
| 18 | Chaîne prouvée sur l'embouchure avant toute extension (0.29.0) | faite | recette et preuve du 10/12/2026 ; § 7.13 la porte |
| 19 | Le Havre, à trancher (0.29.0) | **attend ETDEL**, point par point | journaux `monde_le_havre_recette.md`, `monde_le_havre_production_3d.md`, `monde_le_havre_estran_olsen.md` ; `config/zones/le_havre.toml` (l. 403-406, 715, 759-761, 846, 858) ; aucune décision retrouvée. `HEIGHT` de `BCNLAT-0003` livré à 8,89 m contre 17,89 m au journal : changé sans décision retrouvée (**doute**) |
| 20 | Édition 4 du Havre (0.29.0) | édition faite (`7673266`) ; titres, estrans, bâtiments élancés **attend ETDEL** | `monde_edition_4_ecarts.md` |
| 21 | Port 2000, à trancher (0.29.0) | **attend ETDEL**, point par point | `config/zones/port_2000.toml` l. 87-93, 1193-1210, 2400-2403, 3413 ; `trafic_a_quai_2.md` |
| 22 | Relief des deux maîtres (0.29.0) | **attend ETDEL** (réservoirs et portiques) | `0b5d515` (question 73) ne touche que la hauteur `HEIGHT` des réservoirs, pas le MNT qui garde leur toit comme sol |
| 23 | Production de l'embouchure : CIM, doublons, sommet 5 (0.29.0) | doublons faits ; CIM **doute** ; sommet 5 **attend ETDEL** | `monde_muma_doublon.md`, `fusion_monde_chaine.md` l. 53 |
| 24 | Classement des bassins (0.29.0) | fait ; règle déplacée | liste du 14/11/2026 portée au § 7.5.2 ; bassins « plus tard » classés par `havre_bassins` |
| 25 | Estuaire de la Seine (0.29.0) | fait ; CurviSeine dépassé (question 55, licence) ; maître d'avant dans un chantier disparu : dépassé | validation du 25/11/2026 (gel 4) portée au § 7.5.2, « Zone fine » ; commit `1dae926` (gel 4 validé), tags `seine_estuaire-gel-1` et `-gel-2` ; Hub'Eau au registre (`hubeau_maregraphes_haropa`, `hubeau_debit_vernon`) ; `maree/fleuves.json` |
| 26 | Antifer (0.29.0) | gels, habillage, édition, remise faits ; règles du journal **encore dues** (à porter à la consigne) ; liste des tuiles (44 de 15, 10 de 13) et relecture de `XX5ANTIF` **attend ETDEL** (note de remise du 24/11/2026, aucune validation retrouvée) | tags `antifer-gel-1` à `-gel-4` ; `6741fbe`, `d9c87e5`, `e859405` ; `releve_carte.py` l. 41 et 620, `fonds.py` l. 560, `bati.py` l. 352 : absentes du document |
| 27 | Amers 3D, tâche jamais lancée (0.29.0) | dépassée | travail fait par zone : `monde_le_havre_amers_3d.md`, `banque_amers.md` ; 140 modèles dans `banque/remarquables` |
| 28 | `releve_carte` : teinte sous les étendues draguées (0.29.0) | **encore due** | aucun contrôle de ce genre dans `releve_carte.py` |
| 29 | Écarts des modèles d'ETDEL au Havre (0.29.0) | **attend ETDEL** | aucune présentation consignée |
| 30 | Fronts Perret et résidence de France rattachés au bâti (0.29.0) | faite | `monde_muma_doublon.md` ; `remarquables/perret_*.glb` |
| 31 | MuMa et ENSM (0.29.0) | faite | `f8aaa6a`, `7673266` ; `remarquables/muma_le_havre.glb`, `ensm_le_havre.glb` ; décision, validation sur planche et mécanisme `OTES` portés au § 7.8.1, étape 7 |
| 32 | Terrain d'un bâtiment, deux définitions (0.29.0) | **encore due** ; `PDM-BUISGL-10477` : **doute** | `bati.py` l. 76 contre `generer.py` l. 469 ; exclusion introuvable dans les fiches |
| 33 | Chronomètre du décor (0.29.0) | faite | `Phileas/poste/vue3d/decor_tuiles.gd` l. 228, 348-349 |
| 34 | Recette modèle sur modèle ; sol lointain au § 7.8.1 (0.29.0) | **encore due** | aucun contrôle de recouvrement de modèles dans `recette.py` ; « sol lointain » absent du document |
| 35 | Zone d'essai de Monde (0.29.0) | **doute**, gardée | `config/zones/essai.toml` ; pas de `maitres/essai` sur le disque |
| 36 | « Ailleurs » : Phileas, Pytheas, recette (0.29.0) | feu de jour et feu sans portée faits ; contacts des pontons et ducs-d'Albe faits ; vérificateur **encore dû** ; pontons et recette **doute** | `decor_balisage.gd` l. 20-23 ; `CHANGELOG.md` « Contacts du monde » (16/12/2026) ; `verifier_monde_reseau.gd` l. 131-138 |
| 37 | Demandes du 10/11 : sas Quinette éprouvé, enrochements en talus (0.29.0) | **encore due** (sas : **doute**, aucun passage complet consigné) | `plans_eau.json` PDM-PLANS-0001 à 0003 ; aucun profil en talus dans `monde_3d` |
| 38 | § 7.9.5 à récrire (0.29.0) | **encore due** | § 7.9.5 décrit encore des textures photoscannées |
| 39 | Budgets de la banque (0.29.0) | **encore due** | cases non cochées au § 7.13 ; une seule mesure, en maquette grise |
| 40 | Phileas lit le contrat du monde (0.29.0) | vue 3D faite ; cartes et cache disque **encore dus** | voir document 50 |
| 41 | Couche de séance (0.29.0) | **encore due** | aucun code |
| 42 | Renvois du code de Pytheas (0.29.0) | `construire_zone` fait ; « § 7.5 » **encore dû** (3 lignes) | `pytheas/commun/bathymetrie.py` l. 1 et 3, `pytheas/outils/zone_essai.py` l. 32 |
| 43 | Phase des feux déterministe (0.29.0) | **encore due** | aucune clé de phase dans `balisage.json` |
| 44 | Annuaire des marées (0.29.0) | **encore due** | aucun fichier |
| 45 | Pose du mobilier au plus bas (0.29.0) | **doute**, gardée | `monde_3d/decor.py` l. 15-47 : pied au sol, drapeau présent, règle du plus bas non retrouvée |
| 46 | Courant contre les losanges SHOM (0.29.0) | **encore due** | aucun code |
| 47 | Données attendues par le moteur, bord du monde (0.29.0) | faces d'ouvrages et eau profonde faites ; le reste **encore dû** ; valeur déplacée | `zone.py:692-700` ; aucune nature du fond ni masse volumique livrée |
| 48 | LOD et collisions des .glb exportés (0.29.0) | **encore due** | aucune vérification consignée |
| 49 | Zone d'essai de Pytheas retirée (0.29.0) | **doute**, gardée | `monde/essai` existe et sert au banc ; `CLAUDE.md` la décrit à côté de `manche` ; aucune décision de la garder retrouvée |
| 50 | Banque à la charte, palette, § 7.9.6 (0.29.0) | **encore due** (charte faite pour le Havre et les ponts) | questions 13 à 15 ouvertes ; `banque/portuaire` : `bollard`, `defense`, `grue_a_fleche` |
| 51 | Pont de Tancarville (0.29.0) | **encore due** | `monde_ponts_seine_pose.md` l. 8 |
| 52 | `fonds.py` sur la tranche ouverte (0.29.0) | **doute**, gardée | non reproduit (lecture seule) ; la ligne 571 a changé |
| 53 | Relecture du travail du 18/11 (0.29.0) | **encore due** | aucune trace ; le travail a depuis été reconnu conforme par la recette du 10/12/2026 |
| 54 | Prochains essais au chalutier seulement (0.29.0) | **attend ETDEL** (la séance au ferry n'est pas une décision de sa part) | prérequis faits (`manche_chalutier_maquette.toml`, `modele_tiers.gd` l. 76-77) ; la séance du 14/12/2026 s'est jouée au Ferry 215 m |
| 55 | Bassins du Havre « plus tard » : `[[plans_eau]]` (0.29.0) | faite | maître `havre_bassins` (tag `havre_bassins-gel-1`) ; `havre_bassins.toml` l. 1156-1200 ; `plans_eau.json` HBF-PLANS-0001 à 0003. La porte `way/911351314` : non vérifiée |
| 56 | Critères de sortie de la 0.29.0 | concordance faite ; U5/U4 dans OpenCPN, navire via NMEA, tenue du plein **attend ETDEL** ; fluidité et budgets **encore dus** | `recette.py` l. 56 (`TOL` 0,05) ; `monde_passe_editions.md` l. 86 « à relire » après le 10/12 |
| 57 | Acheminement du monde (0.30.0) | **encore due** | `reseau/paquet_zone.gd:16` cache disque |
| 58 | Rien ne s'étend avant la preuve (0.32.0) | dépassée | chaîne prouvée ; la règle vit au § 7.13 |
| 59 | Zones fines suivantes ; base de toute la Manche (0.32.0) | en cours | 33 cellules `XX3…` ; suivi `.claude/taches/monde_manche_tuiles.md` |
| 60 | Balisage flottant de la base (0.32.0) | fait ; règle déplacée | § 7.5.2 (daté du 27/11/2026) ; `bad3805`, `4241d18`, `bc1ede8` ; détails de la demande du 25/11/2026 portés au même paragraphe |
| 61 | Tuile de base sans gel (0.32.0) | fait | règle, zones fines gel par gel et commande `base_tuile` au § 7.10.5 ; `outils/monde_recette/octets.py`, `outils/monde_socle/base_tuile.py` |
| 62 | Vue de loin (0.32.0) | faite | § 7.5.3, § 7.5.4 ; `poste/vue3d/courbure.gdshaderinc` ; tuiles 9 à 15 |
| 63 | Grille radar 2,5D (0.32.0) | **encore due** | aucune tuile n'en porte |
| 64 | Bollards publiés (0.35.0) | **encore due** | aucun fichier |
| 65 | ECDIS réel, S-58 (0.45.0+) | **encore due** puis **attend ETDEL** (essai sur l'ECDIS cible) | — |
| 66 | Mise à jour de séance pour OpenCPN (0.45.0+) | **encore due** | dépend de la couche de séance |

## (b) Règles déplacées au corps

| Document | Règle (source) | Nouvelle place |
|---|---|---|
| 10 | Le fournisseur ne garde ni prédiction harmonique datée, ni atlas, ni interpolation entre ports | § 5.8, « Marée », après « Aucune date » |
| 20 | Deux émetteurs-récepteurs X et S, un écran radar par cabine, interswitch, TUNE et AFC/MAN (ETDEL, 14/11/2026) | § 6.3, « Calcul des échos », après « Antenne et émetteur » |
| 20 | Échos du relief par « horizon courant », à la place du lancer de rayons (`bridge_command.md`, a) | § 6.3, « Monde vu par le radar » : remplace « par lancer de rayons », que le code n'emploie plus (`echos.py`) |
| 20 | Version minimum de Phileas Radar, ni faux magnétron ni afficheur externe (ETDEL, 14/11/2026) | § 6.3, « Client radar », nouvelle puce |
| 20 | Cap et vitesse de l'écran radar (ETDEL, 15/11/2026) | § 6.3, « Client radar », nouvelle puce |
| 30 | Découpage d'une zone fine : bassin traversé entier au 15, anneau au plus juste, tuile de 11 comblée, Honfleur au 15, sas de Tancarville au 15, traversées admises (ETDEL, 17/11/2026) | § 7.5.2, « Règles d'une zone fine », règle 6 ; « canal du Havre à Tancarville au 13 » non reportée (remplacée par la question 69) |
| 30 | Bassins du Havre déjà décor, jamais navigables ; formes de radoub fermées (ETDEL, 14/11/2026) | § 7.5.2, « Ce qu'on modèle dans un port » |
| 30 | Balisage flottant de la base : « au moins les balisages flottants », chenaux en mer, ports un par un (ETDEL, 25/11/2026) | § 7.5.2, « Balisage flottant de la base » (le paragraphe est daté du 27/11/2026 : les deux dates sont gardées) |
| 30 | Rien d'affiché hors du monde sur la carte ; valeur de l'eau profonde (décisions du 17/11/2026) | § 7.12.5, « Bord du monde » |
| 50 | Feux du balisage éteints le jour, `exhibition` 1 et 2 allumés jour et nuit, seuil commun | § 11.2, « Balisage et feux » |
| 50 | Orientation de chaque écran au configurateur, automatique sur téléphone et tablette (ETDEL, 11/11/2026) | § 11.11, « Android » |
| 30 | MuMa et ENSM amers au même titre que la catène de containers ou les immeubles Perret (ETDEL, 17/11/2026), validés sur planche dans la nuit du 17 au 18/11/2026, ancien MuMa ôté par `OTES` (`charte.otes`) | § 7.8.1, étape 7, après les compléments de `[[terre.ajouts]]` |
| 30 | Zones fines validées par ETDEL gel par gel, à côté de la tuile de base validée sans gel ; commande `base_tuile 9/x/y` (ETDEL, 25/11/2026) | § 7.10.5, premier paragraphe |
| 30 | Estuaire validé par ETDEL le 25/11/2026 dans son état du gel 4 | § 7.5.2, « Zone fine » |
| 50 | Écarts Nord grille–Nord vrai chiffrés (0,2° Cherbourg, 1,1° Le Havre, 2,0° Douvres, 2,8° Dunkerque) et palier de 0,05° (`socle/geo.gd` l. 81-83, recalculés) | § 10.2, « Carte » ; le renvoi du § 11.3 pointe sur lui |

Décisions laissées dans leur entrée parce que celle-ci reste due : remarque du 16/11/2026 sur le trafic, sillage jugé insuffisant et roulis du trafic (12/11/2026), défenses de quai (17/11/2026), grille radar de niveau 9 (24/11/2026), carte 2D de la cabine (18/11/2026), TTM vers OpenCPN. MuMa et ENSM « amers au même titre que les immeubles Perret » (ETDEL, 17/11/2026) : écrit dans `config/zones/le_havre.toml` (l. 1383) et `port_2000.toml`, porté au § 7.8.1, étape 7 (voir (b)). Décisions propres à un maître (ordres du 13/11 sur l'appontement OSM et les portiques, sommet 5 du 14/11, réservoirs du 27/11) : écrites dans les fiches `config/zones/*.toml` et aux questions ouvertes, non déplacées. Chalutiers calés sur leur modèle (18/11/2026) : écrit dans chaque fiche de navire.

## (c) Doutes

1. **Jalon 0.29.0 clos ou non** : voir en tête.
2. **Variation magnétique nulle sur le monde livré** : levé le 17/12/2026 (chantier `variation_wmm`, commit `8a607c2`) : sur `manche`, le compas prend la variation du WMM2025 à la position du navire et à la date de l'exercice (+1,43° E au Havre, +1,73° E à Douvres) ; les sessions `manche` d'avant se rejouent avec elle (question 67 du document 20).
3. **Carte de situation et carte S-57 de l'instructeur** : lisent-elles le contrat du monde ou encore le paquet de zone ? Le chemin de `monde/manche/carte` jusqu'aux postes n'a pas été suivi.
4. **Zone d'essai** : l'« À faire » la retire une fois Le Havre validé (§ 7.16), mais `CLAUDE.md` la décrit à côté de `manche` sans réserve et le banc s'en sert. Gardée telle quelle.
5. **Entrées gardées faute de preuve** : déroulé du § 10.2 (serveur sans monde, rôle sans relance), bornes au changement de modèle, doublons d'appareils et répartition par PC, dézoom de plusieurs vues, adresse mémorisée partout, infobulle du navire figé, éclairage des ponts du trafic, lissage GPS de l'ECDIS, navire propre qui disparaît, lecture canonique du message `radar`, double précision de l'ECDIS, superposition radar/carte, lois de la chaîne de réception, tuiles autour de plusieurs caméras, `PDM-BUISGL-10477`, `HEIGHT` des balises du Havre changé sans décision retrouvée, pontons au niveau de l'eau, mobilier au plus bas, `fonds.py`, zone d'essai de Monde, sas Quinette éprouvé, bajoyers du sas après les contacts du 16/12, éditions 3 et 4 des cellules, S08, rive de la CIM, tolérance de recette à une limite, porte `way/911351314`.
6. **Gardées faute de savoir ce qu'elles visent** : « décor et paysage de la zone d'essai » (document 50, feux) ; « prochains essais au chalutier seulement » passe en question à ETDEL.
7. **Notes des sessions voisines** lues (remise d'Antifer, essais du 14/12 : contacts, instructeur, secteur de la vue) : la remise d'Antifer ajoute la liste de ses tuiles et `XX5ANTIF` à relire ; rien n'y tranche les bajoyers du sas Quinette.
8. **Lecture des documents** : 00, 40 et 90 lus en entier ; 10 et 20 lus en entier sur les paragraphes touchés (§ 5.8 à 5.12, § 6.1 à 6.10) et par recherche ailleurs ; 30 et 50 vérifiés par recherche ciblée et par quatre relevés de preuves en lecture seule, contrôlés par sondage (WMM, TTM, alarmes de l'ECDIS, cache disque, « Vérité du serveur »).

### Passages du corps devenus périmés, non touchés (hors mandat)
- Document 10 : l. 11 (« § 5.2 ; À faire 0.28.0 »), l. 280 (« niveaux : À faire 0.28.0 »), l. 293 (« Marée (À faire 0.28.0) ») renvoient à des entrées faites ; l. 321 annonce « sassement automatique et cycle VHF, dans À faire » : ils n'y ont jamais été.
- Document 20 : l. 66 annonce la route en haut, non codée ; l. 81 et 85 (« À faire 0.31.0 ») et l. 174 (« À faire 0.38.0 ») renvoient à des entrées faites.
- Document 30 : § 7.16 (l. 858 et 861) et question 55 (« pas de `[[plans_eau]]` » pour le grand canal) ; § 7.9.5 (déjà en « À faire »).
- Document 50 : l. 189 cite `instructeur/carte_marine/`, disparu (le code est dans `socle/carte_s57/`).
- Document 90 : § 15, « État ».
- Hors des documents : `Pytheas/README.en.md` l. 241 et 471 (`zone.toml`, `paquet/`) ; `Phileas/socle/ciel.gd` l. 21 (lune « à reprendre côté serveur », faite).

## Références

### Documents utilisés
- `CLAUDE.md` ; `docs/00_cadre.md`, `10_physique.md`, `20_instruments.md`, `30_monde.md`, `40_navires.md`, `50_postes.md`, `90_organisation.md` (état de `main` au 16/12/2026, commit `041fe69`).
- `Pytheas/CHANGELOG.md`, sections « En cours » et 0.29.0 ; `git log`, `git tag`.
- `.claude/taches/journal/` : notamment `monde_base_baie_de_seine.md`, `monde_base_cellule.md`, `monde_le_havre_recette.md`, `monde_le_havre_production_3d.md`, `monde_le_havre_estran_olsen.md`, `monde_edition_4_ecarts.md`, `trafic_a_quai_2.md`, `monde_antifer_remise.md`, `monde_antifer_fonds_outil.md`, `monde_muma_doublon.md`, `monde_ponts_seine_pose.md`, `monde_chenal_ouest.md`, `monde_passe_editions.md`, `fusion_monde_chaine.md`, `defauts_ecdis_manche.md`, `essai_exe_manche.md`, `defenses_quais_etude.md`, `radar_pas_grille_etude.md`.
- `.claude/taches/monde_manche_tuiles.md` ; `Pytheas/monde_production/config/monde.toml` et `config/zones/*.toml`.
- Code : `Pytheas/pytheas/commun/` (`geo.py`, `maree.py`, `zone.py`, `bathymetrie.py`, `protocole.py`, `PROTOCOLE_RESEAU.md`), `pytheas/serveur/` (`integrateur.py`, `salle.py`, `monde.py`, `capteurs/`, `physique/contact.py`), `pytheas/outils/opencpn.py`, `Phileas/poste/` (`radar/`, `ecdis/`, `vue3d/`), `Phileas/reseau/paquet_zone.gd`, `Phileas/instructeur/`.
- Monde livré : `Pytheas/monde/manche` (`monde.json`, `tuiles/index.json`, `balisage.json`, `ecdis/ENC_ROOT`, `carte/`).

### Documents utiles
- `docs/90_organisation.md` § 14.2 (« Au plus juste ») et § 15 (feuille de route).
- `docs/30_monde.md` § 7.13 (critères de passage des phases du monde).
