<!-- ETDEL © 2026 — agent monde_s57 -->
# Raccord des branches de Monde dans `chantier/3D` : inventaire (lecture seule, 17/11/2026)

Rien modifié : seules écritures, les objets sans référence de `git merge-tree --write-tree` et mes extraits (`git archive`) sous `…\scratchpad\raccord\`. Fond commun des trois branches : 7149c69. `chantier/amers_3d` (6d2ed72) est ancêtre de `chantier/3D` (`git merge-base --is-ancestor`) : rien à raccorder. Depuis 7149c69, 3D touche 19 fichiers, base 25, antifer 10, seine 5 (`git diff --name-only 7149c69 chantier/<b>`).

## 1. Fusions à blanc dans `chantier/3D` : aucun conflit
Commande : `git merge-tree --write-tree --messages --name-only chantier/3D chantier/<b>` (sortie : arbre seul, code 0).
- base : arbre 3803246 ; seul fichier touché des deux côtés `outils/monde_s57/exporteur.py`, fusionné sans conflit (« Auto-merging »).
- antifer : arbre fa261f5 ; idem, `exporteur.py` seul, fusionné sans conflit.
- seine : arbre 77c3db8 ; aucun fichier commun avec 3D.
- Binaires touchés des deux côtés : aucun. `maitres/port_2000/maitre.gpkg` n'est modifié que par 3D ; les autres `.gpkg` et `mnt_maitre.tif` sont des fichiers neufs de leur branche. `sources/registre.csv` n'est pas touché par 3D (base, antifer et seine l'augmentent chacune : § 2).
- `python -I -m compileall` des `outils/` et de `maree/` de chacun des trois arbres fusionnés : passe. Non vérifié : exécution (exporteur, dérivés).

## 2. Fichiers touchés sur deux branches ou plus (les seuls : fonds, releve_carte, derives ne sont touchés que par une branche)
| fichier | branches | conflit | résolution proposée |
|---|---|---|---|
| `outils/monde_s57/exporteur.py` | 3D, base, antifer | aucun (4 combinaisons à blanc) | garder les trois ; relire l'arbre fusionné |
| `outils/monde_s57/squelette.py` | antifer, seine | 2 blocs (docstring l. 36-45 ; `ajouter` l. 563-570) | à la main, voir ci-dessous |
| `outils/monde_socle/telecharger.py` | base, antifer, seine | 1 bloc à chaque fusion après la première (insertion au même endroit, l. 47-53) ; antifer × seine : 2 blocs (l. 47 et l. 89) | garder les deux côtés |
| `sources/registre.csv` | base, antifer, seine | aucun (insertions en des lignes différentes) | garder tout : 61 lignes = 52 + 4 + 3 + 2, aucun doublon de clé dans l'arbre fusionné |
| `outils/monde_s57/navigation.py` | 3D (commité), antifer (non commité) | 7 blocs si Antifer commite sur 7149c69 | prendre le fichier d'Antifer (§ 4) |

Détail par branche (d'après `git diff 7149c69 chantier/<b> -- <fichier>` et les messages de commit) :
- `exporteur.py` 3D : titre de DSID par `titre`/`titre_u4` de la fiche (`ecrire(..., commentaire)`, l. 559 ; facultatif, sans clé la mention seule) ; objet de RETIRES qui porte un équipement reste (`supports`, l. 277 fusionné : le correctif de 6d2ed72) ; contrôle des fonds resserré à 1e-7° (contrôle seul).
- `exporteur.py` base : `POINTS_ARETE` = 10 000, arête plus longue coupée par un nœud connecté ; éclat M_COVR de moins de 10 cm non écrit ; `zh` None accepté (zone sans `[niveaux]`, `surface("ZH")`) ; maître sans objet admis ; avertissement GDAL « organizePolygons » ignoré.
- `exporteur.py` antifer : pas d'objet SOUNDG ni de comptage SOUNDG quand la bande n'a aucune sonde (l. 336, 623). Zones disjointes de celles de base (l. 335-340 contre 336-338 : adjacentes, fusion propre).
- `squelette.py` antifer : clé de fiche `digue = true` (la terre de la zone est une digue, SLCONS_A), cale (surface sans `terre`, `"terre" in o`) dans `ajouter`. Seine : digue en ligne désignée par `voie` (tracé, CATSLC, nom, `watlev`, cote donnée, sans cote ou mesurée au quantile du MNT, QUANTILE_DIGUE), `WATLEV` dans `ajouter`, comparaison avec nan.
  - Bloc 1 (docstring) : garder les deux paragraphes.
  - Bloc 2 (`ajouter`) : garder la condition d'Antifer `if "terre" in o:` et la ligne `| ({"WATLEV": o["watlev"]} if "watlev" in o else {}))` de Seine ; le reste (nan, `x3d_hauteur … if "terre" in o`) s'est fusionné seul. Deux lignes à écrire à la main.
  - Les autres blocs de `dessiner` (digue d'Antifer l. 266-270, 360, 367, 429-432 ; digue en ligne de Seine l. 334-?, 412, 442-445) se sont fusionnés sans conflit mais touchent la même fonction : interaction non vérifiée, à rejouer sur les deux zones.
- `telecharger.py` : base ajoute `COINS_BASE`/`BASE`, deux jeux au tableau, 167 dalles RGE ALTI, et une assertion `len(COINS_BASE) == 167 …` (hors conflit) ; antifer ajoute `ANTIFER` et la ligne `ign_bd_ortho_antifer` ; seine, `SEINE_ESTUAIRE` et `ign_bd_ortho_seine_estuaire`. Les trois ajoutent au même endroit (après `PORT_2000`, l. 46 ; après `ign_bd_ortho_port_2000`) : toujours garder les deux.
- Risque pour les zones validées (Le Havre, Port 2000 : mêmes octets) : la fusion d'`exporteur.py`/`derives.py` de base n'a pas été rejouée ; le message de base annonce « inchangées au bit près » contre 7149c69, pas contre l'édition 3 de 3D. Seul l'écart de `POINTS_ARETE` (arête de plus de 10 000 sommets) ou d'un éclat de moins de 10 cm de M_COVR pourrait changer un octet. `derives.py` de base : `np.where(en_eau, zh - pm95, inf).min()` vaut l'ancienne borne quand `zh`, `pm95` sont des scalaires et qu'il y a de l'eau (lecture du diff). Antifer `fonds.py`/`releve_carte.py` : clés facultatives (Litto3D, `mesure_tranche_ouverte`, bornes, teintes) ; `traits_colores`, `traits_vus`, `chenaux` toujours lus ; non rejoué sur Port 2000. À faire après raccord : exporter Le Havre et Port 2000 et comparer les octets à build/enc.

## 3. Les trois branches ensemble (fusions à blanc deux à deux, puis en chaîne avec `--merge-base=7149c69` sur arbres)
- Deux à deux : base × antifer : conflit `telecharger.py` (1 bloc), `exporteur.py` et `registre.csv` fusionnés (9be3b86). base × seine : `telecharger.py` (1 bloc) (08955b1). antifer × seine : `squelette.py` (2 blocs) et `telecharger.py` (2 blocs) (02b78f6).
- Chaîne, les trois ordres essayés (base→antifer→seine, base→seine→antifer, antifer→seine→base) : mêmes fichiers en conflit, 1 + 3 blocs au plus : `telecharger.py` à chaque fusion après la première, `squelette.py` à la fusion où arrive la seconde de antifer/seine. Les arbres des étapes suivantes sont bâtis sur des arbres à marqueurs ; seule la liste des fichiers est à retenir.
- Ordre proposé : (1) base (le plus gros, touche `exporteur`/`derives` communs ; fusion propre avec 3D) ; (2) antifer (après l'étape § 4) : `telecharger.py` ; (3) seine : `telecharger.py` et `squelette.py`. Alternative équivalente en coût : antifer puis seine puis base.
- Aucun code de zone ni nom de cellule en double entre les fiches des quatre branches et de 3D (BASE/BBES…/ANT/SES contre LHV/PDM/ESS ; cellules SEINE, SESTU, SEAPP, ANTIF, ANAPP : distinctes).

## 4. Travail non commité (`git --no-optional-locks diff HEAD`, copies intactes)
- `chantiers\antifer` (HEAD aceb8f2) : `config/zones/antifer.toml` (+271 lignes : `[navigation]`, `non_repris`, `cotes`, ducs, pontons…), `maitres/antifer/maitre.gpkg` (1 069 056 → 1 089 536 o), `outils/monde_s57/navigation.py` (+161/−45 d'après `--stat`). `mnt_maitre.tif` est suivi et non modifié.
- navigation.py : recouvrement avec 3D **oui, total**. Le fichier d'Antifer est celui de 6d2ed72 (que `chantier/3D` porte tel quel : `cmp` des deux identiques) plus 48 insertions et 16 suppressions propres à Antifer (`rectrc`/`navlne`, `non_repris`, `cotes`, secteur 360° écrit 0°, teinte 5, contrôle `grille.contains`). Contrôles : (a) fusion à trois voies base = 6d2ed72, ours = 3D, theirs = fichier d'Antifer : 0 conflit, résultat = fichier d'Antifer ; (b) base = 7149c69 : 7 blocs en conflit (l. 33, 111, 357, 445, 458, 491, 612 du résultat), qui sont les mêmes hunks de 6d2ed72 touchés des deux côtés. Résolution : prendre le fichier d'Antifer en entier (il contient tout 3D) ; ou, plus propre, fusionner `chantier/3D` dans `chantier/antifer` avant le commit pour que le fond commun soit 6d2ed72.
- Le correctif de trois lignes de `exporteur` de 6d2ed72 est déjà dans `chantier/3D` (`git grep` : exporteur.py:271 `supports = …`) ; il n'est dans aucune des trois branches (`merge-base --is-ancestor 6d2ed72` faux pour base, antifer, seine). Après le raccord Antifer l'aura.
- À commiter avant le raccord : antifer (3 fichiers ci-dessus ; le gel 3 n'est pas validé par ETDEL, journal `monde_antifer.md`, donc commit de travail, pas de repère) ; fusionner 3D dans la branche, ou au moins ne rien jeter.
- `chantiers\seine` (HEAD 49aa222) : `config/zones/seine_estuaire.toml` (+4 139 lignes, `[fonds.carte]` : vues, secteurs, retouches ; 4 996 lignes au total), `maitres/seine_estuaire/maitre.gpkg` (942 080 → 1 982 464 o), `sources/registre.csv` (+2 : `shom_raster_marine_seine_estuaire_1m` et `_5m`), `maitres/seine_estuaire/mnt_maitre.tif` non suivi (8 414 137 o). La fiche n'emploie que des clés de `[fonds.carte]` lues aussi par le `releve_carte.py` de 7149c69 (`chenaux`, `cercles`, `sondes`…) : elle ne dépend pas de la version d'Antifer. Le registre : 2 lignes de plus que le registre fusionné du § 2 (61 → 63, clés `shom_raster_marine_seine_estuaire_*` absentes des autres branches : pas de doublon prévu ; non fusionné à blanc).
- Fins de ligne : `antifer.toml`, `seine_estuaire.toml` et `registre.csv` de Seine sont en CRLF dans la copie (comptage Python : 1 365, 4 996, 56 CRLF) ; `.gitattributes` (`* text=auto eol=lf`) les normalise au commit (git le dit : « CRLF will be replaced by LF »). `navigation.py` est en LF. Pas de risque de conflit, mais relire le premier `git diff` après commit.
- À commiter ou mettre de côté (seine) : tout (3 fichiers + le tif à ajouter) ; l'étape 4 n'est pas validée (journal `monde_seine.md`).

## 5. Fiches et maîtres
- Présents sur une branche et pas sur 3D : base : 12 fiches `config/zones/base*.toml` (base, base_bessin, base_boulogne, base_calais, base_cherbourg, base_dieppe, base_dunkerque, base_fecamp, base_large_barfleur, base_large_cherbourg, base_large_somme, base_somme) et 3 maîtres (`maitres/base/maitre.gpkg` à côté du `.gitkeep` de 3D, `base_bessin`, `base_large_barfleur`) ; antifer : `antifer.toml`, `maitres/antifer/maitre.gpkg` et `mnt_maitre.tif` ; seine : `seine_estuaire.toml`, `maitres/seine_estuaire/maitre.gpkg`. Neuf des douze fiches de base n'ont pas de maître (non produits).
- Modifiés des deux côtés : aucun. Seule `port_2000.toml` (3D : s57 titre/édition 3, bâti, navigation, hors du contour) et son maître changent sur 3D ; les autres branches ne touchent ni `le_havre` ni `port_2000`. Le contour de `port_2000` (limite commune de 6 709 m avec Seine) n'est pas dans les hunks de 3D (hunks l. 183, 955, 1750 de `git diff -U0` ; ligne 183 non lue en détail : non vérifié que ce n'est pas le contour).

## Douteux (non vérifié)
- Octets des cellules du Havre et de Port 2000 après raccord de base et d'antifer : à contrôler par export.
- Interaction des deux digues (`digue = true` d'Antifer, digue en ligne `voie` de Seine) dans `squelette.dessiner`, fusionnée sans conflit.
- Effet sur Antifer et Seine des changements de `terre.py` et `bati.py` de 3D (surtout hors clés facultatives : amers à feu et réservoir sans hauteur) ; Antifer et Seine n'en sont qu'aux étapes avant la terre.
- `maitres/base/.gitkeep` de 3D à côté du `maitre.gpkg` de base : sans conflit, mais le `.gitkeep` devient inutile.

## Références
Documents utilisés : `_SIMU\CLAUDE.md` ; `.claude\agents\monde_s57.md` ; `docs\90_organisation.md` § 14.3 ; `.claude\taches\monde_raccord_inventaire.md` ; journaux `monde_antifer.md` et `monde_seine.md` (fin).
Documents utiles : `docs\30_monde.md` (§ 7.5 pyramide, procédure) ; `.gitattributes` du dépôt Monde.
