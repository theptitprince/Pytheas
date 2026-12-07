Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.5.2 « Port d'une ville », § 7.8.1 étape 8, question ouverte 36). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`). Lis d'abord la partie B de `.claude\taches\journal\monde_antifer_niveaux.md` (point 7) et l'en-tête de `outils/monde_3d/visibilite.py`.
Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus. Scripts à toi dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\visibilite\`. Ce qui dure plus de 10 min se lance en arrière-plan. N'arrête que tes processus. Aucun commit, aucun push. Maîtres et fiches de zone ne bougent pas.

## Décision (session « monde », 23/11/2026)
Les observateurs de `visibilite.py` se calent sur un **réseau Lambert absolu** : coordonnées multiples du pas de chaque passe (24 m pour la passe à 300 m, et de même pour les autres passes). Ils ne se calent plus sur le coin de la boîte du bâti de la zone. Le bâti du Havre change alors une fois ; ensuite, l'entrée d'un maître ne le fait plus bouger. Change le moins possible.

## Temps 1 : sans Antifer
1. Mets dans `config/monde.toml` sa version de `c025317`, sans Antifer (`git show c025317:config/monde.toml`). Garde la version actuelle de côté : tu la remets au temps 2.
2. Applique le changement dans `visibilite.py`, puis rejoue la chaîne : `monde` complet, `donnees_moteur --monde`, `monde --controle`, `paquet --monde --controle`, `recette --monde`, `preuve --monde`.
3. Compare aux 800 SHA-256 de la référence `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\ref_sha256.txt` et chiffre l'écart :
   - les fichiers changés, `remarquables/bati_15_*` et les autres ;
   - le nombre de bâtiments du Havre, de Port 2000 et de l'estuaire dont l'enrichissement change, et l'écart le plus fort ;
   - les fichiers qui ne dépendent pas de la visibilité doivent garder les mêmes octets. Toute autre différence arrête la tâche.
4. Fais une vue avant et après d'un secteur touché, avec le moyen des planches de bâti (`build\planche_bati`, outils `monde_3d`), et range-la dans `D:\CLAUDE_CODE\_SIMU\captures\antifer\visibilite\`.
5. Garde les SHA-256 de ce monde sans Antifer dans le scratchpad : `ref_sha256_visibilite.txt`.

## Temps 2 : avec Antifer
Remets `config/monde.toml` tel qu'à `947744e`, avec Antifer. Rejoue la même chaîne, puis **prouve qu'aucun fichier du Havre, de Port 2000 ni de l'estuaire ne change** par rapport à `ref_sha256_visibilite.txt`. Les seules différences admises sont :
- les tuiles d'Antifer ;
- leurs parents (11/1024/697, 9/256/174) ;
- les ajouts à l'index, à `balisage.json`, `obstacles.json` et au catalogue ;
- la version, le manifeste, `paquet.json`, `mentions.md` et `CATALOG.031`.
Donne la version du monde et la sortie de la recette et de la preuve. La recette a deux échecs connus sur Antifer (feux de l'alignement, isobathe du port de service) : ils se traitent à part, ne les corrige pas.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_visibilite.md`, une partie par temps :
- le diff de `visibilite.py` ;
- les chiffres du temps 1 ;
- la preuve du temps 2 ;
- les vues ;
- puis la liste des références (documents utilisés, puis documents utiles).
L'orchestrateur commite le temps 1 à part (outil seul). Laisse donc `config/monde.toml` tel qu'à la fin du temps 2, et dis-le.
