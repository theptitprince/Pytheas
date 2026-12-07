Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` de la **voie de la côte anglaise est**. Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra), puis les journaux `journal\monde_raccord_257_255.md` (points à corriger, décision du 29/11) et `journal\monde_chaine_257_255.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est`, branche `chantier/manche_angl_est`, recalée sur la tête de « monde » **a20a518**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scratchpad : `angl_est\suites\`.

**Aucune chaîne du monde** (`grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve` interdits) sans signal de l'orchestrateur. Pas de MNT refait. `derives` et l'exporteur seulement pour une preuve, avec sortie dans ton scratchpad si l'outil le permet ; sinon dans la copie, puis `build\` rétabli à l'identique (relevé sha256 avant/après). N'arrête que tes propres processus.

## Trois points, un commit chacun
1. **Fiches** `base_douvres`, `base_brighton`, `base_opale` : `[mentions].autres` complété des marégraphes de `[sources].nm_odn` (sources citées comme dans `base_hastings`) ; barrière de Rye replacée sur la rive (journal du raccord : 50,934° N, ou la plus petite correction fidèle, `# ESTIME` dite). Preuve : seuls `mentions.md` (et le maître si la barrière y est) changent ; aucun octet de MNT.
2. **M_COVR de XX3DOVER et XX3OPALE** (81,9 m², 7 mm sur 12 km le long de 1,40625° E) : bord commun posé sur les mêmes sommets, à la source (contour de la fiche ou outil de base, la plus petite correction), **pour la prochaine édition** : pas d'édition nouvelle ici. Preuve par un export d'essai : recouvrement 0 m², rien d'autre ne change dans les deux cellules. Si la correction touche un outil commun ou une autre fenêtre, arrête-toi et dis-le.
3. **Balisage** : `python -m outils.monde_s57.base_balisage --zone base_douvres --compter` puis `--zone base_brighton --compter` ; s'il trouve des objets, ajoute "shom_balisage" et "osm_overpass_manche" à `[mentions].registre` des fiches, comme les fiches déjà balisées de la tête. Ne pose pas le balisage toi-même : donne au compte rendu ce qu'il faut à la session du balisage (comptes par type, sources, commande).

N'écris que dans ta copie et ton scratchpad. Ne touche ni à `docs/`, ni au suivi, ni à `chantiers\3D`, ni à `outils/monde_socle/maree_*.py`, ni aux fiches des autres voies.

**Commits** sur `chantier/manche_angl_est`, un par point : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — voie anglaise est : … » ; aucune mention de l'outil, aucune ligne Co-Authored-By ; ni MNT ni donnée tierce ; arbre propre à la fin.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_angl_est_suites.md`, 12 lignes au plus : chaque point (changement, preuve, commit) ; ce qu'il faut à la session du balisage ; ce qui n'a pas été fait ou vérifié ; références. Réponse finale : cinq lignes avec les trois SHA.
