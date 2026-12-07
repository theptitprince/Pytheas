<!-- ETDEL © 2026 — note de recherche : appareils de passerelle réels à reproduire (jalon J11b) -->
# Appareils réels à reproduire pour J11b : notices publiques et interfaces (recherche du 02/11/2026)

Demande d'ETDEL du 02/11/2026 : reproduire l'aspect et les menus (simplifiés) d'appareils de passerelle réels, tactiles et
compatibles Android : **Furuno** (AIS, sondeur, anémomètre), **Sperry Marine NaviPilot 4000** (pilote automatique),
**Zöllner** (signaux sonores, panneau de feux), et d'autres références Furuno / Sperry Marine.

**Recherche seulement : rien n'a été téléchargé dans le dépôt, rien n'a été installé.** Les notices ont été lues dans un
dossier temporaire hors dépôt, pour en tirer ce résumé. Aucun passage n'est recopié (les notices portent « ne pas copier
sans l'accord du constructeur ») : tout est résumé et cité par chapitre ou par page.

## 0. Cadre de lecture

1. **Lien de la notice** : pour chaque appareil, le lien indiqué a été ouvert le 02/11/2026. Quand l'hébergeur est un
   distributeur et pas le constructeur, c'est écrit. Les copies Scribd / pdfcoffee de notices propriétaires (hébergement
   non autorisé) n'ont **pas** été exploitées, par prudence.
2. **Essentiel / accessoire** : *essentiel* = ce qu'un officier de quart regarde ou manipule en passerelle ; *accessoire* =
   installation, maintenance, réglages de mise en service (menus « service » protégés), à ne pas reproduire.
3. **Marques et protections** : voir § 8 (liste à garder). La règle des noms réels est allégée pour l'usage privé (dépôt
   privé, cercle proche) ; la liste sert à revoir la question si Pytheas sort du cercle privé.
