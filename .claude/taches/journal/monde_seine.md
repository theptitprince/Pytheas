<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine (session principale du chantier seine) -->
# La Seine, de l'estuaire à l'amont de Port-Jérôme : préparation (15/11/2026)

Je n'ai fait que lire et mesurer : rien d'écrit au dépôt ni dans `sources/`, aucun téléchargement, aucune fenêtre ouverte. Scripts et sorties : `C:\Users\Etienne\AppData\Local\Temp\claude\7d150e70e4277fd7\497aff6a-d054-464f-be93-c0d9f2626dc9\scratchpad\seine\` (`osm.py`, `axe.py`, `sources.py`, `maree.py`, `couv.py`, `aval.py`, `largeur.py`, `inventaire.py`, `vue.py`). **Vue d'ensemble** : `captures/monde_seine/emprises_possibles.png`.

Repère employé partout ci-dessous : **abscisse en km le long de l'axe du fleuve d'OSM** (way « La Seine »), comptée vers l'amont depuis Honfleur (début de l'axe, 613 183 / 465 894 ; négative en aval). Ce n'est pas le PK du port.

## 1. Emprise
Ce que les sources du disque montrent (OSM du 02/11/2026, SHOM Balisage maritime) :
- **Aval.** Chenal de Rouen balisé depuis la bouée No2 (−15,7 km). Chenal endigué entre la digue basse du Nord (10,9 km) et la digue du Ratier (6,2 km + 0,7 km), écartées de 1 060 à 1 170 m. Le patch de Port 2000 s'arrête au Sud à 150 m au Nord de la digue basse du Nord (y de 466 700 à 467 000), de x = 603 300 à 610 000.
- **Fleuve.** Honfleur 0 ; pont de Normandie 3,4 ; appontement de Fatouville 6,4 ; la Risle 10,1 ; épi de la Roque 14,2 ; écluse de Tancarville 17,4 ; pont de Tancarville 18,2 ; Radicatel 20,0 ; Quillebeuf (feu, bac) 23,6 à 24,1 ; zone industrielle de Port-Jérôme, rive droite, de 20 à 28 km environ ; Caudebec-en-Caux 46,8 ; pont de Brotonne 48,4.
- **Virages après Port-Jérôme** (cap grille vers l'amont) : 140° de 24 à 28 km ; **première courbe, à gauche, de 137° à 48° entre 28 et 34 km** ; puis 48° → 1° vers 37 km ; 16° → 80° de 42 à 46 km (Caudebec) ; après le pont de Brotonne, à droite, 105° → 184° de 48 à 52 km.
- **Largeur** entre rives d'OSM : 900 m à 2 km, 630 m à 10 km, 560 m à 18 km, 430 m à 24 km, 390 m à 30 km, 260 à 340 m de 42 à 50 km.

Départs possibles en aval :
- **1** : x = 603 300, limite Ouest de Port 2000, à la tête des digues (−10,1 km) ; limite commune avec Port 2000 sur 6,7 km, à 150 m au Nord de la digue basse du Nord.
- **2** : bouée No2 (−15,7 km) : 5,6 km de chenal de plus, en pleine eau entre les bancs, sans ouvrage.

Fins possibles en amont (ETDEL a dit le 15/11/2026 : Port-Jérôme est dedans) :

| Fin | Abscisse | Ce qu'elle prend | Chenal depuis 1 | Eau | Contour (# ESTIME) |
| --- | --- | --- | --- | --- | --- |
| **A** | 33 km | la première courbe après Port-Jérôme, jusqu'à sa sortie | 43 km | 3 080 ha | 5 000 ha |
| **B** | 48,9 km | A, puis Caudebec et le pont de Brotonne | 59 km | 3 610 ha | 6 300 ha |
| **C** | 56,5 km | B, puis le début de la boucle suivante, jusqu'où va le décor IGN du disque | 67 km | 3 890 ha | 7 000 ha |

Eau : largeur d'OSM × longueur, plus 1 110 ha entre les digues de l'estuaire. Contour `# ESTIME` : eau plus une bande de 250 m de terre sur chaque rive (150 m d'estran derrière les digues) ; le vrai contour se trace à l'étape 1. Pour mémoire, Port 2000 : 2 588 ha.

