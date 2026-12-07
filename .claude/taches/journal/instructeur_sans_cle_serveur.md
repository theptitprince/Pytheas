<!-- ETDEL © 2026 — compte rendu : poste instructeur sans clé, étape 1 (serveur et protocole) -->
# Poste instructeur sans clé — étape 1, serveur et protocole (17/11/2026)

Copie de travail `chantiers\instructeur` (branche `chantier/instructeur`), rien commité, aucun `git stash`, aucun serveur laissé en marche. Le commit du jour `df2bd05` (diffusion de `cabines` dans `reseau.py`) est intact : aucune de ses lignes n'est touchée.

## Fichiers et lignes (numéros après modification)
- `pytheas/serveur/__main__.py` : docstring 39-45 (plus de clé neuve à la réouverture) ; `_OPTIONS_SCENARIO` 103-104 (`cle_fichier` retiré) ; aide `--instructeur` 120-123, option `--cle-fichier` supprimée ; `_executer` 352-435 : import `FichierCle, tirer_cle`, `cle = tirer_cle()`, `fichier_cle`, `cle_instructeur=cle`, écriture du fichier de clé, suppression du fichier à l'arrêt, tout retiré ; le gardien s'ouvre dès `--instructeur` ; `_GardienInstructeur` 594-653 : plus de `fichier_cle` ni de `nouvelle_cle`, `ouvrir()` sans paramètre, plus de `changer_cle`.
- `pytheas/serveur/poste_instructeur.py` : en-tête et docstring 1-11 ; imports `os`, `secrets`, `shutil`, `tempfile`, `Path`, `LONGUEUR_CLE` ; `NOM_FICHIER_CLE`, `tirer_cle`, `FichierCle`, `lire_cle` supprimés ; `commande_instructeur` sans `fichier_cle` (n'ajoute plus `--cle-fichier`) ; `__all__`.
- `pytheas/serveur/reseau.py` : docstring 66-81 ; paramètre `cle_instructeur` du constructeur (340) ; `_cle_instructeur` (389-393) ; propriété `cle_instructeur` et `changer_cle` supprimées (avant 516) ; docstrings de `_presenter` (669) et de `_motif_refus_role` (699) ; contrôle de la clé et refus « aucun poste instructeur n'est prévu » retirés (703) : il ne reste que « un poste instructeur est déjà connecté à ce serveur : un seul à la fois ». `import secrets` reste (jetons de session).
- `pytheas/commun/protocole.py` : commentaires 14 et 296-297 ; `LONGUEUR_CLE` supprimé ; champ `"cle"` retiré du schéma `bonjour` (1747) ; docstring de `lire_bonjour_complet` (2088).
- `pytheas/commun/PROTOCOLE_RESEAU.md` : nouvelle ligne d'historique « En cours (17/11/2026) » (47) ; déroulement 99 ; § 3.1 127-136 ; exemple `bonjour` d'instructeur sans `cle` (319) ; ligne `cle` du tableau du bonjour supprimée ; `refus` (1171) ; `LONGUEUR_CLE` retiré du tableau des constantes ; « rôle et clé » (1960) ; ligne d'historique des exemples (2132-2133) ; écarts au cahier (2153) ; référence `secrets` (2171). Gardés comme historique : 29, 30, 2044 (`cle` des formes canoniques de J6a), 2167-2168 (décision du 28/10/2026).
- `pytheas/commun/exemples_protocole/` : ligne `"cle"` retirée du `lu` des 11 `bonjour*.json` ; `bonjour_instructeur.json` : clé ôtée de la trame et du `lu`, description réduite à « J6a : bonjour du poste instructeur » ; `invalides/bonjour_cle_nombre.json` supprimé.
- `pytheas/lanceur/__init__.py` : docstring 12-13 et 263 (commentaires seulement).
- `pytheas/outils/mesure_charge.py` : docstring 14-15 ; `ServeurMesure` sans paramètre `cle`, sans `--cle-fichier`, sans `lire_cle` ; `Fenetre.ouvrir` sans `cle` ; appels 977 et 987.
- Tests (non suivis par git, copie du chantier) : `tests/serveur/conftest.py` (`cle_fichier`, `--cle-fichier`, propriété `cle` retirés ; `instructeur(**bonjour)` transmet des champs du bonjour) ; `tests/serveur/test_roles.py` (en-tête ; `test_role_instructeur_accorde` ; `test_instructeur_sans_la_cle_refuse` et `test_cle_presque_juste_refusee` supprimés ; `test_un_seul_poste_instructeur` sans clé, vérifie le motif ; ajouts `test_poste_instructeur_ferme_puis_rouvert` (trois ouvertures et fermetures de suite, rien à passer) et `test_poste_instructeur_anterieur_avec_cle_admis` (un ancien poste qui envoie encore `cle` est admis)) ; `tests/serveur/test_instructeur_cabines.py` 355 et 366 (`cle=serveur.cle` retiré : sans cela, ces tests cassaient).

## Vérifications
`D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\.venv\Scripts\python.exe -m pytest tests/noyau/test_protocole.py tests/serveur/test_roles.py tests/serveur/test_sessions.py -m "not lent" -q -p no:cacheprovider`
→ **459 passed, 3 skipped, 8 deselected in 3.43s**. Les 3 sautés : comparaison avec `protocole.gd`, absent à `chantiers\Phileas\reseau\protocole.gd` (chemin calculé depuis le chantier). Les 8 désélectionnés : tout `test_sessions.py` est marqué `lent`. Contrôlé en plus : le code importé est celui du chantier (`pytheas.__file__`), `bonjour_cle_nombre` n'est plus collecté, `lire_bonjour_complet` d'un bonjour avec `cle` le lit sans erreur.

## Appelants hors du périmètre (non modifiés)
- `README.md` 79, 166-168, 408 ; `README.en.md` 79, 164-166, 399 (clé secrète, « avec sa clé »).
- `CHANGELOG.md` 826, 854, 887 (historique : à garder, une ligne de la version à ajouter).
- `docs/50_postes.md` § 10.2 et « À faire » ; `docs/00_cadre.md` « À faire ».
- `installation/` : rien (les « clés » de `construire.ps1` sont celles de la signature Android).
- Phileas (étape 2) : `protocole.gd` (`LONGUEUR_CLE`, schéma du bonjour), `client_pytheas.gd`, `arguments.gd`, `instructeur.gd`. Tant que l'étape 2 n'est pas faite, le serveur de ce chantier admet le poste actuel (champ `cle` ignoré) ; `verifier_protocole.gd` de `main` échouera sur les exemples du chantier (formes canoniques sans `cle`, `bonjour_cle_nombre` absent) : les deux étapes se fusionnent ensemble.

## Défauts pris
- Sans `--instructeur`, le serveur admet désormais un poste instructeur (avant : « aucun poste instructeur n'est prévu par ce serveur ») : c'est le besoin (serveur lancé seul).
- Le paramètre `supplements` de `commande_instructeur` est gardé (sans appelant aujourd'hui, mais sans rapport avec la clé).
- `bonjour_instructeur.json` garde sa trame (sans clé) et son nom ; aucune nouvelle trame d'exemple.
- Une ligne d'historique ajoutée au tableau des versions de `PROTOCOLE_RESEAU.md` (« En cours (17/11/2026) ») et une phrase dans l'historique des exemples ; la référence de décision du 28/10/2026 (2167-2168) est gardée telle quelle.
- Ajout de deux lignes de commentaire datées (docstrings de `__main__.py` et `poste_instructeur.py`, en-tête de `reseau.py`) pour dire que la clé est retirée et pourquoi.

## Ce qui reste douteux ou non vérifié
- Gardien : si un poste lancé seul occupe déjà le rôle et qu'on tape Entrée, le poste ouvert par le serveur est refusé et réessaie seul toutes les 2 s (comportement du poste, lu dans l'étude, non essayé).
- Ni `Pytheas.exe` ni `python -m pytheas --instructeur` lancés (aucune fenêtre) ; `mesure_charge` non lancé (seulement importé).
- Suite entière non lancée (laissée à l'orchestrateur), dont les tests `lent` de `test_sessions.py` et `test_instructeur_cabines.py`.

## Références
Documents utilisés : `CLAUDE.md` ; `.claude/taches/instructeur_sans_cle.md` ; `.claude/taches/journal/instructeur_sans_cle_etude.md` ; `pytheas/commun/PROTOCOLE_RESEAU.md` § 3.1, § 5 (bonjour), règle 5 ; code et tests cités ci-dessus (chantier `instructeur`, 17/11/2026).
Documents utiles : `docs/50_postes.md` § 10.2 ; `docs/00_cadre.md` § 4.4 ; `Phileas/outils/verifier_protocole.gd`.
