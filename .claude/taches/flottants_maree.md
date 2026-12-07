<!-- ETDEL © 2026 — tâche : objets flottants des tuiles à la surface quelle que soit la marée (défaut G3 du 02/12/2026) -->
# Flottants des tuiles : à la surface, pas à la cote du terrain

Tu tournes sans personne pour te répondre.

**Périmètre** : copie Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\flottants_phileas`, branche `chantier/flottants_maree` (partie de ba394f4). Tu n'écris que dans `poste\vue3d\decor_tuiles.gd`. Monde est en lecture seule.

**Serveur pour la preuve** : la copie Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\recette` (main 30db0fe, monde E 0fc43c5735c4), sur les ports **47990/47991**.
- Toujours avec `--enregistrements <ton scratchpad>\enreg`, car `enregistrements` de la copie est une jonction vers Pytheas.
- Rien d'écrit dans `D:\CLAUDE_CODE\_SIMU\Pytheas`.
- Les processus que tu lances sont arrêtés par leur PID.
- Fenêtres hors écran, `--position -6000,-6000`.
- Aucune boîte du pare-feu.

## Défaut (G3, 02/12, mesuré)

Coffre PDM-MORFAC-0012 (CATMOR 7, tuile 15/16393/11186, `flottants.glb`), y global du nœud, eau à Y = 0 :
- à PM (marée 7,94) : −3,15 ;
- à BM (marée 0,95) : +3,84.

Cause : `decor_tuiles.gd` l. 167 et 306 posent la racine de tuile à `y = -(maree + zh)`, et `_assembler_monde` (l. 793-812) met `flottants.glb` sous ce même nœud que le terrain. `decor_balisage.gd:141` pose bien le balisage à Y = 0.

Méthode de mesure et pilote : `.claude\taches\journal\recette_monde_final_g3.md` et le scratchpad de l'agent G3.

## Correction, au plus petit

1. **Avant de coder**, lis `generer.py` de Monde (lecture seule ; cherche où `flottants.glb` est écrit) : à quelle cote est la flottaison des objets de `flottants.glb` ?
   - Écris l'hypothèse en commentaire d'une ligne.
   - Si pontons et coffre n'ont pas la même référence, **arrête-toi** et rends la question.
2. Ce qui vient de `flottants.glb` reste à la surface : Y global constant quelle que soit la marée, comme `decor_balisage.gd:141`.
3. Le terrain garde `y = -(maree + zh)`.
4. Pas de nouveau chargeur, pas de protocole.

## Preuves

1. Avant la correction, avec le code de ba394f4 : y global d'un ponton de `flottants.glb` à PM et à BM. Le défaut existe-t-il pour les pontons dans la 0.29.0 livrée ?
2. Après la correction :
   - le coffre PDM-MORFAC-0012 et ce ponton, y global à PM et à BM, avec le même pilote ;
   - deux captures chacun, dans `D:\CLAUDE_CODE\_SIMU\captures\recette_main\`, préfixe `fm_`.
3. Calshot Spit (BSOL-LITFLT-0001) est inchangé.
4. `godot --headless --path <copie> --import` et `--check-only` de `decor_tuiles.gd` donnent tous deux 0.

## Commit

- Sur `chantier/flottants_maree`. Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`.
- Message en français, sans mention de l'outil ni ligne Co-Authored-By. En-tête ETDEL gardé.
- Pas de push, pas de fusion.
- **SHA rendu avant 21 h 05.**

## Compte rendu

Dans `.claude\taches\journal\flottants_maree.md`, court :
- SHA ;
- hypothèse de flottaison et sa source (fichier:ligne) ;
- mesures avant et après ;
- défaut des pontons en 0.29.0 : oui ou non ;
- captures ;
- PID arrêtés.

## Références
- `.claude\taches\recette_monde_final.md`
- `journal\recette_monde_final_g3.md`
