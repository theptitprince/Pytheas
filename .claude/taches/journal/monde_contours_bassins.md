# Contours des bassins, étape 1 : plan chiffré (18/11/2026)
Lecture seule de `chantiers\3D` (b421b84) ; rien d'écrit au dépôt ni sous `build/`, `docs/` non touché. Scripts : scratchpad `bassins\` (`osm.py`, `lidar.py`, `trace.py`, `vues.py`). Vues : `captures\monde_contours_bassins\amas1…6_*.png` (BD ORTHO 20 cm, à défaut 1 m ; contour avant en trait plein, après en tirets). Tracés approchés : bande de terre de 35 m au plus, jamais au-delà de la mi-distance avec un autre bassin (ESTIME), fermeture au ras d'une porte ; les sommets se placent à l'étape 2, chacun avec son motif. Fait décisif : la surface d'eau du LiDAR HD (NM) vaut +1,56 à +1,61 m dans l'Eure, Vauban, Barre, Citadelle, Garage et Paul Vatine (un seul plan d'eau à flot), +0,73 au Commerce, −2,0 au Roy, −3,25 à l'anse Notre-Dame, −3,68 au bassin de la Manche, +2,21 au bassin fluvial Est. La base met tous ces bassins en terre à 3,15 m : laisser un bassin ouvert à la base garde la marche, donc chaque bassin entre en entier ou la limite s'arrête sur une porte fermée.
## Amas 1, le_havre : anse Notre-Dame et bassin du Roy, décor
- Classement : décor (aucun poste numéroté au plan du SHOM, petites embarcations sur la BD ORTHO). Correction : les deux bassins entrent (18 120 m² d'eau, 29 870 m² de terre, une vingtaine de sommets) ; la limite ferme le passage sous le quai Lamblardie, vers le Commerce (13,8 m), où le niveau saute de 2,7 m au LiDAR HD.
- Variantes écartées : le Commerce en plus (+5,5 ha d'eau, un autre plan d'eau, `plans_eau` à créer) ; l'anse seule, qui coupe de l'eau libre sous un pont, sans aucune porte dans les sources.
- Le maître gagne : les quais (OSM n'a aucun `man_made=quay` ici : trait du squelette à classer), 3 pontons ou postes OSM, 2 ponts routiers. Fond : la carte n'a que sa teinte 0–5 m ; le MNT hors contour porte la surface de l'eau du LiDAR, pas un fond. Fond à plat à 2,0 m sous le ZH (ESTIME, par analogie avec la mention de Paul Vatine). Régime : marée. Relief : la boîte du LiDAR couvre.
## Amas 2, le_havre : tête Ouest du sas de la Citadelle (décor, ETDEL 14/11/2026)
- La limite passe sur la porte Ouest (OSM way/1300045595). Elle devient la limite commune avec port_2000, qui prend la chambre (amas 4). Ajout : 329 m² d'eau et 672 m² de terre (bajoyers).
- Variantes écartées : ajouter l'eau seule (limite sur les bajoyers, le cas de l'amas 5) ; chambre laissée à la base (marche de 10 m à chaque porte).
## Amas 3, port_2000 : bassin fluvial Ouest, « Garage » du plan (OSM way/163067876), décor par défaut
- Cul-de-sac fermé à l'Est par une chaussée sur remblai (BD ORTHO 20 cm), même niveau que l'Eure. Ajout : 21 003 m² d'eau et 37 306 m² de terre. Quais de Seine, de la Marne, de l'Escault, de la Meuse (plan) ; aucun objet OSM. Fond : teinte seule, 2,0 m ESTIME.
- Variante écartée : laisser le bassin à la base, avec une marche de 11,5 m sur ses 66 m d'entrée (règle 1).
## Amas 4, port_2000 : Vauban, Barre, Citadelle et chambre du sas (décor, ETDEL 14/11/2026)
- La chaîne est ouverte d'un bout à l'autre et forme un seul plan d'eau. Elle se ferme sur la porte Ouest du sas et sur le bateau-porte de la forme n° 3 (porte fermée en tout temps, règle des formes 4 à 6). Ajout : 141 309 m² d'eau et 128 314 m² de terre, environ 66 sommets.
- Variante écartée : Vauban seul (7,8 ha), qui laisse ouvert le passage Vauban–Barre de 12 m ; aucun ouvrage ne ferme le passage sous le pont.
- Le maître gagne : quais, 9 pontons ou postes OSM (Vauban), la passerelle Hubert Raoul Duval et les ponts des passages. `[[plans_eau]]` : la zone, qui s'arrête à y = 472 200, est portée à environ 472 450. Fond : teinte seule, 2,0 m ESTIME.
- Sources qui manquent : `[relief].boite` s'arrête à y = 472 150, d'où une extension du LiDAR HD jusqu'à environ 472 450. La carte port_2000_1m s'arrête à y = 472 300 : vues RasterMarine à prendre au Nord, ou la carte le_havre_1m en `secours` (x ≤ 606 100).
## Amas 5, port_2000 : formes n° 4 à 6, inchangé
- La limite reste sur les bateaux-portes (porte fermée, ETDEL 14/11/2026) : la marche est celle d'un ouvrage réel.
## Amas 6, port_2000 : bassin Paul Vatine (décor, ETDEL 14/11/2026)
- Cul-de-sac fermé par la terre. Ajout : 46 372 m² d'eau et 49 725 m² de terre. Gains : quais des Antilles et de la Réunion (plan), passerelle mobile Daniel Colliard, pont du pertuis, aucun ponton. Fond : mention « 2,0m » du plan, à plat (source).
## Effets communs
- Surfaces : le_havre +4,9 ha, port_2000 +42,4 ha, aucun recouvrement entre les deux.
- Cellules : la M_COVR des deux maîtres change, donc XX5LEHAV, XX4LHAPP, XX5P2000 et XX4P2APP passent de l'édition 3 à l'édition 4 (LNDARE, SLCONS ou COALNE, DEPARE, DRGARE, PONTON, BRIDGE). Les gels 1 et 2 se rouvrent localement.
- Tuiles : 15/16393 à 16396 × 11184 et 11185, toutes déjà à la fiche du monde, plus leurs parents de niveaux 13, 11 et 9 à régénérer.
- Marche restante. Mesure : côtés de mailles de 5 m au niveau 15, F5 contre la base bilinéaire, sans toile, dans la boîte 604 300–606 400 / 471 250–472 550. Elle n'est pas celle de la recette : 70 côtés aux bouches contre 39.
  - Plus de 3 m : 54 avant, 14 après, tous sur des fermetures : 8 aux formes 4 à 6, 3 à la forme n° 3, 2 au passage Roy–Commerce, 1 artefact à la porte Ouest.
  - Plus de 1 m : 121 avant, 136 après. La hausse vient de la terre contre la terre (48 avant, 105 après, de 1,0 à 1,6 m), RGE ALTI de la base contre le LiDAR au bout des bandes ; à réduire par le choix des sommets.
## Ce qui revient à ETDEL
- Faire entrer Vauban et la Citadelle défait « plaisance exclue » et « Eure arrêtée au pont » (14/11/2026).
- Fond à 2,0 m ESTIME des bassins sans mention.
- Classement de l'anse Notre-Dame, du Roy et du Garage (décor par défaut).
- Vues RasterMarine au Nord de y = 472 300. L'extension du LiDAR HD relève de son accord permanent.
- Barrière invisible : aucun outil ne la porte (rien au gabarit ni au contrat du monde). Le gabarit relève de `monde_s57` ; sa livraison au moteur, de l'agent principal. D'ici là, le décor reste navigable à 2 m.
## Douteux
- L'ouvrage du passage Roy–Commerce n'est pas identifié (seul le saut de niveau le prouve). L'écart de 1,25 m entre l'anse Notre-Dame et le Roy vient peut-être de l'heure des passes LiDAR. Le Garage pourrait être de commerce (barges de plus de 50 m).
## Références
Documents utilisés : `docs/30_monde.md` (§ 7.5.2, 7.6, 7.12.1), journal `monde_pyramide_39_cotes.md`, `config/zones/{le_havre,port_2000}.toml`, `config/monde.toml`, OSM `baie_de_seine_overpass.json`, plans du SHOM à 1 m, LiDAR HD et BD ORTHO de l'IGN. Documents utiles : `docs/00_cadre.md` § 4.7, `outils/monde_s57/releve_carte.py` (teintes).
