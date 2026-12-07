<!-- ETDEL © 2026 — compte rendu de la tâche pytheas_monde_pyramide -->
# Le serveur charge le monde `manche` en pyramide de tuiles (tâche 10 du contrat, 17/11/2026)
Chantier `chantiers\pyramide` (branche `chantier/pyramide`, 7153fc0), aucun commit. Rien écrit sous `chantiers\3D\build\monde`, `Pytheas\` ni `_SIMU_ESSAI` (dates des `carte\` de `le_havre` et `port_2000` inchangées ; `build\monde` sans `carte\`).

## Fonctions changées
- `bibliotheque.py` 670-686, `lire_json_monde` : paramètre `formats=(FORMAT_MONDE,)` ; même refus, même message au format 1.
- `zone.py` 66 import de `BathymetrieNiveaux` ; 38-40 en-tête du module.
- `zone.py` 288-294, `Zone.dans_emprise` : `present` si les fonds sont une `BathymetrieNiveaux`, sinon le rectangle d'avant.
- `zone.py` 667-687, `_bathymetrie_monde` : la boucle du pas du message sortie en `_pas_message` (690-695), même calcul.
- `zone.py` 698-711, `_bathymetrie_pyramide` (nouvelle) : `depuis_tuiles(dossier/tuiles)`, `cote_terre = zh − pm95`, pas du message depuis 5 m, cote hors du monde.
- `zone.py` 713-, `_charger_monde` : l'index est lu d'abord (formats 1 et 2) et aiguille : format 2 → chemins `tuiles/<z>/<x>/<y>/<fichier>`, fonds des tuiles, fichiers employés = `obstacles.json` + `altitude.json/.bin` de l'index ; format 1 → code d'avant (`bathy/`), mêmes chemins, même ordre des employés, donc même empreinte.
- Nouveau : `pytheas/banc_essais/scenarios/manche_eflexer_maquette.toml` (copie de `le_havre_eflexer_maquette.toml`, `zone = "manche"`, positions et cap inchangés). Essais : `tests\noyau\test_monde_pyramide.py` (hors git).

## Choix
- Hors du monde : `cote_hors_monde` = cote la plus profonde du niveau 9 (la mosaïque la plus grossière), prise au chargement, `# ESTIME` avec sa méthode : **41,37 m au ZH** sur le monde d'aujourd'hui. Jamais « à terre ».
- Clé absente de l'index : message propre (« clé « tuiles » absente ») plutôt qu'une erreur de `lire_json_monde` à double lecture.
- `altitude.*` restent aussi en fichiers secondaires (demandables) puisque l'index les liste ; Phileas ne les demande pas.
- Nom de zone = nom du dossier, comme avant (`monde.json` de `le_havre` porte `zone = "LHV"` : le prendre aurait changé le format 1).

## Contrôles (sortie réelle)
- Essais existants (`Pytheas\tests` entier `-m "not lent"` + `tests\noyau` du chantier, greffon `zones_principales`) : avant `2459 passed, 1 skipped, 166 deselected, 4 xfailed` ; après `2462 passed, 5 skipped, 166 deselected, 4 xfailed` (les 7 nouveaux : 3 passés, 4 sautés sans le greffon du monde).
- Nouveaux essais avec le greffon `monde_manche` : `7 passed in 10.18s` (index format 2, monde synthétique, fonds, hors du monde, quais, format 1).
- `controle_manche.py` (scratchpad, `controle_manche.log`) : chargé en 4,3 s, niveaux [15, 13, 11, 9], pas 5 m.
  - le_havre, 10 000 points dans le contour à plus de 10 m du bord : 5 471 égaux au bit, écart max 1,08e-12 m ; « à terre » 0 différent (868 à terre) ; 10 000 présents. port_2000 : 5 483 au bit, 1,73e-12 m ; 0 différent (2 648) ; 10 000 présents.
  - faces de quai : 32 = 6 (le_havre) + 26 (port_2000), égales à 1 mm ; `contact.obstacles_zone` hors bouées : 249 = union, égaux (extrémités, normale, profondeur).
  - point (400 000, 700 000) : `present` faux, `dans_emprise` faux, pas à terre, cote et hauteur d'eau 41,367 m.
- Serveur sans écran, 10 s, `--sans-journaux --sans-nmea`, ports éphémères, code 0 : `manche` (500 pas, calcul moyen 942 µs, max 1 494 µs) et `le_havre` au format 1 (892 µs, max 1 415 µs). Navire au point du scénario (n 471 802,58, e 602 157,03) : `manche` et `le_havre` donnent la même cote 15,100 m au ZH, hauteur d'eau 19,890 m (marée 4,79), à flot, pas à terre, dans le monde.
- Banc : `--navire kvlcc2 --essais petits_fonds` (E5-4 charge la zone `essai`, `zone.toml`), code 0 : 4 essais, 33 mesures, 16 conformes, 0 écart consigné, 0 non conforme, 17 relevés, 5 min 30 s.

