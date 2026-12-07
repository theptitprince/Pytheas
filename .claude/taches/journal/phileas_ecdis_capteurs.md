<!-- ETDEL © 2026 — journal : Phileas ECDIS, étape 5 (menu Sensors, estime, outils de navigation, places des fenêtres) -->
# Phileas ECDIS, étape 5 : menu Sensors, estime, outils de navigation, places (rapport de l'agent interface)

Chantier `chantiers/ecdis_phileas`, branche `chantier/ecdis` (base 5292f9b). Serveur des essais : chantier Pytheas `ecdis`.
Aucun commit, aucun téléchargement, aucune fenêtre visible (Godot lancé avec `--position 20000,20000`).

## Fichiers (tous dans `poste/ecdis/`)
- `capteurs_ecdis.gd` (nouveau) : sources, menu Sensors, estime, traces des capteurs de position, alertes d'écart.
- `lignes_ecdis.gd` (nouveau) : Parallel Index Lines et Clearing Lines (fenêtres, dessin, menu de la carte, garde).
- `historique_ecdis.gd` (nouveau) : Ownship History, Event Marks, Man Overboard, bouton MOB.
- `calculs_ecdis.gd` : fonctions pures (vitesse et position estimées, écart des positions et des caps, ligne de
  parallel index et distance, polyligne d'une Clearing Line, région qui la coupe) ; assertions.
- `ecran_ecdis.gd` : l'ECDIS voit le navire par ses sources (`recevoir_etat`), a sa propre pose (interpolateur à lui) ;
  menu Sensors et NAV Tools ; place des fenêtres ; menu jusqu'au bas de l'écran ; bouton MOB ; libellés de source.
- `alertes_ecdis.gd` : 4 alertes au catalogue ; date des alertes depuis la source Date and Time.
- `veille_ecdis.gd` : les Clearing Lines surveillées entrent dans Chart Dangers (2 lignes).
- `routes_ecdis.gd` : SOG et date lus par leur source (3 lignes).
- `reseau/protocole.gd`, `poste.gd`, Pytheas, `docs/` : non touchés.

## Choix et sources (notice 65934012, UG c-p)
### Menu Sensors (UG 6-1 à 6-13)
- Rubrique Sensors du Main Menu, à la place de la figure UG 2-7 (à droite de Routes).
- Dix dossiers de la figure UG 6-1, dans l'ordre : Heading, STW, COG, SOG, Position, Depth Below Keel, Set and Drift, Rate
  of Turn, Date and Time, Wind.
- Chaque dossier : sources, chacune avec sa valeur ; la source en service est cochée et en gras (UG 6-2).
- Changer de source se confirme (Yes / No, UG 6-4).
- Choix proposés :
  - Heading et Rate of Turn : GYRO1, GYRO2 ;
  - Position : GPS1, GPS2, DR ;
  - COG, SOG, Date and Time : GPS1, GPS2 ;
  - STW (LOG), Depth (ECHO, DBT), Set and Drift (Computed), Wind : source unique, montrée seulement.
- Capteurs listés : ceux vus en service dans la séance (liste reçue). Un capteur tombé reste listé, en tirets.
- Défaut : GPS et gyro de la place (`EtatNavire.capteurs`). Le choix est propre à la fenêtre et repart du défaut à
  chaque séance (`nouvelle_session`).
- Libellé de la source à côté de chaque valeur, numéroté pour les deux : `GPS1`, `GYR2`, `Gyro2`, `DR`. Avant, le premier
  n'avait pas de numéro.
- Mise en œuvre : `_instrument()` et `_absent()` lisent les sources de l'ECDIS. Ce sont celles de la copie de l'état
  (`capteurs` : `gps` pour la position, `gyro` pour le cap, plus `cog`, `sog`, `rot`, `heure`). L'état de carte et la
  pose du poste (place) ne sont plus lus par l'ECDIS.

### Estime (UG 6-8, 3-4, 13-18)
- Calcul : depuis la dernière position valide de la source choisie, sur le cap du gyro choisi et la vitesse sur l'eau du
  loch ; à défaut, la vitesse fond mesurée, sinon la dernière connue. Ni courant ni dérive saisie (pas de MAN).
- Source perdue :
  - aussitôt : position estimée, « Dead Reckoned » ;
  - position en jaune (dégradée), qualité « DR » ;
  - contour du navire orangé, ligne de foi gardée.
- Plus de 30 s sans position valide (délai par défaut de la notice) :
  - Position Unusable ;
  - position en orangé ;
  - passage en stabilisation eau (UG 6-8).
- Source revenue : position de nouveau celle de la source.
- DR choisie au menu : estime sans alarme.
- COG et SOG perdus : alarme aussitôt, comme à l'étape 4.

### Écart des capteurs et Position Sensor Tracks
- Position Uncorroborated et Heading Uncorroborated (Warning, UG 7-17, 7-21 ; état « Uncorroborated », UG 13-19).
  Seuils ESTIME, la notice n'en donne pas : 50 m et 5°.
- AIS Degraded (Warning, UG 7-11) : en estime, avec l'AIS en service.
- Codes `ecdis:position_uncorroborated`, `ecdis:heading_uncorroborated`, `ecdis:ais_degraded`,
  `ecdis:no_set_and_drift_for_mob`.
- Traces : une par source (GPS1, GPS2, DR), un point toutes les 10 s, 24 h au plus. Elles sont cochées dans Ownship
  History.

### Ownship History et Event Marks (UG 5-27 à 5-30)
- Fenêtre de la figure UG 5-27 : Selected Sensor (Primary), Position Sensors (GPS1, GPS2, DR avec leur trait), History
  Live (6 min à 24 h), Connect Past Positions, Position Details (au survol), Display Events, Spacing Desired et
  Displayed (1 à 120 min), Add Event.
- Traits : trace principale épaisse ; GPS1 plein, DR tirets (figure) ; GPS2 tirets longs (ESTIME).
- Trace retirée de Display Settings (elle est dans Ownship History).
- Event Mark : carré orange barré à la position de O.

### Parallel Index Lines (UG 5-2 à 5-9)
- Jeux nommés, 15 lignes au plus ; `<Default Set>` ni supprimé ni renommé.
- Onglet Edit : Selected Set, Add / Delete / Copy / Rename Set, Add Line (axe par O au cap du moment), Realign Set (confirmé),
  Apply for Set et style.
- Line Data : case, numéro, distance (NM), style, relèvement vrai, réciproque, côté ⇆.
- Delete Line, Realign Line, Truncate Front / Back (2,0 NM par défaut, trait perpendiculaire au bout tronqué).
- Onglet Display : jeux affichés, Turn Off All.
- Dessin : ligne choisie en magenta, autres en orange ; distance et relèvement au survol.
- Menu de la carte : Realign PI Line Parallel to Own Ship, Truncate PI Line at Cursor.
- Garde : `user://pi_lines.json` ; jeux affichés dans les réglages.
- Styles « 1, 2, 3 » : motifs de tirets ESTIME (la notice ne les dessine pas).

### Clearing Lines (UG 5-11 à 5-18)
- Ligne de relèvement :
  - trait plein terminé par une flèche vers l'origine ;
  - axe en tirets jusqu'au bord de la carte ;
  - 315° par défaut ;
  - trait plein de 0,1 à 1,5 NM de l'origine, côté navire (ESTIME : « near to the line origin »).
- Ligne de distance : arc de 1 NM avec flèches aux deux bouts ; demi-cercle tourné vers le navire (ESTIME).
- Valeur et libellé sous la ligne (« NMT 315.0° label »).
- Onglet Editor : nom (« * » si modifié), Save, Open, Save As, Delete, Clear / New, Description ; Add Bearing, Add Range,
  Delete ; données de la ligne choisie (origine, Ownship, Brg ou Rad, NMT / NLT, Label).
- Onglet Monitor : Select All, Select None.
- Couleurs : jeu édité en orange (« amber »), jeux surveillés en magenta (« pink »).
- Surveillance (UG 5-18) : seuls les jeux enregistrés et surveillés sont contrôlés. La région de sécurité qui coupe le
  trait plein donne un danger « Clearing Line » dans Chart Dangers, à la recherche suivante (30 s, UG 3-46).
- Menu de la carte : Add Clearing Bearing/Range Line Here, Move Selected Clearing Line Here, Set Clearing Line Start/End
  Pt Here, Delete Clearing Line.
- Garde : `user://clearing_lines.json` ; jeux surveillés dans les réglages.
- Rien n'est écrit en essai ou en capture (`ReglagesLocaux`).

### Man Overboard (UG 5-41 à 5-44)
- Bouton MOB de l'Upper Toolbar, à droite (place ESTIME : la figure UG 2-7 n'en a pas). Il marque aussitôt. Fond jaune
  cerclé de noir tant que l'événement dure.
