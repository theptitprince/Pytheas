<!-- ETDEL © 2026 — note de lecture : ECDIS Sperry Marine VisionMaster FT, modèle de Phileas ECDIS (§ 6.7, J18) -->
# Sperry Marine VisionMaster FT ECDIS — écran, carte, cibles, alertes

Modèle de Phileas ECDIS (ETDEL, 14/11/2026 : « on part sur du Sperry Marine aussi »). Pages notées « UG c-p ».

**Source** : Northrop Grumman Sperry Marine, *VisionMaster FT ECDIS User Guide*, 65900012 rév. A, logiciel 10.0,
531 p., lue sur ManualsLib (texte seul : **figures non vues**, ordre exact des champs dans les bandeaux non vérifié,
quelques tableaux brouillés). Routes (ch. 8) non lues : préparation et contrôle de la route viennent après.

## Aspect réel (photo officielle Sperry, écran large, regardée seulement)
`https://www.sperrymarine.com/media/cp1bvscx/ibs2.png` : interface aubergine sombre, panneaux plus foncés, champs en
creux quasi noirs à filet gris, valeurs vertes, libellés blancs ; Upper Toolbar sur deux lignes fines (ligne 1 :
`HDG` `°T` `GYR`, `STW` `kn` `Log`, icônes d'outils, `TM`, `S-57 (m)`, `Early CRS Change`, `ECDIS` ; ligne 2 : `COG` `GPS`,
`SOG` `GPS`, `T VECT 6.0 min`, `AUTO HDG`, `N UP`, `− 1:150,000 +`, `Route MON: Route A`) ; panneau CID à gauche (onglets
`Docking`, `Environment`, `Route`, `Sea & PSP` ; `Set`, `Drift`, `Depth` `ECHO`, historique de la profondeur avec
`Safety Contour`, `Pitch`, `Roll`, `Position` `GPS`, `System Date`, `System Time` UTC, `Time Zone Offset`) ; fenêtre
`Cursor` flottante à barre de titre mauve ; `Overscale (x…)` orange en haut à droite de la carte ; barre d'échelle à
gauche (« 10 NM ») ; cibles AIS en triangles verts. Les figures de la notice lue sont absentes de la copie en ligne.

Écran de jour public (`https://www.aeromarine.es/wp-content/uploads/2018/09/vmft_ecdis_screen_day.png`, 960 × 600,
regardé seulement ; couleurs lues au pixel) : fond du CID `#382C44`, filets entre groupes `#483759`, cases de valeur
en creux `#2B1D36` à bord haut `#5C5162`, onglets `#41384B` (actif `#4E4558`) ; Upper Toolbar `#523D64`, libellés
HDG/COG `#6E5191`, cases de texte gris-mauve `#706778` à `#7C7483` ; barre de titre des fenêtres grise `#848287`, corps
`#32263A` ; libellés du CID blancs et grands, règle de cap blanche à index vert ; cercles de distance orange fins.

## CID (UG 12-1 à 12-9)
Panneau latéral de l'écran large, ou carte large sans panneau. Pages : Default, Docking, Environment, Route, Sea (vent
relatif et vrai, Set and Drift, profondeur sous quille et historique, Pitch et Roll avec silhouettes). Fenêtres
(bouton `CID`) : Bearing to Wheelover, Docking, Steering Mode & Route Info ; HUD semi-transparents sur la carte
(True Wind, Relative Wind, Rudder, Bow Thrusters, Azipod ; six au plus, opacité 20 à 80 %, 60 % par défaut). Donnée
sans source configurée : petits tirets rouges.

## Disposition (UG 2-10 à 2-15)
Carte sur tout l'écran, sauf le bandeau haut.

