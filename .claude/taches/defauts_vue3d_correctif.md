<!-- ETDEL © 2026 — tâche : correctif du gel au chargement du décor et du dézoom en panorama (27/11/2026) -->
# Vue 3D : correctif du gel au chargement et du dézoom en panorama

Tu es l'agent `rendu3d` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Diagnostic fait : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_vue3d_manche.md` (lis-le d'abord). Choix tranchés par l'orchestrateur général : voie A pour les deux.

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (branche `chantier/defauts_phileas`). Rien ailleurs. Aucun commit, pas de `git stash`, aucun téléchargement. Fichiers permis : `poste/vue3d/decor_tuiles.gd`, `poste/vue3d/panorama.gd`, `poste/passerelle_3d.gd`. Une autre tâche peut toucher `poste/poste.gd` ou `reseau/` en même temps : n'y touche pas. `--sans-reglages` toujours.

## 1. Gel au chargement du décor (voie A)
`_choisir_placements` (`decor_tuiles.gd` vers 425) et `_poser` : un nombre borné de modèles de remarquables lus et posés par image, le reste à l'image suivante. Le plus petit changement complet. Remplace le `shortcut:` existant (vers 587) par un `shortcut:` qui dit la nouvelle limite et quand passer au `WorkerThreadPool`. Le nombre par image : choisis-le par la mesure (temps par modèle mesuré au diagnostic), commentaire `# ESTIME` avec sa méthode.
Preuve (au moins 3 passes avec fenêtre, petite, et 3 hors écran) : plus longue image pendant le chargement des 149 remarquables, et temps du lancement au décor complet, avant (diagnostic) et après. Si une image dépasse encore 100 ms du fait des remarquables, arrête-toi et dis-le avec la mesure.

## 2. Dézoom en panorama (voie A)
`_regler_projection` (`passerelle_3d.gd` vers 1305) : en panorama, grossissement jamais sous 1 (`maxf(grossissement(), 1.0)`), et la molette bornée de même pour qu'elle ne s'accumule pas au-delà. Une vue seule (sans panorama) garde son dézoom actuel.
Preuve : la configuration du diagnostic (trois écrans côte à côte, `--panorama`, dézoom poussé) : 0 erreur `p_size`, captures des vues assemblées avant/après dans `D:\CLAUDE_CODE\_SIMU\captures\vue3d_panorama\` ; une vue seule : dézoom inchangé.

## Lancement
Comme au diagnostic (serveur Pytheas `main`, `manche_eflexer_maquette.toml`, ports 47360/47361 ; 47300 est à ETDEL). Un seul Godot à la fois ; vérifie avant chaque passe qu'aucun autre Godot de `chantiers\defauts_phileas` ne tourne (une autre tâche y fait ses essais) ; tous tes processus arrêtés par PID après chaque passe. Si ETDEL tient une de tes fenêtres, laisse-la.

## Compte rendu
Section « Correctif » à la fin de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_vue3d_manche.md` : fichiers et lignes, mesures avant/après, `git diff --stat`. Réponds-moi en 10 lignes au plus.
