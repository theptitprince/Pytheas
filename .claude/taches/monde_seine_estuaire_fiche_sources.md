Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.3 (dont 7.3.4, 7.3.5, 7.3.7), 7.4, 7.5.1, 7.5.2, 7.6.3 et 7.8.1 étapes 1 et 2. Lis ensuite le compte rendu de la préparation, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine.md` (mesures et scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\7d150e70e4277fd7\497aff6a-d054-464f-be93-c0d9f2626dc9\scratchpad\seine\`, dont `axe.npy`, l'axe du fleuve en Lambert Manche, et `osm.pkl`). Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\seine` (dépôt Monde, branche `chantier/seine`, HEAD = 7149c69, copie de travail propre). Aucun commit, aucun push, aucun repère git ; aucun `git checkout`, `restore`, `stash` ni `reset`.

## Décisions d'ETDEL (15/11/2026)
1. La Seine se produit **par tronçons, zones à part, d'aval en amont**, jusqu'à l'amont du pont de Brotonne (emprise B). Cette tâche ne porte que sur le **premier tronçon, l'estuaire** : de la tête des digues à 5 km en amont de Honfleur le long de l'axe (amont du pont de Normandie, qui est à 3,4 km).
2. **Départ aval à x = 603 300**, limite Ouest de Port 2000, contre lui.
3. **Honfleur reste hors de la zone** : la limite ferme l'entrée de son avant-port de rive à rive.
4. La BD ORTHO à 20 cm du tronçon peut être téléchargée.

## À faire
### Étape 1 : fiche `config/zones/seine_estuaire.toml`
Sur le modèle de `config/zones/port_2000.toml`, tables de l'étape 1 seulement (`[zone]`, `[emprise]`, `[echelles]`, `[s57]`, `[mnt]`, `[niveaux]`, `[sources]`, `[relief]`, `[apercus]`).
- `[zone]` : zone `seine_estuaire` ; code de trois majuscules (§ 7.3.7), `SES` par défaut, distinct de ceux des autres fiches (regarde, sans rien y écrire, `config/zones/` ici et dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, `chantiers\base`, `chantiers\antifer`).
- `[emprise]` : rectangle calé sur la grille de 1 km, le plus serré possible ; contour **proposé**, chaque sommet avec son motif (OSM, BD ORTHO du décor, relief), selon les règles du § 7.5.1 :
  - Ouest : x = 603 300, en pleine eau.
  - Nord : la limite Sud du patch de Port 2000, **sommet pour sommet** (de 603 300 / 467 000 à 610 000 / 466 700, fiche `port_2000.toml`), sans surface commune ; à l'Est de x = 610 000, 150 m au Nord de la digue basse du Nord jusqu'à son bout, puis la rive droite avec une bande de terre.
  - Sud : la digue du Ratier et 150 m derrière elle, puis la rive gauche avec une bande de terre ; l'entrée de l'avant-port de Honfleur fermée de rive à rive (dis où, et ce qu'il y a de part et d'autre).
  - Est : en travers du fleuve à l'abscisse 5 km de l'axe, de rive à rive, en zone calme ; les piles et culées du pont de Normandie dans la zone.
  - Bande de terre : assez pour porter digues, perrés, chemins de rive et culées ; dis la largeur retenue par secteur et pourquoi. Toute autre entrée d'eau (canal, crique, embouchure) fermée de rive à rive, listée.
  - Donne la surface (eau, estran, terre, digues), la longueur de limite commune avec Port 2000, les coins en WGS84 par le module géo.
