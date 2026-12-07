<!-- ETDEL © 2026 — journal de la tâche monde_base_256_174 (agent monde_socle, 20/11/2026) -->
# Base de la tuile 9/256/174 (Fécamp, Dieppe, Seine aval)
- **base_fecamp** : chaque étape passée deux fois, durées passe 1 / passe 2 : terre 22 s, MNT 134/133 s, dérivés 448/447 s, export 42/43 s.
  - Empreintes : `maitre.gpkg` `7d14c1f8…7ca1` ; MNT `1cdd90c7…96c5`, reporté dans la fiche.
  - **XX3FECAM** : 687 039 octets, `35479e61…3d5d`, mêmes octets aux deux passes. Contenu : 608 objets, 1 terre, 5 côtes, 234 sondes ; tous les contrôles de la cellule passent.
- **base_dieppe** : terre 22 s, MNT 144/145 s, dérivés 809/811 s, export 67 s.
  - Empreintes : `maitre.gpkg` `c6e13380…7b01` ; MNT `b95b9eb8…7935`.
  - **XX3DIEPP** : 1 162 296 octets, `b759a657…53c5`, mêmes octets aux deux passes. Contenu : 994 objets, 65 côtes ; contrôles de la cellule passés.
  - Raccords des bandes 3, rejoués hors dépôt sur FECAM et DIEPP seules : aucun recouvrement.
- **L'exporteur s'arrête quand même (rc 1) sur ses raccords**, sans lien avec ces deux cellules : `build/enc/ENC_ROOT` de la copie n'a pas XX3SEINE, donc XX4LHAPP n'est pas couverte par une cellule de bande 3. `CATALOG.031` a été réécrit avant cet arrêt.
- **base_seine_aval** (BSAV, fenêtre 0,5° à 0,703125° E × 49,38237° à 49,75° N) : terre 21 s, MNT 45/44 s.
  - Empreintes : `maitre.gpkg` `ef9643c1…0a11` ; MNT `6d438240…37d3` (3,8 Mo).
  - **Fenêtre toute à terre.** Le trait de côte OSM ferme la Seine à 0,364° E (voie 307569543), et `base` tient déjà le fleuve à terre sur 0°30' E. Le MNT de façade n'entre donc pas dans le MNT. Avoir le fleuve en eau demanderait une autre source d'eau et une reprise de `base`.
  - Niveau moyen tiré de 3 sites des RAM : Saint-Valery-en-Caux, Fécamp, Honfleur.
  - Origine des mailles : RGE ALTI 93,6 % ; relevé à la PM95 6,4 %, soit 46,6 km² (fleuve et marais), 1,88 m en moyenne.
- **Changements d'outils** (contours des 12 fiches, `base` et `base_bessin` inchangés) :
  - `base_terre` : sommets des parallèles sur les multiples de 0,5' ; nouvelle clé `[fenetre].toute_terre`.
  - `base_fonds` : nouvelle clé `[mnt].transformateur_exact`, qui met la tolérance de GDAL à 0. Elle est posée sur les trois fiches neuves.
  - `base_couture` : jonctions en T acceptées ; MNT comparé à 100 m au plus du bord (la marge que tout rectangle garantit) ; seuil des bouts de côte porté à 15 mm (un cran de grille).
- **Couture, bord par bord** :
  - **base / base_fecamp** : un bout de côte de chaque côté, à 10 mm l'un de l'autre (un cran) ; aucune terre face à de l'eau. Isobathes raccordées de 0,01 à 9,1 m ; tranches discordantes sur 59 m. MNT en mer : médiane 4,9 mm, maximum 0,79 m, soit 23 % de l'écart admis. Ce n'est pas égal au bit : `base` est fait avec le transformateur approché et reste figé. MNT à terre : médiane 1,0 cm, 99 % sous 4,1 cm, maximum 0,29 m dans un versant à 0,345° E (25 mailles au-delà de 5 cm). La cause est probablement la même ; elle n'est pas vérifiée.
  - **base / base_seine_aval** : bord de 40,9 km, tout à terre des deux côtés. Écart du MNT : médiane 1,6 cm, maximum 5,4 cm. Au-delà de 100 m du bord, le liseré Est de `base` est comblé, avec jusqu'à 81 m d'écart, par construction.
  - **base_fecamp / base_dieppe** : bouts de côte à 0,0 mm ; isobathes à 0,00 m. **Mer égale au bit sur les 15 398 mailles.** Terre : écart de 1,8 cm au plus.
  - **base_dieppe / base_seine_aval** : bord de 14,6 km, à terre ; écart de 1,0 cm au plus.
- **PM95 dans le fleuve** : la surface donne 3,181 m NM aux trois marégraphes de la fenêtre, et le MNT y est à 3,18 m. Les plus hautes eaux mesurées par Hub'Eau du 21/10 au 20/11/2026 sont 8,51 m (Petiville Saint-Léonard), 8,46 m (Aizier) et 8,41 m (Vatteville).
  - Écart brut : +5,23 à +5,33 m.
  - **Le zéro de Hub'Eau n'est pas connu** (`code_systeme_alti_serie` = 31, non interprété). Si c'était le ZH des surfaces (−4,99 m NM), l'écart serait de +0,24 à +0,34 m. C'est une hypothèse.
- **Ce qui manque** :
  - le fleuve en eau dans BSAV ;
  - la mer égale au bit sur les bords de `base` : il faudrait refaire `base` et `base_bessin` avec `transformateur_exact` ;
  - la couture `base`/`base_bessin` n'a pas été rejouée avec l'outil modifié, faute du MNT de `base_bessin` dans la copie ;
  - `derives_u3.gpkg` n'a pas les mêmes octets d'une passe à l'autre (date du GeoPackage, connu à Bessin) ;
  - les dérivés ont tourné en arrière-plan (13 min pour Dieppe, plus que les 10 min d'un appel en avant-plan).
- **Commit** `d04fc8f` sur `chantier/3D` : 3 fiches, 3 outils, 3 `maitre.gpkg`, comme `base_bessin`. Aucun MNT dans git. Empreintes de `base` relues : `c0776005…2346`, `af6a04d9…c29d`.

## Références
Documents utilisés :
- tâches `monde_base_256_174.md` et `monde_manche_tuiles.md` ;
- journaux `monde_manche_inventaire.md`, `monde_manche_telechargements.md`, `monde_base_extension_outils.md` et `monde_base_bessin.md` ;
- `docs/30_monde.md` § 7.5.1 et 7.5.2 ;
- outils `base_terre.py`, `base_fonds.py` et `base_couture.py`, `monde_s57/derives.py`, `exporteur.py` et `fonds.py`, `monde_3d/pyramide.py` ;
- données : OSM haute Normandie (02/11/2026), RGE ALTI (dont `ign_rge_alti_seine_aval_5m`), HOMONIM au NM, RAM 2025, `maree/ZH.f32` et `PM95.f32`, Hub'Eau (`hubeau_maregraphes_haropa`).

Documents utiles : `docs/90_organisation.md` § 14.6 ; documentation de GDAL sur le transformateur approché ; nomenclature Sandre des systèmes altimétriques.
