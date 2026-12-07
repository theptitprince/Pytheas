# Journal — monde_base_cellule (base de la baie de Seine, étape 4 : dérivés et cellule U3)

Agent : monde_s57 / monde_socle, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base`), 15/11/2026, en deux temps.
- **Premier temps** : arrêt sur la limite de 99 999 octets par enregistrement, une fois atteint le plafond de trente lignes.
- **Second temps** : sur décision de la session principale, option (a) seule, sans généralisation ; `surface` est déplacée dans `maree/evaluation.py`.

## État : terminé
- `XX3SEINE.000` est écrite et relue par GDAL et par le lecteur de Pytheas, et tous les contrôles de l'exporteur passent tels quels. Deux passes donnent les mêmes octets.
- Les cellules du Havre et de Port 2000 sont identiques au bit près à leur repère.
- Les aperçus sont faits et regardés.
- La généralisation de la bande 3 n'est pas faite, sur ordre.

## 1. Repère avant tout changement
Commandes passées avant toute modification ; code 0 partout. Port 2000 passait tel quel : dérivés en 3 min 56 s, export en 23 s.

| Fichier | SHA-256 avant | Après |
| --- | --- | --- |
| `XX5LEHAV.000` | `bb14287062f292deb8c3d56cdcfcdb7f68d6a63676030085edaf7ed91c7c21c8` | identique |
| `XX4LHAPP.000` | `7aa9d7363bfa9f7a26ef84a4cbc050ad139a113fb38bde109d23502ef1e6a241` | identique |
| `XX5P2000.000` | `f5fa01a12f6b0138785d29478b0441dc5899985807c849bc64c632380bee2bc9` | identique |
| `XX4P2APP.000` | `14ce9742cc41c629770319308b7a88d16e3d8894351f6d60e72df7a15e19ea00` | identique |
| `build/derives/le_havre/derives.gpkg` | `da7c3993fc7ca24e2d3a81a33317dc90ad4df0e4b85b05e866cb643310d7c365` | horodaté, voir ci-dessous |
| `build/derives/le_havre/derives_u4.gpkg` | `ee7b26d76e2d6084e2f23a1c3dfe88e226c649e3ad213e16894da959a69ca8f9` | horodaté |

**Quand les cellules ont été revérifiées** :
1. après la lecture des surfaces ;
2. après le filtre des éclats de M_COVR, dérivés et export du Havre et de Port 2000 relancés ;
3. après la coupe des arêtes et le déplacement de `surface`, exports relancés.

À chaque fois, les quatre empreintes sont identiques au repère. Le nombre de nœuds et d'arêtes des cellules du Havre est aussi inchangé : 1 714 / 2 494 au port, 296 / 417 à l'approche.

**GeoPackages** :
- leurs octets changent d'une passe à l'autre, avant comme après. La seule cause est `gpkg_contents.last_change`, l'horodatage que GDAL écrit à chaque écriture ;
- preuve sur le Havre : l'ancien `derives.py` (`git show HEAD:…`) et le nouveau, lancés avec `OGR_CURRENT_DATE=2026-11-15T00:00:00Z`, donnent les mêmes octets : `derives.gpkg` `159ddd318483b133e5828fcb10802caf919bf53389402f00b864372861cc38a0`, `derives_u4.gpkg` `57612a989d3ce5cd335c29f38796a3a4dad1319be4d2a6f299d6e7971db08be1` ;
- Port 2000 : preuve à date fixe non refaite ; ses cellules, tirées de ses dérivés, sont identiques.

**MNT de base**, relancé après le déplacement de `surface` (`python -m outils.monde_socle.base_fonds`, 192 s, contrôles ok) : empreinte inchangée, `af6a04d95599712f3a472080d2a411014a625c287d650e50e2a9f6f1a9bbc29d`.

## 2. Diff final
`git diff --numstat` :
- `maree/evaluation.py` : 8 + / 0 − ;
- `outils/monde_s57/derives.py` : 11 + / 5 − ;
- `outils/monde_s57/exporteur.py` : 21 + / 7 −.

`outils/monde_socle/base_fonds.py`, non versionné, perd `surface`, `import json` et `RACINE`, et importe `from maree.evaluation import surface`.

### `maree/evaluation.py`
- **`surface`**, ajoutée après `bilineaire`, qu'elle emploie ; elle est déplacée telle quelle depuis `base_fonds.py`.
- **Seul changement** : le dossier est celui du module, `Path(__file__).resolve().parent`, au lieu de `RACINE / "maree"` d'`outils.chemins`.
  - C'est le même dossier, `maree/`, à la racine de la copie de travail.
  - Ainsi `maree/` ne dépend pas d'`outils/`, et le module reste « numpy pur, sans état ».
  - Aucun changement de calcul ; l'empreinte du MNT de base est inchangée.
```python
def surface(nom: str, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Surface de marée maree/<nom>.f32 (m NM) aux points du Lambert Manche, en bilinéaire, float32."""
    dossier = Path(__file__).resolve().parent    # maree/ du dépôt Monde, à côté de ce module
    entete = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
    valeurs = np.fromfile(dossier / entete["donnees"], entete["type"]).reshape(entete["forme"])
    return bilineaire(valeurs, (x - entete["x0"]) / entete["pas"], (y - entete["y0"]) / entete["pas"]).astype("float32")
```

### `outils/monde_s57/derives.py`
```diff
+from maree.evaluation import surface
-    zh, pm95 = fiche["niveaux"]["zh"], fiche["niveaux"]["pm95"]
-        profondeur = zh - fichier.read(1).astype("float64")
+        mnt = fichier.read(1).astype("float64")
+    X, Y = np.meshgrid(x_min + pas * (np.arange(mnt.shape[1]) + 0.5), y_max - pas * (np.arange(mnt.shape[0]) + 0.5))
+    # ZH et PM95 : une valeur par patch ([niveaux] de la fiche) ; sinon ceux du lieu, en chaque maille (base, § 7.5.1).
+    niveaux = fiche.get("niveaux") or {n.lower(): surface(n, X, Y) for n in ("ZH", "PM95")}
+    zh, pm95 = niveaux["zh"], niveaux["pm95"]
+    profondeur = zh - mnt
-    X, Y = np.meshgrid(x_min + pas * (np.arange(profondeur.shape[1]) + 0.5),
-                       y_max - pas * (np.arange(profondeur.shape[0]) + 0.5))
-    bornes = (float(np.floor(min(zh - pm95, profondeur[en_eau].min()) * 10.0) / 10.0), *ISOBATHES)
+    # Borne haute de l'estran, −H (UOC, § 5.4.3) : là où H varie (base), la plus grande sur l'eau de la zone, qui garde
+    # la carte jamais plus profonde que le fond.
+    bornes = (float(np.floor(min(np.where(en_eau, zh - pm95, np.inf).min(), profondeur[en_eau].min()) * 10.0) / 10.0),
+              *ISOBATHES)
```
- **Lecture des niveaux** : un patch garde sa valeur de fiche, et `zh − mnt` dans le même ordre donne les mêmes bits. La base reçoit le ZH et la PM95 de chaque maille, lus en bilinéaire aux surfaces de marée.
- **Borne de l'estran** :
  - le DRVAL1 de l'estran vaut −H, H étant la hauteur du trait de côte au-dessus du ZH ;
  - quand H varie, c'est le plus grand H sur l'eau de la zone, seul choix d'une valeur par objet qui garde « carte jamais plus profonde que le fond » ;
  - pour un patch, `np.where(…, scalaire, inf).min()` redonne exactement `zh − pm95`.

### `outils/monde_s57/exporteur.py`
1. **Import** de `surface` depuis `maree.evaluation`.
2. **`POINTS_ARETE = 10_000`**, avec sa justification en commentaire :
   - un enregistrement ISO 8211 s'arrête à 99 999 octets, car le guide d'enregistrement écrit sa longueur sur 5 chiffres (`iso8211._assembler` le refuse au-delà) ;
   - cela fait 12 499 points SG2D de 8 octets ;
   - `# ESTIME` : 2 499 points de marge pour les autres champs de l'enregistrement (une centaine d'octets) et la densification (un point tous les 200 m, soit 500 km d'arête pour 2 500 points).
3. **`rassembler`**, filtre des éclats :
   ```python
   if not shapely.is_empty(vide.buffer(-TOLERANCE_POSITION)):
       objet("M_COVR", vide, {"CATCOV": "2"})
   ```
   - Une pièce CATCOV 2 de moins de 10 cm de large n'est plus écrite.
   - La fenêtre est elle-même un rectangle de méridiens et de parallèles. Le cadre densifié s'en écarte de 2 à 8 mm : flèche des parallèles et sommets de la fiche arrondis au centimètre.
   - Ces éclats faisaient tomber la topologie sur « groupe 1 : trou ou chevauchement » (17 arêtes du méridien Ouest).
   - Le contrôle M_COVR, « rectangle couvert à une unité de coordonnée près », reste le garde-fou.
4. **`topologie.suivre`**, coupe des arêtes :
   ```python
   while b not in noeuds and len(chemin) < POINTS_ARETE:
       …
   chemins.append(chemin)
   if chemin[-1] not in noeuds:    # arête trop longue : coupée par un nœud connecté, le reste repart de lui
       noeuds.add(chemin[-1])
       suivre(chemin[-1], next(v for v in voisins[chemin[-1]] if v != chemin[-2]))
   ```
   - Une chaîne qui atteint `POINTS_ARETE` sommets est coupée là par un nœud connecté, et le reste est suivi depuis ce nœud.
   - Une arête sous le seuil ne change pas : les cellules des patchs sont identiques.
5. **Commentaire de `ecrire`** : la limite des 99 999 octets est levée par la coupe. Le `shortcut:` ne garde que les 65 535 enregistrements de l'identifiant `0001` (b12) ; `XX3SEINE` en a environ 1 400.
6. **`controler`** :
   - la signature passe à `zh: float | None` ;
   - `profondeur = (surface("ZH", x, y) if zh is None else zh) - …`, calculée après la grille `x, y` ;
   - un commentaire d'une ligne.
7. **`exporter`** : l'appel devient `controler(…, fiche.get("niveaux", {}).get("zh"), …)`.

**Doublons de lecture de surface encore présents**, hors de mon périmètre, à ramener à `maree.evaluation.surface` par leurs propriétaires : `outils/monde_s57/fonds.py` l. 516 à 518, `outils/monde_socle/maree_reelle.py` l. 179 à 185, `maree_controle.py` l. 93.

## 3. Cellule de la base `XX3SEINE.000`
Fiche `config/zones/base.toml` complétée :
- `[s57].date = 2026-11-15`, édition 1 ;
- `[apercus]` : `estuaire`, `le_havre_antifer`, `ouistreham_orne`, convertis de `base_terre.APERCUS` (rectangle des quatre coins en Lambert Manche, arrondi vers l'extérieur).

Sortie de l'exporteur (attributs abrégés) :
```
Cellule XX3SEINE.000 de la zone base écrite dans …\build\enc\ENC_ROOT (939241 octets, 1:180000, édition 1 du 20261115)
  objets : COALNE 79, DEPARE 243, DEPCNT 243, LNDARE 5, M_COVR 1, M_NSYS 1, M_QUAL 1, SOUNDG 1
  vecteurs : 1 nœuds isolés, 387 nœuds connectés, 452 arêtes
  ok : GDAL relit la cellule sans erreur ni avertissement
  ok : GDAL : 573 objets de 7 classes et 1 M_COVR, géométries assemblées et valides
  ok : M_COVR : la cellule est un rectangle à quatre côtés droits, de 49.2500000° à 49.7500001° de latitude et de -0.4000001° à 0.5000000° de longitude ; la zone à données (362451.46 ha) et 0 zones sans données (0.00 ha) le couvrent sans trou ni recouvrement, à une unité de coordonnée près : 362451.46 ha pour un rectangle de 362451.53 ha
  ok : lecteur de Pytheas : 574 objets, FOID tous distincts, une seule zone à données, aucun avertissement
  ok : 84 objets du maître retrouvés par leur FOID, chacun dans sa classe
  ok : écart de position maître ↔ cellule : 6.3 mm au plus (tolérance 5 cm)
  ok : 0 aides à la navigation et amers du maître, tous dans la cellule (…)
  ok : 168 attributs du maître relus à l'identique (SORDAT, SORIND)
  ok : 0 relations maître-esclave … ; ok : 0 réflecteurs radar …
  ok : aucun attribut obligatoire absent ni interdit (App. B.1, § 3.5.2 ; UOC, § 12.8.1)
  ok : carte jamais plus profonde que le MNT en 3058916 points : centres de mailles sous DEPARE et DRGARE, sondes, VALSOU
Catalogue de …\ENC_ROOT : XX3SEINE.000, XX4LHAPP.000, XX4P2APP.000, XX5LEHAV.000, XX5P2000.000
  ok : raccord : XX5LEHAV.000 couverte par XX4LHAPP.000, XX4P2APP.000 (bande 4) : 0.0 m² hors d'elle
  ok : raccord : XX5P2000.000 couverte par XX4LHAPP.000, XX4P2APP.000 (bande 4) : 0.0 m² hors d'elle
  ok : raccord : XX4LHAPP.000 (1240.42 ha) couverte par XX3SEINE.000 (bande 3) : 0.0 m² hors d'elle, pour 168 m² de tolérance
  ok : raccord : XX4P2APP.000 (2587.89 ha) couverte par XX3SEINE.000 (bande 3) : 0.0 m² hors d'elle, pour 265 m² de tolérance
  ok : raccord : bande 3 : XX3SEINE.000 ; bande 4 : XX4LHAPP.000, XX4P2APP.000 ; bande 5 : XX5LEHAV.000, XX5P2000.000 ; aucun recouvrement de données dans une même bande
```
- **Empreinte** : `XX3SEINE.000` `317adab842701cb21afbc39a6d2ddd54396981d5e1c216143b8593ed00331389` ; `CATALOG.031` `066c968c3b9e970afd40746f2c3a7df4cb5953b6cc357d65d11508b2593d9399`.
- **Taille réelle : 939 241 octets (0,94 Mo)**. Elle tient sous les 5 Mo de l'App. B.1.
- **Coupe des arêtes** : une seule arête dépassait le seuil, l'isobathe de 20 m (148 km, 12 762 points). La coupe a ajouté **1 nœud connecté et 1 arête** : 386 → 387 nœuds, 451 → 452 arêtes.
- **Export** : 37 s, pic de mémoire 0,78 Gio.

## 4. Deux passes
- **Passe 2** : dérivés recalculés, puis export.
- **Cellule** : mêmes octets, `317adab8…331389` aux deux passes.
- **`derives_u3.gpkg`** : même contenu, avec la même empreinte des tables `DEPARE_A`, `DEPCNT_L`, `SOUNDG_P`, `gpkg_geometry_columns`, `gpkg_spatial_ref_sys` et des colonnes stables de `gpkg_contents` : `214670c3ee1253b0e68cb20466855ed2a6d002233502d8842bf50b41feb5434c`. Les octets ne diffèrent que par `last_change`, que `OGR_CURRENT_DATE` fixe (preuve faite sur le Havre).

## 5. Mesures
- **Durée et mémoire des dérivés**, 2 680 × 2 320 = 6,2 millions de mailles de 25 m :
  - trois passes : 792 s, 737 s et 1 116 s ;
  - pic de mémoire de travail 1,77 à 1,80 Gio, engagée 2,45 à 2,48 Gio.
  - La machine était chargée par une quarantaine de processus Python d'autres sessions : les durées varient d'autant.
  - Pas de profilage. D'après le code, les gros postes sont `polygonize` sur environ 100 000 segments d'isobathes, les neuf `contains_xy` des voisinages sur 6,2 millions de nœuds, et le lissage, refait au contrôle de bande.
- **Dérivés** : `derives_u3.gpkg` fait 5,0 Mo.
- **DEPARE** : 243 objets, 194 262 sommets, 29 746 au plus pour un objet. **132 font moins de 1 mm² de carte** (32 400 m²), 191 moins de 4 mm².

  | Tranche | Objets | Surface | Plus petit |
  | --- | --- | --- | --- |
  | estran −8,2 à 0 | 25 | 79,97 km² | 7 239 m² |
  | 0–2 | 30 | 44,87 km² | 151 m² |
  | 2–5 | 24 | 100,28 km² | 928 m² |
  | 5–10 | 31 | 167,78 km² | 931 m² |
  | 10–20 | 37 | 529,20 km² | 7 m² |
  | 20–30 | 66 | 645,92 km² | 39 m² |
  | 30–50 | 30 | 343,85 km² | 271 m² |

- **DEPCNT** : 243 lignes, 95 599 sommets ; segment moyen de 11,4 m, soit 0,06 mm de carte au 1:180 000. La plus longue est l'isobathe de 20 m : 148,4 km, du bord Ouest au bord Nord.

  | Isobathe | Lignes | Longueur | Plus courte |
  | --- | --- | --- | --- |
  | 0 | 32 | 186 km | 51 m |
  | 2 | 29 | 206 km | 134 m |
  | 5 | 34 | 188 km | 116 m |
  | 10 | 22 | 135 km | 25 m |
  | 20 | 46 | 184 km | 36 m |
  | 30 | 80 | 222 km | 74 m |

- **Borne de l'estran** : −8,2 m. C'est le plus grand marnage ZH–PM95 sur l'eau de la fenêtre, arrondi par défaut au décimètre ; les surfaces vont de −4,99 à −3,95 m pour le ZH et de 2,72 à 3,77 m pour la PM95.
- **Sondes** : 103, une par carré de 3,6 km (`ECART_SONDES`, 2 cm de carte), de 1,0 à 33,4 m, médiane 17,6 m.
- **Topologie** : 1 nœud isolé portant les 103 sondes, 387 nœuds connectés, 452 arêtes, environ 100 400 points d'arêtes, 1 416 enregistrements de données. C'est loin de la limite de 65 535.
- **Petites terres au 1:180 000** : rien ne les généralise, elles restent dans la cellule telles quelles.

  | Terre | Surface sur le terrain | Surface sur la carte | Remarque |
  | --- | --- | --- | --- |
  | Rocher d'Étretat `BASE-LNDARE-0004` | 729 m² | 0,023 mm² | invisible à l'échelle de la vue entière |
  | Rocher d'Étretat `-0005` | 549 m² | 0,017 mm² | invisible à l'échelle de la vue entière |
  | Îlot de l'estuaire `-0002` | 4,93 ha | 1,5 mm² | visible, au milieu de l'estran |
  | Îlot de l'estuaire `-0003` | 2,76 ha | 0,85 mm² | visible, au milieu de l'estran |

  La digue d'Antifer est une partie étroite de `-0001`, visible comme un trait de terre, bordée d'estran et entourée des isobathes de 0 à 10 m (voir point 6).

## 6. Aperçus
`apercu.py` marche tel quel pour une bande 3 seule. Sorties : `build/apercus/base/cellule_u3.png` (fenêtre entière), `cellule_u3_estuaire.png`, `cellule_u3_le_havre_antifer.png`, `cellule_u3_ouistreham_orne.png`.

**Ce que j'y vois d'anormal ou de discutable** :
1. **Petites zones de profondeur** :
   - au Nord-Ouest de la fenêtre, entre 20 et 30 m de fond, des dizaines d'îlots fermés de l'isobathe de 30 m (et de 20 m), certains de quelques dizaines de mètres : ce sont les 132 DEPARE de moins de 1 mm² ;
   - même chose dans l'estuaire : taches de 0–2 m dans l'estran et petits fonds isolés au large du Havre (602 000 / 467 500).
   - Au 1:180 000, c'est du bruit du MNT de façade (maille de 100 m) rendu à 25 m.
2. **Isobathes** :
   - à l'échelle de la fenêtre entière elles sont lisibles, mais dentelées : les 20 et 30 m au Nord-Ouest, la 10 m au large de la côte de Nacre ;
   - dans le cadrage de Ouistreham, l'isobathe de 0 m et celle de 2 m ont des crans à angle droit de quelques dizaines de mètres : ce sont les marches de la maille, que le lissage d'une passe n'efface pas ;
   - la géométrie est très dense (un sommet tous les 11 m) pour une carte où 1 mm vaut 180 m.
3. **Sondes** :
   - elles tombent sur une grille régulière, une par carré de 3,6 km, ce qui fait artificiel ;
   - plusieurs paires se superposent, quand deux carrés voisins prennent leur minimum de part et d'autre de leur limite commune : vers 579 000 / 473 000, vers 592 000 / 486 000 (« 19,9 » doublé), vers 592 000 / 470 000 et vers 596 500 / 484 000.
   - Près des côtes, il n'y a aucune sonde dans l'estran ni dans les carrés à cheval sur la terre : la règle veut un carré entièrement en eau. La bande côtière, la plus utile à un côtier, en est donc vide.
4. **Estran au pied des falaises du pays de Caux** : une bande verte continue de 200 à 400 m d'Antifer au cap de la Hève. Elle vient du MNT de façade, qui interpole la falaise dans les premières mailles en eau ; c'était déjà relevé au rapport `monde_base_mnt`.
5. **Ports** : ils sont fermés par le trait de côte, sauf Antifer, comme voulu (§ 7.5.1).
   - **Antifer** : la digue est un trait de terre bordé d'estran des deux côtés, et la darse ouverte est à 20–30 m.
   - **Seine** : le chenal finit net à la fermeture d'OSM (623 000).
   - **Ouistreham** : le chenal de l'Orne est un doigt de 2–5 m entre deux estrans, et la poche d'eau au pied du port (579 000 / 449 200) est à 5–10 m.
6. **Rien vu** :
   - aucun trou dans la couverture et aucune sonde à terre ;
   - le bord de la cellule suit la fenêtre (aucune zone sans données) ;
   - les raccords avec les cellules des patchs sont conformes.
7. **Pas lu** : le SCAMIN (`DEPCNT` 4 pas pour 0 et 30 m, 2 pour les autres ; sondes 1 pas) est écrit mais n'apparaît pas dans les aperçus. Il est à lire dans OpenCPN.

## Choix et doutes
1. **Estran à valeur unique** (−8,2 m) sur toute la fenêtre. Là où le marnage est plus faible, comme à Ouistreham, la carte annonce un découvrant possible plus haut que réel : c'est le côté sûr, mais moins juste. Un DRVAL1 par objet d'estran serait plus fin, pour une ligne de plus. Je ne l'ai pas fait.
2. **Seuil de la coupe** (`POINTS_ARETE`, 10 000) : la marge de densification suppose moins de 500 km d'arête en segments de plus de 200 m. Au-delà, `iso8211` refuserait l'enregistrement : l'erreur est franche, pas de cellule fausse.
3. **Nœud ajouté par la coupe** : il est posé sur un sommet existant de l'isobathe. Le contrôle « deux nœuds connectés à la même position S-57 » est passé.
4. **Filtre des éclats de M_COVR** : une zone sans données réelle d'un patch n'est jamais aussi étroite (10 cm), et les cellules des patchs sont inchangées.
5. **Dossier de `surface`** : il est lu à côté du module et non par `outils.chemins.RACINE`. C'est le même chemin aujourd'hui ; si `maree/` était un jour copié ailleurs (dans Pytheas par exemple), les surfaces devraient suivre.

## Ce qui devrait entrer dans la consigne (`docs/30_monde.md`)
- **§ 7.8.2** :
  - une zone sans `[niveaux]` (la base) lit le ZH et la PM95 du lieu en chaque maille, aux surfaces de marée (`maree.evaluation.surface`) ;
  - la borne haute de l'estran est alors −H maximal sur l'eau de la zone ;
  - la généralisation de la bande 3 est à décider sur les aperçus : isobathes à 25 m, 132 petites zones, sondes en grille.
- **§ 7.8.3** :
  - une arête de plus de 10 000 sommets est coupée par un nœud connecté (limite de 99 999 octets par enregistrement ISO 8211) ;
  - un éclat de cadre plus étroit que la tolérance de position n'est pas une zone sans données ;
  - limite restante : 65 535 enregistrements par cellule.
- **§ 7.10.1** : deux passes donnent les mêmes octets pour les cellules ; pour les GeoPackages de `build/`, à `last_change` près, ou en fixant `OGR_CURRENT_DATE`.

## Fichiers
- **Modifiés** :
  - `D:\CLAUDE_CODE\_SIMU\chantiers\base\outils\monde_s57\derives.py`
  - `D:\CLAUDE_CODE\_SIMU\chantiers\base\outils\monde_s57\exporteur.py`
  - `D:\CLAUDE_CODE\_SIMU\chantiers\base\maree\evaluation.py`
  - `D:\CLAUDE_CODE\_SIMU\chantiers\base\outils\monde_socle\base_fonds.py`
  - `D:\CLAUDE_CODE\_SIMU\chantiers\base\config\zones\base.toml`
- **Produits** :
  - `build/derives/base/derives_u3.gpkg` ;
  - `build/enc/ENC_ROOT/XX3SEINE.000` et `CATALOG.031` ;
  - `build/apercus/base/cellule_u3*.png` ;
  - `build/apercus/base/mnt*.png`, refaits par `base_fonds` ;
  - `maitres/base/mnt_maitre.tif`, réécrit aux mêmes octets.
- **Rien d'autre** : aucun commit, aucun téléchargement, aucune fenêtre ouverte.
- **Scripts de mesure**, dans le bloc-notes de la session : `mesurer.py`, `analyser.py`, `diagnostic.py`, `topo_base.py`.

## Références
**Documents utilisés** :
- `.claude/taches/monde_base_cellule.md` et les consignes de la session principale du 15/11/2026 ;
- `.claude/taches/monde_base_baie_de_seine.md` et son journal ; `journal/monde_base_terre_mer.md`, `journal/monde_base_mnt.md` ;
- `.claude/agents/monde_s57.md`, `monde_socle.md` ;
- `docs/30_monde.md` § 7.3.4, § 7.3.5, § 7.5.1, § 7.8.2, § 7.8.3, § 7.10.1 ;
- `config/zones/base.toml`, `le_havre.toml`, `port_2000.toml`, `config/region_manche.toml` ;
- `outils/monde_s57/derives.py`, `exporteur.py`, `apercu.py` ; `outils/monde_socle/base_fonds.py`, `base_terre.py` ; `maree/evaluation.py` ; `pytheas/outils/iso8211.py`.

**Documents utiles** :
- OHI, S-57 éd. 3.1 et spécification de produit ENC éd. 2.0 (App. B.1 : § 2.2, § 3.10.1, taille de cellule) ; UOC éd. 4.4.0 (§ 2.2.7, SCAMIN ; § 5.4.3, estran) ;
- ISO/IEC 8211 (guide d'enregistrement, longueur sur 5 chiffres) ;
- GDAL, pilote GeoPackage (option `OGR_CURRENT_DATE`).
