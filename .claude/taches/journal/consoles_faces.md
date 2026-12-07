<!-- ETDEL © 2026 — compte rendu : consoles de passerelle sans faces coplanaires à l'import (27/11/2026, agent navires) -->
# Consoles de passerelle : faces coplanaires et doublons retirés à l'import

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\consoles_faces` (branche `chantier/consoles_faces`, depuis `main` 176a7cc), rien de commité.
`modeles_tiers\passerelles\` n'a pas été modifié : l'import a tourné sur une copie au scratchpad (`console.glb` en place datés du 11/11/2026, `.zip` du 04/11/2026).

## Changement : `pytheas/outils/importer_modele.py` seulement (`git diff --stat` : 103 lignes, 96 ajouts, 7 retraits)

**`_couper` (l. 807-813).** Son corps passe dans `_couper_selon(s, d, candidats)`, qui coupe selon un plan quelconque. `_couper` l'appelle et son comportement ne change pas (`decouper_boite`).

**`ECRAN_ETEINT` (l. 1520-1521).** Il devient simple face : vus des deux côtés, le recto et le verso d'un même écran se battaient aussi.

**`SOURIS_INS` et `SOURIS_INS_COURT` (l. 1524-1528).** Clé `retirer_pieces` des deux recettes INS (l. 1541-1545), cinq souris dans la grande console et quatre dans la courte.

**Fonctions ajoutées (l. 1624-1695).**
- `_du_plan` et `_dedans`.
- `sous_les_ecrans` :
  - les faces d'une autre matière, dans le plan d'un écran et du même sens, sont coupées le long des bords de l'écran (arêtes d'un seul de ses triangles) ;
  - la part dont le centre est sous l'écran est retirée ;
  - la fonction rend à part toutes les faces des plans d'écran, dans les deux sens.
- `sans_doublons` : clé des sommets au mm, à rotation circulaire, qui garde le sens ; le premier triangle est gardé.
- Tolérances : normales à cos 0,9999 (0,8°), plan à 1 mm, sommets au mm. Elles sont marquées `# ESTIME` : précision des sommets d'un modèle SketchUp, écart mesuré nul sur les images posées sur le boîtier.

**`importer_console` (l. 1734-1740).** Les étapes, dans l'ordre :
1. Les écrans sont mis en tête (tri stable), puis `sans_doublons`. Un doublon écran/boîtier garde l'écran, et les écrans en double deviennent uniques avant qu'on cherche leurs bords. Faites dans l'ordre inverse, les écrans doublés n'avaient aucun bord et rien n'était coupé sous eux.
2. `sous_les_ecrans`.
3. `retirer_pieces`, si la recette le demande.
4. La décimation, sur le reste seulement, à `TRIANGLES_CONSOLE` moins les faces des plans d'écran (6 300 dans l'INS).
5. Les faces des plans d'écran sont remises, puis `sans_doublons` repasse, parce que la décimation en refait.

**Pourquoi les plans d'écran ne passent pas par la décimation.** Un premier essai décimait toute la console. Sur les captures, les découpes ressortaient en pointes noires hors du plan, et le cadre des écrans disparaissait. Une variante sans décimation (85 763 triangles) les rendait justes. Les plans d'écran sont donc gardés hors de la décimation, qui est le mécanisme que le mandat citait pour la souris. Je n'en ai pas ajouté d'autre.

Aucune console n'a de cas particulier dans le code. Les boîtes des souris sont des données de recette.

