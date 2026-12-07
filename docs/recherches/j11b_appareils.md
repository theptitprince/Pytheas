<!-- ETDEL © 2026 — note de J11b (0.20.0) : instruments à l'image des appareils réels -->
# J11b — Instruments à l'image des appareils réels (0.20.0, 03/11/2026)

Demande d'ETDEL du 02/11/2026 ; appareils et fidélité selon les défauts des questions R1 et R2 (appliqués, réponses
attendues après J12) : Furuno FA-170, FE-700, RD-50, DS-80, GP-170 ; Sperry Marine NAVIPILOT 4000 ; automate de signaux
à la manière du Zöllner 10+SGA ; tableau des feux à la manière du Glamox / Aqua Signal NL95 ; **aspect fidèle, sans
logo**, jamais de marquage d'homologation. Recherche préalable : `appareils_reels_references.md`. Rien n'est recopié
d'une notice (ni image ni texte) : façades et écrans sont redessinés en vectoriel d'après la description publique ;
aucune police téléchargée (police à chasse fixe du système pour les écrans à caractères, chiffres à sept segments
dessinés : `phileas/poste/appareils/segments.gd`).

## 1. Architecture

- **Un appareil = une scène** `phileas/poste/appareils/appareil_<nom>.tscn` (script `appareil_<nom>.gd`), qui étend la
  base `appareil.gd` : façade dessinée dans un repère de référence aux proportions de l'appareil (ESTIME, d'après les
  dimensions publiées quand il y en a), mise à l'échelle uniformément et centrée, texte net à toute taille ; touches,
  molettes et écrans tactiles (cibles d'au moins 40 px d'écran, appui long, maintien, glisser sur une molette) ;
  gradation **jour, crépuscule, nuit** (touche de l'appareil : DIM, BRILL, DAY/NT…) et luminosité ; réglages
  d'affichage gardés côté cabine (`user://appareils.cfg`, par appareil et par fenêtre).
- **Contrat** (comme les instruments OpenBridge) : `afficher_navire`, `afficher_etat` (EtatNavire du flux instruments
  complété par le NMEA : mesures des instruments en service, messages AIS reçus `cibles_ais` et `ais_propre`, données
  de voyage publiées), `afficher_pilote`, interface des alarmes (`alarme_active`, `alarme_a_acquitter`,
  `acquitter_alarmes`, suivi partagé `alarmes_partagees.gd` : l'acquittement part au serveur et vaut pour toutes les
  fenêtres du navire, buzzer coupé partout). Callables posées par le poste : `envoyer_afficheur`, `envoyer_ais`,
  `envoyer_voyage_ais`, `envoyer_pilote`, `envoyer_feux`, `envoyer_signal`, `prendre_commande`.
- **« On joue le vrai »** : un appareil ne montre que ce que montrerait l'appareil réel branché sur les instruments en
  service ; il fait lui-même les calculs de l'appareil réel (moyennes, CPA et TCPA, totalisateurs, historique du
  fond, trace), jamais sur la vérité. Instrument retiré par l'instructeur ou afficheur éteint : écran noir.
- **Interrupteur** : celui de l'afficheur de l'instrument (message `afficheur`, partagé avec l'onglet OpenBridge de même
  instrument : ce sont deux aspects d'un même afficheur) pour le FA-170 (`ais`), le FE-700 (`sondeur`), le DS-80
  (`loch`) et le GP-170 (`gps`) ; interrupteur local (réglage de la fenêtre) pour le RD-50 ; aucun pour le NAVIPILOT,
  l'automate et le tableau des feux (pas de touche marche dans leur description).
- **Intégration** : chaque appareil est un onglet (rôle de fenêtre), regroupable ; rôle `mosaique` : les onglets côte à
  côte, sans barre (pupitre). Configurateur et écran d'accueil les proposent à côté des instruments OpenBridge ; le
  conning complet n'en a pas (configurations enregistrées d'ETDEL inchangées). Exemple :
  `bibliotheque/cabines/exemple_pupitre_appareils.toml` (vue 3D ; pupitre de conduite `navipilot,rd50,fe700,ds80` ;
  pupitre de navigation `gp170,fa170,zoellner,nl95` ; tablette de conduite à plat). Phileas Instruments (et l'APK
  Android) les embarque ; Phileas Vue non.

