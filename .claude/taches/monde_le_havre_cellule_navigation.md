Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.8.2, § 7.8.3, § 7.8.5 et § 7.10). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `outils/monde_s57/` (sauf `navigation.py` et `gabarit.py`), `build/derives/`, `build/enc/` et `build/apercus/le_havre/`. Tu ne modifies ni le maître, ni la fiche : ETDEL relit peut-être le maître dans QGIS en ce moment, et une autre tâche travaille sur `outils/monde_3d/`.

## But
L'étape 6 a mis la navigation du Havre au maître (commit `281bc21` : 122 objets, huit classes ajoutées au gabarit : `BOYSPP`, `BCNCAR`, `BCNSPP`, `FOGSIG`, `RADRFL`, `NAVLNE`, `RECTRC`, `PONTON`, et les couches `BOYLAT`, `BOYCAR`, `BCNLAT`, `TOPMAR`, `LIGHTS`, `LNDMRK`, `MORFAC`, `BERTHS`, `WRECKS`, `OBSTRN`). Deux outils en aval ne suivent pas : raccorde-les, pour que la cellule du Havre porte son balisage.

## À faire
1. `outils/monde_s57/fonds.py` : son contrôle du gel a été ramené aux seules couches du squelette par la tâche des cotes, qui a aussi corrigé au maître les cotes de quelques digues et quais et régénéré le MNT maître. N'y touche pas ; vérifie seulement que `python -m outils.monde_s57.fonds le_havre` va au bout et dis ce qu'il affiche.
2. `outils/monde_s57/exporteur.py` : il s'arrête sur `BOYSPP : pas de SCAMIN à relever au tableau 2.5 de l'UOC`. Complète-le pour toutes les classes de navigation du maître : `SCAMIN` d'après la source que l'outil cite déjà, primitives, attributs obligatoires de chaque classe, relations maître-esclave d'une marque et de ce qu'elle porte (voyant, feu, signal de brume, réflecteur : `id_support`), feux à secteurs, alignement (`NAVLNE`, `RECTRC` et leur relation). Chaque valeur avec sa source.
3. Régénère dérivés, cellule et aperçus du Havre, tous les contrôles verts, dont ceux qui existent déjà (GDAL relit sans avertissement, lecteur de Pytheas, écart maître ↔ cellule sous 5 cm, attributs relus à l'identique) étendus aux nouvelles classes et aux relations. La zone d'essai passe toujours et donne la même cellule qu'avant, à la date près.
4. L'aperçu de la cellule relue montre le balisage (symbole par classe, nom, caractère des feux, secteurs, alignement) ; regarde-le toi-même, en particulier la passe, l'avant-port et le bassin de la Manche.
5. Dis ce qu'OpenCPN devrait montrer (l'agent principal l'y ouvrira) et ce qui, dans le maître, gêne l'export : attributs manquants, objets douteux, avec leur `id_monde`.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. Aucun téléchargement. N'ouvre aucune fenêtre.

## Compte rendu, 30 lignes au plus
Ce que tu as changé dans chaque outil ; le contenu de la cellule (classes, nombre d'objets, relations) ; la sortie réelle des contrôles (Le Havre et zone d'essai) ; l'aperçu et ce que tu y vois ; ce qui gêne dans le maître ; ce qui est douteux ou non vérifié.
