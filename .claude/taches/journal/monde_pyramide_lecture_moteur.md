<!-- ETDEL © 2026 — recette en lecture moteur du monde 9b60e0a48c5f -->
# Monde `manche` 9b60e0a48c5f lu par le moteur (18/11/2026)
Contrôle en lecture seule : `chantiers\pyramide` (b941c66, `BathymetrieNiveaux`) et `monde\manche` (identique à `chantiers\3D\build\monde`, hors `carte\`) ; rien écrit ; scripts au scratchpad (`base_ligne.py` et `commun.py` de `raccord_etude`, `controle.py` et `controle_e.py` de `pytheas_fonds_25`).
## Carte de la base jamais plus profonde que le fond (embouchure, hors maîtres voisins, 25 m)
- Grilles 15, 13, 11, 9 recalculées = build au bit ; boucle de lecture = `BathymetrieNiveaux.cotes` sur 20 000 points, écart 0.
- Lecture moteur (bilinéaire, niveaux 15 : 2 276 207 nœuds, 13 : 4 397 443, 25 : 5 463 572 hors carte, 11 : 574 676, 9 : 85 370) : **0 maille** {} (max 0,00 m, émergées 0), isobathes 0, sondes 0 ; jugées 2 992 182 (cellule XX3SEINE) et 2 992 233 (dérivés), hors monde 415 505 et 415 522.
- Lecture à la maille : 0 aussi. Classe elle-même (`controle_e`) : mêmes résultats. Avant `fonds_25` : 205 mailles.
## Autres vérifications (`controle.py`, 10 000 points par contour)
- Cote hors du monde 41,3667 m (niveau 9, pas 200) ; emprise [408 800 ; 511 800] × [545 200 ; 649 400] ; `fonds_25` : 6 secondaires, 0 publié.
- Le Havre : écart max 1,08e-12 m (5 471 au bit) ; Port 2000 : 8,4e-13 m (5 915 au bit) ; « à terre » 0 différent ; tous présents.
- Faces de quai 32 et obstacles de contact 249, égaux aux zones livrées (`Pytheas\monde\le_havre`, `port_2000`).
- Message « zone » : 22 070 o allégé, 1 066 779 o complet (22 071 sur le monde précédent).
## Verdict
Comptage moteur 0, aucun écart à donner.
## Références
### Documents utilisés
`CLAUDE.md` ; `journal\pytheas_fonds_25.md` ; `journal\raccord_etude\` (`base_ligne.py`, `commun.py`) ; `docs/30_monde.md` § 7.5, 7.12.
### Documents utiles
OHI S-57 éd. 3.1 App. B.1 (DEPARE, DRVAL1).
