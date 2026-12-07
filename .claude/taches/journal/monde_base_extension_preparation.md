<!-- ETDEL © 2026 — journal de la tâche monde_base_extension_preparation -->
# Base : préparation de l'extension de Cherbourg à Dunkerque (agent `monde_socle`, 15/11/2026)

Préparation seulement. Aucune donnée téléchargée (une page de catalogue lue : l'index de Geofabrik pour la Picardie), rien produit, rien modifié dans `chantiers\base` hors la vue `build\apercus\base\extension.png` (`build\` n'est pas versionné). Scripts de mesure hors du dépôt (`ext_cotes.py`, `ext_mesures.py`, `ext_mesures2.py`, `ext_mesures3.py`, `ext_vue.py`, dans le dossier temporaire de la session). `git status --short` est vide en fin de tâche.

Méthode commune : traits de côte `natural=coastline` des PBF Geofabrik présents (basse et haute Normandie, Nord-Pas-de-Calais, Kent) lus par le pilote OSM de GDAL (couches `lines` et `multipolygons`, comme `base_terre.lire_cote`), et des extraits Overpass `osm_overpass_etendue` (Anglo-Normandes, Sussex, Solent, Dorset, Tamise, Zeebrugge) ; terre et mer sur une grille de 100 m en Lambert Manche, tirées du MNT de façade du SHOM au niveau moyen (aucune valeur à terre : vérifié à Rouen, Caen, Calais, Douvres) ; tuiles de 1 km de la grille fixe ; bande de 15 km = tuile de terre française dont le centre est à 15 km au plus du trait de côte OSM français (ESTIME : bassins de port sans valeur du MNT de façade comptés comme terre).

## 1. Pavage proposé

