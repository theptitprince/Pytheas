<!-- ETDEL © 2026 — journal de la tâche monde_base_mnt -->
# Compte rendu : base de la baie de Seine, étape 3, MNT de base terre-mer (agent monde_socle, 15/11/2026)

Copie de travail `chantiers\base`, branche `chantier/base`. Rien téléchargé ni commis. Aucune fenêtre ouverte. Aucun fichier touché hors du périmètre (`registre.csv` et `telecharger.py` ne sont pas touchés).

## Fichiers
- **Créé** : `outils/monde_socle/base_fonds.py`, lancé par `python -m outils.monde_socle.base_fonds`. Il réemploie par import `fonds.Grille`, `combler`, `epaisseur`, `lire` et `profil`, ainsi que `base_terre.lire_cote`, `APERCUS` et `dm`, puis `squelette.terre_mer`, `maitre_essai.ok` et `maree.evaluation.bilineaire`.
- **Modifié** : `config/zones/base.toml`, table `[sources]` seulement. Quatre lignes y sont ajoutées, chacune avec sa source, sa licence et sa date :
  - `relief` : RGE ALTI ;
  - `large` : MNT de façade au niveau moyen ;
  - `large_pbma` : MNT de façade aux PBMA, qui sert seulement à la mesure ;
  - `ram` : le fichier RAM.csv.
- **Produits** :
  - `maitres/base/mnt_maitre.tif` ;
  - dans `build/apercus/base/` : `mnt.png`, `mnt_estuaire.png`, `mnt_le_havre_antifer.png`, `mnt_ouistreham_orne.png`, `mnt_origine.png` et `mnt_profils.png`.
- La grille NM `MNT_ATL100m_HOMONIM_WGS84_NM_ZNEG.asc` était là et complète quand j'ai commencé. J'ai contrôlé l'en-tête (11 851 × 9 651, même calage que la grille PBMA) et la fin du fichier.

## Ce que fait l'outil
- **Grille** : `fonds.Grille` de la fiche, soit 2 680 × 2 320 mailles de 25 m.
- **Terre** : une maille est de terre si son centre est dans une `LNDARE_A` du maître, dans la fenêtre.
  - Pour le liseré du rectangle hors de la fenêtre, l'outil refait le trait de côte OSM sur le rectangle, avec les mêmes fonctions que l'étape 2 (`base_terre.lire_cote`, `squelette.terre_mer`).
  - Cette relecture des PBF coûte environ 65 s.
  - Dans la fenêtre, le maître fait foi.
- **Relief** : **moyenne** des pixels de 5 m du RGE ALTI dans chaque maille. C'est le rééchantillonnage `average` de GDAL, de Lambert-93 vers Lambert Manche.
  - **Choix** : une moyenne plutôt qu'un point, parce qu'une maille de 25 m contient 25 pixels et qu'un point garderait le bruit d'un seul.
  - Le calcul se fait **par blocs de 400 mailles (10 km)**. Les dalles sont lues sur le bloc et 50 m autour par `rasterio.merge`, avec des bornes calées sur les pixels. Aucune mosaïque à 5 m de toute la fenêtre ; les jointures entre dalles sont exactes.
  - Le défaut de bord du service est traité avant la moyenne, à 5 m, avec la règle de `fonds.sources` : valeurs sous −20 m retirées, puis le pixel du bord.
- **Niveau moyen en IGN69** (`# ESTIME`) : inverse du carré de la distance, qui redonne exactement la valeur de chaque site.
  - Sites retenus : ceux des RAM rattachés à l'IGN69 (`ZH_Ref` + `NM`) à moins de 20 km de la fenêtre. Ce rayon est un `# ESTIME` : il retient Arromanches (16 km) et laisse Port-en-Bessin (26 km).
  - **8 sites** : Fécamp 0,525 ; Étretat 0,433 ; Le Havre 0,585 ; **Antifer 0,460** (−4,41 + 4,87) ; Balise A 0,530 ; Honfleur 0,651 ; Ouistreham 0,720 ; Arromanches 0,411.
  - Courseulles est exclu : il a `ZH_Ref` mais pas de `NM`, et Courseulles (Large) n'est pas rattaché.
  - **Plage sur la fenêtre : 0,433 à 0,720 m.**
