<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_fiche_sources (agent monde_s57) -->
# Seine aval : fiche du maître et sources (agent monde_s57, 25/11/2026)
Copie `chantiers\seine_aval`, rien commité. Créé `config/zones/seine_aval.toml` ; modifiés `outils/monde_socle/telecharger.py` (2 lignes), `sources/registre.csv` (1 ligne en fin). Scripts, mesures, aperçus : `scratchpad\seine_aval_fiche\` (`contour.py`, `controle.py`, `niveaux.py`, `couture.py`, `couverture.py`, `planche_sommets.png`, `v_contour.png`, `postes\*.png`).

**1. Fiche.** Code **RPJ** (libre : ni code, ni fin d'un code de 4 lettres, que la recette prend aussi, `[A-Z]{3}-` sans ancrage ; `grep -h '^code' config/zones/*.toml | sort | uniq -d` vide). Cellules **XX5RADPJ**, **XX4RPAPP**, éd. 1 (SAVAL est pris). Rectangle x 631–638, y 468–473 km (1 400 × 1 000 mailles de 5 m) ; coins 49,44807 N 0,47361 E / 49,49146 N 0,57188 E.
- Contour : 105 sommets, 18,19 km (1 883 m en eau), 511,6 ha (eau 378,5, terre 133,1). Coupes normales à l'axe à 19,42 km (300 m sous une passerelle à deux ducs-d'Albe absente d'OSM et du SHOM, 631 425 / 471 930 ; 212 m au-dessus du dernier pieu de Tancarville) et 26,84 km (300 m au-dessus de l'évitage). Bande de 100 m derrière la rive ; terminal Roll + 25 m ; parc de granulats entier ; Quillebeuf sur l'axe des routes de rive ; Port-Jérôme 25 m derrière la route de rive et le halage. Bâti coupé : aucun (2,1 m au plus près) ; appontements, cales, ligne du bac dedans ; évitage dedans ; 0 centre de maille de 5 m sur un côté.
- Trois passages d'eau : les deux coupes et 790 m le long du bord Sud de 15/16431/11185 (non listée), entre S07 et S08 ; l'embouchure de la Rivière du Commerce y est coupée.
- **Sortie des tuiles** : 15/16429/11184, bande de 10 m sur 250 m au Nord du parc de granulats (le parc réel dépasse le bord de la tuile et le polygone OSM ; clôture à y = 472 660). Le reste dans les tuiles listées (1 m en dedans).
- Fenêtres de base touchées : `base` (159 ha, S06 à 0,4854° E) et `base_seine_aval` (352 ha).
- Niveaux au site 49,4784 N 0,5245 E (axe, abscisse 23,13 km, au droit de S08) : **zh −4,99, pm95 3,16** ; dans le contour ZH −4,991 partout, PM95 3,142 à 3,173. Écart à seine_estuaire : ZH −0,20 m, PM95 +0,01 ; aux bases : 0 au site. Aucun site RAM en amont de Honfleur : **nm_ign69 0,59** (niveau de base_seine_aval au site ; 0,588–0,601 sur la limite à terre ; base, à l'Ouest de 0,5° E : 0,556–0,561, écart 3 cm) ; zh_carte −4,97 (−4,379 − 0,59 ; 2,2 cm au-dessus du ZH du monde). **pbma_nm absent** : exigé par `fonds` pour HOMONIM aux PBMA.
- Lecture de la fiche, `fonds.Grille` (1000 × 1400), `gabarit.scr`, surfaces au site, `tuiles_du_contour` : passent.

**2. Téléchargement.** 3 dalles BD ORTHO 20 cm (`ign_bd_ortho/seine_aval`, jeu `ign_bd_ortho_seine_aval_pj`), 1,25 Mo, 0 % de noir. Elles sont **hors du contour** (629 à 1 164 m en amont de la coupe) : inutiles à ce maître, complément du couloir. Ligne du registre écrite à la main avec l'empreinte calculée par `registre.empreinte` : `python -m outils.monde_socle.registre` **non lancé** (il relit tous les jeux, plusieurs Go : plage de calme).

**3. Contrôles** (par présence de dalles et par points, plage de calme). Couverture contour / terres / eau : LiDAR HD MNT et MNS, BD ORTHO 20 cm, BD TOPO, RGE ALTI du décor, BD ORTHO 1 m, OSM : 100 % ; RGE ALTI 5 m Seine aval 48 / 44 / 50 % (l'Ouest est dans `ign_rge_alti/baie_de_seine`). Mosaïque LiDAR : **non faite** (plage de calme ; et `squelette.mosaique` ne lit pas ces dalles Lambert-93 sans `source.toml`). Écart LiDAR − base (m NM, ±50 m de la limite à terre, 10 m) : `base` médiane +0,02, |écart| 0,09, 95 % 0,75, max +14,4 (digue à la coupe aval) ; `base_seine_aval` +0,11, 0,23, 3,9, max +18,2 (raffinerie). Aucun point sans LiDAR (8 155).

**4. Dalles d'angle** : aucune ; terres du contour + 100 m couvertes par les dalles présentes (LiDAR MNT, MNS, BD ORTHO). Sans-donnée intérieur aux dalles non mesuré.

**5. Relevé pour le squelette** (aperçus `postes\S06.png` à `S14_S15.png`). OSM n'a **aucun natural=coastline** ici : `squelette.terre_mer` s'arrête ; la rive n'est que le bord de la surface OSM relation/4107891, sans man_made=quay.
- S06 : quai en deux parties avec décrochement vers 631 830 / 472 200, plate-forme roulière reliée par un pont (contour d'eau OSM seulement, pas de pier), appontement de 167 m (OSM 764623541) présent ; passerelle et 2 ducs-d'Albe aval absents d'OSM et du SHOM.
- S07 : 8 ducs-d'Albe (SHOM ; 4 dans OSM) ; passerelles et convoyeurs vers eux (footways OSM 764641354…362, structures BD TOPO), pas de pier ; rive en perré.
- S08 : appontement 45 m (OSM 686457288), 2 ducs-d'Albe SHOM ; cale OSM 776724948 en amont ; rive en perré.
- S09 bac : cales RG (OSM 498912467, 501020970, 501020971), RD (24586955), ligne 501020973 ; petite jetée à feu RG (SHOM BCNLAT FR000003932300001) absente d'OSM ; cale 12559011176 (nœud) ; Quillebeuf : quai maçonné le long du Quai de Seine, non tracé dans OSM.
- S10–S14 : appontements OSM 135913530, 776973293, 776976002, 1248868066 (PJ 40), 776976005, 776976008 et leurs passerelles (footways) ; 18 ducs-d'Albe SHOM ; rive en enrochement le long du halage.
- S15 : évitage, aucun ouvrage.

**6. Diff de `telecharger.py`** : `SEINE_AVAL = [...]` (liste de la fiche) sous `ANTIFER`, et la ligne `ign_bd_ortho_seine_aval_pj` sous celle d'Antifer. Sortie sans argument : une ligne de plus, « ign_bd_ortho_seine_aval_pj présent (3/3) » ; « contrôles passés » avant et après.

**Douteux / non fait** : contour en zigzag à Port-Jérôme (≈35 sommets autour du bâti de la ZA et de la raffinerie pris entier ; l'essai de les laisser dehors donnait 211 sommets et du bâti coupé) ; coteau de la rive gauche (20 à 43 m IGN69) dans la bande ; nm_ign69 ESTIME, sans site RAM ; pbma_nm absent ; [eau] au format de base_seine_aval, non lu par un outil de zone fine ; `registre` complet et mosaïque LiDAR non faits (plage de calme) ; usage réel de S08 et de la passerelle aval inconnu ; aucune carte du SHOM.

**À porter dans `docs/30_monde.md`** : zone `seine_aval`, code RPJ, cellules RADPJ/RPAPP, rang 102 ; zéro du maître (−4,99 / 3,16, nm 0,59 ESTIME) ; sortie de 15/16429/11184 (à lister ou refuser) et passage le long de 15/16431/11185 ; outils à changer avant l'étape 3 : `terre_mer` sans trait de côte, `mosaique` sur dalles Lambert-93, `fonds` sans pbma_nm.

## Reprise du contour (25/11/2026, décision de l'orchestrateur général)
- Tuiles 15/16429/11184 et 15/16431/11185 ajoutées au contour admis. Mêmes règles qu'avant : bande de 100 m, terre-pleins entiers, retenues, bâti pris entier, 1 m en dedans des tuiles, simplification à 20 m. L'encoche a disparu : la rive droite entre S07 et S08 est au maître. **119 sommets, 529,5 ha (eau 387,8, terre 141,7), 18 077 m, dont 1 089 m en eau** : les deux coupes seulement, 4 passages de rive.
- Contrôles passés :
  - aucun bâti coupé (2,1 m au plus près), aucun appontement ni cale coupé, évitage dedans, 72 marques SHOM dedans ;
  - 0 centre de maille de 5 m sur un côté ;
  - tuiles du contour toutes listées.
- Reste coupée l'embouchure de la Rivière du Commerce, au bord de 15/16432/11185, non listée. Les sommets 26 à 41 en tiennent le bord dans le bois.
- `v_contour.png` et `planche_sommets.png` refaits, motifs et vues BD ORTHO des 119 sommets réécrits dans la fiche. La fiche note l'écart de nm_ign69 (0,59 contre 0,556–0,561 de `base`, environ 3 cm), valeur non ajustée.
- `config/monde.toml` :
  - `seine_aval = 102` en fin de `[maitres]` ;
  - `"seine_aval"` en fin de `maitres` de `embouchure_seine` ;
  - 16429/11184 et 16431/11185 à leur rang de tri dans `tuiles_15` ;
  - **ajout nécessaire : 13/4107/2795 dans `tuiles_13`**. C'est l'anneau de 16429/11184 : `--controle` s'arrêtait sur 11/1026/698 à côté de 15/16429/11184. 4107/2796 et 4108/2796 y étaient déjà, et il ne manque aucune tuile de 11.
  - Chaque ajout porte le commentaire daté. `python -m outils.monde_3d.pyramide --monde --controle` passe (code 0), et la fiche se charge (`Grille`, `lire_monde`, rang 102).
- `squelette.py` non touché ; aucun calcul lourd.

## Références
**Documents utilisés** : `.claude/taches/monde_seine_aval_fiche_sources.md`, `monde_voies_regles.md`, `monde_antifer_fiche_sources.md` et les journaux `monde_antifer_fiche_sources`, `monde_antifer_niveaux`, `monde_seine_quais_inventaire` (+ `.json`) ; `.claude/agents/monde_s57.md` ; `docs/30_monde.md` § 7.3, 7.4, 7.5, 7.6.3, 7.8.1, questions 46, 47, 55, 58, 59 ; `config/monde.toml`, `config/zones/{antifer,seine_estuaire,base_seine_aval,base,havre_bassins}.toml` ; outils `fonds`, `squelette`, `pyramide`, `base_fonds`, `telecharger`, `registre`, `recette` ; sources : OSM (Overpass baie de Seine, Geofabrik 02/11/2026, axe de la Seine), IGN (LiDAR HD, BD ORTHO 20 cm et 1 m, BD TOPO, RGE ALTI), SHOM (Balisage, Réglementation, RAM 2025), maree/.
**Documents utiles** : carte SHOM 7419 ; HAROPA, postes de Radicatel et de Port-Jérôme ; NGA Pub 191 (Seine).
