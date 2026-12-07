<!-- ETDEL © 2026 — tâche de recette A3 : cabine sur main -->
Tu tournes sans personne pour te répondre. Lis d'abord `.claude\taches\recette_commun.md`, `CLAUDE.md` (commandes), `journal\essai_exe_manche.md`, les journaux `defauts_phileas`, `defauts_ecdis_manche`, `defauts_vue3d_manche` et ceux des consoles (`grep -il "clignot\|console" .claude\taches\journal\*.md`). Ports : 47970/47971.

## Point 4 : cabine
Lancement comme ETDEL : `python -m pytheas --scenario manche_eflexer_maquette --cabine` (regarde ce que `--cabine` ouvre et avec quels arguments ; s'il impose le port 47300, prends plutôt le serveur seul sur tes ports et les rôles séparés, et note-le), puis les rôles séparés : `conning`, `vue3d`, radar, ECDIS, `tout_en_un`. Pour chacun : chargement sans erreur (stderr et journal), capture réelle hors écran, vue de passerelle `--champ 75`. Consoles : plus de clignotement du pupitre (captures successives à ~100 ms d'intervalle comparées ; sinon « à voir par ETDEL »). Sortie propre de chaque rôle (code de sortie, pas d'erreur, aucun processus restant). Vérifie aussi `--navire eflexer` contre `--navire propre` (`poste\arguments.gd` et le comportement), en constat seulement.

Journal : `journal\recette_a3.md`. Compte rendu court au retour : verdict par rôle, défauts avec cause et chiffre.
