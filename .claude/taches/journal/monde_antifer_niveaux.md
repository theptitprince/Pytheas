<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_niveaux (agent monde_3d) -->
# Niveaux par maître dans une zone fine (agent monde_3d, 23-24/11/2026)

## Temps A : les outils, sans Antifer

Copie `chantiers\antifer`, branche `chantier/antifer`, tête `d81831b`. Rien n'est commité et aucun repère n'est posé.
- Ni `config/monde.toml` ni les fiches de zone ne changent.
- Le maître, le MNT et les gels d'Antifer ne sont pas touchés.
- `build\monde` est régénéré en entier, aux mêmes octets.

### Règle appliquée
- **Maille** : les niveaux du maître qui fournit la maille. C'est le contour qui la contient, par rang : la règle de F5 dans `grilles.preparer`, inchangée.
- **Objet** : les niveaux du maître qui le fournit, c'est-à-dire celui dont la copie est gardée par « rien ne se crée deux fois » (contour, sinon le plus ancien).
  - Choix : l'objet suit le maître qui le porte, sans recherche géométrique, parce que son `HEIGHT` est écrit sur la PM95 de ce maître.
  - C'est déjà ce que faisaient `generer.placements`, les grues (`monde.py:563`), `donnees_moteur.calculer`, `sol.py` et la recette par maître.
- **Référence** : `monde.json`, le ZH de la coupe du terrain (`monde.py:753`), le test de la tuile d'eau (`monde.py:409`) et `S["pm95"]` prennent le maître le plus ancien de la zone, `S["maitres"][0]` par rang, soit `le_havre`.
  - Choix : le test de la tuile d'eau reste lui aussi au ZH de référence, comme la coupe.

### Outils changés, fichier par fichier
- **`outils/monde_3d/grilles.py`**
  - L'assertion d'une seule PM95 est levée. `S["pm95"]` et `S["pm95_32"]` sont la PM95 du maître le plus ancien ; ils ne servent plus qu'à l'affichage et à `monde.py`.
  - Nouveau `S["pm95_maitre"]` : la PM95 de chaque maître, en float32.
  - Nouveau `S["pm5"]` : la grille, de la forme de F5, de la PM95 du maître de chaque maille de 5 m, en float32 et NaN hors des maîtres. Elle se remplit dans la même boucle que F5.
  - Toile (`_preparer_toile`) : la maille de bord est « en eau » si elle est sous `pm5`.
  - `_agreger` (13, 11, 9) : la majorité terre ou eau se compte sur `_blocs(pm5)`.
  - `_attendue` (seconde écriture) : chaque valeur prise au MNT d'un maître se compare à la PM95 de ce maître, `S["pm95_maitre"][m]`, sans lire `pm5`.
- **`outils/monde_3d/monde.py`**
  - L'assertion d'un seul ZH est levée (l. 118) : `S["zh"]` est le ZH du maître le plus ancien.
  - L'assertion d'une seule PM95 est levée dans le placement (l. 551).
  - `pm95` devient `{id_monde: PM95 de son maître}` pour le bâti collé. Il passe à `visibilite.distances` et à `bati.construire`.
  - Les lignes 143 et 375 (sol hors des maîtres, fiche `HORS = le_havre`) ne changent pas : elles lisent `S["pm95"]`, égal à la PM95 du Havre.
- **`outils/monde_3d/bati.py`** : `construire(maitre, pm95: float | dict, …)` ; faîtage = `HEIGHT + pm95[id_monde]` si `pm95` est un dict, sinon le scalaire. C'est le motif déjà employé pour `sol`. Les appelants scalaires (`generer.py`, `bati_enrichi.py` 622-757) ne changent pas.
- **`outils/monde_3d/visibilite.py`** : `grilles` et `distances` acceptent le même `float | dict` ; la hauteur de chaque bâtiment (l. 104) se calcule de même. La ligne 82 (eau sous le ZH de chaque maître) était déjà par maître.
- **`outils/monde_3d/donnees_moteur.py`**
  - `monde()` : plus d'arrêt sur des niveaux différents. Les niveaux de `monde.json` sont ceux de `maitres[0]`, le plus ancien, avec le même aller-retour `json.dumps(sort_keys=True)`.
  - `controler_monde()` : ces niveaux se contrôlent contre ce seul maître.
  - `calculer` (l. 180) et `controler` (l. 303) étaient déjà par maître.
