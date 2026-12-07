<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_habillage (agent monde_3d) -->
# Habillage 3D d'Antifer, étape 10 (agent monde_3d, 24/11/2026)

Copie `chantiers\antifer`, branche `chantier/antifer`, tête `59fb4e3`. Rien n'est commité. Le maître et les gels ne sont pas touchés, et `derives` n'a pas été relancé.

## À trancher : deux règles qui se contredisent
**Antifer habillé change la palette du sol lointain de tout le monde, donc les tuiles du Havre, de Port 2000, de l'estuaire et de la base ne gardent pas leurs octets.**
- `sol.lointain` mesure la palette hors des contours des maîtres habillés (`exclus`), sur les 306 dalles de la BD ORTHO `ign_decor_baie_de_seine`.
  - 12 de ces dalles couvrent Antifer.
  - Le journal `monde_palette_sol.md` le disait déjà : « un nouveau maître habillé (contours `exclus`) … changerait la palette de tout le monde ».
- Mesuré en mémoire avant toute production (`palette_lointain.py`) : trois classes bougent de 1/255.
  - terre : 94,103,89 → 93,103,89 ;
  - lande : 72,88,75 → 71,87,75 ;
  - sable : 220,218,208 → 220,217,208.
- Je n'ai codé aucune exception. Figer `exclus` à le_havre et port_2000 serait une exception de lieu ; toute autre règle (n'exclure aucun maître, ou les exclure tous) déplace aussi la palette, une fois.
- J'ai donc refait le monde en entier par l'outil, et prouvé que le changement se limite aux couleurs (« Tuiles changées » plus bas).
- **Retour arrière** : copie complète du monde de départ dans `scratchpad\antifer\habillage\avant_monde` (971 fichiers, SHA-256 dans `avant_sha256.txt`). Ce dossier est volatil.

## Diff de la fiche
`config/zones/antifer.toml` : une table neuve `[habillage]` après `[apercus]`, 21 lignes, rien d'autre.
```
+[habillage]
+# Habillage 3D (§ 7.8.1 étape 10 ; outils/monde_3d/sol.py, decor.py et monde.py), comme à port_2000 : couleurs du sol
+# et décor que la carte ne porte pas. Rien ici n'entre au maître ni ne déplace un objet cartographié.
+# Sol dessiné : chaussées, voies ferrées, parcs, pelouses, plages et bassins d'OpenStreetMap, extrait Geofabrik de la
+# Haute-Normandie, état du 02/11/2026 21:21 UTC, ODbL 1.0 (celui dont est tiré [sources].osm, qui ne les a pas gardés) ;
+# couleurs mesurées sur la BD ORTHO de [sources].ortho (sol.preparer).
+osm = "telechargements/osm_geofabrik/haute-normandie-261102.osm.pbf"
+# Niveau de l'eau sur la BD ORTHO ([sources].ortho) d'Antifer, en mètres au-dessus du niveau moyen. Lu le 24/11/2026
+# comme à port_2000, couleur médiane du sol par tranche du MNT maître (5 m, lu au plus proche à 1 m), hors des terres
+# du maître, des plages et des plans d'eau d'OSM, sur le rectangle de la zone : (56, 74, 83) de −1,5 à −1 m,
+# (61, 78, 86) de −0,5 à 0 m, (68, 83, 89) de 0 à 0,5 m, (79, 93, 99) de 0,5 à 1 m, (89, 99, 104) de 1 à 1,5 m, puis
+# (109, 113, 115) de 1,5 à 2 m, (134, 139, 137) de 2 à 2,5 m. La marche est étalée, sans cause vérifiée : part des
+# pixels plus proches de l'eau (51, 72, 80, médiane de −3 à −1,5 m) que du sec (134, 139, 137), par tranche de 0,25 m,
+# 54 % de 1,25 à 1,5 m, 43 % de 1,5 à 1,75 m : couleur d'eau jusqu'à 1,5 m. De 2,75 à 3,25 m le sol redevient sombre
+# (69, 81, 88 ; cause non vérifiée), sans effet sur ce seuil.
+niveau_ortho = 1.5
+# Mobilier des quais : aucun. Le maître n'a aucune ligne de quai (SLCONS de CATSLC 6) : ses 11 lignes SLCONS sont des
+# enrochements (CATSLC 8) à 1 442 m au moins d'un poste et l'appontement (CATSLC 4, ANT-SLCONS-0105) ; ses deux postes
+# (BERTHS, ANT-BERTHS-0001 et -0002) sont à l'appontement et à ses ducs-d'Albe (mesuré le 24/11/2026). Ni
+# `accostage_m` ni `defenses_m` : decor.mobilier ne poserait rien.
```