- **Mer** : MNT de façade au NM, sans conversion, en bilinéaire (`Grille.projeter`).
- **Sans donnée** : `fonds.combler`, terre puis mer.
- **Trait de côte** :
  - la PM95 du lieu est lue sur `maree/PM95.f32` en bilinéaire, en float32 pour que la comparaison soit exacte ;
  - la terre est relevée à cette PM95, l'eau rabaissée à elle.
- **Origine** de chaque maille : RGE ALTI, MNT de façade, comblé terre, comblé mer, relevé à la PM95, rabaissé à la PM95. Quand une maille est dans deux cas, c'est la dernière opération qui l'emporte.
- **Écriture** : GeoTIFF float32 deflate, même écriture que `fonds.py`.
- **Ordre** : mesures, puis aperçus, puis contrôles.

## Sortie de la commande (passe 1)
```
Niveau moyen en IGN69 (ESTIME, inverse du carré de la distance) depuis 8 sites des RAM : Fécamp 0.525, Étretat 0.433, Le Havre 0.585, Le Havre-Antifer (Terminal pétrolier) 0.460, PK 364,775 : Balise A 0.530, PK 355,850 : Honfleur 0.651, Ouistreham 0.720, Arromanches-les-Bains 0.411 ; sur la fenêtre de 0.433 à 0.720 m
  terre relevée à la PM95 : 116.1 km², de 1.90 m en moyenne, 7.55 m au plus ; eau rabaissée : 1.18 km², de 37.26 m au plus
MNT de base écrit : ...\maitres\base\mnt_maitre.tif
  3018129 mailles de terre, 3199471 de mer ; origine : RGE ALTI 44.92 %, MNT de façade 51.40 %, comblé terre 0.63 %, comblé mer 0.02 %, relevé à la PM95 2.99 %, rabaissé à la PM95 0.03 %
  comblé avant la PM95 : terre 39475 mailles, mer 1679 ; relevé 185741, rabaissé 1882
  [mesures : ci-dessous]
  ok : MNT de base calé sur le rectangle de la fiche (2680 × 2320 mailles de 25 m, float32, Lambert Manche) et sans trou : de -46.64 à 184.11 m NM
  ok : trait de côte à la PM du coefficient 95 du lieu (+2.72 à +3.77 m NM) : aucune terre en dessous, aucune eau au-dessus, en chaque maille
  ok : comblé dans la fenêtre : 0.00% de la terre (seuil 1%), 0.05% de la mer (seuil 1%) ; hors de la fenêtre, 39475 mailles de terre et 31 de mer comblées
  ok : plateau de la Hève : 97.93 m IGN69 dans la dalle 480000_6930000.bil (attendu 97.93), soit 97.36 m NM ; MNT 96.78 m NM (écart -0.58, tolérance 1.5 m)
  ok : falaise d'Amont, Étretat : 71.14 m IGN69 dans la dalle 490000_6960000.bil (attendu 71.14), soit 70.71 m NM ; MNT 70.51 m NM (écart -0.19, tolérance 1.5 m)
  ok : plage d'Ouistreham (Riva-Bella) : 6.06 m IGN69 dans la dalle 460000_6910000.bil (attendu 6.06), soit 5.34 m NM ; MNT 5.36 m NM (écart +0.01, tolérance 1.5 m)
  mnt_maitre.tif : 21.8 Mo, sha256 af6a04d95599712f3a472080d2a411014a625c287d650e50e2a9f6f1a9bbc29d ; durée 257 s
```
Les deux passes sortent toutes deux avec le code 0. Les sorties sont identiques à la durée près (257 s et 258 s), et `cmp` ne trouve aucune différence entre les deux fichiers. **Empreinte des deux passes : `af6a04d95599712f3a472080d2a411014a625c287d650e50e2a9f6f1a9bbc29d`**, relue par `sha256sum`.

