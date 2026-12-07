<!-- ETDEL © 2026 — journal : Phileas ECDIS, étape 4 (contrôle de la route, Chart Dangers, alertes) -->
# Phileas ECDIS, étape 4 : contrôle de la route, Chart Dangers, alertes (rapport de l'agent interface)

Chantier `chantiers/ecdis_phileas`, branche `chantier/ecdis` (vérifiée). Serveur des essais : chantier Pytheas `ecdis`
(2563b15). Aucun commit, aucun téléchargement.

## Fichiers
- `poste/ecdis/dangers_ecdis.gd` (nouveau). Calculs purs :
  - index des objets de la carte reçue ;
  - région de sécurité du navire et régions de la route ;
  - recherche par séparation des axes ;
  - contrôle de la route ;
  - `controler()` par assertions.
- `poste/ecdis/veille_ecdis.gd` (nouveau). Chart Dangers :
  - recherche périodique ;
  - liste et fenêtre ;
  - dessin sur la carte ;
  - Crossing Safety Contour.
- `poste/ecdis/alertes_ecdis.gd` (nouveau) :
  - alertes et leur suivi partagé ;
  - Alert Status Indicator ;
  - fenêtres Alerts et Mute Settings ;
  - buzzer ;
  - `controler()`.
- `poste/ecdis/routes_ecdis.gd` :
  - onglets Dngrs et CPs d'Edit Route ;
  - Monitor Route en onglets Route (avec Settings), Dngrs, CPs ;
  - points critiques (souris, menu, dessin) ;
  - alertes de la route.
- `poste/ecdis/route_ecdis.gd` : `points_critiques` dans la route, lus et vérifiés au chargement.
- `poste/ecdis/ecran_ecdis.gd` :
  - Upper Toolbar dans l'ordre de la figure UG 2-7 (indicateur, sourdine, icône des dangers) ;
  - menus Charts → Chart Dangers et Alerts (Alerts, Mute Settings) ;
  - relevé des alertes (capteurs, cibles, carte, route) ;
  - clignotement des cibles ;
  - essais.
- `reseau/protocole.gd` : genre `ecdis` dans `FENETRES_ALARMES` (fenêtre `ecdis`).
- **Hors du périmètre de la tâche** : `poste/poste.gd`, 5 lignes. L'ECDIS reçoit les acquittements du serveur et envoie
  les siens. Sans ces lignes, l'acquittement partagé ne peut pas marcher.
- `socle/` : non touché.

## Choix et sources (UG c-p, notice 65934012)
### Alertes (ch. 7)
- **Priorités** (UG 7-1) : Alarm, Warning, Caution.
- **Indicateur** (UG 7-3, 7-4) :
  - alerte non acquittée la plus prioritaire, la plus récente à priorité égale ;
  - fond clignotant rouge (Alarm) ou orangé (Warning) ;
  - puis « Alarms Present » ou « Warnings Present », fond fixe ;
  - Caution en lettres jaunes ;
  - sinon « No Alerts ».
  - Clic : acquitte l'alerte montrée. Clic droit : fenêtre Alerts.
- **Fenêtre Alerts** (UG 7-5, 7-6) :
  - la plus récente en haut ;
  - non acquittée : fond rouge ou jaune clignotant, gris si elle est passée ;
  - acquittée encore présente : lettres de couleur ; passée et acquittée : retirée ;
  - clic : acquitte ; clic droit : détails (description, Occurred, Priority) ;
  - Sort by Group (clic sur un groupe : tout le groupe) et Hide Acknowledged.
  - Descriptions écrites ici, sans reprise du texte de la notice.
- **Buzzer** (UG 7-7) :
  - trois bips toutes les 8,5 s (Alarm), deux toutes les 60 s (Warning) ;
  - joué par `sons.gd` du poste, instance propre à l'écran : générateur, aucun fichier ;
  - bip à 2 kHz, 0,25 s de son et 0,35 s de silence (constantes de `sons.gd`, ESTIME).