| Zone | Contenu |
|---|---|
| **Upper Toolbar** (fixe, haut) | à gauche `HDG`, `STW`, `COG`, `SOG` (valeur et source) ; Video On/Off, Standby/Transmit (radar) ; vecteurs `T`/`R` et durée ; présentation (`N UP`, `C UP`, `CH UP`) ; mouvement (`TM`) ; Scale Ratio (`A` en auto) et Up/Down ; boutons `Chart`, `Target`, `AIS`, `Message`, `Danger`, `Route` ; Alert Status Indicator (`No Alerts`), sourdine, Man Overboard, Watch Mode |
| **Lower Toolbar** (surgit quand le curseur va en bas) | position du CCRP, source, qualité (`Normal`, `Differential`, `DR`, `MAN`…), `WGS84` ; `CURS`, `POSN`, ERBL 1 et 2, date-heure UTC/Local, `Pick`, `Goto`, Brilliance, `CID`, `Profiles`, `3D`, Display Base, Display Chart, Range Rings, `Centre`, `MAX`, `STND`, `iHelp`, `Show Menu` |
| **Menus** | panneau vertical à droite, au survol de `Show Menu` ; fenêtre de la fonction en haut à droite |
| Divers | Scale bar verticale en bas à gauche (UG 3-48) ; flèche du nord (UG 3-19) ; fenêtre `Cursor` : Lat, Lon, Range, Bearing T/R, TTG (UG 3-10) |

## Commande (UG 2-3, 2-14 à 2-18, 3-23)
Boule et deux touches. Clic gauche : choisir, basculer ; clic droit : liste de la fonction. Clic droit sur la carte :
menu semi-transparent (Pan, Zoom Here, Off-centre Own Ship, GoTo, Chart Legend, Pick Report, Add LOP, Create NAV
Mark, Adjust EBL/VRM). Valeur : clic gauche (champ vert), boule, clic gauche ; clic droit : pavé numérique. Curseur :
flèche blanche sur les commandes, croix orange sur la carte. Survol : texte blanc → jaune.

## Menus (UG 4-1 à 13-1, d'après les chapitres)
Charts (Settings, Legend, Manual Update, Dangers, Databases) ; Routes ; NAV Tools (Parallel Index Lines, Clearing
Lines, Line Of Position, Ownship History, Parallel Cursor, Trial Manoeuvre, Distance Line, Display Settings,
Anchoring, MOB, Navigation Marks) ; Sensors (source de chaque grandeur) ; Targets ; Radar ; Alerts ; Brilliance (Day
Night Modes, Brilliance Groups) ; System ; Help.

