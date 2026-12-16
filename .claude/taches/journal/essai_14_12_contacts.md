<!-- ETDEL © 2026 — compte rendu : ouvrages traversés, échouages et retard de la séance d'essai du 14/12/2026 (diagnostic en lecture seule) -->
# Ouvrages traversés à la séance d'essai du 14/12/2026 : diagnostic

Lecture seule : aucun code, aucune donnée, aucun commit. Matière : les 7 sessions `2026-12-14_*_preparation` du dossier d'essai, monde `manche` 618882b42f09 (manifestes du dépôt et du dossier d'essai identiques). Numéros de ligne : `main` 88677af, chemins depuis `Pytheas\`.

## Réponse courte
1. **Oui, l'E-Flexer a traversé des ouvrages, à deux endroits** : le terminal de Grande-Bretagne au Havre (appontement, trois ducs-d'Albe, un quatrième effleuré, un pieu) et l'appontement pétrolier d'Antifer (plate-forme Ouest, deux ducs-d'Albe).
2. **Cause : ces ouvrages ne sont pas des ouvrages de contact.** Le serveur ne tire ses faces que des lignes `SLCONS` de catégories 6, 15 et 16 (`pytheas/commun/zone.py:831` et `:845`). Le module de contact marche : un quai de catégorie 6 fige le navire. C'est la limite écrite au document 10, § 5.8, et à sa question ouverte 6, qui attend une décision d'ETDEL.
3. **Seconde cause : l'échouage ne regarde que cinq points de la carène.** Un appontement que la grille tient pour de la terre passe entre ces points. À Antifer, la coque était dans la plate-forme depuis 96 s quand le navire s'est figé.
4. Les fonds lus aux trois échouages sont justes. « Fond de 0,0 m » n'est pas la côte : c'est la plate-forme d'Antifer. Le premier échouage suit la règle écrite, mais cette règle (correction de gîte) est à revoir par ETDEL.
5. Le retard de 735 s n'est pas un gel : à ×5, le serveur n'a tenu que ×3,6.

## 1. Ouvrages traversés
Méthode : contour de coque du serveur (13 sommets) posé à chaque ligne de trace (1 s de simulation), croisé avec les ouvrages des cellules S-57 livrées, puis avec les triangles 3D livrés (`ouvrages.glb`, `flottants.glb`, 258 placements). Les surfaces sont des recouvrements en plan. Rayon de 1,5 m pris pour tout `MORFAC` dans le croisement S-57. Les `id_monde` viennent des nœuds 3D ; ils sont appariés aux objets S-57 par les instants et les surfaces recouvertes, qui concordent.

### Le Havre, terminal de Grande-Bretagne (session 185609, `ferry_eflexer_1`, ×1)
| Ouvrage (`id_monde`) | Nature | WGS84 | Lambert Manche x ; y | Heure d'horloge le 14/12 (s de simulation) | Recouvrement maximal |
|---|---|---|---|---|---|
| `LHV-MORFAC-0009` | pieu (`CATMOR` 5) | 49,48446 N 0,11165 E | 604684,0 ; 471477,6 | 19:15:57 à 19:19:06 (1185 à 1374 s) | en 3D, 0,2 m² (pieu de 0,3 m de rayon) |
| `LHV-MORFAC-0013` | duc-d'Albe | 49,48480 N 0,11332 E | 604804,5 ; 471517,5 | 19:20:58 à 19:22:39 (1486 à 1587 s) | entier |
| `LHV-MORFAC-0014` | duc-d'Albe | 49,48487 N 0,11375 E | 604835,0 ; 471525,5 | 19:21:00 à 19:22:37 (1488 à 1585 s) | entier |
| `LHV-MORFAC-0012` | duc-d'Albe | 49,48473 N 0,11291 E | 604774,5 ; 471509,5 | 19:21:01 à 19:22:41 (1489 à 1589 s) | presque entier |
| `LHV-SLCONS-0041` | appontement (`CATSLC` 4), « passerelles : tête à portique » | 49,48513 N 0,11436 E | 604878,8 ; 471555,3 | 19:21:06 à 19:22:24 (1494 à 1572 s) | **224 m² sur 441** |
| `LHV-MORFAC-0011` | duc-d'Albe | 49,48465 N 0,11250 E | 604745,0 ; 471500,0 | 19:21:52 à 19:22:22 (1540 à 1570 s) | 1,9 m² sur 7,1 |

- Au maximum (1557 s) : O à 49,48485 N 0,11296 E (x 604778,2 ; y 471523,5), cap 256,6°, moins de 0,5 nœud. L'arrière est dans l'appontement.
- Face de contact la plus proche : 84 m. Aucun événement au journal.
- Le décor 3D `decor_terminal_grande_bretagne` est recouvert en plan sur 147 m² au même moment (cotes de 5,8 à 25,6 m NM).

### Antifer, appontement pétrolier (session 192756, `ferry_eflexer_1`, ×1 à ce moment)
| Ouvrage (`id_monde`) | Nature | WGS84 | Lambert Manche x ; y | Heure d'horloge le 14/12 (s de simulation) | Recouvrement maximal |
|---|---|---|---|---|---|
| `ANT-MORFAC-0003` | duc-d'Albe | 49,66614 N 0,13088 E | 605683,1 ; 491704,3 | 20:03:10 (3631 s) au figeage | entier |
| `ANT-MORFAC-0001` | duc-d'Albe | 49,66492 N 0,13094 E | 605689,7 ; 491569,5 | 20:03:22 (3643 s) au figeage | entier |
| `ANT-SLCONS-0103` | plate-forme Ouest (`CATSLC` 4) | 49,66573 N 0,13111 E | 605700,6 ; 491659,4 | 20:03:36 (3657 s) au figeage, 20:05:12 (3752,7 s) | **871 m² sur 1 091** |
| `ANT-SLCONS-0102` | carrefour et bras (`CATSLC` 4) | 49,66620 N 0,13164 E | 605737,4 ; 491712,3 | 20:04:48 (3729 s) au figeage | 11 m² |

- `ANT-SLCONS-0105` est effleuré en 3D (0,5 m², 3748 s).
- Face de contact la plus proche : à 19,4 km. **Antifer n'a aucune face de contact.** Le journal `monde_antifer_echouage_quai.md` le disait déjà.

### Ailleurs
- 171814 : l'E-Flexer touche le Quai du Havre (Port 2000) de 4576 à 4595 s, à environ 0,1 m/s. Déduit de la géométrie : contact lent admis, sous 0,4 m/s, simulé sans être journalisé. Le Barfleur ne recoupe aucun ouvrage.
- 170030, 170552, 171311, 171432 : rien.
- **Ouvrages visibles en 3D mais absents d'`obstacles.json` : tous.** Ce fichier ne porte que 28 obstructions et 10 épaves ; ce n'est pas lui qui doit porter les quais. Sur les trajets, la 3D ne montre aucun ouvrage absent des cellules S-57, sauf du mobilier de quai (`mobilier_15_*`, 6 à 8 m² recouverts) et le décor du terminal.

## 2. Pourquoi aucun contact
| Hypothèse | Verdict | Preuve |
|---|---|---|
| Obstacles non chargés pour `manche` (format 2) | non | 335 faces (41 traits de quai, 19 695 m) et 1 096 bouées chargées |
| Ouvrages absents de la liste de contact | **oui, cause principale** | `pytheas/commun/zone.py:831` (catégories 6, 15, 16) et `:845` (lignes `SLCONS` seulement) : ni `CATSLC` 4, ni surfaces, ni `MORFAC`, ni `PONTON` |
| Module inactif ou exclu par le régime | non | témoin ci-dessous ; `modules_desactives` vide |
| Seuil de 0,4 m/s | non | aucune face à portée : le seuil n'est jamais examiné |
| Échouage sur cinq points | **oui, cause seconde** | `pytheas/serveur/environnement/champs.py:426` et `:446`, `pytheas/serveur/contacts.py:252` à `:274` |

**`obstacles.json` n'est jamais testé.** Le serveur le charge (`zone.py:793`, `obstacles_monde`) et rien ne le lit ensuite : seules occurrences du nom, `zone.py:42`, `:273` et `:793`. Le § 5.10 le note « À faire 0.29.0 ». Épaves et obstructions ne figent donc rien, mais aucune n'était sur les trajets.

**Cinq points, mesure à Antifer** (tirant d'eau 6,4 m) :

| Simulation | Coque au-dessus de mailles « à terre » | Eau lue aux cinq points |
|---|---|---|
| 3680 s | 1,4 % | 28,7 m et plus |
| 3700 s | 5,4 % | 28,7 m et plus |
| 3741 s | 12,3 % | 28,7 m et plus |
| 3752 s | 13,1 % | 28,7 m et plus |
| 3752,7 s | figé | milieu : 0,0 m |

Au Havre, au plus 3 % de la coque était sur des mailles « à terre », jamais un des cinq points : pas de figeage du tout.

### Essai au serveur seul
E-Flexer, accélération ×4, journaux au dossier temporaire de la session (`--enregistrements`).

| Cas | Dépôt | `Pytheas.exe` |
|---|---|---|
| Témoin : Quai Pierre Callet (`CATSLC` 6), de face, 2 nœuds | figé « ouvrage », pas 1446, 1,01 m/s | identique, même pas |
| Havre : navire posé à la position d'ETDEL à 1527 s, sur l'appontement et trois ducs-d'Albe, 1 nœud | départ **accepté**, 80 s sans contact ni figeage | départ accepté, 180 s sans contact ni figeage |
| Antifer : route vers la plate-forme, 2 nœuds | dévié au Sud : deux ducs-d'Albe traversés, rien ; plate-forme non touchée | identique |
| Havre : route sur la ligne des ducs-d'Albe, 2 nœuds | pieux traversés, puis figé « fond de 6,4 m » avant les ducs-d'Albe : non concluant pour ceux-ci | non joué |

- Sur les trois cas joués des deux côtés, la version compilée calcule comme le dépôt **au bit près** : empreintes de trace toutes égales (182, 180 et 80 lignes communes).
- Aucune session créée dans `_SIMU_ESSAI` (journaux envoyés ailleurs) : **rien à y supprimer**, liste des sessions inchangée.

### Ampleur dans le monde livré (cellules S-57, doublons ôtés ; catégories 2 et 12 et trois lignes de catégorie 1 omises)
| Classe | Nombre | Longueur ou périmètre | Arrêt aujourd'hui |
|---|---|---|---|
| `SLCONS` 6, lignes | 41 | 19,7 km | **contact** |
| `SLCONS` 4 (appontement), surfaces | 9 | 2,1 km | échouage sur cinq points |
| `SLCONS` 4, lignes | 34 | 2,0 km | pas de contact |
| `SLCONS` 1 (brise-lames), surfaces | 15 | 25,6 km | échouage sur cinq points |
| `SLCONS` sans catégorie, lignes | 292 | 56,5 km | pas de contact ; échouage sur cinq points si de la terre est derrière |
| `SLCONS` 7, 8, 9 (digue, enrochement, perré), lignes | 117 | 46,6 km | pas de contact ; échouage sur cinq points si de la terre est derrière |
| `SLCONS` 16, surface | 1 | 0,1 km | pas de contact (seules les lignes sont lues) ; échouage sur cinq points |
| `MORFAC` 1 et 5 (ducs-d'Albe, pieux) | 114 | | **rien** : la grille y lit de l'eau, sauf un |
| `PONTON` | 49 | 4,6 km | pas de contact |

## 3. Échouages et refus
Fonds et marée recalculés avec les grilles et le module du serveur ; ils redonnent les valeurs du journal.

| Cas | Point le moins profond | Grille (ZH) | Marée | Eau | Carte S-57 au point | Verdict |
|---|---|---|---|---|---|---|
| 171814, 18:55:43, 8 nœuds | avant, 49,49133 N 0,07552 E | 5,54 m | 1,55 m | 7,09 m | zone 5 à 10 m ; sondes 4,9 m à 75 m, 5,7 m à 144 m | fond juste, **règle de gîte à revoir** |
| 185609, 19:27:01, 10,6 nœuds | flanc bâbord, 49,48227 N 0,09482 E | 6,44 m | 0,99 m | 7,43 m | zone 5 à 10 m ; sonde 0,0 m à 91 m | fond juste, figeage cohérent |
| 192756, 20:05:12 | milieu, 49,66557 N 0,13102 E | à terre | 1,19 m | 0,0 m | `SLCONS` 4 et `LNDARE` dans XX5ANTIF | **plate-forme d'Antifer, pas la côte** ; fond voisin de 27 m ; arrêt justifié mais tardif et mal nommé |
| KVLCC2 refusé, 49,4900 N 0,0647 E | partout | 15,10 m | 1,45 m | 16,5 m | chenal dragué à 15,1 m | refus juste : tirant d'eau 20,8 m |

**Gîte, premier échouage.** Squat compris, il restait 0,34 m sous la quille (0,37 m au second). Le figeage vient du terme ½·B·|sin φ| (`contacts.py:268`), soit 0,30 m au premier : le rejeu de la séance, fait ensuite, donne 1,23° de gîte sur bâbord, et le courant augmente un peu le squat. La gîte n'est pas dans la trace ; au second échouage elle reste **déduite** (environ 1,5°) ; le navire tournait à 49°/min, puis à 27°/min. Ce terme est l'enfoncement du bouchain au flanc, mais le code le retranche de la plus petite des cinq hauteurs, ici celle de l'**avant**, sur l'axe. Aux flancs il y avait 9,3 m et plus : avec un calcul point par point, le navire n'aurait pas été figé à cet instant. Le code applique le § 5.10 tel qu'il est écrit (valeur ESTIME) : c'est la règle qui est à revoir, pas un défaut de code. Les marges de 0,34 et 0,37 m prennent la vitesse fond pour le squat, sans le courant de marée.

## 4. Retard de 735 s à ×5 (session 192756)
- 19:37:17 : ETDEL passe à ×5, le retard commence 0,2 s après. 19:46:12 : retour à ×1. 19:46:54 : pause, puis reprise ; le retard est abandonné (`pytheas/serveur/boucle.py:157` à `:161`, règle du 01/12/2026), d'où « retard_fin ».
- **Aucun gel.** Le retard croît régulièrement, de 35 à 46 s par 100 s simulées. 1 939 s simulées en 535 s d'horloge : **×3,6 tenu**, soit environ 5,5 ms par pas pour 4 ms disponibles. Le seuil de gel (1 s, `boucle.py:47`) n'a pas joué : il aurait abandonné le retard.
- 735 s sont des secondes de **simulation** dues, pas d'horloge.
- **Effet visible** : après le retour à ×1, la boucle a rattrapé. Elle a encore fait 159 s de simulation en 42 s (×3,75) jusqu'à la pause : le navire est resté accéléré alors que l'accélération réglée était ×1.
- Repère : serveur seul, sans client, 1,5 à 3,7 ms par pas selon le lieu, soit un plafond d'environ ×5 à ×13 avant tout client. La part des clients, du radar et des instruments n'est pas mesurée (pas de profilage, comme demandé).

## Remèdes possibles (non codés ; choix d'ETDEL)
| | Remède | Effet | Ampleur |
|---|---|---|---|
| A | Ducs-d'Albe et pieux (`MORFAC` 1 et 5) en contours fermés, genre déjà géré par `contact.py` | arrête sur 114 ouvrages | petite : `zone.py` ; rayons de Monde (1,5 m ; 0,3 m) |
| B | Faces tirées des surfaces `SLCONS` 4, 1 et 16 (arêtes côté eau) | appontements et brise-lames ; Antifer couvert | moyenne : `zone.py`, `contact.py`, arêtes communes avec la terre à écarter |
| C | Lignes `SLCONS` 4 et sans catégorie | passerelles, quais non classés | moyenne : face à deux côtés à définir ; tri des 292 lignes |
| D | Échouage sur tout le contour de la coque, pas cinq points | filet général pour tout ce que la grille tient pour de la terre | moyenne : à accorder avec la règle du pied des quais (§ 5.8), sinon faux échouages à quai ; coût par pas ; rejeux changés |
| E | `obstacles.json` contre le contour (§ 5.10) | épaves et obstructions | petite à moyenne |
| F | Pontons | 49 objets flottants | moyenne : suivent la marée |
| G | Gîte appliquée aux seuls points de flanc | évite le figeage du premier type | petite, mais touche la physique : banc à repasser |
| H | Retard abandonné aussi quand on baisse l'accélération | ×1 rend tout de suite ×1 | petite : `boucle.py` |

Proposition : A et B d'abord (ils couvrent les deux lieux), puis D. Décision à prendre par ETDEL : quelles catégories arrêtent le navire (document 10, question ouverte 6), et le seuil de 0,4 m/s vaut-il pour un duc-d'Albe et un appontement.

## Non vérifié
- Que ces deux lieux soient ceux qu'ETDEL avait en tête : ce sont les seuls recoupements trouvés.
- Contour simplifié de 13 sommets, pas la coque 3D affichée : à l'écran, l'instant du contact peut différer.
- Gîte au second échouage : déduite, pas relue.
- Traversée de la plate-forme d'Antifer non reproduite au serveur seul (navire dévié) : elle est établie par la trace d'ETDEL.
- Cause du coût de 5,5 ms par pas.

## Références
Documents utilisés :
- `docs/00_cadre.md` § 4.8 ; `docs/10_physique.md` § 5.8 à 5.10 et questions ouvertes 6 et 11 ; `docs/30_monde.md` § 7.6.5, 7.12.1, 7.12.5 et 7.16.
- Code : `pytheas/commun/zone.py`, `pytheas/serveur/contacts.py`, `pytheas/serveur/physique/contact.py`, `pytheas/serveur/physique/petits_fonds.py`, `pytheas/serveur/environnement/champs.py`, `pytheas/serveur/boucle.py`, `pytheas/serveur/journaux.py`.
- Données : `monde/manche` 618882b42f09 (cellules, tuiles, `obstacles.json`) ; sessions du 14/12/2026 du dossier d'essai.
- Journaux `quai_fond_et_faces.md` et `monde_antifer_echouage_quai.md`.

Documents utiles :
- `docs/recherches/j6a_contacts_accostage.md` ; journaux `quai_fond_face.md`, `defenses_quais_etude.md`.
- OHI S-57 édition 3.1, catalogue des objets (`SLCONS`, `MORFAC`, `PONTON`).
