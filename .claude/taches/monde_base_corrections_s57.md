# Monde, base — extension, étape C : corrections minimales dans monde_s57, fin du pilote, pilote du large

Tâche confiée par la session principale du chantier `base`. Agents du domaine : `monde_s57` et `monde_socle`. **Accord d'ETDEL du 15/11/2026 (« Oui, corrige »)** : les corrections minimales dans `outils/monde_s57/` dont la base a besoin sont autorisées, avec à chaque fois la preuve que les cellules des patchs restent identiques au bit près.

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base`, tête `0e9caf7`, avec les changements non commités des étapes A et B : c'est voulu). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8` (geopandas absent).

À lire : les rapports `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_bessin.md` (étape B : les deux arrêts et leurs causes), `monde_base_extension_outils.md` (étape A : arrêt de `controler_maitre` sur un maître sans terre), `monde_base_cellule.md` (comment la non-régression des patchs a été prouvée) ; `outils/monde_s57/exporteur.py`, `maitre_essai.py`, `derives.py` ; `outils/monde_socle/base_couture.py`, `base_terre.py`, `base_fonds.py`.

Empreintes de référence (SHA-256), à retrouver au bit près :
- `XX5LEHAV.000` `bb14287062f292deb8c3d56cdcfcdb7f68d6a63676030085edaf7ed91c7c21c8`
- `XX4LHAPP.000` `7aa9d7363bfa9f7a26ef84a4cbc050ad139a113fb38bde109d23502ef1e6a241`
- `XX5P2000.000` `f5fa01a12f6b0138785d29478b0441dc5899985807c849bc64c632380bee2bc9`
- `XX4P2APP.000` `14ce9742cc41c629770319308b7a88d16e3d8894351f6d60e72df7a15e19ea00`
- `XX3SEINE.000` `317adab842701cb21afbc39a6d2ddd54396981d5e1c216143b8593ed00331389`
- `XX3BESIN.000` `a94d9a82…096b` (empreinte complète dans le rapport de l'étape B) ; `maitres/base_bessin/maitre.gpkg` `c76af2a1…3aeb` ; son MNT `ae04792a…47ef` (dans sa fiche).

## À faire
1. **`exporteur.py`, `controler`** : l'avertissement de GDAL « organizePolygons() received a polygon with more than 100 parts » (une zone de profondeur à plus de 100 trous : avertissement de lenteur, pas d'erreur de géométrie) ne doit plus arrêter l'export ; tout autre avertissement l'arrête toujours. Une ligne, avec son commentaire (pourquoi ce message seul est admis).
2. **`maitre_essai.py`, `controler_maitre`** (vers la ligne 330) : un maître sans aucune terre (fenêtre du large) ne doit plus s'arrêter sur `np.concatenate([])` ; le contrôle garde tout son sens pour un maître qui a des terres. Au plus juste.
3. **`base_couture.py`** : au bord commun, le MNT en mer diffère de 1,5 mm en médiane et de 0,19 m au plus (mesuré), parce que `fonds.Grille.projeter` garde la tolérance par défaut de `reproject` (0,125 pixel de la source). Décision de la session principale : **on ne touche pas `fonds.py`** (les MNT validés des patchs et de la baie de Seine changeraient) ; le seuil du MNT en mer de l'outil de couture admet cet écart, avec un seuil justifié par cette cause (`# ESTIME`, méthode dite : par exemple la variation du fond sur 0,125 maille de 100 m aux plus fortes pentes mesurées), et un commentaire `shortcut:` qui dit la limite et quand la lever. Les seuils exacts (terres, côtes) restent exacts.
4. **Non-régression des patchs et de la baie de Seine** : relancer `derives` puis `exporteur` pour `le_havre`, `port_2000` et `exporteur` pour `base` (ses dérivés existent) ; les cinq empreintes ci-dessus doivent être retrouvées. Les commandes longues en arrière-plan. Si une empreinte diffère, corrige le changement, pas la sortie ; si tu n'y arrives pas, arrête-toi et rends compte.
5. **Finir le pilote côtier** : `exporteur --zone base_bessin` passe tous ses contrôles, `CATALOG.031` liste `XX3BESIN.000`, la cellule garde son empreinte ; `base_couture base base_bessin` passe.
6. **Pilote du large** : produire `base_large_barfleur` (B2, au Nord de `base_bessin`, toute en mer) de bout en bout : `base_terre`, `base_fonds` (empreinte du MNT reportée dans sa fiche), `derives`, `exporteur`, `apercu`, deux passes aux mêmes octets, `base_couture base_bessin base_large_barfleur`. Si un autre arrêt apparaît dans `outils/monde_s57/` pour une fenêtre sans terre, corrige-le au plus juste (même accord, même preuve de non-régression à refaire après) et dis exactement quoi ; si la correction dépasse quelques lignes ou change le sens d'un contrôle, arrête-toi et rends compte. Compléter la fiche (`[apercus]`) du strict nécessaire.
7. **Mesures et vues du pilote du large** : nombres d'objets, taille de la cellule, sondes (nombre, plus petite, plus grande), durées ; regarder les aperçus (lecture d'image) et dire ce qui est anormal ; ce que donne la couture B1|B2 (isobathes, tranches, sondes au bord).
8. **Rapport** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_corrections_s57.md` : diff exact de chaque fichier de `outils/monde_s57/` (fichier, lignes, pourquoi), empreintes avant et après, sorties des contrôles, mesures, doutes. Terminer par une liste de références.

## Règles
- Périmètre : `outils/monde_s57/exporteur.py`, `outils/monde_s57/maitre_essai.py` (et, seulement si une fenêtre sans terre l'exige, un autre fichier de `outils/monde_s57/`, au plus juste et dit) ; `outils/monde_socle/base_couture.py` ; `config/zones/base_large_barfleur.toml`, `config/zones/base_bessin.toml` si nécessaire ; `maitres/base_large_barfleur/` ; `build/` ; le rapport. Rien dans `outils/monde_s57/fonds.py`, `outils/monde_3d/`, `outils/monde_recette/`, `maree/`, les fiches et maîtres des patchs, `D:\CLAUDE_CODE\_SIMU\docs\`, les autres chantiers.
- Aucun téléchargement, aucun commit, aucun `git stash`, aucun changement de branche, aucune fenêtre à l'écran. Pas de généralisation de la bande 3. On ne retouche jamais une sortie.
- Le moins de code possible ; commentaires en français, aucune mention de l'outil de développement ; chaque constante avec sa source ou `# ESTIME` ; rien n'est inventé.

## Terminé quand
Les cinq empreintes de référence sont retrouvées ; `XX3BESIN.000` est exportée sans arrêt, au catalogue, à la même empreinte ; la couture `base` | `base_bessin` passe ; `base_large_barfleur` est produite aux mêmes octets en deux passes et raccordée à `base_bessin` ; le rapport est écrit.

## Références
Documents utilisés : journaux `monde_base_bessin.md`, `monde_base_extension_outils.md`, `monde_base_cellule.md`, `monde_base_baie_de_seine.md` ; `docs/90_organisation.md` § 14.6.
Documents utiles : `outils/monde_s57/exporteur.py`, `maitre_essai.py` ; `outils/monde_socle/base_couture.py`.
