<!-- ETDEL © 2026 — tâche : gels de la vue 3D en cours de séance, lecture des remarquables hors du fil principal, captures du panorama (27/11/2026) -->
# Vue 3D : gels de t = 23-30 s, remarquables lus dans le WorkerThreadPool, captures du panorama

Tu es l'agent `rendu3d` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Lis d'abord `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_vue3d_manche.md` (diagnostic et section « Correctif »).

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (branche `chantier/defauts_phileas`, 060d365). Rien ailleurs. Aucun commit, pas de `git stash`, aucun téléchargement. Sondes permises, retirées à la fin. `--sans-reglages` toujours.

## Dans cet ordre
1. **Attribuer les gels de 0,6 à 1,2 s vers t = 23-30 s** (passes k6 et w2 du correctif, aussi f2, f3, h3 du diagnostic ; hors des remarquables). Une passe de mesure (au moins 4 passes, avec et sans fenêtre) : sondes de durée sur `_process` des grands nœuds (client réseau, passerelle, décor, mer, ciel, feux, trafic) et sur les signaux reçus à cet instant (zone, paquet, fichiers secondaires, balisage, marée, trafic), pour dire qui prend la seconde. **Si la cause est hors du décor (`poste/vue3d/decor_*.gd`)**, arrête-toi et rends-moi la cause avec la mesure, sans corriger. Si elle est dans le décor, dis-la et continue.
2. **Remarquables lus dans le `WorkerThreadPool`** (voie B, accordée), comme les tuiles le font déjà dans `decor_tuiles.gd` (reprends leur mécanisme, n'en crée pas un second) : lecture et préparation du modèle (`_remarquable`, `modele_glb`, matériaux) dans un fil ; dans le fil principal, seulement la récolte, la duplication et l'ajout à l'arbre, sous le budget existant (`BUDGET_REMARQUABLES_US`). Garde la règle : rien qui touche l'arbre de scène hors du fil principal. Réécris le `shortcut:` (ou retire-le si la limite n'existe plus).
   Preuve (3 passes avec fenêtre, 3 hors écran) : plus longue image pendant le chargement, temps jusqu'au décor complet, comparés aux chiffres de la section « Correctif » ; aucune erreur de script ; sortie sur le code 0.
3. **Captures du panorama** avant (1de4d01^, soit `git stash` interdit : utilise `git worktree add --detach` d'une copie temporaire au scratchpad, retirée ensuite par `git worktree remove`) et après (copie de travail) : trois écrans côte à côte, `--panorama`, dézoom poussé, vues assemblées ; rangées dans `D:\CLAUDE_CODE\_SIMU\captures\vue3d_panorama\`.

## Lancement
Comme au diagnostic (serveur Pytheas `main`, `manche_eflexer_maquette.toml`, ports 47360/47361 ; 47300 est à ETDEL). Un seul Godot à la fois ; un agent `navires` peut faire des captures depuis la même copie en lecture (ports 47370/47371) : vérifie avant chaque passe qu'aucun autre Godot de `chantiers\defauts_phileas` ne tourne, sinon attends. Tous tes processus arrêtés par PID. Si ETDEL tient une de tes fenêtres, laisse-la.

## Compte rendu
Section « Gels et lecture en fil » à la fin de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_vue3d_manche.md`. Réponds-moi en 12 lignes au plus.
