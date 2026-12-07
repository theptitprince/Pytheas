Règle ponytail ultra : fais le plus petit changement complet ; réutilise d'abord ce qui existe ; n'ajoute rien qui n'est pas demandé ; conteste toute partie injustifiée avant de la faire ; ton compte rendu finit par ce qui n'a pas été fait ou pas vérifié.
Règles et décisions appliquées à la lettre, sans cas particulier. Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle et note tes choix.

Tu es l'agent `environnement` de Pytheas (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\environnement.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_portes`, branche `chantier/maree_portes` (tête a932b9c : lot L2, `MareeMonde.portes` et `portes_ouvertes(t)` dans `pytheas/serveur/environnement/maree_monde.py`, fusionné avec `main` afea661). Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` sur la copie ; vérifie que `pytheas.__file__` pointe dans la copie.

## But (lot L4, diff du protocole accordé par l'orchestrateur général le 25/11/2026)
Publier l'état des portes d'écluse au poste instructeur dans le message `champs` (vérité, jamais en cabine hors mode labo, comme le reste de `champs`).
1. `pytheas/commun/PROTOCOLE_RESEAU.md`, § 6 `champs`, une ligne au tableau, telle quelle :
   `| portes | tableau d'objets `{id, nom, ouverte, segment}` | facultatif (`[]`) | (0.29.0) portes d'écluse de la zone (`plans_eau.json`, clé `portes`), **vérité** : `id`, `nom` chaînes ; `ouverte` booléen, état dérivé à l'instant de l'instantané (docs/10_physique.md § 5.8 : ouverte si tout plan tenu de ses côtés a sa marée libre, à sa porte de référence, strictement au-dessus de sa cote) ; `segment` : deux points `[n, e]` du plan de calcul (m) |`
   Le champ est **absent** (pas `[]`) quand la zone n'a pas de portes : messages de la zone d'essai et des zones sans portes identiques au bit près.
2. `pytheas/commun/protocole.py` : lecture, contrôle et forme canonique de `champs.portes`, dans la forme exacte des autres champs facultatifs de `champs` (`zones`, `ports`).
3. `pytheas/serveur/publication_champs.py` (ou là où `champs` est rempli) : le champ depuis `portes_ouvertes(t)` du modèle de marée de l'instantané, `segment` en (n, e) depuis `Porte.segment`.
4. `exemples_protocole/` : un exemple `champs` avec `portes` (et son « lu » s'il y a cette forme), dans la forme des exemples existants.
Rien d'autre : ni `zone`, ni `zone.py`, ni forçage, ni Phileas (le miroir `protocole.gd` est fait dans la copie Phileas par un autre agent, lot L5).

## Preuves
- Messages `champs` de la zone d'essai identiques au bit près avant et après (même scénario, même pas ; méthode dite).
- Essai du protocole aller-retour (lecture → forme canonique → lecture) avec `portes`, dans la forme des essais de `protocole` existants ; refus d'un `segment` mal formé.
- Un instantané `champs` réel avec portes : `PYTHEAS_MAREE_ESSAI` sur `D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau\maree` si un serveur ou un essai peut le prendre ; sinon dis comment tu l'as montré.
- Suite rapide : `Pytheas\tests` recopié dans la copie (les tests neufs de L2 sont dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\tests_maree_portes\` : recopie-les aussi), `monde\manche` copié de `Pytheas\monde\manche` ; `PYTHONPATH=<copie> PYTHONIOENCODING=utf-8 python -m pytest -m "not lent" -q -p no:cacheprovider`. **Efface les copies de `tests` et `monde\manche` avant de finir** (elles empêchent le retrait du chantier), sans toucher aux fichiers suivis par git (`monde/essai/` en est). Les tests neufs : copie dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\tests_maree_portes\`.

## Limites
Fichiers : `PROTOCOLE_RESEAU.md`, `protocole.py`, `publication_champs.py` (ou le module qui remplit `champs`), `exemples_protocole/`. N'arrête que tes propres processus. Aucune cabine.

## Commit
Identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Pytheas, travail en cours vers 0.29.0 — protocole : état des portes d'écluse dans champs (portes, vérité, poste instructeur) » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_portes_l4.md`, 15 lignes au plus, terminé par ce qui n'a pas été fait ou vérifié puis les références. Réponse finale : trois lignes, avec le commit.