## Constaté sans le régler
- **Message « zone »** : grille 42 × 42 au pas de 2 560 m sur la boîte du monde ; 1 238 cotes sur 1 764 sont hors du monde et montrent 41,4 m comme une sonde (la plus profonde dans le monde : 36,6 m). La carte (`carte_tuiles`, `cotes_carte`) fera de même ; `carte_tuiles` écarte aussi le bâti et les ouvrages dont le centre est hors d'une grille (`dans_emprise`).
- **Cellules** : `build\monde\ecdis\ENC_ROOT` porte aujourd'hui XX4LHAPP, XX4P2APP, XX5LEHAV, XX5P2000 et un `CATALOG.031` (ignoré : `chercher_cellules` ne prend que les `.000`). `rendre_monde` en fait quatre rendus ; `_decor_monde` prend les deux XX5 (même échelle, deux maîtres) ; `_quais_monde` : LNAM distincts entre maîtres (FIDN par rang), aucun quai perdu, mêmes faces qu'au format 1.
- `rendre_monde` écrit `carte\rendu_s57\` et `carte\cles_rendu_s57.json` dans le dossier du monde : normal dans `monde\manche\`, à garder en tête si l'on charge un jour un monde en lecture seule.

## Lancer le serveur sur `manche` depuis le chantier
- Après la bascule : dossier `Pytheas\monde\manche\` (= `build\monde` copié), puis depuis le chantier :
  `..\..\Pytheas\.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml --duree 10`. Le chantier n'a pas de `monde\` : `chemins.RACINE_ZONES` doit y mener.
- Aujourd'hui, sans rien copier : `PYTHONPATH=<scratchpad>\monde_pyramide`, depuis le chantier, `python -m lancer_manche --scenario … --duree 10 --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea` ; le greffon `monde_manche.py` fait trouver `manche` dans `build\monde`, nomme la zone « manche » et écrit les rendus S-57 dans un dossier temporaire.

## À la fusion
- Recopier `tests\noyau\test_monde_pyramide.py` (et `test_bathymetrie_niveaux.py`) dans `Pytheas\tests\noyau\` ; ses essais du monde réel se sautent sans `monde\manche` (ou sans greffon) : y pointer `MANCHE` vers `Pytheas\monde\manche` à la bascule.
- `docs/30_monde.md` § 7.16 et § 7.12.5 : valeur de l'eau profonde (41,37 m, méthode ESTIME) à confirmer par ETDEL ; alerte au poste instructeur (non faite).
- `bibliotheque.py` touché seulement vers 670-686 : pas de conflit attendu avec `chantier/instructeur` (244, 1720).

## Douteux ou non vérifié
- Le monde change pendant l'essai (Monde le réécrit) : un premier passage a trouvé l'index listant des `terrain.glb` pas encore écrits (« illisible : la zone est à relivrer ») ; repassé sur un index cohérent (162 tuiles, 67 placements, aucun fichier manquant).
- `manche` n'est pas encore `monde\manche` ; `salle`, les postes et Phileas non éprouvés avec un client (aucune cabine connectée). Coût de `present` (point par point) au placement non mesuré.
- Écart au bit entre niveaux et `BathymetrieGrille` entre nœuds (≤ 2e-12 m) : connu, tolérance 1e-11 m.

## Références
### Documents utilisés
- `CLAUDE.md` ; `.claude/taches/pytheas_monde_pyramide.md` ; journaux `monde_pyramide_contrat.md` (points 3 à 6), `pytheas_fonds_pyramide.md`.
- `docs/30_monde.md` § 7.5, 7.12.1, 7.12.5, 7.16 ; `docs/00_cadre.md` § 4.5-4.8 (survolés).
- Pytheas (chantier 7153fc0) : `zone.py`, `bibliotheque.py`, `bathymetrie.py`, `rendu_s57.py`, `lecteur_s57.py`, `contact.py`, `exercice.py`, `serveur/__main__.py` ; `Pytheas\monde\{le_havre,port_2000}` (lecture) ; `chantiers\3D\build\monde` (lecture).
### Documents utiles
- `docs/50_postes.md` § 11.8 (bord du monde, alerte) ; OHI S-57 éd. 3.1 partie 3 § 2.1 (LNAM).
