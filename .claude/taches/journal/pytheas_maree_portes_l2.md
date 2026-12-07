# pytheas_maree_portes_l2 — portes d'écluse lues, état dérivé (agent environnement, 25/11/2026)
Fait (`maree_monde.py` seul, commit 6908d6c) : clé facultative `portes` de `plans_eau.json` lue en `Porte` immuable (segment et mâts passés de (x, y) Lambert en (n, e)) ; `PlanEau.id` (dernier champ, défaut "") ; `MareeMonde.portes` ; `portes_ouvertes(t)` : ouverte si chaque plan `ecluse` d'un côté (et chacune de ses parties `<id>-<k>`) a `_eau_libre` à son point `porte` strictement au-dessus de `niveau`, même expression qu'`evaluer`. `entre` vérifié contre tous les plans du fichier (régime `maree` compris), « mer » admis ; plan absent ou segment illisible : ErreurMaree avec motif. `evaluer` inchangé.
Choix : un plan `niveau_fixe` n'impose rien (la tâche ne nomme que le régime `ecluse` ; il n'a pas de point `porte`) ; une porte sans côté tenu est toujours ouverte.
Essais (`tests/environnement/test_maree_portes.py`, copie dans `journal/tests_maree_portes/`) : 8 passent (monde fabriqué : cote de part et d'autre, égalité fermée, deux plans tenus, côté `maree` et `niveau_fixe`, parties ; fichier réel b01e796 : 10 portes, plan absent refusé, `evaluer` au bit près avec et sans `portes`, chaque porte s'ouvre et se ferme à 45 et 95). Suite rapide : 2464 passent ; 2 échecs dans `test_radar_grille_cache.py` (`meme_monde` absent), les mêmes sans ce changement, car les tests de `Pytheas\tests` sont en avance sur 11c9d65 ; l'échec connu `test_bati...[manche]` n'est pas apparu.

Heures d'ouverture sur un cycle (h après la PM de Brest, pas de 5 min ; une fenêtre par cycle) :

| Portes | Coef. 45 | Coef. 95 |
|---|---|---|
| HBF-PORTE-0001, 0002, 0004, 0005, 0006 | 3,83 à 7,42 h (220 min) | 4,17 à 7,42 h (200 min) |
| HBF-PORTE-0003, PDM-PORTE-0001 à 0004 | 3,83 à 7,42 h (220 min) | 4,25 à 7,42 h (195 min) |

Non fait (hors lot) : forçage, protocole, publication, contact, Phileas. Non vérifié : lancement réel (aucune porte dans `monde\manche` livré) ; pas de 5 min, bornes à ±5 min près.
Références : docs/10_physique.md § 5.8 (décisions des 24 et 25/11/2026) ; `.claude/taches/pytheas_maree_portes_l2.md` ; `chantiers/maree_plans_eau/maree/plans_eau.json` (b01e796) ; `outils/monde_socle/maree_cours_eau.py` (ids `<id>-<k>`, l. 596).