- **Sourdine** (UG 7-7, 7-9) : bouton barré d'un trait blanc ; 1 à 999 min (5 par défaut) ou illimitée ; Long Mute Length
  au-delà. Aucun réglage de volume dans la fenêtre ECDIS : volume fixe de `sons.gd`.
- **Acquittement** :
  - codes `ecdis:<nom>`, un par sorte d'alerte (18 au plus) ;
  - suivi par `alarmes_partagees.gd`, avec une sous-classe qui acquitte une seule alerte ;
  - un objet nouveau (danger, cible, ligne de barre, point critique) sur une alerte déjà acquittée la clôt puis la
    rouvre : nouvelle occurrence, de nouveau à acquitter ;
  - les Cautions ne partent pas au serveur.
- **Libellés et priorités** (liste UG 7-10 à 7-24 ; « depending on configuration » : choix noté) :

  | Alerte | Priorité | Note |
  |---|---|---|
  | Position Unusable | Alarm | capteur de navigation, UG 7-10 |
  | True Heading Unusable | Alarm | capteur de navigation, UG 7-10 |
  | Speed Over Ground Unusable | Alarm | capteur de navigation, UG 7-10 |
  | Course Over Ground Unusable | Alarm | capteur de navigation, UG 7-10 |
  | Chart Dangers | Alarm | |
  | Chart Cautions | Alarm | seulement avec Alarm On Cautions |
  | Minimal Safety Region | Caution | |
  | Crossing Safety Contour | Alarm | absente de la liste ECDIS-E ; notice 65900012 (note de lecture), priorité ESTIME |
  | CPA/TCPA Limit | Alarm | |
  | Lost Target | Warning | cible activée seulement |
  | Off Track | Alarm | |
  | Early Course Change | Warning | portée à Alarm après 30 s sans acquittement (UG 8-34) |
  | Approaching Route End | Warning | ESTIME |
  | Course Difference | Warning | limite 25° (UG 8-34) |
  | Route Monitoring Stopped | Alarm | |
  | Critical Point Approach | Warning, ou Alarm | Alarm si le point le demande |
  | Wheelover Notifications Off | Warning | |
  | Long Mute Length | Warning | |

- **« Approaching WPT »** : la notice ne le donne que pour une route externe. L'équivalent pour la route interne est
  Early Course Change, déclenché quand le temps jusqu'à la ligne de barre passe sous 1 min (seuil « Approaching » de
  l'étape 3).
- **Capteurs** : alerte si l'instrument est hors service, ou si la mesure se perd après avoir été reçue. Au démarrage,
  l'ECDIS attend la première phrase.
- **Cible dangereuse** (UG 9-6, 9-7) : rouge clignotant jusqu'à l'acquittement de CPA/TCPA Limit, puis rouge fixe. La
  croix d'une cible perdue clignote jusqu'à l'acquittement de Lost Target.

### Chart Dangers (UG 3-45 à 3-47, 4-72 à 4-76)
- **Région de sécurité** :
  - coque élargie de l'Added Breadth de chaque bord, prolongée du Look-Ahead le long du COG ;
  - enveloppe convexe : « dog legged » quand le COG diffère du cap ;
  - navire connu par le GPS (position, COG, SOG) et le gyro (cap).
- **Recherche** : aux multiples de 30 s de l'heure de simulation, donc au même instant dans toutes les fenêtres ; et dès
  la première position. Objet retiré 120 s après son dernier recouvrement.
- **Dangers** : zones de profondeur sous l'isobathe de sécurité ou sans DRVAL1, LNDARE, UNSARE, ouvrages (SLCONS,
  PONTON, FLODOC, DRYDOC, CAUSWY, MORFAC), OBSTRN/WRECKS/UWTROC sous la profondeur de sécurité ou sans cote, sondes sous la
  profondeur de sécurité hors d'une zone dangereuse.
