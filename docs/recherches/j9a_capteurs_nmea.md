<!-- ETDEL © 2026 — note de construction de la 0.16.0 (J9a) : capteurs, NMEA 0183, IEC 61162-450, AIS -->
# 0.16.0 (J9a) — Capteurs, NMEA 0183, IEC 61162-450 et AIS

Principe (« on joue le vrai ») : la cabine ne reçoit plus que des mesures, par NMEA, comme les afficheurs d'une vraie
passerelle ; OpenCPN peut écouter les mêmes datagrammes. J9a publie des mesures **sans bruit, biais, latence ni
panne** (J16).

Code : `pytheas/serveur/capteurs/` (`mesures.py`, `compas.py`, `anemometre.py`), `pytheas/commun/nmea.py`,
`phileas/reseau/nmea.gd`. Trames d'exemple communes : `pytheas/commun/exemples_nmea/` (régénérées par
`python tests/noyau/test_nmea.py --ecrire`). Essais : `tests/noyau/test_capteurs.py`, `tests/noyau/test_nmea.py`,
`phileas/tests/test_nmea.gd`.

## 1. Capteurs : vérité → mesures

`mesurer(verite, instruments, declinaison, deviation)` rend une clé par instrument en service (« ais » n'a pas de
dictionnaire : ses messages se fabriquent dans `nmea.py`) et « barre » toujours.

