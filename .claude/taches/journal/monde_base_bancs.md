# Monde, base de la baie de Seine : les bancs notables ont-ils une sonde ? (rapport de mesure)

Agent `monde_s57`, 15/11/2026. Tâche `.claude/taches/monde_base_bancs.md`. Copie de travail `chantiers\base`, branche `chantier/base`, commit `6a57054`. Rien n'a été modifié dans le dépôt : un script de mesure, hors du dépôt, a écrit la vue `build/apercus/base/bancs.png` (dossier non versionné) et ce rapport. Aucun téléchargement, aucun commit ; les dérivés et l'export n'ont pas été relancés.

## Réponse courte
- **36 hauts-fonds fermés** dans la fenêtre ; **13 portent une sonde** de la carte, **23 n'en portent aucune**.
- **Les 3 bancs notables au sens d'ETDEL (découvrant ou de moins de 5 m) n'ont pas de sonde.** Tous trois sont dans l'embouchure de la Seine (n° 1 à 3 du tableau) ; aucune source ouverte ne les nomme.
- Les 3 hauts-fonds de 5 à 10 m en ont une. Des 30 hauts-fonds de plus de 10 m, 20 n'en ont pas, dont 5 de 10 à 20 m (moindres profondeurs de 16,3 à 20,1 m).
- Remède proposé (non codé) : une sonde au point le moins profond de chaque haut-fond fermé, en plus de la grille. C'est une douzaine de lignes dans `derives.py`, activées par une clé de la fiche ; le Havre et Port 2000 ne changent pas.

## Méthode
Script `bancs.py` (dossier temporaire de la session), lancé par `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\base`, avec `PYTHONPATH=.`.
- Lus : `build/derives/base/derives_u3.gpkg` (85 `DEPARE_A`, 103 `SOUNDG_P`) par `outils.monde_s57.derives.lire` ; terres `LNDARE_A` du maître `maitres/base/maitre.gpkg` (5 terres) ; MNT `maitres/base/mnt_maitre.tif` (25 m) ; ZH du lieu par `maree.evaluation.surface("ZH", x, y)` ; WGS84 par `pytheas.commun.geo.monde_vers_geo`.
- **Haut-fond fermé** : une zone `DEPARE_A` qui est à plus d'1 cm de toute terre du maître et dont **toutes les voisines du contour extérieur** sont plus profondes (`DRVAL1` plus grand). Une voisine compte quand elle partage plus d'1 cm de limite. Le haut-fond est la zone remplie : ses trous, moins profonds, en font partie. On garde aussi une zone qui touche la limite de la fenêtre ; elle est signalée.
- **Moindre profondeur** : `ZH − cote du MNT` sur les centres de mailles du haut-fond rempli. Le point le plus haut donne la position. Une valeur négative veut dire que le banc découvre.
- **Sondes** : sondes de la carte situées dans le haut-fond rempli ; sonde la plus proche (distance au contour, valeur).
- **Entourée de** : les tranches des voisines du contour extérieur. **Côte** : distance du contour aux terres du maître.
- **Noms** : objets OSM des deux extraits de la fiche (`[sources].osm`), lus par le pilote OSM de GDAL dans l'emprise. Sont retenus `natural=shoal|reef|sand`, `wetland=tidalflat`, `place=islet`, `seamark:type=rock|sea_area`, et les noms ou `seamark:name` qui contiennent banc, bank, haut-fond, plateau, roche, Ratier, Amfard. Il s'y ajoute le balisage du SHOM (`telechargements/shom_balisage/.../balisage.gpkg`, toutes couches, `objnam` non nul, 252 objets dans la fenêtre). Un objet OSM est rapproché d'un haut-fond à moins d'1 km, une marque du balisage à moins de 1,5 km. Aucune carte marine n'a été lue.
- Classes : découvrant (estran, ou moindre profondeur négative au MNT) ; moins de 5 m ; 5 à 10 m ; plus de 10 m. Rang : par classe, puis par surface décroissante. Surface en mm² de carte au 1:180 000 : 1 mm² = 32 400 m².

