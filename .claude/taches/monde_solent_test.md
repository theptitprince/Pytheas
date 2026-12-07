<!-- ETDEL © 2026 — tâche monde_solent_test (voie ouest de la côte anglaise, 01/12/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles : `monde_voies_regles.md`.

**Échéance** : remise à « monde » avant **14 h 30**, pour la préparation de sa chaîne E à 15 h. Aucune chaîne lourde : pas de `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette` ni preuve. Un seul calcul à la fois.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie de travail, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : scratchpad, sous-dossier `angl_test\`.

À lire : les journaux `monde_base_253_171.md` (§ eau et coutures), `monde_wootton_254_172.md`, `monde_complements_254_171.md`. Lis aussi la fiche `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253_171\config\zones\base_southampton.toml` et ses `[[fonds.chenaux]]`, sans y écrire.

## Décisions du général (01/12/2026), telles quelles
1. **Chenal de la Test dans base_solent.** Le chenal de Southampton du Solent distribué garde un seuil à 7,10 m. Pose dans `base_solent` le même axe à 12,6 m (Pub 191) que `base_southampton`, aux mêmes valeurs et à la même source, pour la part de l'axe qui est dans la fenêtre du Solent. Il doit rejoindre l'axe à 12,6 m déjà posé dans le Solent, sans seuil entre les deux.
2. **Red Funnel Terminal 1** (Southampton, eau dans `base_solent`) : relie-le à la profondeur de son poste dans le tableau des postes de la Pub 191, comme à Portsmouth. Cite la source et son zéro ; axe et largeur sont `# ESTIME`.

## A. Solent : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_171` (branche `chantier/manche_angl_ouest_171`, 004e26f)
- Les deux ajouts dans `config/zones/base_solent.toml`.
- MNT de `base_solent` en deux passes aux mêmes octets. Dis combien de mailles changent, où, et de combien.
- `derives --zone base_solent` : groupe 1 ok, et « carte jamais plus profonde que le MNT » ok.
- Coutures `base_wight base_solent` et `base_brighton base_solent` : la mer doit être égale au bit.
- Contrôle : le long de l'axe, plus aucune maille au-dessus de −12,6 m sous le ZH du lieu jusqu'aux postes ; Red Funnel T1 est relié au large à la BM.
- Refais la revue des bouées du Solent sur ce MNT, avec le script de `scratchpad\angl_wootton\` : compte par verdict.
- Commit : « Monde, travail en cours vers 0.29.0 — tuile 9/254/171 : chenal de la Test à 12,6 m et Red Funnel Terminal 1 au fond publié ». Puis **arrête-toi et rends le compte rendu A** : c'est la remise de 14 h 30.

## B. Southampton, après A seulement : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253_171` (branche `chantier/manche_angl_ouest_253_171`, ab00803)
- **Lymington** : prolonge le chenal à 2,2 m (eOceanic) à travers le goulet à 0,30 m, jusqu'à la mer reliée.
- **SCT 5** : relie-le à la profondeur de son poste dans la Pub 191.
- MNT de `base_southampton` en deux passes ; dérivés ; couture avec `base_solent` sur le MNT du Solent de A (la Test doit être égale au bit) ; couture avec `base_poole` mesurée comme en phase 1.
- Contrôle : les ferries de Lymington (2,3 m) et chaque poste simulé sont reliés au large à la BM.
- Commit : « Monde, travail en cours vers 0.29.0 — tuile 9/253/171 : Lymington et SCT 5 aux fonds publiés, couture de la Test ».

Commits : identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By, jamais de `mnt_maitre.tif` ni de donnée tierce. Ne touche ni à `base.toml`, ni à `base_hastings.toml`, ni à `docs/`, ni aux outils communs. N'arrête que tes propres processus. Pas de push.

## Comptes rendus
- **A** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_solent_test.md`, 12 lignes au plus : ajouts et sources, mailles changées, empreinte du MNT, dérivés, coutures, liaisons, bouées, commit, ce qui n'a pas été fait ou vérifié.
- **B** : ajoute-le au même journal, 10 lignes au plus.

Références à la fin. Réponse finale après A : cinq lignes. Reprends B sur mon message.
