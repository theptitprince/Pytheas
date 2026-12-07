<!-- ETDEL © 2026 — journal de la tâche monde_base_255_172 (agent monde_socle, voie du large, 23/11/2026) -->
# Tuile 9/255/172 (le large du Sussex), en base : `base_large_sussex` au monde
- **Départ** (copie `manche_large`, 3a4cab7, arbre propre) : monde b015474d5fd6, 15 MNT de base présents ; recette et preuve non rejouées, comme demandé. Les quatre chemins réservés à la fusion (MNT, dérivés et aperçus de `base_large_havre`, XX3LHAVR.000), relevés au départ et à la fin : mêmes SHA-256, mêmes dates.
- **Fenêtre `base_large_sussex`** (BLSU, rang 51), toute la tuile : de 0,703125° O à 0°, de 50,2893393° N à 50,7364552° N (borne 50,73645514° N arrondie au Nord sur la grille de 1e-7°). Son côté Sud reprend les 86 sommets du côté Nord de LHAVR, sans jonction en T. Coins Nord : NO [544 489,69 ; 609 905,24] et NE [594 123,10 ; 610 554,42], à reprendre par 9/254/172 et 9/256/172. Rectangle 544–596 km × 560–611 km ; transformateur exact, `[mentions]` complètes.
- **Couverture** : aucune terre. Côte la plus proche à 4,04 km de la tuile (Selsey, 50,7569° N 0,7503° O, Overpass `solent_sussex`, way/576892298) ; aucune voie n'entre. Le `.pbf` de la fiche (haute Normandie, comme LHAVR) ne couvre pas le Sussex : la preuve « toute en mer » est cette mesure, dite dans la fiche.
- **Fonds** : HOMONIM NM seul, sur 100 % de la tuile, eaux anglaises comprises (314 241 pixels, aucun sans donnée ; ni couture ni comblement à la vue 01). MNT 824829cd, mêmes octets en deux passes : −82,93 à −3,68 m NM. Le plus haut fond, aux Owers (50,662° N 0,680° O), est à 0,88 m sous le ZH du lieu ; estran 0 km².
- **Cellule XX3LSUSX éd. 1** (e63dfcc8, mêmes octets en deux passes) : 248 DEPARE, 247 DEPCNT, 161 sondes. Couture LHAVR/LSUSX : mer égale au bit (16 032 mailles), tranches concordantes sur 50,1 km, 3 isobathes de 50 m avec pendant à 0,00 m. Les autres cellules gardent leurs octets ; seul `CATALOG.031` change.
- **Téléchargements** : aucun ; registre inchangé.
- **Tuiles de 11** : aucune. Les 16 sont en mer, la plus proche de la côte (1020/688) à 4,04 km, les autres à 5,5 km et plus.
- **Mailles sans source** : 0 à tous les niveaux ; `grilles --controle` passe du premier coup.
- **Outils communs** : aucun changement.
- **Monde 3045ee1eb73d** (avant b015474d5fd6) : `monde.toml` reçoit le rang 51, la fenêtre en fin de `base` et `[255, 172]`, avec les commentaires datés « voie du large ». Chaîne entière passée : `monde --tuile` (136 fichiers) et `monde --controle` (359 fichiers), chacun en deux passes aux mêmes SHA-256.
- **Recette CONFORME, 0 échec sur 248 ; preuve 27/27.** Le `paquet` relancé garde la version ; disque = manifeste (809 fichiers, 16 cellules). Face au départ : 6 fichiers neufs (XX3LSUSX, les grilles et le `terrain.glb` de 9/255/172), 4 changés (`CATALOG.031`, `mentions.md`, `monde.json`, `index.json`).
- **Pour Fable** :
  - le `terrain.glb` de 9/255/172, tuile d'eau : 4 nœuds de 200 m aux Owers (jusqu'à −4,22 m NM) dépassent le ZH unique du monde (−4,79 m, `le_havre` ; `monde.py`, l. 409), alors qu'ils restent sous le ZH du lieu ;
  - une petite isobathe rectangulaire vers x 583 500, y 569 600 (vue 02), peut-être un motif de HOMONIM ;
  - les sondes de LSUSX jusqu'à 352 m du bord, face à LHAVR sans sonde ;
  - les bords Ouest, Nord et Est, sans voisine.
- **Commit `20013a6`** sur `chantier/manche_large` : `monde.toml`, `base_large_sussex.toml`, `maitres/base_large_sussex/maitre.gpkg`, aucun MNT. Conflit attendu à la fusion sur `base = [...]`. Vues (`captures\monde_base_255_172\`) : `01_tuile_9_255_172_vue_de_haut.png`, `02_cellule_XX3LSUSX_relue_avec_voisines.png`.
## Références
Utilisés : tâches `monde_base_255_172`, `monde_voies_regles` ; journaux `monde_base_255_173`, `monde_raccord_255_173`, `monde_base_256_173`, `monde_outils_tuile` ; `docs/30_monde.md` § 7.4.2, 7.5.2, 7.6.4, 7.12 ; outils `base_terre`, `base_fonds`, `base_couture`, `derives`, `exporteur`, `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve`, `pyramide` ; HOMONIM NM et PBMA du SHOM, RAM 2025, `maree/ZH.f32` et `PM95.f32`, OSM Geofabrik haute Normandie, Overpass `osm_overpass_etendue` (Solent et Sussex, Sussex et Kent).
Utiles : `docs/90_organisation.md` § 14.6.
