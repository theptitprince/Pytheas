Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (les deux voies y sont fusionnées, monde construit et contrôlé ; l'orchestrateur te donne le commit et la version au lancement). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Les deux voies travaillent dans `chantiers\manche_nord` et `chantiers\manche_sud` : n'y écris pas, n'arrête pas leurs processus.

À lire : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_256_173.md` (le défaut), `monde_outils_tuile.md` ; `docs/30_monde.md` § 7.10 et 7.12.1.

## Le défaut
`outils/monde_3d/monde.py`, `preparer` (l. 139-143 environ) mesure la palette du sol lointain (`sol.lointain`) sur la boîte de toutes les tuiles de la zone. Chaque tuile qui agrandit cette boîte change les couleurs de quelques classes de 1/255 et donc l'image du sol de **toutes** les tuiles, alors que `monde --tuile` ne refait que le lot et ses voisines : le monde scellé devient un mélange, non reproductible (91 `terrain.glb` à la tuile 9/256/173). Chaque tuile neuve des deux voies le referait.

## À faire
- La plus petite correction à la source : la palette se mesure sur une emprise fixe, indépendante des tuiles du monde. Défaut proposé par Fable : l'emprise des dalles de la BD ORTHO (ou des sources que lit déjà la mesure). Dis l'emprise retenue et pourquoi elle ne bougera plus quand la base s'étendra jusqu'à Dunkerque et Cherbourg (et ce qui arrive aux tuiles hors de cette emprise).
- Chiffre ce qui change, une fois : classes et écarts de couleur, nombre d'images et de `terrain.glb` refaits.
- Rejoue le monde entier : `monde --controle` (complet), `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, puis de nouveau `paquet --monde --controle` : la version ne doit plus changer (disque = manifeste). Vérifie ensuite qu'une tuile neuve ne change plus la palette : `monde --sortie <scratchpad>` avec une tuile de 9 de plus dans une copie de `config/monde.toml` passée hors dépôt (ou le moyen le plus simple que l'outil permet), et compare la palette.
- Rien d'autre : ni la recette, ni `derives.py`, ni les fiches, ni les maîtres, ni `docs/`, ni `outils/monde_socle/maree_*.py`.

**Commit** sur `chantier/3D` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français commençant par « Monde, travail en cours vers 0.29.0 — palette du sol lointain sur une emprise fixe : » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_palette_sol.md`, 12 lignes au plus : cause, correction (fichier, lignes), emprise retenue, ce qui change, monde, recette, preuve, commit. Termine par les références. Réponse finale : cinq lignes.
