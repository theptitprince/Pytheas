ETDEL © 2026 — tâche : la vue 3D de Phileas affiche le monde en tuiles à jour (22/11/2026)

## But
La vue 3D de la cabine affiche le monde `manche` en tuiles tel que le produit aujourd'hui Monde (index au format 2, 187 tuiles, niveaux 9 à 15) ; une tuile neuve déposée dans le dossier du monde est prise au lancement suivant sans toucher au code (décision d'ETDEL, 22/11/2026 : au lancement seulement).

## Copie et données
- Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas`, branche `chantier/pyramide` (a2163cb). Godot 4.7.2 : commande `godot`.
- Monde à jour : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide\monde\manche\` (version 1c1ef0a3d43e). **Lecture seule** : un autre agent travaille dans `chantiers\pyramide` (code du serveur) ; n'y lance pas de serveur pendant cette tâche.
- Anciennes zones pour comparaison : `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\le_havre`, `port_2000` (lecture seule).
- Ne touche pas : `reseau/protocole.gd` (orchestrateur des défauts), ni aucun autre dossier que ta copie et `captures\monde_tuiles\`.

## À faire
1. `poste/vue3d/decor_tuiles.gd` ~l.209 exige `fichiers[0] == "terrain.glb"` : chercher `terrain.glb` dans la liste (une tuile d'eau peut ne pas en avoir). Vérifie qu'aucune autre hypothèse fragile du même genre ne reste sur le format 2 de l'index (niveaux, ordre, champs facultatifs).
2. `outils/verifier_tuiles_monde.gd` (ou l'outil existant équivalent) sur le monde à jour, sans écran : toutes les tuiles de l'index se chargent, aucune erreur ; temps et mémoire.
3. **Le Havre et Port 2000** : captures de la vue 3D depuis la passerelle de l'E-Flexer (mêmes points de vue pour l'ancien et le nouveau monde : avant-port du Havre, darse de l'Océan, Port 2000 entrée et quais) en ancien découpage et dans `manche` ; en particulier ce que montrent les 20 tuiles de niveau 15 sans `terrain.glb` au Havre (trou, eau, terrain du 13 ?). Captures dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\`, planche comparative en tête. Ne corrige rien côté monde : un manque est un défaut de production de Monde, à rapporter.
4. Commit sur `chantier/pyramide` de la copie : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français « Vue 3D : … » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf. Pas de push, pas de fusion.

Le chargement par le réseau (manifeste servi par Pytheas) sera éprouvé dans une tâche suivante, quand le serveur sera prêt.

## Règles
`CLAUDE.md` (Python calcule, Godot affiche ; repère dans `socle/repere.gd`) ; `docs/50_postes.md` pour la vue 3D. Scripts d'essai dans le scratchpad, sous-dossier `phileas_tuiles\`.

## Rapport
Dans `.claude\taches\journal\phileas_monde_tuiles.md`, 40 lignes au plus : correction (fichiers, lignes), résultat du vérificateur, constat Le Havre / Port 2000 avec les chemins des captures, commit, ce qui n'a pas été vérifié. Terminé par une liste de références.