Le long du fleuve la limite ferme chaque entrée de rive à rive (§ 7.5.1) : avant-port de Honfleur (le port reste hors de la zone, par défaut), écluse de Tancarville à sa porte, embouchure de la Risle.

## 2. Une zone ou plusieurs
D'après le code :
- La fiche porte **un rectangle** : il fixe le MNT maître et le bâti (tout bâtiment de la BD TOPO dont le centre y tombe). Pour A en une zone : 39 × 10 km, 390 tuiles, 15,6 millions de mailles à 5 m (Port 2000 : 49 tuiles, 2 millions), plaines et plateaux compris.
- La fiche porte **un seul zéro** (`[niveaux]` : `zh`, `pm95`, `nm_ign69`, `zh_carte`), contrôlé contre les surfaces de marée, et **une seule image** de carte (`[fonds.carte]`). Dans un fleuve le niveau moyen et la marée changent d'un bout à l'autre ; le zéro des cartes, lui, serait le même partout (cote marine du Havre, voir le complément), à lire sur la carte 7419.
- Un gel se valide par zone : un gel de 43 km serait très long à relire.
- Le simulateur ne charge qu'un `monde\<zone>` : tant que l'assemblage des zones n'existe pas, un transit ne franchit pas une limite de zone.

**Tronçons proposés** (zones à part, limites de rive à rive en zone calme, hors des ponts et des terminaux) :

| Tronçon | De … à | Chenal | Eau | Ce qu'il porte |
| --- | --- | --- | --- | --- |
| T1 estuaire | limite 1 → 5 km | 15,1 km | 1 540 ha | digues, entrée de Honfleur, pont de Normandie, raccord avec Port 2000 |
| T2 Tancarville | 5 → 19,2 km | 14,2 km | 870 ha | Fatouville, la Risle, épis, écluse et pont de Tancarville |
| T3 Port-Jérôme | 19,2 → 33 km | 13,8 km | 670 ha | Radicatel, Quillebeuf, Port-Jérôme, la première courbe |
| T4 Caudebec | 33 → 48,9 km | 15,9 km | 530 ha | Caudebec, pont de Brotonne (emprise B) |
| T5 | 48,9 → 56,5 km | 7,6 km | 280 ha | emprise C |

**Recommandation : des tronçons, produits d'aval en amont, T1 d'abord.** Chacun a la taille d'un port, garde les outils tels qu'ils sont (un zéro, une image, un rectangle serré), et T1 a seul du Litto3D, deux marégraphes sur le disque et le raccord avec Port 2000. Contrepartie : pas de transit d'un tronçon à l'autre avant l'assemblage des zones. Une seule zone donnerait le transit d'un trait mais demande de changer les outils (zéro variable, plusieurs images, bâti par contour) que d'autres sessions modifient.

