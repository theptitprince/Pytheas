<!-- ETDEL © 2026 — compte rendu de la tâche monde_port_2000_fiche_sources (agent monde_s57) -->
# Port 2000 : fiche de zone et sources (agent monde_s57, 13/11/2026)
Aucun commit. Créé : `config/zones/port_2000.toml`. Modifié : `sources/registre.csv` (2 lignes), `outils/monde_s57/telecharger_lidar.py` (découpe en bandes, 9 lignes), `outils/monde_socle/telecharger.py` (3 lignes, dalles de Port 2000). Mesures : `...\scratchpad\port_2000\` (`fiche_mesures.py`, `contour_final.py`, `couverture.py`, `feux_shom.py`, `pub114.txt`).

**1. Fiche.** Code **PDM** (Port Deux Mille) : trois majuscules, la recette cherche `[A-Z]{3}-` ; distinct de LHV. Rectangle x 603–610 km, y 466–471 km (35 tuiles, 3 communes avec le_havre ; MNT 1 400 × 1 000 à 5 m) ; coins 49,43550° N 0,08698° E et 49,47922° N 0,18487° E.
- Contour C repris, **un sommet reposé** : 604 900 / 469 830 était dans l'eau de la darse (57 m de la rive ; 81 et 131 m de limite dans l'eau, 0,65 ha de darse hors du patch). Remplacé par deux sommets à terre, 604 820 / 469 920 et 605 800 / 469 710, sans couper de bâti OSM : 8 m de l'eau et 6 m d'un réservoir au plus près (LiDAR 4,1 à 5,7 m). C : 1 847 ha (eau 1 522, terre 311, digue 13).
- Sommets communs avec le pilote : 603 800 / 470 000 et 603 800 / 470 400 ; sur sa limite : 603 300 / 470 000 et 604 046 / 470 764. Limite commune 900 m, aucune surface commune. Les côtés 604 067 → 604 790 traversent 8 réservoirs de la CIM (sol plat ; laissé).
- Cellules XX5**P2000**, XX4**P2APP**, édition 1.
- Niveaux lus au centre de la darse (606 515 / 468 724) : **ZH −4,87, PM95 +3,16**. Dans C : ZH de −4,965 (estran Sud-Est) à −4,793 (CIM), darse de −4,951 à −4,821 ; PM95 de +3,147 à +3,176. Rattachement au NM comme au pilote (RAM Le Havre) ; la Balise A donne un NM plus bas de 5,5 cm. La préparation lisait −4,89 au « centre » ; le point n'est pas connu.
- Essais : fiche lue (`Grille`, contour valide dans le rectangle, sens horaire), concordance du site sous 0,01 m, `telecharger` sans argument (contrôles passés).

**2. Téléchargements.**
- LiDAR HD 1 m, MNT et MNS, boîte 603,9–610,0 × 467,8–470,85 km : deux bandes (limite du service : 5 010 px), 4 fichiers, 149 Mo.
- BD ORTHO 20 cm : 76 dalles de 400 m (terres + 100 m, liste dans la fiche), 33 Mo, dont 14 déjà dans `le_havre`.
- Registre : `ign_lidar_hd_port_2000` et `ign_bd_ortho_port_2000` écrits. Le contrôle final de `registre.py` échoue sur les dossiers `shom_raster_marine_*`, absents du registre (déjà vrai avant ; `..._port_2000_1m` est apparu pendant le travail, non lu).

**3. Couverture de C** (% de C / des terres, 324 ha / de l'eau et de l'estran, 1 522 ha), avec l'écart à la préparation :

| Source | C | terres | eau | préparation, sur C |
| --- | --- | --- | --- | --- |
| LiDAR HD 1 m | 58,4 | 100 | 49,6 | 0,2 |
| BD ORTHO 20 cm (port_2000 et le_havre) | 53,6 | 100 | 43,8 | 7,2 |
| BD ORTHO 1 m, MNS 2 m, BD TOPO | 100 | 100 | 100 | 100 |
| RGE ALTI | 41,9 | 99,4 | 29,7 | 100 (boîtes) |
| Litto3D, données | 21,1 | 78,1 | 8,9 | 59,7 (boîtes ; 61,9 recomptées) |
| HOMONIM | 87,1 | 45,5 | 95,9 | — |
| Plan du SHOM 1 m (le_havre) | 2,5 | 3,0 | 2,4 | 2,5 |
| Carte du SHOM 2,5 m | 4,9 | 3,3 | 5,2 | 4,9 |

- Le Litto3D ne descend pas sous 1,91 m sous le ZH. Les écarts viennent de la méthode : données réelles au lieu des boîtes, contour modifié de 13 ha.
- **Manque encore** : sous l'eau, le plan du SHOM à 1 m (vues de la session principale) ; OSM et balisage du SHOM couvrent ; Épaves : 0 objet.

**4. Feux.** La Pub 114 (capture du 14/09/2026, lue avec `pdftotext` de Git, rien installé) **ne liste aucun feu de Port 2000**. Sa liste du Havre finit au n° 8702 (digue Charles Laroche), hors de C. Les 18 feux du SHOM (11 supports) restent donc sans contrôle NGA ; leurs caractères se contrôleront sur le plan. Liste détaillée ci-dessous.

**Ce qui suppose encore le_havre ou une seule zone :**
- `squelette` ne lit pas `man_made=quay`.
- `navigation` exige `[navigation].alignement` (voie OSM).
- FIDN numérotés depuis 1 dans chaque maître : mêmes FOID (agence 65000) dans XX5LEHAV et XX5P2000.
- `build/godot` et Pytheas ne portent qu'une zone ; une seule valeur de ZH et une seule image `[fonds.carte]` par fiche.
- Écrits en dur pour le Havre (sans effet sur Port 2000) : `generer.OUVERTURES` (LHV-BRIDGE-0001), `audit_cotes.py`, `terre.py` l. 568, `inventaire_bibliotheque`, `telecharger.HAVRE`.

**Douteux :**
- Le ZH du plan à confirmer sur son cartouche.
- Une seule valeur de ZH pour un patch où il varie de 17 cm.
- L'alignement LH21 → feu directionnel.
- LH25 est en STATUS 7.

**À porter dans `docs/30_monde.md`** :
- zone `port_2000` et code PDM ;
- découpe de `telecharger_lidar` en bandes ;
- dalles de la BD ORTHO choisies par la fiche ;
- la Pub 114 muette sur Port 2000 ;
- `pdftotext` disponible ;
- questions ouvertes : ZH variable dans un patch, unicité des FIDN entre zones, place des vues du SHOM au registre.

## Détail des feux du SHOM dans C (Pub 114 : aucune entrée)
| Support (Lambert Manche) | Caractère | Hauteur | Portée | Secteurs, remarques |
| --- | --- | --- | --- | --- |
| LH19, 603 572 / 469 924 | Fl(4)G 15s | — | — | |
| LH20, 603 829 / 470 210 | Fl(4)R 15s | — | — | |
| tête de la digue F. le Chevalier, 604 283 / 469 330 | Oc G 4s | 14 m | 6 M | |
| jetée de la CIM, 604 494 / 469 578 | Oc R 4s | 14 m | 6 M | |
| LH21, cardinale, 605 133 / 468 799 | Q W | 5 m | 3 M | CATLIT 4,12,18 : feu antérieur |
| balise latérale grise, 605 354 / 469 213 | Fl R 4s | — | 3 M | |
| LH23, 606 181 / 468 567 | Fl(2)G 6s | — | — | |
| LH25, 608 439 / 468 306 | Fl(3)G 12s | — | — | STATUS 7 (temporaire) |
| amer, 605 511 / 468 452 | Dir : F G 130,4–131,72 ; Al WG –132,5 ; F W –133,3 ; Al WR –134,08 ; F R –135,4 | 31 m | 6 M | CATLIT 1,4,13 : feu postérieur |
| marque spéciale du renflement, 607 727 / 467 909 | Q, R 138–156, G –183, W –219, R –234 | 14 m | 6 M | |
| marque spéciale, 609 599 / 468 091 | Oc W 4s (1+3) | 13 m | — | CATLIT 4,12 : feu antérieur, postérieur hors de C |

- **Alignement LH21 → feu directionnel.** Ses deux feux sont donnés en antérieur et postérieur. Le relèvement vrai de LH21 au feu directionnel est de 133,6°, à 513 m. Il tombe dans le secteur Al WR, à 0,3° du blanc. La préparation disait « aucun alignement à deux feux » : à revoir à l'étape 6.

## Références
### Documents utilisés
- `.claude/taches/monde_port_2000_fiche_sources.md` ; `.claude/agents/monde_s57.md` ; `.claude/taches/journal/monde_port_2000_preparation.md` et ses mesures (`contours.toml`, `mesures.json`).
- `docs/30_monde.md`, § 7.3, 7.4, 7.5.1, 7.5.2, 7.8.1 (étapes 1 et 2), 7.13.2.
- `config/zones/le_havre.toml` ; `outils/monde_s57/` (`squelette.py`, `fonds.py`, `telecharger_lidar.py`, `gabarit.py`, `maitre_essai.py`) ; `outils/monde_socle/` (`telecharger.py`, `registre.py`) ; `maree/ZH.json`, `PM95.json`, `evaluation.py`.
- Sources (`Monde/sources/telechargements`) : OSM (extrait de la baie de Seine, 02/11/2026) ; IGN : décor de la baie de Seine, LiDAR HD et BD ORTHO 20 cm téléchargés ici ; SHOM : Balisage maritime, RAM 2025, Litto3D, HOMONIM, cartes raster du Havre ; NGA Pub 114 (capture du 14/09/2026) et Pub 191.
- Service WMS raster de la Géoplateforme, GetCapabilities (MaxWidth 5 010).
### Documents utiles
- Plan du SHOM au niveau 10 sur Port 2000 (`shom_raster_marine_port_2000_1m`) : cartouche (ZH), caractères des feux, fonds.
- HAROPA Port, caractéristiques nautiques de Port 2000.

## Relecture de l'agent principal (13/11/2026)
Deuxième tâche de l'essai « agents en Opus 5.5 effort élevé, contrôle en Fable 5.2 » : rendue complète du premier coup, sans aller-retour.
- **Fiche** relue en entier : tables de l'étape 1, motifs par sommet, sources datées ; rien à reprendre.
- **Sommet reposé**, remesuré par moi au LiDAR HD : l'ancien sommet 604 900 / 469 830 est à −2,47 m IGN69 (estran de la rive Nord de l'entrée) ; les nouveaux à 5,56 et 6,08 m ; le long de la limite neuve, 4,43 à 8,99 m, deux points sur 502 à 3,71 m (3 cm sous la PM du coefficient 95). Vue regardée (orthophoto et plan) : la limite passe à terre, au pied des réservoirs. Le contour étant validé par ETDEL, ce déplacement lui est montré (`captures/monde_port_2000/contour_sommet_repose.png`).
- **Niveaux**, recalculés par moi sur une grille de 25 m dans le contour : ZH de −4,965 à −4,793 (médiane −4,873), PM95 de +3,147 à +3,176 : identiques au compte rendu. La valeur de `zh` attend la décision d'ETDEL (question posée le 13/11/2026 : même zéro que le pilote, −4,79, ou zéro local).
- **LiDAR HD** : mosaïque des deux bandes lue par `squelette.mosaique` (3 050 × 6 100 mailles, 1,1 % sans donnée, couture à x = 606 950 sans colonne vide, écart médian de 6 mm entre colonnes voisines). **BD ORTHO à 20 cm** : 76 dalles présentes, 33 Mo.
- **Registre** : j'y ai inscrit les trois jeux de vues du plan du SHOM (les deux du pilote y manquaient) ; `python -m outils.monde_socle.registre` passe : 51 jeux.
- Diff des deux outils relu : 9 et 3 lignes, sans effet sur `le_havre` (une bande quand la boîte tient en 5 000 pixels).
- **Non revérifié par moi** : la table de couverture source par source ; la lecture de la Pub 114 (aucun feu de Port 2000).
- **Reporté** : alignement LH21 → feu directionnel (CATLIT du SHOM) et les deux feux « Oc.4s » de l'Est vus sur le plan : étape 6. Unicité des FIDN entre les cellules des deux zones : à traiter à l'export (étape 5).
