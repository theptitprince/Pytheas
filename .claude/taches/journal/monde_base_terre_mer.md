<!-- ETDEL © 2026 — journal de la tâche monde_base_terre_mer -->
# Compte rendu — base de la baie de Seine, étape 2 : fiche et maître terre/mer (agent monde_socle, 15/11/2026)

Copie de travail `chantiers\base`, branche `chantier/base`. Rien téléchargé, rien commis, aucune fenêtre ouverte, aucun fichier touché hors du périmètre.

## Fichiers créés
- `config/zones/base.toml` : `[zone]` (BASE, « Base, baie de Seine »), `[emprise]` (rectangle 567 000 à 634 000 × 444 000 à 502 000, tuiles i = 567 à 633, j = 444 à 501 ; `contour` de 218 sommets), `[echelles]` u3 = 180 000, `[s57]` cellule SEINE édition 1, `[mnt]` pas 25 m, `[sources]` les deux PBF et `date_osm = "20261102"` (SORDAT et date du GeoPackage).
- `outils/monde_socle/base_terre.py` (235 lignes) : `python -m outils.monde_socle.base_terre`.
- Sorties (hors git pour `build/`) : `maitres/base/maitre.gpkg` ; `build/apercus/base/terre_mer.png` (fenêtre entière), `terre_mer_estuaire.png`, `terre_mer_le_havre_antifer.png`, `terre_mer_ouistreham_orne.png`.