## Mesures (point 7)
### MNT de façade : NM − PBMA
Sur la fenêtre, la différence va de **−4,980 à −3,950 m** (243 257 mailles). Aux sites des RAM, j'ai pris la maille en eau la plus proche : un site de port tombe à terre dans le MNT de façade.

| Site | NM − PBMA (MNT) | PBMA − NM (RAM) |
| --- | --- | --- |
| Fécamp | −4,58 | −4,56 |
| Étretat | −4,42 | −4,44 |
| **Le Havre** | **−4,64** | **−4,66** |
| Antifer | −4,39 | −4,43 |
| Balise A | −4,78 | −4,70 |
| Honfleur | −4,82 | −4,46 |
| Trouville-Deauville | −4,87 | −4,84 |
| Dives | −4,73 | −4,79 |
| Ouistreham | −4,57 | −4,49 |
| Courseulles (Large) | −4,31 | −4,32 |
| Arromanches | −4,31 | −4,19 |
| Alpha-Baie de Seine | −3,94 | −3,81 |

- Les deux versions concordent avec les RAM à quelques centimètres sur la côte ouverte.
- **Honfleur s'écarte de 0,36 m** : la maille en eau la plus proche est dans le chenal, 200 m au Nord, où la surface du SHOM n'est pas celle du port.
- Ouistreham et Arromanches s'écartent d'environ 0,1 m.
- La version au NM donne donc bien les PBMA des RAM : elle sert telle quelle.

### Écart du MNT de base aux MNT maîtres des patchs
Base − patch, sur les mailles de 5 m du patch. Est « terre » une maille où le patch est au-dessus de sa PM95 (+3,15).

| | Le Havre : médiane (5 % ; 95 %) | Port 2000 : médiane (5 % ; 95 %) |
| --- | --- | --- |
| Hors du contour, terre | −0,10 (−1,73 ; +0,67) | −0,06 (−1,13 ; +0,49) |
| Hors du contour, eau | **+2,88** (−0,21 ; +6,58) | −0,07 (−0,45 ; +4,42) |
| Dans le contour, terre | −0,06 (−1,25 ; +0,41) | −0,05 (−2,05 ; +1,99) |
| Dans le contour, eau | −0,40 (−1,53 ; **+14,54**) | −0,38 (−2,38 ; **+23,05**) |
| Le long du contour, terre | −0,06 (−1,32 ; +0,30) | −0,07 (−1,45 ; +0,93) |
| Le long du contour, eau | −0,13 (−2,14 ; +1,64) | −0,16 (−2,09 ; +2,25) |

- **À terre**, la base et les patchs concordent à moins de 0,1 m en médiane. Les deux passent par le même RGE ALTI, ou le LiDAR, ramené au NM.
- **En eau**, les queues à +14 et +23 m sont les bassins et darses : la base les ferme et les met à terre, à la PM95 ou plus haut, quand le patch y a ses fonds.
- Au Havre, l'eau hors du contour est surtout dans l'avant-port et les bassins fermés de la base. D'où la médiane de +2,88 m.
- Le long du contour, l'écart médian est sous 0,2 m. Les quantiles de ±2 m sont le raccord à faire, qui ne fait pas partie de cette étape.

### Profondeur sous le ZH du lieu
- **Estran** (fond au-dessus du ZH du lieu, en mer) : **69,43 km²**.
- **Plus grande profondeur** : **42,58 m**.

### Taille et durée
- Fichier : **21,8 Mo**.
- Durée : **257 s**, dont environ 65 s de relecture des PBF pour le liseré et environ 2 min pour le relief par blocs.

## Ce que montrent les aperçus
- **Liseré Est du rectangle, au Nord de 49,5° N** : bande « comblé terre ».
  - Les dalles du RGE ALTI s'arrêtent à la fenêtre, et ce liseré (jusqu'à environ 1 km de large) n'a pas de relief.
  - `fillnodata` y étire le relief voisin en traînées, visibles sur `mnt.png`.
  - Ce sont les 39 475 mailles de terre comblées, toutes hors de la fenêtre ; dans la fenêtre, la terre comblée vaut 0,00 %.
  - Le contrôle de comblé porte donc sur la fenêtre seule.
