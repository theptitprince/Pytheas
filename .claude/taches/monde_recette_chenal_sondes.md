<!-- ETDEL © 2026 — tâche monde_recette_chenal_sondes (agent monde_recette) -->
# Recette : un chenal à sondes jugé d'un seul côté

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra : la plus petite modification.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête d3ca289.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Fichiers** : tu ne modifies que `outils/monde_recette/recette.py`, plus son test s'il en a un. Ne touche à rien dans `build\`. Ne lance pas la recette du monde : l'orchestrateur la relance.
- **Contexte** : le diagnostic est dans `.claude\taches\journal\monde_cote_chenal_honfleur.md`, et la consigne dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.6.4. La ligne 312, accordée à la 314, dit que dans un chenal à sondes les fosses sont gardées et que DRVAL1 est la moindre profondeur. L'orchestrateur général a donné son accord le 25/11/2026.

## À faire
1. Dans `recette.py:1157-1168` (contrôle « Cotes », fonds dragués) : pour un DRGARE d'une fiche dont `[fonds].sondes_dans_dragues` est vrai, juge un seul côté. L'échec est une maille moins profonde que la cote de plus de `TOL` (5 cm), comme `outils/monde_s57/fonds.py:672`. Tout le reste reste jugé à plat comme avant, sans changement : les autres fonds dragués, les plates-formes, les fiches sans la clé.
2. **Trace dans le rapport, en information, non arrêtante** : pour chaque étendue jugée d'un seul côté, le nombre de mailles plus profondes que la cote et l'écart maximal. Attendu pour SES-DRGARE-0005 : 20 046 mailles, 3,38 m.
3. **Un test ou une assertion du cas**, sur le modèle des tests de la recette s'il y en a ; sinon, une petite fonction pure assortie d'asserts :
   - une maille 6 cm plus haute que la cote doit échouer ;
   - une fosse de 3 m plus profonde doit passer ;
   - un DRGARE sans la clé, avec une fosse de 3 m, doit échouer comme avant.
   Lance ce test.
4. **Commit** sur `chantier/fusion_seine` :
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push ;
   - en-tête ETDEL présent.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_chenal_sondes.md`, 15 lignes au plus, références à la fin. Il donne :
- le diff résumé, avec `fichier:ligne` ;
- le test et son résultat ;
- le commit.

Réponse finale en trois lignes.