4. **Pas d'homologation simulée** : ne jamais reproduire les marquages d'homologation (BSH, Wheelmark, CE, DNV, numéros
   d'agrément) sur un appareil simulé : ce serait afficher une certification que l'appareil simulé n'a pas.
5. **Principe Pytheas** (mémoire du projet) : le serveur est le monde réel en direct ; chaque appareil lit les données du
   serveur (phrases NMEA 0183 d'abord) et n'a pas de prédicteur propre. Les appareils ci-dessous sont donc des **afficheurs
   et des pupitres** : les calculs (CPA/TCPA, moyennes, alarmes) sont ceux de l'appareil réel, mais appliqués aux données du
   serveur.

## 1. Furuno FA-170 : transpondeur AIS de classe A

- **Notice** : *FA-170 Operator's Manual*, OME-44900-G (11/10/2021), 6 927 lignes de texte, hébergée par Furuno
  (base d'aide Furuno USA) :
  <https://static.helpjuice.com/helpjuice_production/uploads/upload/image/9727/direct/1635934928808-OME44900G_FA170.pdf>
  Copie de confort : <https://www.manualslib.com/manual/1357046/Furuno-Fa-170.html>.
  **FA-180** : aucune notice d'utilisation retrouvée (référence OME à vérifier) ; on prend le FA-170, même famille, même
  logique d'écran. Notice d'installation séparée : IME-44900.
- **Matériel** : un boîtier **moniteur** (écran couleur TFT, clavier à 7 touches) + un **transpondeur** (VHF, GNSS interne)
  qui parlent entre eux. Le moniteur est ce qu'on reproduit.
- **Touches** (§ 1.1) : `BRILL` (fenêtre de luminosité, bascule jour/nuit avec `DISP`), `DISP` (fait défiler les écrans),
  `MENU/ESC` (appui court : menu ou retour ; appui long : écran des alertes), `Power` (appui court : marche ; long :
  arrêt), `NAV STATUS` (état de navigation), `ENT/ACK` (valide et acquitte les alertes), **croix directionnelle** (curseur ;
  sur le traceur : portée ; sur la liste : pages ; sur l'écran propre-navire : onglets).
- **Écran** (§ 1.4) : trois zones : barre d'état en haut (rotation = appareil vivant, mode Class A / SOLAS / INLAND, RX/TX,
  puissance haute/basse, message non lu, position d'antenne non réglée, MMSI propre), zone centrale (écran ou menu courant),
  **bandeau de guidage** en bas (rappel des touches utiles). Une mini-carte indique où on se trouve dans la boucle des écrans.
- **Boucle des écrans** (`DISP`) : **traceur** (nord en haut ; portées 0,125 / 0,25 / 0,5 / 0,75 / 1,5 / 3 / 6 / 12 / 24 NM ;
  cibles en triangles creux, cible sélectionnée entourée d'un cadre, fiche rapide à droite : MMSI, nom, position, cap, SOG,
  COG, distance, relèvement, CPA/TCPA) → **liste des cibles** (jusqu'à 2 048 cibles, tri par distance toutes les 5 s après
  30 s sans touche ; colonnes nom / MMSI / type, distance, relèvement, âge) → **liste des cibles dangereuses** (CPA, TCPA,
  âge ; le traceur se borde de rouge et masque les cibles non dangereuses) → **informations propre navire** (4 onglets :
  capteurs, voyage, identité, dimensions) → **alertes** (liste et journal).
- **Fiche d'une cible** (§ 1.8.4) : 5 onglets *Sensor* (position, ROT, SOG, COG, cap, CPA, TCPA), *Voyage* (état de nav,
  destination, ETA), *Identity* (indicatif, IMO, type), *Scale* (dimensions, antenne), *Quality*. Étiquettes `DANGER` et `LOST`.
  Cible perdue après 7 min (mouillage), 50 s (0-14 nœuds), 30 s (14-23), 10 s (> 23) ; effacée de l'écran à 7 min.
- **Menu** (touche `MENU`) : `MSG`, `STATUS`, `USER SET` (bip, décalage horaire, tri auto, test SART, mode silencieux,
  réglage longue portée, **notification**, activation), `INITIAL SET`, `CH INFO` (canaux régionaux), `DIAGNOSTICS`,
  `SERVICE` (réservé à l'installateur).
- **Données de voyage à saisir** (§ 1.6) : état de navigation (0 à 15 : en route au moteur, au mouillage, non maître de sa
  manœuvre, capacité de manœuvre restreinte, handicapé par son tirant d'eau, amarré, échoué, en pêche, à la voile, remorquage,
  etc.), destination (20 caractères, liste de 20 destinations avec couper/copier/coller), ETA en UTC, type de navire
  (codes 0 à 255), nombre de personnes (0 à 8 191), tirant d'eau (0 à 25,5 m), dimensions (cas du pousseur / remorquage).
- **Alarmes et notifications** (§ 1.7, annexe 2) : avertisseur sonore et dispositifs de localisation (SART, MOB, EPIRB) ;
  messages adressés / diffusés (fenêtre, fenêtre + bip) ; **détection de collision par seuils de CPA et de TCPA** (exemple
  de réglage 6,0 NM et 60 min). Alertes de l'annexe 2, toutes de priorité « avertissement » : ROS d'antenne, panne de
  récepteurs 1/2/70, synchronisation UTC, **liaison moniteur–transpondeur perdue**, écart de position GNSS interne/externe
  (> 100 m), état de navigation incohérent avec la vitesse, écart entre cap et route (> 45° plus de 5 min à plus de 5 nœuds),
  dispositif de localisation actif, capteur de position perdu, SOG / COG / cap / ROT absents ou invalides.
- **Cadence d'émission** (§ 1.2) : données statiques à la mise en route puis toutes les 6 min ; dynamiques de 2 s à 3 min
  selon vitesse et giration (10 s au mouillage ; 3 1/3 s de 0 à 14 nœuds, 6 s si l'on tourne ; 2 s au-dessus de 14 nœuds).
- **Essentiel pour un officier** : traceur et portées, liste des cibles, liste dangereuse, fiche de cible, état de navigation
  et destination/ETA (à régler à chaque voyage), alerte de collision, message reçu, état de navigation incohérent, panne de
  capteur (perte de cap, de SOG), jour/nuit. **Accessoire** : canaux régionaux, mode longue portée, diagnostics, prise pilote
  (FA-1703), mode INLAND (chapitre 2, fluvial), messages ETA/RTA/EMMA, menus service.
- **Pour Pytheas** : les cibles AIS viennent du serveur (navires PNJ, J10) ; le propre navire émet ses données depuis le
  serveur. Le CPA/TCPA et la liste des cibles se calculent côté poste (règle 2). Fichier de phrases : VDM/VDO déjà prévus
  (`j9a_capteurs_nmea.md`).

## 2. Furuno FE-700 / FE-800 : sondeur de navigation

- **Notice** : *FE-700 Operator's Manual*, OME-23660-U2 (27/10/2015), hébergée par Furuno :
  <https://static.helpjuice.com/helpjuice_production/uploads/upload/image/9727/direct/1635860824431-OME23660U2_FE700.pdf>
  **FE-800** : la notice d'**installation** (IME-23840-J) est sur le même serveur
  (<https://static.helpjuice.com/helpjuice_production/uploads/upload/image/9727/direct/1628254857252-IME23840J_FE800.pdf>) ;
  la notice d'**utilisation** du FE-800 n'a été trouvée que chez ManualsLib
  (<https://www.manualslib.com/manual/887229/Furuno-Fe-800.html>, non relue). On prend le **FE-700** comme référence
  d'interface (écran couleur 6,5 pouces, 50 et 200 kHz, conforme MSC.74(69) annexe 4 et ISO 9875).
- **Matériel** : afficheur FE-701, boîte de distribution FE-702, transducteur(s) 50 kHz et/ou 200 kHz ; options : afficheur
  numérique FE-720, boîtier de raccordement de deux fréquences MB-1200, unité d'alarme AU-12.
- **Commandes** (§ 1.1, en façade, **mélange de commandes rotatives et de touches**) : sélecteur de **mode** (NAV, DBS,
  HISTORY, LOGBOOK, OS DATA, HELP, MENU), commande de **portée** (`RANGE`), commande de **gain** (`GAIN`, 0,0 à 10,0 par pas
  de 0,5), touches `POWER`, `BRILL` (ton et luminosité, fenêtre qui se ferme au bout de 10 s), `DIM` (éclairage de façade),
  `AUTO`, `COLOR`, `DRAFT`, `MUTE ALARM`, `+` / `-`.
- **Modes d'affichage** (§ 1.6) :
  - **NAV** : profondeur sous le transducteur (le texte « BELOW TRANSDUCER » est affiché ; « BELOW KEEL » si le transducteur
    est réglé sous la quille) ; réglage conseillé pour l'usage courant ;
  - **DBS** (depth below surface) : demande le tirant d'eau (touche `DRAFT`, 0 à 30 m par pas de 0,1) ; avertissement
    « ce n'est pas une marge sous quille » ;
  - **HISTORY** : défilement du contour sur 24 h, et à droite « strata » (couches colorées selon la réverbération) des
    5 dernières minutes ;
  - **LOGBOOK** : échantillonnage 5 s, 1 min ou 2 min ; **OS DATA** : données du navire propre (position, route, vitesse,
    heure) répétées depuis les capteurs externes ; **HELP** ; **MENU** (bruit, interférences, avance d'image, tendance,
    intervalle, choix du transducteur).
- **Affichage** : fond sombre (ambre par défaut), échelle de profondeur à droite, ligne d'alarme de profondeur, mode, portée,
  gain, indicateur de transducteur et de fréquence, profondeur en grand chiffre en bas à gauche, **indicateur de tendance**
  (pente du fond) en haut à gauche ; 9 palettes de couleurs (monochrome 8 intensités, fonds bleu / noir / blanc avec fond
  marin rouge ou jaune, strata en 7 couleurs).
- **Fonction automatique** (touche `AUTO`, § 1.9) : le sondeur règle seul portée, gain et fouillis pour garder le fond dans la
  moitié basse de l'écran (saut d'une échelle plus court quand l'écho atteint la mi-hauteur) ; toute action manuelle sur
  portée ou gain annule l'automatique.
- **Alarmes** (§ 1.11, annexe) : **alarme de petits fonds** (20 m par défaut en NAV ; `MUTE ALARM` pour régler la valeur ; le
  message « SHALLOW DEPTH ALARM » apparaît et la touche coupe le son), **fond perdu** (« BOTTOM LOST »), perte de la
  position GPS (« EPFS »), chute de tension ; le numéro d'alarme 001 est « fond perdu ». Le menu système (réservé à
  l'installateur) règle l'unité (m, ft, fa), la vitesse (kt, MPH, km/h), les alarmes et le son.
- **Interface numérique** (chap. 8, IEC 61162-1 édition 4) : phrases de profondeur (DPT, DBT, DBK, DBS) en sortie.
- **Essentiel** : profondeur lisible de loin, échelle, mode NAV / DBS (et la mention de la référence), alarme de petits
  fonds et son acquittement, fond perdu, jour/nuit. **Accessoire** : HISTORY / LOGBOOK (mais utile pour une démonstration
  de l'écran), menu système, double fréquence.
- **Pour Pytheas** : le serveur connaît la profondeur sous quille (J5, 0151_propulseurs_sondeur.md) ; le sondeur « écho »
  est un simple tracé de l'historique de la profondeur (pas de simulation acoustique). La notice décrit « qualité du
  fond » (strata) : on peut l'ignorer.

## 3. Furuno RD-50 / RD-33 : afficheurs à distance (vent, cap, vitesse, barre, profondeur)

Furuno ne vend pas de « seul anémomètre » en passerelle : le **vent s'affiche sur un afficheur à distance** alimenté en
NMEA 0183 (MWV pour le vent). La notice du RD-50 décrit tous ces affichages.
- **Notice** : *RD-50 Operator's Manual*, OME-44530-D6 (31/08/2021), hébergée par Furuno :
  <https://static.helpjuice.com/helpjuice_production/uploads/upload/image/9727/direct/1637069769289-OME44530D6_RD50.pdf>
  Plus ancien, plus simple : *RD-33 Operator's Manual* (96 pages) :
  <https://www.manualslib.com/manual/1234710/Furuno-Rd-33.html> (distributeur ; copie sur psicompany.com).
  La série **FI-50** (capteurs et afficheurs NMEA 2000, boîte FI-5002) existe chez Furuno ; sa notice n'a pas été lue.
- **Matériel** : écran couleur 8,4 pouces, format DIN, soleil direct ; jusqu'à **10 RD-50 en guirlande** (un principal,
  les autres secondaires) ; télécommande RD-501 et variateur RD-502 en option.
- **Touches** : `PWR`, `DISP` (écran suivant), `MENU/ESC`, `ENT`, `DAY/NT` (jour : texte noir sur fond blanc ; nuit : l'inverse),
  `BRILL` ▲▼ (0 à 9), croix directionnelle. Jusqu'à **5 écrans de données** (3 par défaut) ; chacun peut être divisé en 2, 3 ou
  4 zones ; mode **numérique**, **graphique** ou **graphe temporel**.
- **Écrans par défaut** : horloge (graphique), cap (graphique), 4 zones numériques (cap, route fond, distance totale,
  température de l'eau), 2 zones (position, point de passage), 3 zones (profondeur, direction du vent, vitesse du vent),
  graphe de température d'eau.
- **Affichages disponibles** (chap. 2) : vitesse (axes cap/vitesse à 2 ou 3 axes), **cap / route**, **taux de giration
  (ROT)**, **angle de barre** et **ordre de barre**, arbre / moteur, profondeur (graphique), température de l'eau, vent,
  heure, distance du trajet.
- **Vent** (§ 2.3 et 2.13) : trois référentiels au choix : **vrai** (repère nord, étiquette `T`), **théorique** (angle relatif à
  l'étrave, vitesse comme si le navire était à l'arrêt : 360° ou 180°) et **relatif / apparent** (angle et vitesse relatifs au
  navire en marche : 360° ou 180°) ; indication du côté bâbord / tribord en bas ; **moyenne du vent** réglable
  (menu système) pour lisser les rafales ; unités (m/s, kn…) au menu.
- **Mode simulation** (§ 3.6) : l'appareil possède un mode qui simule les données ; c'est exactement l'usage pour Pytheas.
- **Essentiel** : écran vent (référentiel clairement affiché, vitesse, moyenne), cap, vitesse, barre, ROT, jour/nuit,
  luminosité. **Accessoire** : daisy-chain, régler l'échelle des graphes, menus d'installation, distance du trajet.
- **Pour Pytheas** : un seul module « afficheur à distance » à écrans configurables par l'utilisateur (comme le RD-50) couvre
  l'anémomètre, le répétiteur de cap, l'indicateur d'angle de barre, le ROT, la vitesse. Le serveur fournit vent vrai (zones
  d'environnement) ; le vent apparent se calcule avec le cap et la vitesse du navire (côté poste).

## 4. Sperry Marine NAVIPILOT 4000 : pilote automatique (régulateur de cap)

- **Notice** : *NAVIPILOT 4000 / 4000 TRACK / 4000 HSC / 4000 TRACK HSC Heading Control System, Installation and Operation
  Manual*, réf. 5001916 Rev B (24/05/2010), © Northrop Grumman Systems Corporation (Sperry Marine), 9 306 lignes de texte.
  Hébergée par un **distributeur** (Lemar, Singapour), pas par le constructeur :
  <https://lemarsg.com/wp-content/uploads/2025/01/NAVIPILOT_4000-Installation_and_Operation_Manual.pdf>
  Même document annoncé par un autre distributeur : <https://www.marinsat.com/en/product/navipilot-4000>.
  Brochure officielle de Sperry Marine : <https://sperrymarine.com/media/ivabd03y/sperrymarine_navipilot-4000_brochure.pdf>.
  Successeur : NAVIPILOT 4500n (brochure :
  <https://extranet.sperrymarine.com/system/files/downloads/8697509d-79b4-44cb-82a1-a4e5653647ee/SperryMarine_NAVIPILOT%204500n_Brochure_Af3_DIGITAL.pdf>).
  Le manuel est « propriétaire » : ne pas le redistribuer ; il n'est pas dans le dépôt.
- **Matériel** : **CDU** (Control and Display Unit : 287,8 × 143,8 × 44 mm, écran LCD graphique rétro-éclairé, clavier à
  membrane éclairé, **bouton rotatif de cap ordonné**), **SCU** (Steering Control Unit : microcalculateur et interfaces vers
  l'appareil à gouverner), bus **NAVINET 4000** (CAN 250 kbit/s, jusqu'à 30 appareils), **clé produit** (licence) sur chaque
  CDU. Plusieurs CDU possibles (passerelle et ailes).
- **Variantes** : **4000** (ISO 11674, tenue de cap), **4000 TRACK** (suivi de route selon IEC 62065, relié au Sperry
  VisionMaster FT / ECDIS), **4000 HSC** (engins rapides, ISO 16329), **4000 TRACK HSC**.
- **Modes** (§ 2.2 et 2.7, zone « MODE » de l'écran) :
  - `AUTO` : le pilote tient le **cap ordonné** (*set heading*) avec un minimum de mouvements de barre ;
  - `WAYPOINT CONTROL` (touche programmable `WPT CTRL`) : il suit un cap calculé à partir des points de passage et de l'écart
    de route (XTE) reçus d'un GPS / traceur (phrases APB ou HSC/XTE) ;
  - `NAV CONTROL` (`NAV CTRL`, variante TRACK) : il exécute les caps envoyés par le VisionMaster FT ;
  - `NFU` ou `STANDBY` : une commande de barre sans asservissement (barre franche, timonerie secours) prend la main ; `FU`
    ou `HELM` : la barre à roue prend la main ; mode `EXTERNAL` : un système extérieur (positionnement dynamique) commande.
  Ces trois derniers modes ne se choisissent **pas** sur le CDU, mais par un sélecteur mécanique (MMS) ou un SMS.
- **Écran du CDU** (tableau 2-1) : zone MODE (mode, `ACTIVE` en vidéo inverse si ce CDU a la main, `OVERRIDE` clignotant si
  la main est forcée), **source de cap** (`HDG SELECT`), **cap mesuré** (« **** » si perdu), **cap ordonné** (`SET HEADING`),
  cap **pré-affiché** (`PRESET HEADING`), **méthode de virage** (`RUD LIM` limite de barre en degrés, `RATE` taux en °/min,
  `RADIUS` rayon en milles : le rayon n'est offert qu'avec un loch comme source de vitesse), **météo** (`WEATHER` 1 à 7, du
  gain fort pour mer calme au gain faible pour mer forte, ou `ADAPTIVE`), déclinaison magnétique, vitesse manuelle,
  quatre **touches programmables** sous l'écran (menu contextuel) et un indicateur `ALARM` (avec `OFF HDG` pour un écart de
  cap). Une ligne en bas peut afficher au choix : ordre de barre, barre réelle, taux de giration, écart de route, réglage
  (menu `DISPLAY OPTIONS`).
- **Touches** : `MODE`, `MENU` (fait défiler les menus de touches programmables), `PRESET` + `ACCEPT` (cap pré-affiché, validé
  par `ACCEPT`), `1/10°` (passe le bouton rotatif en dixièmes de degré), `TAKE OVER` (prise de contrôle), luminosité ▲▼,
  contraste (appui combiné), test d'affichage (appui combiné, buzzer). **Bouton rotatif** : un cran = 1° (sens horaire =
  augmente) ; `PRESET` puis tourner puis `ACCEPT` évite d'envoyer une barre immédiate.
- **Transfert de main** (§ 2.5) : trois méthodes de configuration : `NONE` (le sélecteur mécanique décide, `TAKE OVER` sans
  effet), `CALL UP`, `TAKEOVER` (le poste qui a la main « offre », l'autre prend avec `TAKE OVER`). **Forçage** (§ 2.6) :
  par contact extérieur, par mini-barre à rappel, ou par la barre principale ; l'écran affiche `OVERRIDE` en clignotant et
  la touche `PRESET` est désactivée.
- **Alarmes** (§ 2.20, chapitre 5, tableau 5-1) : avertisseur piézo dans le CDU + contacts secs d'alarme ; `ALARM` clignote en
  vidéo inverse puis reste fixe une fois acquitté ; **alarme d'écart de cap** (limite choisie par l'opérateur ; relevée
  temporairement pendant un changement de cap, avec une mise en garde de sécurité) ; **différence de cap entre les deux
  compas** (limite réglable) ; perte du cap, perte de la clé produit (alarme 196, discordance 197-198), perte du bus,
  perte de la vitesse. Liste des alarmes accessible par `MENU`.
- **Réglages de l'opérateur** : limite de barre / taux / rayon (§ 2.14), source de vitesse (loch, GPS, manuelle ; § 2.15),
  limite d'écart de cap, chargement (lège / chargé), option d'affichage. **Auto-réglage adaptatif** (« self-tuning ») : le
  pilote ajuste seul gain de barre et contre-barre selon l'état de charge et la mer ; l'opérateur peut aussi fixer la météo
  à la main (1 à 7). Les menus de **mise en service** (annexe A, réglages SCU, calibration du compas à vanne de flux,
  longueur de bus, relais) sont **accessoires**.
- **Essentiel pour un officier** : savoir qui a la main (`ACTIVE`, `OVERRIDE`, `TAKE OVER`), le mode, le cap mesuré et le cap
  ordonné, la méthode de virage (limite de barre / taux / rayon) et sa valeur, la météo, le cap pré-affiché, l'alarme d'écart
  de cap, le passage en mode manuel d'urgence (le manuel dit : « en cas de panne, utiliser la commande manuelle »), la
  luminosité jour/nuit. **Accessoire** : clé produit, bus, réglages de service, entrées d'une barre de secours, relais.
- **Pour Pytheas** : se combine avec `j9a_pilote.md` (modèle de pilote déjà étudié). Le CDU est le plus riche en états ; une
  version simplifiée (AUTO / WAYPOINT, méthode de virage, météo, préréglage / acceptation, `TAKE OVER`) suffit. Les modes `NFU`
  / `FU` correspondent aux postes de barre du navire (volant, barre franche) du simulateur.

### 4.1 Panneau de commande de barre et appareils Sperry associés
- **NAVIGUIDE 4000** : panneau de barre « manuelle assistée » associé au NAVIPILOT (CAN, IEC 61162-3). Notice :
  <https://manuals.online/northrop-grumman/marine-equipment/naviguide-4000/manual/203h7> (copie, non relue ; 2004). La
  brochure : <https://extranet.sperrymarine.com/system/files/downloads/72dc8abb-03c6-fa84-c9ef-b94322186a90/NAVIGUIDE%204000%20brochure%20web%200824.pdf>.
- **Indicateur d'angle de barre (Rudder Angle Indicator System)** Sperry : notice 05014-0128-01 (2017), sur
  <https://manuals.online/sperrymarine/touch-panel/rudder-angle-indicator-system/user-manual/1u24h> (non relue).
  Pour l'aspect, le RD-50 de Furuno (§ 3) a déjà un graphique d'angle de barre et d'ordre de barre.
- **Gyrocompas et répétiteurs** : NAVIGAT X MK 1 / MK 2 : brochure
  <https://sperrymarine.com/media/xg2npk32/sperrymarine_compass-navigat-x-mk1_brochure.pdf> ; accessoires (répétiteurs) :
  <https://sperrymarine.com/media/hjgni3sp/sperrymarine_gyrocompass-accessories_brochure.pdf>. Les notices
  d'exploitation complètes n'ont été trouvées que sur Scribd (non exploitées).

## 5. Zöllner Signal GmbH : sifflets, sirènes et automates de signaux sonores

- **Société** : ZÖLLNER Signal GmbH, Radewisch 40, 24145 Kiel (Allemagne) ; trois activités : marine, ferroviaire, matériel
  roulant. Page marine : <https://www.zoellner.de/en/marine/products>.
- **Catalogue marine vérifié le 02/11/2026** : cornes de signalisation (ZET-Horn, MAKROFON), sifflets électriques **ZETFON**,
  **automates de signaux** (Signal Automaton 1+, 6+S, 10+SGA), cloches et gongs (dont l'ensemble électronique ZBG 110),
  inclinomètre, dispositif de réception sonore SRD414/4. **Zöllner ne propose pas de panneau de feux de navigation** : le
  catalogue n'en contient aucun (la 10+SGA ne commande qu'**une lampe de manœuvre**, voir ci-dessous). Pour le panneau de
  feux, voir § 6.
- **Signal Automaton 10+SGA** (le plus complet, le plus proche d'un « panneau de signaux sonores » réel) :
  - **Notice** (fiche produit, 01/2025, réf. 06100091EN4) :
    <https://www.zoellner.de/files/public/Bilder/Produktbilder/Marine/Signalautomat%2010+SGA/06100091EN3_Signal%20Automaton%2010+SGA%20SCREEN.pdf>
    (page produit : <https://www.zoellner.de/en/marine/products/product/signal-automaton-10-sga>). Pas de « mode d'emploi »
    long chez le constructeur : c'est une fiche de 2 pages. Un manuel d'utilisation existe chez un revendeur
    (<https://manuals.online/zollner/control-system/signal-automaton-10sga/user-manual/1ozx8>, accès refusé le 02/11/2026,
    non lu).
  - **Fonction** : déclenche automatiquement les signaux de manœuvre et d'avertissement du RIPAM, **règle 34 (a, b, d)** et
    **règle 35 (a, b, c, e, g)**, plus le **signal général d'alarme et d'abandon** (option), pour un ou deux sifflets, le
    système de cloche et de gong, **une lampe de manœuvre** et des boutons déportés.
  - **Interface** : clavier à **membrane**, symboles explicites ; touches : présélection des signaux de la règle 34
    (alerte, tribord, bâbord, arrière), `Automatic on/off` règle 34 ; présélection de la règle 35 selon la situation
    (navire faisant route, en route sans erre, NUC / capacité de manœuvre restreinte / pêche / remorque / poussée, remorqué,
    au mouillage), `Automatic on/off` règle 35 ; `SOS` ; `Manual horn`, `Manual lamp` ; `Stand by lamp` ; présélection
    du sifflet ; réglage du temps (intervalle entre signaux) ; variateur d'éclairage des touches ; alarme générale /
    abandon ; `Automatic on/off` cloche et gong (règle 35g).
  - **Données** : 24 V CC, 115 ou 230 V CA ; 110 W max., 4,95 W en veille ; découpe 139 × 139 mm (DIN 43700) ; IP 22 ;
    sécurité compas 0,5 m (compas magnétique étalon) ; agrément BSH.
- **Signal Automaton 6+S** (plus simple) : règle 35 (a, b, c, e, g) + SOS ; deux sifflets ; une lampe ; découpe 139 × 92 mm ;
  fiche : <https://www.zoellner.de/files/public/Bilder/Produktbilder/Marine/Signalautomat%206+S/06100090EN4_Signal%20Automaton%206+S%20SCREEN.pdf>.
- **Sifflet ZETFON 400/305** (le son à reproduire) : sifflet **électronique** (haut-parleur à la mâture + unité de commande
  en timonerie) pour navires de 20 à moins de 75 m, **305 Hz**, 130 dB (bande de tiers d'octave, à 1 m), 24 V CC, 360 W,
  IP 56 ; fiche : <https://www.zoellner.de/files/public/Bilder/Produktbilder/Marine/ZETFON%20400%20305/06100191EN2_ZETFON%20400305_SCREEN.pdf>.
  Il existe aussi des cornes pour plus grands navires (ZET-Horn 70 à 141 AC, MAKROFON), pour le choix du son selon le
  gabarit : le RIPAM, annexe III, impose des plages de fréquence selon la longueur (voir `docs/recherches/j7b_feux_pilote.md`
  et les « Documents utiles » de `ressources_libres.md`).
- **Essentiel pour un officier** : présélectionner le bon signal selon la situation, déclencher à la main (`Manual horn`),
  automatique marche / arrêt (règles 34 et 35), SOS, alarme générale, vérifier la lampe « stand by », variateur.
  **Accessoire** : types A / B / C, alimentations, découpes, dimensions.
- **Pour Pytheas** : le serveur doit aussi produire les signaux sonores **perçus à l'extérieur** (autres navires PNJ qui
  sonnent, J10) ; le panneau est un poste de la passerelle (J11b). Les modèles 3D de Zöllner (ZETFON) existent en ligne
  (<https://www.zoellner.de/files/public/3D-Modelle/zetfon400305v1.2.0/index.html>) : usage à faire valider.

## 6. Panneau de feux de navigation : marques crédibles autres que Zöllner

Marques trouvées avec une documentation publique le 02/11/2026 (Hatlapa et Den Haan : rien de précis retrouvé).

| Marque / modèle | Description relevée | Notice | Remarque |
|---|---|---|---|
| **Glamox / Aqua Signal NL95** | système programmable de commande et de contrôle des feux de navigation et de signalisation ; **écran tactile TFT 7 pouces** ; jusqu'à 80 feux (30 doubles + 20 simples, ou 50 simples) ; contrôle du courant de chaque feu : si le courant tombe sous un seuil, **alarme** et **bascule automatique sur le feu de réserve** s'il existe ; double alimentation (principal + secours) ; groupes d'allumage, bascule par icône du feu, bouton `ALL OFF` ; agréments DNV-GL, BV, CRS | <https://pacificmarine.net/library-of-documents/glamox-lights-aqua-signal/glamox-lights-navigation/glamox-lights-navigation-NL95-control-panel.pdf> (distributeur ; fiche produit, 1 page) ; panneau tactile LED : <https://pacificmarine.net/library-of-documents/glamox-lights-aqua-signal/glamox-lights-navigation/glamox-lights-navigation-LED-touch-panel.pdf> | **Premier choix** : tactile, donc proche de la cible Android ; marque connue (Aqua Signal) ; notice courte |
| **Deckma Hamburg NLS 3000** | commande et contrôle de jusqu'à 48 feux ; panneau mimique conventionnel et variante à écran tactile | <https://manualmachine.com/deckmahamburg/nls3000/21606749-technical-documentation-manual> (accès refusé le 02/11/2026) ; <https://manuals.online/deckma-hamburg/control-panel/nls-3000/guide/20jgz> | à relire quand l'accès sera possible |
| **Tranberg (R. STAHL) série TEF4900** | panneau d'exploitation de 28 boutons | <https://r-stahl.com/en/nl/products/signalling-devices/marine-navigation-lights/tranbergr-navigation-light-system-operator-panel-series-tef4900-75623/332488-75630/> | fiche seulement |
| **Praxis Automation Mega-Guard NLCS** | panneaux TFT et à boutons, jusqu'à 48 lampes | <https://pdf.nauticexpo.com/pdf/praxis-automation-technology/navigation-light-control-system/31485-101067.html> | catalogue |

Interface type d'un panneau de feux (communs aux appareils ci-dessus) : une **maquette du navire** ou une liste de feux
(feux de mât avant et arrière, feux de côté, feu de poupe, feu de remorquage, feux de mouillage, feux « non maître de sa
manœuvre », feu à éclats, feux de pêche, feux de manœuvre) ; chaque feu a un **voyant** vert (allumé), rouge ou ambre
(défaut) ; **groupes** (route, mouillage, NUC, pêche) ; double alimentation ; alarme sur défaut de lampe avec bascule sur
le feu de réserve ; `ALL OFF`. À rapprocher du système de feux existant (`j7b_feux_pilote.md`).

## 7. Autres références utiles Furuno / Sperry

| Appareil | Notice (lien exact) | Interface relevée | Essentiel / accessoire |
|---|---|---|---|
| **Furuno DS-80** : loch Doppler | OME-72470-R (01/10/2020), hébergée par Furuno : <https://static.helpjuice.com/helpjuice_production/uploads/upload/image/9727/direct/1636973921055-OME72470R_DS80.pdf> | petit afficheur monochrome : **vitesse sur l'eau (STW)** en grand chiffre (flèche avant / arrière) et **distance parcourue** ; touches `MENU`, `ENT`, `DISP` (vitesse seule ou vitesse + distance), `DIM`, étoile (contraste 0-63), `POWER`, **omnipad** (croix) ; menu système : moyenne de la vitesse (15, 30, 45, 60 s), **décalage de vitesse** (−25 % à +25 %), profondeur de suivi (1,0 à 9,9 m, 2,0 par défaut), choix de la source (Doppler / GPS / auto) ; **erreur de vitesse** : l'indication se fige, « kn » clignote, puis « **.* » après 30 s ; **mode simulation** (§ 1.8) ; sorties IEC 61162-1 (VBW, VHW, VLW...) | **Essentiel** : vitesse, distance, erreur. **Accessoire** : tout le menu système |
| **Furuno GP-170** : navigateur GNSS | guide d'utilisation officiel (OSE-44820-C) : <https://www.furunousa.com/-/media/sites/furuno/document_library/documents/manuals/public_manuals/gp170_operators_guide.pdf> ; notice complète OME-44820-A : copie chez un distributeur, <https://defender.com/assets/pdf/furuno/gp170_operators_manual.pdf> | écran couleur ; touches numériques 0-9 portant des fonctions : `DISPLAY` (1 : traceur, vue satellites, route / autoroute, cours, données de navigation), `ZOOM IN/OUT` (7/9), `CENTER` (8), `CURSOR ON/OFF` (0), `MARK/EVENT` (5), `PLOT ON/OFF` (6), **`MOB` (4)**, `ROUTE` (2), `LIST` (marques, routes, stations), `NU/CU` (nord en haut / cap en haut), `BRILL`, `MENU/ESC`, `ENT`, `ACK` ; alertes à acquitter | **Essentiel** : position, SOG, COG, cap, MOB, route / point de passage, alerte. **Accessoire** : SBAS / balises, marques |
| **Furuno RD-50 / RD-33** (cap, barre, ROT) | voir § 3 | | |
| **Sperry NAVIGAT X MK 1 / MK 2** (gyrocompas) et répétiteurs | voir § 4.1 | | |
| **Sperry NAVIGUIDE 4000** (panneau de barre) | voir § 4.1 | | |

## 8. Marques, logos et protections à garder en liste

Noms et marques des constructeurs (propriété de leurs titulaires ; l'usage privé en dépôt privé est toléré par la règle
allégée d'ETDEL, la liste sert à la revoir) :
- **Furuno** (marque et logo FURUNO, noms FA-170, FE-700, FE-800, RD-50, RD-33, DS-80, GP-170, FI-50).
- **Sperry Marine**, **Northrop Grumman** (ancien propriétaire, mention de droits d'auteur dans le manuel), **NAVIPILOT**,
  **NAVIGUIDE**, **NAVIGAT**, **NAVINET**, **VisionMaster**.
- **Zöllner** (ZÖLLNER Signal GmbH), **ZETFON**, **ZET-Horn**, **MAKROFON**.
- **Glamox**, **Aqua Signal**, **Deckma Hamburg**, **Tranberg**, **R. STAHL**, **Praxis Automation**.
- Simulateurs (§ 16 de `ressources_libres.md`) : **Wärtsilä**, **Transas**, **NTPRO**, **Navi-Trainer**, **Navi-Sailor**,
  **TechSim**, **Kongsberg**, **K-Sim**, **VSTEP**, **NAUTIS**, **Unreal Engine** (Epic Games).

Protections particulières :
- **Textes des notices** : droits d'auteur des constructeurs ; résumer et citer par chapitre est possible, mais ne pas
  reproduire les tableaux ni les figures (les notices Furuno : « ne pas copier sans autorisation écrite de Furuno » ;
  Sperry : « reproduction, divulgation ou usage expressément interdits » sans accord).
- **Aspect des écrans et des boîtiers** : pas de copie pixel à pixel des maquettes ni des photographies ; on reproduit la
  *logique d'interface* (touches, boucle des écrans, menus, alarmes) et on dessine nos propres graphismes dans cet esprit.
  Le logo FURUNO sur le boîtier simulé est la seule chose qui relève clairement de la marque : à décider par ETDEL.
- **Marquages d'homologation** (BSH, Wheelmark, CE, DNV, GL…) : **jamais** sur un appareil simulé.
- **Modèles 3D du constructeur** (par exemple le ZETFON 3D de Zöllner) : conditions d'utilisation à lire avant tout usage.
- **Copies non autorisées** (Scribd, pdfcoffee) de notices propriétaires : non utilisées, non référencées.

## 9. Ce qui reste à vérifier

1. Notices d'utilisation complètes du **FE-800** et du **FA-180** (introuvables sur le serveur d'aide de Furuno).
2. Notice d'utilisation du **Zöllner 10+SGA** (le manuel du revendeur n'a pas pu être lu) et du **Deckma NLS 3000**.
3. Notices d'exploitation du **NAVIGAT X** et de l'**indicateur d'angle de barre** Sperry (seulement sur des sites tiers).
4. Version du NAVIPILOT 4000 réellement visée : la notice lue (Rev B, 2010) décrit le CDU à quatre touches programmables ;
   les versions plus récentes (jusqu'au 4500n) peuvent différer.
5. Choix, avec ETDEL, du degré de fidélité visuelle (logos) et de l'ordre des appareils pour J11b.

## Références

### Documents et pages utilisés
- Furuno, *FA-170 Operator's Manual*, OME-44900-G (2021) ; *FE-700 Operator's Manual*, OME-23660-U2 (2015) ; *FE-800
  Installation Manual*, IME-23840-J ; *RD-50 Operator's Manual*, OME-44530-D6 (2021) ; *DS-80 Operator's Manual*, OME-72470-R
  (2020) ; *GP-170 Operator's Guide*, OSE-44820-C. Liens aux § 1 à 3 et 7.
- Sperry Marine (Northrop Grumman), *NAVIPILOT 4000 Heading Control System, Installation and Operation Manual*, 5001916 Rev B
  (2010) ; brochure *NAVIPILOT 4000 Series*. Liens au § 4.
- ZÖLLNER Signal GmbH, fiches *Signal Automaton 10+SGA* (06100091EN4, 01/2025), *6+S* (06100090EN4, 11/2022), *ZETFON 400/305*
  (06100191EN2) et page marine. Liens au § 5.
- Glamox / Aqua Signal, fiche *NL95 Navigation Light Control* ; pages Deckma, Tranberg (R. STAHL), Praxis. Liens au § 6.
- `docs/recherches/ressources_libres.md` § 16 (simulateurs professionnels) ; `j9a_pilote.md` ; `j9a_capteurs_nmea.md` ;
  `j7b_feux_pilote.md` ; `0151_propulseurs_sondeur.md`.

### Documents utiles
- IEC 61162-1 (NMEA 0183, phrases AIS, profondeur, vent, cap, vitesse, barre) ; IEC 62288 (présentation des données de
  navigation) ; IEC 62065 (suivi de route) ; ISO 11674 (régulateurs de cap) ; ISO 9875 (sondeur) ; OMI, MSC.74(69)
  annexe 3 (AIS) et annexe 4 (sondeur) ; OMI, résolution A.1021(26) (alertes) ; RIPAM 1972, règles 20 à 24 (feux),
  règles 33 à 35 (signaux sonores), annexe III.
