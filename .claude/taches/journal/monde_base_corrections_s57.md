<!-- ETDEL © 2026 — journal de la tâche monde_base_corrections_s57 -->
# Base, extension, étape C : corrections minimales dans monde_s57, fin du pilote, pilote du large (agents `monde_s57`, `monde_socle`, 15/11/2026)

Copie de travail `chantiers\base`, branche `chantier/base` (`0e9caf7` et les changements non commités des étapes A et B, gardés). Aucun commit, aucun `git stash`, aucun téléchargement, aucune fenêtre à l'écran. `fonds.py` non touché.

## Réponse courte
- **Trois corrections dans `outils/monde_s57/`** : deux demandées, une troisième trouvée sur la fenêtre du large (`exporteur.controler`, `max` d'une liste vide). Chacune tient en une à trois lignes et ne change le sens d'aucun contrôle.
- **Les cinq empreintes de référence sont retrouvées au bit près**, avant et après la dernière correction.
- **`XX3BESIN.000`** est exportée sans arrêt, à la même empreinte, et `CATALOG.031` la liste. La couture `base | base_bessin` passe.
- **`base_large_barfleur` (B2)** est produite de bout en bout, aux mêmes octets en deux passes, et raccordée à `base_bessin`. La couture passe, avec une discordance de 197 m expliquée au § 5.

## 1. Changements de code
### `outils/monde_s57/exporteur.py` (+6 / −3)
- **L. 647–649, `controler`** : le seul avertissement `organizePolygons` de GDAL est écarté (commentaire de deux lignes et un filtre). Tout autre avertissement arrête toujours l'export. L'assemblage et la validité des surfaces sont contrôlés juste après.
  ```python
  warnings.filterwarnings("ignore", message="organizePolygons")
  ```
- **L. 702–704, `controler`** : `max(…, default=0.0)` sur l'écart de position maître ↔ cellule. Ce changement n'était pas dans la tâche. Il a été trouvé au premier export de B2 : un maître sans aucun objet donnait `ValueError: max() iterable argument is empty`, et la cellule était écrite avant cet arrêt. Le générateur est mis entre parenthèses, ce que Python exige avec `default`.
  ```python
  ecart = max((shapely.hausdorff_distance(…) for o in du_maitre), default=0.0)    # maître sans objet (fenêtre du large) : aucun écart
  ```

### `outils/monde_s57/maitre_essai.py` (+3 / −2), `controler_maitre`
- **L. 328** : `terre = shapely.union_all(terres) if terres else shapely.MultiPolygon()`.
  - L'union d'une liste vide est une `GEOMETRYCOLLECTION EMPTY`, dont `.boundary` vaut `None`.
  - La ligne 338 (`naturel.difference(terre.boundary).length`) se serait donc arrêtée aussitôt après la ligne 330.
- **L. 331–332** : `np.concatenate([…] or [np.empty(0, object)])`. Pour un maître qui a des terres, la liste n'est pas vide : rien ne change.
- Sans terre, le contrôle « contour terre entièrement COALNE ou SLCONS » exige toujours que les traits de côte soient sur le bord des terres, donc aucun trait de côte.

### `outils/monde_socle/base_couture.py`, seuil du MNT en mer
Le seuil en mer est maille à maille :
`|écart| ≤ SEUIL_MER + 2 × DEPLACEMENT_MER × la plus forte pente des 3 × 3 mailles voisines`.
- `DEPLACEMENT_MER` = 0,125 × 0,001° × 111 320 m = **13,9 m** (`# ESTIME`). C'est 0,125 pixel du MNT de façade : pas de 0,001° lu à l'en-tête de l'ASC HOMONIM, côté du pixel en latitude, le plus long.
- **Facteur 2** : chacune des deux fenêtres lit le MNT de façade avec sa propre erreur.
- **Voisinage de 3 × 3** : 13,9 m font moins qu'une maille de 25 m, le point lu reste donc dans le voisinage.
- Commentaire `shortcut:` : on revient à `SEUIL_MER` seul quand `Grille.projeter` passera à `tolerance=0` et que les MNT seront refaits.
- Docstring et message adaptés. Les seuils des terres et des côtes restent exacts.

**Pourquoi pas une constante.**
- Avec la plus forte pente en mer mesurée dans le recouvrement C1|B1 (0,188), une constante vaudrait 2 × 13,9 × 0,188 = 5,2 m. Un tel seuil ne contrôlerait plus rien.
- Une constante plus serrée (0,25 m, par exemple) ne se justifierait que par l'écart mesuré, soit un réglage pour faire passer le contrôle.
- La règle par maille suit la cause.

**Mesures sur C1|B1** :
- la règle à la pente de la maille seule échouait sur 2 mailles ;
- au voisinage de 3 × 3, l'écart reste à 19 % de l'admis au plus.

## 2. Non-régression (SHA-256)
| Fichier | Référence | Après les deux corrections demandées (`derives` et `exporteur` du Havre et de Port 2000, `exporteur` de la base) | Après la correction `max(default)` (exports refaits ; `derives.py` non touché) |
| --- | --- | --- | --- |
| `XX5LEHAV.000` | `bb142870…7c21c8` | identique | identique |
| `XX4LHAPP.000` | `7aa9d736…e6a241` | identique | identique |
| `XX5P2000.000` | `f5fa01a1…bee2bc9` | identique | identique |
| `XX4P2APP.000` | `14ce9742…e19ea00` | identique | identique |
| `XX3SEINE.000` | `317adab8…331389` | identique | identique |
| `XX3BESIN.000` | `a94d9a82…44096b` | identique | identique |

- Durées : dérivés du Havre 34 s, de Port 2000 253 s ; exports de 10 à 57 s.
- Tous les contrôles et raccords passent.
- `CATALOG.031` : `02740e8d…570815` avec six cellules, puis `f2e09dfe…11dbf` avec sept (`XX3LBARF` ajoutée).
- Repère avant tout changement : les mêmes empreintes, relues au début de la tâche.

## 3. `base_bessin` : export et couture avec la baie de Seine
- `exporteur --zone base_bessin` : code 0 en 74 s.
  - Tous les contrôles passent : 816 objets GDAL, 817 relus par le lecteur de Pytheas, 85 FOID, écart de 6,2 mm, carte jamais plus profonde que le MNT en 4 263 802 points.
  - « GDAL relit la cellule sans erreur ni avertissement ».
  - Catalogue : `XX3BESIN.000`, `XX3SEINE.000` et les quatre cellules des patchs. Raccords ok, aucun recouvrement dans la bande 3.
- `base_couture base base_bessin` : code 0.
  - Mêmes listes qu'à l'étape B : 0,0 mm aux bouts de côte, 15 m de tranches discordantes.
  - Fin de la sortie :
    ```
    MNT base_bessin − base, mer : 152835 mailles, |écart| médiane 0.0015 m, maximum 0.1945 m
    ok : MNT en mer : écart maille à maille au plus 1e-05 m + 2 × 13.9 m × la pente voisine (au plus 19% de l'admis)
    ```

## 4. Pilote du large `base_large_barfleur` (B2)
### Production
| Étape | Passe 1 | Passe 2 | Sortie |
| --- | --- | --- | --- |
| `base_terre` | 34 s | 26 s | tous les contrôles ; 0 terre, 0 côte, mer d'un seul morceau |
| `base_fonds` | 165 s | 127 s | tous les contrôles ; passe 2 : « MNT à l'empreinte de la fiche » |
| `derives` | 798 s | 588 s | tous les contrôles ; DRVAL1 ≤ fond en 5 740 443 centres de mailles ; 233 sondes |
| `exporteur` | arrêt à 3 s (§ 1), puis 47 s après correction | 48 s | tous les contrôles, raccords compris |
| `apercu` | quelques secondes | — | `cellule_u3.png` |

| Fichier | Empreinte, identique aux deux passes |
| --- | --- |
| `maitres/base_large_barfleur/maitre.gpkg` | `a96426520e9051aa6652075365702edec20e2e38baaeb5028ae009e8206c029e` |
| `maitres/base_large_barfleur/mnt_maitre.tif` (20,2 Mo) | `6bb9da7192fa1ba69066ec67fc7786c55060c840872ce964972c725568a3cd5c` : celle de l'essai à blanc de l'étape A, reportée dans `[mnt].empreinte` |
| `build/enc/ENC_ROOT/XX3LBARF.000` | `a207bcd73348a6847118659e47e621d87f32ab24a609992df8bf8d7b930fe164` |

### Cellule `XX3LBARF.000`
- **Taille** : 664 812 octets.
- **Objets** : DEPARE 323, DEPCNT 322, M_COVR 1, M_NSYS 1, M_QUAL 1, SOUNDG 1.
- **Vecteurs** : 1 nœud isolé, 343 nœuds connectés, 362 arêtes.
- **M_COVR** : 49,75°–50,25° × −1,30°–−0,40°, zone à données 358 775,47 ha, aucune zone sans données.
- **Contrôles** :
  - aucun avertissement de GDAL relu ;
  - 0 objet du maître, écart de 0,0 mm ;
  - carte jamais plus profonde que le MNT en 5 740 502 points.
- **Raccords** : bande 3 = `XX3BESIN`, `XX3LBARF`, `XX3SEINE`, aucun recouvrement.
- **MNT** : de −105,21 à −29,19 m NM, tout MNT de façade. Plus grande profondeur : 102,92 m sous le ZH. Aucun estran.

| Tranche | Objets | Surface | Plus petit | Moins de 1 mm² de carte |
| --- | --- | --- | --- | --- |
| 20–30 m | 1 | 0,06 km² | 62 433 m² | 0 |
| 30–50 m | 213 | 1 568,41 km² | 3 152 m² | 112 |
| 50–100 m | 109 | 2 019,28 km² | **1 m²** | 77 |

- DEPARE : 130 572 sommets en tout. La plus trouée a 189 trous ; c'est elle qui déclenche l'avertissement `organizePolygons`.
- DEPCNT : la ligne de 30 m fait 0,9 km (une seule) ; celles de 50 m sont 321, pour 752 km, la plus courte de 4 m.
- **Sondes** : 233 (une par carré de 3,6 km), de **25,5 m** à **65,0 m**, médiane 47,8 m.
- **Petites zones de 50–100 m** : 16 font moins de 1 000 m². Certaines n'ont que 0,7 à 1,8 m², entourées d'une isobathe de 4 à 8 m. Chacune entoure un seul nœud à peine plus profond que 50 m. C'est le bruit du MNT de façade rendu à 25 m, comme les 132 petites zones de la baie de Seine. La règle des faces étroites les garde, car chacune contient un centre de maille.

### Aperçus regardés
- **`terre_mer.png`** : toute en mer, rien d'anormal.
- **`mnt_origine.png`** : 100 % MNT de façade.
- **`mnt.png`** : uniforme au-delà de 30 m. Une seule tache, à 0°39' O 49°48' N : le haut-fond de la sonde 25,5 m.
- **`cellule_u3.png`** :
  1. **Isobathe de 50 m** : très dentelée. Des dizaines d'îlots et de trous de quelques dizaines de mètres, surtout au Nord-Est (548 000 / 552 000) et au Sud-Ouest (505 000–515 000 / 500 000–505 000). Ce sont les 189 zones de moins de 1 mm² ; pas de généralisation de la bande 3, sur ordre.
  2. **Sondes** : en grille régulière, avec des paires superposées, comme dans la baie de Seine : 51,2/51,4 vers 516 000 / 542 800 ; 52,2 doublé vers 512 500 / 535 300 ; 41,0/42,0 vers 541 000 / 549 800 ; 43,9/44,0 vers 541 500 / 517 400 ; 38,7/38,8 vers 555 700 / 517 000 ; 42,1/42,3 vers 565 000 / 524 600 ; 49,5/49,6 vers 538 000 / 539 000.
  3. **Isobathe de 30 m** : presque invisible à l'échelle de la vue (0,9 km).
  4. **Rien vu** : aucun trou de couverture ; la cellule suit la fenêtre.
- **`[apercus]` non ajouté à la fiche** : `apercu.py` s'en passe, et en mer ouverte la vue entière suffit. Le strict nécessaire est donc nul ; le seul ajout à la fiche est `[mnt].empreinte`.

## 5. Couture `base_bessin` | `base_large_barfleur`
Sortie identique sur les dérivés des deux passes.
```
ok : bord commun d'un seul tenant : 64851.88 m, 109 sommets
bouts de côte sur le bord : base_bessin 0, base_large_barfleur 0
ok : 1 tronçons du bord … eau des deux côtés (1), aucune terre face à de l'eau
carte, bande 3 : 12 isobathes de 50 m de base_bessin au bord, pendant de l'autre côté à 0,03–1,26 m
  vues de base_large_barfleur : les mêmes 12, plus 2 sans pendant à moins de 1 km (à 7357 et 7552 m le long du bord)
  base_large_barfleur : borne haute de l'estran (−H) — (aucun estran)
  tronçon de 7356 à 7553 m (197 m) : base_bessin 50–100 m, base_large_barfleur 30–50 m
  9 autres tronçons de 1 à 4 m, chacun au bout d'une isobathe
  tranches : concordantes sur 64641 m, discordantes sur 211 m (24 tronçons)
  sonde de base_bessin la plus proche du bord : à 2872 m (40.9 m) ; de base_large_barfleur : à 2821 m (34.7 m)
ok : recouvrement des rectangles : x 502000 à 568000, y 499000 à 501000
MNT base_large_barfleur − base_bessin, mer : 211200 mailles, |écart| médiane 0.0007 m, maximum 0.0333 m
ok : MNT en mer : … (au plus 10% de l'admis)
```
**Le tronçon de 197 m** (vers 509 760–509 955 / 500 009, 49°45' N 1°13' O) est mesuré :
- **Les deux MNT sont confondus à 5 mm près.** Le fond de la carte, recalculé sur les deux par `fond_carte` et `lisser`, vaut 49,6 à 50,0 m sur 195 m, des deux côtés du bord, des deux fenêtres.
- **Côté B1, la langue de moins de 50 m n'entre que de moins de 21,5 m dans la fenêtre** : le fond vaut 50,09 m au premier centre de maille, à y = 499 987,5.
- Elle ne contient donc aucun centre de maille. La règle des faces étroites de `derives.deriver` la joint à sa voisine de 50–100 m.
- B2 la porte, car sa face de 30–50 m est grande.
- **Conséquence** : sur une bande de moins de 21 m × 195 m, la carte de B1 est plus profonde que le fond, de 0,35 m au plus (49,65 contre 50). C'est la règle des dérivés, appliquée fenêtre par fenêtre. Ce n'est pas un défaut de la couture, et je n'ai rien changé.

## 6. Autres arrêts et remarques
1. **Arrêt de l'exporteur sur un maître vide** : corrigé (§ 1), avec la non-régression refaite après.
2. **`base_fonds` sur une fenêtre sans terre** imprime `RuntimeWarning: Mean of empty slice` et « de nan m en moyenne » pour la terre relevée, qui est vide. Ce n'est qu'un affichage, sans arrêt ni effet sur le MNT. Le fichier est hors du périmètre de cette tâche, et je n'y ai rien changé ; la reprise tiendrait en une condition `if releve.any()`.
3. **`apercu.py` affiche l'avertissement `organizePolygons`** en relisant la cellule. C'est un affichage seul.
4. **`derives_u3.gpkg`** porte l'heure d'écriture (`last_change`), comme déjà relevé : non comparé aux octets.

## 7. Doutes
1. **Seuil de couture par maille** au lieu d'une constante (§ 1) : c'est mon choix, et la session principale peut le refuser. Le facteur 2 et le voisinage de 3 × 3 sont `# ESTIME`.
2. **Tronçon de 197 m** (§ 5) : la carte de B1 y est localement plus profonde que le fond, sous la règle des faces étroites. À B1 seul, ce serait la même chose ; c'est le bord qui rend la langue mince.
3. **`max(default=0.0)`** : sans objet du maître, l'écart vaut 0. Le contrôle de position n'a alors rien à vérifier, et c'est dit.
4. **Ce qui n'est pas vérifié** :
   - la cellule n'est pas ouverte dans OpenCPN ;
   - la couture B2 avec A2 et C2 n'est pas faite, ces fenêtres n'étant pas produites.

## 8. État du dépôt
`git status --short` :
```
 M .gitignore
 M config/zones/base.toml
D  maitres/base/mnt_maitre.tif
 M outils/monde_s57/exporteur.py
 M outils/monde_s57/maitre_essai.py
 M outils/monde_socle/base_fonds.py
 M outils/monde_socle/base_terre.py
 M outils/monde_socle/telecharger.py
 M sources/registre.csv
?? config/zones/base_*.toml (onze, dont base_large_barfleur.toml complétée de [mnt].empreinte)
?? maitres/base_bessin/
?? maitres/base_large_barfleur/
?? outils/monde_socle/base_couture.py
```
Produits dans `build/` :
- `derives/base_large_barfleur/` ;
- `enc/ENC_ROOT/XX3LBARF.000` et `CATALOG.031` ;
- `apercus/base_large_barfleur/` ;
- cellules et dérivés des patchs et de la baie de Seine, réécrits aux mêmes octets (les cellules).

Scripts de mesure, hors dépôt, dans le bloc-notes de la session : `regression.sh`, `large_amont.sh`, `derives_b2.sh`, `passe2.sh`, `pente.py`, `langue*.py`, `mesures_b2.py`.

## Références
Documents utilisés :
- `.claude/taches/monde_base_corrections_s57.md` ; `.claude/agents/monde_s57.md`, `monde_socle.md`.
- Journaux `monde_base_bessin.md`, `monde_base_extension_outils.md`, `monde_base_cellule.md`.
- Code : `outils/monde_s57/exporteur.py`, `maitre_essai.py`, `derives.py` (`fond_carte`, `lisser`, `interpoler`, faces étroites), `fonds.py` (`Grille.projeter`, en lecture) ; `outils/monde_socle/base_couture.py`, `base_terre.py`, `base_fonds.py`.
- Fiches : `config/zones/base_large_barfleur.toml`, `base_bessin.toml`.
- Données : SHOM, MNT de façade HOMONIM au NM (en-tête de l'ASC : pas de 0,001°) ; surfaces `maree/ZH.f32` et `PM95.f32`.

Documents utiles :
- `docs/30_monde.md` § 7.5.1, § 7.8.2, § 7.10.1 ; `docs/90_organisation.md` § 14.6.
- Documentation de rasterio, `rasterio.warp.reproject` (`tolerance`, 0,125 pixel de la source) ; de GDAL, `GDALApproxTransform` et pilote S-57 (`organizePolygons`).
