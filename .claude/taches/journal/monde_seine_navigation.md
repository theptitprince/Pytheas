<!-- ETDEL © 2026 — agent monde_s57 : étape 6 (navigation) de seine_estuaire, 20/11/2026, compte rendu -->
# Seine, estuaire : étape 6, navigation — gel 3 proposé, non validé (chantiers\seine, commits 218c926, 27dfef5, db27c0c ; raccords des fonds dans 13c9a42)
- **Fait.** J'ai lancé `navigation seine_estuaire --ecraser --repere 13c9a42`, puis `fonds`, puis deux passes de `derives`, `exporteur`, `apercu` et `releve_carte --cellule`. Tous les contrôles passent, et le squelette et les fonds sont inchangés face à 13c9a42. Journaux : `build/journaux/8_navigation.log`, `p9_*` et `p10_*`.
- **Au maître.** 13 bouées latérales et 1 cardinale ; 51 balises (12 latérales, 3 cardinales, 36 spéciales) ; 7 ducs-d'Albe ; 18 voyants ; 36 feux ; 1 signal de brume ; 1 réflecteur radar ; 3 épaves ; 20 obstructions ; 1 amer porteur de feu. Aucun alignement : le SHOM n'en donne aucun dans le patch.
- **Outil.** `navigation.py` est celui de `chantier/3D`, avec en plus l'option `--repere` : le gel 2 de la Seine n'a pas de repère.
- **SHOM face à OpenSeaMap.** 96 écarts de position, listés au journal de l'outil. 20 désaccords d'attributs, où le SHOM est retenu, sauf deux attributs absents au SHOM et pris à OpenSeaMap : le nom « Appontements granulat » et une couleur. La NGA Pub 114 ne liste aucun feu propre au patch.
- **Modèles de la bibliothèque d'ETDEL.** Seul le phare de Honfleur (« La Falaise des Fonds », modèle `feu_la_falaise_des_fonds`) porte des feux au SHOM. Il entre hors du patch avec son amer et ses 6 feux à secteurs (Dir Fl(3)WRG.12s, 15 m, 17/13 M). Son sommet, que le LiDAR HD ne voit pas, est estimé au foyer + 1 m, soit 19,04 m NM. Les autres ne portent pas de feu au SHOM ou sont hors des tuiles de la zone ; positions SHOM pour l'étape 7 :
  - phare de l'Hôpital : 613 273 / 465 009 ;
  - église Sainte-Catherine : 613 539 / 464 625 ;
  - vigie : 613 593 / 465 352 ;
  - tour de télécommunication : 613 899 / 463 815 ;
  - hors des tuiles : Harfleur, Fatouville, la Roque, Lillebonne.
- **Propositions `ecart` (62 objets marqués), choisies au plus près du SHOM :**
  - VALNMR 2 M pour les 14 feux de bouée, par analogie avec LH13 à LH16 (décision d'ETDEL à Port 2000) ;
  - hauteur ou portée de 7 feux fixes de balise, prises aux feux voisins de la même file ;
  - CATSPM 52 (but inconnu) pour les 36 balises spéciales ;
  - COLOUR 2 pour 12 pieux à lettres des digues, par analogie avec leur file ;
  - BCNSHP pour 3 balises de la jetée de Honfleur ;
  - 7 balises en eau à plus de 20 m de tout ouvrage, admises sans support (`[navigation.sans_support]`).
  Deux obstructions sont remontées au fond du MNT (SES-OBSTRN-0001 dans le chenal, SES-OBSTRN-0012).
- **À voir.** 4 ducs-d'Albe sans cote au LiDAR HD (appontements granulat et Honfleur). 49 marques sans modèle de la banque (perches et pieux). La cellule s'étend jusqu'au phare de Honfleur (M_COVR, CATCOV 2).
- **md5 (état final, mêmes octets aux passes 13 et 14).** XX5SESTU.000 02509406e505919569debb64f216a9b2 ; XX4SEAPP.000 7ff238b4ecbdb4bd6e9f27bc18863491 ; CATALOG.031 16dfb01c7a5064b49dccb56ef298b71a.
- **`--cellule`.** Aucun estran de la cellule hors du plan. Écart de la cellule à la carte (médiane / 95 %), isobathe par isobathe : 0 m 2,0 / 6,4 → 2,1 / 6,4 ; 2 m 1,9 / 5,5 → 1,9 / 5,5 ; 5 m 1,7 / 6,3 avant les raccords, 2,1 / 155,7 avec, 1,7 / 6,8 après la correction ; pas d'isobathe 10 m. Cause : le raccord creusait le fond de 2 à 5 m au-delà de 5 m le long des chenaux, et faisait ainsi une isobathe 5 m que la carte n'a pas, puisqu'elle va de 2 à 5 m jusqu'à la limite draguée. Correction (27dfef5) : au-delà de 10 m de la limite, une maille reste dans sa tranche de la carte ; en deçà, la pente monte jusqu'à 0,44 au lieu de 0,10. 986 mailles sont concernées, et c'est signalé. Les 79 points encore à plus de 20 m sont tous à moins de 4,5 m d'une limite draguée ; si l'on compte la limite comme l'isobathe 5 m de la carte : 95 % sous 6,7 m, maximum 11,4 m (vue `isobathe_5m_cellule_carte.png`). La règle des lanières de `derives.py` est retirée (db27c0c), devenue inutile. Le Havre et Port 2000, rejoués dans le scratchpad : fonds, dérivés et cellules aux mêmes octets qu'avec les outils d'avant la Seine (49aa222 : XX5LEHAV 0131a74a…, XX5P2000 f3f35c73…). Ni les uns ni les autres ne donnent les md5 de référence (a88b31d7…, 570197ba…) : cet écart existait déjà sur cette branche.
- **Vues** dans `captures/monde_seine/estuaire_gel_3/` ; les trois plus parlantes sont `navigation_honfleur.png` (balises et feux de la jetée), `navigation_entree.png` (tête des digues, bouées du chenal) et `navigation_pont.png` (amont du pont, balises de la rive Sud).
- **Questions, avec leur défaut.**
  1. Portées et hauteurs estimées : défaut, les garder jusqu'à la lecture du Livre des feux.
  2. Balises sans support : défaut, sur leur propre structure.
  3. Feux du phare de Honfleur hors du patch : défaut, admis.
  4. Marches de 0,5 à 1,3 m en bord de chenal, là où le fond extérieur est plus profond (la règle ne comble pas) : défaut, les garder et les lister.
- **Références.** Documents utilisés : la tâche du coordinateur ; `docs/30_monde.md` (§ 7.6.5, 7.8.1) ; `journal/monde_notables_seine.md` et `.csv` ; fiches `port_2000` et `seine_estuaire` ; SHOM Balisage maritime, Épaves et obstructions ; OpenSeaMap. Documents utiles : Livre des feux du SHOM, carte 7419.
