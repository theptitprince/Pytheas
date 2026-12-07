<!-- ETDEL © 2026 — cadre commun des tâches du monde du 30/11/2026 -->
# Cadre commun des tâches du 30/11/2026 (orchestrateur du monde)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

- **Ta copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\<nom de ta tâche>`, branche `chantier/<nom>`, tirée de a20a518 (monde f31e776bc272). Elle n'a pas de `build\`. Si un outil en a besoin, copie dans le `build\` de ta copie les seules entrées utiles. Source, en lecture seule : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\build\` (au repos, monde f31e776bc272) et `...\fusion_seine\monde_D\`. **Aucune jonction**, et rien n'est écrit hors de ta copie.
- **ETDEL essaie peut-être le simulateur aujourd'hui** : aucune chaîne lourde (`monde --controle`, `recette --monde`, `preuve`, `paquet --monde`). Le code, les essais et les passes de l'outil se font sur les seules zones qu'il faut.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis ta copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Règles du projet** : rien n'est inventé ; toute valeur a sa source citée, ou elle est marquée `# ESTIME` avec sa méthode. Pas de cas particulier pour un lieu : la règle s'écrit pour toutes les zones. Réemploie le code existant sans le recopier.
- **Preuve exigée** : chaque changement d'outil commun est prouvé, au choix :
  - les autres zones sortent aux mêmes octets, deux passes de l'outil changé, comparées à `fusion_seine\build\` ;
  - ou chaque changement est listé et justifié.
  Plus un petit essai de la règle.
- **Commit** sur ta branche :
  - `git add` de tes fichiers seuls ;
  - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
  - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
  - aucune mention d'outil, aucun Co-Authored-By, pas de push.
- **Captures** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\`, sans texte explicatif.
- **Compte rendu** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\<nom>.md`, 15 lignes au plus, références à la fin : le changement (`fichier:ligne`), l'essai, la preuve, ce qui change dans le monde, le commit, ce qui n'a pas été vérifié. Réponse finale en quatre lignes.