## Tableau complet des hauts-fonds fermés
Moindre profondeur au MNT, sous le ZH du lieu ; négative : découvre. Pour l'estran, `DRVAL1` = −8,2 m est la borne −H de la cellule.

| Rang | Classe | Tranche (m) | Surface (km² ; mm² de carte) | Moindre prof. MNT (m) | Position moindre prof. (Lambert Manche ; WGS84) | Entourée de (m) | Côte (km) | Sondes dedans | Sonde la plus proche | Remarques |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | découvrant | -8.2 – 0 | 0.922 ; 28.45 | -0.2 | 601788, 467812 ; 49°27.12' N, 0°04.24' E | 0–2 | 2.04 | 0 | 2.18 km, 1.2 m |  |
| 2 | moins de 5 m | 0 – 2 | 0.568 ; 17.55 | 1.6 | 602188, 470512 ; 49°28.57' N, 0°04.62' E | 2–5 | 0.87 | 0 | 2.26 km, 2.4 m |  |
| 3 | moins de 5 m | 0 – 2 | 0.235 ; 7.26 | 1.9 | 605112, 466212 ; 49°26.22' N, 0°06.97' E | 2–5 | 1.16 | 0 | 5.60 km, 1 m |  |
| 4 | 5 à 10 m | 5 – 10 | 2.774 ; 85.63 | 5.2 | 598688, 478762 ; 49°33.06' N, 0°01.84' E | 10–20 | 3.03 | 1 (5.2) | 0.00 km, 5.2 m |  |
| 5 | 5 à 10 m | 5 – 10 | 0.161 ; 4.96 | 9.4 | 579612, 473238 ; 49°30.25' N, 0°14.04' W | 10–20 | 21.54 | 2 (9.3, 9.3) | 0.00 km, 9.3 m |  |
| 6 | 5 à 10 m | 5 – 10 | 0.135 ; 4.17 | 9.5 | 596888, 483862 ; 49°35.83' N, 0°00.43' E | 10–20 | 7.06 | 2 (9.4, 9.6) | 0.00 km, 9.6 m |  |
| 7 | plus de 10 m | 20 – 30 | 6.003 ; 185.28 | 22.8 | 593138, 499038 ; 49°44.05' N, 0°02.47' W | 30–50 | 10.77 | 0 | 3.45 km, 30.6 m | touche la limite de la fenêtre |
| 8 | plus de 10 m | 20 – 30 | 1.233 ; 38.07 | 29.3 | 580312, 490812 ; 49°39.72' N, 0°13.24' W | 30–50 | 23.76 | 1 (29.4) | 0.00 km, 29.4 m |  |
| 9 | plus de 10 m | 10 – 20 | 0.995 ; 30.72 | 16.8 | 572512, 472912 ; 49°30.12' N, 0°19.93' W | 20–30 | 19.02 | 1 (16.8) | 0.00 km, 16.8 m |  |
| 10 | plus de 10 m | 20 – 30 | 0.991 ; 30.57 | 27.5 | 573438, 469262 ; 49°28.15' N, 0°19.20' W | 30–50 | 15.63 | 0 | 2.84 km, 22.3 m |  |
| 11 | plus de 10 m | 20 – 30 | 0.581 ; 17.92 | 25.5 | 587012, 499488 ; 49°44.35' N, 0°07.56' W | 30–50 | 18.86 | 0 | 3.43 km, 29.8 m |  |
| 12 | plus de 10 m | 20 – 30 | 0.431 ; 13.29 | 26.9 | 587912, 492138 ; 49°40.37' N, 0°06.91' W | 30–50 | 16.54 | 1 (26.9) | 0.00 km, 26.9 m |  |
| 13 | plus de 10 m | 10 – 20 | 0.394 ; 12.17 | 16.3 | 569788, 466188 ; 49°26.52' N, 0°22.25' W | 20–30 | 11.81 | 0 | 2.47 km, 20 m |  |
| 14 | plus de 10 m | 10 – 20 | 0.366 ; 11.29 | 18.0 | 585212, 486212 ; 49°37.20' N, 0°09.23' W | 20–30 | 18.37 | 2 (17.9, 18.8) | 0.00 km, 18.8 m |  |
| 15 | plus de 10 m | 20 – 30 | 0.339 ; 10.47 | 26.8 | 590888, 499212 ; 49°44.16' N, 0°04.34' W | 30–50 | 15.49 | 0 | 3.92 km, 30.6 m |  |
| 16 | plus de 10 m | 10 – 20 | 0.338 ; 10.42 | 19.1 | 588438, 482938 ; 49°35.41' N, 0°06.60' W | 20–30 | 14.12 | 1 (19.1) | 0.00 km, 19.1 m |  |
| 17 | plus de 10 m | 10 – 20 | 0.333 ; 10.28 | 16.1 | 571112, 475788 ; 49°31.69' N, 0°21.05' W | 20–30 | 21.55 | 1 (16) | 0.00 km, 16 m |  |
| 18 | plus de 10 m | 20 – 30 | 0.321 ; 9.91 | 26.9 | 583288, 492962 ; 49°40.86' N, 0°10.74' W | 30–50 | 21.21 | 1 (26.9) | 0.00 km, 26.9 m |  |
| 19 | plus de 10 m | 10 – 20 | 0.278 ; 8.59 | 17.6 | 578512, 464662 ; 49°25.63' N, 0°15.05' W | 20–30 | 13.67 | 1 (17.6) | 0.00 km, 17.6 m |  |
| 20 | plus de 10 m | 20 – 30 | 0.277 ; 8.56 | 28.5 | 574538, 468612 ; 49°27.79' N, 0°18.30' W | 30–50 | 15.57 | 0 | 2.34 km, 22.3 m |  |
| 21 | plus de 10 m | 20 – 30 | 0.276 ; 8.53 | 26.7 | 588912, 493162 ; 49°40.92' N, 0°06.07' W | 30–50 | 15.64 | 0 | 1.11 km, 26.9 m |  |
| 22 | plus de 10 m | 20 – 30 | 0.253 ; 7.82 | 27.6 | 589388, 499188 ; 49°44.16' N, 0°05.59' W | 30–50 | 16.91 | 0 | 4.15 km, 29.8 m |  |
| 23 | plus de 10 m | 20 – 30 | 0.245 ; 7.58 | 29.3 | 596012, 496062 ; 49°42.42' N, 0°00.12' W | 30–50 | 9.55 | 0 | 0.94 km, 29.3 m |  |
| 24 | plus de 10 m | 10 – 20 | 0.244 ; 7.53 | 18.7 | 598912, 486988 ; 49°37.49' N, 0°02.15' E | 20–30 | 6.35 | 0 | 0.50 km, 22.9 m |  |
| 25 | plus de 10 m | 20 – 30 | 0.244 ; 7.52 | 28.9 | 585888, 493462 ; 49°41.11' N, 0°08.58' W | 30–50 | 18.70 | 0 | 1.96 km, 26.9 m |  |
| 26 | plus de 10 m | 20 – 30 | 0.231 ; 7.12 | 28.9 | 591912, 499338 ; 49°44.22' N, 0°03.48' W | 30–50 | 14.76 | 0 | 4.00 km, 30.6 m |  |
| 27 | plus de 10 m | 20 – 30 | 0.212 ; 6.55 | 29.8 | 575412, 468388 ; 49°27.66' N, 0°17.58' W | 30–50 | 15.71 | 0 | 2.38 km, 22.3 m |  |
| 28 | plus de 10 m | 10 – 20 | 0.193 ; 5.97 | 19.7 | 589388, 482638 ; 49°35.24' N, 0°05.81' W | 20–30 | 13.41 | 0 | 0.87 km, 19.1 m |  |
| 29 | plus de 10 m | 20 – 30 | 0.175 ; 5.41 | 29.8 | 595488, 496738 ; 49°42.79' N, 0°00.55' W | 30–50 | 10.41 | 0 | 1.72 km, 29.3 m |  |
| 30 | plus de 10 m | 20 – 30 | 0.168 ; 5.18 | 29.9 | 571062, 469212 ; 49°28.14' N, 0°21.17' W | 30–50 | 15.20 | 0 | 3.30 km, 20 m |  |
| 31 | plus de 10 m | 20 – 30 | 0.136 ; 4.21 | 29.8 | 586712, 495588 ; 49°42.24' N, 0°07.86' W | 30–50 | 18.29 | 1 (29.8) | 0.00 km, 29.8 m |  |
| 32 | plus de 10 m | 10 – 20 | 0.120 ; 3.70 | 20.0 | 607712, 499312 ; 49°44.05' N, 0°09.67' E | 20–30 | 3.54 | 0 | 4.00 km, 15.8 m |  |
| 33 | plus de 10 m | 10 – 20 | 0.117 ; 3.62 | 19.9 | 592212, 485888 ; 49°36.96' N, 0°03.42' W | 20–30 | 12.13 | 2 (19.9, 19.9) | 0.00 km, 19.9 m |  |
| 34 | plus de 10 m | 20 – 30 | 0.110 ; 3.40 | 30.0 | 598412, 499338 ; 49°44.16' N, 0°01.93' E | 30–50 | 9.63 | 0 | 4.40 km, 28.3 m |  |
| 35 | plus de 10 m | 10 – 20 | 0.093 ; 2.87 | 20.1 | 610338, 501112 ; 49°44.99' N, 0°11.88' E | 20–30 | 3.75 | 0 | 6.82 km, 15.8 m | touche la limite de la fenêtre |
| 36 | plus de 10 m | 20 – 30 | 0.072 ; 2.22 | 30.0 | 580038, 492712 ; 49°40.75' N, 0°13.45' W | 30–50 | 24.59 | 0 | 1.37 km, 29.4 m |  |

