<!-- ETDEL © 2026 — journal : défauts de la vue 3D sur le monde manche, reproduction et diagnostic (27/11/2026) -->
# Vue 3D sur `manche` : gel au chargement du décor, dézoom à plusieurs vues — diagnostic

Copie : `chantiers\defauts_phileas` (branche `chantier/defauts_phileas`, HEAD 1ebd741). Rien corrigé, rien commité ; sondes `# SONDE_DBG`
(`poste/passerelle_3d.gd`, `poste/vue3d/decor_tuiles.gd`) posées puis retirées (`git diff` vide à la fin). Lancements :
Godot 4.7.2 console, `--sans-reglages`, ports 47360/47361, un serveur neuf par passe, arrêté par son PID après la passe.
Sorties brutes : scratchpad `vue3d\` (`h1..h4_*` hors écran, `f1..f3_*` avec fenêtre, `p1_*`, `p_c64_*`, `p_c70_*`, `cap_*.png`).

## 1. Gel de la vue 3D au chargement du décor de `manche`

**Reproduit.** Serveur `manche_eflexer_maquette.toml`, vue3d `--role vue3d --passerelle --mesure-ips --quitter-apres 90`.
Sonde : écart d'horloge réel entre deux `_process` de la passerelle (le `delta` de Godot est plafonné vers 0,13-0,15 s et ne
montre pas le gel), temps par section, temps de chaque gabarit de remarquable, de chaque récolte de tuile.

| Passe | Rendu | 1er à-coup (s) | Plus longue image (s) | dont `_choisir_placements` (ms) | décor chargé en (s) |
|---|---|---|---|---|---|
| h1 | hors écran | 0,44 | ≈ 1,22 (TIME_PROCESS 1216 ms) | 1099 | 8,6 |
| h2 | hors écran | 0,42 | 1,010 | 927 | 8,3 |
| h3 | hors écran | 0,43 | 0,911 | 851 | 8,2 |
| h4 | hors écran | 0,40 | 1,189 | 1113 | 8,5 |
| f1 | fenêtre 640×360 | 0,44 | 2,051 | 1907 | 9,5 |
| f2 | fenêtre 640×360 | 0,40 (≈) | 2,236 | 2056 | 9,7 |
| f3 | fenêtre 640×360 | 0,34 (≈) | 1,545 | 1445 | 8,8 |

Avec fenêtre, la plus longue image du chargement (1,5 à 2,2 s) est la même image que hors écran, deux fois plus longue (la
lecture des modèles et la création des textures se font sur le contexte de rendu) : c'est le gel de 2,095 s du journal du
trafic. La récolte des tuiles coûte 20 à 57 ms par image au plus (textures `ImageTexture.create_from_image`, l. 793) : à-coups
mineurs, sans gel. Rien de mesurable en compilation de shaders ni en ajout de tuiles à l'arbre.

**Cause.** La plus longue image est une seule image, 3 à 5 s après la connexion, où `DecorTuiles._choisir_placements`
(`poste/vue3d/decor_tuiles.gd:425`, appelé par `mettre_a_jour` l. 382) parcourt les 186 placements du monde : pour chacun dans
son anneau, `_gabarit` (l. 451) lit son modèle **dans le fil principal** par `_remarquable` (l. 458 → l. 589 : `modele_glb`
+ `images_glb` + matériaux et textures), puis duplique et ajoute l'instance (l. 440-445), sans aucune limite par image. Mesure
h2 : 149 gabarits lus dans la même image, 784 ms à eux seuls (les plus lourds : `bati_13_4099_2795.glb` 118 ms,
`bati_13_4098_2795.glb` 82 ms, `bati_15_16394_11184.glb` 37 ms), le reste (≈ 140 ms) en `duplicate` et `add_child` ; nœuds de la
scène 791 → 3632. Le premier à-coup (≈ 0,4 s, image d'avant) est aussi `_choisir_placements` (171 à 207 ms : les
remarquables déjà présents sur ce PC) plus ≈ 180 ms dans la même boucle de choix (demandes de fichiers, non détaillé). Le
raccourci est écrit dans le code : commentaire `shortcut:` l. 587-588 (« à passer dans le fil de la tuile si la mesure de
cadence montre un à-coup »). Les tuiles elles-mêmes (glTF dans `WorkerThreadPool`, récolte `_recolter`) ne coûtent rien de
mesurable (≤ 1 ms par image).

**Plus petit correctif proposé (deux voies).**
- A, la plus petite : budget par image dans `_choisir_placements` (l. 425-448) : au plus N gabarits neufs lus par image (ou un
  budget de 8 à 10 ms mesuré par `Time.get_ticks_usec`), les autres au prochain choix (`_prochain_choix` remis à 0 tant qu'il
  en reste) ; idem dans `_poser` (l. 569-584), appelé aussi par `recevoir_fichier` (l. 337-340). Une dizaine de lignes, un
  seul fichier. Pour l'utilisateur : plus de gel ; les 186 remarquables apparaissent en 1 à 2 s au lieu d'un coup, le décor
  « se remplit » à vue au départ.
- B, complète : lire les gabarits dans `WorkerThreadPool` comme les tuiles (`_lancer`/`_charger`/`_recolter`, l. 504-545 et
  776-838), textures créées dans le fil principal à la récolte (comme l. 790-795) ; `_gabarit` rend null tant que le modèle est
  en cours, comme pour un fichier demandé. ≈ 40 lignes. Pour l'utilisateur : ni gel ni à-coup, même temps de chargement
  qu'aujourd'hui. Le premier lot dupliqué et ajouté (≈ 140 ms en une image) reste à étaler avec A.

## 2. Plusieurs vues côte à côte : le dézoom « plante »

**Comment Phileas ouvre plusieurs vues.** Vue panoramique (`--panorama E:AZ:G:D:B:H;…`, donné par le serveur depuis la
cabine dessinée, `pytheas/serveur/cabines.py:86` `vue_place`) : `regler_panorama` (`poste/passerelle_3d.gd:1198`) ouvre une
`Window` secondaire par écran (l. 1319), chaque caméra en tronc décentré (`poste/vue3d/panorama.gd`). Le dézoom (molette,
`zoomer` l. 1028, ou `regler_champ` l. 1140, et le champ de départ `champ := CHAMP_MAX` = 75°, l. 294) porte le champ au-delà
de `CHAMP_DEFAUT` (40°) : grossissement k = tan(20°)/tan(champ/2) < 1 (0,474 à 75°), appliqué par `Panorama.grossir`.

**Reproduit** (zone `essai`, avec fenêtres 480×270, trois écrans à plat côte à côte, `--panorama
"0:0:-0.42857:0.42857:-0.3:0.3;0:0:0.42857:1.28571:-0.3:0.3;0:0:-1.28571:-0.42857:-0.3:0.3"`, écrans de 0,60 m à 0,70 m de
l'œil, ESTIME d'un bureau ordinaire), trois passes : `--champ 75`, `--champ 70`, `--champ 64`.
- 75° et 70° : 14 erreurs `ERROR: Condition "p_size <= 0.00001" is true. at: set_size (scene/3d/camera_3d.cpp:744)`, pile
  `regler_projection (panorama.gd:85)` ← `_regler_projection (passerelle_3d.gd:1311)` ← `regler_panorama` ← `_creer_passerelle
  (poste.gd:2452)`. Les deux fenêtres latérales montrent une image fausse (caméra au `size` refusé, décalage inversé : capture
  `cap_70_assemble.png`, les deux latérales identiques et tournées vers l'intérieur de la passerelle).
- 64° : aucune erreur, mais `droite` = 112 (≈ 89,5°) : tronc démesuré, latérales étirées en fuyantes (`cap_64_assemble.png`).
- Aucun arrêt du processus (bilan `erreurs=0`, code 0) : le « plantage » est la vue latérale qui casse, pas une fin de
  programme ; aucune pile de plantage à donner.

**Cause.** `panorama.gd:46` : `r[cle] = tan(atan(float(e[cle])) / k)`. Pour k < 1 (dézoom au-delà de 40°), un bord vu à
plus de 90°·k de la normale de l'écran (42,6° à 75°) passe 90° : la tangente tend vers l'infini puis change de signe, `gauche`
dépasse `droite`, `size = (d − g)·near/format` (l. 85) devient négatif (refusé par Godot) et `frustum_offset` (l. 86) aberrant.
Table (rangée plate ci-dessus, écran de droite) : champ 40° [0,43 ; 1,29] ; 60° [0,75 ; 7,79] ; 64° [0,83 ; 112] ; 65° [0,86 ;
−46,3] ; 75° [1,15 ; −2,76]. Seuil pour ces écrans : champ ≈ 64°. Les écrans en arc tournés vers l'œil passent plus loin (bords
à ±23° : seuil au-delà de 75°) : d'où un défaut vu seulement « à plusieurs vues côte à côte » (écrans à plat, bords vus loin de
leur normale) et au dézoom.

**Plus petit correctif proposé (deux voies).**
- A, une ligne : en vue panoramique, champ borné à `CHAMP_DEFAUT` (k ≥ 1) : dans `_regler_projection`
  (`passerelle_3d.gd:1305`) `var k := maxf(grossissement(), 1.0)`. Pour l'utilisateur : en panorama, le dézoom s'arrête à la
  géométrie exacte de la cabine (ce que montrent les vraies fenêtres, image continue d'un écran à l'autre) ; le zoom vers les
  jumelles reste. Le champ affiché par la molette dépasse alors ce qui est montré (à aligner : borner aussi `zoomer` et
  `regler_champ` quand `panorama_actif()`, 2 lignes).
- B, garder le dézoom : borner les angles dans `grossir` (l. 46) à ±(90° − ε) et l'azimut ; image toujours valide mais les bords
  ne se raccordent plus d'un écran à l'autre au-delà du seuil (trou ou recouvrement entre fenêtres). Plus de lignes, rendu
  discutable : A est recommandé.

## 3. Pupitre de l'E-Flexer qui clignote en tournant la vue

**Reproduit.** Zone `essai`, `--navire propre` (ferry_eflexer), `--role vue3d --passerelle --champ 40`, fenêtre 1280×720, une
capture par passe à deux regards voisins (captures dans `D:\CLAUDE_CODE\_SIMU\captures\pupitre_clignotement\`) :
`rendu3d_regard_-20.png` / `-20.5.png` / `-21.png` (`--site -35`) : le panneau derrière le combiné, entre deux écrans, passe du
sombre au gris clair pour 0,5° de regard ; `rendu3d_plongee_regard_10.png` / `10.3.png` (`--site -50`) : franges pointillées
blanches au pied de l'écran et sous l'interphone qui changent d'une image à l'autre. La console posée est
`integrated_navigation_system` (largeur de la timonerie entre 8,2 et 20 m, `poste/vue3d/timonerie.gd:84-85`).

**Les trois pistes.**
- **Faces coplanaires dans le modèle : cause.** Analyse des triangles (scripts scratchpad `pupitre\coplanaires_orient.py`,
  `zones.py`, `source_coplanaires_orient.py`) : dans `modeles_tiers\passerelles\integrated_navigation_system\console.glb`,
  0,83 m² de faces `vitre_ecran` et `couleurs` dans le même plan, **même sens** (plan incliné à 45° des écrans, x de −1,13 à
  1,09 m, hauteur 0,65 à 0,88 m du fichier), plus de petites paires `couleurs`/`couleurs` (pied des écrans, plateau à 0,50 m).
  Elles viennent **du modèle reçu lui-même** (`integrated_navigation_system.zip`, SketchUp) : chaque image d'écran est une face
  posée exactement sur la face du boîtier (`.../group_41/ID2744` `Color_008` et `.../group_41/image_0/ID2753` `material_1`,
  0,26 m² ; idem `group_92`, `group_103`), et des écrans sont en double, même géométrie au même endroit
  (`group_124/.../ID7932` et `group_130/.../ID8637`, `NavionicsChart`, 0,30 m²). 361 paires coplanaires de même sens dans le
  fichier reçu. L'import (`pytheas/outils/importer_modele.py`, `importer_console` l. 1613) les garde : il remplace la matière des
  images par `ECRAN_ETEINT` (`vitre_ecran`, l. 1520, en plus `double_face=True` : son revers est dessiné aussi) sans retirer la
  face du boîtier dessous. Le modèle reçu n'est pas modifié.
- Plans de la caméra : near 0,2 m, far 60 km (`passerelle_3d.gd:387-388`). À 1,5 m de l'œil l'écart de profondeur résolu est
  de l'ordre du micron (tampon 24 bits) : sans effet sur deux surfaces distinctes ; deux faces exactement coplanaires se
  battent quel que soit ce rapport. Écartée.
- Deux consoles ou deux maillages superposés dans la scène : écartée. `Timonerie._init` ne pose qu'une console (chaîne
  `if console == null`, l. 81-87) et le pupitre généré seulement sans console (`pupitre_genere`, l. 92-96) : aucun plateau de
  Phileas sous le socle reçu. Une seule `Timonerie.new` par navire (`passerelle_3d.gd:844`). Non vérifié : la passerelle propre du
  modèle tiers du navire (retirée par l'import du navire, option `passerelle`) n'a pas été inspectée.

**L'éclat blanc à gauche du clavier.** Ni maillage orphelin ni face sans matériau (aucun triangle sans matériau dans le
fichier) : une **souris** du modèle reçu, lot `couleurs` (couleur cuite blanche 1,0), 336 triangles, boîte x 1,28-1,34 m,
y 0,50-0,52 m, z 0,74-0,82 m du fichier, nœud `LOD0` ; il y en a cinq (à côté de chaque clavier `face-profile-bigger_1_`, script
`pupitre\blancs.py`). Elle paraît en éclat parce que la décimation de l'import (`sc.decimer`, 30 000 triangles pour toute la
console, l. 1651) l'a ouverte : on voit à travers ses faces arrière écartées (`cull_back`). Origine de son blanc (matière par
défaut de SketchUp ou blanc voulu par l'auteur) : non vérifiée.

**Correctif à la racine (import, agent `navires`, sans décalage).** Dans `importer_console` (`importer_modele.py`, après
l. 1645-1649 où les images deviennent `ECRAN_ETEINT`) : retirer les triangles de toute autre matière coplanaires (même plan à 1 mm,
même sens) et recouverts par un triangle d'écran, puis supprimer les triangles en double exact (même plan, même sens, même
matière, recouvrement total) ; `ECRAN_ETEINT` en simple face (le sens est celui du boîtier qu'il remplace). Puis
`python -m pytheas.outils.importer_modele --consoles`, les trois consoles (la courte et la grande ont aussi des paires, plus
petites : 0,14 m² et 0,04 m² pour `ships_driving_systems_2`). Pour la souris : la retirer par la recette (`retirer_boites` de
`CONSOLES`, comme pour l'autre console) ou exclure les petits objets de la décimation ; à décider. Pour l'utilisateur : plus de
clignotement ; écrans identiques à l'œil.

## Non fait ou non vérifié
- Défaut 1, gels hors chargement, **non attribués** : f2 de t = 74 à 87 s et f3 de t = 34 à 47 s, une suite d'images de 0,7 à
  3,1 s (TIME_PROCESS de Godot jusqu'à 3,4 s, ips = 1 à t = 40 s en f3) alors que le `_process` de la passerelle reste sous
  5 ms ; une partie est avant la passerelle dans l'image (« avant_moi » 677 ms et 1855 ms : client réseau, `poste.gd`, autres
  nœuds), le reste hors des sondes. Coïncide peut-être avec ETDEL tournant la vue dans la fenêtre (défaut 3) ou avec la charge
  de la machine (chaîne `base_fonds` de Monde en cours) ; h3 hors écran en a un (1,14 s à t = 33,8 s). Prochaine sonde : le
  `_process` de `reseau/client_pytheas.gd` (hors de mon périmètre) et `poste.gd`.
- Défaut 2 non vérifié sur plusieurs écrans physiques ni en plein écran ; pas de panorama issu d'une vraie cabine du
  configurateur (spécification écrite à la main, ESTIME ci-dessus).

## Références
Documents utilisés : `.claude\taches\defauts_vue3d_manche.md` ; `.claude\taches\journal\phileas_trafic_fluide.md` (l. 100-153) ;
`.claude\taches\journal\instructeur_0_30_0.md` (l. 63) ; `docs\50_postes.md` (l. 691) ; `poste/vue3d/decor_tuiles.gd`,
`poste/vue3d/panorama.gd`, `poste/passerelle_3d.gd`, `poste/arguments.gd`, `socle/postes_vue.gd` ; `pytheas/serveur/cabines.py`.
Documents utiles : `docs\30_monde.md` § 7.5.3 et § 7.12.1 (placements, anneaux) ; `docs\50_postes.md` § 11.2 (vue panoramique) ;
documentation Godot 4.7, `Camera3D` (`size`, `frustum_offset`, `PROJECTION_FRUSTUM`) et `WorkerThreadPool`.

## Correctif (27/11/2026)
Fichiers : `poste/vue3d/decor_tuiles.gd` (budget `BUDGET_REMARQUABLES_US` = 8 ms par image, `_budget_epuise`, vérifié avant chaque
gabarit/placement dans `_choisir_placements` et avant chaque `_poser` ; le reste à l'image suivante, `_prochain_choix` remis à 0,
`_poser_reste` relance `_poser` ; `shortcut:` réécrit) ; `poste/passerelle_3d.gd` (`_regler_projection`, panorama : `champ = minf(champ,
CHAMP_DEFAUT)`, donc k >= 1 et molette sans accumulation ; une vue seule inchangée). `git diff --stat` : 2 fichiers, ~31 insertions, 2 suppressions.
Mesures (sonde temporaire retirée ; plus longue image, hors écran puis fenêtre 640x360) : avant 0,9 à 1,2 s hors écran, 1,5 à 2,2 s
fenêtre, décor complet en 8,2 à 9,7 s ; après (5 hors écran, 3 fenêtre) : images du chargement 118 à 334 ms hors écran, 137 à 213 ms
fenêtre (un seul gabarit lourd lu isole 106 à 134 ms hors écran, 124 à 182 ms fenêtre : `bati_13_4098/4099_2795.glb`), décor complet en
2,0 à 3,0 s hors écran, 2,8 à 4,6 s fenêtre. **Encore > 100 ms du fait des remarquables** (un modèle isolé) : passer au WorkerThreadPool
(voie B). Images de 0,6 à 1,2 s à t = 23 à 30 s (k6, w2) : gels non attribués du § « Non fait », hors remarquables.
Panorama (zone essai, 3 écrans à plat, champs 75, 70, 40) : 0 erreur `p_size` (avant : 14), erreurs=0 ; captures avant/après non refaites.

## Gels et lecture en fil (27/11/2026)
Copie `chantiers\defauts_phileas` (060d365). Sondes `# SONDE_DBG` (`reseau/client_pytheas.gd`, `poste/poste.gd`, `poste/passerelle_3d.gd`,
`poste/vue3d/decor_tuiles.gd`) posées puis retirées (`git status` vide). 26 passes `manche_eflexer_maquette.toml`, ports 47360/47361,
`--sans-reglages`, 45 s (g1 à g18) puis 60 s (g19 à g26), hors écran et fenêtre 640×360 en alternance ; sorties : scratchpad `gels\`.
Sondes : écart entre deux `process_frame` (gel > 250 ms) découpé en process / dessin / entre images / physique ; `_process` du client
(et chaque message TCP, fichier livré, lecture UDP), de `poste.gd`, de la passerelle (sous-temps : trafic, marée, tuiles, objets,
balisage, mer, sillages, pluie, navires, feux, nuages), `_recolter` et `_choisir_placements`.

**Étape 1 : gels de t = 22-34 s attribués hors du décor ; arrêt avant les étapes 2 et 3, comme prévu.**
- Gel tardif repris dans 2 passes sur 26 : g9 (hors écran) à t = 33,2 s, image de 363 ms dont `poste.gd` `_process` 310 ms ; g12
  (fenêtre) à t = 22,7 s, image de 589 ms dont `poste.gd` `_process` 518 ms. Dans les deux : passerelle ≤ 2 ms (tuiles 1-2, balisage
  0-1, le reste 0), client réseau sous 30 ms (aucun message ni fichier au-dessus de 15 ms), physique 0, dessin 5 ms. Le décor n'y est
  pour rien ; la seconde est prise dans `poste/poste.gd` `_process` (hors de mon périmètre).
- Section exacte de `poste._process` non saisie : sonde par instruction posée pour g13 à g26, aucun gel tardif dans ces 14 passes.
  Candidats lus (non mesurés) : appels au système toutes les 250 ms ou 1 s (`touches.verifier_disposition` →
  `DisplayServer.keyboard_get_current_layout`, `_suivre_ecran` → `get_window().current_screen`, `_rafraichir_connexion`,
  `_process_accueil`), `_publier_vue`. Prochaine sonde : la même, par instruction, sur des passes plus nombreuses (≈ 1 gel pour 10).
- Charge de la machine forte pendant les passes (28 fils à 100 % pendant g1 : chaînes de Monde, banc complet ; serveur prêt en 96 s au
  lieu de 12) ; la corrélation des gels à la charge n'est pas mesurée (compteur `typeperf` refusé : noms localisés).

**Relevé au passage (décor, pour l'étape 2).**
- g1, machine saturée : le décor ne finit jamais de charger (aucun « chargés en » en 42 s), passerelle à 60-145 ms à chaque image. Lecture
  du code : `_debut_image_us` est pris en tête de `mettre_a_jour`, avant `_recolter` et la boucle des tuiles ; si ce travail dépasse
  8 ms, `_budget_epuise()` est vrai avant le premier gabarit, rien n'avance et tout le choix est refait à chaque image. À corriger avec
  la voie B : au moins un remarquable par image, budget compté depuis le début du choix.
- Encore 112 à 478 ms dans `tuiles` au chargement (un gabarit lourd lu dans le fil principal) : la voie B reste justifiée.
- Hors écran, erreurs du rendu factice quand un remarquable est lu dans le fil principal pendant qu'une tuile se lit dans un fil
  (« Attempting to initialize the wrong RID », `shader_set_code`, pile `_remarquable` ← `_choisir_placements` ; g5, g7, g15) : à
  prévoir dans la voie B (`simultanes` = 1 hors écran ne suffit plus si les remarquables passent aussi par le pool).
- Hors décor : le message `navires` coûte 111 à 159 ms en une image à la connexion (779 ms en g1), client 383-506 ms une fois en g10 et
  g16 vers t = 3,5 s sans message ni fichier au-dessus de 15 ms. Ce n'est pas le gel tardif.

Non fait : étape 2 (remarquables dans le `WorkerThreadPool`) et étape 3 (captures du panorama), suspendues par l'arrêt prévu.

Références. Documents utilisés : `.claude\taches\defauts_vue3d_gels.md` ; ce journal (diagnostic et « Correctif ») ; `poste/poste.gd`,
`poste/passerelle_3d.gd`, `poste/vue3d/decor_tuiles.gd`, `reseau/client_pytheas.gd`, `entrees/touches.gd`. Documents utiles :
documentation Godot 4.7, `SceneTree.process_frame`, `RenderingServer.frame_pre_draw`/`frame_post_draw`, `WorkerThreadPool`.

Correction (27/11/2026, agent navires, `consoles_faces.md`) : le § 3 visait la mauvaise console : l'E-Flexer (timonerie de 20 m et plus) porte `ships_driving_systems_2` (SDS2), pas `integrated_navigation_system` ; l'éclat blanc est une tasse de SDS2 ouverte par la décimation, pas une souris.

### Étapes 2 et 3 (27/11/2026, reprise sur ordre)
**Remarquables lus dans le `WorkerThreadPool`** (`poste/vue3d/decor_tuiles.gd` seul, `git diff --stat` : 122 insertions, 48 suppressions ;
rien commité). Même mécanisme que les tuiles (`_lancer` / `_charger` / `_resultats` / `_recolter`), tâche à clé `remarquable:<chemin>` :
- fil : `_remarquable` (glTF, `-colonly` retirés, matériaux `remarquable.gdshader`, mipmaps, cases du bâti), rend [modèle, matériau → image] ;
  fil principal : textures (`ImageTexture.create_from_image`), gabarit ajouté caché, puis duplication et pose aux choix suivants ;
- un fil réservé aux modèles (`REMARQUABLES_SIMULTANES` = 1), en plus des tuiles (2) ; tuiles lancées avant les placements ;
- exigence (a) : budget (8 ms) compté depuis le premier remarquable de l'image (`_debut_budget_us`), au moins un modèle récolté
  et un traité par image (`_differer` : un posé si son modèle est lu) ; `recevoir_fichier` ne pose plus rien, il marque `_poser_reste` ;
  demandes des fichiers des tuiles sous le même budget (207 ms mesurés pour 56 tuiles d'un coup) ; `noeuds` du bâti passés sans copie ;
- exigence (b) : en `--headless`, lecture dans le fil principal, une tâche par image (`_synchrone`) : le rendu factice ne supporte
  pas deux fils (« wrong RID » mesuré entre un fil de chargement et `_animer_mer` du fil principal, passe e3) ; images hors écran non
  représentatives ;
- `shortcut:` retiré (la lecture n'est plus dans le fil principal avec fenêtre).

Mesures, sonde d'écart entre deux `_process` de la passerelle (retirée ; `git diff` : `decor_tuiles.gd` seul) ; plus longue image après
la connexion (la première image, 150-190 ms, est le message `navires`, hors décor), décor complet :
| passe | rendu | charge (CPU au départ) | plus longue image | décor complet |
|---|---|---|---|---|
| q1, q2, p3 | fenêtre 640×360 | 23-29 % | 67, 64, 74 ms | 3,1, 3,2, 3,4 s |
| q3, p2, p4 | hors écran | 1-33 % | 112, 158, 139 ms | 3,3, 4,7, 3,7 s |
| c1 | fenêtre + 28 boucles Python | 100 % | 104 ms | 5,4 s |
| c2 | hors écran + 28 boucles | 20 % puis chargé | 276 ms | 7,2 s |
| p5 | fenêtre, machine saturée par d'autres (connexion à 20 s, 13 ips) | 100 % | 623 ms | 24,0 s |
| p1, p6 | idem (9 à 11 ips) | 100 % | 1313, 1347 ms | non fini avant l'arrêt (≈ 20 s après connexion) |
Avant (section « Correctif ») : 137-213 ms fenêtre, 118-334 ms hors écran ; décor complet 2,8-4,6 s fenêtre, 2,0-3,0 s hors écran.
Erreurs « wrong RID », `shader_set_code`, SCRIPT ERROR : 0 sur les 11 passes de la version finale (p1-p6, c1, c2, q1-q3), `erreurs=0`,
sortie code 0. Machine saturée : les images de p1, p5, p6 sont longues partout (70-150 ms hors chargement), non attribuées.

**Captures du panorama** (`D:\CLAUDE_CODE\_SIMU\captures\vue3d_panorama\`) : manche, trois écrans à plat (spécification du diagnostic),
`--champ 75`, fenêtres 960×540, capture à 20 s ; avant (b7dbe15, copie détachée au scratchpad, retirée) : `avant_champ75*.png`,
14 erreurs `p_size`, latérales fausses (tournées vers l'intérieur de la passerelle, identiques) ; après (copie de travail) :
`apres_champ75*.png`, 0 erreur, image continue d'un écran à l'autre, champ ramené à la géométrie de la cabine.

Non vérifié : aspect du décor rempli progressivement (à l'œil d'ETDEL) ; `outils/verifier_*` non relancés (ils passent en lecture
synchrone hors écran, `au_repos` tient compte des résultats en attente). Un agent `navires` a lancé ses Godot depuis cette copie pendant
le travail (code en cours et sondes) ; `poste/vue3d/timonerie.gd` y a été modifié puis remis par un autre agent pendant ce temps.
