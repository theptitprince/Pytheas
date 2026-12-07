<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_estrans (agent monde_s57) -->
# Seine aval : estrans de la cellule hors de la carte et isobathe 0 (27/11/2026), en lecture seule
Rien n'est modifié dans le dépôt (tête eecb23f, `git status` vide). Les scripts et les états sont dans le scratchpad `seine_aval_estrans\` : `analyse.py` rejoue `derives.deriver` jusqu'aux bandes, `controle.py` reprend les fonctions de `releve_carte.poser`. Le rejeu redonne la cellule au chiffre près : mêmes 5 morceaux, isobathe 0 à 7,1 m (cellule → carte) et 6,3 m (carte → cellule).

**Une seule cause pour les 5 morceaux : des centres de mailles sur le bord d'une terre ou d'une cale, que `fonds` met à terre et `derives` en eau.**
- `fonds` trame avec `rasterize` (`Grille.trame`, l. 209-214). Vérifié aux 8 mailles en cause : 7 sont à terre et une sur la cale 0131. Elles portent la cote du LiDAR ou de la cale, de +2,94 à +4,35 m NM.
- `derives` les classe avec `contains_xy` (l. 324 et 326), qui est strict. Six sont exactement sur une arête alignée sur la grille. Deux sont à 2·10⁻¹¹ m d'une arête à 45° : pour shapely, elles sont dedans l'eau, et même `intersects_xy` les manque.
- Ces mailles entrent donc en eau dans `en_mer` (l. 329), à −7,9 à −9,3 m sous le ZH. Leur valeur se propage aux nœuds voisins : minimum des 9 voisines dans `fond_carte` (l. 347), puis `lisser` (l. 350). Les isobathes ferment un anneau, et le point intérieur interpolé (l. 364) range la face en estran.
- Une neuvième maille du même genre (631 737,5 / 471 367,5, +2,31 m) ne fait aucun morceau.
- Les 5 morceaux :
  - 634 363 / 472 148, darse : 862 m², nœuds de −0,5 à −8,2 m. Source : une maille sur le bord de LNDARE-0005, à +3,22 m NM.
  - 634 598 / 471 149, ponton à feu : 1 547 m², jusqu'à −9,3 m. Sources : quatre mailles à +3,31 et +4,35 m, sur les bords de LNDARE-0024 et 0002, dont les deux de l'arête à 45°.
  - 635 144 / 470 502, cale 0131 : face de 1 989 m², dont 500 m² au-delà des 5 m de `cales_hors_estran`. Source : une maille sur le bord de la cale, à +2,94 m, comptée en eau et non en ouvrage.
  - 635 576 / 469 914 (581 m²) et 636 105 / 469 294 (580 m²), au pied de la rive gauche : une maille chacun sur le bord de LNDARE-0004, à +3,28 et +3,19 m.