### Noms
Aucun des 36 hauts-fonds n'est nommé par OSM ou par le balisage du SHOM. Tous restent **sans nom**. Marques voisines, sans nom de banc :
- n° 1 : bouées latérales « Amfard SW » (991 m ; SHOM et OSM), « No5 », « No6 », « No7 » (de 875 à 1 220 m). La bouée porte le nom « Amfard », mais ni elle ni OSM ne disent de quel banc il s'agit ; le n° 1 n'est donc pas nommé.
- n° 2 : marques du chenal du Havre : « LH15 » (236 m), « LH17 », « LH18 », « LH2000 » (cardinale, 654 m)…
- n° 3 : balise cardinale « Digue du Ratier A » (421 m ; nom d'un ouvrage), balises spéciales A1, B, B1, C, C1, bouées « No9 » à « No12 » ; trois estrans OSM `wetland=tidalflat` sans nom, de 434 à 792 m.
- n° 7, 11, 15, 22, 23, 26, 29 : bouées A7, A9, A14, A16 du large, sans nom de banc.

Les bancs qu'OSM nomme dans la fenêtre sont tous à terre dans le maître (terre au trait de côte OSM, PM du coefficient 95) : « Banc des Oiseaux » (point et polygone), « Gros Banc » (près de l'Orne), « Les Banceries », « Banc du Nord » (estuaire amont). Aucun n'est un haut-fond de la carte.

