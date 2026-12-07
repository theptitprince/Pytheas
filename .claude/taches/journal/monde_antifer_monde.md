<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_monde (agent monde_3d) -->
# Antifer dans le monde `manche` : arrêt avant l'écriture de la fiche du monde (agent monde_3d, 23/11/2026)

Copie `chantiers\antifer`, tête `66505a3`. Rien n'est commité et aucun repère n'est posé. Maître et MNT d'Antifer ne sont pas touchés, `build\monde` non plus. **`config/monde.toml` n'est pas modifié** : la tâche s'arrête au point 1, pour le motif ci-dessous. Les points 2 (mentions) et 7 (planche seule) sont faits.

## Motif de l'arrêt : zone unique, PM95 et ZH différents
La décision de l'orchestrateur repose sur une prémisse : une zone unique éviterait de changer les outils communs. Elle ne tient pas. Les outils exigent un même ZH et une même PM95 pour tous les maîtres d'une zone :
- Antifer : `zh = -4.56`, `pm95 = 3.24`, `nm_ign69 = 0.46` ;
- le_havre, port_2000 et seine_estuaire : `-4.79`, `3.15`, `0.585`.

Essai en mémoire (la zone `embouchure_seine` avec `antifer` en plus, rien d'écrit) : `grilles.preparer` et `monde.preparer` s'arrêtent tous deux à la même assertion, « PM du coefficient 95 différente d'un maître à l'autre : {3.24, 3.15} » (`grilles.py:89`). Derrière elle, deux autres assertions attendent :
- `monde.py:118`, un seul ZH ;
- `monde.py:551`, une seule PM95 pour le bâti et les placements.

Pour lever ces assertions, il faudrait changer :
- `grilles.py` : `S["pm95_32"]` dans `_agreger`, la seconde écriture de contrôle (l. 453) et la toile (l. 217) ;
- `monde.py` : `S["zh"]` sert à la coupe des matériaux de `terrain.glb` dans Blender (`construire_blender.terrain`, `bisect_plane` au ZH) et au test « tuile d'eau » ;
- `outils/monde_3d/bati.py` : `construire(…, pm95, …)` prend une PM95 scalaire, et le faîtage vaut HEIGHT + pm95 (l. 351) ;
- `outils/monde_3d/visibilite.py` : `distances(…, pm95)`, de même.

Deux de ces outils, `bati.py` et `visibilite.py`, ne sont pas dans la liste des outils communs que la tâche permet de changer. Il faudrait aussi inventer une règle : quel ZH coupe le terrain d'une tuile qui mêle plusieurs maîtres (9/256/174, 11/1024/697). Je me suis donc arrêté, comme le point 6 le prévoit.

Si l'on gardait la PM95 du Havre pour Antifer, le bâti d'Antifer serait 9 cm trop bas. La coupe Blender serait 23 cm sous son ZH.

**Choix à trancher (orchestrateur ou ETDEL)** :
- (a) Zone unique : faire porter la PM95 et le ZH par la maille ou par l'objet (valeur du maître de la maille ou de l'objet) dans `grilles.py`, `monde.py`, `bati.py` et `visibilite.py`. Il faut aussi une règle pour la coupe au ZH des tuiles mêlées : par exemple le ZH du maître le plus ancien de la tuile, ou la surface `maree/ZH` au nœud. Les tuiles existantes restent aux mêmes octets, puisque les trois maîtres actuels ont les mêmes valeurs.
- (b) Une `[[zones]] antifer` séparée : ZH et PM95 sont alors propres à la zone. Mais il faut lever `HORS = "le_havre"` (`monde.py:92`, `:138`), et décider à qui reviennent les tuiles partagées 11/1024/697, 1024/698, 1025/697, 1025/698 et 9/256/174 (`listees`, `monde.py:1299` ; `indexer`).

## 1. Liste des tuiles (calcul à blanc, non écrite)
Calcul : `pyramide.zone_fine([contour antifer])`. Les règles de zone fine ne posent pas de comblement : il n'y a pas de règle de comblement dans `pyramide.py`, et aucun trou n'apparaît dans les rangées.
- **15 (44)** : `y11158: 16392-16393 ; y11159: 16391-16399 ; y11160: 16390-16399 ; y11161: 16390-16399 ; y11162: 16392-16398 ; y11163: 16393-16398`.
  - Toutes touchent le contour.
  - Le plan d'eau, le port de service et le cercle d'évitage sont dans le contour, donc au 15 en entier.
- **13 (10)** : `y2789: 4097-4100 ; y2790: 4097-4100 ; y2791: 4098-4099`. C'est l'anneau au plus juste.
  - Le chenal dragué ANT-DRGARE-0001 dépasse le contour vers le Nord-Ouest (66,5 ha hors du maître). Ses tuiles de 13 sont déjà toutes dans l'anneau : la liste avec `contours_13 = [chenal]` est identique.
- **11 (4)** : 1024/697, 1025/697, 1024/698, 1025/698. **9 (1)** : 256/174. Toutes sont déjà listées dans `embouchure_seine` : rien à ajouter aux listes 11 et 9.
- **Constat** : aucune tuile existante ne change d'appartenance ni de niveau. Il n'y a aucune tuile commune au 15 ni au 13. L'écart d'environ 16 km vers Le Havre n'est pas comblé : les rangées 2792 et 2793 du 13 restent au 11.
- Règle 2 sur l'union : `controle_ecart` vide, porteurs présents. L'union donnerait 212 / 61 / 35 / 7. L'en-tête de la fiche dit encore 164 / 50, alors qu'elle compte déjà 168 / 51 ; c'est un écart de commentaire hors Antifer.
- Planche : `D:\CLAUDE_CODE\_SIMU\captures\antifer\monde\tuiles.png`, en deux panneaux.
  - Gauche : les 44 tuiles de 15 numérotées x/y et l'anneau de 13, sur la carte recalée, avec le contour et les fonds dragués.
  - Droite : la place d'Antifer dans l'embouchure, et les tuiles de 11 et de 9 déjà listées.
