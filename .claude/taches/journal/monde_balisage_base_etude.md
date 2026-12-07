# Balisage flottant de la base : étude (lecture seule, 25/11/2026)

Faite sur `chantiers\3D` (tête bf59821) et `Monde\sources\telechargements`. Comptes lus par des scripts Python en lecture seule (scratchpad de la session ; rien d'écrit dans les dépôts). L'emprise de la base est l'union des `[emprise].contour` des 28 fenêtres de la liste `base` de `config/monde.toml` (46 083 km²). Les zones fines sont les contours des cinq maîtres de `embouchure_seine` (87 km²). « À terre » veut dire dans `LNDARE_A` des maîtres de base, c'est-à-dire du côté terre du trait de côte OSM.

## 1. SHOM « Balisage maritime » (déjà là)

Jeu : `shom_balisage/extrait/BALISAGE/GPKG/balisage.gpkg`, révision du 17/06/2026, Licence Ouverte 2.0, inscrit au registre et déjà employé par l'étape 6 des zones fines.
- **Effectifs sur toute la France** : BOYLAT 1 860, BOYCAR 486, BOYISD 31, BOYSAW 35, BOYSPP 1 882, BOYINB 1 ; feux (LIGHTS) 6 452, voyants (TOPMAR) 6 686, RTPBCN 14, FOGSIG 14, AIS AtoN 59.
- **Couches absentes du jeu** : il n'y a ni LITFLT, ni LITVES, ni RADRFL. Ce n'est pas « 0 objet » : le jeu ne porte pas ces classes.
- **Esclaves** : feux, voyants, RACON, signaux de brume et AIS sont rattachés à leur bouée par les champs `lights`, `topmar`, `rtpbcn`, `fogsig` et `aisatn`.

### Flottants dans l'emprise de la base

516 flottants (579 dans le rectangle englobant).

| Classe | Dans l'emprise | Dans un contour fin | À terre hors des contours fins | **Retenus** (en eau, hors contours fins) | avec feu | avec voyant | RACON | AIS AtoN |
|---|---|---|---|---|---|---|---|---|
| BOYLAT | 282 | 61 | 7 | **214** | 122 | 211 | 2 | 5 |
| BOYCAR | 92 | 4 | 0 | **88** | 61 | 88 | 1 | 11 |
| BOYISD | 2 | 0 | 0 | **2** | 2 | 2 | 0 | 0 |
| BOYSAW | 7 | 0 | 0 | **7** | 7 (8 feux) | 7 | 1 | 1 |
| BOYSPP | 133 | 2 | 0 | **131** | 49 (51 feux) | 86 | 0 | 1 |
| Total | 516 | 67 | 7 | **442** | 241 (244 feux) | 394 | 4 | 18 |

- **Brume et réflecteurs** : aucun signal de brume sur les 442. Le SHOM ne donne aucun réflecteur radar.
- **Les 4 RACON** : No2 (T), Dyck (B), A5 (K) et LHA (radwal 0.03-X et 0.10-S).
- **Ce qui sort de l'emprise** : les 63 flottants du rectangle englobant qui sont hors de l'emprise se trouvent sur la côte Ouest du Cotentin (52), au-delà du bord Est (5), en Seine en amont (4) et au Nord (2).
- **Les 7 à terre** : 2 vers 49,425° N 0,233° E et 5 dans le port Est de Dunkerque (51,03 à 51,04° N, 2,26° E).

### Étendue

- **Latitude et longitude** : de 49,258° N à 51,157° N (DY2, Dunkerque), et de 1,900° O à 2,515° E.
- **Au large** : 41 bouées sont à plus de 10 km de la terre de la base et 13 à plus de 20 km. La plus au large est BA 10 (BOYSPP), à 35,4 M.
- **Côte anglaise** : aucune bouée du SHOM n'y est. Le jeu s'arrête aux eaux françaises.
- **DST** : le jeu DST du SHOM ne décrit que le dispositif du Pas de Calais (3 TSSBND, 7 TSEZNE). À moins de 1 M de lui, 9 bouées du SHOM : Vergoyer NO, O et N, Vergoyer SW, Ruytingen NW, SW et Ouest, Ridens SE, ZC2. Les marques du DST côté anglais ou au milieu du détroit n'y sont pas (CS1, CS2, CS4, MPC, Bassurelle, Sandettie, Greenwich).

### Feux des 442

- **Rythmes** : Fl 124, Q 53, VQ 43, Iso 10, Q+LFl 4, VQ+LFl 4, Mo 3, F 2, LFl 1.
- **SIGPER absent** : 57 feux. Ce sont des Q et VQ continus, dont la période est déjà donnée par la règle `PERIODE_SCINTILLANT`, plus 2 feux fixes.
- **Trois feux Mo(A) sans SIGSEQ** (LHA ×2, ATSO), dont un sans SIGPER : `donnees_moteur.sequence()` s'arrête sur LITCHR 12. Il faut une règle, voir la question Q5.

## 2. OpenSeaMap (déjà là)

Jeu : `osm_overpass_manche/seamark_*.json`. Ce sont 18 boîtes de 1,5° × 1° (48,3 à 51,3° N, 6,5° O à 2,6° E), plus Scilly : 19 fichiers, 12 967 526 octets, données OSM du 20/11/2026, ODbL 1.0, « © contributeurs OpenStreetMap ». Le jeu est au registre ; l'étape 6 le lit déjà par `navigation.lire_osm`.

### Couverture dans l'emprise

- **Flottants OSM** : 392, dont 360 en eau hors des contours fins (latérales 192, cardinales 84, spéciales 71, eaux saines 9, danger isolé 2, `light_vessel` 1, `light_float` 1).
- **Appariement avec les 442 du SHOM**, par la méthode de `navigation.rapprocher` (nom à moins de 2 km, puis voisins réciproques à moins de 200 m) : 228 paires et **132 OSM sans pendant**.
- **Bord Est** : les boîtes s'arrêtent à 2,6° E, alors que `base_flandre` va jusqu'à 2,8125° E. Les eaux belges de 2,6 à 2,81° E manquent donc dans l'extrait.
- **Côte anglaise hors de l'emprise actuelle** (2,2° O à 2,0° E, 50,2 à 51,3° N) : 700 flottants OSM, Solent et ports anglais compris. Dans les fenêtres en cours : `base_large_hurd` 0, `base_hastings` 4.

### Les 132 OSM sans pendant

Ils montrent qu'**OSM ne doit pas s'ajouter côté français**.
- **Baie de Somme** : 51 bouées au SHOM, 60 dans OSM, dont 43 sans pendant. C'est le même chenal, rebalisé, avec des noms et des positions différents. Les ajouter ferait des doublons.
- **À moins de 2 km d'une bouée du SHOM** : 83, surtout la Somme, la Dives et les marques jaunes au large de Ouistreham.
- **À plus de 2 km** : 49.
- **À plus de 2 M** : **28**, qui se répartissent ainsi :
  - Royaume-Uni (10) : Owers (racon, cloche), East Borough Head, Rustington Waverider, les deux marques Rampion, une spéciale sans nom, CS1, CS2, Greenwich Lightvessel (LITVES, racon, corne), SW Goodwin.
  - Détroit et DST (5) : CS4, MPC (racon), Bassurelle (racon), Sandettie SW, Sandettie (LITFLT, racon, corne).
  - Belgique (10) : Trapegeer, CB09, CB10, CB11, CB16, CB17, aKust13, HD4, Wk 1, DC1.
  - France, absentes du SHOM (3) : CH1 (eaux saines de Cherbourg), DI (cardinale de Dieppe), un houlographe.
  - Rayon de 2 M : `# ESTIME`.

### Attributs OSM face au S-57 (sur les 168 sans pendant à 200 m)

| Attribut | Présent sur |
|---|---|
| Forme | 161 |
| Couleur | 168 |
| Catégorie | 151 |
| Nom | 118 |
| Couleur du feu | 67 |
| Voyant | 66 |
| Caractère du feu | 64 |
| Période | 48 |
| Réflecteur | 22 |
| Portée | 16 |
| Brume | 7 |
| RACON | 6 |

- **Ce que `navigation.selon_osm` ne traduit pas** : COLPAT (rayures), SIGSEQ, STATUS, la catégorie des spéciales (CATSPM) et LITCHR 12 (Mo). La date SORDAT est celle de l'extrait.
- **Réflecteurs** : OSM en porte sur 50 des 192 bouées appariées à 200 m. C'est la seule source ouverte, déjà employée en RADRFL par l'étape 6.

### Contrôle, licence et mention

- **Contrôle en regardant seulement** :
  - la carte en ligne d'OpenSeaMap ;
  - les MBTiles SHOM de la collection d'ETDEL (`01-LeTreport-Belgique`, `France1-12`), qui ne sont pas diffusées ; leur couverture du côté anglais n'est pas vérifiée ;
  - la NGA Pub 114, déjà au disque (`msi_nga`), pour les feux britanniques.
- **Licence ODbL 1.0** : l'usage privé ne déclenche pas le partage à l'identique. La mention « © contributeurs OpenStreetMap » va dans `mentions.md` et dans « À propos » ; il faut ajouter `osm_overpass_manche` (et `shom_balisage`) aux `[mentions].registre` des fenêtres qui reçoivent du balisage.

## 3. Critères proposés, tirés des données

1. **Flottant** : les classes S-57 BOYLAT, BOYCAR, BOYISD, BOYSAW, BOYSPP (et BOYINB, absente de l'emprise), avec leurs esclaves (TOPMAR, LIGHTS, RTPBCN, FOGSIG) et, depuis OSM, LITFLT et LITVES. Les marques fixes (BCN, LNDMRK, MORFAC) sont hors du critère.
2. **Côté mer** : l'objet n'est pas dans `LNDARE_A` du maître de base. Cela exclut 43 flottants : les 7 du tableau, et 36 dans les contours fins qui sont le canal et les bassins du Havre, à terre dans la base.
3. **Hors jetées et bassins, sans liste de ports** : fermeture morphologique de la barrière formée par la terre de la base et les ouvrages OSM (`man_made` = breakwater, pier ou groyne, extraits Geofabrik déjà au disque ; 1 954 ouvrages). Une bouée est intérieure si elle tombe dans la barrière fermée à r mètres. Mesures sur les 442 :

| r | Bouées exclues | Lesquelles |
|---|---|---|
| 100 m | 7 | |
| **200 m** (ESTIME : ferme les passes de moins de 400 m) | **11** | Orne et Ouistreham 3, Dives 2, Touques 2, Dunkerque Ouest TM5, Barfleur AUAL1 à 3 |
| 300 m | 19 | |
| 500 m | 41 | prend à tort la Seine entre ses digues submersibles (No25 à No34, R1 à R9, Quillebeuf) : écarté |

   - **HRBARE du SHOM (`shom_ports`) écarté** : 933 km² dans l'emprise, il couvre les chenaux d'accès (LH, A8 à A22, Seine).
4. **Zones fines.** **Recommandation (choix A)** : la base garde aussi ce qui est dans un contour fin, et l'union du monde ôte les doublons. La règle « tout flottant hors contour fin » laisserait sans bouée les 14 flottants du contour de `seine_estuaire` (0 au maître) et ceux de `havre_bassins` (27 dans le contour, 0 au maître). Avec le choix A, le maître fin l'emporte quand il porte l'objet. Mesure :
   - 26 des 67 flottants des contours fins ont leur clé SHOM au maître fin (Le Havre 8, Port 2000 11, Antifer 7) ;
   - des 41 autres, 36 sont à terre (exclus par le critère 2) et 5 restent en eau, apportés par la base ;
   - 4 des 442 (A19 à A22) sont des aides d'Antifer admises hors du patch, avec la même clé SHOM.
5. **Règle de doublon à changer dans `donnees_moteur.unir`.** Aujourd'hui l'union lit les seuls maîtres de `zones[].maitres` (`maitres_du_monde`). Si on y ajoute les fenêtres de base telles quelles, une base de rang 1 à 81, plus ancienne qu'Antifer (rang 100), garde sa copie de A19 à A22. Les identifiants ANT- de `balisage.json` changent alors : la zone gelée ne garde pas ses octets. Il faut une règle : **une fenêtre de base perd toujours un doublon face à un maître fin** (clé SORIND ou distance de 5 cm), quel que soit le rang.
6. **SHOM et OpenSeaMap.**
   - Côté français, le SHOM seul ; OSM ne sert qu'à l'attribut manquant (réflecteur, catégorie), par la voie de `rapprocher`.
   - Hors du SHOM, deux règles possibles, décision à prendre (Q1) :
     - **B (défaut proposé, sans téléchargement)** : un flottant OSM entre s'il n'y a aucun flottant du SHOM à moins de 2 M (`# ESTIME`). Cela donne 28 objets, dont 3 côté français (CH1, DI, houlographe) qu'on voudra peut-être voir.
     - **A** : une frontière FR/UK/BE officielle. Aucune n'est au disque : ADMARE de la réglementation ne porte que des zones VTS et portuaires. Il faudrait télécharger « Délimitations maritimes » du SHOM. Mais une aide anglaise dans les eaux françaises (Sandettie, MPC ?) tomberait alors.
   - Le DST commun n'a pas de doublon : les bouées du Pas de Calais du SHOM s'apparient par nom à celles d'OSM (Vergoyer, Ruytingen, Ridens SE).

## 4. Place dans la chaîne, fichiers, octets

- **Étape propre, sur le maître de la base**, qui le réemploie :
  - nouvel outil `outils/monde_s57/base_balisage.py --zone <fenêtre> | --toutes` (agent monde_s57) ;
  - il réemploie de `navigation.py` `lire_shom`, `lire_osm`, `rapprocher`, `du_shom` et `objet`, sans le ducs-d'Albe, les supports, les épaves ni les alignements ;
  - il écrit `BOY*_P`, `TOPMAR_P`, `LIGHTS_P`, `RADRFL_P` et `FOGSIG_P` au maître de base ; les identifiants se gardent par la clé SORIND, comme à l'étape 6.
- **Placement** : `base_terre` réécrit tout le maître. L'étape vient donc après lui, et pour qu'aucune tuile ne l'oublie, **`base_terre` l'appelle en dernier** (une ligne, outil commun, à dire au compte rendu). Toute fenêtre présente ou future reçoit ainsi son balisage, sans réglage par fiche.
- **Fichiers touchés**

  | Agent | Fichiers |
  |---|---|
  | monde_s57 | `base_balisage.py` (neuf)<br>`gabarit.py` : couches `BOYISD_P`, `BOYSAW_P`, `RTPBCN_P`, et `LITFLT_P`/`LITVES_P` si le choix B est retenu<br>`exporteur.py` : AIDES, OBLIGATOIRES (BOYISD et BOYSAW : BOYSHP, COLOUR), `pas_scamin` (3 pour BOYISD, BOYSAW, RTPBCN, LITFLT, LITVES, comme les autres aides)<br>`[s57].edition` + 1 des fiches touchées<br>`[mentions]` des fiches |
  | monde_socle | `base_terre.py` : l'appel |
  | monde_3d | `donnees_moteur.py` :<br>– union avec les fenêtres de base, à la priorité la plus basse ;<br>– `calculer` sans `[niveaux]` ni MNT utile pour un flottant (comme la recette le fait déjà par `maree.evaluation.surface`) ;<br>– règle Mo de `sequence` (Q5) ;<br>– le raccourci Fl(2) des danger isolé se déclenche désormais (2 BOYISD)<br>banque : modèles manquants (§ 6) |
  | monde_recette | `recette.py` l. 105 : l'exception « base » admet la concordance du balisage<br>`preuve.py` si besoin |

- **Octets des cellules**
  - **Reçoivent du balisage, édition + 1** (SHOM, r = 200 m) : XX3SEINE (éd. 10), FECAM (2), DIEPP (2), SAVAL (1), BESIN (4), LBARF (2), VSAIR (2), BSOMM (2), FLAND (1), OPALE (1), OPSUD (1), HAGUE (2), LBERK (2). Avec le choix B d'OSM s'y ajoutent LSUSX (2) et BEACH (1).
  - **Gardent leurs octets** : PCAEN, LCAUX, MERSB, LDIEP, LCOSQ, LHAVR, LHAGU, LNEVI, LWIGH, toutes les cellules XX4 et XX5 des zones fines, et les fenêtres sans cellule.
  - Les éditions ne sont pas toutes à 1, contrairement à ce que dit la tâche : elles vont de 1 à 10.
- **Version du monde** : `balisage.json` et le manifeste changent, donc la version du monde aussi. `banque/` change si de nouveaux modèles sont employés. Les tuiles, grilles et `obstacles.json` ne changent pas.

## 5. Coût (non mesuré, à mesurer au lancement réel)

- **`balisage.json`** : aujourd'hui 244 objets, 174 kB, dont 30 bouées.
  - SHOM : à peu près +432 bouées nouvelles (442 − 11 fermées − 4 doublons d'Antifer + 5 des contours fins), +≈ 390 voyants et +≈ 244 feux.
  - OSM (choix B) : environ +28 bouées et une soixantaine d'esclaves.
  - Total d'environ 1 350 objets, soit ≈ 1 Mo (`# ESTIME`, au prorata des octets par objet).
- **Serveur** : `zone.balises` s'ajoute au message de zone. Au-delà de 60 000 octets (`TAILLE_MESSAGE_ALLEGE`), `balises` est vidé et la carte et les fichiers prennent le relais. Ce comportement est prévu ; il n'a pas été essayé à cette taille.
- **Radar** : chaque balise devient un diffuseur à chaque instantané (`processus.py`, l. 446), sans filtre de portée. On passe de ≈ 87 à ≈ 550 diffuseurs.
  - Les RACON et les réflecteurs ne sont pas encore lus (§ 6.3 et § 7.8.5 « à venir ») : ils ne coûtent rien aujourd'hui.
  - LITFLT et LITVES n'ont pas de genre dans `zone._genre_balise` : ils ne seraient pas des cibles. C'est un changement d'interface, qui relève de l'agent principal.
- **Vue 3D** : `decor_balisage.gd` instancie **tous** les objets dès le chargement (aucun anneau) et les replace tous à chaque image. Cela fait ≈ 870 modèles et ≈ 300 feux animés. Un anneau pour le balisage serait un changement dans Phileas, à décider si le lancement réel le montre lent.

## 6. Banque

- **Modèles présents** : latérales bâbord et tribord (charpente, cylindrique ou conique, espar), cardinales N, E, S, O (charpente), danger isolé, eaux saines, spéciale (charpente, conique), et les voyants des neuf types.
- **Sur les 442 du SHOM** : 351 ont leur modèle exact ; 91 prennent le plus proche, listé par l'outil, sans arrêt.
- **Formes à créer** :

  | Forme | Nombre |
  |---|---|
  | Spéciale sphérique (jaune 20, blanche 9) | 29 |
  | Cardinale espar (N 9, E 8, O 5, S 2) | 24 |
  | Spéciale espar | 12 |
  | Spéciale cylindrique (jaune 7, blanche 1) | 8 |
  | Latérale bâbord conique (BOYSHP 1, rouge : à vérifier à la source) | 8 |
  | Cardinales coniques ou cylindriques | 7 |
  | Spéciale charpente blanc et noir | 2 |
  | Spéciale BOYSHP 7 | 1 |

- **Voyants** : 392 sur 394 ont leur modèle exact. Il reste un TOPSHP 17, et un voyant sans TOPSHP, qui arrête l'export (attribut obligatoire).
- **Absents** : bateau-feu et feu flottant (LITVES, LITFLT).

## 7. Tâche proposée

1. **monde_s57 (Opus)** : `base_balisage` d'après les critères du § 3 (r = 200 m, choix A pour les zones fines, choix d'OSM selon Q1), les ajouts au gabarit et à l'exporteur, l'appel depuis `base_terre`, l'édition + 1 des cellules touchées et les mentions.
2. **monde_3d (Sonnet, borné)** : `donnees_moteur` (union base au plus bas, `calculer` sans `[niveaux]`, Mo), puis les modèles de banque manquants (ou leur report, voir Q4).
3. **monde_recette (Sonnet)** : exception « base » de la recette, preuve.
4. **Vérifications**
   - comptes par classe égaux à la source après les exclusions dites (442 − 11, etc.), chaque exclu listé avec son motif (à terre, fermeture, doublon) ;
   - cellules relues par GDAL, éditions et `CATALOG.031` ;
   - les 9 cellules non touchées et les cellules XX4 et XX5 aux mêmes octets ;
   - `balisage.json` : les entrées LHV, PDM et ANT inchangées, octet pour octet ;
   - deux passes aux mêmes octets, `monde --controle`, `paquet --monde --controle` ;
   - une planche par secteur dans `captures\balisage_base\` (Cotentin, baie de Seine, Caux et Dieppe, Somme, Opale, Flandre, large et DST), avec sources et objets superposés ;
   - lancement réel du serveur sur le monde produit (chargement, taille du message, radar).
5. Copie `chantiers\balisage_base`, coupée de `chantier/3D` sur l'ordre de « monde ».

## Questions et décisions (défaut entre parenthèses)

- **Q1** : OSM hors du SHOM : règle B, « aucun SHOM à moins de 2 M », 28 objets ; règle A, frontière officielle, avec téléchargement ; ou aucun OSM pour l'instant. (B)
- **Q2** : rayon de fermeture des jetées. (200 m, ESTIME, contrôlé sur les planches)
- **Q3** : LITFLT et LITVES (Greenwich, Sandettie) : nouvelles classes au gabarit, à la banque et dans Pytheas (changement d'interface), ou report en les listant. (report, listés)
- **Q4** : modèles manquants : à créer avant la livraison, ou modèle le plus proche listé. (le plus proche, listé ; création ensuite)
- **Q5** : Mo(A) sans SIGSEQ (LHA, ATSO) : durées de point et de trait d'après AISM R0110, avec `# ESTIME`, ou d'après la Pub 114 si elle les donne. (à lire d'abord dans R0110 et la Pub 114)
- **Q6** : BOYSPP sans CATSPM (24 des 131), et le voyant sans TOPSHP. Ce sont des attributs obligatoires : l'export s'arrête. Propositions : catégorie OSM quand la bouée est appariée, sinon valeur inconnue (ATVL vide, admis par la S-57), ou bien objet écarté et listé. (OSM, sinon inconnue)
- **Q7** : RACON (4 au SHOM, 6 dans OSM) : dans le maître et la cellule seulement, `balisage.json` attendant le contrat du § 7.12.1. (oui)

## Téléchargements

Aucun n'est nécessaire pour le SHOM ni pour le choix B. Ils deviennent nécessaires dans deux cas :
- **Eaux belges de 2,6 à 2,8125° E** (choix B complet) : requête Overpass `seamark:type` sur la boîte 2,6–2,85° E, 51,0–51,3° N, au même format que `osm_overpass_manche`. ODbL. Taille `# ESTIME` sous 1 Mo (les 18 boîtes font de 0,15 à 1,6 Mo).
- **Choix A** : SHOM « Délimitations maritimes ». Nom exact du paquet, taille et licence (Licence Ouverte attendue) à lire sur le catalogue du SHOM avant la demande. Aucun compte.

## Non vérifié

- La position et la classe réelles des 3 aides françaises absentes du SHOM (CH1, DI, houlographe), et pourquoi le SHOM ne les porte pas.
- Que Sandettie, MPC et CS4 soient dans les eaux anglaises ou françaises.
- La couverture du côté anglais par les MBTiles d'ETDEL.
- Le rayon de 200 m, sur aucune planche ; les 8 bouées de plus entre 200 et 300 m ne sont pas listées.
- La répartition exacte des 5 bouées en eau des contours fins (entre `seine_estuaire` et `havre_bassins`).
- Les coûts serveur, radar et 3D : estimés, non mesurés.
- Les 8 latérales bâbord coniques (BOYSHP 1, rouge), qui peuvent être une saisie du SHOM.
- La recette et la preuve, non relues en entier pour le cas de la base ; seule l'exception de la l. 105 a été vue.
- Les fenêtres anglaises en cours (`base_large_hurd`, `base_hastings`) n'ont pas encore de maître dans `chantier/3D` ; elles recevront le balisage par l'appel depuis `base_terre`, ce qui suppose que leurs voies fusionnent après cette tâche.

## Compléments (demande de l'orchestrateur général, 25/11/2026)

Décisions reçues :
- Q1 : la règle des 2 M.
- Q2 : le rayon de fermeture de 200 m.
- Q4 : le modèle le plus proche, listé.
- Q6 : la catégorie d'OSM si la bouée est appariée, sinon une valeur inconnue.
- Q7 : oui.
- Q3 est refusé : Greenwich et Sandettie entrent.
- Les deux décisions de fond (choix A pour les zones fines, doublon perdu par la base) sont accordées.

### C1. Emprise d'OpenSeaMap face à l'emprise finale de la base

**L'extrait `osm_overpass_manche`**
- **Requête**, au disque dans `outils/monde_socle/telecharger.py` l. 155 et au registre (jeu `osm_overpass_manche`) : `[out:json][timeout:300];nwr["seamark:type"]({boite});out body;>;out skel qt;`.
- **Découpage** : 18 boîtes, de 6,5° O à 2,6° E par pas de 1,5° (`_OUEST`) et de 48,3 à 51,3° N par pas de 1° (`_SUD`), plus Scilly.
- **Données** du 20/11/2026.

**L'emprise finale de la base**
- Tuiles de niveau 9 : x de 253 à 259, y de 171 à 175.
- Cela donne de 2,109375° O à 2,8125° E et de 48,9225 à 51,1793° N (bornes calculées par la formule du § 7.5.1).
- Les tuiles anglaises sont comprises : `manche_angl_ouest` ajoute [253, 173] et `base_large_hurd` ; `manche_angl_est` ajoute `base_hastings` (9/256/171).

**Couverture**
- **Seul manque à l'extrait** : la bande de 2,6 à 2,8125° E, au nord de 50,95° N, qui est la côte belge de 9/259/171.
- **Cette bande est déjà au disque** dans `osm_overpass_etendue/zeebrugge_overpass.json` :
  - même requête, avec en plus jetées et phares, sur la boîte 50,95–51,60° N et 1,95–3,50° E ;
  - données du 07/11/2026, ODbL, au registre ;
  - 22 flottants dans la bande : 13 cardinales, dont NieuwpoortBk, Wk2, Wk 3 et Whitley, et 9 spéciales (ZB2 à ZB9, ZBa à ZBf, HD12, aKust11).
- **Les jetées anglaises** nécessaires à la règle de fermeture sont aussi au disque :
  - `osm_overpass_etendue`, boîtes Solent-Sussex, Dorset et Sussex-Kent, qui portent `man_made` breakwater, pier, groyne et lighthouse ;
  - et les PBF Geofabrik du Kent, de l'East Sussex et du West Sussex.
- **Conclusion : les deux extraits réunis couvrent toute l'emprise ; aucun téléchargement n'est nécessaire.**
  - L'étape lit les deux extraits.
  - SORDAT est la date de l'extrait de chaque objet : 20/11, et 07/11 pour la bande belge.

**Pourquoi 28 objets.** C'est l'emprise actuelle de `chantier/3D` qui limite le compte, pas les données.
- **La côte anglaise n'y est pas.** Les tuiles 9/253 à 257/171 et 9/253 à 254/172 n'ont pas encore de fenêtre dans `chantier/3D`, et l'emprise ne fait que frôler l'Angleterre (Beachy Head, 0,15 km² de terre).
- **Flottants OSM par tuile de niveau 9** (comptes lus dans l'extrait) :

  | Tuile | Lieu | Flottants OSM |
  |---|---|---|
  | 253/171 | Poole, Purbeck | 63 |
  | 254/171 | Solent, Portsmouth, Chichester | 275 |
  | 255/171 | | 12 |
  | 256/171 | | 4 |
  | 257/171 | Dungeness, Varne | 14 |
  | 253/172 | | 215 |
  | 254/172 | Sud de Wight | 103 |
  | **Total** | | **686** |

  Presque tous sont à plus de 2 M de toute bouée du SHOM, puisque le SHOM n'y est pas.
- **Ils sont en majorité dans des ports ou des estuaires** (Southampton Water, Portsmouth, Poole). La règle « à terre » et la fermeture à 200 m en retireront une part qui ne se compte qu'avec le trait de côte des fenêtres anglaises : elle n'est pas comptée ici.
- **Bande belge** : il faut ajouter ses 22 flottants.
- **Ordre de grandeur** : quelques centaines d'objets OSM entreront avec les fenêtres anglaises, pas 28.

**Téléchargement facultatif.** Il n'est pas nécessaire ; il ne servirait qu'à n'avoir qu'une source et une seule date. Il n'est pas lancé.
- Jeu `osm_overpass_balisage_base`, fichier `osm_overpass_balisage_base/flottants_base.json`, requête `osm_overpass_balisage_base/requete_flottants_base.overpassql` :
  ```
  [out:json][timeout:300];
  node["seamark:type"~"^(buoy_(lateral|cardinal|isolated_danger|safe_water|special_purpose|installation)|light_float|light_vessel)$"](48.9225,-2.109375,51.1794,2.8125);
  out body;
  ```
- **Taille estimée** (`# ESTIME`) : 0,7 à 1,5 Mo. Le calcul : 1 197 flottants comptés dans les tuiles de cette boîte, plus 22 belges ; de 0,6 à 1,2 ko par nœud à étiquettes ; pas de voie ni de squelette.
- **Licence** ODbL 1.0, « © contributeurs OpenStreetMap ».
- **Entrée au registre** au format des lignes existantes :
  `osm_overpass_balisage_base,osm_overpass_balisage_base/flottants_base.json,"OpenStreetMap et OpenSeaMap, API Overpass : seamark:type flottants (buoy_*, light_float, light_vessel) sur l'emprise de la base (48,9225–51,1794° N, 2,109375° O–2,8125° E)",https://overpass-api.de/api/interpreter,données OSM du <date> ; téléchargé le <date>,ODbL 1.0,© contributeurs OpenStreetMap (https://www.openstreetmap.org/copyright),outils/monde_socle/telecharger.py,1,<octets>,<sha256>`

### C2. Bateaux-feux (LITFLT, LITVES) : sources et changement d'interface

**Sources.** Le SHOM ne porte aucun des deux (recherche sur `objnam` dans toutes ses couches : aucun résultat). Deux sources ouvertes sont au disque :

| | Greenwich | Sandettie | Varne |
|---|---|---|---|
| Nœud OSM | 1445191917 | 1431611548 | 1543890465 |
| Type OSM | `light_vessel` | `light_float` | `light_float` |
| Position OSM | 50,40897° N 0,00159° O | 51,1537° N 1,78175° E | 51,02167° N 1,39862° E |
| Feu (OSM) | Fl W 5 s, 15 M, hauteur 12 | Fl W 5 s (0,5 + (4,5)), 22 M, hauteur 15 | Fl R 5 s, 15 M |
| RACON (OSM) | M, 20 s | T | T, 60 s |
| Corne (OSM) | 1 son toutes les 30 s | 1 son toutes les 30 s | 2 + (28) |
| AIS (OSM) | 992351032 | 992351029 | 992351038 |
| Pub 114 (éd. 2026, août) | n° 1128 / A 0839 | n° 8932 / A 0994 | n° 1224 / A 0897.5 |
| Position Pub 114 | 50°24,5' N 0°00,1' O | 51°09,4' N 1°47,1' E | 51°01,2' N 1°24,0' E |
| Feu (Pub 114) | Fl W, période 5 s, fl. 0,5 s, ec. 4,5 s, 15 M | Fl W, période 5 s, fl. 0,5 s, ec. 4,5 s, 15 M | Fl R, période 5 s, fl. 0,5 s, ec. 4,5 s |
| Coque (Pub 114) | « Red hull, light tower amidships » | « Red hull, light tower amidships » | « Red hull, light tower amidships » |
| RACON (Pub 114) | M(− −), période 20 s, 3 et 10 cm | T(−), 3 et 10 cm | |
| Corne (Pub 114) | son de 3 s, silence de 27 s | son de 3 s, silence de 27 s | |
| AIS (Pub 114) | 992351032 | 992357029 | 992351038 |

- **Greenwich** : la Pub 114 ajoute « F.W. riding light ».
- **Varne** : il est dans la tuile 9/257/171, hors de l'emprise actuelle ; il entrera avec cette tuile anglaise.
- **Désaccords OSM ↔ Pub 114** pour Sandettie : portée 22 M contre 15 M, MMSI 992351029 contre 992357029. Ils sont à lister ; la valeur retenue suit la règle du § 7.10 : la source de position (OSM) est contrôlée sur la publication.
- **Aucune dimension de coque** n'est donnée par l'une ou l'autre source ; la page Trinity House citée par OSM n'a pas été lue.
- **Calshot Spit** (`light_float`, Solent, 50,806° N 1,294° O) sera jugé par la règle de fermeture avec la tuile 254/171.

**Ce qui écarte LITFLT et LITVES aujourd'hui**
- **Monde**
  - `outils/monde_s57/gabarit.py` : il n'y a ni couche `LITFLT_P` ni `LITVES_P`.
  - `exporteur.py` : ni l'un ni l'autre n'est dans `AIDES` (l. 80) ; `pas_scamin` (l. 201) arrête sur une classe non relevée.
  - `outils/monde_3d/generer.py` l. 168, `balise()` : `classe[:3] in ("BOY", "BCN")`. Ils ne vont donc pas dans `balisage.json`.
  - `donnees_moteur.py` l. 215 : `flottant` ne vaut que pour un porteur « BOY » ; l. 248 : `cible_radar` ne vaut que pour BOY et BCN.
- **Pytheas**
  - `pytheas/commun/zone.py` l. 634, `_genre_balise` : `classe[:3] not in ("BOY", "BCN")` donne None. Ils ne sont donc ni dans `zone.balises`, ni à la carte de l'instructeur, ni au radar.
  - `pytheas/commun/protocole.py` l. 564, `GENRES_BALISES` : aucun genre de bateau-feu ; `bibliotheque.py` l. 1268 refuse tout genre inconnu.
  - Radar, `serveur/capteurs/radar/processus.py` l. 446 : toute balise reçoit `SIGMA_BALISE` (5 m² en bande X) et 3,5 m de hauteur.
  - ECDIS, `pytheas/outils/rendu_s57.py` l. 147 : la classe sans symbole donne « point ».
- **Phileas**
  - ECDIS, `socle/carte_s57/carte_s57.gd` : l. 1242, `est_balisage` est faux pour la structure (son feu, lui, s'affiche) ; l. 1397, le symbole est un point noir de 2 px.
  - Vue 3D, `poste/vue3d/decor_balisage.gd` : rien ne refuse la classe. Avec `modele` nul et `flottant` vrai, le nœud est vide et le feu est posé à la flottaison (Y = 0).
  - Carte de l'instructeur, `poste/carte_2d.gd` l. 1121 : un genre inconnu donne un cercle neutre.

**Le plus petit changement** (décrit, non appliqué)
- **Monde, agent monde_s57**
  - `gabarit.py` : couches `LITFLT_P` et `LITVES_P`, avec les champs du catalogue GDAL (`s57objectclasses.csv`, lignes 76 et 77) : COLOUR, COLPAT, CONRAD, CONVIS, NATCON, OBJNAM, STATUS, VERLEN, SORIND, SORDAT.
  - `exporteur.py` : ajout à `AIDES`, à `pas_scamin` et à `OBLIGATOIRES`. Les valeurs de SCAMIN (UOC, tableau 2.5) et les attributs obligatoires (App. B.1, tableau 3.2) sont à lire : ils ne l'ont pas été.
  - `base_balisage.py` : `light_float` devient LITFLT et `light_vessel` LITVES, avec leurs esclaves LIGHTS, RTPBCN et FOGSIG ; la Pub 114 sert de contrôle.
- **Monde, agent monde_3d**
  - `generer.balise` : ajouter LITFLT et LITVES.
  - `donnees_moteur` : `flottant` vrai pour un porteur BOY, LITFLT ou LITVES, et `cible_radar` pour les mêmes.
  - Banque : aucun modèle de la classe, donc « le plus proche » rend None. Un modèle neuf « bateau_feu » (coque rouge, tour du feu au milieu, nœuds « feu » et « collision ») est nécessaire ; sa longueur et sa hauteur sont à sourcer (page Trinity House, non lue), sinon `# ESTIME`.
  - En attendant le modèle, l'outil liste l'objet sans modèle : le feu reste visible à la flottaison.
- **Pytheas, agent principal : changement d'interface**
  - `protocole.GENRES_BALISES` : ajouter « bateau_feu », ce qui touche le protocole et la bibliothèque.
  - `zone._genre_balise` : LITFLT et LITVES donnent « bateau_feu ».
  - Radar : σ et hauteur propres à ce genre, que MSC.192(79), tableau 2, ne donne pas pour un bateau-feu. Valeur `# ESTIME`, par exemple σ d'un navire de même longueur par `sigma_navire`, sans déplacement connu : à décider.
  - `rendu_s57` : symbole « bateau_feu » pour les deux classes.
- **Phileas, agent interface ou instructeur**
  - `carte_s57.gd` : dessin d'un symbole de bateau-feu et `est_balisage` vrai.
  - `carte_2d.gd` : branche « bateau_feu ».
  - Côté vue 3D, rien n'est nécessaire au-delà du modèle.

### C3. Durées d'un feu Mo(A) d'après l'AISM

**Je n'ai pas trouvé la référence lue.**
- La recommandation AISM/IALA R0110 n'est pas au disque (recherche dans `Monde\sources` et `docs`).
- `donnees_moteur.py` la cite (« R0110 éd. 5.0 (juin 2021), table 2 »), mais je ne l'ai pas lue moi-même et je ne cite pas de durées de mémoire.

**Ce que dit la Pub 114 lue** (NGA, 2026 August Edition, au disque)
- **LHA** (n° 8608, « SEINE ESTUARY ») : « Mo.(A)W., period 12s », 49°31,4' N 0°09,9' O, « Superbuoy, topmark », AIS 992271201, RACON en « series of 8 dots ». La Pub 114 **ne donne pas** les durées du point et du trait.
- **Définition du Morse** (glossaire des caractères, l. 310 à 316 du texte extrait) : des apparitions de lumière de deux durées nettement différentes, groupées pour former des caractères en code Morse. La définition ne chiffre pas ces durées.
- **Une seule entrée Morse chiffrée** a été trouvée : Munk S. Wind Farm, n° 10716.1, « Mo.(U)W. period 15s », fl. 0,7 s, ec. 0,7 s (×2), puis fl. 2,1 s et ec. 10,1 s. C'est un exemple danois en Mo(U), qui ne vaut pas pour LHA.
- **ATSO** n'est pas dans la Pub 114 (recherche sur le nom).

**Défaut sans source lue**
- Écrire SIGSEQ seulement après lecture de R0110 : il faut la télécharger, ce qui est à demander. Document : IALA, « R0110 Rhythmic Characters of Lights on Aids to Navigation », site iala.int, PDF public, sans compte ; taille non connue.
- En attendant, `sequence()` continue de s'arrêter sur LITCHR 12 : LHA et ATSO sont listés et non livrés, ou bien livrés allumés en continu comme le feu alterné, avec un raccourci noté. Décision à prendre.

## Références

### Documents utilisés
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` ; `docs/30_monde.md` (§ 7.4.1, 7.5.1 à 7.5.3, 7.6.5, 7.8.1, 7.8.5, 7.9.6, À faire 0.32.0) ; `docs/20_instruments.md` (§ 6.3, Monde lu) ; `.claude/taches/monde_voies_regles.md` ; `.claude/taches/orchestrateur_balisage_base.md`.
- Code de `chantiers\3D` : `outils/monde_s57/navigation.py`, `exporteur.py`, `gabarit.py` ; `outils/monde_3d/donnees_moteur.py`, `banque_choisir.py`, `monde.py` (CLE, DOUBLON), `generer.py` (balise) ; `outils/monde_socle/base_terre.py`, `ecarts_balisage.py` (apparier) ; `outils/monde_recette/recette.py` ; `config/monde.toml` ; `config/zones/base_*.toml` ; `banque/catalogue.json`.
- Pytheas : `pytheas/commun/zone.py` (`_genre_balise`, `TAILLE_MESSAGE_ALLEGE`) ; `pytheas/serveur/capteurs/radar/processus.py`. Phileas : `poste/vue3d/decor_balisage.gd`.
- Données : SHOM Balisage maritime (BDML_BALISAGE, 17/06/2026) ; SHOM DST (BDML_DST) ; SHOM Informations portuaires (HRBARE) ; SHOM Réglementation, navigation (ADMARE) ; OSM et OpenSeaMap par Overpass (20/11/2026) ; Geofabrik (basse et haute Normandie, Picardie, Nord-Pas-de-Calais) ; `Pytheas\monde\manche\balisage.json`.

- Compléments : `osm_overpass_etendue` (requêtes `requete_*.overpassql`, `zeebrugge_overpass.json`) ; NGA Pub 114, 2026 August Edition (entrées 1128, 1224, 8608, 8932, 10716.1 ; glossaire des caractères) ; GDAL `s57objectclasses.csv` (LITFLT, LITVES) ; `chantiers\manche_angl_ouest` et `manche_angl_est` (`config/monde.toml`, fiches `base_large_hurd`, `base_hastings`) ; Pytheas `commun/protocole.py`, `commun/bibliotheque.py`, `outils/rendu_s57.py` ; Phileas `socle/carte_s57/carte_s57.gd`, `poste/carte_2d.gd`.

### Documents utiles
- IALA R0110, Rhythmic Characters of Lights on Aids to Navigation (non lue, à demander) ; page Trinity House des bateaux-feux (non lue).
- OHI S-57 éd. 3.1, App. B.1 (UOC 4.4.0) : attributs obligatoires et SCAMIN ; catalogue des objets (LITFLT, LITVES, RTPBCN).
- AISM/IALA R0110 (rythmes, Morse) ; NGA Pub 114 et Pub 191 (au disque, `msi_nga`).
- Wiki OSM « Seamarks » et ODbL 1.0 ; catalogue des données du SHOM (Délimitations maritimes).
