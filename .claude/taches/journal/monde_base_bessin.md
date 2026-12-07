<!-- ETDEL © 2026 — journal de la tâche monde_base_bessin -->
# Base, extension, étape B : fenêtre pilote Barfleur–Bessin (`base_bessin`) et contrôle de couture (agents `monde_socle`, `monde_s57`, 15/11/2026)

Copie de travail `chantiers\base`, branche `chantier/base` (`0e9caf7` et les changements non commités de l'étape A, gardés). Aucun commit, aucun `git stash`, aucun téléchargement, aucune fenêtre à l'écran ; rien écrit dans `maitres/base/` ni `build/apercus/base/`.

## Réponse courte
- **Fenêtre produite, mêmes octets en deux passes** pour `maitre.gpkg`, `mnt_maitre.tif` et `XX3BESIN.000`.
- **Deux contrôles bloquants échouent, tous deux hors de mon périmètre (rien n'y est changé) :**
  1. **exporteur** : GDAL émet un avertissement en relisant la cellule (`organizePolygons() received a polygon with more than 100 parts`) : la zone 20–30 m a 101 trous. L'exporteur s'arrête après avoir écrit la cellule, avant le catalogue et les raccords. J'ai fait passer ses contrôles hors du dépôt, ce seul avertissement écarté : **tous passent**, raccords avec `XX3SEINE.000` compris.
  2. **couture, MNT en mer** : jusqu'à 0,19 m d'écart d'une fenêtre à l'autre (médiane 1,5 mm), où l'on attend zéro. Cause trouvée : `Grille.projeter` (`outils/monde_s57/fonds.py`) rééchantillonne le MNT de façade avec le transformateur approché de GDAL (tolérance 0,125 pixel par défaut). Avec la tolérance 0, l'écart est nul sur toutes les 150 229 mailles.
- **Couture terres, côtes et carte : bonne.** Un bout de côte de chaque côté, à 0,0 mm ; aucune terre face à de l'eau. Isobathes raccordées à 0,4–1,6 m ; tranches discordantes sur 15 m de bord en tout.
- **Estran : ce qui cloche le plus est en baie des Veys, et ce n'est pas la généralisation** (la cellule n'a que ×1,01 sur le MNT brut dans la baie). Le MNT de façade ne voit pas les chenaux :
  - la **passe d'Isigny** (balisée, 0,4 à 0,6 m de fond, environ 5 km) est en estran ;
  - la **fosse de la baie du Grand Vey** (1 à 1,2 m) est en estran ;
  - le **canal de Carentan** et la **Vire** en aval du Grouin sont en estran ;
  - l'entrée de la baie est fermée par l'estran entre le banc de la Madeleine et les roches de Grandcamp.

  En regard, l'estran de la cellule **manque** de 150 à 400 m sur la pointe du banc de la Madeleine et sur l'Ouest des roches de Grandcamp.

## 1. Production
Commandes de la tâche, depuis la copie de travail, en arrière-plan (script de chaîne hors dépôt, dans le bloc-notes).

| Étape | Passe 1 | Passe 2 | Sortie |
| --- | --- | --- | --- |
| `base_terre --zone base_bessin` | 34 s | 30 s | tous les contrôles passés |
| `base_fonds --zone base_bessin` | 179 s | 150 s | tous les contrôles passés ; passe 2 : « MNT à l'empreinte de la fiche » |
| `derives --zone base_bessin` | 1 247 s (20,8 min) | 1 254 s | tous les contrôles passés |
| `exporteur --zone base_bessin` | arrêt à 4 s | arrêt à 4 s | cellule écrite, contrôle GDAL en échec (§ 3) |
| contrôles de l'exporteur, hors dépôt | 51 s | — | tous passés, raccords compris |
| `apercu --zone base_bessin` | 2 s | — | 4 vues ; GDAL redonne le même avertissement |
| `base_couture base base_bessin` | 13 s | — | § 4 |

**`base_fonds` n'est pas devenu lent** : 150 à 180 s pour 216 dalles fusionnées, contre 232 s pour la baie de Seine.

### Empreintes (SHA-256), identiques aux deux passes
| Fichier | Taille | Empreinte |
| --- | --- | --- |
| `maitres/base_bessin/maitre.gpkg` | 1 003 520 octets | `c76af2a17787e5cf67cb3e3e9434219d463995a7013df81cd6e19fcc53ec3aeb` |
| `maitres/base_bessin/mnt_maitre.tif` | 20,7 Mo | `ae04792a9a22e4efba44b71790d635ffb86b870ba73edf343c16152a568c47ef` |
| `build/enc/ENC_ROOT/XX3BESIN.000` | 1 218 106 octets | `a94d9a828e1013f4efd9e526b5d1257ba95134edf1e5c7c17b8e2bbf7644096b` |

`derives_u3.gpkg` (6,6 Mo) n'est pas aux mêmes octets : `bfa4c16d…0345` puis `1dfec0fe…f4ee`. Le GeoPackage porte l'heure d'écriture (`gpkg_contents.last_change`), que `derives.py` ne fixe pas. Son contenu est le même : même sortie de l'outil, même cellule au bit près. La tâche ne le demandait pas ; je le signale seulement.

### Sorties des contrôles
**`base_terre`**
- limite de la fiche : 218 sommets, flèche 8,4 mm ;
- rectangle : x 502 000 à 569 000, y 444 000 à 501 000 ;
- gabarit, champs, 85 `id_monde` en `BBES-…`, géométries, limites communes : passés ;
- 10 terres et la mer (1 morceau) couvrent la fenêtre sans trou ni chevauchement ; liseré de terre hors de la fenêtre : 52 m² ;
- 4 687 segments du trait de côte : terre à gauche, mer à droite.

**`base_fonds`**
- niveau moyen en IGN69 depuis 6 sites des RAM (Ouistreham, Arromanches, Port-en-Bessin, Grandcamp, Saint-Vaast, Barfleur) : 0,313 à 0,615 m sur la fenêtre ;
- MNT calé et sans trou : de −64,37 à +110,37 m NM ;
- trait de côte à la PM95 du lieu (+2,50 à +4,54 m NM) ;
- comblé : 0,00 % de la terre, 0,05 % de la mer ;
- trois points connus de `[relecture.points]` : Gatteville-Phare +0,13 m, carrefour de la Pointe du Hoc −0,04 m, batterie de Longues +0,06 m (tolérance 1,5 m).

**`derives`**
- géométries valides ;
- 374 surfaces du groupe 1 sans trou ni chevauchement ;
- fond lissé jamais plus profond que le fond de la carte ;
- bande 3 jamais plus profonde que la carte du port ;
- DRVAL1 ≤ fond en 4 263 908 centres de mailles ;
- 162 sondes, aucune plus profonde que le MNT.

**Contrôles de l'exporteur, relancés hors dépôt sur la cellule écrite** (`controle_export.py` : seul l'avertissement `organizePolygons` est écarté) :
- GDAL : 816 objets de 7 classes et 1 M_COVR, géométries assemblées et valides ;
- M_COVR : rectangle 49,25°–49,75° × −1,30°–−0,40°, zone à données 362 451,40 ha ;
- lecteur de Pytheas : 817 objets, aucun avertissement ;
- 85 objets du maître retrouvés par leur FOID ; écart de position maître ↔ cellule 6,2 mm ;
- 170 attributs relus à l'identique ; aucun attribut obligatoire absent ;
- carte jamais plus profonde que le MNT en 4 263 802 points ;
- **raccords** : bande 3 = `XX3BESIN`, `XX3SEINE`, **aucun recouvrement de données dans une même bande** ; les cellules de bande 4 du Havre et de Port 2000 sont couvertes par la bande 3 (0,0 m² hors d'elle).

## 2. Fiche `config/zones/base_bessin.toml` (complétée)
- `[apercus]` : trois cadrages en Lambert Manche (`baie_des_veys_grandcamp`, `saint_vaast_barfleur`, `port_en_bessin_arromanches`), rectangles des quatre coins de ceux de `[relecture].apercus` ;
- `[relecture].apercus` : les mêmes trois cadrages en degrés, graticule de 2' ; `# ESTIME` ;
- `[relecture].points` : trois points OSM, choisis sur terrain plat (moins de 1,7 m d'écart dans 30 m autour, lu dans la dalle), altitude du pixel de la dalle :
  - Gatteville-Phare, node/1434181619 : 13,96 m ;
  - carrefour de la Pointe du Hoc, node/11359068080 : 34,24 m ;
  - batterie de Longues-sur-Mer, node/10796680781 : 73,29 m.

  Le monument de la Pointe du Hoc, l'obélisque d'Utah Beach et le sémaphore de la Hougue ont été écartés : 3 à 27 m d'écart dans 30 m autour.
- `[relecture].profils` : baie des Veys (du large aux marais de Carentan), falaise de la Pointe du Hoc, estran de Saint-Vaast (de Tatihou à la Hougue) ; `# ESTIME` ;
- `[mnt].empreinte` reportée.

## 3. Défauts hors de mon périmètre (non corrigés : quoi et où)
1. **`outils/monde_s57/exporteur.py`, `controler`, l. 645–658.** Un DEPARE de plus de 99 trous fait émettre à GDAL un avertissement de performance, et l'export s'arrête.
   - Ici, la zone 20–30 m a 101 trous ; au Nord de la fenêtre, la zone 30–50 m en a 87.
   - Les géométries sont pourtant assemblées et valides : le contrôle suivant le vérifie.
   - Remède d'une ligne : écarter ce seul message (`warnings.filterwarnings("ignore", message="organizePolygons")` dans le `catch_warnings`).
   - Autre remède : lire avec l'option d'ouverture `OGR_ORGANIZE_POLYGONS=ONLY_CCW`, à essayer.

   **Conséquence aujourd'hui** : `CATALOG.031` n'a pas été réécrit et ne liste pas `XX3BESIN.000`, que l'exporteur a pourtant laissé dans `ENC_ROOT`. Le prochain export de la baie de Seine réécrira le catalogue avec elle et passera les raccords avec elle.

   Les autres fenêtres du large (une zone de 30–50 m piquée de hauts-fonds) y passeront sans doute aussi.
2. **`outils/monde_s57/fonds.py`, `Grille.projeter`.** `rasterio.warp.reproject` y garde sa tolérance par défaut (transformateur approché à 0,125 pixel source, soit environ 10 m sur le MNT de façade). Deux fenêtres voisines n'ont donc pas le même fond sur les mêmes mailles.
   - Mesure, dans le recouvrement des deux rectangles : médiane 1,5 mm, maximum 0,19 m. Avec `tolerance=0`, l'écart est **nul** sur les 150 229 mailles.
   - Dans une même fenêtre, le fond approché s'écarte du fond exact de 5 à 7 mm en médiane, 13 à 15 cm au 99e centile, et jusqu'à 2,72 m dans la baie de Seine (falaise d'Étretat, 49,704° N 0,189° E) et 1,90 m ici (falaises de la Pointe du Hoc, 49,395° N 0,939° O).
   - Remède : `tolerance=0` dans `Grille.projeter`, ou un appel direct dans `base_fonds.py`.
   - **Coût** : les deux changent le MNT de la baie de Seine (`af6a04d9…` validé), et le premier aussi ceux du Havre et de Port 2000. C'est à décider par la session principale et ETDEL. Je ne l'ai pas fait.
   - Le relief à terre (`base_fonds.relief`, moyenne) emploie la même tolérance par défaut. L'écart à terre au bord commun (1,0 cm de médiane, 3,3 cm au plus) reste de l'ordre attendu du niveau moyen interpolé.

`base_terre.py` et `base_fonds.py` : aucun défaut révélé, rien changé. La baie de Seine garde donc ses empreintes. `maitres/base/mnt_maitre.tif` relu à `af6a04d9…bc29d`.

## 4. Contrôle de couture : `outils/monde_socle/base_couture.py` (nouveau, 184 lignes)
`python -m outils.monde_socle.base_couture <zone_a> <zone_b>`. Il lit les deux fiches (`[emprise].contour`), les deux maîtres, les deux MNT et les deux dérivés, et ne modifie rien.
- **Bord commun** : intersection des deux limites, d'un seul tenant (bloquant).
- **Terres et côtes** (bloquant) :
  - bouts des `COALNE_L` posés sur le bord (à `TOLERANCE_LIMITE`, 2 cm) ;
  - chacun a son pendant de l'autre côté à `SEUIL_COTE` = 1 cm (`# ESTIME`, la grille du maître) ;
  - entre ces bouts, chaque tronçon du bord est lu à 0,5 m de part et d'autre (`DECALAGE`, `# ESTIME`) : terre des deux côtés ou eau des deux côtés.
- **Carte**, par bande commune (liste) :
  - bouts d'isobathes sur le bord (à `TOLERANCE_POSITION`, 5 cm) et distance au bout de même valeur de l'autre côté ;
  - tranches DRVAL1–DRVAL2 lues tous les mètres (`PAS_BORD`, `# ESTIME`) de part et d'autre ; l'estran est comparé comme tel, sa borne −H étant propre à chaque zone ;
  - tronçons discordants listés.
- **Sondes** (liste) : distance au bord de la plus proche, de chaque côté.
- **MNT** (en dernier, pour que les listes sortent avant son seuil) :
  - recouvrement des rectangles, mailles confondues (bloquant) ;
  - écart B − A en mer et à terre, terre lue dans les deux maîtres ;
  - en mer, bloquant au-delà de `SEUIL_MER` = 1e-5 m (`# ESTIME`, la simple précision du MNT).

Sortie sur `base` et `base_bessin` :
```
Couture de base et base_bessin
  ok : bord commun d'un seul tenant : 55603.32 m, 2 sommets
  bouts de côte sur le bord : base 1, base_bessin 1 ; écart au pendant 0.0 mm
  ok : chaque bout de côte posé sur le bord a son pendant de l'autre côté à 1 cm près
  ok : 2 tronçons du bord entre bouts de côte : terre des deux côtés (1) ou eau des deux côtés (1), aucune terre face à de l'eau ; terre sur 9305 m du bord
  carte, bande 3 :
    isobathe 0 m de base au bord à 11526 m : pendant de base_bessin à 0.49 m
    isobathe 2 m de base au bord à 12564 m : pendant de base_bessin à 0.43 m
    isobathe 5 m de base au bord à 12662 m : pendant de base_bessin à 0.47 m
    isobathe 10 m de base au bord à 13018 m : pendant de base_bessin à 0.55 m
    isobathe 20 m de base au bord à 18996 m : pendant de base_bessin à 0.96 m
    isobathe 30 m de base au bord à 24317 m : pendant de base_bessin à 1.08 m
    isobathe 30 m de base au bord à 29143 m : pendant de base_bessin à 0.91 m
    isobathe 30 m de base au bord à 29545 m : pendant de base_bessin à 1.06 m
    isobathe 30 m de base au bord à 30050 m : pendant de base_bessin à 1.55 m
    isobathe 30 m de base au bord à 30617 m : pendant de base_bessin à 1.09 m
    isobathe 30 m de base au bord à 31300 m : pendant de base_bessin à 1.11 m
    isobathe 30 m de base au bord à 45325 m : pendant de base_bessin à 1.55 m
    (les 12 mêmes, vues de base_bessin)
    base : borne haute de l'estran (−H) -8.2 m
    base_bessin : borne haute de l'estran (−H) -7.6 m
    tronçon de 11526 à 11527 m (1 m) : base 0–2 m, base_bessin estran
    (… 10 autres tronçons de 1 à 2 m, chacun au bout d'une isobathe)
    tranches de part et d'autre du bord : concordantes sur 55588 m, discordantes sur 15 m (25 tronçons)
    sonde de base la plus proche du bord : à 2801 m (3.7 m)
    sonde de base_bessin la plus proche du bord : à 771 m (26.5 m)
  ok : recouvrement des rectangles : x 567000 à 569000, y 444000 à 501000, mailles de 25 m
  ok : mailles des deux MNT confondues dans le recouvrement
  MNT base_bessin − base, mer : 152835 mailles, |écart| médiane 0.0015 m, maximum 0.1945 m ; mailles à plus de 1 mm : 91612
  MNT base_bessin − base, terre : 29565 mailles, |écart| médiane 0.0101 m, maximum 0.0328 m ; mailles à plus de 1 mm : 29528
AssertionError: MNT en mer : écart maille à maille au plus 1e-05 m
```
- Les discordances de tranches ne font que 1 à 2 m chacune, au bout de chaque isobathe : c'est le décalage de 0,4 à 1,6 m des isobathes, venu de l'écart du MNT en mer (§ 3.2).
- Le bord commun passe à terre sur 9,3 km, à 0°24' O (Bernières–Saint-Aubin).
- −H vaut −8,2 m dans la baie de Seine et −7,6 m ici : c'est attendu, chaque zone prend la plus grande hauteur de PM95 au-dessus du ZH sur son eau.

## 5. Ce que la fenêtre montre (mesuré, rien corrigé)
### Terres
**10 terres**, 959,63 km² ; **75 côtes**, 142,187 km.

| Terre | Surface | Position |
| --- | --- | --- |
| Continent (Cotentin et Bessin, reliés au Sud de la baie des Veys) | 915,46 km² | — |
| Val de Saire, de Saint-Vaast à Gatteville | 43,80 km² | 49,637° N 1,273° O |
| Tatihou | 28,85 ha | — |
| Saint-Marcouf, île du Large | 4,39 ha | — |
| Saint-Marcouf, île de Terre | 2,84 ha | — |
| Fort de l'Îlet (Tatihou) | 0,44 ha | — |
| Roche entre les îles Saint-Marcouf | 0,34 ha | 49,498° N 1,151° O |
| Brise-lame de la Hougue, en terre fermée par OSM | 0,11 ha | 49,582° N 1,274° O |
| Deux roches au Sud-Ouest de l'île de Terre | 0,05 et 0,02 ha | — |

- Le Val de Saire n'est pas une île : la fenêtre le coupe de sa terre à 1°18' O. Il se raccordera à `base_cherbourg`.
- Saint-Marcouf compte donc deux îles et trois roches.

### Ports (harbour, marina et bassins d'OSM, contre la terre du maître)
| Port | Dans le maître | Dans la cellule |
| --- | --- | --- |
| Barfleur | **ouvert** | port asséchant, comme la carte |
| Saint-Vaast | **fermé** : bassin de 6,8 ha tout en terre ; la jetée de la Hougue en brise-lame | — |
| Carentan | **fermé** (et loin dans les terres) | — |
| Isigny | **fermé** | — |
| Grandcamp | **fermé** : 3,8 ha en terre | — |
| Port-en-Bessin | **avant-port ouvert** entre les jetées ; bassins n° 1 et 2 (1,66 et 0,73 ha) **fermés** | l'avant-port est en estran et en 0–2 m |
| Courseulles | **fermé** : bassin Joinville, bassin à flot | — |
| Arromanches (Port Winston) | en mer | — |
| Quinéville | fermé | — |
| petit port de Tatihou | en eau | — |

### Baie des Veys
- **Bras Ouest** (Douve et Taute) : l'eau du maître remonte le canal de Carentan jusqu'à 49,3331° N 1,2045° O, à **3,3 km** du port de Carentan.
- **Bras Est** (Vire) : la côte OSM ferme la Vire à 49,3450° N 1,1180° O, juste en amont de la pointe du Grouin, à **2,8 km** du port d'Isigny. La carte porte le chenal de la Vire et de l'Aure jusqu'à Isigny.
- La Taute n'a pas de bras propre dans le maître.
- Les herbus (prés salés) de la baie sont en eau dans OSM, et en estran dans la cellule comme sur la carte.

### Estran (km²) et terres relevées à la PM95
Secteurs bornés en WGS84, `# ESTIME` à la carte : le premier qui contient la maille. Le MNT brut est mesuré au ZH du monde, sur les mailles en eau du maître dans la fenêtre. La cellule est trammée à 25 m, sa surface est en km².

| Secteur | Estran, MNT brut | Estran, cellule | Cellule ÷ brut | Terre relevée |
| --- | --- | --- | --- | --- |
| Barfleur–Gatteville (lat ≥ 49,62°) | 4,49 | 5,79 | ×1,29 | 1,07 |
| Saint-Vaast–Réville (≥ 49,55°) | 14,43 | 15,44 | ×1,07 | 3,00 |
| Côte Est du Cotentin, Quinéville–Utah, Saint-Marcouf (≥ 49,40°, lon < −1,10°) | 18,24 | 20,18 | ×1,11 | 31,39 |
| Baie des Veys (lon < −1,08°) | 26,99 | 27,18 | ×1,01 | 107,54 |
| Grandcamp–Pointe du Hoc (lon < −0,95°) | 7,20 | 7,97 | ×1,11 | 23,44 |
| Omaha–Port-en-Bessin–Arromanches (lon < −0,58°) | 8,03 | 10,48 | ×1,31 | 3,13 |
| Asnelles–Courseulles–Bernières | 11,57 | 14,06 | ×1,22 | 2,20 |
| **Total** | **90,95** | **101,11** | **×1,11** | **171,77** |

Surfaces de la cellule : 25 DEPARE d'estran, 101,03 km² (DRVAL1 −7,6 m).

**Terres relevées à la PM95** : 178,5 km² sur tout le rectangle (sortie de l'outil), dont 171,8 km² dans la fenêtre ; de 1,10 m en moyenne, 6,67 m au plus (lieu de ce maximum non cherché).
- Marais du Cotentin (Douve, Taute, Merderet, à l'Ouest de 1°09' O) : 108,1 km². Groupes de 44,6, 34,1, 33,2 et 27,1 km².
- Marais de la Vire et de l'Aure (Bessin, à l'Est de 1°09' O) : 63,7 km², dont 24,3 km² le long de l'Aure.
- Le profil de la baie des Veys montre ces marais à plat, à la PM95, sur les quatre derniers kilomètres.

**Eau rabaissée à la PM95** : 3,58 km² (0,9 km² dans la baie de Seine).
- Herbus de la baie des Veys (Brévands, 1,0 km² ; milieu de la baie, 0,3 km²) : le MNT de façade les met 0,1 à 0,6 m au-dessus de la PM95.
- Anse du Cul-de-Loup et Saire : 0,4 et 0,2 km², jusqu'à 2 m au-dessus de la PM95.
- Pied des falaises de Longues (0,08 km², jusqu'à **25,8 m** au-dessus) et de la Pointe du Hoc (8,4 m) : le MNT de façade de 100 m y prend le haut de la falaise. Le pied de la falaise devient un estran plat à la PM95, de 50 à 100 m de large (profil de la Pointe du Hoc).

**Origine des mailles** : RGE ALTI 22,17 % ; MNT de façade 73,04 % ; comblé à terre 0,00 % (67 mailles) ; comblé en mer 0,03 % (2 109 mailles, au large d'Arromanches surtout : caissons du port Mulberry) ; relevé 4,67 % ; rabaissé 0,09 %.

### Cellule
- **XX3BESIN.000** : 1 218 106 octets. La préparation l'estimait à 1,0 Mo, contre 939 Ko pour XX3SEINE.
- Objets : COALNE 75, DEPARE 364, DEPCNT 364, LNDARE 10, M_COVR 1, M_NSYS 1, M_QUAL 1, SOUNDG 1 (162 sondes, une par carré de 3,6 km).
- Vecteurs : 1 nœud isolé, 465 nœuds connectés, 489 arêtes.
- DEPARE les plus trouées : 20–30 m (101 trous), 30–50 m (87), 10–20 m (62), 0–2 m à l'Ouest de Saint-Vaast (28).

## 6. L'estran contre la carte du SHOM
Superpositions `build/apercus/base_bessin/estran_shom_baie_des_veys.png` et `estran_shom_saint_vaast_barfleur.png`.
- **Fond** : tuiles des MBTiles d'ETDEL `05-Ouistreham-StVaast`, `06-StVaast-Anglos-Grandville` et, pâli dessous, `France1-12`. Peintes du niveau 12 au niveau 17, la plus fine dessus, sur une toile au niveau 15 (environ 3,1 m par pixel), en Web Mercator.
- **Part peinte, baie des Veys** : niveau 14 sur 71 %, niveau 12 sur 25 % (l'intérieur des terres), niveau 17 sur 2,5 % (Grandcamp).
- **Part peinte, Saint-Vaast–Barfleur** : niveau 17 sur 90 %, niveau 14 sur 10 %.
- **Tracés** : rouge, limite de l'estran de la cellule (DEPARE à DRVAL2 = 0, relus par GDAL) ; bleu, isobathe 0 du MNT brut au ZH du monde ; noir, trait de côte de la cellule.
- Script hors dépôt (`shom.py`, dans le bloc-notes) ; rien n'en est recopié dans un fichier versionné.

Distances lues à vue. Sur les cartes, l'estran est teinté en vert ; les fonds de 0 à 5 m en bleu.

### Baie des Veys
- **Utah Beach, au Nord du banc de la Madeleine** : juste à 50 m près. Le rouge suit le bord vert, avec la sonde (0,2) en îlot d'estran.
- **Pointe du banc de la Madeleine** (Est, vers les bouées n° 1 et 2) : **l'estran manque de 150 à 400 m**. La carte teinte le banc jusqu'à l'isobathe 0, qui tourne au large de la bouée n° 2 ; le rouge et le bleu coupent court.
- **Entrée et fosse de la baie du Grand Vey** : **l'estran dépasse, et c'est une faute de navigation.**
  - La carte porte la passe en eau entre la Madeleine et les Roches : (1,9), 0,2 et 1 m, puis la fosse « BAIE DU » à 1–1,2 m et la **passe d'Isigny** balisée, 0,4–0,6 m, sur environ 5 km jusqu'à la pointe du Grouin.
  - La cellule ferme tout en estran : le rouge passe tout droit, au Nord, de la Madeleine aux Roches, et laisse le reste de la baie d'un seul tenant en estran. Le bleu fait de même.
  - C'est le MNT de façade (maille de 100 m) qui ne voit pas des chenaux de 100 à 300 m. La généralisation n'y est pour rien (×1,01 dans la baie).
- **Passe de Carentan** (balisée, asséchante à 1,6–3,4 m) : juste, elle est en estran sur la carte aussi.
- **Canal de Carentan** (balisé, en bleu sur la carte jusqu'aux feux de la pointe de Brévands et au-delà) et **chenal de la Vire** en aval du Grouin : **en estran dans la cellule**. Trop étroits (moins de 100 m) pour le MNT de façade.
- **Intérieur de la baie** (Grand Vey, banc de la Ravine, herbus de Brévands) : juste. Tout est estran sur la carte comme dans la cellule.
- **Roches de Grandcamp** :
  - à l'Est de 1°03' O : le rouge suit le bord rocheux de la carte à 50–100 m près ; quelques têtes isolées au large restent dehors ;
  - **à l'Ouest** (de l'entrée de la baie à la Pointe de Maisy) : **l'estran manque de 300 à 400 m**, le bord des Roches et les sondes (1,5) étant au large du rouge.
- **Grandcamp–Pointe du Hoc** : juste à 50–100 m.

### Saint-Vaast–Barfleur
- **Anse de Gattemare**, du bord Ouest de la fenêtre au Houmaizel : **l'estran dépasse de 200 à 340 m**. La carte n'a qu'une bande verte de 120 m le long de la plage du Vicq ; le rouge passe à 4,1–2 m de fond. Le bleu est déjà 50 à 100 m au large.
- **Pointe de Barfleur, Gatteville** : juste à 100 m sur le pourtour.
- **Côte Est, jusqu'à l'anse de Crabec** : juste ou un peu court, de 100 à 200 m. Les têtes de roches au large manquent : rochers de Quilleboeuf, les Écoutes. Flicard a son îlot d'estran.
- **Port de Barfleur** : ouvert dans le maître, asséchant dans la cellule comme sur la carte.
- **Plateau des Antiquaires et les Carrières** : **l'estran manque de 100 à 300 m** sur une partie du plateau. Trois îlots d'estran le représentent en partie.
- **Pointe du Moulard à la pointe de Saire** : juste à 30–100 m. Le rouge dépasse parfois de 50 m dans les anses ; les têtes isolées au large manquent (Anse du Hommet, Pointe de la Loge, Pointe de Fouly).
- **Grand estran de Réville, de Saint-Vaast et de Tatihou** : juste à 50 m sur le pourtour Est (Le Cheval, Roche Founet, la Dent) et sur le bord Sud (Petite Rade). Les îlots de Jean de la Dune et du Manquet sont rendus.
- **La Hougue et l'anse du Cul-de-Loup** : **l'estran dépasse de 50 à 150 m** le long des Molquants et de la Hougue, vers la Grande Rade.

### Synthèse
- La cellule dépasse peu la carte, sauf deux cas :
  - **par le MNT de façade**, quand un chenal est plus étroit que sa maille : entrée et passe d'Isigny, canal de Carentan, Vire ;
  - dans l'anse de Gattemare.
- Elle **manque** les plateaux rocheux et les têtes au large : pointe de la Madeleine, Ouest des Roches de Grandcamp, Antiquaires, Quilleboeuf.
- Je n'explique pas pourquoi le MNT de façade place l'isobathe 0 à 300–400 m en retrait de la carte sur la pointe de la Madeleine et l'Ouest des Roches. Ce peut être l'âge du MNT (2015) contre une carte plus récente, sur des bancs qui bougent, ou la maille de 100 m sur un plateau à bord franc. Je ne sais pas départager.

## 7. Vues : `build/apercus/base_bessin/` (toutes regardées)
| Vue | Ce qu'elle montre |
| --- | --- |
| `terre_mer.png` | rien d'anormal |
| `terre_mer_baie_des_veys_grandcamp.png` | côte OSM de la baie en grands segments droits (digues des polders) ; Vire fermée en amont du Grouin ; Grandcamp fermé |
| `terre_mer_saint_vaast_barfleur.png` | brise-lame de la Hougue et jetée de Saint-Vaast tracés en traits de côte fins ; vue coupée par la fenêtre à 1°18' O |
| `terre_mer_port_en_bessin_arromanches.png` | jetées de Port-en-Bessin en crochets de côte, avant-port ouvert |
| `mnt.png` | rien d'anormal |
| `mnt_origine.png` | rabaissé dans les herbus de la baie des Veys et à Saint-Vaast ; comblé en mer en taches au large d'Arromanches |
| `mnt_baie_des_veys_grandcamp.png` | toute la baie en estran ; aucun chenal |
| `mnt_saint_vaast_barfleur.png` | rien d'anormal |
| `mnt_port_en_bessin_arromanches.png` | **défaut de mise en page** : vue très large, le titre et la barre de couleur se chevauchent (format de figure fixe de l'outil) ; estrans isolés au large d'Arromanches |
| `mnt_profils.png` | Pointe du Hoc : marche à la PM95 au pied de la falaise ; baie des Veys : bosse jusqu'à la PM95 au milieu de la baie (herbu rabaissé) |
| `cellule_u3.png` | rien d'anormal ; quelques cotes de sondes superposées (37,8/37,9) |
| `cellule_u3_baie_des_veys_grandcamp.png` | estran d'un seul tenant jusqu'au fond de la baie, aucun chenal |
| `cellule_u3_saint_vaast_barfleur.png` | rien d'anormal |
| `cellule_u3_port_en_bessin_arromanches.png` | estran entre les jetées de Port-en-Bessin ; trois îlots d'estran de 300 à 400 m à 1,5–2 km au large d'Arromanches |
| `estran_shom_baie_des_veys.png`, `estran_shom_saint_vaast_barfleur.png` | § 6 |

Les îlots d'Arromanches sont sans doute les caissons du port Mulberry. Je ne les ai pas confrontés à la carte (hors des deux superpositions demandées).

## 8. Changements
- `outils/monde_socle/base_couture.py` : nouveau.
- `config/zones/base_bessin.toml` : `[apercus]`, `[relecture]`, `[mnt].empreinte`.
- Rien d'autre dans le dépôt. Ont été écrits hors du dépôt, dans le bloc-notes de la session : `chaine.sh`, `shom.py`, `mesures.py`, `controle_export.py`, `crop.py`, des journaux et des découpes.

`git status --short` en fin de tâche :
- les lignes de l'étape A, inchangées : `M .gitignore`, `M config/zones/base.toml`, `D  maitres/base/mnt_maitre.tif`, `M outils/monde_socle/base_fonds.py`, `base_terre.py`, `telecharger.py`, `M sources/registre.csv`, les onze `?? config/zones/base_*.toml` ;
- et, de cette tâche : `?? maitres/base_bessin/` (seul `maitre.gpkg` ; le MNT est ignoré par `.gitignore`), `?? outils/monde_socle/base_couture.py`.

Empreintes de la baie de Seine relues en fin de tâche : `maitre.gpkg` `c0776005…2346` et MNT `af6a04d9…bc29d`, inchangées.

## 9. Doutes
1. Le contrôle bloquant de la couture en mer échoue : c'est voulu, l'attendu étant exact (§ 3.2). Il passera quand `Grille.projeter` aura `tolerance=0` et les deux MNT refaits.
2. **Les secteurs, les cadrages, les points et les profils sont des `# ESTIME`.**
   - Les distances à la carte sont lues à vue, à environ 3 m par pixel.
   - Éditions des cartes : « Updated on 2025-11-11 ».
   - Les bancs de la baie des Veys bougent : la carte dit « fonds variables ».
3. **La dalle `400000_6940000`, toute sans donnée** (étape A), est gardée dans `relief_dalles`. Elle n'a rien changé.
4. Le maximum de 6,67 m des terres relevées n'a pas été localisé.
5. La jonction en T de A1|B1 (étape A) est hors de ce bord. Elle sera à contrôler avec `base_couture base_cherbourg base_bessin` : l'outil exige un bord d'un seul tenant, qu'il faudra peut-être accepter en deux morceaux.

## Références
Documents utilisés :
- `.claude/taches/monde_base_bessin.md` ; `.claude/agents/monde_socle.md`, `monde_s57.md`.
- Journaux `monde_base_extension_outils.md`, `monde_base_extension_preparation.md`, `monde_base_estran.md`.
- `config/zones/base_bessin.toml`, `base.toml`.
- `outils/monde_socle/base_terre.py`, `base_fonds.py`.
- `outils/monde_s57/derives.py`, `exporteur.py` (`controler`, `raccords`), `apercu.py`, `fonds.py` (`Grille`), `maitre_essai.py`, `squelette.py`.
- Données :
  - OpenStreetMap, extrait Geofabrik de basse Normandie du 02/11/2026 ;
  - IGN, RGE ALTI ;
  - SHOM : MNT de façade HOMONIM au NM, Références Altimétriques Maritimes 2025, surfaces `maree/ZH.f32` et `PM95.f32` ;
  - cartes marines du SHOM en MBTiles d'ETDEL (`05`, `06`, `France1-12`), en consultation seulement.

Documents utiles :
- `docs/30_monde.md` § 7.4.2, § 7.5.1, § 7.8.2, § 7.8.3, § 7.10.1 ; `docs/90_organisation.md` § 14.6.
- Documentation de GDAL : `GDALCreateGenImgProjTransformer` et transformateur approché (`GDALApproxTransform`, seuil d'erreur) ; pilote S-57, `organizePolygons`.
- OHI, S-57 App. B.1, § 2.2 ; UOC éd. 4.4.0, § 5.4.3.
