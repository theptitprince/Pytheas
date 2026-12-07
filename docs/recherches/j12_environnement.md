<!-- ETDEL © 2026 — note de recherche J12 : environnement (marée, courants de marée, zones, rafales, effet de berge) -->
# J12 — Environnement (0.22.0)

Note de travail (03/11/2026). Rien n'est reconstitué de mémoire : chaque valeur vient d'une source citée, d'un
calcul fait sur des données ouvertes figées (marqué CALCUL), ou elle est marquée ESTIME avec sa méthode. Questions
244 à 260 (`docs/questions_en_attente.md`). Ne pas utiliser pour la navigation.

## 1. Ce que fait le serveur (architecture)

- **Fournisseur d'environnement J12** (`pytheas/serveur/environnement/champs.py`, `EnvironnementZone`, choisi par
  `scenario.exercice.fournisseur_environnement` pour tout exercice de la 0.22.0) : fonction pure du pas et de l'état
  (t = début de l'exercice en UTC + pas × dt ; l'heure d'éclairage n'y entre pas). Par navire et par pas :
  - **hauteurs d'eau** aux cinq points de carène et aux 77 points du profil de berge = cote au ZH de référence de la
    zone + marée au milieu du navire (la marée varie sur des dizaines de kilomètres, pas sur la longueur d'un navire),
    au moins 0 ;
  - **marée** : niveau IGN69 des ports (prédicteur harmonique, f et u figés au début de l'exercice ; ports rattachés
    de la Seine) interpolé par l'inverse du carré de la distance aux trois ports les plus proches (poids calculés une
    fois sur une grille de 500 m ; ESTIME : aucune surface de marée ouverte entre marégraphes) ;
  - **courant** = courant de marée de l'atlas au milieu (repéré sur l'étale du port de référence et le coefficient,
    rotation de −γ vers le repère de calcul) + courant réglé (remplacé dans une zone de l'instructeur) ;
  - **vent** = vent réglé (remplacé dans une zone) + **rafale** du navire (`rafales.Rafales`, graine tirée de la graine
    du scénario, du nom du navire et d'un code de sous-système : SeedSequence, § 4.8) ;
  - **masse volumique** de l'eau (points de la Seine) et enfoncement en eau moins dense, compté comme une baisse de la
    hauteur d'eau sous le navire (ESTIME : ΔT = d·(C_b/C_wp)·(ρ_zone/ρ − 1), C_wp ≈ (1 + 2·C_b)/3).
  Le dernier résultat de chaque navire est gardé (clé : pas, eta, réglages) : la publication et le pas suivant le
  redemandent. Sans marée variable, sans atlas, sans zone et sans rafale, le calcul est celui du fournisseur uniforme
  au bit près (essai `test_sans_rafale_ni_maree_ni_zone_le_vent_est_celui_du_fournisseur_uniforme`).
- **Zones de l'instructeur** (`types.ZoneEnvironnement`, `Monde.regler_zones`, `zones_effectives`,
  `TransitionZone`) : le jeu complet, accepté au début du pas suivant, journalisé (`journal_zones`, genre « zones » du
  journal des ordres), rejoué ; une zone nouvelle apparaît, une zone retirée disparaît, une zone changée fait les deux,
  en 60 s (la rampe du vent réglé) ; au pas 0 d'un exercice lancé en pause, sans rampe. Composition dans l'ordre des
  zones : poids = intensité × raccord linéaire sur la bordure intérieure (défaut 500 m, ESTIME), v ← v + w·(v_zone − v)
  sur les vecteurs, sur le coefficient d'extinction (visibilité, loi de Koschmieder comme sa rampe) et sur le facteur
  de rafale ; c'est la position du milieu du navire qui décide.
- **Facteur de rafale** dans les réglages (`ReglagesEnvironnement.facteur_rafale`, rampe linéaire de 60 s,
  journalisé hors défaut) ; défaut 1,23 pour un exercice de la 0.22.0 (`[environnement] rafales`), 1 (aucune rafale)
  pour un réglage sans facteur et au rejeu d'une session antérieure.
- **Effet de berge** : module « berge » du registre (après « coque »), créé pour tout navire ; il lit le profil de
  hauteurs d'eau ; nul au bit près sans profil (banc d'essais, zone sans fond) ou sans berge (§ 5).
- **Lune** (`pytheas/commun/lune.py`, question 90) : formules de faible précision de l'*Astronomical Almanac* (les
  mêmes que le poste avant J12), publiée dans `etat`, `monde` et `instruments`.
- **Compatibilité** : `charger_exercice(..., environnement_j12=False)` (rejeu d'une session antérieure à la 0.22.0) :
  fournisseur uniforme, marée fixe, aucune rafale, profil de berge absent (module berge sans effet) : la session se
  rejoue telle qu'elle a été jouée. Un scénario qui écrit `[environnement] maree_m` garde sa marée fixe (sans courant
  de marée). La date de `--debut` va à l'exercice entier (marée, courants, soleil, Lune), notée dans session.json
  (`date_exercice`) et reprise par le rejeu.
- **Atelier** : `python -m pytheas.outils.construire_zone --zone <zone> --parties maree`
  (`pytheas/outils/maree_zone.py`) : analyse harmonique de chaque port de `[[maree.ports]]`, validation sur une autre
  période, atlas des courants rééchantillonnés dans le plan de la zone, mentions de source, dans `paquet/maree/`
  (`constantes.json`, `champ_atlas.npz`, `rapport_maree.txt`) ; 3 s par zone.
- **Poste instructeur** (message `champs`, toutes les 2 s ; `marees`, au lancement et toutes les 10 min de
  l'exercice ; seulement au poste qui les demande, `bonjour.champs`) : grille de l'emprise (au plus 1 600 cases ;
  1 700 m en baie de Seine), courant, vent, marée, ports, coefficient, grandeurs locales et efforts par module de chaque
  navire (X, Y, N : mode labo et contrôle de la physique), zones en vigueur, sources ; courbes de marée de −6 h à +18 h.
  Jamais aux cabines hors mode labo (règle 4) : les cabines lisent l'environnement par leurs instruments (anémomètre
  au vent local, rafale comprise ; sondeur à la vraie hauteur d'eau ; loch) et par la vue (`monde.navires[].maree`,
  niveau de la mer de la vue 3D ; `visibilite`, brume locale).

## 2. Marée et courants de marée (sources, méthodes, validation)

### 1. Sources téléchargées (données ouvertes, aucun compte, aucun exécutable, données figées)

| Source | Dossier `donnees/telechargements/` | Licence | Taille | Contenu |
|---|---|---|---|---|
| REFMAR (SHOM ; marégraphes RONIM et partenaires HAROPA PORT Rouen), service public de la visionneuse data.shom.fr : `https://services.data.shom.fr/maregraphie/observation/json/<id>?sources=<s>&dtStart=…&dtEnd=…` (31 jours au plus par requête : un JSON par mois) | `shom_refmar/` (340 fichiers) | Licence Ouverte 2.0 ; citation « REFMAR, https://dx.doi.org/10.17183/REFMAR » | 54 Mo | Source 4 « validées horaires » (filtre de Vondrak, SHOM) de déc. 2022 à déc. 2024, source 3 « validées temps différé » (10 min) en 2024 : Calais (55), Dunkerque (2), Boulogne-sur-Mer (111), Le Havre (4), Ouistreham (311), Cherbourg (13), Brest (3), Balise A (386) ; Honfleur (385) de juin 2024 à février 2026 ; Fatouville (4201) de mars 2025 à février 2026. Hauteurs au-dessus du ZH du port, UTC (vérifié : une requête avec décalage horaire rend des heures UTC ; aucune heure manquante au passage à l'heure d'été) |
| BODC, UK National Tide Gauge Network, ERDDAP public `https://erddap.bodc.ac.uk/erddap/tabledap/DOV_ukcff_4010_001` | `bodc_douvres/` | Open Government Licence v3 | 2,5 Mo | Douvres, quart d'heure, contrôle en temps différé (L2), deux bulleurs (ASLVBG01, ASLVBG02) et leurs drapeaux ; avril 2022 – décembre 2024 ; au-dessus de l'Admiralty Chart Datum (ACD = ODN − 3,67 m, fiche BODC du marégraphe, nodb 277308), GMT. Beaucoup de valeurs marquées « M » (improbable) : en 2023, janvier à septembre utilisables ; en 2024, mars, avril et août à décembre |
| SHOM, *Atlas de courants de marée 2D au format netcdf*, édition 2026 : Pas de Calais (500 m ; Dunkerque, Calais, Boulogne 250 m) et Baie de Seine (500 m ; Le Havre 250 m) | `shom_atlas_courants_2d/` (archives .7z et `extrait/`) | Licence Ouverte 2.0 ; citation « Shom, 2026. Atlas de courants de marée 2D au format netcdf, https://dx.doi.org/10.17183/ATLASCOURANTS2D_NETCDF » | 86 + 94 Mo (archives), 364 Mo extraits | U, V de surface (m/s), coefficients 45 (morte-eau moyenne) et 95 (vive-eau moyenne), pas de 5 min de −6 h à +6 h autour de l'étale du port de référence du fichier : PM Calais (500 m et Calais 250 m), PM Dunkerque, PM Boulogne, **PM Cherbourg** (Baie de Seine 500 m), **BM Le Havre** (Le Havre 250 m). Modèles « Calais_3d-2010 » et « BaieDeSeine_3D-2011 » |
| SHOM, *Surfaces BathyElli v2.1* (ZH / ell et NM / ell), 2023 | `shom_bathyelli/` | Licence Ouverte 2.0 ; « Shom, 2023. Surfaces BATHYELLI 2.1 » | 2,4 + 2,4 Mo (archives), 14 Mo extraits | Points épars (lon, lat, hauteur ellipsoïdale RGF93 v2, incertitude 1σ), eaux françaises seulement, ~4 300 points par zone |

Total téléchargé : 0,24 Go (0,6 Go avec les extraits). Liens des pages : https://data.shom.fr/donnees/refmar ; https://www.data.gouv.fr/datasets/atlas-de-courants-de-maree-2d-au-format-netcdf ; https://www.data.gouv.fr/datasets/surfaces-bathyelli-v2-1-1 ; https://erddap.bodc.ac.uk/erddap/tabledap/DOV_ukcff_4010_001.html. Chaque dossier a son `source.toml` (SHA-256 de chaque fichier, vérifié à chaque lecture).

Lecture des atlas : netCDF-4 = HDF5. h5py n'a pas de roue pour Python 3.15 et le code tiers n'a pas été exécuté ; un lecteur HDF5 minimal (numpy + zlib) est écrit dans `pytheas/outils/maree_donnees.py` (`FichierHdf5`) et lit les six fichiers des atlas (groupes et attributs denses, tableaux fixes, deflate + shuffle).

### 2. Méthodes

