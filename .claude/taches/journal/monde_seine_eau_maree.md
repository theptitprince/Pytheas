<!-- ETDEL © 2026 — journal de la tâche monde_seine_eau_maree (agent monde_socle, 20/11/2026) -->
# La Seine en eau dans la base, avec sa marée
- **Zéro de Hub'Eau** : c'est la cote marine du Havre, soit le ZH de Honfleur des RAM (−4,379 m IGN69), à ± 0,2 m.
  - Le référentiel des stations et des sites, interrogé le 20/11/2026, laisse les champs altimétriques vides.
  - Recoupements : moyenne du mois à Honfleur 5,21 m, contre 5,02 à 5,30 m dans REFMAR (ZH du port) et 5,03 m pour le NM des RAM ; Fatouville − Honfleur +0,050 m dans Hub'Eau, +0,046 m dans REFMAR.
- **Niveaux par station** : PM95 en écart à Honfleur, niveau moyen en écart à Honfleur, puis BM la plus basse du mois (cote marine). Résidus de 5 à 7 cm.
  - Honfleur 0 / 0 / 1,35 ; Fatouville −0,00 / +0,05 / 1,51 ; Tancarville −0,00 / +0,11 / 1,92 ; Saint-Léonard −0,03 / +0,21 / 2,33.
  - Aizier −0,10 / +0,35 / 2,84 ; Vatteville −0,16 / +0,41 / 3,02 ; Caudebec −0,17 / +0,49 / 3,23.
  - PM95 : écart de PM à Honfleur, régressé sur le marnage du Havre et évalué au coefficient 95 (`# ESTIME`).
  - ZH local : la cote marine, sûre à Honfleur (RAM) et à Fatouville (REFMAR). En amont, aucune source sur le disque : BathyElli s'arrête à 0,27° E et la carte 7419 n'est pas lue.
- **Surfaces de marée** (`maree_fleuve.py`, neuf, appelé par `maree_ajuster`) :
  - PM95 refaite sur 70 nœuds, de 3,18 à 3,01 m NM, interpolée le long de l'axe OSM. Les autres nœuds sont égaux au bit.
  - ZH.f32 gardé au bit : −4,99 m NM, soit la cote marine à 4 cm près.
  - **Décision pour ETDEL** : ZH = zéro des cartes (cote marine). L'autre voie, la BM du coefficient 120 du § 7.3.4, le mettrait 2 à 3 m plus haut à Caudebec, d'après les BM observées.
  - `maree_controle` et `maree_reelle` passent ; `ports.json` inchangé.
- **Eau de la base** :
  - Surfaces OSM `relation/4107891` et `12043191` (`[seine]` de `region_manche.toml`) : 6,93 km² dans `base`, 9,44 km² dans `base_seine_aval` (BSAV).
  - Fonds au MNT de façade : −7 à −16 m NM sur l'axe. Berges et îles gardées.
  - `base` au transformateur exact, hors du fleuve : à terre 1 mm en médiane (0,39 m au plus) ; en mer 5 mm en médiane (5,7 m au plus, à Antifer).
  - Couture `base`/`base_fecamp` en mer : 5 mm au plus, contre 0,79 m avant.
  - Les MNT de Fécamp et de Dieppe sont inchangés.
- **Cellules** :
  - XX3SEINE passe en édition 2 (`d7ee0eb1…`), mêmes octets aux deux passes.
  - Les cellules des maîtres, XX3FECAM et XX3DIEPP gardent leurs octets.
  - Pas de cellule pour BSAV : l'exporteur s'arrête sur M_COVR. Le bord Sud de la tuile tombe à 2 unités de 1e-7°, pour 1,5 admise.
- **Monde 6838d448b9aa** :
  - `grilles`, `donnees_moteur` et `paquet` : deux passes, mêmes octets.
  - `monde --controle` en entier : 339 fichiers aux mêmes SHA-256, mais **ses contrôles ne sont pas allés au bout**. Il s'arrête sur `controler_ouvrages` : 106 écarts à l'ancien découpage de Pytheas, déjà là avant (`ouvrages.glb` et `flottants.glb` inchangés).
  - J'ai rejoué à part les contrôles suivants : placements et habillage passent. Le sol de `le_havre` s'écarte de l'ancienne image d'une unité de couleur. L'écart existait déjà : même pixel dans le monde de `chantiers\pyramide`.
  - **Recette CONFORME 38/38, preuve 27/27.**
- **Moteur** (`chantiers\pyramide`, rien changé) :
  - Une zone du monde a une marée fixe : ZH du monde (−4,79) + `maree_m`, sans aucun courant.
  - Avec le monde de ce chantier : à 22 km, la maille est à terre ; à 24 km, elle est hors du monde (41 m).
  - Avec le monde neuf : 7,5 m + `maree_m`.
  - VE et ME à Port-Jérôme : Honfleur à plat (BM −3,96 m NM, courant 0). La vraie BM est vers −2,7 m.
  - Chantier à ouvrir : la marée du monde évaluée par le serveur, des harmoniques du fleuve tirées de Hub'Eau, et un courant (CurviSeine, non téléchargé).
- **Commit** `c09ee43` sur `chantier/3D` : 12 fichiers, aucun MNT.
- **Pour l'agent principal** :
  - questions 47 à 49 ;
  - commentaire « toute à terre » dans `config/monde.toml` ;
  - tolérance M_COVR de l'exporteur ;
  - `base_bessin` non recontrôlé après la retouche du liseré de `base_fonds`.

## Références
Utilisés :
- tâche et journaux `monde_base_256_174`, `monde_plusieurs_bases`, `monde_raccord_256_174`, `monde_manche_telechargements` et `monde_seine` ;
- `docs/30_monde.md` § 7.3.4, 7.5.1, 7.6.4 et 7.7, questions 47 à 49 ;
- Hub'Eau Hydrométrie ;
- SHOM : RAM 2025, REFMAR, BathyElli v2.1, HOMONIM ;
- OSM (Geofabrik ; Overpass) ;
- Copernicus NWSHELF ;
- `zone.py` et `champs.py` de `chantiers\pyramide`.

Utiles : carte SHOM 7419 ; CurviSeine/ARES (Ifremer) ; `docs/90_organisation.md` § 14.6.

Vues : `captures\monde_base_256_174\seine_en_eau\` : `01_tuile_9_256_174_vue_de_haut.png`, `02_profil_niveaux_seine.png`, `03_mnt_base_avant_apres.png`.
