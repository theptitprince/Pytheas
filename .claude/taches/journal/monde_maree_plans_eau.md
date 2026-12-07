<!-- ETDEL © 2026 — journal de la tâche monde_maree_plans_eau (agent monde_socle) -->
# Marée : plans_eau.json depuis les fiches (`chantier/maree_plans_eau`)
`plans_eau()` lit `[[plans_eau]]` (zone ∪ prolongement ; parties en `<id>-<k>`) et `[[portes]]` des fiches des maîtres ; `porte_mer()` applique la règle du 24/11/2026 (BFS par le graphe des « entre », sur la mer avant le fleuve, plus petit id à égalité, ValueError sans porte mer). Retirés : `porte()`, lecture gpkg des plans. Essai : `outils/monde_socle/maree_plans_eau_essai.py` (passé). Python : `Monde\.venv` (pyogrio absent de celui de Pytheas) ; `build\` relié par jonction à celui de `chantiers\maree_seine` le temps du lancement, ôtée ensuite.

| plan | régime | ha | porte (portes franchies, côté) | point écrit |
|---|---|---|---|---|
| HBF-PLANS-0001 | ecluse | 963,96 | HBF-PORTE-0001 (2, mer) ; 0005 (1) est sur le fleuve, écartée | 608903,03 / 470513,47 |
| HBF-PLANS-0002 | ecluse | 3,57 | HBF-PORTE-0001 (1, mer) | idem |
| HBF-PLANS-0003 | ecluse | 1,08 | HBF-PORTE-0001 (3, mer) ; égalité avec PDM-PORTE-0001 (3), plus petit id | idem |
| PDM-PLANS-0001 | ecluse | 276,01 | PDM-PORTE-0001 (2, mer) ; égalité avec PDM-PORTE-0003 (2) | 604788,73 / 471313,18 |
| PDM-PLANS-0002 | ecluse | 2,36 | PDM-PORTE-0001 (1, mer) | idem |
| PDM-PLANS-0003 | ecluse | 0,94 | PDM-PORTE-0003 (1, mer) | 604956,33 / 471650,49 |
| bief-way-28590322 | niveau_fixe +2,701 m NM | 144,63 | sans objet | sans objet |

Tous les résultats attendus sont ceux de la règle. Contre fa36d9d : un seul plan (PDM-PLANS-0001, 68 ha, porte Ouest du sas) devient six, issus des fiches ; HBF-PLANS-0001 compte le prolongement du canal de Tancarville ; masques de 2 à 4 (780 ha à 779), deux restes de 1,2 et 0,6 ha où les zones des fiches ont laissé un peu d'eau de maître (non traités, hors tâche). Biefs et fleuves.json inchangés.
Non fait : contrôles `--controle` et images (le moteur de Pytheas n'a pas relu le fichier) ; PM à la porte non évaluée.

## Références
Utilisés : la tâche ; `docs/10_physique.md` § 5.8 ; `config/zones/havre_bassins.toml`, `port_2000.toml` ; `maree_monde.py` (Pytheas).
Utiles : journal `monde_maree_seine`.
