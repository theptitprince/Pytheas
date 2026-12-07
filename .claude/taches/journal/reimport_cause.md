<!-- ETDEL © 2026 — étude : pourquoi un réimport de modèle change le .glb -->
# Pourquoi un réimport de modèle change le `.glb`

> **Tant que ce n'est pas tranché, personne ne réimporte un modèle.**

Étude en lecture seule (agent navires, 01/12/2026). Imports rejoués par `importer()` avec une sortie dans le scratchpad (`reimport_cause\sortie\`) ; fiches et modèles reçus lus en place, rien écrit dans un dépôt.

## Réponse courte
- **L'outil n'a pas changé pour les navires** depuis les imports d'origine, et **il est reproductible à l'octet** : le réimport actuel du Barfleur, du Pride of Kent et de la Côte d'Opale redonne exactement les SHA-256 « après » du journal `reimport_largeurs` (35C93CF5…, 5B06352D…, 05DA17A3…).
- **La géométrie ne change pour aucun navire** : chunk binaire du `.glb` identique pour les 12 navires à modèle reçu.
- Ce qui change dans le `.glb` : (a) la chaîne `asset.generator` (« Pytheas 0.27.0 » → « Pytheas 0.29.0 ») pour **tous** ; (b) les nœuds `Points/feu_cote_*` pour le **Barfleur** et le **Pride of Kent**, par **B** de la fiche.
- Feux de côté : **le nouveau résultat est le bon** pour le Barfleur (livet du pont, pas une saillie du bordé) ; Pride of Kent : 4 cm, bruit de la grille.
- **Échelle affichée : question ouverte** (§ 4). Le `manifeste.navire.B` réimporté change ce que Phileas affiche : aujourd'hui il étire les trois ferries à la largeur publiée ; réimportés, ils seraient montrés à la largeur du modèle reçu. Ne pas réimporter n'est donc pas neutre, réimporter non plus.

Lecture seule vérifiée : SHA-256 des `.glb` et manifestes des trois ferries égaux à `sha_avant.txt` ; dates des 24 `modele_importe.glb` et `manifeste.json` de `navires\` toujours celles des imports d'origine (14/11 et 22/11).

## 1. Cause
**Dépendance à B, pas l'outil.** Preuve : réimport du Barfleur avec B forcé à 22,63 (ancienne valeur) → mêmes points qu'à l'origine (y ±11,315, z 15,63, `haut_flanc_milieu` 20,609) et même chunk binaire ; seul `generator` diffère.

Imports d'origine (manifestes, version 0.27.0) :
- 14/11/2026 11:45–11:49 : conteneurs (3), Côte d'Opale, pétroliers (2), Coraggio, transporteur K ; arbre de travail juste avant 4a421c0 (14/11 11:50, feu de manœuvre retiré).
- 22/11/2026 22:04–22:07 : Barfleur, Pride of Kent, chalutiers 20 m et USE ; dernier commit de l'outil avant cette date : 7408301 (18/11) (la copie de travail qui a lancé l'import n'est pas connue).

Commits de `importer_modele.py` depuis : 7408301 (18/11 : `retirer_pieces`, facultatif, absent des recettes navires ; écriture par fichier temporaire), 02446ac et 03628d9 (27/11 : consoles seulement ; `_couper` scindé en `_couper_selon`, même calcul). `modele3d_gltf.py`, `modele3d_scene.py`, `modele3d_collada.py` : rien depuis le 07/11. Aucun de ces changements ne touche l'échelle, le recentrage, la flottaison, le haut de flanc ni les points ; confirmé par les chunks binaires identiques.

En mode « uniforme », B **ne touche pas la géométrie** (échelle sur L_OA seule, `mettre_a_l_echelle`), mais il entre ailleurs :
- `manifeste.navire.B` (recopié de la fiche) : **lu par Phileas** (`navires3d/modele_tiers.gd` l. 165–176) pour étirer le modèle si la fiche a changé depuis l'import ;
- `poser_cote` (feux de côté, modèles à `mats`) : départ de la grille de recherche du bordé `debut = max(|y|, 0,5·B + 0,5)`, pas 0,25 m ; plafond du bras `BRAS_FEU_COTE·B` ;
- `flotter` : `haut_flanc_milieu` sur les sommets à |X| > 0,45·B (diagnostic du manifeste, lu par personne) ;
- places de la drisse des marques (≤ 0,25·B), `tetes_annexe_1` (hauteur du feu de mât : la largeur si elle est entre 6 et 12 m), `feux_navire(passerelle, B, …)` (positions publiées des feux) : sans effet sur ces 12 navires aujourd'hui.

Le commentaire posé dans les trois `navire.toml` (b3054aa) « B de la fiche sans effet » est donc faux.

## 2. Barfleur : z 15,63 → 18,35 m
Feu publié (x 44,14, y 11,5, z 19,3). Les deux fois, `poser_cote` finit dans la dernière branche « au livet du pont » (`min(z, h_bord + 0,3)`) : le premier flanc qui monte est la superstructure à |y| ≈ 5,6 m, trop loin du bord, et aucun bras ne convient (le bordé monte jusqu'à `z_bras` 17,75 m à |y| 11,31). Tout se joue sur `h_bord` = haut du modèle au **premier échantillon** touché de la grille :
- coupes du modèle à x = 44,14 (pas 5 cm) : |y| ≥ 11,40 rien ; |y| = 11,35 seulement une saillie mince de 15,18 à 15,32 m (bande de 5 cm hors du bordé) ; |y| ≤ 11,30 bordé jusqu'au pont à 18,05 m ;
- B 22,63 : grille 11,815 – 11,565 – **11,315** : tombe dans la bande de la saillie → `h_bord` 15,33 → z **15,63**, y ±11,315 ;
- B 23,3 : grille 12,15 – … – 11,40 – **11,15** : tombe sur le bordé → `h_bord` 18,05 → z **18,35**, y ±11,15.

`haut_flanc_milieu` 20,609 → 20,192 : seuil 0,45·B passé de 10,18 à 10,485 m, autres sommets retenus. Pas dans le `.glb`.

Pride of Kent (x 38,5, z 23,929 inchangé) : bordé à tribord entre 14,20 et 14,25 m, à bâbord entre 14,00 et 14,05 m. Grille depuis 14,94 (B 28,88) → 14,19 / −13,94 ; depuis 14,65 (B 28,3) → 14,15 / −13,90. Simple phase de la grille.

## 3. Navires qui changeraient au réimport (exécution des 12 sur copie de sortie, comparés aux `.glb` en place)
| navire | chunk binaire | nœuds | B manifeste / fiche |
|---|---|---|---|
| conteneurs_blandine_delmas, conteneurs_cma_cgm_marco_polo, conteneurs_elance, peche_chalutier_20m, peche_chalutier_use, petrolier_panamax, petrolier_vlcc, roulier_coraggio, transporteur_voitures_k | identique | identiques | égaux |
| ferry_cote_d_opale | identique | identiques | 25,55 / 27,8 |
| ferry_barfleur | identique | feu_cote_* : (±11,315 ; 15,63) → (±11,15 ; 18,348) | 22,63 / 23,3 |
| ferry_pride_of_kent | identique | feu_cote_* : y −13,94 / +14,19 → −13,90 / +14,15 | 28,88 / 28,3 |

Tous les `.glb` changent d'octets par la seule chaîne `generator` (0.27.0 → 0.29.0) : un SHA-256 différent ne prouve rien ; comparer le chunk binaire et les nœuds. Manifestes (hors date, version, durées, textes d'étapes) : identiques pour les neuf autres ; Côte d'Opale : seul `navire` (B) diffère. Côte d'Opale : feux de côté publiés en bout d'aileron, |y| = 15,5 m, au-delà de 0,5·B + 0,5 (13,275 puis 14,4) : la grille part de 15,5 m dans les deux cas et touche le bordé à 12,5 m ; indépendants de B.

## 4. Lequel est juste
- **Échelle dans Phileas (question ouverte, pas tranchée ici)** : `modele_tiers.gd` (« Correction d'échelle si navire.toml a changé depuis l'import ») applique `scale = (B_fiche / B_manifeste, kL, kL)` dès 0,2 % d'écart. Établi par lecture du code, pas par un lancement ; en vigueur depuis la fusion des largeurs publiées (b3054aa, fusion b2d4ffd).
  - Aujourd'hui (manifestes non réimportés) : largeur affichée = B publié (Côte d'Opale 25,55 → 27,8 m, × 1,088 ; Barfleur × 1,030 ; Pride of Kent × 0,980) : la coque vue concorde avec la coque physique (contacts, quai), proportions du modèle déformées.
  - Après réimport : facteur 1, largeur affichée = modèle (Côte d'Opale 25,55 m contre 27,8 m physiques : environ 1,1 m d'écart visible de chaque bord à quai).
  - Les deux codes disent des choses opposées : l'import « B publié ne rééchelonne pas le modèle » (commentaire et `echelle = "uniforme"` posés par l'agent du chantier `largeurs_publiees`, aucune décision d'ETDEL trouvée), Phileas « suivre navire.toml ». `docs/40_navires.md` l. 104 dit encore que B est celui du modèle.
  - **Question, défaut proposé : garder l'étirement en largeur** (coque vue = coque physique ; Phileas le fait déjà) ; alors le réimport ne doit pas remettre `navire.B` à la fiche, ou l'import doit écrire la largeur du modèle (`B_modele·k`) dans `manifeste.navire.B`. À trancher par l'orchestrateur avec ETDEL.
- **Feux de côté du Barfleur** : la règle du code (« au bord du pont, 0,3 m au-dessus ») vise le livet, 18,05 m à cette abscisse. Nouveau z 18,35 : juste. Ancien 15,63 : 2,4 m sous le pont, posé sur une saillie de 5 cm du bordé : faux. En y, l'ancien 11,315 est plus près du bordé (11,30–11,35) que le nouveau 11,15 (0,15–0,2 m en dedans) : les deux sont à la résolution de 0,25 m de la grille.
- **Pride of Kent** : 4 cm, les deux sous le bordé réel (14,20–14,25 / 14,00–14,05) ; l'ancien un peu plus près. Sans portée visuelle.
- **`haut_flanc_milieu`** : diagnostic, ni l'un ni l'autre n'est faux ; dépend du seuil 0,45·B.

## 5. Plus petite correction (non codée)
Le défaut de l'outil : dans `poser_cote`, le résultat dépend de la phase d'une grille de 0,25 m ancrée sur B, et `h_bord` se lit sur un seul échantillon (une saillie mince suffit à le tromper).
Options, de la plus petite à la plus large ; aucune n'est essayée :
- **0. Aucune correction de l'outil** : réimporter les trois ferries une fois la question d'échelle tranchée. Changent seulement leurs feux de côté (Barfleur corrigé), `generator` et `navire.B` ; les neuf autres ne bougent pas.
- **1. Le livet, pas une saillie** : `h_bord` = plus haut des deux premiers échantillons de `tranche` au lieu du premier seul (une ligne). Barfleur ancien B : z 18,35 au lieu de 15,63 ; peut relever le feu d'autres navires à modèle reçu dont le premier échantillon tombe sur un pavois ou un liston.
- **2. Grille indépendante de B** : `debut = 0.25 * math.ceil(max(abs(y), 0.5 * B + 0.5) / 0.25)` (une ligne). Effet de bord : la grille change de phase pour **tous les navires à `mats` (les 12)**, leurs feux de côté bougent en y jusqu'à 0,25 m au prochain réimport (Barfleur : ±11,25 au lieu de ±11,15 ; Pride of Kent bouge aussi). À ne faire qu'avec un réimport de tous, contrôlé.
- **3. Si la question d'échelle se tranche pour l'étirement** : écrire dans `manifeste.navire.B` la largeur du modèle (`B_modele·k`) au lieu de B de la fiche (une ligne dans `importer`), ou la laisser à l'ancienne valeur à la main ; sinon le réimport supprime l'étirement.
- Dans tous les cas : corriger le commentaire des trois `navire.toml` (« B de la fiche sans effet ») et `docs/40_navires.md` l. 104.
- Facultatif : `flotter`, seuil du haut de flanc sur `B_modele·k` au lieu de B (diagnostic seulement).

Contrôle d'un réimport : fichiers non suivis par git ; sauvegarde d'avant, puis comparaison du chunk binaire et des nœuds (`reimport_cause\comparer.py`), pas du SHA-256.

## Références
Documents utilisés
- `.claude\taches\journal\reimport_largeurs.md` ; sauvegardes et SHA-256 du scratchpad `reimport\`.
- `Pytheas\pytheas\outils\importer_modele.py` (`mettre_a_l_echelle`, `flotter`, `reperer_points.poser_cote`, `importer`, `options_recette`), `modele3d_gltf.py` (`ecrire_glb`), `modele3d_scene.py` (`lancer_vertical`).
- `git log` / `git show` de ces fichiers (7408301, 02446ac, 03628d9, 4a421c0, b3054aa).
- `Phileas\navires3d\modele_tiers.gd` (correction d'échelle, `_poser_feux`).
- Manifestes de `Pytheas\navires\*\manifeste.json` ; `navire.toml` des 12 navires à modèle reçu.
- Scripts et sorties : scratchpad `reimport_cause\` (`lancer.py`, `comparer.py`, `profil.py`, `trace.py`, `sortie\`).

Documents utiles
- `docs/40_navires.md` § 8 (chaîne d'import, étape 4 : échelle uniforme).
- RIPAM, annexe I, 2 g et 3 b (feux de côté).