## Bancs notables sans sonde
Seuil proposé, `# ESTIME` : est notable tout haut-fond fermé **découvrant ou de moins de 5 m**, quelle que soit sa surface. Méthode : ce sont les bancs qu'un navire de surface touche par tous les temps de marée, ou presque. Ils sont aussi au-dessus de la plus petite isobathe de sécurité utile (5 m). Un seuil de surface ne trie rien ici : la généralisation au rang 4 a déjà retiré les petites zones, et le plus petit haut-fond fermé couvre 2,2 mm² de carte. Les 16 zones de moins de 1 mm² qui restent ne sont pas des hauts-fonds fermés.

| N° | Classe | Tranche | Moindre prof. | Surface | Position (WGS84) | Côte | Sonde la plus proche |
|---|---|---|---|---|---|---|---|
| 1 | découvrant | estran dans 0–2 m | découvre de 0,2 m | 0,92 km² (28,5 mm²) | 49°27,12' N, 0°04,24' E | 2,0 km | 2,2 km, 1,2 m |
| 2 | moins de 5 m | 0–2 m dans 2–5 m | 1,6 m | 0,57 km² (17,6 mm²) | 49°28,57' N, 0°04,62' E | 0,9 km | 2,3 km, 2,4 m |
| 3 | moins de 5 m | 0–2 m dans 2–5 m | 1,9 m | 0,24 km² (7,3 mm²) | 49°26,22' N, 0°06,97' E | 1,2 km | 5,6 km, 1 m |

