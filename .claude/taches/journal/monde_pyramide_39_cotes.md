# Les 39 côtés de plus de 1 m, base en terre LNDARE_A, niveau 15 (18/11/2026)
Contrôle en lecture seule de `chantiers\3D` (grilles recalculées en mémoire par `grilles.grille`, `build/monde` non lu, rien écrit ni commité). Scripts : scratchpad `cotes\` (`cotes.py`, `amas.py`, `fig.py`, `cotes.pkl`). Les 39 côtés sont retrouvés (médiane 10,04 m, de 3,76 à 12,23 m ; centre de la maille de 25 m dans un contour : 19, dehors : 20).
## Q1 : 6 amas, tous sur la bordure de l'eau d'un maître, la base y étant en terre à 3,15 m (la base ignore les ports, § 7.5.2)
| Amas | Côtés | Lambert Manche (m) | WGS84 | Maître | Marche (m) | Centre 25 m dans / dehors | Nature (maître + BD ORTHO) |
|---|---|---|---|---|---|---|---|
| 1 | 4 | 604 712–604 728 / 471 710 | 49,48654° N 0,11221° E | le_havre | 3,76 (eau à −0,61) | 1 / 3 | contour posé sur la route, en travers de la passe d'entrée du bassin de plaisance (au Nord, bateaux) : règle 1 |
| 2 | 1 | 604 935 / 471 638 | 49,48586° N 0,11516° E | le_havre | 8,63 (−5,48) | 0 / 1 | contour sur le tablier du pont-route, au bord de l'eau de l'avant-port : ouvrage |
| 3 | 17 | 605 510–605 530 / 471 418–471 478 | 49,48405° N 0,12318° E | port_2000 | 11,04–11,54 (−7,89 à −8,39) | 12 / 5 | contour d'une tête de môle à l'autre, en travers de l'entrée d'un bassin (60 m) : règle 1 |
| 4 | 3 | 605 512–605 518 / 472 000–472 005 | 49,48904° N 0,12326° E | port_2000 | 10,04 (−6,89) | 0 / 3 | contour en travers de la bouche d'une petite darse (25 m) au coin Nord-Ouest du bassin : règle 1 |
| 5 | 2 | 605 570–605 580 / 471 537–471 562 | 49,48496° N 0,12396° E | port_2000 | 12,15–12,23 (−9,0 à −9,08) | 1 / 1 | contour à 3–6 m derrière la face d'un quai, entre deux entrées de cale : ouvrage (face de quai) |
| 6 | 12 | 605 635–605 650 / 471 848–471 888 | 49,48781° N 0,12500° E | port_2000 | 10,04 (−6,89) | 5 / 7 | contour d'une pointe de quai à l'autre, en travers de l'entrée du bassin sous le pont : règle 1 |
- Règle 1 du § 7.5.2 (le bord ne traverse jamais un bassin) : 4 amas, 36 côtés sur 39. Ouvrage : 2 amas, 3 côtés. Aucun cas de trait de côte OSM faux : la base met tous les bassins en terre à la PM95 (3,15 m), c'est sa règle, pas une erreur. Aucun « autre ».
- La marche de 10 à 12 m est la hauteur entre le fond dragué du maître (−6,9 à −9,1 m) et la terre de la base à 3,15 m : la face d'un quai ou le bassin vu comme terre, non une anomalie de la toile. Le centre de la maille de 25 m est dans le contour pour 19 côtés (maille de base masquée par le maître au centre, mais voisine de mailles de 5 m hors contour) et dehors pour 20.
- Pour les faire disparaître : reculer le contour de `le_havre` (amas 1, 2) et de `port_2000` (amas 3 à 6) jusqu'au fond des bassins ou au-delà d'eux, ou ajouter ces bassins à la base ; décision d'ETDEL.
## Q2 : oui
- Le contour de la base (`config/zones/base.toml`, 567 252–633 450 / 444 819–501 613, 3 625 km²) contient entièrement celui d'`antifer` (601 504–608 650 / 489 200–493 143, 1 940 ha), à 7,8 km du bord au plus près ; le port pétrolier (49,65° N 0,15° E = 607 098 / 489 937) est dedans, à 10,6 km du bord. `antifer` n'est pas encore dans `config/monde.toml` (rangs : base, le_havre, port_2000, seine_estuaire).
## Références
Documents utilisés : `docs/30_monde.md` § 7.5.2 ; `.claude/taches/journal/monde_pyramide_toile.md` (Seconde passe) ; `config/zones/{base,antifer,le_havre,port_2000}.toml` ; `maitres/*/maitre.gpkg` ; BD ORTHO `sources/telechargements/ign_decor_baie_de_seine`. Documents utiles : `docs/00_cadre.md` § 4.7 (Lambert Manche, WGS84).
