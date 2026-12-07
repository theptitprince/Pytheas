<!-- ETDEL © 2026 — ménage des chantiers, lot 1 -->
# Ménage des chantiers, lot 1 (01/12/2026, ordre d'ETDEL « oui pour le ménage 1 »)

22 copies retirées, 0 laissée. Branches toutes conservées. Aucun processus dans ces dossiers (seuls des shells de `manche_angl_ouest_253_171`, hors lot).

## Méthode
- Phileas : `git -C Phileas worktree remove ..\chantiers\<nom>`, sans `--force`. Pytheas : `chantier.py retirer <nom>` (Python du `.venv`).
- Vérifié avant chaque retrait : `merge-base --is-ancestor <branche> main` ; `git status --short` vide ; fichiers ignorés hors caches.
- `plages` : non ancêtre de `main` (3083055), équivalent établi dans `menage_30_11.md` : son diff (16 fichiers, +222/-155) est identique à celui de a3ec2a5, lui-même ancêtre de `main` (revérifié).
- Fichiers ignorés des 6 copies Pytheas : uniquement liens (jonctions `.claude`, `.venv`, `enregistrements`, `modeles_tiers`, `monde\essai\paquet` ; liens physiques `navires\*\manifeste.json`, `modele_importe.glb`, `vue_*.png`, `vues.json`). L'outil les a admis (cibles intactes). Aucun fichier ignoré dans les 16 copies Phileas.

## Table
| Copie | Ancêtre de main | Status vide | Ignorés | Résultat |
|---|---|---|---|---|
| Phileas : bateau_feu, configurateur, defauts_instructeur, defauts (branche `chantier/defauts_phileas`), feux_jour, feux_sans_portee, instructeur, maree_etat, maree_reglage, portes_pave, portes, pyramide, reprise_arret, trafic_fluide, triangulation, version_0_29 (suffixe `_phileas`, 16 copies) | oui | oui | aucun | retirées |
| Pytheas : consoles, consoles_faces, docs_fusion, portes_banc, version_0_29 | oui | oui | liens seulement | retirées |
| Pytheas : plages | non (équivalent a3ec2a5, oui) | oui | liens seulement | retirée |

## Place rendue
Mesurée avant retrait sur les fichiers suivis seulement (le parcours récursif complet restait bloqué sur les jonctions) : Phileas ≈ 3,4 à 3,5 Mo par copie (≈ 55 Mo pour 16), Pytheas ≈ 4,3 à 4,5 Mo par copie (≈ 26 Mo pour 6). Total ≈ 81 Mo ; les liens n'ont rien libéré (cibles intactes).

## Fin
`git worktree list` Pytheas : 41 lignes (main + 40 copies, dont les 6 retirées absentes). Phileas : main + 8 copies (`boucle_retard`, `chalutier`, `conning`, `feux_ecluse`, `monde`, `nord_vrai`, `penche`, `recette`). Rien d'autre touché.

## Références
**Documents utilisés** : `LISEZMOI.md` ; `chantier.py` ; `.claude\taches\journal\menage_30_11.md`.
**Documents utiles** : `docs\90_organisation.md` ; `CLAUDE.md`.
