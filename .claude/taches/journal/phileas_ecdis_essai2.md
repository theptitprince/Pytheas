<!-- ETDEL © 2026 — journal : Phileas ECDIS, corrections après le deuxième essai d'ETDEL -->
# Phileas ECDIS, deuxième essai d'ETDEL : corrections (rapport de l'agent interface)

Chantier `chantiers/ecdis_phileas`, base 15ed713, sans commit ni téléchargement. Godot toujours hors de l'écran ; serveur d'essai du chantier Pytheas `ecdis` sur port libre (jamais 47300) ; aucun processus d'autrui arrêté.
Fichiers (`poste/ecdis/`) : `ecran_ecdis.gd`, `hud_ecdis.gd`, `route_ecdis.gd`, `routes_ecdis.gd`, `souris_essai_ecdis.gd` (outil d'essai).
Captures : `D:\CLAUDE_CODE\_SIMU\captures\ecdis\essai2\` ; pages et figures côte à côte : `cid_<page>_et_figure.png`.

## 1. Pages du CID
- **Vent sur Sea** : la figure Sea (UG 12-9) montre bien les deux roses ; le texte renvoie le vent et la profondeur à Environment (« see Environment »), qui n'a pas de figure. Correction :
  - Environment : deux grandes roses (relatif, vrai) avec angle et vitesse en grand et la source, profondeur et historique, position, heure ;
  - Set and Drift, Pitch et Roll retirés d'Environment : la notice les met sur Sea.
- **Sea** : comme la figure. « Position », System Date, System Time et Time Zone Offset titrés ; valeurs du vent juste sous les roses.
- **Route** : comme la figure. Heading, ROT sans COG, « Position », System Date et System Time.
- **Default** : déjà conforme à la figure ; règles de cap un peu plus hautes.
- **Données sans source** (place gardée) :
  - Time Zone Offset fixe « +0:0 » (UTC) ;
  - vent vrai en tirets orange quand il est calme (direction indéfinie) ;
  - Azipod en tirets.
- **Vérification** : 5 pages capturées (`page_*.png`) et mises à côté de leur figure.

## 2. Docking (page et fenêtre)
- Silhouette vue de dessus, étrave en pointe, arrière carré, trois cases dans la coque :
  - Bow P/S en haut, CCRP F/A au milieu, Stern P/S en bas ;
  - valeurs en grand (24), « kn » petit, signées comme la figure ;
  - flèche ◄ ► sur les transversales, ▲ ▼ sur la longitudinale, absente à vitesse affichée nulle (aussi sur la page Default).
- Avec HDG et sa règle, COG, ROT et son échelle, SOG Source (« Log »).
- CCRP P/S de la figure n'est pas dans la silhouette : la demande d'ETDEL prime.
- **Vérification** : `page_docking.png`, `2_docking_fleches.png` (clé d'essai `vitesses=-0.4:-1.2:0.3`).

## 3. HUD et fenêtres hors d'atteinte
- **Cause** : le HUD n'était borné qu'au cadre de la carte. Posé sous l'Upper Toolbar, sa barre grise était recouverte.
- **Correction** : `_borner` garde fenêtres et HUD dans la zone utile :
  - entiers en largeur et sous l'Upper Toolbar ;
  - barre de titre au-dessus de la Lower Toolbar.
- Le bornage s'applique au glisser, à l'ouverture d'un HUD et au redimensionnement de l'écran.
- Aucune position n'est gardée dans les réglages : il n'y a rien à reprendre au chargement.
- **Vérification** :
  - True Wind lâché à y = −100 px : bloqué à y = 36, barre grise visible au survol, repris et tiré à (219, 311) ;
  - Docking tirée vers le haut : arrêtée à y = 36 ;
  - captures `3_hud_*`, `3_fenetre_tout_en_haut`.

## 4. Créer une route
**Causes** : le code marchait. ETDEL a d'ailleurs enregistré `test` à 14 h 19. Mais rien ne guide l'utilisateur :
- les points s'ajoutent au **clic droit** seulement (notice UG 8-5) ;
- New (onglet WPT) restait sans effet sur une route vide ;
- le nom de la route se saisit dans un champ sans focus ;
- le rayon par défaut de 1 NM rend toute route de port fausse (Errors), donc impossible à surveiller ;
- la case de route de l'Upper Toolbar ouvrait l'éditeur (voir point 8).

**Corrections** :
- New sur une route vide pose WPT1 au CCRP du navire ;
- New sans point choisi ajoute après le dernier ;
- le champ du nom prend le focus à l'ouverture ;
- un message dit le rayon permis (point 7).

**Parcours pour ETDEL** :
1. Show Menu → Routes → Edit Route.
2. Clic droit sur la carte à la place du point → Add Waypoint. Recommencer pour chaque point ; Add Waypoint to Beginning met le point en tête.
3. Tirer un point au clic gauche ; clic droit sur un point → Delete Waypoint ; sur une branche → Insert New Waypoint.
4. Si « Errors » est jaune, cliquer dessus pour lire les messages ; réduire le rayon dans l'onglet WPT (Turn) ou tirer la pastille du virage.
5. Save → taper le nom → OK.
6. Clic droit sur « No Route Loaded » (Upper Toolbar) → choisir la route : elle est surveillée. Clic gauche sur la case : Monitor Route.

**Vérification** : route de 3 points créée, nommée, enregistrée, chargée par la case, Monitor Route ouverte (`4_*`, `8_*`). Le fichier d'essai `ESSAI2.json` a été effacé ; `test.json` d'ETDEL est intact (somme MD5 inchangée).

## 5. Un HUD par safran
- Liste CID : Port Rudder (HUD) et Starboard Rudder (HUD), comme la figure UG 12-1. Rudder (HUD) seul pour un navire à un safran.
- Chaque HUD a son aiguille, sa valeur et P ou S. Barres de la phrase RSA, côtés par `ClientPytheas.cotes_safrans()`, comme le conning.
- **Vérification** : E-Flexer, deux HUD (`5_huds_safrans_propulseurs.png`).

## 6. Cases de la liste CID
- Liste refaite comme la figure UG 12-1 :
  - Bearing to Wheelover, Docking, Steering Mode & Route Info ;
  - HUD par ordre alphabétique, suffixés « (HUD) » ;
  - Close Menu.
- Side Panel est gardé en tête (hors figure).
- **Propulseurs** : le flux instruments porte `instruments.navire.propulseurs[].reel`, l'état réel publié, celui que lit le conning. Bow Thruster (HUD) en est fait, une jauge par propulseur d'étrave (trois sur l'E-Flexer), en % et P ou S.
- Stern Thruster (HUD) n'apparaît que sur un navire à propulseur arrière.
- Azipod : case grisée, aucun navire n'en a ; Bow Thruster est grisé de même sans propulseur d'étrave.
- **Vérification** : ouverture de tous les éléments de la liste un à un (`6_liste_cid.png`, `1_fenetres_cid_huds.png`).

## 7. Virages qui débordent leurs branches
- **Notice** (UG 8-11, 8-18, 8-19) :
  - rayon jusqu'à 10 NM ;
  - la validation géométrique met « Errors » en jaune, avec ses messages ;
  - une route en erreur s'enregistre mais ne se surveille pas.
- **Correction dans `Route.geometrie`** (fonction pure) :
  - sur une branche trop courte, le virage trop grand est réduit, ligne de barre comprise (règle précisée après relecture) ;
  - route en erreur : seuls le tracé, les XTD dessinées et les régions de l'onglet Dngrs de la route en préparation prennent ce rayon réduit ; distance totale et durée restent calculées sur les branches ; aucun suivi, la route n'étant pas surveillable ;
  - l'erreur « turns overlap » reste ; elle s'accompagne de « Turn at WPTn: turn radius too large for its legs (max x.xx NM) » ;
  - le rayon saisi est gardé.
- **Assertion** (`_controler_virages`) : 7 points, branches de 0,5 à 1,5 km, rayon 1 NM. Elle vérifie que la route est en erreur et que chaque virage tient dans ses branches.
- **Vérification** :
  - route recréée comme la capture : tracé propre, messages lisibles (`7_route_grands_rayons`, `7_route_messages`) ;
  - la route `test` d'ETDEL, ouverte sans être enregistrée, est propre (`7_route_etdel_test`).

## 8. Case de route de l'Upper Toolbar
- Décision de l'agent principal (65900012 p. 2-13, règle UG 2-14) :
  - **clic gauche** : ouvre ou ferme Monitor Route ;
  - **clic droit** : liste des routes enregistrées sans erreur ; le choix la charge (Load Route), « Unload » la décharge ; « No Routes » grisé s'il n'y en a pas ;
  - jamais l'éditeur.
- **Vérification** : `8_liste_routes`, `8_route_chargee`, `8_monitor_route`.

## Vérifications d'ensemble
- Import Godot : 0 erreur.
- Une quinzaine de lancements en rôle `ecdis` : 0 « SCRIPT ERROR », assertions de debug comprises.
- Toutes les fonctions du Main Menu, Editor Table, ERBL 1 et 2, Cursor, la case de route, la liste CID et tous les HUD ont été ouverts un à un.
- Outil d'essai : nouvelle action `l:<texte>`. Elle choisit une entrée de liste au clavier (mise en avant puis Entrée), et non par un clic de souris.

## Ce qu'il faudrait au serveur
Les propulseurs ne passent par aucune phrase NMEA. Pour qu'un ECDIS réel les lise, il faudrait une phrase de retour d'état des propulseurs émise par Pytheas : par exemple TRD de la CEI 61162-1, éd. 5, à vérifier sur le texte. D'ici là, le HUD lit l'état publié, comme le conning.

## Questions (avec leur défaut)
1. **Case de route** (point 8). Défaut : clic gauche Monitor Route, clic droit liste des routes valides et Unload.
2. **Rayon trop grand** : tracé et calcul au rayon réduit, route en erreur, rayon saisi gardé. Autre voie : refuser le rayon à la saisie. Défaut : réduit et signalé.
3. **Rayon par défaut 1,00 NM** (figures) : faux pour toute route de port. Défaut : gardé. Autre voie : un défaut tiré du navire.
4. **New sur une route vide** : WPT1 au CCRP (ESTIME, notice muette). Défaut : ainsi.
5. **Side Panel** en tête de la liste CID (hors figure). Défaut : gardé.
6. **Source de Bow Thruster** : état publié du propulseur (comme le conning), pas une phrase NMEA. Défaut : ainsi jusqu'à la phrase du serveur.
7. **Docking** : trois cases d'ETDEL, sans CCRP P/S de la figure ; quatrième taille de texte (24, ESTIME). Défaut : ainsi.
8. **Environment** sans figure : vents et profondeur seulement ; Set and Drift, Pitch et Roll sur Sea. Défaut : ainsi.
9. **Time Zone Offset** fixé à « +0:0 » (pas d'heure locale). Défaut : ainsi.

## Pour l'agent principal
- Reporter les questions 1 à 9 dans `docs/20_instruments.md` § 6.7.
- `souris_essai_ecdis.gd` reste un outil d'essai, à exclure d'une publication.

## Corrections après relecture
Même chantier, sans commit, aucune fenêtre visible, serveur d'essai sur un port libre.

1. **Recalage de `_process`** : le recalage des fenêtres sortant de l'écran est remplacé par `_borner`. Une fenêtre qui tient dans l'écran y reste entière (contenu agrandi : elle remonte) ; plus haute que l'écran, sa barre de titre reste sous l'Upper Toolbar.
   - Docking tirée en bas : arrêtée entière (y = 244) ; tirée en haut : y = 36, et elle y reste aux images suivantes.
   - Un écran de 1024 × 500 n'est pas reproductible : Godot impose 540 px au moins, et l'écran ECDIS y fait 1 280 × 675 en coordonnées logiques, où Docking tient. Le cas d'une fenêtre plus haute que l'écran est donc vérifié à la lecture du code seulement.
2. **Maximum annoncé** (`route_ecdis.gd`) : seul le virage qui ne tient pas seul dans la place (longueur − ligne de barre) est réduit et annoncé, à la place que lui laisse la tangente demandée du voisin ; prorata seulement si aucun ou les deux ne tiennent seuls.
   - Assertion : branche de 600 m, ligne de barre de 100 m, tangentes de 1 000 et 100 m. Seul WPT2 est annoncé, son voisin n'est pas réduit, et le maximum saisi sort la route d'erreur.
   - Rejoué à l'écran : seul WPT2 est annoncé (max 0,20 NM) ; 0,20 tapé au pavé dans Turn donne « No Errors » (`r2_messages_un_virage`, `r2_max_saisi`).
3. **Ligne de barre dans une branche courte** : l'avance tracée est bornée à longueur − tangente. Assertion : branche de 60 m, avance de 100 m.
4. **Pastille** : rayon au glisser arrondi par défaut (`floorf`), 0,01 NM au moins.
   - En plus : la pastille d'un virage réduit se trouvait presque sur son point et prenait sa place au clic. C'est l'essai intégré `route_souris` qui l'a montré (assertion « prise du point »). Désormais, le plus proche du curseur est pris. `route_souris` passe.
5. **HUD de safran** : un HUD dont le genre n'est plus proposé par `_genres_hud()` est refermé, dès que la description du navire est connue.
   - Deux safrans ou plus : Port Rudder et Starboard Rudder, les deux angles que porte la phrase RSA, rangés comme `reseau/nmea.gd`. La notice (UG 12-1) ne prévoit pas d'autre HUD de safran.
6. **New sans position** : message « No ownship position: right-click on the chart to add a waypoint. ».
7. **Case de route** : la route surveillée est cochée et inactive dans la liste (`r7_liste_route_surveillee`). Route d'essai `ESSAI2B.json` effacée ; `test.json` d'ETDEL est intact.
8. **Rapport** : la phrase du point 7 est corrigée.
   - Route en erreur : le rayon réduit vaut pour le tracé, les XTD dessinées et aussi les régions de l'onglet Dngrs de la route en préparation (`Dangers.regions_route` lit les virages).
   - Distance totale et durée restent sur les branches ; aucun suivi.

**Vérifications** :
- import Godot : 0 erreur ;
- toutes les fonctions du Main Menu, Editor Table, toute la liste CID (fenêtres et HUD), ERBL 1 et 2, case de route : 0 « SCRIPT ERROR » ;
- parcours touchés rejoués : glisser de Docking, route à un virage trop grand, liste de la case de route, `route_souris`.

## Références
### Documents utilisés
- Tâche `.claude/taches/phileas_ecdis_essai2.md` et messages de l'agent principal (points 5 à 8) ; rapport `phileas_ecdis_essai1.md`.
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B :
  - UG 2-9 ;
  - UG 8-1 à 8-19 et 8-35 ;
  - UG 12-1 à 12-9 et leurs figures.
- Sperry Marine, *VisionMaster FT ECDIS User Guide* 65900012, p. 2-13 (relevé de l'agent principal).
- Code : `reseau/client_pytheas.gd`, `reseau/nmea.gd`, `poste/conning.gd` ; chantier Pytheas `ecdis` : `pytheas/serveur/flux.py`, `pytheas/commun/nmea.py`, `PROTOCOLE_RESEAU.md`, `navires/ferry_eflexer/navire.toml`.

### Documents utiles
- CEI 61162-1 (phrases RSA, TRD) ; CEI 62288 ; CEI 61174.
