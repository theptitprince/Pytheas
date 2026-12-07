<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_terre (agent monde_s57) -->
# Seine aval, étape 7 (terre) : proposable au gel 4 (agent monde_s57, 27/11/2026)
Copie `chantiers\seine_aval` (9e334a9), rien commité, aucun repère. Modifiés : `config/zones/seine_aval.toml`, `maitres/seine_aval/maitre.gpkg`, `outils/monde_s57/bati.py` (+3/−1), `terre.py` (+3/−2), `sources/registre.csv` (1 ligne neuve, 1 refaite), `build/`. Journaux `build/journaux/seine_aval/t*` (S-57) et `c*` (3D) ; scripts : scratchpad `seine_aval_terre\`.
**Sources** (rectangle 631–638 / 468–473 km)
- BD TOPO (03/11/2026) sur 100 % : 3 624 bâtiments, 1 178 réservoirs, 125 constructions ponctuelles. Matériaux des fichiers fonciers par la BD TOPO (1 171 renseignés), rien d'autre à prendre.
- **Téléchargé** `ign_lidar_hd_seine_aval_bati` : LiDAR HD à 1 m, 2 boîtes, 8 fichiers, 316 Mo, 0 % sans donnée (`[relief].bati`, `[sources].relief_bati`). La boîte du maître ne couvrait que 2 668 bâtiments et 1 031 réservoirs.
- **Téléchargé** 19 dalles BD ORTHO à 20 cm sous les 97 grands réservoirs hors du couloir (`ortho_20cm_dalles`, jeu `ign_bd_ortho_seine_aval_pj`, 22 dalles, 13 Mo). L'ortho à 20 cm couvrait 49 % du rectangle ; celle à 1 m, 100 %. Fenêtres LiDAR à 0,5 m : déjà là.
**Outils** (deux arrêts propres à ce fleuve)
- `bati.py` : la borne « aucun bâtiment plus haut que le plus haut amer » tombait (coteau à 51 m NM, silos de 54 m, vigie à 37,57 m). Borne prise à `[terre.bati].plafond` quand la fiche en a une : 69,33 m, plus haute maille du MNS.
- `terre.py` : le contrôle final exigeait le repère `<zone>-gel-2`. Il lit `[gels].repere_2` (34749b3) et passe `--repere` à `navigation`.
- **Preuve** (copies `build/preuve_terre/{ancien,nouveau}`, `terre --ecraser`) : mêmes SHA-256 sur maître, MNT, inventaire et aperçus ; journaux égaux aux chemins près. Maître antifer a64fe5ab (49 fichiers), le_havre 96b04185 (46), port_2000 f6fe0cbc (55), seine_estuaire de387c18 (45). Seine aval : l'ancien outil s'arrête à la borne, le nouveau passe.
**Amers**
- RPJ-LNDMRK-0002, vigie à radar de Saint-Jean-de-Folleville (SHOM FR000012470700001, CATLMK 17), admise à 11 m hors du contour, avec RPJ-RADSTA-0001 en esclave. Sommet 40,73 m NM au MNS à 0,5 m (HEIGHT 37,57), sol 4,28. Modèle `vigie_lillebonne`, sa fiche à 2,8 m.
- Mât de Tancarville (FR100012472600001) non admis : à son point, eau et vase à la BD ORTHO, rien au LiDAR (précédent de Saint-Jouin). Entré à la première passe : RPJ-LNDMRK-0001 et RPJ-SISTAT-0001 restent retirés dans `ids`.
- Pylône de Radicatel (classe PYLONS) et 3 SISTAW du contour non repris. Il faut `gabarit.py` (+1 table chacun) et `terre.py` (environ 10 lignes par classe, dont l'`id_support` d'un SISTAW esclave : ponton de S09, duc ou ouvrage).
- Aucun autre amer au SHOM ni sur la carte 7419. Torchères (97), cheminées (16) et clochers (3) de la BD TOPO listés.
**Bâti et cuves** : 3 562 bâtiments et 1 178 réservoirs entrés, 62 non (28 sans hauteur ; 18 trop élancés, seuil 3,0 ; 16 au sol).
- Faîtages : 52 baissés ; 6 montés, plus 1 non monté (sous les arbres) ; 28 cuves relevées à la robe ; 192 hauteurs prises au MNS.
- MNS aveugle (44) : 27 debout, 1 bas, 16 au sol, dont 9 douteux, mis au sol parce que leur médiane MNS est au sol.
- Murs : 2 121 de la BD TOPO, 113 des voisins, 2 506 par défaut.
- Cuves de 314 m² et plus (196) : 73 flottantes au MNS, 74 cônes, 49 plates. Parmi les plates, la BD ORTHO montre 5 flottantes pleines et 5 bassins ouverts.
- Quillebeuf tient entier dans le rectangle (0 bâtiment hors) : pas d'`urbanisme`.
**Port** : aucune grue ni pont sur l'eau du contour.
**Contrôles du gel 4** (`t5`, `t9`)
- Amer à 0,00 m de sa source, sommet égal au mesuré, aucun feu porté. Inventaire `build/rapports/seine_aval_amers.md`, vue `terre_vigie.png`.
- S-57 en deux passes, mêmes octets, dérivés compris : maître 0a81234d, MNT bdc77e5c (gel 2 intact), XX5RADPJ 768b70d1 (BUISGL 94, SILTNK 20, LNDMRK 1, RADSTA 1), XX4RPAPP 56019994, CATALOG b0194679. `releve_carte --cellule` passe.
- Écarts aux gels 1 à 3, liste complète : RPJ-LNDMRK-0002 ajouté (admis), OBJNAM de RPJ-SLCONS-0115 et 0125 (déjà admis). Sinon, que des ajouts face à 9e334a9.
**3D**
- Copie de travail : `monde` s'arrête, `vigie_lillebonne` absent de la banque, et son `build/monde` est à demi réécrit. Il faut `python -m outils.monde_3d.banque_remarquables --zone seine_aval` (monde_3d, écrit `banque/`).
- Dans la copie jetable `build/copie_3d` (même maître), après ce lancement :
  `monde` en deux passes (mêmes SHA-256 sur 1 610 fichiers) et `--controle` passent ; bâti : 4 531 construits, 162 sous 5 m², 47 hors des tuiles écrites (13/4109/2796, hors de la zone).
- Vues `build/apercus/seine_aval/terre_3d/terre_{cuves_pj,quillebeuf,radicatel}.png`, regardées : cuves lisibles ; Quillebeuf lisible, mais en immeubles génériques ; à Radicatel, le silo RPJ-SILTNK-1082 domine : 67,6 m NM à la BD TOPO, 68,0 au centile 95 du MNS sur son cœur (la mesure de 58,3 d'abord donnée ne couvrait pas toute l'emprise : juste).
**Faux, douteux, non vérifié**
- 201 réservoirs ont un faîtage de la BD TOPO à plus de 3 m au-dessus du MNS : la règle n'abaisse aucun réservoir.
- 9 structures « debout » gardent leur hauteur de la BD TOPO sans mesure (jusqu'à 46 m NM).
- OpenCPN et Phileas non ouverts.
- `build/preuve_terre` et `build/copie_3d` (2,2 Go) restent, jetables.
**ETDEL tranche** : les 9 douteux (au sol plutôt que bas ; dont un chantier de 904 m²), le mât de Tancarville, PYLONS et SISTAW et la règle des réservoirs trop hauts.
**À porter dans `docs/30_monde.md` § 7.8.1** : `[terre.bati].plafond`, `[gels].repere_2`, `[relief].bati` en boîtes Sud et Nord, « bas » à médiane nulle = « au sol », règle manquante du réservoir sous le MNS.
**Non fait** : commit, repère, `banque/`, `build/monde` de la copie de travail.
**Références** — Utilisés : la tâche ; `monde_voies_regles.md` ; `docs/30_monde.md` § 7.5.2, 7.6.4, 7.6.5, 7.8.1, 7.8.4, 7.9 ; journaux `monde_seine_terre`, `monde_antifer_terre`, `monde_seine_aval_*` ; SHOM Balisage maritime et carte 7419 ; IGN BD TOPO, LiDAR HD, BD ORTHO ; OSM ; bibliothèque 3D d'ETDEL. Utiles : OHI S-57 éd. 3.1, App. B.1.
