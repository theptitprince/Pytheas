<!-- ETDEL © 2026 — journal de la tâche radar_depart_etude (agent capteurs, 25/11/2026) -->
# Radar au départ sur `manche` : cause et voies (étude, aucun code, aucun commit)
## Cause chiffrée (S1 : `lots_47332.csv`, `depots.csv`, `fenetres_47332.csv`, bilans `serveur.log` ; code 20418bf)
**La construction des fenêtres n'est pas la cause.** Chronologie de C 1,5 M p1 ; C 6 M et Cm p1 sont pareils. Temps comptés depuis le premier dépôt.
1. **La grossière se construit dans la boucle elle-même.** `traiter("exercice")` → `preparer_exercice` (`processus.py:846-848`, `:811`) construit la grille du monde entier : 4222×5685 cases au pas de 61 m, en 9,7 à 10,6 s. Sur `le_havre`, il faut 0,12 s pour 600×1200 cases. Le temps passe dans `grille.py:165-212`, sans profil.
2. **La file garde les plus vieux instantanés.** Elle est pleine après 5 s (`TAILLE_FILE` 50, `:89`). `_envoyer` jette alors les **nouveaux** (`queue.Full` → `jetes`, `:254-257`), à l'inverse de ce que dit le commentaire `:89`. Le bilan compte 55 à 65 instantanés « jetés (file pleine) ».
3. **Le premier lot part sur une image vieille de 5 s.** À 10,33 s, la boucle vide la file (`:897-905`), soit 49 sautés au bilan du processus. Elle calcule sur le dernier instantané qui y reste : le pas 350, déposé à 4,76 s. L'image a donc **5,6 s de retard** (C) et 6,6 s (Cm). C'est tout le retard mesuré.
4. **Le lot suivant rattrape un tour entier.** L'écart avec le pas précédent vaut 280 pas, d'où 2048 rayons (`:482-483`). Le lot dure 410 ms (C) et 742 ms (Cm). Ce sont les « lots de 370 à 740 ms ».
5. **Les fenêtres ne viennent qu'ensuite.** Fenêtre de 5 m : départ à 10,8 s, 5,4 à 7,8 s. Fenêtre de 20 m : 1,5 à 1,8 s. Pendant les deux : 0 à 3 sautés et des lots de 79 ms au plus, hors reste du rattrapage. Processeur du fil sur horloge : 0,78 à 1,02. Le lot calcule ; le verrou ne pèse presque pas.
- **Ce que compte le harnais (écarts de pas entre lots) : 57 à 76 sautés, soit les jetés du serveur plus le reste du rattrapage.** C p1 : 55 + 3 = 58. Cm 6 M p1 : 65 + 6 + 2 = 73. Les 49 vidés avant le premier lot ne figurent qu'au bilan du processus (52 = 49 + 3).
- **Témoin : Cm 6 M p2, la voie A par hasard.** Pendant le vidage des 50 vieux (pas 95 à 340), un frais est arrivé : le pas 665. L'écart de 64 égale les 64 jetés. Bilan : **0 sauté**, lot de 101 ms au plus, image en retard de 128 ms au plus, **constructions comprises**.
## Voies (la recommandée en tête)
**A. Vider et attendre un instantané frais quand la file était pleine** (recommandée).
- Au vidage (`:897-905`) : s'il a pris TAILLE_FILE instantanés, aucun lot ; on attend l'instantané suivant, qui est frais puisque le serveur a jeté les nouveaux.
- Cette place couvre aussi un décrochage de plus de 5 s en route : `radar_fenetre_fine.md` relève des lots de 6 à 9 s.
- Variante plus étroite : purger dans `traiter`, après `preparer_exercice`.
- Diff : `processus.py`, environ 4 lignes.
- Gain, celui du témoin p2 : image en retard de 5,6–6,8 s → environ 0,13 s ; lots de 370–740 ms → aucun ; sautés au départ 57–76 → 0 (jetés du serveur hors image). Le premier lot étant frais (`en_retard` faux), la fenêtre de 5 m démarre tout de suite.
- Coût et risque faibles. L'écran reste sans image pendant les 10 s de la préparation, comme aujourd'hui.
- Octets : chaque rayon a les mêmes octets pour un instantané donné. On n'émet plus les 82 rayons vieux de 5 s ni le tour de rattrapage. Le départ dépend déjà de l'horloge. Rien ne change au rejeu de la physique ni en régime.
**B. Préchauffage : rien n'est émis avant les deux premières fenêtres** (en plus de A).
- Pendant la première construction : lot avec `replace(reglages, emission=False)`, qui pose `position`, puis `dernier` remis à None. Environ 8 lignes.
- Gain seulement visuel : la côte n'est plus tracée à 61 m puis à 5 m. Côté sautés, le témoin p2 en a déjà 0 avec A.
- Coût : première image environ 20 s après l'exercice, bien en deçà de la chauffe réelle (3 min, notice BME).
- Question ouverte 22 (défaut : ni chauffe ni ACCEPT) : **décision d'ETDEL**. Les premiers rayons viendraient des fenêtres.
**C. Grossière précalculée, par la grille du monde (§ 7.9.4) ou en cache.**
- Préparation 10 s → moins d'1 s ; la file ne se remplit plus ; octets identiques si le tableau est le même.
- Contrat du monde : agent principal et Monde, plus de 40 lignes sur deux dépôts. Profil à faire d'abord.
**D. Construire dans un processus fils** (écartée).
- Le verrou ne ralentit pas le lot (point 5) et p2 a 0 sauté pendant les constructions.
- Coût : un spawn et le transfert de `donnees["monde"]` (relief) à chaque construction.
## Non fait, non vérifié
- Pas de cProfile : la lecture et les traces de S1 ont suffi. La part du relief dans les 10 s n'est pas mesurée.
- A et B ne sont ni codées ni mesurées. Le gain vient du seul témoin p2 (S2 non relue, aucune charge). Aucun processus n'a été lancé.
## Références
Utilisés : `CLAUDE.md` ; `docs/20_instruments.md` § 6.3 et question 22 ; journaux `radar_latence_mesure.md`, `radar_fenetre_fine.md`, `radar_a_la_demande.md` ; `radar/processus.py`, `radar/grille.py` (copie `chantiers\radar_latence`) ; harnais `rl_serveur.py` ; `series\S1` (C, Cm à 1,5 et 6 M, p1 et p2). Utiles : `series\S2` ; notice BME (UG 2.2–2.11, chauffe) ; `docs/30_monde.md` § 7.9.4.
