<!-- ETDEL © 2026 — tâche de recette : temps réel ×1 au quai 41 avec vue3d ouverte, PC au repos (29/11/2026, avant la chaîne de 9 h de « monde ») -->
Tu tournes sans personne pour te répondre. Lis `.claude\taches\recette_commun.md` (règles), `journal\recette_f3.md` (mesure ×1 au quai 41 sans fenêtre, scénario `q41_v0.toml` du scratchpad `f2`) et `journal\recette_retard_chargement.md` (sondes du lanceur, scratchpad `retard`). Mesure seulement, rien n'est codé. Copies : Pytheas `chantiers\recette` et Phileas `chantiers\recette_phileas`, à avancer d'abord par l'orchestrateur sur `main` (Pytheas 38d4631, Phileas 21049af). Ports 47970/47971.

## Avant
Relève la charge du PC : CPU total, processus lourds (`Get-Process` trié par CPU et mémoire). PC au repos = aucune chaîne du monde en marche ; sinon, note-le et rends compte avant de mesurer.

## Mesure
E-Flexer posé au quai 41 sur `manche`, serveur réel à ×1, une `vue3d --passerelle --champ 75` hors écran ouverte dès la préparation (chargement du décor pendant la pause), puis exercice déclenché : 150 s à l'arrêt, puis 150 s en manœuvre lente (pas 0,08 en mode manœuvre) le long de la face. Relevé : temps simulé contre temps réel ; `duree_pas_moyenne`, `duree_pas_max`, durée de construction des états ; `anomalies.jsonl` (épisodes de retard : nombre, durée, maximum) ; durée du chargement du décor ; charge CPU pendant. Verdict clair : ×1 tenu ou non. Si non tenu PC au repos : **bloquant**, cause cherchée (sondes du lanceur) et rendu immédiat.

Journal `journal\recette_x1_quai41.md`. Tout arrêté à la fin (PID), aucun processus restant. Compte rendu court.
