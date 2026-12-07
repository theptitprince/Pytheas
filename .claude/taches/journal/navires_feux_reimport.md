# Rapport — navires : feux conformes à l'annexe I, réimport, largeurs, yeux des chalutiers (10/11/2026)

1. **Outil** (`importer_modele.py`) : `tetes_annexe_1` (2 a i, 2 a ii, 2 i ii, 3 a, référence en commentaire de chaque règle) ; `poser_cote` met le feu de côté au bordé (3 b) : contre le flanc s'il y est, sinon sur un bras ajouté (≤ 0,1 B), à défaut au livet du pont ; `support` ajoute mâts et bras au LOD0 du `.glb` (blancs, côté = hauteur/30 de 0,15 à 0,6 m, bras 0,2 m, ESTIME) ; manifeste : `points.supports`, `borde` des feux de côté. Choix : le feu de mât avant qui doit monter ou avancer passe sur le toit de la timonerie à l'aplomb des yeux (son mât part avec `PasserelleModele` sur le navire conduit) ; le feu arrière recule du reste ; colonne et feux de pêche suivent le mât du feu arrière.
2. **Fiches** : B du modèle — K 36→37,9 ; Barfleur 23,3→22,63 ; CMA CGM 53,6→54,84 ; Pride of Kent 28,3→28,88 ; VLCC 58→57,21 ; Côte d'Opale 25,2→25,55 (C_b 0,662→0,653, volume de l'E-Flexer gardé) ; chalutier usé 6,0→5,73 ; volumes recalculés (C_b gardé). `y_aileron` : chalutier usé 1,8→0,73 (flancs mesurés 1,125 et 1,148 m) ; chalutier 20 m 1,98→**1,26** (flanc mesuré 1,66 m à l'abscisse des yeux ; les 1,33 attendus valent 0,5 m plus en arrière, flanc 1,73 m). Les 12 fiches estimées régénérées (les 5 autres ne bougent que du fardage mesuré sur le nouveau `.glb`), deux passes identiques ; 18 fiches chargées.
3. **Feux, avant → après** (h = au-dessus de la coque ; 12 modèles réimportés) :

| Navire | Feux de mât | Feux de côté, en dedans du bordé local (de B/2) | Mouillage avant h |
|---|---|---|---|
| Barfleur | entre mâts 70,7 → 85,5 (≥ 78,8 ok) ; avant sur le toit, mât ajouté 7,7 m | 5,4 (5,8) → 0,0 ; livet, z 19,3 → 15,6 | 5,71 → 6,00 |
| Côte d'Opale | 84,6 → 112,5 (≥ 100 ok) ; mât ajouté 4,6 m sur le toit | 0,1 inchangé | 5,15 → 6,00 ; reste 1,2 m sous l'arrière (NON, question 3) ; « ponts » 2,3 → 27,1 m |
| Pride of Kent | 57,0 → 89,85 (ok) ; étrave 50,8 → 28,0 (≤ 44,9 ok) ; mât 5,0 m sur le toit, mât arrière ajouté 18,9 m à x = −28,05 | 5,0 → 0,0 ; livet, z 29,6 → 23,9 | 4,59 → 6,00 |
| Transporteur K | avant h 2,8 → 12,0 (ok), sur le toit (mât 6,8 m) ; arrière +8,5 m à x = −28,7 (mât ajouté 18,0 m, 100,0 m ok) ; colonne h 0,0 → 8,5 | 0,1 | 4,79 → 6,00 (poteau 7,2 m) |
| Chalutier usé | h 5,4 → 7,0 (≥ 6 ok), mât prolongé de 1,6 m ; colonne h 2,4 → 4,0 (ok) | 0,1 → 0,2 | — |
| CMA CGM | inchangés | 16,5 (15,8) → 0,1 ; livet, z 33,7 → 25,7 | 7,20 |
| Blandine Delmas | inchangés | 7,5 (7,8) → 0,0 ; bras de 0,5 m au bout de l'aileron, z 21,6 | 7,95 |
| VLCC | inchangés | 2,4 (7,8) → 0,0 (5,0 de B/2 : coque du modèle étroite à cette abscisse) ; livet, z 19,1 → 9,6 | 5,50 → 6,00 |
| Panamax | inchangés | 1,8 (2,2) → 0,1 ; bras de 2,9 m sous l'aileron, z 19,7 | 5,18 → 6,00 |
| Élancé | inchangés | 0,0 (3,0 de B/2, coque étroite à cette abscisse) inchangé | 5,36 → 6,00 |
| Coraggio | inchangés | 0,2 | 1,80 → 6,00 (poteau 9,2 m) |
| Chalutier 20 m | inchangés | 0,1 | — |

   Toutes les règles contrôlées (2 a i, 2 a ii, 2 g, 2 i ii, 2 k, 3 a, 3 b) sont tenues sur les 12, sauf 2 k du Côte d'Opale (mouillage arrière plus haut que l'avant).
