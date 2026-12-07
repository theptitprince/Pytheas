<!-- ETDEL © 2026 — tâche captures_tri, 07/12/2026 -->
# captures_tri : trier `_SIMU\captures`

## Contexte (décisions d'ETDEL, 07/12/2026)
- `D:\CLAUDE_CODE\_SIMU\captures\` : 1,5 Go, 2 733 fichiers, une centaine de dossiers par sujet. Hors dépôt git.
- ETDEL veut : « pas mal de captures du projet sur GitHub », le reste trié vers le dossier de sauvegarde, le ménage fait. L'ordinateur peut être effacé : ce qui n'est ni sur GitHub ni au dossier de sauvegarde est perdu.
- Les vues de référence de tiers (Google Earth, cartes SHOM ou RasterMarine, photos, captures d'appareils réels) ne vont jamais sur GitHub : elles vont au dossier de sauvegarde.

## À faire
1. **Inventaire** : un tableau par dossier (sujet, nombre, taille, dates, nature : rendu du simulateur, planche de contrôle, vue de référence de tiers, sortie d'outil).
2. **Sélection pour GitHub** → `D:\CLAUDE_CODE\_SIMU\docs\captures\<sujet>\` : les captures qui montrent le projet (simulateur en marche, postes, instruments, radar, ECDIS, vue 3D, monde, navires, planches de synthèse). Les plus récentes et les plus parlantes, sans doublons ni séries de mise au point. Viser 150 à 300 images, 200 Mo au plus, aucune de plus de 5 Mo. Uniquement des rendus du projet, jamais une vue de tiers. Regarder les images avant de choisir.
3. **Vues de référence de tiers** → `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\captures\<sujet>\` (déplacées), avec leurs sous-dossiers de source.
4. **Le reste** (essais passés, séries de mise au point, doublons) : proposé à la suppression dans le rapport, **pas supprimé**. Donner la liste par dossier et la taille rendue.
5. Ne pas toucher `captures\monde_havre_bassins\rastermarine*` (déjà recopiés ailleurs, à déplacer comme vues de tiers) ; les outils du monde écrivent encore dans `captures\<sujet>` : les dossiers peuvent rester vides, ne pas supprimer `captures\`.

## Règles
- Aucune commande git. Ne rien supprimer : copier (sélection) ou déplacer (vues de tiers).
- Rien dans `Pytheas\`, `Phileas\`, `.claude\` hors du rapport.

## Rapport
`.claude\taches\journal\captures_tri.md` : l'inventaire, la sélection (nombre et taille par sujet), ce qui est déplacé, ce qui est proposé à la suppression. Terminé par une liste de références.
