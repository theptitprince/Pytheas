<!-- ETDEL © 2026 — journal : Phileas ECDIS, étape 3 (préparation et suivi de la route) -->
# Phileas ECDIS, étape 3 : préparation et suivi de la route (rapport de l'agent interface)

Chantier `chantiers/ecdis_phileas`, branche `chantier/ecdis` (vérifiée). Aucun commit, aucun téléchargement.

## Fichiers
- `poste/ecdis/route_ecdis.gd` (nouveau) : calculs purs. Géodésie WGS84 (latitude croissante, arc de méridien, loxodromie,
  plan de Mercator local) ; géométrie de la route (branches, virages T1/T2/centre, ligne de barre, validation) ;
  `suivre()` (états, XTD, DWOL, TWOL, BTW, reste, ETA) ; `trajet_jusqua()` ; saisie des positions ; garde JSON ;
  `controler()` par assertions.
- `poste/ecdis/routes_ecdis.gd` (nouveau) : toutes les fenêtres, le dessin, la souris et le menu contextuel, la page CID
  Route, les fenêtres CID, les essais `route_*`.
- `poste/ecdis/ecran_ecdis.gd` : menu Routes, page CID `Route`, liste CID (Bearing to Wheelover, Steering Mode & Route
  Info), case de l'Upper Toolbar, couche de dessin `Routes` (redessinée seulement quand la vue ou la route change),
  branchements souris, menu contextuel, réglages, essais.
- `socle/` non touché.

## Choix et sources
- **Création et édition** (UG 8-5 à 8-19). Edit Route ouverte, le clic droit sur la carte propose Add Waypoint et Add
  Waypoint to Beginning, plus Insert New Waypoint sur une branche et Delete Waypoint sur un point. Un point se tire à la
  souris (curseur double flèche). Le rayon se règle en tirant la pastille du milieu de l'arc : R = d/(1/cos(Δ/2) − 1).
- **Héritage** (UG 8-19) : vitesse, XTD et rayon viennent du point précédent. Défauts : XTD 100 m (UG 8-14), 10,0 nœuds
  (UG 8-41), rayon 1,00 NM (figures UG 8-15 et 8-31).
- **Bornes** : 99 nœuds, 10 NM, 1 200 °/min (UG 8-17, 8-18).
- **Saisie des positions** en degrés et minutes décimales (« 49°28.500' N », « 49 28.5 N ») ou en degrés décimaux.
- **Onglet Route** : Save, No Errors/Errors (jaune, liste des messages), Save As, Open, Clear / New, Delete, Editor Table,
  Reverse ; distance, durée, ETD, ETA, UTC, vitesse moyenne ; XTD Limits et Planned Speed appliqués à toutes les
  branches ; Description et Notes.
- **Onglet WPT** : < > << >> New Delete, libellé, lat et lon, Goto ; Approaching Leg (distance, route, Rhumb Line,
  vitesse, XTD PORT et STBD) ; Turn (rayon NM, taux °/min qui règle le rayon, vitesse) ; Departing Leg.
- **Route Editor Table** (UG 8-26) : une ligne par point (point, puis branche d'arrivée), cellules modifiables, Add,
  Insert, Delete, Reset, Save, Errors. Avec des modifications non enregistrées : Save / Don't Save / Cancel (UG 8-12).
- **Validation** (géométrie seule, UG 8-11) : au moins deux points, points confondus, vitesse nulle, virages qui se
  chevauchent sur une branche (tangentes et ligne de barre), changement de route de plus de 178°. Seule une route sans
  erreur se charge pour le suivi (UG 8-30).
- **Dessin** (UG 8-3, 8-7, 8-14, 8-36, 8-49) :
  - branches en tirets fins ; chemin prévu (droites entre virages et arcs) en tirets épais ; cercles des points ;
    lignes de barre ;
  - couloir XTD en traits rouges fins (CHRED) ;
  - couleurs S-52 d'OpenCPN 5.14.2 (`chartsymbols.xml`, Day Bright, Dusk, Night) : route surveillée en PLRTE (rouge,
    « monitor colour »), route en préparation en APLRT (orange des figures) ; point choisi et ses branches en rose
    170,0,170 (pixels de la figure UG 8-3, ESTIME) ;
  - Route Display Settings : étiquettes des points, des lignes de barre, routes, vitesses prévues, lignes XTD,
    Wheelover type parallèle ou perpendiculaire.
- **Ligne de barre** : prise à l'étrave (UG 8-7), placée à Lpp/2 avant le début du virage, ESTIME (O se trouve alors à
  une longueur du début du virage). La position est celle de O, l'antenne GPS ; l'étrave est à Lpp/2 devant.
