Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règle 10, et `docs/30_monde.md` § 7.4.1, captures de Google Earth). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis la tâche `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_modeles_horizon.md` et son compte rendu `journal\monde_modeles_horizon.md` : même méthode, mêmes règles. Lis aussi `journal\monde_notables_seine.md` et son tableau `monde_notables_seine.csv`, priorités 1 à 25.

## Décision d'ETDEL (19/11/2026)
Les bords de Seine prévus en détail fin reçoivent leurs bâtiments notables, modélisés au fur et à mesure. Un autre agent modélise en même temps les notables du Havre dans `banque_remarquables_neufs.py`. Toi, tu travailles dans un fichier à toi.

## Lot Seine A : les silhouettes que voit un marin sur la Seine, à l'ouest de 0°30′ E
1. Raffinerie de Normandie, à Gonfreville (priorité 1). C'est un ensemble : cheminées, torchères, colonnes et grandes cuves visibles de l'eau, au niveau de détail de la vigie. Pas une usine entière : la silhouette.
2. Installations TotalEnergies (7), Sibanye-Stillwater (3), Biosynergy (4) et usine Renault de Sandouville (5) : silhouettes, de la même façon.
3. Honfleur : front du quai Sainte-Catherine (9), en ensemble de façades comme les groupes Perret de la banque, puis hôtel de ville (13).

**Exclus de ce lot :**
- les mâts de télécommunication : un modèle générique de la banque suffira ;
- tout ce qui est à l'est de 0°30′ E (Port-Jérôme, Quillebeuf, phare de Tancarville, unité de valorisation de Port-Jérôme) : la base s'y arrête ;
- les 9 modèles de la bibliothèque d'ETDEL (églises, phares, vigies) : ils s'importeront avec les amers de l'estuaire.

Vérifie d'abord la bibliothèque d'ETDEL et la banque : saute ce qui existe déjà, en disant pourquoi. Google Earth peut être ouvert le temps de regarder et de comparer, dans ton propre onglet, puis refermé ; garde tes vues de comparaison dans `D:\CLAUDE_CODE\_SIMU\captures\monde_modeles_seine\google_earth\`.

**Outil** : un fichier neuf, `outils/monde_3d/banque_remarquables_seine.py`, avec sa propre table de modèles. Il importe les fonctions de `banque_remarquables_neufs.py` sans les modifier, et écrit dans `build/banque_neufs_seine/`. Ne modifie ni `banque_remarquables_neufs.py` ni `banque_remarquables_neufs_blender.py` : un autre agent y travaille. S'il te manque une fonction, copie-la, et dis-le dans ton compte rendu.

**Contrôles et planches** : comme pour les huit. Deux passes aux mêmes octets ; triangles et octets ; empreinte comparée à la BD TOPO. Une planche par modèle, vue de la Seine à hauteur de passerelle, dans `D:\CLAUDE_CODE\_SIMU\captures\monde_modeles_seine\`.

**Fichiers** : `outils/monde_3d/banque_remarquables_seine.py` et `build/banque_neufs_seine/` seulement. Ne fais entrer aucun modèle dans la banque, les maîtres ou les fiches. Aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre Godot. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_modeles_seine.md`, 20 lignes au plus : pour chaque modèle, sources, cotes, triangles et ce qui est estimé ; modèles sautés ; contrôles ; références. Réponse finale : six lignes au plus.
