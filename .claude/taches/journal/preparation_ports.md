<!-- ETDEL © 2026 — journal : préparation des zones fines des seize ports de commerce (17/12/2026) -->
# Préparation des zones fines des seize ports de commerce (17/12/2026)

## État pour une reprise
- Seize dossiers `PREPARATION.md` écrits le 17/12/2026 au soir et dans la nuit, hors dépôt : `_SAUVEGARDE_SOURCES_SIMU\sources_monde\preparation\<port>\` (avec `documents\` ou `documents_port\` et, pour certains, un script d'emprise).
- Chaque dossier a ses six sections (emprise, postes, manœuvre, sources, fournitures d'ETDEL, difficultés et questions) ; Fécamp en a une septième pour son parc éolien. Rien n'a été écrit dans le dépôt, rien au registre, aucun téléchargement de données lancé (seuls de petits documents de port rangés).
- Huit ports sont dans le monde `manche` livré, en base seulement ; Granville, Saint-Malo et Roscoff sont dans l'emprise de la région sans base ; Brest déborde au Sud de 48°18′ N ; Concarneau, Lorient, l'estuaire de la Loire et Nantes sont au Sud de la région.
- 89 questions pour ETDEL (section 4), dont six où une cote de ses maquettes est contredite par une autre source (section 4.1).
- Téléchargements proposés : de l'ordre de 62 à 73 Go sans les options, dont 53 à 62 Go de Litto3D ; environ 37 Go sont des tailles mesurées au service, le reste est estimé (section 5).
- Préalable au Sud : extension de `region_manche.toml`, de la base et de la marée Copernicus (section 6) ; les deux dossiers de la Loire ne proposent pas la même limite Sud.
- Reste dû partout : les amers, repris le 18/12 sur message de l'orchestrateur depuis `releves_amers\<port>\` ; les listes de tuiles de niveau 15 (calcul de jour).

## 2. Tableau des seize ports
| Port | Monde | Emprise proposée (WGS84) | Postes de commerce relevés (source) | Manœuvre | État du dossier |
|---|---|---|---|---|---|
| Dunkerque | livré, en base (`base_opale`, `base_flandre`) | 50°59,0′–51°05,5′ N, 1°56′–2°25′ E | 43 postes ou quais (Pub 191 § 6.22, A675 n° 1) + 4 écluses et l'écluse des Dunes | Port Ouest à marée ; Port Est à flot derrière quatre écluses ; canal des Dunes | complet ; reste le tableau des postes de la Pub 191 (colonnes décalées) et la liste des paquets Litto3D |
| Calais | livré, en base (`base_opale`) | niveau 13 : 50,931–51,014° N, 1,714–1,934° E | 22 (Pub 191 § 6.17, site du port) | port à marée ; bassin Carnot derrière écluse ; fort courant traversier | complet pour la lecture ; restent les nota de la 7258, vues à l'Ouest de 616 500 L93, règlement d'exploitation scanné non lu, RPP introuvable |
| Boulogne-sur-Mer | livré, en base (`base_opale` et `base_opale_sud`) | 50,700–50,775° N, 1,430–1,630° E | non compté (quai de l'Europe, poste vracs, Hub-Port, terminal rouliers à trois postes, bassin Loubet ; Pub 191, carte 7247, maquette) | port à marée ; bassin Loubet à flot derrière écluse ; digues submersibles ; courant 4,8 nd | complet ; RPP non en ligne, nota 7247 non lus, longueurs à mesurer |
| Dieppe | livré, en base (`base_dieppe`) | 49,900–49,975° N, 0,995–1,115° E | 8 quais, 8 fiches de postes (régie, livret 2024) | port à marée ; bassins à flot par pertuis sans sas ; pont tournant Colbert | complet ; notas 2 et 3 de la 7317 non lus ; liste des tuiles à recalculer |
| Fécamp (+ parc éolien) | livré, en base (`base_fecamp`) ; parc en base sans éoliennes | port 49,757–49,774° N, 0,317–0,388° E ; parc + 500 m 49,838–49,963° N, 0,160–0,306° E | 5 (ShipNext, Charte SMPSM ; à confirmer) | port d'échouage pour l'accès ; bassins à flot à porte ; barre ; chenal de 70 m | complet pour les sources ouvertes ; RPP introuvable, étude BEI non lue, décision DIRM 2025-76-0006 en 404 |
| Le Tréport | livré, en base (`base_dieppe`, `base_mers`, `base_baie_somme`) | anneau de 13 : 50,036–50,092° N, 1,318–1,450° E | quais Nord et Sud sans longueur (plan du SHOM) | chenal et avant-port qui assèchent ; port de commerce à flot entre deux portes ; canal maritime | complet ; longueurs de quai, RPP, règlement de pilotage, remorquage non trouvés |
| Caen-Ouistreham | livré, en base (`base_caen`, `base`, `base_bessin`) | 49,175–49,360° N, 0,375–0,215° W | 21 (règlement d'exploitation du 24/06/2026) | deux écluses, canal de 7,5 milles à niveau tenu, trois ponts mobiles | complet sauf positions des postes et tuiles de 15 ; arrêtés de remorquage et lamanage non trouvés |
| Cherbourg | livré, en base (`base_cherbourg`) | A : 49°36,9′–49°42,3′ N, 1°44,1′–1°32,5′ W (B jusqu'à 49°45,0′ N) | 10 (Pub 191 § 4.33) + 5 au Homet et le bassin du Commerce à part | eau profonde, sans écluse (sauf bassin du Commerce) ; port militaire au milieu | complet pour la lecture ; postes du plan à rattacher, RPP scanné à lire |
| Granville | hors du monde livré, dans la région | niveau 13 : 48,807–48,865° N, 1,714–1,538° W | 5 numérotés (2 à 6) + poste 1 (RPP 2026) | marnage de 13 m ; avant-port qui assèche ; bassin à flot à porte | complet ; longueurs poste par poste non trouvées, numéro de carte inconnu |
| Saint-Malo | hors du monde livré, dans la région, sans base | niveau 13 : 48,604–48,720° N, 2,153–1,978° W | 49 positions `shom_ports` sans longueur (BDML 2021) | bassins à flot derrière l'écluse du Naye ; PMVE 12,2 m ; travaux au Naye | complet ; règlements et étude hydrodynamique derrière un anti-robot |
| Roscoff-Bloscon | hors du monde livré, dans la région, sans base | niveau 13 : 48°42,5′–48°45,6′ N, 4°06,0′–3°55,8′ W | 5 (RPP du 20/02/2020) | port à marée en eau profonde, sans écluse ; chenal d'approche obligatoire au 22° | complet ; vues de carte à l'Ouest de x 300 700 LM dues |
| Brest | hors du monde ; bande au Sud de 48°18′ N | 48°16′–48°24′ N, 4°49′–4°25,5′ W | 25 lignes (Pub 143, BrestPort, DIOL) ; `shom_ports` en compte 45 avec la base navale | goulet non dragué, courant 4,7 nd ; Rade Abri partagée avec le port militaire | complet pour la lecture ; RPP, zones réglementées 2024, fenêtres, remorquage non obtenus |
| Concarneau | au Sud de la région (47 km) | 47°48,2′–47°53,6′ N, 3°58,5′–3°53,0′ W | 0 officiel ; 6 quais lus sur la carte ; 8 d'un agrégateur non daté | port à marée sans écluse ; passage de Lanriec dragué à 3 m | lacunaire : règlement et plan derrière un anti-robot ; dalles Litto3D à lister |
| Lorient | au Sud de la région (59 km) | 47,636–47,760° N, 3,462–3,312° W | 14 au tableau de la Pub 143 (3 de commerce positionnés par le SHOM) | port à marée ; goulet à 3,8 nd ; anomalie magnétique 15 à 20° | complet ; titres de site du tableau en désaccord avec la Région ; RPP non trouvé |
| Estuaire de la Loire | au Sud de la région (115 à 143 km) | polygone de 10 sommets, 46°59′–47°20,5′ N, 2°41′–2°01′ W | 29 de lieu établi + 3 non établis (Pub 143, plan du port 2020) | chenal dragué de 25 milles ; bassins à flot à écluses ; forme-écluse Joubert ; jusant jusqu'à 6 nd | complet ; RPP du 07/02/2019 non trouvé, remorqueurs non comptés |
| Nantes et la Loire | au Sud de la région (124 km) | x LM 448 200 à 481 600, environ 47°10,7′–47°19,3′ N, 2°01,0′–1°34,6′ W | 25 (S-WiNG) | fleuve à marée de 35 km, crème de vase, débit variable | complet sauf RPP 2019 scanné non lu et appariement du tableau p. 46 à confirmer |

## 3. Ce qui manque partout ou souvent
**Règlements particuliers de police introuvables ou non lus**
- Introuvables en ligne : Calais et Boulogne (RPP commun, arrêté des 19-20/12/2018), Fécamp (SMPSM), Le Tréport, Lorient, Brest, estuaire de la Loire (arrêté du 07/02/2019).
- Scannés, sans texte, non lus ou lus en partie : Cherbourg, Nantes (le même RPP 2019 que l'estuaire, téléchargé de S-WiNG), Calais (règlement d'exploitation de 34 pages). Lus en image : Dunkerque, Caen, Roscoff. Lu au texte : Dieppe, Granville (RPP 2026).

**Sites qui bloquent les robots (non contournés)**
- `bretagne.bzh` et `ports.bretagne.bzh` : Saint-Malo (règlements, étude hydrodynamique du Naye), Concarneau (règlement, plan, bilans), Brest (règlement des matières dangereuses), Lorient (fiches de la Région).
- `patrimoine.bzh` (certificat invalide) : Saint-Malo, Concarneau. Pour Concarneau, le dossier propose qu'ETDEL dépose les PDF lui-même (question 69).

**Notas et cartouches des cartes non lus**
- 7057 (Dunkerque), 7258 et son cartouche A (Calais), 7247 (Boulogne), 7317 notas 2 et 3 (Dieppe : point clé de la question 20), 7249 (Concarneau), nota 3 de la 7399 (Brest), nota de la « profondeur entretenue 4,7 m » (Nantes), nota 2 du bassin de Granville.
- Numéros ou échelles de cartes non établis : Granville, Roscoff, carte du fleuve à Nantes.

**Longueurs de quai et positions de postes**
- Sans longueur publiée : Boulogne (hors Pub 191), Le Tréport, Granville (postes 2 à 6), Saint-Malo, Concarneau ; positions absentes d'OSM à Caen ; S-WiNG laisse profondeur et position vides à Nantes. À mesurer sur la carte assemblée ou la BD ORTHO.
- Zones d'évitage non chiffrées : Dunkerque (Port Ouest), Boulogne, Dieppe, Fécamp, Le Tréport, Saint-Malo, Brest, Lorient.

**Remorquage** : nombre et puissance non trouvés à Calais, Boulogne, Dieppe, Fécamp, Le Tréport, Cherbourg, Brest, Lorient, estuaire, Nantes ; Granville et Roscoff : rien dans les sources.

**Tuiles à calculer** : « emprise seule » à Dunkerque, Boulogne, Caen, Cherbourg, Brest, Lorient (niveau 15), estuaire, Nantes ; listes déduites à la main ou par la formule, à recalculer par `pyramide` sur le contour du maître à Calais, Dieppe, Fécamp, Concarneau ; seuls Le Tréport, Saint-Malo, Roscoff et Granville donnent une liste calculée ou proposée comme applicable telle quelle.

**Vues de la carte du SHOM encore dues** (navigateur, pas des téléchargements) : Calais (Ouest de 616 500 L93), Dieppe (coin NO), Roscoff (Ouest de x 300 700 LM), Brest (bande 48°16′–48°19′ N, Moulin Blanc, Nord des bassins 1 à 3), Concarneau (bandes Ouest, Sud et Nord, la moitié du rectangle), Lorient (Larmor, Locmiquélic, Rohu), Saint-Malo (Ouest de 318 734 L93, facultatif), Nantes (fleuve au niveau 9 de Donges au Pellerin).

**Vues de la Bretagne sur des branches** : les jeux `shom_raster_marine_*` de Saint-Malo, Roscoff, Brest, Cherbourg, Granville et du Sud sont au registre des branches `collecte_*`, pas encore dans `main`.

**Outils absents ce soir-là** (lecture de PDF en image, SQLite) : MBTiles d'ETDEL non ouvertes partout ; étude BEI de Fécamp, page 46 de la Pub 143 (Nantes), page des postes de Lorient non vues en image.

## 4. Questions pour ETDEL
### 4.1 Cotes de ses maquettes contredites par une autre source (à lire en premier)
| Port | Valeur d'ETDEL (maquette) | Autre source | Écart | Défaut proposé par le dossier |
|---|---|---|---|---|
| Dieppe, bassins de Paris et du Canada | fond −12,45 m IGN69, « 8 m sous le ZH » (pied de porte au même niveau) | souilles de la régie 0,00 à −2,00 m CM, soit −4,45 à −6,45 m IGN69, confirmées par les tables de tirant d'eau et l'Avis aux capitaines de juin 2024 ; radier du pertuis −2,60 m CM (−7,05 m IGN69) | environ 7 m | sa cote gardée jusqu'à sa réponse ; si la carte 7317 montre que les « 8 m » sont pris sous le plan d'eau, souilles de la régie (q. 20) |
| Dieppe, avant-port | postes à 6 m (carte 2025) | régie : souilles −7,00 m (Lalitte) et −7,50 m (Avenir) | 1 à 1,5 m | sa cote, écart signalé (q. 24) |
| Granville, bassin à flot | fond −4,95 m IGN69 = 1,67 m au-dessus du ZH, **déduit** (Findaport + 1 m), non mesuré ; plan d'eau +3,55 m | Pub 191 : fond à quai vers 5,2 à 5,9 m au-dessus du ZH ; carte : 4,7 à 5,5 m dans le bassin | 3,5 à 4 m | sondes de la carte, la maquette pour les murs, arases et portes ; plan d'eau +3,55 m `# ESTIME` (q. 46) ; portes : maquette PM ± 1 h 30 (RPP 2016), RPP 2026 PM ± 1 h 45, retenu |
| Boulogne, poste roulier du Hub-Port | 7 m (non distingué de la darse) | carte 7247 : 9,0 m | 2 m | 9,0 m d'après la carte, maquette inchangée pour le reste (q. 18) |
| Le Tréport, port de commerce et chenal | 4,5 m et 1,5 m sous le ZH (−9,03 et −6,03 m IGN69) | dossier de dragage 2025 : cotes d'objectif 0,5 et 0,8 m CM, sans signe, plutôt au-dessus du ZH ; Pub 191 : l'approche assèche de 2 m ; seuil de porte à +2 m CM (Pub 191, SeaRates), absent de la maquette | environ 5 m et 2,3 m si les cotes sont au-dessus du ZH | sa cote, écart au journal des écarts (q. 35) ; seuil à +2,0 m CM = −2,53 m IGN69 (q. 33) |
| Caen-Ouistreham, bief et fond | bief +3,65 m IGN69 (LiDAR) ; fond −5,85 m IGN69 | règlement d'exploitation 2026 : 7,80 m CM = +3,72 m IGN69 ; carte et Pub 191 : fond −6,08 m IGN69 | 7 cm ; 23 cm | bief : **7,80 m CM, pas sa cote** (q. 36) ; fond : sa cote, écart noté (q. 37) |