Tous trois sont sans nom. Aucune sonde n'a pu y tomber par construction de la grille : un carré de 3,6 km n'est sondé que s'il est entièrement en eau et hors estran, et ces trois hauts-fonds sont à 2 km de la côte au plus.

Pour un navire profond, il y a aussi 5 hauts-fonds de 10 à 20 m sans sonde : n° 13 (16,3 m, 0,39 km²), n° 24 (18,7 m), n° 28 (19,7 m), n° 32 (20,0 m) et n° 35 (20,1 m, à la limite de la fenêtre). Le tirant d'eau de conception du KVLCC2 est de 20,8 m (SIMMAN 2008). La tranche 10–20 m et l'isobathe de 20 m les montrent déjà. Il leur manque la moindre profondeur.

## La vue `build/apercus/base/bancs.png`
- **Fenêtre entière (à gauche).** La grille de 103 sondes couvre le large de façon régulière. Elle ne descend pas au-dessous d'environ 3 km de la côte. Les hauts-fonds fermés se rangent en trois groupes :
  - des bosses de 20–30 m dans le 30–50 m, au Nord-Ouest, le long de la limite Nord. Le n° 7, le plus grand (6 km²), y touche la limite ; presque toutes sont rouges ;
  - un chapelet de 10–30 m à l'Ouest (n° 10, 13, 20, 27, 30), sans sonde ;
  - une douzaine de hauts-fonds verts au large du Havre et au milieu de la baie (n° 4, 5, 6, 8, 9, 14, 16, 17, 18, 19, 31, 33).
- **Estuaire (à droite, cadrage `[apercus].estuaire`).** Les trois bancs notables sont en rouge :
  - n° 1 : îlot d'estran dans la grande plaque de 0–2 m de l'embouchure, au Nord du grand estran Sud ;
  - n° 2 : au Nord, près du chenal du Havre ;
  - n° 3 : petit, au bord du chenal de la Seine, à l'Ouest du grand estran Sud.

  Aucune sonde dans tout le cadrage de l'estuaire à l'Est de 603 000 : l'embouchure et la Seine n'en portent aucune.