**Contrôle de la découpe (shapely, au scratchpad seulement).**
- La part de boîtier retirée est égale à l'intersection boîtier ∩ écrans : 2,283 m² pour 2,281 m² dans l'INS, 1,587 m² pour 1,584 m² dans la courte.
- Il ne reste aucun recouvrement écran/boîtier.
- On ne retire du boîtier que le côté du même sens que l'écran, et les deux côtés des écrans de l'INS existent (1,82 m² vers les vitres, 1,77 m² vers l'officier).

**Souris.**
- Elle est retirée par `retirer_pieces`, appliqué à la soupe de la console (repère navire −Z, X, Y). Chaque souris compte 3 640 triangles.
- Origine de son blanc : chaque face de la souris est écrite deux fois, une grise (`Color_003`, 0,40) et une blanche (`Color_000`, et `material_0`, la matière par défaut de SketchUp ; 1,0 toutes les deux). Le côté où se trouve chacune n'a pas été vérifié.
- Ouverture par la décimation (pas de 5,5 mm) : non prouvée, et aucune des cinq vues ne montre une place de souris. Le retrait n'a donc **aucune preuve visuelle**.
- Les boîtes sont serrées à 5 mm autour de chaque souris : une boîte couvrant toute l'épaisseur du plateau retirait aussi des plaques et des boutons de 184 triangles, je l'ai écartée.
- Une solution sans code existe : `retirer_boites` des recettes (repère du fichier). Le mandat demandait `retirer_pieces`.

## Mesures sur les console.glb (`scratchpad\consoles\mesure.py`)
Une paire est un couple de triangles coplanaires (normale à 0,01, plan au mm), du même sens, qui se recouvrent de plus de 1 mm². L'import inchangé, rejoué au scratchpad, redonne exactement les triangles en place.

| Console | Triangles avant → après | Doublons avant → après | Paires avant → après | Aire recouverte avant → après | Change |
|---|---|---|---|---|---|
| integrated_navigation_system | 29 858 → 29 174 | 12 → 0 | 648 → 3 034 | 0,908 → 0,101 m² (écran/boîtier 0,856 → 0) | oui |
| integrated_navigation_system_court | 29 583 → 21 949 | 976 → 0 | 1 199 → 1 888 | 0,526 → 0,046 m² (écran/boîtier 0,491 → 0) | oui |
| ships_driving_systems_2 | 28 894 → 29 882 | 19 → 0 | 486 → 1 427 | 0,178 → 0,367 m² (couleurs/couleurs 0,139 → 0,322) | oui |

**Avant la décimation**, sur la soupe :

| Console | Doublons | Aire recouverte |
|---|---|---|
| INS | 21 466 → 0 | 5,16 → 0,28 m² |
| INS courte | 11 247 → 0 | 3,83 → 0,10 m² |
| SDS2 | 21 446 → 0 | 0,58 → 0,58 m² |

**Ce qui reste.** Tout le reste est en `couleurs`/`couleurs` :
- des recouvrements partiels du modèle reçu, non identiques, hors des règles du mandat ;
- des recouvrements que crée la décimation.

Le nombre de paires monte parce que les faces découpées sont plus petites. Dans SDS2, l'aire monte avec la décimation : elle ne retire plus les mêmes faces, et sa soupe n'a pas changé (0,58 m²).

## Captures
Fichiers : `D:\CLAUDE_CODE\_SIMU\captures\pupitre_clignotement\navires_avant_*.png` et `navires_apres_*.png`.

**Prises de vue.**
- Regard −20, −20,5 et −21 au site −35 ; plongée, regard 10 et 10,3 au site −50.
- Phileas `chantiers\defauts_phileas` en lecture seule, serveur Pytheas `main`, `manche_eflexer_maquette.toml`, ports 47370/47371, champ 40°, 1280×720.
- Pour « après », `PYTHEAS_MODELES_TIERS` pointe sur la copie du scratchpad.
- Toutes les passes ont été faites hors des mesures `--mesure-ips` de `defauts_phileas`, et tous mes processus ont été arrêtés.

**Ce qu'elles montrent.**
- Avant :
  - le panneau derrière le combiné passe du gris clair (−20) au sombre pointillé (−20,5) ;
  - des franges pointillées apparaissent au pied de l'écran en plongée.
- Après :
  - le panneau reste sombre et uni de −20 à −21 ;
  - en plongée à 10°, plus de franges ;
  - les cadres d'écran sont gardés.
- **Mais le panneau derrière le combiné n'est pas identique.** À −20, il est clair « avant » et dans la variante sans décimation, sombre « après ».
  - La décimation ne fait pas de couche nouvelle devant les plans d'écran : il y a 2,03 m² de faces à 1 à 6 mm devant eux dans les deux variantes, ce sont les couches du modèle reçu.
  - Le changement de teinte est probablement une ombre.
  - Le clignotement de ce panneau n'est donc **pas prouvé corrigé** par la géométrie.
- Reste en plongée à 10,3° un léger pointillé au pied du pupitre, à droite. Il est vu une fois et non attribué ; la piste est l'acné d'ombre (Phileas, `rendu3d`).

**La forme blanche en croissant, en bas à droite des plongées, est celle de la capture d'ETDEL** (`etdel_27_11_pupitre.png`, à gauche d'un clavier). **Le point 4 n'est donc pas réglé.**
- Elle est identique avant, après, sans décimation, et dans un essai qui retire tout le plateau devant l'officier (x ±0,6 m, z 0,93 à 1,10 m : `navires_sanscadran_plongee_regard_10.png` au scratchpad).
- Ce n'est donc ni une des cinq souris retirées, ni les cadrans `group_34`, ni un effet de la décimation.
- Origine non trouvée : un autre objet de la console, ou de Phileas (timonerie). À chercher par un rendu sans console.