- **`pyramide --controle`** : `_controle()` passe. Dans `_controle_monde`, seule l'assertion de la ligne 312 échoue (ordre des rangs 1 à 12, 20, 21, 22, 13, 14). Rejoué sans elle (`scratchpad\antifer\controle_sans_312.py`), tout le reste passe : sur la fiche actuelle (168, 51, 35, 7), et avec Antifer ajouté en mémoire (212, 61, 35, 7).

Lignes prévues pour `config/monde.toml`, non écrites (diff vide) :
- `antifer = 100` en fin de `[maitres]` ;
- `"antifer"` en fin de `maitres` ;
- les 44 tuiles de 15 et les 10 de 13 en fin de liste, avec le commentaire daté du 22/11/2026.

## 2. Mentions (fait)
Ajout de la table `[mentions]` en fin de `config/zones/antifer.toml`. Ce sont 30 lignes, en CRLF comme le reste du fichier ; seule modification de la fiche.
- **`registre`** : osm_extrait_baie_de_seine, ign_lidar_hd_antifer, ign_lidar_hd_antifer_rectangle, ign_lidar_hd_amers, ign_bd_ortho_antifer, ign_decor_baie_de_seine, shom_homonim_atlantique, shom_balisage, shom_epaves, shom_reglementation, shom_ram, copernicus_maree, msi_nga_pub114, msi_nga_pub191.
  - Chacun avec ce qu'il donne, relevé sur `[sources]` et sur les SORIND du maître (inventaire lu dans le gpkg).
  - Pas de Litto3D.
  - Pas de `osm_geofabrik` : il n'y a pas d'`[habillage]`, comme pour seine_estuaire.
- **`autres`** : la carte de la collection d'ETDEL (non diffusée) et la bibliothèque 3D d'ETDEL (non diffusée).
- Contrôle : tous les jeux sont au registre ; `paquet._dossiers_sans_jeu("antifer")` est vide ; `mentions_monde` s'écrit.
- Carte de la collection : ses valeurs lues (fonds, DRGARE, mentions) sont au maître et dans les cellules, comme au Havre. Les tables `carte_*` ne sont pas exportées, et ni `build\monde` ni l'ENC_ROOT ne contiennent son image ni un fichier qui en vienne.
  - XX5ANTIF et XX4ANAPP portent son nom dans des SORIND (« … la collection d'ETDEL (03-LaH… », « carte du SHOM d'ETDEL, NGA Pub … »). C'est une attribution, comme « SHOM, carte marine raster » dans XX5LEHAV.
  - Ces cellules sont internes, jamais publiées. C'est admis selon ma lecture du § 7.4, à confirmer.

## 3 à 6. Non faits (arrêt)
- Pas de monde, pas de version neuve. La version reste 1c1ef0a3d43e, 14 cellules.
- Aucune tuile n'a changé : `build\monde` est intact.
- Référence gardée : `scratchpad\antifer\ref_monde\` (copie entière) et `ref_sha256.txt` (800 fichiers).
- Doublons base / antifer (étape 8, `recette.doublons` sur base, base_fecamp et antifer) : **aucun**. Les maîtres `base` et `base_fecamp` n'ont aujourd'hui que des LNDARE_A et COALNE_L (base : 7 et 91 objets ; base_fecamp : 1 et 5) : ni balisage, ni feux, ni amers.
  - Près d'Antifer (2 km autour du rectangle), la base n'a que 1 LNDARE_A et 5 COALNE_L, qui ne se bâtissent pas en objets 3D.
  - L'hypothèse de la tâche (feux de l'alignement, phare et bouées dans la base) ne tient pas à ce jour.
- Recette et preuve : non lancées, faute de monde avec Antifer.
- Outils communs : aucun changé.

## 7. Vues
Il n'y a que la planche des tuiles. Pas de vue à hauteur de passerelle : le monde avec Antifer n'existe pas. Le moyen de prise de vue hors de Godot n'a pas été recherché.

## Fichiers
- Modifié : `config/zones/antifer.toml` (+30 lignes, `[mentions]`).
- Non suivis, hors du dépôt : `D:\CLAUDE_CODE\_SIMU\captures\antifer\monde\tuiles.png`.
- Scripts du scratchpad (`scratchpad\antifer\`) :
  - `liste.py` : liste à blanc ;
  - `controle_sans_312.py` ;
  - `doublons.py` ;
  - `planche.py`.
- Autres fichiers du scratchpad : `sorind.py` (inopérant, pas de geopandas : l'inventaire a été fait en ligne de commande), et les références `ref_monde/`, `ref_sha256.txt`, `ref_monde.toml`, `ref_antifer.toml`.

## Références
**Documents utilisés**
- `.claude\taches\monde_antifer_monde.md`, `monde_voies_regles.md`.
- Journal `monde_antifer_controle_fusion.md`.
- `docs/30_monde.md` § 7.4, § 7.5, § 7.8.1, § 7.10.
- `config/monde.toml`, `config/zones/{antifer,le_havre,port_2000,seine_estuaire}.toml`, `sources/registre.csv`.
- `outils/monde_3d/{pyramide,grilles,monde,donnees_moteur}.py`, `outils/monde_s57/paquet.py`, `outils/monde_recette/recette.py`.

**Documents utiles**
- Journaux `monde_antifer_terre.md`, `monde_antifer_gel3.md`, `monde_pyramide_*`.
- `outils/monde_3d/{bati,visibilite,construire_blender}.py`.
