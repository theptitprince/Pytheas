<!-- ETDEL © 2026 — journal de la tâche monde_base_253_174 (agent monde_socle, voie de l'extrême sud, 22-23/11/2026) -->
# Tuile 9/253/174 (Cherbourg, la Hague, côte Ouest du Cotentin jusqu'au Rozel), en base
- **Point de départ** (copie `manche_ext_sud`, edb5bce) : `build/monde` est à 1c1ef0a3d43e et les 18 MNT sont là. Recette `--monde` CONFORME, 0 échec sur 220 ; preuve 27/27. La preuve de départ n'est pas propre : sa seconde passe a relu `monde.toml`, que j'avais déjà changé, et a jugé `base_hague` sans cellule. Celle du monde final, plus bas, est propre.
- **Fenêtres, bornes, couverture et cellules** : les deux fenêtres couvrent toute la tuile et s'arrêtent exactement sur 1,40625° O. Bornes par `pyramide.bornes(9, 253, 174)`, transformateur exact, `[mentions]`, coupe à 49°45' N comme `base_bessin` et `base_large_barfleur`.
  - **`base_hague`** (BHAG, rang 80) : de 2,109375° O à 1,40625° O, de 49,3823727° N (arrondi au Sud) à 49°45' N. Maître 04396b03, MNT beecda8f (RGE ALTI 5 m sur 49,5 %, MNT de façade 50,2 %, comblé 0,07 %), **XX3HAGUE éd. 1** (ce9904eb).
  - **`base_large_hague`** (BLHA, rang 81) : de 49°45' N à 49,8379825° N, toute en mer. MNT 13151284, **XX3LHAGU éd. 1** (874e7b96).
  - Deux passes aux mêmes octets. Couture : mer à écart nul, isobathes à 0,00 m sauf deux (331 et 210 m), tranches discordantes sur 251 m de 50,7 km.
  - `base_cherbourg` et `base_large_cherbourg` ne sont pas touchées. Le RGE ALTI à 25 m est retiré de la fiche : il n'ajoutait aucune maille.
  - Niveau moyen tiré de neuf sites des RAM. Goury, à 0,233 m IGN69 (RAM 2025, rattachement de 1984) contre 0,639 m à Herqueville à 6 km, est gardé tel que la source le donne.
- **Ports et cours d'eau** (`[eau.classement]` de `base_hague.toml`, Pub 191 20e éd. § 3.44 et 4.31 à 4.33 ; ni `rivieres` ni `biefs`, le maître ne bouge pas) :
  - **simulés** : les deux rades, le port de commerce (quais de France, de Normandie, des Flamands, rouliers) et le port militaire, sans poste (cinq postes de la digue du Homet sont ouverts au commerce) ;
  - **décor** : Chantereyne, l'avant-port et le bassin du Commerce, et la Divette, en terre au maître, barrières futures notées « vers ». Pour le bassin du Commerce, la Pub 191 donne un gabarit de 110 m, mais le guide d'escale de la ville n'y montre que 3 pontons et 33 places de plaisance. En décor aussi : Omonville (barrière de 321 m), Goury (68 m) et Diélette (77 m), barrières contrôlées en eau ;
  - **`[[plans_eau]]`** : aucun. Bassins Charles X et Napoléon III à vérifier sur la carte ;
  - **fonds de la rade** : MNT de façade seul. Sous le ZH : passe de l'Ouest 11,7 m, darse Transatlantique 10,6 m, cercle d'évitage 7,5 m (dragué à 11 m), passe de l'Est 7,2 m (4,3 m d'après la Pub 191). La digue Centrale (19 m de large) n'a que 129 mailles de terre au 25 m et disparaît au 11 et au 9 ; estran le long des digues.
