<!-- ETDEL © 2026 — note de lecture : mécanismes de Bridge Command -->
# Bridge Command — mécanismes retenus

Bridge Command (simulateur de passerelle libre de James Packer, C++, GPL v2 ; dépôts `bridgecommand/bc` et
`bridgecommand/bc-world`) a été lu pour ses idées : aucun code n'en est repris ; les mécanismes ci-dessous sont décrits
avec nos mots, et leurs lois et constantes viennent de nos sources, jamais de son code.

## Moins bon que nos choix

- Navire à coefficients globaux de traînée et de safran (`src/OwnShip.cpp`), loin du MMG, des quatre quadrants et du
  banc d'essais (§ 5).
- Pas de temps de l'image (`src/SimulationModel.cpp`) et `rand()` sans générateur propre (phase des feux) : ni pas fixe,
  ni rejeu au bit près (§ 4.8).
- Physique, radar et rendu dans le même programme (Irrlicht) : ni serveur sans écran, ni « Python calcule, Godot affiche ».
- Monde : carte de hauteurs calée en longitude et latitude sans projection déclarée (`src/Terrain.cpp`), objets et
  balisage en `.ini`, sans carte S-57 ni contrôle carte ↔ 3D (§ 7).
- Marée : harmoniques de hauteur et losanges de courant propres à chaque monde (`src/Tide.cpp`), au lieu de la marée
  VE/ME de toute la Manche (§ 7.7).

## Mécanismes retenus

Les lettres sont reprises par les « À faire » des documents de domaine.

### Instruments (document 20)

**a. Échos du relief par horizon courant.** Le long de chaque gisement, la pente maximale vue depuis l'antenne, chute de
courbure comprise (rayon effectif 4/3 R), fait l'horizon : une case de terre n'écrit d'écho que si elle le dépasse, avec
une force qui croît avec le dépassement, et le relève alors (ombre derrière) ; un navire qui couvre le faisceau le relève
d'une hauteur pleine ; les bouées ne font pas d'ombre. Bridge Command : `src/RadarCalculation.cpp` (`scan`). Chez nous :
processus radar (§ 6.3), à la place du lancer de rayons 3D ; 0.39.0.

**b. Chaîne de réception du client radar.** STC en (R/R_stc)³ plafonnée à 1 ; FTC par la dérivée positive le long de la
distance, mêlée au signal brut ; amplificateur logarithmique ; gain réglable. RACON : lettre Morse tracée derrière la
cible, allumée par intermittence ; SART : 12 points espacés de 0,64 NM, en arcs de près. Bridge Command :
`src/RadarCalculation.cpp`. Chez nous : client radar Phileas (§ 6.3) ; lois et constantes à sourcer, pas celles de
Bridge Command ; 0.39.0.

**c. Pistes ARPA en TTM vers OpenCPN.** Les pistes partent en phrases TTM sur la sortie NMEA ; OpenCPN les affiche comme
cibles ARPA, sans rien coder côté carte ; il ne calcule pas l'ARPA, qui reste au client radar. Bridge Command : `src/NMEA.cpp` (RATTM). Chez nous : pistes publiées par le
client radar au serveur (§ 6.3), émises en TTM sur la sortie NMEA de la cabine (§ 6.6, § 6.7) ; 0.39.0.

**d. APB et RMB reçus d'OpenCPN — non retenu** : pas de suivi de route du pilote depuis l'ECDIS (ETDEL). Un fil de réception UDP lit APB et RMB de la route active et les passe au pilote, qui
suit la route ; l'allure n'est pas gérée. Bridge Command : `src/NMEA.cpp` (réception), `src/Autopilot.cpp`. Chez nous :
mode suivi de route du NAVIPILOT (§ 6.8, § 6.9), barre seule ; 0.27.0.

**s. Radar de Bridge Command en détail (relu le 14/11/2026, `src/RadarCalculation.cpp`, `RadarScreen.cpp`,
`RadarData.hpp`, `OtherShip.cpp`, `Buoy.cpp`, `bin/bc5.ini`, `Models/Ownship/Atlantic85/radar.ini`).** Méthode seule,
aucune reprise ; une partie du fichier n'a été lue qu'en résumé, à vérifier avant de s'y fier (marqué *).
- *Balayage* : 360 gisements × 128 cases par défaut (au plus 1 024 × 1 024), case = portée choisie / nombre de cases,
  donc recalculée à chaque échelle ; 25 tr/min fixés dans le code ; nombre de gisements par image tiré de la durée de
  l'image avec un tirage au hasard, plafonné à 30 (l'antenne ralentit en accéléré). **Retenu** : vidéo calculée pour
  l'échelle choisie. **Mieux chez nous** : gisement tiré de l'heure de simulation (angle = heure × vitesse de rotation),
  sans tirage ni plafond, rotation et portées dans la fiche du navire ; 2 048 × 1 024 (résolution Navico).
