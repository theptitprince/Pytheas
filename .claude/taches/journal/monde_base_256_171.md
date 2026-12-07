<!-- ETDEL © 2026 — journal de la tâche monde_base_256_171 (agent monde_socle, voie de la côte anglaise est, 25/11/2026) -->
# Tuile 9/256/171 (de Seaford à Hastings) : `base_hastings` au monde ; monde 7dfde1f089d4, commit 8fc71a8
- **Départ** (`manche_angl_est`, bf59821, arbre propre, monde 2f19920e740e) : les 28 MNT recopiés sont à l'empreinte de leur fiche. Recette CONFORME, 0 échec sur 444. La preuve, lancée à 12 h 42, a été arrêtée à 12 h 43 pour la plage de calme du radar, puis rejouée après le feu vert : 27/27.
- **Téléchargements** (accord du 25/11/2026, sans compte, une ligne en fin de `TABLE` et une en fin de `registre.csv` pour chacun) : `osm_geofabrik_east_sussex` (22 404 928 o, données OSM du 24/11/2026 21:21 UTC) ; `emodnet_bathymetrie_angleterre_est` (3 539 360 o, EPSG:4326, de 50,730 à 51,180° N et de 0,710° O à 1,409° E) ; `osm_geofabrik_west_sussex` (50 173 441 o, inscrit, non employé). Mentions pour « À propos » : « © contributeurs OpenStreetMap ; découpage Geofabrik GmbH » (ODbL 1.0) ; « EMODnet Bathymetry Consortium » (CC-BY 4.0) ; « Contains OS data © Crown copyright and database right 2026 ».
- **Fenêtre `base_hastings`** (BHAS, rang 90, cellule XX3HASTI éd. 1, 74e3c1cf, deux exports aux mêmes octets) : toute la tuile, bord Nord à 51,1793430° N (arrondi vers le Nord). Sommets de la limite :
  - Sud : les 86 sommets Nord de BBHD, repris tels quels ;
  - Ouest (0°) : [593247.92 ; 659821.59] et [594123.10 ; 610554.42] ;
  - Est (0,703125° E) : [642411.65 ; 660925.27] et [643748.25 ; 611668.46].

  Maître 4aac66c3, MNT 4aaa11c8 (deux passes aux mêmes octets). Couture avec XX3BEACH : côtes à 0,0 mm ; mer (15 383 mailles) et terre (503) égales au bit ; isobathes à 0,00 m, sauf un bout de l'isobathe de 20 m de BBHD à 350 m de son pendant ; tranches discordantes sur 43 m de 49,6 km.
- **Terre** : OS Terrain 50, 37 dalles TQ et TV, bilinéaire. Le niveau moyen en ODN vient de Brighton Marina (+0,30) et Hastings Pier (+0,17) (CCO 2026), interpolés de +0,17 à +0,30 m (`# ESTIME`, comme BBHD). Trait de côte : extraits Overpass `sussex_kent` et `solent_sussex`, ce dernier ajouté pour la côte à l'ouest de 0°, que le premier coupe. Il est porté à la PM95 du lieu (3,03 à 3,73 m) : 121,7 km² de terre relevés, 1,72 m en moyenne. Comblé à terre : 0 %. Relief contrôlé :
  - Seaford Head : MNT 84,9 m NM, poste OS 86,2 m ODN, Pub 191 83 m ;
  - Fairlight Down : 174,2 m NM, 174,5 m ODN, Pub 191 172 m ;
  - Seven Sisters : crête à 95,7 m NM (poste OS 92,7 m) à 50,7498° N 0,2011° E ; aucune hauteur publiée lue.