- Hypothèse du journal : la terre se mêle bien à l'eau, mais pas par des nœuds à terre. Une maille dont le centre est dans une terre est déjà écartée (`inf`, `libres`, `sans_terre`). La terre entre par le désaccord sur le bord entre `rasterize` et `contains_xy`.
- Le `RECUL` de `fonds` (l. 487-490) n'y est pour rien : il ne travaille que sur l'eau de `fonds`, où ces mailles ne sont pas. `cales_hors_estran` excuse la cale 0132 (1 389 m², tous ses nœuds à l'ouvrage).
- Prémisse corrigée : un seul morceau du contrôle est à une cale, la 0131. Les 0,25 ha « Port-Jérôme » sont la cale 0132, excusée, plus les deux morceaux de rive.

**Isobathe 0 au 95 %, cellule → carte :** 7,1 m avec les 5 morceaux ; 6,5 m sans eux, et de même avec R1 rejoué. Carte → cellule : 6,3 m, inchangé.
- Le critère des 6 m n'est tenu dans aucun sens.
- Il reste 54 points sur 647 (8,3 %) au-delà de 6 m, en 5 amas le long du grand estran Radicatel–Quillebeuf (633 300 à 633 970 / 471 680 à 472 030), jusqu'à 13 m. 46 de ces points sont côté eau : l'estran de la cellule y est plus grand que celui de la carte, donc côté sûr.
- Cause probable, non prouvée : sur cet estran presque plat, le recul de `derives` dépasse la compensation de `fonds` (`RECUL = 2`). En ces points, l'isobathe 0 de la cellule est à 16,4 m (médiane) de celle du MNT.
- Après R1, `--cellule` affichera encore « port_jerome ≈ 1 502 m ». C'est l'anneau de la cale 0132, car la mesure par secteur ne se limite pas au champ ; ce n'est pas un défaut.

**Remède R1, dans `derives.py`, 3 à 4 lignes sous une clé `[derives]`.**
- l. 324 et 326 : compter en terre (ou en ouvrage) un centre à moins de `GRILLE` du bord, `contains_xy(g, X, Y) | dwithin(g.boundary, points(X, Y), GRILLE)`.
- l. 459 : `dedans &= ~terre`. Sans cette ligne, le contrôle « carte plus profonde que le MNT » s'arrête : la maille à −9,34 m reste dans une zone de 0 à 2 m. Avec elle : 0 écart sur 100 817 centres, et 26 sondes dont aucune n'est plus profonde que le MNT.
- Effet sur seine_aval (rejoué, avec les fonctions du contrôle) : 0 morceau hors de la carte, il ne reste que 3 estrans (le grand et les deux cales, excusées), et l'isobathe 0 passe à 6,5 m.
- Autres zones : sans la clé, des centres à moins d'1 mm d'un bord changent leurs cellules, leurs octets et leurs gels. Comptes terre / ouvrage :

| Zone | Terre | Ouvrage |
|---|---|---|
| antifer | 29 | 0 |
| le_havre | 1 | 2 |
| havre_bassins | 2 | 0 |
| port_2000 | 4 | 1 |
| seine_estuaire | 22 | 0 |

  seine_estuaire a des mailles jusqu'à +4,8 m NM : probablement le même défaut. Les bases ne sont pas comptées.

**Les autres remèdes ne vont pas.** Côté fiche ou maître, rien de propre : `cales_hors_estran` ne couvre que les cales, à 5 m, et `terres_voisines` serait un détournement de la clé ; décaler les sommets de LNDARE, ce serait retoucher le maître pour un défaut d'outil. Pour l'isobathe 0, aucun remède mesuré ne passe sous 6 m.

**Recommandation** : R1 sous clé, par la session « monde ». C'est la plus petite qui règle le contrôle des estrans. Les 6,5 m restants, côté sûr, sont à faire admettre par ETDEL, ou à reprendre à part. À voir avec l'agent principal : R1 sans clé pour toutes les zones.

**Non vérifié** : l'exporteur après R1 (seulement les dérivés, rejoués jusqu'aux contrôles l. 457-471) ; R1 sur les cellules des autres zones et sur les bases ; la cause des écarts de l'isobathe 0 au grand estran.

## Isobathe 0 (suite accordée, 27/11/2026)
**Hypothèse corrigée : ce n'est pas l'estran plat, c'est un palier à ±0,01 m d'un seul côté du zéro.** Mesure faite sur les profils en travers de la carte, du MNT et de la cellule (R1 rejoué), avec `profils.py` (scratchpad). Distances en mètres, comptées positives vers l'eau, le zéro de la carte valant 0.
- **Témoin** (60 points à moins de 3 m) : `fonds` décale le zéro du MNT de 12,5 m vers la terre, `derives` le ramène de 13,3 m, et la cellule tombe à +1,0. La symétrie d'opérateurs annoncée par l'en-tête de `fonds` (« recul ») marche bien sur une pente régulière : le MNT y descend de +0,12 / +0,23 m à 5 / 10 m.
- **Amas 0, 1 et 4**, côté eau, 46 points :
  - 633 510 / 471 905 : 30 points, jusqu'à 7,8 m ;
  - 633 300 / 471 970 : 6 points, jusqu'à 7,0 m ;
  - 633 965 / 471 683 : 10 points, jusqu'à 13 m.
  - Côté eau, le MNT est plat à **+0,010 m** sur 10 à 20 m : `rive_zero` sème la rive au zéro et l'isobathe aussi, puis `caler` (l. 461) écrête la bande à `MARCHE`.
  - Le recul de `derives` y monte à 16,5 / 14,3 / 20,1 m, contre 13,3 m au témoin. La moyenne 1-2-1 des minima de `lisser` (l. 176-193) tire alors le zéro vers l'eau d'environ une maille de plus. La cellule tombe à +6,7 / +6,3 / +9,3, avec un estran plus grand que celui de la carte : côté sûr.
  - En 1D, avec un palier ε côté eau et une pente s côté estran, la valeur au 2e nœud vaut (−s + 3ε)/4 < 0 dès que s > 0,03 m par maille : le zéro recule de 3 mailles au lieu de 2.
