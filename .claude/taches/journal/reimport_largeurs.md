<!-- ETDEL © 2026 — réimport des modèles après les largeurs publiées -->
# Réimport des trois ferries après les largeurs publiées

> **Consigne (orchestrateur général, 01/12/2026) : tant que la cause du changement des `.glb` au réimport n'est pas tranchée, personne ne réimporte un modèle (`importer_modele --fiches`).**

Résultat : **réimport annulé, état restauré** (étape 4 : les `.glb` ont changé).

- Sauvegarde et SHA-256 avant : scratchpad `reimport\avant\<id>\`, `sha_avant.txt`. `git status --short navires\` avant : vide.
- Outil : `importer_modele --fiches ferry_barfleur ferry_cote_d_opale ferry_pride_of_kent` (version 0.29.0), sortie normale, aucun autre fichier écrit hors `navires\<id>\` repéré.
- Après : `manifeste.json` et `modele_importe.glb` changés pour les trois ; `navire.toml`, `vues.json`, `vue_*.png` identiques.

| navire | .glb avant | .glb après |
|---|---|---|
| ferry_barfleur | 3C031ACB…DDBB3D1 | 35C93CF5…0FA85 |
| ferry_cote_d_opale | F074AEA9…E0771 | 05DA17A3…F9F2 |
| ferry_pride_of_kent | 93F1D454…BAD2 | 5B06352D…B873 |

Diff des manifestes (hors dates, durées, version 0.27.0 → 0.29.0, LOD en secondes) :
- barfleur : B 22.63 → 23.3 ; `haut_flanc_milieu` 20.609 → 20.192 ; points `cote_babord/tribord` y ±11.315 → ±11.15, z 15.63 → 18.348, sous 15.33 → 18.048, borde 11.315 → 11.15 ; textes d'étapes.
- cote_d_opale : B 25.55 → 27.8 ; texte d'échelle (largeur de coque 25.55 m pour B = 27.80, −8.1 %).
- pride_of_kent : B 28.88 → 28.3 ; `cote_babord/tribord` y −13.94/+14.19 → −13.9/+14.15 ; texte d'échelle (+2.1 %).

Les `.glb` changent parce que l'échelle « uniforme » et les points de bordé/flottaison sont recalculés (barfleur : z des côtes, flanc) ou parce que l'outil (version 0.29.0) n'est pas reproductible à l'octet : non tranché. Restauration copiée sur place (liens physiques gardés) ; SHA-256 revenus à `sha_avant.txt` (`sha_restaure.txt`). `git status --short` : vide. Tests non lancés (état restauré = état de départ, `test_manifeste_coherent_avec_la_fiche` toujours en échec).

Suivi git : seul `navires/<id>/navire.toml` est suivi pour chaque navire ; `.glb`, manifeste et vues ne le sont pas, aucun commit attendu.

## Références
- `.claude\taches\journal\largeurs_publiees.md`
- `docs/40_navires.md`
