<!-- ETDEL © 2026 — tâche : défauts de l'ECDIS sur le monde manche, reproduction et diagnostic (27/11/2026) -->
# ECDIS sur `manche` : plantage, bips au départ, navire propre qui disparaît — reproduire et diagnostiquer

Tu es l'agent `interface` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\interface.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`).

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (Phileas, branche `chantier/defauts_phileas`, depuis `main` 3f30e98, déjà importée). Rien ailleurs : ni `Phileas`, ni `Pytheas`, ni un autre chantier, ni `_SIMU_ESSAI`. Aucun commit, pas de `git stash`, aucun téléchargement. Sondes de diagnostic permises dans la copie, toutes retirées à la fin (`git diff` vide sauf correctif demandé plus tard).

## Ce qui est demandé : reproduire, mesurer, trouver la cause. Ne corrige rien.
1. **Plantage** : l'ECDIS a planté (« Program crashed with signal 11 », à 16,8 s) sur `manche`, en même temps qu'une vue 3D et un radar (journal `.claude\taches\journal\phileas_trafic_fluide.md`, lignes 93-120). Reproduis-le (seul d'abord, puis avec vue3d et radar si seul il ne plante pas ; au moins 3 passes par configuration), et trouve la cause : la pile du plantage (Godot console écrit le backtrace sur stderr ; essaie `--verbose`), le dernier message du journal, ce que l'ECDIS faisait à cet instant (lecture de cellule S-57, construction de maillage, thread, `call_deferred`, ressource libérée…).
2. **Trois fois « ECDIS buzzer : 3 bips (Alarm) » au départ** (journal `essai_exe_manche.md`, essai 4b) : quelle alarme les déclenche (nom, condition, valeurs), et est-ce ce qu'un ECDIS réel ferait dans cette situation (navire au départ, données pas encore reçues ?) ou un faux déclenchement.
3. **Navire propre qui disparaît** de l'ECDIS (`docs\20_instruments.md` ligne 175, « à reproduire d'abord ») : cherche les conditions (perte de position, zoom, changement de cellule, échelle, recentrage…) et dis si tu le reproduis.

## Comment lancer (hors écran, ports à toi : 47360/47361, radar 47362 ; le port 47300 est à ETDEL, n'y touche pas)
- Serveur, depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml --port-tcp 47360 --port-udp 47361 --duree 150 --sans-journaux` (attendre `PRET`). Jamais `python` nu.
- ECDIS : `"%GODOT_PYTHEAS%" --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas -- --serveur 127.0.0.1 --port-tcp 47360 --port-udp 47361 --navire propre --application ecdis --role ecdis --quitter-apres 120`
- vue3d : même ligne avec `--role vue3d --passerelle --quitter-apres 120` (sans `--application`) ; radar : `--application radar --role radar --port-radar 47362 --radar-essai emission=1`.
- Si le plantage ne vient pas hors écran, une passe avec fenêtre est permise (sans `--headless`, petite fenêtre), une seule à la fois.
- Le PC est partagé avec des chaînes lourdes : arrête tous tes processus (serveur, godot) après chaque passe, par leur PID. Note les PID.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_ecdis_manche.md` (en-tête ETDEL, terminé par les références) : pour chacun des trois défauts, reproduit ou non (combien de passes, quelles configurations), la preuve (lignes de journal, pile), la cause à la racine avec fichier et ligne, et le plus petit correctif complet que tu proposes (fichiers, lignes, sans le coder). Copie les sorties brutes utiles dans le scratchpad de ton choix et cite leur chemin complet. Réponds-moi en 15 lignes au plus.
