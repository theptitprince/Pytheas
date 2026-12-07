<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_derives_isobathe (agent monde_s57) -->
# Antifer, isobathe au pied de la cale : `derives.py` arrête l'isobathe à la dernière maille qui touche l'eau (agent monde_s57, 24/11/2026)

Copie `chantiers\antifer`, branche `chantier/antifer`, tête 75a4da4. Aucun commit. Seul fichier de code modifié : `outils/monde_s57/derives.py` (maîtres, fiches, recette inchangés). Scripts et copies de référence : `scratchpad\antifer\derives\`.

## Résultat en une ligne
Antifer est corrigé (recette des isobathes : 0 point plus profond que le fond, contre 6) et les 16 autres fenêtres jouées gardent leurs octets **sauf deux** : `le_havre` (cellules XX5LEHAV et XX4LHAPP) et `base_bessin` (XX3BESIN) changent, par un segment d'isobathe chacun, du même défaut. **La tâche s'arrête sur ce point** (consigne du point 3) : ni `le_havre` ni `base_bessin` n'est régénéré dans `build/` ; leurs fichiers y sont restés ceux de la référence. Décision à prendre par l'orchestrateur (voir « Décision attendue »).

## Le diff (`outils/monde_s57/derives.py`, seule la fonction `isobathes` et son appel)
```diff
-def isobathes(fond: np.ndarray, x0: float, y0: float, pas: float) -> np.ndarray:
+def isobathes(fond: np.ndarray, x0: float, y0: float, pas: float, en_eau: np.ndarray) -> np.ndarray:
     """... Un nœud à la
-    cote exacte du niveau compte du côté profond."""
+    cote exacte du niveau compte du côté profond. Une isobathe s'arrête à la dernière maille qui touche l'eau
+    (`en_eau`, nœuds du fond) : aucun segment dans un carré dont les quatre nœuds sont à terre ou sur un ouvrage."""
     lignes, colonnes = fond.shape
+    touche = en_eau[:-1, :-1] | en_eau[:-1, 1:] | en_eau[1:, :-1] | en_eau[1:, 1:]
 ...
-            garde = ~np.isnan(a[..., 0]) & ~np.isnan(b[..., 0]) & (a != b).any(axis=-1)
+            garde = ~np.isnan(a[..., 0]) & ~np.isnan(b[..., 0]) & (a != b).any(axis=-1) & touche
 ...
-    traits = shapely.union_all(np.append(shapely.linestrings(isobathes(fond, x0, y0, pas)), eau.boundary),
-                               grid_size=GRILLE)
+    traits = shapely.union_all(np.append(shapely.linestrings(isobathes(fond, x0, y0, pas, np.pad(np.isfinite(en_mer), 1))),
+                                         eau.boundary), grid_size=GRILLE)
```
Règle : `en_eau` = nœuds dont la maille est en eau (`en_mer` fini : ni terre du groupe 1 ni ouvrage du maître), bordés d'un nœud vide comme `fond`. Un carré de quatre nœuds sans maille en eau (terre remplie par `sans_terre` et ouvrage) ne porte plus de segment : il n'y avait là que le prolongement d'une isobathe le long de l'arête d'un ouvrage. Seul appelant de `isobathes` : `deriver` (grep). `plans_plats`, `blanc_tranches` et le reste du fichier ne sont pas touchés.

Ce qui rend le défaut visible, mesuré (et non seulement relu du diagnostic) : la bande jugée par le dessin des faces. Le tronçon fautif n'était pas dans `isobathes` seul : il faisait un éclat de la zone 5-10 m, classé par les nœuds de terre remplis (6,2 m), le long du bord Nord de la cale ANT-SLCONS-0106 ; sans segment dans ces carrés, la face de l'estran (cale) n'est plus coupée et l'éclat disparaît.

## Point 1 — Référence et rejeu sans rien changer
Empreintes SHA-256 de la référence (`build\derives\*\*.gpkg`, `build\enc\ENC_ROOT\*`) : `scratchpad\antifer\derives\ref\sha.txt` (44 lignes), copie des fichiers dans `ref\`. Fait avant tout changement.

- **Les GeoPackage ne sont pas stables à l'octet** : deux passes de l'outil inchangé donnent des fichiers `.gpkg` aux SHA différents (horodatage de SQLite) ; les empreintes `.gpkg` ci-dessus ne servent donc pas de juge. Le juge est le contenu : géométries (WKB) et champs de chaque couche, par `cmpg.py`. Les cellules `.000` sont stables à l'octet (deux passes égales, constaté sur Antifer).
- Rejeu de l'outil inchangé : `base`, `le_havre`, `port_2000`, `base_fecamp` rejoués dans `build/` (contenu égal à la référence) ; `le_havre` et `base_bessin` rejoués aussi, cellules comprises, dans une copie (outil d'origine tiré de git) : **dérivés et cellules égaux à la référence**. Je n'ai pas rejoué l'outil inchangé sur les autres fenêtres : la référence n'a pas servi de juge à rejeu seul là où le rejeu corrigé la redonne exactement. Aucune fenêtre n'a montré un écart de rejeu.
- **`seine_estuaire`** : fiche `[s57]` présente, mais ni dérivés ni cellule dans `build/` ; `derives` s'arrête avec l'outil d'origine **comme avec l'outil corrigé** (`AssertionError : faces étroites sans zone de profondeur voisine, dont POINT (616753.8, 467206.7)`). Sans référence, non jugée ; ne dépend pas de la correction. (Pas de cellule XX5SESTU dans `ENC_ROOT`, que je n'ai pas créée.)

## Point 2 — Correction
Voir le diff. Conduite : `derives` puis `exporteur` rejoués sur chaque fenêtre dans une copie par fenêtre (`a1\<fenêtre>`, `build` de la copie remplacé par ce dossier dans le script), avec le code réel de `derives.py`, trois fenêtres à la fois, puis comparaison à `ref\`.

## Point 3 — Réception, fenêtre par fenêtre
Dérivés comparés par contenu (couches, géométries, champs), cellules par octets. « égal » = mêmes octets / même contenu que la référence.

| Fenêtre | Dérivés | Cellule(s) |
|---|---|---|
| base (cellule XX3SEINE) | égal | égale |
| le_havre | **différent** (DEPARE_A, 83 polygones, mêmes aires : quatre polygones de l'estran changent de sommet de départ) | **différentes** (XX5LEHAV, XX4LHAPP) |
| port_2000 | égal | égales (XX5P2000, XX4P2APP) |
| seine_estuaire | non jugée (voir point 1) | non jugée |
| base_fecamp | égal | égale (XX3FECAM) |
| base_dieppe | égal | égale (XX3DIEPP) |
| base_seine_aval | égal | égale (XX3SAVAL) |
| base_bessin | **différent** (DEPARE_A, 379 polygones) | **différente** (XX3BESIN) |
| base_caen | égal | égale (XX3PCAEN) |
| base_large_barfleur | égal | égale (XX3LBARF) |
| base_val_de_saire | égal | égale (XX3VSAIR) |
| base_large_cosqueville | égal | égale (XX3LCOSQ) |
| base_large_caux | égal | égale (XX3LCAUX) |
| base_mers | égal | égale (XX3MERSB) |
| base_large_dieppe | égal | égale (XX3LDIEP) |
| base_baie_somme | égal | égale (XX3BSOMM) |
| base_large_havre | égal | égale (XX3LHAVR) |
| base_large_sussex | égal | égale (XX3LSUSX) |
| **antifer** | différent (voulu) | différentes (voulu : XX5ANTIF, XX4ANAPP) |

Deux passes aux mêmes octets : établi pour Antifer dans `build/` (deux `derives` + `exporteur` d'affilée : XX5ANTIF, XX4ANAPP et CATALOG.031 de mêmes SHA-256, et égaux à ceux de la copie de réception). Les autres fenêtres : une passe de réception chacune (dans la copie), plus le rejeu à l'identique de `le_havre` et `base_bessin` à l'outil d'origine.

### Ce qui change hors d'Antifer, et pourquoi
Les deux cas sont le même défaut qu'à Antifer, en plus petit : un seul segment d'isobathe, dans l'eau du maître, dans un carré sans nœud d'eau, le long d'un ouvrage.
- `le_havre` : 1 segment, 5,73 m, en (603 405,5 ; 472 249,5) : nœuds de terre remplis à 1,8-1,9 m contre deux nœuds d'ouvrage à −7,9 m, aucun nœud d'eau (même configuration que la cale d'Antifer). Effet : la limite du morceau d'estran n'est plus coupée là ; les polygones sont les mêmes à l'aire près, quatre anneaux changent de sommet de départ, donc la cellule change à l'octet.
- `base_bessin` : 1 segment, 24,79 m, en (515 987,7 ; 452 775,1), même configuration.
Je n'ai pas voulu un critère plus étroit (écart de longueur, taille de l'ouvrage, position) : ce serait une exception codée pour un lieu, que les règles d'ETDEL interdisent, et rien dans la géométrie ne sépare ces deux segments de celui d'Antifer. Les 38 000 segments retirés à Port 2000 et les 4 132 du Havre (hors de l'eau du maître) ne changent aucun octet : la correction n'a de prise que dans l'eau.

## Point 4 — Antifer
**Recette des isobathes** (le contrôle `carte_fond` de `recette.py`, sans le modifier, rejoué à l'identique : points d'isobathe semés tous les demi-pas de la grille, jugés sur la plus profonde des neuf mailles, `scratchpad\...\iso.py` pour les dérivés, `isocell.py` pour les cellules) :

| | points | plus profonds que le fond |
|---|---|---|
| dérivés avant (ref) | 19 085 | **6** (isobathes 0, 2, 5 m : (607 215,50 ; 489 980,50) et (607 215,87 ; 489 980,52), 4,33 m sous le ZH) |
| dérivés après, u5 et u4 | 19 067 | **0** |
| cellule XX5ANTIF avant, XX4ANAPP avant | 19 117 | 6 et 6 |
| cellule XX5ANTIF après, XX4ANAPP après | 19 099 | 0 et 0 |

La recette complète du monde (`recette --monde`) n'a pas été relancée : elle demande le monde 3D (`build/monde`) refait, que je n'ai pas régénéré ; seul le contrôle des isobathes de la tâche est rejoué.

**Ce qui change dans XX5ANTIF** (dérivés, mêmes géométries dans la cellule) : DEPCNT 20 → 20 lignes ; isobathes 0, 2 et 5 m : 2 118,89 → 2 115,68 m, 3 142,60 → 3 139,39, 3 326,45 → 3 323,24 : **−3,21 m chacune**, soit 9,63 m de longueur retirée en tout (la boucle de la cale, 50,1 m, est remplacée par une boucle de 46,9 m : l'éclat qui prolongeait les trois isobathes le long du bord Nord de la cale, de x = 607 205 à 607 216, a disparu, le contour reprend au bord Nord-Ouest de l'estran de la cale). DEPARE : estran −11,2/0 : 405 759,9 → 405 843,5 m² (+83,6) ; 5-10 m : 1 081 247,4 → 1 081 163,8 m² (−83,6) ; les autres zones inchangées. Aucune autre isobathe (10, 20, 30 m) ne bouge. Le chiffre de 9,6 m du diagnostic précédent est la longueur du bout le long de la cale ; la longueur nette retirée par isobathe est de 3,21 m.

**`releve_carte antifer --cellule`** : sorties identiques avant et après, sauf une ligne, secteur « reste » : `isobathe 0 : écart médian 1,0 m sur 70 m` → `108,1 m sur 90 m` (estran du secteur −30 % → −29 % du plan). Ce n'est pas un écart nouveau : la boucle de la cale n'a pas d'isobathe 0 sur le relevé du SHOM (à 107-116 m avant comme après) ; la mesure ne la retenait qu'en partie (24,5 m sur 63,8 m dans le secteur) et la retient en entier maintenant (46,9 m) parce que la boucle a changé de bord. À relire par l'orchestrateur, mais je n'y vois ni défaut de carte ni écart au relevé. `apercu --zone antifer` rejoué (aucun message d'anomalie ; images dans `build\apercus\antifer\`, remplacées par les nouvelles).

**Vue de la cale, avant et après** : `D:\CLAUDE_CODE\_SIMU\captures\antifer\isobathe\cale_avant_apres.png` (tracée depuis les dérivés d'avant et d'après : estran vert, 5-10 m bleu, isobathes 0, 2, 5 m en rouge, orange et violet, ouvrages du maître en noir). L'aperçu `apercu` du port ne cadre pas la cale : je n'ai pas modifié la fiche pour ajouter une vue.

## État laissé dans la copie
- `build\derives\antifer\derives.gpkg` et `derives_u4.gpkg`, `build\enc\ENC_ROOT\XX5ANTIF.000`, `XX4ANAPP.000` et `CATALOG.031` : nouveaux (Antifer corrigé).
- Tous les autres fichiers de `build\derives` et `build\enc\ENC_ROOT` : contenu et octets de la référence (vérifié à la fin).
- `outils/monde_s57/derives.py` : corrigé, non commité.

## Décision attendue de l'orchestrateur
La correction telle quelle change deux fenêtres hors d'Antifer par un segment chacun (`le_havre` : XX5LEHAV et XX4LHAPP ; `base_bessin` : XX3BESIN), sans changer leur surface ni leurs isobathes en dehors de ce segment. Trois voies : (1) accepter ces deux changements et régénérer les deux fenêtres (monde et catalogue à refaire) ; (2) refuser et chercher une autre correction, que je ne vois pas sans exception de lieu ; (3) laisser `derives.py` d'origine et corriger Antifer par son maître (rouvre le gel 1 de la cale).

## Ce qui n'a pas été fait ni vérifié
- Les deux fenêtres qui changent (`le_havre`, `base_bessin`) n'ont pas été régénérées dans `build/` ni jugées à la recette croisée ; `seine_estuaire` n'a ni référence ni sortie (échec identique avant et après).
- Recette complète du monde, `paquet --monde`, monde 3D, nouveau sol 3D des dérivés d'Antifer : non relancés.
- Une passe de réception seulement pour les fenêtres autres qu'Antifer ; le rejeu de l'outil inchangé n'a pas été fait pour toutes (voir point 1).
- La vue de la cale est un tracé des dérivés, pas la cellule rendue par `apercu` ; les images `apercu`/`releve_carte` ne montrent pas la cale.

## Références
Documents utilisés : `.claude\taches\monde_antifer_derives_isobathe.md` ; `.claude\taches\journal\monde_antifer_recette_ecarts.md` (échec 2) ; `.claude\taches\monde_voies_regles.md` ; `docs/30_monde.md` (§ 7.8.2, § 7.8.1 étape 4, question 64) ; `outils/monde_s57/derives.py`, `exporteur.py`, `releve_carte.py`, `apercu.py` ; `outils/monde_recette/recette.py` (`carte_fond`) ; `config/monde.toml` ; `config/zones/*.toml` ; `maitres/antifer`. Documents utiles : OHI S-57 éd. 3.1 (DEPARE, DEPCNT) et UOC éd. 4.4.0 ; `.claude\agents\monde_s57.md`.
