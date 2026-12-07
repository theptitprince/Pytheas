Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` de la **voie de la côte anglaise est**. Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris), puis la section « Extrait commun (27/11/2026) » de `journal\monde_base_255_171.md`.

**Mesure en lecture seule** : aucun calcul de MNT, aucune chaîne, rien écrit dans un `build\`, une fiche ou un dépôt. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, `PYTHONPATH=.` depuis `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est_255`, `PYTHONIOENCODING=utf-8`. Scripts dans le sous-dossier `angl_est\peacehaven\` de ton scratchpad.

## Question
À Peacehaven (≈ 50,78 à 50,80° N, ≈ 0° E), la mer du MNT de `base_brighton` (ef55bb9c, `chantiers\manche_angl_est_255\maitres\base_brighton\mnt_maitre.tif`) diffère de celle de `base_hastings` refait par « monde » au seuil à la maille avec Newhaven (empreinte ff3d9693… ; trouve le fichier par son sha256 dans `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\maitres\base_hastings\` ou sous `chantiers\3D`, lecture seule) sur des mailles de leur recouvrement : 64 à plus de 1e-5 m, jusqu'à 0,31 m à l'essai précédent.
- Refais la mesure sur ces deux fichiers : nombre de mailles différentes, maximum, distance au bord commun (le méridien 0°), position.
- Donne la cause, en lisant `outils/monde_socle/base_fonds.py` et les deux fiches : source retenue de chaque côté par maille (HOMONIM, EMODnet et lequel, comblement), seuil PM95 − ZH par maille, ordre des sources, `[[fonds.chenaux]]` de Newhaven s'il atteint la zone.
- Dis si `base_couture` (lu, pas lancé sur un build) jugerait la couture passante, et quelle correction serait la plus petite, à la source, si ce n'est pas le cas. Ne la fais pas.

## Compte rendu
Ajoute en fin de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_255_171.md` une section « Peacehaven (28/11/2026) », 8 lignes au plus : mesure, cause, jugement, correction proposée, ce qui n'a pas été vérifié ; références à jour. Réponse finale : cinq lignes.