| Instrument | Mesure | Calcul |
|---|---|---|
| gps | lat, lon, sog, cog, utc, qualite | position au bit près de la vérité (antenne au point de référence en J9a) ; COG None sous 0,01 m/s ; utc = `datetime.timestamp()` ; qualité 1 |
| gyro | cap, rot | cap vrai dans [0, 2π[ ; rot = r (> 0 sur tribord) |
| magnetique | cap, deviation, declinaison | cap compas ζ tel que ζ + δ(ζ) = cap vrai − déclinaison (§ 2) |
| loch | u_eau, v_eau_avant/arriere, u_fond, v_fond_avant/arriere | point P de l'axe : (u, v + r·x_P) ; eau : (u_r, v_r) |
| sondeur | avant, arriere, tirant_avant, tirant_arriere | sondes et tirants de la vérité ; None : pas d'écho |
| anemometre | apparent_angle, apparent_vitesse, vrai_angle, vrai_vitesse, vrai_direction | § 3 |
| clinometre | gite, assiette | vérité (gîte > 0 sur tribord, assiette > 0 avant qui se lève) |
| barre | barres | barre réelle de chaque safran, ordre de `[[safrans]]` |

Limites J9a (écrites, à reprendre en J16) : pas de bras de levier de l'antenne GNSS ni de l'anémomètre (r × OP),
pas de mouvement du mât en roulis, gyro sans erreur de vitesse ni de latitude, ROT = r (et non ψ̇, égaux sans gîte).

## 2. Compas magnétique

- Cap magnétique m = cap vrai − déclinaison (déclinaison > 0 Est).
- Déviation (> 0 Est) en fonction du **cap compas** ζ, coefficients approchés : δ(ζ) = A + B sin ζ + C cos ζ +
  D sin 2ζ + E cos 2ζ (Bowditch, chapitre du compas magnétique ; NGA, *Handbook of Magnetic Compass Adjustment* ;
  Admiralty Manual of Navigation). Cap compas : ζ = m − δ(ζ), par point fixe (contractant de rapport
  |B| + |C| + 2|D| + 2|E| ; refus au-delà de 0,5, compas qui ne serait plus « en service ») ; « Error East, compass
  least » vérifié par les essais.
- `coefficients_deviation(section)` lit `[compas] deviation_A … deviation_E` (degrés) de navire.toml ; terme absent : 0.
- `declinaison_zone(section, annee)` lit `[magnetisme] declinaison` (degrés, > 0 Est), `annee`,
  `variation_annuelle` (°/an) de zone.toml : D(t) = D₀ + variation × (t − année), comme on corrige la déclinaison
  d'une carte ; `annee_decimale(datetime)` donne t.

## 3. Anémomètre

Vent vrai (vérité) : W, ψ_w (d'où il vient, à 10 m). Repère navire : vent vers lequel il souffle
w = −W (cos(ψ_w − ψ), sin(ψ_w − ψ)) ; air vu du navire a = w − (u, v) ; angle apparent = atan2(−a_y, −a_x) (sens des
aiguilles d'une montre depuis l'avant), vitesse |a|.

Vent vrai « comme à bord » (calculateur) : à partir de l'apparent mesuré, du **cap gyro**, et de la vitesse du
navire **GPS** (SOG, COG) ; sans GPS, du **loch** (vitesse eau ramenée au milieu du navire par interpolation des deux
transducteurs) : c'est alors le vent relatif à l'eau, différent du vent vrai par courant, comme à bord ; sans gyro
(ou sans GPS ni loch), pas de vent vrai. Essais : vent vrai recalculé par GPS = vent de la vérité à 10⁻⁹ près dans
quatre cas (marche arrière comprise) ; par le loch avec courant : vent relatif à l'eau.

## 4. NMEA 0183 : phrases, champs, périodes

Unités : nœuds (1 nœud = 1 852/3 600 m/s), degrés, mètres (pied 0,3048 m, brasse 1,8288 m). Décimales choisies pour
garder la précision utile (champs « x.x » à décimales libres de la NMEA 0183) ; tolérance de relecture = demi-résolution.

| Source | Phrase | Champs (décimales) | Période (ESTIME) |
|---|---|---|---|
| GP0001 | GGA | heure (0,01 s), position (1/100 000 min), qualité ; satellites, HDOP, altitude vides | 1 s |
| GP0001 | RMC | heure, A/V, position, SOG (0,01 nd), COG (0,01°), date, variation vide, mode A, état de navigation V | 1 s |
| GP0001 | VTG | COG vraie, magnétique vide, SOG nœuds et km/h, mode A | 1 s |
| GP0001 | ZDA | heure, jour, mois, année, fuseau 00 00 | 1 s |
| HE0001 | HDT | cap vrai (0,01°) | 0,1 s |
| HE0001 | ROT | °/min (0,01), négatif = l'avant vient sur bâbord, A | 0,1 s |
| HC0001 | HDG | cap capteur (= cap compas), déviation E/W, déclinaison E/W (0,01°) | 0,1 s |
| VD0001 | VBW | eau : longitudinale, transversale avant, A ; fond : idem, A ; transversale arrière eau, A ; fond, A (0,01 nd) | 0,5 s |
| SD0001 / SD0002 | DPT | profondeur sous le transducteur (0,01 m), décalage = + tirant d'eau, échelle vide | 1 s |
| SD0001 / SD0002 | DBT | pieds, mètres, brasses (0,01) | 1 s |
| WI0001 | MWV | angle relatif (0,1°), R ou T, vitesse (0,01 nd), N, A | 0,5 s |
| WI0001 | MWD | direction vraie (0,1°), magnétique vide, nœuds, m/s (seulement si le vent vrai est calculé) | 1 s |
| II0001 | RSA | tribord (ou unique), A, bâbord, A ; degrés (0,1), négatif = barre à bâbord | 0,1 s |
| II0001 | XDR | A, tangage, D, PTCH, A, roulis, D, ROLL (0,01°) | 0,2 s |

Conventions de signe :
- **HDG** : cap magnétique = cap capteur + déviation Est ; cap vrai = magnétique + déclinaison Est.
- **RSA** : valeur négative = barre à bâbord (l'avant vient sur bâbord), donc même signe que δ de Pytheas. Deux
  safrans : champ 1 = tribord, champ 3 = bâbord ; l'ordre des safrans de Pytheas se retrouve par leurs côtés
  (`cotes_safrans`, par défaut (bâbord, tribord), ordre des deux navires bi-safrans de la bibliothèque).
- **XDR** : convention choisie, PTCH > 0 l'avant se lève, ROLL > 0 gîte sur tribord (bâbord qui se lève),
  identique aux signes de Pytheas ; c'est, sauf erreur, celle des stations Airmar (PB200 : « bow up » et « port side
  up » positifs), à faire confirmer par ETDEL sur un appareil de bord.
- **VBW** : transversale positive vers tribord ; champs 2 et 5 = transducteur avant, 7 et 9 (ajout de la v3.0) =
  arrière.
- **DPT** : décalage positif = distance du transducteur à la flottaison, profondeur sous la surface = profondeur +
  décalage (transducteurs au ras de la quille : décalage = tirant d'eau à ce transducteur).

Périodes (toutes ESTIME, d'après l'usage courant ; multiples de 20 ms) : récepteurs GNSS marins à 1 Hz par défaut ;
sortie cap des gyros vers radar et ECDIS à 10 Hz (la cadence de l'IEC 61162-2, liaison rapide, va au-delà) ; compas
transmetteur à la même cadence, puisqu'il sert de cap de secours au pilote et au radar (source « magnetique » du
pilote, 0.16.0) ; lochs Doppler et anémomètres 1 à 2 Hz (2 Hz retenus) ; sondeur ~1 Hz (cadence d'impulsion en
petits fonds) ; angle de barre 10 Hz (suivi de l'aiguille) ; clinomètre 5 Hz (≥ 25 points par roulis de 5 s).
`phrases_a_emettre(mesures, pas, dt)` : un type de période P part aux pas multiples de round(P/dt).

## 5. IEC 61162-450

Datagramme UDP : en-tête `UdPbC` + octet nul, puis chaque phrase précédée de son bloc d'étiquette
`\s:<source>,n:<ligne>*hh\` (somme de contrôle du bloc, comme une phrase) et suivie de CR LF. Source = talker + numéro
d'instance sur 4 chiffres (GP0001…). n : compteur de lignes par source, de 1 à 999, cyclique. Messages AIS en
plusieurs phrases : `g:<rang>-<total>-<groupe>`. Un datagramme par source à chaque pas (`Emetteur450.datagrammes`).
Forme 0183 brute (`datagramme_brut`) : phrases seules ; le transducteur arrière du sondeur y est écarté par défaut
(sans source, OpenCPN verrait deux sondes alternées).

Lecture (Python et GDScript) : en-tête 450 retiré, autre en-tête 450 (binaire) ignoré, fins de ligne CR LF ou LF
(git normalise les trames d'exemple brutes en LF ; les datagrammes, qui contiennent un octet nul, sont vus comme
binaires et gardés tels quels) ; ligne écartée si la somme du bloc d'étiquette ou de la phrase est fausse. Sondeur :
source SD0002 = arrière, toute autre = avant.

## 6. AIS (ITU-R M.1371-5)

- Message 1 (168 bits) : MMSI, statut, ROT_AIS = 4,733 √(°/min) signé borné à ±126 (−128 : non disponible), SOG
  (0,1 nd, 1023), position (1/10 000 min, 181°/91° non disponibles), COG (0,1°, 3600), cap vrai (1°, 511),
  seconde UTC (60), manœuvre, RAIM, état radio (0). `charge_ais_position(mmsi, statut, mesures)` le fabrique pour le
  navire propre depuis les mesures GPS et gyro.
- Message 5 (424 bits, 71 caractères, 2 bits de remplissage) : version 2, IMO, indicatif, nom, type, A/B/C/D,
  EPFD 1 (GPS), ETA non disponible par défaut, tirant (0,1 m), destination ; texte 6 bits complété par « @ ».
- Phrases `!AIVDO` (navire propre) et `!AIVDM` (autres) ; charge utile de 60 caractères au plus par phrase (82 − 15
  − 7), identifiant de séquence 0 à 9 au-delà d'une phrase, bits de remplissage sur la dernière ; canal A ou B.
- Périodes de la classe A (tableau 1 de la M.1371-5) : mouillé ou amarré ≤ 3 nd : 3 min (> 3 nd : 10 s) ; 0–14 nd :
  10 s (3⅓ s en changeant de route) ; 14–23 nd : 6 s (2 s) ; > 23 nd : 2 s ; message 5 : 6 min. « Changeant de
  route » : ESTIME |ROT| ≥ 10°/min (5° en 30 s, seuil de l'indicateur de giration du message 1) ; la règle exacte
  est dans l'IEC 61993-2.
- MMSI fictifs : MID 227 (France) + 6 chiffres tirés du SHA-256 du nom du navire (ESTIME : aucun MMSI réel attribué ;
  déterministe d'une session à l'autre).
- Contrôles sur valeurs publiées : les deux exemples AIS de la documentation gpsd (types 1 et 5) se décodent aux
  valeurs publiées (MMSI 477553000, statut 5, cap 181, seconde 15 ; MMSI 369190000, MT.MITCHELL, WDA9674, SEATTLE,
  90/90/10/10, 6,0 m) et **se recodent au caractère près** ; sommes de contrôle connues (GGA, RMC, VTG de DePriest ;
  ZDA, MWV de « NMEA Revealed » ; bloc d'étiquette de gpsd) retrouvées.

## 7. Câblage (agent principal)

- `publication.py` construit `verite` (§ 3 du contrat), appelle `capteurs.mesurer(verite, instruments_en_service,
  declinaison, deviation)` par navire et par pas d'émission ; `nmea.phrases_a_emettre(mesures, pas, dt, cotes)` puis
  `Emetteur450.datagrammes(...)` (un émetteur par navire, pour ses compteurs) ; AIS : `charge_ais_position` +
  `phrases_ais(..., propre=True)` à la période `periode_ais_classe_a`, message 5 toutes les `PERIODE_AIS_STATIQUE`.
- navire.toml : `[compas] deviation_A … deviation_E` (degrés) ; zone.toml : `[magnetisme] declinaison, annee,
  variation_annuelle` (valeurs de la carte marine de la zone, sourcées).

## Références

### Documents utilisés
- NMEA — *NMEA 0183, Standard for Interfacing Marine Electronic Devices*, version 4.11 (2018) : formats des phrases
  GGA, RMC, VTG, ZDA, HDT, ROT, HDG, VBW, DPT, DBT, MWV, MWD, RSA, XDR, blocs d'étiquette (texte payant non consulté
  ici : formats relevés d'après les descriptions publiques ci-dessous, à vérifier sur la norme).
- IEC 61162-450:2018 (éd. 2) — *Maritime navigation and radiocommunication equipment and systems — Digital
  interfaces — Part 450: Multiple talkers and multiple listeners — Ethernet interconnection* : en-tête « UdPbC »,
  blocs d'étiquette s: et n:.
- ITU-R M.1371-5 (2014) — *Technical characteristics for an automatic identification system using time division
  multiple access in the VHF maritime mobile frequency band* : messages 1 et 5, tableau 1 des cadences, ROT_AIS.
- E. S. Raymond — *AIVDM/AIVDO protocol decoding*, documentation gpsd. https://gpsd.gitlab.io/gpsd/AIVDM.html
- E. S. Raymond — *NMEA Revealed*, documentation gpsd. https://gpsd.gitlab.io/gpsd/NMEA.html
- D. DePriest — *NMEA data*. https://www.gpsinformation.org/dale/nmea.htm
- Documentation de la bibliothèque pyais (valeurs décodées des exemples gpsd). https://github.com/M0r13n/pyais
- N. Bowditch — *The American Practical Navigator* (NGA Pub. 9), chapitre du compas magnétique : coefficients A à E.
- NGA — *Handbook of Magnetic Compass Adjustment* (2004).
- Royaume-Uni, Ministry of Defence — *Admiralty Manual of Navigation*, vol. 1.

### Documents utiles
- IEC 61162-1:2016 (équivalent IEC de la NMEA 0183) et IEC 61162-2 (liaison rapide, cadences de cap).
- IEC 61993-2 — AIS de classe A : définition du changement de route pour les cadences réduites.
- Airmar — *WeatherStation PB200, manuel technique* : phrases XDR PTCH/ROLL (convention de signe à confirmer).
- OpenCPN — documentation des entrées NMEA 0183 (UDP, sources multiples).
- NOAA / BGS — *World Magnetic Model* : déclinaison et variation annuelle de la zone de Calais.
