<!-- ETDEL © 2026 — journal de la tâche monde_base_estran -->
# Base de la baie de Seine : vérification de l'estran de la cellule XX3SEINE.000 (rapport de mesure)

Agent `monde_s57`, avec le regard de `monde_recette`, le 15/11/2026. Tâche `.claude/taches/monde_base_estran.md`. Copie de travail `chantiers\base`, branche `chantier/base`, commit `6a57054`.

Rien n'a été modifié dans le dépôt. Ont été écrits seulement :
- huit vues `build/apercus/base/estran_*.png` (dossier non versionné) ;
- ce rapport ;
- des scripts de mesure, hors du dépôt, dans le bloc-notes de la session : `calc.py`, `analyse.py`, `variantes.py`, `vues.py`, `shom_tuiles.py`.

Aucun téléchargement, aucun commit, aucune fenêtre. Les dérivés et l'export n'ont pas été relancés. `git status --short` est vide à la fin.

## Réponse courte
**L'estran de la cellule est trop large.** La cause principale est la généralisation de la bande 3 (`[derives].rang = 4`), pas les sources.

| Étape | Estran | Écart |
| --- | --- | --- |
| MNT brut, au ZH du monde | 67,7 km² | |
| MNT brut, au ZH réel | 71,5 km² | +3,7 (zéro) |
| Fond de la carte au rang 1 (cellule d'avant) | 80,0 km² | +12,3 (rang 1) |
| Fond de la carte au rang 4 (cellule validée) | 112,2 km² | +32,3 (rang 4) |

- **Sur la carte du SHOM**, l'isobathe 0 du MNT brut tombe en général au bord de la teinte d'estran (à environ 50 m près, à vue). La limite de la cellule passe 150 à 300 m plus au large, dans le 0–2 m et parfois le 2–5 m.
- **Trois fautes de navigation** viennent de la même cause :
  - le chenal d'accès de Ouistreham est rendu en estran ;
  - la fosse Nord de l'embouchure est rendue en estran ;
  - un estran de 300 m borde la digue d'Antifer, côté large et côté darse, par 13 à 17 m de fond.
- **Le zéro du monde** (ZH plus haut que le réel de 0,1 à 0,3 m sur la côte) **retire** 3,7 km² d'estran au lieu d'en ajouter : il ne cause pas l'excès.
- **Le MNT de façade** est juste à 50 m près sur les bords d'estran, et un peu court contre le Litto3D. Ce n'est pas lui qui gonfle l'estran. Il manque même une partie du banc d'Amfard.
- **Ce qui est le plus faux, par ordre :**
  1. bande des falaises (Caux, Le Havre–Antifer), multipliée par 2,5 ;
  2. chenaux étroits bouchés (Ouistreham, fosse Nord) ;
  3. blocs rectangulaires dans la Seine en amont du pont de Normandie ;
  4. bord au large des grands estrans, poussé de 100 à 300 m ;
  5. dans les contours des patchs, estran de la base deux fois celui du patch au Havre.

## 1. Secteurs et surfaces
Les secteurs sont bornés en WGS84, dans cet ordre. Une maille prend le premier secteur qui la contient.

| Secteur | Bornes |
| --- | --- |
| Pays de Caux (Antifer à Yport) | lat ≥ 49,665° |
| Le Havre–Antifer | lat ≥ 49,48° |
| Seine en amont du pont de Normandie | lon > 0,274° E |
| Embouchure | lat ≥ 49,415° et lon ≥ 0,05° E |
| Côte Fleurie (Honfleur–Villerville à Dives) | lat < 49,415° et lon ≥ −0,10° |
| Cabourg à l'Orne | lat < 49,415° et lon ≥ −0,24° |
| Côte de Nacre (Ouistreham–Riva-Bella à l'Ouest) | lat < 49,415° et lon < −0,24° |
| Large de la baie | le reste |

Ces bornes sont des `# ESTIME`, prises à la carte.

**Mesure** :
- Mailles de 25 m du MNT de base, comptées en eau du maître.
- Un estran est un fond au-dessus du ZH, soit une profondeur sous le ZH négative.
- Le fond de la carte est recalculé en mémoire avec `derives.fond_carte` et `derives.lisser`, avec les mêmes voisinages (`libres`), tramés à 12,5 m.
- La reconstruction au rang 4 redonne l'estran des `DEPARE` de `derives_u3.gpkg` à la maille près (0,00 km² d'écart dans chaque sens). La méthode est donc fidèle à la cellule.

Estran en km² :

| | Caux | Le Havre–Antifer | Seine amont | Embouchure | Côte Fleurie | Cabourg–Orne | Côte de Nacre | Total |
|---|---|---|---|---|---|---|---|---|
| MNT brut, ZH du monde | 3,30 | 4,79 | 1,53 | 21,51 | 13,40 | 9,04 | 14,16 | 67,73 |
| MNT brut, ZH réel | 3,40 | 5,21 | 1,49 | 22,58 | 14,13 | 9,41 | 15,24 | 71,46 |
| Rang 1, ZH du monde | 4,88 | 6,61 | 1,96 | 25,30 | 15,16 | 9,82 | 16,26 | 79,98 |
| Rang 2 | 6,33 | 8,18 | 2,45 | 29,00 | 16,83 | 10,54 | 17,81 | 91,14 |
| **Rang 4 = cellule** | **9,14** | **11,18** | **3,59** | **35,87** | **20,16** | **11,93** | **20,39** | **112,25** |
| Rang 4, ZH réel | 9,25 | 11,54 | 3,51 | 37,99 | 21,01 | 12,34 | 21,26 | 116,89 |
| Cellule ÷ MNT brut | ×2,8 | ×2,3 | ×2,3 | ×1,7 | ×1,5 | ×1,3 | ×1,4 | ×1,66 |

Le large de la baie n'a aucun estran.

**Largeur de la bande attachée à la côte.**
- Mesure : la côte du maître est échantillonnée tous les 12,5 m. Chaque maille d'estran attachée à la terre (connexité à 8) va à l'échantillon le plus proche. La largeur est la plus grande distance de ses mailles, plus une demi-maille.
- « Bordée » est la part de la côte qui a de l'estran devant elle.
- Les deux valeurs de chaque case sont la médiane et le maximum, en m. Pour la cellule, la case donne aussi la part bordée.

| Secteur (côte) | MNT brut | Rang 1 | Cellule |
|---|---|---|---|
| Caux (25 km) | 108 ; 320 | 164 ; 384 | **286 ; 590** (bordée 85 %) |
| Le Havre–Antifer (27 km) | 168 ; 426 | 234 ; 637 | **421 ; 795** (94 %) |
| Seine amont (17 km) | 62 ; 767 | 78 ; 810 | **179 ; 810** (67 %) |
| Embouchure (25 km) | 652 ; 4 312 | 651 ; 4 362 | **805 ; 4 552** (90 %) |
| Côte Fleurie (27 km) | 341 ; 4 314 | 392 ; 4 377 | **511 ; 4 623** (91 %) |
| Cabourg–Orne (13 km) | 451 ; 1 603 | 494 ; 1 661 | **569 ; 1 800** (91 %) |
| Côte de Nacre (15 km) | 504 ; 2 447 | 529 ; 2 684 | **507 ; 3 046** (90 %) |

## 2. D'où vient l'estran, maillon par maillon

### Zéro du monde contre ZH réel
**Ce que dit la mesure** : +3,7 km² avec le ZH réel, soit 4,01 gagnés et 0,28 perdus. Le ZH du monde fait donc **perdre** 5 % d'estran. Il n'en ajoute pas.

**Écart ZH du monde − ZH réel** (ZH réel tiré de BathyElli v2.1, ZH − NM ellipsoïdaux, triangulé). Médiane sur l'eau :

| Secteur | Médiane | Remarque |
| --- | --- | --- |
| Caux | +0,26 | |
| Le Havre–Antifer | +0,24 | |
| Côte Fleurie | +0,22 | |
| Côte de Nacre | +0,19 | |
| Cabourg–Orne | +0,15 | |
| Embouchure | +0,12 | de −0,35 à +0,24 |
| Seine amont | −0,35 | extrapolé |
| Fenêtre entière | +0,23 | |

- **Seine amont** : BathyElli n'a aucun point à l'Est de 0,272° E. La valeur est celle du point le plus proche, soit 6,15 km² d'eau hors des points.
- **Aux sites des RAM 2025** (ZH du monde − ZH des RAM) :

  | Site | Écart (m) |
  | --- | --- |
  | Antifer | +0,31 |
  | Dives | +0,30 |
  | Trouville | +0,29 |
  | Étretat | +0,27 |
  | Le Havre | +0,17 |
  | Ouistreham | +0,07 |
  | Honfleur | +0,05 |
  | Balise A | +0,02 |

**Doute dans l'estuaire.** Au droit de Honfleur, BathyElli donne −0,20 m, quand le site des RAM donne +0,05 m. Les deux sources du SHOM s'y écartent donc de 0,25 m. Le signe de l'écart dans l'estuaire n'est pas sûr. En amont du pont, il n'y a aucune mesure.

### Généralisation
| Passage | Ajout | Effet |
| --- | --- | --- |
| MNT brut → rang 1 | +12,3 km² | le moins profond des 9 voisines, plus 1 passe de lissage |
| Rang 1 → rang 4 | +32,3 km² | rien n'est retiré |

**Où va l'ajout du rang 4**, selon la distance à la côte :
- **à moins de 150 m : 1,4 km²** ;
- **de 150 à 500 m : 11,7 km²**, dont Caux 3,9, Le Havre–Antifer 4,0 et embouchure 2,0 ;
- **au-delà de 500 m : 19,1 km²**, dont embouchure 8,1, côte Fleurie 4,3, côte de Nacre 4,0 et Cabourg–Orne 2,1. C'est le bord au large des grands estrans.

**Mécanisme.** Le rang 4 prend le moins profond à 4 mailles, puis lisse de **4 passes**.
- Chaque passe recule encore la ligne d'au plus deux mailles. La docstring de `lisser` le dit.
- Le recul possible va donc jusqu'à environ 12 mailles (300 m), et non 100 m.
- Le commentaire de la fiche (« l'estran et les hauts-fonds gagnent au plus cette largeur ») est **faux** : la mesure donne +178 m de médiane au pays de Caux et +253 m entre Le Havre et Antifer.

**Variantes recalculées en mémoire.** Les zones sont des régions tramées. Elles sont plus nombreuses que les `DEPARE` (243 au rang 1 et 85 au rang 4 dans la cellule), mais elles se comparent entre elles.

| Variante | Estran | Zones tramées | Dont < 1 mm² de carte |
|---|---|---|---|
| Rang 1 | 80,0 | 567 | 442 |
| Rang 2, 1 passe | 85,7 | 484 | 363 |
| Rang 2, 2 passes | 91,1 | 391 | 278 |
| Rang 4, 1 passe | 96,6 | 371 | 271 |
| Rang 4, 4 passes (cellule) | 112,2 | 242 | 165 |
| Ouverture à 4 mailles (moins profond à 4, puis plus profond à 4, borné au rang 1), 1 passe | 80,3 | 467 | 344 |

Au rang 4, les passes de lissage seules pèsent 15,7 km², et le moins profond à 4 mailles 16,6 km².

### MNT de façade près du trait de côte
L'estran à moins de 150 m de la côte :

| | Estran à moins de 150 m | Part de son estran |
| --- | --- | --- |
| MNT brut | 17,2 km² | 25 % |
| Cellule | 20,2 km² | 18 % |

- **L'excès n'est pas au pied de la côte.** Le rang 4 n'y ajoute que 1,4 km².
- **Eau rabaissée à la PM95** (rapport `monde_base_mnt`) : 1,18 km² au total.
- **Pays de Caux et Le Havre–Antifer** : la bande brute (médiane de 108 et 168 m) est de l'ordre du platier de la carte, 100 à 200 m à vue. Ce qui est faux, c'est le rang 4 posé dessus.

## 3. Contre le fond mesuré (Litto3D 2016-2018)
**Données** :
- 123 dalles de 1 km à 5 m, en IGN69, ramenées au NM par la surface des RAM de `base_fonds`.
- Moyenne par maille de 25 m.
- Comparaison sur les mailles en eau de la base qui sont entièrement dans une dalle.

**Couverture** :
- eau de la base dans les dalles : 25,8 km² ;
- Litto3D avec une valeur : 7,9 km² seulement.

**Estran sur les mêmes mailles** (ZH du monde) :

| | Estran |
| --- | --- |
| Litto3D | 6,98 km² |
| Base | 6,19 km² |
| Les deux | 5,92 km² |
| Base seule | 0,27 km² |
| Litto3D seul | 1,06 km² |

**Par secteur** :

| Secteur | Litto3D | Base |
| --- | --- | --- |
| Embouchure | 4,09 | 3,54 |
| Seine amont | 1,87 | 1,49 |
| Le Havre–Antifer | 1,02 | 1,16 |

**Écart du fond, MNT de base − Litto3D :**

| Mailles | Médiane | 5 % | 95 % |
| --- | --- | --- | --- |
| Toutes | −0,45 m | −6,55 | +1,68 |
| Sur l'estran du Litto3D | −0,58 | −7,22 | +1,77 |
| À moins de 150 m de la côte | −0,39 | −5,87 | +2,70 |

- **Le MNT de façade est donc un peu plus profond que le fond mesuré.** Les queues à −6 m sont les talus des chenaux et des digues, que la maille de 100 m mêle.
- **Cellule contre Litto3D** : la cellule porte 7,65 km² d'estran sur les mailles avec valeur, dont 0,93 que le Litto3D ne voit pas.
- **Mailles sans valeur du Litto3D.** La cellule y porte 7,04 km² d'estran, contre 0,85 pour le MNT brut. Sans valeur peut vouloir dire un fond hors de portée du lidar, au-delà d'environ 1,5 m sous le ZH (§ 7.6.4). Mais ce peut être aussi de l'eau turbide de l'estuaire au moment du levé : je ne peux pas départager les deux.
- **Non couvert par le Litto3D** : tout ce qui est hors du Havre et de l'estuaire, soit le pays de Caux, Antifer, la côte Fleurie, l'Orne et la côte de Nacre, ainsi que l'eau trouble ou profonde des dalles.

## 4. Contre la carte du SHOM (MBTiles d'ETDEL)
**Les vues.**
- Tuiles des fichiers `03`, `04` et `05`, au niveau 15, puis 14, puis 13, le plus fin d'abord. Ce sont surtout des cartes côtières (niveau 14). Sur fond blanc pâli, la carte générale `France1-12` (niveau 12) sert là où rien d'autre n'existe.
- Recalage en Lambert Manche par la projection seule. Le recalage tombe juste sur les ouvrages, à vue.
- Rouge : limite de l'estran de la cellule. Bleu : isobathe 0 du MNT brut au ZH réel. Noir : trait de côte OSM.

**Les distances ci-dessous sont lues à vue.**

**Embouchure** (`estran_shom_embouchure.png`) :
- *Banc du Ratier et vasière Nord* : leur forme générale est juste. Au large, la cellule passe 100 à 300 m au-delà de la teinte verte.
- *Fosse Nord* : elle est en eau sur la carte (0,6 à 2,7 m de fond, isobathe 0 tracée), entre Port 2000 et la digue basse du Nord. Elle est **bouchée en estran** dans la cellule, alors que le MNT brut (bleu) la porte.
- *Talus de Port 2000* : la bande de la cellule fait environ 200 à 300 m pour un vert de la carte de 50 à 100 m.
- *Banc d'Amfard* : la carte le teinte sur environ 0°02,5' à 0°06,5' E. La cellule n'en a qu'un îlot carré de 1 km. **Ici l'estran manque**, environ deux tiers du banc. Le MNT de façade de 2015 n'y voit pas le banc de la carte.

**Seine, du chenal de Rouen au pont et en amont** (`estran_shom_seine_amont.png`) :
- *Entre les digues* : la zone de déblais au Nord du chenal est en 0,2 à 3 m sur la carte. La cellule y pousse l'estran sur 150 à 250 m.
- *Le long de la digue du Ratier, devant Honfleur* : la cellule y place des blocs d'estran. Ils sont en partie justes, au droit des jetées de Honfleur.
- *En amont du pont de Normandie* :
  - le MNT brut ne porte presque aucun estran (petites taches au pied de la rive Sud) ;
  - la cellule y dessine **cinq blocs rectangulaires d'environ 600 × 250 m** le long de la rive Sud, et une bande de 200 à 400 m le long de la rive Nord ;
  - les blocs viennent chacun d'une ou deux mailles hautes au bord de l'eau, étirées par le rang 4 et ses quatre passes : c'est un artefact pur ;
  - aucune carte détaillée n'existe dans les MBTiles à l'Est d'environ 0°16' E. La carte générale ne permet pas de juger la largeur de l'estran réel.

**Le Havre à Antifer et pays de Caux** (`estran_shom_le_havre_antifer.png`, `estran_shom_caux.png`) :
- *Platier* : le vert de la carte fait 100 à 200 m, 250 m au cap de la Hève. Le bleu est à son bord, à 50 m près.
- *Cellule* : son rouge passe 150 à 300 m plus au large, dans le 0–2 m et jusqu'aux sondes de 3 à 7 m. Au cap de la Hève, il passe environ 300 m au-delà du vert.
- *Antifer* : la cellule entoure la digue Maurice Thieullent d'un estran d'environ 300 m, côté large comme côté darse, là où la carte porte 13,6 et 16,8 m. Le MNT de façade lisse la digue en dos (le bleu la borde déjà de 50 à 100 m), puis le rang 4 l'élargit.
- *Étretat–Yport* : même excès, de 150 à 250 m.

**Deauville–Villers** (`estran_shom_deauville_villers.png`) :
- Le vert de la plage fait 400 à 600 m. Le bleu tombe sur son bord, et le rouge 100 à 200 m au-delà.
- Pointe du Heurt et Villerville : juste à 100 m près.
- La limite de la cellule coupe tout droit l'embouchure de la Dives.

**Ouistreham et côte de Nacre** (`estran_shom_ouistreham_nacre.png`) :
- Les roches de Lion et les Essarts de Langrune s'étendent jusqu'à 1,5–2 km. **Le bleu suit très bien le bord vert**. Le rouge passe 150 à 300 m au-delà et efface les découpures.
- Bancs de Merville et de Riva-Bella : le rouge est 200 à 400 m au-delà du vert.
- **Le chenal d'accès dragué de Ouistreham**, entre ses jetées, est ouvert dans le MNT brut (le bleu le suit jusqu'au port). **La cellule le ferme** : le rouge passe tout droit à 500 m au large, et le chenal est de l'estran.

## 5. Contre les patchs
Le contour du patch borne la mesure. Surfaces en km².

| | Le Havre | Port 2000 |
|---|---|---|
| Estran de la cellule de port du patch (`derives.gpkg`) | 0,568 | 4,195 |
| Estran de la cellule de base | 1,186 | 5,316 |
| Commun | 0,370 | 3,115 |
| Base seule | 0,816 | 2,201 |
| Patch seul | 0,199 | 1,080 |
| MNT brut de la base (ZH du monde ; ZH réel) | 0,384 ; 0,433 | 1,779 ; 1,877 |
| Rang 1 de la base | 0,596 | 2,657 |

- **Le MNT brut de la base a moins d'estran que le patch** : la carte du SHOM y fait foi, avec son estran.
- **La cellule de base en a plus** : deux fois plus au Havre, un quart de plus à Port 2000.
- **Où porte l'écart** : la base ferme les ports en terre, soit 1,15 km² d'eau du patch au Havre et 7,13 km² à Port 2000. L'écart est donc sur la partie ouverte, dans l'avant-port, au pied des digues et le long de Port 2000.

## 6. Conclusion

### Ce qui est faux, par ordre d'importance
1. **La bande d'estran au pied des falaises** (Caux, Le Havre–Antifer, Antifer) : environ 8 km² en trop, de la généralisation au rang 4.
   - Elle est 2,3 à 2,8 fois trop large : 286 et 421 m de médiane, pour 100 à 200 m sur la carte et 108 à 168 m dans le MNT brut.
   - Le pire est à la digue d'Antifer : 300 m d'estran par 13 à 17 m d'eau.
   - C'est ce qui saute aux yeux à l'échelle de la cellule.
2. **Les chenaux étroits bouchés**, de la généralisation au rang 4 (le moins profond à 100 m ferme tout chenal de moins de 200 m, et les passes en ajoutent) :
   - le chenal d'accès de Ouistreham, dragué, rendu en estran ;
   - la fosse Nord de l'embouchure ;
   - le Nord du chenal de Rouen, avec la zone de déblais.

   Ce sont des fautes de navigation, même si elles sont du côté sûr.
3. **Les blocs rectangulaires de la Seine en amont du pont de Normandie** : environ 2 km² pour 1,5 km² dans le MNT brut. Ce sont des artefacts du rang 4 sur des mailles isolées du bord de l'eau.
4. **Le bord au large des grands estrans**, poussé de 100 à 300 m : 19 km² au-delà de 500 m de la côte, sur l'embouchure, la côte Fleurie, l'Orne et la côte de Nacre. La forme reste juste, la limite est trop au large. Cause : la généralisation.
5. **Dans les contours des patchs**, l'estran de la base fait deux fois celui du patch au Havre, et +27 % à Port 2000. Même cause.
6. **Le banc d'Amfard** est **en défaut** : environ un tiers seulement du banc de la carte. Cause : le MNT de façade (2015, 100 m), contre une carte plus récente.
7. **Le zéro du monde** : −3,7 km² (−5 %). Le ZH du monde est plus haut que le réel de 0,1 à 0,3 m sur la côte. C'est la convention du § 7.3.4. Dans l'estuaire, le signe est incertain, les deux sources du SHOM se contredisant de 0,25 m à Honfleur.

### Ce qui est juste
- La position et la forme des grands estrans : banc du Ratier, vasière Nord, roches de Lion et de Langrune, plages de la côte Fleurie, bancs de Merville.
- L'isobathe 0 du MNT brut tombe au bord de la teinte d'estran de la carte, à environ 50 m près, sur la côte de Nacre, Deauville–Villers, les falaises et le Ratier.
- Le MNT de façade concorde avec le Litto3D sur l'estran : 5,9 km² en commun, la base un peu plus profonde, de 0,45 m en médiane.
- Le pied de côte (moins de 150 m) ne gonfle pas l'estran.

### Remèdes, par cause (rien n'est codé)
1. **Généralisation** (causes 1 à 5). Du plus simple au plus juste :
   - **`rang = 1` dans `config/zones/base.toml`.** Une ligne. Retour à 80,0 km² et à la cellule d'avant le 15/11, avec ses petites zones (243 `DEPARE`, dont 132 de moins de 1 mm²), que ETDEL avait demandé de retirer.
   - **Lissage d'une passe quel que soit le rang** : dans `derives.py` l. 285, `PASSES_LISSAGE * rang` devient `PASSES_LISSAGE`. Une ligne. On a 96,6 km² et 271 zones tramées de moins de 1 mm² au lieu de 165. Les patchs ne bougent pas (rang 1). Cela atténue sans régler : les chenaux restent bouchés.
   - **Remède proposé : une ouverture au lieu du moins profond seul.** Elle prend le moins profond à `rang` mailles, puis le plus profond à `rang` mailles, bornée par le fond de la carte du rang 1, avec une passe de lissage.
     - Elle ne déplace pas les isobathes des pentes et elle garde la règle « jamais plus profond » : 80,3 km², comme au rang 1.
     - Elle comble les petites fosses et les crans.
     - Elle ne retire pas les petits hauts-fonds : c'est impossible sans rendre la carte plus profonde que le fond. Il reste 344 zones tramées de moins de 1 mm², contre 442.
     - Une dizaine de lignes dans `derives.deriver`, à la place de la boucle des l. 283–285, avec une fonction « plus profond des 9 voisines » symétrique de `fond_carte`.
   - **Garde des chenaux, dans tous les cas.** La plus simple est de tirer l'estran et la tranche 0–2 m du fond du rang 1, et les autres isobathes du rang généralisé. Trois lignes. Le contrôle de bande de `derives.py` (l. 410–413) reste vrai.
   - **Coût** : une passe des dérivés de la base (12 à 19 min) et de l'export (37 s), revue des vues par ETDEL, nouvelle validation. Les patchs ne changent pas au bit près (rang 1 par défaut), à revérifier à la relance comme d'habitude.
   - **Le commentaire de la fiche est à corriger** (« au plus 100 m »).
2. **Zéro du monde** (cause 7) : rien à faire dans la base tant que la convention du § 7.3.4 tient. Si ETDEL veut l'estran de la carte au mètre près, l'estran pourrait se tirer du ZH réel (BathyElli) pour la seule limite de l'estran. C'est un changement de convention, à lui de trancher. Cela ajoute 4 km².
3. **MNT de façade** (banc d'Amfard) : à reprendre par le patch de l'estuaire ou de la Seine, avec le relevé de la carte (§ 7.4.2), comme au Havre. Rien dans la base.
4. **Trait de côte OSM** : rien de mesuré qui fausse l'estran. Les ports sont fermés par choix (§ 7.5.1). La rive Nord en amont du km 355 est en terre dans OSM, en prés salés et roselières sur la carte. Je n'ai pas mesuré ce que la carte y teinte en estran.

## Doutes
1. **Les distances aux cartes sont lues à vue**, sur des cartes côtières (niveau 14). Les éditions ne sont pas connues : le fichier dit « Updated on 2025-11-11 ». Les bancs de l'estuaire bougent.
2. **ZH réel dans l'estuaire et la Seine.** BathyElli et les RAM s'y écartent de 0,25 m à Honfleur, et BathyElli s'arrête à 0,272° E. La part du zéro dans ces deux secteurs reste à confirmer.
3. **Litto3D sans valeur** (17,9 km² dans les dalles) : fond profond ou eau trouble au levé, je ne sais pas départager.
4. **Bornes des secteurs** : `# ESTIME`. Les largeurs de bande attribuent une maille à l'échantillon de côte le plus proche, ce qui grossit les maximums aux pointes et dans l'estuaire (4 à 4,6 km).
5. **Zones de la table des variantes** : ce sont des régions tramées, non les `DEPARE` après fusion des faces étroites. Seule la comparaison entre variantes vaut.
6. **Ce que ETDEL voit** : je suppose que sa surprise est l'excès, la bande des falaises et les chenaux bouchés. Le défaut du banc d'Amfard va dans l'autre sens.

## Vues (`build/apercus/base/`, non versionnées)
- `estran_causes.png` : l'estran de la cellule par cause (MNT brut, ajout du rang 1, ajout du rang 4, effet du ZH réel), en quatre cadrages.
- `estran_ecart_zh.png` : la carte de l'écart ZH du monde − ZH réel (BathyElli), avec les écarts aux sites des RAM.
- `estran_shom_embouchure.png`, `estran_shom_seine_amont.png`, `estran_shom_le_havre_antifer.png`, `estran_shom_caux.png`, `estran_shom_deauville_villers.png`, `estran_shom_ouistreham_nacre.png` : les superpositions sur la carte du SHOM (MBTiles d'ETDEL). Usage interne seulement, rien n'en est sorti de `build/`.

## Références
**Documents utilisés** :
- `.claude/taches/monde_base_estran.md` ; `.claude/agents/monde_s57.md`, `monde_recette.md`.
- `docs/30_monde.md` § 7.3.4, § 7.4.2, § 7.6.4, § 7.7, § 7.8.2, question ouverte 4 ; `docs/90_organisation.md` § 14.6.
- Journaux `monde_base_baie_de_seine.md`, `monde_base_mnt.md`, `monde_base_cellule.md`, `monde_base_bancs.md`.
- `outils/monde_s57/derives.py` (`fond_carte`, `lisser`, `deriver` l. 283–285, l. 410–413) ; `outils/monde_socle/base_fonds.py` (`sites_ram`, `niveau_moyen`) ; `outils/monde_s57/fonds.py` (`sources`) ; `maree/evaluation.py` (`surface`, `bilineaire`).
- `config/zones/base.toml`, `le_havre.toml`, `port_2000.toml`.
- Données :
  - `maitres/base/mnt_maitre.tif`, `maitre.gpkg` ; `build/derives/base/derives_u3.gpkg` ; `build/derives/le_havre/derives.gpkg`, `build/derives/port_2000/derives.gpkg` ; `maree/ZH.f32`, `PM95.f32` ;
  - SHOM : BathyElli v2.1 (Licence Ouverte 2.0) ; Références Altimétriques Maritimes 2025 ; Litto3D Normandie, Haute-Normandie 2016-2018 (MNT 5 m) ;
  - cartes marines du SHOM en MBTiles d'ETDEL (`03`, `04`, `05`, `France1-12`), en consultation seulement ;
  - OpenStreetMap (trait de côte du maître).

**Documents utiles** :
- SHOM, `Descriptif_Contenu_ProduitExterne_Bathyelli_v2_1.pdf` ; `Descriptif_Contenu_MNT_facade_2015.pdf`.
- OHI, UOC éd. 4.4.0 (§ 5.4.3, estran ; DEPARE, DEPCNT) ; S-57 App. B.1.
- Morphologie mathématique : ouverture et fermeture d'une image en niveaux de gris (Serra, 1982).
