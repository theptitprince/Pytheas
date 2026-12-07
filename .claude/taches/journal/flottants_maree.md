<!-- ETDEL © 2026 — compte rendu : flottants des tuiles à la surface quelle que soit la marée -->
# Flottants des tuiles : à la surface

- **SHA** : 5383bd5 (branche `chantier/flottants_maree` de la copie `flottants_phileas`, partie de ba394f4 ; pas de push).
- **Hypothèse de flottaison** : pontons et coffre ont la même référence, 0 = niveau de l'eau, même catégorie « flottant » (`Monde\chantiers\3D\outils\monde_3d\generer.py` l. 25 et 303 ; coffre : chantier `morfac`, `generer.py` l. 316, `FRANC_BORD_COFFRE`, tirant `TIRANT_PONTON` l. 536). Cotes du .glb du coffre : −0,5 à +0,78 m.
- **Correction** : `decor_tuiles.gd` seul ; le nœud « Flottants » de la tuile compense la racine (y = marée + zh), y global constant ; terrain inchangé.
- **Mesures** (y global, eau à 0, même pilote vue3d, monde E 0fc43c5735c4) :

| Objet | PM (marée 7,94) avant | PM après | BM (0,95) avant | BM après |
|---|---|---|---|---|
| Coffre PDM-MORFAC-0012 | −3,15 | 0,00 | +3,84 | 0,00 |
| Ponton PDM-PONTON-0001 | −3,15 | 0,00 | +3,85 | 0,00 |

- **Défaut des pontons en 0.29.0** : oui (même code que ba394f4).
- **Calshot Spit** : non remesuré par lancement ; il vient de `decor_balisage.gd` (Y = 0), non modifié.
- **Contrôles Godot** : `--import` 0, `--check-only` de `decor_tuiles.gd` 0.
- **Captures** : `captures\recette_main\fm_coffre_pm.png`, `fm_coffre_bm.png`, `fm_ponton_pm.png`, `fm_ponton_bm.png` (une par marée et par objet).
- **PID arrêtés** : serveurs python (ports 47990/47991) par taskkill /T ; plus aucun processus restant.

## Références
`.claude\taches\flottants_maree.md`, `journal\recette_monde_final_g3.md`
