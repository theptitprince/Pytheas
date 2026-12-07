<!-- ETDEL © 2026 — compte rendu de la tâche monde_zone_pdm_plans (agent monde_s57) -->
# Port 2000 : zones de PDM-PLANS ramenées dans l'emprise (25/11/2026)

**En bref.** Les zones de PDM-PLANS-0001 et -0003 sont coupées au contour du patch de port_2000 ; PDM-PLANS-0002 était déjà dedans. L'eau de port_2000 dans chaque plan ne change pas, la zone ne prend plus d'eau de le_havre. Maître, cellule XX5P2000 et dérivés gardent leurs octets : pas de nouvelle édition. Seule `config/zones/port_2000.toml` change.

## Choix
- Zone = zone d'avant ∩ contour du patch (`[emprise].contour`), sommets du contour repris, arrondis au cm, sommets alignés retirés. « Emprise » lue comme le contour du patch : le rectangle englobant chevauche le_havre.
- PDM-PLANS-0001 : 23 → 94 sommets (la zone suit désormais le contour du patch au Nord et à l'Est, que l'ancienne zone dépassait). Plus court n'est pas sûr sans lire l'eau : non cherché.
- Pièce isolée de terre seule (824,8 m², 604 969–605 031 / 471 586–471 612) retirée ; commentaire de la fiche mis à jour. Sommets hors emprise à moins de 0,2 m² d'arrondi.

## Surfaces
| Plan | Zone avant (ha) | Zone après (ha) | Eau de port_2000 avant = après (ha) |
|---|---|---|---|
| PDM-PLANS-0001 | 276,01 | 125,83 | 66,7594 (perdue 0,004 m²) |
| PDM-PLANS-0002 | 2,36 | 2,36 | 0,7838 |
| PDM-PLANS-0003 | 0,938 | 0,920 | 0,4591 (perdue 0,001 m²) |

- Eau de port_2000 = contour du patch moins l'union des LNDARE_A du maître. Couche `plans_eau` du maître : 66,759 / 0,784 / 0,459 ha, hors des nouvelles zones 0,000 m².
- Recouvrement entre les trois plans : 0 m².
- Eau de le_havre (emprise de le_havre moins ses LNDARE_A) dans les plans : 0,00 / 0,00 / 0,02 m² (arrondis) ; l'ancienne zone de PDM-PLANS-0001 en prenait 3,82 ha.

## Maître et cellules
- La zone ne découpe plus que la terre et l'eau hors patch : la couche `plans_eau` du maître n'a aucun objet qui change, le maître n'est pas touché (SHA-256 de `maitres/port_2000/maitre.gpkg` inchangé, d46529348d04…).
- Derives et exporteur `--zone port_2000`, deux passes : `build/enc/ENC_ROOT/XX5P2000.000` SHA-256 d7ccf36451f5… avant (passe à l'ancienne fiche) et après (passes 1 et 2), identique. Les `.gpkg` dérivés ne sont pas identiques octet à octet d'une exécution à l'autre, même à fiche constante (c54ddfc1… contre 2e586b46…) : comparés par contenu (couches, champs, géométries, valeurs), `derives.gpkg` 9a6ef4ea… et `derives_u4.gpkg` 14ee74c5…, identiques avant et après, passes 1 et 2.
- Aucune édition à prendre ; recette par zone non relancée (aucune cellule changée).

## Non fait, non vérifié
- Chaîne du monde non lancée ; `maree_cours_eau.py` et `maree/plans_eau.json` non touchés : la disparition de `masque-001` et de ses 1,24 ha n'est donc pas constatée, seulement attendue (le diagnostic annonce l'absorption par `masque-002`). Le moteur n'est pas rejoué.
- Les 94 sommets ne sont pas minimisés ; les `ecart` du maître (SORIND, geometry) ne sont pas relus.

## Références
Documents utilisés :
- tâche `.claude/taches/monde_zone_pdm_plans.md`, diagnostic `journal/monde_masque_port2000.md` ;
- `docs/30_monde.md` § 7.6.6, questions 65 et 68 ; `config/zones/port_2000.toml` ([emprise], [[plans_eau]]) ; maîtres `port_2000` et `le_havre`.

Documents utiles :
- `docs/30_monde.md` § 7.8.1 (éditions).
