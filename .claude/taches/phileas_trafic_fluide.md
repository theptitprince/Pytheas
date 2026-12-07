Tâche `phileas_trafic_fluide` (orchestrateur général, 25/11/2026) — agent `rendu3d`.

## Défaut (ETDEL, essai du 15/11/2026 environ, vue 3D)
Les navires de trafic avancent par bonds, « comme si leur position n'était calculée qu'une fois par seconde ». Le navire joué est fluide.

## Diagnostic (lecture du code, 25/11/2026)
- Pytheas calcule le trafic à chaque pas de 20 ms et le publie à 10 Hz, dans le même message que le navire joué (`PERIODE_ETATS`, `commun/protocole.py`). Rien à 1 Hz côté serveur. **Rien à changer dans Pytheas.**
- Phileas interpole le navire joué (`poste/interpolateur.gd`, `poste.gd` l.1159-1162, 555-569) mais pose le trafic brut à la réception : `passerelle_3d.gd`, `_poser_autre` (l.1988-2000), appelé par `recevoir_etat` (l.887-902).
- Écart non expliqué : 10 Hz dans le code, « une fois par seconde » à l'essai.

## À faire
1. **Mesurer d'abord** : serveur réel (`.venv\Scripts\python.exe -m pytheas.serveur` avec un scénario portant du trafic, depuis ta copie ou `D:\CLAUDE_CODE\_SIMU\Pytheas`, jamais `_SIMU_ESSAI`) et une cabine Phileas hors écran ; relever la cadence réelle des états de trafic reçus (intervalle moyen et maximal sur 60 s). Si elle n'est pas de 10 Hz, arrête-toi et dis-le : la cause est ailleurs.
2. **Corriger dans Phileas seulement**, par l'`Interpolateur` existant, un par navire de trafic : `_poser_autre` y ajoute l'état au lieu d'écrire `noeud.transform` ; la pose interpolée est appliquée à chaque image (fonction `poser`, déjà appelée par image) ; interpolateur créé et supprimé avec le nœud du navire ; historique vidé au changement d'exercice comme pour le navire joué. Les sillages (`_sillages.suivre`) suivent la position affichée, pas la brute.
3. Carte du poste instructeur et de la cabine (`carte_2d.gd`, l. 381-390) : pose brute à 10 Hz constatée le 25/11/2026, laissée (saut de 0,5 m par message à 10 nœuds, sous le pixel ; ETDEL n'a vu le défaut que dans la vue 3D). À reprendre s'il y voit un bond.
4. Ne pas toucher : ECDIS et radar (une cible AIS ne bouge qu'à son message, un écho qu'au passage de l'antenne : c'est l'appareil réel), feux et marques, protocole, Pytheas.

## Cadre
- Copie neuve du dépôt Phileas : `git -C D:\CLAUDE_CODE\_SIMU\Phileas worktree add D:\CLAUDE_CODE\_SIMU\chantiers\trafic_fluide_phileas -b chantier/trafic_fluide` (depuis `main`, 1923334), puis `godot --headless --path <copie> --import`. N'écris nulle part ailleurs.
- Règle 2 : interpolation d'affichage seulement, aucune physique, aucun modèle.
- Ponytail ultra : le plus petit changement complet, réemploi de l'`Interpolateur` tel quel, rien d'autre.
- Contrôles : lancement hors écran sans « SCRIPT ERROR » ; preuve chiffrée que la position affichée d'un navire de trafic change à chaque image (écart maximal entre deux images à 15 nœuds, avant et après).
- Commit sur `chantier/trafic_fluide` : identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` par variables d'environnement (`GIT_AUTHOR_*`, `GIT_COMMITTER_*`), message « Phileas, travail en cours vers 0.29.0 — … », aucune mention de l'outil, aucun Co-Authored-By. Pas de fusion dans `main`, pas de push, rien dans `_SIMU_ESSAI`.
- Rapport dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_trafic_fluide.md`, terminé par ce qui n'a pas été fait ou vérifié et par la liste des références.