- *Relief* : chute de courbure d²/(2·k·R), k = 4/3 (formule classique, Skolnik), horizon courant le long du gisement
  (point a) ; écho de terre borné par un arc tangente de la pente au-dessus de l'horizon, décroissant en 1/R³ (*). Les
  navires partent d'une pente initiale négative (−0,5) qui les rend visibles même derrière l'horizon proche : défaut,
  pas retenu. **Retenu** : horizon courant, masquage derrière la terre et derrière un navire couvrant le faisceau (hauteur
  « pleine »), bouées sans ombre.
- *Cibles* : navire = segment étrave-étambot + ellipse longueur × largeur, une case est touchée si elle recoupe l'un ou
  l'autre ; hauteur = 75 % de la hauteur du modèle ; SER = 0,005·L³ (heuristique, sans aspect) ; écho
  = constante × (1 852/R)⁴ × SER, plein dans chaque case touchée. **Retenu** : empreinte géométrique orientée de la
  coque. **Mieux chez nous** : SER sourcée (MSC.192(79) tableau des cibles, Skolnik) et selon l'aspect ; écho étalé par
  le diagramme d'antenne (ouverture horizontale, lobes secondaires) et par la longueur d'impulsion (cτ/2), au lieu d'un
  bloc à bords francs.
- *Fouillis et bruit* : bruit, mer et pluie tirés au hasard (lois à queue lourde, mer en 1/R³, pluie en 1/R²) (*), vent
  fixé à 0 dans l'appel (« FIXME »), `rand()` sans graine. **Mieux chez nous** : fouillis de mer du NRL (état de mer,
  vent, angle de rasance, bande), pluie selon une loi publiée, générateur dérivé de (graine, numéro de balayage) (§ 4.8).
- *Réglages* : gain, mer, pluie de 0 à 100, appliqués après le calcul des échos (STC, FTC) (*). **Retenu** : point b.
  Chez nous, dans le client radar Phileas Radar (§ 6.3).
- *RACON* : allumé pendant une durée fixe par minute, phase tirée au hasard par bouée ; lettre Morse tracée derrière la
  cible, en 1/R². **Mieux chez nous** : phase tirée de l'`id_monde` (point f) ; durée et longueur des traits selon
  l'ITU-R M.824.
- *ARPA* : pistes tenues par **l'identité et la position vraies** des navires, bruitées, une fois l'écho détectable ;
  vitesse par différence de positions espacées d'environ 60 balayages, sans filtre ; cible perdue après 60 s ; pas de
  manœuvre d'essai ; la documentation reconnaît que l'ARPA ne remplit pas les exigences de l'OMI. **Non retenu** :
  contraire au § 6.3 (ARPA sur la vidéo, jamais sur la vérité) ; pistage d'après Mayara (IMM).
- *Écran* : nord en haut, route en haut stabilisé, cap en haut ; EBL, VRM, 10 index parallèles, vecteurs vrais ou
  relatifs de 6 min ; image polaire recopiée dans une texture neuve à chaque image. **Mieux chez nous** : shader qui lit
  une texture polaire mise à jour par gisement (client radar Phileas, § 6.3) ; décentrage et rémanence, absents de
  Bridge Command.