- Le Start de la fenêtre démarre aussi.
- Symbole : carré magenta barré, « MOB », posé à O. Il dérive au Set and Drift calculé au départ ; sans Set and Drift :
  alerte No Set and Drift for MOB (Warning, UG 7-20).
- Fenêtre :
  - Select A Position On Chart ;
  - Manual Edit : Bearing (T), Range ou Elapsed Time, puis Done ou Cancel Edit ; le temps seul place la marque sur la
    trace, plus la dérive ;
  - Bearing (R), Bearing (T), Range, Elapsed Time, Latitude, Longitude ;
  - Start, ou Cancel MOB confirmé.

### Places (UG 2-7, 2-11)
- La fenêtre d'une fonction ouverte depuis le menu se place en haut à droite, juste au-dessus du sous-menu.
- Elle remplace celle ouverte avant depuis le menu, sauf si on l'a déplacée.
- Une fenêtre agrandie reste dans l'écran.
- Le Main Menu descend jusqu'au bas de l'écran, à la place de Show Menu (figure). Menu tenu (clic) : un clic hors du
  menu le ferme.

## Vérifications
- Import Godot sans erreur. 0 « SCRIPT ERROR » sur les 14 lancements retenus en rôle `ecdis`.
- Assertions de `calculs_ecdis.gd` passées. Une première version a échoué : tolérances trop fines pour `Vector2` en
  simple précision, ramenées au mm.