- **Amas 2 et 3**, côté estran, 8 points :
  - 633 408 / 472 027 : jusqu'à 6,4 m ;
  - 633 523 / 472 011 : jusqu'à 8,7 m.
  - Le palier est cette fois côté estran, à **−0,010 m** : l'estran triangulé sur sa borne haute, puis écrêté.
  - Le recul de `derives` n'est que de 6,6 / 10,6 m. La cellule tombe à −6,1 / −6,5, avec un estran plus petit que celui de la carte d'environ une maille. C'est le côté non sûr face à la carte, mais la cellule n'est jamais plus profonde que le MNT, ce qui a été contrôlé.
- **Cause prouvée** : la compensation `RECUL = 2` de `fonds` (maximum, 2 fois) n'inverse le recul de `derives` (minimum, puis moyenne des minima) que sur un profil sans palier. Les paliers que `fonds` crée à ±`MARCHE` le long du zéro la déséquilibrent : environ une maille de trop côté eau, ou une de moins côté estran.
- **Remède général : aucun trouvé petit ni mesuré.**
  - `RECUL = 3` déplacerait aussi le témoin d'environ 5 m vers la terre : médiane hors de 2 m, amas 2 et 3 aggravés. Rejeté.
  - Toucher `lisser` ou `MARCHE` change toutes les zones.
  - Piste non mesurée : dans `fonds`, ajuster le recul maille par maille jusqu'à ce que `derives.fond_carte` + `derives.lisser` (importables) redonnent le zéro de la carte. C'est environ 10 lignes, général. Prouver qu'elle garde les autres zones aux mêmes octets demanderait de rejouer `fonds`, `derives` et `exporteur` sur les 5 zones patch et de comparer les 10 cellules (méthode de `build/preuve_points01/`). Les 26 bases n'appellent pas `caler`.
- **Pour ETDEL**, isobathe 0 de la cellule face à la carte, Seine aval :
  - 95 % des points sont à 6,5 m ou moins, la médiane à 1,2 m ;
  - 54 points sur 647 (8,3 %) dépassent 6 m, tous au grand estran Radicatel–Quillebeuf, entre 633 300 et 633 970 E ;
  - 46 sont du côté sûr : l'estran de la cellule y est plus large que celui de la carte, de 6 à 13 m ;
  - 8 sont de l'autre côté : l'estran de la cellule y est plus étroit, de 6 à 8,7 m, vers 633 410 à 633 520 / 472 010 à 472 030 ;
  - cela reste dans la tolérance de lecture de l'isobathe 0 de la carte (± 5 m) plus une maille.

## Références
**Documents utilisés** : `.claude/taches/monde_seine_aval_estrans.md` ; journal `monde_seine_aval_fonds.md` (reprise 1) ; `docs/30_monde.md` (l. 176 et 403 : objectif des isobathes) ; `outils/monde_s57/derives.py`, `fonds.py` (`Grille.trame`, `RECUL`), `releve_carte.py` (`poser`) ; `config/zones/seine_aval.toml` ; `build/journaux/seine_aval/r1_4_derives_b.log`, `r1_7_cellule.log` ; `build/derives/seine_aval/derives.gpkg` ; `build/enc/ENC_ROOT/XX5RADPJ.000`.
**Documents utiles** : `config/zones/seine_estuaire.toml`, `antifer.toml` (centres sur les bords) ; règle de tramage au centre de maille de GDAL ; documentation de shapely (`contains_xy`, `dwithin`).
