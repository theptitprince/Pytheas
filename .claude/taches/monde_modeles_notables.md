Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis la tâche `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_modeles_horizon.md` et son compte rendu `journal\monde_modeles_horizon.md` : la méthode et les règles sont **les mêmes**. Lis aussi `journal\monde_passe_google_earth_sainte_adresse.md`.

## Décision d'ETDEL (19/11/2026)
Les bâtiments notables vus de l'eau reçoivent leur modèle propre, lancé au fur et à mesure qu'ils sont relevés. Google Earth peut être ouvert, dans ton propre onglet du navigateur intégré, le temps de regarder et de faire tes captures d'écran pour comparer ; puis tu le refermes. Aucune image de Google Earth ne va sur disque, rien n'est décalqué.

## Lot 1
1. **LHV-BUISGL-8454**, 49,4901 N 0,0980 E : immeuble blanc à gradins courbes au pied de la digue Nord, au premier plan de l'entrée du port. 2 528 m², sommet à 27,9 m NM au LiDAR, à 53 m de l'eau.
2. **Phare de la Hève** (49,5124 N 0,0693 E, 30 m), **tour radar** (49,5095 N 0,0708 E, 42 m) et **pylône** (49,5113 N 0,0689 E, 41 m). Cherche d'abord dans la bibliothèque d'ETDEL et dans la banque. S'ils y sont, dis-le, ne les modélise pas : leur pose relèvera de l'agent `monde_s57`. Sinon, fais trois modèles simples.

L'immeuble Dufayel n'est pas dans ce lot : c'est un modèle de la bibliothèque d'ETDEL, et sa reprise est à lui.

D'autres lots peuvent t'arriver par message pendant ta tâche, de la même forme ; traite-les à la suite.

**Sorties** : `build/banque_neufs/`, avec la fiche de chacun. Une planche par modèle, vue de l'eau à hauteur de passerelle, dans `D:\CLAUDE_CODE\_SIMU\captures\monde_modeles_notables\`. Mêmes contrôles que pour les huit : deux passes aux mêmes octets, triangles et octets, empreinte comparée à la BD TOPO ; les sorties des modèles déjà faits restent identiques au bit.

**Fichiers** : `outils/monde_3d/banque_remarquables_neufs.py` et `banque_remarquables_neufs_blender.py`, `build/banque_neufs/` seulement. Ne fais entrer aucun modèle dans la banque, les maîtres ou les fiches. D'autres agents travaillent en même temps sur `bati.py`, `bati_enrichi.py`, `outils/monde_s57/`, `outils/monde_recette/` et les maîtres : n'y touche pas. Aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois tous les lots reçus conclus.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_modeles_notables.md`, 25 lignes au plus : pour chaque modèle, sources, cotes, triangles et ce qui est estimé ; modèles sautés et pourquoi ; contrôles ; références. Réponse finale : six lignes au plus.
