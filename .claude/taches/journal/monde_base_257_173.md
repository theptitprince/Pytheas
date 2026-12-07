<!-- ETDEL © 2026 — journal de la tâche monde_base_257_173 (agent monde_socle, voie nord, 22/11/2026) -->
# Tuile 9/257/173 (de Saint-Valery-en-Caux à Dieppe et au Tréport, et le large), en base
- **Départ** (copie `manche_nord`, c061611) : `build/monde` copié depuis `chantiers\3D` (robocopy, code 1) à **fae84748b4c2**, avec `build/derives` et `build/enc`. Le MNT de `base_large_barfleur` manquait ; je l'ai recopié (61ab1bfa). La recette `--monde` de départ passe : CONFORME, 0 échec sur 164. **La preuve de départ s'est arrêtée avant de juger, et je ne l'ai pas rejouée.** Cause : `monde.toml` portait déjà le rang 22 alors que la fiche de `base_large_dieppe` n'existait pas encore.
- **Fenêtres** : `base_dieppe` couvre la tuile jusqu'à 1°24' E et 50°15' N. Il manquait deux bandes : 1°24' E à 1,40625° E (447 m de large, avec la côte et la terre de Mers-les-Bains, dans la Somme), et 50°15' N au bord Nord, toute en mer. Les fiches pilotes `base_somme` et `base_large_somme` débordent des tuiles du monde. J'ai donc fait deux fenêtres bornées sur la tuile, comme `base_large_caux` :
  - **`base_mers`** (BMER, rang 21) : maître d21b2206, MNT 434e907f, **XX3MERSB éd. 1** (7d14aec1) ;
  - **`base_large_dieppe`** (BLDI, rang 22) : maître bea481c4, MNT 35f6418b, **XX3LDIEP éd. 1** (4beb0ab9).

  Chacune redonne les mêmes octets en deux passes. Aucune jonction en T, sauf le coin Sud-Ouest de `base_mers`, posé sur le méridien droit de `base_dieppe`. Aucun téléchargement (dalles RGE ALTI 580000_697/698/699 et extrait Picardie déjà au disque). La tuile 9/258/173 prendra le reste de la côte à partir de 1,40625° E.
- **Cellules** : XX3DIEPP est déjà au monde en éd. 1 et ne change pas (monde 8ce9d054). Son maître (c6e13380), son MNT (b95b9eb8) et sa cellule (b759a657) se refont aux mêmes octets.
  - Manifeste comparé à celui de `chantiers\3D` (feec0311874c ; la tâche visait fae84748b4c2) : les 12 cellules existantes sont identiques.
  - 25 fichiers neufs : 2 cellules, 9/257/173 et six tuiles de 11.
  - Changés : `CATALOG.031`, `index.json`, `monde.json`, `mentions.md` et 4 `terrain.glb`. `maree/*` diffère aussi, mais vient de `chantiers\3D`, dont `maree/` a changé depuis c061611 ; rien de moi.