- **`outils/monde_recette/recette.py`**
  - `monde_livre` du monde : les niveaux de `monde.json` se comparent à ceux du maître le plus ancien des zones, et non plus à chaque fiche.
  - `fonds_du_monde`, seconde écriture indépendante de `grilles.py` : grille `pm5` propre, remplie dans sa boucle F5 depuis les fiches. Elle sert à la majorité terre ou eau (`agreger`) et au bord de la toile (`f5 < pm5`).
  - Le commentaire « PM95 égales d'un maître à l'autre » est remplacé.
  - Les contrôles par maître (`controler`, l. 365) prenaient déjà les niveaux de la fiche du maître.

### Vus et laissés tels quels
- `sol.py` 202 et 217, `bati_enrichi.py` 501 : par fiche de maître.
- `bati_enrichi.py` 622 et 725 : outils `--identite` et `--planches`, limités à `le_havre` et `port_2000`, en scalaire.
- `preuve.py` 253 : par maître.
- `preuve.py` 419 : ZH de port_2000 pour une sonde de port_2000.
- `preuve.py` 500 : PM95 du maître du MNT, pour choisir un nœud.
- `paquet.py` et `pyramide.py` : ne lisent ni ZH ni PM95.
- `generer.py` : l'ancien découpage, une zone à la fois.

### Réception (sorties réelles, journaux dans `scratchpad\antifer\tempsA\`)
Base vérifiée avant tout changement : `sha256sum -c ref_sha256.txt` donne 800 fichiers égaux. La chaîne a ensuite tourné dans cet ordre (`chaine.log`), tous les codes de retour à 0 :
1. **`grilles --controle`** (toutes les tuiles), de 00:26 à 00:27.
   - Sortie : « PM95 3.15 m, 34 fonds dragues ».
   - Niveau 15 : 94 écrites et 74 non écrites ; niveaux 13, 11 et 9 : 51, 35 et 7.
   - Deux passes aux mêmes SHA-256 sur 187 tuiles.
   - 15 : mailles égales au MNT maître au bit près (le_havre 498 248, port_2000 1 055 432, seine_estuaire 237 083).
   - 13, 11, 9 : « 2000 mailles tirées … recalculées, égales au bit près ». `_attendue` est donc exercée.
2. **`monde`**, de 00:27 à 00:50 : « 718 pieces a construire, doublons aucun », 187 tuiles.
3. **`donnees_moteur --monde --controle`**.
   - Tous `ok`, dont « niveaux de monde.json égaux à ceux du maître le plus ancien (le_havre) ».
   - Manifeste : 798 fichiers, version 1c1ef0a3d43e ; « deuxième passe : mêmes octets, même version ».
4. **`monde --controle`**, de 00:51 à 01:59.
   - « deux passes, memes SHA-256 sur 358 fichiers ».
   - Index de 187 tuiles ; terrain de 156 tuiles, coupe au ZH, écart max 0,007 mm ; bords communs identiques.
   - 497 id_monde ; 410 ouvrages à l'ancien découpage au mm ; 170 placements.
   - 32 144 bâtiments, dont 1 149 enrichis ; 37 décors.
   - Sol : le_havre à 2,33 % et port_2000 à 1,40 % au bord d'une classe, 0 loin d'un bord.
5. **`paquet --monde --controle`**, de 01:59 à 02:10.
   - Tous `ok`. « paquet.json : format 2, monde manche, version 1c1ef0a3d43e = celle de manifeste.json et de monde.json ».
   - 14 cellules ; « 798 fichiers livrés et eux seuls ».