- **Suivi** (UG 8-30 à 8-35, 12-8), sur les seules mesures GPS (position, SOG, COG) :
  - départ sur la branche la plus proche qui satisfait le critère de cap (110° en se rapprochant de la route, 80° en
    s'en éloignant), sans une branche dont le navire a déjà dépassé l'arrivée ; critère manqué hors virage : Idle, puis
    reprise sur la branche la plus proche qui le satisfait ;
  - étrave sur la ligne de barre : le point suivant devient le point visé, état « Turning To WPTn » jusqu'à la fin de
    l'arc (figure UG 8-31 : Leg Bearing en tirets pendant le virage) ;
  - « Approaching » quand TWOL ≤ 1 min et « Ending » quand il reste moins d'1 min jusqu'au dernier point (ESTIME) ;
    dernier point dépassé : « Finished » ;
  - XTD vers l'arc pendant le virage ;
  - restes « le long des branches », SOG sur la branche en cours, vitesses prévues ensuite (UG 8-33) ;
  - sans GPS : tirets ;
  - choix du point visé dans Monitor Route (« To WPT », demandé par la tâche, absent de la notice).
- **Upper Toolbar** : « No Route Loaded » / « Route MON: <nom> » ; clic : Monitor Route s'il y a une route surveillée,
  sinon Edit Route (UG 8-2, 8-5).
- **Fenêtres de suivi** :
  - Monitor Route, onglets Leg & Turn et Overall ; Route Status (UG 8-43) ;
  - page CID Route (UG 12-8) : valeurs blanches en creux, barre de l'écart bornée aux limites XTD (ESTIME) ;
  - Bearing to Wheelover : loxodromie vers la ligne de barre, astérisques sans route surveillée (UG 12-1) ;
  - Steering Mode & Route Info (UG 12-3) : « Track Control Not Configured ».
- **Calculs d'ETA** : ETA Calculator, Route ETA et Required Speed (UG 8-39 à 8-42) tiennent chacun en une fenêtre simple,
  faits.
- **Garde** : `user://routes/<nom>.json`. La structure du RTZ (CEI 61174) n'est sur aucun disque et rien n'a été
  téléchargé, d'où un JSON simple, sans import ni export. Contenu : nom, description, notes, date ; par point : nom,
  lat, lon, rayon (m), vitesse (m/s), XTD bâbord et tribord (m). Les nombres sont écrits en pleine précision ; le
  fichier est vérifié à la lecture. Delete passe par une confirmation, puis le fichier va à la Corbeille du système.
- **Géodésie** sur l'ellipsoïde WGS84 (NIMA TR8350.2 ; Snyder 1987, éq. 3-21, 7-7, 7-9). Plan local en Vector2 (simple
  précision, environ 4 mm à 40 km).

## Vérifications
- Import Godot : 0 erreur. Assertions de `route_ecdis.gd` passées à chaque lancement en débogage : géodésie, écarts à
  gauche et à droite, passage à la ligne de barre, fin du virage, ETA, critère de cap, départ au-delà du dernier point,
  saisie, inversion.
- Serveur réel :
  - scénario de base (`essai_eflexer_petits_fonds`), route loin du navire : Idle ;
  - scénario de trafic temporaire (`essai_cibles_ecdis.toml`) ;
  - scénario temporaire `essai_route_ecdis.toml` (scratchpad) : propre au 090 à 12 nœuds, à 55 m au Sud d'une branche
    au 090, virage de 0,3 NM sur bâbord au WPT2 ;
  - 30 lancements en rôle `ecdis` : 0 « SCRIPT ERROR » ; poste instructeur : 0.
- **Souris** (`route_souris`, par les fonctions des clics) : trois points ajoutés, un inséré, un tiré, le rayon tiré
  (1 852 → 4 352 m, « turns overlap » signalé, Errors en jaune), un point supprimé. Assertions passées.
