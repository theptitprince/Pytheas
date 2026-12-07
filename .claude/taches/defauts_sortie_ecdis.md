<!-- ETDEL © 2026 — tâche : plantage de l'ECDIS à la sortie (0xC0000005), reproduction et diagnostic (27/11/2026) -->
# ECDIS : plantage à la sortie (0xC0000005) — reproduire et trouver la cause

Tu es l'agent `interface` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\interface.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Contexte : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_ecdis_manche.md` (diagnostic et correctif 937226f).

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (branche `chantier/defauts_phileas`, 937226f). Rien ailleurs. Aucun commit, pas de `git stash`, aucun téléchargement. Sondes permises, toutes retirées à la fin (`git status` vide). `--sans-reglages` toujours.

## Défaut
L'ECDIS hors écran sur `manche` (`--quitter-apres N`) sort sur le code 0xC0000005 dans 3 passes sur 13, stderr vide même avec `--verbose`. Existait avant 937226f.

## À faire (ne corrige rien)
1. Dis d'abord si la sortie de l'ECDIS est la même que quand on ferme la fenêtre (même chemin de code) : le défaut touche-t-il ETDEL ?
2. Taux par configuration, au moins 6 passes chacune, courtes (30-40 s) : ECDIS sur `manche` ; ECDIS sur la zone `essai` ; ECDIS sans serveur (connexion qui échoue) ; vue3d et conning sur `manche` (même durée). Tu en tires ce qui est nécessaire au plantage.
3. Localise par bissection : sondes `print` + `flush` (stdout) dans `_exit_tree`/`_notification(NOTIFICATION_WM_CLOSE_REQUEST/PREDELETE)` et la fonction de sortie de `--quitter-apres`, pour voir jusqu'où va la sortie ; pistes à vérifier : thread non attendu (`Thread.wait_to_finish`), `WorkerThreadPool` encore actif, ressource ou `Image`/`ImageTexture` libérée pendant un dessin, `PacketPeerUDP`/`StreamPeerTCP` fermés après la libération du nœud, `quit()` appelé pendant `_process` avec des `call_deferred` en attente. Une passe avec la console Godot de débogage (`--debug` ou `-d`) est permise.
4. Le plus petit correctif complet que tu proposes (fichiers, lignes, sans le coder), à la racine.

## Lancement (ports 47360/47361 ; 47300 est à ETDEL)
Serveur depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml --port-tcp 47360 --port-udp 47361 --duree 600 --sans-journaux` (zone `essai` : `--scenario pytheas\banc_essais\scenarios\essai_radar_trafic.toml --zone essai`). Un serveur peut servir plusieurs passes Godot successives. ECDIS : `"%GODOT_PYTHEAS%" --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas -- --serveur 127.0.0.1 --port-tcp 47360 --port-udp 47361 --navire propre --application ecdis --role ecdis --sans-reglages --quitter-apres 35`. Code de sortie relevé à chaque passe. Un seul Godot à la fois ; tous tes processus arrêtés par PID à la fin.

## Compte rendu
Section « Plantage de sortie » ajoutée à `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_ecdis_manche.md` : tableau des taux, jusqu'où va la sortie, cause avec fichier et ligne (ou ce qui est exclu si elle n'est pas trouvée), correctif proposé. Réponds-moi en 12 lignes au plus.
