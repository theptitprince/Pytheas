<!-- ETDEL © 2026 — journal monde_bati_reservoirs (agent monde_3d) -->
# Bâti : faîtage au MNS pour les réservoirs (question 73) — mesuré, pas appliqué
- **Changement : aucun, aucun commit.** La règle n'est pas dans `outils/monde_3d/bati.py` (3D, qui lit HEIGHT du maître) mais dans la production du maître : `outils/monde_s57/bati.py:481` (`mesure = None if ... or not o["cleabs"].startswith("BATIMENT")`, exclusion voulue, commentée l. 479 et l. 64) ; la règle elle-même l. 487 (écart > ECART_FAITE = 3 m sur le centile 95). Hors périmètre (monde_s57) et elle change les maîtres, que la tâche interdit de toucher ; la refaire en 3D recopierait la règle et romprait « le maître porte la mesure » (`extras.cuves` : sommet = HEIGHT + PM95).
- Patch à faire par monde_s57, puis regénérer les maîtres : l. 481 retirer le test `BATIMENT` ; l. 482 garder `haut` aux seuls bâtiments (sinon la règle relèverait aussi les cuves).
- **Mesure par l'outil** (`dessiner` réel, source patchée en mémoire, rien écrit ; faîtage m NM, p95 = centile 95 du MNS sur le cœur) :
| réservoir | faîtage avant | p95 MNS | faîtage après (outil) |
|---|---|---|---|
| LHV-SILTNK-0079 | 18,31 | 9,45 | 13,80 |
| PDM-SILTNK-0137 | 13,21 | 7,35 | 7,35 |
| PDM-SILTNK-0178 | 15,81 | 10,04 | 14,82 |
| PDM-SILTNK-0019 | 18,81 | 13,59 | 17,50 |
- Même compte que la question 73 : 1 au Havre, 3 à Port 2000, 0 à antifer et seine_estuaire. Différence : la règle du faîtage abaisse au p95 (0079 : −8,86 m, comme la question), puis la règle de la robe (l. 518, `Réservoir industriel` ≥ 314 m²) relève 0079, 0178 et 0019 à la robe mesurée (centile 98 près du mur) : le faîtage final est la robe, pas le p95 ; seul 0137 reste au p95. Antifer : cinq cuves passent sous le p95 de plus de 3 m (ex. 064329424, 31,54 → 8,36), la robe les relève, net sans changement de HEIGHT.
- Tuiles/.glb changés, deux passes, essai d'abaissement : non faits (rien n'a été appliqué). À prévoir une fois le maître regénéré : seuls les `.glb` de bâti des tuiles de ces 4 réservoirs changent.
- Non vérifié : seine_aval (20 réservoirs, non demandé) ; la fusion avec la règle `haut` ; le net nul d'antifer (HEIGHT égal à 0,01 près, non recompté un à un). Copie `reservoirs` : `build\` retiré ; des `mnt_maitre.tif` de `maitres\base*` y ont été copiés (ignorés par git).

Références : docs/30_monde.md question 73 et § 7.8.1 ; outils/monde_s57/bati.py ; outils/monde_3d/bati.py, bati_enrichi.py.
