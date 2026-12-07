<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_decisions_gels (agent monde_recette) -->
# Seine aval : dossier de décision des gels 2 et 3, réduit au gel 2 (27/11/2026)
Copie `chantiers\seine_aval` (00ac1c3), lecture seule ; aucun commit, aucun `.pyc` ni `.aux.xml` écrit. Le dossier a été réduit en cours de tâche sur l'ordre de l'agent principal (ETDEL a tranché les gels 2 et 3) : gel 2 seul, pour mémoire. Scripts : scratchpad `seine_aval_decisions\` (`commun.py`, `gel2.py`, `inv.py`, `mesures_gel2.json`).

**Fichiers dans `build/`** (carte 7419 dessous, jamais diffusés), tous regardés, avec échelle, Nord vrai et légende :
- `D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\apercus\seine_aval\gels\gel2_1_ensemble.png` : limite de l'estran, cellule contre carte, 647 points, 46 côté sûr, 9 côté non sûr, deux amas encadrés, chenal dragué, bouées.
- `...\gels\gel2_2_amas_1_points_1_a_6.png` et `...\gels\gel2_3_amas_2_points_7_a_9.png` : vue de l'amas et un zoom de 30 m par point, avec l'écart tracé et chiffré.

**Fichiers dans `captures`** : aucun (planches du gel 3 et texte `gels_2_3_decisions.md` annulés avant d'être écrits).

**Mesures refaites sur la cellule** (les 9 points du journal du gel 2 retrouvés à 0,01 m près) :
- tous les points sont sur la rive gauche, en face de Saint-Jean-de-Folleville ;
- amas 1 (points 1 à 6) : à 137 m du bord du chenal dragué, à 209 m de l'axe, à 93 m de la bouée R9 ; estran plus étroit de 6,0 à 8,7 m sur 25 m de rive ; 474 m² d'estran de la carte mis en eau ;
- amas 2 (points 7 à 9) : à 157 m du bord du chenal dragué, à 228 m de l'axe, à 207 m de la bouée R9 ; écart de 6,0 à 6,4 m sur 12 m de rive ; 713 m² d'estran de la carte mis en eau dans la vue ;
- fond sous les points : 0,11 à 0,34 m sous le ZH.

**Non fait** : les planches du gel 3 et le texte de décision (annulés). Les planches des trois pieux et du pylône sont à faire plus tard, une fois posés.

**Non vérifié** : le grain de l'image de la carte, environ 10 m, estimé à l'œil contre l'échelle (l'image est recalée à 5 m). Les surfaces mises en eau sont comptées dans la vue de 140 × 100 m seulement. L'étiquette « Radicatel » des amas vient du secteur du journal, alors que les points sont sur la rive gauche.

## Références
**Documents utilisés** : la tâche `.claude/taches/monde_seine_aval_decisions_gels.md` ; les journaux `monde_seine_aval_gel2.md`, `monde_seine_aval_navigation.md` et `monde_seine_aval_terre.md` ; `config/zones/seine_aval.toml` ; `outils/monde_s57/releve_carte.py`, `apercu.py`, `fonds.py` et `navigation.py` ; la cellule XX5RADPJ de `build/enc` ; le scratchpad `seine_aval_gel2\non_surs.json` et `vues.py` ; la carte 7419 du SHOM recalée ; le module géo de Pytheas (convergence).
**Documents utiles** : `docs/30_monde.md` (§ 7.6.4 et 7.8) ; `.claude/agents/monde_recette.md`.