- `[s57]` : nom de cellule selon la règle des fiches existantes, édition 1.
- `[niveaux]` : comme à Port 2000, mais **attention** : à l'Est de 0,242° E les surfaces `maree/ZH.f32` et `maree/PM95.f32` sont extrapolées (le modèle n'a plus de mer). Donne les valeurs des surfaces et leur étendue dans le contour, les valeurs du site RAM « PK 355,850 : Honfleur » et de « PK 364,775 : Balise A », l'écart entre les deux, et propose le site et les valeurs de la fiche en disant ce qui reste douteux. Ne corrige rien au socle.
- `[mnt]`, `[relief]` : pas de 5 m ; boîtes.
- `[sources]` : chaque source employée, date et licence.
- Les outils qui lisent une fiche doivent la charger sans erreur : essaie ceux qui ne produisent rien ; liste ce qui, dans le code, suppose un port (un contour compact, un alignement, une seule image de carte) et gênerait un tronçon de fleuve, **sans rien corriger**.

### Étape 2 : sources
- **LiDAR HD de l'IGN, MNT et MNS à 1 m** sur les terres et les digues du contour, par `python -m outils.monde_s57.telecharger_lidar seine_estuaire` (accord permanent d'ETDEL) ; dis le volume.
- **BD ORTHO à 20 cm** sur les terres, les digues et 100 m autour : écris la liste des dalles dans la fiche (`ortho_20cm_dalles`, comme à Port 2000) et dis leur nombre et le volume attendu. Le téléchargement passe par `outils/monde_socle/telecharger.py`, que cette tâche **ne modifie pas** : si le jeu d'une nouvelle zone demande d'y ajouter une ligne, **ne télécharge pas**, et écris dans le compte rendu la ligne exacte à ajouter et où.
- **Rien d'autre ne se télécharge.** N'ouvre pas le service de cartes du SHOM. Aucun compte, aucune connexion, aucune clé.
- **Registre** (`sources/registre.csv`) : ton téléchargement inscrit par l'outil du registre, s'il le fait sans modifier un outil ; sinon dis ce qu'il faut.
- **Contrôle des sources sur le contour**, source par source de la table du § 7.4.1 : part couverte (terres, eau et estran), date, ce qui manque encore. Recompte ce que la préparation a compté pour ce tronçon (balisage du SHOM, épaves, Litto3D) et dis les écarts.
- **Feux** : ceux du tronçon dans la Pub 114 (`sources/telechargements/msi_nga`), si son texte se lit sans rien installer, à côté de ceux du balisage du SHOM, avec les désaccords. Rien n'entre au maître.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\seine`, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8` (shapely, numpy, pyogrio sans geopandas, rasterio, matplotlib, Pillow ; n'installe rien) ; géodésie : `from pytheas.commun import geo`. **Tu ne crées que `config/zones/seine_estuaire.toml`, des fichiers sous `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\ign_lidar_hd_seine_estuaire\`, et une ligne du registre.** Tu ne modifies aucun fichier de `outils/`, aucune autre fiche, aucun maître, rien dans `docs/`, rien dans les autres chantiers. Tes scripts et tes vues vont dans `C:\Users\Etienne\AppData\Local\Temp\claude\7d150e70e4277fd7\497aff6a-d054-464f-be93-c0d9f2626dc9\scratchpad\seine_estuaire\`. Aucune fenêtre. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode ; aucun lieu placé de mémoire. Dans les fichiers du dépôt : en-tête « ETDEL © 2026 — <rôle> », aucune mention de l'outil de développement, du travail par agents ni de « l'agent principal » (écrire « décision d'ETDEL du … »). Le moins de code possible. Une commande de plus de deux minutes se lance en arrière-plan.

## Compte rendu, 35 lignes au plus
La fiche (code, rectangle, contour, fermetures, surfaces, cellule, niveaux et ce qui y est douteux) ; ce qui a été téléchargé (volume, registre) ; les dalles de la BD ORTHO et la ligne d'outil à ajouter s'il en faut une ; la table de couverture des sources ; les feux de la Pub 114 face au SHOM ; ce qui dans le code gênerait un tronçon de fleuve ; ce qui est douteux ou non vérifié. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_estuaire_fiche_sources.md`, terminé par ses références (documents utilisés, puis documents utiles). Joins une vue du contour proposé sur la BD ORTHO du décor, avec la limite de Port 2000, les digues et l'axe : `D:\CLAUDE_CODE\_SIMU\captures\monde_seine\estuaire_contour.png`.
