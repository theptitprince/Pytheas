<!-- ETDEL © 2026 — tâche : correctif du plantage et de l'arrêt de l'ECDIS sur le monde manche (27/11/2026) -->
# ECDIS sur `manche` : correctif

Tu es l'agent `interface` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\interface.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Diagnostic fait : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_ecdis_manche.md` (lis-le d'abord).

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (branche `chantier/defauts_phileas`). Rien ailleurs. Aucun commit, pas de `git stash`, aucun téléchargement. Ne touche pas à `%APPDATA%\Godot\app_userdata\Phileas\ecdis.cfg` (fichier d'ETDEL) : lance tes essais avec `--sans-reglages`.

## À faire (deux changements, rien d'autre)
1. **Plantage dans `get_packet`** (`reseau/client_pytheas.gd`, `_fermer` vers 1394, `_ouvrir_udp` vers 1284) : après chaque `close()` du `PacketPeerUDP`, un objet neuf (`PacketPeerUDP.new()`) avant tout `bind()`. Un seul endroit si possible.
2. **Arrêt de 7 à 15 s au chargement des cartes S-57** (`_preparer_paquet` 1138-1140, `_livrer_fichier`) : plus jamais tout dans la même image. Lire et livrer les fichiers un par image (une file vidée d'un fichier par `_process`), lecture du fichier comprise. Mesure la plus longue image après : si un seul fichier dépasse encore 1 s, dis-le avec la durée et le fichier, sans aller plus loin (pas de thread sans mon accord).
- Pas de changement pour les bips (vraie alarme Crossing Safety Contour, question ouverte 41) ni pour le navire gardé à l'écran pendant une reconnexion (la coupure de séance disparaît avec le 2).

## Essai réel (hors écran, ports 47360/47361/47362 ; 47300 est à ETDEL)
Mêmes commandes que le diagnostic (serveur Pytheas `main`, scénario `manche_eflexer_maquette.toml`, `--sans-reglages`).
- ECDIS seul : 5 passes de 120 s : aucun plantage, aucune coupure de séance au serveur, plus longue image mesurée, cartes toutes lues (17 ou 36 selon le journal).
- Puis 2 passes ECDIS + vue3d + radar ensemble : aucun plantage.
- Une reconnexion forcée (serveur arrêté puis relancé pendant que l'ECDIS tourne) : pas de plantage.
- Un seul jeu d'essai à la fois ; arrête tous tes processus par leur PID après chaque passe.

## Compte rendu
À la suite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_ecdis_manche.md` (section « Correctif ») : fichiers et lignes changés, mesures avant/après (plantages, plus longue image, coupures), `git diff --stat`. Réponds-moi en 10 lignes au plus.