- **Terre relevée à la PM95 : 116 km², 1,9 m en moyenne.** Ce sont les terres basses que le RGE ALTI met sous la PM95 du lieu :
  - la plaine portuaire et industrielle du Havre, sur la rive Nord de l'estuaire ;
  - le Marais Vernier (grand disque au Sud-Est) ;
  - les marais de la Dives et de l'Orne ;
  - les bassins fermés par OSM. Le maximum, 7,55 m, est un bassin du port du Havre à 49,455° N 0,177° E, où le RGE ALTI porte −4,4 m NM.

  Ces terres deviennent des plats à la PM95. C'est la règle du § 7.6.4, mais elle efface le relief de ces marais et polders derrière leurs digues : **à faire trancher par ETDEL**.
- **Eau rabaissée à la PM95** : 1,18 km², dont 503 mailles de plus de 5 m. C'est presque partout au **pied des falaises du pays de Caux**, entre Antifer et Yport :
  - le MNT de façade, à 100 m, y interpole la falaise dans les mailles en eau d'OSM, jusqu'à 41 m au-dessus de la PM95 à 49,722° N 0,245° E ;
  - le fond est alors plat à la PM95 au ras de la falaise, puis plonge brusquement à −10 / −20 m. Il n'y a ni platier ni cordon de galets (profil 1).
- **Estuaire** :
  - le chenal de la Seine est de la mer jusqu'à la fermeture OSM (0,364° E), en doigt étroit de 5 à 10 m sous le ZH, qui finit net ;
  - au-delà, la Seine est de la terre plate à la PM95 ;
  - les bancs d'estran du Nord et du Sud (banc d'Amfard, vasière Nord) sont là ;
  - un peu de « comblé mer » sur la rive Sud du chenal, côté Honfleur.
- **Antifer** : la darse est de la mer, entre 20 et 30 m sous le ZH dans le MNT de façade. La digue d'OSM est une terre étroite.
- **Ouistreham et l'Orne** : le chenal de l'Orne est porté par le MNT de façade (5 à 10 m), l'estran de Riva-Bella est large, l'estuaire de l'Orne découvre. Rien d'anormal.
- **Côte de Nacre** (profil 2) : l'estran rocheux de Luc est vu ; le front de mer passe en marche d'environ 5 m (digue-promenade).
- **Profil 3, travers de l'estuaire** :
  - la rive Nord (plaine du port) est plate entre +5 et +9 m ;
  - le chenal est à 13,5 m NM au plus profond ;
  - les bancs sont vers −3 m ;
  - le coteau de Honfleur monte à 59 m.
- Graticule et légendes sont lisibles. Les isobathes sont nettes au large ; près de la côte elles se serrent (MNT de façade à 100 m).

## Choix et doutes
1. **Moyenne de maille plutôt qu'un point**, comme décrit plus haut. Effet mesuré : −0,58 m sur le plateau de la Hève, où le pixel de 97,93 m est plus haut que sa maille ; −0,19 m à la falaise d'Amont ; +0,01 m sur la plage d'Ouistreham.
2. **Points de contrôle** :
   - la Hève, aux coordonnées de la tâche (97,93 m lus) ;
   - « falaise d'Amont » : la chapelle Notre-Dame de la Garde (OSM way/639465707), 71,14 m. La session principale avait mesuré 79,3 m à un point dont je n'ai pas les coordonnées ;
   - « plage d'Ouistreham » : OSM node/8842570991 (Riva Bella), 6,06 m, contre 6,4 m pour la session principale.

   Les trois altitudes de référence sont lues une fois dans les dalles et écrites dans `POINTS`. Le contrôle vérifie la dalle (à 1 cm près) et le MNT (à 1,5 m près, `# ESTIME` : pente locale × demi-diagonale de maille).
