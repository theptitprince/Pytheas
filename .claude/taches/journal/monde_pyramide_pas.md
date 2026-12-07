<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_pas (agent monde_3d) -->
# Pyramide de tuiles, étape 1 : pas par niveau sur l'embouchure de la Seine (17/11/2026)

Étude en lecture seule : rien d'écrit dans un dépôt, aucun téléchargement ni commit. Scripts et sorties dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\pyramide_pas\` : `osm.py`, `tuiles.py`, `detail.py`, `poids.py`, `chenal.py`, `murs.py` (JSON et journaux à côté). Ils se lancent avec `Monde\.venv\Scripts\python.exe -I <script> <dossier>`, module géo de `chantiers\geo_monde` et fiche de l'estuaire lue par `git show chantier/seine:…` (49aa222). Le maître de l'estuaire n'a pas été ouvert.

## 1. Tuiles de l'embouchure
- **Formule (§ 7.5.1) juste** : avec (49,485° N ; 0,076° E), on obtient `12/2048/1398`. La tuile `12/2049/1398` va de 0,0879 à 0,1758° E et de 49,4396 à 49,4967° N. Le méridien de 0,0879° E coupe le maître `le_havre` : 823 ha sont dans 2048, 351 ha dans 2049 et 66 ha dans la rangée 1397. La phrase « Le Havre : `12/2049/1398` » vaut donc pour la ville et Port 2000, pas pour l'avant-port (à corriger dans la consigne).
- **Enveloppes.** (a) Contours des fiches : `le_havre` 1 240 ha, `port_2000` 2 588 ha. (b) `seine_estuaire` : 2 137 ha. (c) Approchée : axe OSM « La Seine » depuis Honfleur, de 5 à 33 km (fin A, Port-Jérôme compris), largeur du journal `monde_seine` § 1 + 250 m par rive, soit 2 922 ha ; 4 220 ha jusqu'à 48,9 km (fin B, décidée). Pour Honfleur : plans d'eau OSM (avant-port, bassin de retenue, Vieux Bassin, sas) + 150 m, soit 149 ha.
- **Niveaux, variante retenue A** : ports et Honfleur au 15, estuaire et Seine au 13, anneau de 13 autour du 15, anneau de 11 autour du 13.