4. **Vue de la passerelle** (calcul : rayons depuis timonerie, arrière, ailerons bâbord et tribord, à travers la bande vitrée de notre timonerie, masquage par le LOD0 sans `PasserelleModele`) : rien d'ajouté par le point 2 dans le champ des vitres sur 11 navires. **K** : mât arrière ajouté et colonne vus par les vitres arrière (site −0,4 à +8°, à 100 m), là où se voyait le mât du modèle. Décision 1 : le feu de mouillage avant se voit sous l'horizon depuis les passerelles avant (comme avant, 0,3 à 4 m plus haut) ; sur K il dépasse l'horizon (+6,9°, 3,1 m au-dessus des yeux).
5. **Banc** (7 navires, `--complet`) : avant et après, 22 mesures, 16 conformes, 0 non conforme (chalutier usé : 4 conformes, 18 relevés). Avance / D_T (Lpp), zig-zag 10/10 1er et 2e, 20/20, arrêt (L) : K 3,06/3,04 → 3,04/2,94 ; 7,0/18,3 → 7,2/19,9° ; 15,6 → 16,2° ; 13,91 → **14,58** (≤ 15) · Barfleur 3,45/3,51 → 3,44/3,52 ; 5,0/6,5 → 5,0/6,4 ; 13,7 → 13,5 ; 3,28 → 3,21 · CMA CGM 3,42/3,73 → 3,41/3,69 ; 5,9/15,1 → 6,0/15,8 ; 11,4 → 11,7 ; 15,30 → 15,73 (≤ 20) · Pride of Kent 3,41/3,49 → 3,41/3,48 ; 4,9/6,3 → 4,9/6,4 ; 13,1 → 13,2 ; 3,25 → 3,30 · VLCC 3,34/3,24 → 3,34/3,26 ; 6,0/22,4 → 6,0/21,9 ; 12,5 ; 19,37 → 19,11 (≤ 20) · Côte d'Opale inchangé (2,80/2,51 ; 4,3/5,5 ; 11,0 ; 3,14) · chalutier usé 3,61/3,39 → 3,66/3,52 ; arrêt 4,59 → 4,41.
6. **Tests** (`tests/navires/test_feux.py`) : 17 xfail redevenus des tests ordinaires ; reste l'xfail 2 k du Côte d'Opale ; ajoutés `test_supports_ajoutes` et `test_feux_de_cote_au_borde` ; le test du poteau de mouillage ne borne plus à 6 m (décision 1). `pytest tests/navires -q` : 458 passés, 3 xfail (Côte d'Opale 2 k, source du K, largeur du chalutier de 16 m).
7. **Document 40** : § 8.3 (sept largeurs du tableau), § 8.6 (`y_aileron` d'un petit navire), § 8.7 (feux de mât et de côté conformes à l'annexe I, supports ajoutés à l'échelle et hors du champ des vitres, mouillage avant à 6 m), question 3 mise à jour, questions 7 (feux du K vus de la passerelle) et 8 (feux de côté au livet du pont) ajoutées avec leur défaut.
8. **Hors règle ou à juger** : Côte d'Opale 2 k (pont arrière plus haut que la plage avant) ; feux de côté au livet du pont, bien plus bas que sur le navire réel (VLCC 9,6 m, CMA CGM 25,7 m : la règle 2 g y interdit la hauteur de l'aileron, le mât avant du modèle étant bas) ; K : nouveau mât arrière de 18 m à 3,6 m derrière celui du modèle, qui reste nu.
9. **Hors périmètre** : Phileas dessine encore un chandelier de 1,4 m depuis le plancher de la passerelle sous tout feu de côté plus haut que lui, et des poteaux de 18 cm de diamètre (mouillage avant jusqu'à 9,2 m sur Coraggio) : `navires3d/modele_tiers.gd`, `_poser_feux`. Vues de fiche (`vitrine --vues`), captures et fiches PDF à refaire.
10. **Non vérifié** : rien n'est vu en 3D (aspect des mâts et bras ajoutés, LOD lointains sans ces supports, lanternes sur le navire conduit) ; le contrôle de la vue ne compte ni les montants ni la console ; aucun commit.

## Références
- Documents utilisés : `.claude/taches/navires_feux_reimport.md`, `brief_corrections.md` ; `docs/40_navires.md` ; RIPAM (COLREG 1972), annexe I § 2 et 3 ; `pytheas/serveur/feux_navire.py` ; Phileas `navires3d/modele_tiers.gd`, `gabarits.gd`, `socle/postes_vue.gd` ; rapports du banc de `%TEMP%\revue_banc`.
- Documents utiles : OMI MSC.137(76) ; SOLAS V/22.
