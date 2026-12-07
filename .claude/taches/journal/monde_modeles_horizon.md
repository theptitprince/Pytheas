<!-- ETDEL © 2026 — compte rendu de la tâche monde_modeles_horizon (agent monde_3d) -->
**Huit modèles de la ligne d'horizon du Havre, faits de zéro (agent monde_3d, 18/11/2026, chantier 3D).** Aucun commit, aucun téléchargement, rien dans `banque/`, les maîtres ni les fiches. Touchés : `outils/monde_3d/banque_remarquables_neufs.py` (huit modèles dans `MODELES` ; `repere`, `batiere`, `cone`, `peindre`, `blocs`, `modele_blocs` ; contrôle des parts ôtées) et `banque_remarquables_neufs_blender.py` (cadrage, terre-plein arrêté devant la façade). `python -m outils.monde_3d.banque_remarquables_neufs [noms]` écrit tout et ne fait que les planches nommées.
**Méthode** — Emprises : BD TOPO, découpées en blocs (s, q) dans le repère de la façade côté eau. Toits : médianes du MNS du LiDAR HD (`ign_lidar_hd_port_2000`, qui couvre les huit). Bâtières : égout et faîtage sur des bandes de 1 m. Pied : médiane du MNT. Édicules au maximum du MNS (comme le MuMa). Toits colorés d'après la BD ORTHO ; façades dessinées, ESTIME. Limites des blocs lues sur des grilles du MNS à 2 m : ESTIME.
- **Horizon 360°** (`horizon_360_le_havre`, BD TOPO 2336032831 ; CTBUH, 55 m, 18 niveaux) — Tour à 51,60, 54,53 et 57,30 m NM, édicule 58,96 ; socle à 29,14, 22,34, 16,08 et 9,15 ; pied 3,76. 217 triangles, 20 168 o. Aluminium sombre ESTIME.
- **CMA CGM** (`cma_cgm_le_havre`, 64079350 ; OSM way/69986143, ex-Delmas 1998) — Corps 28,17, bout Est 24,61, rive Nord 24,75, édicule 30,80 ; la cour basse est un trou de l'emprise. 134 triangles, 12 308 o.
- **Haropa** (`haropa_le_havre`, 241150334, -315, -305 et l'aile 241150333 ; OSM way/69985787, 38 m) — Lame 42,35, bout Est 38,60, édicule 43,64, aile 11,96. 127 triangles, 13 952 o.
- **Docks Vauban** (`docks_vauban`, 241138347 ; Wikipédia : brique, ardoise, verre) — Trois pavillons en bâtière le long du quai (égouts 18,3 à 18,5 ; faîtes 22,7 à 23,9). Halle 14,9/17,5, nef 15,9/20,0, aile Nord 14,4/19,5 ; sheds à plat 15,83, dock Nord 13,20. 295 triangles, 25 232 o.
- **Cathédrale** (`cathedrale_notre_dame_le_havre`, nef 239669061 et tour 239669060 ; Wikipédia) — Vaisseau 19,23/24,45, collatéraux 13,48, croisée 17,34, chevet 9,05. Tour : murs 28,6, croupe 34,5, flèche 39,55. Origine sur la tour, contours simplifiés à 0,25 m. 970 triangles, 68 104 o : le plus lourd, à cause des contreforts.
- **Cloche des Dockers** (`cloche_des_dockers`, 338716802) — Prisme jusqu'à 27,58 (10e centile du MNS, ESTIME), pointe à 32,24. Un seul objet au MNS, dessus clair à la BD ORTHO (195, 196, 190), pas de végétation ; couleur unie ESTIME. 60 triangles, 6 880 o.
- **Terminal croisières** (`terminal_croisieres_le_havre`, 241150306 et 241150318) — Hangars 13,26 et 14,68 ; dix lanterneaux tous les 12 m, faîtage 16,16 (90e centile). 269 triangles, 25 016 o.
- **Siemens Gamesa** (`siemens_gamesa_le_havre`, 2275765093 et 2275765092) — Halle 23,35, haute halle 33,17 à rive Nord de 34,20, halle Ouest 26,17/21,61. 183 triangles, 15 576 o.
**Sautés** : aucun. Les 74 modèles posés par les maîtres `le_havre` et `port_2000`, projetés en plan, ne recouvrent aucune des huit emprises ; le même test retrouve bien MuMa et ENSM. `tour_cma_cgm` de la bibliothèque est à Marseille ; `decor_terminal_grande_bretagne` est la tour de la passerelle ferry.
**Contrôles** (sortie réelle, code 0) — Pied au MNT à 0,1 m près. Écart médian au MNS par bloc : 0,9 m au plus (édicules, aile Nord de Vauban). Sommet : 0,0 à −0,48 m. Hausdorff du plan à la BD TOPO : 0,0 à 1,26 m ; ce qui touche le sol : 0,0 à 0,25 m. Nœuds et bornes vérifiés. Deux passes aux mêmes octets (`horizon_360_le_havre.glb` 471364a666b5, `catalogue_ajouts.json` ed8fa614ed55). MuMa et ENSM identiques au bit à la sortie de l'outil avant mes changements (`.glb` e9d82a957386 et 524005acfb4c, `.json` 742427315e3a et 38993f5531e7) ; leurs planches ne sont pas refaites.
**MuMa et ENSM sur le disque** — Leurs `.json` du 17/11 différaient déjà d'une ligne, réécrite par ce lancement : `ign69_m` arrondi à 3 décimales (code commité, `HEAD`) contre 2.
**Exclusions dans les fiches** (`controles.emprise_hors`, `sommet_hors`), chacune vérifiée au sol (MNS médian à moins de 2 m du pied) ; les seuils ne sont pas touchés.
- Vauban : 742 m², deux passages et la pointe Est ; médiane 4,46 m NM.
- Croisières : 1 188 m², bout Est du grand hangar ; médiane 5,08 m, 90e centile 15,25 (une bande haute non identifiée).
- Croisières : un mât de 21,5 m sur le petit hangar, hors de la recherche du sommet.
- Sans elles, leur Hausdorff vaudrait 24,0 et 19,3 m.
**Planches** — `D:\CLAUDE_CODE\_SIMU\captures\monde_modeles_horizon\` : cinq vues par modèle, dont `<nom>_vue_eau_*m_oeil20m_75deg.png` (300 m ; 700 m pour Siemens). Les huit vues de dessus regardées : modèle dans le contour de la BD TOPO, hors exclusions.
**Choix faits seul** — Haropa : aile et 241150305 inclus ; façade Sud vers l'avant-port, alors que l'eau la plus proche est au Nord-Est (58 m). Vauban : 241138347 seul, les six autres docks restent au bâti collé. Cathédrale : origine à la tour (question 13). Croisières : le terminal neuf en chantier (2501517266) n'est pas fait. Cloche : façade au 24°, le pan le plus proche du Nord qui passe le contrôle du grand axe.
**Douteux**
- Façades toutes ESTIME : les textes lus en disent peu, et je n'ai regardé ni photo ni Google Earth (pas de fenêtre à ouvrir).
- Cloche : OSM donne 15 m, la BD TOPO 25,8 m NM, le MNS 32,2 m ; le contour d'OSM est décalé de 4 m.
- Sommet de Vauban jugé contre le MNS du bâtiment voisin de 24 m, au bord Est.
- Siemens : les annexes Nord (14 m) sont prises dans le bloc de 23 m.
- Sheds pris à plat. Rien n'est posé au monde ni vu dans Godot.
**Références** — Utilisés :
- `docs/30_monde.md` § 7.9.3 ; journaux `monde_muma_ensm_modeles.md` et `monde_front_de_mer_etude.md`.
- IGN BD TOPO, LiDAR HD, BD ORTHO (Licence Ouverte 2.0) ; OSM, baie de Seine (ODbL).
- Wikipédia, « Cathédrale Notre-Dame du Havre » et « Docks Vauban » ; CTBUH, « Horizon 360 » ; office de tourisme du Havre.

Utiles : Khronos, glTF 2.0 ; OHI S-57 éd. 3.1.
