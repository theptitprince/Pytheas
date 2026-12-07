Règle ponytail ultra : fais le plus petit changement complet ; réutilise d'abord ce qui existe ; n'ajoute rien qui n'est pas demandé ; conteste toute partie injustifiée avant de la faire ; ton compte rendu finit par ce qui n'a pas été fait ou pas vérifié.
Règles et décisions appliquées à la lettre, sans cas particulier. Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle et note tes choix.

Tu es l'agent `environnement` de Pytheas (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\environnement.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_portes`, branche `chantier/maree_portes` (depuis `main` 11c9d65, ouverte par l'orchestrateur). Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` sur la copie ; vérifie que `pytheas.__file__` pointe dans la copie.

## Décisions (docs/10_physique.md § 5.8, « état des portes, décisions du 25/11/2026 » ; à lire)
- Une porte est **ouverte** si tout plan tenu (régime `ecluse`) de ses côtés a sa **marée libre au point `porte` de ce plan** (sa porte de référence) **strictement au-dessus de sa cote** (`PlanEau.niveau`, PM − 0,50 m), fermée sinon. Un côté « mer » ou un plan de régime `maree` n'impose rien. La même règle pour toutes les portes, portes sur un fleuve comprises (Tancarville : marche de 25 cm au plus, écart accepté).
- Le forçage par l'instructeur est **hors de ce lot** (il viendra avec le contact, lot L3) : ne code rien pour lui.

## But (lot L2)
Dans `pytheas/serveur/environnement/maree_monde.py` :
1. Lire la clé facultative `portes` de `plans_eau.json` (format 1 ; entrées `id`, `nom`, `segment` [[x,y],[x,y]] Lambert, `entre` [id, id ou "mer"], `mats` facultatif). Sans clé : aucune porte, tout comme avant. Un `entre` qui nomme un plan absent : ErreurMaree avec motif. Les plans multiparties s'appellent `<id>-<k>` : une porte vaut pour toutes les parties de son plan.
2. `PlanEau` gagne son identifiant ; une `Porte` immuable (id, nom, segment en (n, e), entre, mats) ; `MareeMonde` gagne `portes`.
3. Fonction pure `MareeMonde.portes_ouvertes(t) -> dict[id, bool]`, par la règle ci-dessus, en réutilisant `_eau_libre` (comme le fait déjà `evaluer` pour le niveau d'un plan).
4. Rien d'autre : ni forçage, ni protocole, ni publication, ni contact, ni Phileas (lots L3, L4, L5).

## Essais (dans `tests/environnement/`, forme des tests de `maree_monde` existants)
- Règle d'état sur un petit monde fabriqué (ou le fichier réel ci-dessous) : porte mer ouverte/fermée de part et d'autre de la cote, égalité stricte (au niveau de la cote : fermée), porte entre deux plans tenus, porte vers un plan `maree`.
- Niveaux identiques au bit près avec et sans clé `portes` (`np.array_equal` sur `evaluer`).
Fichier réel : `D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau\maree\plans_eau.json` (10 portes, commit b01e796), par `PYTHEAS_MAREE_ESSAI` sur ce dossier `maree` : donne sur un cycle, coefficients 45 et 95, les heures d'ouverture de chaque porte (pas de 5 min).
Suite rapide : `Pytheas\tests` recopié dans la copie, `monde\manche` copié de `Pytheas\monde\manche` (efface ces deux copies avant de finir, elles empêchent le retrait du chantier), `PYTHONPATH=<copie> PYTHONIOENCODING=utf-8 python -m pytest -m "not lent" -q -p no:cacheprovider` ; échec connu : `test_monde_carte_radar.py::test_bati_du_radar_sur_les_emprises_des_buisgl[manche]`. Le test neuf : laisse une copie dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\tests_maree_portes\` (tests/ est ignoré par git).

## Limites
Fichier : `pytheas/serveur/environnement/maree_monde.py`. Ni protocole, ni `zone.py`, ni Phileas, ni `docs/`. N'arrête que tes propres processus. Aucune cabine.

## Commit
Identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Pytheas, travail en cours vers 0.29.0 — marée du monde : portes d'écluse lues, état dérivé (niveaux inchangés) » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_portes_l2.md`, 20 lignes au plus, avec le tableau des heures d'ouverture, terminé par ce qui n'a pas été fait ou vérifié puis les références. Réponse finale : trois lignes, avec le commit.
