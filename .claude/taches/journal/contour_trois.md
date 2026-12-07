# contour_trois : `[contact]` des trois ferries (30/11/2026)

Commit 68c481d sur chantier/contour_trois : `demi_largeur_tableau` = 0,93 x B/2 (B publié), ESTIME, entre `[silhouette]` et `[apparence]`, même commentaire que l'E-Flexer.
Barfleur 10,83 m (B 23,3) ; Pride of Kent 13,16 m (B 28,3) ; Côte d'Opale 12,93 m (B 27,8).

Tests (.venv de la copie, pytheas.__file__ vérifié) : test_contact 86 passés ; test_estimation 41 passés, 0 sauté ; test_palette 44 passés, 1 xfail ; test_modeles_recus 59 passés, 1 xfail.
Sautés : en lancement brut, 45 (palette) et 12 (modèles reçus) sautés : `tests\navires\conftest.py` cherche `chantiers\docs\40_navires.md`, absent (docs est à `_SIMU\docs`). Rejoués avec un greffon pytest du scratchpad pointant DOCUMENT vers `_SIMU\docs\40_navires.md` : 0 sauté.
test_contact ne paramètre que E-Flexer et Coraggio : la même fonction de test a été appelée à la main pour les trois nouvelles fiches (réussie). Contour au bit près des navires sans la clé : couvert par les tests existants (86 passés).
