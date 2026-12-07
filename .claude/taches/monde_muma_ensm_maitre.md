Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`, avec des changements non commités d'autres agents, tous finis). Lis `docs/30_monde.md` : le point « MuMa et ENSM au Havre » de l'« À faire » 0.29.0 (temps 2), § 7.8.1 (étape 7, bâti ; amers) ; les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_pose.md` et `monde_contours_bassins_2.md`.

## Où on en est
L'édition 4 du Havre vient d'être faite (contours des bassins, cellules du 18/11/2026). `terre` le_havre finit en code 1 au seul bâti : la fiche porte désormais 5 exclusions MuMa/ENSM dans `[terre.bati.exclus]` (posées pour le monde 3D, qui les pose en modèles par `[[habillage.portiques]]`), mais le maître porte encore ces 5 bâtiments.

## But : le temps 2 prévu, et rien de plus
Avec l'édition 4, MuMa et ENSM entrent au maître du Havre comme amers, au même titre que les fronts Perret : deux `[[terre.ajouts]]` table `BUISGL_P`, `CONVIS = 2`, nom, modèle (`muma_le_havre`, `ensm_le_havre`), position et cap de leur pose dans `[[habillage.portiques]]`, marqués `ecart` comme les autres ajouts. `terre` ne lit aujourd'hui un modèle d'ajout que dans la bibliothèque d'ETDEL : le plus petit changement pour qu'il lise aussi un modèle de `banque/remarquables/` et sa fiche (la sortie de `banque_remarquables_neufs.py`). Les 5 bâtiments exclus sortent du maître par l'outil du bâti (leurs identifiants restent à `ids`, § 7.3.7). Les deux modèles ne doivent pas être posés deux fois dans le monde 3D : vérifie comment `monde.py` pose un ajout `[[terre.ajouts]]` et un `[[habillage.portiques]]`, et garde une seule pose (dis laquelle et pourquoi).

Puis la chaîne du Havre jusqu'aux cellules `XX5LEHAV` et `XX4LHAPP`, toujours en édition 4 (même date du 18/11/2026 ou du jour, dis lequel) ; écarts aux gels inscrits à `[gels.admis]` comme l'a fait l'agent des contours.

**Contrôles** : `terre` code 0 ; la chaîne passe comme au compte rendu des contours. `releve_carte --cellule` le_havre reste en code 1 pour les 6 estrans hors du plan déjà connus (question d'ETDEL, « Édition 4 du Havre » de l'« À faire ») : vérifie qu'il n'y en a pas d'autre. Une seconde passe de `derives` et `exporteur` redonne les mêmes octets de cellule.

**Fichiers** : `outils/monde_s57/terre.py` (et `bati.py` s'il le faut), la fiche `config/zones/le_havre.toml` (`[[terre.ajouts]]`, `[gels.admis]` ; ne touche pas `[habillage]` sauf s'il faut ôter une double pose), le maître `maitres/le_havre/`, et sous `build/` les sorties du Havre seulement. Ne lance ni `grilles`, ni `monde`, ni `donnees_moteur`, ni `paquet`, ni la recette ; aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Sauvegarde du maître dans ton scratchpad avant d'écrire.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_maitre.md`, 20 lignes au plus : ce qui est entré au maître, lignes changées des outils, pose unique dans la 3D, sorties réelles des contrôles, empreintes des cellules, écarts, douteux, références. Réponse finale : six lignes au plus.
