Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie **`D:\CLAUDE_CODE\_SIMU\chantiers\seine`** (maître `seine_estuaire`) ; ne travaille pas dans `chantiers\3D`. Lis `docs/30_monde.md`, point « Estuaire de la Seine » de l'« À faire » 0.29.0, et dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` les journaux `monde_seine_etat_maitre.md` et `monde_seine.md`.

## Décision d'ETDEL (19/11/2026)
Les bords de Seine prévus en détail fin sont lancés : on reprend l'estuaire là où il s'est arrêté, à l'étape 4 (fonds).

## But : la voie recommandée par `monde_seine_etat_maitre.md`
1. Sauvegarde `maitre.gpkg` et `mnt_maitre.tif`.
2. Rejoue `releve_carte seine_estuaire`, puis `fonds seine_estuaire`, **en gardant le journal entier** de `controler` : sondes témoins, paliers, pontons, PM95, squelette face au gel 1.
3. Lève les doutes 1 à 5 du journal d'état, ou dis pourquoi tu ne le peux pas. Pour les sondes témoins, si des écarts dépassent 2,15 m (valeur du Havre), localise-les et dis leur cause probable : zéro de la carte (`zh_carte` = −4,96, une hypothèse), bancs mobiles, numérisation. Ne retouche rien au jugé.
4. Enchaîne `derives`, `exporteur`, `apercu` et `releve_carte --cellule`, toujours dans `chantiers\seine`, avec deux passes aux mêmes octets.
5. Prépare pour ETDEL le **gel 2 (fonds)** : aperçus dans `D:\CLAUDE_CODE\_SIMU\captures\monde_seine\`, liste de ce qu'il doit regarder, et les questions qui restent posées. Ces questions sont :
   - les fonds en amont de Honfleur, sur la carte au 1:60 100 ;
   - les téléchargements Hub'Eau et CurviSeine.

   Pour chacune, propose un défaut. Ne télécharge rien, sauf le LiDAR HD de l'IGN, qui est sous accord permanent, sans compte, inscrit au registre, avec sa taille donnée avant.

**Fichiers** : dans `chantiers\seine` : fiche et maître `seine_estuaire`, `sources/registre.csv`, `outils/monde_s57/` s'il le faut, sorties sous `build/`. Ne vide pas `build/` : la fiche y lit `carte.tif`. Aucun commit, ni de repère de gel : c'est ETDEL qui valide. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis `chantiers\seine`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_reprise_fonds.md`, 20 lignes au plus : contrôles, doutes levés, sondes, md5 des cellules, ce qu'ETDEL doit regarder et questions avec leur défaut. Réponse finale : six lignes au plus.
