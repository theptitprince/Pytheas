<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_squelette (agent monde_s57) -->
# Seine aval, étape 3 : squelette terre/mer, gel 1 proposé (agent monde_s57, 26/11/2026)
Rien n'est commité.
- Modifiés : `outils/monde_s57/squelette.py`, `config/zones/seine_aval.toml`, `sources/registre.csv` (1 ligne).
- Créés : `maitres/seine_aval/maitre.gpkg`, `build/apercus/seine_aval/`, le jeu `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\ign_lidar_hd_seine_aval_maitre\`.
- Scripts : `scratchpad\seine_aval_squelette\` (corrections.py, ouvrages.py, pied.py, vue.py, relecture.py, preuve.py).

**1. `squelette.py`** (+22/−9).
- `terre_mer(..., fleuve=None)` : sans `fleuve`, ancien calcul, seulement indenté. Avec, la mer est l'union des surfaces du fleuve et son bord tient lieu de trait de côte.
- `dessiner` lit `[squelette].fleuve` (relations 4107891 et 12043191) et appelle `base_terre.surfaces` en import tardif.
- **Preuve** dans une copie jetable : `squelette --ecraser` sur 5 zones fines et `base_terre` sur 37 fenêtres de base, avant et après. 42/42 maîtres aux mêmes SHA-256 (`preuve\resultats.json`). Cellules non refaites.

**2. Mosaïque.**
- `telecharger_lidar seine_aval` dans `ign_lidar_hd_seine_aval_maitre` : **4 fichiers, 228 148 800 octets**, EPSG:4326. Les dalles Lambert-93 ne sont pas touchées.
- 6 380 × 4 470 mailles de 1 m, 0 % sans donnée dans le contour et les terres + 100 m.
- Couture des deux bandes : MNT 1 mm en médiane, 0,14 m au plus ; MNS 8 mm en médiane, 28 m au plus (bords de bâti).
- Registre : seule la ligne du jeu change (empreinte 0f0c5aa2…), mise en fin de fichier. Le contrôle final de l'outil échoue sur 7 dossiers qui ne sont pas les miens : aism_r0110, emodnet_bathymetrie_angleterre_est, emodnet_bathymetrie_wight, ign_rge_alti_rouen_25m, osm_geofabrik_east_sussex, osm_geofabrik_isle_of_wight, osm_geofabrik_west_sussex.

**3. Squelette** : 17 corrections, toutes `ecart`, et 32 ouvrages (RPJ-SLCONS-0101 à 0132). 84 identifiants.
- Méthodes : rive naturelle à la PM du coefficient 95 du LiDAR. Pied des perrés et enrochements relevé à la texture de la BD ORTHO à 20 cm (profils tous les 5 m, stations devant un navire ou un ouvrage écartées). Une cote de crête par rive.
- Longueurs : côte naturelle ≈ 7,6 km ; enrochement (8) 4,6 km ; perré (9) 3,1 km ; quai (6) 0,9 km.
- **S06**
  - Quai Roll : 3 alignements sur l'arête LiDAR, coudes à 631 775 / 472 174 et 631 902 / 472 234 ; 4,85 m mesuré.
  - Pont et plate-forme roulière (4,70), appontement de 167 m (6,80) et sa passerelle (6,65).
  - Passerelle aval relevée (5,35). Ducs-d'Albe relevés sur la BD ORTHO : 631 427 / 471 952 (bout de la passerelle), 631 466,5 / 471 981,5, 631 387 / 471 922,5.
- **S07** : perré, pied à 8 m du jet OSM en crête (4,00) ; 9 passerelles et têtes de convoyeur, de 3,10 à 5,50 ; convoyeur Est à 14,60 (MNS).
- **S08** : enrochement (4,55). L'« appontement de 45 m » est une passerelle vers une barge amarrée (4,60 ESTIME).
- **S09**
  - Cales CATSLC 12 : rive gauche (0131), tête 2,75 ; rive droite (0132), tête 3,75.
  - Quai de Seine (5,35) ; perrés de la promenade et du Quai Bernard Picoult (4,35).
  - Le feu est sur un ponton flottant : sa passerelle seule (4,45), le ponton à l'étape 6.
- **S10 à S14**
  - Enrochement, pied à 11 m (4,55) ; de la cale en amont de S08 à PJ2M, premier jet OSM gardé (4,70).
  - PJ2M en surface (4,70), S11 (4,70), S12 (4,75), PJ 40 CATSLC 16 en surface (4,50), S14 (3,40 à 4,15).
- Ducs-d'Albe reliés par une passerelle : SHOM 633 466 / 472 386 et 633 175 / 472 434, plus les ducs de la BD ORTHO au bout des passerelles de S07 et de la passerelle aval. 2 ducs de PJ2M et 1 de S11 sont à 7 à 9 m d'un appontement. Les 22 autres sont isolés.

**4. Contrôles** (`squelette seine_aval`, code 0, deux passes, maître 9cd0e113…).
- Sommets partagés ; contour tout COALNE ou SLCONS ; 2 cales ; 16 cotes du maître et de la fiche concordantes (4,00 à 5,35).
- 0 centre de maille de 5 m sur un côté du contour.
- **Sous la PM du coefficient 95** : RPJ-SLCONS-0109 (passerelle Est de S07, 3,10, ESTIME) et RPJ-SLCONS-0131 (cale de la rive gauche, 2,75 ; les cales sont hors de la liste de l'outil).
- **Aperçus** : `D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\apercus\seine_aval\relecture\` (ensemble, s06 à s14_s15, coupes, bord de tuile ; couleurs par classe et catégorie, cotes écrites). Ceux de l'outil sont dans le dossier parent.

**Douteux, non vérifié**
- **Têtes des cales** : posées sur le trait OSM, soit à mi-rampe. Rupture de pente 20 m en arrière (5,8 m) à gauche, 4,4 m à droite. À reprendre : contour autour de la cale, comme à Antifer.
- Pied relevé à la texture : crochets de 2 à 5 m. Pied non relevé de la cale amont de S08 à PJ2M, à l'aval de Radicatel et derrière la plate-forme roulière.
- Perré ou enrochement choisis à la vue. Une seule cote par rive.
- La rive gauche est classée naturelle sur 2 vues seulement des 8 bandes.
- Plate-forme roulière fixe : ESTIME.
- Convoyeur Est entré en CATSLC 4, à 14,60 m.
- 4 passerelles fines en ESTIME.
- Ruisseau : îlots de 0,02 ha et marais sous la PM du coefficient 95 passé en eau dans sa boîte. Morceaux de côte naturelle de 3 à 13 m.
- `ajouter` n'écrit pas `OBJNAM` : PJ2M et PJ 40 sont nommés dans `quoi`.
- Aucune carte du SHOM consultée. Aucune tuile de 15 de plus à demander.

**À porter dans `docs/30_monde.md`** : la clé `[squelette].fleuve` ; un extrait LiDAR EPSG:4326 dans un dossier à part quand le jeu est en Lambert-93 ; la cote de crête donnée par correction ; le pied relevé à la texture avec les ouvrages écartés ; les cales dans la liste « sous la PM du coefficient 95 » ; `OBJNAM` des ouvrages ; `fonds` à étendre à `fleuve` (étape 4).

## Reprise (26/11/2026, deux points de l'orchestrateur)

**Cales du bac (S09)** : le contour terre fait maintenant le tour de chaque cale, comme à Antifer. Tête à la rupture de pente lue sur une grille de 5 m du MNT LiDAR. Ouvrages marqués `ecart`, avec leur motif.
- **Rive gauche (RPJ-SLCONS-0131).** Rampe d'environ 10 %, de 635 081 à 635 107. La place est à +5,7 m en arrière.
  - Tête : de 635 088,3 / 470 503,5 à 635 081 / 470 520,5, soit 15 à 20 m en arrière du trait OSM. Son bout Sud est mené à 1 m en dedans de la limite du maître, qui suit l'axe de la route.
  - Le contour passe par quatre sommets dans la ligne du Quai de Seine.
  - Le radier en eau relevé sur la BD ORTHO est gardé, à 0,5 m de la rive.
  - Haut **+4,85**, bas visible +2,40 (avant : 2,75).
- **Rive droite (RPJ-SLCONS-0132).** Le bord Nord-Est de l'encoche OSM est porté de 3 m vers le Nord-Est, à la rupture de pente : rampe à +4,0 au bord OSM, route à +4,3. Correction neuve « tour de la cale ». Haut **+4,05**, bas visible +2,30 (avant : 3,75).

**Rive gauche** : j'ai regardé les 6 vues qui manquaient (rg1, rg3 et rg4, refaites au bord de la rive en g3 et g4, puis rg7 et rg8, refaites en g7 et g8).
- Côte naturelle confirmée partout, sauf un tronçon de 500 m. De 633 440 à 633 940, une bande de blocs clairs de 2 à 3 m borde le chemin de rive.
- Ce tronçon devient un **perré** (correction neuve, CATSLC 9, cote de crête +4,55). Son pied est relevé à la texture : 4,8 m en médiane au large du trait à la PM du coefficient 95.

**Contrôles** (`squelette seine_aval`, code 0, deux passes, maître ad6d502c…) :
- tous `ok`, dont « 2 cales : hors des terres et accolées au contour terre » et les sommets partagés ;
- 20 cotes concordantes, de 4,00 à 5,40 ;
- sous la PM du coefficient 95 : RPJ-SLCONS-0109 seul (les cales sont maintenant au-dessus) ;
- 19 corrections, 32 ouvrages, 94 identifiants.

**Aperçus refaits** dans `build\apercus\seine_aval\relecture\` : tous, dont `s09.png`, `ensemble.png` et `rg_perre.png`. `rg_perre` est une vue neuve, ajoutée à `[apercus]`.

**Ce qui reste**
- Le pied du radier sous l'eau du vol n'est pas relevé (bas inconnu sous +2,2).
- Le perré de la rive gauche est un ouvrage choisi à la vue, et son raccord amont laisse un petit tronçon de 10 m.

## Références
**Documents utilisés** : `.claude/taches/monde_seine_aval_squelette.md`, `monde_voies_regles.md` ; journaux `monde_seine_aval_fiche_sources`, `monde_antifer_squelette`, `monde_antifer_cale`, `monde_fusion_seine`, `monde_antifer_controle_fusion` ; `docs/30_monde.md` § 7.6.3, 7.8.1 ; `config/zones/antifer.toml`, `seine_estuaire.toml`, `config/region_manche.toml` ; IGN LiDAR HD, BD ORTHO 20 cm ; OSM (02/11/2026) ; SHOM Balisage.
**Documents utiles** : carte SHOM 7419 ; OHI S-57 éd. 3.1 (CATSLC) ; HAROPA, postes de Radicatel et de Port-Jérôme.