- **Constituants** (`pytheas.commun.maree.CONSTITUANTS`, 43 ondes) : M2, S2, N2, K2, K1, O1, ondes de petits fonds M4, MS4, MN4, M6, 2MS6, 2MN6, MK4, SN4, S4, MSN6, 2SM6, M8, 3MS8, M3, MK3, MO3, SK3, 2SM2, puis L2, MU2, NU2, 2N2, LAMBDA2, T2, R2, P1, Q1, J1, OO1, 2Q1, SIGMA1, RHO1, SA, SSA, MF, MM, MSF. Nombres de Doodson et phases de base : Foreman (1977) ; vitesses calculées depuis les longitudes moyennes de Meeus (1998), égales aux valeurs publiées de la NOAA à 10⁻⁵ °/h près (SA suit Foreman et T_TIDE, année anomalistique ; la NOAA prend l'année tropique). MO3 retenue, 2MK3 exclue (même fréquence).
- **Arguments astronomiques** : s, h, p, N, p1 de Meeus (1998, chap. 22 et 47 ; aussi dans la documentation FES du CNES), τ = 15°·UT + h − s ; ΔT négligé (0,02° sur M2). Contrôle : exemple 47.a de Meeus (L′ et D à 2·10⁻⁴°).
- **Corrections nodales** : Schureman (1958), formules 73 à 78, 149, 215, 227, 235 (I, ν, ξ, ν′, 2ν″, R et 1/Ra de L2) ; ondes composées : produit des f, somme des u. Contrôles : extrêmes du cycle nodal (Pugh 1987, tableau 4.3 : f(M2) 0,963–1,037, f(O1) 0,806–1,183, f(K1) 0,882–1,113, f(K2) 0,748–1,317) et dates (N = 0 en 2006, N = 180° fin 2015).
- **Analyse** (`pytheas/outils/maree_analyse.py`) : moindres carrés ordinaires (`numpy.linalg.lstsq` sur les équations normales cumulées par blocs), f et u calculés à chaque instant (pas de correction nodale a posteriori), trous non comblés, critère de Rayleigh (critère 1, Z0 compté comme onde de fréquence nulle), Nyquist. Un an et quatre jours d'observations horaires (29/12/2022 – 31/12/2023) : 43 ondes ; Fatouville (9,5 mois) et Douvres (9 mois) : T2, SA, R2 écartés.
- **Validation** (autre année, observations validées 10 min, ou 15 min à Douvres) : écart prédiction − observation ; PM et BM principales prédites (dans une tenue du plein ou une double PM, la plus haute, deux PM à moins de 3 h n'en font qu'une) appariées aux extrêmes observés (maximum à ±2 h puis parabole des moindres carrés à ±45 min).
- **Prédicteur** (`Predicteur`) : f et u figés à l'instant de référence (écart < 1 mm sur une journée), un cosinus et un sinus par onde puis produit matrice-vecteur : 3,5 µs par appel pour 7 ports et 43 ondes ; identique au bit près, picklable.
- **Courants** (`ChampAtlas`, `ReperageAtlas`) : grille régulière du plan de calcul (250 m, échéances toutes les 30 min) ; chaque case suit l'étale de son port de référence (PM ou BM prédite par les constantes du port) ; interpolation linéaire en heure et en coefficient (méthode d'emploi des atlas du SHOM), bilinéaire en position ; 0,1 à 0,3 ms par appel. **Coefficient** : marnage semi-diurne à Brest (deux fois l'enveloppe des seules ondes semi-diurnes à la PM) ramené linéairement à 45–95 par les marnages moyens de morte-eau et de vive-eau des RAM 2025 (Brest : PMVE − BMVE = 5,90 m, PMME − BMME = 2,80 m ; ESTIME). Contrôle contre les coefficients du SHOM publiés (maree.info, vive-eau du 9 au 14 mars 2024) : 96/103/109/113/115/115/113/110/104/98 contre 97/104/110/114/116/116/115/111/106/99, soit 1 à 2 points d'écart.
- **BathyElli** (`pytheas/outils/bathyelli.py`) : point le plus proche (pas d'interpolation, pour garder les sauts de ZH entre zones de marée) ; ZH_local (IGN69) = NM (IGN69, des RAM au port voisin) − (NM − ZH)_BathyElli. Contrôle aux ports des RAM : 1 cm (Le Havre), 5 à 9 cm (Calais, Dunkerque, Boulogne, Antifer), 13 cm (Ouistreham), 27 cm (Honfleur : le point voisin, à 230 m, est dans une autre zone de l'estuaire). Aucun point côté anglais (Douvres à 16 km du plus proche).

### 3. Validation chiffrée (prédiction − observation, année non analysée)

| Port | Analyse | Ondes | M2 (m, G°) | Z0 (m IGN69) | RMS h (m) | PM heure moy / σ / max (min) | PM haut. moy / σ / max (m) | BM heure moy / σ / max (min) | BM haut. moy / σ / max (m) | PM / BM appariées |
|---|---|---|---|---|---|---|---|---|---|---|
| Calais | 2023 (368 j) | 43 | 2,516 / 339,8 | +0,702 | 0,239 | +0,1 / 9,7 / 40 | +0,02 / 0,23 / 0,80 | −2,5 / 9,1 / 37 | +0,02 / 0,23 / 0,89 | 704 / 704 |
| Dunkerque | 2023 | 43 | 2,185 / 351,4 | +0,692 | 0,244 | +2,7 / 9,7 / 38 | +0,01 / 0,23 / 0,78 | −4,1 / 10,7 / 46 | +0,04 / 0,23 / 0,96 | 702 / 701 |
| Boulogne-sur-Mer | 2023 | 43 | 2,982 / 328,5 | +0,726 | 0,249 | +1,8 / 8,3 / 27 | +0,01 / 0,23 / 0,81 | −0,2 / 7,8 / 35 | +0,02 / 0,25 / 1,12 | 707 / 707 |
| Douvres | janv.–sept. 2023 (273 j) | 40 | 2,269 / 331,2 | +0,557 (ZH ESTIME) | 0,229 | −0,7 / 8,2 / 51 | −0,03 / 0,22 / 0,72 | −0,3 / 10,3 / 39 | −0,08 / 0,21 / 0,77 | 301 / 327 |
| Le Havre | 2023 | 43 | 2,621 / 285,1 | +0,670 | 0,246 | −9,7 / 34,6 / 109 | +0,04 / 0,22 / 0,81 | +2,5 / 9,1 / 48 | −0,01 / 0,26 / 2,89 | 697 / 708 |
| Balise A | 2023 | 43 | 2,672 / 285,1 | +0,665 | 0,233 | −9,2 / 41,1 / 134 | +0,06 / 0,23 / 0,83 | +4,0 / 12,7 / 114 | −0,01 / 0,25 / 1,05 | 703 / 710 |
| Honfleur | 06/2024–06/2025 (372 j) | 43 | 2,675 / 288,5 | +0,730 | 0,241 | −2,9 / 53,1 / 142 | +0,13 / 0,21 / 1,30 | +1,3 / 13,9 / 53 | −0,04 / 0,27 / 0,84 | 465 / 479 |
| Fatouville | 03–12/2025 (291 j) | 40 | 2,662 / 291,3 | +0,774 (ZH = CMH, −4,38 m IGN69, ESTIME) | 0,305 | +12,3 / 47,3 / 150 | 0,00 / 0,23 / 1,42 | +4,8 / 17,8 / 53 | −0,16 / 0,29 / 0,84 | 97 / 110 |
| Ouistreham | 2023 | 43 | 2,567 / 280,6 | +0,698 | 0,199 | +2,0 / 31,6 / 123 | +0,06 / 0,20 / 0,76 | +2,4 / 9,2 / 48 | −0,04 / 0,21 / 0,84 | 704 / 632 |
| Cherbourg | 2023 | 43 | 1,859 / 228,1 | +0,661 | 0,178 | +2,0 / 6,8 / 23 | +0,01 / 0,17 / 0,56 | +1,9 / 6,2 / 40 | 0,00 / 0,17 / 0,66 | 707 / 707 |
| Brest | 2023 | 43 | 2,046 / 108,3 | +0,640 | 0,172 | −0,6 / 4,3 / 20 | −0,02 / 0,17 / 0,68 | 0,0 / 3,6 / 17 | 0,00 / 0,17 / 0,67 | 666 / 666 |

Validation : 2024 (Honfleur : 06/2025–02/2026 ; Fatouville : janvier–février 2026 ; Douvres : mois utilisables de 2024). Les écarts de hauteur (RMS 0,17 à 0,25 m, maximum 0,6 à 1,4 m) sont surtout météorologiques (surcotes et décotes absentes d'une prédiction astronomique). Le maximum de 2,9 m (BM du Havre) et de 4,5 m (hauteur au Havre) vient de valeurs isolées aberrantes des données validées du Havre en 2024. Écart type de l'heure de PM : 4 min à Brest, 7 min à Cherbourg, 8 à 10 min de Boulogne à Dunkerque ; de 30 à 55 min au Havre, à Ouistreham et dans l'estuaire : tenue du plein (la PM y est un plateau de 2 à 3 h, son heure est mal définie ; la BM y reste à 9–18 min). Seine (Honfleur, Fatouville) : résidus plus forts (Fatouville RMS 0,31 m, BM prédites 0,16 m trop basses en janvier–février 2026, période de crue d'hiver), effet du débit de la Seine non modélisé ; l'analyse d'une année l'inclut seulement en moyenne.

Constat à verser à la question ODN → IGN69 (Douvres) : sur 3 653 heures communes de janvier à septembre 2023, le niveau moyen est à +0,673 m IGN69 à Calais et à +0,201 m ODN à Douvres ; si la surface moyenne est la même des deux côtés du détroit, IGN69 − ODN ≈ +0,47 m, au lieu des +0,39 m ESTIME de J11c (ZH de Douvres −3,20 m IGN69 au lieu de −3,28 m). Non tranché : la topographie dynamique moyenne entre les deux rives n'est pas connue ici.

Sorties réelles (hors paquets) : `donnees/maree/constantes_ports.json` et `rapport_analyse.txt` (11 ports) ; `donnees/maree/<zone>/maree/{constantes.json, rapport_maree.txt, champ_atlas.npz}` pour calais (1,1 Mo), pas_de_calais (17 Mo), baie_de_seine (11 Mo).

### 4. Ce qui manque dans les données ouvertes

- **Champ harmonique de courant** (constantes u, v par onde sur une grille) : non trouvé en accès ouvert sans compte. Les atlas harmoniques PREVIMER/MARC de l'Ifremer (Tidal ToolBox, 38 ondes, Manche Est ; Pineau-Guillou et al. 2013) existent mais leur diffusion n'a pas été trouvée (non vérifié plus avant) ; le hindcast « CurviSeine » de l'estuaire (catalogue géOrchestra) n'a pas été examiné. Seuls les atlas horaires du SHOM (états moyens 45 et 95) sont pris.
- **Courants en Seine à l'Est de 0,48 E** (Tancarville, Port-Jérôme, Caudebec) : aucun atlas ; courant nul dans le champ.
- **Hauteurs en Seine en amont de Fatouville** : Tancarville, Caudebec, La Roque, Vatteville, Duclair ne sont pas dans REFMAR (ni actifs ni historiques) ; les marégraphes de HAROPA PORT sont publiés par Hub'Eau (§ 3, licence non précisée). Antifer (6368) n'a que des données brutes (non validées) : non prises.
- **Fatouville** : zéro des mesures « zéro hydrographique » sans cote IGN69 publiée (hors RAM).
- **Prédictions officielles** (annuaire du SHOM, maree.shom.fr, données « Prédictions de marée » de la visionneuse avec clé) : sous licence non ouverte, non téléchargées ; seuls quelques coefficients publiés ont été lus pour contrôle. Les prédictions de la NTSLF (Douvres, 28 jours) sont chargées dynamiquement : non lues.
- **Téléchargement groupé REFMAR** (formulaire de la visionneuse) : demande un nom et une adresse électronique ; non utilisé (le service d'observations public suffit).

### Sources de cette section
Documents utilisés :
- Schureman, P., 1958. *Manual of Harmonic Analysis and Prediction of Tides*, US Coast and Geodetic Survey, Special Publication 98 (formules nodales).
- Foreman, M. G. G., 1977 (révisé 2004). *Manual for Tidal Heights Analysis and Prediction*, Pacific Marine Science Report 77-10, Institute of Ocean Sciences (Doodson, phases).
- Pawlowicz, R., Beardsley, B., Lentz, S., 2002. Classical tidal harmonic analysis including error estimates in MATLAB using T_TIDE. *Computers & Geosciences* 28, 929–937.
- Codiga, D. L., 2011. *Unified Tidal Analysis and Prediction Using the UTide Matlab Functions*, GSO Technical Report 2011-01, University of Rhode Island.
- Meeus, J., 1998. *Astronomical Algorithms*, 2e éd., Willmann-Bell (chap. 22 et 47).
- Pugh, D. T., 1987. *Tides, Surges and Mean Sea-Level*, Wiley (tableau 4.3).
- Simon, B., 2007. *La marée océanique côtière*, Institut océanographique / SHOM.
- CNES/AVISO, documentation FES : *Astronomical Angle Computation* et *Nodal Corrections*, https://cnes.github.io/aviso-fes/theory/ (formules de Schureman, constantes).
- NOAA CO-OPS, constantes harmoniques de la station 8518750 (vitesses), https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/8518750/harcon.json.
- SHOM — REFMAR, https://data.shom.fr/donnees/refmar, DOI 10.17183/REFMAR ; fiches des marégraphes (`/maregraphie/service/completetidegauge/<id>`).
- SHOM, 2026 — Atlas de courants de marée 2D au format netcdf, DOI 10.17183/ATLASCOURANTS2D_NETCDF ; descriptif de contenu du produit.
- SHOM, 2023 — Surfaces BathyElli v2.1, descriptif de contenu (mars 2023).
- SHOM — Références Altimétriques Maritimes, édition 2025 (RAM).
- BODC — UK National Tide Gauge Network, Dover (DOV_ukcff_4010_001) ; fiche du marégraphe https://www.bodc.ac.uk/data/documents/nodb/277308/.
- maree.info — coefficients 2024 (prédictions officielles du SHOM), consultés pour contrôle.

Documents utiles :
- Pineau-Guillou, L., et al., 2013. Atlas harmoniques de hauteurs et de courants de marée (PREVIMER), Journées REFMAR 2013, https://refmar.shom.fr/sites/default/files/2024-07/Pineau-Guillou%26al_Journees-REFMAR-2013.pdf.
- The HDF Group — *HDF5 File Format Specification*, version 3.0 (lecteur minimal).
- IGN — grille de conversion altimétrique RAF20 (géoïde) pour un raccord ZH ↔ IGN69 par BathyElli sans les RAM.
- GIP Seine-Aval — observations et modèles de l'estuaire (marégraphes de la Seine).

## 3. Seine en amont de Honfleur, eau de la Seine, bassins à flot

Emploi dans Pytheas : ports rattachés `[[maree.rattaches]]` de la zone `baie_de_seine` (Tancarville, Petiville (Saint-Léonard), Aizier, Vatteville, Caudebec : retards et hauteurs des PM et BM par rapport à Fatouville, méthode des concordances, `PortRattache`) ; masses volumiques `[[eau.masses_volumiques]]` (Balise A 1 017,9 ; Fatouville 1 006,8 ; Tancarville 1 001,4 ; Vatteville et Caudebec 999,1 kg/m³ à 15 °C) ; bassins du port Est de Dunkerque à 5,30 m (`[[maree.bassins]]`). Contrôle de la propagation (26/11/2026, vives-eaux) : basse mer du Havre 1,70 m à 5 h 30, de Tancarville 1,93 m vers 6 h 30, de Caudebec 3,25 m vers 8 h ; montée de Caudebec de 3,25 à 8,37 m en 3 h 30, descente sur plus de 7 h (onde déformée, montée courte).

Règle suivie : chaque valeur vient d'une source citée ; les valeurs que j'ai **calculées** moi-même à partir de mesures ouvertes sont marquées CALCUL (méthode et données décrites) ; les lectures de tableaux publiés en image sont marquées « tableau image » ; ce qui vient d'un extrait de moteur de recherche sans relecture du document est marqué NON VÉRIFIÉ. Aucun compte, aucune connexion, aucun exécutable. Fichiers de travail (hors dépôt) : `scratchpad/seine_pdf/` (PDF et textes extraits), `scratchpad/hubeau_seine/` (JSON Hub'Eau et REFMAR), `scratchpad/outils/` (scripts stdlib : `pdf_images.py`, `hubeau_seine.py`, `havre_ref.py`).

---

### 3.0 Découverte principale : les marégraphes HAROPA de la Seine sont en accès ouvert (Hub'Eau)

La note marée disait « aucune donnée ouverte de marégraphe en amont de Fatouville ». C'est faux : les 16 marégraphes de HAROPA PORT | ROUEN sont publiés comme « stations partenaires » dans la PHyC (Vigicrues / Hydroportail) et diffusés par l'API **Hub'Eau Hydrométrie**, sans clé ni compte.

- Service : `https://hubeau.eaufrance.fr/api/v2/hydrometrie/observations_tr?code_entite=<code>&grandeur_hydro=H&size=20000&sort=asc&format=json` (référentiel : `.../referentiel/stations?bbox=0.3,49.25,1.2,49.6`).
- Contenu : hauteur H en **mm**, pas de **5 min**, heures **UTC** (`Z`), statut « Brute », qualification « Non qualifiée », `code_systeme_alti_serie` = 31 ; **historique glissant d'un mois seulement** (« maintient un historique d'un mois », page de l'API). Pour constituer un an il faut interroger chaque mois (ou chercher l'export Hydroportail, non testé : la page de station montre un lien « Se connecter » et ne dit pas si l'export demande un compte).
- Licence : la fiche data.gouv du service dit « Licence non renseignée », accès « Ouvert » ; la fiche Hydroportail de chaque station : « HAROPA PORT | ROUEN est producteur et propriétaire des données », droit de publication « Public ». **Statut à faire confirmer avant de livrer des données dérivées dans un paquet** (question à verser dans `docs/questions_en_attente.md`).
- **Zéro des hauteurs** : sur la journée du 20/10/2026, la série Hub'Eau de Fatouville (H700011001) est **identique au millimètre et à la minute** (288 valeurs, écart 0,000 m) à la série REFMAR source 1 de Fatouville (id 4201) : même capteur, même zéro. Le rapport SYNAPSES 2023 (GIP Seine-Aval, p. 10) dit que les hauteurs HAROPA (Balise A, Fatouville, Tancarville, Val-des-Leux, Rouen) sont « exprimées en m CMH ». La fiche Seine-Aval « La marée dans l'estuaire » (p. 3, renvoi de la figure 4) : « Cote Marine du Havre (CMH) : plan de référence des cartes marines se situant à −4.38 m par rapport au zéro NGF (1969) ». RAM 2025 : ZH Le Havre = −4,375 m IGN69, ZH Honfleur = −4,379, ZH Balise A = −4,38. **Déduction (à confirmer)** : le zéro de Fatouville est la CMH, soit ≈ −4,38 m IGN69, ce qui comble le manque « Fatouville : ZH sans cote IGN69 » de la note marée ; tous les marégraphes HAROPA de la Seine (même producteur, même code de système 31) seraient sur ce même zéro, donc **comparables directement au ZH du Havre (à 1 cm près)**.

Positions publiées (référentiel Hub'Eau / Sandre, WGS84) :

| Marégraphe (Hub'Eau) | Code | Lat. N | Long. E | PK publié |
|---|---|---|---|---|
| Fatouville-Grestain | H700011001 | 49,430802 | 0,318479 | 350 (SYNAPSES 2023, fig. 10) |
| Tancarville | H514011001 | 49,476891 | 0,467193 | 337,8 (fasc. 3.5 p. 14) ; 338 (SYNAPSES p. 17) ; 340 (ARTELIA 2013 tabl. 2) |
| Petiville [St-Léonard] | H512014001 | 49,460253 | 0,549723 | — |
| Aizier | H512013001 | 49,432188 | 0,624560 | — |
| Vatteville-la-Rue | H512012001 | 49,480353 | 0,669242 | ≈ 313 (SYNAPSES p. 17 : « pk 313 (Vatteville-la-Rue) ») |
| Caudebec-en-Caux | H512011001 | 49,523623 | 0,714336 | — |
| Heurteauville | H510012001 | 49,448052 | 0,815662 | 297,6 (fasc. 3.5 p. 14) |
| Mesnil-sous-Jumièges | H510011001 | 49,413144 | 0,866920 | — |
| Duclair | H505104001 | 49,480418 | 0,874163 | — |
| Mauny [Val-des-Leux] | H505013001 | 49,402452 | 0,921635 | — |
| La Bouille | H505012001 | 49,353873 | 0,928108 | — |
| Petit-Couronne | H505011001 | 49,385761 | 1,011848 | — |
| Rouen | H503011001 | 49,443323 | 1,071962 | 243,7 (fasc. 3.5 p. 14) |
| Oissel / Elbeuf / Pont-de-l'Arche | H501012001 / H501011001 / H327000101 | — | — | Elbeuf 218,8 |

Autres PK publiés : Balise A 364,8 (RAM : « PK 364,775 »), Honfleur 355,85 (RAM « PK 355,850 »), Vieux-Port 325 (SYNAPSES p. 17), Vernon 150. PK comptés depuis Paris (Grasso et al. 2018, légende fig. 2). Port-Jérôme / Lillebonne : pas de marégraphe ; le plus proche est Petiville [St-Léonard] ; aucune valeur publiée propre.

---

### 3.1 Propagation de la marée en amont de Honfleur

#### 1.1 Valeurs publiées (textes lus)

| Grandeur | Valeur | Source exacte |
|---|---|---|
| Durée de propagation embouchure → Rouen | « en moyenne six heures » | GIP Seine-Aval, fiche *La marée dans l'estuaire de la Seine*, p. 2 |
| Marnage moyen vive-eau | « supérieur à 7 m à l'embouchure et atteint 3.5 m à Rouen » | idem, p. 3 |
| Marnage moyen morte-eau | « 3 m à l'embouchure et 2 m à Rouen » | idem, p. 3 |
| Marnage maximal / Poses | « jusqu'à 8 m au Havre », « 3 m à Rouen et quelques décimètres à Poses » | idem, p. 4 |
| Tenue du plein à l'embouchure | plus de 2 h, double plein possible en vive-eau | idem, p. 2 |
| Point caractéristique (croisement des BM de VE et de ME) | entre PK 280 et 310 ; en amont, la BM la plus basse est atteinte en **morte-eau** (stockage en vive-eau) | idem, p. 3 |
| Influence du débit | niveau moyen plus haut en crue, plus bas en étiage (fig. 4 : débits 400 et 1 600 m³/s, PK 219–365, statistiques 1990–1999, figure vectorielle non chiffrable ici) | idem, p. 3 |
| Surcotes | 20 à 30 cm courantes, 50 cm voire 1 m exceptionnelles | idem, p. 2 |
| Surcote de vent à Tancarville | ≈ 40 cm pour 27,7 m/s de 230° au Cap de la Hève | ARTELIA/GIPSA 2013, § calage, tabl. 2 |
| Niveaux de PM de période de retour (cm CMH) | Le Havre : 1 an 864, 10 ans 888, 100 ans 916 ; Rouen 10 ans 979 (texte : 9,79 m) ; Tancarville 1 000 ans 10,30 m | GIP Seine-Aval, fascicule 3.5 *Les niveaux d'eau*, p. 14–15, tableau « Période de retour » |
| Quantiles annuels des hauteurs (cm CMH, années hydrologiques 1984/85–2021/22) | Balise A p5 ≈ 150–185, p95 ≈ 760–790 ; Tancarville p5 218–288, p95 780–810 ; Rouen p5 437–523, p95 737–868 | GIP Seine-Aval, *Bilan SYNAPSES 2023*, annexes 9, 11, 13 (tableaux image, lus) |

**NON VÉRIFIÉ** (extrait de moteur de recherche ; le document a été retiré du site de la DREAL Normandie, page 404 ; l'archive web n'a pas pu être lue) : DREAL Normandie, *Prévision des inondations en zone estuarienne – Seine*, CIC du 15/07/2015 : marnages pour Q = 250 m³/s, coefficient 110 : Le Havre 7,7 m, St-Léonard 5,9 m, Caudebec 5,0 m, Rouen 3,5 m ; coefficient 90 : 6,5 / 5,4 / 4,5 / 3,4 m ; « PM au Havre environ 6 h avant le marégraphe de Rouen ». À ne pas utiliser sans relecture du document.

**Constantes harmoniques publiées (M2, S2, M4…) en amont de Honfleur : non trouvées** dans un document ouvert (Le Floch 1971, Avoine 1981, Le Hir & Silva Jacinto 2001 fascicule 1.2, Guézennec 1999 : non accessibles en ligne). Lecoq & Laignel (*Effects of tidal wave modulation…*, DOI 10.17352/ams.000039) parlent de M2, S2, N2, K2 sans valeurs par station dans ce qui a été lu.

#### 1.2 CALCUL : décalages de PM et de BM mesurés (Hub'Eau, 30 jours)

Données : Hub'Eau, 04/10/2026 18:20 → 03/11/2026 17:50 UTC, pas 5 min, ≈ 8 400 valeurs par station (Duclair 7 218). Référence : Fatouville (Hub'Eau = REFMAR 4201). **Débit de la Seine à Vernon (Hub'Eau obs_elab QmnJ, H320000104) : 123 à 269 m³/s, médiane ≈ 145 m³/s : étiage.** Méthode (identique à la validation de la note marée) : PM = maximum sur ±2 h, BM = minimum sur ±2 h, heure affinée par une parabole des moindres carrés sur ±45 min ; chaque extrême de Fatouville apparié au premier extrême de même type entre 0 et +7 h ; classes par le marnage de Fatouville (tiers : ME ≤ 4,42 m, VE ≥ 6,03 m ; marnages 2,40 à 6,74 m sur la période). Hauteurs en m au-dessus du zéro HAROPA (CMH, voir § 0). Le σ de l'heure de PM (25–50 min) vient de la tenue du plein : **les décalages de BM (σ 2–15 min) sont les plus sûrs.**

| Lieu | PM retard VE / moy / ME (min) | PM h VE / ME (m) | BM retard VE / moy / ME (min) | BM h VE / moy / ME (m) |
|---|---|---|---|---|
| Fatouville (réf.) | 0 | 8,23 / 6,63 | 0 | 1,80 / 2,35 / 3,06 |
| Tancarville | +26 / +23 / +10 | 8,23 / 6,62 | +32 / +29 / +22 | 2,08 / 2,46 / 3,04 |
| Petiville [St-Léonard] | +71 / +38 / +20 | 8,19 / 6,63 | +54 / +52 / +42 | 2,42 / 2,74 / 3,19 |
| Aizier | +92 / +65 / +39 | 8,14 / 6,63 | +75 / +75 / +65 | 2,89 / 3,15 / 3,49 |
| Vatteville | +105 / +82 / +61 | 8,08 / 6,56 | +94 / +96 / +90 | 3,15 / 3,33 / 3,61 |
| Caudebec | +122 / +107 / +77 | 8,07 / 6,57 | +108 / +111 / +110 | 3,37 / 3,49 / 3,73 |
| Heurteauville | +155 / +151 / +128 | 8,01 / 6,59 | +133 / +139 / +139 | 3,61 / 3,63 / 3,84 |
| Mesnil-sous-Jumièges | +185 / +181 / +170 | 7,98 / 6,64 | +157 / +167 / +176 | 4,11 / 3,99 / 4,07 |
| Duclair | +201 / +196 / +182 | 7,90 / 6,62 | +175 / +184 / +193 | 4,19 / 3,97 / 4,05 |
| Val-des-Leux | +225 / +221 / +206 | 7,96 / 6,68 | +195 / +210 / +225 | 4,37 / 4,15 / 4,09 |
| La Bouille | +234 / +230 / +215 | 7,99 / 6,70 | +203 / +221 / +236 | 4,39 / 4,17 / 4,08 |
| Petit-Couronne | +246 / +242 / +228 | 8,00 / 6,70 | +218 / +235 / +251 | 4,33 / 4,11 / 4,01 |
| Rouen | +262 / +258 / +244 | 8,02 / 6,74 | +237 / +253 / +268 | 4,36 / 4,13 / 4,03 |

Marnages qui en découlent (VE / ME, étiage) : Fatouville 6,43 / 3,57 ; Tancarville 6,15 / 3,58 ; Caudebec 4,70 / 2,84 ; Rouen 3,66 / 2,71. Cohérent avec la fiche Seine-Aval (Rouen ≈ 3,5 m en VE) et avec le point caractéristique (à partir de Mesnil-sous-Jumièges, BM de ME plus basses ou égales à celles de VE).

Même calcul **par rapport au Havre** (REFMAR id 4, source 1 « brutes temps réel », 1 min ; classes par le marnage du Havre) — retenir surtout les BM en VE et en marée moyenne (σ ≤ 10 min) ; les appariements de PM du Havre (double plein) et de la classe ME sont mauvais (σ 40–90 min) :

| Lieu | BM retard VE / moy (min) | BM dh VE / moy (m) | PM retard VE (min) | PM dh VE (m) |
|---|---|---|---|---|
| Fatouville | +46 / +39 | +0,28 / +0,17 | +13 (n = 9) | +0,09 |
| Tancarville | +78 / +69 | +0,57 / +0,32 | +28 | +0,11 |
| St-Léonard | +101 / +92 | +0,91 / +0,60 | +38 | +0,11 |
| Aizier | +121 / +113 | +1,37 / +1,03 | +61 | +0,04 |
| Vatteville | +140 / +134 | +1,64 / +1,22 | +73 | −0,01 |
| Caudebec | +154 / +148 | +1,86 / +1,39 | +91 | −0,02 |
| Heurteauville | +180 / +175 | +2,10 / +1,55 | +123 | −0,09 |
| Duclair | +221 / +220 | +2,68 / +2,01 | +169 | −0,20 |
| Rouen | +283 / +287 | +2,85 / +2,12 | +230 | −0,08 |

Limites : un seul mois, en étiage d'automne ; données brutes non qualifiées ; aucune séparation N2/K2 possible sur 30 jours (une analyse harmonique sérieuse demande d'accumuler Hub'Eau mois après mois). **Dépendance au débit** : non mesurable sur ce mois ; publiée seulement qualitativement (fiche Seine-Aval : niveau moyen plus haut en crue ; SYNAPSES fig. 12 et Grasso 2018 pour le sel) et par le tableau NON VÉRIFIÉ de la DREAL (Rouen : marnage < 2,50 m pour la crue de février 1995, Q = 2 080 m³/s, coef. 104, d'après l'extrait).

---

### 3.2 Salinité et masse volumique

#### 2.1 Valeurs publiées

| Lieu (PK) | Salinité (PSU) | Variation | Source |
|---|---|---|---|
| Balise A (364,8), fond | moyennes annuelles ≈ 24,5 | marée et saison | *Bilan SYNAPSES 2023*, p. 15 et annexe 2 |
| Fatouville (350), fond | moy. été 13,14 (P5 3,05 – P95 24,44) ; hiver 7,57 (0,54–19,22) ; printemps 10,90 (1,35–22,46) ; automne 13,42 (2,35–24,90) | fond − surface = 2 à 3 PSU | *Bilan SYNAPSES 2023*, tableau 2 (image), p. 16 |
| Fatouville, surface | été 10,70 (2,69–20,86) ; hiver 5,64 (0,41–15,04) ; printemps 8,90 (1,34–19,13) ; automne 11,40 (2,19–22,78) | | idem |
| Fatouville, colonne | de 0 à 30 psu au cours d'une seule marée semi-diurne | marée, VE/ME | Grasso et al. 2018, § 3.2 |
| Tancarville (338), fond | moyennes annuelles ≈ 4 ; été 3,76 (0,41–11,25) ; hiver 1,10 (0,27–4,19) ; printemps 2,30 (0,30–8,07) ; automne 3,78 (0,38–11,54) | fond − surface = 0,3 à 0,5 ; +0,14 PSU/an au fond | SYNAPSES 2023, p. 15, 17, tableau 2 |
| Tancarville, surface | été 3,21 (0,43–9,50) ; hiver 0,98 (0,27–3,28) ; printemps 1,82 (0,31–5,83) ; automne 3,21 (0,39–9,46) | | idem |
| Front 1 PSU (limite amont, au maximum de la marée montante, 2016–2022) | position la plus aval ≈ Tancarville (PK 338) en crue ; jusqu'à 10 km en amont de Vieux-Port (PK 325) en étiage + VE ; max. PK 313 (Vatteville) en sept. 2022 ; moyenne ≈ PK 315 pour marnage Le Havre 7–8 m et Q 100–300 m³/s ; PK 340 pour Q > 1 500 m³/s ; remontée 0,52 km/an | débit (Vernon) et marnage (Le Havre théorique) | SYNAPSES 2023, p. 17–18, fig. 10–12 (fig. 12 = carte débit × marnage → PK, tableau image lisible) |
| Front 5 psu (fond, médiane sur la marée, modèle) | x = 0,0131·Q + 336,4 (PK, Q en m³/s ; loi de régression, texte extrait de l'éq. 8) ; plus en amont en morte-eau (TR 3–4 m), hystérésis VE/ME | | Grasso et al. 2018, § 4.2.1, éq. 8, fig. 10 |
| Limite des eaux douces | « few kilometers downstream of Caudebec-en-Caux » | | Grasso et al. 2018, § 2.1 (d'après Avoine et al. 1981) |
| Zone saumâtre | entre Honfleur (Kp 355) et Vieux-Port (Kp 324), eau douce en amont | | Frontiers in Environmental Science 2023, 10.3389/fenvs.2023.1216732 (extrait de recherche, NON VÉRIFIÉ) |
| Honfleur, pont de Normandie, Le Havre, large | **non trouvé** chiffré (cartes de salinité moyenne 2010 du modèle MARS3D en figure 8 de SYNAPSES, Lemoine & Verney 2015, sans valeurs lisibles) | | — |

#### 2.2 Masse volumique (CALCUL, équation d'état UNESCO 1981 / EOS-80)

Formule de pression nulle de Millero & Poisson (1981), reprise par UNESCO (1981) et Fofonoff & Millard (1983, *UNESCO Tech. Pap. Mar. Sci.* 44) ; contrôle : ρ(0, 5 °C) = 999,96675 et ρ(35, 5 °C) = 1027,67547 kg/m³, valeurs de contrôle publiées retrouvées exactement. Salinité pratique (valable 2–42 ; en dessous de 2, l'écart est négligeable pour la flottabilité).

| S (PSU) | 5 °C | 10 °C | 15 °C | 20 °C |
|---|---|---|---|---|
| 0 | 1000,0 | 999,7 | 999,1 | 998,2 |
| 1 | 1000,8 | 1000,5 | 999,9 | 999,0 |
| 4 | 1003,2 | 1002,8 | 1002,2 | 1001,2 |
| 10 | 1007,9 | 1007,5 | 1006,8 | 1005,8 |
| 13 | 1010,3 | 1009,8 | 1009,1 | 1008,1 |
| 20 | 1015,8 | 1015,3 | 1014,4 | 1013,4 |
| 24,5 | 1019,4 | 1018,8 | 1017,9 | 1016,8 |
| 30 | 1023,7 | 1023,1 | 1022,1 | 1021,0 |
| 32 | 1025,3 | 1024,6 | 1023,7 | 1022,5 |
| 34 | 1026,9 | 1026,2 | 1025,2 | 1024,0 |
| 35 | 1027,7 | 1027,0 | 1026,0 | 1024,8 |

Application (moyennes publiées → ρ à 15 °C) : Balise A ≈ 24,5 → ≈ 1 018 ; Fatouville fond 7,6 (hiver) à 13,4 (automne) → ≈ 1 005 à 1 009 ; Tancarville ≈ 1 à 4 → ≈ 1 000 à 1 002 ; amont de Vatteville (PK 313) → eau douce, ≈ 999 (≈ 1 000 à 5 °C). Pour le port du Havre et le large : salinité non trouvée dans une source lue (piste : radiales SRN/REPHY de l'Ifremer, rapports annuels sur archimer.ifremer.fr).

---

### 3.3 Bassins à flot et écluses

| Port | Bassin(s) | Écluse(s) | Niveau entretenu publié | Règle d'ouverture publiée | Source |
|---|---|---|---|---|---|
| Dunkerque Est | « bassins » du port Est (darse 6, môle 5, quai de Douvres, Panama, forme 6, chenal Brocquaire… cités ; noms complets → OSM) | **Charles de Gaulle** (TE max 14,20 m eau salée, 14,35–14,50 m par dérogation ; entrée à l'étale PM − 3 h 00 [TE ≤ 12,50 m, L 250 m / l 44 m] ou PM + 2 h 00 [TE ≤ 14,20 m, L 292 m / l 45 m]) ; **Watier** (accès −7,50 m ; TE 10 m avant PM, 10,50 m après ; l 32 m ; L ≤ 230/220 m de jour, 220/210 m de nuit) ; **Trystram** (chenal −4,50 m ; TE 8 m ; l 22 m ; L 150 m sortie / 140 m entrée) ; Mardyck (fluviale, niveau canal 0,66 ; 6,20 m niveau bassin) ; des Dunes (L 185 m, l 11,40 m, TE 5 m, radier −5,50 m) | **minimum 5,30 m** (« station de pompage opérationnelle »), **maximum 6,20 m** ; « toutes les indications sont calculées pour un niveau bassin de 5,30 m » ; VE si h ≥ 5,85 m, ME si h ≤ 5,10 m | étales théoriques PM − 3 h 00 et PM + 2 h 00 (référence Dunkerque) ; pas de sortie de TGN ≥ 250 m de PM − 3 h 30 à PM − 1 h 00 en VE ; amarrage obligatoire dans les écluses | GPM Dunkerque, Capitainerie, *Instruction permanente Cdt n° 1 – A 675, Mouvements de navires, conditions normales d'exploitation*, 07/07/2026, § 1.1–1.6, p. 4–8 |
| Le Havre | bassins intérieurs à niveau constant ; « bassin Henry Deschênes » = bassin à l'amont de l'écluse François Ier (ex-bassin Sud-Est) ; canal de Tancarville, bassins de l'Eure, Bellot (cités par sources secondaires) | **François Ier** ; Quinette de Rochemont ; (nouvelle écluse de Tancarville au bout du canal) | **non publié** (seulement : « la pomperie qui maintient à niveau les bassins intérieurs ») | non trouvée | HAROPA PORT, communiqué du 09/01/2023 *Perturbation de la circulation liée aux travaux sur l'écluse François Ier* ; Port autonome du Havre, *Dénomination des ouvrages de Port 2000* (2006) |
| Honfleur | Vieux Bassin, Bassin de l'Est, Bassin Carnot, bassin de plaisance (plan p. 8–9) | « SAS Écluse » ; ponts des Chasses, Mercedes Villey (et pont de la Lieutenance pour le Vieux Bassin, source secondaire) | **non publié** | **portes ouvertes de PM − 1 h 30 à PM** (règle constante sur toutes les lignes lues de l'annuaire 2025, ex. 01/01 : PM 11h32, ouverture 10h02, fermeture 11h32) ; heures théoriques ; cases rouges = pas de mouvement de paquebots ; SAS VHF 9 ; L hors tout SAS 35 m (125 m en passage pleine mer) ; TE max 6 m au plus fort coefficient ; 4 mâts de feux (n° 1 à éclats : danger ; n° 2 fixe : ne pas entrer ; n° 3 : entrer ; n° 4 : instructions spéciales) | Ports du Calvados / Ville de Honfleur, *Annuaire des marées et infos Honfleur 2025*, p. 6, 8–11, 22–23 ; position du port publiée : 49,426850 N, 0,232342 E |

Positions des écluses : aucune source lue ne les donne → à prendre dans l'extrait OSM de l'atelier.

---

### 3.4 Courants de marée en Seine en amont de 0,48° E

- Fiche Seine-Aval *La marée dans l'estuaire*, p. 2 : flot « des vitesses pouvant atteindre 2 m/s à l'embouchure et 1 m/s à Rouen en vive-eau » ; jusant plus long que le flot à l'embouchure, courant de flot plus fort ; tenue du plein à courants nuls ou très faibles.
- Grasso et al. 2018 : asymétrie flot > jusant croissante vers l'amont (pas de vitesses par station).
- Aucun atlas, aucune constante de courant, aucune série de courantomètre ouverte trouvée pour Tancarville, Caudebec, Rouen. Le fascicule Seine-Aval 1.2 (Le Hir & Silva Jacinto 2001, *Courants, vagues et marées : les mouvements de l'eau*) en contient probablement : pas de PDF ouvert trouvé (Quae, 2007, ISBN 978-2-7592-0022-1).

---

### 3.5 Ce qui reste introuvable

- Constantes harmoniques publiées en Seine en amont de Honfleur (seule voie : les calculer sur Hub'Eau accumulé).
- Tableau DREAL 2015 (marnages par coefficient à Q = 250 m³/s) : document retiré ; valeurs NON VÉRIFIÉES.
- Dépendance chiffrée des heures et hauteurs au débit (les figures 4 de la fiche Seine-Aval et les limnigrammes ARTELIA sont vectorielles ou en courbes, non chiffrées).
- Signification officielle du code de système altimétrique 31 de Hub'Eau (déduite = CMH par l'égalité avec REFMAR Fatouville et par SYNAPSES).
- Licence explicite des données HAROPA diffusées par Hub'Eau.
- Salinité chiffrée à Honfleur, au pont de Normandie, au Havre et au large.
- Niveaux entretenus des bassins du Havre et de Honfleur ; horaires de l'écluse François Ier ; positions des écluses.
- Vitesses de courant publiées à Tancarville, Caudebec.

### Sources de cette section
- GIP Seine-Aval, s. d. (≈ 2011), *Contextes climatique, morphologique & hydro-sédimentaire : La marée dans l'estuaire de la Seine*, fiche thématique, 4 p. https://www.seine-aval.fr/wp-content/uploads/2017/01/Mar%C3%A9e.pdf (publication librement lisible).
- GIP Seine-Aval, 2016 (env.), *Les niveaux d'eau en estuaire de Seine : risque inondation et changement climatique*, fascicule 3.5. https://www.seine-aval.fr/wp-content/uploads/2017/01/3-5-Inondation_web.pdf
- ARTELIA pour GIP Seine-Aval, 2013, *Définition de scénarios et modélisation des niveaux d'eau… Objectif C*, rapport 8 41 0249 V3. https://www.seine-aval.fr/wp-content/uploads/2014/02/ARTELIA-GIPSA-2013-Inondation-Objectif-C.pdf
- GIP Seine-Aval, 2023, *Rapport d'étude : Suivi en continu de la qualité de l'eau (réseau SYNAPSES), bilan 10 ans*. https://www.seine-aval.fr/wp-content/uploads/2023/10/Bilan-SYNAPSES-2023-1.pdf
- Grasso, F., Verney, R., Le Hir, P., Thouvenin, B., Schulz, E., Kervella, Y., Khojasteh Pour Fard, I., Lemoine, J.-P., Dumas, F., Garnier, V., 2018. Suspended sediment dynamics in the macrotidal Seine Estuary (France): 1. Numerical modeling of turbidity maximum dynamics. *JGR Oceans* 123, 558–577, doi:10.1002/2017JC013185. Archimer : https://archimer.ifremer.fr/doc/00416/52770/53638.pdf
- Hub'Eau, API Hydrométrie : https://hubeau.eaufrance.fr/page/api-hydrometrie ; fiche data.gouv : https://www.data.gouv.fr/dataservices/hubeau-hydrometrie ; fiche station : https://hydro.eaufrance.fr/stationhydro/H514011001/fiche
- SHOM, REFMAR, service d'observations (Le Havre id 4, Fatouville id 4201), DOI 10.17183/REFMAR.
- SHOM, 2025, *Références Altimétriques Maritimes* (copie locale `donnees/telechargements/shom_ram/`).
- GPM Dunkerque, Capitainerie, 2026, *Instruction permanente Cdt n° 1 A 675*. https://www.dunkerque-port.fr/wp-content/uploads/2026/07/Instruction_Permanente_Commandant_A675_Numero-1.pdf
- Ports du Calvados / Ville de Honfleur, 2025, *Annuaire des marées et infos Honfleur*. https://www.ville-honfleur.com/wp-content/uploads/2025/01/2025-annuaire-des-marees-et-infos-honfleur.pdf
- HAROPA PORT, 09/01/2023, communiqué écluse François Ier. https://www.haropaport.com/sites/default/files/media/downloads/2023.01.09_perturbation_de_la_circulation_liee_aux_travaux_sur_l_ecluse_francois_i_er.pdf
- Port autonome du Havre, 2006, *Dénomination des ouvrages de Port 2000*. https://www.marine-marchande.net/groupe%20mar-mar/Documents/F.Massard/LeHavre_fevr2006/180106%20%20denomination%20des%20ouvrages.pdf
- Millero, F. J., Poisson, A., 1981. International one-atmosphere equation of state of seawater. *Deep-Sea Research* 28A, 625–629 ; UNESCO, 1981, *Tenth report of the Joint Panel on Oceanographic Tables and Standards*, Tech. Pap. Mar. Sci. 36 ; Fofonoff, N. P., Millard, R. C., 1983, *Algorithms for computation of fundamental properties of seawater*, Tech. Pap. Mar. Sci. 44.
- NON VÉRIFIÉ / non lu : DREAL Normandie, 2015, *CIC – Prévision des inondations Seine*, 15/07/2015 (retiré) ; Le Hir, P., Silva Jacinto, R., 2001, fascicule Seine-Aval 1.2 ; Le Floch, 1971, *Propagation de la marée dans l'estuaire de la Seine et en Seine maritime*.

### 3.6 Correction de la 0.21.0 : le lit de la Seine en amont de Tancarville

Remarque d'ETDEL : au milieu du fleuve, cotes négatives (bancs « découvrants » de −3 à 0 m : le Litto3D et le MNT de
façade y donnent la surface de l'eau ou des interpolations, pas un fond), chenal de 6,3 m le long de la berge Nord (il
suivait la ligne OSM du fleuve), 3,0 m aux bords ; le navire de `baie_de_seine_montee_port_jerome` s'échouait en 40 s.
Correction (`pytheas/outils/fonds_zone.py`, `appliquer_lits_fleuve` ; `[[atelier.lits_fleuve]]`, de 0,462 à 0,80° E) :
toutes les cases d'eau de la carte y sont reconstruites : distance aux berges (chanfrein), crête de cette distance
(axe du lit), chenal de 120 m à −6,3 m CMH (Artelia 2017 ; SHOM GCN 2011) sur la crête, talus de 1/20 et 3,0 m sous le
ZH jusqu'aux berges (ESTIME, aucun levé ouvert : levés de HAROPA payants). 62 765 cases reconstruites ; le chenal de la
ligne OSM reste de 0,27 à 0,462° E, où le Litto3D donne de vrais fonds ; les souilles de Port-Jérôme s'appliquent
ensuite. Le canal de Tancarville et les bassins (trous de la terre) restent à 3,0 m (ESTIME) et suivent la marée, alors
qu'ils sont à niveau entretenu (non publié : question 248). Essai : `tests/zones/test_seine_montee.py` (coupes de
0,48 à 0,70° E ; montée de la position de départ du scénario à Port-Jérôme, cap 0,545° E, au pilote automatique en
suivant l'axe, sans échouage, marge sous quille de plus de 0,5 m ; 8 nœuds sans barre : pas d'échouage en 200 s).
Captures : `captures/0.22.0/cabine_baie_de_seine_carte.png`, `cabine_baie_de_seine_troncon_seine.png` (le navire de
la capture de la 0.21.0, « au milieu des terres », venait d'une position écrite en dur dans le script de capture).

## 4. Effet de berge et rafales

### Effet de berge (`pytheas/serveur/physique/berge.py`)

### 1. Sources lues, et choix de la formulation

- **Vantorre, Delefortrie, Eloot & Laforce (2003)**, *Experimental investigation of ship-bank interaction forces*,
  MARSIM'03 (Kanazawa), lu en entier (texte et images des équations sur le site de la Nippon Foundation). Revue de la
  littérature, essais de trois maquettes (deux vraquiers, un porte-conteneurs) le long d'un mur vertical, h/T de 1,07
  à 2,5. On y lit :
  - l'éq. (1), **formules de Norrbin (1974)** pour une berge verticale (pétrolier propulsé, L = 5,024 m, B = 0,852 m,
    T = 0,339 m, C_B = 0,821) :
    `Y = ρ·C_B·B·T·u²·η₀·[0,0926 + 0,372·(T/h)²]` et `N = −ρ·C_B·L·B·T·u²·η₀·[0,0025 + 0,0755·(T/h)²]`,
    η₀ = B/y₀, y₀ distance de l'axe au mur (fig. 1) ;
  - l'éq. (4) et la fig. 2 (symboles de **Ch'ng, Doctors & Renilson 1993**) : y_B = ½·B·(1/y_p + 1/y_s) et sa forme
    à mi-tirant d'eau y_B3 (distances de l'axe aux berges à la profondeur T/2) ;
  - § 4.1 : force latérale vers la berge, moment qui écarte l'avant ; § 4.2 : la force d'un navire remorqué s'inverse
    (répulsion) pour h/T entre 1,1 et 1,3 ; § 4.4 : dépendance plus forte qu'en u² en petits fonds ;
  - éq. (9) à (18) : une régression générique en C_B, L/B, B/T, L/T, avec l'enfoncement moyen et la poussée, valable
    pour 0,56 < C_B < 0,84, 6,0 < L/B < 7,3, 2,6 < B/T < 3,0, 17,8 < L/T < 21,5, h/T > 1,07, mur vertical seulement.
    **Écartée** : aucun des navires joués n'est dans ce domaine (KVLCC2 L/B = 5,5, L/T = 15,4 ; E-Flexer B/T = 4,3,
    L/T = 31,6 ; ferry d'Hiroshima L/B = 5,6, B/T = 3,7), les coefficients sont des différences de termes voisins
    (extrapolation dangereuse), et le texte des coefficients (OCR du site) porte des coquilles (« 1.9 IE-02 »,
    « 2.37E-0.1 », deux « β(H)21 »).
- **Lataire & Vantorre (2008)**, *Ship-bank interaction induced by irregular bank geometries*, 27th Symposium on Naval
  Hydrodynamics, Séoul (PDF numérisé, texte OCR lu ; équations en image non lisibles ici) ; **Lataire, Vantorre,
  Laforce, Eloot & Delefortrie (2007)**, *Navigation in confined waters: influence of bank characteristics on
  ship-bank interaction* (lu) ; **Lataire, Vantorre & Delefortrie (2015)**, OMAE2015-41835 (lu, équations perdues à
  l'extraction) ; **Lataire (2015)**, *Hydrodynamic interaction between waterway and ship*, prix De Paepe-Willems de
  l'AIPCN (lu). On en retient :
  - la **largeur d'influence** y_infl = B·(5·Fr_h + 5) (2008 éq. 2 ; 2007 éq. 3), au-delà de laquelle la berge n'a pas
    d'effet significatif ; comptée depuis l'axe (DÉDUIT : fig. 4 de 2008, moment négligeable au-delà de 8·B depuis
    l'axe pour le pétrolier à 16,9 nœuds, UKC 35 %, soit Fr_h ≈ 0,65 → y_infl = 8,3·B) ;
  - la **hauteur d'eau** d'un navire au-dessus d'un fond irrégulier : moyenne en travers du maître-couple, chaque
    hauteur bornée à 3·T (2007 § 3.2, 2008 fig. 6) ;
  - le domaine : Fr_h < 0,84·Fr_crit (2008 éq. 23), quadrant I seulement (avant, hélice en avant) ;
  - le paramètre d2b (distance pondérée par une fonction de poids exponentielle intégrée sur toute la section) et le
    modèle Y_A, Y_F, N : **coefficients propres à chaque maquette et non publiés** (« axes intentionnellement laissés
    vides pour raison de confidentialité » ; 2015 : « set of four coefficients only valid for one displacement
    condition of one ship ») ; d2b non utilisable sans eux (les coefficients ξ_y, ξ_z de la pondération sont
    eux-mêmes ajustés par navire en 2015) ;
  - **valeurs chiffrées publiées** (Lataire 2015, tableau 5) : porte-conteneurs fictif 350 × 50 × 12,5 m, h = 15 m,
    8 nœuds, hélice à 80 % de « harbour full », chenal de 500 m au fond, mêmes pentes des deux bords, bord tribord à
    50 m du pied de la berge : Y = 94 / 78 / 56 / 30 t et N = −19 110 / −15 716 / −11 291 / −6 061 t·m pour les pentes
    1/0 (mur), 1/1, 1/3, 1/8.
- **Zou, Larsson, Delefortrie & Lataire (≥ 2012)**, *CFD prediction and validation of ship-bank interaction in a canal*
  (KVLCC2 au 1/75 près d'un mur vertical, h/T = 1,1 à 1,5) : lu ; résultats en figures seulement, pas de valeur
  numérique exploitable.
- Non lus : Norrbin (1974, 1985) dans l'original (formule lue dans sa reproduction par Vantorre et al. 2003) ;
  Ch'ng et al. (1993) (coefficients non reproduits par les sources lues) ; Li et al. (SSPA, MARSIM 2003 : coefficients
  de régression non publiés) ; thèse de Lataire (2014) ; PIANC (2014) rapport 121 (largeurs de chenal, pas d'efforts).

**Retenu : Norrbin (1974)**, seule formulation publiée dont les coefficients sont génériques (adimensionnés par C_B,
B, T, L) et lus ici, avec la distance à la berge lue dans le profil à mi-tirant d'eau (Ch'ng ; Vantorre 2003), la
largeur d'influence, la hauteur d'eau et le domaine de Lataire.

### 2. Modèle

- **Profil** (`points_profil(Lpp, B, d)`) : 77 points au maître-couple (x = 0) : 5 en travers (y = −B/2, −B/4, 0,
  B/4, B/2), puis 36 de chaque bord à des distances de l'axe en progression géométrique de 0,55·B à 10·B (pas relatif
  8,7 %), 10·B = y_infl à Fr_h = 1. Ordre : travers, tribord (du plus près au plus loin), bâbord (idem).
- **Distance à la berge** de chaque bord : premier point, en s'éloignant, où la hauteur d'eau est < T/2, position
  interpolée linéairement entre ce point et le précédent (un point précédent en eau profonde, inf, ne s'interpole
  pas : berge prise au point peu profond). Pour un mur vertical échantillonné, la position trouvée est à moins d'un
  pas du mur (essai Lataire : 78,1 m pour un mur à 75 m, +4 %). Berge en pente : ESTIME (la distance à mi-tirant d'eau
  remplace y₀ de Norrbin, comme chez Ch'ng et Vantorre).
- **Deux berges** : η = B·(φ_t/y_t − φ_b/y_b) (superposition, DÉDUIT de y_B de Vantorre 2003, η = 2·y_B) ; nul au
  milieu d'un chenal symétrique.
- **Raccord en bord de zone d'influence** (ESTIME, continuité des efforts) : φ(y) = S((y_infl − y)/(0,2·y_infl)),
  S(x) = 3x² − 2x³ borné à [0, 1] ; φ = 1 jusqu'à 0,8·y_infl (formule de Norrbin intacte), 0 à y_infl.
- **Hauteur d'eau** h : moyenne des 5 points en travers, bornés à 3·T ; T/h dans Norrbin, Fr_h = |u|/√(g·h).
- **Efforts** : Y et N de Norrbin, u = vitesse d'avance sur l'eau (ctx["nu_r"][0]), ρ de l'environnement ; moments au
  milieu de Lpp (origine O). Berge à tribord : Y > 0, N < 0.
- **Domaine** (`hors_domaine`, sans effet sur le calcul) : h/T < 1,1 (inversion non représentée ; h/T borné à 1,07 dans
  la formule, plus petite valeur essayée par Vantorre 2003, ESTIME) ; Fr_h > 0,84 (vitesse critique de l'eau libre
  Fr_h = 1, DÉDUIT de Schijf sans berge proche) ; u < 0 (Y en u², N en u·|u| : l'arrière écarté, ESTIME) ; berge sous
  la coque (< T/2 dès le bord : distance prise à B/2).
- **Eau libre exacte** : profil None, aucune hauteur < T/2 dans le profil, berges au-delà de y_infl, u = 0 →
  `EFFORTS_NULS` (l'objet lui-même) et rien dans ctx.
- **Publié** dans ctx["berge"] : Y, N, eta, y_tribord, y_babord (inf sans berge), y_infl, h, h_T, Fr_h, cote,
  hors_domaine. Coût : 8 µs par évaluation (77 points, numpy).

### 3. Validation chiffrée (tests/hydro/test_berge.py)

Lataire (2015), tableau 5 (C_B non publié : 0,65, ESTIME, porte-conteneurs C0U et C0P du même programme, 0,64 à
0,66) ; berge bâbord à 425 m, au-delà de y_infl = 335 m (Fr_h = 0,339) :

| Pente | Y Lataire (t) | Y Pytheas (t) | rapport | N Lataire (t·m) | N Pytheas (t·m) | rapport |
|---|---|---|---|---|---|---|
| 1/0 (mur) | 94 | 161,6 | 1,72 | −19 110 | −8 854 | 0,46 |
| 1/1 | 78 | 150,7 | 1,93 | −15 716 | −8 255 | 0,53 |
| 1/3 | 56 | 124,6 | 2,23 | −11 291 | −6 828 | 0,60 |
| 1/8 | 30 | 87,0 | 2,90 | −6 061 | −4 768 | 0,79 |

- **Signes conformes** (attraction vers la berge, avant écarté) et **classement des pentes conforme** ; ordre de
  grandeur à un facteur 3 près. **Écarts consignés, sans retouche des coefficients** : Norrbin surestime la force
  (×1,7 au mur) et sous-estime le moment (×0,46) de ce porte-conteneurs à hélice chargée en h/T = 1,2 ; la distance à
  mi-tirant d'eau est moins sensible à la pente que le d2b de Lataire (Y de la pente 1/8 rapporté au mur : 0,54 contre
  0,32). Causes probables : maquette de Norrbin (pétrolier C_B 0,82) différente, hélice (Lataire : la poussée renforce
  le moment), h/T = 1,2 proche de la zone d'inversion de Y_F.
- Formule recalculée à la main (écart < 10⁻¹⁴) ; distance à mi-tirant d'eau exacte pour une pente linéaire (10⁻¹²).
- KVLCC2, E-Flexer, ferry d'Hiroshima, mur de 4·B à 1·B, h/T = 1,5, 6 nœuds : Y > 0, N < 0, croissants quand la
  distance diminue ; vitesse doublée → efforts × 4 (10⁻¹²) ; h/T 1,5 → 1,2 : efforts plus forts.
- Symétrie bâbord/tribord au bit près ; chenal symétrique : Y = N = 0 ; raccord continu vers y_infl.
- Domaine : h/T = 1,08, Fr_h = 0,9, marche arrière, berge sous la coque signalés.
- Nul au bit près : profil absent ou None, eau profonde, fond plat sans berge, berge au-delà de y_infl, u = 0.

### 4. Limites (hors du modèle)

Berges noyées plus profondes que T/2 (Lataire et al. 2007 : jusqu'à 86 % du moment d'une berge émergée) ; effet de
l'hélice ; force longitudinale ; inversion de la force en très petits fonds ; transitoires au bout d'un quai ou à
l'entrée d'un bassin (profil au seul maître-couple) ; dérive et vitesse de lacet ; interaction navire-navire (§ 5.12).

### Rafales (`pytheas/serveur/environnement/rafales.py`)

### 1. Formulation

- **Composante longitudinale** u′ : forme du spectre NPD (Frøya) d'ISO 19901-1:2015 et DNV-RP-C205 (Andersen &
  Løvseth 2006), au-dessus de la mer, à z = 10 m :
  `S(f) = 320·(U₀/10)²·(z/10)^0,45 / (1 + f̃ⁿ)^(5/(3n))`, `f̃ = 172·f·(z/10)^(2/3)·(U₀/10)^(−0,75)`, n = 0,468,
  défini sur [1/600, 0,5] Hz (formule et domaine relus dans la documentation SIMO de SINTEF et les diapositives de
  Cheynet 2017 ; la norme elle-même n'a pas été relue). U₀ est le vent moyen sur une heure (40 min dans l'original
  d'Andersen & Løvseth selon Jeans 2024) : le vent moyen de l'exercice est pris pour U₀ (ESTIME, effet de quelques %
  sur l'échelle de fréquence). Seule la forme est prise ; le niveau vient du facteur de rafale.
- **Composante latérale** v′ : spectre de Kaimal de la CEI 61400-1 (éd. 3, annexe B), f·S_v/σ_v² =
  4·f·L_v/U/(1 + 6·f·L_v/U)^(5/3), L_v = 2,7·Λ₁, Λ₁ = 0,7·z (z ≤ 60 m), σ_v = 0,8·σ_u (valeurs relues dans la
  documentation de ScientiMate, la norme n'a pas été relue) ; même bande [1/600, 0,5] Hz (ESTIME) ; u′ et v′
  indépendantes.
- **Facteur de rafale** G = rafale de 3 s / vent moyen sur 10 min (définition de l'OMM). **Défaut 1,23**, mer ouverte
  (« at-sea », à plus de 20 km de la côte), Harper, Kepert & Ginger (2008), tableau 1 (projet repris dans
  WMO/TD-No. 1555, 2010, tableau 1.1, non relu). Même tableau : 1,38 vent de mer à la côte, 1,52 vent de terre à la
  côte, 1,66 à terre ; rafales de 60 s dans 10 min : 1,05 en mer.
- **Relation G ↔ intensité de turbulence** (DÉDUIT) : maximum attendu d'un processus gaussien stationnaire sur T₀
  (Davenport 1964) appliqué à la vitesse moyennée sur τ = 3 s :
  G = 1 + g·σ_τ/U, g = √(2 ln νT₀) + 0,5772/√(2 ln νT₀), σ_τ = r·σ_u (filtre sinc²(πfτ)), ν = √(m₂/m₀) du spectre
  filtré ; d'où I = σ_u/U = (G − 1)/(g·r). C'est la démarche du modèle ESDU qu'adaptent Harper et al. Les formes
  empiriques G = 1 + a·I·ln(T₀/τ) (Ishizaki 1983 et autres) n'ont pas pu être vérifiées dans leurs originaux :
  écartées.
- **Génération** : 128 raies par composante (bandes géométriques sur [1/600, 0,5] Hz, pas relatif 4,6 %), fréquence et
  phase tirées une fois dans chaque bande par `default_rng(SeedSequence(graine))` (représentation spectrale de
  Shinozuka & Deodatis 1991, fréquences aléatoires dans la bande : pas de période commune) ; amplitudes √(2·S(f_k)·Δf_k)
  normalisées à Σâ²/2 = 1, puis × σ_u. Fonction pure du temps : aucun état, rejeu au bit près. Vecteur u′·ê + v′·ê⊥,
  ê = vent/U, ê⊥ = (−ê_e, ê_n). Coût : 5 µs par appel (amplitudes en cache par vitesse de vent).

### 2. Validation chiffrée (tests/environnement/test_rafales.py)

- Intensité de turbulence pour G = 1,23 : I = 0,0879 (2 m/s), 0,0883 (10 m/s), 0,0890 (20 m/s), 0,0895 (30 m/s).
  Contrôle indépendant, loi de la norme NPD I = 0,06·(1 + 0,043·U₀) à 10 m : 0,0858 à 10 m/s (+3 %), 0,073 à 5 m/s,
  0,112 à 20 m/s (le facteur de l'OMM ne dépend pas de la vitesse, la loi NPD si : écart de −20 % à 20 m/s).
- Écart type d'une série de 6 h : σ_u retrouvé à 0,1 % près (essai : 3 %), σ_v = 0,8·σ_u à 3 % près.
- Facteur de rafale retrouvé (240 fenêtres de 10 min, pas 0,25 s, max de la moyenne glissante de 3 s / moyenne de la
  fenêtre) : 1,226 ± 0,002 pour G = 1,23 à 8 m/s ; 1,227 ± 0,002 à 15 m/s ; 1,493 ± 0,004 pour G = 1,5 à 12 m/s
  (écart à la théorie de Davenport : −1,5 % de G − 1).
- Spectre (Welch, Hann, segments de 1 200 s, 6 h de signal, 8 bandes logarithmiques de 0,005 à 0,4 Hz), rapport
  puissance mesurée / cible : u′ 1,26 ; 0,95 ; 1,07 ; 0,96 ; 0,97 ; 0,99 ; 1,03 ; 1,02 ; v′ 1,10 ; 0,97 ; 1,07 ;
  0,99 ; 0,99 ; 0,98 ; 1,06 ; 0,98 (mêmes valeurs à 6 et 15 m/s : écarts dus à la répartition des raies et à la fuite
  de la fenêtre de Hann dans la bande basse, pas au hasard du tirage).
- Reproductibilité au bit près (instance recalculée hors cache, copie picklée) ; graines différentes → séries
  différentes (corrélation < 0,5) ; nul exact (np.zeros(2)) pour facteur ≤ 1 ou NaN et vent nul ; direction (vent vers
  l'Est = vent vers le Nord tourné) ; coût < 100 µs (mesuré 5 µs).

### 3. Limites

Direction du vent moyen fixe (la rafale latérale fait varier la direction instantanée : écart type
≈ atan(0,8·I) ≈ 4° en mer) ; pas de corrélation spatiale entre navires (un générateur par navire, § 4.8) ; rafales
indépendantes de l'altitude (vent à 10 m appliqué à tout le navire, comme le module vent) ; pas de stabilité
atmosphérique ni de grain ; facteur constant en mer (le tableau de l'OMM ne dépend pas de la vitesse).

### Sources de cette section
#### Documents utilisés
- Vantorre M., Delefortrie G., Eloot K., Laforce E. (2003), *Experimental investigation of ship-bank interaction
  forces*, MARSIM'03, Kanazawa, vol. III. https://nippon.zaidan.info/seikabutsu/2003/00574/contents/0458.htm (pages
  0458 à 0464 ; images des équations : ../images/578_01.gif, 578_06.gif, 582_03.gif, 583_02.gif à 584.gif).
- Norrbin N. H. (1974), *Bank effects on a ship moving through a short dredged channel*, 10th ONR Symposium on Naval
  Hydrodynamics, Cambridge (Mass.), p. 71-88 (via Vantorre et al. 2003).
- Ch'ng P. W., Doctors L. J., Renilson M. R. (1993), *A method of calculating the ship-bank interaction forces and
  moments in restricted water*, International Shipbuilding Progress 40(421), p. 7-23 (via Vantorre et al. 2003).
- Lataire E., Vantorre M. (2008), *Ship-bank interaction induced by irregular bank geometries*, 27th Symposium on
  Naval Hydrodynamics, Séoul. https://www.vliz.be/imisdocs/publications/ocrd/140585.pdf
- Lataire E., Vantorre M., Laforce E., Eloot K., Delefortrie G. (2007), *Navigation in confined waters: influence of
  bank characteristics on ship-bank interaction*. https://www.vliz.be/imisdocs/publications/ocrd/138649.pdf
- Lataire E., Vantorre M., Delefortrie G. (2015), *The influence of the ship's speed and distance to an arbitrarily
  shaped bank on bank effects*, OMAE2015-41835 (version revue : J. Offshore Mech. Arct. Eng. 140(2), 2018,
  doi:10.1115/1.4038804). https://www.vliz.be/imisdocs/publications/ocrd/302140.pdf
- Lataire E. (2015), *Hydrodynamic interaction between waterway and ship*, prix De Paepe-Willems 2015, AIPCN
  (tableau 5). https://www.vliz.be/imisdocs/publications/ocrd/32/302932.pdf
- Zou L., Larsson L., Delefortrie G., Lataire E. (2012 ou après : le texte cite SIMMAN 2012 ; congrès non identifié
  ici), *CFD prediction and validation of ship-bank interaction in a canal*.
  https://www.vliz.be/imisdocs/publications/ocrd/66/223466.pdf
- Harper B. A., Kepert J. D., Ginger J. D. (2008), *Wind speed time averaging conversions for tropical cyclone
  conditions*, 28th AMS Conference on Hurricanes and Tropical Meteorology, Orlando, papier 4B.1, tableau 1.
  https://ams.confex.com/ams/pdfpapers/138064.pdf
- Harper B. A., Kepert J. D., Ginger J. D. (2010), *Guidelines for converting between various wind averaging periods
  in tropical cyclone conditions*, OMM, WMO/TD-No. 1555 (non relu : tableau final à vérifier).
- ISO 19901-1:2015, *Petroleum and natural gas industries — Specific requirements for offshore structures — Part 1:
  Metocean design and operating considerations* ; DNV-RP-C205, *Environmental conditions and environmental loads*
  (spectre NPD ; normes non relues, formule relue dans :) SINTEF, documentation SIMO, *ISO 19901-1 wind spectrum*,
  https://sima.sintef.no/docs/latest/simo/modelling/environment/wind/ISO199011Wind.html ; Cheynet E. (2017),
  EERA DeepWind, https://www.sintef.no/globalassets/project/eera-deepwind2017/presentasjoner/c2_cheynet_new_6feb2017.pdf
- Andersen O. J., Løvseth J. (2006), *The Frøya database and maritime boundary layer wind description*, Marine
  Structures 19, p. 173-192 (non relu).
- CEI 61400-1 (2005, éd. 3), *Éoliennes — Partie 1 : exigences de conception*, annexe B (modèle de Kaimal ; non relue,
  valeurs relues dans la documentation ScientiMate, https://scientimate.readthedocs.io/en/stable/python_functions/wind/windspectrum.html).
- Kaimal J. C., Wyngaard J. C., Izumi Y., Coté O. R. (1972), *Spectral characteristics of surface-layer turbulence*,
  Q. J. R. Meteorol. Soc. 98, p. 563-589.
- Davenport A. G. (1964), *Note on the distribution of the largest value of a random function with application to gust
  loading*, Proc. Inst. Civil Eng. 28, p. 187-196.
- Shinozuka M., Deodatis G. (1991), *Simulation of stochastic processes by spectral representation*, Applied
  Mechanics Reviews 44(4), p. 191-204.
- Jeans G. (2024), *Wind Energy Science* 9, p. 2001 et suiv. (définition du vent de référence de Frøya).
  https://wes.copernicus.org/articles/9/2001/2024/

#### Documents utiles
- Lataire E. (2014), *Experiment based mathematical modelling of ship-bank interaction*, thèse, Université de Gand
  (coefficients par navire, d2b complet).
- PIANC (2014), *Harbour approach channels — design guidelines*, rapport 121 du groupe MarCom (surlargeurs de berge).
- Li D.-Q., Ottosson P., Trägårdh P. (2003), *Prediction of bank effects by model tests and mathematical models*,
  MARSIM'03. https://nippon.zaidan.info/seikabutsu/2003/00574/contents/0449.htm
- Ishizaki H. (1983), *Wind profiles, turbulence intensities and gust factors for design in typhoon-prone regions*,
  J. Wind Eng. Ind. Aerodyn. 13, p. 55-66.
- ESDU 83045 et 85020 (turbulence du vent près du sol, facteurs de rafale).

## 5. Zones de l'instructeur, poste instructeur et vue 3D

Voir le § 1 (serveur) ; côté Godot : `phileas/instructeur/environnement/` (grille et couches des champs façon Windy, flèches ou particules, légende en nœuds et en mètres, valeur sous le curseur, éditeur de zones à la souris, courbe de marée, panneau Environnement : grandeurs locales et efforts par module de chaque navire, sources et « Vérité du serveur · ne pas utiliser pour la navigation ») ; `phileas/poste/passerelle_3d.gd` (niveau de la mer du navire suivi lissé sur 2 s : décor fixe à −marée, bouées et feux flottants à la surface ; brume locale ; Lune du serveur, calcul local gardé pour un serveur antérieur). Captures dans `captures/0.22.0/`.

## 6. Protocole et budget de trame

Ajouts compatibles (protocole 1 inchangé) : messages `zones` (instructeur), `champs` et `marees` (serveur, sur demande
`bonjour.champs`), `rafales` des réglages et du message `environnement`, `lune` (etat, monde, instruments),
`monde.navires[].maree` et `visibilite`, `preparation.zones`, `accuse.zones` (`pytheas/commun/PROTOCOLE_RESEAU.md`,
ligne 0.22.0 ; lecteurs Python et GDScript ; 8 trames d'exemple valides et 7 invalides de plus, valeurs synthétiques ;
65 formes canoniques anciennes complétées de leurs nouveaux défauts). L'état par navire n'a pas grossi : la marée et
les courants locaux partent au poste instructeur en TCP (`champs`), pas dans la trame d'état. Mesures (une cabine,
deux fenêtres, `mesure_charge`) : en-tête de l'état 366 octets au plus (Lune et facteur de rafale compris ; budget
400) ; trafic UDP `etat` 15 485 → 16 390 o/s (+90 octets par état : Lune, rafales), `monde` 4 861 → 5 929 o/s
(+107 octets : Lune, marée au navire, rafales) ; message `champs` 24,7 ko (Pas-de-Calais, 1 431 cases) toutes les
2 s ; `marees` 4,2 ko.

## 7. Charge du serveur (PC de développement : Intel Core i7-14700K ; 1 cabine, 2 fenêtres, 20 s)

| Mesure | Pas-de-Calais (`pas_de_calais_arrivee_douvres`) | Baie de Seine (`baie_de_seine_montee_port_jerome`) |
|---|---|---|
| Calcul du pas, avant J12 (0.21.0, mesuré le 03/11 avant tout changement) | 2 293 µs (max 7 624) | 1 927 µs (max 6 726) |
| Calcul du pas, 0.22.0 sans l'environnement J12 (même session de mesure) | 3 202 µs | 2 538 µs |
| Calcul du pas, 0.22.0 | 3 404 µs (max 8 049) | 2 935 µs (max 9 785) |
| Même mesure dans le processus (pas seul, sans réseau ; 0.22.0 sans / avec J12) | 578 / 674 µs | — |
| Fournisseur d'environnement par appel (sans / avec J12) | 27 / 77 µs | — |
| Mémoire du serveur | 249 → 319 Mo | 184 → 243 Mo |

L'environnement J12 coûte 0,1 ms par pas et par navire dans le processus (+16 %), 0,2 à 0,4 ms dans la mesure du
serveur réel ; l'écart entre « avant J12 » et « sans J12 » de la même version vient de la machine au moment de la
mesure (même code), pas de J12 : **la tenue des 2 ms en moyenne n'est pas établie** par ces mesures (question 257).
Optimisations faites : marée calculée au milieu du navire pour tous ses points, courant de l'atlas au milieu en
flottants Python, repérage des atlas sans objet intermédiaire, résultat gardé par navire (la publication et le pas
suivant redemandent le même).

## 8. Scénarios d'exemple

`pas_de_calais_douvres_flot_ve` (E-Flexer à 2 milles de l'entrée Est de Douvres le 26/11/2026 à 11 h 30 UTC :
vives-eaux, coefficient 96 ; flot de 2,6 à 3,3 nœuds au 050 devant Douvres), `baie_de_seine_montee_flot` (ferry de
100 m entre les bouées n° 25 et 27 en amont de Honfleur, 26/11/2026 à 6 h 20 UTC, basse mer de Honfleur passée : le
flot monte de 1,7 à 8,3 m en trois heures à Fatouville), `pas_de_calais_brume_detroit` (zone de brume de 0,2 mille,
bordure d'un mille, au milieu du détroit). Placements ESTIME. Les sept scénarios de J11c gardent leurs positions ;
leurs descriptions disent maintenant la marée prédite ; `calais_approche_eflexer` garde sa marée fixe (`maree_m`).

## 9. Ce qui manque dans les données ouvertes (non inventé)

- Champ harmonique de courant (u, v par onde) : non trouvé sans compte ; seuls les atlas horaires du SHOM (états
  moyens 45 et 95) sont pris.
- **Courants en Seine à l'Est de 0,48° E** : aucun atlas ni constante ouverts ; courant de marée nul en amont
  (question 247). Valeurs publiées seulement qualitatives (flot jusqu'à 2 m/s à l'embouchure et 1 m/s à Rouen).
- Constantes harmoniques publiées en amont de Honfleur : aucune ; la marée en amont de Fatouville vient des
  concordances CALCULÉES sur un mois de données Hub'Eau (licence non précisée, question 245 ; effet du débit absent).
- Niveaux entretenus des bassins du Havre et de Honfleur, horaires de l'écluse François Ier : non publiés (bassins à
  marée, question 248) ; positions des écluses : seulement dans l'extrait OSM.
- Salinité chiffrée à Honfleur, au pont de Normandie, au Havre et au large : non trouvée (interpolation ESTIME).
- Prédictions officielles du SHOM (annuaire, coefficients) : licence non ouverte (quelques coefficients lus pour
  contrôle seulement).
- Raccord ODN–IGN69 à Douvres : non publié directement (+0,39 m ESTIME de J11c ; le niveau moyen de 2023 suggère
  +0,47 m, question 225 reprise en 249).

## 10. Non vérifié ou à reprendre

- Effet de berge : Norrbin seul (coefficients génériques), écarts de 1,7 (force) et 0,46 (moment) au quai vertical par
  rapport au cas publié de Lataire (2015) ; pas d'essai à la barre ; berges noyées ignorées (questions 250, 251).
- Rafales : spectre NPD relu dans des sources secondaires (normes ISO 19901-1, DNV-RP-C205, CEI 61400-1 non relues).
- Interpolation de la marée entre les ports (inverse du carré, trois voisins) et masse volumique entre les points :
  ESTIME ; pas de vérification en mer.
- BathyElli téléchargé et lu (`pytheas/outils/bathyelli.py`) mais pas encore employé pour les secteurs de zéro
  hydrographique (question 224 reprise en 246).
- Bassins à flot : retirés en 0.23.0 (décision d'ETDEL : toutes les écluses ouvertes, l'instructeur joue avec la marée ;
  question 248 close).
- Seine : un mois d'étiage d'automne pour les concordances ; validation des hauteurs en amont non faite.
- Charge du serveur : voir § 7. Décor simple de la zone `pas_de_calais` sans tuiles : construction très lente au poste
  (défaut antérieur à J12, relevé par l'agent Godot).
- Captures : regardées, pas encore jugées par ETDEL.

## Références

### Documents utilisés
- Voir les sections 2 à 5 (marée et courants ; Seine, salinité et bassins ; effet de berge et rafales) : chaque
  source y est citée avec son lien.
- SHOM — REFMAR, DOI 10.17183/REFMAR, Licence Ouverte 2.0 ; Atlas de courants de marée 2D au format netcdf (2026), DOI
  10.17183/ATLASCOURANTS2D_NETCDF, Licence Ouverte 2.0 ; Surfaces BathyElli v2.1 (2023) ; Références Altimétriques
  Maritimes 2025.
- BODC — UK National Tide Gauge Network, Dover, Open Government Licence v3.0.
- Hub'Eau Hydrométrie (marégraphes HAROPA PORT de la Seine), https://hubeau.eaufrance.fr/page/api-hydrometrie.
- GIP Seine-Aval — *La marée dans l'estuaire* (fiche) ; *Bilan SYNAPSES 2023* ; *Dragages dans l'estuaire de la
  Seine* (2010).
- Grasso, F., Verney, R., Le Hir, P., et al., 2018. Suspended sediment dynamics in the macrotidal Seine Estuary (France).
  *Journal of Geophysical Research: Oceans* 123.
- Millero, F. J., Poisson, A., 1981. International one-atmosphere equation of state of seawater. *Deep-Sea Research*
  28A ; Fofonoff, N. P., Millard, R. C., 1983. *Algorithms for computation of fundamental properties of seawater*,
  UNESCO Technical Papers in Marine Science 44.
- Grand Port Maritime de Dunkerque — *Instruction permanente du commandant n° 1 – A 675* (07/07/2026).
- Norrbin, N. H., 1974 ; Vantorre, M., Delefortrie, G., Eloot, K., Laforce, E., 2003 (MARSIM) ; Lataire, E.,
  Vantorre, M., 2008 ; Lataire, E., 2015 (AIPCN) : voir § 5.
- Harper, B. A., Kepert, J. D., Ginger, J. D., 2010. *Guidelines for converting between various wind averaging periods
  in tropical cyclone conditions*, WMO/TD-No. 1555 ; Davenport, A. G., 1964 ; ISO 19901-1 (spectre NPD) ; CEI 61400-1
  (Kaimal) : voir § 5.
- The Astronomical Almanac, section D (formules de faible précision de la Lune) ; Meeus, J., 1998. *Astronomical
  Algorithms*.
- Schneekluth, H., Bertram, V., 1998. *Ship Design for Efficiency and Economy*, Butterworth-Heinemann (C_wp).

### Documents utiles
- Pineau-Guillou, L., et al., 2013. Atlas harmoniques de hauteurs et de courants de marée (PREVIMER).
- Le Hir, P., Silva Jacinto, R., 2001. *Courants, vagues et marées : les mouvements de l'eau*, fascicule Seine-Aval
  1.2.
- PIANC, 2014. *Harbour Approach Channels — Design Guidelines*, rapport 121.
- SHOM — *Instructions nautiques* Manche Est ; annuaire des marées (contrôle par ETDEL).
