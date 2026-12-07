<!-- ETDEL © 2026 — tâche monde_fusion_hurd (agent monde_s57) -->
# Cellule XX3LHURD dans `chantiers\fusion_seine` après la fusion de la voie ouest

Tu tournes sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note chaque choix. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête 2c34f00. Elle contient :
  - la fusion de l'estuaire (1dae926) ;
  - la voie ouest (188756d, merge de 674e3b3 : `base_large_hurd`, rang 60, tuile 9/253/173, tout en mer) ;
  - les portes de la marée (2c34f00, merge de b01e796 : `maree/plans_eau.json`, clé `portes`).
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Lecture seule** : `chantiers\manche_angl_ouest` (source des fichiers non versionnés de la voie ouest), `chantiers\3D`.
- **Référence** : la table des cellules de `.claude\taches\journal\monde_fusion_seine.md` (après fusion de l'estuaire).
- **À lire** : les journaux `monde_base_253_173.md` et `monde_raccord_253_173.md` de `.claude\taches\journal\`.
- **PC partagé** : une autre voie peut faire tourner une chaîne dans sa propre copie. N'arrête que tes processus.

## À faire
1. **Fichiers non versionnés.** Copie dans fusion_seine, sans les déplacer, ce dont `base_large_hurd` a besoin et qui manque :
   - son MNT de maître (`maitres\base_large_hurd\mnt_maitre.tif` s'il n'est pas versionné) ;
   - `build\derives\base_large_hurd` ;
   - ce que nomment sa fiche et le journal.
   Note les sources téléchargées que la fiche lit hors de la copie.
2. **Essai de la marée** : `python outils/monde_socle/maree_plans_eau_essai.py` (ou sa forme `-m`). Il doit passer.
3. **Cellules.** Lance `derives` puis `exporteur` en deux passes aux mêmes octets, sur `base_large_hurd` et sur ses trois voisines : `base_large_hague`, `base_large_neville` et `base_large_wight`. Puis refais le catalogue selon l'usage de l'exporteur.
4. **Table des SHA-256.** Compare à la table de l'estuaire :
   - attendus : XX3LHURD neuve (éd. 1, octets égaux à ceux de la voie ouest dans `chantiers\manche_angl_ouest`, sinon donne la cause) et CATALOG.031 à 35 entrées, CRC justes ;
   - inattendu : toute autre cellule changée. Dans ce cas, arrête-toi avant le commit et donne la cause.
5. **Contrôles.** Recette par zone de `base_large_hurd`. `grep -h '^code' config/zones/*.toml | sort | uniq -d` doit être vide.
6. **Ne lance pas la chaîne du monde** : l'orchestrateur la lance.
7. **Commit.** Commite sur `chantier/fusion_seine`, seulement si une donnée versionnée a changé.
   - Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer.
   - Message commençant par « Monde, travail en cours vers 0.29.0 — ».
   - Aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_fusion_hurd.md`, terminé par les références. Il donne :
- les fichiers copiés ;
- la table des cellules ;
- l'essai de la marée et la recette ;
- ce qui n'est pas vérifié.

Réponse finale en quatre lignes.
