Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.3 (conventions, dont 7.3.4, 7.3.5 et 7.3.7), 7.4 (sources, registre), 7.5.1 et 7.5.2, 7.8.1 étapes 1 et 2, et dans § 7.13.2 les lignes sur Port 2000. Lis aussi le compte rendu de la préparation, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_port_2000_preparation.md` (ses mesures sont dans `C:\Users\Etienne\AppData\Local\Temp\claude\3148a620a0928fbc\989c07e0-c1d9-479e-9940-accd38c59b95\scratchpad\port_2000\`, dont `contours.toml`). Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, HEAD = 4dd9d7f, copie de travail propre). Aucun commit, aucun push, aucun repère git ; aucun `git checkout`, `restore`, `stash` ni `reset`.

## Décisions d'ETDEL (13/11/2026)
1. Port 2000 est une **zone à part, `port_2000`** ; la zone `le_havre`, sa fiche, ses maîtres, ses gels et ses sorties ne sont pas touchés.
2. **Contour C** de la préparation (`contours.toml`, table `[C]`) : validé par ETDEL sur la vue. Tu le reprends tel quel ; tu ne déplaces un sommet que s'il enfreint une règle de tracé du § 7.5.1 (limite en pleine eau ou en terrain plat, jamais le long d'un quai), et tu le dis.
3. Les portiques seront du décor de l'étape 10, hors du maître : rien à prévoir pour eux ici.
4. La BD ORTHO à 20 cm peut être téléchargée là où elle sert.

## À faire
### Étape 1 : fiche `config/zones/port_2000.toml`
Sur le modèle de `config/zones/le_havre.toml` (tables de l'étape 1 seulement : `[zone]`, `[emprise]`, `[echelles]`, `[s57]`, `[mnt]`, `[niveaux]`, `[sources]`, `[mentions]` si l'étape 1 la porte, `[relief]`, `[apercus]` ; les tables des étapes suivantes viendront avec elles).
- `[zone]` : code d'identifiants selon § 7.3.7, distinct de `LHV` ; dis lequel et pourquoi.
- `[emprise]` : rectangle calé sur la grille de 1 km ; contour C, **chaque sommet avec son motif** (ce qu'il y a sous lui d'après OSM, la BD ORTHO, le relief), les sommets communs avec le contour du pilote nommés comme tels ; coins en WGS84 par le module géo.
- `[s57]` : noms de cellule de port et d'approche selon la règle du pilote (`XX5LEHAV`, `XX4LHAPP`), édition 1.
- `[niveaux]` : ZH et PM du coefficient 95 lus aux surfaces de marée du socle, de la même façon qu'au pilote ; donne la valeur retenue, où elle est lue, et **l'étendue (minimum, maximum) de chacune dans le contour C**, estuaire compris ; rattachement des sources au NM comme au pilote.
- `[mnt]`, `[relief]` : pas de 5 m ; boîtes.
- `[sources]` : chaque source employée, avec date et licence.
- Les outils qui lisent une fiche doivent la charger sans erreur : essaie ceux qui ne produisent rien (lecture de la fiche, `gabarit`), et liste ce qui, dans le code, suppose encore la zone `le_havre` ou un seul patch (sans le corriger, sauf si c'est une ligne évidente dans `outils/monde_s57/` : alors dis-le).

### Étape 2 : sources téléchargeables par script
- **LiDAR HD de l'IGN, MNT et MNS à 1 m** sur les terres du contour (quai, terre-pleins, digue François le Chevalier, jetée et presqu'île de la CIM), par `python -m outils.monde_s57.telecharger_lidar` : accord permanent d'ETDEL.
- **BD ORTHO à 20 cm** sur ces mêmes terres, plus 100 m autour : accord d'ETDEL donné. Pas sur l'eau ni sur l'estran de l'estuaire (là, la carte du SHOM prime). Par le script et le dossier qui ont servi au pilote (`sources/telechargements/ign_bd_ortho`, `outils/monde_socle/telecharger.py`) ; dis le nombre de dalles et le volume.
- **Rien d'autre ne se télécharge** : pour toute autre source manquante, tu dis laquelle et par quel moyen admis elle s'obtient. N'ouvre pas le service de cartes du SHOM : l'agent principal prend lui-même les vues du plan, dans `sources/telechargements/shom_raster_marine_port_2000_1m/` (n'y touche pas). Aucun compte, aucune connexion, aucune clé.
- **Registre** (`sources/registre.csv`, § 7.4.3) : tes téléchargements inscrits par l'outil du registre.
- **Contrôle des sources sur le contour C**, source par source de la table du § 7.4.1 : part du contour couverte (terres d'un côté, eau et estran de l'autre), date, et ce qui manque encore après tes téléchargements. Recompte ce que la préparation avait compté (parts de couverture) et dis les écarts.
- **Feux** : lis la Pub 114 (`sources/telechargements/msi_nga`) pour les feux de Port 2000 si tu peux le faire sans rien installer (le texte d'un PDF se lit souvent sans bibliothèque ; sinon dis-le) ; liste-les (numéro, nom, caractère, hauteur, portée, secteurs) à côté de ceux du balisage du SHOM, avec les désaccords. Rien n'entre au maître à cette étape.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`, `PYTHONIOENCODING=utf-8` (shapely, numpy, pyogrio, rasterio, matplotlib, Pillow ; n'installe rien) ; géodésie : `from pytheas.commun import geo`. Tu ne crées que `config/zones/port_2000.toml` et des fichiers sous `sources/` (et, s'il le faut, une ligne dans un outil de `outils/monde_s57/` ou `outils/monde_socle/`, dite dans le compte rendu) ; ni `outils/monde_3d/`, ni `banque/`, ni `outils/monde_recette/`, ni `docs/`, ni rien de la zone `le_havre`. Aucune fenêtre. Rien n'est inventé : chaque valeur avec sa source, `# lu sur la carte` ou `# ESTIME` et sa méthode. Rien de ce qui vient de la carte du SHOM ne sort du dépôt Monde et de `sources/`. Dans les fichiers du dépôt : en-tête « ETDEL © 2026 — <rôle> », aucune mention de l'outil de développement, du travail par agents ni de « l'agent principal » (écrire « décision d'ETDEL du … » ou « décision de conception du … »). Le moins de code possible.

## Compte rendu, 35 lignes au plus
La fiche (code, rectangle, contour et sommets touchés, cellules, niveaux avec leur étendue) ; ce qui a été téléchargé (dalles, volume, registre) ; la table de couverture des sources sur C ; les feux de la Pub 114 face au SHOM ; ce qui dans le code suppose encore `le_havre` ; ce qui est douteux ou non vérifié ; ce qui doit entrer dans `docs/30_monde.md`. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_port_2000_fiche_sources.md`, terminé par ses références (documents utilisés, puis documents utiles).
