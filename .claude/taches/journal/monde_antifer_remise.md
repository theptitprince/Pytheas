<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_remise (agent monde_recette) -->
# Remise du monde `manche` avec Antifer (agent monde_recette, 24/11/2026)

Copie `chantiers\antifer`, branche `chantier/antifer`, tête `3fa9cea`. Rien n'est commité et aucun outil n'est modifié (`git status` vide). Maîtres, fiches et gels n'ont pas bougé. Journaux et scripts : `scratchpad\antifer\remise\` (volatil).

## Verdict
**Version du monde : `d7d6ea30beee`**, la même dans `monde.json`, `manifeste.json` et `paquet.json`.
- 1 064 fichiers, 549 584 046 octets livrés ; 24 cellules ; 266 tuiles (138 au niveau 15, 61 au 13, 54 au 11, 13 au 9).
- **Recette CONFORME : 0 contrôle en échec sur 346, 0 écart.** 338 [OK] et 8 [NON CONTROLE] : concordance à la cellule et fonds de `base_auge`, `base_douve`, `base_risle` et `base_saint_lo`, fenêtres sans cellule ni dérivés. Ce sont les mêmes 8 que dans la recette de l'habillage. Aucun ne touche Antifer ni une fenêtre copiée. Aucun assouplissement.
- Revérifié en fin de travail, après le rejeu de `generer` : les 1 064 SHA-256 du monde remis (`final_sha256.txt`) sont inchangés, et `build/recette/manche/rapport.md` dit « CONFORME ».
- **Preuve FAITE : 27 défauts posés, 0 non détecté.**
- `paquet.json` porte « Recette croisée — monde manche : CONFORME ». Il a fallu relancer `paquet` après la recette, qu'il lit.