3. **Seuil de comblé**, 1 % de la terre et 1 % de la mer dans la fenêtre (`# ESTIME`). Mesuré : 0,00 % et 0,05 %.
4. **Interpolation du NM** : avec l'inverse du carré de la distance, les sites lointains pèsent peu. Entre Le Havre (0,585), Balise A (0,530) et Honfleur (0,651), la surface ondule de 0,1 m sur quelques kilomètres. C'est sans effet visible à 25 m.
5. **Terre et eau des patchs pour la mesure** : classées par le patch (au-dessus de sa PM95) et non par la base. C'est ce qui fait sortir les bassins dans les queues des quantiles.
6. **Liseré hors de la fenêtre** : terre et mer d'après OSM, ce qui est simple, mais le relief y manque à l'Est. Sur demande d'ETDEL, il faudrait les dalles voisines du RGE ALTI, ce qui veut dire un téléchargement.

## Ce qui devrait entrer dans la consigne (docs/30_monde.md)
- **§ 7.6.4 ou § 7.5.1** :
  - le MNT de base se produit par `python -m outils.monde_socle.base_fonds` ;
  - le relief est la moyenne de maille du RGE ALTI à 5 m, ramenée au NM par une surface interpolée entre les sites des RAM rattachés ;
  - les fonds viennent du MNT de façade du SHOM au niveau moyen, sans conversion ;
  - la PM95 et le ZH sont lus aux surfaces de marée et non à une valeur de fiche.
- **§ 7.6.4, limites des sources** : le MNT de façade interpole aussi la falaise dans les premières mailles en eau, au pied des falaises du pays de Caux. Il rend un fond plat à la PM95 sur environ 100 m, puis une marche.
- **Décision à prendre** : terres basses relevées à la PM95 (marais, polders, plaine portuaire, Seine fermée). Les garder à plat ou les laisser sous la PM95 derrière leurs digues ?

## Changements qu'il faudrait hors du périmètre
- Aucun pour cette étape : `fonds.py`, `squelette.py` et `base_terre.py` ont servi tels quels.
- `fonds.sources` lit le MNT de façade par `[sources].large` et un `source.toml` du dossier, avec `pbma_nm`. Pour un patch, passer à la grille NM supprimerait ce rattachement. C'est à voir par l'agent principal.
- Le `source.toml` du dossier `shom_homonim_atlantique` ne décrit que la version PBMA. La version NM reste à décrire par la session principale, qui tient le registre.

## Références
**Documents utilisés** :
- `.claude/taches/monde_base_mnt.md` ;
- `.claude/taches/monde_base_baie_de_seine.md`, son journal, et `journal/monde_base_terre_mer.md` ;
- `.claude/agents/monde_socle.md` ;
- `docs/30_monde.md` § 7.3.4, § 7.3.6, § 7.5.1, § 7.6.4 ;
- `config/zones/base.toml`, `le_havre.toml`, `port_2000.toml` ;
- `outils/monde_s57/fonds.py`, `squelette.py`, `maitre_essai.py` ; `outils/monde_socle/base_terre.py` ; `maree/evaluation.py`, `ZH.json`, `PM95.json` ;
- IGN, RGE ALTI à 5 m (WMS de la Géoplateforme), Licence Ouverte 2.0 ;
- SHOM, MNT bathymétrique de façade Atlantique (HOMONIM, 2015), versions NM et PBMA, Licence Ouverte 2.0 ;
- SHOM, Références Altimétriques Maritimes, édition 2025, Licence Ouverte 2.0 ;
- OpenStreetMap, extraits Geofabrik de basse et haute Normandie du 02/11/2026, ODbL 1.0.

**Documents utiles** :
- `docs/00_cadre.md`, `docs/90_organisation.md` § 14.6 ;
- SHOM, `Descriptif_Contenu_MNT_facade_2015.pdf` (dans l'archive NM) ;
- GDAL, `GDALFillNodata` et rééchantillonnage `average`.
