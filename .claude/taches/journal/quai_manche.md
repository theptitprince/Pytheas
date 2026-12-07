# Compte rendu — essai « à quai » repointé sur le monde manche (agent scenarios, 23/11/2026)
- Fichier : `chantiers\quai_manche\tests\scenarios\test_trafic_a_quai.py` (avec `__init__.py` et `conftest.py` copiés de `Pytheas\tests\scenarios`, hors git) ; `pytheas/` non touché, aucun commit.
- Lecture : fixture unique `manche` = `Pytheas\monde\manche\monde.json` par son chemin (`charger_zone`), fiches `zone = "manche"` ; `zone_monde` et la fixture `port_2000` retirées, le cas Le Havre lit la même fixture.
- Relevé par le code (comparaison des faces `OUVRAGE` de `port_2000` éd. 3 et de `manche`) : toutes les faces des cas sont identiques au cm (Atlantique 4 × 191,5 m, Amériques, 164, 174, 41, Pierre Callet). Les faces qui ont bougé sont ailleurs : Quai du Cameroun, quai 182, Quai de Marseille, quai 186, Quai Renaud.
- Positions et caps : inchangés (mêmes faces). Numéros repris au FIDN du monde : quai 174 → `quai 30000174`, 164 → `quai 30000164`, 41 → `quai 20000041`.
- Marée fixe `maree_m = 4,79` gardée : ZH à −4,79 m du NM dans `niveaux` de `manche`, comme avant.
- Cas gardés tels quels : 17 sur 17 (dont 2 paramétrés), aucun retiré. Écarts mesurés (1,45 m au 164, 1,15 m aux Amériques), refus du 174 et au-delà de 5 m, empreinte du navire en transit : inchangés sur `manche`.
- Résultat : 17 passés, 0 sauté, 19,6 s. Aucun n'est marqué `lent` ; les plus longs : dix minutes à quai 5,9 s, rejeu 3,5 s, chargement du monde 3,8 s (une fois).
- Défaut serveur : aucun vu.
- Le « 28,95 m » du quai 174 (commentaire) n'est plus revérifié sur `manche` : noté « mesuré sur l'édition 3 ».

Références — utilisés : tâche `.claude/taches/quai_manche.md` ; `pytheas/commun/zone.py` (`charger_zone`) ; `pytheas/banc_essais/scenarios/manche_eflexer_maquette.toml` ; `Pytheas\monde\manche\monde.json` (`niveaux`). Utiles : `docs/50_postes.md` § 9.3 ; journaux `trafic_a_quai_1.md` à `_4.md`, `instructeur_0_30_0.md` (le journal `trafic_quai_ecart_et_genes.md` cité par la tâche n'existe pas).