- **Tuiles de 11** (même règle qu'avant : une tuile qui porte la côte entre, une tuile de mer reste au 9 quelle que soit sa distance, comme 11/1026/695 et 11/1029/694) : 1012/696 (Gros du Raz, 1,1 km de côte), 1013/696 (Jardeheu, 1,7 km), 1012/697 (Goury, 11,6 km), 1013/697 (Omonville, 30,6 km), 1014/697 (Cherbourg, 45,8 km), 1015/697 (jusqu'à Fermanville, 28,1 km), 1013/698 (Diélette, 22,8 km), 1013/699 (jusqu'au Rozel, 14,1 km). Restent au 9 : quatre tuiles en mer, de 2,1 à 4,7 km de la côte, et quatre toutes à terre.
- **Mailles sans source** : 0 à tous les niveaux (`grilles`, recette).
- **Outils communs** : seul `outils/monde_socle/base_terre.py` change, dans `controler`, sans toucher aux sorties. Le contrôle « terre à gauche » écarte les îlots OSM de moins de 100 m² rendus à l'eau (118 segments au Gros du Raz) et les replis plus étroits que la sonde (3). Les 14 maîtres de base existants, refaits, gardent leurs octets. Aucun téléchargement ; `registre.csv` et `telecharger.py` n'ont pas changé.
- **Monde 095e12ff7af9** :
  - `grilles --controle` passe au premier lancement (8 tuiles de 9, 43 de 11).
  - `monde --tuile` (9/253/174 et les 8 de 11) `--controle` : 144 fichiers ; 9/254/175, voisine par un coin, est refaite aussi.
  - `donnees_moteur` et `paquet` passent (16 cellules).
  - **Recette CONFORME, 0 échec sur 248** (8 contrôles non faits, sur les fenêtres sans cellule).
  - **Preuve 27/27.**
  - `monde --controle` passe : 367 fichiers aux mêmes octets en deux passes, bords identiques.
  - `paquet` relancé : même version, disque = manifeste.
  - **L'île** : aucun outil ne l'a refusée ; les points hors du monde ne sont pas jugés.
- **Bords Sud et Ouest** : à l'Ouest, rien que la mer ; la terre la plus proche est à 11,0 km, et Aurigny est hors de la tuile. Au Sud, la côte coupe le bord à 1,80833° O (Hatainville) et la terre court jusqu'au méridien Est (29,2 km) ; la carte s'arrête net en attendant 9/253/175.
- **Raccord avec 9/254/174** (`base_val_de_saire` et `base_large_cosqueville`, lues non commitées dans `manche_sud`) :
  - coins communs à 49°45' N et à 49,8379825° N ;
  - au Sud, elles partent 11 mm plus haut (49,3823728° N), face au coin de `base_douve`, sans aire commune ;
  - la côte coupe le méridien à 49,70263° N : bouts de côte à apparier ;
  - les sites des RAM diffèrent : couture à terre attendue ;
  - `monde.toml` : conflits sur la fin de `base` et sur les rangées 696 à 699 de `tuiles_11`.
- **Commit** sur `chantier/manche_ext_sud`, sans MNT :
  - c312676 : `monde.toml`, les deux fiches, les deux `maitre.gpkg`, `base_terre.py` ;
  - 1403b22 : barrière de Goury, monde inchangé.

  Vues : `captures\monde_base_253_174\01_tuile_9_253_174_vue_de_haut.png`, `02_cellule_XX3HAGUE_relue.png`, `03_rade_de_cherbourg_XX3HAGUE.png`.

## Références
- **Utilisés** :
  - tâches `monde_base_253_174`, `monde_voies_regles`, `monde_manche_tuiles` et `monde_base_254_174` ;
  - journaux `monde_base_254_175`, `monde_raccord_254_175`, `monde_base_257_173`, `monde_cours_eau_classement`, `monde_base_bessin`, `monde_outils_tuile` et `monde_base_extension_preparation` ;
  - `docs/30_monde.md`, § 7.4.2, 7.5.2, 7.6.4 et 7.12 ;
  - les outils de la chaîne ;
  - OSM basse Normandie (02/11/2026), RGE ALTI 5 m, HOMONIM, RAM 2025, marée Copernicus ;
  - NGA Pub 191, 20e éd., 2022 ;
  - guide d'escale des ports de Cherbourg (cherbourg.fr) et Figaro Nautisme (résumés de recherche).
- **Utiles** : `docs/90_organisation.md` § 14.6 ; carte du SHOM 06-StVaast-Anglos-Grandville d'ETDEL (non lue).