Écarts de même nature, moindres ou déjà tranchés par la règle : Calais, bassin Henri-Ravisse à 9,0 m partout dans la maquette contre quai dragué à −12 m (CPDP 2009) et 12,5 m (Pub 191) (q. 8) ; Dunkerque, fonds « estimé » de la maquette (Freycinet 10,0 m, darse 6 12,0 m) et avant-port Ouest à fond unique de 15 m (q. 6), niveau des bassins « 5,30 m CM » sans référence dite (q. 4) ; Cherbourg, fonds de la maquette faits sans carte (EMODnet, estimés) : « à ne pas reprendre » ; digues de l'Est, du Homet, des Flamands restituées à +5,55 m (médiane, non mesurée) (q. 45) ; Fécamp, avant-port à 1,5 m sous le ZH (maquette) contre 3 m entretenus pour les CTV (Maritime Journal 2020), à trancher sur la carte.

### 4.2 Toutes les questions, par port (défaut entre parenthèses)
**Dunkerque**
1. Bords Ouest DKA ou Dyck, Est 2°25′ E ou E12 et Zuydcoote ? (DKA et 2°25′ E ; Dyck, E12 et Zuydcoote en base.)
2. Écluses : sas navigables ou bassins à niveau fixe ? (Sas CdG, Watier et Trystram navigables ; Mardyck et écluse des Dunes en décor.)
3. Port d'échouage, plaisance, canal des Dunes, canaux intérieurs ? (Décor.)
4. Niveau des bassins du Port Est, « 5,30 m » sans référence ? (5,30 m au-dessus du ZH, 2,61 m IGN69, à confirmer.)
5. Un maître ou deux ? (Deux jointifs, limite vers 2°14′ E.)
6. Fonds « estimé » de la maquette ? (Fonds de la 7057, maquette en contrôle ; sa cote de dragage prime s'il la connaît.)

**Calais**
7. Maquette v6.1 comme source des cotes ? (Fonds « documentés » = cote d'ETDEL ; ouvrages en contrôle, LiDAR HD faisant foi ; fonds « estimés » écartés.)
8. Quai en eau profonde du bassin Henri-Ravisse ? (Souille au pied du quai Nord à la cote de la carte, sinon −12 m de la CPDP ; reste du bassin à 9,0 m.)
9. Bord Sud sur le canal de Saint-Omer ? (Traversée admise.)
10. Tuiles de 15 toutes à terre ? (Gardées au 15 si l'urbanisme visible les porte, sinon au 13.)
11. Ancien terminal d'aéroglisseurs et digue TAAF ? (Base seulement.)
12. Bassin Carnot à régime propre ? (Commerce, simulé ; d'ici aux plans d'eau, portes fermées.)

**Boulogne-sur-Mer**
13. Limite Nord jusqu'à la bouée Bassure de Baas ? (Non, 50,775° N.)
14. Bassin Napoléon ? (Décor.)
15. Maquette v1.2 pour les quais, digues et portes ? (Oui ; fonds de la carte 7247.)
16. Écarts Pub 191 / carte (chenal, Loubet, quai de l'Europe) ? (Carte 7247 pour les fonds ; longueurs mesurées sur la carte.)
17. Litto3D, environ 9 Go ? (Les 5 blocs ; 0600_7080 seulement si la q. 13 est oui.)
18. Poste roulier du Hub-Port, 7 m ou 9 m ? (9,0 m d'après la carte.)

**Dieppe**
19. Emprise jusqu'à DI ou jusqu'au pilote vers 49,95° N ? (Jusqu'à DI, 11/1029/694 monté au 11.)
20. Fonds des bassins à flot (voir 4.1) ? (Sa cote tant qu'il n'a pas répondu ; souilles de la régie si la carte montre une autre référence.)
21. Régime du bassin à flot ? (« Écluse » : marée portes ouvertes, tenu au niveau atteint à PM + 1 h ; +2,75 m du LiDAR en contrôle.)
22. Pont Colbert ? (Ouvert pour le navire joué, heure prise dans un créneau ; pont mobile à la feuille de route.)
23. Navire maximal des essais ? (Celui de la régie : 160 × 24 m, 9,00 m, accostage cap au Nord au-delà de 140 m.)
24. Avant-port, souilles de la régie ou 6 m ? (Sa cote, écart signalé.)

**Fécamp et parc**
25. Parc : + 500 m ou bande de 2 M ? (+ 500 m, 24 tuiles de 13.)
26. Éoliennes au 15 ? (Non ; fondation en objet de contact sur le 13.)
27. Route du port au parc en base ? (Oui.)
28. Bassin Bérigny en décor ? (Oui.)
29. Porte du Freycinet : PM − 2 h 30 à PM + 0 h 45 ou PM − 2 h à PM ? (EIB, à confirmer.)
30. Avant-port navigable pour le navire de service, par dérogation ? (Oui, entre le chenal et les pontons de la base ; le reste en décor.)

**Le Tréport**
31. Poste de commerce sur le canal maritime ? (Non, décor derrière la porte Est.)
32. Canal jusqu'à Eu au 13 ou au 15 ? (Au 13, comme Tancarville ; 6 tuiles de 15 et 5 de 13.)
33. Seuil de la porte du port de commerce ? (+2,0 m CM, −2,53 m IGN69.)
34. Zone d'attente à 3 milles NW ? (Base.)
35. Fonds du port de commerce et du chenal (voir 4.1) ? (Cote de la maquette, écart au journal.)

**Caen-Ouistreham**
36. Niveau du bief ? (7,80 m CM = +3,72 m IGN69 ; relèvement à 8,00 m non joué.)
37. Fond du canal et des bassins ? (Sa cote, −5,85 m IGN69.)
38. Emprise au Nord ? (49,36° N, sans le chenal d'approche contrôlé ni la zone d'attente des pétroliers.)
39. Ponts mobiles ? (Ouverts en permanence ; Colombelles actuel, passe de 30 m.)
40. Écluses ? (Portes figurées, sas joué à niveau de la mer ou du canal selon les portes.)

**Cherbourg**
41. Bassin du Commerce, accessible à 110 m ? (Décor, réversible, barrière à la porte.)
42. Cinq postes au Sud de la digue du Homet ? (Décor avec le port militaire.)
43. Emprise A ou B ? (A.)
44. Poste pétrolier de Querqueville au 15 ? (Oui.)
45. Couronnements de digues de la maquette ? (Seulement ceux relevés au LiDAR : Querqueville +5,50, Centrale +5,95 m IGN69.)

**Granville**
46. Fond du bassin à flot (voir 4.1) ? (Sondes de la carte ; maquette pour murs, arases, portes ; plan d'eau +3,55 m `# ESTIME`.)
47. Approches jusqu'au Videcoq ? (Oui.)
48. Port de Hérel au 15 ? (Oui.)
49. Extension de la base ? (Bande côtière de Carteret à la baie du Mont-Saint-Michel, en lien avec Saint-Malo.)

**Saint-Malo**
50. Grande Porte, deux tuiles de 13 de plus ? (Oui.)
51. État du port : carte ou projet du Naye ? (La carte ; poste 1 tel que dessiné.)
52. Niveau tenu des bassins ? (Cote d'ETDEL, sinon `# ESTIME` d'après le LiDAR HD.)
53. Écluse du Naye : dimensions de la Pub 191 ? (Oui, 154 × 24 m, seuil 1,7 m, contrôlées sur le plan.)
54. Rance et barrage ? (Décor, sans effet sur le courant ; lâchers de l'usine notés.)
55. Anse des Bas-Sablons et Dinard ? (Décor.)

**Roscoff-Bloscon**
56. Base de la Bretagne d'abord ? (Oui, Roscoff après l'extension de la base vers l'Ouest.)
57. Chenal d'approche obligatoire ? (Coupé à 48°45,6′ N ; sinon prolongé à 48°52′ N.)
58. Ferry 215 m au-delà des 150 m publiés ? (Port construit tel que décrit ; l'essai est à sa décision.)
59. Litto3D ? (Deux blocs, 679 Mo ; les six autres sur demande.)

**Brest**
60. Bord Sud ? (48°16′ N, région étendue au Sud.)
61. Bord Ouest ? (4°49′ W ; chenal du Four et Iroise en base.)
62. Goulet et Avant Goulet ? (Au 13 en entier ; Petit et Grand Leac'h, Toulinguet en base.)
63. Bassins 1 à 4 ? (Bassin 3 de commerce ; 1, 2 et 4 en décor, à revoir sur le plan.)
64. Port militaire, Château, Moulin Blanc, Sud de la rade ? (Décor, barrière invisible.)
65. Formes de radoub ? (Décor, porte fermée.)
66. Elorn et Aulne ? (Décor, hors du rectangle.)

**Concarneau**
67. Rectangle suffisant ? (Oui ; chenaux obligatoires et embarquements des plus de 6 000 UMS en base.)
68. Vues de la carte au niveau 9 sur les bandes, au 8 jusqu'aux Glénan ? (Oui, par la session du secteur.)
69. Règlement ou plan du port fournis par ETDEL ? (Postes tirés de la carte, l'agrégateur en repère.)

**Lorient**
70. Le Rohu dans la zone fine ? (Oui, au 15.)
71. Kéroman ? (Grand Bassin de commerce au 15, le reste en décor.)
72. Port-Tudy et côte Nord de Groix ? (Au 13, en décor.)
73. Litto3D, environ 9 Go ? (Oui, les 9 blocs.)
74. Anomalie magnétique de la passe ? (Ignorée, notée à la fiche.)

**Estuaire de la Loire**
75. Jonction avec Nantes à 2°01,0′ W ? (Convenue entre sessions, à valider.)
76. Chenal du Nord ? (Hors zone sauf son raccord à la passe des Charpentiers.)
77. Bords qui coupent la côte (P6 à P10) ? (Gardés s'ils ne tombent sur aucune digue, sinon déplacés en pleine eau.)
78. Extension de la région au Sud ? (46°55′ N, Ouest inchangé.)
79. Forme-écluse Joubert ? (Navigable comme écluse ; formes A, B, C en décor.)
80. Porte amont de Joubert en travaux ? (État normal, sans pont provisoire.)
81. Ordre interne ? (Un maître ou des maîtres jointifs Saint-Nazaire, Montoir, Donges.)
82. Parc éolien du Banc de Guérande ? (Obstacles et amers d'après le SHOM s'ils y sont, sinon hors zone.)
83. Débit de la Loire ? (Scénarios Copernicus tels quels, limite dite.)

**Nantes et la Loire**
84. Extension de la région jusqu'à 47°10′ N ? (Oui, une seule extension pour la Loire, Lorient et Concarneau.)
85. Limite aval à x 448 200 ? (Oui.)
86. Limite amont à x 481 600 ? (Oui ; Aiguillon et quais du centre en décor.)
87. Régime du fleuve ? (Débit moyen à Montjean, `# ESTIME`.)
88. Profondeur du chenal ? (La carte, 4,7 m.)
89. Pont de Cheviré ? (Pont fixe, hauteur libre de la carte.)

Doublons et conflits : 75 et 85 sont la même question ; 78 et 84 se contredisent (section 6).

## 5. Liste unique des téléchargements à lancer
Rien n'est lancé. « M » = taille mesurée au service (en-tête HTTP ou page), « E » = estimée par le dossier.

| Jeu | Port | Référence donnée par le dossier | Taille | M/E |
|---|---|---|---|---|
| LiDAR HD MNT+MNS 1 m | Dunkerque | 50,99–51,08° N, 2,09–2,43° E | ≈ 1,9 Go | E |
| | Calais | extension à 50,950–50,990° N, 1,820–1,905° E | ≈ 100 Mo | E |
| | Boulogne | 50,700–50,760° N, 1,545–1,630° E | ≈ 320 Mo | E |
| | Dieppe | L93 E 560 300–564 400, N 6 979 900–6 984 300 | ≈ 145 Mo | E |
| | Fécamp | 0,35156–0,39551° E, 49,75288–49,77417° N (0,5 m) | 0,3 à 0,5 Go | E |
| | Le Tréport | 1,3623–1,3953° E, 50,0571–50,0712° N | ≈ 30 Mo | E |
| | Caen | L93 E 453 500–466 600, N 6 901 400–6 917 000 | 400 à 500 Mo | E |
| | Cherbourg | terres et digues de A, après le contour | ≈ 300 Mo | E |
| | Granville | L93 E 360 800–364 700, N 6 867 200–6 870 600 | ≈ 106 Mo | E |
| | Saint-Malo | 48,620–48,665° N, 2,075–1,995° O | ≈ 240 Mo | E |
| | Roscoff | terres du niveau 15, ≤ 72 fichiers | ≤ 72 Mo | E |
| | Brest | 48,365–48,395° N, 4,505–4,425° W | ≈ 150 Mo | E |
| | Concarneau | deux boîtes, 0,5 m (≈ 340 Mo à 1 m) | ≈ 1,35 Go | E |
| | Lorient | ≤ 116 dalles de 500 m par couche | ≤ 230 Mo | E |
| | Estuaire | ≈ 210 dalles par couche, rives | ≈ 420 Mo | E |
| | Nantes | couloir de 1,6 km, x 448 200–481 600 (couverture du 44 à vérifier) | ≈ 450 Mo | E |
| BD ORTHO 20 cm | Dunkerque 600 Mo ; Calais ≈ 30 dalles 13 Mo ; Boulogne ≈ 150 dalles 70 Mo ; Dieppe ≈ 113 dalles 41 Mo ; Fécamp 30 Mo ; Le Tréport ≈ 40 dalles 60 Mo ; Caen 150 à 250 Mo ; Cherbourg ≈ 225 dalles 80 Mo ; Granville non chiffré ; Saint-Malo ≈ 100 dalles 45 Mo ; Roscoff ≤ 56 dalles non chiffré ; Brest 50 Mo ; Concarneau 105 Mo ; Lorient ≈ 180 dalles 65 Mo ; estuaire ≈ 330 dalles 130 Mo ; Nantes 140 Mo | boîtes des LiDAR ci-dessus | ≈ 1,6 à 1,7 Go + 2 non chiffrés | E |
| BD TOPO V3 (WFS) | Dunkerque 110 ; Boulogne 70 ; Dieppe 50 à 75 ; Fécamp 50 ; Caen 50 à 100 ; Cherbourg 70 ; Saint-Malo 70 ; Brest 150 ; Concarneau 60 Mo ; Le Tréport, Granville, Roscoff : quelques Mo ; Lorient : quelques dizaines ; estuaire et Nantes non chiffrés | `data.geopf.fr/wfs/ows` | ≈ 0,7 à 0,8 Go | E |
| BD TOPO départementale (à défaut) | Roscoff D029 506 Mo ; estuaire et Nantes D044 610 Mo (taille du D044 lue par l'estuaire, non par Nantes) | `BDTOPO_3-5_TOUSTHEMES_GPKG_LAMB93_D0xx_2026-09-15.7z` | 1,1 Go | M |
| Litto3D NHDF | Dunkerque | paquets de la boîte L93 E 620–665 km, N 7 095–7 115 km, à lister au service | 3 à 8 Go | E |
| | Calais | 0615_7100, 0620_7100, 0610_7100 (option 0620_7105) | 3 à 4 Go | E |
| | Boulogne | 0595_7070, 0595_7075, 0600_7070, 0600_7075, 0590_7070 (option 0600_7080, 2,14 Go) | 9,1 Go (11,2) | M |
| | Dieppe | blocs couvrant L93 E 555 849–564 674, N 6 979 540–6 988 099, à lire au service | inconnue | — |
| | Fécamp | 0505_6965, 0510_6965, 0505_6970, 0510_6970 | 1 à 4 Go | E |
| | Le Tréport | 0580_7000, 0585_7000, 0575_7000, 0580_7005 (options 0575_6995, 0585_7005, 0580_6995) | 3,3 Go (6,9) | M |
| | Caen | 0460_6920, s'il existe | inconnue | — |
| | Cherbourg | 0355_6965, 0355_6970, 0360_6960, 0360_6965, 0365_6960, 0365_6965, 0370_6960, 0370_6965 | 5,2 Go | M |
| | Granville | 0360_6870, 0360_6875, 0355_6870, 0350_6870, 0365_6870 (options 0350_6875, 0355_6875 : 1,4 Go) | ≈ 8 Go | M |
| Litto3D Bretagne 2018-2021 | Saint-Malo | 16 blocs 0315 à 0330 × 6845 à 6860 (6 blocs du port seul : 3,7 Go) | 8,3 Go | M |
| | Lorient | 0215 à 0225 × 6750 à 6760, 9 blocs | ≈ 9 Go | E |
| Litto3D Finistère 2014 | Roscoff | 0185_6870, 0185_6875 (6 autres en option, 0,92 Go) | 679 Mo | M |
| | Brest | 25 dalles 0120_6830 à 0150_6835 | 2,85 Go | M |
| | Concarneau | dalles de 47,80–47,90° N, 3,87–3,98° W, à lire au service | inconnue | — |
| MNT côtier TANDEM (PBMA) | Dunkerque | prépaquet `MNT_COTIER_DETROIT_PAS-DE-CALAIS_TANDEM_PBMA` | quelques centaines de Mo au plus | E |
| MNT côtier port de Saint-Malo (PAPI, NM) | Saint-Malo | `MNT_COTIER_PORT_SAINT-MALO_PAPI_NM` (PBMA en option, 43,9 Mo) | 44,7 Mo | M |
| RGE ALTI 5 m | Saint-Malo 40 Mo ; Lorient ≈ 64 Mo ; Nantes 130 à 160 Mo ; Granville non chiffré | dalles de 10 km | ≈ 0,25 Go | E |
| | Estuaire | `RGEALTI_2-0_5M_ASC_LAMB93-IGN69_D044_2022-12-20.7z` | 313,6 Mo | M |
| Copernicus DEM GLO-30 | Caen N49 W001 (dizaines de Mo) ; Granville N48 W002 (20 à 40 Mo) ; Concarneau N47 W004 (≈ 11 Mo) ; Roscoff N48 W004 et W005 (facultatif, contrôle) | dalles COG | ≈ 0,1 à 0,15 Go | E |
| Copernicus NWSHELF (marée VE et ME) | Concarneau, Lorient, estuaire, Nantes | extraction vers le Sud par `maree_telecharger.py`, après extension de la région | non chiffrée | — |
| Atlas de courants 2D SHOM | Granville et Saint-Malo (même produit, Golfe normand-breton) ; Roscoff (Bretagne-Nord) ; estuaire (Gascogne) | prépaquets `ATLASCOURANTS2D_NETCDF_*` | 16,1 + 12,9 + 23,0 Mo | M |
| Courants de marée 3D Loire | estuaire, Nantes | `C3D_LOIRE.7z` | 60,9 Mo | M |
| OSM | estuaire et Nantes (même fichier) | Geofabrik `pays-de-la-loire-latest.osm.pbf` | 358 Mo | M |
| Overpass | Dunkerque, Le Tréport (< 5 Mo), Saint-Malo, Lorient (< 1 Mo), estuaire (≈ 30 Mo), Nantes | boîtes des dossiers | ≈ 40 Mo | E |
| EMODnet | Concarneau | WCS 47,75–47,95° N, 3,85–4,10° W | quelques Mo | E |
| Hub'Eau | Nantes | quatre marégraphes et débit de Montjean M530001010 | petits JSON | E |
| Documents de port | Brest, plan BrestPort (33 987 495 o) ; Caen, plan de l'arrêté 2025-005 (7,76 Mo) ; Saint-Malo, cinq PDF de `bretagne.bzh` (par une personne) ; Concarneau, règlement et plan (par ETDEL) | adresses aux dossiers | ≈ 42 Mo + non chiffrés | M |

**Totaux par jeu** (sans options) : Litto3D 53 à 62 Go (mesuré 37,4 Go : Boulogne, Le Tréport, Cherbourg, Granville, Saint-Malo, Roscoff, Brest ; estimé 16 à 25 Go : Dunkerque, Calais, Fécamp, Lorient ; inconnu : Dieppe, Caen, Concarneau) ; LiDAR HD 5,5 à 6,8 Go (E) ; BD ORTHO 1,6 à 1,7 Go (E) ; BD TOPO 0,7 à 0,8 Go par WFS (E), ou 1,1 Go de départements (M) ; autres jeux environ 1,5 Go (OSM, RGE ALTI, courants, MNT côtiers, Copernicus DEM, documents ; en partie mesurés). **Total général : environ 62 à 73 Go sans options**, dont environ 39 Go mesurés ; options environ 9 Go de plus (Litto3D : Boulogne 2,1, Le Tréport 3,6, Granville 1,4, Roscoff 0,9, Calais ≈ 1). La marée Copernicus du Sud n'est pas chiffrée.

**Doutes des dossiers à lever avant de lancer**
- Convention du nom des blocs Litto3D : coin Nord-Ouest pour Calais, Fécamp, Cherbourg, Granville et Lorient (Lorient : « à vérifier pour la Bretagne ») ; coin Sud-Ouest pour Brest (Finistère 2014) ; « non vérifiée » au Tréport (à confirmer sur un bloc rangé de la Seine) et à Saint-Malo (les deux conventions prises) ; inconnue à Dieppe. À vérifier sur un bloc déjà rangé avant tout lancement.
- Contenu des blocs non vu (port ou mer seule) : Boulogne ; Cherbourg 0360_6960 (13,9 Mo pour la Petite Rade) ; Roscoff.
- Couverture LiDAR HD du 44 non vérifiée (Nantes).
- Saint-Malo peut se réduire à 3,7 Go pour le port seul.

## 6. Ce que l'extension du monde demande
- **Base à produire d'abord** : Granville (niveau 11 côtier et 9 au large, tuiles 11/1014–1015/704–705), Saint-Malo (11/1011–1012/705–706, 9/252–253/176), Roscoff (11/1000–1001/705–706, 9/250/176), Brest (9/249/177), Concarneau (9/250/178, 11/1001/712–713), Lorient (11/1004–1005/713–714), estuaire (9/252/179, 252/180, 253/179), Nantes (sans fenêtre). Dans le monde livré, Dieppe demande en plus de monter 11/1029/694 du niveau 9 au 11 (q. 19).
- **Au Sud de 48°18′ N** : Brest (bande de 2′ pour Toulinguet et Camaret ; pilote à 370 m au Nord de la limite), Concarneau, Lorient, estuaire, Nantes. Il faut étendre `region_manche.toml`, l'extraction Copernicus NWSHELF (aucune grille au Sud de 48,3° N) et les sites RAM de `maree/ports.json` (le plus au Sud est Tinduff). Déformation du Lambert Manche : +0,40 m/km à Concarneau, +0,48 à Lorient, +0,80 à Saint-Nazaire, +0,85 à Nantes, +1,00 à 47°00′ N ; convergence jusqu'à −2° à Concarneau (rapport `bretagne_sud`). Aucune marée de fleuve à Nantes (`fleuves.json` à faire avec Hub'Eau).
- **Limite Sud** : décision d'ETDEL du 17/12/2026, provisoire à 47°00′ N (docs/90 § 15). L'estuaire propose 46°55′ N (S-N1 à 47°00,1′ N, zone jusqu'à 46°59′ N) ; Nantes propose 47°10′ N « pour la Loire, Lorient et Concarneau », ce qui laisserait S-N1 et l'approche de la Loire dehors. Le secteur Bretagne a travaillé sur 48°00′ N provisoire (raz de Sein).
- **Limite entre dossiers voisins** : estuaire et Nantes à x 448 200 (2°01,0′ W), convenue le 17/12 au soir ; Donges et Paimbœuf à l'estuaire, Nantes ayant retiré sa proposition x 446 100 ; postes du tableau de la Pub 143 répartis par la note `loire_estuaire_jonction.md` (16 laissés à Nantes, dont Cordemais).
- **Ports à plans d'eau propres** (`plans_eau.json`, § 7.6.6) : Dunkerque, Calais, Boulogne, Dieppe, Fécamp, Le Tréport, Caen, Granville, Saint-Malo, estuaire ; niveaux de consigne publiés nulle part (seuls des relevés LiDAR d'un jour), sauf Dunkerque (5,30 à 6,20 m) et Caen (7,80 m CM).
- **Ponts mobiles sur une voie simulée** : Dieppe (Colbert), Caen (trois), Saint-Malo (pertuis), estuaire (Penhoët) ; le moteur n'en a pas.

## 7. Incohérences entre dossiers ou avec les rapports de secteur
- Limite Sud de la région : 46°55′ N (estuaire), 47°10′ N (Nantes), 47°00′ N (décision d'ETDEL), 48°00′ N (secteur Bretagne).
- Convention des noms de blocs Litto3D : coin Nord-Ouest (Calais, Fécamp, Cherbourg, Granville, Lorient) contre coin Sud-Ouest (Brest) ; non vérifiée ailleurs (section 5).
- MNT TANDEM du Pas-de-Calais : Dunkerque le dit non téléchargé et le met à la liste ; Calais (`shom_tandem_pas_de_calais`, 20 m, PBMA) et Le Tréport le disent déjà au registre. À vérifier avant de le relancer.
- Granville : l'état de reprise dit le RPP 2026 téléchargé (`documents_port\rpp_granville_2026.pdf`), la liste de téléchargements le met encore à faire (« adresse en vigueur à trouver »).
- Saint-Malo corrige la collecte Bretagne : les fenêtres LiDAR `malo_beffroi`, `malo_chateau_eau`, `malo_fleche` sont à Malo-les-Bains (Dunkerque), pas à Saint-Malo.
- Estuaire corrige la collecte Bretagne Sud : « 350 m » est la longueur hors tout admise jusqu'à Donges, pas une largeur de chenal.
- Le Tréport corrige la collecte Caux : la « bouée J » est le point de référence des courants de la carte 7416, pas une bouée.
- Fécamp complète la collecte Caux : l'atterrage des câbles d'export, « non trouvé », est dans le port (RTE 2023).
- Cherbourg : la carte 7120 est la carte des abords, pas le plan du port comme le laissait entendre la maquette ; le plan est la 7086. Le fichier des plans de Ports de Normandie place T1 et T2 du terminal transmanche de Ouistreham (262 et 217 m) : le dossier de Caen les retient au règlement 2026, Cherbourg les écarte.
- Postes de la Loire : DCNS (75 m) peut-être à Indret (estuaire et Nantes le disent tous deux, lieu non établi) ; Cargill quai Pereire laissé « non établi » par l'estuaire, rangé à Montoir d'après la légende du plan.
- Doubles valeurs d'une même source : pont de Saint-Nazaire 54 ou 55 m (Pub 143, cité par les deux dossiers de la Loire) ; Pub 143 à Brest (320 m et 10,7 m contre 339 m et 11,8 m dans sa table) ; Pub 191 à Cherbourg (zones d'attente) et à Dieppe (côté des quais du Maroc et de Norvège).
- Numérotation des questions : Boulogne donne Q6 avant Q5, Dieppe donne 6 avant 5 ; la section 4.2 suit l'ordre des dossiers.
- Les estimations de taille de Dunkerque et de Concarneau prennent toutes deux la surface du LiDAR de Calais (0,0018 deg² à 0,5 m) : Concarneau dit la reprendre « du dossier de Dunkerque », non recalculée.

## Références
### Documents utilisés
- Dossiers `PREPARATION.md` de `_SAUVEGARDE_SOURCES_SIMU\sources_monde\preparation\` : `dunkerque`, `calais`, `boulogne`, `dieppe`, `fecamp`, `le_treport`, `caen_ouistreham`, `cherbourg`, `granville`, `saint_malo`, `roscoff`, `brest`, `concarneau`, `lorient`, `loire_estuaire`, `nantes_loire` (17 et 18/12/2026).
- Rapports de collecte (en-têtes et état de reprise) : `chantiers\collecte_nord\`, `collecte_caux\`, `collecte_normandie\`, `collecte_bretagne\`, `collecte_bretagne_sud\`, fichier `.claude\taches\journal\collecte_ports_<secteur>.md` (17/12/2026).
- `docs/90_organisation.md` § 15, « Décisions d'ETDEL du 17/12/2026 ».
### Documents utiles
- `.claude/taches/preparation_ports.md`, `collecte_ports.md`, `amers_ports.md`.
- `docs/30_monde.md` § 7.1, 7.3.1, 7.4, 7.5.1, 7.5.2, 7.6.6, 7.8.1.
- `Pytheas/monde_production/config/monde.toml`, `config/region_manche.toml`, `sources/registre.csv`.
- `_SAUVEGARDE_SOURCES_SIMU\sources_monde\releves_amers\<port>\` (amers, à reprendre le 18/12).
