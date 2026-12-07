# Journal — monde_antifer_visibilite (agent monde_3d, 23/11/2026)

Copie `chantiers\antifer`, branche `chantier/antifer`, tête `947744e`. Rien n'est commité. Seul `outils/monde_3d/visibilite.py` est modifié. Scripts et journaux : `scratchpad\antifer\visibilite\` (`chaine.sh`, `vis_dump.py`, `comparer.py`, `par_tuile.py`, `sha.sh`, `vue\planche.py`, `temps1\*.log`, `temps2\*.log`).

## Temps 1 : sans Antifer

### Le diff de `visibilite.py`
```diff
-Observateurs : mailles d'eau navigable tous les `pas` m (réseau aligné sur des multiples de 50 m), à moins de la
+Observateurs : mailles d'eau navigable tous les `pas` m (réseau Lambert absolu, sans lien à la boîte), à moins de la
@@
-ALIGNE = 50.0      # m : la boîte des grilles commence sur un multiple de ce pas, réseau des observateurs fixe
+ALIGNE = 50.0      # m : la boîte des grilles commence sur un multiple de ce pas (mailles sur un réseau fixe)
@@ def distances
                 k = int(round(pas_obs / PAS))
-                ll, cc = np.nonzero(g["eau"][k // 2::k, k // 2::k])
-                obs = np.column_stack([x0 + (cc * k + k // 2 + 0.5) * PAS, y1 - (ll * k + k // 2 + 0.5) * PAS])
+                # réseau Lambert absolu de k·PAS m : le même quelle que soit la boîte (entrée d'un maître dans la zone)
+                c0, l0 = int(round(k // 2 - x0 / PAS)) % k, int(round(k // 2 + y1 / PAS)) % k
+                ll, cc = np.nonzero(g["eau"][l0::k, c0::k])
+                obs = np.column_stack([x0 + (cc * k + c0 + 0.5) * PAS, y1 - (ll * k + l0 + 0.5) * PAS])
```

**Choix de la phase du réseau (décidé seul).**
- Un observateur est au centre d'une maille de 2 m, donc à une coordonnée impaire. Il ne peut pas être exactement sur un multiple de 24 m.
- J'ai gardé la règle d'avant (`k // 2` mailles après le pas), mais comptée depuis l'origine Lambert et non plus depuis le coin de la boîte :
  - passe à 300 m (k = 12) : E = 24 n + 13 m, N = 24 m + 11 m ;
  - passe à 1 km (k = 25) : E = 50 n + 25 m, N = 50 m + 25 m.
- La passe à 1 km ne change pas. La boîte est déjà calée sur 50 m (`ALIGNE`) ; `c0` et `l0` y valent 12 = `k // 2`, comme avant. Seule la passe à 300 m dépendait du coin.
- La grille de 2 m elle-même ne bouge pas, puisque son coin est toujours un multiple de 50 m.

### Contrôle court avant la chaîne (`vis_dump.py` : `preparer`, puis `placer` arrêté juste après `visibilite.distances` ; sans Blender, rien d'écrit dans `build\`)
- Trois relevés des distances :
  - ancien code sans Antifer : 3 003 bâtiments vus, 1 122 à moins de 300 m ;
  - nouveau code sans Antifer : 3 004 vus, 1 118 à moins de 300 m (7 013 observateurs au lieu de 7 008 à 300 m ; 3 912 à 1 km dans les deux cas) ;
  - nouveau code avec Antifer : 3 049 vus.
- **Nouveau sans Antifer contre nouveau avec Antifer** : les 3 004 bâtiments du Havre, de Port 2000 et de l'estuaire ont la même distance au bit près ; aucun n'apparaît ni ne disparaît. C'est ce que le temps 2 doit montrer sur les fichiers.