- **Contrôle chiffré** : 40 relevés, comparés à un calcul fait à la main en Python par une autre méthode (arc de méridien
  pour l'écart, Δλ·ν·cos φ le long du parallèle, géodésiques de pyproj pour le relèvement et les branches 2 et 3).
  Écarts maximaux :

  | Grandeur | Écart maximal |
  |---|---|
  | XTD (55,6 m STBD) | 0,01 m |
  | DWOL | 0,01 m |
  | BTW | 0,005° (écart géodésique/loxodromie) |
  | distance au point | 0,02 m |
  | reste de la route | 0,1 m |
  | ETA finale | < 0,05 s |

  Passage au WPT3 : l'étrave atteint la ligne de barre quand O est à 420,48 m de WPT2 (tangente 217,98 m + Lpp/2 +
  Lpp/2). Dernier « Approaching » à DWOL 5,23 m, « Turning To WPT3 (3/4) » au relevé GPS suivant (1 s) ; vu à l'écran.
- **Route rechargée** après relance de Phileas : points identiques au caractère près (JSON en pleine précision).
- **Images par seconde** (vsync coupée, RTX 3050, Compatibility, 1:20 000) :

  | Cas | Moyenne | Minimum |
  |---|---|---|
  | sans route | 1 244 à 1 283 | — |
  | route de 4 points surveillée | 800 à 950 | — |
  | route de 20 points surveillée | 754 | 703 |
  | la même aussi ouverte en édition, toutes étiquettes, Edit Route ouverte | 414 | 402 |

  La route est dans une couche redessinée seulement quand la vue ou la route change. Les lignes XTD sont tracées sans
  lissage : 636 images par seconde avec lissage.
- **Captures** `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` : `route_edition` (onglet Route, point choisi en rose),
  `edit_route_wpt`, `editor_table`, `route_surveillee` (couloir, lignes de barre, toutes étiquettes),
  `cid_route_monitor`, `route_passage` (Turning To WPT3, Bearing to Wheelover), `route_status_btw`,
  `steering_mode_route_info`, `route_display_settings` (avec ETA Calculator), `route_souris` (Errors).
- **Corrigé après lecture des captures** :
  - fenêtres recalées dans l'écran ;
  - Route Editor Table resserrée ;
  - XTD Limits empilés PORT/STBD et « No change » (figure UG 8-15) ;
  - onglets aux couleurs du CID ;
  - étiquettes des points au-dessus ;
  - ETD prise à la première heure GPS ;
  - Desired ETA proposée ;
  - pas de pastille sous 1° de virage (rayon sans sens) ;
  - pas de départ « Finished » au-delà du dernier point.
- Routes d'essai effacées du `user://routes` de ce poste.

## Écarts avec la notice
- **Absents** : CPs, Dngrs, Settings de Monitor Route, alertes (étape 4) ; Temp Route, File Import/Export (pas de RTZ),
  Print, routes externes, Dual node.
- **Positions** : saisies au clavier, sans clavier déroulant ni Query, Ownship, Chart, Offset.
- **Branches et virages** : loxodromies seulement (pas de Great Circle). Vitesse et XTD du virage = celles de la branche
  d'arrivée. Pas de MIN/MAX Speed, de Copy Value, de cases Waypoint Data / Leg Data.
- **Route Editor Table** : ETA au point, pas à la ligne de barre.
- **Onglet Route** : ETD et ETA non modifiables. Planned Speed ajoutée (tâche).
- **Calculs d'ETA** : ETA Calculator sans saisie du temps ni de l'ETA ; Required Speed : une seule vitesse (branche en
  cours et suivantes), sans Manual/Calculated ; Route ETA : sans Hide options.
- **Monitor Route** : valeurs vertes (blanches sur la figure) ; « To WPT » ajouté.
- **Dessin** : route en préparation orange, partie choisie rose ; la notice dit la route éditée rose quand elle double
  la route surveillée (UG 8-36). Barre XTD bornée aux limites (± 30 sur la figure).
- **Wheel-over** : distance fixe Lpp/2, sans réglage « turning characteristics ».