## 2. Par appareil : reproduit, simplifié, non simulé

### 2.1 AIS Furuno FA-170 (`fa170`)
- **Reproduit** : moniteur à écran couleur et sept touches (BRILL, DISP, MENU/ESC — appui long : alertes —, NAV STATUS,
  ENT/ACK, croix, POWER) ; barre d'état (indicateur de vie, CLASS A, TX/RX, alerte, MMSI propre) ; bandeau de guidage ;
  boucle DISP : traceur nord en haut (portées 0,125 à 24 milles, triangles orientés, cible choisie encadrée, fiche
  rapide ; bord rouge et cibles non dangereuses masquées tant qu'il y a un danger), liste des cibles (triée par
  distance), liste des cibles dangereuses (CPA, TCPA, âge), propre navire (capteurs, voyage, identité, dimensions),
  alertes ; fiche d'une cible (étiquettes DANGER et LOST) ; écrans en anglais comme l'appareil réel (termes de la
  notice, point décimal ; question 205), comme ceux du GP-170 ; NAV STATUS (statuts 0 à 8, 11, 12, 15) ; menu des
  données de voyage (destination à la croix dans la table AIS, ETA, tirant, personnes) **envoyées au serveur** ;
  réglages de l'utilisateur (alerte de collision, seuils CPA et TCPA ; côté cabine).
- **Calculs de l'appareil** (sur les seuls messages reçus) : plan local équirectangulaire (x = Δλ·cos φ₀·60,
  y = Δφ·60, milles) ; p position relative, v = v_cible − v_propre (nœuds, depuis SOG et COG reçus) ;
  TCPA = −p·v/|v|², CPA = |p + v·TCPA| ; mouvement relatif nul : CPA = distance, TCPA indéfini ; TCPA négatif : tirets.
  Alertes : `ais:cpa` (CPA ≤ seuil et 0 ≤ TCPA ≤ seuil), `ais:perdue` (cible qui était dangereuse, plus reçue : 7 min
  au mouillage ou amarrée à 3 nœuds au plus, 50 s jusqu'à 14 nœuds, 30 s jusqu'à 23, 10 s au-delà ; effacée à 7 min ;
  notice § 1.8), `ais:statut` (statut au mouillage ou amarré à plus de 3 nœuds reçus).
- **Simplifié** : liste toujours triée par distance ; alerte de perte limitée aux cibles qui avaient été dangereuses ;
  positions non extrapolées entre deux messages (l'âge est affiché).
- **Non simulé (absent)** : messages adressés et diffusés, SART / MOB / EPIRB, canaux régionaux, longue portée,
  diagnostics, INLAND, onglet « qualité », menus d'installation et de service.
- **ESTIME** : proportions ; seuils par défaut 1,0 mille et 12 min, pas des seuils ; fenêtre BRILL 4 s ; 3 nœuds de
  l'alerte de statut.

### 2.2 Sondeur Furuno FE-700 (`fe700`)
- **Reproduit** : écran couleur ; sélecteur de mode rotatif (NAV, DBS, HISTORY, OS DATA, MENU) ; molettes RANGE et GAIN
  (0 à 10 par 0,5) ; touches BRILL, DIM, AUTO, COLOR, DRAFT (0 à 30 m au dixième), MUTE ALARM, + / −, POWER ; écho
  dessiné de l'historique local de la profondeur mesurée (transducteur avant ou arrière), ligne d'émission, échelle,
  ligne d'alarme, grand chiffre et mention BELOW TRANSDUCER / BELOW SURFACE, tendance du fond ; AUTO (portée et gain) ;
  alarmes `sondeur:seuil` (20 m par défaut, notice) et `sondeur:fond_perdu`, SHALLOW DEPTH ALARM et BOTTOM LOST ;
  MUTE ALARM acquitte (sinon règle le seuil).
- **Simplifié** : neuf palettes ramenées à quatre ; le gain ne change que le dessin de l'écho (pas d'acoustique).
- **Non simulé** : 50/200 kHz, strata, LOGBOOK, bruit et interférences, avance d'image, chute de tension, menu
  système, FE-720, AU-12, sorties IEC.