Grille de 0°54' × 0°30' calée sur la fenêtre existante (C1, qui ne bouge pas) : colonnes A à F aux méridiens 2°12' O, 1°18' O, 0°24' O, 0°30' E, 1°24' E, 2°18' E ; lignes 1 à 4 aux parallèles 49°15', 49°45', 50°15', 50°45', 51°15' N. Trois fenêtres sont coupées sur un méridien ou un parallèle (sommets tous multiples de 0,5', donc communs entre voisines au centimètre, comme le contour de C1). Rectangle MNT : celui des tuiles de 1 km qui contient la fenêtre **avec au moins 100 m de marge** (règle qui redonne exactement le rectangle de C1 ; sans elle, E4 n'aurait que 3 m de marge et A2 0 m).

| Fenêtre | Bornes | km | Mailles de 25 m | Mer | Côte FR | Contient | Côte étrangère la plus proche |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **C1** (existante) | 0°24' O–0°30' E × 49°15'–49°45' N | 66,2 × 56,8 | 2 680 × 2 320 = 6,22 M | 54 % | 148 km | Ouistreham, Seine, Le Havre, Antifer, Étretat ; **patchs Le Havre, Port 2000, Antifer, Seine (tous ici)** | 110 km |
| A1 | **2°06' O**–1°18' O × **49°20'**–49°45' N | 58,1 × 46,6 | 2 360 × 1 920 = 4,53 M | 43 % | 195 km | Cherbourg (rade et port), cap de la Hague, Goury, Omonville ; côte Ouest du Cotentin jusqu'à 49°20' | 3,4 km (Écréhou, au Sud) ; Aurigny à 4 km à l'Ouest |
| B1 | 1°18' O–0°24' O × 49°15'–49°45' N | 65,5 × 56,0 | 2 680 × 2 280 = 6,11 M | 74 % | 142 km | Gatteville, Barfleur, Saint-Vaast, Saint-Marcouf, baie des Veys, Grandcamp, Port-en-Bessin, Arromanches | 44,5 km |
| C2 | 0°24' O–0°30' E × 49°45'–50°15' N | 65,5 × 56,8 | 2 680 × 2 320 = 6,22 M | 99 % | 15 km | Fécamp, le large de la baie de Seine | 53,9 km |
| D2 | 0°30' E–1°24' E × 49°45'–50°15' N | 66,2 × 57,5 | 2 720 × 2 360 = 6,42 M | 65 % | 89 km | Saint-Valery-en-Caux, Dieppe, Le Tréport | 56,9 km |
| E2 | 1°24' E–2°18' E × 49°45'–50°15' N | 66,8 × 58,3 | 2 720 × 2 360 = 6,42 M | 5 % | 44 km | Mers, Ault, Cayeux, le Hourdel (rive Sud de la baie de Somme) | 79,5 km |
| E3 | 1°24' E–2°18' E × 50°15'–50°45' N | 66,2 × 58,3 | 2 720 × 2 360 = 6,42 M | 19 % | 115 km | baie de Somme, Le Crotoy, Berck, Étaples, Le Touquet, Boulogne (le parallèle passe à 1 km au Nord du port) | 34,7 km |
| E4 | **1°25' E**–2°18' E × 50°45'–51°15' N | 64,3 × 58,2 | 2 640 × 2 400 = 6,34 M | 64 % | 130 km | Wimereux, Gris-Nez, Blanc-Nez, Calais, Gravelines, Dunkerque Ouest | **0,8 km** (Kent, Deal, 1°24,3' E) |
| F4 | 2°18' E–**2°34' E** × 50°45'–51°15' N | 21,5 × 56,4 | ≈ 920 × 2 280 ≈ 2,1 M (ESTIME, mesuré 2,01 M à 2°33') | 38 % | 26 km | Dunkerque (port Est), Bray-Dunes, frontière (à la côte vers 2°33,4' E) | 60,8 km |
| A2 (large, option) | 2°06' O–1°18' O × 49°45'–50°15' N | 57,6 × 55,9 | 5,38 M | 100 % | — | large de Cherbourg | 4,8 km (Aurigny, au Sud-Ouest) |
| B2 (large, option) | 1°18' O–0°24' O × 49°45'–50°15' N | 64,9 × 56,0 | 6,12 M | 100 % | — | large de Barfleur | 36,1 km |
| D3 (large, option) | 0°30' E–1°24' E × 50°15'–50°45' N | 65,5 × 57,5 | 6,12 M | 100 % | — | large de la Picardie | 9,8 km (Sussex, au Nord) |

**Jusqu'où au large, sans la rive anglaise** (mesuré sur la grille complète A0 à F4 ; vue jointe) :
- aucune terre étrangère jusqu'à **50°15' N** de 2°06' O à 1°24' E (rangée 2) ; la côte anglaise commence à 50°34,5' N (île de Wight, Dorset) et 50°44' N (Beachy Head) ;
- entre 0°30' et 1°24' E, la mer est libre jusqu'à **50°45' N** (D3, à 9,8 km du Sussex) ; la rangée 4 à l'Ouest de 1°24' E contient le Kent et le Sussex (D4 : 39 morceaux de côte anglaise) ;
- à l'Est de 1°24' E, jusqu'à **51°15' N**, sauf un liseré du Kent à Deal (1°24,0' à 1°24,3' E, 51°09,8' à 51°14,7' N) : E4 commence donc à 1°25' E ;
- à l'Ouest : Aurigny va jusqu'à 2°09,4' O et 49°44,3' N, Écréhou jusqu'à 1°54,7' O et 49°18,0' N, Jersey jusqu'à 49°18,0' N : A1 coupé à 2°06' O et 49°20' N, la Hague comprise ;
- à l'Est : la frontière est à 2°33,4' E à la côte (communes françaises d'OSM) ; F4 s'arrête à 2°34' E : aucune terre belge entre 50°54' et 51°02,4' N, un liseré de dunes de De Panne au Nord (≤ 3 km², ESTIME d'après la frontière lue à 51,06 et 51,08° N) ; 36 km² de communes françaises (Hondschoote, Les Moëres) restent à l'Est (bande seulement, aucune côte).

Limite Nord la plus simple : **des fenêtres qui s'arrêtent avant**, sans limite en mer dessinée : 50°15' N à l'Ouest de 0°30' E (49°45' si les fenêtres du large ne sont pas faites), 50°45' N de 0°30' à 1°24' E (avec D3), 51°15' N à l'Est. Conséquence : le détroit à l'Ouest de 1°25' E, donc une partie du DST du Pas de Calais, n'entre dans la base qu'avec la rive anglaise.

**Variantes** (le choix de taille n'est pas serré : je propose la même taille) :
- V1, proposée : 8 fenêtres côtières de la taille de C1, et 3 du large en option. Chaque fenêtre coûte ce que C1 a coûté (6 M de mailles, 1,8 Gio, 12 à 19 min de dérivés).
- V2, fenêtres doubles en hauteur (D2 + D3, E2 + E3) : 12,4 et 12,9 M de mailles, ≈ 3,6 Gio (ESTIME, à proportion de C1 ; la machine en a 31,8), ≈ 25 à 40 min de dérivés chacune, cellule D2 + D3 ≈ 2,7 Mo ; deux bords communs de moins, mêmes dalles. Gain faible, chaque relance plus longue.
- Fenêtres de bande seule (B0, C0, D1, bas de la colonne A) : aucune côte, seulement la bande de 15 km au Sud de la côte de Nacre et du Bessin (C1 elle-même s'arrête à 4 km dans les terres à Ouistreham) ; 949 tuiles de bande ; 150 dalles de terre dont 46 de bande ; pas de cellule. **Non proposées maintenant** : elles ne servent qu'à la 3D, à décider avec elle.

## 2. Sources : présent, manquant

**Trait de côte OSM.** basse-normandie → A1, B1 ; haute-normandie → C2, D2 et E2 jusqu'au Hourdel ; nord-pas-de-calais → E3 (Nord de la baie), E4, F4 (et la côte belge jusqu'à 3°06,5' E, voies complètes de Geofabrik) ; kent → contrôle de E4 seulement. Méthode du journal : fusion de toutes les voies des trois PBF français, bouts libres listés. Résultat : une ligne continue de 800 km du Mont-Saint-Michel (48°36,6' N 1°40,9' O, hors étude) à la baie de Somme, une de 318 km de la baie de Somme à 51°18,9' N 3°06,5' E ; **seule lacune : l'intérieur de la baie de Somme** (bouts libres à 50°12,8' N 1°33,9' E et 50°15,4' N 1°35,4' E, plus trois morceaux de 0 à 10 km entre 50°11,1' et 50°15,0' N, 1°35,6' à 1°38,6' E). Il manque l'extrait **Picardie** : `https://download.geofabrik.de/europe/france/picardie-261101.osm.pbf`, 127 Mo (index de Geofabrik lu le 15/11/2026 ; il n'y a pas de 261102, le plus proche des extraits présents ; le dernier est 261114, 127 Mo).

**Relief, RGE ALTI à 5 m** (grille fixe de `telecharger.dalles`, dalles de 10 km Lambert-93 ; 16 Mo chacune) : dalles des huit fenêtres côtières, hors des 49 présentes :

| | Cadre entier (ce que ferait une ligne `wms` par fenêtre) | Qui touchent la terre française | Qui touchent la bande de 15 km |
| --- | --- | --- | --- |
| Dalles | 290 | **167** | 116 |
| Volume | 4,64 Go | **2,67 Go** | 1,86 Go |

Par fenêtre (terre / bande / nouvelles de bande) : A1 25/25/25, B1 25/25/18, C2 4/4/2, D2 23/22/19, E2 42/14/11, E3 49/24/21, E4 24/20/17, F4 9/6/3 (F4 compté à 2°33' E, ± 1 dalle à 2°34'). Les fenêtres du large n'en demandent aucune. Durée ESTIME à proportion de C1 (49 dalles en quelques minutes, une coupure 504 reprise par relance) : 3,4 fois plus pour 167 dalles. Je propose les **167 dalles de terre** : `base_fonds` reste tel quel pour le relief (contrôle « comblé ≤ 1 % de la terre » inchangé) ; avec les 116 de bande seulement, il faut changer ce contrôle et l'intérieur des terres serait comblé à plat.

**Fonds.** Le MNT de façade au niveau moyen (de 6° O à 5,85° E, 43,25° à 52,9° N) couvre toutes les fenêtres : aucun trou en mer ; 37 éclats sans valeur loin de toute côte, chacun de moins de 0,12 km², dans des bassins du Havre et de Calais et dans la Seine à Rouen (comblés comme dans C1).

**Niveaux.** Surfaces `maree/ZH.f32` et `PM95.f32` (grille de 1,5 km, 452 × 233 nœuds) : aucun vide sur toute la zone d'étude, terre comprise. ZH de −6,01 m (A1, Raz Blanchard) à −2,73 m (F4) ; PM95 de +1,29 m (A2) à +5,26 m (A1). Sites des RAM rattachés à l'IGN69 : 26 à moins de 20 km des fenêtres, dont 21 sur la côte de Goury à Dunkerque ; chaque fenêtre côtière en a au moins un (E2 : 1, E3 : 2, F4 : 1). Plus grands intervalles entre sites successifs : **Le Tréport → Le Touquet 51,8 km** (baie de Somme, aucun site), Ouistreham → Honfleur 38,1, Calais → Dunkerque 36,2, Boulogne → Calais 33,8 km.

## 3. Ce que les outils doivent changer (non codé)

Le plus petit changement : **une fiche par fenêtre, un argument `--zone`**, comme les outils de patch.
- `base_terre.py`, `base_fonds.py` : `ZONE` lu de `--zone` (défaut `base`) ; la fenêtre lue dans la fiche (`[fenetre]` ouest, sud, est, nord), à défaut `[fenetre_demarrage]` de `region_manche.toml` : C1 inchangée au bit près. Rectangle contrôlé avec la marge de 100 m (même rectangle pour C1). `APERCUS`, `POINTS`, `PROFILS` et les comparaisons aux patchs de `mesures()` (Le Havre, Port 2000, et la fenêtre de démarrage écrite en dur, ligne 147) : gardés pour `base`, lus dans la fiche pour les autres (points de contrôle à relever dans les dalles après téléchargement). `[sources].relief` devient une liste de dossiers (`ign_rge_alti/baie_de_seine` et un nouveau `ign_rge_alti/base`, pour ne pas toucher la ligne déjà au registre). Une vingtaine de lignes en tout, ESTIME.
- `telecharger.py` : les dalles listées dans les fiches (`[sources].relief_dalles`, coins Lambert-93), une ligne de table par dalle, comme Port 2000 (`PORT_2000`) : aucun mécanisme nouveau, et pas de dalle toute en mer. Une ligne pour l'extrait Picardie.
- `derives.py`, `exporteur.py`, `apercu.py` : rien (déjà `--zone` ; une zone sans `[niveaux]` lit les surfaces).
- Noms : zone `base_<lieu>`, fiche `config/zones/base_<lieu>.toml`, maître `maitres/base_<lieu>/`, code d'identifiant `B` + 3 lettres, cellule `XX3` + 5 : A1 `base_cherbourg` BCHE XX3CHERB ; B1 `base_bessin` BBES XX3BESIN ; C2 `base_fecamp` BFEC XX3FECAM ; D2 `base_dieppe` BDIE XX3DIEPP ; E2 `base_somme` BSOM XX3SOMME ; E3 `base_boulogne` BBOU XX3BOULO ; E4 `base_calais` BCAL XX3CALAI ; F4 `base_dunkerque` BDUN XX3DUNKE ; large : `base_large_cherbourg` BLCH XX3LCHER, `base_large_barfleur` BLBA XX3LBARF, `base_large_somme` BLSO XX3LSOMM. C1 garde `base`, BASE, XX3SEINE.

**Bord commun de deux fenêtres** (raisonnement sur le code, deux mesures) :
- Terres et côte : même trait de côte OSM, même limite au centimètre (sommets des parallèles communs) : les terres sont coupées sur la même ligne des deux côtés, la côte en deux objets dont les bouts coïncident.
- Mer : le MNT de façade et les surfaces de marée sont les mêmes partout ; les isobathes se tracent maille par maille sur la grille de 25 m, calée sur le kilomètre dans toutes les fenêtres : dans la marge commune des rectangles, les deux MNT donnent les mêmes fonds et les isobathes se raccordent, sauf à quelques mailles du bord d'un rectangle (d'où la marge de 100 m) et là où la côte croise le bord : la terre de la marge, hors du maître, compte comme une eau très peu profonde et peut faire une ou deux mailles d'estran (la clé existante `[derives].sans_voisines_hors_patch` l'éviterait, à essayer sur la première fenêtre).
- Terre : le niveau moyen en IGN69 est interpolé depuis les sites des RAM choisis par fenêtre : mesuré, écart au bord commun B1|C1 2,4 cm au plus, C1|C2 6,1, C2|D2 5,3, E3|E4 10,8 cm. Avec les 26 sites de toute la base pour chaque fenêtre (une ligne), l'écart devient nul et le MNT de C1 change de 0,4 cm en médiane, 2,3 cm au plus (à terre ; cellule de C1 à revérifier, sans doute identique).
- Sondes : les carrés de 3,6 km partent du coin de chaque rectangle et un carré coupé par la limite n'a pas de sonde : dans XX3SEINE, la sonde la plus proche est à 3,4 km du bord Ouest et à 4,4 km du bord Nord ; au bord commun, jusqu'à ≈ 8 km sans sonde. À accepter, ou carrés calés sur un pas absolu de 3,6 km (quelques lignes, zones sans `[niveaux]` seulement, pour ne pas toucher les patchs ; la cellule de C1 changerait).
- Contrôle à ajouter (par paire de fenêtres voisines, après l'export de la seconde) : bouts de côte et limites de terre au bord commun confondus à 1 cm ; MNT identiques dans le recouvrement des rectangles, en mer exactement, à terre à 1 cm près ; chaque isobathe qui atteint le bord d'un côté retrouvée de l'autre, même VALDCO, à une maille près ; zones de profondeur de part et d'autre de chaque segment du bord de même DRVAL1/DRVAL2.

## 4. Coûts

| | 8 fenêtres côtières | 3 du large (option) |
| --- | --- | --- |
| Téléchargement | Picardie 127 Mo ; RGE ALTI 167 dalles, 2,67 Go | rien |
| Mailles | 44,5 M (C1 : 6,22 M) | 17,6 M |
| Terre/mer | ≈ 65 à 120 s par fenêtre (C1 : 65 s, surtout la lecture des PBF ; Nord-Pas-de-Calais plus gros) ESTIME | idem |
| MNT | ≈ 4 à 5 min par fenêtre (C1 : 257 s) ESTIME | moins (pas de relief) |
| Dérivés | 12 à 19 min et 1,8 Gio par fenêtre (C1 mesuré) : 1,6 à 2,5 h | ≈ 40 à 60 min ESTIME |
| Export | ≈ 40 s par fenêtre | idem |
| Cellules (ESTIME : 939 Ko × longueur des isobathes du MNT de façade / celle de C1) | A1 1,0 Mo, B1 1,0, C2 0,85, D2 1,06, E2 0,11, E3 0,50, E4 1,85 (bancs de Flandre), F4 0,49 : ≈ 6,9 Mo, toutes sous 5 Mo | A2 0,29, B2 0,71, D3 1,61 Mo |
| MNT maîtres (ESTIME : 21,8 Mo × mailles / celles de C1) | ≈ 156 Mo | ≈ 62 Mo |
| `maitre.gpkg` | ≈ 1 Mo chacun | ≈ 0,1 Mo |

Dépôt : la base complète pèserait ≈ 240 Mo de MNT (C1 comprise), et chaque régénération autant de plus dans l'historique Git. Le MNT de base se refait au bit près depuis les sources et la fiche, sans retouche : je propose de **ne plus versionner `maitres/base*/mnt_maitre.tif`** (empreinte SHA-256 notée dans la fiche), et de garder `maitre.gpkg` versionné. C'est une exception au § 7.11.2 (« maîtres versionnés ») : décision d'ETDEL ; celui de C1 est déjà dans l'historique.

3D à venir : tuiles de 1 km qui portent de la terre de la bande de 15 km : A1 1 511, B1 1 083, C1 1 638, C2 63, D2 1 073, E2 723, E3 1 163, E4 940, F4 322, soit **8 367** (6 753 sans C1 ; mesuré : c'est 1 638 pour C1, le journal estimait 1 500) ; niveaux grossiers : 2 276 de 2 km, 648 de 4 km, 207 de 8 km. Toute la terre des fenêtres, bande ou non : 12 721 tuiles hors C1.

## 5. Ordre proposé et téléchargements à demander

1. Changement d'outils (§ 3), rejeu de C1 : maître, MNT et cellule aux mêmes empreintes (si les sites des RAM de toute la base sont retenus, le MNT de C1 change de 2,3 cm au plus : à valider).
2. Téléchargements en une fois (tableau ci-dessous).
3. De proche en proche depuis la baie de Seine, contrôle de couture à chaque nouvelle voisine : **B1** (pilote : un seul PBF, 18 dalles), **A1**, **C2**, **D2**, **E2** (Picardie), **E3**, **E4**, **F4**. Puis, si ETDEL les veut, A2, B2, D3.

| Jeu | Source | Adresse | Taille | Licence |
| --- | --- | --- | --- | --- |
| `osm_geofabrik_picardie` | Geofabrik, extrait OpenStreetMap | `https://download.geofabrik.de/europe/france/picardie-261101.osm.pbf` | 127 Mo | ODbL 1.0, © contributeurs OpenStreetMap |
| `ign_rge_alti_base` | IGN, RGE ALTI 5 m, WMS de la Géoplateforme (couche `ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES`, format `image/x-bil;bits=32`) | `https://data.geopf.fr/wms-r/wms`, 167 dalles de 10 km (grille de `telecharger.dalles`), liste à écrire dans les fiches | 2,67 Go (16 Mo par dalle) | Licence Ouverte 2.0 |

Rien d'autre : MNT de façade, surfaces de marée, RAM, extraits de Kent et Overpass sont présents.

## 6. Vue

`build\apercus\base\extension.png` (regardée) : côte française présente, rive anglaise, îles Anglo-Normandes et Belgique, pavage (C1 en noir, côtières en bleu, large en tirets), dalles présentes (gris), à télécharger (orange : bande ; orange pâle : le reste de la terre), bouts libres de la baie de Somme, rectangles des patchs, sites des RAM.

## 7. Doutes

- Goury : niveau moyen à 0,233 m IGN69 contre 0,513 à Omonville (8 km) et 0,639 à Herqueville (6 km) : une pente de 0,4 m dans la Hague, reprise telle quelle par l'interpolation dans A1. Rattachement des RAM à revoir à la source avant A1.
- Picardie au 01/11 contre 02/11 pour les trois autres extraits : `date_osm` est une seule date par fiche ; pour E2 et E3, prendre 20261101 (un jour d'écart) ou retélécharger les quatre extraits à une même date (≈ 620 Mo).
- E4 passe à 0,8 km de la côte du Kent (1°25' E) : suffisant pour la cellule, mais sans marge pour une côte OSM qui bougerait.
- Les limites coupent Boulogne (parallèle à 1 km au Nord du port) et le port de Dunkerque (2°18' E, entre le port Ouest et le port Est) : sans effet sur la base, qui ignore les ports ; un patch y couvrira deux cellules de base.
- Liseré belge de F4 : sans RGE ALTI (service français), comblé (≤ 3 km², ESTIME, sous le seuil de 1 %).
- Bande, tuiles et tailles de cellules sont mesurées à 100 m et 1 km sur le MNT de façade, non sur un maître : ordres de grandeur.

## Références
Documents utilisés : `docs/30_monde.md` § 7.3.1, § 7.3.5, § 7.3.6, § 7.3.7, § 7.4, § 7.5, § 7.11, § 7.13 ; `.claude/taches/monde_base_extension_preparation.md` ; `.claude/agents/monde_socle.md` ; journaux `monde_base_baie_de_seine.md`, `monde_base_terre_mer.md`, `monde_base_mnt.md`, `monde_base_cellule.md` ; `outils/monde_socle/base_terre.py`, `base_fonds.py`, `telecharger.py` ; `outils/monde_s57/derives.py` ; `config/region_manche.toml`, `config/zones/base.toml`, fiches des patchs (Le Havre, Port 2000, Antifer, Seine) ; index de Geofabrik `https://download.geofabrik.de/europe/france/` (lu le 15/11/2026) ; sources présentes : PBF Geofabrik du 02/11/2026, `osm_overpass_etendue`, MNT de façade HOMONIM au NM, RAM 2025, `maree/ZH.json`.
Documents utiles : `docs/90_organisation.md` § 14.6 ; `docs/00_cadre.md` ; journaux `monde_base_estran.md`, `monde_base_rang_1.md`.