## Proposition (non codée)
**Règle :** en plus de la grille, une sonde au point le moins profond du fond de la carte (`fond_mailles`, le même que la grille) dans chaque haut-fond fermé. Le haut-fond fermé se définit comme ici : une `DEPARE` sans contact avec le solide du maître, dont toutes les voisines du contour extérieur sont plus profondes, remplie de ses trous. Pas de seuil de surface (voir plus haut). Si une sonde de la grille est déjà au même point, on n'en ajoute pas.
- **Où :** `outils/monde_s57/derives.py`, dans `deriver`, juste après la boucle de la grille `SOUNDG` (l. 357–364). Elle a sous la main `depare` (géométries et `bande`), `solide`, `fond_mailles`, `X`, `Y`, `en_eau`.
- **Combien :** une douzaine de lignes. STRtree des `DEPARE`, test des voisines extérieures, `contains_xy` sur le contour rempli, `argmin`, ajout à `soundg`, arrondi au décimètre par défaut comme la grille. Les contrôles existants (sonde jamais plus profonde que le MNT, dans `derives.py` et dans l'exporteur) s'appliquent sans changement.
- **Effet sur la base :** 23 sondes de plus avec la règle sans seuil (103 → 126), ou 3 avec le seuil « découvrant ou moins de 5 m ».
- **Le Havre et Port 2000 : rien**, à une condition : activer la règle par une clé de la fiche, `[derives].sondes_hauts_fonds = true`, absente ailleurs, comme `sans_voisines_hors_patch`. Une condition `usage != BANDE_PORT` ne suffirait pas : la cellule d'approche du Havre (`derives_u4`) serait touchée. Les deux patchs ne lisent pas la clé, leurs sorties restent identiques au bit près. Cela reste à vérifier à la relance.

## Doutes
1. **Sonde découvrante.** Au n° 1, la sonde serait négative (le fond de la carte y découvre : moins de −0,2 m, puisqu'il prend le moins profond à 100 m près). La grille n'en a jamais écrit, puisqu'elle exige `fond ≥ 0`. L'exporteur code les sondes en entiers signés (`np.rint(sonde × SOMF)`), ce qui devrait passer, mais aucune sonde négative n'a encore traversé l'export, GDAL ni OpenCPN. Variante : ne pas sonder un haut-fond découvrant, que l'estran montre déjà. Il resterait alors 2 sondes pour les bancs notables.
2. **Zones peu profondes rattachées à la côte**, hors de la mesure demandée. L'estran (12 zones, 111 km²) n'a aucune sonde, le 0–2 m (9 zones, 47 km²) en a 4, le 2–5 m (5 zones, 94 km²) en a 5. Une langue de petits fonds rattachée à la côte (la plaque de 0–2 m de l'embouchure, la bande côtière du Calvados) n'est pas un haut-fond fermé et la règle ne la sonde pas. Si ETDEL range aussi ces langues parmi les « bancs », il faudra une autre règle, par exemple une sonde au moins profond de chaque carré de la grille qui contient de l'eau, et non seulement des carrés entièrement en eau.
3. **Le n° 2 est à 236 m de la bouée LH15**, au bord du chenal du Havre. La base ignore les ports et n'a aucun fond dragué. Le MNT de façade du SHOM (100 m, 2015) y donne 1,6 m. Il est possible qu'il mêle le talus du chenal ou de ses digues : à regarder par ETDEL avant d'y poser une sonde.
4. **Dates et résolution du MNT.** Les bancs de l'embouchure bougent. Les moindres profondeurs sont celles du MNT de façade (HOMONIM, 2015, 0,001°) ramené au ZH du lieu ; un banc plus petit que 100 m lui échappe.
5. **Définition.** Un haut-fond pris dans une zone plus profonde qui touche elle-même la côte reste fermé (le n° 1 est dans le 0–2 m rattaché à la côte). Un banc posé contre la limite de la fenêtre est compté (n° 7 et 35), mais il peut se prolonger hors de la fenêtre.

## Références
Documents utilisés :
- `.claude/taches/monde_base_bancs.md` (tâche) ; `.claude/agents/monde_s57.md`.
- `docs/30_monde.md` § 7.8.2 ; `docs/90_organisation.md` § 14.6 ; `.claude/taches/journal/monde_base_baie_de_seine.md`.
- `outils/monde_s57/derives.py` (sélection des sondes, l. 351–364 ; contrôles l. 415) ; `outils/monde_s57/exporteur.py` (codage des sondes, l. 534–539 ; contrôle des fonds, l. 751–776) ; `maree/evaluation.py` (`surface`) ; `config/zones/base.toml` ; `outils/monde_socle/base_terre.py` (lecture d'OSM).
- Données : `build/derives/base/derives_u3.gpkg`, `maitres/base/maitre.gpkg`, `maitres/base/mnt_maitre.tif` ; OpenStreetMap, extraits Geofabrik de basse et haute Normandie du 02/11/2026 (ODbL 1.0) ; SHOM, balisage maritime (`telechargements/shom_balisage`).

Documents utiles :
- S-57 App. B.1 (spécification de produit ENC) et UOC éd. 4.4.0 (SOUNDG, DEPARE).
- SIMMAN 2008, données du KVLCC2 (tirant d'eau).
- Vue : `build/apercus/base/bancs.png` ; vues de la cellule `build/apercus/base/cellule_u3*.png`.
