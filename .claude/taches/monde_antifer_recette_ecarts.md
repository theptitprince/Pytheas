Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.6.4, § 7.8.1 étapes 4, 6, 7 et 8, § 7.8.4, § 7.10). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`, tête `947744e`, monde 94a3a21a603c dans `build\monde`, recette dans `build\recette\manche\`). **Diagnostic seulement** : aucune écriture dans `maitres/`, `config/`, `outils/`, `banque/`, `build\monde` ; aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus ; scripts à toi dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\ecarts\`. N'arrête que tes processus.

Lis d'abord la partie B de `.claude\taches\journal\monde_antifer_niveaux.md`, puis `monde_antifer_gel3.md`, `monde_antifer_terre.md`, `monde_antifer_fonds.md`, et le journal de la recette `build\recette\manche\`.

## Échec 1 : « Cotes », feux de l'alignement au-dessus de leurs tours
Les foyers des feux antérieur et postérieur de l'alignement (138,23 et 116,23 m NM, hauteurs du SHOM, gardées sans correction : décision d'ETDEL au gel 3, le 22/11/2026) sont 9,6 et 5,9 m au-dessus du sommet de leurs tours en 3D. Établis la cause, chiffres à l'appui :
- sol sous chaque tour (MNT maître, relief du rectangle, grille du monde au niveau où la tour est construite) ;
- hauteur et échelle du modèle (`feu_alignement_antifer_avant` et `_arriere`, `banque/remarquables/*.json`, règle de variante à l'échelle de `banque_remarquables.py`) ;
- sommet mesuré au LiDAR HD, s'il y en a un ;
- pourquoi le contrôle « foyer sous le sommet » de l'étape 7 (`terre.py`) n'a rien vu ;
- comparaison avec le Havre (`FOYERS_ADMIS` de `recette.py`, tâche `monde_le_havre_feux_hors_patch_3d.md`).
Dis ce qui est faux (le sol, la hauteur du modèle ou son échelle, le foyer), et où se corrige ce qui est faux sans toucher à la hauteur des feux du gel 3. Donne la correction la plus petite, au maître ou dans l'outil qui fait l'écart (étape 9 : la recette ne s'assouplit pas), et le gel qu'elle rouvrirait.

## Échec 2 : « Fonds », isobathe plus profonde que le fond au quai ANT-SLCONS-0007
Six points d'isobathe sont jusqu'à 9,33 m plus profonds que le fond au quai du port de service, où la maille est le dessus du quai. Établis la cause :
- coordonnées des points ;
- distance à la face du quai ;
- valeur du MNT maître à 5 m, de la grille du monde et de la carte ;
- pourquoi le contrôle de l'étape 4 (« carte jamais plus profonde que le fond », gel 2) passait.
Puis :
- dis comment la recette traite ce cas au Havre et à Port 2000 : points d'isobathe sur une face de quai, ou tolérance au pied des ouvrages ;
- dis si les deux points « base : Fonds » relevés dans la copie sont du même ordre ;
- dis ce qui est faux (l'isobathe du maître, le fond au pied du quai ou la recette) et la correction la plus petite.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_recette_ecarts.md` : cause et correction proposée pour chaque échec, chiffres et fichiers à l'appui. Dis quel gel une correction rouvrirait, le cas échéant. Termine par la liste des références (documents utilisés, puis documents utiles).
