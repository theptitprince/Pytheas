<!-- ETDEL © 2026 — tâche : message clair quand --navire ne désigne aucun navire du scénario (27/11/2026) -->
# `--navire` inconnu : un message clair, rien de plus

Tu es l'agent `interface` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\interface.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`).

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (Phileas, branche `chantier/defauts_phileas`). Rien ailleurs. Aucun commit, pas de `git stash`, aucun téléchargement. Ne touche pas à `poste/ecdis/` ni à `poste/vue3d/` sans me le dire (d'autres correctifs y passent).

## Défaut
Un exe Phileas lancé avec `--navire <nom absent du scénario>` (ex. `eflexer` quand le navire joué s'appelle `propre`) ne suit aucun navire et le radar n'envoie rien, sans aucun message (`.claude\taches\journal\essai_exe_manche.md`, « Constats » ; `docs\50_postes.md` vers 694).

## À faire
1. Trouve où le nom demandé est confronté à la liste des navires que le serveur annonce (session, `poste/arguments.gd`, réseau) : un seul endroit, commun à tous les rôles et applications (conning, vue3d, ECDIS, radar).
2. Dès que la liste des navires est connue et que le nom n'y est pas : un message d'erreur clair au journal (`push_error`, en anglais si c'est montré à bord, en français s'il ne va qu'au journal, selon la convention déjà suivie dans le fichier) qui nomme le navire demandé et les navires disponibles ; et, si une fenêtre est ouverte, le même texte visible à l'écran par le moyen d'affichage d'erreur qui existe déjà dans Phileas (n'en crée pas un nouveau). Pas de repli automatique sur un autre navire, pas de nouvelle option.
3. Le plus petit changement ; aucun cas particulier par rôle.

## Essai réel (hors écran, ports 47360/47361 ; 47300 est à ETDEL)
- Serveur, depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml --port-tcp 47360 --port-udp 47361 --duree 90 --sans-journaux` (attendre `PRET`).
- `"%GODOT_PYTHEAS%" --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas -- --serveur 127.0.0.1 --port-tcp 47360 --port-udp 47361 --navire eflexer --role conning --quitter-apres 30` : le message doit apparaître ; puis `--navire propre` : aucun message, navire suivi comme avant.
- Un seul Godot à la fois ; arrête tous tes processus par leur PID après l'essai.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_navire_inconnu.md` (en-tête ETDEL, terminé par les références) : fichier et lignes changés, extrait de journal avant et après. Réponds-moi en 10 lignes au plus.