### Chiffres du temps 1 (ancien code contre nouveau, sans Antifer)
- **Distances** : sur 3 015 bâtiments vus avant ou après, 2 034 sont égaux au bit et 981 diffèrent.
- **Bande d'enrichissement changée** (moins de 300 m, de 300 m à 1 km, au-delà ; seuils `DETAIL` et `LIDAR` de `bati_enrichi.py`, les seuls par où la distance agit) :
  - Le Havre : 39 bâtiments ;
  - Port 2000 : 18 ;
  - estuaire : 0.
- **Écart le plus fort** : LHV-BUISGL-0581, vu à 194 m avant et à 862 m après (668 m). Ensuite PDM-BUISGL-8440 (222 → 832 m) et LHV-BUISGL-3944 (298 → 836 m).
  - 12 bâtiments sont vus à moins de 1 km après et ne l'étaient pas avant (LHV-BUISGL-0151 à 288 m, par exemple) ; 11 ne le sont plus (LHV-BUISGL-2639, vu à 98 m avant).
  - C'est la sensibilité connue du réseau à 24 m : une rue étroite vue d'un observateur, ou non, selon 8 m de décalage. L'étude du front de mer admettait cette convergence au pas de 25 m.
- **Fichiers** (`sha.sh`, au format de `ref_sha256.txt`) : 800 fichiers, ni neuf ni disparu ; 16 changés.
  - 13 `remarquables/bati_15_*` : `16392_11184`, `16393_11184`, `16393_11185`, `16393_11187`, `16394_11184`, `16394_11185`, `16394_11187`, `16395_11184`, `16395_11185`, `16396_11184`, `16396_11185`, `16397_11187`, `16398_11186`.
    - Les 11 du temps B y sont, plus `16396_11184` et `16397_11187`.
    - Bâtiments changeant de bande, par tuile : 16393_11185 : 10 ; 16394_11184 : 9 ; 16393_11184 : 6 ; 16394_11185 et 16397_11187 : 5 ; 16395_11184, 16395_11185, 16398_11186, 16396_11185 : 4 ; 16392_11184 : 3 ; les trois autres : 1.
  - `manifeste.json`, `monde.json` et `paquet.json` : la version seule.
  - Tous les autres fichiers, qui ne dépendent pas de la visibilité, gardent leurs octets : terrains, altitudes, sol, ouvrages, index, `balisage.json`, `obstacles.json`, catalogue, cellules, marée. Aucune autre différence.
- **Départ propre.** Au début du temps 1, `build\monde` était le monde avec Antifer (94a3a21a603c, 971 fichiers).
  - Je l'ai renommé `build\monde_94a3a21a603c`, puis j'ai mis à sa place la copie de référence `scratchpad\antifer\ref_monde`. Ses 800 SHA-256 sont égaux à `ref_sha256.txt`, vérifié.
  - Sans cela, les 54 dossiers de tuiles d'Antifer et ses cellules seraient restés en trop.
  - `grilles --controle` est en tête de la chaîne, comme au temps B : les parents 11/1024/697 et 9/256/174 reviennent aux octets d'avant Antifer.
- **Chaîne** (`temps1\chaine.log`), tous les codes à 0 :
  - grilles de 07:56 à 07:57 ;
  - monde de 07:57 à 08:23 ;
  - donnees_moteur jusqu'à 08:24, « deuxième passe : mêmes octets, même version » ;
  - monde --controle jusqu'à 09:13 ;
  - paquet jusqu'à 09:23, 14 cellules ;
  - recette de 09:23 à 09:40 ;
  - preuve de 09:40 à 10:20.
