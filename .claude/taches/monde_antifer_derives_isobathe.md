Règle de travail (ponytail ultra, consigne d'ETDEL) : le plus petit changement complet ; l'existant se réemploie avant tout code neuf ; rien d'ajouté qui ne soit demandé ; toute part de la demande que le besoin ne justifie pas se conteste avant d'être faite ; le compte rendu finit par ce qui n'a pas été fait ou vérifié. Règles et décisions d'ETDEL appliquées à la lettre, partout : aucune exception codée pour un lieu ; un écart au réel se note comme écart connu ; ne se signalent que deux règles qui se contredisent ou une impossibilité physique.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.8.2 (dérivés cartographiques), § 7.8.1 étape 4, question 64). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`). Lis d'abord `.claude\taches\journal\monde_antifer_recette_ecarts.md` (échec 2 : cause établie) et `.claude\taches\monde_voies_regles.md` (outils communs). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus ; scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\derives\`. Ce qui dure plus de 10 min se lance en arrière-plan. N'arrête que tes processus. Aucun commit. Seul fichier de code à modifier : `outils/monde_s57/derives.py`. Maîtres et fiches ne bougent pas.

## Décision
Question 64 : décision de l'orchestrateur général, qui tient les décisions d'ETDEL par sa délégation confirmée, avec l'accord de la session « monde » sur l'outil commun. `derives.py` arrête une isobathe à la dernière maille qui touche l'eau. Il ne la prolonge plus le long de l'arête d'un ouvrage là où aucune maille d'eau n'est voisine. La recette ne s'assouplit pas.

## Contraintes de « monde »
- La correction reste **bornée à la fonction en cause**. La voie de l'extrême nord change aussi `derives.py` (`plans_plats`, clé `blanc_tranches`), et la tâche des bassins du Havre peut y toucher : ne réorganise rien autour.
- Les dérivés et les cellules de **toutes les autres fenêtres** gardent les mêmes octets. Seuls les dérivés d'Antifer, XX5ANTIF (et XX4ANAPP s'il porte la même isobathe) et `CATALOG.031` peuvent changer.

## À faire
1. **Référence.** Avant tout changement, prends les SHA-256 de `build\derives\<fenêtre>\` et de `build\enc\ENC_ROOT\*.000`, fenêtre par fenêtre, pour toutes les fenêtres de `[maitres]` de `config/monde.toml` qui ont `[s57]` : `le_havre`, `port_2000`, `seine_estuaire`, `antifer` et les fenêtres de base. Elles ont été copiées de `chantiers\3D` (498ee8a). Puis rejoue `derives` et `exporteur` sur chacune **sans rien changer** : si une fenêtre ne redonne pas ses octets avec l'outil actuel, note-le. Cette fenêtre-là ne sert pas de juge pour ta correction.
2. **Correction** dans la fonction qui trace les isobathes, au plus court. Elle se commente en une ligne, avec la règle.
3. **Réception**, pour chaque fenêtre : `derives` puis `exporteur`, deux passes aux mêmes octets, puis la comparaison à la référence du point 1. Donne un tableau fenêtre par fenêtre (dérivés : égaux ou non ; cellule : égale ou non). Toute différence hors d'Antifer arrête la tâche : dis laquelle et pourquoi.
4. **Antifer** : la recette des isobathes ne doit plus trouver aucun point plus profond que le fond (le contrôle `carte_fond` de `recette.py`, sans le modifier ; lance-le sur la zone ou par le moyen de ton diagnostic précédent). Dis ce qui change dans XX5ANTIF : isobathes 0, 2 et 5 m, longueur retirée. Puis `releve_carte antifer --cellule` et `apercu`, avec une vue de la cale avant et après dans `D:\CLAUDE_CODE\_SIMU\captures\antifer\isobathe\`.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_derives_isobathe.md` :
- le diff ;
- le tableau des empreintes ;
- les sorties réelles ;
- la vue ;
- puis la liste des références (documents utilisés, puis documents utiles).