## Présentation et navire propre
- `TM` seul ; limites TM à 90 % de la fenêtre, navire replacé au bord ; Off-centre, Pan, Goto ; retour par `Centre`,
  `MAX` (vue sur l'avant) ou clic sur le mode (UG 3-20, 3-36 à 3-42).
- `N UP` (défaut), `C UP` ; pas de H UP. Cap invalide : N UP après 30 s (UG 3-18, 6-5).
- Échelle AUTO (compilation) ou manuelle, 1:500 à 1:20 000 000 (UG 3-26).
- Navire : contour à l'échelle (longueur × largeur), double cercle s'il ferait moins de 6 mm ; ligne de foi jusqu'au
  bord ; vecteur depuis le CCRP, flèche double fond, simple eau, graduations d'une minute, la sixième doublée ;
  bascule fond/eau par clic sur le bloc HDG/STW ou COG/SOG (UG 3-5 à 3-8, 3-17, 5-38/39).
- Prédicteur : Predicted Ship (contours orange fins), Predicted Path (deux traits orange), Predicted Vector (UG 5-40/41).
- Trace : Live de 6 min à 24 h ; Past Positions 1 à 120 min ; Add Event (UG 5-25 à 5-28).

## Couleurs (UG 3-8, 3-12 à 3-16, 12-2)
Données valides vertes ; position DR ou manuelle jaune ; invalide orange ; absente tirets ; erreur de compas HDG
rouge ; COG en tirets sous 0,5 nd. Navire blanc (noir en Day Bright), orange si position ou cap invalide.
Palettes Day Bright, Day Black, Dusk, Night (passage à Night confirmé).

## Carte (UG 4-4 à 4-56, 4-75 à 4-83)
- Choix des cartes par `Chart` ; « No Chart » sans carte. Mentions : Overscale (orange, haut droite ; trame de
  pointillés verticaux au-delà du double), Larger Scale Chart Available, Unofficial Data.
- **Chart Settings** (clic droit sur `STND`) : Layers (`Standard`, `All`, cases Standard Display / Other) ;
  Display Base et Display Chart à maintien. Symbology : Scamin Filtering (On), Four Shade Depths, Shallow Pattern,
  Contour Label, Full Light Lines, Light Sector Areas, Point Symbol Style (Paper Chart / simplifié), Line Symbol Style
  (Symbolised / Plain), Important Text (On), Other Text (Names, Light Description, All Other), Text Scale 1,0 à 2,5.
  Depths : Safety depth, Safety contour, Safety height 30 m ; Shallow 2 m ; Deep 30 m ; isobathe de sécurité :
  celle de la carte égale ou juste plus profonde, renforcée.
- **Pick Report** : objets sous le curseur, attributs. **Chart Legend** : usage, échelle, édition, géodésie, unités.
- **Safety Checking** (menu Chart Dangers) : région de sécurité devant le navire (Look-Ahead 0 à 60 min ou 0 à
  10 NM, Added Breadth), isobathe de sécurité, dangers, zones à conditions particulières ; danger encadré jaune ou
  rouge, liste des dangers, recherche toutes les 30 s.

## Outils (UG 5-2 à 5-57, 9-1 à 9-7)
ERBL 1/2, EBL, VRM (tiretés orange, VRM 2,5 et 4,5 NM) ; Parallel Index Lines ; Parallel Cursor ; Clearing Lines ;
Line Of Position ; Distance Line ; Anchoring (veille au mouillage) ; Man Overboard ; Event marks ; NAV Mark ; Manual
Update. Surimpression radar : 20 à 100 % (60 %), de 1:3 000 à 1:500 000 (UG 3-24).

## Cibles (UG 10-2 à 10-55)
- AIS : Sleeping (petit triangle), Activated (cap, vecteur), Selected (carré vert tireté), à l'échelle, dangereuse
  (rouge clignotant puis fixe), Lost (croix rouge). Activation au clic ou d'office sur CPA/TCPA ; 240 affichées,
  40 actives. Filtres Class A/B (All, Active, None), AtoN, SART, stations de base.
- Pistes radar : l'ECDIS ne poursuit pas, il montre celles des radars du réseau ; association AIS-radar (Standard :
  0,06 NM, 1°, 5 nd).
- Fiche : Range, True Bearing, CPA, TCPA, BCR, BCT, COG/SOG ou CTW/STW ; AIS Info (Dynamic, Voyage, Static) ;
  Multiple Targets (8, tri CPA, TCPA, Range). Limites : CPA/BCR 2 NM, TCPA/BCT 12 min, Lost 10 NM.

## Alertes (UG 3-15, 7-1 à 7-34)
Alarm rouge clignotant (3 bips / 8,5 s) ; Warning orange clignotant (2 bips / 60 s) ; Caution jaune fixe, sans
acquittement. Indicateur : la plus prioritaire non acquittée, puis `Alarms Present` / `Warnings Present`, sinon
`No Alerts`. Libellés : `Position Unusable`, `True Heading Unusable`, `Speed Over Ground Unusable`, `Chart Dangers`,
`Crossing Safety Contour`, `CPA/TCPA Limit`, `Lost Target`…

## Références

### Documents utilisés
- Northrop Grumman Sperry Marine — *VisionMaster FT ECDIS User Guide*, 65900012 rév. A, logiciel 10.0.
  https://www.manualslib.com/manual/1576199/Sperry-Marine-Visionmaster-Ft-Ecdis.html

- Sperry Marine — *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B, 425 p., avec figures (fourni par ETDEL,
  14/11/2026) : `docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf` ; écran complet UG 2-7, CID ch. 12.

### Documents utiles
- Sperry Marine — *Supplementary Features User Guide* 65900014.
- Sperry Marine — brochure VisionMaster ECDIS (2024).
  https://extranet.sperrymarine.com/system/files/downloads/63d182a8-28b9-43d4-c59f-ce0382c58ad9/VisionMaster%20ECDIS%20brochure%20web%20082024.pdf
- `docs/recherches/radar_bridgemaster_e.md` (même famille de commande).
- OMI MSC.232(82), MSC.530(106) ; OHI S-52 ; CEI 61174, CEI 62288.
