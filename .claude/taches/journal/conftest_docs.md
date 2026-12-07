# conftest_docs (copie chantiers\conftest_docs, main dd55d96)
Corrigés (tests\ ignoré par git, à recopier dans Pytheas\tests) : tests\navires\conftest.py (docs\ à côté du dépôt, sinon deux niveaux au-dessus ; DOCUMENT lu une fois), tests\noyau\conftest.py (PHILEAS : même repli, test = project.godot).
Preuve : test_palette 44 ok + 1 xfail, test_modeles_recus 59 ok + 1 xfail, 0 sauté ; noyau test_depot 9 ok, test_protocole 466 ok, 0 sauté (avant : Phileas absent).
Sautés restants (zones absentes de la copie, par nature) : test_boite_zone:51 (1), test_maree_portes:86-109 (4, chemin codé en dur chantiers\maree_plans_eau\maree), test_quai_monde:158 (3, manche), test_monde_carte_radar:27/53/61 (5), test_monde_pyramide:90/103 (4), test_trafic_a_quai:502 (17 : le_havre 4, manche 9, port_2000 4), test_maree_etat:46 (1) = 35.
Non corrigés : test_maree_zh_lieu.py:19 et test_trafic_a_quai.py:21 pointent en dur _SIMU\Pytheas\monde\manche (absolu, existe : passent/tournent depuis la copie, mais lisent le dépôt principal, pas la copie).

## Suite : tests sur les données de leur copie
Fichiers à recopier dans Pytheas\tests (depuis chantiers\conftest_docs\tests\) :
- environnement\test_maree_portes.py : MAREE = monde\manche\maree du dépôt où le test tourne (depuis __file__) ; PLANS = MAREE.parent / "plans_eau.json" (le fichier est à la racine du monde, pas dans maree\) ; raison de saut explicite avec le chemin.
- environnement\test_maree_zh_lieu.py : RACINE relatif au dépôt, raison de saut explicite.
- scenarios\test_trafic_a_quai.py : MONDE relatif au dépôt.
- navires\conftest.py et noyau\conftest.py (voir plus haut).
Résultats (un fichier à la fois, monde manche copié) :
- test_maree_portes : 11 réussis, 0 sauté (les 4 tests du fichier réel des plans d'eau l. 86, 101, 109 passent, code inchangé).
- test_maree_zh_lieu : 6 réussis, 0 sauté.
- test_trafic_a_quai : 26 réussis, 8 sautés : le_havre absent (4), port_2000 absent (4) ; les 9 tests manche tournent.
Sauts restants : ces 8 ; test_boite_zone, test_quai_monde, test_monde_carte_radar, test_monde_pyramide, test_maree_etat non relancés depuis la copie du monde manche (certains ne sautent probablement plus).
