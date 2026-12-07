Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.8 : étape 5 de la recette, dérivés cartographiques, exporteur S-57 ; § 7.5.1 ; § 7.10). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `outils/monde_s57/` (sauf `fonds.py`, `squelette.py` et `gabarit.py`, figés), la table `[s57]` de `config/zones/le_havre.toml` et son commentaire d'en-tête, `build/enc/`, `build/derives/` et `build/apercus/le_havre/`. Une autre tâche tourne en même temps dans cette copie de travail sur `outils/monde_3d/`, `build/godot/` et sa propre table de la fiche : n'y touche pas, et relis la fiche juste avant de la modifier.

## But
Étape 5 de la recette du Havre, côté carte : la **cellule port provisoire** de la maquette grise. ETDEL a validé le gel 2 (repère git `le_havre-gel-2`) : le squelette et les fonds de `maitres/le_havre/maitre.gpkg` et le MNT maître `maitres/le_havre/mnt_maitre.tif` sont figés, tu ne les modifies pas. La chaîne existe et a été rodée sur le port d'essai fictif (`outils/monde_s57/derives.py`, `outils/monde_s57/exporteur.py`, cellule `build/enc/ENC_ROOT/XX5ESSAI.000`, relue par GDAL et affichée dans OpenCPN) : fais-la tourner sur `le_havre` en la généralisant le moins possible, sans casser la zone d'essai.

## À livrer
1. La cellule du Havre à l'échelle de port de la fiche, dans `build/enc/ENC_ROOT/`, tirée du seul maître gelé : couverture (`M_COVR`) au contour du patch, terres, trait de côte, ouvrages (quais, digues, cales avec leur catégorie), fonds dragués avec leur `DRVAL1`, zones de profondeur (`DEPARE`) et isobathes (`DEPCNT`) tirées du MNT maître aux isobathes de la fiche ou de la procédure, sondes (`SOUNDG`) choisies par script, estran. Profondeurs sous le zéro hydrographique du monde (fiche, `[niveaux]`), hauteurs sur la PM du coefficient 95. Pas de balisage ni de feux : ils viennent à l'étape 6.
2. Les dérivés rangés où la procédure le dit, régénérables par une commande ; la zone d'essai donne toujours la même cellule qu'avant (dis comment tu l'as vérifié).
3. Les contrôles, lancés à la fin : cellule relue par GDAL (pyogrio) sans erreur, objets et attributs attendus présents ; le groupe 1 couvre toute l'emprise sans trou ni recouvrement ; chaque objet du maître gelé se retrouve dans la cellule à moins de 5 cm (§ 7.10) ; `DRVAL1` de la cellule = celui du maître.
4. Un aperçu de la cellule relue (`build/apercus/le_havre/cellule.png`, teintes de profondeur, isobathes, sondes, ouvrages), que tu regardes toi-même ; dis ce que tu y vois, en particulier la passe, l'avant-port et le poste transmanche.
5. La commande exacte pour refaire la cellule, et le chemin à donner à OpenCPN (l'agent principal l'y ouvrira lui-même).

## Hors champ
Le balisage, les enrochements en talus, le sas Quinette et son plan d'eau, les petites échelles, la 3D et les données du moteur. Aucun téléchargement. N'ouvre aucune fenêtre, ne lance pas OpenCPN.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer.

## Compte rendu, 35 lignes au plus
Le nom et le contenu de la cellule (classes, nombre d'objets) ; ce que tu as généralisé dans les outils ; la sortie réelle des contrôles ; l'aperçu et ce que tu y vois ; la commande de régénération ; ce qui est douteux ou non vérifié.
