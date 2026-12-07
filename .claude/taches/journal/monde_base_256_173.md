<!-- ETDEL © 2026 — journal de la tâche monde_base_256_173 (agent monde_socle, voie nord, 22/11/2026) -->
# Tuile 9/256/173 (côte du pays de Caux de Fécamp à Saint-Valery-en-Caux, et le large), en base
- **Départ** (copie `manche_nord`, 21e575e) : monde a92d56fa00c4, comme `chantiers\3D` ; recette CONFORME 0/136, preuve 27/27, `monde --controle` passé (37 min, manifeste inchangé). Pendant la recette de départ, j'écrivais dans `build/enc` et `build/derives` (zone neuve hors du monde), sans effet sur elle.
- **Sources** : aucun téléchargement. Le disque couvre tout : HOMONIM NM (mer), OSM haute Normandie, RGE ALTI (terre, déjà dans `base_fecamp` et `base_dieppe`), RAM, surfaces de marée, carte du SHOM d'ETDEL (03-LaHeve-StValery), Pub 191 (20e éd., 2022).
- **Fenêtres** : `base_fecamp` et `base_dieppe` couvrent la tuile jusqu'à 50°15' N, côte comprise. Il manquait la bande de 50°15' N à la borne Nord, toute en mer : **`base_large_caux`** (BLCA, rang 20). Elle va de 0° à 0,703125° E, comme `base_caen`, et monte jusqu'à 50,2893393° N (borne Nord arrondie au Nord sur la grille de 1e-7°). Jonction en T sur `base_dieppe`, transformateur exact, `[mentions]`, MNT `5d6cd1dc` (100 % MNT de façade, deux passes).
  - Cellule **XX3LCAUX, édition 1**, `3553f22b`, mêmes octets en deux passes : 8 DEPARE, 7 DEPCNT, aucune sonde (bande de 4 km, carrés de 3,6 km).
  - Coutures avec `base_fecamp` et `base_dieppe` : mer égale au bit, tranches concordantes sur 50,1 km.
- **Fiche pilote `base_large_somme` (D3) essayée telle quelle, puis abandonnée** : recette NON CONFORME. Sur 5 mailles à 50,2894° N, 7 m au-delà du bord Nord de la tuile, la carte est 7 cm plus profonde que le fond. Ce fond est une maille de 200 m de 9/256/173 qui déborde du bord, lue par la recette à la maille qui contient le point.
  - Défaut de lecture au bord du monde, non de donnée.
  - Retour à la fenêtre bornée sur la tuile : aucun rang n'a été commité, le rang 20 n'a donc pas été réattribué.
- **Cours d'eau** : un seul sur la côte de la tuile, la Durdent à Veulettes. 20 à 30 m de large, sous la maille du niveau 11 ; sa surface OSM s'arrête à 114 m du trait de côte. Elle reste donc à terre, sans fond à donner.
  - Classée en décor : ni port ni ouvrage sur la carte d'ETDEL (niveau 14), Veulettes absent de la Pub 191 (§ 6.5).
  - Classement en commentaire dans `base_dieppe.toml`, comme la Seulles : TOML analysé identique, maître de `base_dieppe` refait au bit.
  - Le port de Saint-Valery-en-Caux (0,70998° E et au-delà) est dans 9/257/173.
- **Outils communs** : aucun changement.
- **Monde** : `config/monde.toml` reçoit le rang 20, `base_large_caux`, 9/256/173 et 11/1027/695. 1027/695 est la seule tuile de 11 côtière (26,2 km² de terre, 13,7 km de côte) ; 1026/695, en mer à 695 m de la côte, reste au 9.
  - `grilles --controle` puis `monde --tuile 9/256/173 --tuile 11/1027/695 --controle` : 139 fichiers aux mêmes octets, bords identiques. Puis `donnees_moteur`, `paquet`, recette, `paquet`, chacun en deux passes aux mêmes octets.
  - **Monde 92b05483b3ba. Recette CONFORME, 0 échec sur 150. Preuve 27/27. `monde --controle` passé** (347 fichiers, manifeste identique).
  - Face au départ : 10 fichiers neufs (XX3LCAUX, grilles et terrain des deux tuiles). Changés : les `terrain.glb` de 9/256/174, 11/1026/696 et 11/1027/696, qui lisent les nœuds de la tuile neuve au Nord, ainsi que l'index, `monde.json`, `mentions.md` et le catalogue. Toutes les cellules existantes gardent leurs octets.
- **Pour Fable** : le bord 173/174 (terrain refait au Nord) ; la jonction en T de `base_large_caux` à 0,703125° E ; 11/1026/695 au 9 à 695 m de la côte.
  - Toute fenêtre dont la carte dépasse les tuiles de 9 du monde est exposée au défaut de lecture au bord : les fiches pilotes restantes, et `base_large_barfleur` de la voie sud. `base_fecamp` et `base_dieppe` passent sur leurs valeurs, non par construction.
  - Un `derives_u3.gpkg` n'a pas les mêmes octets d'une passe à l'autre (date du GeoPackage, déjà connue) ; seules les cellules ont été comparées.
- **Vues** (`captures\monde_base_256_173\`) : `01_tuile_9_256_173_vue_de_haut.png`, `02_cellule_XX3LCAUX_relue.png`, `03_fonds_25_tuile_9_256_173.png`.
- **Commit** `40677a6` sur `chantier/manche_nord` : `monde.toml`, `base_dieppe.toml`, `base_large_caux.toml`, `maitres/base_large_caux/maitre.gpkg`. Aucun MNT.
## Références
Utilisés :
- tâches `monde_base_256_173`, `monde_voies_regles`, `monde_manche_tuiles` ;
- journaux `monde_manche_inventaire`, `monde_base_255_175`, `monde_raccord_255_175`, `monde_cours_eau_classement`, `monde_outils_tuile`, `monde_base_256_175`, `monde_base_256_174`, `monde_base_par_lot_plan`, `monde_base_extension_preparation` ;
- `docs/30_monde.md` § 7.5.2 et 7.12 ;
- outils `base_terre`, `base_fonds`, `base_couture`, `derives`, `exporteur`, `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve` ;
- données : OSM haute Normandie (02/11/2026), HOMONIM NM, RAM 2025, carte du SHOM d'ETDEL (03-LaHeve-StValery), NGA Pub 191 (20e éd., 2022).

Utiles : `docs/90_organisation.md` § 14.6.