- **ESTIME** : proportions ; portées de 5 à 640 m ; seuil AUTO à 85 % ; échantillonnage de l'écho (0,5 s, 2 min à
  l'écran) et de l'historique (10 s) ; tendance sur 30 s (flèche au-delà de 0,5 m/min) ; palettes.

### 2.3 Afficheur à distance Furuno RD-50 (`rd50`)
- **Reproduit** : écran 4:3 en boîtier DIN ; touches PWR, DISP, MENU/ESC, ENT, DAY/NT, BRILL ▲▼, croix ; jusqu'à cinq
  écrans de une à quatre zones, numériques ou graphiques : vent (vrai T : `vrai_direction` ; théorique : `vrai_angle`,
  `vrai_vitesse` ; relatif : apparent ; 360° ou 180° bâbord/tribord ; moyenne vectorielle glissante calculée par
  l'appareil ; kn ou m/s), cap (gyro), barre réelle (RSA) et ordre de barre publié, ROT, vitesses (STW du loch, SOG
  du GPS), fond (sondeur avant), position et heure (GPS) ; plusieurs exemplaires, chacun réglé sur une grandeur.
- **Non simulé** : guirlande, télécommande, arbre et moteur, température de l'eau, distance du trajet, point de
  passage, graphes temporels, mode simulation, menus d'installation.
- **ESTIME** : proportions ; écrans par défaut ; moyennes proposées (0, 5, 10, 30, 60 s) ; échelles des graphiques.

