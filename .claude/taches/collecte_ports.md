<!-- ETDEL © 2026 — tâche : collecte d'informations et cartes du SHOM des prochains ports (17/12/2026) -->
# Collecte pour les prochains ports : informations et cartes du SHOM assemblées

Un chantier par secteur (voir « Lieux »). Rapport : `.claude/taches/journal/collecte_ports_<secteur>.md`.

## Demande d'ETDEL (17/12/2026)
« En prévision des chantiers à venir (nouveaux ports, etc.) tu pourras commencer la collecte d'informations et à faire les captures et les recoller ensemble des cartes SHOM depuis le site que je t'avais donné, à utiliser dans ton navigateur intégré. » Le même soir : « on pourra faire le champ éolien de Fécamp » (pour un futur navire de service aux éoliennes).

## Ce qui existe déjà (à lire avant tout)
- `docs/30_monde.md` : § 7.4 (sources, registre, § 7.4.2 la carte du SHOM prime sous l'eau et sur l'estran, § 7.4.3 ce qui n'est jamais versionné ni diffusé), § 7.8.1 étapes 1 et 2 (fiche, sources), § 7.5.2 (classement des ports).
- Le site : carte marine raster du SHOM servie par Esri France, `https://services.esrifrance.fr/arcgis/rest/services/SHOM/France_RasterMarine/MapServer`, visionneuse « ArcGIS JavaScript ». Consultation toujours autorisée par ETDEL (25/11/2026), sans jeton ni connexion ; les vues restent hors dépôt et ne sont jamais diffusées.
- L'outil d'assemblage : `Pytheas/monde_production/outils/monde_s57/carte_shom.py` (vues du navigateur décrites dans `sources/<dossier>/source.toml`, table `[[vues]]` : fichier, emprise affichée en Lambert-93, rectangle de la carte dans la capture ; sortie `carte.tif` en Lambert Manche). Voir comment les relevés précédents ont été faits (Antifer, Seine aval : journaux `monde_antifer_*`, `monde_seine_*`) et refaire de même.
- Les cartes SHOM en MBTiles d'ETDEL : `_SAUVEGARDE_SOURCES_SIMU\sources_monde\etdel\cartes_shom` (données d'ETDEL, jamais diffusées) ; `carte_mbtiles.py`.

## Lieux : tous les ports de commerce de la côte française du monde (ETDEL, 17/12/2026)
« On fait les ports navigables en commerce sur la côte française, on prépare le travail. » Emprise du monde : de Dunkerque à Ouessant (§ 7.1). La liste se tire d'une source, pas de mémoire : classement de la Pub 191 (`msi_nga_pub191` au registre) et cartes du SHOM ; elle est écrite en tête du rapport avec sa source, port par port, avant toute capture. Déjà faits, hors de cette tâche : Le Havre, Port 2000, Antifer, Honfleur et la Seine jusqu'à Port-Jérôme.

Quatre secteurs, un chantier et une sous-session chacun (`collecte_nord`, `collecte_caux`, `collecte_normandie`, `collecte_bretagne`), rapport `.claude/taches/journal/collecte_ports_<secteur>.md` :
- **nord** : de la frontière belge à la baie de Somme (Dunkerque, Calais, Boulogne-sur-Mer…) ;
- **caux** : de la baie de Somme au cap d'Antifer (Le Tréport, Dieppe, Fécamp…), plus le parc éolien en mer de Fécamp ;
- **normandie** : de l'Orne au Mont-Saint-Michel (Caen-Ouistreham, Cherbourg, Granville…) ;
- **bretagne** : de Saint-Malo à Ouessant et Brest, jusqu'au raz de Sein ;
- **bretagne_sud** (ETDEL, 17/12/2026 : « mets pour avoir Saint-Nazaire ») : du raz de Sein à l'estuaire de la Loire, Saint-Nazaire compris ; limite Sud provisoire 47°00′ N ; la Loire jusqu'à Nantes comprise (ETDEL, 17/12/2026 : « on prendra Nantes »).
Le monde `manche` livré s'arrête aujourd'hui vers 2,1° O et 48,9° N (Cherbourg) : ETDEL l'étend à l'Ouest jusqu'à Ouessant et au Sud jusqu'à Saint-Nazaire (17/12/2026). Chaque fiche dit si le port est dans le monde livré, dans l'emprise de la projection (§ 7.1 : jusqu'à 48°18′ N) ou au-delà.
Les noms entre parenthèses sont des repères, à confirmer à la source. Dans un secteur, les ports se traitent du plus important au moindre ; un port se finit avant d'ouvrir le suivant ; s'arrêter là où le temps s'arrête, l'état écrit. Rouen et la Seine en amont de Port-Jérôme : hors de la tâche, question posée à ETDEL.

