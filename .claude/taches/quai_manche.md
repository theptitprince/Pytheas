<!-- ETDEL © 2026 — tâche : essai « à quai » repointé sur le monde manche -->
# Essai « à quai » repointé sur le monde `manche`

Tu es l'agent `scenarios` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\scenarios.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Personne pour te répondre : décide et note tes choix.

**Constat (orchestrateur du monde, 23/11/2026)** : ETDEL ne garde que le monde `manche` ; les zones `le_havre` et `port_2000` (édition 3) vont être retirées. L'essai hors git `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\scenarios\test_trafic_a_quai.py` (490 lignes, statut « à quai » du trafic) lit ces deux zones par leur chemin (`zone_monde`, fixtures `port_2000`, `test_a_quai_le_havre`) et ses positions et faces viennent de l'édition 3. Dans `manche` (édition 4), les bassins sont entrés dans les maîtres et cinq faces de quai de Port 2000 ont bougé de 3,6 à 10 m (vers x 605 420–605 655 Lambert Manche).

## À faire
Repointe l'essai sur `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche` (lu par son chemin, comme aujourd'hui ; regarde comment le serveur charge un monde au format de la pyramide : `pytheas/commun/zone.py`, et un scénario `manche_*` de `pytheas/banc_essais/scenarios/`). Garde chaque cas et ce qu'il vérifie ; reprends les positions, caps et numéros de quai d'après les faces de `manche` (relevées par le code, jamais de mémoire). Un cas qui n'a plus de sens dans `manche` : dis-le, ne l'invente pas.
Copie de travail, **la seule où tu écris** : `D:\CLAUDE_CODE\_SIMU\chantiers\quai_manche` (Pytheas, branche `chantier/quai_manche`, depuis `main`) ; le test va dans `tests\scenarios\test_trafic_a_quai.py` de la copie (non suivi par git). Le code de `pytheas/` ne change pas : si l'essai montre un défaut du serveur sur `manche`, rapporte-le sans le corriger. `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` = la copie, `pytheas.__file__` contrôlé ; jamais `python` ni `py` nus. Aucun commit, pas de `git stash`, aucun téléchargement ; rien dans `Pytheas` ni les autres chantiers.

## Contrôles
L'essai repointé passe en entier sur la copie, sans saut (dis combien de cas, et lesquels sont « lents »).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\quai_manche.md`, 15 lignes au plus : cas gardés, repris, retirés, positions nouvelles et leur source, résultat, défaut serveur éventuel, références en fin. Réponse finale : quatre lignes au plus.

## Références
Utilisés : journaux `trafic_quai_ecart_et_genes.md`, `instructeur_0_30_0.md`. Utiles : `docs/50_postes.md` § 9.3 (statut « à quai »).