## Questions (avec leur défaut)
1. Distance de la ligne de barre avant le début du virage. Défaut : Lpp/2 (ESTIME).
2. Seuil d'« Approaching » et d'« Ending ». Défaut : 1 min.
3. Bearing to Wheelover : relèvement de la ligne de barre (titre) ou du point suivant (texte de UG 12-1) ? Défaut :
   ligne de barre.
4. Rayon par défaut. Défaut : 1,00 NM (figures de la notice).
5. RTZ : à faire quand la structure de la CEI 61174 (annexe RTZ) sera fournie. Défaut : JSON, sans import ni export.
6. Vitesse et XTD propres au virage (UG 8-18). Défaut : celles de la branche d'arrivée.
7. Route surveillée reprise à la relance de Phileas. Défaut : non (Load Route).
8. Couleur de la route en préparation. Défaut : APLRT, point choisi en rose.

## Pour l'agent principal
- `docs/20_instruments.md` § 6.7 : étape 3 faite, questions ci-dessus à reporter.
- CLAUDE.md, règle 2 : les exceptions de Phileas ne citent pas le suivi de route de l'ECDIS (XTD, DWOL, ETA). Il est
  calculé sur les mesures, comme le CPA, selon le principe 2 du § 2 ; à ajouter à la liste (avec Set and Drift, étape 2).

## Ce qu'ETDEL doit essayer
En rôle `ecdis`, sur un scénario de son choix :
1. Show Menu → Routes → Edit Route.
2. Clic droit sur la carte → Add Waypoint, plusieurs fois ; Insert New Waypoint sur une branche ; Delete Waypoint.
3. Tirer un point, puis la pastille d'un virage.
4. Onglet WPT : saisir une latitude « 49 28.5 N », régler la vitesse et l'XTD.
5. Save As, Editor Table, Clear / New, Open, Delete.
6. Routes → Monitor Route → Load Route, puis mener le navire sur la route.
7. Observer la case « Route MON », la page CID Route, et Turning au passage de la ligne de barre.
8. Bouton CID → Bearing to Wheelover, Steering Mode & Route Info.
9. Route Display Settings.
10. ETA Calculator, Route ETA, Required Speed.

## Corrections de la relecture
Chaque point a été vérifié sur le code avant d'être corrigé.
1. **Saisie liée au point** : un champ (libellé, lat, lon) retient le point choisi au moment où il prend le focus. La
   saisie s'applique à ce point, à la validation ou à la perte du focus, et seulement si le texte a changé (sinon ni
   arrondi ni route marquée modifiée). Si le point choisi change pendant la saisie, le champ est relâché, la saisie
   va à son point, puis le champ est rafraîchi. Vérifié par assertions dans `route_souris` (latitude tapée pour WPT1
   puis « > » ; focus pris et rendu sans rien changer).
2. **XTD au chemin prévu** (`_phase_virage`) : branche d'arrivée jusqu'à T1, arc de T1 à T2, branche suivante
   ensuite. Rayon nul et points alignés : XTD de la branche jusqu'à la bissectrice, puis branche suivante.
3. **Sortie de Turning** : quand le rayon du centre vers T2 est dépassé, ou quand la bissectrice est passée avec un
   écart hors des limites XTD du virage. Retenu parce que la notice ne dit pas quand finit « Turning », et qu'un navire
   qui ne vire pas est alors hors de son couloir. La branche suivante et son critère de cap reprennent ensuite : un
   virage de 120° non suivi passe Idle (|COG − route| > 110°). Le seul critère de cap ne suffit pas : à 100° de virage,
   le navire resterait suivi. Passer la bissectrice sans autre condition ne va pas non plus : on quitterait l'arc à mi-virage.
4. **Virage serré** (150°, R = 150 m) : Turning dès la ligne de barre, toujours à T1. La fin se juge à l'angle parcouru
   autour du centre, plus à la projection sur la branche suivante.
5. **Restes le long du chemin prévu** : droite, arc, droites. Distances par point précalculées depuis T1
   (`apres_t1`, `duree_t1`). Continus à la ligne de barre et à T2.
   - **Reste un saut du temps (pas de la distance)** à la ligne de barre si la SOG diffère de la vitesse prévue :
     SOG jusqu'au virage du point visé, vitesses prévues ensuite (« own ship SOG for this leg », UG 8-33).
   - DWOL et distance au point se comptent le long du même chemin.
