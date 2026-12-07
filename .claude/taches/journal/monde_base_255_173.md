<!-- ETDEL © 2026 — journal de la tâche monde_base_255_173 (agent monde_socle, voie du large, 22-23/11/2026) -->
# Tuile 9/255/173 (le large au nord de la baie de Seine), en base : `base_large_havre` au monde
- **Départ** (copie `manche_large`, edb5bce) : monde 1c1ef0a3d43e, 14 MNT de base à l'empreinte de leur fiche ; recette `--monde` CONFORME, 0 échec sur 220 ; preuve 27/27. `monde --controle` non rejoué, comme demandé.
- **Couverture** : au sud de 50°15' N, la tuile est dans `base_large_barfleur` (à l'ouest de 0°24' O) et `base_fecamp`. Aucune terre : 0 trait de côte OSM (Normandie) à moins de 1,5 km, aucune `LNDARE_A` dans les trois maîtres. Côte la plus proche à 20,1 km (France, 49,715° N 0,203° E).
- **Fenêtre `base_large_havre`** (BLHA, rang 50), de 0,703125° O à 0° et de 50°15' N à 50,2893393° N. Transformateur exact, `[mentions]` complètes, MNT 3d67f568 (100 % MNT de façade, −68,3 à −45,5 m NM). Sommets communs : les deux de `base_large_caux` à l'Est, ceux à 0,5' de `base_large_barfleur` et `base_fecamp` au Sud. Seule jonction en T : le coin Sud-Ouest, au bord de la tuile, posé sur le côté Nord de `base_large_barfleur`.
- **Cellule XX3LHAVR, éd. 1** (913a21cc) : 51 DEPARE, 50 DEPCNT, aucune sonde ; maître, MNT et cellule aux mêmes octets en deux passes. Coutures : mer égale au bit ; tranches discordantes sur 80 m de 21,6 km (LBARF), 35 m de 28,5 km (FECAM), 15 m de 4,4 km (LCAUX). Les autres cellules gardent leurs octets ; `CATALOG.031` change.
- **Tuiles de 11** : aucune, la tuile est toute en mer (restée au 9, comme 9/255/174).
- **Mailles sans source** : 0 à tous les niveaux et dans `fonds_25` (`grilles --controle` et recette).
- **Outils communs** : aucun changement. `grilles --controle` passe du premier coup : les `fonds_25` des sept autres tuiles ne bougent pas.
- **Monde** (1cdfa23 et a94680a dans la branche : `monde --tuile` suffit) : `monde.toml` reçoit le rang 50, `base_large_havre` en fin de `base` et `[255, 173]`, avec les commentaires « voie du large ». Chaîne passée en entier, `monde --controle` compris (358 fichiers en deux passes). **Monde b015474d5fd6 : recette CONFORME, 0 échec sur 234 ; preuve 27/27.** Le `paquet` relancé garde la version ; disque = manifeste (803 fichiers, 15 cellules).
- **Fichiers face au départ** : 5 neufs (XX3LHAVR et les grilles de 9/255/173, sans `terrain.glb` : toute en mer) ; 5 changés (`CATALOG.031`, `mentions.md`, `monde.json`, `index.json`, `terrain.glb` de 9/256/173, qui lit les nœuds de la tuile neuve à l'Ouest).
- **Terre de la rangée 172**, sur le trait OSM (Overpass `osm_overpass_etendue` du 07/11/2026 pour l'Angleterre, Geofabrik Picardie, Nord-Pas-de-Calais, Haute-Normandie et Kent) ; aucun maître n'en approche.
  - **9/256/172 : de la terre entre**, 0,150 km² à Beachy Head (1,7 km de côte). Point le plus au sud : 50,73442° N 0,24086° E, 227 m sous la borne Nord. **La tuile sort donc de la voie du large** (règles des voies).
  - 9/255/172 : aucune terre ; côte à 4,0 km (50,757° N 0,750° O).
  - 9/257/172 : aucune terre ; côtes à 9,4 km (France, 50,283° N 1,538° E) et 15,0 km (Angleterre, 50,861° N 0,624° E).
- **Pour Fable** :
  - le coin en T de 0,703125° O sur `base_large_barfleur` ;
  - les isobathes de 50 m sans pendant proche : 98 et 166 m vers 9 km du bord LBARF, 124 m (FECAM) et 233 m (LCAUX) au coin de 0°, 50°15' N ;
  - XX3LHAVR sans sonde (limite de `derives.py`, comme XX3LCAUX) ;
  - le bord Ouest : 9/254/173 est absente, et `base_large_barfleur` y déborde.
- **Commit `3a4cab7`** sur `chantier/manche_large` (`monde.toml`, `base_large_havre.toml`, `maitres/base_large_havre/maitre.gpkg`, aucun MNT). Conflit attendu à la fusion sur la ligne `base = [...]`. Vues dans `captures\monde_base_255_173\` : `01_tuile_9_255_173_vue_de_haut.png`, `02_cellule_XX3LHAVR_relue_avec_voisines.png`.
## Références
Utilisés : tâches `monde_base_255_173`, `monde_voies_regles`, `monde_manche_tuiles` ; journaux `monde_base_256_173`, `monde_raccord_256_173`, `monde_base_257_173`, `monde_base_255_174`, `monde_outils_tuile` ; `docs/30_monde.md` § 7.3.7, 7.5.2, 7.12 ; outils `base_terre`, `base_fonds`, `base_couture`, `derives`, `exporteur`, `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve`, `pyramide` ; HOMONIM NM et PBMA du SHOM, RAM 2025, `maree/ZH.f32` et `PM95.f32`, OSM Geofabrik (Haute et Basse-Normandie, Picardie, Nord-Pas-de-Calais, Kent) et Overpass (`osm_overpass_etendue`).
Utiles : `docs/90_organisation.md` § 14.6.