- **Version du monde sans Antifer : 160122cf202e.**
- **Recette** : « Recette CONFORME : 0 contrôle(s) en échec sur 220, 0 écart(s) ».
- **Preuve** : « Preuve FAITE : 0 défaut(s) non détecté(s) sur 27 ».
- **SHA-256 de ce monde** : `scratchpad\antifer\ref_sha256_visibilite.txt`, copie dans `scratchpad\antifer\visibilite\`. Après la preuve, `build\monde` est toujours aux mêmes octets.

### Vue
- `D:\CLAUDE_CODE\_SIMU\captures\antifer\visibilite\bati_15_16393_11185_avant_apres.png`. C'est la tuile qui a le plus de bâtiments changeant de bande (10).
- Moyen : celui des planches de bâti, `banque_remarquables_blender.py` sur une description de planche. Les deux rangs sont pris à la même échelle et à la même vue :
  - en haut, `bati_15_16393_11185.glb` du monde de référence 1c1ef0a3d43e ;
  - en bas, celui du monde 160122cf202e.
- Description : `scratchpad\antifer\visibilite\vue\planche_16393_11185.json`, écrite par `vue\planche.py`.
- Ce qu'on voit :
  - la plupart des immeubles sont identiques ;
  - au centre, plusieurs blocs changent : rez-de-chaussée et toits tirés du LiDAR apparaissent ou disparaissent, avec leurs ombres.

## Temps 2 : avec Antifer

### Fiche du monde et chaîne
- `config/monde.toml` est remis tel qu'à `947744e` (`git checkout 947744e -- config/monde.toml`).
  - **Il reste ainsi à la fin de la tâche** : avec Antifer, sans différence avec la tête.
  - `git status` ne montre que `outils/monde_3d/visibilite.py`.
- Même chaîne qu'au temps 1, sur le monde sans Antifer du temps 1 (`temps2\chaine.log`).
  - grilles, de 10:21 à 10:22 ;
  - monde, jusqu'à 10:52 ;
  - donnees_moteur, jusqu'à 10:52 ;
  - monde --controle, jusqu'à 11:38 : « deux passes, memes SHA-256 sur 418 fichiers » ;
  - paquet, jusqu'à 11:48 : 16 cellules ;
  - recette, jusqu'à 12:05, code 1 ;
  - preuve, à partir de 12:05.
- Tous les codes sont à 0, sauf la recette (voir plus bas).
- Le travail a été interrompu une fois pendant `monde`, par une erreur de l'API. La chaîne a continué en arrière-plan ; elle n'a été ni relancée ni doublée.
- Un `monde --controle` d'une autre session tournait en même temps, dans `chantiers\3D` (son dossier de travail a été vérifié). Je n'y ai pas touché.
- « bati vu de l'eau : 3049 batiments a moins de 1000 m, dont 1141 a moins de 300 m » ; « bati antifer : 763 construits ».

### Preuve : aucun fichier du Havre, de Port 2000 ni de l'estuaire ne change
- Comparaison à `ref_sha256_visibilite.txt` (`sha.sh`, puis `preuve_t2.py`, qui range chaque différence dans une classe admise ou la refuse).
- Le monde compte 971 fichiers : les 800 du temps 1, plus 171 neufs. Aucun n'a disparu.
- **Non admis : 0.** Les différences, toutes admises :
  - **Tuiles d'Antifer** : 128 fichiers neufs sous `tuiles/15` et `remarquables/bati_15_*`, et 30 sous `tuiles/13` et `bati_13_*`.
    - Ils sont tous dans le rectangle de la liste d'Antifer : 15 de x 16390 à 16399 et y 11158 à 11163 ; 13 de x 4097 à 4100 et y 2789 à 2791.
  - **Parents** : `tuiles/11/1024/697` et `tuiles/9/256/174` (`altitude.bin`, `terrain.glb`).
  - **Ajouts** : 11 remarquables d'Antifer, `banque/balisage/bouee_marque_speciale.glb`, les cellules XX5ANTIF et XX4ANAPP.
  - **Index, balisage, obstacles, catalogue** (`ajouts.py`, comparés entrée par entrée à ceux du temps 1, qui sont aux octets de la référence) : rien n'y disparaît ni n'y change, sauf la `source` des deux parents.
    - `balisage.json` : 1 758 feuilles ajoutées, aucune disparue ni changée ;
    - `obstacles.json` : 43 ajoutées ;
    - `banque/catalogue.json` : 21 ajoutées ;
    - `tuiles/index.json` : 54 tuiles ajoutées ; la `source` des deux parents gagne `antifer` (9/256/174 : `le_havre, port_2000, seine_estuaire, antifer, base` ; 11/1024/697 : `antifer, base`). Les placements existants sont inchangés.
  - **Version** : `monde.json` (la version seule, vérifié par diff), `manifeste.json`, `paquet.json`, `mentions.md` et `ecdis/ENC_ROOT/CATALOG.031`.
- Les 14 cellules existantes, les 13 `bati_15_*` du Havre et de Port 2000 changés au temps 1, et tous les autres fichiers du Havre, de Port 2000 et de l'estuaire gardent leurs octets du temps 1.
- **L'entrée d'Antifer ne fait plus bouger le bâti du Havre.**

### Version, recette et preuve
- **Version du monde avec Antifer : 298ded3fceaf**, 971 fichiers, 16 cellules. Le manifeste est « complet et exact : les 969 fichiers livrés et eux seuls ».
- **Recette** : « Recette NON CONFORME : 2 contrôle(s) en échec sur 234, 4 écart(s) ». Ce sont les deux échecs connus d'Antifer, non corrigés comme le demande la tâche :
  - « Fonds : profondeur de la carte ≤ profondeur du fond » : « plus profonds que le fond, jusqu'à 9.33 m en x = 607215.5, y = 489980.5 ». C'est l'isobathe au quai du port de service.
  - « Cotes » : « ANT-LIGHTS-0029 : foyer à 138.23 m, au-dessus de ANT-BCNSPP-0006 (128.61 m) » et « ANT-LIGHTS-0030 : foyer à 116.23 m, au-dessus de ANT-BCNSPP-0008 (110.32 m) ». Ce sont les feux de l'alignement.
  - Tous les autres contrôles sont OK.
- **Preuve** : code 0, « Preuve FAITE : 0 défaut(s) non détecté(s) sur 27 », de 12:05 à 12:54. Après elle, `build\monde` a toujours les mêmes octets (971 fichiers).

### Vues
- Aucune nouvelle. Le bâti du Havre ne change pas entre le temps 1 et le temps 2, et il n'y a toujours pas de vue du monde en pyramide hors de Godot (journal `monde_antifer_niveaux.md`).
- La vue du temps 1 vaut aussi pour le monde avec Antifer.

### À faire et fichiers
- `build\monde` est le monde 298ded3fceaf.
- `build\monde_94a3a21a603c` est l'ancien monde avec Antifer, à l'ancienne visibilité. Il est gardé pour comparaison et peut être effacé.
- L'orchestrateur commite le temps 1 à part : `outils/monde_3d/visibilite.py` seul.
- Rien n'est à changer dans `docs/`. Le journal `monde_antifer_niveaux.md` (temps B, point 7) est caduc sur deux points :
  - les 11 fichiers cités ;
  - son affirmation que toute correction change le Havre.

## Références
**Documents utilisés**
- `.claude\taches\monde_antifer_visibilite.md` (la tâche).
- `.claude\taches\journal\monde_antifer_niveaux.md`, temps B, point 7 (motif mesuré des 11 fichiers).
- `.claude\agents\monde_3d.md` ; `docs/00_cadre.md` ; `docs/90_organisation.md`.
- `docs/30_monde.md` : § 7.5.2 « Port d'une ville », § 7.8.1 étape 8 et question ouverte 36 (bâti vu de l'eau).
- `outils/monde_3d/visibilite.py`, `bati_enrichi.py` (seuils `DETAIL`, `LIDAR`), `monde.py` (`placer`, `main`), `banque_bati.py` et `banque_remarquables_blender.py` (planche).

**Documents utiles**
- Journal `monde_front_de_mer_etude.md` (étude du 18/11/2026 : pas des observateurs, convergence à 25 m).
- `docs/30_monde.md` § 7.9.3 « Bâti ressemblant ».