Captures intermédiaires au scratchpad (`navires_nodec_*.png`) : la variante sans décimation.

## Fichiers produits
- `console.glb` : `C:\Users\Etienne\AppData\Local\Temp\claude\c11eb42b794eada2\29825be8-c224-4d83-b02f-ac235f286e11\scratchpad\consoles\modeles_tiers\passerelles\<nom>\console.glb`.
- À la fusion : lancer `python -m pytheas.outils.importer_modele --consoles`, qui récrit les trois `console.glb` en place.

## Questions pour l'agent principal
- **La forme blanche (point 4, signalée par ETDEL), non résolue.** Défaut : une passe sans console, pour savoir si elle vient de Phileas.
- **Le panneau derrière le combiné**, qui change de teinte d'un import à l'autre. Défaut : poser la question à l'agent `rendu3d` (piste : les ombres).
- **`ships_driving_systems_2`** : l'aire recouverte en sortie passe de 0,178 à 0,367 m², du fait de la décimation. Défaut : je l'accepte.
- **Les recouvrements partiels `couleurs`/`couleurs` du modèle reçu** (0,28 m² dans l'INS, 0,58 m² dans SDS2). Faut-il une règle ? Défaut : non.
- **Le budget.** `TRIANGLES_CONSOLE` (30 000) n'a pas de source. Défaut : je le garde.

## Suite (demande de l'agent principal) : balayage du clignotement et forme blanche

**Prémisse corrigée.** L'E-Flexer ne montre pas `integrated_navigation_system` mais **`ships_driving_systems_2`** (SDS2), réduite à 0,79. C'est la console des timoneries de 20 m et plus (`timonerie.gd` l. 81-83). Preuve : une passe avec une INS vide (un triangle) montre le même pupitre ; une passe avec une SDS2 vide n'en montre plus aucun.
- Le diagnostic (§ 3 de `defauts_vue3d_manche.md`) et le début de ce journal visaient donc la mauvaise console pour l'E-Flexer.
- Les règles 1 à 3 s'appliquent bien aux trois consoles.
- Le retrait des souris ne concerne que les navires à INS (timonerie de 8,2 à 20 m).

### 1. Clignotement du panneau derrière le combiné : coplanarité console/cloison, hors des règles du mandat

**Mesure.** Balayage du regard de −22 à −19° par pas de 0,1°, au site −35. À chaque pas, une passe « avant » puis une passe « après » dans la même minute de simulation.
- Luminance moyenne (Rec. 709, 0 à 1) de deux zones de 30×30 et 30×20 px, déplacées de 32 px par degré pour suivre le décor :
  - panneau : (440, 505) à −20° ;
  - témoin : pont avant, hors console.
- Images : `scratchpad\consoles\balayage\`.
- Les ombres sont déjà coupées : le rendu « compatibilité » n'a pas d'ombres portées (`socle/rendu.gd` l. 268). Ce n'est donc pas de l'acné d'ombre.

| Regard | Panneau avant | Témoin avant | Panneau après | Témoin après |
|---|---|---|---|---|
| −22,0 | 0,068 | 0,304 | 0,242 | 0,304 |
| −21,9 | 0,070 | 0,304 | 0,152 | 0,304 |
| −21,8 | 0,072 | 0,304 | 0,072 | 0,304 |
| −21,7 | 0,075 | 0,306 | 0,293 | 0,308 |
| −21,6 | 0,075 | 0,308 | 0,299 | 0,309 |
| −21,5 | 0,075 | 0,309 | 0,075 | 0,309 |
| −21,4 | **0,300** | 0,311 | 0,075 | 0,311 |
| −21,3 | 0,075 | 0,310 | 0,075 | 0,309 |
| −21,2 | **0,300** | 0,308 | **0,300** | 0,308 |
| −21,1 | **0,300** | 0,307 | **0,300** | 0,306 |
| −21,0 à −19,7 | 0,075 à 0,076 | 0,305 à 0,280 | 0,075 à 0,076 | 0,305 à 0,279 |
| −19,6 | **0,300** | 0,278 | **0,300** | 0,278 |
| −19,5 à −19,0 | 0,076 | 0,277 à 0,269 | 0,076 | 0,276 à 0,269 |

**Lecture.**
- Le témoin varie lentement, de 0,311 à 0,269.
- Le panneau saute entre 0,075 et 0,300, avant comme après, souvent aux mêmes pas (−21,2, −21,1, −19,6). Les valeurs intermédiaires (0,242, 0,152) sont des panneaux à moitié rayés.
- **Le clignotement n'est pas corrigé**, et il ne vient pas des faces internes de la console.

**Ce qu'il est.**
- Avec une SDS2 vide, la même zone vaut 0,300 à 0,301, stable de −21,4 à −21,1 : c'est la cloison de façade de la timonerie (Phileas).
- La SDS2 a un panneau arrière tourné vers l'officier (normale +Z) de 5,12 m² à Z = 0 (x ±2,0 m, y 0 à 1,28 m du fichier, uni sombre).
- `_poser_console` (`timonerie.gd` l. 149-151) pose Z = 0 exactement sur la face intérieure de la cloison. Les deux faces sont coplanaires, de même sens, et se battent : sombre 0,075 pour la console, gris 0,300 pour la cloison.

**Correctif proposé, non codé** (aucune règle posée ne s'y applique) :
- soit Phileas pose la console à quelques millimètres de la cloison (`_poser_console`, agent `rendu3d` ou `interface`) ;
- soit l'import retire les faces de la console qui reposent sur sa façade et regardent vers l'officier (Z = 0, normale +Z), puisque la cloison est derrière.

Le second est le plus proche de la règle 1, mais il change ce qu'on voit (la cloison grise à la place du panneau sombre). Décision à l'agent principal.

### 2. Forme blanche en croissant : une tasse ouverte par la décimation

**Identification.** Par élimination en Godot, puis par recherche dans le modèle :
- la forme reste avec une INS vide et disparaît avec une SDS2 vide ;
- elle disparaît quand on retire les tasses.

**Ce que c'est dans le modèle reçu.** Des **tasses** (mugs), quatre sur la SDS2 :
- le corps : nœuds `SketchUp/SketchUp_Instance_136` à `139`, `140` à `143`, `380` à `383`, `384` à `387`, nommés `mug_quarter`, quatre quarts de 24 triangles chacun, matière `__Ivory_1` (couleur 1,0/1,0/0,87) ;
- l'anse : nœuds `SketchUp/ID7541`, `ID7551`, `ID9803`, `ID9811`, de 30 triangles par côté (`__Ivory_1` d'un côté, `Cobalt` de l'autre pour deux d'entre elles).
- Celle de la capture d'ETDEL et de la plongée à 10° est la tasse A, à x 0,55 à 0,66 m et z 0,90 à 0,98 m de la console, à côté du clavier.

**Pourquoi un croissant blanc.**
- Avant décimation, la tasse est fermée : 108 triangles dans sa boîte, 0 arête de bord.
- Après décimation (30 000 triangles pour la SDS2), elle est ouverte : 54 triangles, 30 arêtes de bord.
- On voit l'intérieur clair par les trous, et `cull_back` écarte les faces vues de dos : il ne reste que le croissant de la paroi proche et le crochet de l'anse.
- Ce ne sont ni des normales inversées ni un matériau sans texture : c'est la décimation.

**Correctif fait** (règle déjà posée : `retirer_pieces`, comme les souris).
- `TASSES_SDS2` (`importer_modele.py` l. 1529-1532) et la clé `retirer_pieces` de la recette SDS2 (l. 1544).
- Une boîte à 5 mm autour de chaque tasse et de son anse. Le rapport d'import liste 8 pièces retirées : 4 corps de 96 triangles et 4 anses de 30 ou 60 triangles.
- SDS2 : 29 839 triangles.

**Preuve.** `navires_apres_plongee_regard_10.png` et `_10.3.png`, refaites : plus de croissant ni d'anse. Le premier essai gardait les anses, d'où le crochet blanc de `scratchpad\consoles\essais2\apres_plongee_10.png`.

`git diff --stat` : `pytheas/outils/importer_modele.py | 110 +++++++++++++++++++++++++++++++++++---` (102 ajouts, 8 retraits). Toujours rien de commité, rien d'écrit dans `modeles_tiers\passerelles\`.

**Questions ouvertes.**
- Le panneau arrière de la console contre la cloison : écart de pose dans Phileas, ou retrait à l'import ? Défaut : écart de pose de 5 mm dans Phileas (`rendu3d`), qui ne change pas ce qu'on voit.
- La décimation ouvre les petits objets fermés (souris, tasses). Faut-il une règle générale, au lieu des boîtes de recette ? Défaut : non tant que les captures n'en montrent pas d'autres.

## Écart de pose de la console (délégation exceptionnelle, Phileas `chantiers\defauts_phileas`)

**Rappel.** Le premier diagnostic visait la mauvaise console : sur l'E-Flexer, ce n'est pas l'INS mais SDS2 (timonerie de 20 m et plus). Une ligne le dit à la fin de `defauts_vue3d_manche.md`.

**Changement.** Dans `poste/vue3d/timonerie.gd`, fonction `_poser_console` seulement, la constante locale `ECART_CLOISON := 0.002` (2 mm) pose la console devant la face intérieure de la cloison (`z_mur + ECART_CLOISON`, vers l'officier). Le modèle reçu ne change pas.
- Commentaire : les deux surfaces sont coplanaires.
- Valeur marquée `ESTIME` : tampon de profondeur de 24 bits, plan proche à 0,2 m. L'écart résolu vaut ≈ d²/(0,2 × 2²⁴), soit 3 µm à 3 m de l'œil ; 2 mm le dépasse de loin et reste invisible.

**Preuve.** Balayage de −22 à −19° par pas de 0,1° au site −35. Consoles de la copie du scratchpad (`PYTHEAS_MODELES_TIERS`), ports 47370/47371, une passe Godot à la fois, aucune pendant un Godot de `defauts_phileas`. Images : `scratchpad\consoles\balayage2\`.
- **E-Flexer (SDS2)** : mêmes zones que le premier balayage.
- **`ferry_hiroshima`** (B = 18 m, gabarit généré) :
  - aucun scénario ne le joue ; j'ai fait au scratchpad une copie de `manche_eflexer_maquette.toml` avec `modele = "ferry_hiroshima"` ;
  - sa timonerie est entre 8,2 et 20 m de large, donc il porte l'INS ; c'est déduit de la règle de `timonerie.gd`, pas vérifié par une passe à console vide ;
  - zone : la bande bleue de la console au ras de la cloison ((690, 432) à −20°, déplacée de 32 px/° et de 0,2 px par px de décalage) ; témoin : la cloison grise.

| Regard | E-Flexer, panneau | E-Flexer, témoin | Hiroshima, bande | Hiroshima, témoin |
|---|---|---|---|---|
| −22,0 | 0,068 | 0,305 | 0,166 | 0,294 |
| −21,7 | 0,074 | 0,303 | 0,168 | 0,294 |
| −21,4 | 0,075 | 0,302 | 0,168 | 0,293 |
| −21,2 | 0,076 | 0,306 | 0,168 | 0,293 |
| −21,1 | 0,076 | 0,307 | 0,168 | 0,293 |
| −20,5 | 0,076 | 0,306 | 0,171 | 0,291 |
| −20,0 | 0,076 | 0,301 | 0,171 | 0,291 |
| −19,6 | 0,076 | 0,297 | 0,171 | 0,291 |
| −19,0 | 0,077 | 0,292 | 0,174 | 0,291 |

Les 31 pas sont dans `balayage2\courbes.txt`.
- **E-Flexer** : le panneau varie lentement, de 0,068 à 0,077, sans aucun saut. Sans l'écart, il sautait à 0,300 à −21,4, −21,2, −21,1 et −19,6.
- **Hiroshima** : la bande varie lentement, de 0,166 à 0,174, sans saut.
- **Limite** : l'Hiroshima n'a pas été balayé sans l'écart. Rien ne montre donc qu'il clignotait. L'INS n'a pas de face tournée vers l'officier en Z = 0 au-dessus du plateau (seulement vers les vitres), on n'y attendait pas de saut.
- 2 mm suffisent : la valeur n'a pas été augmentée.

## Réserves de la relecture de 02446ac

### 1. Écrans éteints en simple face : tous tournés vers l'officier

**Calcul.** Pour chaque pièce d'écran (triangles `vitre_ecran` reliés), on vérifie si une face au moins est tournée vers l'officier, c'est-à-dire si sa normale a une composante vers le haut (+Y) et vers l'arrière (+Z).
- Avec 02446ac, l'INS avait deux afficheurs de l'aile bâbord (x −2,41 à −2,22 m, y 0,63 à 0,93 m, environ 0,05 m², des centaines de petits triangles) écrits **seulement de dos**, sans écran du sens contraire sur eux. En simple face, l'image était invisible et l'officier voyait le boîtier à sa place. La console courte a les deux mêmes.
- SDS2 n'avait que 7 petits triangles dans ce cas.

**Correctif à la racine, règle générale.** Nouvelle fonction `ecrans_vers_l_officier` (`importer_modele.py`), appelée après `sans_doublons` et avant `sous_les_ecrans` :
- un triangle d'écran tourné vers les vitres ou le bas, sans écran du sens contraire sous son centre (même plan, 1 mm), est retourné vers l'officier : ordre des coins inversé, normales opposées ;
- la découpe qui suit retire alors le boîtier sous lui, comme pour les autres écrans ;
- triangles retournés : INS 502, INS courte 484, SDS2 7 ;
- l'écran reste en simple face.

**Après.**

| Console | Pièces d'écran avec une face vers l'officier | Pièces sans |
|---|---|---|
| INS | 13 | 0 |
| INS courte | 6 | 0 |
| SDS2 | 21 | 0 |

Triangles : INS 29 709, INS courte 21 576, SDS2 29 832.

**Captures** (`D:\CLAUDE_CODE\_SIMU\captures\pupitre_clignotement\relecture_<console>.png`) :
- chaque console du scratchpad est posée sur l'E-Flexer à la place de SDS2, donc à l'échelle 0,79 ;
- champ 90°, regard −15°, site −30 ;
- tous les écrans sont visibles, y compris les deux afficheurs de l'aile bâbord de l'INS et de la courte (en haut à gauche).

### 2. Cinquième boîte des souris de l'INS
Elle a maintenant son commentaire d'une ligne : c'est la cinquième souris, sur l'aile bâbord du pupitre, plus en arrière que les autres (x −2,87 à −2,80 m, z 0,95 à 1,03 m de la console).

## Références
Documents utilisés : `.claude\taches\consoles_faces.md` ; `.claude\taches\journal\defauts_vue3d_manche.md` § 3 ; `docs\40_navires.md` ; `pytheas/outils/importer_modele.py`, `modele3d_scene.py` ; Phileas `navires3d/modele_tiers.gd`, `poste/arguments.gd`.
Documents utiles : spécification glTF 2.0 (`doubleSided`) ; documentation Godot 4.7, `BaseMaterial3D.cull_mode` et ombres directionnelles (`shadow_bias`).
