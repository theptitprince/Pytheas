<!-- ETDEL © 2026 — journal de la tâche « ménage du dépôt unique » -->
# Ménage du dépôt unique — journal (08/12/2026)

Chantier `chantiers\menage`, branche `chantier/menage`, partie de `main` 6e9d809. Rien de fusionné ni de poussé. Commits sous l'identité theptitprince, sans mention de l'outil ni co-auteur (vérifié par `git log --format="%an %ae %cn %ce %B"`).

## Ce qui est fait

| Point | Commit | Contenu |
|---|---|---|
| 3 | 912ef74, e84345d | `le_havre_eflexer_maquette.toml` retiré : identique à `manche_eflexer_maquette.toml` hors en-tête, commentaires et `nom` (diff relu, aucun paramètre différent). En-tête de `manche_eflexer_maquette` sans historique de copie ; renvois corrigés dans `manche_chalutier_maquette.toml`, `REPRISE.md`, `tests\noyau\test_monde_pyramide.py` ; `tests\serveur\test_route_a_terre.py` compte 10 scénarios livrés au lieu de 11. Pas d'exemplaire dans `bibliotheque` (le dossier `bibliotheque\scenarios` n'existe pas). Journaux et fiches de tâches closes qui le citent laissés tels quels (historique). |
| 2 | b521d46 | `zone.py` : lecture de l'index des tuiles au format 1 retirée, avec la grille unique `bathy/` (`_bathymetrie_monde`) et le choix `pyramide` ; l'index se lit en `formats=(2,)`, clé `tuiles` exigée. Preuves : `monde\manche\tuiles\index.json` est au format 2 ; `monde\essai` n'a ni `monde.json` ni index (chargé par `zone.toml`) ; aucun test ne fabrique d'index au format 1 (les `"format": 1` des tests sont ceux de `monde.json`, `balisage.json`, etc.). Le `format = 1` de `zone.toml` et le `shortcut:` de `_bathymetrie_grille` ne sont pas touchés. |
| 1 | 0276d43 | `tests\noyau\test_depot.py` réécrit pour le dépôt unique (racine = parent de `Pytheas`, `.git` dossier ou fichier) : 11 tests, aucun sauté. Règles détaillées ci-dessous. Corrigés pour qu'ils passent : en-tête de `tests\outils\__init__.py` (fichier vide) et de `docs\recherches\le_havre_fonds_carte_shom.md` ; docstrings de `tests\hydro\test_quai_monde.py`, `tests\scenarios\test_trafic_a_quai.py`, `tests\navires\test_sources_valeurs.py` (renvois au dossier de l'outil et au fichier de règles remplacés par la décision d'ETDEL et le § des docs). |
| 4 | 431f42d | `CHANGELOG.md`, « En cours » : retirées les puces déjà décrites en 0.29.0 (monde en pyramide, scénarios de la maquette grise, fond au pied des quais) ; retirés les passages devenus faux (« jamais versionnés » des fichiers d'une zone du monde, « le radar ne voit encore ni terre ni ouvrages », chiffres des quais du Havre et de Port 2000, « dépôt voisin ») ; ajoutées les puces « Dépôt unique » et « Ménage ». Version concordante 0.29.0 partout : `pytheas\__init__.py`, `Phileas\project.godot`, `Pytheas\README.md` et `README.en.md` (badge et annonce), première section du CHANGELOG. |
| 5 | — | Instruit, rien supprimé (ci-dessous). |

### Règles de `test_depot.py`

- **En-têtes** (`.py .gd .toml`, `.md`, `.bat .cmd`) sur tous les fichiers suivis, sauf, en constante nommée avec la raison : `Phileas/addons/` (code tiers), `.claude/` (agents et mémoire à en-tête YAML imposé, tâches et journaux de travail), `CLAUDE.md` (fichier de règles de l'outil). Un fichier vide est fautif.
- **Mots interdits** (outil de développement ; prénom, construit depuis le nom du dossier de l'utilisateur, jamais écrit) dans le nom et le texte des fichiers de `Pytheas/` et `Phileas/` — ce qui construit ou fait marcher le programme (§ 3, Publication). Le prénom est cherché en mot entier : un identifiant `saint_<…>_honfleur`, le nom de lieu « Saint-<…> » et un mot courant qui le contient ne sont pas pris (contre-épreuve dans le test). Les documents d'organisation (`.claude/`, `CLAUDE.md`, `docs/`, `LISEZMOI.md`, `REPRISE.md`, `README.md` racine, `chantier.py`, `nouveau_chantier.bat`) sont hors champ, dit dans la docstring. Le test s'exempte lui-même par son chemin.
- **Exceptions nommées**, hors du périmètre de ce chantier, à corriger par leurs chantiers ; un test échoue dès qu'une exception est périmée :
  - `Pytheas/monde_production/outils/monde_3d/banque_balisage.py` (l. 142) et `.../monde_recette/recette.py` (l. 2501) : citent un journal sous `.claude/taches/journal/` ;
  - `Pytheas/monde_production/config/machine_reference.toml` (l. 19) : `D:\CLAUDE_CODE` en commentaire ;
  - `Pytheas/monde/essai/paquet/ecdis/opencpn_cabine1.ini` (l. 7) : `ChartDir1` en chemin absolu `D:\CLAUDE_CODE\…`.
- **Contenus interdits** sur tous les fichiers suivis : dossiers `enregistrements`, `chantiers`, `google_earth`, `_SAUVEGARDE_SOURCES_SIMU`, `sources_monde`, `captures` hors `docs/captures/`, `outils` au premier niveau ; `.keystore`, `.jks`. Exception nommée : `docs/essai_etdel/enregistrements/` (voir questions).
- **`.bat`** : ASCII, CRLF, en-tête `rem`, pas de `::`, `setlocal`. **Version** : inchangé.
- Durée : environ 50 s à froid (lecture des 5451 fichiers suivis, 1,8 Go), 15 s à chaud.

### Point 5 : les deux `.glb` de Pride of Kent

| Fichier | Taille | Lu par |
|---|---|---|
| `Pytheas\navires\ferry_pride_of_kent\modele_importe.glb` | 59,1 Mo | Phileas à l'exécution (`navires3d\modele_tiers.gd`), `estimer_navire` : indispensable |
| `Pytheas\modeles_tiers\navires_recus\pride_of_kent\pride_of_kent.glb` | 54,4 Mo | seulement `importer_modele --fiches` (réimport) ; converti à la main depuis le `.blend` de `pride-of-kent-po-ferries.zip` (17,6 Mo, aussi suivi), aucun script ne refait la conversion |

Tous deux sont déjà sur `origin/main` (commit b50e1bc) : les retirer ne réduirait pas l'historique. Sous la limite de 100 Mo ; les suivants pèsent 23 Mo et moins. Propositions : (a) les garder, l'avertissement de GitHub n'est qu'un avertissement (défaut) ; (b) retirer du suivi `pride_of_kent.glb` en le refaisant depuis le `.blend` à chaque réimport (gain 54 Mo par clone futur, pas sur l'historique ; un réimport exige alors Blender et une conversion manuelle) ; (c) Git LFS pour les `.glb` (quota de GitHub, choix d'ETDEL) ; (d) alléger `modele_importe.glb` à l'import (textures, LOD) : touche le modèle affiché, à valider par ETDEL.

## Chiffres

- Suite entière depuis `Pytheas` du chantier (`pytheas.__file__` dans le chantier) : **2871 passés, 1 échec, 1 sauté, 13 xfail**, 2 h 17 (machine chargée). L'échec, `tests\serveur\test_route_a_terre.py::test_scenarios_livres_valides` (11 scénarios attendus, 10 présents), venait du point 3 ; corrigé (e84345d) et rejoué seul : 8 passés. Référence de `main` : 2862 passés, 9 sautés dont les 8 de `test_depot`.
- Test encore sauté : `tests\noyau\test_monde_carte_radar.py:53`, « zone essai_monde absente » : la zone `essai_monde` n'existe plus dans le dépôt (seuls `manche` et `essai` restent) ; déjà sauté sur `main`.
- `godot --headless --path ..\Phileas --import` : code 0, aucune erreur.
- Aucune boîte du pare-feu rencontrée.

## Non vérifié

- La suite entière n'a pas été rejouée après la correction du compte de scénarios (seul ce fichier l'a été).
- Serveur non lancé avec la commande de `REPRISE.md` sur `manche_eflexer_maquette` (le scénario est inchangé à l'en-tête près).
- Le code au format 1 restant hors périmètre n'est ni retiré ni éprouvé : `monde_production\outils\monde_3d\generer.py` (l. 108 `FORMAT = 1`, l. 758 et 1409 : index `niveaux`), `monde_recette\preuve.py` l. 69, `recette.py` l. 440 ; Phileas `outils\verifier_tuiles_monde.gd` l. 169, `poste\vue3d\decor_tuiles.gd` (index fabriqué en mémoire au format 1, l. 215 et 253). La chaîne actuelle (`monde_3d\monde.py`) écrit le format 2.
- Un sous-agent a lancé une fois `python` nu pour écrire les corrections de docstrings (fichiers texte relus : contenu et fins de ligne intacts).

## Questions pour ETDEL (réponse par défaut)

1. **`docs/essai_etdel/enregistrements/`** (sessions du 16/11/2026, `serveur.log`, `session.json` avec des chemins du profil Windows) est versionné depuis b50e1bc, contre la règle « les enregistrements n'y vont jamais ». Défaut : laissé, exception nommée dans le test ; à retirer du suivi sur ta décision.
2. **Champ des mots interdits** : `Pytheas/` et `Phileas/` seulement ; `.claude/`, `CLAUDE.md`, `docs/`, `LISEZMOI.md`, `REPRISE.md` nomment le dossier de l'outil par nécessité, et des journaux contiennent le chemin du profil Windows (donc le prénom). Défaut : hors champ, dit dans le test.
3. **En-têtes ETDEL sous `.claude/` et dans `CLAUDE.md`** : 543 fichiers sans en-tête (540 `.md` et 2 `.gd` sous `.claude/`, plus `CLAUDE.md` ; front matter YAML, journaux). Défaut : hors règle.
4. **Les quatre exceptions de `monde_production` et `monde`** : à corriger par le chantier du monde (renvoyer aux journaux sans le chemin du dossier, chemin `ChartDir1` relatif ou produit au lancement). Défaut : à sa prochaine fusion ; le test signalera la correction.
5. **Code au format 1 de `generer.py` et de Phileas** (non vérifié ci-dessus) : défaut, à retirer par les chantiers du monde et de Phileas.
6. **`.glb` de Pride of Kent** : défaut (a), les garder.
7. **Puces 0.28.0 de « En cours »** : aucune section 0.28.0 n'existe ; elles restent « en cours ». Défaut : décrites à la clôture du jalon qui les livre.

## Références

Documents utilisés : `CLAUDE.md` (règles 9 et 10, « GitHub », « Dossiers et travail à plusieurs ») ; `docs/00_cadre.md` § 3 (Publication), § 4.7 ; `docs/90_organisation.md` ; `.gitignore` racine ; `Pytheas\tests\noyau\test_depot.py` et `conftest.py` d'avant ; `Pytheas\pytheas\commun\zone.py` ; `Pytheas\monde\manche\tuiles\index.json` ; `Pytheas\CHANGELOG.md` ; `.claude\taches\journal\depot_unique_outils.md` (point 3, doublon) ; `Pytheas\navires\ferry_pride_of_kent\manifeste.json`, `modeles_tiers\navires_recus\pride_of_kent\source.toml`.
Documents utiles : `LISEZMOI.md`, `REPRISE.md`, `docs/30_monde.md` § 7.12.1 (contrat du monde, formats).