**SHA-256** : sur `build\monde`, après la chaîne, `sha256sum -c ref_sha256.txt` ne trouve aucun écart. **Les 800 fichiers sont égaux.**
- La liste des fichiers est elle aussi identique : 800, aucun en plus ni en moins (`diff` vide).
- **Version du monde : 1c1ef0a3d43e**, la même dans `monde.json`, `manifeste.json` et `paquet.json`.

**`pyramide --controle`** : il échoue à la seule ligne 312, l'assertion de l'ordre des rangs (1 à 12, 20, 21, 22, 13, 14). Rejoué sans elle (`scratchpad\antifer\controle_sans_312.py`) : « embouchure_seine (168, 51, 35, 7) : toutes les autres assertions passent ». **C'est la seule.**

### Essai en mémoire avec Antifer (rien d'écrit)
Les SHA-256 égaux ne prouvent que la non-régression, puisque les trois maîtres actuels ont les mêmes niveaux. D'où `scratchpad\antifer\tempsA\essai_memoire.py` : la zone `embouchure_seine` plus `antifer` (rang 100), en mémoire, sortie dans `essai_memoire.log`.
- `grilles.preparer` passe là où il s'arrêtait au journal précédent.
- `pm5` vaut f32(3,24) sur les 775 994 mailles de 5 m d'Antifer et f32(3,15) sur les 2 408 544 autres. Elle est NaN exactement là où F5 l'est.
- 104 mailles d'Antifer sont entre 3,15 et 3,24 : en eau à sa PM95, alors qu'elles seraient à terre à celle du Havre.
- Bâti : ANT-BUISGL-0001 a un faîtage de 123,84 = 120,6 + 3,24 ; LHV-BUISGL-0006 un faîtage de 9,32 = 6,17 + 3,15.
- Niveau 13, sur 300 mailles tirées dans le contour d'Antifer : `_agreger` et `_attendue` sont égaux sur les 300.

### Non rejoué
- `recette.py`, avec `fonds_du_monde` et `monde_livre`, n'a pas été rejouée. Elle est modifiée, compilée (`py_compile`), et n'est pas dans la chaîne de réception. La recette du temps B l'exercera.
- `preuve.py` : pas lancée, et non modifiée.

### Limites restantes, et documents que la décision rend caducs (à reprendre par l'agent principal, rien n'est modifié dans `docs/`)
- **Sol hors des maîtres** (`monde.py`, `HORS = "le_havre"`) : les seuils d'estran et la PM95 du sol lointain restent ceux du Havre. Hors du contour d'Antifer, l'estran se classe donc 9 cm trop bas (temps B).
- **Coupe des matériaux et tuile d'eau** au ZH de référence : sur Antifer, la coupe est 23 cm sous son ZH, comme décidé.
- **Décor radar de Pytheas** 9 cm trop bas sur Antifer : déjà à la question 58.
- § 7.3.4 (« un port, un zéro ») et § 7.12.1 : ils ne disent pas encore que deux maîtres d'une même zone fine peuvent avoir des niveaux différents, ni que `monde.json` porte ceux du maître le plus ancien.
  - L'en-tête de `grilles.py` dit encore « eau si ≤ PM95 en float32 » sans préciser « du maître de la maille » ; je ne l'ai pas changé.

