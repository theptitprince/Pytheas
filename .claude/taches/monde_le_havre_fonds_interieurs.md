Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.4.2 et son exception « fonds des ports », § 7.6.4, § 7.8.1 étape 4). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `maitres/le_havre/`, `config/zones/le_havre.toml`, `outils/monde_s57/fonds.py` et `build/apercus/le_havre/`.

## But
Finir l'étape 4 de la recette du Havre : les **fonds à l'intérieur des digues**, jusqu'à une proposition qu'ETDEL relira avant le gel 2. L'outil `outils/monde_s57/fonds.py` (commit `b995fec`, lis son en-tête) produit déjà le MNT maître et un fond dragué au large, mais aucune source ouverte ne mesure les fonds en deçà des musoirs : avant-port et bassin de la Manche sont interpolés et découvrent. ETDEL a décidé que les profondeurs s'y lisent sur la carte SHOM : elles sont relevées dans `D:\CLAUDE_CODE\_SIMU\docs\recherches\le_havre_fonds_carte_shom.md`, seule source des cotes de cette tâche.

## À livrer
1. Les fonds dragués intérieurs dans le maître (`DRGARE_A`), un objet par mention de la note qui tombe dans le contour du patch : chenal de la passe et de l'avant-port (14,5 m), accès au bassin de la Manche (9,5 m), quai Roger Meunier (9,2 m), devant les terminaux d'Irlande et de Grande-Bretagne (6,5 m), quai Pierre Callet (11,0 et 11,5 m) s'il est dans le patch.
   - `DRVAL1` : profondeur de la carte ramenée au zéro hydrographique du monde (la note donne la conversion), arrondie au décimètre vers le haut-fond ; `SORIND` de la carte, `SORDAT` 2026-08 ; la valeur lue et la conversion dans `INFORM`.
   - **Aucun tracé décalqué de la carte.** Les limites viennent du maître et des mesures : le squelette (quais, digues, ligne de fermeture de la fiche), le bord des fonds mesurés par le Litto3D, et des lignes de partage entre objets que tu poses toi-même, les plus simples possibles, dans la fiche, marquées `# ESTIME` avec leur méthode. Tu retrouves les lieux par leurs noms (OSM, BD TOPO) ; la carte d'ETDEL en MBTiles ne sert qu'à contrôler à l'œil. Limites communes à sommets partagés avec les ouvrages et les terres ; chaque objet porte `ecart` et `ecart_motif` (cote lue sur la carte, limite estimée).
   - Raccorde le fond dragué du large (`LHV-DRGARE-0001`, 15,1 m, qui s'arrête à 25 m des musoirs) au chenal de la passe, sans marche inexpliquée ; dis ce que tu as fait de la passe, mesurée de 14 à 18 m par le MNT à 100 m.
2. Dans `fonds.py` : entre un fond dragué et le fond mesuré ou un autre fond dragué, un talus simple (§ 7.6.4 ; pente `# ESTIME` avec sa méthode) au lieu de l'interpolation ; au pied des quais, la cote du bassin. Les sondes isolées de la note servent de **contrôle** affiché (monde / carte, écart), pas de donnée.
3. Ce qui reste sans cote, en liste avec sa position et son aire : le port de plaisance (aucune sonde sur la carte), tout autre plan d'eau du patch encore « sans mesure ». N'y invente rien : ETDEL donnera les cotes.
4. Les contrôles de l'outil, tous lancés à la fin (dont squelette inchangé depuis `le_havre-gel-1` et `python -m outils.monde_s57.squelette le_havre`), et un contrôle nouveau : dans le contour du patch, aucune maille en eau « sans mesure » hors de la liste du point 3.
5. Les aperçus refaits dans `build/apercus/le_havre/` (teintes et isobathes, origine des mailles, profils de la fiche, plus un profil le long de l'axe de la passe au poste transmanche) ; regarde-les toi-même et dis ce que tu y vois, en particulier la profondeur devant le poste transmanche.

## Hors champ
Le balisage, les enrochements en talus, le sas Quinette et son plan d'eau, la 3D, la cellule S-57, les bassins hors du contour du patch. Aucun téléchargement. Ne retrace pas le fond dragué du large.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. Identifiants `id_monde` jamais réattribués. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. N'ouvre aucune fenêtre ; QGIS est peut-être ouvert sur le maître chez ETDEL.

## Compte rendu, 40 lignes au plus
Chaque fond dragué (objet, lieu, valeur lue, `DRVAL1`, aire, d'où viennent ses limites) ; les sondes de contrôle (monde / carte) ; ce qui reste sans cote ; la sortie réelle des contrôles ; les chemins des aperçus et ce que tu y vois ; ce qui est douteux ou non vérifié.
