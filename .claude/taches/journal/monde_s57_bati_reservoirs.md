<!-- ETDEL © 2026 — journal monde_s57_bati_reservoirs (agent monde_s57) -->
# Faîtage au MNS pour les réservoirs (question 73) : code fait, ARRÊT à la regénération de Port 2000, rien commité
- **Changement** (non commité, `chantier/reservoirs`) : `outils/monde_s57/bati.py:479-483` — `mesure` ne s'écarte plus les réservoirs ; `haut` ne vaut que pour `BATIMENT` ; docstring l. 64-65 mise à jour (citation ETDEL 27/11/2026, question 73). Règle de la robe inchangée. Pas de fichier d'essais du bâti existant : aucun essai écrit, la vérification est la regénération.
- **Regénération** (`terre <zone> --ecraser`, dérivés de `base*` copiés de `fusion_seine\build` en lecture : mêmes maîtres base, md5 égaux) ; comparaison couche par couche, ancien vs nouveau :
| réservoir | HEIGHT avant → après | faîtage m NM après |
|---|---|---|
| LHV-SILTNK-0079 (le_havre) | 15,16 → 10,65 | 13,80 (robe) |
| PDM-SILTNK-0019 | 15,66 → 14,35 | 17,50 (robe) |
| PDM-SILTNK-0137 | 10,06 → 4,20 | 7,35 (p95, MNS) |
| PDM-SILTNK-0178 | 12,66 → 11,67 | 14,82 (robe) |
- **le_havre** : seul 0079 change (HEIGHT, x3d_hauteur, SORIND, ecart, ecart_motif). MNT inchangé. **antifer** : aucun écart (ses 9 SILTNK ont une hauteur de la fiche, `donne` : la mesure ne s'y applique pas ; les « cinq cuves » de l'étude ne sont pas de ce maître). **seine_estuaire** : aucun écart.
- **ARRÊT, deux écarts hors liste, port_2000** : (1) **PDM-BUISGL-15002 (HEIGHT 7,73, hauteur ESTIME MNS) sort du maître** : BUISGL_A 16 033 → 16 032 ; cause probable, non rejouée : la règle d'élancement (l. 569 et suivantes) compte les réservoirs dans l'îlot ; un réservoir abaissé (0137 à 7,35 m NM) en sort, l'îlot rétrécit, l'élancement du bâtiment passe le seuil. (2) **PDM-SILTNK-0100** : HEIGHT inchangé (robe 24,48), mais `ecart_motif` change (« avant » : égout 14,82 / faîtage 22,21 → 6,95 / 6,95 m NM), car l'abaissement au p95 précède la robe.
- **Deux passes** : non faites (arrêt) ; les maîtres de la copie sont rétablis au commit 9896e34 (`git checkout -- maitres`). Seul `bati.py` reste modifié. Sorties du jeu de nouveaux maîtres (une passe) : scratchpad `pass1\` (le_havre, antifer, port_2000.gpkg).
- **Commit** : aucun. **Non vérifié** : cause de la perte de 15002 ; deux passes aux mêmes octets ; fin des `terre` (échec en aval sans conséquence sur le maître : `apercus` exige `build\apercus\<zone>\ortho.vrt`, absent de la copie) ; gels 4.

Références : tâche monde_s57_bati_reservoirs ; journal monde_bati_reservoirs ; docs/30_monde.md question 73 ; outils/monde_s57/bati.py.

## Suite (demande du coordinateur)
1. **15002 : cause, sans lien avec le changement.** `dessiner` à 9896e34 (HEAD, `bati.py` d'origine) l'écarte déjà (BUISGL 16 032) ; le maître commité est antérieur à la règle. Règle : élancement, `bati.py:555` (seuil 3,0 de la fiche), îlot l. 548-552 : MNS 9,46 m au-dessus du sol, aire propre 2,5 m², îlot 2,5 m² (seul voisin, BATIMENT…159106, égout 7,56 contre 11,46 : hors ETAGE), élancement 5,96. Aucun réservoir dans l'îlot, avant comme après ; mêmes valeurs avec et sans mon changement.
2. **0137 n'y est pour rien.** L'écart 15002 est un effet de la fraîcheur du maître, non de l'abaissement. **0100** : conséquence directe, règles existantes telles quelles : faîtage BD TOPO 22,21 > p95 + 3 m, abaissé à 6,95, puis la robe le relève à 24,48 ; HEIGHT 21,33 inchangé, seul le « avant » du motif change (14,82/22,21 → 6,95/6,95). Aucun réservoir compté à tort. Rien d'autre changé.
3. **Pas de commit, pas d'essai** ; maîtres rétablis à 9896e34. Constat : la chaîne lancée en fond avait déjà fini ses deux passes : les quatre maîtres (le_havre, port_2000, antifer, seine_estuaire) sortent aux mêmes octets d'une passe à l'autre (md5 de `maitre.gpkg` et `mnt_maitre.tif` égaux) ; seine_estuaire : aucun écart à l'ancien.
4. **`ortho.vrt`** : l'échec existe aussi à 9896e34 (`navigation.py:711`, fichier inchangé) ; `build\apercus\<zone>\ortho.vrt` manque dans cette copie (build retiré), il existe dans `fusion_seine\build`.

## Commit
chantier/reservoirs : 0b5d515 ; bati.py et les maîtres le_havre et port_2000 ; antifer et seine_estuaire non pris (contenu inchangé). GPKG : octets différents d une passe à l autre (4 passes le_havre, 2 port_2000), contenu identique couche par couche. Écarts 15002 et 0100 admis par le coordinateur.

## Octets du GPKG d'une passe à l'autre (demande du coordinateur)
1. **Ce qui diffère** : ni le contenu (toutes les tables, `gpkg_contents.last_change` compris, égales), ni la date : l'en-tête SQLite (compteur de modifications, octets 24-27 et 92-95) et la disposition des pages (3 248 pages sur 3 752, page libre). Tous les écrivains de `terre` et de `bati` passent par `navigation.ecrire` (l. 512), déjà sous `gabarit.date_fixe()` ; aucun n'y échappe.
2. **Pourquoi** : `terre --ecraser` réécrit les tables dans le fichier existant ; le résultat dépend du fichier de départ. Mesuré : même départ, mêmes octets (deux `ecrire` sur deux copies : 90afbb2f ; terre depuis 9896e34 : d266376b à chaque fois) ; passes enchaînées, d266376b → 66463026 → c6990810, jamais de point fixe (`ecrire` seul : 90afbb2f, b3c26fef, 2058c41d).
3. **Ma mesure précédente était fausse** pour le_havre : « mêmes md5 sur deux passes » comparait en fait deux fichiers issus du même départ, non une passe sur la sortie de l'autre ; je n'ai pas su expliquer l'égalité relevée alors, et je ne la retrouve pas.
4. **Pas la date : rien corrigé.** Pour des octets reproductibles, il faut refaire le maître à partir du même départ (comme `gabarit.creer`, qui supprime le fichier) ou le reconstruire à neuf à la fin de `terre` : décision au coordinateur.

## GPKG refait à neuf (choix du coordinateur)
1. `navigation.refaire_a_neuf` (navigation.py, après `ecrire`), appelée par `terre.py` une fois bâti écrit. `VACUUM INTO` seul ne suffit pas : l'en-tête sort fixe (compteur 1, `application_id` GPKG) mais le cookie de schéma suit celui du fichier de départ (+1) et les lignes des tables du système gardent l'ordre des réécritures ; la fonction les remet dans l'ordre de leur clé et fixe le cookie (PRAGMA schema_version = 1, compteur final 2).
2. Preuve : le_havre e91157e7… et port_2000 3b5fa8d4… aux trois passes enchaînées depuis le fichier de 0b5d515 ; contenu égal couche par couche à 0b5d515 ; MNT inchangés. L'ordre des tables de `sqlite_master` n'est pas normalisé : acquis ici parce que `terre` réécrit toujours les mêmes tables dans le même ordre.
3. Autres écrivains qui réécrivent un fichier existant de la même manière (grep, non touchés) : `fonds.py:531-556` (`ecrire_dragues`, DELETE puis `ajouter`), `releve_carte.py:258-269` (DELETE puis `ajouter`, `ecrire`), `squelette.py:575` (par `navigation.ecrire`). `gabarit.creer` (base_terre, squelette.py:618, maitre_essai) supprime le fichier : sans ce défaut. `derives.py:444` écrit des sorties neuves.
