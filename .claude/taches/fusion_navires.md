<!-- ETDEL © 2026 — tâche fusion_navires (agent navires), 07/12/2026 -->
# fusion_navires : fusionner plages et chalutier, conformes

## Contexte
- Dépôt unique `D:\CLAUDE_CODE\_SIMU` (Pytheas, Phileas). Décision d'ETDEL du 07/12/2026 : toutes les branches en attente sont fusionnées, et le résultat doit être conforme.
- Tu travailles dans le chantier `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_navires`, branche `chantier/fusion_navires` (copie du dépôt entier). Tu y commites ; l'orchestrateur fusionnera dans `main`.
- Les branches viennent des anciens dépôts, rangées à l'ancienne racine : elles se fusionnent avec l'option de sous-dossier.

## À faire, dans l'ordre
1. `git merge --no-ff -X subtree=Pytheas pytheas/chantier/plages` (1 commit du 19/11 : points de vue des plages de manœuvre de 16 fiches, « mesurés sur les modèles »). Fusion sans conflit à blanc.
   - Les modèles ont été réimportés le 02/12 (largeur du manifeste mesurée, feux de côté sur le livet, étirement B fiche / B manifeste côté Phileas) : vérifier que les points de vue de chaque fiche tombent encore sur le bordé du modèle actuel ; corriger ceux qui ne tombent plus, en mesurant, sans inventer.
2. `git merge --no-ff -X subtree=Pytheas pytheas/chantier/chalutier` (5 commits du 18/11 : chalutier de 20 m, batayole retirée à l'import, vent réestimé, écriture des sorties d'import par fichier temporaire, réglage `retirer_pieces`). Un conflit : `Pytheas/navires/peche_chalutier_use/navire.toml`. Le résoudre en gardant ce que `main` a acquis depuis (réimport du 02/12) et ce que la branche apporte ; dire le choix.
3. `git merge --no-ff -X subtree=Phileas phileas/chantier/chalutier` (1 commit : pas des étiquettes de la jauge de régime). Sans conflit à blanc.
4. Si l'import d'un modèle est rejoué, le contrôler par `tests\outils\comparer_glb.py` (règle de `docs\40_navires.md`, réimport contrôlé) ; les modèles importés sont maintenant versionnés.

## Vérifications (résultats chiffrés au rapport)
- Depuis `Pytheas` du chantier : `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider -rfEs tests\navires tests\outils` puis la suite entière. Référence de `main` : 2862 passés, 0 échec, 9 sautés (8 de `test_depot.py`, 1 `essai_monde`), 13 xfail.
- Banc d'essais des navires dont la physique change (chalutier : vent réestimé) : `python -m pytheas.banc_essais --navire <id> --rapport --sortie enregistrements\rapports\<id>` ; dire ce qui change par rapport à avant. Aucun coefficient retouché pour faire passer un essai.
- Phileas : `godot --headless --path ..\Phileas --import` sans erreur, et le conning ouvert hors écran sur un navire à jauge de régime.
- Les fiches PDF et les vues ne sont refaites que si elles changent ; le dire.

## Règles
- Commits sous l'identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` (variables `GIT_AUTHOR_*` et `GIT_COMMITTER_*` à chaque commande), **sans aucune mention de l'outil ni co-auteur**. Rien n'est poussé. Pas de `git stash`.
- Ne pas toucher `Pytheas\monde_production\**`, `Pytheas\monde\**`, `docs\`, `CLAUDE.md`. Jamais `python` nu. Ne rien écrire dans `D:\CLAUDE_CODE\_SIMU_ESSAI`. Boîte du pare-feu Windows : refuser.
- Rien d'inventé : toute valeur a sa source, une mesure d'ETDEL, ou `# ESTIME` avec sa méthode.

## Rapport
`.claude\taches\journal\fusion_navires.md` (dans le chantier, commité) : ce qui est fusionné, conflits et choix, vérifications avec chiffres, ce qui n'est pas vérifié, ce qu'ETDEL doit juger à l'essai. Terminé par une liste de références.
