# Amers et bâtiments remarquables d'Antifer à préparer en 3D

Liste pour la session « amers 3D » (demande d'ETDEL du 15/11/2026 : seulement les amers et les bâtiments remarquables). **Liste provisoire**, tirée de la préparation du patch (`.claude/taches/journal/monde_antifer_preparation.md`) : l'étape 7 n'est pas faite, aucun objet n'est encore au maître, aucun sommet n'est remesuré au LiDAR HD à 0,5 m. Positions en mètres Lambert Manche, celles du SHOM Balisage maritime du 17/06/2026. « Hauteur SHOM » = `height` / `verlen` du SHOM, dont la référence verticale change d'un amer à l'autre (§ 7.6.5) : à ne pas prendre pour une cote. « Sol » et « structure » = fiche du modèle de la bibliothèque (`Monde\sources\bibliotheque_3d_ancienne\<dossier>\<dossier>.json`, sol en IGN69 d'après le LiDAR HD). Contour du patch : B (décision d'ETDEL du 15/11/2026) ; rectangle x 601–609 km, y 489–494 km.

## Dans le contour du patch

| Objet (SHOM) | Nom | Position | Hauteur SHOM | Modèle de la bibliothèque d'ETDEL | À faire |
|---|---|---|---|---|---|
| lndmrk FR000010184200003 | Vigie et capitainerie « Antifer » | 607 281,63 / 490 106,47 | 41 / 29 | `capitainerie_antifer` (sol 7,6 ; 31,0 m ; axe 15°), au point du SHOM | mise à la charte |
| lndmrk FR000002613200001 | Tour de contrôle du terminal « Antifer » | 607 313,16 / 490 799,72 | 25 / 19 | `tour_controle_antifer` (sol 6,7 ; 17,5 m), à 0,1 m | mise à la charte ; aspect estimé d'après le LiDAR, sans photographie |
| lndmrk FR000002581900001 | Mât de 153 (Saint-Jouin-Bruneval) | 607 727,90 / 489 902,49 | 153 / 55 | `pylone_153_saint_jouin` (sol 105,2 ; 55,0 m), au point du SHOM | mise à la charte |
| siltnk FR000002613400001 | Réservoir du terminal, le plus au Nord | 607 436,80 / 491 056,05 | 30 / 24 | aucun positionné ; génériques `reservoir_94x24` et `reservoir_94x24_rouge` (94 m de diamètre d'après la liste des amers d'ETDEL) | modèle générique à positionner, ou bâti de la BD TOPO (réservoir de 15 m à ce point) : à trancher à l'étape 7 |
| siltnk FR000002613600001 | Réservoir du terminal | 607 430,59 / 490 916,59 | 31 / 24 | idem | idem (BD TOPO : 19,8 m) |
| siltnk FR000002613800001 | Réservoir du terminal | 607 376,94 / 490 682,70 | 31 / 24 | idem | idem (BD TOPO : 22,1 m) |
| siltnk FR000002614000001 | Réservoir du terminal, le plus au Sud | 607 366,69 / 490 544,03 | 32 / 24 | idem | idem (BD TOPO : 24,2 m) |

## Hors du contour, à admettre par la fiche (décision d'ETDEL à l'étape 7)

| Objet (SHOM) | Nom | Position | Hauteur SHOM | Modèle de la bibliothèque d'ETDEL | À faire |
|---|---|---|---|---|---|
| lndmrk FR000002584200001 | Phare d'Antifer (porte le feu Fl 20 s) | 608 136,63 / 493 682,29 | 148 / 38 | `phare_antifer` (sol 98,0 ; 37,9 m ; axe 73°), au point du SHOM | mise à la charte ; dans le rectangle, 1,1 km au Nord du contour |
| siltnk FR000002621600001 | Château d'eau (130) | 608 210,73 / 492 627,80 | 130 / 21 | `chateau_eau_130_antifer` (sol 109,6 ; 21,0 m) | mise à la charte ; dans le rectangle |
| lndmrk FR000002585200001 | Église de Saint-Jouin-Bruneval | 607 952,90 / 489 243,59 | 138 / 21 | `eglise_saint_jouin_bruneval` (sol 114,3 ; axe 106°) | mise à la charte ; dans le rectangle |
| siltnk FR000002621400001 | Château d'eau de Saint-Jouin-Bruneval | 607 945,14 / 489 076,38 | 141 / 25 | `chateau_eau_saint_jouin` (sol 116,2 ; 25,0 m), à 0,1 m | mise à la charte ; dans le rectangle |

## Tours de feu qui ont un modèle (balisage : pour mémoire, comme les musoirs du Havre)

| Objet (SHOM) | Nom | Position du modèle | Modèle | À faire |
|---|---|---|---|---|
| bcnlat FR000002583400001 | Feu de la tête de la digue (Q.R) | 604 758,6 / 491 262,7 | `feu_digue_antifer` (sol 12,0 ; 17,0 m) | mise à la charte |
| bcnspp FR000002581500001 | Feu d'approche du terminal | 607 317,2 / 490 920,1 | `feu_approche_antifer` (sol 7,4 ; 20,4 m) | mise à la charte |
| bcnspp FR000002603200001 | Feu antérieur de l'alignement à 127,5° (Oc 4 s, 113 m) | 607 262,9 / 488 667,6 | `feu_alignement_antifer_avant` (sol 102,4 ; 8,5 m) | mise à la charte ; hors du rectangle (330 m au Sud) |
| bcnspp FR000002603400001 | Feu postérieur de l'alignement (Oc 4 s, 135 m) | 607 611,5 / 488 411,0 | `feu_alignement_antifer_arriere` (sol 114,7 ; 14,5 m) | mise à la charte ; hors du rectangle (590 m au Sud) |

Les modèles de la bibliothèque portent tous une jupe de 8 m sous le pied et leur origine au point relevé (questions ouvertes 13 à 15 de `docs/30_monde.md`).

Hors de la liste : l'appontement pétrolier et ses bras de chargement (rien aux sources ; ouvrage du squelette et décor de l'étape 10), les antennes de la BD TOPO (52, 28 et 12 m), le bâti générique, le balisage flottant.

Non vérifié : les hauteurs (étape 7, LiDAR HD à 0,5 m) ; l'existence de fenêtres LiDAR à 0,5 m sur les quatre réservoirs (la préparation n'en a pas trouvé).

## Références
Documents utilisés : `.claude/taches/journal/monde_antifer_preparation.md` et ses mesures ; SHOM Balisage maritime (17/06/2026) ; fiches de `Monde\sources\bibliotheque_3d_ancienne` ; `docs/30_monde.md` § 7.6.5, 7.9.1 à 7.9.3.
Documents utiles : `.claude/taches/amers_3d/port_2000.md` ; `Monde\sources\releves_amers\le_havre\LISTE_AMERS.md` ; NGA Pub 114 n° 8704 à 8740 et Pub 191 § 5.19.