- Scénario temporaire : E-Flexer à 6 nœuds au 090, courant de 2 nœuds portant au 000.

| Essai | Relevé |
|---|---|
| GPS 1 hors service par le protocole (liste d'instruments) | Position, SOG et COG Unusable à h = 2,4 s ; bascule sur GPS2 par le menu (essai) à 19,9 s : position aussitôt revenue, écart 0,0 m avec GPS2 |
| GPS 1 perdu à 40 s (perte simulée côté ECDIS, essai) | estime aussitôt (jaune, DR) ; écart avec la position vraie 20,7 m à 60 s, attendu 20,6 ; Position Unusable à 69,9 s (30 s) ; bascule sur GPS2 à 99,9 s : position GPS2, écart 0,0 |
| GPS 1 et GPS 2 perdus à 30 s | Position Unusable à 60,0 s ; écart DR/vérité à 330 s : 309,4 m vers le Nord (n +309,4, e −0,6) ; attendu : courant 2 nœuds × 300 s = 308,7 m (+0,3 à la perte) |
| GYRO 1 perdu à 20 s | True Heading Unusable à 20,0 s ; bascule sur GYRO2 à 40,0 s : cap revenu (090,2°) |
| Place sur GPS 2 et GYRO 2 (simulée) | défaut GPS2 et GYR2 partout, dossier Position sur GPS2 |
| Parallel index 0,5 NM tribord, 0,3 NM bâbord, 1,0 NM au 045 | distances mesurées sur les lignes dessinées : 926,00 m, 555,60 m, 1 851,50 m (écart 0,5 m) |
| Clearing Line NMT 000°, origine (3 501,0 ; 5 550,9) | région au contact à h = 71,1 s ; front de la région, calculé à la main : e = 5 552,6, ligne à 5 550,9 (1,7 m, 0,6 s) ; Chart Dangers à 90,0 s, recherche suivante |
| MOB à 20 s | dérive (1,029 ; 0,000) m/s = 2,0 nœuds au 000 ; à 122 s : 270,5° et 0,20 NM, la marque dérive avec le navire |

- Position de la Clearing Line : `PlanCalcul` de Pytheas, autre code que celui de Phileas.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` :
  - menu Sensors : `place_gps2`, `sans_gps1_bascule`, `perte_gyro1_bascule` ;
  - estime : `perte_gps1` (DR jaune), `dr` (invalide, orangé), `perte_gps1_suite` (retour sur GPS2) ;
  - outils : `parallel_index`, `clearing_line`, `mob`, `ownship_history`.
- Corrigé après lecture des captures :
  - listes du dossier Sensors et des Position Sensors refaites quand un capteur arrive ;
  - fenêtre PI coupée au bord de l'écran ;
  - MOB d'essai lancé avant la première pose ;
  - fenêtre PI refermée par l'essai.
- Vu deux fois : une erreur de segmentation de Godot à la sortie, après le bilan (`erreurs=0`). Elle existait déjà à
  l'étape 4 (`run_lot1.txt`). Sans effet sur l'essai ; non recherchée.

## Écarts avec la notice
- Absents :
  - données manuelles (MAN), LOP, Position Offset, réglage du gyro ;
  - Daily et Summary de l'historique ;
  - AUTO Join ;
  - déplacement à la souris des lignes et des origines ;
  - Clearing Lines dans le contrôle de la route (Dngrs) ;
  - écart de la notice : Line Of Position, Navigation Marks, Grid, Parallel Cursor, I/O, OBD.
- Choix des sources propre à la fenêtre, comme demandé ; sur un système à deux postes, la notice le rend commun (UG 6-1).
- Ni Bold ni épaisseur dans Line Data (figure UG 5-4) ; styles en tirets seulement.
- Position Details : texte sur fond sombre, pas la fenêtre transparente.
- La perte en cours de route de l'essai est simulée par l'ECDIS (option d'essai). Le serveur ne règle les instruments
  qu'à la préparation.

## Questions (avec leur défaut)
1. **Panne d'un capteur pendant l'exercice** (pour l'agent principal, serveur) : aucun message ne retire un instrument
   en cours d'exercice. Défaut : essais par la perte simulée de l'ECDIS ; panne réelle avec J16.
2. **Seuils d'écart** Position et Heading Uncorroborated. Défaut : 50 m et 5° (ESTIME).
3. **Libellés numérotés** `GPS1` et `GYR1` aussi pour le premier capteur. Défaut : numérotés.
4. **Choix des sources** : propre à la fenêtre (tâche) ou commun aux fenêtres ECDIS du navire (UG 6-1). Défaut : propre.
5. **COG et SOG perdus** : alarme aussitôt, sans le délai DR de 30 s. Défaut : aussitôt.
6. **Trait plein d'une Clearing Line de relèvement** de 0,1 à 1,5 NM, seul surveillé. Défaut : ces valeurs.
7. **Place du bouton MOB** : à droite de l'Upper Toolbar. Défaut : là.

## Ce qu'ETDEL doit essayer
Rôle `ecdis`, un scénario avec courant, par exemple 2 nœuds.
1. Show Menu → Sensors → Position, Heading, COG, SOG : changer de source (confirmation).
2. Préparer le navire sans GPS 1 (configuration) : voir Position Unusable, puis passer sur GPS2.
3. Choisir DR au dossier Position : estime jaune, écart qui croît avec le courant.
4. NAV Tools → Parallel Index Lines : Add Line, distance, côté ⇆, Truncate ; clic droit sur une ligne.
5. NAV Tools → Clearing Lines :
   - Add Bearing, puis clic sur la carte ;
   - Save As, puis cocher le jeu dans Monitor ;
   - Chart Dangers au contact de la région.
6. Ownship History : cocher GPS2 et DR, Add Event, Position Details.
7. Bouton MOB en haut à droite : fenêtre, Manual Edit (Elapsed Time), Cancel MOB.
8. Vérifier que la fenêtre ouverte depuis le menu vient au-dessus du sous-menu et que le menu descend jusqu'en bas.

## Références
### Documents utilisés
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B
  (`docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`) : UG 2-7, 2-9 à 2-13, 3-4 à 3-11, 5-1 à 5-18, 5-27 à 5-30,
  5-41 à 5-44, 6-1 à 6-13, 7-11, 7-17, 7-20, 7-21, 13-18, 13-19 ; figures UG 5-3, 5-4, 5-11, 5-12, 5-17, 5-18, 5-27, 5-41,
  5-42, 6-1, 6-8.
- `docs/20_instruments.md` § 6.1, 6.2, 6.5, 6.7, 6.10 ; `docs/00_cadre.md` § 2.
- Tâche `.claude/taches/phileas_ecdis_capteurs.md` ; rapports `phileas_ecdis_carte.md`, `_alertes.md`.
- `pytheas/commun/geo.py` (`PlanCalcul`) et `monde/essai/zone.toml` du chantier Pytheas `ecdis` (contrôle de la Clearing
  Line).

### Documents utiles
- OMI MSC.252(83) (INS, intégrité des données), MSC.232(82) ; CEI 61924-2 ; CEI 62288 ; OHI S-52.

## Corrections après relecture
Même chantier, sans commit, aucune fenêtre visible. Hors de `poste/ecdis/` : `poste/poste.gd`, 4 lignes (point 6).

1. **Nouvel exercice de la même séance** : le changement d'exercice est détecté en tête de `recevoir_etat`, avant
   `assemble`. Remis à zéro :
   - estime, dernière position valide, traces des capteurs (`CapteursEcdis.nouvel_exercice`) ;
   - interpolateur et pose de l'ECDIS ;
   - MOB, Event Marks ;
   - alertes de capteur « déjà reçu ».

   Les sources choisies restent.
2. **MOB, Manual Edit** : les textes montrés à l'entrée en édition sont gardés. À Done, on compare les champs à ces
   textes ; les valeurs ne sont plus recalculées.
3. **Mode labo** (flux `etat`) : l'ECDIS garde l'état reçu tel quel. Seul le flux instruments passe par les sources.
   COG, SOG, date et ROT reprennent le GPS ou le gyro de la place (`_capteur()`) ; libellés `GPS1` et `GYR1`.
4. **MOB, sélection sur la carte et bouton** :
   - `appuyer()` exige la fenêtre Man Overboard ouverte ;
   - la fermer (X ou menu) désarme Select A Position et oublie la position choisie ;
   - le bouton MOB de la barre marque toujours à O (`demarrer_mob(true)`), Start à la position choisie.
5. **Estime en doubles** : position et vitesse de l'estime en `PackedFloat64Array` (`CalculsEcdis.estime`,
   `vitesse_estime`). γ est pris à la position de l'ECDIS (GPS ou estime) ; à défaut seulement, au centre de la zone.
   Assertion ajoutée : 3 000 pas de 0,1 s à 30 km du centre, au mm près.
6. **Période des états** : `poste.gd` la passe à l'ECDIS (`regler_periode_etats`), à la bienvenue et à la création de
   l'écran, comme pour l'interpolateur du poste.
7. **Écritures en essai** :
   - jeux de parallel index et de Clearing Lines : rien n'est écrit quand `--ecdis-essai` est donné ;
   - réglages de l'ECDIS (`_enregistrer`) : non plus, sauf l'essai `garder` ;
   - routes : seule la clé d'essai explicite `route_enregistrer` écrit (étape 3, gardée).
   - Vérifié : ni `pi_lines.json` ni `clearing_lines.json` dans `user://` après les essais.
8. **Position Sensor Tracks** : couche à part (`HistoriqueEcdis.couche`), sous le navire, avec :
   - une polyligne (GPS1) ou un seul `draw_multiline` en tirets continus par source ;
   - le premier point cherché par dichotomie (`premier_point`) ;
   - les positions passées et les Event Marks sur la même couche.

   Elle n'est redessinée qu'au changement de vue (`_vue_changee`) ou de contenu (nouveau point, réglage, marque). La
   marque MOB, qui dérive, et le survol restent sur la couche redessinée à chaque image.
9. **Mineurs** :
   - `vecteur_fond` imposé à l'invalidation n'est plus gardé : le réglage d'avant est écrit ; un clic sur HDG ou COG
     lève l'imposition ;
   - Clearing Lines retirées de Chart Dangers dès que leur jeu n'est plus surveillé ou est supprimé. Clé
     `clearing:<k>:<jeu>`, le nom du jeu peut contenir « : » ;
   - Copy Set refuse un nom existant ;
   - Elapsed Time hors de la trace : message « No own ship history at this elapsed time. », marque inchangée.
   - Pour J16 : un capteur muet reste « vu » 3 s (`AGE_MAX_MESURE` du client) avant que l'ECDIS le perde.

**Vérifications.**
- Import Godot sans erreur ; 7 lancements, 0 « SCRIPT ERROR ».
- **Deux exercices de suite** :
  - instructeur minimal (script du scratchpad) : `arreter`, préparation sans `gps1`, `lancer`, `declencher` ;
  - exercice 1 : Event Mark à 10 s, MOB à 20 s, position GPS1 ;
  - exercice 2 : Position, SOG et COG Unusable dès h = 0, aucune estime (n, e NAN, pas de position de l'exercice 1),
    ni trace, ni MOB, ni Event Mark (capture `deux_exercices`).
- **Estime** (GPS 1 et 2 perdus à 30 s) :
  - Position Unusable à 60,0 s ;
  - écart estime/vérité à 330 s : 308,7 m vers le Nord, pour 308,7 m attendus (avant : 309,4 m).
- **Parallel index** : 926,00 ; 555,60 ; 1 852,00 m mesurés (avant : 1 851,50).
- **Mode labo** (`--labo`) : navire à la vérité, COG et SOG « GPS1 » (capture `labo`).
- **Ownship History** sur la couche à part : rendu identique à avant (capture `ownship_history`).
- Pas essayés automatiquement : Manual Edit, Select A Position et fermeture de la fenêtre MOB, Copy Set (actions à la
  souris).
