<!-- ETDEL © 2026 — organisation du dossier du simulateur -->
# Simulateur : ce qu'il y a dans `_SIMU`

`_SIMU` est **un seul dépôt git** (GitHub privé `theptitprince/Pytheas`, branche `main`). Pour repartir d'un ordinateur neuf : `REPRISE.md`.

| Dossier ou fichier | Contenu | Versionné |
|---|---|---|
| `Pytheas` | **Le serveur de simulation** (Python) : code, tests, `navires\` (fiches et modèles 3D importés), `modeles_tiers\` (consoles de passerelle, fichiers reçus des navires avec leur source), `monde\` (monde produit : `manche`, et la zone fictive `essai` du banc et des tests) | oui |
| `Pytheas\monde_production` | **La production du monde** S-57 et 3D, selon la procédure (`docs\30_monde.md`). Ses sources sont hors du dépôt, dans `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU` ; ses sorties (`build\`) ne sont pas versionnées | oui, sauf `build\`, `.venv\` |
| `Phileas` | **Le poste de conduite** (Godot). Il affiche ce que le serveur calcule et cherche les modèles 3D dans `Pytheas`, son voisin | oui, sauf `.godot\` |
| `docs` | **Les consignes et décisions**, communes aux deux projets : un document par domaine, notes de source | oui |
| `.claude` | Définitions des agents, tâches et journaux, `memoire\` (copie de la mémoire des sessions, à reposer sur un poste neuf) | oui |
| `chantier.py`, `nouveau_chantier.bat` | Création et retrait des chantiers | oui |
| `chantiers` | Copies de travail **temporaires**, voir ci-dessous. Vide quand aucun travail parallèle n'est en cours | non |
| `captures` | Captures d'écran et vues de référence, par sujet | non |
| `outils` | Logiciels installés : Blender, JDK 17 et SDK Android (pour construire Phileas sur Android), Mayara | non |
| `Gnomon` | Le pupitre matériel, son propre dépôt | non (dépôt à part) |

Restent sur le poste, jamais versionnés : `Pytheas\.venv` et `Pytheas\monde_production\.venv` (environnements Python), `Pytheas\enregistrements` (sessions, rapports du banc), `Pytheas\config_locale.toml` (réglages du poste).

Le dossier d'essai, le simulateur compilé qu'on lance pour essayer et simuler, est `D:\CLAUDE_CODE\_SIMU_ESSAI`, à côté de `_SIMU` (sous-dossiers `Pytheas`, `Phileas`). Il se reconstruit depuis `Pytheas` (`installation\construire.bat`) à chaque jalon clos ; depuis un chantier, la construction reste dans le `Pytheas\dist\` du chantier.

## Les chantiers, en clair

Un chantier, c'est une deuxième copie de tout le dépôt (`Pytheas`, `Phileas`, `docs`, `.claude`), sur sa propre branche `chantier/<nom>`, dans `chantiers\<nom>`, pour que deux agents modifient le code en même temps sans se gêner. Ce que git ne suit pas et qui se partage n'y est pas recopié : `Pytheas\.venv`, `Pytheas\enregistrements`, `Pytheas\config_locale.toml` et `Pytheas\monde_production\.venv` y sont des liens vers ceux de `_SIMU`. Les sorties de la chaîne du monde (`Pytheas\monde_production\build`) sont propres à chaque chantier.

1. **On ouvre** une session dans le dossier du chantier. Pour un nouveau sujet : `nouveau_chantier.bat <nom>`.
2. **On travaille** : le code change seulement dans ce chantier.
3. **Quand c'est fini**, on fusionne le chantier dans `main`, vérifié au banc d'essais et par un lancement réel, à la demande d'ETDEL.
4. **On retire le chantier** (`Pytheas\.venv\Scripts\python.exe chantier.py retirer <nom>`) : les liens d'abord, puis le dossier ; refusé s'il reste du travail non enregistré ou des fichiers ignorés qui seraient perdus. La branche reste. Ne jamais supprimer un chantier à la main.

**À éviter** : deux agents dans le même dossier, et deux agents sur les mêmes fichiers.

## Références
### Documents utilisés
- `chantier.py` : création et retrait des chantiers.
- `.gitignore`, `Pytheas\.gitignore`, `Phileas\.gitignore`, `Pytheas\monde_production\.gitignore` : ce qui n'est pas versionné.

### Documents utiles
- `REPRISE.md` : reprise sur un ordinateur neuf.
- `docs\90_organisation.md` : organisation, agents, chantiers, feuille de route.
- `docs\30_monde.md` : procédure de production du monde.
- `CLAUDE.md` : règles du projet.