### Choix faits
- **`niveau_ortho = 1,5`**. La marche de couleur est étalée de 0 à 2 m : le critère des 50 % de pixels « eau » tranche.
- **Pas de `unie_px`** : le monde en pyramide ne la lit pas (`monde.py` trace toujours `sol.PIXELS`).
- **Pas d'`accostage_m` ni de `defenses_m`** : sans quai CATSLC 6, ces clés ne poseraient rien.
- **Mobilier des postes** : la règle (quai à moins de 20 m d'un poste) ne s'applique pas. L'appontement est un CATSLC 4, à 22,5 m d'un poste.
  - Je n'ai pas détourné `[[habillage.ferry]]`, prévu pour les postes de ferry.
  - **Écart connu** : l'appontement réel a des défenses et des crocs d'amarrage, ils ne sont pas posés.
- **Bras de chargement** : non faits. `build/inventaire_bibliotheque.csv` (2 405 modèles, 34 « portuaire », 85 « industrie ») n'a aucun bras de chargement. Rien n'a été modélisé.

### Palette mesurée d'Antifer (sRGB, médiane de la BD ORTHO à 1 m)
- **Sol** :
  - estran_bas 55,75,82 ; estran 106,112,112 ; terre 110,115,101 ; plage 214,217,218 ;
  - parc 92,101,88 ; pelouse 97,103,93 ; bois 65,78,74 ; bassin 77,114,100 ;
  - quai 147,152,151 ; digue 148,153,155 ; cale 163,167,164 ; appontement 152,154,157 ;
  - cour 105,111,103 ; chaussee 142,148,146.
- **Hors image** : tablier 54,66,76 (472 px) ; ponton 169,167,169 (487 px) ; pieu 98,92,104 (55 px).
- Ni voie ferrée ni tramway dans OSM.

## Version du monde
**05bfd4d91b79** (avant : 298ded3fceaf), la même dans `monde.json`, `manifeste.json` et `paquet.json`. Le monde compte 976 fichiers, 399 090 130 octets.

## Tuiles changées, et leur motif
Comparaison au monde de départ (`comparer.py`, `geometrie.py`, `comparaison_monde.txt`) : 971 fichiers avant, 976 après, 5 neufs, aucun disparu, 144 changés.
- **Les 135 `.glb` changés ont tous des sommets et des indices identiques** : « sommets et indices de tous les .glb changés identiques avant / après : True ». L'habillage ne déplace rien.
- **Antifer et ses parents, 31 fichiers** (tuiles de 15 et de 13 d'Antifer de `config/monde.toml`, 11/1024/697, 9/256/174) :
  - `terrain.glb` : le sol dessiné d'Antifer remplace le sol hors maître ;
  - 10 `ouvrages.glb` et 1 `flottants.glb` : flancs, tabliers, pieux et pontons aux couleurs unies mesurées d'Antifer (matériaux `<nom>_antifer`).
- **Hors d'Antifer, 104 `terrain.glb`** (5 au 9, 31 au 11, 38 au 13, 30 au 15 ; liste dans `comparaison_monde.txt`).
  - Motif : la palette du sol lointain (voir la contradiction ci-dessus).
  - Géométrie identique, image seule, écart maximal de 1/255 par canal.
  - Les pixels changés étaient en majorité aux anciennes couleurs terre, lande et sable. Il y a aussi des pixels de bord, mêlés par la réduction, dont je n'ai pas fait le compte.
- **Données et cellules** :
  - `balisage.json` : ANT-LIGHTS-0029 et -0030, foyers 138,23 → 128,12 m et 116,23 → 109,82 m. C'est le gel 3 (75a4da4), absent du monde de départ.
  - `obstacles.json` : ANT-OBSTRN-0002, VALSOU 16.23 → 16.229999542236328 et cote −20.79 → −20.789999542236327. Le maître refait au gel 3 rend la valeur en float32 ; ce n'est pas l'habillage, et la cause n'est pas vérifiée.
  - `ecdis/ENC_ROOT/XX5ANTIF.000` et `XX4ANAPP.000` : la correction des isobathes (59fb4e3). XX5LEHAV, XX4LHAPP et XX3BESIN sont aux mêmes octets : dérivés de `build\` pris tels quels, comme demandé.
  - 5 cellules neuves (XX3BSOMM, XX3LCOSQ, XX3LHAVR, XX3LSUSX, XX3VSAIR) : `paquet --monde` exporte les dérivés de la base déjà dans `build\` (voies fusionnées en 010b77c). Ce n'est pas l'habillage.
  - `CATALOG.031`, `mentions.md`, `manifeste.json`, `monde.json` (version seule) et `paquet.json` suivent.
- **Sol hors des contours autour d'Antifer** : je n'y ai pas touché. Il reste aux seuils et aux couleurs d'estran du Havre (`HORS = le_havre`, question 59).
  - On le voit sur la vue : sur l'eau, l'estran bas d'Antifer (bleu, 55,75,82) s'arrête net sur la limite du contour, face à celui du Havre (vert).
  - Ce trait est sous l'eau, sauf peut-être aux petits fonds ; non vu dans Phileas.

## Outils changés (contrôles seuls, aucune sortie ne change)
Le premier `monde --controle` s'est arrêté sur `AssertionError: ('antifer', 0, 0)`.
- `controler_sol` compare le sol du monde à celui de l'ancien découpage (`build/ancien_decoupage/<maître>`), et Antifer n'en avait pas.
- Je l'ai fait par l'outil (`generer --zone antifer`), copié dans `build/ancien_decoupage/antifer`, puis j'ai rendu à `build/godot` ses 196 octets de départ (vérifié).
- Ce chemin a demandé deux retouches de contrôle, pour un cas jamais vu au Havre : à Antifer, des tuiles ont tout leur terrain sous le ZH, et leur image n'est que dans `ouvrages.glb`.
  - `outils/monde_3d/generer.py`, `controler_sol` (+4/−2) : un `terrain.glb` sans `terrain_emerge` peut être sans image.
  - `outils/monde_3d/monde.py`, `controler_sol` (+2/−1) : l'ancienne image se lit dans `ouvrages.glb` quand `terrain.glb` n'en a pas. Le commentaire d'`ANCIEN` dit maintenant que tout maître habillé en demande une.
- **Ce qui reste fragile** : `generer --zone antifer` s'arrête ensuite (code 1) sur « maillages du bâti valides ».
  - Ce contrôle vient après le sol (qui passe) et l'habillage. Les tuiles étaient écrites quand il a échoué.
  - Je n'ai cherché ni le maillage fautif ni si l'échec précède l'habillage. Le bâti de l'ancien découpage d'Antifer n'avait jamais été produit.
  - La référence `build/ancien_decoupage/antifer` sort donc de ce passage en échec. Elle n'est lue que pour le sol.

## Sorties réelles
- **`monde`** : code 0. « 796 pieces a construire, doublons aucun » ; « habillage : 1 decors, 38 portiques, 870 poses de mobilier en 20 fichiers ; doublons aucun ».
- **`donnees_moteur --monde --controle`** : code 0, deux fois ; la seconde, après le paquet : « deuxième passe : mêmes octets, même version ».
- **`monde --controle`** : code 0.
  - « deux passes, memes SHA-256 sur 418 fichiers » ;
  - « sol dessine de 174 tuiles … (ecart max 1.7e-07) » ;
  - « sol, le_havre : 3469 points …, 0 differents loin d'un bord » ;
  - « sol, port_2000 : 9726 points …, 0 differents loin d'un bord » ;
  - « sol, antifer : 3901 points (+ 6099 sans ancienne image), 3882 egaux, 19 differents au bord d'une classe (0.49%), 0 differents loin d'un bord [] ».
- **`paquet --monde --controle`** : code 0. « paquet.json : format 2, monde manche, version 05bfd4d91b79 = celle de manifeste.json et de monde.json » ; « manifeste.json complet et exact : les 974 fichiers livrés ».
- **`recette --monde`** : code 1, « Recette NON CONFORME : 1 contrôle(s) en échec sur 304, 4 écart(s) ».
  - 295 [OK] et 8 [NON CONTROLE] (base sans cellule ni dérivés).
  - Tous les contrôles d'Antifer sont OK. Les deux échecs du temps B (isobathe, feux de l'alignement) ont disparu.
  - [OK] « Habillage ↔ fiche de zone » pour Antifer : « 0 placements que la fiche déclare … 0 fichier(s) de mobilier des quais ».
  - **[ECHEC] « Fonds du monde »** : « tuile 11/1031/694 : 53 mailles hors de la règle des grilles … jusqu'à 0.010 m … là où la base fait foi » ; 9/257/173 : 49 mailles, 0,018 m ; 9/254/175 : 35 mailles, 0,061 m ; `fonds_25` de 9/257/173 : 1 maille, 0,025 m.
  - Ces tuiles sont loin d'Antifer, et leurs `altitude.*` ont les mêmes octets qu'au départ : ce n'est pas l'habillage.
  - **Faits relevés** : `config/monde.toml` liste 46 tuiles de 11 et 11 de 9, le monde en a 35 et 7. `grilles` n'a pas été relancé depuis les fiches de base ajoutées en 010b77c, et la tâche ne le demandait pas. Le lien entre les deux est déduit, non prouvé.
  - `paquet.json` porte le même verdict, « NON CONFORME ».
- **`preuve --monde`** : code 0, « Preuve FAITE : 0 défaut(s) non détecté(s) sur 27 », dont 4 défauts posés sur Antifer.
- **SHA-256 finaux** : `apres_sha256.txt`, 976 fichiers.

## Vues (`D:\CLAUDE_CODE\_SIMU\captures\antifer\habillage\`)
- **Sol d'Antifer, avant et après** : `sol_avant_ensemble.png` et `sol_apres_ensemble.png` (4 m par pixel), `sol_avant_port.png` et `sol_apres_port.png` (1 m par pixel), et les planches `sol_ensemble_avant_apres.png` et `sol_port_avant_apres.png`.
  - Ce sont les images des `terrain.glb` de 13 et de 15, posées sur leur cadre.
  - Ce que j'y vois :
    - avant, le sol lointain : le terre-plein en gris « industrie » et l'eau verte ;
    - après, dans le contour : digue et appontement clairs, routes, cours autour des bacs, plage claire, bois sombres, eau bleu-gris ;
    - le trait de couleur sur l'eau, à la limite du contour (question 59).
  - Le blanc à l'Ouest correspond aux tuiles sans `terrain.glb` (mer). Le pointillé blanc vient de mon assemblage, pas du monde.
- **Planche du mobilier des postes** : il n'y a pas de mobilier, donc pas de planche.
  - À la place, `ancien_decoupage_maquette_poste_ouest.png` et `_poste_est.png` montrent l'appontement et les ducs-d'Albe, sans mobilier.
  - `_terminal.png`, `_port_service.png` et `_dessus.png` complètent : ce sont des vues Blender de l'ancien découpage refait (même sol, contrôle à l'appui), pas du monde en pyramide.
  - Dans ces vues Blender, le sol dessiné se lit peu : le terrain paraît presque uni.
- Le monde en pyramide n'a pas été vu dans Godot ou Phileas (aucun lanceur créé).

## Fichiers nés de ce travail
- **Modifiés, suivis** : `config/zones/antifer.toml`, `outils/monde_3d/generer.py`, `outils/monde_3d/monde.py`.
- **Non suivis** (`build\`) :
  - `build/monde` (version 05bfd4d91b79) ;
  - `build/ancien_decoupage/antifer` (neuf) ;
  - `build/monde_3d/antifer` (refait) ;
  - `build/apercus/antifer` : `dessus`, `oblique`, `maquette_*` et `navigation_*` refaits par `generer`, ceux d'avant écrasés ;
  - `build/recette/manche` (rapport du jour).
  - `build/godot` est rendu à ses octets.
- **Captures** : `captures\antifer\habillage\` (11 images).
- **Scratchpad** (`scratchpad\antifer\habillage\`) :
  - scripts : `palette_lointain.py`, `postes.py`, `niveau_ortho.py`, `vue_sol.py`, `comparer.py`, `geometrie.py`, `chaine*.sh` ;
  - journaux `*.log` ;
  - `avant_monde`, `godot_avant`, `avant_sha256.txt`, `apres_sha256.txt`, `comparaison_monde.txt`, `changes.txt`.

## Non fait ou non vérifié
- **Contradiction de la palette** : à trancher (garder ce monde, ou rendre `avant_monde` et définir une autre règle pour `exclus`).
- Bras de chargement et mobilier de l'appontement : non faits, faute de modèle et de quai CATSLC 6.
- Le bâti de `generer --zone antifer` en échec, cause non cherchée.
- La recette « Fonds du monde » en échec (grilles en retard sur `config/monde.toml`) : `grilles` non relancé.
- `obstacles.json` en float32 sur ANT-OBSTRN-0002 : cause non vérifiée.
- La cause de la marche étalée de `niveau_ortho` n'est pas vérifiée (seuil à ± 0,25 m).
- Le monde n'a été vu ni dans Phileas ni sur le serveur Pytheas.
- Couleurs de peu de pixels, à juger : tablier, pieu, cale, bassin.
- Je n'ai pas fait le compte des pixels changés par couleur d'avant, hors des trois classes.

## Références
**Documents utilisés**
- `.claude\taches\monde_antifer_habillage.md`, `monde_port_2000_habillage_3d.md` et son journal, journal `monde_le_havre_habillage_3d.md`, journaux `monde_antifer_niveaux.md`, `monde_palette_sol.md`, `monde_antifer_derives_isobathe.md`, `monde_antifer_controle_fusion.md`.
- `docs/30_monde.md` § 7.8.1 (étape 10), § 7.8.4, § 7.9, question 59.
- `config/zones/{antifer,port_2000,le_havre}.toml`, `config/monde.toml`.
- `outils/monde_3d/{sol,decor,monde,generer,grilles}.py`, `outils/monde_s57/paquet.py`, `outils/monde_recette/{recette,preuve}.py`, `build/inventaire_bibliotheque.csv`.
- IGN BD ORTHO (`ign_decor_baie_de_seine`, Licence Ouverte 2.0) ; OpenStreetMap, Geofabrik Haute-Normandie du 02/11/2026, ODbL 1.0 ; maître et MNT maître d'Antifer.

**Documents utiles**
- `docs/00_cadre.md`, `docs/90_organisation.md` (non relus) ; `build/recette/manche/rapport.md` ; Khronos, glTF 2.0 ; OHI S-57 éd. 3.1 (CATSLC, BERTHS).