- **Mer et sources** :
  - MNT de façade HOMONIM NM ;
  - EMODnet sur les 22 525 mailles sans MNT de façade (frange côtière, port de Newhaven, l'Ouse), au ZH du lieu, ses pixels au-dessus de la PM95 non lus ;
  - comblé : 803 mailles dans la fenêtre (0,12 %), 77 au-dehors ;
  - carte du SHOM : seule `France1-12` couvre la tuile, aux niveaux 9 à 12, sous le niveau 14 ; aucun relevé.
- **Cours d'eau et ports** (`[eau.classement]`, sources : Pub 191 de 2022 § 7.12 à 7.15, OSM) :
  - simulé : Newhaven (« commercial vessels and cross-channel ferries » ; East Quay 510 m, 4,5 à 5 m ; North Quay 360 m, 2,1 m), à travers le pont tournant jusqu'au bout de North Quay ;
  - décor : la marina de Newhaven et l'Ouse en amont de North Quay (barrière 50,80350 N, de 0,04693 à 0,04821 E) ; Sovereign Harbour, plaisance, avec ses bassins à écluse notés, sans `[[plans_eau]]` ;
  - à terre : la Cuckmere, Pevensey Haven et les fossés des Levels, les réservoirs ;
  - aucun port à Hastings, Bexhill ou Seaford.

  L'Ouse est en eau (`[eau].rivieres`, relation/3343316) : 13,8 ha, du pont tournant à 50,807° N. Elle n'a ni carte ni Litto3D, donc son fond est celui d'EMODnet. Il est plus haut que la Pub 191 (côté sûr) : 0,5 à 2,3 m au-dessus du ZH devant East Quay, de −1,4 à +3,9 m à North Quay, contre 4,5 à 5 m et 2,1 m sous le zéro.
- **ZH et PM95 du lieu** (question 59, `monde.py` non touché). ZH du lieu de −4,18 à −3,48 m, PM95 de 3,03 à 3,73 m.
  - Eau au-dessus du ZH du monde (−4,79) mais sous le ZH du lieu : 754 ha dans `fonds_25` de 9/256/171, pour un vrai estran de 1 189 ha.
  - Dans les tuiles de 11 : 1027/686 131 ha, 1024/687 168 ha, 1025/687 165 ha, 1026/687 262 ha, 1027/687 21 ha ; 1026/686 aucun.
  - Terre sous le seuil fixe de 3,15 m, peinte en estran : 19,7 km² (`fonds_25`), dans la vallée de l'Ouse, où la PM95 tombe à 3,03 m : 1024/686, tuile restée au niveau 9 (10,6 km²), et 1024/687 (8,3 km²).
  - Les Pevensey Levels sont relevés à la PM95 du lieu, de 3,3 à 3,7 m, au-dessus de 3,15 : non peints.
  - `terrain.glb` : 2,56 Mo (9/256/171), de 0,89 à 2,43 Mo (tuiles de 11).
- **Tuiles de 11** : six entrent, celles qui portent la côte ou de l'estran au-dessus du ZH du lieu :
  - 1024/687 (Newhaven, Seaford, 24,1 km de côte), 1025/687 (Seven Sisters, Eastbourne, 19,0 km), 1026/687 (Pevensey, Bexhill, 12,9 km), 1027/686 (Hastings, Fairlight, 15,3 km), 1026/686 (0,6 km, 77 mailles d'estran) ;
  - 1027/687, toute en mer à 0,1 km de la côte, avec 290 mailles au-dessus du ZH du lieu.

  Les dix autres sont toutes à terre : 1025/686 à 3,5 km de la côte, 1024/686 à 4,5 km, les autres à 6,7 km au moins.
- **Mailles sans source** : aucune (`grilles --controle` passé au premier passage).
- **Outils communs** :
  - `base_terre.py` : `lire` prend la clé de `[sources]` à lire ; `surfaces` lit `[sources].osm_eau` si la fiche la porte, `osm` sinon ;
  - `base_fonds.py` : `fonds_rivieres` saute une rivière sans `[eau.carte]` ni `litto3d`, qui garde le fond de mer. Aucune autre fiche n'est dans ce cas : il ne s'applique que là où l'outil s'arrêtait jusqu'ici ;
  - preuve des mêmes octets (maître face à git, MNT à l'empreinte de la fiche) sur `base_beachy_head`, `base_caen` et `base_opale_sud` ;
  - `telecharger.py` et `registre.csv` : trois lignes en fin de fichier chacun.
- **Monde** (tuiles 9/256/171 et les six de 11) : `grilles --controle`, `monde --tuile --controle`, `donnees_moteur`, `paquet`. **Recette CONFORME, 0 échec sur 458 ; preuve 27/27**. `monde --controle` : deux passes aux mêmes SHA-256 sur 558 fichiers, 380 bords communs aux mêmes sommets, dont 9/256/171–9/256/172 (255). `paquet` relancé : même version 7dfde1f089d4, disque = manifeste (1 340 fichiers, 33 cellules).
- **Pour le raccord** :
  - le fond EMODnet du port de Newhaven, découvrant là où la Pub 191 dit 4,5 à 6 m ;
  - les barrières de la marina et de Sovereign Harbour, lues sur les contours OSM (`# ESTIME`) ;
  - le bout de l'isobathe de 20 m à 350 m de son pendant au bord Sud ;
  - la vallée de l'Ouse peinte en estran (question 59) ;
  - le niveau moyen en ODN interpolé de deux marégraphes, à reprendre aux bords Ouest et Est ;
  - l'emprise de l'extrait Overpass `sussex_kent`, qui s'arrête à 51,05° N : la tuile y est toute à terre.
- **Commit 8fc71a8** sur `chantier/manche_angl_est` : `monde.toml`, `base_hastings.toml`, `maitre.gpkg`, `base_terre.py`, `base_fonds.py`, `telecharger.py`, `registre.csv`. Aucun MNT, aucune donnée OS, OSM ou EMODnet. Vues dans `captures\monde_tuiles\9_256_171\` : 01 la tuile vue de haut, 02 Newhaven (eau, barrières), 03 la jointure XX3HASTI / XX3BEACH.
- **Non fait, non vérifié** :
  - rien vu en 3D ;
  - sol et estran des tuiles de 11 non regardés à l'œil ;
  - les terrains voisins changés (9/256/172 et 11/1025/688), jugés seulement par les bords de `monde --controle` ;
  - la hauteur des Seven Sisters face à une source publiée ;
  - les fonds de Newhaven, non relevés sur une carte (pas de carte au niveau 14) ;
  - la couture terre de BBHD avec 9/255/171 et 9/257/171, absentes.
## Références
Utilisés : tâches `monde_base_256_171`, `monde_voies_regles`, `monde_base_256_172` ; journaux `monde_base_256_172`, `monde_raccord_256_172`, `monde_raccord_ext_nord`, `monde_cours_eau_classement`, `monde_base_257_173` ; `docs/30_monde.md` § 7.3.4, 7.4.1, 7.4.2, 7.5.2, 7.6.4, 7.12, questions 45, 56, 59, 60, 62 ; outils `base_terre`, `base_fonds`, `base_couture`, `derives`, `exporteur`, `telecharger`, `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve`. Données : OS Terrain 50, OSM (Overpass `sussex_kent`, `solent_sussex` ; Geofabrik `east-sussex`), HOMONIM NM et PBMA, EMODnet DTM, `maree/`. Consultés : NGA, Pub 191, 20e éd., 2022, § 7.12 à 7.15 ; CCO « Tide Predictions 2026 » et PSMSL (repris de BBHD) ; Wikipédia « Seven Sisters, Sussex » (aucune hauteur).
Utiles : `docs/90_organisation.md` § 14.6 ; carte UKHO de Newhaven (non disponible).