## Ce que fait l'outil
- **Limite** : la fenêtre `[fenetre_demarrage]` de `region_manche.toml`, méridiens droits (deux sommets, ce sont des droites en Lambert Manche), parallèles densifiés tous les 0,5' de longitude (108 côtés par parallèle) : flèche mesurée **8,4 mm**. **Choix** : le contour est **écrit dans la fiche**, parce que les outils de patch le lisent là (`derives.couverture` en tire la zone à données, sinon elle prend le rectangle ; `fonds`, `navigation`, `terre`, `recette` l'exigent). L'outil le recalcule et s'arrête si la fiche en diffère, en imprimant le tableau à reporter (c'est ainsi qu'il y a été mis, une fois). Il contrôle aussi le rectangle calé sur la grille de 1 km.
- **Lecture d'OSM** : couche `lines` filtrée sur `other_tags LIKE '%"natural"=>"coastline"%'`, et couche `multipolygons` sur `natural = 'coastline'` : le pilote OSM de GDAL range une voie fermée à clé `natural` en surface (osmconf.ini, `closed_ways_are_polygons`), donc **les îles d'une seule voie ne sont pas dans `lines`** ; leur anneau est remis en ligne, orienté terre à gauche. Boîte : fenêtre élargie de `squelette.VOISINAGE`. 82 voies (86 lignes et 4 îles lues, doublons des deux extraits fusionnés par identifiant).
- **Terre et mer** : `squelette.terre_mer` réemployée telle quelle, en ne lui passant que les voies du trait de côte (aucune eau, aucun `man_made`) : ni plan d'eau rouvert, ni digue. Terre minuscule : la règle de `terre_mer` gardée, toute terre de moins de `AIRE_MIN` = 100 m² rendue à la mer ; **aucune** n'en est concernée ici (4 îles lues, 4 îles au maître, la plus petite fait 549 m²).
- **Côte** : bord des terres moins les segments posés sur la limite (à `TOLERANCE_LIMITE` = 2 cm), chaque segment rendu à la voie OSM la plus proche, puis fusionné par voie : un `COALNE_L` par voie et par morceau continu, SORIND `OSM way/<voie>`. Sommets pris aux terres elles-mêmes : partagés par construction.
- **Identifiants** : LNDARE de la plus grande à la plus petite, COALNE par voie puis premier sommet ; table `ids` FIDN 1 à 84 dans l'ordre d'écriture, comme `squelette.py`. SORIND des terres « OSM natural=coastline », SORDAT 20261102, `ecart` faux.
- **Mêmes octets** : `OGR_CURRENT_DATE` = 2026-11-02T00:00:00.000Z (comme `maitre_essai.py`), empreinte SHA-256 affichée.
- Ordre : maître, aperçus, contrôles (comme `squelette.py` : l'image existe avant un arrêt).

## Sortie de la commande (passe 1 ; la passe 2 donne une sortie identique, `diff` vide)
```
  ok : limite de la fiche : la fenêtre de region_manche.toml, 218 sommets, flèche 8.4 mm
  ok : rectangle de la fiche calé sur la grille de 1000 m autour de la fenêtre
Maître écrit : D:\CLAUDE_CODE\_SIMU\chantiers\base\maitres\base\maitre.gpkg
  82 voies OSM du trait de côte lues ; 5 terres (2994 sommets, 1712.63 km²), 79 côtes (2938 sommets, 147.759 km)
  aperçus : D:\CLAUDE_CODE\_SIMU\chantiers\base\build\apercus\base
  ok : tables et primitives du gabarit
  ok : champs du gabarit et Lambert Manche dans chaque couche
  ok : 84 id_monde uniques, en BASE-<classe>-<numéro>
  ok : table ids : chaque id_monde une fois, FIDN uniques ; 0 identifiants d'objets retirés, gardés
  ok : géométries valides, dans l'emprise
  ok : terres et fonds dragués sans recouvrement
  ok : limites communes à sommets partagés : terres, ouvrages, trait de côte, fonds dragués
  ok : contour terre entièrement COALNE ou SLCONS, jamais les deux
  ok : 5 terres et la mer (1 morceau) couvrent la fenêtre sans trou ni chevauchement (0.0e+00 et 0.0e+00 m² ; liseré de terre hors de la fenêtre : 23 m²)
  ok : 2859 segments du trait de côte dans la fenêtre : terre à gauche, mer à droite
  maitre.gpkg : sha256 c077600512a8bade7149dea76a025cd1a010b588f6ba09867a46fd02026a2346
```
Code 0 aux deux passes, environ 65 s chacune (la lecture des PBF par le pilote OSM en prend l'essentiel). **Empreinte des deux passes : `c077600512a8bade7149dea76a025cd1a010b588f6ba09867a46fd02026a2346`** (relue aussi par `sha256sum`).

Contrôles : `controler_maitre` s'applique tel quel (schéma, identifiants, validité, dans l'emprise à 2 cm, sans recouvrement, sommets partagés, « contour terre entièrement COALNE » qui couvre « chaque COALNE sur le bord d'une terre, tout le bord hors des côtés couvert »). Ajoutés : couverture terre + mer, et une sonde à 5 cm de part et d'autre du milieu de chaque segment du trait OSM dans la fenêtre (terre à gauche, mer à droite : 2 859 segments, aucune faute), seul contrôle qui ne soit pas tautologique pour le côté de la mer.

## Nombres
- 5 terres, 1 712,63 km² au total, 2 994 sommets : `BASE-LNDARE-0001` la côte entière d'un seul tenant (2 732 sommets ; la côte Nord et la côte Sud se rejoignent par la fermeture de la Seine, voir plus bas) ; `-0002` îlot de l'estuaire, 4,9 ha, 49,4388° N 0,2928° E ; `-0003` îlot de l'estuaire, 2,8 ha, 49,4290° N 0,1360° E ; `-0004` et `-0005`, 729 et 549 m², deux rochers devant Étretat (49,714° N 0,2035° E ; 49,707° N 0,1927° E).
- 79 côtes, 2 938 sommets, **147,759 km** ; de 12,9 m à 16,0 km, 303 sommets au plus par objet (loin de la limite de 12 000 points par arête de l'exporteur) ; 4 fermées (les îles).
- Le trait OSM est grossier : 30 m entre sommets en médiane, jusqu'à 1,2 km sur les segments droits.
- Liseré : les sommets nés de la coupe par la limite sont sur la grille de 0,01 m, à quelques millimètres hors de la fenêtre (23 m² en tout ; même règle que les patchs, `TOLERANCE_LIMITE`).

## Jusqu'où le trait de côte remonte la Seine
Le sommet le plus en amont est à **49,43811° N 0,36416° E (0°21,8' E, 49°26,3' N)**, Lambert 623 091 / 466 708. Là, OSM ferme le fleuve par un trait droit d'une rive à l'autre (voies 71155601 sur la rive Nord, 553238922 et 54184175 vers la rive Sud ; segments droits de 470 à 550 m entre 0,31 et 0,36° E). D'après la carte, c'est environ 7 km en aval du pont de Tancarville (à vérifier par ETDEL). **Au-delà, jusqu'au bord Est de la fenêtre (0°30' E, une dizaine de kilomètres de fleuve), la Seine est de la terre dans la base**, comme le sont tous les plans d'eau `natural=water`. L'estuaire en aval est de la mer, avec ses deux îlots.

## Les ports dans la base
Mesure : surfaces OSM `natural=water`, `landuse=harbour` ou `leisure=marina` dans une boîte autour de chaque port, et leur part en mer dans la base.
| Port | Eaux OSM dans la boîte | Dont en mer | État dans la base |
| --- | --- | --- | --- |
| Le Havre (avant-port, bassins, anses) | 341,8 ha | 0 | **fermé** : trait droit devant l'avant-port, tout est terre |
| Port 2000 (darse, bassins, Grand Canal) | 659,6 ha | 0 | **fermé** |
| Antifer | 22,6 ha (plans d'eau à terre) | 0 | **ouvert** : le trait de côte OSM fait le tour de la digue, qui est donc dans la base comme une terre étroite (`COALNE`), et le bassin est de la mer |
| Ouistreham (port de plaisance, canal) | 79,4 ha | 0 | **fermé** ; l'estuaire de l'Orne, lui, est ouvert en mer jusqu'à 49,275° N environ |
| Honfleur (avant-port, bassins) | 13,1 ha | 0 | **fermé** |
| Deauville-Trouville (avant-port, bassins, marina) | 29,3 ha | 0 | **fermé** ; une petite encoche à l'embouchure de la Touques |

## Choix faits et doutes
1. **Contour dans la fiche** plutôt qu'à la volée (raison ci-dessus) ; 218 sommets, quatre par ligne. Une autre fenêtre se fera en changeant `[fenetre_demarrage]` et en recopiant le tableau imprimé.
2. **Digue d'Antifer** : la base « ne traite aucun ouvrage », mais OSM dessine ici la digue dans le trait de côte. Je l'ai gardée telle quelle (règle « trait de côte OSM tel quel »), en côte naturelle. À trancher par ETDEL : la garder (le port d'Antifer est alors ouvert dans la base, digue comprise) ou la retirer (il faudrait une règle, contraire au « tel quel »).
3. **Ports fermés par le trait OSM** : conforme au § 7.5.1 (« un port ne se pratique qu'une fois patché ») ; Le Havre et Port 2000 seront couverts par leurs patchs.
4. **Seine au-delà de 0,364° E = terre** : sans conséquence pour la carte côtière ; pour la 3D, la Seine amont serait un relief de terre tant qu'aucun plan d'eau n'est rouvert (question pour l'étape du MNT).
5. **Terre minuscule** : `AIRE_MIN` (100 m², réglé pour 1:12 000) gardé tel quel ; à 1:180 000 les deux rochers d'Étretat (549 et 729 m², 0,13 mm de côté sur la carte) resteront à généraliser à l'export.
6. **Contrôle de couverture** : terre et mer étant complémentaires par construction, il est en partie tautologique ; une première version (mer recalculée sur la grille) créait une fissure fantôme de 74 m à l'endroit où le trait coupe le parallèle Nord, faute de mon contrôle et non du maître. La sonde « terre à gauche, mer à droite » est le contrôle utile.
7. **Noms de lieux des aperçus** : `place=city` et `town` d'OSM dans la fenêtre (Le Havre, Montivilliers, Honfleur, Bolbec, Dives-sur-Mer, Ouistreham) ; Deauville, Trouville, Étretat, Cabourg ne sont pas des `town` dans ces extraits et n'apparaissent pas.
8. **Versionnement de `maitres/base/`** : le maître de base est entièrement produit par script, comme celui d'essai, que `.gitignore` exclut ; `maitres/base/` n'est pas exclu. À décider par l'agent principal (hors de mon périmètre).

## Changements qu'il faudrait hors du périmètre
Aucun pour cette étape : `gabarit.creer`, `squelette.terre_mer`, `segments`, `morceaux` et `controler_maitre` ont servi tels quels. À prévoir pour la suite : les outils de patch lisent `[sources].osm` comme un seul fichier Overpass (`squelette.lire_osm`) ; la fiche de base en porte une liste de PBF, que seul `base_terre.py` lit.

## À porter à la consigne (docs/30_monde.md), le moment venu
- § 7.5.1 ou § 7.8 : la base de la fenêtre se produit par `python -m outils.monde_socle.base_terre` ; limite = la fenêtre, densifiée à 0,5' (flèche 8,4 mm), écrite dans la fiche et contrôlée ; terres moins de 100 m² rendues à la mer.
- § 7.4.1 : dans les PBF, le pilote OSM de GDAL range une voie de trait de côte fermée (île) dans `multipolygons`, pas dans `lines`.
- § 7.5.1 : état des ports dans la base (table ci-dessus), et la décision sur la digue d'Antifer.

## Références
Documents utilisés : `.claude/taches/monde_base_terre_mer.md` ; `.claude/taches/monde_base_baie_de_seine.md` et son journal ; `.claude/agents/monde_socle.md` ; `docs/30_monde.md` § 7.2, § 7.3 (7.3.1, 7.3.7), § 7.5.1, § 7.5.2, § 7.6.1 à § 7.6.3 ; `config/region_manche.toml` ; `config/zones/le_havre.toml`, `port_2000.toml` (forme d'une fiche) ; `outils/monde_s57/gabarit.py`, `squelette.py`, `maitre_essai.py` ; `outils/monde_3d/sol.py` (lecture d'un PBF) ; OpenStreetMap, extraits Geofabrik basse et haute Normandie du 02/11/2026 (ODbL 1.0).
Documents utiles : `docs/00_cadre.md`, `docs/90_organisation.md` § 14.6 ; GDAL, pilote OSM (`osmconf.ini`) ; wiki OSM, `natural=coastline` (terre à gauche).