- **Cautions** : zones à conditions particulières (MSC.232(82), appendice 4, citée de mémoire, ESTIME).
- **Fenêtre** (figure UG 4-72) :
  - arbre Dangers / Cautions, fond rouge ou jaune tant que l'objet n'est pas vu ;
  - flèches, Mark All As Viewed ;
  - détails : Object Type, Latitude, Longitude, Database, Chart, Depth range value 1 et 2 ;
  - Look-Ahead Time/Distance, Added Breadth, Alarm On Cautions ;
  - Local Display : Show Safety Region, Highlight Safety Contour, Highlight NAV Hazards.
  - Défauts de la figure : Distance 0,7 NM, Time 18 min, 40 m, trois cases cochées.
- **Sur la carte** : objets encadrés en rouge ou en jaune ; objet choisi sur fond clair à cadre blanc.
- **Icône** de l'Upper Toolbar : rouge (danger non vu), jaune (prudence non vue). Clic : Chart Dangers.
- **Minimal Safety Region** sous 1 min ou 0,3 NM ; aucune alerte de la région alors (UG 4-75).
- **Crossing Safety Contour** : coque (Lpp × B au cap mesuré, sur la position GPS) dans une zone plus faible que
  l'isobathe de sécurité, à chaque position reçue.

### Contrôle de la route (UG 8-20 à 8-25, 8-37, 8-38)
- **Régions** : par branche (« Leg to Wn ») et par virage (« Turn at Wn », anneau découpé). Largeur : limite XTD
  + ½ B (UG 8-21).
- **Onglet Dngrs** :
  - nom, « (Excludes Temp Route) » ;
  - arbre segment → Dangers (n) / Cautions (n) ;
  - flèches et Description ; le danger choisi est encadré de blanc sur la carte ;
  - Settings : Display Safety Regions, List Cautions ;
  - en suivi : Show Present Leg or Turn.
- **Contrôle refait** quand la route ou la carte change, au plus deux fois par seconde.
- **Route avec dangers** : enregistrée et surveillée sans blocage. La notice ne valide que la géométrie (UG 8-11).
- **Onglet CPs** (UG 8-23 à 8-25) :
  - onglet ouvert, un clic sur la carte crée un point (« ADD CRTP ») ; il se tire à la souris ;
  - Delete Critical Point au clic droit ;
  - < > << >> New Delete, label, lat et lon, Goto ;
  - Alert Trigger Distance (1 852 m, figure) ou Time (6 min, ESTIME) ;
  - Generate Alarm ou Generate Warning (Warning par défaut), Description.
  - Point hors du couloir XTD : erreur « Critical point CPn is off the route », carré vert (UG 8-24).
- **En suivi** (UG 8-38) : rien n'est montré au chargement ; Generates ; Critical Point Status DTG et TTG.
- **Monitor Route, Settings** (UG 8-34) : Wheelover Notifications, Course Difference Limit.

## Vérifications
- **Import et lancements** :
  - import Godot sans erreur ;
  - assertions de `dangers_ecdis.gd` et `alertes_ecdis.gd` passées à chaque lancement ;
  - 26 lancements en rôle `ecdis` sur le serveur du chantier Pytheas, 0 « SCRIPT ERROR » aux derniers passages.
  - Pas vérifié : une fenêtre conning ou le poste instructeur après la retouche de `poste.gd`. Elle est gardée par
    `_ecdis != null`.
  - Erreurs vues en cours de route, corrigées : assertion du buzzer, tableau typé, `_carte` sans zone, et une boucle de
    sélection de l'arbre Chart Dangers qui faisait planter Godot.