6. **Limites XTD du virage** : branche d'arrivée (question 36), au dessin comme au suivi.
7. **Save** écrit dans le fichier ouvert (ou celui de Save As), plus selon le nom lu dans le fichier. Les noms « .. »,
   « ../x », « a/b », « x:y » et ceux qui commencent par un point ou portent des espaces de bord sont refusés
   (« Invalid route name »), jamais transformés. Assertions.
8. **Latitude bornée à |lat| < 90°** (saisie et JSON). Positions non calculables : erreur « invalid waypoint position »
   au contrôle de la route (No Errors/Errors).
9. **Bouton « Don't Save »** libéré (queue_free) après remove_button.
10. **Coût** : `_maj_suivi` ne met à jour que les fenêtres visibles (Monitor Route, Route Status, Bearing to
    Wheelover, Steering, calculs d'ETA) ; la page CID lit `suivi` à son dessin.
11. **« Finished »** gardé jusqu'à Load Route ou To WPT. La notice nomme l'état sans dire comment il se quitte
    (UG 12-8, PDF p. 392). Choix et non règle de la notice, noté au commentaire de `suivre()` ; question avec ce défaut.

**Assertions ajoutées** (`_controler_virages`) :
- rayon nul (Sailing à 500 m, Turning à 50 m, écart nul) ;
- points alignés (écart de la branche) ;
- 90° et R = 100 m, entre la ligne de barre et T1 : écart nul ;
- continuité de la distance et du temps à la ligne de barre ;
- 120° et R = 500 m : écart nul sur l'arc, reste qui décroît d'un quart d'arc à chaque quart, Turning quitté si le
  navire ne vire pas ;
- 150° et R = 150 m : Turning à l'entrée et à T1 ;
- latitude 90° refusée ; noms refusés.

**Essai chiffré d'un vrai virage.** Scénario temporaire `essai_virage_ecdis.toml` : E-Flexer à 12 nœuds, barre 10° à
tribord dès le départ, étrave posée sur la ligne de barre. Virage de 60°, R = 900 m, rayon mesuré du navire dans un
essai préalable à 10° : ~937 m.
- 99 relevés en 200 s : « Turning To WPT3 », puis « Sailing To WPT3 » à la sortie de l'arc (COG 150°).
- Écart réel : de +3,5 à −39 m (le navire tourne plus large que l'arc).
- Calcul à la main (géodésiques de pyproj autour du point du virage, indépendantes du plan de Mercator local) :
  XTD à 0,04 m près, reste à 0,03 m près.
- Capture `route_virage_reel.png`.

**Vérifications** : import Godot sans erreur ; serveur réel (scénario de base, trafic temporaire, `essai_route_ecdis`,
`essai_virage_ecdis`), 0 « SCRIPT ERROR », poste instructeur 0. Captures `route_souris`, `cid_route_monitor`,
`edit_route_wpt` refaites. Routes d'essai effacées.

**Question ajoutée** : « Finished » définitif jusqu'à Load Route ou To WPT. Défaut : oui.

## Références
### Documents utilisés
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B
  (`docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`) : UG 2-7, 8-1 à 8-49, 12-1 à 12-8.
- NIMA TR8350.2, *Department of Defense World Geodetic System 1984*, tableaux 3.1 et 3.3.
- J. P. Snyder, *Map Projections — A Working Manual*, USGS PP 1395 (1987), éq. 3-21, 7-7, 7-9.
- OpenCPN 5.14.2, `s57data/chartsymbols.xml` (PLRTE, APLRT, CHRED).
- `docs/20_instruments.md` § 6.7 ; `docs/00_cadre.md` § 2 ; tâche `.claude/taches/phileas_ecdis_route.md` ; rapports
  `phileas_ecdis_carte.md`, `phileas_ecdis_aspect.md`, `phileas_ecdis_cibles.md`.

### Documents utiles
- CEI 61174 (ECDIS, format d'échange de routes RTZ) ; CEI 62288 ; OHI S-52 ; CEI 62065 (suivi de route).
