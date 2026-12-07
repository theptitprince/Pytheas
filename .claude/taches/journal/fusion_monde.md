<!-- ETDEL © 2026 — journal de la tâche fusion_monde (orchestrateur du monde), 07/12/2026 -->
# fusion_monde : rapport (tenu à jour à chaque étape)

Chantier `chantiers\fusion_monde`, branche `chantier/fusion_monde`, départ f3079be (monde 0fc43c5735c4).
Commandes depuis `Pytheas\monde_production` avec `.venv\Scripts\python.exe -m …`, et à chaque commande :
`SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde` et
`PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas`.

**Quel `pytheas` est importé** : l'environnement commun (`.venv`, jonction vers `_SIMU\Pytheas\monde_production\.venv`)
installe `pytheas` en éditable depuis `_SIMU\Pytheas` (dossier principal). Sans rien, `import pytheas` donne
`D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\__init__.py` (0.29.0). Avec le `PYTHONPATH` ci-dessus, il donne
`D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas\pytheas\__init__.py` (vérifié) : toute la chaîne tourne ainsi,
sans toucher l'environnement commun.

## État pour une reprise
- Étape en cours : 1 (fusions).

## 1. Fusions
| Branche | Tête | Fusion | Conflits | Remarque |
|---|---|---|---|---|
| quai_c | 5540bc0 | 41caa4f | aucun | contenu déjà dans `main` (essai et 4 MNT aux mêmes blobs ; `fonds.py` de `main` le contient et va au-delà) : fusion d'ascendance, aucun fichier changé |
| covr | 9180afe | voir ci-dessous | aucun | `exporteur.py` (+110), `test_covr.py` créé |

## 2. Remèdes
## 3. Dettes du déménagement
## 4. Chaîne, recette, preuve
## 5. Monde produit
## Non vérifié
## Questions pour ETDEL (avec leur défaut)
## Références