- **Basse de la Rade** (`essai_eflexer_petits_fonds.toml`, isobathe de sécurité 10 m) :
  - Avec le défaut de 30 m, le départ est déjà dans une zone de 10-20 m de la carte : Crossing Safety Contour à h = 3 s,
    exact pour la carte (point de départ : DEPARE 10-20 m).
  - Contrôle à la main par une autre méthode (échantillonnage de points sur les triangles du rendu, Python,
    `verif_basse.py` du scratchpad) :

    | Alerte | Relevée | Attendue d'après la carte | Écart |
    |---|---|---|---|
    | Chart Dangers | h = 60,0 s, O en e = 4 364,4 | région au contact quand O est en e = 4 338,4 (h ≈ 55,8 s) | 4,2 s : première recherche suivante |
    | Crossing Safety Contour | h = 266,1 s, O en e = 5 642,7 | étrave sur l'isobathe quand O est en e = 5 642,8 | 0,1 m |

    Au déclenchement de Chart Dangers, l'étrave était à 1 278 m de l'isobathe, soit 207 s à 12 nœuds.
- **Route qui coupe l'isobathe** (WPT1 n 2 500, e 4 600 → WPT2 e 7 300, rayon 0,3 NM → WPT3) :
  - Leg to W2 : Depth area 5-10 m listée, position et profondeurs à la description ;
  - surveillance permise ;
  - CP1 à 1 000 m, Alarm : Critical Point Approach à h = 162,1 s, navire à 1 000,5 m (e = 5 000,5).
- **Cibles** (`essai_cibles_ecdis.toml`, scratchpad) :
  - CPA/TCPA Limit à h = 3,1 s (cible C : CPA 1,05 NM, TCPA 2,4 min) ;
  - A dangereuse ensuite ;
  - acquittée à h = 102,4 s → « Alarms Present » ;
  - Lost Target (C activée, muette) à h = 142,3 s, Warning.
- **GPS absent** (scénario temporaire, instruments sans `gps1`, `gps2`) : Position Unusable, Speed Over Ground Unusable
  et Course Over Ground Unusable dès le premier état. True Heading Unusable aussi : voir les questions, point 6.
- **Deux fenêtres ECDIS du même navire** (serveur journalisé) :
  - Chart Dangers à h = 60 s dans les deux ;
  - A acquitte à h = 75,0 s ; B passe à « Alarms Present » à h = 75,1 s et son buzzer se tait ;
  - serveur : « alarme « ecdis:chart_dangers » de « propre » acquittée (pas 3751) », message journalisé.
  - Le rejeu (`rejouer derniere`) n'a pas été lancé.
- **Images par seconde** (vsync coupée, RTX 3050, Compatibility, 1600 × 900) :

  | Cas | Moyenne | Minimum |
  |---|---|---|
  | Safety Checking seul | 1 113 | 1 046 |
  | Safety Checking + route surveillée + Monitor Route | 862 | 811 |
  | Safety Checking + route surveillée + Monitor Route (Dngrs) + Chart Dangers | 812 | 775 |
  | Edit Route ouverte, contrôle de la route | 900 à 970 | 846 |

  À l'étape 3, une route de 4 points surveillée tournait à 800 à 950.
- **Captures** dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` :
  - Check Route : `route_dngrs` (danger choisi, régions), `route_cps` ;
  - suivi : `route_surveillee` (CPs), `route_monitor_dngrs` (avec Chart Dangers) ;
  - Chart Dangers : `dangers_liste`, `basse` ;
  - indicateur : `indicateur_present` (Alarms Present), `indicateur_caution` (Minimal Safety Region) ;
  - fenêtre Alerts : `alertes_groupes`, `contour_franchi`, `cpa_tcpa`, `cpa_perdue`, `sans_gps` ;
  - acquittement : `acquittement_fenetre_a`, `acquittement_fenetre_b`.
- **Corrigé après lecture des captures** :
  - fenêtres placées hors de l'écran au démarrage ;
  - recherche dès la première position (sinon pas de région pendant 30 s) ;
  - fenêtre Alerts resserrée (figure) ;
  - danger choisi gardé quand le contrôle de la route se refait ;
  - partie de l'essai coupée aux « : » dans le script d'essai.
- Route d'essai effacée de `user://routes`.