## À faire, par lieu
1. **Fiche de collecte** (dans le rapport, une section par lieu, chaque valeur avec sa source) : cartes du SHOM qui le couvrent et leurs échelles ; classement à la Pub 191 ; amers remarquables et feux portés par la carte (nature, position lue, hauteur si elle est donnée) ; port de marée de référence et ses niveaux (RAM) ; ce que les sources ouvertes de la procédure donnent déjà sur place (LiDAR HD, Litto3D, MNT de façade, BD TOPO, OSM, Balisage maritime du SHOM, épaves) et ce qui manque ; pour le parc éolien : nombre et position des éoliennes, sous-station, balisage et zones réglementées, d'après des sources ouvertes citées. Rien n'est reconstitué de mémoire ; ce qui n'est pas trouvé est dit.
2. **Vues de la carte** prises dans le navigateur intégré, à l'échelle la plus fine que sert le service sur le lieu, emprise notée telle que la page la donne ; assemblées par `carte_shom.py` en `carte.tif`. Emprise : le port, ses approches et son chenal ; pour le parc, toute son emprise et la route depuis le port.
3. **Rangement** : captures et `carte.tif` dans le dossier des sources (`_SAUVEGARDE_SOURCES_SIMU\sources_monde\...`, comme les relevés précédents), une ligne par jeu au registre `Pytheas/monde_production/sources/registre.csv`. Jamais dans le dépôt, jamais dans `captures\` du dépôt.
4. **Contrôle** : chaque `carte.tif` ouverte et regardée (raccords entre vues, habillage de la page absent, recalage sur un point connu du monde `manche`, écart chiffré).

## Hors périmètre
Aucun maître créé ni modifié, aucun relevé de fonds, aucune fiche de zone, aucune chaîne du monde, rien de livré. Côte anglaise : le service ne la couvre pas à grande échelle ; le noter seulement.

## Règles
- Aucun compte, aucune connexion, aucun formulaire : une source qui en demande un est notée et laissée. Aucun téléchargement exécuté. Les téléchargements de données ouvertes sont permis s'ils sont rangés aux sources et inscrits au registre ; les lister d'abord et les lancer en un lot.
- Si le navigateur demande d'autoriser le site, c'est à ETDEL de répondre : le lui dire en une ligne et attendre.
- Seuls fichiers du dépôt touchés : le registre (lignes ajoutées en fin de fichier seulement, les quatre secteurs l'écrivent chacun sur sa branche) et le rapport du secteur. Commits sur la branche du chantier, identité `theptitprince` par variables d'environnement, sans mention de l'outil ; ni push ni fusion.
- Pas de calcul lourd ; pas de `pytest` à ports sans le signal de l'orchestrateur.
- L'ordinateur s'éteint à 23 h le 17/12 : tout commité avant 22 h 45, avec un « État pour une reprise » en tête du rapport (lieu en cours, vues faites, vues restantes).

## Références
Documents utilisés : `docs/30_monde.md` § 7.4, § 7.5.2, § 7.8.1 ; `Pytheas/monde_production/outils/monde_s57/carte_shom.py`, `carte_mbtiles.py`, `releve_carte.py` ; `Pytheas/monde_production/sources/registre.csv` ; journaux `monde_antifer_*` et `monde_seine_*` de `.claude/taches/journal/`.
Documents utiles : `docs/00_cadre.md` (principes 6 et 8) ; `docs/90_organisation.md` § 14 ; service RasterMarine d'Esri France (adresse ci-dessus).
