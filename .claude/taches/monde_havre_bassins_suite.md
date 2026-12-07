Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57`. Tu **reprends** le maître neuf `havre_bassins` (code HBF, rang 101, cellule XX5LHBAF), là où l'agent précédent s'est arrêté, après le squelette.

La tâche de référence reste `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_havre_bassins.md` : lis-la en entier (règles, Ponytail ultra, commits, compte rendu). Lis ensuite son journal, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_havre_bassins.md` : il dit ce qui est fait. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\havre_bassins`, branche `chantier/havre_bassins`, commit fccb2d2.

## Décisions de l'orchestrateur sur l'arrêt précédent
1. **Repère de gel** : `havre_bassins-gel-1` est retiré (un gel ne se pose qu'au bout des étapes du § 7.8.1). Repose-le au bon moment, une fois la cellule faite.
2. **MNT dans git** : suis la convention des maîtres de zone. `maitres/havre_bassins/mnt_maitre.tif` se versionne, comme ceux de `le_havre` et de `port_2000`. L'interdit de la tâche ne vise que les MNT de base et les vues de carte.
3. **Canal à l'Est de x = 612 100**, où le plan à 1 m s'arrête : ton défaut est retenu. Prends les vues de secours au niveau 9 que tu as listées (Lambert-93, y = 6 933 350 ; x = 499 000, 500 750, 502 500, 504 250 et 506 000) et lis-y les sondes. Là où la carte ne dit rien, applique la règle du § 7.6.4, et dis la surface et la cote. Le nota 2 du plan se lit et se cite.
4. **27 ouvrages sous la PM95**, à la cote de l'eau (+2,18 m NM) : c'est un défaut du premier jet, car l'arête OSM est en retrait du bord. Les quais se refont au détail, selon la règle 4 du § 7.5.2 et le § 7.6.3 (arête à mi-hauteur), comme à `port_2000`. Aucun quai de commerce ne doit rester à la cote de l'eau. Dis ceux qui restent sous la PM95, avec leur cause.
5. **171,6 m² d'eau hors de tout plan** : à fermer, sans eau ni hors plan ni dans deux plans.
6. **Couche `plans_eau` de `port_2000`** : on n'y touche pas dans cette tâche. Elle n'est lue que par `maree_cours_eau.py`, et l'orchestrateur la traitera avec celui de la marée.
7. **`havre_bassins` dans `embouchure_seine`** : remets-le dans les maîtres de la zone dès que son MNT et sa cellule existent. Ensuite, rejoue `pyramide --monde --controle`.

## À faire, dans l'ordre
Fonds (relevé RasterMarine, étendues draguées par coupes), quais au détail, dérivés, exporteur, aperçu, `releve_carte --cellule`, deux passes aux mêmes octets, raccords à 0,0 m² avec `port_2000`, gel 1. Puis le monde, points 7 et 8 de la tâche de référence. Si tu manques de place, arrête-toi entre deux étapes, commite ce qui est cohérent et écris l'état exact dans le journal.

**Commits et compte rendu** comme la tâche de référence. Le journal se réécrit en entier, sans historique. Réponse finale : cinq lignes.