| Niveau | Tuiles | Lignes `y: x` |
| --- | --- | --- |
| 15 | 84 (Le Havre 31, Port 2000 54, 5 en commun ; Honfleur 4) | y11184: 16388-16393 · y11185: 16388-16395 · y11186: 16388-16399 · y11187: 16388-16400 · y11188 à y11191: 16392-16400 · y11193: 16404-16405 · y11194: 16404-16407 · y11195: 16405-16407 |
| 13 | 36 (8 sous du 15, 28 visibles) | y2795: 4096-4098 · y2796: 4096-4100, 4106-4108 · y2797: 4096-4100, 4102-4106, 4108-4109 · y2798: 4097-4104, 4108-4110 · y2799: 4101-4102 |
| 11 | 11 | y698: 1023-1027 · y699: 1023-1027 · y700: 1025 |
| 9 | 3 porteuses | 256/174 (ports), 255/174 (à l'ouest de 0°), 256/175 (au sud de 49,382° N) |

  Surfaces vues (la plus fine présente l'emporte) : 15 sur 53,1 km², 13 sur 311 km², 11 sur 1 415 km². Estuaire au 15 : 125 tuiles de 15, 37 de 13, 79,1 km² au 15. Fin B (Brotonne) : 43 tuiles de 13, 13 de 11, une 4ᵉ tuile de 9 (257/174). L'anneau de 11 déborde donc sur 3 tuiles de 9 (4 avec B), et la fenêtre de la base s'arrête à 0°30' E.
- **Règle 2** : tenue. Sur un échantillon au pas de 100 m, deux points voisins sont au plus à 2 niveaux z d'écart, soit un seul niveau de détail.
- **Règle 1, bord de la zone (anneau 13)** :
  - il coupe le canal du Havre à Tancarville trois fois : 610 786/472 957 (47 m), 612 397/472 986 (261 m), 628 453/470 960 (98 m) ;
  - il coupe la Seine à sa fin amont, vers 642 500/467 340 (575 m) : un tronçon de fleuve finit forcément sur son chenal dragué ;
  - il coupe 4 petits plans d'eau OSM de 0,0 à 0,4 ha ;
  - aucune digue OSM ni aucun dragage d'un maître ;
  - **à l'ouest, non vérifiable** : le fond dragué `LHV-DRGARE-0001` touche le contour du maître à x = 600 000, et aucun maître ne dit où il finit (la base ignore les dragages). Le bord du 13, à x = 596 516, le coupe peut-être.
- **Règle 1, bord intérieur 15/13** :
  - il traverse des bassins hors des contours : Henry Deschênes (1 006 m), Darse de l'Océan (941 m), Vétillart (429 m), bassin fluvial (331 m), Vauban (220 m), Paul Vatine (119 m), du Commerce (98 m), de la Barre (50 m), du Roy (14 m). Ce sont tous des bassins de décor ou laissés « plus tard » ;
  - avec l'estuaire au 13, il longe la digue basse du Nord (OSM, en 608 976/466 567).
- **Côtés réels en Lambert Manche** (min–max sur les tuiles de l'embouchure ; « nord − sud » = côté nord moins côté sud ; flèche = flèche du côté sud) :

| Niveau | Sud | Nord | Ouest = Est | Nord − Sud | Flèche du parallèle | Rotation des méridiens | Angle aux coins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | 795,9–797,2 m | 795,7–797,0 | 793,6–794,8 | −0,15 m | 0,015 m | −1,05 à −1,21° | 90° ± 0,004° |
| 13 | 3 183–3 191 | 3 181–3 189 | 3 173–3 181 | −2,0 | 0,23 | −1,02 à −1,49° | ± 0,017° |
| 11 | 12 732–12 792 | 12 702–12 762 | 12 682–12 741 | −30 | 3,7 | −0,88 à −1,42° | ± 0,067° |
| 9 | 51 048–51 527 | 50 575–51 050 | 50 667–51 140 | −475 | 60 | −0,48 à −1,02° | ± 0,27° |

  Une tuile de 15 est donc un rectangle tourné de la convergence (environ 1,1°, côté ouest penché vers l'ouest en montant), à 15 mm près ; à 15 m de décalage au coin nord-ouest.

## 2. Pas par niveau
- **Existant**, mesuré dans `Pytheas\monde\` : 58 tuiles de 1 km (Le Havre 10, Port 2000 48 ; les tuiles de mer ne sont pas écrites).
  - Grilles d'altitude : 40 000 mailles, 160 000 octets par tuile, 9,3 Mo en tout.
  - Fonds : 2,88 + 7,84 = 10,7 Mo, soit 20 Mo de grilles pour 67 km² de rectangles.
  - Terrain : 14,9 Mo ; 30 octets par triangle ; une fois simplifié, 9 % (Port 2000) à 19 % (Le Havre) des triangles de la grille de 5 m (médianes), 28 % au plus.
- **« Tuile / 256 »** : 199 / 49,7 / 12,42 / 3,105 / 1,55 m. Avec 65 536 mailles et 256 Kio par tuile, l'embouchure pèse 35,1 Mo de grilles.
- **Sources.** Maîtres à 5 m. Base : MNT à 25 m (RGE ALTI ramené), fonds du MNT de façade à 0,001°, environ 72 × 111 m.
  - Le 15 à 3,1 m et le 16 à 1,55 m ne gagnent aucune information : sous l'eau, le fond vient des isobathes de la carte posées tous les 5 m ; à terre, du MNT maître à 5 m.
  - Ils font même perdre. Rééchantillonnée au pas de 3,1 m, la grille déplace le mur du moteur (`murs.py`) : de l'eau devient terre sur 2,2 ha à Le Havre et 5,3 ha à Port 2000, dont 0,12 et 1,12 ha par 5 m de fond ou plus. Avancée p99 : 4 à 8 m, 18 m au plus. Le contrôle « bathymétrie égale au MNT maître » (§ 7.8.1, étape 5) ne tient plus.
- **LiDAR HD à 1 m** : il ne sert qu'à terre, donc au décor. Le terrain sous les ouvrages et le bâti est à part, et le SHOM prime sous l'eau. Coût d'un MNT maître à 1 m : 18 M de mailles (72 Mo) au Havre, 49 M (196 Mo) à Port 2000. À 2,5 m : 11,5 et 31 Mo. Le temps de `fonds` à ce pas n'a pas été mesuré. Je ne le propose pas aujourd'hui.

**Tableau des pas à confirmer** (grille en Lambert, point 4 ; poids par `poids.py`, en float32, sur l'emprise Lambert de chaque tuile) :

| Niveau | Pas proposé | Mailles par tuile | Kio par tuile | Tuiles (A) | Mo | Motif |
| --- | --- | --- | --- | --- | --- | --- |
| 9 | 200 m | 66 564–69 168 | 270 | 3 | 0,8 | « /256 » ; source de 25 à 100 m |
| 11 | 50 m | 67 340–68 644 | 268 | 11 | 3,0 | « /256 » ; base à 25 m |
| 13 | 10 m | 105 300–107 256 | 419 | 36 | 15,3 | chenal : voir 3 ; 10 = 2 × 5, ce qui emboîte 5, 10, 50 et 200 |
| 15 | 5 m | 26 406–26 896 | 105 | 84 | 8,9 | pas de la source = MNT maître sans rééchantillonnage (mur, contrôle d'égalité) |
| 16 | aucune grille | — | — | 0 | — | rien de plus fin que 5 m ; 2,5 m le jour d'un MNT LiDAR |

- Embouchure : 28,0 Mo de grilles, contre 35,1 Mo à « 256 » et 20 Mo aujourd'hui pour les deux ports seuls.
- Terrain par tuile (`# ESTIME`, en reprenant la simplification mesurée) : 0,14 à 0,30 Mo au 15, 0,6 à 1,2 Mo au 13. Non mesuré à ces pas.

## 3. Chenal dragué au niveau 13 (`chenal.py`, `murs.py`)
Méthode : grille rééchantillonnée, lue par `BathymetrieGrille` de Pytheas `main` (`bathymetrie.py:122-146`, pied des ouvrages, `cote_terre` = ZH − PM95 comme à `zone.py:683`), comparée au MNT maître à 5 m, point par point au mètre.

Six coupes en travers (centre ; cap de l'axe) : LH1 (600 250/472 290 ; 105,8°), LH2 (601 000/472 100 ; 105,8°), LH3 passe des musoirs (603 500/471 349 ; 117,5°), P1 (603 970/469 832 ; 130,6°), P2 (604 483/469 388 ; 130,6°), P3 darse devant le quai du Havre (606 500/468 720 ; 100,9°).

Écarts à 12,42 m, méthode « eau + dragage » (moyenne de l'eau seule, fonds dragués posés à leur cote) ; entre parenthèses, la moyenne simple :
- **Plat** (de combien il devient moins profond, au plus) : LH1 0,23 m (0,44) ; LH2 0,04 ; LH3 0,05 ; P1 0,23 ; P3 0,00 (0,53) ; P2 1,26, au bord d'une étroite bande de terre de 28 m.
- **Largeur du plat** : 406 → 410, 406 → 417, 226 → 237, 313 → 315, 303 → 295, 356 → 355 m.
- **Talus** : de −1,37 à +1,75 m (LH1, P1, P2) ; ±0,34 m (LH2).
- **Point à mi-tirant d'eau**, celui de l'effet de berge (marée au ZH ; E-Flexer 3,2 m, Marco Polo 7,25 m, KVLCC2 10,4 m) : déplacé de 5 m au plus.
- **Plat perdu** (plus de 0,10 m moins profond) : `LHV-DRGARE-0001` 0,88 ha sur 230,6 (1,62 ha en moyenne simple) ; `PDM-DRGARE-0001` 2,51 ha sur 209,1 (6,05 ha en moyenne simple). Au pas de 10 m : 0,56 et 1,87 ha ; à 6,21 m : 0,28 et 0,55 ha.
- **Au pied des ouvrages** :
  - en moyenne simple à 12,42 m, devant le quai du Havre (P3), le fond remonte jusqu'à 16 m sur une maille : un navire à quai serait figé (échouage) ;
  - en « eau seule », P3 est juste, mais sur les deux maîtres les murs avancent dans l'eau : p99 8 m, 10 à 12 m au plus. De l'eau devient terre sur 5,4 ha à Le Havre et 8,6 ha à Port 2000, dont 0,3 ha par plus de 5 m de fond.

Ce que cela change pour la physique (document 10, § 5.8 à 5.10) :
- **Hauteur sous quille et petits fonds** (cinq points de carène) : l'erreur est celle du plat, nulle sur un dragage posé à sa cote, 0,2 m dans la maille du bord.
- **Effet de berge** : 5 m de décalage pour une distance de 100 m donnent 5 % sur η, ce qui reste sous l'écart du modèle de Norrbin (×1,7 sur la force, ×0,46 sur le moment).
- **Pied des ouvrages et faces de quai** : ils exigent un mur à sa place. `contact.py:323` et `:413` prennent `zone.bathymetrie.pas` : il faudra le pas local.
- **Conclusion** : **12 m (ou 10) suffisent pour un chenal dragué en pleine eau**, à deux conditions.
  - Les fonds dragués sont posés à plat à leur cote dans la grille grossière, jamais moyennés.
  - Aucune maille de 13 au pied d'un ouvrage d'accostage : là, la grille du maître à 5 m, sans rééchantillonnage.
  - Dans l'estuaire au 13, les digues submersibles prennent un mur à ±1 maille. Ce n'est pas un ouvrage de contact.

## 4. Maillage d'une tuile
- **A. Grille Lambert alignée, découpée au contour de la tuile** (recommandée).
  - Un réseau global de mailles pour chaque niveau, origine sur un multiple du pas, et des pas emboîtés : 5, 10, 50, 200.
  - La tuile possède les mailles dont le centre tombe dans son contour. Le contour se calcule une seule fois, méridiens et parallèles densifiés : les deux voisines ont exactement les mêmes sommets, donc aucun jour au même niveau.
  - Au 15 en zone de maître, c'est le MNT maître tel quel, aux mêmes octets. Le mur reste où le maître l'a mis, et le contrôle d'égalité tient.
  - Moteur : une mosaïque par niveau sur l'emprise Lambert de ses tuiles (24 Mo au 15 sur l'embouchure), valeur absente ailleurs ; on prend le niveau le plus fin dont les quatre nœuds bilinéaires sont présents. C'est le `BathymetrieGrille` d'aujourd'hui, une fois par niveau ; aucune projection par point.
  - Godot : le repère local reste en axes Lambert. L'origine est le coin sud-ouest (projeté) de la tuile, écrit au millimètre dans l'index par Monde, pour que Godot ne projette rien et que la relance donne les mêmes octets. Le coin nord-ouest est à x ≈ −15 m au 15.
  - Ouvrages, bâti collé (tuile de son centre), mobilier, placements : la découpe par `box` devient une découpe par le contour (`generer.morceaux`). `rotation_deg` est inchangée (cap − convergence).
  - Limites : le terrain est coupé en biais au bord, et le maillage se recoud au contour (jupes, ou bord fin calé sur le grossier entre niveaux, non mesuré) ; une petite marche du fond entre niveaux, au bord en pleine eau.
- **B. Grille dans le repère de la tuile** (méridiens et parallèles, 256 ou 257 nœuds).
  - Avantages : nœuds partagés, et emboîtés entre niveaux (1 nœud sur 4 du 15 sur le 13) ; recoudre se fait sans calcul.
  - Mais tout se rééchantillonne, au 15 compris : le mur avance (point 2, de 4 à 18 m) et l'égalité au maître est perdue.
  - Le moteur doit passer de Lambert au géographique puis au Mercator à chaque point.
  - Les mailles ne sont pas carrées, et elles sont tournées de 1,1° dans le plan de calcul.
- **Recommandation : A**, avec le terrain 3D du 13 et du 11 rééchantillonné en Lambert.

## 5. Ce qui change, fichier par fichier
Inventaire (lecture ; quelques lignes recontrôlées : `generer.py:102`, `:516`, `:1283` ; `donnees_moteur.py:259` ; `zone.py:703-708` ; `decor_tuiles.gd:150-165` ; `contact.py:323`, `:413`).
- **Monde (`chantiers\3D`)** : `config/region_manche.toml:23-26` (`[tuiles] pas_m = 1000`, niveaux grossiers à 2, 4 et 8 km). `generer.py` : `COTE` 102 ; `morceaux` 516-534 ; `decouper` 537-542 (`rmtree`, une seule zone) ; MNT découpé par indices 543, 592-595 ; bâti 563-569, 608-611 ; mobilier 605-606 ; tuiles de mer 613-614 ; `altitude.json` 615-624 ; sol 618 ; index 627-636, 1315-1324 ; `zone.json` 646 ; `controler` 689-702 ; MNT calé sur 1 km 1283-1286 ; manifeste 1236-1272. `construire_blender.py` 40, 72, 213-229, 297-301 (`COTE = 1000`, dossier `i_j`). `donnees_moteur.py` 43-52, 217-220, 259-260, 270-275 (une grille `bathy/<zone>`), 387-402. `sol.py` 53-56 (1 024 pixels par km), 109-123, 185-212. `monde_3d/bati.py` 9-10, 201-254. `decor.py` 11-12, 122-168. `paquet.py` 8-12, 88-108 (un paquet = un monde = une zone). `recette.py` 7, 41, 224-289, 351-380, 453, 548-625, 733-757. Lisent aussi `[emprise]` : `fonds.py:174-180` (le MNT maître reste sur le rectangle, rien à changer), `monde_s57/bati.py:212`, `:321`, `terre.py`, `derives.py:116`, `apercu.py:184`.
- **Pytheas** : `chemins.py:29`, `bibliotheque.py:253`, `:433-453` (une zone = un dossier) ; `zone.py` 236, 286-288 (`dans_emprise` sur un rectangle, employé par `publication.py:695`, `salle.py`, `exercice.py:1111`, `carte_tuiles.py`), 692-708 (une grille et une seule), 717-752 (chemins, empreinte) ; `bathymetrie.py` 253-378 (`BathymetrieGrille`, une grille régulière) ; `contact.py:323`, `:413` ; `protocole.py` 248-257, 1934-1982 (message `ZONE` : une grille, emprise rectangle).
- **Phileas** : `decor_tuiles.gd` 22-25, 56-59, 126, 144-166 (plus petit niveau seul, coin `i·taille`), 260-317, 571, 598-613 ; `decor_zone.gd:155-164` ; `passerelle_3d.gd:516-520`, `:583-602` ; `client_pytheas.gd:1107-1246` ; `paquet_zone.gd` (cache par zone et empreinte).

Découpage proposé (une étape à la fois, fichiers disjoints, maîtres inchangés, l'ancien `build/godot` et `monde\<zone>` jouables jusqu'à la bascule) :
1. **Interface** (agent principal ; `docs/30`, contrat § 7.12.1, question 34) : `tuiles/index.json` (z/x/y, coin Lambert au mm, contour, niveau, fichiers) et `bathy/index.json` (grilles par tuile, pas, origine sur le réseau). Contrôle : relu par ETDEL.
2. **Module des tuiles** (`monde_3d`, dépôt Monde, `outils/monde_3d/pyramide.py`, nouveau) : z/x/y ↔ WGS84 ↔ contour Lambert, liste d'une zone, contrôle des règles 1 et 2. Contrôle : `12/2048/1398` ; 84, 36, 11 et 3 tuiles comme ici ; mêmes octets en deux passes.
3. **Fiches** (`monde_s57` ; tables `[pyramide]` de `le_havre`, `port_2000`, puis `seine_estuaire` ; `[emprise]` gardé pour le MNT maître). Contrôle : la liste redonnée par le module.
4. **Grilles et terrain** (`monde_3d` ; `generer.py`, `construire_blender.py`) dans un nouveau `build/monde/`, à côté de `build/godot`. Contrôle : grilles du 15 égales au MNT maître au bit près, aucun jour, mêmes octets.
5. **Bâti, décor, sol par tuile** (`monde_3d` ; `bati.py`, `decor.py`, `sol.py`). Contrôle : chaque objet à la même position monde que dans l'ancien découpage.
6. **Fonds et fichiers moteur** (`monde_3d` ; `donnees_moteur.py`), avec dédoublonnage entre maîtres (étape 8). Contrôle : `bathy/index.json`, égalité au maître.
7. **Recette et paquet** (`monde_recette` : `recette.py` ; `monde_s57` : `paquet.py`). Contrôle : recette conforme sur `build/monde`.
8. **Moteur** (agent principal : `zone.py`, `bathymetrie.py`, `protocole.py` ; `hydro` : `contact.py`) : mosaïque, la plus fine présente l'emporte, pas local. Contrôle : mêmes cotes que l'ancienne grille au bit près en zone de maître ; banc d'essais inchangé.
9. **Phileas** (`rendu3d` : `decor_tuiles.gd`, `passerelle_3d.gd` ; `interface` : `reseau/`) : index z/x/y, anneaux par niveau (§ 7.5.3). Contrôle : `verifier_tuiles_monde.gd` sans fenêtre, positions égales.
10. **Bascule** (orchestrateur) : le monde de l'embouchure dans Pytheas et le dossier d'essai. `generer` et `fonds` en production longue, non lancés ici.

## Mes choix
Seine jusqu'à la fin A (33 km), B donnée à côté ; Honfleur au 15, estuaire au 13 ; largeurs du fleuve prises au journal, + 250 m par rive ; anneaux de 13 et de 11 pris sur les 8 voisins ; « eau seule » : terre = au-dessus de la PM95, la majorité décide dans chaque maille.

## Douteux ou non vérifié
Enveloppe du fleuve approchée. Non mesurés : fin du chenal dragué à l'ouest du maître ; poids du terrain aux nouveaux pas, recousage entre niveaux, cadence. Inventaire : seuls les numéros de ligne cités au point 5 ont été recontrôlés ; `PROTOCOLE_RESEAU.md` et les shaders non lus. Le pas de 3,1 m n'est éprouvé qu'en rééchantillonnage, pas en MNT refait à ce pas.

## Questions pour ETDEL (défaut entre parenthèses)
1. Pas 200, 50, 10 et 5 m, sans grille au 16 ? (Oui.)
2. Grilles en Lambert sur un réseau global, au lieu de « tuile / 256 » ? (Oui.)
3. Estuaire au 13 et Honfleur au 15, plutôt que l'estuaire entier au 15 (+41 tuiles) ? (Oui.)
4. Base de l'embouchure limitée aux 11 tuiles de 11, plutôt que 3 lots de 9 entiers ? (Oui.)
5. Bassins de décor coupés par le bord 15/13 ? (Admis.)
6. Canal de Tancarville coupé par le bord de la zone ? (Admis, laissé « plus tard ».)
7. Bord ouest : faut-il relever sur la carte la fin du chenal d'accès, pour que la zone l'englobe ? (Oui, au relevé de la tâche suivante.)

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_pas.md` ; `.claude/agents/monde_3d.md` ; `CLAUDE.md`.
- `docs/30_monde.md` : § 7.3.1, 7.3.6, 7.5, 7.6.4, 7.8.1, 7.8.4, 7.12.1, 7.16, À faire 0.29.0, questions 27, 33 et 34.
- `docs/10_physique.md` : § 5.8 à 5.10.
- Journaux `monde_seine.md` et `monde_port_2000_edition_3.md`.
- Fiches `le_havre.toml`, `port_2000.toml`, `seine_estuaire.toml` (49aa222), `base.toml` (chantier `base`), `region_manche.toml`.
- Maîtres et MNT de `le_havre` et `port_2000` (lecture seule) ; `Pytheas\monde\le_havre` et `port_2000`.
- `pytheas/commun/bathymetrie.py`, `zone.py`, `protocole.py`, `serveur/physique/contact.py` ; `geo.py` (`geo_monde`).
- OSM Geofabrik Haute- et Basse-Normandie (02/11/2026) ; fiches navire (tirants d'eau).
### Documents utiles
- Spécification des tuiles XYZ / Web Mercator (OSM Wiki, « Slippy map tilenames ») ; format « quantized-mesh » de Cesium (recousage entre niveaux).
- Carte SHOM 7419 et plans du Havre (fin du chenal d'accès).