## Écarts avec la notice
- **Indicateur** : ni Prompts ni messages temporaires ; le champ sous l'indicateur garde le mode d'affichage.
- **Sort by Group** : pas de classement Distress, Primary, Secondary.
- **Pas faits** :
  - Operator Message de changement de route ;
  - Backup Navigator Alarm, Req ROT Difference Limit ;
  - Highlight Safety Contour et Highlight NAV Hazards de la route ;
  - Critical Point Abeam et Critical Point Off Route en suivi ;
  - Route Leg Skipped ;
  - alertes radar (pas de radar sur l'écran) et de track control ;
  - Safety Height (le rendu n'a pas VERCLR) ;
  - Chart Cautions des objets « vessel traffic ».
- **Dessin** :
  - point critique choisi en rose, sans triangle arrondi en suivi ;
  - étiquettes des points critiques avec celles des points de route (pas de case à part) ;
  - régions de la route en trait fin de la couleur de la route.
- **DTG et TTG** d'un point critique en ligne droite.

## Questions (avec leur défaut)
1. **Crossing Safety Contour** : absent de la liste ECDIS-E, où le contour franchi passe par Chart Dangers. Défaut :
   gardé, Alarm.
2. **Classes des Cautions**, d'après MSC.232(82), appendice 4, citée de mémoire. Défaut : la liste du code, à vérifier
   sur le texte.
3. **Priorités « depending on configuration »** :
   - Approaching Route End, Critical Point (Warning par défaut) ;
   - capteurs de navigation : Alarm.
   Défaut : celles du tableau.
4. **Valeurs de départ** : Look-Ahead Distance 0,7 NM, Time 18 min, Added Breadth 40 m, Highlight cochés (figure
   UG 4-72) ; Wheelover Notifications cochée ; Critical Point en temps 6 min. Défaut : ces valeurs.
5. **Profondeur de sécurité par défaut de l'ECDIS** : 30 m (étape 1). Pour un ferry dans la zone d'essai, elle donne
   Crossing Safety Contour dès le départ du scénario des petits fonds. Défaut : 30 m, réglé à bord.
6. **Pour l'agent principal** : le Phileas de ce chantier lit les instruments sous leurs anciens noms (`gps`, `gyro`).
   Quand un scénario donne une liste explicite (`gyro1`…), le serveur 0.31 publie les nouveaux noms : l'ECDIS ne voit
   alors plus le gyro (HDG en tirets rouges, True Heading Unusable). Cela vient de `reseau/protocole.gd` et de
   `client_pytheas.gd`, hors de cette tâche. Défaut : réglé à la fusion avec la 0.31.0.
7. (Réglée à la relecture : les 5 lignes de `poste/poste.gd` sont gardées.)
8. **Critical Point hors route** : écart admis = couloir XTD. Défaut : couloir XTD.

## Ce qu'ETDEL doit essayer
Rôle `ecdis`, scénario `essai_eflexer_petits_fonds`.
1. Show Menu → Charts → Settings : profondeur de sécurité 10 m.
2. Charts → Chart Dangers : Look-Ahead et Added Breadth ; voir la région devant le navire et Chart Dangers vers 1 min.
3. Cliquer l'indicateur pour acquitter ; clic droit pour la fenêtre Alerts (Sort by Group, Hide Acknowledged, clic droit
   pour les détails) ; tester le haut-parleur (sourdine) et Mute Settings.
4. Laisser venir Crossing Safety Contour sur la Basse de la Rade.
5. Routes → Edit Route : une route à travers la basse.
   - Onglet Dngrs : choisir le danger.
   - Onglet CPs : cliquer sur la route, puis tirer le point.
6. Monitor Route → Load Route : onglets Dngrs et CPs, Settings, Off Track en s'écartant.
7. Ouvrir une seconde fenêtre ECDIS et acquitter dans l'une.

## Références
### Documents utilisés
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B
  (`docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`) : UG 2-7, 3-45 à 3-47, 4-72 à 4-76, 7-1 à 7-24, 8-9,
  8-20 à 8-25, 8-30 à 8-38, 9-6, 9-7.
- `docs/recherches/ecdis_visionmaster_ft.md` (Crossing Safety Contour, cadences du buzzer).
- `docs/20_instruments.md` § 6.7, 6.10 ; `docs/00_cadre.md` § 2.
- `pytheas/commun/protocole.py` du chantier Pytheas `ecdis` (genre `ecdis`).
- Tâche `.claude/taches/phileas_ecdis_alertes.md` ; rapports `phileas_ecdis_carte.md`, `_aspect.md`, `_cibles.md`,
  `_route.md`.
- OHI S-57 éd. 3.1, appendice A, noms longs repris de `requete_s57.gd`.

### Documents utiles
- OMI MSC.232(82) (appendices 4 et 5 : zones à conditions particulières, alertes) ; CEI 61174 ; CEI 62288 ;
  OHI S-52 ; Sperry Marine 65900012 (liste des alertes de la version non ECDIS-E).

## Corrections de la relecture
Chaque point a été vérifié sur le code avant d'être corrigé. Question 7 réglée : les 5 lignes de `poste.gd` sont
gardées.

0. **`ACQUITTEMENTS_MAX`** passé à 64 dans `reseau/protocole.gd`, comme le serveur du chantier `ecdis` (5dc405d).
1. **Fenêtre qui embarque.** Le premier état n'oublie plus les acquittements reçus à l'embarquement : on ne les oublie
   qu'au changement d'exercice déjà connu ou de navire/modèle (`afficher_description`). `nouvelle_session` n'oublie que
   les alertes listées.
   - Autre trou trouvé en vérifiant : une alerte vue pendant les ARRIVEE = 15 premières secondes de la fenêtre (première
     position, premier message AIS) a un début inconnu, donc l'acquittement du serveur la couvre. 15 s : ESTIME, cadence
     AIS de classe A.
   - Essai : A acquitte à h = 75,0 s ; B arrive à h = 91,8 s et montre aussitôt « Alarms Present », fixe, sans buzzer.
     Capture `acquittement_fenetre_arrivee`.
2. **Limite des dangers** = Safety Contour réglé (`profondeurs["securite"]`), comparé à DRVAL1 comme
   `jeton_profondeur`. Même limite pour la cote des dangers isolés (procédure S-52).
   - Les sondes restent sur la Safety Depth, comme leur teinte sur la carte (à dire si tu veux le Safety Contour pour
     elles aussi).
   - Le trait renforcé de l'isobathe de sécurité n'a pas changé.
3. **Assertions** :
   - Safety Contour 60 m : DEPARE 30-50 et 50-100 dangers ;
   - Safety Contour 12 m : DRGARE de DRVAL1 15,5 m sans danger.
4. **Points critiques.**
   - « New » pose le point au milieu de l'arc du virage du point choisi, ou sur le point s'il n'a pas de virage.
   - Un point est sur la route dans le couloir XTD du chemin prévu **ou des branches entières**, sommets compris (« on or
     near the route », UG 8-23). Une route enregistrée avec un point au sommet n'est donc pas bloquée.
   - Essai : virage de 1 NM (flèche 237 m pour 100 m de couloir), point au sommet → « No Errors », la route se surveille.
   - Assertions : sommet dans l'arc à R = 200 m, hors de l'arc à R = 600 m, sur les branches dans les deux cas.
5. **Crossing Safety Contour avec hystérésis.**
   - Entrée au contact de la coque Lpp × B ; sortie quand la coque élargie de MARGE_SORTIE = 10 m (ESTIME, au-delà du
     bruit GNSS) de chaque côté ne touche plus rien.
   - Sans position ni cap : état gardé. À quai, l'alerte reste levée une fois, acquittable, sans battre.
   - Non essayé à quai.
6. **Liste Chart Dangers** purgée à 120 s même sans position ; rien n'y est ajouté sans position. La notice ne dit pas
   de suspendre Chart Dangers : la liste se vide d'elle-même.
7. **Choix des cellules** comme la carte : un élément dont la partie dans la région est sous l'emprise d'une cellule
   plus fine (usage plus grand) est écarté ; les sondes de même. Assertion avec une cellule large et une fine.
8. **Grille de 500 m** (triangles, segments, points, sondes) ; recherche par les cases de la boîte de la région.
   L'ECDIS ne calcule plus rien quand sa fenêtre n'est pas visible (`recevoir_etat`).
   - Mesures sur la cellule d'essai (8 250 triangles) :

     | Calcul | Durée |
     |---|---|
     | Chart Dangers | 42 à 142 µs |
     | coque, à chaque position | 20 à 61 µs |
     | contrôle de la route de 3 segments | 0,4 ms |

9. **Cadre blanc du danger choisi dans Dngrs** effacé à Clear Route, Clear / New, Open, Load Route et à toute
   modification de la route. Il est repris quand le même danger reste choisi après un nouveau contrôle.
10. **Cadres des objets** : chaque côté porte au moins 2 × 6 px à l'écran, plus de boîte d'épaisseur nulle.

**Vérifications.**
- Import Godot ; serveur du chantier Pytheas `ecdis` ; 9 lancements, 0 « SCRIPT ERROR ».
- Après la correction, l'assertion des cellules a d'abord échoué : je prenais le centre du triangle au lieu de la partie
  dans la région. Corrigé.
- Basse de la Rade : Chart Dangers à h = 60,0 s et Crossing Safety Contour à h = 266,2 s (e = 5 643,3, attendu 5 642,8),
  une seule fois.
- Images par seconde :

  | Cas | Moyenne | Minimum |
  |---|---|---|
  | Safety Checking | 1 017 à 1 122 | 952 |
  | Edit Route ouverte | 906 à 912 | 842 |

- Captures refaites : `route_dngrs`, `route_cps` (point « New » et point au sommet), `dangers_liste`, `contour_franchi`,
  `acquittement_fenetre_a`, `acquittement_fenetre_arrivee`.
- Routes d'essai effacées.

## Après la reprise des deux GPS
Base : 88d6e7d, plus le raccord de l'agent principal (`_instrument` et `_absent` passent par `_mesure.capteur`). Serveur
du chantier Pytheas `ecdis`. La question 6 est réglée.

1. **Scénario de base** : import Godot sans erreur, 0 « SCRIPT ERROR ». HDG, COG, SOG, position, date et heure, Lower
   Toolbar et CID comme avant (capture `deux_gps_base`).
2. **Liste d'instruments explicite** (`gps1`, `gps2`, `gyro1`, `gyro2`… ; scénario temporaire du scratchpad) : rien ne
   manque, seulement les alertes de carte attendues (capture `deux_gps_liste`).
3. **Capteurs hors service**, fenêtre sur GPS 1 et GYRO 1 :

   | Hors service | Alertes | Ce qui reste montré |
   |---|---|---|
   | `gps1` | Position Unusable, Speed Over Ground Unusable, Course Over Ground Unusable ; pas True Heading Unusable | — |
   | `gyro1` | True Heading Unusable seule | position, COG, SOG |

   Captures `deux_gps_sans_gps1`, `deux_gps_sans_gyro1`.
4. **GPS 2 et GYRO 2.**
   - La ligne de commande ne permet pas de les choisir : `capteur_fenetre` rend 1 pour une fenêtre sans place. Seul le
     configurateur (`affectation.gps`, `affectation.gyro`) les donne, et ce cas n'a pas été essayé.
   - Libellés de source : « GPS2 », « GYR2 », « Gyro2 » quand la place est sur le second capteur ; inchangés sur le
     premier, comme la figure UG 2-7. Fait par `_n2()` dans `ecran_ecdis.gd`, aussi dans Steering Mode
     (`routes_ecdis.gd`) et dans les détails des alertes de capteur. Non vu à l'écran, faute de place sur GPS 2.
5. **Recherche dans `poste/ecdis`** : plus aucun accès direct à « gps » ou « gyro » dans les mesures ou les instruments ;
   tout passe par `_instrument()` et `_absent()`. Restent en direct `loch`, `barre` et `mesures.is_empty()`, qui ne
   dépendent pas de la place.

Rien d'autre n'a été changé. Aucun commit.

## Show Menu
Demande d'ETDEL : « il va falloir améliorer le show menu ». Base 34f5d8b (Lower Toolbar toujours affichée). Sources :
figure UG 2-7 (PDF p. 31, rendue à ×12) ; texte UG 2-7, 2-11 et 2-13.

**Main Menu** :
- Grille à deux colonnes, dans l'ordre de la figure, sans les rubriques vides : Targets / Alerts, Routes / NAV Tools,
  Charts / Brilliance.
- Manquent : **Sensors** (§ 6.7 : un seul capteur choisi par place), **System** et **Help** (rien de simulé).
- Cases mauves en léger relief : filet clair en haut, fond sombre entre deux cases. Teintes relevées sur la figure : case
  60,48,76, bandes 32,26,33.
- Texte gris clair 205,204,212 (ESTIME, la figure est floue), plus grand qu'avant (12 au lieu de 11).
- Rubrique choisie en mauve clair. « Main Menu » blanc, gras et grand, sur sa bande.
- Sous-menu au-dessus : titre blanc sur sa bande, entrées en cases pleine largeur.
- Une entrée reste en surbrillance tant que sa fenêtre est ouverte ; un second clic la ferme (UG 2-11).
- La rubrique se choisit au clic, plus au survol : passer d'une rubrique à l'autre ne change rien.

**Comportement** :
- Le survol de Show Menu ouvre le menu (UG 2-7).
- Il reste ouvert tant que le curseur est sur Show Menu, dans le menu ou dans la fenêtre qu'il vient d'ouvrir.
- Il se ferme 600 ms après le départ du curseur (ESTIME).
- Un clic sur Show Menu ouvre et tient le menu (écran tactile), un second clic le ferme. La notice ne parle que du
  survol.

**Place** :
- Show Menu est un bouton de la rangée haute de la Lower Toolbar, large d'une colonne du menu.
- Le menu est calé à droite, juste au-dessus de la Lower Toolbar, sans la recouvrir.
- Écart avec la figure : sur l'appareil, le menu ouvert descend jusqu'au bas de l'écran, à la place de Show Menu.
- La mention « Ne pas utiliser pour la navigation » est remontée au-dessus de la Lower Toolbar : nouveau réglage
  `marge_mention_bas` dans `socle/carte_s57/carte_s57.gd`, 0 par défaut, donc sans effet ailleurs.

**Vérifications** :
- Import Godot ; serveur du chantier Pytheas `ecdis` ; 0 « SCRIPT ERROR ».
- Captures : `main_menu` (menu seul) et `main_menu_routes` (sous-menu Routes, Monitor Route ouverte et en surbrillance).
- Pas essayés automatiquement : l'ouverture au survol et la fermeture au départ du curseur. Il aurait fallu déplacer le
  curseur réel de l'écran.

**Écart restant** : la fenêtre d'une fonction ouverte depuis le menu garde sa place actuelle ; la notice la place en
haut à droite, au-dessus du sous-menu (UG 2-11).

Aucun commit.
