<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_gel2 (agent monde_s57) -->
# Seine aval : étape 4 rejouée sur les outils fusionnés, gel 2 préparé (27/11/2026)
Copie `chantiers\seine_aval`, tête 34749b3. Aucun commit, aucun repère ; `git status` vide. Gel 1 non touché. Journaux : `build/journaux/seine_aval/g2_1_fonds.log` à `g2_5_cellule.log`. Scripts : scratchpad `seine_aval_gel2\` (`controles.py`, `neuvieme.py`, `vues.py`).

**Chaîne** : `fonds`, `derives`, `exporteur`, `apercu` et `releve_carte --cellule`, tous en code 0.
- Maître et MNT **aux mêmes octets qu'eecb23f** : maître e837b4a00eab, MNT bdc77e5cd43b. La raison :
  - `fonds` garde les fonds dragués déjà au maître (« gardés tels quels ») et n'écrit pas le maître. La date fixe de `ajouter` n'est donc pas en jeu.
  - Le reste du diff de `fonds.py` ne porte que sur cette date. Le MNT ne change pas.
- Le diff de `gabarit.py` et `derives.py` ne joue qu'en aval. Dérivés : DEPARE 35 → 30, DEPCNT 31 → 26.
- Cellules : XX5RADPJ e41e2e1f3b3d (217 080 octets, contre 221 701 avant), XX4RPAPP 120aace45050. Elles sont **identiques au bit près** à celles de la copie jetable R1.

**Contrôles**
- Gel 1 (`ecarts_au_gel` dans `fonds`) : **0 écart** sur les 5 couches et les identifiants. Les 9 entrées de `[gels.admis]` n'ont rien à excuser : elles datent d'avant le gel 1.
- Axe du chenal : 6 247 m, 2 499 points au pas de 2,5 m, tous dans une étendue. Fond à 6,20 m partout, 0 point moins profond que DRVAL1 (6,2). La carte ne porte aucune sonde.
- Carte jamais plus profonde que le fond :
  - `derives` : 156 083 centres, 26 sondes ;
  - `exporteur` : XX5RADPJ 156 052 points, XX4RPAPP 156 026 points.
- Estrans de la cellule : **vert**, « aucun estran de la cellule hors de l'estran du plan ». Par secteur : Radicatel 42,84 ha (relevé 42,64), Quillebeuf 3,95 ha (3,64), Port-Jérôme 0,14 ha (0,00, cale 0132 excusée).
- Isobathe 0 : **rouge**, seuil non changé.
  - Cellule → carte : médiane 1,2 m, 95 % sous 6,5 m, maximum 13,0 m.
  - Carte → cellule : 1,2 / 6,3 / 11,7 m.
  - 55 points sur 647 au-delà de 6 m : 46 côté sûr, 9 côté non sûr.
- Teinte de la carte sous les étendues (pixels connus) : 0001 à 0003 blanc 100 % ; 0004 à 0011 bleu 100 % ; vert 0 % partout.

**Points non sûrs** (estran de la cellule plus étroit que celui de la carte). Positions en Lambert Manche puis en WGS84. Sous chaque point, la cellule a l'estran (−9,8 à 0) d'un côté et 0 à 2 m de l'autre (le point est sur l'isobathe). Cote du MNT en m NM, profondeur sous le ZH du monde entre parenthèses.

| n° | Lambert Manche | WGS84 | écart | MNT |
|---|---|---|---|---|
| 1 | 633 513,4 / 472 019,0 | 49,483652 N 0,509630 E | 6,06 | −5,17 (0,18) |
| 2 | 633 517,8 / 472 018,0 | 49,483642 N 0,509690 E | 6,84 | −5,33 (0,34) |
| 3 | 633 524,7 / 472 013,0 | 49,483595 N 0,509785 E | 6,01 | −5,30 (0,31) |
| 4 | 633 527,7 / 472 009,9 | 49,483566 N 0,509824 E | 6,40 | −5,28 (0,29) |
| 5 | 633 529,1 / 472 005,6 | 49,483528 N 0,509842 E | 8,65 | −5,28 (0,29) |
| 6 | 633 529,4 / 472 001,0 | 49,483486 N 0,509845 E | 6,55 | −5,10 (0,11) |
| 7 | 633 395,9 / 472 029,0 | 49,483767 N 0,508012 E | 6,01 | −5,18 (0,19) |
| 8 | 633 414,9 / 472 025,5 | 49,483732 N 0,508273 E | 6,06 | −5,30 (0,31) |
| 9 | 633 419,5 / 472 024,2 | 49,483720 N 0,508336 E | 6,38 | −5,14 (0,15) |

- **Le 9e point est le n° 3 (6,01 m), un effet d'échantillonnage.** Les deux isobathes 0 sont le même trait : la cellule et le rejeu R1 du journal des estrans (`etat_tol.pkl`) ne diffèrent que de 0,01 m (distance de Hausdorff dans les amas), avec 3 234,5 m de longueur chacune.
- Les points de mesure, un tous les 5 m depuis le début de la ligne, sont décalés d'environ 1 m entre les deux tracés. Le point 3 tombe à 6,01 m dans la cellule ; dans le rejeu, ses voisins sont à 6,44 et 6,43 m, et aucun point n'y est pris à cet endroit.
- Au pas de 1 m, on compte 34 points non sûrs dans la cellule et 32 dans le rejeu, aux mêmes endroits.

**Souilles et étendues marquées `estime`.** Pour toutes, la cote retenue est **DRVAL1 6,2 m**, celle du chenal : 6,3 m de la carte ramenés au ZH du monde (6,28 m), arrondis vers le haut-fond. Les étendues :
- 0002, zone d'évitage S15 (22,42 ha) : partie blanche de RESARE FR000017491500001 dans les chenaux FAIRWY. Ses deux renflements bleus (2,83 et 2,70 ha) sont laissés à la bande bleue.
- 0003, chenal amont de l'évitage (3,50 ha) : FAIRWY FR000050120600003, sans DRVAL1, même bande blanche.

Les souilles. Méthode commune : la souille part du front d'accostage, porté à 1 m côté chenal et tenu à 1 m des terres, et va jusqu'au bord du chenal ou de l'évitage, sur la longueur du front.

| Souille | Poste | Emprise | Front |
|---|---|---|---|
| 0004, S06 | quai Roll, plate-forme roulière, appontement 0101 | 2,46 ha | 697 m |
| 0005, S07 | granulats, 8 ducs-d'Albe | 2,38 ha | 426 m |
| 0006, S08 | amont de Quillebeuf, 2 ducs-d'Albe | 0,24 ha | 88 m |
| 0007, S10 | PJ2M, 3 ducs-d'Albe | 1,40 ha | 199 m |
| 0008, S11 | appontement 0116, 5 ducs-d'Albe | 2,28 ha | 313 m |
| 0009, S12 | appontement 0121 | 1,10 ha | 147 m |
| 0010, S13 | PJ 40, face côté chenal | 0,19 ha | 31 m |
| 0011, S14 | appontements 0126 et 0128, 5 ducs-d'Albe | 1,93 ha | 438 m |

S09 (cales du bac) n'a pas de souille. Source : décision du 26/11/2026 sur l'accord général d'ETDEL, question 71.

**Vues** (`D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\apercus\seine_aval\gel2\`), toutes regardées :
- `ensemble_fonds_teintes.png` : copie du `fonds_teintes.png` de cette passe ;
- `profil_chenal.png` ;
- `etendue_RPJ-DRGARE-0001.png` à `-0011.png` : carte dessous, teinte mesurée dans le titre ;
- `amas_633524.png` (points 1 à 6) et `amas_633410.png` (points 7 à 9) ;
- `evitage_renflements.png`.

**Non vérifié**
- Les renflements de l'évitage ne sont pas détourés à part dans leur vue.
- La part de pixels non classés sous les souilles est forte (60 à 93 %) : traits, symboles, teintes mêlées. Les pourcentages sont calculés sur les pixels classés seulement.
- Autres zones et bases : non rejouées (hors de la tâche).

## Références
**Documents utilisés** : `.claude/taches/monde_seine_aval_gel2.md` ; journaux `monde_seine_aval_fonds.md`, `monde_seine_aval_estrans.md`, `monde_seine_aval_r1.md` ; `config/zones/seine_aval.toml` ; `outils/monde_s57/fonds.py`, `derives.py`, `gabarit.py`, `releve_carte.py` ; `build/journaux/seine_aval/g2_*.log` ; scratchpad `seine_aval_estrans\etat_tol.pkl`.
**Documents utiles** : `docs/30_monde.md` (§ 7.6.4, 7.8, question 71) ; `.claude/agents/monde_s57.md`.
