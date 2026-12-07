<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_quais_inventaire (agent monde_s57) -->
# Seine : inventaire des quais et postes, classement niveau 15 / niveau 13 (17/11/2026)

Lecture seule : rien écrit hors du scratchpad `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\seine_quais\` (`quais.json`, `tuiles_15.json`, scripts `extrait.py`, `cand.py`, `shom.py`, `construire.py`, plans `plan_*.png`). Sources : OSM Geofabrik du 02/11/2026, SHOM Balisage maritime, Informations portuaires et Réglementation navigation (jeux ouverts du disque) ; `pyramide.tuiles_du_contour`. PK interpolé sur les bornes « km N » du SHOM (DISMAR, depuis le pont Marie) : il retombe sur le bac de Quillebeuf (331,7) et le pont de Tancarville (338,2) de HAROPA. Abscisse : km de l'axe OSM depuis Honfleur ; rive d'après l'axe (aval vers amont).

**Cartes d'ETDEL (MBTiles) : rien lu.** Le fleuve n'y est qu'à Honfleur (0 à 2 km, toutes échelles) ; de 9 à 15 km une tuile du zoom 12 ne montre que le bord du chenal de Rouen ; ailleurs les tuiles sont vides. Aucune mention « lu sur la carte ». Le « Quai de Radicatel » et la « Zone d'évitage » qu'ETDEL voit viennent de la 7419 (Esri France), absente du disque.

## 1. Inventaire, d'aval en amont (positions WGS84 en degrés et minutes décimales ; Lambert dans `quais.json`)
Entre la tête des digues et Honfleur : aucun poste (digue basse du Nord OSM 221964559, digue du Ratier 137003262). Port 2000 (Quai du Havre, Terminal de France, postes 11 et 12, évitage RESARE FR000010162600003) et Honfleur (hors zone) tombent dans les 89 tuiles déjà prévues (vérifié point par point).

| Id | Site | Rive | PK | Position | Long. m | Nature (source) | Classement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S01 | Ex-appontement Miroline | G | 353,4 | 49°25,716' N 0°15,979' E | 55 | inactif, friche depuis 2012 (OSM 553299425, 1250009435) | 13 suffit |
| S02 | Appontements granulat : 3 appontements, 6 ducs-d'Albe | G | 352,1 à 352,4 | 49°25,753' N 0°16,983' E | 328 | commerce, nom sur le feu OSM 13997806464 ; SHOM MORFAC | **15** |
| S03 | Appontement de Fatouville | G | 349,7 à 349,9 | 49°25,902' N 0°18,951' E | 138 | commerce, produit non trouvé ; OSM 13997806463, SHOM 2 ducs-d'Albe | **15** |
| S04 | Le Hode : ancien bac, cale | G et D | 346 | 49°26,602' N 0°21,929' E | — | bac désaffecté (OSM 9483755235, 7859320014) | 13 suffit |
| S05 | Tancarville : 22 ducs-d'Albe d'attente, entrée des sas | D | 337,7 à 339,0 | 49°28,439' N 0°27,410' E | 1 183 avec les sas | SHOM MORFAC ; OSM 13547875, 82884771 | **15** |
| S06 | Quai de Radicatel (terminal Roll) | D | 335,6 à 336,3 | 49°29,194' N 0°29,127' E | 803 | OSM 777166459, 764623541 ; SHOM BCNLAT 7600126-128, 7600677 | **15** |
| S07 | Radicatel, 8 ducs-d'Albe | D | 334,4 à 334,8 | 49°29,243' N 0°30,335' E | 425 | SHOM MORFAC (numald 7600704-707) | **15** |
| S08 | Quillebeuf amont : appontement 45 m, 2 ducs-d'Albe | D | 332,4 | 49°28,619' N 0°31,791' E | 88 | inconnu, installations pétrolières voisines (OSM 686457288) | à trancher |
| S09 | Bac de Quillebeuf | G et D | 331,7 à 331,9 | 49°28,271' N 0°31,992' E | 475 | ligne OSM 501020973, 10 min, 3,5 t | 13 suffit |
| S10 | Port-Jérôme, poste PJ2M | D | 331,3 à 331,7 | 49°28,182' N 0°32,307' E | 434 | OSM 13743772452, 135913530 ; 6 ducs-d'Albe | **15** |
| S11 | PJ : appontement 172 m, 5 ducs-d'Albe | D | 331,0 à 331,3 | 49°28,084' N 0°32,413' E | 309 | OSM 776973293 ; nom non trouvé | **15** |
| S12 | PJ : appontement 147 m | D | 330,8 à 330,9 | 49°27,931' N 0°32,595' E | 148 | OSM 776976002 ; nom non trouvé | **15** |
| S13 | PJ : poste PJ 40 | D | 330,5 à 330,6 | 49°27,807' N 0°32,752' E | 79 | OSM 1248868066 (open_face_wharf), 2 ducs-d'Albe | **15** |
| S14 | PJ : 7 ducs-d'Albe, 2 appontements | D | 329,9 à 330,4 | 49°27,617' N 0°32,972' E | 438 | OSM 776976005, 776976008 ; SHOM MORFAC | **15** |
| S15 | Zone d'évitage de Port-Jérôme | G et D | 329,4 à 330,4 | 49°27,470' N 0°32,955' E | 999 | SHOM RESARE FR000017491500001 (CATREA 25, 28 ha) | **15** |
| S16 | Aizier : cale, quais romains | G | 323,5 à 324,4 | 49°25,616' N 0°36,604' E | — | cale, site archéologique | 13 suffit |
| S17 | Heurteauville : un duc-d'Albe | G | 314,9 | 49°29,908' N 0°40,270' E | 0 | SHOM MORFAC FR000021779300003, rien d'autre | 13 suffit |
| S18 | PK 313 : 2 ducs-d'Albe, un pieu | D | 313,2 | 49°30,857' N 0°40,626' E | 20 | SHOM MORFAC, PILPNT ; sans nom | à trancher |
| S19 | Caudebec : 5 pontons flottants, quai de ville, poste de pilotes | D | 309,6 à 310,7 | 49°31,434' N 0°43,587' E | 1 172 | plaisance et escale (OSM, SHOM PILBOP) ; pas de géométrie du quai | à trancher |
| S20 | Brotonne amont : appontement 40 m, 2 grues | D | 307,6 à 307,9 | 49°31,211' N 0°45,173' E | 331 | OSM 801541912 (à 48,83 km), grues à 49,1 km | à trancher |

Profondeur entretenue : **non trouvée pour aucun poste**. Seuls chiffres : 6,3 m = DRVAL1 du polygone SHOM « Chenal d'accès à Rouen (balisé) » (FAIRWY FR000050120100003, de la tête des digues au PK 330), qui est sans doute le chiffre qu'ETDEL lit à Radicatel, mais c'est celui du chenal ; extension du quai de Radicatel à -10,60 ou -11,10 m CMH (HAROPA, journal `monde_seine`, non revérifié).

## 2. Classement
- **Niveau 15 (11 sites)** : S02, S03, S05, S06, S07, S10 à S15 : ouvrage d'accostage de commerce (ducs-d'Albe actifs au balisage SHOM, appontements OSM, postes nommés) accessible à un navire de 50 m ; S15 pour le plan d'évitage devant les postes.
- **Niveau 13 suffit (6)** : S01 (friche), S04, S16 (cales, bac désaffecté), S09 (bac), S17 (un duc-d'Albe isolé) ; Honfleur et Port 2000 sont déjà au 15.
- **À trancher (4)** : S08, S18, S19, S20, activité non confirmée ou limite d'emprise. Les défauts sont aux questions.

## 3. Tuiles de niveau 15 (`tuiles_15.json`)
Pour chaque site : ouvrage plus 25 m, toute la largeur du fleuve (polygone d'eau OSM), de 300 m en amont à 300 m en aval, par `tuiles_du_contour(·, 15)`.
- Par site : S02 4, S03 4, S05 6, S06 6, S07 4, S10 4, S11 4, S12 4, S13 2, S14 4, S15 4 : somme 46, **29 tuiles distinctes** (recouvrements entre voisins).
- Groupes : granulat (x 16409-16410, y 11192-11193), Fatouville (16412-16413, 11192-11193), Tancarville (16425-16427, 11186-11188), Radicatel (16427-16430, 11185-11186 : 8 tuiles, dont une partagée avec Tancarville), Port-Jérôme (16432-16434, 11187-11190 : 8 tuiles).
- **Nouvelles face aux 89 : 29 sur 29** (la plus proche, Honfleur, est à x 16407). Si les 4 « à trancher » vont au 15 : 13 de plus (42 au total) ; les sites « 13 suffit » en demanderaient 17 de plus, inutiles.
- Chaque îlot de 15 reste entouré de 13 (le fleuve est tenu au 13 : règle 2 tenue, non recalculée en détail).

## 4. Douteux, non trouvé
- Aucune source du disque ne donne : longueur des postes (hors dimensions OSM), profondeur, nom des postes de Port-Jérôme (P1, P3, P30 du journal non rattachés à S10 à S14), nature de S03, S08, S18.
- Les ducs-d'Albe viennent du balisage SHOM (position à 3 ou 5 m) : leur présence ne dit pas qu'ils servent. Longueur d'un appontement dessiné en contour fermé (S10) : grand côté du rectangle minimal.
- S06 et S07 : même longueur que « le quai de 420 m » de HAROPA pour S07 (8 ducs-d'Albe), mais le terminal Roll et les feux de quai sont à S06 : on ne sait pas lequel porte la mention « Quai de Radicatel » de la carte.
- Le canal du Havre à Tancarville et ses sas restent hors zone (limite à leur porte) ; l'OSM ne donne pas de quai de ville à Caudebec.

## Questions pour ETDEL (défaut entre parenthèses)
1. « Quai de Radicatel » : S06, S07 ou les deux ? (Les deux au 15 : 8 tuiles.)
2. S08 au 15 ? (Oui, +3 tuiles.) S18, S19, S20 au 15 ? (Non : niveau 13 ; S20 reste hors emprise.)
3. Estacade de Tancarville, granulat et Fatouville encore en service ? (Oui, au 15.)
4. Noms et profondeurs des postes de Port-Jérôme : cotes à donner par ETDEL, qui priment ? (Aucune cote : fonds de la carte du SHOM, § 7.4.2.)

## Références
### Documents utilisés
- `.claude/taches/monde_seine_quais_inventaire.md`, `.claude/agents/monde_s57.md`, `CLAUDE.md`, `docs/30_monde.md` (§ 7.4.1, 7.4.2, 7.5.2), journaux `monde_seine.md` et `monde_pyramide_pas.md`.
- Données : OSM Geofabrik Haute- et Basse-Normandie (02/11/2026) ; SHOM Balisage maritime (MORFAC, PILPNT, BCNLAT, LIGHTS), Informations portuaires (PILBOP, BERTHS), Réglementation navigation (FAIRWY, RESARE, DISMAR) ; cartes SHOM d'ETDEL 03 et 04 (MBTiles, rien lu) ; `outils/monde_3d/pyramide.py`.
### Documents utiles
- Carte SHOM 7419, HAROPA Port de Rouen (postes, profondeurs, bacs), NGA Pub 191 (Seine).
