<!-- ETDEL © 2026 — tâche : deux corrections de relecture sur chantier/defauts_phileas avant fusion (27/11/2026) -->
# Deux corrections de relecture avant fusion

Tu es l'agent `interface` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\interface.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`).

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (branche `chantier/defauts_phileas`, 980d5fb). Fichiers permis : `socle/carte_s57/carte_s57.gd` et, pour le point 2 seulement, `poste/vue3d/decor_tuiles.gd` (`_recolter`). Aucun commit, pas de `git stash`, aucun téléchargement. Sondes retirées à la fin. `--sans-reglages` toujours.

## 1. Cellule sans aplat reconstruite à chaque `_draw` (`carte_s57.gd` vers 836)
Une cellule dont les aplats sont vides garde `aplats == null` : elle est reconstruite à chaque `_draw` et `_a_refaire = true` force un rendu complet de la couche à chaque redessin. Corrige par un marqueur « construit » distinct de `aplats` (remis à faux quand `_aplats_a_refaire` impose de tout refaire), le plus petit changement.
Dis si une des 36 cellules de `manche` est dans ce cas (lesquelles). Mesure, par une sonde temporaire, le nombre de rendus complets de la couche par seconde avant et après, sur une passe ECDIS de 60 s sur `manche`.

## 2. `_recolter` (`decor_tuiles.gd`) : remarquable récolté sans racine
Si `racine == null` à la récolte d'un remarquable, le modèle est libéré mais `_en_lecture[chemin]` reste posé ; il n'est plus jamais relu. Retire l'entrée dans ce cas. Rien d'autre.

## Essai
Serveur depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml --port-tcp 47360 --port-udp 47361 --duree 200 --sans-journaux`. ECDIS : `"%GODOT_PYTHEAS%" --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas -- --serveur 127.0.0.1 --port-tcp 47360 --port-udp 47361 --navire propre --application ecdis --role ecdis --sans-reglages --quitter-apres 60`. Puis une passe vue3d (`--role vue3d --passerelle --quitter-apres 60`) : décor complet, aucune erreur de script. Un seul Godot à la fois ; processus arrêtés par PID.

## Compte rendu
Section « Relecture » à la fin de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_ecdis_manche.md`. Réponds-moi en 6 lignes.