## 1. Cellules et dérivés de la base copiés
Copiés depuis `chantiers\3D\build\` et `chantiers\3D\maitres\` le 24/11 entre 05:52:56 et 05:52:57 (dates des dossiers et fichiers créés par la copie), avant le premier lancement de la chaîne (05:53:21) et avant l'avis de « monde ». Chaque fichier a été vérifié par `cmp` juste après sa copie.
- Lectures de `chantiers\3D` après la copie :
  - vers 05:55, avant l'avis : les 52 fichiers de `build/monde/tuiles/9`, par `cmp` (point 3b) ;
  - après l'avis, un seul fichier : `build/monde/monde.json`, pour sa version seule, en cherchant une autre copie du monde. Je ne m'en suis pas servi. Comparés : `maitres\<z>\`, `build\derives\<z>\` et `build\enc\ENC_ROOT\`, pour toutes les fenêtres de `[maitres]`, sauf `antifer`, `le_havre` et `base_bessin`.
- **Manquaient (fenêtres neuves)** :
  - `maitres/base_hague/mnt_maitre.tif`, `maitres/base_large_hague/mnt_maitre.tif`, `maitres/base_large_berck/mnt_maitre.tif` ;
  - `build/derives/{base_hague,base_large_hague,base_large_berck}/derives_u3.gpkg` ;
  - `build/enc/ENC_ROOT/XX3HAGUE.000`, `XX3LHAGU.000`, `XX3LBERK.000`.
- **Différaient** : `build/derives/base/derives_u3.gpkg` et `build/derives/base_fecamp/derives_u3.gpkg`.
  - Comparés table par table : seuls les horodatages de `gpkg_contents` diffèrent (produits dans la copie le 24/11 à 00:15 et 00:31). Les objets sont identiques.
  - SHA-256 des versions remplacées : base `3f4ecbb25cc8…`, base_fecamp `ee905b61db77…` (copie dans `scratchpad\antifer\remise\avant_copie\`).
- Rien d'autre ne manquait ni ne différait.
- `build/enc/ENC_ROOT/CATALOG.031` était exclu de la comparaison et n'a pas été copié : il ne liste pas les 3 cellules copiées. `paquet --monde` écrit le sien dans `build/monde`.

## 2. Sorties réelles
Chaîne `chaine.sh`, journaux `*.log`. La première passe s'est arrêtée à `grilles` (voir le point 3b). La seconde a tourné de 05:55 à 09:43, puis `paquet` et `donnees_moteur` ont été relancés.

| Commande | Code | Résumé |
|---|---|---|
| `grilles --controle` (1re passe) | 1 | `AssertionError: fonds_25 change` : les tuiles de 9 n'étaient plus à jour (point 3b). |
| `grilles --controle` | 0 | 4 maîtres ; 138 tuiles écrites au 15 (74 non écrites, comme avant), 61 au 13, 54 au 11, 13 au 9. Deux passes aux mêmes SHA-256 sur 266 tuiles. Antifer : 775 994 mailles au bit près. `fonds_25` : 22 fenêtres, égales au MNT au bit près. |
| `monde` | 0 | « 796 pieces a construire, doublons aucun » ; hors des tuiles écrites : 0. Habillage : 1 décor, 38 portiques, 870 poses de mobilier. Bâti d'Antifer : 763 construits, 9 non construits (6 emprises de moins de 5 m², 3 couverts). |
| `donnees_moteur --monde --controle` | 0 | Tous `ok`. « deuxième passe : mêmes octets, même version ». |
| `monde --controle` | 0 | Deux passes aux mêmes SHA-256 sur 441 fichiers. Terrain de 203 tuiles, écart max 0,007 mm. Sol dessiné de 197 tuiles. Sol au bord d'une classe : le_havre 2,33 %, port_2000 1,40 %, antifer 0,49 % ; 0 point différent loin d'un bord. |
| `paquet --monde --controle` | 0 | 24 cellules. Manifeste complet et exact : 1 062 fichiers, version d7d6ea30beee. Verdict alors NON CONFORME (rapport de recette d'avant). |
| `donnees_moteur --monde --controle` | 0 | Mêmes octets, même version. |
| `recette --monde` | 0 | « Recette CONFORME : 0 contrôle(s) en échec sur 346, 0 écart(s) ». [OK] « Fonds du monde », « Rien ne se crée deux fois » (8 570 doublons écartés, aucun construit), « Cellules du monde » (24 relues par GDAL), « Bâti collé ». |
| `preuve --monde` | 0 | « Preuve FAITE : 0 défaut(s) non détecté(s) sur 27 ». |
| `paquet --monde --controle` (relancé) | 0 | Deux passes aux mêmes octets. `paquet.json` : CONFORME, version d7d6ea30beee. |
| `donnees_moteur --monde --controle` (relancé) | 0 | Mêmes octets, même version. |
| `pyramide --controle` (en plus) | 0 | « embouchure_seine (212, 61, 54, 13) » : toutes les assertions passent, dont l'ordre des rangs. |

## 3. Cause des trois points
### a. Échec « maillages du bâti valides » de `generer --zone antifer`
- **Ce qui échoue.** Le contrôle ancien découpage de `generer.controler_bati` exige des nœuds strictement égaux à `[{"name": "corps", "mesh": 0}]`. Or `bati.py` écrit, depuis abda105 (19/11), un registre `extras` (`abaisse`, `pose_sol`, `cuves`) sur ce nœud.
- **Ce qui est en faute.** Le contrôle seul, pas un maillage. Rejoué critère par critère (`bati_valide.py`), seul « nœuds » échoue, sur 5 fichiers (`bati_607_489`, `608_489`, `608_491`, `608_492`, `608_493`), tous avec `extras.abaisse`. Les autres critères passent tous : indices, valeurs finies, aire, normales, sens, toits et murs.
- **Pas propre à Antifer.** Les références `build/ancien_decoupage/le_havre` et `port_2000` (bâti du 22/11) tombent sur le même critère.
- **Le correctif ne tient pas en une ligne.** Je l'ai essayé : `extras` ignoré dans ce test. `generer` tombe alors au contrôle suivant, « faîtage … à sa cote », écart max 3 756,67 mm. C'est exactement l'`abaisse` de ANT-BUISGL-0738 (3,76 m, « pente bornée à 60° »), que ce contrôle ignore aussi.
  - Constaté : le contrôle du bâti de `generer` ignore `extras` et `abaisse`. Il ignore probablement aussi `pose_sol` et `cuves` (non constaté : Antifer n'en a aucun). `recette.py` les gère déjà (`ecart_faite`).
  - Remettre ce contrôle à jour n'est pas « au plus court ». J'ai rendu `generer.py` à son état commité (aucun diff).
  - À faire par `monde_3d` : `controler_bati` doit lire les `extras` du nœud et les `abaisse` / `pose_sol` du registre, comme `recette.ecart_faite`.
- **La référence est juste.** `generer --zone antifer` rejoué (`generer.sh`) donne une sortie identique, octet pour octet, à `build/ancien_decoupage/antifer` (`godot_vs_ancien.diff` vide).
  - Tout est écrit et scellé avant `controler`, et les contrôles du sol, seule partie lue par `monde --controle`, passent.
  - Les contrôles placés après le faîtage n'ont pas tourné (place, pied des murs, objets, manifeste).
  - `build/godot`, `build/monde_3d/antifer` et `build/apercus/antifer` sont rendus à leurs octets (vérifié). `monde_3d/antifer` n'avait d'ailleurs pas changé.

### b. Échec « Fonds du monde » (11/1031/694, 9/257/173, 9/254/175)
- **Cause prouvée : `grilles` n'avait pas été relancé.** Les grilles de ces tuiles dataient d'avant les fenêtres de base fusionnées en 010b77c et après.
  - Le premier `grilles --controle` le montre : son garde « `fonds_25` aux mêmes SHA-256 qu'avant la production » échoue, parce que l'état d'avant était périmé.
  - Une fois produites, toutes les grilles du niveau 9 (`altitude.*` et `fonds_25.*`) sont égales, octet pour octet, à celles du monde de référence ad968053e043.
  - Le second passage passe le garde, et tous ses contrôles.
- **Empreintes (12 premiers caractères du SHA-256)** : monde de l'habillage → monde remis = référence.
  - `11/1031/694/altitude.bin` : eec9c67de893 → f4de088ffecc ;
  - `9/257/173/altitude.bin` : 36d7b9c59ceb → 5fb1c38a45e8 ;
  - `9/257/173/fonds_25.bin` : 5d8d364da983 → a6edaeef084c ;
  - `9/254/175/altitude.bin` : 02843a557e1a → 5b9c6261de14.
- **Résultat.** La recette donne « Fonds du monde » [OK]. L'échec a disparu.

### c. Sonde de ANT-OBSTRN-0002 en float32
- **D'où elle vient.** `navigation.py:407` calcule `sonde = round(m["brassiage"] + sonde_monde, 2)`.
  - Le champ `brassiage` de la source SHOM Épaves et obstructions est lu par pyogrio en **float32** (vérifié : `dtype float32`, `brassiage.py`).
  - Avec NumPy 2.5.4, un float Python ajouté à un float32 reste float32, et `round` rend un float32.
  - Le maître stocke donc la valeur float32 (16,229999542…).
- **Pourquoi elle a changé au gel 3.** Avant, ANT-OBSTRN-0002 valait 16,23 exactement (maître de 75a4da4^), écrit autrement. Le gel 3 l'a refaite par `navigation --ecraser`. La fiche le dit déjà (`[gels.admis]`, « réécrite en 32 bits … sans effet sur la cellule »).
- **Les autres obstacles l'ont aussi.** Dans `obstacles.json` du monde remis, 11 des 14 sont en float32 : ANT-OBSTRN-0002, ANT-WRECKS-0001, et les 9 du Havre (LHV-OBSTRN-0001 à -0004, LHV-WRECKS-0001 à -0005).
  - Les exceptions : ANT-OBSTRN-0001 (24,2, proposition de la fiche) et PDM-OBSTRN-0001 et -0002, d'une autre source.
  - Le Havre l'a donc déjà dans le monde de référence. La recette passe (« cote = ZH − VALSOU »). Écart de 4,6e-7 m sur ANT-OBSTRN-0002 et de 6,1e-7 m sur ANT-WRECKS-0001.
- **Non corrigé.** Le correctif tient dans l'outil (`float(...)` sur la sonde), mais il réécrirait les maîtres et les gels au prochain passage. Il n'est donc pas fait. À trancher par l'agent principal.

## 4. Ce qui change par rapport au monde ad968053e043
**Référence.** Après l'avis de « monde », `chantiers\3D\build\` n'était plus lisible. J'ai donc comparé à `chantiers\havre_bassins\build\monde`, lu sans écrire.
- Il porte la même version ad968053e043.
- Ses 891 fichiers ont été vérifiés contre son manifeste, avant et après la comparaison : aucun SHA-256 faux, rien hors du manifeste sauf `manifeste.json` et `paquet.json`.

**Bilan** (`comparer.py`, sortie complète dans `comparaison.txt`) : 893 fichiers dans la référence, 1 064 dans le monde remis ; 171 neufs, 0 disparu, 152 changés.

- **Antifer**
  - **Neufs** :
    - 131 fichiers des tuiles de source `antifer` (117 au niveau 15, 14 au 13) ;
    - 12 fichiers de 4 tuiles de 13 de la liste d'Antifer de source `base` seule : 4098/2791, 4099/2791, 4100/2789, 4100/2790 ;
    - 25 `remarquables/` : 10 modèles d'amers et de feux, 15 `bati_13_*` et `bati_15_*` d'Antifer ;
    - `banque/balisage/bouee_marque_speciale.glb` ;
    - `XX5ANTIF.000` et `XX4ANAPP.000`.
  - **Changés : les parents.** `tuiles/11/1024/697` et `tuiles/9/256/174` (`altitude.bin`, `terrain.glb`), qui prennent le MNT d'Antifer.
- **Palette du sol lointain (1/255, conséquence de la règle)** : 126 `terrain.glb` hors d'Antifer (8 au niveau 9, 50 au 11, 38 au 13, 30 au 15).
  - Géométrie identique (accessors, maillages, nœuds, matériaux, tampons hors image), image seule, écart maximal de 1/255.
  - L'habillage en comptait 104 ; il y a maintenant plus de tuiles de 11 et de 9.
- **Visibilité : 13 `remarquables/bati_15_*` du Havre et de Port 2000**, géométrie changée :
  - 16392_11184, 16393_11184, 16393_11185, 16393_11187, 16394_11184, 16394_11185, 16394_11187, 16395_11184, 16395_11185, 16396_11184, 16396_11185, 16397_11187, 16398_11186.
  - Motif : 51b295c (observateurs sur un réseau Lambert absolu), commité dans `chantier/antifer` et absent de 494a3ca, donc de la référence.
- **Feux du gel 3** : aucun changement visible par rapport à cette référence, qui ne contient pas Antifer.
  - `balisage.json` : 172 → 244 entrées, les 72 neuves toutes `ANT-*`, aucune existante changée ; les foyers de ANT-LIGHTS-0029 et -0030 sont ceux du gel 3.
  - `obstacles.json` : 11 → 14 entrées, 3 neuves `ANT-*`, aucune changée.
- **Isobathes** : aucun fichier hors d'Antifer ne change.
  - XX5LEHAV, XX4LHAPP et XX3BESIN sont aux octets de la référence : leurs dérivés sont restés tels quels, et la correction de 59fb4e3 est à reprendre par « monde ».
  - XX5ANTIF et XX4ANAPP la portent, et sont neuves.
- **Autres fichiers changés** :
  - `monde.json` : la version seule ;
  - `banque/catalogue.json` : +1, `bouee_marque_speciale`, aucune entrée changée ;
  - `tuiles/index.json` : +54 tuiles et +25 placements, aucun placement existant changé ; seule la `source` des deux parents change ;
  - `mentions.md` : Antifer ajouté (SHOM réglementation, carte raster de la collection d'ETDEL, bibliothèque 3D d'ETDEL) ;
  - `ecdis/ENC_ROOT/CATALOG.031` : 2 cellules en plus ;
  - `manifeste.json` et `paquet.json` suivent.
- Aucun fichier changé hors de ces groupes.

## 5. Fichiers nés de ce travail
- **Dépôt** : aucun fichier suivi modifié ; `generer.py`, essayé puis rendu, est sans diff. Il était modifié (contrôle seul) pendant le dernier `donnees_moteur`, qui n'emploie pas ce contrôle : version inchangée.
- **Non suivis** (ignorés par git) :
  - les copies du point 1 (3 `mnt_maitre.tif`, 5 `derives_u3.gpkg`, 3 cellules sous `build/enc/ENC_ROOT`) ;
  - `build/monde` (d7d6ea30beee, à remettre) ;
  - `build/recette/manche/` (rapport et journal des écarts, CONFORME).
  - `build/godot`, `build/monde_3d/antifer` et `build/apercus/antifer` sont rendus à leurs octets.
- **Scratchpad** (`scratchpad\antifer\remise\`) :
  - scripts : `chaine.sh`, `generer.sh`, `comparer.py`, `bati_valide.py`, `gpkg_diff.py`, `valsou.py`, `brassiage.py` ;
  - journaux : `*.log`, `chaine_1.log`, `grilles_1.log`, `generer_bilan.txt`, `comparaison.txt` ;
  - données : `final_sha256.txt` (SHA-256 des 1 064 fichiers du monde remis), `avant_copie/`, `sauve/`, `vieux/`.

## Non fait ou non vérifié
- Le contrôle du bâti de `generer` (ancien découpage) n'est pas remis à jour. Ce qui suit le faîtage n'a pas tourné sur Antifer, ni sur le Havre ou Port 2000 depuis le 19/11.
- La sonde en float32 n'est pas corrigée : elle touche maîtres et gels.
- Les dérivés de `le_havre` et de `base_bessin` n'ont pas été comparés à ceux de `chantiers\3D` (exception de la tâche) ; leurs cellules sont, elles, aux octets de la référence.
- La comparaison s'est faite contre `havre_bassins` (même version, vérifiée au manifeste), et non contre `chantiers\3D\build\monde`, devenu illisible.
- Le monde n'a été vu ni dans Phileas ni sur le serveur Pytheas.

## Références
**Documents utilisés**
- `.claude\taches\monde_antifer_remise.md` ; journaux `monde_antifer_habillage.md`, `monde_antifer_niveaux.md`, `monde_antifer_gel3.md`, `monde_antifer_gel3_feux.md`, `monde_antifer_navigation.md`.
- `docs/30_monde.md` § 7.5, § 7.8.1 (étapes 9 à 11), § 7.10.
- `config/monde.toml`, `config/zones/antifer.toml` (`[gels.admis]`).
- `outils/monde_3d/{grilles,monde,generer,bati,donnees_moteur}.py`, `outils/monde_s57/{paquet,navigation}.py`, `outils/monde_recette/{recette,preuve}.py`.
- `build/recette/manche/rapport.md`.

**Documents utiles**
- `docs/00_cadre.md`, `docs/90_organisation.md` (non relus) ; journal `monde_antifer_visibilite.md` (51b295c) ; NEP 50 de NumPy (promotion des scalaires) ; OHI S-57 éd. 3.1 (VALSOU).