### Fichiers
- Modifiés (dépôt) : `outils/monde_3d/{grilles,monde,bati,visibilite,donnees_moteur}.py`, `outils/monde_recette/recette.py`. 40 lignes ajoutées et 35 retirées.
- Non suivis : aucun dans le dépôt. `build\monde` est régénéré aux mêmes octets.
- Scratchpad (`scratchpad\antifer\`) :
  - `edit_grilles.py`, `edit_monde.py`, `edit_moteur.py` : éditions ponctuelles ;
  - `tempsA\chaine.sh` et les journaux `tempsA\*.log` ;
  - `tempsA\essai_memoire.py` ;
  - `tempsA\liste.txt`.

### Références
**Documents utilisés**
- `.claude\taches\monde_antifer_niveaux.md`, `monde_antifer_monde.md` et son journal.
- `docs/30_monde.md` § 7.3.4, § 7.5, § 7.8.1 (étapes 8 et 9), § 7.12.1, question 58.
- `config/monde.toml`, `config/zones/{le_havre,antifer}.toml`.
- `outils/monde_3d/{grilles,monde,bati,visibilite,sol,bati_enrichi,donnees_moteur,generer}.py`, `outils/monde_recette/{recette,preuve}.py`, `outils/monde_s57/paquet.py`.
- `build\rapports\base_monde_controle.log`, `base_paquet_controle.log`.

**Documents utiles**
- `outils/monde_3d/construire_blender.py` (coupe au ZH), `outils/monde_3d/pyramide.py:312`.
- Journal `monde_le_havre_feux_hors_patch_3d.md`, pour le temps B.

## Temps B : Antifer dans `embouchure_seine` (24/11/2026)

Copie `chantiers\antifer`, tête `c025317` (temps A commité par l'orchestrateur). Rien n'est commité et aucun repère n'est posé. Le maître, le MNT et les gels d'Antifer ne sont pas touchés. Journaux : `scratchpad\antifer\tempsB\*.log`.

### Fiche du monde (`config/monde.toml`, 21 lignes ajoutées)
- `antifer = 100` en fin de `[maitres]`, avec un commentaire daté.
- `"antifer"` en fin de la liste `maitres` de `embouchure_seine`.
  - La ligne a dû passer sur deux lignes ; c'est la seule ligne existante touchée, aucun autre ordre ni libellé ne change.
- Les 44 tuiles de 15 et les 10 de 13 de la liste à blanc, en fin de `tuiles_15` et de `tuiles_13`, avec leur commentaire de groupe daté du 22/11/2026. La liste est appliquée en attendant la validation d'ETDEL.
  - 15 : `y11158: 16392-16393 ; y11159: 16391-16399 ; y11160: 16390-16399 ; y11161: 16390-16399 ; y11162: 16392-16398 ; y11163: 16393-16398`.
  - 13 : `y2789: 4097-4100 ; y2790: 4097-4100 ; y2791: 4098-4099`.
- Une ligne de commentaire au niveau 11 : les tuiles de 11 et de 9 d'Antifer sont déjà listées.
- `pyramide.lire_monde` donne 212 tuiles de 15, 61 de 13, 35 de 11 et 7 de 9.

### Outils changés (temps B)
- **`outils/monde_3d/monde.py`, `controler_sol`** (+6 lignes, contrôle seul, aucune sortie ne change) : une tuile dont `terrain.glb` n'a pas de matériau `terrain_emerge` est admise sans image, et elle est listée. Ce sont 6 tuiles d'Antifer dont tout le terrain gardé est sous le ZH de référence : leurs ouvrages en mer (appontement, ducs-d'Albe) découpent la terre du masque.
  - Les tuiles : 15/16395/11159, 15/16396/11159, 15/16397/11159, 15/16394/11160, 15/16395/11160, 15/16396/11160.
  - Avant ce changement, `monde --controle` s'arrêtait sur 15/16395/11159 (`assert dessines == ["terrain_emerge"]`). Le cas ne s'était jamais présenté au Havre.
- **Banque** (`banque/`, mon périmètre) : `python -m outils.monde_3d.banque_remarquables --zone antifer`, code 0, « remarquables conformes au catalogue ».
  - Sans lui, `monde` s'arrêtait : « ANT-LNDMRK-0002 : modèle eglise_saint_jouin_bruneval absent des remarquables de la banque ».
  - 11 modèles entrent : capitainerie_antifer, chateau_eau_130_antifer, eglise_saint_jouin_bruneval, feu_alignement_antifer_arriere, feu_alignement_antifer_avant, feu_approche_antifer, feu_approche_antifer_28m (variante), feu_digue_antifer, phare_antifer, pylone_153_saint_jouin, tour_controle_antifer.
  - `banque/catalogue.json` : 11 entrées neuves, aucune entrée existante changée (comparaison clé par clé).
  - La planche : `build\apercus\antifer\amers_planche.png`.

### Production et contrôles (sorties réelles)
1. **`grilles --controle`** : code 0, « maitres ['le_havre', 'port_2000', 'seine_estuaire', 'antifer'], PM95 3.15 m, 37 fonds dragues ».
   - Écrites : 138 au 15 (74 non écrites, celles d'avant), 61 au 13, 35 au 11, 7 au 9. Deux passes aux mêmes SHA-256 sur 241 tuiles.
   - 15 : « antifer 775994 » mailles égales au MNT maître au bit près. 13, 11 et 9 recalculés au bit près.
2. **`monde`** : code 0 après la banque, « 796 pieces a construire, doublons aucun » ; « hors des tuiles de 15 et de 13 ecrites, non construits en tout ou partie : 0 [] ».
   - 241 tuiles, 195 placements (moyen 92, proche 21, toujours 82).
   - « bati antifer : 763 construits, non construits {'emprise de moins de 5 m²': 6, 'couvert': 3}, doublons ecartes 0 ».
3. **`donnees_moteur --monde --controle`** : code 0, balisage.json de 244 objets (22 modèles), obstacles.json de 14 ; « niveaux de monde.json égaux à ceux du maître le plus ancien (le_havre) » ; deuxième passe aux mêmes octets.
4. **`monde --controle`** : code 0 après le changement de `controler_sol`.
   - « deux passes, memes SHA-256 sur 418 fichiers » ; terrain de 180 tuiles, écart max 0,007 mm.
   - 545 id_monde, 796 pièces ; 410 ouvrages du Havre et de Port 2000 à l'ancien découpage au mm.
   - 195 placements ; 32 907 bâtiments, dont 1 164 enrichis.
   - Sol dessiné de 174 tuiles, plus les 6 sans terre émergée.
5. **`paquet --monde --controle`** : code 0, 16 cellules. XX5ANTIF et XX4ANAPP sont « identique à l'édition, au FIDN près » ; raccords bandes 5, 4 et 3 `ok` ; mentions de 32 jeux ; « paquet.json : … version 94a3a21a603c = celle de manifeste.json et de monde.json ».
   - La version a changé entre `monde --controle` (3eaeb7cad2f9) et `paquet` (94a3a21a603c) parce que le paquet ajoute deux cellules au monde. `donnees_moteur --monde --controle`, rejoué après le paquet, redonne 94a3a21a603c : `manifeste.json`, `monde.json` et `paquet.json` sont aux mêmes octets.
   - **Version du monde : 94a3a21a603c**, 971 fichiers.
6. **`pyramide --controle`** : il échoue à la seule ligne 312 (rangs 1 à 12, 20, 21, 22, 13, 14, 100). Sans elle : « embouchure_seine (212, 61, 35, 7) : toutes les autres assertions passent ».

### Tuiles et fichiers changés par rapport à la référence (800 SHA-256 de 1c1ef0a3d43e)
Neufs : les 54 dossiers de tuiles d'Antifer, les remarquables d'Antifer et 15 `bati_*` de tuiles d'Antifer, `banque/balisage/bouee_marque_speciale.glb`, XX5ANTIF et XX4ANAPP. Aucun fichier de la référence n'a disparu. Les 25 fichiers de la référence qui changent :
- **`tuiles/11/1024/697`** (`altitude.bin`, `terrain.glb`) et **`tuiles/9/256/174`** (de même). Ce sont les parents qui couvrent Antifer : leurs mailles prennent le MNT d'Antifer, et la source de l'index devient « antifer, base ». Les trois autres tuiles de 11 de la liste à blanc (1025/697, 1024/698, 1025/698) n'ont pas changé.
- **`tuiles/index.json`** : 54 tuiles et 25 placements neufs ; aucune entrée existante changée, hors la `source` des deux parents.
- **`balisage.json`** (72 entrées neuves), **`obstacles.json`** (3), **`banque/catalogue.json`** du monde (1, `bouee_marque_speciale`) : aucune entrée existante changée.
- **`monde.json`** : la version seule ; niveaux et emprise inchangés. **`manifeste.json`**, **`paquet.json`**, **`mentions.md`**, **`ecdis/ENC_ROOT/CATALOG.031`** : les cellules, jeux et fichiers neufs. Les 14 cellules existantes sont aux mêmes octets.
- **11 fichiers de bâti du Havre** : `remarquables/bati_15_16392_11184`, `16393_11184`, `16393_11185`, `16393_11187`, `16394_11184`, `16394_11185`, `16394_11187`, `16395_11184`, `16395_11185`, `16396_11185`, `16398_11186` (`.glb`).
  - **Motif, mesuré** : `visibilite.grilles` cale sa grille, de 2 m, sur la boîte du bâti de **tous** les maîtres de la zone, à 50 m près (`ALIGNE`). Les observateurs de la passe à 300 m sont tous les 12 mailles (24 m), comptés depuis ce coin.
  - Avec Antifer, le coin nord passe de 476 800 à 495 000 m, soit 18 200 m, qui ne sont pas un multiple de 24 m. Les observateurs de la passe à 300 m du Havre se décalent donc de 8 m.
  - Les distances « vu de l'eau » changent un peu (1 122 bâtiments vus à moins de 300 m avant, 1 143 après, Antifer compris). L'enrichissement de quelques bâtiments du Havre change avec elles.
  - Ni le maître, ni le temps A, ni une erreur n'en sont la cause : c'est un défaut de l'outil, qui rend le bâti d'un lieu dépendant de l'emprise des autres maîtres de la zone.
  - Corrigé depuis (51b295c, journal `monde_antifer_visibilite.md`) : observateurs sur un réseau Lambert absolu de 24 m (§ 7.5.1) ; le bâti du Havre a changé une fois, et l'entrée d'Antifer ne le change plus.

### Objets hors des tuiles de 15, ou hors du contour (sortie de `scratchpad\antifer\tempsB\hors15.py`, `hors15.log`)
Tous sont construits avec leur modèle. Le sommet est comparé à HEIGHT + PM95 d'Antifer (3,24).
- **Phare d'Antifer** ANT-LNDMRK-0001, tuile 13/4099/2789 : `phare_antifer`, sommet 135,35 m pour 135,40. Son feu ANT-LIGHTS-0031 a un foyer à 131,23 m, sous le sommet.
- **Château d'eau 130** ANT-SILTNK-0006, tuile 15/16399/11159, hors du contour : `chateau_eau_130_antifer`, sommet 129,92 m pour 130,06.
- **Église de Saint-Jouin-Bruneval** ANT-LNDMRK-0002, tuile 15/16398/11163, hors du contour : `eglise_saint_jouin_bruneval`, sommet 137,46 m pour 135,26 (+2,2 m). La recette l'admet (§ 7.8.4, plus de 1 m ; hauteur estimée à l'étape 7, LiDAR à 86 %).
- **Feux de l'alignement à terre**, tuile 13/4099/2791 :
  - ANT-BCNSPP-0006, `feu_alignement_antifer_arriere`, sommet 128,61 m ;
  - ANT-BCNSPP-0008, `feu_alignement_antifer_avant`, sommet 110,32 m ;
  - leurs feux ANT-LIGHTS-0029 et -0030 sont dans `balisage.json`, foyers à 138,23 et 116,23 m = HEIGHT + 3,24.
  - **Ce qui ne va pas** : les foyers sont 9,6 m et 5,9 m au-dessus du sommet des tours. C'est l'écart relevé dès l'étape 6 (`monde_antifer_navigation.md` : hauteurs du SHOM, « référence ZH probable, non corrigé »). La recette le donne en échec (« Cotes »). Il vient du maître (HEIGHT des feux), pas des outils.
- **Bouées du chenal** hors du contour (ANT-BOYLAT-0007 à -0010) et leurs feux (ANT-LIGHTS-0007 à -0010), tuile 13/4097/2789 : dans `balisage.json` avec leur modèle de bouée.
- Le château d'eau de Saint-Jouin du SHOM, non admis au maître, n'est pas construit. C'est le choix du gel 4, à trancher par ETDEL.
- Monde : « hors des tuiles de 15 et de 13 ecrites, non construits en tout ou partie : 0 ».

### Rien ne se crée deux fois (étape 8)
- `monde` dit « doublons aucun » dans la zone, et « bati antifer … doublons ecartes 0 ».
- La recette du monde : 8 570 objets écartés, tous des paires Le Havre ↔ Port 2000, comme avant ; aucun objet d'Antifer.
- Les maîtres `base` et `base_fecamp` n'ont ni balisage, ni feux, ni amers (journal précédent) : aucun doublon base / antifer.

### Recette croisée et preuve (étape 9)
- **`recette --monde`** : code 1, « Recette NON CONFORME : 2 contrôle(s) en échec sur 234, 4 écart(s) ». Les deux échecs sont ceux du maître antifer ; tout le reste est OK, dont les cinq contrôles du monde : « Monde livré … version 94a3a21a603c », « Rien ne se crée deux fois », « Cellules du monde : 16 cellules », « Bâti collé », « Fonds du monde ».
  - **Fonds : profondeur de la carte ≤ profondeur du fond** : « dérivés : 6 points d'isobathe plus profonds que le fond, jusqu'à 9.33 m en x = 607215.5, y = 489980.5 », et de même dans la cellule.
    - Ce point est sur la ligne de quai ANT-SLCONS-0007 du port de service (0,1 m), où la maille de 15 est le dessus du quai (6,40 m). L'isobathe longe le pied du quai et se juge sur la maille du quai.
    - Origine : le maître, avec ses isobathes tenues au pied des ouvrages et sa cellule, face à la règle de la recette au bord d'un ouvrage. À trancher, sans retouche de sortie : on corrige l'isobathe au maître (étape fonds, gel 2), ou on admet le cas dans la recette comme au pied d'un ouvrage.
  - **Cotes** : « ANT-LIGHTS-0029 : foyer à 138.23 m, au-dessus de ANT-BCNSPP-0006 (128.61 m) » et « ANT-LIGHTS-0030 : foyer à 116.23 m, au-dessus de ANT-BCNSPP-0008 (110.32 m) ». Origine : le maître, voir les feux de l'alignement plus haut.
  - Également listé : « HEIGHT d'une marque fixe face au dessus de son support + VERLEN » (ANT-BCNLAT-0001 +4,9 m, -0002 +6,7 m, -0003 +3,9 m, ANT-BCNSPP-0003 +2,5 m, -0004 −0,1 m, -0007 +3,0 m, -0009 +3,0 m), et des sommets de modèle admis (ANT-BCNLAT-0003 −3,9 m, ANT-LNDMRK-0002 +2,2 m, ANT-LNDMRK-0004 +2,0 m).
  - Contrôles d'Antifer OK : maître (934 objets, 21 hors du patch admis), balisage (72), obstacles (3), placements (10), ouvrages (48, dont 6 flottants), bâti collé (758 sur 772), cellule XX5ANTIF (274 objets, écart max 6,41 mm), fonds au bit près (775 994 mailles), bouées en eau (11), marques à leur support (64), journal des écarts (80).
- **`preuve --monde`** : code 0, « Preuve FAITE : 0 défaut(s) non détecté(s) sur 27 ». Parmi eux, des défauts posés sur Antifer : placement ANT-BCNLAT-0003, obstacle ANT-OBSTRN-0001, bouée ANT-BOYLAT-0001, ouvrage ANT-SLCONS-0105, nœud de toile 15/16392/11158, maille 13/4097/2789.

### Vues
- **Il n'existe pas de moyen hors de Godot pour voir le monde en pyramide.** Les vues des tâches de la pyramide ont été prises dans Phileas, en rôle `vue3d`, avec le serveur Pytheas du chantier (`phileas_monde_pyramide.md`, § Captures et Commandes). Il faudrait un scénario au large d'Antifer et un lancement de Godot ; je n'ai créé aucun lanceur.
- Hors de Godot, il n'y a que les vues de l'ancien découpage par `generer --zone antifer` (Blender, `[vues_3d]` de la fiche). Elles sont déjà dans `build\apercus\antifer\` (`maquette_chenal.png`, `maquette_entree.png`, `maquette_approche_appontement.png`, `maquette_digue_depuis_appontement.png`, œil à 25 m) et ne montrent pas le monde.
- `D:\CLAUDE_CODE\_SIMU\captures\antifer\monde\` ne contient que la planche des tuiles, `tuiles.png`.

### Limites
- **Estran hors des contours autour d'Antifer** : le sol hors des maîtres (`monde.py`, `HORS = "le_havre"`, `image_sol`) classe l'estran et l'estran bas d'après les seuils du Havre (niveau d'eau de sa BD ORTHO, PM95 3,15). Autour d'Antifer, la limite estran / terre est donc 9 cm sous la PM95 d'Antifer (3,24), dans les tuiles de 13, 11 et 9 hors du contour.
- Coupe des matériaux et tuile d'eau au ZH de référence (−4,79) : 23 cm sous le ZH d'Antifer, comme décidé.
- Décor radar de Pytheas 9 cm trop bas sur Antifer : question 58.
- La liste des tuiles attend la validation d'ETDEL.

### Fichiers à recopier ou à commiter
- Modifiés : `config/monde.toml`, `outils/monde_3d/monde.py` (`controler_sol`), `banque/catalogue.json`.
- Non suivis, nés de ce travail : `banque/remarquables/{capitainerie_antifer,chateau_eau_130_antifer,eglise_saint_jouin_bruneval,feu_alignement_antifer_arriere,feu_alignement_antifer_avant,feu_approche_antifer,feu_approche_antifer_28m,feu_digue_antifer,phare_antifer,pylone_153_saint_jouin,tour_controle_antifer}.glb`.
- Hors du dépôt : `build\monde` (version 94a3a21a603c), `build\recette\manche\` (rapport et journal des écarts), `build\apercus\antifer\amers_planche.png`.
- Scratchpad (`scratchpad\antifer\tempsB\`) :
  - `edit_fiche.py`, `hors15.py` ;
  - `chaine.sh`, `chaine2.sh`, `chaine3.sh` ;
  - `catalogue_avant.json`, `differents.txt`, `liste.txt` ;
  - les journaux `*.log`.

### Références (temps B)
**Documents utilisés**
- `.claude\taches\monde_antifer_niveaux.md`, `monde_antifer_monde.md` et son journal.
- Journaux `monde_antifer_navigation.md`, `monde_antifer_terre.md`, `monde_antifer_fonds.md`, `monde_le_havre_feux_hors_patch_3d.md`, `phileas_monde_pyramide.md`.
- `docs/30_monde.md` § 7.3.4, § 7.5, § 7.8.1 (étapes 8 et 9), § 7.8.4, § 7.12.1, question 58.
- `config/monde.toml`, `config/zones/antifer.toml`.
- `outils/monde_3d/{pyramide,grilles,monde,visibilite,donnees_moteur,banque_remarquables}.py`, `outils/monde_s57/paquet.py`, `outils/monde_recette/{recette,preuve}.py`.

**Documents utiles**
- `build\recette\manche\rapport.md`, `build\apercus\antifer\amers_planche.png`, `build\rapports\antifer_amers.md`.
