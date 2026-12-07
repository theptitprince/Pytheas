<!-- ETDEL © 2026 — compte rendu de la tâche monde_port_2000_squelette (agent monde_s57) -->
# Port 2000 : squelette terre/mer, étape 3 (agent monde_s57, 13/11/2026)
Aucun commit. Modifiés : `outils/monde_s57/squelette.py`, `config/zones/port_2000.toml` (`[niveaux]` et contour sur ordre du 13/11, `[[squelette.corrections]]`, `[terre_pleins]`). Écrit : `maitres/port_2000/maitre.gpkg`. Scripts de mesure : `C:\Users\Etienne\AppData\Local\Temp\claude\3148a620a0928fbc\989c07e0-c1d9-479e-9940-accd38c59b95\scratchpad\p2000_squelette\`.

**Outil.** Lit `man_made=quay` : tronçon à moins de 5 m d'une voie quai → `OBJNAM`, `CATSLC` 6. Nouvelle table de fiche `[[squelette.corrections]]`, appliquée dans l'ordre, chacune dans sa zone (`zone`, `ligne` ou `voie` + `largeur`) :
- `trait = "ligne"` (terre à gauche ; les sommets bornent les tronçons de cote) ou `"pm95"` (courbe PM95 du MNT LiDAR ; une digue y est ramenée, `MARGE` 10 m ESTIME) ;
- `classe`, `catslc`, `objnam` ; objets marqués `ecart` + motif.

**Preuve pour le_havre :** sans `--ecraser`, sortie identique au caractère près ; empreintes `674be1dd…` (gpkg) et `7438b238…` (tif) inchangées. Avec `--ecraser` (calcul en mémoire), une seule différence : LHV-SLCONS-0019 et LHV-LNDARE-0021 prendraient « Quai Pierre Callet » (way/1267132024). Le raccourci disait à tort « aucun quai au Havre ».

**Premier jet** (38 objets, identique avec PM95 à 3,16 ou 3,15) :
- quai : bon tracé, coté 5,05 et 4,50 (extension) ;
- rive Sud-Est : en SLCONS crénelé, deux tronçons sous la PM95 (−0,55 et 2,85) ;
- digues OSM : 5 à 8 m plus larges que la courbe PM95 ;
- le MNT porte navires (2,4 ha) et portiques.

**Corrections (mesures) :**
- **Quai du Havre** : 428 profils (LiDAR 313, ortho 410), droite moyenne, écarts-types 0,47 et 0,28 m. OSM est côté eau, tous les 100 m : 1,37 m à 0 ; 1,21 à 1,30 jusqu'à 1 500 ; 1,59 à 2 400 ; 0,05 à 3 500 ; −0,10 à 3 600. Résultat : 5,05 sur 3 645 m, 4,50 sur 634 m (extension, coupure mesurée en 606 015).
- **Digue F. le Chevalier** : talus ramené à la PM95, 12,29 → 10,78 ha, q90 = 5,50 (maquette d'ETDEL : 5,27 m NM). Renflement et terre-plein du feu directionnel gardés.
- **Jetée de la CIM** : nommée « Digue Port 2000 » d'après le plan, 1,13 → 1,05 ha, 6,15.
- **Rives** : fond Est en SLCONS 8 (enrochement, 5,10 / 5,75) ; rive Sud-Est en COALNE (plage et pré salé, 3,2 à 3,4 m) ; rive de l'estuaire en SLCONS 8 (route sur digue, 5,75) ; rive Nord de l'entrée en COALNE (galets, mur gardé). Estuaire : aucun terrain au-dessus de la PM95.

**Raccord avec le pilote :** côte de la CIM en COALNE des deux côtés. Croisement à 603 985,42 / 470 674,36 contre 603 985,29 / 470 674,44, soit 0,15 m. Aucun ouvrage ne croise la limite, donc pas d'écart de cote.

**Contrôles (sortie réelle) :** tous `ok` ; aucun ouvrage sous la PM95 ; 6 cotes de 4,50 à 6,15, fiche concordante.
- Empreintes : SLCONS_L `e6cc826e97dac5e7`, SLCONS_A `d786082e4a1f7bb4`, LNDARE_A `6585da769e8e0294`, COALNE_L `9cc081c3dc6bec80`, ids `6c6c9f4a2a6c34c3`, maître `67dc11bdc17219d4`.
- Deux relances : mêmes contenus (seuls les octets du gpkg diffèrent).
- Surfaces : eau 1 526,0 / terre 308,7 / digues 11,8 ha (fiche : 1 522 / 311 / 13).
- PM95 à 3,16 au lieu de 3,15 : mêmes objets et cotes, contour déplacé de 2,8 m au plus (826 et 648 m²).

**Écart au plan du SHOM :**
- Quai : médiane −0,75 m, au-delà de 3 m sur 1,5 % (65 m au coin Est).
- Le plan trace la côte en haut des enrochements, avec la bande de symboles au-dehors. Écarts médians qui en découlent : digues 4 à 7 m, fond Est 17 m, estuaire 7 m, rive Nord 6 m.
- Racine de la jetée : 17 m (le plan y met de l'estran « P »).
- Côte de la CIM (OSM) : 16 % au-delà de 3 m.

**Vues :**
- `chantiers\3D\build\apercus\port_2000\*.jpg` (fiche) et `…\corrections\*.png` (10 vues sur BD ORTHO 20 cm : OSM, arête, cote) ;
- sur le plan : `Monde\sources\telechargements\shom_raster_marine_port_2000_1m\controle\squelette_*.png`.
- Elles montrent le quai sur son arête, et les digues et rives à la courbe PM95 du MNT (tracé raster en marches de 2 à 5 m sur l'enrochement de l'estuaire).

**À trancher par ETDEL :**
- trait à la PM95 sur les talus, ou en crête comme le plan (« pied à la crête » = teinte + symboles ?) ;
- pré salé à ±0,2 m de la PM95 : très sensible ;
- plage de la racine de la jetée ;
- CATSLC 8 des rives ; face Ouest du quai sans CATSLC ;
- une seule cote pour 5,5 km de digue (q90 par 500 m : 5,1 à 5,8).

**Pour `docs/30_monde.md` :** `[[squelette.corrections]]` et lecture des quais OSM ; trait PM95 des talus ; écarts au plan ; Quai Pierre Callet.

## Références
### Documents utilisés
- `.claude/taches/monde_port_2000_squelette.md`, `.claude/agents/monde_s57.md`, journaux `monde_port_2000_preparation.md`, `_fiche_sources.md`, `_plan_shom.md`.
- `docs/30_monde.md` § 7.3.4, 7.5.1, 7.6, 7.8.1 ; `config/zones/le_havre.toml` ; `outils/monde_s57/squelette.py`.
- OSM (02/11/2026), IGN LiDAR HD 1 m et BD ORTHO 20 cm, plan du SHOM à 1 m recalé ; `maitres/le_havre` (lecture).
### Documents utiles
- OHI S-57 éd. 3.1, catalogue SLCONS/CATSLC ; UOC 4.4.0 (côtes artificielles, enrochements) ; carte SHOM du Havre (cartouche, date des levés).

## Relecture de l'agent principal (13/11/2026)
Troisième tâche de l'essai « agents en Opus 5.5 effort élevé, contrôle en Fable 5.2 » : rendue complète, contrôles de l'outil tous bons, un choix de convention à faire trancher par ETDEL.
- **Rejoué par moi** : `python -m outils.monde_s57.squelette port_2000` sans `--ecraser` : tous les contrôles `ok`, 20 objets (SLCONS_L 6, SLCONS_A 2, LNDARE_A 8, COALNE_L 4), aucun ouvrage sous la PM du coefficient 95, cotes de 4,50 à 6,15 m. `maitres/le_havre` inchangé (aucune modification vue par git ; MNT maître md5 `c98fa5fb…`).
- **Fiche** : `[niveaux]` au site et aux niveaux du pilote (zh −4,79, pm95 3,15), sept corrections `[[squelette.corrections]]`.
- **Diff de l'outil lu** (121 lignes) : lecture de `man_made=quay`, corrections par la fiche (`trait = "ligne"` ou `"pm95"`) ; cohérent avec la procédure (correction à la fiche, jamais sur une sortie), mais c'est un mécanisme neuf, plus qu'« une ligne ».
- **Remesuré par moi au LiDAR HD à 1 m** : terre-plein du quai du Havre de 4,99 à 5,08 m NM en neuf stations (maître : 5,05) ; là où aucun navire n'est à quai, le bord du MNT est 1,0 à 2,25 m côté terre de l'arête du maître (limite de ma mesure : MNT à 1 m, seuil à 1 m sous le terre-plein) ; digue François le Chevalier, quantile 90 % de son emprise 5,51 m (maître : 5,50), jetée de la CIM 6,13 m (maître : 6,15).
- **Vues regardées** : ensemble (quai, digue, jetée, rives à leur place), digue autour du feu directionnel.
- **Écart à la convention du pilote, à trancher par ETDEL** : l'emprise des deux digues est ramenée à la courbe de la PM du coefficient 95 du LiDAR (mi-talus), alors qu'au pilote une digue garde son emprise OSM (pied visible de l'enrochement). Effets : digue plus étroite de 5 à 8 m, tracé en petites marches de la grille du LiDAR, 8 sommets pour 100 m (pilote : 1 à 2). Le plan du SHOM, lui, trace la côte en crête.
- **Autres points pour la proposition de gel** : une seule cote pour 5,5 km de digue (5,1 à 5,8 m par tronçons de 500 m ; la maquette d'ETDEL donne 5,27 m NM) ; rive Sud-Ouest de la CIM en côte naturelle comme au pilote, alors que le plan la nomme « Digue Ouest » avec le symbole d'enrochement ; pré salé de la rive Sud-Est à ± 0,2 m de la PM95 ; plage de la racine de la jetée (terre au LiDAR, estran « P » au plan) ; face Ouest du quai sans `CATSLC` ; « Quai Pierre Callet » du pilote, qui prendrait son nom à un rejeu `--ecraser`.
- **Gel 1 non proposé** : ETDEL demande le 13/11/2026 d'ajouter le bassin au Nord de Port 2000 ; le contour change, le squelette sera rejoué dessus (les corrections de la fiche restent).
