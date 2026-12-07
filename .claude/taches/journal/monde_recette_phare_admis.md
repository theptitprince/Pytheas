Admission nommée FOYERS_ADMIS (recette.py) : LHV-LIGHTS-0034, 5 cm max, motif décision d'ETDEL du 19/11/2026 ; listée dans le libellé de « Cotes » (« foyer au-dessus du sommet de son modèle, admis »).
Recette --monde sur build/monde : LIGHTS-0034 admis (+0,04 m) ; restent LIGHTS-0033 (HEIGHT 136,74 / 135,1 ; foyer au-dessus de LNDMRK-0018) et PDM-BUISGL-0024 ; 4 contrôles en échec sur 38.
Preuve.py : défaut « foyer admis relevé de 20 cm dans balisage.json » ajouté à defauts_monde (dérivé de FOYERS_ADMIS) ; preuve --monde : 20 défauts sur 20 détectés, dont celui-ci.
Pas de défaut ajouté à defauts(zone) (ancien découpage) : non lancé, le monde pyramide est la cible.
Aucun commit, aucune production relancée ; fichiers touchés : recette.py, preuve.py.

## Pose sur le sol
`pose_sol` ({base, hauteur, motif} du nœud `corps`) contrôlé dans « Bâti collé ↔ maître » (`erreurs_pose`, recette.py) : motif exact, faîtage du maître non au-dessus du sol 3D le long des murs, hauteur > 0, sommet = base + hauteur, base = sol le plus bas des murs (TOL) ; non inscrit et sous le sol = anomalie ; libellé : « N bâtiments posés ». Inscription d'aucun maître : contrôle du monde.
Preuve (`--monde --bati`) : 2 défauts ajoutés (inscription abusive, hauteur faussée de 1 m), 6 sur 6 détectés. Sur monde existant sans `pose_sol` : bâtiment ordinaire inscrit, donc le cas valide (0 anomalie) reste à voir à la production ; non lancée sur le monde entier.

## Cuves
`extras.cuves` contrôlé dans « Bâti collé ↔ maître » (`erreurs_cuve`, recette.py) : forme dans {flottant, fixe} ; sommet = faîtage du maître et = plus haut point construit (toutes faces, murs compris, `faces_toutes`) à TOL ; flottant : robe = sommet, pont sous la robe, sans couvercle (faces vers le haut au niveau du sommet couvrant au moins la moitié de l'emprise) ; fixe : robe sous le sommet. Non inscrite : contrôle d'avant ; inscrite d'aucun maître : contrôle du monde ; libellé : flottantes et fixes par maître.
Preuve (`--monde --bati`) sur bâtiments existants inscrits en cuves de défaut : sommet faussé de 1 m, couvercle, forme inconnue : 11 défauts sur 11 détectés. Le cas valide (cuve réelle sans anomalie, 38 écarts d'avant levés) reste à voir à la production ; non lancée.
