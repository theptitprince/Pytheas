Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `rendu3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). **Contrôle et étude, sans rien modifier** : copie Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas` (branche `chantier/pyramide`), monde `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide\monde\manche` (version 9b60e0a48c5f), lus seulement ; aucun commit.

## Le constat d'ETDEL (18/11/2026) : « sans couleur de sol, c'est dur à estimer pour le lointain »
Sur les captures `D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\21_` à `23_`, la terre paraît blanchâtre de près comme de loin. Monde livre une image du sol de 1 024 px dans chaque `terrain.glb` (matériau `terrain_emerge`), aux couleurs mesurées sur la BD ORTHO dans les maîtres habillés ; hors des maîtres, terre et estran en couleurs du Havre, `# ESTIME` (compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_sol_decor.md`).

## Questions
1. L'image du sol arrive-t-elle à l'écran ? Lis `poste/vue3d/decor_tuiles.gd` et `tuiles.gdshader` (`avec_texture`, `texture_sol`), et vérifie sans fenêtre (script de contrôle dans ton scratchpad, ou `outils/verifier_tuiles_monde.gd` lu) que la texture du `terrain.glb` de quelques tuiles (15, 13, 11, 9) est bien prise par le matériau, à quelle couleur moyenne, et ce qui la blanchit à l'écran (éclairage, brume, falaise, couleur multipliée).
2. Aux niveaux 11 et 9 (le lointain), que montre l'image (couleurs, part de terre « ESTIME ») ?
3. Ce qu'il faudrait pour un sol lointain lisible, sans photoplacage (§ 7.9.5 de `docs/30_monde.md`) : correction côté vue si la cause est là ; sinon, côté Monde, classes d'occupation du sol d'une source ouverte (OSM `landuse`/`natural`, BD TOPO) aux couleurs mesurées sur la BD ORTHO ; avec le plus petit changement et qui le ferait.

Captures de diagnostic éventuelles dans `D:\CLAUDE_CODE\_SIMU\captures\monde_sol_lointain\` ; si tu ouvres une fenêtre, ferme tous les processus lancés. Godot : `%GODOT_PYTHEAS%`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_sol_lointain.md`, 25 lignes au plus : réponses, cause, proposition, références. Réponse finale : six lignes au plus.