## 3. Sources
**Sur le disque, le long de l'axe :**
- OSM (extrait de la baie de Seine, boîte jusqu'à 0,82° E) : jusqu'à 56 km ; les trois ponts y sont, sans hauteur libre.
- Décor IGN de la baie de Seine (RGE ALTI et MNS à 2 m, BD ORTHO à 1 m, BD TOPO) : de 0 à 56,5 km.
- SHOM Balisage maritime (France entière) : 380 objets à moins de 1,2 km de l'axe pour A depuis 1 (101 feux, 50 balises latérales, 30 bouées latérales, 62 amarrages, 44 balises spéciales), 442 pour B, 487 pour C ; Port 2000 en avait 18 feux sur 11 supports.
- SHOM Épaves et obstructions : 8 épaves et 25 obstructions pour A, rien de plus pour B et C.
- Litto3D : 123 dalles, **de 1,3 à 17,5 km seulement** (s'arrête avant Tancarville).
- REFMAR : Honfleur, Fatouville, Balise A. RAM : Honfleur (PK 355,850) et Balise A (PK 364,775) ; **aucun site en amont de Honfleur**.
- NGA Pub 114 et 191 : présentes, non lues ici.

**Ne couvre pas le fleuve :**
- **Marée et courant** : le modèle Copernicus (1,5 km) n'a plus de mer à l'Est de 0,242° E (Honfleur). Les surfaces `maree/ZH.f32`, `PM95.f32` et les harmoniques y sont remplies de proche en proche : ZH −4,99 partout dans le fleuve, marée de Honfleur à plat, courant sans valeur. L'atlas de courants du SHOM (500 m) s'arrête à 0,31° E (pont de Normandie).
- **Fenêtre de la base** : arrêtée à 0°30' E (22 km) ; Port-Jérôme est au-delà.
- **Carte marine** : les cartes SHOM d'ETDEL (MBTiles) n'ont au zoom fin que 2 points de l'axe sur 33, en aval de 4 km ; rien du fleuve. Le service de consultation est à vérifier (ci-dessous).
- **LiDAR HD à 1 m, BD ORTHO à 20 cm** : rien sur le fleuve.
- SHOM Informations portuaires : 11 objets sur tout l'axe, aucun poste de Port-Jérôme ni de Radicatel.

**À obtenir** (tailles `# ESTIME` au prorata de Port 2000 : LiDAR HD 3,7 Mo/km² par produit, BD ORTHO 0,2 Mo par dalle de 400 m, 84 vues du SHOM pour 26 km²) :

| Source | Pour | Taille (A / B / C) | Licence | Accord |
| --- | --- | --- | --- | --- |
| IGN LiDAR HD, MNT et MNS à 1 m, couloir de 1,6 km | cotes des digues, berges, quais | 0,5 / 0,7 / 0,8 Go | Licence Ouverte 2.0 | permanent |
| IGN BD ORTHO à 20 cm, même couloir | tracé du squelette | 90 / 125 / 140 Mo | Licence Ouverte 2.0 | à donner |
| Vues du plan du SHOM à 1 m (navigateur, par la session) | fonds, estran, chenal | 150 à 200 / 200 à 260 / 230 à 300 vues | consultation, jamais diffusé | règle du § 7.4.2 |
| OSM par Overpass : lignes de bac (`route=ferry`), absentes de l'extrait | bacs | < 1 Mo | ODbL | à donner |
| Fonds du fleuve, marégraphes et hauteur libre des ponts | fonds, marée, ponts | voir le complément ci-dessous | à établir | à donner |

## 4. Ce que le fleuve apporte de nouveau
- **Marée et courant fluviaux** : rien dans le socle (point 3). Sans eux, un essai en Seine se ferait sur une marée de Honfleur à plat et sans courant. C'est un chantier du socle (`outils/monde_socle/`, `maree/`), hors de cette session. **Question à ETDEL.**
- **Niveau moyen et pleine mer variables** le long du fleuve : la fiche n'en porte qu'un (`pm95`, `nm_ign69`) ; par tronçon l'écart reste petit, avec une marche à chaque limite. Le zéro des cartes serait uniforme (complément) : à confirmer sur la 7419.
- **Digues submersibles** : `SLCONS` cotées au LiDAR HD (quantile 90 %, § 7.6.3) ; elles seront sous la PM du coefficient 95, donc listées à ETDEL comme le veut la règle ; `WATLEV` « couvre et découvre » à poser. Dans le MNT, à leur crête (question ouverte 11) : la physique voit alors le peu d'eau au-dessus à pleine mer.
- **Rives en enrochement sur des dizaines de kilomètres** : trait au pied de l'enrochement (consigne du 13/11/2026), emprise d'OSM, reprise sur la BD ORTHO à 20 cm là où OSM se trompe.
- **Chenal dragué étroit, fonds mobiles** : sous l'eau le SHOM prime (§ 7.4.2). Litto3D ne va que jusqu'à 17,5 km et ne voit rien sous 1,5 m sous le ZH : en amont la carte est seule. Si le niveau fin du service ne sert pas le fleuve, le relevé se fait au niveau au-dessus (`secours`) ou sur une autre source : **à décider après vérification**.
- **Ponts fixes** (Normandie, Tancarville, Brotonne) : `BRIDGE_A` avec `VERCLR`, que l'exporteur exige pour un pont fixe ; aucune source du disque ne la donne ; elle se lit sur la carte ou vient du port, avec sa référence. Tablier coté au LiDAR HD ; trois modèles remarquables à faire pour la banque. Le contrôle du tirant d'air par le moteur n'existe pas.
- **Balisage en file** : 380 objets et plus, feux de rive par dizaines ; règle des 20 m du support (§ 7.6.3) à éprouver sur des berges ; `navigation` attend un alignement ou un feu directionnel par fiche : à voir tronçon par tronçon.
- **Bacs** (Quillebeuf, plus haut Heurteauville) : lignes de bac, absentes de l'extrait OSM.
- **Appontements sur pieux** de Port-Jérôme et de Radicatel : 12 `pier` d'OSM de 0 à 33 km ; noms, longueurs et postes absents du SHOM : relevé sur la BD ORTHO, noms sur le plan du SHOM (§ 7.4.1).
- **Squelette** : il lit les plans d'eau en relation seulement « si toutes les voies sont dans l'extrait » ; la Seine est une relation qui sort de l'extrait : à éprouver à l'étape 3.

## 5. Plan des douze étapes (par tronçon)

| Étape | Outil | Nouveau pour le fleuve | Effort | Sans toucher aux outils ? |
| --- | --- | --- | --- | --- |
| 1, fiche | `config/zones/<tronçon>.toml` | contour en ruban, fermetures de rive à rive, zéro du tronçon | faible | oui |
| 2, sources | `telecharger_lidar`, BD ORTHO, vues du SHOM | 150 vues et plus par emprise | moyen | oui |
| 3, squelette | `squelette` | rives, digues submersibles, épis ; relation de la Seine | moyen à fort | à éprouver |
| 4, fonds | `releve_carte`, `fonds` | chenal sur 15 km, zéro du fleuve | **fort** | dépend de la carte et du zéro |
| 5, maquette | `generer`, `donnees_moteur` | marée et courant du fleuve absents | moyen | oui, mais sans courant |
| 6, navigation | `navigation` | balisage en file, bacs | fort | à éprouver |
| 7, terre | `terre`, `bati` | ponts fixes et `VERCLR`, raffinerie | fort | à éprouver |
| 8 à 12 | outils du pilote | modèles des ponts (banque), berges | moyen | oui |

Les étapes 1 à 3 peuvent se faire tout de suite sur T1, avec des fichiers nouveaux seulement. L'étape 4 attend la carte et la décision sur le zéro ; un essai qui ait un sens attend la marée du fleuve.

## Complément : sources manquantes (recherche d'un sous-agent sur le web, 15/11/2026 ; non revérifiée par moi, sauf mention)
- **PK du port** (avis de HAROPA) : Honfleur 355,8 ; pont de Tancarville 338,2 ; bac de Quillebeuf 331,7 ; coffre de Caudebec 309,5. Rapprochés de mes abscisses (vérifié) : **PK ≈ 356,4 − abscisse**, à 0,6 km près. Fin A ≈ PK 323, B ≈ PK 307,5, C ≈ PK 300 ; tête des digues ≈ PK 366,5.
- **Carte du fleuve** : une seule, la **7419 « La Seine – Du Havre à Rouen », au 1:60 100** (édition du 30/09/2026). Grandes échelles seulement en aval : 6683 au 1:15 000 jusqu'à 0,215° E, 7420 au 1:17 500 jusqu'à 0,25° E (Honfleur, abscisse 1,7 km). **En amont de Honfleur il n'y a donc pas de plan à relever à 1 m** : le chenal de 120 m y fait 2 mm ; les 150 à 300 vues du point 3 tombent à quelques dizaines, au niveau qui montre la 7419. Le pont de Normandie (3,4 km) n'est qu'au 1:60 100. Le service d'Esri France exige un jeton pour ses métadonnées : ce qu'il sert se verra dans le navigateur.
- **Fonds** : aucun MNT bathymétrique ouvert en amont de Honfleur. Levés de HAROPA non diffusés. LiDAR 2022 du GIP Seine-Aval (Vernon à la mer, ortho du lit à basse mer) sur formulaire, licence non dite : demande à faire par ETDEL. Chenal : largeur « n'excède pas 120 m en certains endroits », tirant d'eau admis 11,70 m à la montée et 11,30 m à la descente (valeurs « théoriques »), cotes garanties par section non publiées.
- **Zéro** : les cotes du port et les marégraphes sont en cote marine du Havre (CMH = IGN69 + 4,378 m), ce qui concorde avec le ZH de Honfleur des RAM (−4,379 m IGN69, vérifié sur le disque). Aucune table d'un zéro qui monterait par section n'a été trouvée.
- **Marée** : Hub'Eau Hydrométrie (Licence Ouverte) sert onze marégraphes de HAROPA, hauteur au pas de 5 min : Honfleur, Fatouville, Tancarville, Saint-Léonard, Aizier, Vatteville, Caudebec, Heurteauville, Le Mesnil-sous-Jumièges, Duclair… **Un mois d'historique seulement** : une série ne se constitue qu'en l'enregistrant chaque mois. Référence des hauteurs non dite (CMH probable).
- **Courant** : modèle CurviSeine/ARES de l'Ifremer (MARS3D) : niveaux et courants à la demi-heure, de −2° à 1° E, 1990 à 2018, **CC-BY-NC-SA** (usage non commercial), taille non dite. Seule source ouverte trouvée pour le courant du fleuve. Aucune vitesse type par secteur trouvée.
- **Ponts** : aucune source officielle de la hauteur libre avec sa référence. Chiffres de seconde main (Structurae : 52 m, 50,85 m, 50 m), **non retenus** : à lire sur la 7419 ou à demander au port.
- **Digues** : aucune cote d'arase publiée ; à mesurer au LiDAR HD.
- **LiDAR HD** : diffusé sur toute la zone, vols de mai 2023 à avril 2025.
- **Port-Jérôme** : 6 ou 7 postes selon la page (appontements P1, P3, P30, poste PJ2M relevés) ; **Radicatel** : quai de 420 m, extension de 240 à 250 m à −10,60 ou −11,10 m CMH. Longueurs des postes non trouvées.

Téléchargements que cela ouvre, tous à l'accord d'ETDEL :

| Source | Adresse | Licence | Taille | Quand |
| --- | --- | --- | --- | --- |
| Hub'Eau, hauteurs des marégraphes de HAROPA | hubeau.eaufrance.fr, `observations_tr` | Licence Ouverte | quelques Mo par mois (`# ESTIME`) | **dès maintenant**, puis chaque mois : l'historique se perd |
| CurviSeine/ARES, partie `hydro` d'une année | data-dataref.ifremer.fr | CC-BY-NC-SA 4.0 | inconnue | avec le chantier de la marée du fleuve |
| LiDAR 2022 du GIP Seine-Aval | formulaire du GIP | non dite | inconnue | demande d'ETDEL |
| Carte 7419 en GeoTIFF | diffusion.shom.fr | payante | — | achat à décider par ETDEL ; sinon vues du navigateur |

## Questions à ETDEL
1. **Fin amont** : A, B ou C ? (Pas de défaut : c'est la boucle qu'il entend.)
2. **Départ aval** : 1, à la tête des digues, contre Port 2000 ? Défaut : oui.
3. **Tronçons** T1 à T3 (ou T5), d'aval en amont, T1 d'abord ? Défaut : oui.
4. **Honfleur** hors de la zone, limite à l'entrée de son avant-port ? Défaut : oui.
5. **Téléchargements** : BD ORTHO à 20 cm du premier tronçon, bacs par Overpass, et ce que le complément ci-dessous propose ? Le LiDAR HD part sur accord permanent.
6. **Marée et courant du fleuve** : à ouvrir comme chantier du socle, par quelle voie ? Pistes : marégraphes de HAROPA (Hub'Eau) pour la hauteur, CurviSeine pour le courant.
7. **Fonds en amont de Honfleur** : la carte n'y est qu'au 1:60 100. Cotes du chenal données par ETDEL (elles priment, § 7.4.1), ou carte seule ?
8. **Enregistrer dès maintenant les marégraphes de HAROPA** (Hub'Eau) ? Défaut : oui, l'historique ne dure qu'un mois.

## Décisions d'ETDEL (15/11/2026)
1. **Emprise B** : jusqu'à l'amont du pont de Brotonne (48,9 km, PK 307,5 environ) ; Port-Jérôme dedans.
2. **Départ aval** à la tête des digues, x = 603 300, contre Port 2000.
3. **Tronçons** T1 à T4, zones à part, d'aval en amont, T1 (estuaire) d'abord.
4. **Honfleur hors de la zone**, limite à l'entrée de son avant-port.
5. **Téléchargements accordés** : BD ORTHO à 20 cm du premier tronçon, lignes de bac par Overpass. Ceux du complément (Hub'Eau, CurviSeine) n'ont pas encore son accord.
6. **Marée et courant du fleuve** : oui, chantier du socle à ouvrir ; la voie est laissée à la session (« fais au mieux »). Voie retenue, à instruire par ce chantier : hauteurs d'après les marégraphes de HAROPA (Hub'Eau), courant d'après CurviSeine, contrôle sur Honfleur et Fatouville (REFMAR). Ce chantier touche `outils/monde_socle/` et `maree/`, hors de cette session : à ouvrir dans sa propre copie de travail.
7. **Procédé** : comme à Port 2000, agents en Opus 5.5 à effort élevé, relecture par la session en Fable 5.2.

Suite lancée : étapes 1 et 2 du tronçon de l'estuaire, tâche `.claude/taches/monde_seine_estuaire_fiche_sources.md`.

Tronçon de l'estuaire, décisions d'ETDEL du 15/11/2026 après la vue du contour : contour validé, la limite reculée derrière le bâti de la rive entre les sommets 27 et 30 (quai en Seine de Honfleur) ; niveaux du site « Le Havre » ; ajout des deux lignes de `outils/monde_socle/telecharger.py` pour la BD ORTHO à 20 cm (lu dans son « sinon ok », dit à lui). Suite lancée : `.claude/taches/monde_seine_estuaire_squelette.md`.

**Gel 1 de l'estuaire validé par ETDEL le 15/11/2026** : commit `49aa222` sur `chantier/seine`, repère `seine_estuaire-gel-1` ; `outils/monde_s57/squelette.py` modifié sur sa décision (digues en ligne), détail dans `monde_seine_estuaire_digues.md`. Non poussé.

**Arrêt du 15/11/2026 au soir, sur ordre d'ETDEL (« on se stoppe dès qu'on peut, au plus vite »).** L'agent de l'étape 4 (tâche `.claude/taches/monde_seine_estuaire_fonds.md`) est arrêté en cours de route, ainsi que le `releve_carte seine_estuaire` qu'il avait laissé tourner (lancé à 19 h 51, tué en plein travail). Son dernier mot : le relevé passait, il allait lancer `fonds`. État de `chantiers\seine`, **non commité, non relu, non validé** :
- `config/zones/seine_estuaire.toml` : 4 139 lignes ajoutées (`[fonds]`, `[fonds.carte]` avec vues, secteurs, retouches…) ;
- `maitres/seine_estuaire/maitre.gpkg` modifié (942 080 → 1 982 464 octets) : **peut-être laissé à moitié écrit par le processus tué**, à contrôler ou à refaire avant tout usage ; `mnt_maitre.tif` nouveau ;
- `sources/registre.csv` : deux lignes de plus (dossiers de vues du SHOM, à vérifier) ;
- `build/apercus/seine_estuaire/` : `fonds_*.png` et `releve_*.png` de 18 h 01 et 19 h 51 ;
- aucun compte rendu de l'agent : `monde_seine_estuaire_fonds.md` n'existe pas au journal ; ses essais sont dans `scratchpad\seine_estuaire\fonds\`.
Le dernier état sûr est le commit `49aa222` (repère `seine_estuaire-gel-1`). Pour reprendre : relire la fiche et les aperçus, contrôler le maître (ou le refaire par `releve_carte` puis `fonds`), puis mener la chaîne jusqu'à la cellule.

Reçu de la session de Port 2000 le 15/11/2026, à mettre dans les tâches des étapes 5 et 7 :
- étape 5, scénario d'essai : `[environnement]` avec `visibilite_milles = 50.0`, `nuages = 0.0`, `pluie = 0.0` (préférence d'ETDEL : ciel dégagé, visibilité maximale) ; cabine lancée avec `--navire propre` ; poste instructeur lancé à la main dans `chantiers\geo_monde` (serveur avec `--cle-fichier <chemin entier>`, puis l'instructeur de `monde_phileas` avec la même clé, ports 47300 et 47301) ;
- étape 7, bâti : un petit bâtiment de la BD TOPO sans hauteur prend au MNS celle d'une grue, d'un mât ou d'un arbre et sort en tour étroite ; la règle qui l'écarte s'écrit dans `outils/monde_s57/bati.py` sur `chantier/3D` : l'attendre ou la reprendre à la fusion.

Restent posées : la question 7 (fonds en amont de Honfleur, carte au 1:60 100) et l'accord pour les téléchargements du complément.

## À porter à la consigne (rien n'est écrit dans `docs/`)
- § 7.5.1 : la fenêtre de la base (0°30' E) ne contient pas Port-Jérôme.
- § 7.7 : les surfaces et harmoniques de marée sont extrapolées à terre et dans les fleuves ; elles n'y valent rien.
- § 7.8.1 : un fleuve se découpe en tronçons, chacun avec son zéro ; règle de la limite entre tronçons à écrire.

## Références
### Documents utilisés
- `.claude/taches/monde_seine.md`, `.claude/taches/monde_port_2000_preparation.md` et son journal, `.claude/taches/monde_base_baie_de_seine.md`.
- `docs/30_monde.md` : § 7.4.1, 7.4.2, 7.5.1, 7.6.3, 7.6.4, 7.7, 7.8.1, 7.13.3, feuille de route 0.32.0, questions ouvertes.
- `config/zones/port_2000.toml`, `config/zones/le_havre.toml` ; `outils/monde_s57/` (`squelette.py`, `fonds.py`, `bati.py`, `terre.py`, `exporteur.py`, `telecharger_lidar.py`) ; `outils/monde_socle/maree_ajuster.py` ; `maree/ZH.json`, `maree/VE.json`.
- Sources (`Monde/sources/`) : OSM (extrait de la baie de Seine, 02/11/2026) ; IGN, décor de la baie de Seine ; SHOM Balisage maritime, Épaves et obstructions, Informations portuaires, Litto3D, RAM 2025, atlas de courants 2D de la baie de Seine, REFMAR ; Copernicus Marine NWSHELF_ANALYSISFORECAST_PHY_004_013 ; cartes SHOM d'ETDEL (MBTiles 03 et 04).
- Complément (sous-agent) : grille des cartes du SHOM (WFS `CARTES_MARINES_GRILLE`) ; Hub'Eau Hydrométrie, référentiel des stations ; avis aux usagers de HAROPA Port de 2023 (PK) ; procès-verbal de la Grande Commission nautique de Rouen du 18/05/2011 (shom.fr) ; fiche Sextant de CurviSeine/ARES (Ifremer) ; pages LiDAR et LiDAR 2022 du GIP Seine-Aval ; métadonnées du LiDAR HD de l'IGN (WFS) ; dossier de concertation de l'extension du quai de Radicatel (HAROPA).
### Documents utiles
- Carte marine du SHOM 7419, « La Seine – Du Havre à Rouen » ; 6683 et 7420 pour l'aval ; NGA Pub 114 et 191.
- HAROPA Port (Rouen) : conditions d'accès, sondages du chenal, marégraphes, hauteur libre des ponts.
- GIP Seine-Aval : topo-bathymétrie et niveaux de l'estuaire.
