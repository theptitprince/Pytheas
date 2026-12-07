<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_gel4 (agent monde_s57) -->
# Seine aval, gel 4 : étape 7 rejouée, 3D refaite dans une copie, proposition prête (agent monde_s57, 28/11/2026)
Copie `chantiers\seine_aval` (e8dcf83), rien commité ni repéré. `git status` : fiche et `maitres/seine_aval/maitre.gpkg` seuls. Journaux `build/journaux/seine_aval/g*` ; scripts : scratchpad `seine_aval_gel4\`.
**Fiche** : `[gels].repere_3` 9e334a9 → cfd88ce (commentaire mis à jour). Les six lignes de `[gels.admis]` des pieux et leur commentaire sont retirées : `terre` passe sans elles. `[vues_3d]` : ajout de `terre_vigie`, `terre_pylone`, `terre_coffre_0029` et `terre_reservoirs`, œil sur un sommet de `[profils].chenal_axe`. Aucune autre clé ne change.
**Réservoirs** (face à cf0c3ba) ; HEIGHT avant → après, en m :
- 19 abaissés : SILTNK-0003 16,95 → 13,39 ; 0108 6,05 → 2,87 ; 0251 15,55 → 3,82 ; 0276 9,15 → 2,67 ; 0278 18,15 → 14,87 ; 0286 13,05 → 3,88 ; 0426 8,35 → 3,00 ; 0512 13,85 → 6,04 ; 0544 10,45 → 3,31 ; 0684 6,25 → 2,96 ; 0738 14,35 → 13,68 ; 0741 12,55 → 8,92 ; 0767 11,85 → 3,02 ; 0800 7,25 → 6,92 ; 0801 11,25 → 10,33 ; 1124 20,05 → 15,23 ; 1129 19,85 → 15,22 ; 1133 19,55 → 15,29 ; 1134 19,75 → 14,99.
- 0642 : 14,45 → 14,73, toit flottant remonté à sa robe (égout 7,51 → 17,89 m NM). Pour 0798 et 0870, seul le texte d'`ecart_motif` change.
- **Faux, dans `bati.py`, non corrigé** : le motif de 0798 et de 0642 donne pour « BD TOPO » la valeur abaissée au MNS (0798 : 11,51 / 12,71 avant, 5,63 / 5,63 après, HEIGHT inchangée).
- Aucun autre écart à cf0c3ba : comparaison table par table, `SILTNK_A` seule diffère.
**Empreintes des deux passes**, mêmes octets sauf le maître :
- MNT bdc77e5c (celui du gel 2) ; dérivés 4c4a5304 / 2b3fe056 ; XX5RADPJ 11289bc1, XX4RPAPP 664286a2, CATALOG 555cf5ca : les mêmes qu'à cf0c3ba (les cuves changées sont hors du patch exporté).
- Maître 6e3d47ed puis ec274580 : même contenu, table par table. Les six étapes passent (code 0) dans les deux passes, `releve_carte --cellule` compris.
**Gels** :
- Gels 1 et 2 : seuls écarts sur leurs tables, OBJNAM de SLCONS-0115 et 0125 (déjà admis). Squelette et fonds sont inchangés face à 34749b3, MNT compris ; le reste n'est qu'ajouts des étages suivants.
- Gel 3 (cfd88ce) : navigation inchangée, 18 tables. S'y ajoutent LNDMRK-0003 et sa ligne `ids` (amer de l'étape 7, admis par `terre`) et les 22 SILTNK ci-dessus.
**3D**
- Dans la copie de travail, `grilles` s'arrête à `outils/monde_3d/grilles.py:146` : « MNT de base_beachy_head différent de l'empreinte de sa fiche ». La fusion a apporté les fiches de base_beachy_head (f39be0b4), base_flandre (3cceaeda), base_hastings (ff3d9693) et base_wight (02246197), mais pas leurs MNT, qui ne sont pas versionnés ; les dérivés de la base sont eux aussi d'avant la fusion.
- Le changement le plus court serait de recopier ces 4 MNT et les dérivés `build/derives/base*` depuis `chantiers\reservoirs`, mais c'est hors de mon périmètre : non fait. `build/monde` de la copie de travail est resté celui d'hier (vérifié, mêmes SHA-256).
- Faite dans la copie jetable `build/copie_3d` (outils, fiches et maîtres de la copie, avec ces 4 MNT et les dérivés de la base pris dans `reservoirs`). Résultats :
  - `grilles` : code 0, 232 / 62 / 88 / 21 tuiles, aucune maille sans source ;
  - `monde` sur les 25 tuiles du contour : passes 1 et 2 en code 0, mêmes SHA-256 sur 1 624 fichiers ;
  - changés face à hier : bâti de 16433/11187, 16433/11188, 16434/11188 et 13/4107-4108/2796 ; `ouvrages.glb` de 16428/11185 (pylône), 16432/11187 (coffre) et 16431/11186 (pieu 0039) ;
  - `--controle` : **code 1**, `monde.py:821`, tuile 11/1038/684 « sommet hors de la cote de la grille », 0,65 m. Elle est hors des tuiles refaites : sa grille est neuve (nouveaux MNT de base), son `terrain.glb` date d'hier. Les deux passes du contrôle donnent les mêmes SHA-256 (271 fichiers), l'index est conforme et le bâti seine_aval compte 4 531 bâtiments construits.
- Lu dans les `.glb` : coffre MORFAC-0029, pieu de 3 m de −10,59 à 4,35 m NM ; pylône LNDMRK-0003, fût carré de 2,4 m de 3,67 à 134,66 m NM ; vigie : modèle placé, pied à 4,17 m.
**Vues** `D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\apercus\seine_aval\gel4\terre_{cuves_pj,quillebeuf,radicatel,vigie,pylone,coffre_0029,reservoirs}.png`, regardées :
- Le pylône est faux d'aspect : fût blanc plein, qui se lit comme une cheminée.
- Le coffre est faux : un pieu blanc émergé au milieu de l'eau.
- Vigie lisible.
- Cuves lisibles ; dans la vue « réservoirs », on ne distingue pas les abaissées.
- Quillebeuf : immeubles génériques.
- Radicatel : le silo SILTNK-1082 (64 m) domine.
- Vue « vigie » : un bâtiment du bord de quai plonge dans l'eau à gauche, non vérifié.
**Proposition** (`D:\CLAUDE_CODE\_SIMU\captures\seine_aval\gel4\`) : `gel4_proposition.md` (6 points à trancher), `inventaire_amers.md`, et les 7 vues ci-dessus (aucune carte du SHOM).
**Pas fait, pas vérifié** : `--controle` non conforme ; 3D seulement dans `build/copie_3d` (à garder jusqu'à la reprise des MNT de base, ou à jeter) ; vues non regardées une à une, objet par objet ; « nan / nan » LiDAR du pylône à l'inventaire ; OpenCPN et Phileas non ouverts ; scratchpad `seine_aval_banque` gardé.
## Références
Utilisés : la tâche ; `docs/30_monde.md` § 7.8.1, 7.8.4 ; journaux `monde_seine_aval_terre`, `_pieux_pylone`, `_pylone`, `_banque` ; IGN BD TOPO, LiDAR HD ; SHOM Balisage maritime. Utiles : `config/monde.toml` ; journal du chantier `reservoirs`.

## Suite (28/11/2026, fe733c1, copie de travail)
- **S-57, deux passes** (`terre --ecraser`, `derives`, `exporteur`, `releve_carte --cellule`, tout en code 0 ; journaux `build/journaux/seine_aval/s1_*`, `s2_*`) : maître **df5edd4d** aux deux passes, mêmes octets ; contenu égal à 71219b9 table par table (aucun écart). Ses octets diffèrent de ceux commités (refait à neuf), d'où `M` au `git status`, seul fichier suivi modifié. MNT bdc77e5c, dérivés 4c4a5304 / 2b3fe056, XX5RADPJ 11289bc1, XX4RPAPP 664286a2, CATALOG 555cf5ca : les mêmes qu'au journal.
- **3D** : `grilles` code 0 (232 / 62 / 88 / 21 tuiles, aucune maille sans source). Tuiles à refaire trouvées en comparant les SHA-256 des `altitude.*` et `fonds_25.*` de `build/monde/tuiles` avant et après `grilles` : 16 grilles changées, toutes dues aux nouveaux MNT de base : 11/1016/688, 1016/689, 1017/688, 1017/689, 1019/688, 1024/687, 1025/687, 1025/688, 1026/687, 1027/686, 1038/684, 1039/684 ; 9/254/172, 256/171, 256/172, 259/171. Demandées avec les 25 du contour ; `monde` y ajoute 21 dépendantes (voisines, mères de 13), dont 13/4108/2797, que mon script avait écartée de la liste demandée (fin de ligne CR).
- `monde` passe 1 et passe 2 en code 0 (≈ 20 min chacune), mêmes SHA-256 sur 1 630 fichiers ; **`--controle` : code 0** (29 min). 59 fichiers changés face au `build/monde` d'avant : grilles et terrain des 16 tuiles ci-dessus (et 11/1027/687), bâti remarquables (11), ouvrages de 16428/11185, 16431/11186, 16432/11187, index. `build/copie_3d` supprimé après le contrôle.
- **Vues** : 7 `terre_*` rendues sur le monde de la copie de travail, recopiées dans `captures\seine_aval\gel4\`, regardées. Pylône : fût blanc mince de 130 m, se lit comme un mât, pas comme un treillis. Coffre 0029 : pieu blanc émergé, inchangé. Cuves, réservoirs, Radicatel (pieux du convoyeur, silo) et Quillebeuf : comme hier.
- **Bâtiment près de la vigie** : RPJ-BUISGL-3239 (IGN BATIMENT0000002215523596, béton/tuile, 152 m², hauteur 6,85 m). Il est posé à −1,99 m NM : `sol_source` (`monde.py`) prend l'`altitude_minimale_sol` de la BD TOPO (−1,40 m IGN69). Or son emprise déborde de LNDARE_A (22 %, jusqu'à 8,5 m) sur le perré SLCONS-0006 et l'eau. Le MNT du maître donne 4,0 m NM sous la partie à terre et −10,4 m sous la partie dans l'eau : le bâtiment est 5,9 m trop bas et ses murs plongent dans la Seine. C'est le seul bâtiment qui déborde en partie de LNDARE_A avec un écart de plus de 1,5 m. Changement le plus court, non fait (outil) : dans `sol_source`, ou dans `bati.py` pour les cotes, prendre le sol sur la partie de l'emprise dans LNDARE_A (médiane du MNT) quand l'emprise déborde du trait de côte ; ou découper l'emprise au trait de côte dans `bati.py`.
- **Proposition** : ajout d'un paragraphe « Défaut relevé », sur ce bâtiment, à corriger avant le gel. Aucun chiffre ni point à trancher changé. Le point 2 décrit toujours le pylône comme un fût plein « qui se lit comme une cheminée ». À cette distance, il se lit plutôt comme un mât mince ; je ne l'ai pas changé, le défaut d'aspect restant le même (pas de treillis).
- **Pas fait, pas vérifié** : correction de RPJ-BUISGL-3239 (outil, hors tâche) ; motif faux de SILTNK-0798 et 0642 (`bati.py`), toujours là ; vues non regardées objet par objet ; OpenCPN et Phileas non ouverts ; process `recette --monde` lancé à 14 h 40, pas par moi, laissé tel quel (dossier non identifié) ; rien commité.