- *Portées et antenne par navire* (`radar.ini` : liste des portées, hauteur d'antenne, bruit, mer, pluie). **Retenu** :
  une section radar par antenne dans la fiche du navire (position, hauteur, bande, rotation, ouvertures, portées ;
  § 6.3, document 40).
- *Architecture* : radar dans la boucle d'image, même programme, non déterministe. **Mieux chez nous** : processus
  séparé sur des instantanés numérotés (§ 4.2, § 4.8).

### Monde (document 30)

**e. Grille radar 2,5D.** Les objets marqués « radar » écrivent leur hauteur dans une carte de hauteurs radar ajoutée au
terrain, que le radar lit sans parcourir la 3D. Bridge Command : `src/LandObject.cpp`, `src/Terrain.cpp`
(`addRadarReflectingTerrain`). Chez nous : grille par tuile produite par Monde depuis le maître et les .glb (hauteur
maximale, classe radar du catalogue de la banque, § 7.9.4), lue par le radar Python sans 3D (§ 6.3) ; 0.32.0, pour J20.

**f. Phase des feux déterministe.** Bridge Command tire au hasard la phase de départ de chaque feu (0 à 60 s), sauf phase
imposée (`src/NavLight.cpp`). Chez nous : phase tirée de l'`id_monde`, groupes synchronisés explicites, horloge du
serveur, pour que tous les écrans, tous les PC et le rejeu voient le même éclat au même instant ; champ à ajouter au
contenu de `balisage.json` (§ 7.8.5) ; 0.29.0.

**g. Bollards publiés.** Dans Bridge Command, une amarre s'accroche à un nœud choisi sur le modèle 3D (`src/Lines.cpp`).
Chez nous : bollards dans un fichier moteur (position, cote, charge maximale d'utilisation), pas seulement dans la 3D,
pour l'amarrage (§ 7.12.1) ; 0.35.0.

**h. Cote au plus haut du sol et du zéro — remplacé** par la règle d'ETDEL : pose automatique du mobilier à la cote du point le plus bas du sol sous son emprise, pour qu'il ne flotte jamais. Un objet posé prend sa cote au-dessus du sol, ou du zéro là où le sol est plus
bas : utile en bord d'estran. Bridge Command : `src/LandObjects.cpp` (`Absolute` = 2). Chez nous : troisième référence de
cote des placements, avec sol et absolue (§ 7.8.4) ; 0.29.0.

**i. Bâti générique par tuile.** Règle d'ETDEL ajoutée : amers et bâti remarquable remplacent le générique quand ils existent. Chaque bâtiment est retenu dans la seule division où tombe le centre de ses nœuds : ni
doublon ni coupure en bord de tuile ; OSM2World en génère les modèles. bc-world :
`GMRT_OSM_Importer/osm_osmium_osm2world.py`, `main.py`. Chez nous : bâti générique de la base (§ 7.5.1, § 7.5.2) ;
OSM2World (MIT) à évaluer au socle ; 0.28.0.

**j. Courant contrôlé par les losanges.** Bridge Command fait des losanges le courant lui-même (heures de −6 à +6 autour
de la PM, VE et ME, interpolés ; `src/Tide.cpp`). Chez nous : contrôle automatique du courant de la grille contre les
losanges des cartes SHOM aux mêmes heures-marée (§ 7.10.1) ; 0.29.0.

### Physique (document 10)

**k. Élément « ligne » entre deux corps.** Amarre, remorque ou aussière de remorqueur : raideur qui monte progressivement
jusqu'à une fraction de l'allongement de rupture, amortissement, tension plafonnée ou rupture, virer et filer selon la
tension ; les deux bouts intégrés dans le même pas. Bridge Command : `src/Line.cpp`, `src/Lines.cpp`. Chez nous :
amarrage en 0.35.0 (J15), remorqueurs en J26+ ; valeurs d'OCIMF MEG4, pas celles de Bridge Command.

**l. Homme à la mer et objets à la dérive.** Objet largué qui dérive au courant et à une fraction du vent. Bridge
Command : `src/ManOverboard.cpp`. Chez nous : homme à la mer, radeau, navire désemparé, largués par l'instructeur, en
cinématique déterministe (bord tiré de la graine), coefficient de dérive des tables SAR (leeway) ; 0.41.0 (J22).

**m. Organes d'un pod azimutal — en toute fin (J26+), manette à part.** Schottel direct ou en miroir, vitesse d'orientation bornée, rampe de régime, ralenti,
embrayage à hystérésis (régimes d'embrayage et de débrayage distincts), couplage maître/esclave des commandes. Bridge
Command : `src/OwnShip.cpp` (suivi des pods). Chez nous : logique des organes du remorqueur ASD, physique prise dans les
publications ; 0.42.0 (J23).

### Postes (document 50)

**n. Pannes de l'appareil à gouverner — non retenu (ETDEL).** Chaque pompe donne la moitié de la vitesse de barre ; deux pompes en panne
bloquent la barre, avec alarme ; panne du follow-up : seule la barre NFU agit. Bridge Command : `src/OwnShip.cpp`,
commandes au contrôleur (`src/controller/GUI.cpp`). Chez nous : pannes déclenchées par l'instructeur (§ 5.5, § 10.2),
barre NFU à ajouter au pupitre ; 0.41.0.

**o. AIS réel injecté — non retenu (ETDEL) : le trafic est uniquement simulé.** Messages AIS reçus en UDP changés en navires de trafic. Bridge Command :
`src/controller/AISOverUDP.cpp`. Chez nous : trafic tiré d'un AIS réel reçu en UDP, journalisé pour le rejeu (§ 9,
§ 10.3) ; 0.40.0.

**p. Table des manettes — non retenu** : Gnomon règle ses crans et son étalonnage dans son firmware (ETDEL). Entrée brute de l'axe → ordre machine, linéaire par morceaux. Bridge Command : `src/main.cpp`,
`bin/bc5.ini` (`joystick_map`). Chez nous : une table par axe et par manette, avec paliers pour les crans du
transmetteur (§ 12) ; 0.44.0.

**q. Origine flottante par pas discrets.** L'origine est recentrée par pas arrondis à un multiple de la largeur de la
tuile d'eau, pour que la mer ne saute pas. Bridge Command : `src/SimulationModel.cpp`. Chez nous : origine flottante de
Phileas (§ 11.2) alignée sur la tuile de la mer ; 0.33.0 (houle).

**r. Homme à la mer déclenché par l'instructeur.** Bridge Command : ordre reçu du contrôleur (`src/NetworkPrimary.cpp`).
Chez nous : commande du poste instructeur (§ 10.2), modèle au point l ; 0.41.0.

## Licences

- Code de Bridge Command : GPL v2 (`LICENSE`, `bin/LICENSE`) ; aucune reprise.
- Modèles 3D livrés avec Bridge Command : GPL v2 ou « usage avec Bridge Command seulement », selon l'auteur ; aucun
  repris.
- bc-world : sans fichier de licence, donc droits réservés par défaut ; rien repris.
- OSM2World : licence MIT ; candidat, à évaluer.

## Références

### Documents utilisés
- Bridge Command, dépôt `bridgecommand/bc`, branche `main` (lu le 08/11/2026) : `LICENSE`, `bin/LICENSE`, `bin/bc5.ini`,
  `src/RadarCalculation.cpp`, `src/NMEA.cpp`, `src/Autopilot.cpp`, `src/LandObject.cpp`, `src/LandObjects.cpp`,
  `src/Terrain.cpp`, `src/NavLight.cpp`, `src/Line.cpp`, `src/Lines.cpp`, `src/Tide.cpp`, `src/ManOverboard.cpp`,
  `src/OwnShip.cpp`, `src/SimulationModel.cpp`, `src/NetworkPrimary.cpp`, `src/main.cpp`,
  `src/controller/AISOverUDP.cpp`, `src/controller/GUI.cpp` ; relu le 14/11/2026 pour le radar :
  `src/RadarCalculation.hpp`, `src/RadarScreen.cpp`, `src/RadarScreen.hpp`, `src/RadarData.hpp`, `src/Constants.hpp`,
  `src/OtherShip.cpp`, `src/Buoy.cpp`, `bin/Models/Ownship/Atlantic85/radar.ini`. https://github.com/bridgecommand/bc
- Bridge Command — documentation, *Tutorial* (radar et ARPA). https://bridgecommand.co.uk/Doc/Current/Tutorial.html
- Bridge Command, dépôt `bridgecommand/bc-world` : `README.md`, `GMRT_OSM_Importer/` (`Readme.md`, `main.py`,
  `osm_osmium_osm2world.py`), arborescence des mondes `4.x/` et `5.x/`. https://github.com/bridgecommand/bc-world
- OSM2World, dépôt et licence. https://github.com/tordanik/OSM2World

### Documents utiles
- `docs/10_physique.md`, `20_instruments.md`, `30_monde.md`, `50_postes.md` : « À faire » qui reprennent ces lettres.
- `docs/recherches/ressources_libres.md` § 9.4, § 9.5 et § 16.5 (radar libre, Bridge Command).
- Bridge Command — format des mondes v5. https://bridgecommand.co.uk/Doc/Current/WorldFileSpec.html
- IEC 62388 (radar de navigation) ; ITU-R M.824 (RACON) ; OMI A.802(19), IEC 61097-1 et ITU-R M.628 (SART) : pour sourcer
  les lois et constantes du radar.
- NMEA 0183 et IEC 61162-1 (TTM).
- OCIMF — *Mooring Equipment Guidelines*, 4e édition (MEG4) : lignes d'amarrage.
- OMI et OACI — *Manuel IAMSAR*, volume II (dérive des objets, leeway).