- **Coutures** (4 paires) : mer égale au bit partout.
  - `base_dieppe`/`base_mers`, terre : 2 cm d'écart médian, 3,9 cm au plus. Le niveau moyen de `base_mers` vient du seul site RAM « Le Tréport ».
  - Tranches discordantes : 10 m sur 45,8 km (`base_dieppe`/`base_mers`) et 130 m sur 49,7 km (`base_dieppe`/`base_large_dieppe`, 23 croisements d'isobathes).
- **Ports et cours d'eau** : classés dans `[eau.classement]` de `base_dieppe.toml`, sans clé `rivieres` ni `biefs`, donc rien ne bouge au maître. Sources : Pub 191 de la NGA (20e éd., 2022, § 6.5, 6.7, 6.9), carte du SHOM d'ETDEL, OSM.
  - **Simulé** : avant-port et arrière-port de Dieppe ; bassins du Canada et de Paris (écluse) ; avant-port du Tréport ; port du Commerce du Tréport (porte).
  - **Décor**, chacun derrière une barrière WGS84 : bassin Duquesne ; port de pêche et de plaisance du Tréport ; canal maritime ; Saint-Valery-en-Caux.
  - **Saint-Valery-en-Caux en décor, par choix.** La Pub 191 dit « small coasters », mais la carte, OSM et les fiches actuelles du port ne montrent que plaisance et pêche.
  - Arques, Béthune, Eaulne, Bresle, Saâne et Dun : à terre, en décor.
  - **À porter dans des `[[plans_eau]]`** : les bassins Canada et Paris, et le port du Commerce du Tréport (positions des portes dans la fiche).
  - `maree_cours_eau.autres_simules` ne fait qu'afficher les noms simulés (l. 609) ; ils n'entrent ni dans `fleuves.json` ni dans `plans_eau.json`.
- **Tuiles de 11** : six côtières, mesurées sur les maîtres : 1028/695, 1029/695, 1030/695 (Dieppe), 1030/694, 1031/694, 1031/693 (Mers, 2,15 km² de terre). Restent au 9 : neuf en mer (1029/694 à 2,5 km de la côte) et 1031/695, toute à terre.
- **Mailles sans source** : 0 à tous les niveaux (`grilles --controle` et recette). **Outils communs** : aucun changement.
- **Monde** : chaîne enchaînée `grilles --controle`, `monde` complet, `donnees_moteur --monde --controle`, `paquet --monde --controle`, recette, preuve, `monde --controle`, puis `paquet` de nouveau.
  - Le premier `paquet` s'est arrêté : `base_mers` nommait le dossier de relief `baie_de_seine` sans le jeu à `[mentions]`. Je l'ai retiré de la fiche ; le MNT reste identique.
  - **Recette CONFORME, 0 échec sur 192 ; preuve 27/27 ; `monde --controle` passé ; `paquet` relancé après : même version, disque = manifeste (784 fichiers, 14 cellules). Monde ff7957411443.** Le défaut de lecture au bord du monde ne s'est pas déclenché.
- **Pour Fable** :
  - Le bord Est, à 1,40625° E : la côte de Mers y quitte le monde, et `base_mers` est une bande de 447 m qui porte une côte.
  - Le bord Sud : 9/257/174 est absente, donc `base_dieppe` déborde hors du monde.
  - La couture de terre de 2 cm entre `base_dieppe` et `base_mers`.
  - 1029/694 reste au 9, à 2,5 km de la côte.
  - Le choix du décor pour Saint-Valery-en-Caux.
- **Vues** (`captures\monde_base_257_173\`) : `01_tuile_9_257_173_vue_de_haut.png`, `02_cellules_XX3MERSB_XX3LDIEP_relues.png`, `03_jointure_cellules.png`.
- **Commits** sur `chantier/manche_nord`, aucun MNT :
  - `0c55717` : `monde.toml`, `base_dieppe.toml`, `base_mers.toml`, `base_large_dieppe.toml`, les deux `maitre.gpkg` ;
  - le suivant : la barrière de Saint-Valery recalée sur les sommets du trait de côte (classement seul, monde inchangé).
## Références
Utilisés : tâches `monde_base_257_173`, `monde_voies_regles`, `monde_manche_tuiles` ; journaux `monde_base_256_173`, `monde_raccord_256_173`, `monde_cours_eau_classement`, `monde_base_extension_preparation`, `monde_outils_tuile`, `monde_base_par_lot_plan` ; `docs/30_monde.md` § 7.5.2, 7.12 ; outils `base_terre`, `base_fonds`, `base_couture`, `derives`, `exporteur`, `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve`, `pyramide`, `maree_cours_eau` (lu) ; OSM haute Normandie (02/11/2026) et Picardie (01/11/2026), RGE ALTI (ign_rge_alti_base), HOMONIM NM, RAM 2025 ; NGA, *Sailing Directions (Enroute) Pub 191, English Channel*, 20e éd., 2022 ; cartes du SHOM de la collection d'ETDEL (02-StValery-LeTreport, 03-LaHeve-StValery) ; fiches de ports (Figaro Nautisme, Seine-Maritime Tourisme, résumés de recherche).
Utiles : `docs/90_organisation.md` § 14.6 ; `docs/30_monde.md` § 7.6.6.
