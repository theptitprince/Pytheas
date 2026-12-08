<!-- ETDEL © 2026 — journal de l'agent derives (monde_s57) de la tâche fusion_monde, 08/12/2026 -->
# fusion_monde, agent derives : règle 64 partout, Tancarville, la Test

## État pour une reprise
- Étape 1 faite (rejeu `p1` fini, 35 zones, § 1) ; étapes 2 (Tancarville) et 3 (la Test : cause trouvée) en cours.
  Rien ne tourne ; aucun verrou à moi.
- `build\derives` des 35 zones rejouées est celui de la tête (avec `suivre_mnt`) ; `build\enc` n'est pas refait.
- Scripts du scratchpad (`derives\`) : `passe.sh` (rejeu par zone), `comparer.py` (face à la référence), `variante.py`
  (`suivre_mnt` neutralisé, sortie hors de `build`), `derives_var.py` + `variante2.py` (copie de `derives.py` : règle
  de jonction des faces étroites au choix, journal des jonctions). Relancer depuis `Pytheas\monde_production` :
  `SIMU_SOURCES=… PYTHONPATH=… .venv\Scripts\python.exe -m outils.monde_s57.derives --zone <z>`.
- Sans dérivés (fiches sans `[s57]`) : `base_auge`, `base_risle`, `base_saint_lo`, `base_douve`. Non mesurés face à la
  référence : `base_poole`, `base_southampton` (absents de la référence, maîtres nouveaux), `base_solent` (maître refait
  par l'autre agent le 08/12, ses dérivés de la tête sont sur le disque, non rejoués ici) ; `seine_aval` refait ailleurs.
- `essai_derives` : 7 essais passés (08/12, après la coquille `xy =np.stack`).

## 1. Mesure du remède de la règle 64
Maîtres et MNT des zones rejouées identiques à ceux de la référence (fiches et `maitres/` sans changement depuis
7b9c618 hors chemins de sources ; empreintes des MNT de base vérifiées) : tout écart vient de l'outil.
**Preuve d'attribution** : `derives` de la tête avec `suivre_mnt` neutralisé (scratchpad `variante.py`, sortie hors de
`build`) redonne la référence aux mêmes octets pour antifer (u5, u4), le_havre (u5, u4) et base_bessin : les écarts
ci-dessous sont l'effet de `suivre_mnt`, seul.

Rejeu `p1` (08/12, 10 h 45 à ~14 h 30) : **35 zones, le contrôle des points d'isobathe au demi-pas passe partout**
(aucun arrêt). 21 zones aux mêmes octets : essai, havre_bassins, base_baie_somme, base_beachy_head, base_caen,
base_dieppe, base_fecamp, base_hastings, les 11 base_large_*, base_mers, base_val_de_saire. 14 zones changent
(DEPCNT : isobathes retirées/ajoutées, longueur hors de l'autre tracé, écart maximal entre tracés ; DEPARE : surface
qui change de tranche) :

| zone (cellule) | DEPCNT | DEPARE vers moins profond | vers plus profond |
|---|---|---|---|
| antifer (u5, u4 identiques) | 0, 2, 5 m : 1/1 chacune, −46,9 / +37,4 m, 2,63 m | 1,5 m² | **67,8 m², estran → 5–10 m** (607 189 / 489 976) |
| le_havre (u5, u4) | 0 m : 1/1, −3,8 / +7,4 m, 5,49 m (604 816 / 471 715) | 16,4 m² (0–2 → estran) | 0 |
| port_2000 (u5, u4) | aucune | 0 (4 surfaces, sommets seuls : 0,02 m²) | 0 |
| seine_estuaire (u5, u4) | aucune | 0 (1 surface, sommets seuls : 0,009 m²) | 0 |
| base_flandre | aucune | 0 (2 surfaces, sommets seuls : 0,09 m²) | 0 |
| base | 2 m : 1/1, −7,2 / +51,3 m, 36,3 m (597 359 / 458 772) | 695,6 m² | 0 |
| base_bessin | 0 m : 1/1, −1,2 / +38,0 m, 1,18 m | 431,9 m² | 0 |
| base_brighton | 0 m : 2/2, −22,8 / +27,7 m, 8,70 m | 67,0 m² | 0 |
| base_douvres | 0 m : 1/1, −11,6 / +10,5 m, 8,31 m | 43,8 m² | 0 |
| base_hague | 0 m : 1/2, −5,5 / +67,1 m, 52,1 m ; 2 m : −10,1 / +20,2 m, 12,8 m ; 5 m : −4,7 / +15,6 m, 11,1 m | 790,2 m² | 0 |
| base_opale | 5 m : 1/1, −9,0 / +64,0 m, 27,2 m | 563,2 m² | 0 |
| base_opale_sud | 0 m : 1/1, −12,0 / +45,4 m, 23,7 m | 389,9 m² | 0 |
| base_seine_aval | 0 m : 3/3, −38,5 / +154,8 m, 60,3 m ; 2 m : 1/1, −18,5 / +47,4 m, 33,8 m | 2 191,8 m² | 0 |
| base_wight | 0 m : 3/3, −50,2 / +79,7 m, 27,4 m | 882,7 m² | 0 |

Sondes : mêmes nombres partout. Tout va du côté sûr, **sauf Antifer** : au pied de la cale ANT-SLCONS-0106 (le lieu de
la question 64), une bande de 1,6 m de large et 67,8 m² sans centre de maille passe de l'estran à 5–10 m, où le fond
interpolé entre centres descend à 0,36 m (cale à −1,6 à −3,7 m sous le ZH). Mécanisme, prouvé (scratchpad
`derives_var.py`, journal des jonctions) : avec `suivre_mnt`, les nœuds à terre au pied de la cale prennent le fond
du MNT ; il naît là un anneau 2–5 m (sa tranche propre, interpolée en son point) sans centre de maille, donc
« étroit » ; `deriver` le joint à la voisine qu'il longe le plus, 5–10 m, au lieu de l'estran. Sans `suivre_mnt`,
antifer n'a aucune face étroite. Avec la jonction à « la voisine la moins profonde » (texte du § 7.8.2), antifer face à
la référence : 2,5 m² vers le moins profond, isobathes 0/2/5 déplacées de 3,6 m au plus, rien vers le plus profond.
Aucun contrôle ne voit ce cas (ni `deriver` ni la recette : jugés aux centres de mailles).

### 1.1 Jonction des faces étroites, partout (journal, sortie hors de `build`, règle de la tête)
Rejoué sur 29 zones (toutes celles à côte, plus base_poole, base_southampton, base_solent, seine_aval en lecture ;
dérivés écrits au scratchpad) en notant, pour chaque face étroite, sa tranche propre (fond interpolé en son point),
la voisine qu'elle longe le plus (règle de la tête) et la moins profonde (§ 7.8.2) :
- 660 faces étroites jointes (bande du port seule pour les zones fines) ; **436 prennent une tranche plus profonde que
  la leur** (80 693 m²) avec la règle de la tête, 430 (73 528 m²) avec la moins profonde : c'est la règle « lue maille
  par maille » de `deriver`, admise par la recette, non une suite de `suivre_mnt`. Les plus grandes : base_poole 69
  faces (23 477 m²), base_solent 40 (18 813 m²), base 15 (7 345 m²), base_hague 34 (7 015 m²), base_flandre 21,
  base_opale 21, seine_aval 45 (526 m²), le_havre 143 (996 m²).
- Les deux règles ne diffèrent que sur **7 faces** : antifer 1 (ci-dessus), le_havre 2, base_douvres 1,
  base_seine_aval 1, base 2. Écrire le § 7.8.2 à la lettre (« la voisine la moins profonde ») ne changerait que ces 5
  cellules. Non appliqué : décision à l'orchestrateur (règle de jonction, et faut-il juger aussi les faces sans centre
  sur le fond interpolé).

## 2. Tancarville, avant-port Sud (630 150 / 470 795) : expliqué, côté sûr, non corrigé
- Seul `base` couvre le point (MNT 25 m) ; aucun maître fin (seine_aval commence à x = 631 018). Le point est au bord de
  la Seine, à l'entrée de l'axe du chenal « Tancarville, avant-port Sud » (630 200 / 470 800).
- Fond : MNT de `base` dans la maille du point −11,82 m NM, soit 6,83 m sous le ZH du lieu (−4,99) ; monde (niveau 13,
  10 m, tuile 13/4106/2796, bilinéaire) −11,04 m NM, 6,25 m sous le ZH du monde (−4,79). Le chenal (3,0 m sous le ZH)
  n'y change rien : `fonds_chenaux` ne fait qu'approfondir et le fond mesuré est plus profond.
- **Le 3,92 m de la recette G2** (`recette_monde_final_g2.md`, point B) n'est pas le fond au point : `sondes` est la
  distance de chaque transducteur au fond (`publication._sondes`), et le transducteur avant de l'E-Flexer est à
  +50,625 m (`[sondeur].x_avant`). Navire posé au cap 265,7° (log `srv_a.log`, 00:06:35) : transducteur avant en
  630 099,6 / 470 790,0, où le monde lit −8,93 m NM, 4,14 m sous le ZH du monde ; arrière 6,80 m. Le 3,92 m est
  compatible avec le transducteur avant (0,22 m d'écart), mais la conversion de G2 (« fond NM = niveau − sonde ») ne
  se reproduit pas sur ses quatre autres points (écarts de −1,30 à −4,14 m au transducteur avant ; navire posé sur
  l'estran à 629 700) : le relevé G2 ne mesure pas le fond au point. Au point même, le monde dit 6,25 m.
- Carte : DEPARE 0–2 m de XX3SEINE (face de 9,0 ha, 144 centres de mailles, dont 127 à plus de 2 m de fond, jusqu'à
  6,18 m). Cause : la règle de sécurité de `derives` (§ 7.8.2) : fond de la carte = moins profond des 9 mailles
  (4,89 m), puis une passe de lissage (moyenne des minima voisins : 2,58 m au nœud), interpolé au point : 1,71 m. Sur
  la berge de la Seine, raide (1,2 à 1,6 m de fond par maille de 25 m), le recul de l'isobathe de 2 m vers le profond
  est de 2 à 3 mailles (50 à 75 m ; 0,3 à 0,4 mm au 1:180 000 de la cellule). Carte moins profonde que le fond : côté
  sûr, conforme à la règle ; le SHOM n'est pas contredit (le MNT sous l'eau en vient et n'est pas changé).
- Remède : aucun dans le maître ni la fiche. Un remède serait dans la généralisation de `derives` (moins de recul sur
  une berge raide à 25 m) et changerait toutes les cellules de base : question pour l'orchestrateur, défaut
  « inchangé ».

## 3. La Test (couture base_southampton / base_solent)
- MNT dans le recouvrement des rectangles (494 000 à 496 000) : 58 mailles à plus de 1 mm, toutes à 532 m et plus du
  bord (côté base_southampton : −12,96 m NM contre −0,3 à −2,8 m) : hors de la bande comparée par `base_couture`
  (`MARGE_RECTANGLE` = 100 m) ; c'est le bloc « postes 101 à 104 » (10,2 m) que seule `base_southampton.toml` porte.
  Dans la bande de 100 m, les deux MNT sont égaux à 1 mm : le bloc de la Test (12,6 m) est dans les deux fiches depuis
  le 01/12 (monde_solent_test).
- Discordance de la carte (journal `fusion_monde_base.md` § 2 : 31 821–31 965 m du bord, Southampton estran contre
  Solent 2–5 m ; 31 965–31 978 m, 0–2 contre 2–5), vers 494 869 / 627 096. **Cause : `derives`**. Juste à l'Est du bord,
  deux colonnes de mailles (x = 494 887,5 et 494 912,5) sont à −4,53 m sous le ZH (la terre de BSOL-LNDARE-0001, à la
  PM95 dans le MNT commun). Dans `base_solent`, elles sont dans la terre du maître : exclues des voisines, carte 2–5 m.
  Dans `base_southampton`, elles sont hors de son patch et hors de sa terre (la terre voisine n'est dans aucun maître
  qu'il lit) : `deriver` les prend pour de l'eau à −4,53 m, et le fond de la carte au bord tombe à l'estran. C'est le
  cas pour lequel existent `[derives].terres_voisines` et `sans_voisines_hors_patch` (fiches de zones fines), jamais
  posé pour une fenêtre de base.
- **Remède prouvé, hors `build`** (scratchpad `test_preuve.py`, `couture.py`) : terre de la voisine (LNDARE de son
  maître, hors du patch, dans le rectangle) passée à `deriver` comme `terres_voisines`, pour les deux fenêtres.
  `base_couture` (carte, bande 3) : discordance 186 m en 46 tronçons → **44 m**, la Test 157 m → **19 m** (31 821–31 840 :
  6 m estran contre 2–5, 13 m 0–2 contre 2–5 ; isobathes 0 et 2 m de Southampton sans pendant, au coin où les côtes des
  deux fenêtres arrivent au bord) ; contrôles de `deriver` passés (dont le demi-pas) ; MNT, terres et côtes inchangés.
  Reste à expliquer ces 19 m : probablement le même cas, côté Solent (sa voisine `base_southampton` a sa terre
  BSOT-LNDARE-0004 à 10 m du bord), ou une face étroite (§ 1, Antifer) ; non prouvé.
- **Portée** (scratchpad `portee.py`, sans dériver) : 25 fenêtres de base ont, à 2 mailles au plus d'une maille de
  terre ou d'ouvrage d'une voisine hors de leur patch, des mailles d'eau ; 548 mailles en tout (de 1 à 77 par couture :
  base_southampton ← base_solent 77, base_poole ← base_southampton 76, base_solent ← base_southampton 57,
  base_beachy_head ← base_hastings 35, base_solent ← base_wight 30, base_wight ← base_solent 27…). Le défaut est
  général aux coutures de la base, pas propre à la Test.
- **Non appliqué** : le remède uniforme est dans `derives` (lire, pour une fenêtre de base, la terre et les ouvrages
  des fenêtres voisines de `monde.toml` comme `terres_voisines`) ; il rend les dérivés d'une fenêtre dépendants des
  maîtres de ses voisines (ordre de production, dérivés à refaire quand une voisine change) et refait les cellules des
  25 fenêtres. Décision à l'orchestrateur ; la clé de fiche (`terres_voisines` ou `sans_voisines_hors_patch`) sur les
  seules fiches de la Test serait un cas particulier de lieu.

## Commits

## Non mesuré

## Références
