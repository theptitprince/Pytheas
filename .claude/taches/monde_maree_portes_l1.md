Règle ponytail ultra : fais le plus petit changement complet ; réutilise d'abord ce qui existe ; n'ajoute rien qui n'est pas demandé ; conteste toute partie injustifiée avant de la faire ; ton compte rendu finit par ce qui n'a pas été fait ou pas vérifié.
Règles et décisions appliquées à la lettre, sans cas particulier. Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle et note tes choix.

Tu es l'agent `monde_socle` (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie Monde `D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau`, branche `chantier/maree_plans_eau`. Commence par y fusionner la tête actuelle de `chantier/3D` (`git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau merge chantier/3D`, attendu en avance rapide ; sinon arrête et dis pourquoi). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie (`python -m outils.monde_socle.…`) ; `build\` relié le temps du lancement si besoin, comme les fois d'avant (`.claude\taches\journal\monde_maree_plans_eau.md`), lien ôté ensuite.

## But (lot L1 de l'étape 2 des portes d'écluse, docs/10_physique.md § 5.8, décisions du 25/11/2026)
Livrer les portes à Pytheas dans `maree/plans_eau.json`, **sans changer de format** : clé facultative neuve `portes` au premier niveau, à côté de `plans` et `masques`. Le lecteur actuel de Pytheas (`pytheas/serveur/environnement/maree_monde.py`, `_construire`) ignore les clés inconnues : un moteur actuel lit le fichier comme avant.
- Dans `outils/monde_socle/maree_cours_eau.py`, `plans_eau()` : le dictionnaire `portes` des fiches existe déjà. Ajoute au retour `"portes"` : une entrée par porte de toutes les fiches des maîtres, triée par `id`, avec `id`, `nom`, `segment` (Lambert, arrondi comme `anneau()`), `entre` (tel quel, « mer » compris), et `mats` seulement s'il est dans la fiche (tel quel). Rien d'autre (pas de champ `fleuve` : aucune règle ne s'en sert).
- Rien d'autre ne change : plans, points `porte`, masques, biefs identiques au bit près (compare le JSON avant et après sans la clé `portes`).
- Mets à jour la docstring de l'en-tête (paragraphe « Plans d'eau ») en une ligne.

## Essai
Ajoute à `outils/monde_socle/maree_plans_eau_essai.py` un cas minimal si une petite fonction pure en sort (tri, `mats` facultatif) ; sinon une assertion dans le contrôle ci-dessous suffit, dis lequel.

## Contrôle
Régénère `maree/plans_eau.json` ; donne la liste des portes (id, entre, mats oui/non) ; preuve que le moteur actuel ignore la clé : charge le fichier avec Pytheas `main` (`PYTHEAS_MAREE_ESSAI` pointé sur le dossier `maree` de la copie, `maree_monde(...)` comme dans `.claude\taches\journal\monde_maree_plans_eau.md` ou par un essai du monde de Pytheas : `tests/environnement` avec `PYTHONPATH` sur `D:\CLAUDE_CODE\_SIMU\Pytheas`), mêmes plans et mêmes niveaux qu'avant ; note au compte rendu que la version du monde changera (plans_eau.json) ; JSON sans `portes` identique à celui d'avant (méthode) ; `maree/fleuves.json` aux mêmes octets.

## Limites
Fichiers accordés : `maree_cours_eau.py`, `maree_plans_eau_essai.py`, `maree/plans_eau.json`. Ni fiches, ni maîtres, ni `docs/`, ni Pytheas. N'arrête que tes propres processus.

## Commit
Identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — marée : portes d'écluse livrées dans plans_eau.json (clé portes, format 1 inchangé) » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_maree_portes_l1.md`, 15 lignes au plus, terminé par les références. Réponse finale : trois lignes, avec le commit.