### 2.4 Loch Doppler Furuno DS-80 (`ds80`)
- **Reproduit** : petit afficheur monochrome ; vitesse longitudinale sur l'eau (u_eau) en chiffres à sept segments,
  flèche avant/arrière, « kn » ; DISP : vitesse seule ou avec distances totale et du voyage (totalisateur de
  l'afficheur, intégrale de la vitesse mesurée) ; menu : moyenne 15, 30, 45 ou 60 s (notice), remise à zéro du
  voyage ; erreur de vitesse : valeur figée, « kn » clignotant, « **.* » après 30 s (notice) ; DIM, ★ (luminosité),
  POWER.
- **Non simulé** : source Doppler/GPS, profondeur de suivi, décalage d'étalonnage, mode simulation, sorties IEC.
- **ESTIME** : proportions (144 × 96 mm).

### 2.5 GPS Furuno GP-170 (`gp170`)
- **Reproduit** : clavier à fonctions (1 DISPLAY, 4 MOB à appui long, 5 MARK, 6 PLOT, 7 ZOOM IN, 8 CENTER, 9 ZOOM OUT,
  0 CURSOR, ACK, ENT, NU/CU, LIST, MENU/ESC, croix, BRILL, POWER) ; données de navigation (position, SOG, COG, date et
  heure UTC ou locale, MOB) ; traceur de la trace mémorisée par l'appareil (nord ou route en haut, neuf échelles,
  marques, MOB avec distance et relèvement, curseur) ; liste des marques ; menu (intervalle de trace, effacements,
  décalage horaire) ; GPS / DGPS d'après la qualité reçue ; perte de position : tirets et cadre clignotant jusqu'à ACK
  (alerte locale à l'appareil).
- **Non simulé** : satellites, SBAS, points de passage et routes (touches 2 et 3 sans effet), autoroute, alarmes
  d'arrivée, d'écart de route et d'ancre.
- **ESTIME** : BRILL court/long ; échelles ; intervalles de trace ; 2 000 points ; 50 marques ; proportions.

### 2.6 Pilote Sperry Marine NAVIPILOT 4000 (`navipilot`)
- **Reproduit** : CDU (287,8 × 143,8 mm, notice) : zone MODE (AUTO, HAND), ACTIVE en vidéo inverse si la fenêtre a la
  commande, HDG GYRO/MAG et cap de la source (« **** » s'il manque), SET HEADING, PRESET HEADING, méthode de virage
  (RUD LIM avec RATE en °/min ou RADIUS en milles), ALARM (vidéo inverse clignotante puis fixe une fois acquittée) et
  OFF HDG, ligne du bas au choix (ordre de barre, barre réelle, ROT), quatre touches programmables et leurs menus
  (PARAMETER : RUDDER, C-RUDDER, RUD LIM, OFF HDG ; TURN : RATE ou RADIUS — offert seulement avec le loch en service ;
  HDG SOURCE ; DISPLAY), touches MODE, MENU, PRESET + ACCEPT, 1/10°, TAKE OVER (prise de commande), luminosité ▲▼,
  bouton rotatif du cap (1° ou 0,1° par cran) ; à côté, le sélecteur de barre HAND ↔ AUTO (modes manuel et cap du
  serveur). Réglages envoyés au serveur seulement par la fenêtre aux commandes, exercice en cours.
- **Côté serveur** (`pytheas/serveur/pilote.py`) : **méthode de virage au rayon** (RADIUS) ajoutée : taux visé =
  |u| / rayon, borné à [1, 300] °/min, même générateur de consigne (accélération taux/(2·T)) ; méthode « taux »
  inchangée au bit près ; un état sans champ `methode` est lu « taux » (rejeu des sessions antérieures) ; essai lent :
  E-Flexer, 90° au rayon de 0,5 mille, taux mesuré à 10 % de u/R au milieu du virage, dépassement < 2°. Gain (RUDDER),
  contre-barre (COUNTER RUDDER), limite de barre (RUD LIM) et écart d'alarme (OFF HDG) existaient.
- **Simplifié** : pas de touche jour/nuit propre (▲▼ passe à la palette suivante au bout de l'échelle) ; ACK prend la
  quatrième touche programmable tant que l'alarme n'est pas acquittée ; MODE n'offre que AUTO.
- **Non simulé** : WPT CTRL, NAV CTRL, NFU, FU/HELM, EXTERNAL, WEATHER et ADAPTIVE, déclinaison et vitesse manuelles,
  chargement, clé produit, NAVINET, CALL UP, deuxième compas, contraste, test d'affichage, mise en service.
- **ESTIME** : façade (CDU de la notice et sélecteur) ; pas du rayon 0,05 mille et du taux 5 °/min ; rayon par défaut
  0,5 mille, bornes 0,05 à 10 milles (protocole).

### 2.7 Automate de signaux sonores à la manière du Zöllner 10+SGA (`zoellner`)
- **Reproduit** : clavier à membrane carré (DIN 139 × 139, fiche) à symboles dessinés, voyants ; règle 34
  (présélection d'un, deux, trois sons brefs, cinq brefs pour le doute, puis déclenchement) ; règle 35 (a, b, c, e ; g :
  le seul signal facultatif bref-long-bref, la cloche n'étant pas simulée) ; AUTO marche/arrêt (signal aussitôt puis à
  l'intervalle affiché, 30 à 120 s ; minuteur de l'appareil) ; SOS en morse ; signal général d'alarme (7 brefs et 1
  long) ; sifflet tenu (début à l'appui, fin au relâchement) ; DIM et luminosité. Les signaux partent au serveur
  (message `signal`), relayés à toutes les cabines et entendus selon la distance ; le feu de manœuvre suit le sifflet.
- **Non simulé** : cloche et gong, lampe stand-by et lampe manuelle, boutons déportés, choix de deux sifflets, alarme
  d'abandon, alimentation.
- **ESTIME** : morse (point 1 s, trait 3 s, 1 s entre éléments, 3 s entre lettres) ; intervalle de 30 à 120 s par 10 s ;
  son prolongé de 5 s (règle 32 : 4 à 6 s) ; intervalles de 1 et 2 s (règles 34 et 35).

### 2.8 Tableau des feux à la manière du Glamox / Aqua Signal NL95 (`nl95`)
- **Préférence d'ETDEL (03/11/2026)** : feux et marques restent à l'onglet Feux du conning ; tableau retiré de `exemple_pupitre_appareils` en 0.22.0, code `nl95` gardé, inutilisé.
- **Reproduit** : écran tactile de 7 pouces ; maquette du navire vue de dessus, chaque feu décrit (`navires[].feux`) en
  icône à sa place, voyant vert allumé (état publié) ; appui : bascule du feu (message `feux`), clignotement tant que
  l'ordre n'est pas publié ; groupes d'allumage (combinaisons de l'onglet Feux : route, mouillage, NUC, RAM, CBD ou
  pêche, échoué) ; ALL OFF ; gradation.
- **Non simulé** : contrôle du courant des lampes, alarme de défaut, feu de réserve, double alimentation ; marques de
  jour (restent dans l'onglet Feux).

### 2.9 Répétiteur d'anémomètre Furuno RD-33 (`rd33`, 0.21.0) et façade du FA-170 refaite
- **Demande d'ETDEL (03/11/2026)** : « FA-170 Furuno pour AIS et anémo », puis deux photos (l'écran de vent de son
  bord, un RD-33, et le FA-170) : « ça ne ressemble pas ». Les deux appareils ont l'écran en haut et les touches
  dessous ; la première façade du FA-170 (touches à droite) était fausse.
- **RD-33 (reproduit d'après la photo ; brochure Furuno RD-33, essai Panbo 2011)** : boîtier (sans son étrier à
  molettes : choix d'ETDEL), écran large ; touches DISP, APP/TRUE, MENU ; BRILL (bleue : luminosité, appui long arrêt), START/CLEAR,
  ENT ; pavé rond. Écran 1 : cadran du vent relatif (0 en haut, 30 à 120 par bord, secteurs rouge et vert à 60°,
  silhouette, « App » / « True »), direction du vent vrai dessous, W SPD et W Angle à droite ; écran 2 : apparent et
  vrai en chiffres. Calculs du RD-50 (§ 2.3). Menu : échelle de l'angle, moyenne, unité.
- **Non simulé** : START/CLEAR (minuteur, distance du trajet) : touche présente, sans effet ; autres données du
  RD-33 (cap, vitesse, fond, graphes).
- **FA-170** : écran en haut, touches en deux rangées dessous (BRILL, DISP, MENU/ESC ; marche, NAV STATUS,
  ENT/ACK), grille du haut-parleur, pavé rond à droite ; barre d'état claire, bandeau des touches noir.
- **ESTIME** : proportions relevées sur les photos ; sans logo (question 221).

## 3. Protocole (ajouts compatibles, PROTOCOLE reste 1)
Rôles `APPAREILS` et `mosaique` (droits de l'organe commandé) ; message `ais` : `destination`, `tirant`, `eta`
(« MMJJhhmm »), `personnes`, contrôlés par le serveur (`lire_voyage_ais`), gardés dans le réglage « ais » de la cabine
(journalisé, redéposé au rejeu), publiés dans `instruments.navire.ais`, émis dans le message AIS 5 (réémis aussitôt à
leur changement) ; personnes à bord gardées et publiées, non émises (message 8 IMO 289 non simulé) ; message `pilote`
et `etat_pilote` : `methode`, `rayon` ; codes d'alarme `sondeur:fond_perdu`, `ais:cpa`, `ais:perdue`, `ais:statut`.
Trames d'exemple : `ais_voyage`, `pilote_methode_rayon`, `etat_pilote_rayon`, `instruments_voyage`,
`bonjour_appareils`, invalides `ais_tirant_chaine`, `pilote_rayon_chaine` ; « lu » des trames du pilote, de l'AIS et
des instruments complété des nouveaux champs. Côté poste : `nmea.gd` date chaque message AIS reçu (`recu_ms`,
`recu_statique_ms`) et lit l'ETA du message 5.

## 4. Essais
- Python : `tests/noyau/test_appareils_0200.py` (rôles et droits, données de voyage lues, contrôlées, réglées,
  journalisées, publiées, message 5 réémis, serveur en service ; méthode de virage bornée, publiée, état ancien au bit
  près ; configuration d'exemple) ; `tests/validation/test_pilote_0200.py` (virage au rayon, lent).
- GDScript (GUT) : `test_conning_appareils_0200.gd` (onglets, mosaïque, Callables, données transmises, alarme au
  buzzer et acquittée, écran noir, configurateur, protocole, NMEA) ; `test_appareils_fa170_gp170_0200.gd`,
  `test_appareils_navipilot_fe700_0200.gd`, `test_appareils_rd50_zoellner_nl95_0200.gd`.
- Captures (`captures/0.20.0/`) : chaque appareil de jour, de crépuscule et de nuit, un menu ouvert, une alarme pour
  ceux qui en ont ; pupitres d'exemple de jour et de nuit ; fenêtre à onglets d'appareils
  (`phileas/tests/capture_appareils_0200.gd`, `capture_pupitre_0200.gd`).

## 5. Non vérifié
Sur l'APK Android et au doigt (cibles mesurées en essai seulement) ; dans une cabine réelle sur plusieurs PC ; le son
de l'automate dans une vraie session (les messages `signal` partent et sont relayés, essai réseau) ; le rayon de
giration du pilote sur le KVLCC2 et le ferry de 100 m (essayé sur l'E-Flexer seul).

## Références

### Documents utilisés
- `docs/recherches/appareils_reels_references.md` (notices et pages lues le 02/11/2026, résumé) : Furuno, *FA-170
  Operator's Manual* (OME-44900-G, 2021), *FE-700 Operator's Manual* (OME-23660-U2, 2015), *RD-50 Operator's Manual*
  (OME-44530-D6, 2021), *DS-80 Operator's Manual* (OME-72470-R, 2020), *GP-170 Operator's Guide* (OSE-44820-C) ; Sperry
  Marine (Northrop Grumman), *NAVIPILOT 4000 Heading Control System, Installation and Operation Manual* (5001916 Rev B,
  2010) ; ZÖLLNER Signal GmbH, fiches *Signal Automaton 10+SGA* et *6+S* ; Glamox / Aqua Signal, fiche *NL95 Navigation
  Light Control*.
- UIT, Recommandation ITU-R M.1371-5 (2014) : messages 1 et 5, cadences, table des caractères à 6 bits.
- OMI, RIPAM 1972, règles 32 à 35 (signaux sonores), annexe IV (signaux de détresse).
- `docs/recherches/j9a_pilote.md`, `j9a_capteurs_nmea.md`, `j7b_feux_pilote.md`, `j9b_cabine_dessinee.md`.

### Documents utiles
- IEC 62288 (présentation des données de navigation) ; ISO 11674 (régulateurs de cap) ; ISO 9875 (sondeurs) ; OMI
  MSC.74(69) annexes 3 et 4 ; OMI A.1021(26) (alertes) ; IEC 62923 (gestion des alertes de passerelle).
