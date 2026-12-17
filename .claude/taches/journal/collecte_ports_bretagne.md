<!-- ETDEL © 2026 — journal : collecte d'informations et cartes du SHOM des ports de commerce, secteur bretagne (17/12/2026) -->
# Collecte des ports de commerce, secteur bretagne (Saint-Malo à Ouessant et Brest)

**Secteur hors du monde `manche` livré aujourd'hui, dans l'emprise de sa projection.** Le monde livré (`Pytheas/monde/manche/monde.json`, emprise Lambert Manche x 443 600 à 792 600, y 407 800 à 667 000) s'arrête vers 2,1° O et 48,9° N, avant Saint-Malo ; ETDEL accepte d'agrandir la carte jusqu'à Ouessant (17/12/2026, par l'orchestrateur). Les ports de ce secteur sont dans l'emprise de la projection Lambert Manche (§ 7.3.1), pas dans le monde livré. Limite Sud provisoire du secteur : raz de Sein, 48°00′ N (à confirmer par ETDEL) ; limite Ouest : 6°30′ O.

## État pour une reprise
État au 17/12/2026, 21 h : **les douze ports de la liste sont traités** ; aucun lieu en cours. 40 jeux de vues au registre (40 lignes ajoutées en fin de `registre.csv`), chacun rangé dans `_SAUVEGARDE_SOURCES_SIMU\sources_monde\telechargements\<jeu>\` (`vues\`, `source.toml`, `carte.tif`, `controle\planche.png`), chaque assemblage regardé.
- **Niveaux** : le service sert ses dalles du niveau 0 au niveau 10 partout, mais chaque carte n'est nette qu'à son niveau natif ; au-delà elle n'est qu'agrandie, en deçà réduite. **Le niveau natif est celui de chaque carte, pas une règle générale.** Comparaisons d'une même vue aux trois niveaux : goulet de Brest, nette au 9, réduite au 8, agrandie au 10 ; Grand Jardin (Saint-Malo), le dessin du niveau 8 seulement agrandi au 9, une carte plus fine au 10 ; approche Ouest de Saint-Malo (à l'Ouest d'environ 322 300 Lambert-93), carte nette au 9, réduite au 8 ; à la bouée d'atterrissage même, le niveau 9 n'agrandit que la carte du niveau 8 (vue du soir). Ailleurs, le niveau retenu repose sur « nette au niveau 9 » et sur quatre vues de test au niveau 10 (goulet de Brest, Jaudy, Trieux, rade de Morlaix : agrandies). Plans de port : niveau 10. Chaque port a donc une vue d'ensemble au niveau 8 (5 m, réduite là où la carte est plus fine), son chenal au niveau observé et son port au niveau 10.
- Faits ainsi : Saint-Malo (chenal de la Petite Porte au niveau 10), Brest (goulet au niveau 9 ; Iroise au niveau 8 seulement), Roscoff-Bloscon, Tréguier, Le Légué, Lézardrieux, Paimpol, Saint-Quay-Portrieux, Perros-Guirec.
- Faits en partie, le service ne servant pas le plan du port : Morlaix (rade et rivière jusqu'à Plouézoc'h au niveau 9 ; cartouche B de la carte 7095 non servi), Lannion (rivière au niveau 9 jusqu'au quai de Loguivy ; ville au-delà du cadre du cartouche B, non servie).
- Rien à prendre au service : Pontrieux (Trieux non dessiné à grande échelle en amont de Lézardrieux).
- **Restant dû, dans l'ordre des rangs** : (1) les approches hors des chenaux sont au niveau 8, réduites là où la carte est plus fine : à reprendre au niveau natif observé vue par vue (comparer 9 et 10 sur la première vue de chaque carte) là où elles servent à la manœuvre (Saint-Malo : étendue de la carte du niveau 10 au-delà de la bande du chenal, non mesurée, et Ouest de 324 000, net au niveau 9 : chenal de la Grande Porte, Vieux Banc, bouée d'atterrissage, environ 15 vues ; Brest : Iroise de Saint-Mathieu au Petit Minou, environ 15 vues ; Roscoff : chenal de l'île de Batz à l'Ouest, environ 4 vues ; Tréguier : passe de la Gaine et passe du Nord-Est, environ 6 vues ; Le Légué : anse d'Yffiniac au Sud-Est, 2 vues ; Lézardrieux : chenal de Bréhat et Ferlas, environ 8 vues ; Morlaix : chenal de Tréguier à l'Est de l'île Louet, environ 4 vues) ; (2) hors du service : description de Brest (NGA Pub. 143, ouverte, non téléchargée) ; plans des ports de Morlaix, de Lannion et de Pontrieux dans les cartes MBTiles d'ETDEL (`etdel\cartes_shom`) : au centre de Lannion, le secteur 07 a des dalles jusqu'au zoom 17 (une dalle du zoom 16 regardée : plan de ville détaillé), piste pour le plan du port ; à l'écluse de Morlaix (secteurs 07 et 08) et à Pontrieux (secteur 07), aucune dalle aux zooms 14 à 17 au point testé ; numéros et échelles des cartes : non trouvés ; (3) recompter les sources ouvertes autour de Paimpol, Saint-Quay-Portrieux, Lannion et Perros-Guirec ; (4) **limites des plans au niveau 10 non atteintes** : les jeux à 1 m sont nets jusqu'à leur bord (Saint-Malo port et chenal, Brest, Roscoff, Tréguier, Le Légué, Lézardrieux, Paimpol, Perros) ; l'étendue de chaque plan n'est pas mesurée. À Saint-Malo, la carte du niveau 10 couvre au moins le chenal du Grand Jardin à la rade ; son étendue complète et le nombre de vues sont à mesurer avant de décider de la prendre entière.
- **Décision d'ETDEL (17/12/2026, par l'orchestrateur)** : zone fine pour Saint-Malo, Roscoff-Bloscon et Brest ; les neuf autres ports du secteur en décor ; limite Sud au raz de Sein.
- **Conséquence pour le restant dû (1)** : les approches au niveau natif ne sont dues que pour les trois ports en zone fine, et elles sont faites (Iroise, Saint-Malo Ouest, chenal de l'île de Batz). Celles de Tréguier, du Légué, de Lézardrieux et de Morlaix (ports en décor) ne sont pas prises : à reprendre seulement si l'un d'eux passe en zone fine. Les amers de Saint-Malo, Roscoff-Bloscon et Brest sont relevés à part (tâche `amers_ports.md`, rapports dans `sources_monde\releves_amers\<port>\RAPPORT.md`).
- **Soir du 17/12, après le contre-ordre** : NGA Pub. 143 (jeu `msi_nga_pub143`, `msi_nga/Pub143bk.pdf`, capture Wayback du 10/10/2025, téléchargée le 17/12/2026 et inscrite au registre par la session voisine `collecte_bretagne_sud`, commit efa263c de sa branche ; ligne identique ajoutée ensuite à ce registre, à la demande de l'orchestrateur, à dédoublonner à la fusion) ; fiche de Brest complétée d'après elle (section 2) ; liste des ports de 48°00′ à 48°18′ N établie (section 13) : **aucun port de commerce** d'après la source (Douarnenez indéterminé), donc aucune vue ; Iroise de Brest reprise au niveau natif 9 (`shom_raster_marine_brest_iroise_2m5`, 12 vues, 41 jeux au registre). Restant dû (1) : l'Iroise est faite ; Saint-Malo Ouest est pris au niveau 9 de 318 734 à 322 439 Lambert-93 (`shom_raster_marine_saint_malo_ouest_2m5`, 10 vues, 42 jeux au registre) ; Roscoff : chenal de l'île de Batz à l'Ouest pris au niveau 9 (`shom_raster_marine_roscoff_batz_2m5`, 4 vues, 43 jeux et la Pub 143 au registre) ; à Saint-Malo, la bouée d'atterrissage est au niveau natif 8 (déjà prise à 5 m) ; restent facultatifs l'Ouest de 318 734 (Saint-Briac, Lancieux : décor, loin des chenaux) et l'étendue de la carte du niveau 10 au-delà de la bande du chenal, déjà prise à 1 m ; (2) : la description de Brest est faite, la table des postes est relue (texte brut du PDF, colonnes en ordre) ; Pub 143 inscrite aussi à ce registre, ligne identique à celle de la branche `collecte_bretagne_sud` (demande de l'orchestrateur ; à dédoublonner à la fusion).
- Outils de travail (non versionnés) recopiés avec leur mode d'emploi dans le dossier de notes partagé des sessions, `collecte_bretagne_outils\` (`ranger_vues.py`, `controler_carte.py`, `inscrire.py`, script de la page) ; le scratchpad de la session ne survit pas à l'extinction.

## Emprise du monde
- Mise à jour (17/12/2026, contre-ordre d'ETDEL) : la limite Sud de la tâche passe provisoirement à 48°00′ N (raz de Sein), au Sud des 48°18′ N de la région au § 7.3.1 ; la rade de Brest entière, la presqu'île de Crozon, Camaret et la baie de Douarnenez entrent dans le secteur. Ce qui suit a été établi sur la limite de 48°18′ N.
`docs/30_monde.md` § 7.3.1 : emprise de la région 6°30' O à 2°36' E, 48°18' N à 51°18' N. Toute la côte nord de Bretagne, de Saint-Malo à Ouessant, y tombe. Au sud, la limite 48°18' N passe au sud de l'entrée du port de commerce de Brest (brise-lames à 48°22,1' N, Pub 113 n° 176 et 178), du goulet (Petit-Minou 48°20,2' N, Portzic 48°21,5' N, Pub 113 n° 152 et 160) et du Conquet (48°21,6' N, n° 84.1) ; elle coupe le sud de l'Iroise et de la rade (Toulinguet 48°16,8' N et Camaret 48°16,9' N, n° 140 et 144, sont hors de l'emprise). **Tous les ports de la liste ci-dessous sont dans l'emprise** ; la rade de Brest l'est en partie.

## Liste des ports du secteur (avant toute capture)
Source : NGA Pub. 191, Sailing Directions (Enroute) English Channel (jeu `msi_nga_pub191`), secteur 3 « Ile d'Ouessant to Nez de Jobourg », pages PDF 85 à 104 ; feux : NGA Pub. 114 List of Lights 2026, « France-North Coast », PDF 131 à 135, et Pub. 113 List of Lights 2025, « France-West Coast », PDF 29 à 31 (jeu `msi_nga`). Classement par la longueur et le tirant d'eau maximaux admis que donne la Pub 191, puis le trafic décrit (relevé par un sous-agent, pages citées port par port dans les fiches).

| Rang | Port | Navire maximal admis (Pub 191) | Pages PDF |
|---|---|---|---|
| 1 | Saint-Malo | 16 000 dwt, 150 m, 22 m de large, 9 m ; ferries, ro-ro, croisière, vrac, pétroliers, conteneurs | 102 à 104 |
| 2 | Brest | non décrit par la Pub 191 (renvoi à la Pub. 143, absente du registre) ; port de commerce, entrées et alignements portés par la Pub 113 (n° 176 à 196) | 86 ; Pub 113 p. 29 à 31 |
| 3 | Roscoff-Bloscon | 5 000 dwt, 6 m ; fret 120 m, ferries 150 m | 90 à 92 |
| 4 | Tréguier | 110 m, 6,7 m (VE) | 94 |
| 5 | Le Légué (Saint-Brieuc) | 83 m, 5 m (VE) ; Cesson 120 m | 99 à 101 |
| 6 | Lézardrieux | 80 m, 8 m (VE) | 96 et 97 |
| 7 | Paimpol | 80 m (58 m par l'écluse), 4,6 m (VE) | 97 et 98 |
| 8 | Morlaix | 63 m, 4 m (VE) | 91 et 92 |
| 9 | Pontrieux | 60 m, 4,5 m (VE) | 97 |
| 10 | Saint-Quay-Portrieux | 47 m, 700 gt, 3,5 m | 99 |
| 11 | Lannion | 50 m, 4 m (VE) | 92 et 93 |
| 12 | Perros-Guirec | 40 m, 4 m (VE), aucun trafic de commerce décrit | 94 |

Entre 48°00′ N et 48°18′ N (extension du contre-ordre) : aucune source au registre ne décrit les ports de ce bandeau (la Pub 191 ne les décrit pas ; les Pub 113 et 114 ne donnent que des feux) ; leur liste est établie d'après la NGA Pub. 143 à la section 13 : aucun port de commerce. Brest, décrit par la Pub. 143 (navires jusqu'à 320 m et 10,7 m de tirant d'eau, § 1.10, PDF 22), est le premier port du secteur ; le rang 2 de ce tableau, tenu faute de source au départ, ne change rien à la suite (zone fine décidée par ETDEL pour Saint-Malo, Roscoff-Bloscon et Brest). Le Conquet : aucun trafic de commerce décrit (seule la station radio « Brest-le-Conquet » est citée) ; hors liste. Dahouet, Binic, Erquy : pêche et plaisance d'après la Pub 191 ; hors liste. Ouessant : feux et VTS seulement.

## Bassins de commerce et décor (§ 7.5.2), d'après la Pub 191
Règle du § 7.5.2 : un bassin, ou un cours d'eau, est « de commerce » et simulé s'il porte un poste à quai de commerce accessible à un navire de 50 m (carte, instructions nautiques, site du port) ; sinon décor. Lecture des valeurs de la Pub 191 (pages aux fiches), à confirmer à la fiche de zone :
- Saint-Malo : bassins Vauban, Jacques Cartier, Duguay-Trouin et Bouvet, terminal ro-ro extérieur : commerce (120 à 150 m) ; anse des Sablons (plaisance) : décor.
- Brest : port de commerce (bassins n° 1 à 6, formes, quais de réparation, poste des pétroliers, terminal vraquier) : commerce (longueurs non données par la Pub 191 ; postes de `shom_ports`) ; port du Château (plaisance) et port militaire : décor, hors de la tâche.
- Roscoff-Bloscon : Bloscon (trois quais : brise-lames de 240 m à 7 m, 120 m à 5 m, 90 m à 3,5 m ; ferries 150 m, fret 120 m ; postes ① à ⑤ sur la carte) : commerce ; vieux port de Roscoff (assèche de 3 à 5 m) : à classer à la fiche.
- Tréguier : Grand Quai et quai Guézennec (110 m) : commerce, la rivière du Jaudy jusqu'au port simulée ; port de plaisance : décor.
- Le Légué : bassins intérieurs (83 m), Ville Gilette (90 m), Cesson (120 m) : commerce ; chenal du Gouët simulé.
- Lézardrieux : quai de 80 m : commerce ; marina : décor ; le Trieux en aval simulé.
- Paimpol : bassins n° 1 et 2 (80 m, 58 m par l'écluse) : commerce.
- Morlaix : avant-port et bassin à flot (63 m) : commerce, mais le plan n'est pas servi.
- Pontrieux : bassin à flot (60 m) : commerce, plan non servi.
- Saint-Quay-Portrieux : vieux port, 47 m au plus : sous 50 m, décor ; nouveau port : aucun trafic de commerce décrit, à classer à la fiche.
- Lannion : 50 m au plus : à la limite, à classer à la fiche.
- Perros-Guirec : 40 m au plus, aucun trafic de commerce : décor.

## Méthode des vues (17/12/2026)
- Navigateur intégré, page `…/SHOM/France_RasterMarine/MapServer?f=jsapi` (ArcGIS JavaScript 3.7), aucun compte ni connexion. La page porte elle-même un jeton dans l'adresse de sa couche ; il expire en une demi-heure environ (dalles refusées en 403, vues blanches) : la page est alors rechargée, et les deux scripts reposés. Une seule requête a été faite hors de l'affichage, la description de la couche (`/MapServer/0?f=json`, avec le jeton de la page) pour y chercher un catalogue des cartes : il n'y en a pas. Fenêtre réglée à 800 × 720 pour que la capture ne soit pas réduite (800 × 720 pixels vérifiés au rangement) ; carte de la page : 776 × 648 pixels à (12, 48) dans la capture (`rect`).
- La page ne publie pas sa carte en variable globale : la carte est retrouvée par une enveloppe posée sur les méthodes du prototype `esri/map`, puis centrée par `centerAndZoom` sur un point Lambert-93 et un niveau ; l'emprise notée est `map.extent` relue après le chargement des dalles (`map.updating` faux), telle que la page la donne.
- Pas entre vues : 706 pixels en largeur, 598 en hauteur, pour que les coins d'habillage masqués par `carte_shom.py` (boutons de zoom 62 × 95 pixels, mention et logo à partir de la colonne 560 et de la ligne 605) soient repris des vues voisines. Un premier essai à 36 et 28 pixels de recouvrement laissait des trous noirs au milieu de l'assemblage : refait.
- Rangement par deux scripts de travail (scratchpad, non versionnés) : copie des captures en `vues/vue_NN.jpg` et écriture de `source.toml` (même format que les relevés de la Seine), puis `python -m outils.monde_s57.carte_shom telechargements/<jeu>` (Python de `monde_production\.venv`). Registre : ligne ajoutée en fin de fichier, nb_fichiers, octets et empreinte calculés par la fonction `empreinte` de `outils/monde_socle/registre.py`.
- Après un changement de niveau, la carte peut garder un instant un fondu de l'ancien niveau : une vue de test au Grand Jardin l'a montré ; les premières vues de chaque série ont été regardées, aucune n'en porte.
- Contrôle : planche `controle/planche.png` dans le dossier du jeu (aperçu réduit et vignettes agrandies quatre fois, centrées sur des feux du jeu `shom_balisage`, couche `lights`, croix rouge à la position du feu). Le monde `manche` n'a pas de zone fine en Bretagne : le recalage se fait sur le Balisage maritime du SHOM, au lieu d'un point du monde.
- Boîte de chaque `carte.tif` : rectangle en Lambert Manche qui contient toutes les vues (un premier assemblage sur l'intérieur des vues coupait le Nord du bassin Duguay-Trouin et, à Brest, plus de 300 m du port, la convergence des méridiens entre Lambert-93 et Lambert Manche tournant les vues de quelques degrés). Les coins hors des vues sont en noir, canal de validité nul ; la couverture donnée est la part valide de la boîte.
- Les vues de terre seule, ou d'une carte à petite échelle agrandie sans le lieu, prises pour reconnaître l'emprise sont écartées des jeux (dites port par port) ; elles restent dans le dossier de travail de la session, non rangées.
- Les numéros et échelles des cartes du SHOM ne sont pas donnés par le service (aucune couche de catalogue ; les cartouches ne sont pas dans les vues), ni par la Pub 191 (vignette « Chart information » en image), ni par aucun jeu du registre : non trouvés, partout ci-dessous.

## 1. Saint-Malo — fait
### Fiche
- **Classement** (Pub 191, PDF 102 à 104) : ferries vers les îles Anglo-Normandes et le Royaume-Uni, ro-ro, croisière, vrac, chimiquiers et pétroliers, conteneurs ; jusqu'à 16 000 dwt, 150 m (147 m pétroliers), 22 m de large, 9 m. Bassins Vauban (150 m, 9 m), Duguay-Trouin (120 m, 6 m), Bouvet (120 m, 6 m), Jacques Cartier (150 m, 9 m) ; écluse 154 × 24 m, 1,7 m sur le seuil, environ 2 h de part et d'autre de la PM ; terminal ro-ro extérieur 7 m. Chenaux de la Grande Porte (6,4 m) et de la Petite Porte (10,5 m) de jour et de nuit, trois autres de jour seulement. Pilotage obligatoire au-dessus de 45 m, embarquement environ 1 mille au N de la bouée d'atterrissage (48°42,4' N 2°07,3' W). Remorquage obligatoire au-dessus de 100 m sans propulseur d'étrave.
- **Cartes du SHOM** : numéros et échelles non trouvés (voir Méthode). Le service sert sur la zone, au niveau 8, deux cartes de gammes différentes (la limite se voit dans les vues : à l'Ouest d'environ 322 300 Lambert-93 (limite revue le soir sur les vues au niveau 9) une carte plus fine, réduite à ce niveau, nette au niveau 9) ; au niveau 10, une carte plus détaillée sur le chenal et le plan du port.
- **Feux portés par la carte** (lus sur les vues ; position : jeu `shom_balisage`, couche `lights`) :
  | Feu | Inscription de la carte | Position (`shom_balisage`) | Pub 114 |
  |---|---|---|---|
  | Le Grand Jardin (alignements 129°42' avec La Balue, 089°06' avec Rochebonne) | Phare Fl(2)R.10s24m17M | 48,67003 N, −2,08285 | 7980 |
  | Les Courtis | Fl.G.4s14m7M | 48,67436 N, −2,09669 | 7976 |
  | Le Buron | Fl(4)G.15s15m7M | 48,65544 N, −2,06099 | 7972 (portée 7 confirmée par la carte) |
  | La Plate | Q.WRG.11m (cardinale N) | non relevée | 7988 (caractère Q confirmé par la carte) |
  | Môle des Noires, tête | VQ.R.11m6M, Horn(2)20s | 48,6421 N, −2,03185 | 8008 |
  | Les Bas-Sablons (alignement avant 128°36') | Dir F.G.20m22M | 48,6361 N, −2,02173 | 8000 |
  | La Balue (alignement arrière) | hors des vues ; 69 m (Pub 114, F.G, 25 M) | 48,62664 N, −2,00395 | 8004 |
  | Rochebonne (arrière, 089°) | hors des vues ; F.R, 40 m, 24 M (Pub 114) | non relevée | 7984 |
  | Bassin Jacques Cartier | F.R.23m7M | 48,64626 N, −2,0113 | — |
  | Chenal du port (tête Ouest) | Fl.R.4s3m1M | 48,6407 N, −2,02927 | — |
  | Bouée d'atterrissage « Saint-Malo » | Iso.4s, RW | non relevée | — |
  | Cap Fréhel (atterrissage Ouest) | hors des vues ; Fl(2)W 10 s, 85 m, 29 M (Pub 114) | — | 7960 |
- **Amers** (Pub 191 PDF 102 à 104) : remparts et cathédrale à flèche (conspicuous) ; tour de La Balue (37 m, prominent) ; tour de Rochebonne (20 m, prominent) et mât radio à 0,7 mille SE (conspicuous) ; île de Cézembre (deux sommets, 38 m sur la carte) ; ruines du fort de la Grande Conchée ; rochers Les Cheminées ; barrage de la Rance. Sur la carte : clocher Sp (90) et Sp (71), château d'eau, silo, « Le clocher à 221° / Church tower 221° ».
- **Marée** : RAM 2025 (`shom_ram`, RAM.csv ligne 40), site Saint-Malo (48,641167 N, −2,0275) : PHMA 13,59 ; PMVE 12,2 ; PMME 9,3 ; NM 6,78 ; BMME 4,3 ; BMVE 1,5 ; PBMA 0,01 m au-dessus du ZH ; ZH à −6,289 m IGN69 (repère N.Q.K3L3-45). Pub 191 : courants de 2 à 2,5 nœuds au port, jusqu'à 3,2 nœuds dans les chenaux. Marégraphe REFMAR : aucun à Saint-Malo dans `shom_refmar`.
- **Sources ouvertes déjà au registre** (relevé d'un sous-agent, boîte de ±5 km autour du site RAM) : Balisage maritime SHOM 222 objets (55 bouées, 60 balises, 45 feux, 62 amers) ; épaves 15, obstructions 34 ; `shom_ports` 49 postes à quai nommés (quais du Naye, Trichet, du Val, Nord…), 4 grues, station de pilotage 48,7063 N −2,1213 ; câbles 2, conduites 11 ; `shom_reglementation` (32 zones réglementées, 16 lignes de navigation, 23 mouillages, 10 alignements) ; HOMONIM Atlantique 100 m ; RGE ALTI 25 m (dalle 320000_6840000) ; Copernicus GLO-30 (dalle N48 W003) ; OSM Bretagne (`osm_geofabrik_bretagne`) ; trait de côte HISTOLITT, limite transversale de la mer. Fenêtres LiDAR HD et BD TOPO des seuls amers (malo_beffroi, malo_chateau_eau, malo_fleche…).
- **Manque** : LiDAR HD IGN du port (MNT et MNS, dalles de 1 km), BD TOPO et BD ORTHO du port, RGE ALTI 1 m ou 5 m, Litto3D (aucun bloc breton au registre ; existence d'un produit ouvert sur ce secteur non vérifiée), MNT bathymétrique côtier plus fin que 100 m (aucun EMODnet sur la côte bretonne nord), atlas de courants 2D (seuls baie de Seine et Pas-de-Calais au registre), extrait Overpass d'OpenSeaMap.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_saint_malo_5m` | 8 (5 m/px) | 9 (3 × 3) | 439 000 à 450 500, 375 400 à 385 300 | 2 300 × 1 980 px | 87,9 % |
| `shom_raster_marine_saint_malo_1m` | 10 (1 m/px) | 11 (4 + 4 + 3) | 448 100 à 451 200, 376 200 à 378 300 | 3 100 × 2 100 px | 74,9 % |
| `shom_raster_marine_saint_malo_chenal_1m_1` | 10 (1 m/px) | 4 | 446 000 à 448 300, 377 200 à 378 600 | 2 300 × 1 400 px | 57,5 % |
| `shom_raster_marine_saint_malo_chenal_1m_2` | 10 (1 m/px) | 6 | 444 500 à 447 600, 378 300 à 379 800 | 3 100 × 1 500 px | 58,6 % |
| `shom_raster_marine_saint_malo_chenal_1m_3` | 10 (1 m/px) | 6 | 443 700 à 446 100, 379 400 à 381 500 | 2 400 × 2 100 px | 54,3 % |
| `shom_raster_marine_saint_malo_ouest_2m5` | 9 (2,5 m/px) | 10 (2 × 5) | 437 300 à 441 600, 375 300 à 383 200 | 1 720 × 3 160 px | 82,3 % |
Emprise Lambert-93 : 5 m, 320 500 à 331 440 × 6 848 700 à 6 857 920 (de la bouée d'atterrissage et du Vieux Banc à l'Ouest jusqu'au port, Cézembre et la Grande Conchée au Nord) ; 1 m, 329 200 à 332 094 × 6 849 000 à 6 850 844 (le coin Nord-Est, sur la terre, non pris) ; chenal à 1 m, 325 000 à 329 306 × 6 850 102 à 6 854 338, bande d'environ 700 m de part et d'autre de l'axe de la Petite Porte, du Grand Jardin à la rade, en trois jeux (une seule boîte diagonale serait couverte à moins de 50 %, seuil de `carte_shom.py`). Le service sert sur le chenal, au niveau 10, une carte plus détaillée qu'au niveau 8 (vue au Grand Jardin : « PHARE LIGHTHOUSE », isobathe de 10 m) : le jeu à 5 m reste la vue d'ensemble des approches.

### Contrôle (planches regardées)
- 5 m (planche refaite et regardée après l'élargissement de la boîte) : raccords sans couture visible entre les 9 vues (traits de sondes et de chenaux continus), habillage absent à l'intérieur ; deux taches noires au bord seulement (bouton de zoom de la vue Sud-Ouest, logo de la vue Sud-Est), hors des eaux du chenal. Recalage : Grand Jardin, Le Buron, Les Courtis, Môle des Noires : la croix tombe sur le point du symbole à 2 pixels près, soit **10 m au plus**.
- 1 m : planche refaite et regardée après l'élargissement de la boîte (bassin Duguay-Trouin entier) ; raccords sans couture entre les 11 vues ; noir au coin Nord-Est (vue non prise, sur la terre) et aux coins de la boîte. Recalage : Môle des Noires, Fl.R.4s, F.Vi de la gare maritime, F.R.23m : croix au centre de l'étoile à 1 pixel près, **1 m au plus**.
- Chenal à 1 m (trois planches) : raccords sans couture ; Grand Jardin, Le Sou, Le Buron, Les Pierres Garnier n° 8, Clef d'Aval n° 10, Les Patouillets, Les Grelots, n° 12 : croix sur le pied du symbole à 1 pixel près (**1 m au plus**).
- Ouest à 2,5 m (pris le 17/12 au soir) : Lambert-93 318 734 à 322 439 × 6 848 700 à 6 856 300 (île Agot, île du Perron, les Herplux, Nerput, la Folette, Basse Richeux, alignement Rochebonne–Grand Jardin 089,1°). La carte du niveau 9 n'y est native qu'à l'Ouest d'un trait vers 322 300 Lambert-93 : à l'Est (Saint-Lunaire, la Roche Pelée, pointe du Décollé), le niveau 9 ne sert que l'agrandissement de la carte du niveau 8 ; ces vues ont été prises puis écartées. Raccords sans couture ; cardinales de la Moulière de Saint-Briac et de Nerput, bouée rouge des Herplux : croix sur le symbole ; un feu du balisage tombe hors des vues. Bouée d'atterrissage « Atterrage Saint-Malo » (Balisage du SHOM, couche `boysaw` : 48,68980 N, −2,12122, soit 323 298 × 6 855 515 Lambert-93) : vue au niveau 9 le 17/12 au soir, la carte n'y est que l'agrandissement de celle du niveau 8 (texte gros et flou) ; son niveau natif est donc 8, déjà couvert par `shom_raster_marine_saint_malo_5m`. La note du matin « nette au 9 à l'Ouest de 324 000 » est corrigée : le niveau 9 n'est natif qu'à l'Ouest d'environ 322 300 Lambert-93.
- Reste : vues du barrage et de l'aval de la Rance non prises (hors du port de commerce) ; Rochebonne et La Balue, arrière des alignements, hors des vues (sur la terre).

## 2. Brest — fait
### Fiche
- **Classement** : la Pub 191 ne décrit pas Brest (PDF 86 : mouillage sûr en rade de Brest pour tous navires ; l'Iroise « fronts the W approaches to the Port of Brest » ; renvoi à la Pub. 143, absente du registre). Tirant d'eau, longueur admise et quais : **non trouvés** dans les sources au registre. Le jeu `shom_ports` (BDML_PORTS 16/06/2021) nomme « Port de Brest », « Port de Commerce », « Base Navale », 45 postes à quai (postes 1 à 16, Jean-Bart, A à Y), 46 grues, 1 barrage antipollution ; station de pilotage 48,3035 N −4,6813, pilotage obligatoire au-dessus de 50 m à l'Est de la ligne Saint-Mathieu–Toulinguet (attribut INFORM). Sur la carte (niveau 10) : bassins n° 1 à 6, formes de radoub n° 1 à 3, quais de réparation n° 1 à 5, poste des pétroliers, poste des caboteurs, terminal vraquier, poste des câbliers, RoRo, silos ; profondeurs entretenues des postes renvoyées à la « nota 3 » de la carte (non visible dans les vues).
- **Cartes du SHOM** : la carte servie au niveau 8 porte deux fois « Utiliser carte 7399 (INT 1833) » sur le port et la rade abri, et une limite de carte « 7399 (INT 1833) » au banc du Corbeau : **7399 (INT 1833)** est le plan du port servi au niveau 10. Échelle non lue ; numéro de la carte d'approche non lu.
- **Feux** (Pub 113 List of Lights 2025, PDF 29 à 31 ; inscriptions lues sur les vues ; positions `shom_balisage`, couche `lights`) :
  | Feu | Pub 113 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | Petit-Minou (alignement 068° avec Portzic) | 152 : Fl(2)W.R 6 s, 32 m, W 17 | Fl(2)WR… (niveau 8) | 48,33652 N, −4,61432 |
  | Roche Mengam (danger isolé) | 154 : Fl(3)W.R 12 s, 10 m, W 9 | Fl(3)WR.12s10m | 48,33874 N, −4,57586 |
  | Pointe du Portzic | 160 : Oc(2)W.R 12 s, 56 m, W 17 | Oc(2)WR.12s56m, Dir Q.54m, Dir Q(6)+LFl.15s54m | 48,35828 N, −4,53401 |
  | Port de commerce, jetée du Sud (passe de l'Est) | 192 et 196 : Oc(2)R et Oc(2)G 6 s | Oc(2)R.6s8m5M ; Oc(2)G.6s7m5M | 48,3783 N, −4,47458 ; 48,37937 N, −4,47538 |
  | Passe Ouest (de la Santé) | 184 et 188 : Iso.G et Iso.R 4 s | Iso.R.4s11m4M ; Iso.G.4s9m8M | 48,37803 N, −4,48501 (Iso.R) |
  | Alignement d'entrée (343°30') | 180 et 180.1 : Q.W.R.G 17 m ; Q.W 32 m | Dir Q.32m9M ; Dir Q.WRG.24m (Vigie, Penfeld) | 48,38073 N, −4,49405 |
  | Brise-lames E et O de l'entrée | 176 et 178 : Q.G et Q.R, 10 m | Q.R.10m9M (niveau 8) | non relevées |
  | Océanopolis (Moulin Blanc) | — | Iso.G.4s3M | 48,37532 N, −4,4455 |
  | Chenal du port : R4, R6, R3, FORME 3 | — | Fl(3)R.12s, Fl.R.4s, Fl(3)G.12s, Q(6)+LFl.15s | non relevées |
  | Saint-Mathieu (alignement 158° avec Kermovan) | 104 : Fl.W 15 s, 56 m, 24 M | Phare Fl.15s56m24M (jeu Iroise) | 48,32987 N, −4,7709 |
  | Kermovan (Le Conquet) | 84 : Fl.W 5 s, 20 m, 22 M | Fl.5s20m22M (jeu Iroise) | 48,362 N, −4,78988 |
  | Les Vieux Moines | — | Fl.R.4s12m (jeu Iroise) | 48,32216 N, −4,77711 |
  | Charles Martel | — | Fl(4)R.15s (jeu Iroise) | 48,31558 N, −4,69807 |
  | Lochrist | 88 : Oc(3)W 12 s, 49 m | non lu (sur la terre, non dessiné à ce niveau) | 48,34255 N, −4,76355 |
  | Le Four, Corsen, Pierres Noires | 48, 80, 116 | hors des vues | — |
- **Amers** : la Pub 191 n'en cite pas pour Brest. Sur la carte : Préfecture maritime, Vigie, château (Tr), silos, Monument américain, clochers Saint-Louis et Saint-Sauveur, château d'eau de Plougastel (« Le château d'eau de Plougastel et la tourelle du Mengam ≠ 074,5° »), pylônes (R Lts) 169 et 172 m, Ifremer (R Lts).
- **Marée** : RAM 2025 ligne 88, site Brest (48,3825 N, −4,494722) : PHMA 7,93 ; PMVE 7,05 ; PMME 5,5 ; NM 4,14 ; BMME 2,7 ; BMVE 1,15 ; PBMA 0,25 m au-dessus du ZH ; ZH à −3,635 m IGN69 (repère NO-47). Marégraphe REFMAR de Brest au registre (`shom_refmar\brest`).
- **Sources ouvertes au registre** (sous-agent, ±5 km) : balisage 132 objets (38 bouées, 29 balises, 67 feux, 19 amers) ; épaves 22, obstructions 381 (champ concentré en rade, à regarder) ; câbles 15, conduites 8 ; zones réglementées 15 ; HOMONIM Atlantique 100 m ; RGE ALTI 25 m (dalle 140000_6830000) ; OSM Bretagne ; HISTOLITT ; LTM ; REFMAR Brest. Fenêtres LiDAR HD et BD TOPO des seuls amers.
- **Complément d'après la NGA Pub. 143** (secteur 1, § 1.8 à 1.11, pages PDF 18 à 23 ; extrait relu par un sous-agent, lignes renvoyant au texte de la Pub) :
  - **Navire maximal** : « generally, vessels up to 320 m in length and 10.7 m draft can be handled » (§ 1.10, PDF 22). Installations : marchandises générales, vrac, frigorifique, conteneurs, passagers, pétroliers.
  - **Accès** : Avant Goulet entre Saint-Mathieu et Toulinguet ; Goulet partagé par le plateau des Fillettes et la roche Mengam : passe Nord draguée 11 m (la plus employée par les océaniques), passe Sud 12 m (§ 1.9, PDF 18). Chenal du Petit Leac'h dragué 12 m (connaissance locale), Grand Leac'h 11 m et Toulinguet 8,5 m, petits navires seulement (§ 1.8). Rade Abri : entrée principale entre les digues à 1,9 mille ENE du Portzic, 11 m au moins ; port de commerce par la passe de l'Ouest (140 m de large, 6,7 à 7,1 m) ou la passe de l'Est (120 m, 5,8 m) (§ 1.10, PDF 22).
  - **Postes** (table « Brest--Berth Information », PDF 20, relue par `pdftotext -raw`, colonnes : longueur, profondeur à quai, LOA et tirant d'eau maximaux) :
    | Terminal | Poste | Longueur | Prof. à quai | LOA max | Tirant max | Usage |
    |---|---|---|---|---|---|---|
    | Marchandises générales | Quai Malbert | 215 m | 5,8 m | 45 m | 3,8 m | navires rapides |
    | | Quai Éperon 3 | 140 m | 9,5 m | 134 m | 6,4 m | divers |
    | | Quai Ouest 5 | 173 m | 7,5 m | 85 m | 5,2 m | divers |
    | | Quai Ouest 6 | 146 m | — | 145 m | 8,3 m | huiles végétales |
    | | Quai Nord 5 | 308 m | 7,0 m | 203 m | 7,0 m | croisière, colis lourds, divers, frigorifique |
    | | Quai Est 5 (intérieur) | 250 m | 9,5 m | 168 m | 7,4 m | conteneurs, divers |
    | | Quai Est 5 (extérieur) | 195 m | 9,5 m | 114 m | 6,0 m | divers |
    | Atlantic Marine Base | quai | 100 m | 6,5 m | 100 m | — | câbliers |
    | Agri-vrac | Quai Caboteurs 6 | 110 m | 6,5 m | 99 m | 4,7 m | ciment |
    | | Quai Sud 6 | 225 m | 12,7 m | 229 m | 11,8 m | grain, divers |
    | | Quai Est 6 | 167 m | 10,0 m | 183 m | 8,7 m | grain, divers |
    | Multimodal | NE | 355 m | 11,0 m | 339 m | 11,0 m | croisière, ro-ro/lo-lo, conteneurs, frigorifique, divers ; 610 m continus avec SW |
    | | SW | 255 m | 11,0 m | 294 m | 10,4 m | idem |
    | Réparation | 1 | 320 m | 8,5 m | — | — | attente de forme |
    | | 4 | 400 m | 9,3 m | — | — | attente de forme |
    | | 5-Tanker 1 | 95 m | 11,5 m | 184 m | 8,5 m | chimiques, produits blancs, GPL ; 430 m continus |
    | | 5-Tanker 2 | 100 m | 11,5 m | 189 m | 9,5 m | idem |
    | | 5-Tanker 3 | 120 m | 11,5 m | 118 m | 7,2 m | idem |
    Réparation : quais de 305 à 430 m, 8,0 à 10,6 m ; trois formes, la plus grande 420 × 80 m, 8 m sur le seuil (§ 1.10, PDF 22).
  - **Pilotage** : obligatoire à partir de 50 m à l'Est de la ligne Saint-Mathieu–Toulinguet, de 40 m dans l'Elorn et l'Aulne, et pour hydrocarbures ou marchandises dangereuses ; ETA 18 h avant, préavis détaillé 48 h, VHF 12 ; embarquement par beau temps en 48°18′12,6″ N, 4°40′52,8″ W, par mauvais temps vers l'anse de Camaret ou dans le Goulet (§ 1.9, PDF 19 et 20).
  - **VTS** : obligatoire à partir de 25 m (Avant Goulet, Goulet, rade à l'Ouest de 4°26,0′ W, baie de Douarnenez) ; plus de 300 gt : « Brest Approaches » VHF 8 ou 16 au moins 1 h avant le Goulet, passe Nord ou Sud attribuée ; à l'arrivée « Base Navale » VHF 74 (§ 1.9, PDF 20 et 21). Chenal d'accès obligatoire et zone d'attente au Sud de Saint-Mathieu pour les navires de plus de 1 600 gt portant hydrocarbures ou marchandises dangereuses.
  - **Marée** (§ 1.10, PDF 21) : HAT 7,9 ; MHWS 7,0 ; MHWN 5,5 ; MSL 4,13 ; MLWN 2,7 ; MLWS 1,1 ; LAT 0,3 m, concordant avec la RAM à 0,1 m près. Courants du Goulet : flot ENE à E 2 à 4 nd, jusant WSW à W 2,2 à 4,7 nd ; rade, 2,4 à 3,6 nd en vives-eaux au Nord (§ 1.10, PDF 21 et 22).
  - **Restrictions et dangers** : base navale à l'Ouest de Rade Abri et dans la Penfeld, interdite sans autorisation ; partie Sud de la rade sous contrôle de la marine ; interdictions autour de l'île Longue et de l'anse du Fret ; banc de Saint-Pierre (8,5 m), banc du Corbeau (1,3 m), basse du Renard (3 m) ; fondations immergées à 15 m des têtes de digue de Rade Abri (§ 1.10 et 1.11, PDF 21 à 23). Remorquage : deux numéros seulement, sans détail.
- **Manque** : LiDAR HD, BD TOPO, BD ORTHO, RGE ALTI fin, Copernicus GLO-30 (dalle N48 W005 absente), Litto3D, MNT côtier fin, atlas de courants de la rade et du goulet, numéro de la carte d'approche et échelle de la 7399.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_brest_5m` | 8 (5 m/px) | 10 (5 × 2) | 251 900 à 270 300, 346 600 à 353 900 | 3 680 × 1 460 px | 82,8 % |
| `shom_raster_marine_brest_1m` | 10 (1 m/px) | 15 (5 × 3) | 266 200 à 270 000, 351 300 à 353 400 | 3 800 × 2 100 px | 82,7 % |
| `shom_raster_marine_brest_iroise_5m` | 8 (5 m/px) | 7 (3 + 3 + 1) | 241 400 à 252 900, 344 700 à 354 600 | 2 300 × 1 980 px | 69,4 % |
| `shom_raster_marine_brest_goulet_2m5` | 9 (2,5 m/px) | 15 (7 + 5 + 3) | 255 400 à 268 300, 347 500 à 352 900 | 5 160 × 2 160 px | 59,7 % |
| `shom_raster_marine_brest_iroise_2m5` | 9 (2,5 m/px) | 12 (6 × 2) | 245 100 à 256 100, 345 800 à 349 500 | 4 400 × 1 480 px | 81,7 % |
Emprise Lambert-93 : goulet à 2,5 m, 135 500 à 148 030 × 6 830 700 à 6 835 310 ; Iroise, 121 600 à 132 540 × 6 828 600 à 6 837 820 (Saint-Mathieu, Sud du chenal du Four, Le Conquet et Kermorvan, Bertheaume ; deux vues de terre au Nord-Est écartées), raccordé au jeu suivant ; 5 m, 132 000 à 150 000 × 6 830 000 à 6 836 230 (Bertheaume, Petit Minou, goulet, rade abri, port de commerce, banc du Corbeau, Moulin Blanc) ; 1 m, 146 300 à 149 900 × 6 833 900 à 6 835 744 (jetée Est au polder et Océanopolis). Non pris : le Nord des bassins n° 1 à 3 au-delà de 6 835 744 (sur la terre, quai Armand Considère compris), la Penfeld et le port militaire (hors commerce), le port du Château (plaisance).

### Contrôle (planches regardées)
- 5 m : raccords sans couture ; noir aux seuls bords. Recalage : Petit-Minou, Mengam, Portzic : croix sur le symbole à 2 pixels près (**10 m au plus**) ; les feux de la passe de l'Est sur la carte de ce niveau (carte moins détaillée qu'au niveau 10) : croix sur le feu rouge, le feu vert moins net.
- 1 m : raccords sans couture entre les 15 vues ; Oc(2)R, Oc(2)G, Iso.R.4s (passe Ouest), Iso.G.4s (Océanopolis) : croix au centre de l'étoile à 1 pixel près, **1 m au plus**.
- Goulet (2,5 m) : la carte d'approche est nette au niveau 9, réduite au niveau 8 et seulement agrandie au niveau 10 (même vue comparée aux trois niveaux) : le niveau 9 est son niveau natif, le jeu à 5 m ne reste que la vue d'ensemble. Raccords sans couture ; Petit-Minou, Mengam, Portzic : croix sur le symbole à 1 pixel près (**2,5 m au plus**).
- Iroise (5 m) : raccords sans couture ; Saint-Mathieu, Kermorvan, Les Vieux Moines, Charles Martel : croix sur le symbole à 2 pixels près (**10 m au plus**) ; Lochrist, sur la terre, n'est pas dessiné à ce niveau.
- Iroise (2,5 m, prise le 17/12 au soir) : Lambert-93 125 000 à 135 765 × 6 829 500 à 6 832 615, des Rospects et de Saint-Mathieu au Grand Minou, le long des alignements R 154 et R 195 ; se raccorde au goulet à 2,5 m. Niveau natif constaté sur la première vue : 10 seulement agrandi, 8 réduit. Raccords sans couture ; La Roche du Chat (cardinale) et la bouée Coq Iroise : croix sur le symbole ; deux feux du balisage tombent hors des vues (vignettes noires). Non pris : le Nord de Saint-Mathieu, Le Conquet et Kermorvan (restent au jeu à 5 m), le Sud de la zone d'attente.

## 3. Roscoff-Bloscon — fait
### Fiche
- **Classement** (Pub 191, PDF 90 à 92) : « ro-ro ferry harbor » (lignes de Plymouth et de Cork), pêche, caboteurs ; jusqu'à 5 000 dwt et 6 m ; fret 120 m, ferries 150 m. Quais : brise-lames de 240 m (7 m le long), 120 m (5 m) et 90 m (3,5 m) ; le vieux port de Roscoff assèche de 3 à 5 m. Pilotage obligatoire au-dessus de 50 m, ETA 24 h avant, embarquement environ 1,2 mille NE du port, VHF 12 ; chenal d'accès obligatoire pour les hydrocarbures et matières dangereuses de plus de 1 600 gt, contact avec le sémaphore de l'île de Batz. `shom_ports` : « Port Roscoff-Bloscon » (48,7181 N −3,9646), « Vieux port de Roscoff », « Port de l'Île de Batz », postes 1 à 4, 3 stations de pilotage (PILDST « Brest »). Sur la carte : postes roulier ① à ⑤, gare maritime, criée, môle P. Lemaire, port de plaisance au Sud de la jetée.
- **Cartes du SHOM** : numéros et échelles non trouvés. Au niveau 8, deux cartes de gammes différentes (limite visible au Nord de l'île de Batz et du plateau des Duons ; « Cartouche A » sur Roscoff) ; plan du port au niveau 10.
- **Feux** (Pub 114 PDF 131 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | Île de Batz | 7732 : Fl(4)W 25 s, 69 m, 23 M | Phare Fl(4)25s69m23M & F.R.65m | 48,74533 N, −4,02688 |
  | Men-Guen-Bras (cardinale N) | 7744 : Q.W.R.G, 14 m | Dir Q.WRG.14m | 48,72944 N, −3,96759 |
  | Ar Chaden (cardinale S) | 7740 : Q(6)+LFl W.R 15 s, 14 m | lue au niveau 8 seulement | non relevée |
  | Roscoff, alignement avant | 7748 : Oc(3)G 12 s, 7 m | Oc(3)G.12s7m7M (nouveau môle) | 48,72605 N, −3,97759 |
  | Roscoff, alignement arrière (209°) | 7752 : Oc(3)W 12 s, 24 m, 15 M | Oc(3)12s24m15M | 48,72255 N, −3,98051 |
  | Bloscon, tête de la jetée | 7756 : Fl.W.G 4 s, 9 m | Dir Fl.WG4s9m & Fl.2s (par brume) | 48,7202 N, −3,96137 |
  | Bloscon, port intérieur | — | Fl(2)R.6s4M ; Fl(2)G.6s4M | 48,71842 N, −3,96488 (et −3,96567) |
  | Le Menk (cardinale O) | 7758 : Q(9)W.R 15 s, 5 m | Q(9)WR.15s5m | 48,72152 N, −3,94498 |
  | Ar Pourven (BY) | — | Q | non relevée |
  | Basse de Bloscon (BY) | — | VQ | non relevée |
- **Amers** (Pub 191 PDF 90 et 91) : cathédrale à deux flèches de Saint-Pol-de-Léon, 86 m (prominent) ; tour de signalisation de l'île de Batz sur un ancien fort (conspicuous) ; feu de l'île de Batz, tour grise de 43 m (prominent) ; plus loin, châteaux d'eau et clocher de Plouescat. Sur la carte : chapelle Sainte-Barbe Ch (34) et pyramide W Pyr (21), clocher de Notre-Dame de Bon Secours (alignement 263,2° avec la tourelle de l'île Pigued), château de Kerestat.
- **Marée** : RAM 2025 ligne 70, site Roscoff (48,718694 N, −3,965694) : PHMA 9,8 ; PMVE 8,9 ; PMME 7,1 ; NM 5,3 ; BMME 3,4 ; BMVE 1,3 ; PBMA 0,18 m au-dessus du ZH ; ZH à −4,764 m IGN69 (repère N.R.K3Y3-13). Aucun marégraphe REFMAR au registre.
- **Sources ouvertes au registre** (sous-agent, ±5 km) : balisage 124 objets (25 bouées, 60 balises, 26 feux, 31 amers) ; épaves 2, obstructions 3 ; câbles 23, conduites 7 ; HOMONIM Atlantique 100 m ; RGE ALTI 25 m (dalle 180000_6860000) ; OSM Bretagne ; HISTOLITT ; LTM.
- **Manque** : Copernicus GLO-30 (dalle N48 W004 absente), LiDAR HD, BD TOPO, BD ORTHO, RGE ALTI fin, Litto3D, MNT côtier fin, atlas de courants.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_roscoff_5m` | 8 (5 m/px) | 9 (3 × 3) | 300 700 à 312 200, 386 300 à 396 200 | 2 300 × 1 980 px | 87,9 % |
| `shom_raster_marine_roscoff_1m` | 10 (1 m/px) | 9 (3 × 3) | 304 900 à 307 300, 388 200 à 390 300 | 2 400 × 2 100 px | 79,4 % |
| `shom_raster_marine_roscoff_2m5` | 9 (2,5 m/px) | 8 | 304 300 à 310 100, 389 000 à 394 000 | 2 320 × 2 000 px | 77,1 % |
| `shom_raster_marine_roscoff_batz_2m5` | 9 (2,5 m/px) | 4 | 298 300 à 305 700, 389 600 à 391 700 | 2 960 × 840 px | 74,1 % |
Emprise Lambert-93 : 5 m, 183 000 à 193 940 × 6 867 000 à 6 876 220 (île de Batz à l'Ouest, chenal d'accès et plateau des Duons à l'Est) ; 1 m, 186 900 à 189 088 × 6 868 700 à 6 870 544 (vieux port, Bloscon, Men Guen Bras, Basse de Bloscon).

### Contrôle (planches regardées)
- 5 m : raccords sans couture ; noir aux bords seulement. Batz, alignement arrière de Roscoff, Men-Guen-Bras, Le Menk : croix sur le symbole à 2 pixels près (**10 m au plus**).
- 1 m : raccords sans couture ; Bloscon, Fl(2) du port intérieur, alignement avant et arrière de Roscoff, Men-Guen-Bras : croix au centre du symbole à 1 pixel près (**1 m au plus**).
- 2,5 m (chenal d'accès Nord et chenal de l'île de Batz à l'Est, 186 500 à 191 971 × 6 869 500 à 6 874 111 Lambert-93 ; carte nette au niveau 9, réduite au niveau 8) : raccords sans couture ; Men-Guen-Bras, alignement de Roscoff, Ar Chaden : croix sur le symbole à 1 pixel près (**2,5 m au plus**).
- Chenal de l'île de Batz à l'Ouest, 2,5 m (pris le 17/12 au soir) : Lambert-93 180 400 à 187 635 × 6 870 490 à 6 872 110, de la Basse Plate et du Loup à l'île Verte, raccordé au jeu précédent ; niveau 9 natif (texte fin), sauf à l'Ouest d'un trait vers 182 300 Lambert-93 où le niveau 9 n'agrandit qu'une carte plus grossière (gardé, signalé). Raccords sans couture ; feu du port de l'île de Batz VQ(6)+LFl.10s, feu et balise de l'Ouest du chenal, feu au trait Ouest : croix sur le symbole ; deux feux de l'Est hors des vues.

## 4. Tréguier — fait
### Fiche
- **Classement** (Pub 191, PDF 94) : port qui assèche, à environ 4,5 milles dans la rivière ; navires jusqu'à 110 m, 6,7 m en vives-eaux et 3,7 m en mortes-eaux ; quai de 400 m sur la rive Ouest, poste principal de 75 m dragué à 3 m, autres postes asséchant de 0,5 à 4,2 m. Trois passes, connaissance locale nécessaire : Grande Passe (4,4 m), passe du Nord-Est (1,4 m), passe de la Gaine. Pilotage obligatoire au-dessus de 45 m, de jour seulement au-dessus de 100 m, ETA 24 h puis 12 h et 4 h avant, VHF 12, embarquement près de la bouée de Basse Crublent (48°54,4' N 3°11,1' W), service depuis Le Légué. `shom_ports` : postes 1A, 1B, 2, 3 (48,789–48,7905 N) ; station de pilotage « Tréguier » 48,9041 N −3,1872. La carte porte la bouée « Tréguier » de pilotage à Basse Crublent, les postes ①A, ①B, ②, ③ au Grand Quai et au quai Guézennec, un ponton et le port de plaisance au Nord du pont Canada.
- **Cartes du SHOM** : numéros et échelles non trouvés ; « Cartouche A » sur la rivière au niveau 8.
- **Feux** (Pub 114 PDF 132 et 133 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | La Corne | 7832 : Fl(3)W.R.G 12 s, 14 m | Dir Fl(3)WRG.12s14m | 48,85573 N, −3,1768 |
  | Grande Passe, avant (Port de la Chaîne) | 7836 : Oc.W.R.G 4 s | Dir Oc.WRG.4s12m | non relevée |
  | Grande Passe, arrière (Saint-Antoine, 137°) | 7840 : Oc.R 4 s, 34 m, 15 M | hors des vues (sur la terre au Sud-Est) | non relevée |
  | Petit Pen ar Guezec | — | Fl(2)G.6s | 48,87513 N, −3,15643 |
  | Le Corbeau | — | Fl.R.4s | 48,88813 N, −3,16852 |
  | Rivière, n° 11, 12, 13, 15, 17 | — | Fl(3)G.12s, Fl(4)R.15s, Fl.G.4s, Fl(2)G.6s, Fl(3)G.12s | 48,79443 N −3,22485 ; 48,79178 N −3,22495 ; 48,78913 N −3,22288 ; 48,78838 N −3,22185 ; 48,78767 N −3,22133 |
  | Les Heaux-de-Bréhat (atterrissage) | 7844 : Fl(4)W.R.G 15 s, 48 m | hors des vues | — |
- **Amers** (Pub 191 PDF 94) : flèche de l'église de Plougrescant (1,5 mille S de la pointe du Château) ; flèche de la cathédrale de Tréguier ; tour de La Corne (23 m, prominent). Sur la carte : cathédrale Sp (101), clocher de Plouguiel Sp (111), Plougrescant Sp (96) et chapelle (66), Pleubian Sp (77), Pleumeur-Gautier (108) ; alignement « La flèche de la cathédrale de Tréguier par Roc'h Skeiviec ≠ 207° ».
- **Marée** : RAM 2025 ligne 72, site Tréguier (48,786333 N, −3,219333) : PHMA 11,04 ; PMVE 10,05 ; PMME 7,9 ; NM 5,72 ; BMME 3,75 ; BMVE 1,45 ; PBMA 0,16 m au-dessus du ZH ; ZH à −5,288 m IGN69 (repère N.R.K3O3-34).
- **Sources ouvertes au registre** (sous-agent, ±5 km) : balisage 43 objets (12 bouées, 10 balises, 12 feux, 19 amers) ; épave 1 ; câbles 5 ; `shom_ports` 4 postes ; HOMONIM 100 m (rivière étroite : présence de données non vérifiée) ; RGE ALTI 25 m (dalle 240000_6870000) ; OSM Bretagne ; HISTOLITT ; LTM (à lire pour la rivière).
- **Manque** : Copernicus GLO-30 (N48 W004), LiDAR HD, BD TOPO, BD ORTHO, RGE ALTI fin, Litto3D, bathymétrie de la rivière plus fine que la carte.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_treguier_5m` | 8 (5 m/px) | 13 (2 + 2 + 3 + 3 + 3) | 358 600 à 370 400, 393 200 à 409 100 | 2 360 × 3 180 px | 76,8 % |
| `shom_raster_marine_treguier_1m` | 10 (1 m/px) | 8 | 360 000 à 362 400, 393 700 à 395 800 | 2 400 × 2 100 px | 71,0 % |
| `shom_raster_marine_treguier_2m5_1` | 9 (2,5 m/px) | 6 | 359 800 à 364 000, 393 100 à 401 000 | 1 680 × 3 160 px | 52,3 % |
| `shom_raster_marine_treguier_2m5_2` | 9 (2,5 m/px) | 10 | 362 900 à 368 900, 400 800 à 408 800 | 2 400 × 3 200 px | 58,6 % |
Emprise Lambert-93 : 5 m, 241 500 à 252 440 × 6 870 800 à 6 886 000 (les deux vues Sud-Est, sur la terre, non prises) ; 1 m, 242 194 à 244 382 × 6 871 300 à 6 873 144. Non pris : la passe de la Gaine et la passe du Nord-Est au-delà de l'emprise ; Saint-Antoine (arrière de la Grande Passe).
- Incident : à la première série de Tréguier, la page a reçu des refus (403) sur ses dalles, son jeton intégré ayant expiré ; vues blanches, écartées. La page rechargée (nouveau jeton servi par la page elle-même, sans action de notre part) a tout servi ; le script de capture compte depuis les dalles mal chargées (`mauvaises`, 0 partout ensuite). Les vues de Saint-Malo, Brest et Roscoff ont été regardées une à une : aucune n'est blanche.

### Contrôle (planches regardées)
- 5 m : raccords sans couture ; noir aux bords et au coin Sud-Est non pris. La Corne, Petit Pen ar Guezec, Le Corbeau : croix sur le symbole à 2 pixels près (**10 m au plus**). Le feu Fl(4)R.15s de la rivière n'est pas dessiné à ce niveau.
- 1 m : raccords sans couture ; feux n° 11, 12, 13, 15, 17 : croix sur le pied du symbole à 1 pixel près (**1 m au plus**).
- 2,5 m, en deux jeux (rivière de Tréguier à Pointe Bellevue ; embouchure, La Corne, Grande Passe et Basse Crublent), carte nette au niveau 9 : raccords sans couture ; feux de la rivière (n° 1 à 6), La Corne, Petit Pen ar Guezec, bouée de Basse Crublent : croix sur le symbole à 1 pixel près (**2,5 m au plus**). Une vue de terre seule écartée.

## 5. Le Légué (Saint-Brieuc) — fait
### Fiche
- **Classement** (Pub 191, PDF 99 à 101) : caboteurs, pêche, plaisance ; sable, ferraille, fret général, terminal de Cesson. Jusqu'à 83 m, 13 m de large, 5 m en vives-eaux et 3,5 m en mortes-eaux ; pétroliers côtiers 80 × 12,3 m avec deux hélices ou propulseur d'étrave. Quais (tableau PDF 100) : Ville Gilette 120 m (navire 90 m, 5,0 m) ; bassin intérieur n° 1-2, 165 m, et n° 4-5, 185 m (83 m, 4,0 m) ; Cesson, bassin extérieur, n° 1 et 2, 123 m chacun (120 m, 5,5 m) ; échouage à BM à Ville Gilette et à Cesson. Écluse 85 × 14 m ; chenal 5,8 m en VE et 3 m en ME, asséchant d'environ 5 m. Pilotage obligatoire au-dessus de 45 m, ETA 24 h puis 12 h et 4 h avant, embarquement près de la bouée Le Légué (48°34,3' N 2°41,2' W), VHF 12 ; « Legue Port » VHF 12 24 h/24 ; chenal d'accès obligatoire pour les hydrocarbures et matières dangereuses de plus de 1 600 gt. Sur la carte : bassins Michel Sangan, Le Gualès de Mézaubran et de la Tour, « Chenal dragué à 5 m (1994) (voir nota) », quais de la Ville Gilette, de Nemours, du Rohannec'h, Surcouf, d'Aiguillon, profondeurs des bassins 3,2 m, 3,7 m, 4,2 m et 5,9 m « (voir nota) ».
- **Cartes du SHOM** : « Cartouche 7154 » porté au niveau 8 à la Pointe de Gourien : la carte 7154 a un cartouche sur Le Légué ; échelle non lue. Au niveau 8, le Sud des deux vues de la côte est une carte à plus petite échelle, agrandie (limite visible).
- **Feux** (Pub 114 PDF 134 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | Pointe à l'Aigle, jetée | 7940 : V.Q.G, 13 m, 8 M | VQ.G.13m8M | 48,53543 N, −2,71862 |
  | Musoir de la digue de Cesson | — | VQ.R.7m4M | 48,53538 N, −2,71463 |
  | Bouée d'atterrissage Le Légué | — | Mo(A)12s, RW | 48,57212 N, −2,68597 |
  | Chenal du Gouët, n° 1 à 16 | — | Fl.G.2,5s No1, Fl.R.2,5s No2, Fl(2)G.6s No3, Fl(2)R.6s No4, Fl(3)G.12s No5, Fl(3)R.12s No6, Fl(4)G.15s No7… Fl.R.2,5s No16 | dans `shom_balisage` (20 feux) |
  | Sous la Tour | — | Iso.G.4s6m2M | 48,53168 N, −2,72388 |
  | Entrée des bassins | — | Fl.R.2,5s | 48,52722 N, −2,73663 |
  | Le Grand Léjon, Le Rohein, Île Harbour, Cap Fréhel | 7920, 7952, 7924, 7960 | hors des vues | — |
- **Amers** (Pub 191 PDF 98 à 100) : clocher à calotte d'Étables-sur-Mer ; flèches de Plouha, de Pordic et de Pléneuf-Val-André ; bois de Bien-Assis (colline boisée conspicuous) ; feu du Grand-Léjon (tour de 24 m, prominent) ; Rohein (tour balisée de 15 m). Sur la carte : clocher de Saint-Laurent-de-la-Mer Sp (102), Cesson Sp (97), Tour de Cesson (Ru).
- **Marée** : RAM 2025 ligne 60, site Le Légué (Bouée) (48,566667 N, −2,683333) : PHMA 12,66 ; PMVE 11,5 ; PMME 8,8 ; NM 6,46 ; BMME 4,1 ; BMVE 1,45 ; PBMA 0,07 m au-dessus du ZH ; ZH à −5,946 m IGN69. Ligne 61, Le Légué (Port) (48,533333 N, −2,733333) : PMVE 11,55 et PMME 8,95 seulement, sans NM ni rattachement.
- **Sources ouvertes au registre** (sous-agent) : balisage 52 objets autour du port (27 bouées, 9 balises, 20 feux, 11 amers) ; obstructions 2 ; câbles 4 ; `shom_ports` 2 installations, station de pilotage 48,575 N −2,6833 ; HOMONIM 100 m ; RGE ALTI 25 m (dalle 270000_6840000) ; Copernicus GLO-30 (dalle N48 W003) ; OSM Bretagne ; HISTOLITT ; LTM.
- **Manque** : LiDAR HD, BD TOPO, BD ORTHO, RGE ALTI fin, Litto3D, MNT côtier fin, profondeurs des bassins et du chenal (renvoyées à la nota de la carte, non visible).

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_le_legue_5m` | 8 (5 m/px) | 6 (2 × 3) | 395 100 à 403 100, 363 800 à 373 500 | 1 600 × 1 940 px | 87,2 % |
| `shom_raster_marine_le_legue_1m` | 10 (1 m/px) | 11 (5 + 4 + 2) | 394 700 à 398 500, 364 400 à 366 500 | 3 800 × 2 100 px | 61,4 % |
| `shom_raster_marine_le_legue_2m5` | 9 (2,5 m/px) | 5 | 397 100 à 401 100, 365 500 à 370 400 | 1 600 × 1 960 px | 72,8 % |
Emprise Lambert-93 : 5 m, 276 000 à 283 410 × 6 839 500 à 6 848 720 ; 1 m, 275 300 à 278 900 × 6 840 100 à 6 841 944 (vues de terre au Nord non prises). Non pris : le Grand Léjon et le Rohein (au large, au Nord-Est), le Sud de l'anse d'Yffiniac.

### Contrôle (planches regardées)
- 5 m : raccords sans couture ; la carte agrandie du bas se raccorde à sa limite sans décalage visible. Bouée Le Légué, Pointe à l'Aigle, VQ.R, Iso.G : croix sur le symbole à 2 pixels près (**10 m au plus**).
- 1 m : raccords sans couture ; Pointe à l'Aigle, VQ.R, Iso.G, Fl.R.2,5s de l'entrée des bassins, n° 4 : croix au centre du symbole à 1 pixel près (**1 m au plus**).
- 2,5 m (chenal d'approche de la Pointe à l'Aigle à la bouée Le Légué, 277 830 à 281 536 × 6 841 100 à 6 845 710 Lambert-93 ; carte nette au niveau 9) : raccords sans couture ; bouée Le Légué, Pointe à l'Aigle, VQ.R : croix sur le symbole à 1 pixel près (**2,5 m au plus**).

## 6. Lézardrieux — fait
### Fiche
- **Classement** (Pub 191, PDF 96 et 97) : caboteurs ; jusqu'à 80 m et 20 m de large, 8 m en vives-eaux et 6 m en mortes-eaux ; un quai de 80 m qui assèche de 0,8 à 2 m, marina étendue. Grand Chenal : 6 m jusqu'à la pointe de Coatmer, 3,2 m jusqu'à Lézardrieux ; pont suspendu de 17 m de tirant d'air à 0,5 mille en amont. Pas de pilote régulier (pêcheurs à temps partiel), ETA 48 h avant par l'agent de Paimpol et Brest-le-Conquet, embarquement entre l'île de Bréhat et le feu de La Croix. Sur la carte (niveau 10) : quai et cale au Nord du port, port de plaisance avec pontons, bouée BYB.
- **Cartes du SHOM** : numéros et échelles non trouvés ; « Cartouche A » (Trieux) et « Cartouche B » (Paimpol) portés au niveau 8.
- **Feux** (Pub 114 PDF 133 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | La Croix, alignement avant (224°48') | 7876 : Q.W, 15 m, 18 M | Q.15m18M | 48,83714 N, −3,05396 |
  | Bodic, alignement arrière | 7880 : Q.W, 55 m, 22 M | Dir.Q.55m22M | 48,81248 N, −3,09103 |
  | Coatmer aval | — | Q.RG.16m7M | 48,80438 N, −3,09586 |
  | Coatmer amont | — | Q.R.50m7M | 48,79969 N, −3,10156 |
  | Perdrix | — | Dir Fl(2)WG.6s5m | 48,79575 N, −3,0965 |
  | Rosedo (Bréhat) | 7864 : Fl.W 5 s, 29 m, 20 M | Fl.5s29m20M | 48,8575 N, −3,00487 |
  | Le Paon (Bréhat) | 7860 : Oc.W.R.G 4 s, 22 m | Dir Oc.4s22m | 48,86533 N, −2,9859 |
  | Les Heaux-de-Bréhat | 7844 : Fl(4)W.R.G 15 s, 48 m | au bord Nord, hors de l'assemblage | 48,90845 N, −3,08628 |
  | Men Joliguet, Roches-Douvres | 7868, 7848 | hors des vues | — |
- **Amers** (Pub 191 PDF 96 et 97) : tour blanche à galerie verte de Rosedo (13 m, prominent) ; signal et chapelle de Bréhat (conspicuous, toit rouge) ; tour du Paon (12 m, prominent) ; Bodic (23 m) et La Croix (18 m) en alignement d'entrée. Sur la carte : église de Lézardrieux (44), chapelle Saint-Michel de Bréhat, sémaphore de Créac'h Maout (ancien), château d'eau de Lannevez (119), clocher de Ploubazlanec Sp (117), Loguivy-de-la-Mer Sp.
- **Marée** : RAM 2025 ligne 68, site Lézardrieux (48,783333 N, −3,1) : PHMA 11,59 ; PMVE 10,55 ; PMME 8,15 ; NM 5,9 ; BMME 3,8 ; BMVE 1,3 ; PBMA 0,04 m au-dessus du ZH ; ZH à −5,469 m IGN69 (repère N.R.K3-373).
- **Sources ouvertes au registre** (sous-agent, ±5 km) : balisage 87 objets (14 bouées, 47 balises, 18 feux, 23 amers) ; épaves 6, obstructions 16 ; câbles 13, conduite 1 ; `shom_ports` 6 installations ; HOMONIM 100 m ; RGE ALTI 25 m (dalle 250000_6870000) ; OSM Bretagne ; HISTOLITT ; LTM.
- **Manque** : Copernicus GLO-30 (N48 W004), LiDAR HD, BD TOPO, BD ORTHO, RGE ALTI fin, Litto3D, bathymétrie fine du Trieux.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_lezardrieux_5m` | 8 (5 m/px) | 17 | 367 700 à 383 000, 392 400 à 408 400 | 3 060 × 3 200 px | 76,4 % |
| `shom_raster_marine_lezardrieux_1m` | 10 (1 m/px) | 5 | 369 800 à 371 500, 393 800 à 395 800 | 1 700 × 2 000 px | 67,2 % |
| `shom_raster_marine_lezardrieux_2m5_1` à `_4` | 9 (2,5 m/px) | 3 + 4 + 3 + 3 | 369 200 à 379 800, 393 700 à 406 500 (quatre boîtes, au registre) | 880 × 1 960 à 1 600 × 1 960 px | 59 à 82 % |
Emprise Lambert-93 : 5 m, 250 500 à 264 970 × 6 869 500 à 6 884 700 (de Lézardrieux et Paimpol au Sud jusqu'aux Basses des Héaux, plateau des Sirlots et Échaudés à l'Est ; ce jeu sert aussi d'approche à Paimpol) ; 1 m, 252 000 à 253 482 × 6 870 800 à 6 872 644. Non pris : le Trieux en amont de Lézardrieux (Pontrieux), les Héaux au-delà de 6 884 700.

### Contrôle (planches regardées)
- 5 m : raccords sans couture ; noir aux bords et aux coins non pris. Rosedo, La Croix, Bodic, Le Paon : croix sur le symbole à 2 pixels près (**10 m au plus**).
- 1 m : raccords sans couture ; Perdrix : croix au pied du symbole à 1 pixel près (**1 m au plus**).
- 2,5 m, Grand Chenal du Trieux de Lézardrieux à l'entrée, en quatre jeux le long de la bande (251 500 à 262 265 × 6 870 800 à 6 882 886 Lambert-93) ; carte nette au niveau 9, sauf la vue du port de Lézardrieux (cartouche agrandi) : raccords sans couture ; Perdrix, Coatmer aval et amont, La Croix, Rosédo, quatre marques de l'entrée : croix sur le symbole à 1 pixel près (**2,5 m au plus**).

## 7. Paimpol — fait
### Fiche
- **Classement** (Pub 191, PDF 97 et 98) : avant-port et deux bassins à flot, l'avant-port asséchant à 5 m ; jusqu'à 1 000 dwt, 80 m et 11 m de large, 4,6 m en vives-eaux et 3 m en mortes-eaux ; 58 m seulement par l'écluse (60 × 12 m), portes ouvertes environ 2 h de part et d'autre de la PM ; caboteurs, pêche, plaisance. Sur la carte : bassins n° 1 et 2, quais Duguay-Trouin, Morand, Neuf, de la Digue, du Platier, de Kernoa, Dayot, Loti ; jetée de Kernoa ; terre-plein de Kerpalud ; chenal balisé PL 6 à PL 21.
- **Cartes du SHOM** : numéros et échelles non trouvés ; « Cartouche B » sur Paimpol au niveau 8 (jeu de Lézardrieux).
- **Feux** (Pub 114 PDF 134 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | Kerpalud (alignement) | 7908 et 7912 : Q.R, intensifié 260°12'-264°12' | Dir Q.R.14m10M | 48,78452 N, −3,04562 |
  | Jetée de Kernoa | — | Q.R.5m7M | 48,78497 N, −3,04066 |
  | Terre-plein de Kerpalud | — | Q.G | 48,78551 N, −3,04133 |
  | Chenal : PL13, PL10, PL11, PL8, PL9, PL6 | — | Fl(3)G.12s, Fl(3)R.12s, Fl(2)G.6s, Fl(2)R.6s, Fl.G.2,5s, Fl.R.2,5s | 48,7858 N −3,03245 ; 48,78631 N −3,02821 ; … (`shom_balisage`) |
  | Pointe de Porz-Don | 7904 : Dir.Oc(2)W.R 6 s, 13 m, W 15 | Dir Oc(2)6s13m15M (niveau 8) | 48,79136 N, −3,02582 |
  | L'Ost-Pic | 7916 : Fl(4)W.R 15 s, 20 m | hors des vues | — |
- **Amers** (Pub 191 PDF 97 et 98) : tour blanche de la pointe de l'Arcouest (excellent amer) ; clochers de Ploubazlanec et de Plouézec ; île Saint-Rion (la plus conspicuous) ; île Mez de Goëlo. Sur la carte : Paimpol Sp (72), Ploubazlanec Sp (117), château de Kerpalud.
- **Marée** : RAM 2025 ligne 69, site Paimpol (48,790333 N, −2,955333) : PHMA 12,09 ; PMVE 10,95 ; PMME 8,45 ; NM 6,21 ; BMME 4 ; BMVE 1,5 ; PBMA 0,29 m au-dessus du ZH ; ZH à −5,649 m IGN69 (repère N.R.K3-27). Pub 191 : MHWS 10,8 m, MHWN 8,4 m.
- **Sources ouvertes au registre** : comme Lézardrieux (même dalle RGE ALTI 250000_6870000) ; le sous-agent n'a trouvé aucun objet `shom_ports` dans ±5 km du site RAM (le site RAM est à 6 km à l'Est du port) : à recompter autour du port.
- **Manque** : comme Lézardrieux.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_paimpol_1m` | 10 (1 m/px) | 6 (3 × 2) | 373 800 à 376 100, 393 400 à 394 800 | 2 300 × 1 400 px | 83,7 % |
| `shom_raster_marine_paimpol_2m5_1` et `_2` | 9 (2,5 m/px) | 2 + 2 | 373 400 à 377 200, 393 100 à 395 000 ; 376 800 à 380 700, 394 700 à 396 700 | 1 520 × 760 ; 1 560 × 800 px | 81,3 % ; 75,2 % |
Emprise Lambert-93 : 255 900 à 258 088 × 6 870 200 à 6 871 446. Approches au niveau 8 : jeu `shom_raster_marine_lezardrieux_5m`. Non pris : l'anse de Paimpol au-delà d'El Bras (dans le jeu à 5 m).

### Contrôle (planche regardée)
- Raccords sans couture ; Kerpalud, Kernoa, Q.G, PL13, PL10 : croix au centre du symbole à 1 pixel près (**1 m au plus**).
- 2,5 m (`shom_raster_marine_paimpol_2m5_1` : avant-port et chenal balisé jusqu'à El Bras, 255 500 à 259 205 × 6 869 900 à 6 871 521 ; `_2` : chenal de la Trinité et chenal Saint-Rion, 259 030 à 262 735 × 6 871 396 à 6 873 016 Lambert-93 ; carte nette au niveau 9) : raccords sans couture ; Kerpalud, Kernoa, Porz-Don, balises latérales du chenal : croix sur le symbole à 1 pixel près (**2,5 m au plus**).

## 8. Morlaix — fait en partie (le port lui-même n'est pas servi à grande échelle)
### Fiche
- **Classement** (Pub 191, PDF 91 et 92) : avant-port et bassin à flot ; jusqu'à 63 m, 4 m en vives-eaux et 3 m en mortes-eaux ; caboteurs et plaisance ; chenal d'entrée difficile au-dessus de 50 m ; écluse de 63 × 16 m ouverte de 1 h 30 avant à 1 h après la PM ; pilotage obligatoire au-dessus de 45 m, ETA 24 h avant, embarquement près de la bouée du Pot de Fer (48°44,3' N 3°53,9' W) ; entrée de nuit interdite sans projecteur portant à environ 200 m.
- **Cartes du SHOM** : la carte servie au niveau 8 porte la limite « 7095 Ⓑ (INT 1756) » à Plouézoc'h : le cartouche B de la carte 7095 couvre l'amont de la rivière, mais **le service ne le sert pas** : en amont de Plouézoc'h et sur le port de Morlaix (écluse, site RAM 48,589333 N −3,838833), les niveaux 8 à 10 ne montrent qu'une carte à petite échelle agrandie, sans la rivière. Échelles non lues.
- **Feux** (Pub 114 PDF 131 et 132 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | La Lande (arrière commun) | 7764 : Fl.W 5 s, 85 m, 23 M | Fl 5s85m23M | 48,63679 N, −3,88534 |
  | Île Louet (alignement avant) | 7760 : Oc(3)W.G 12 s, 17 m | Oc(3)WG.12s17m | 48,67355 N, −3,8888 |
  | Île Noire | 7768 : Oc(2)W.R.G 6 s, 15 m | Oc(2)WRG.6s15m | 48,67252 N, −3,87545 |
  | Rivière, n° 3 et 4 | — | Fl.G.2,5s No3 ; Fl.R.2,5s No4 | 48,65432 N −3,87187 ; 48,64376 N −3,86029 |
  | Bouée du Pot de Fer | — | lue (BYB) | non relevée |
- **Amers** (Pub 191 PDF 91 et 92) : plateau des Duons (tour grise) ; feu de La Lande (tour carrée de 19 m, prominent) ; île Louet ; île Noire. Sur la carte : alignements « Phare de la Lande & phare de l'île Louet ≠ 176,4° » et « Phare de la Lande & phare de l'île Noire ≠ 190,5° » ; Carantec Sp (81) ; château du Taureau.
- **Marée** : RAM 2025 ligne 80, site Morlaix (porte aval de l'écluse) (48,589333 N, −3,838833) : PMVE 9,45 seulement, ni NM ni rattachement. Sites voisins : Château du Taureau (ligne 79, sans valeurs reprises ici), Anse de Primel (ligne 78, ZH −4,978 m IGN69). Pub 191 : HAT 9,8 m, MHWS 8,9 m, MHWN 7,1 m, MSL 5,27 m, LAT 0,2 m.
- **Sources ouvertes au registre** (sous-agent, ±5 km autour de l'écluse) : balisage 61 objets ; `shom_ports` une zone portuaire et une installation (48,5847 N −3,8352) ; câbles 6 ; HOMONIM 100 m (rivière étroite : non vérifié) ; RGE ALTI 25 m (dalle 190000_6850000) ; OSM Bretagne ; HISTOLITT ; LTM.
- **Manque** : la carte du port et de la rivière en amont de Plouézoc'h (cartouche B de la 7095, non servi : à prendre dans les cartes MBTiles d'ETDEL, `08-Trebeurdin-Bregnogan-SHOM.mbtiles`, dont l'emprise couvre Morlaix, à vérifier), Copernicus GLO-30 (N48 W004), LiDAR HD, BD TOPO, BD ORTHO, Litto3D.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_morlaix_5m` | 8 (5 m/px) | 11 | 308 300 à 316 800, 375 200 à 393 900 | 1 700 × 3 740 px | 77,6 % |
| `shom_raster_marine_morlaix_2m5_1` et `_2` | 9 (2,5 m/px) | 2 + 6 | 312 500 à 314 700, 379 500 à 382 800 ; 310 200 à 312 800, 382 400 à 391 700 | 880 × 1 320 ; 1 040 × 3 720 px | 81,7 % ; 72,2 % |
Emprise Lambert-93 : 190 500 à 197 910 × 6 855 490 à 6 873 680 (la vue la plus au Sud, sur la rivière en amont de Plouézoc'h, est la carte à petite échelle agrandie). Trois vues prises plus au Sud (terre et carte agrandie, sans la rivière) sont écartées du jeu. Le jeu de Roscoff (`shom_raster_marine_roscoff_5m`) le recouvre à l'Ouest du plateau des Duons.

### Contrôle (planche regardée)
- Raccords sans couture ; La Lande, île Noire, île Louet, n° 3, n° 4 : croix sur le symbole à 2 pixels près (**10 m au plus**).
- 2,5 m (`shom_raster_marine_morlaix_2m5_1` : rivière en aval de Plouézoc'h, 194 066 à 196 006 × 6 859 601 à 6 862 716 ; `_2` : rade, île Louet, chenal Ouest de Ricard, Grand Chenal jusqu'au Pot de Fer, 192 301 à 194 241 × 6 862 591 à 6 871 686 Lambert-93 ; carte nette au niveau 9) : raccords sans couture ; n° 3, n° 4, île Louet, balises du chenal : croix sur le symbole à 2 pixels près (**5 m au plus**).

## 9. Pontrieux — rien à prendre au service
- **Classement** (Pub 191, PDF 97) : bassin à flot d'environ 1 mille, maintenu à 3,9 m par un barrage ; jusqu'à 60 m et 11 m de large, 4,5 m en vives-eaux et 3 m en mortes-eaux ; écluse de 65 × 12 m ; petits caboteurs et plaisance ; câble aérien de 25 m de tirant d'air ; pilotage et amers : renvoi à Lézardrieux.
- **Carte** : en amont de Lézardrieux, le service ne sert sur le Trieux qu'une carte à petite échelle agrandie, dont le dessin de la rivière s'arrête vers 6 863 000 Lambert-93, avant Pontrieux : aucune vue prise. À chercher dans les cartes MBTiles d'ETDEL (`07-Granville-Trebeurdin-SHOM.mbtiles`, emprise jusqu'à −3,78°, à vérifier).
- **Marée** : aucun site RAM nommé Pontrieux ; site le plus proche : Lézardrieux (ligne 68).
- **Sources ouvertes** : balisage 11 objets dans une boîte autour d'un point approché (le sous-agent n'avait pas de position source) ; RGE ALTI 25 m ; OSM Bretagne.

## 10. Saint-Quay-Portrieux — fait
### Fiche
- **Classement** (Pub 191, PDF 99) : nouveau port accessible à toute heure de marée ; le vieux port reçoit jusqu'à 700 gt et 47 m, 3,5 m en vives-eaux. Aucun trafic de commerce décrit au-delà des petits caboteurs et de la pêche. Sur la carte (niveau 10, cartouche du port) : digues Nord et Sud, môles Est et Sud-Est, risberme, bassins de pêche et de plaisance (pontons 1 à 10, 1,5 à 2,5 m).
- **Cartes du SHOM** : « Cartouche A » sur Portrieux au niveau 8 ; numéros et échelles non trouvés. Au niveau 10, hors du cartouche du port, carte à plus petite échelle agrandie (limite visible).
- **Feux** (Pub 114 PDF 134 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | Digue Nord (secteurs) | 7926 : Iso.W.R.G 4 s, 16 m, W 15 | Dir Iso.WRG.4s16m | 48,64983 N, −2,81816 |
  | Môle Est | — | Fl(3)G.12s10m | 48,64723 N, −2,81713 |
  | Môle Sud-Est | — | Fl(3)R.12s10m | 48,64755 N, −2,81524 |
  | Vieux port, môles | 7928 et 7932 : Fl.G 2,5 s et Fl.R 2,5 s | Fl.G.2,5s11m ; Fl.R.2,5s8m | 48,64511 N −2,82246 ; 48,64435 N −2,82267 |
  | Île Harbour | 7924 : Fl.W.R.G 4 s, 16 m, W 9 | Phare Fl.WRG.4s16m | 48,6665 N, −2,8083 |
  | Herflux | — | Dir Fl(2)WRG.6s10m | 48,65107 N, −2,79911 |
  | Binic (voisin) | 7936 : Fl(4)G 15 s, 12 m | hors des vues | — |
- **Amers** : sur la carte, Saint-Quay Sp (65), Étables-sur-Mer clocher (102), N.-D. de l'Espérance Sp (68), château d'eau (119), tour de l'Eau (Madeux).
- **Marée** : RAM 2025 ligne 63, site Saint-Quay-Portrieux (48,6475 N, −2,818056) : PHMA 12,62 ; PMVE 11,45 ; PMME 8,8 ; NM 6,46 ; BMME 4,15 ; BMVE 1,55 ; PBMA 0,23 m au-dessus du ZH ; ZH à −5,908 m IGN69 (repère N.R.K3V3-45a).
- **Sources ouvertes** : non recomptées par le sous-agent pour ce port ; mêmes jeux régionaux que Le Légué (RGE ALTI 25 m, Copernicus GLO-30 N48 W003, OSM Bretagne, balisage, épaves).
- **Manque** : comme Le Légué.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_saint_quay_5m` | 8 (5 m/px) | 4 (2 × 2) | 387 100 à 394 900, 375 400 à 382 100 | 1 560 × 1 340 px | 87,2 % |
| `shom_raster_marine_saint_quay_1m` | 10 (1 m/px) | 6 (2 × 3) | 390 000 à 391 700, 377 700 à 379 700 | 1 700 × 2 000 px | 79,6 % |
| `shom_raster_marine_saint_quay_2m5` | 9 (2,5 m/px) | 4 | 389 400 à 393 400, 377 700 à 382 600 | 1 600 × 1 960 px | 59,2 % |
Emprise Lambert-93 : 5 m, 268 500 à 275 910 × 6 851 500 à 6 857 730 ; 1 m, 271 300 à 272 782 × 6 853 700 à 6 855 544.

### Contrôle (planches regardées)
- 5 m : raccords sans couture. Île Harbour, digue Nord, Herflux : croix à 3 pixels au plus du symbole (**15 m au plus**), symboles en partie masqués par les inscriptions ; la carte de ce niveau est plus généralisée que le cartouche.
- 1 m : raccords sans couture, limite du cartouche visible ; digue Nord, môles Est et Sud-Est, môles du vieux port : croix au centre de l'étoile à 1 pixel près (**1 m au plus**).
- 2,5 m (`shom_raster_marine_saint_quay_2m5`, 4 vues, 270 800 à 274 505 × 6 853 700 à 6 858 310 Lambert-93 ; carte nette au niveau 9, plus fidèle que celle du niveau 8) : raccords sans couture ; feux de la digue Nord et du vieux port : croix sur l'étoile à 1 pixel près (**2,5 m au plus**).

## 11. Lannion — fait au niveau 8 (pas de plan du port servi)
### Fiche
- **Classement** (Pub 191, PDF 92 et 93) : port de rivière qui assèche de 2,5 à 5 m ; jusqu'à 50 m, 4 m en vives-eaux et 2,2 m en mortes-eaux ; accès difficile, connaissance locale nécessaire ; pilotes au Yaudet, embarquement 0,8 mille NW de l'embouchure.
- **Cartes du SHOM** : un cadre « Cartouche B » est porté sur Lannion, mais le service n'en sert pas le contenu (niveaux 9 et 10 : même carte agrandie). Numéros et échelles non trouvés.
- **Feux** (Pub 114 PDF 132 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | Beg Léguer | 7780 : Oc(4)W.R.G 12 s, 60 m, W 12 | Oc(4)WRG.12s60m | 48,73872 N, −3,54862 |
  | Locquémeau, alignement avant | 7784 : Q.W.R.G, 39 m | Dir Q.WRG.39m | 48,7213 N, −3,56852 |
- **Amers** : sur la carte, blockhaus de Beg Léguer, Le Yaudet Sp (62), château de Kerham, aérodrome de Lannion-Servel, château d'eau (135).
- **Marée** : RAM 2025 ligne 76, site Locquemeau (48,725 N, −3,581667) : PHMA 10,06 ; PMVE 9,15 ; PMME 7,3 ; NM 5,38 ; BMME 3,45 ; BMVE 1,3 ; PBMA 0,17 m au-dessus du ZH ; ZH à −4,923 m IGN69. Aucun site RAM nommé Lannion.
- **Sources ouvertes** : non recomptées par le sous-agent pour ce port ; jeux régionaux (RGE ALTI 25 m, OSM Bretagne, balisage, épaves) ; Copernicus GLO-30 absent (N48 W004).
- **Manque** : plan du port de Lannion (cartouche B non servi : MBTiles d'ETDEL `08-Trebeurdin-Bregnogan-SHOM.mbtiles` à vérifier), LiDAR HD, BD TOPO, BD ORTHO, Litto3D.

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_lannion_5m` | 8 (5 m/px) | 4 | 334 400 à 345 800, 386 600 à 393 500 | 2 280 × 1 380 px | 58,9 % |
| `shom_raster_marine_lannion_2m5` | 9 (2,5 m/px) | 8 | 335 800 à 343 400, 387 400 à 392 500 | 3 040 × 2 040 px | 58,2 % |
Emprise Lambert-93 : 216 500 à 227 440 × 6 865 500 à 6 871 730 (deux vues de terre au Nord-Est écartées ; la ville de Lannion, à l'Est du cadre du cartouche, est une carte à petite échelle agrandie).

### Contrôle (planche regardée)
- Raccords sans couture ; Beg Léguer et Locquémeau : croix sur le symbole à 2 pixels près (**10 m au plus**).
- 2,5 m (`shom_raster_marine_lannion_2m5`, 8 vues, 217 899 à 225 134 × 6 866 300 à 6 870 910 Lambert-93) : la carte est nette au niveau 9 jusqu'au quai de Loguivy ; à l'Est du cadre du cartouche B, la ville et le port de Lannion restent une carte agrandie. Raccords sans couture ; Beg Léguer, Darlaskenn : croix sur le symbole à 1 pixel près (**2,5 m au plus**).

## 12. Perros-Guirec — fait
### Fiche
- **Classement** (Pub 191, PDF 94) : petit port avec marina ; l'appontement qui assèche (4 m) reçoit jusqu'à 40 m, 4 m en vives-eaux et 3 m en mortes-eaux ; aucun trafic de commerce décrit ; accès par deux passes balisées à l'Est et à l'Ouest de l'île Tomé. Sur la carte : bassin à flot (1,5 à 2,5 m), écluse, digue submersible balisée, bassin des chasses, jetée du Linkin.
- **Cartes du SHOM** : « Cartouche » porté sur Perros au niveau 8 ; numéros et échelles non trouvés.
- **Feux** (Pub 114 PDF 132 ; inscriptions lues ; positions `shom_balisage`) :
  | Feu | Pub 114 | Inscription de la carte | Position (`shom_balisage`) |
  |---|---|---|---|
  | Passe de l'Est, avant (Le Colombier) | 7808 : Q.W, 28 m, 14 M | Q.28m14M (sync) | 48,79789 N, −3,44408 |
  | Passe de l'Est, arrière (Kerprigent) | 7812 : Q.W, 79 m, 21 M | Dir Q.79m21M (sync) | 48,78015 N, −3,47071 |
  | Passe de l'Ouest (Kerjean) | 7820 : Oc(2+1)W.R.G 12 s, 78 m | Dir Oc(2+1)WRG.12s78m | 48,79646 N, −3,38994 (au bord Est, hors de l'assemblage) |
  | Jetée du Linkin | 7816 : Fl(2)G 6 s | Fl(2)G.6s4m | 48,80328 N, −3,43852 |
  | Chenal : n° 1, 2, 3, Gomonénou | — | Q.G, Fl(2)R.6s, Fl.G.2,5s, Q.R | 48,80536 N −3,43171 ; 48,80331 N −3,43931 ; 48,80395 N −3,43384 ; 48,80455 N −3,43039 |
  | Mean Ruz (Ploumanac'h) | 7800 : Oc.W.R 4 s, 26 m | Oc.WR.4s26m | 48,8375 N, −3,48335 |
  | Les Sept-Îles, Les Triagoz | 7796, 7792 | hors des vues | — |
- **Amers** : sur la carte, sémaphore de Ploumanac'h, La Clarté Sp (95) N.-D. de la Clarté, phare de Kerprigent, Trévou-Tréguignec Sp (79), alignement « Phare de Kerjean & phare du Colombier ».
- **Marée** : RAM 2025 ligne 73, site Perros-Guirec (48,82 N, −3,458333) : PHMA 10,4 ; PMVE 9,35 ; PMME 7,4 ; NM 5,52 ; BMME 3,55 ; BMVE 1,3 ; PBMA 0,13 m au-dessus du ZH ; ZH à −4,989 m IGN69. Voisin : Ploumanac'h (ligne 74).
- **Sources ouvertes** : non recomptées par le sous-agent pour ce port ; jeux régionaux (RGE ALTI 25 m, OSM Bretagne, balisage, épaves) ; Copernicus GLO-30 absent (N48 W004).

### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_perros_guirec_5m` | 8 (5 m/px) | 7 | 341 900 à 353 400, 393 000 à 402 900 | 2 300 × 1 980 px | 69,3 % |
| `shom_raster_marine_perros_guirec_1m` | 10 (1 m/px) | 4 (2 × 2) | 344 700 à 346 300, 396 400 à 397 800 | 1 600 × 1 400 px | 81,4 % |
| `shom_raster_marine_perros_guirec_2m5_1` et `_2` | 9 (2,5 m/px) | 1 + 4 | 344 200 à 346 300, 396 100 à 397 900 ; 345 700 à 349 700, 397 700 à 402 600 | 840 × 720 ; 1 600 × 1 960 px | 80,6 % ; 59,2 % |
Emprise Lambert-93 : 5 m, 224 500 à 235 440 × 6 871 500 à 6 880 720 (deux vues de terre au Sud-Est écartées) ; 1 m, 227 000 à 228 482 × 6 874 800 à 6 876 046.

### Contrôle (planches regardées)
- 5 m : raccords sans couture. Kerprigent, Le Colombier, Mean Ruz : croix sur le symbole à 2 pixels près (**10 m au plus**).
- 1 m : raccords sans couture ; Linkin, n° 1, 2, 3, Gomonénou : croix au pied du symbole à 1 pixel près (**1 m au plus**).
- 2,5 m (`shom_raster_marine_perros_guirec_2m5_1`, le port ; `_2`, anse de Perros et passes de l'île Tomé, 228 264 à 231 969 × 6 875 995 à 6 880 606 Lambert-93 ; carte nette au niveau 9) : raccords sans couture ; feux du port, balises de Castel Perros, Bilzic, Roc'h hu de Perros, bouée de Cribineyer : croix sur le symbole à 1 pixel près (**2,5 m au plus**).

## 13. Ports de 48°00′ N à 48°18′ N (bandeau Sud) — liste établie, aucun port de commerce
Source : NGA Pub. 143 (jeu `msi_nga_pub143`, `msi_nga/Pub143bk.pdf`, capture Wayback du 10/10/2025, téléchargée le 17/12/2026 et inscrite au registre par la session voisine `collecte_bretagne_sud`, commit efa263c de sa branche ; ligne identique ajoutée ensuite à ce registre, à la demande de l'orchestrateur, à dédoublonner à la fusion), secteur 1, § 1.8 à 1.16, pages PDF 18 à 26. Règle du § 7.5.2 : de commerce s'il a un poste à quai de commerce accessible à un navire de 50 m.

| Lieu | Position (source) | Nature d'après la source | Navire maximal, profondeur | Commerce | § , PDF |
|---|---|---|---|---|---|
| Camaret-sur-Mer | 1,7 mille E de la pointe du Toulinguet (pas de coordonnées) | « small harbor », assèche en grande partie ; plaisance, pêche | non donnés | non | 1.8, 18 |
| Île Longue (bassin) | 48°18′ N, 4°31′ W | petit bassin à deux digues ; navigation interdite aux abords | non donnés | non (marine) | 1.10 et 1.11, 22 et 23 |
| Le Fret, anse du Fret | non donnée | seulement un champ de dégaussage | — | non (aucune description de port) | 1.11, 23 |
| Morgat | 48°10′ N, 4°33′ W | « small harbor », pêche et plaisance | non donnés | non | 1.13, 24 |
| Douarnenez | 48°06′ N, 4°20′ W | « small fishing port », bassins dragués jusqu'à 5 m | pilotage obligatoire à partir de 50 m ou 6 000 gt ; aucun poste de commerce cité | **indéterminé** | 1.12, 23 |
| Île de Sein | 48°03′ N, 4°52′ W (île) | petit port, pêche et plaisance, connaissance locale | non donnés | non | 1.14, 24 |
| Audierne | 48°01′ N, 4°32′ W | « small fishing port », chenal dragué à 1 m | non donné | non | 1.16, 26 |

Porz Poulhan, vers 47°59′ N, est au Sud de la limite. La source ne nomme aucun port dans la rade au Sud du Goulet. **Aucun port de commerce dans le bandeau : aucune fiche détaillée ni vue prise.** Douarnenez est en décor par la décision d'ETDEL (seuls Saint-Malo, Roscoff-Bloscon et Brest en zone fine) ; si un poste de commerce y était confirmé (site du port), seule sa classe § 7.5.2 changerait. Les rivières de l'Elorn et de l'Aulne ne sont citées que pour le pilotage (40 m et plus), sans port décrit.

## Références
Documents utilisés :
- `.claude/taches/collecte_ports.md` (la tâche) ; `docs/30_monde.md` § 7.3.1, § 7.4, § 7.5.2, § 7.8.1.
- SHOM, carte marine raster, service `SHOM/France_RasterMarine` d'Esri France, https://services.esrifrance.fr/arcgis/rest/services/SHOM/France_RasterMarine/MapServer (page « ArcGIS JavaScript »), consulté le 17/12/2026.
- NGA, Sailing Directions (Enroute) Pub. 191, English Channel (jeu `msi_nga_pub191`), secteur 3 ; NGA, Sailing Directions (Enroute) Pub. 143, West Coast of Europe and Northwest Africa (jeu `msi_nga_pub143`, au registre de la branche `chantier/collecte_bretagne_sud`), secteur 1 ; NGA, List of Lights Pub. 114 (2026) et Pub. 113 (2025) (jeu `msi_nga`).
- SHOM, Références Altimétriques Maritimes, RAM.csv, édition 2025 (jeu `shom_ram`) ; SHOM, Balisage maritime, `balisage.gpkg`, couche `lights` (jeu `shom_balisage`) ; SHOM, BDML Ports (jeu `shom_ports`) ; inventaire des autres jeux du registre par un sous-agent (`shom_epaves`, `shom_cables`, `shom_reglementation`, `shom_homonim_atlantique`, `ign_rge_alti_manche_25m`, `copernicus_dem_glo30_manche`, `osm_geofabrik_bretagne`, `shom_refmar`…).
- `Pytheas/monde_production/outils/monde_s57/carte_shom.py` ; `outils/monde_socle/registre.py` (calcul de l'empreinte) ; `Pytheas/monde_production/sources/registre.csv`.

Documents utiles :
- Cartes MBTiles du SHOM d'ETDEL, `_SAUVEGARDE_SOURCES_SIMU\sources_monde\etdel\cartes_shom` (secteurs 07 à 11) ; `outils/monde_s57/carte_mbtiles.py`.
- Journaux des relevés précédents : `monde_seine_aval_carte.md`, `monde_le_havre_fonds_shom.md` (docs/recherches) ; `docs/00_cadre.md` ; `docs/90_organisation.md` § 14.
