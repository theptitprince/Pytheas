Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.4.2 et ses règles « fonds des ports » et « plan d'eau sans lecture », § 7.6.4). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `maitres/le_havre/`, `config/zones/le_havre.toml`, `outils/monde_s57/fonds.py` et `build/apercus/le_havre/`.

## But
Dernière passe sur les fonds du Havre avant la relecture du gel 2. L'outil `outils/monde_s57/fonds.py` et la fiche (commit `6cb0213`, lis l'en-tête de l'outil et la table `[fonds]` de la fiche) découpent l'eau intérieure en plans cotés d'après la carte SHOM ; les cotes sont dans `D:\CLAUDE_CODE\_SIMU\docs\recherches\le_havre_fonds_carte_shom.md`, seule source des cotes. Quatre défauts restent, relevés à la relecture.

## À faire
1. **Port de plaisance** : cote de la carte 2 m (décision d'ETDEL, dans la note : entre les isobathes 0 et 2, borne profonde). Il devient un plan coté comme les autres, marqué `# ESTIME` avec ce motif.
2. **Port de pêche** : cote de la carte 0,8 m, la sonde de la note devant les cales (« Slip »), qui est dans ce plan d'eau.
3. **Darse des pilotes** : le plan à 6,5 m va aujourd'hui jusqu'au quai de la Marine et au poste des pilotes, où la carte sonde (2,5) et (0,8). Ce plan d'eau, entre la ligne de ducs-d'Albe et le quai, devient un plan à part, à 2,5 m (la sonde voisine la plus profonde, règle du § 7.4.2). Sa limite est la ligne des ducs-d'Albe lue sur la BD ORTHO (`Monde\sources\telechargements\ign_bd_ortho\le_havre\`, `build/apercus/le_havre/ortho.vrt`), ramenée à une droite entre deux points, `# ESTIME` ; rien n'est décalqué de la carte.
4. **Berges de l'avant-port** : le chenal à 14,5 m (`LHV-DRGARE-0002`) remplit l'avant-port de mur à mur, alors que la carte sonde 4,4 ; 4,8 ; 4,1 ; 3,1 devant la digue Sud et 3,1 devant la digue Augustin-Normand. ETDEL resserrera lui-même le contour de `LHV-DRGARE-0002` dans QGIS. Fais en sorte que cela suffise : dans un plan de la fiche, les mailles en eau hors de son fond dragué prennent une **cote de berge** donnée par la fiche (ici 4,8 m au Sud de l'axe du chenal et 3,1 m au Nord, sondes voisines les plus profondes ; l'axe : celui du profil « axe de la passe au poste transmanche »), avec le talus de l'outil entre berge et chenal et vers les fonds mesurés. Tant que le contour remplit le plan, rien ne change. Prouve-le par un essai sur une copie du maître dans le dossier temporaire (contour resserré de 100 m côté Sud : la berge sort à sa cote, le talus est là, les contrôles passent), sans toucher au maître pour cela.
5. Les trous de l'estran au Sud de la digue Sud (0,55 ha, hors des digues, entre le Litto3D et le MNT de façade) restent interpolés : sors-les de la liste « sans cote ».

## Contrôles et aperçus
- `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe -m outils.monde_s57.fonds le_havre` depuis la racine, tous les contrôles verts ; plus aucun plan d'eau « sans cote » dans le contour du patch ; squelette inchangé depuis `le_havre-gel-1`. Les fonds dragués déjà au maître gardent leur `id_monde`, leur géométrie et leur cote ; dis si tu as dû passer par `--ecraser` et ce que cela a changé.
- Aperçus refaits dans `build/apercus/le_havre/` ; regarde-les toi-même. Ajoute un profil en travers de l'avant-port, de la digue Augustin-Normand à la digue Sud.
- Refais le projet QGIS de relecture avec le MNT maître en fond (teintes ou ombrage) et la couche `DRGARE_A` : `"C:\Program Files\QGIS 3.44.15\bin\python-qgis-ltr.bat" outils\monde_recette\projet_qgis.py le_havre D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\ign_bd_ortho\le_havre` ; si l'outil ne les montre pas, dis ce qu'il faudrait y changer (tu ne modifies pas `outils/monde_recette/`).

## Règles
Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. Identifiants `id_monde` jamais réattribués. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. Aucun téléchargement. N'ouvre aucune fenêtre ; QGIS est peut-être ouvert sur le maître chez ETDEL.

## Compte rendu, 30 lignes au plus
Chaque plan (lieu, cote de la carte, `DRVAL1`, aire) ; la preuve de l'essai des berges ; la sortie réelle des contrôles ; les chemins des aperçus et ce que tu y vois ; comment ETDEL relance après avoir retouché un contour ; ce qui est douteux ou non vérifié.
