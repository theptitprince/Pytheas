<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_recette (agent monde_recette) -->
# Recette croisée du monde en pyramide (tâche 9 du contrat), 17/11/2026
Copie `chantiers\3D` (`chantier/3D`, 58dd90a), seuls `outils/monde_recette/recette.py` (+980 lignes) et `preuve.py` (+115) modifiés ; rien commité, rien téléchargé ; `build/monde/` lu seulement (manifeste relu exact après coup), aucun outil de production lancé. Sorties : `build/recette/manche/` (et `build/recette/port_2000/`, réécrit aux mêmes octets par la preuve de l'ancien chemin).

## Ajouté et changé
- `controler(zone, godot, chemin, monde=None)` : avec `monde` (rang, doublons écartés, niveaux, contours des autres maîtres fins, bâti de tous les maîtres), le maître est relu dans `build/monde/` : ouvrages par `coins[0]` des tuiles z/x/y, placements absolus de l'index, objets de son préfixe seulement, doublons écartés hors des attendus, cellule de `ecdis/ENC_ROOT` aux FIDN décalés de rang × 10⁷, fond lu au niveau le plus fin présent sur le cadre du MNT maître (base : ZH du lieu, `maree/ZH.f32`), cotes à plat là où le 15 répond. Sans `monde`, chemin d'avant (fonction interne `monde` renommée `monde_livre` : elle masquait le paramètre).
- Fonctions internes `fonds_monde` (15 dans le contour = MNT maître au bit) et `bati_monde` (bâti lu par ses faces de toit, le registre n'étant pas écrit par `monde.py`).
- Module : `noeuds16`, `contour_tuile` (contours et coins par PROJ, sans le module géo), `index_monde`, `mosaiques`, `valeurs_niveau`, `altitude_monde`, `pose`, `toits`, `emprises_remarquables`, `union_tuiles`, `objets_maitre`, `doublons` (règle écrite à part), `lire_json` (clés en double).
- Contrôles du monde : `monde_livre` (monde.json, index format 2, placements et anneaux, fichiers appelés, manifeste, version, paquet.json, mentions.md), `rien_deux_fois`, `cellules_du_monde` (GDAL, LNAM entre maîtres, CATALOG.031), `bati_et_mobilier`, `fonds_du_monde` (réseau, NaN hors tuile, jours, règle des grilles 15 à 9 recalculée sur toutes les mailles depuis les MNT).
- `controler_monde`, `edition3`, `ecrire_monde` (rapport, 2e ligne « Recette croisée — monde manche : … », journal à la présentation d'aujourd'hui, contrôle préfixé du maître) ; `--monde` exclusif de `--zone`. `preuve.py` : `defauts_monde`, `prouver_monde`, `--monde`.

## Ancien chemin
Code de 58dd90a : `recette --zone port_2000` (zone de `build/godot/`) avant toute modification, puis après la dernière : `rapport.md` d693baa8…, `journal_ecarts.csv` 63bb2bb1…, mêmes octets (et mêmes que ceux qui étaient déjà là), CONFORME, 10 s.

## Sortie réelle de `recette --monde` (2 min 14 s ; code 1) : **NON CONFORME**, 1 contrôle en échec sur 38, 4 écarts
- base (rang 1) : 2 contrôles ; cellule XX3SEINE OK (84 objets, 6,27 mm) ; carte ≤ fond : **ECHEC, 4 écarts forts** : DRVAL1 de XX3SEINE (et des dérivés u3) plus profond que le fond du monde sur 5 294 mailles de 25 m hors des contours (niveau qui répond : 9 : 4 882, 11 : 243, 13 : 161, 15 : 8 ; jusqu'à 91 m), 2 298 et 2 888 points d'isobathe (jusqu'à 17 m, falaises vers 608 628 / 494 773). Face au MNT de la base lui-même : 0. Cause : le contrat des grilles, pas un outil fautif (`Fonds du monde` passe) : au 9 et au 11, moyenne des mailles de 25 m à travers la côte (3 032 mailles émergées au monde là où la carte montre de l'eau) ; au 13 et au 15, MNT d'un maître hors de son contour face à la carte de la base (Seine vers 618 300 / 465 700, plage du Havre vers 603 080 / 472 890), le raccord de la question 27.
- le_havre (2) : 14 contrôles OK, 0 écart ; port_2000 (3) : 14 OK, 0 ; seine_estuaire (4) : 3 OK (87 ouvrages, 64 morceaux au 15 et 51 au 13 ; 237 083 mailles du contour au 15, 617 781 où le 13 répond ; cotes).
- monde : 5 OK : 162 tuiles, coins à 0,5 mm de PROJ, 642 fichiers, version f7d9cb5e1754 ; 8 505 objets écartés comme doublons (6 de balisage, 3 amers, 8 496 bâti), aucun construit ; 5 cellules, LNAM uniques entre maîtres ; 43 fichiers de bâti, 20 de mobilier ; grilles : 2 680 804 / 4 450 753 / 582 398 / 194 285 mailles au 15 / 13 / 11 / 9, aucun jour, règle tenue (au bit au 15 sur 2 409 754 mailles de MNT), sans source 0 / 53 317 / 7 722 / 108 915 (règle 5).

## Sortie réelle de `preuve --monde` (4 min 33 s ; code 0) : FAITE, 9 défauts sur 9
Une copie (TEMP dans le scratchpad, effacée), tous les défauts d'un coup, chacun relevé par son contrôle en nommant son objet : placement LHV-BCNLAT-0011 à 10 cm, maille de 15 relevée à 10 cm au-dessus d'une sonde de XX5P2000 (« sondes »), obstacle LHV-OBSTRN-0001 retiré, bouée LHV-BOYCAR-0001 à 10 cm, ouvrage LHV-SLCONS-0001 à 10 cm, doublon LHV-BCNSPP-0002 réintroduit, maille 13/4093/2794 à +10 cm, fichier étranger, bâti bati_13_4098_2795 à 10 cm.

## Face aux recettes de l'édition 3
Le Havre et Port 2000 : 0 écart relevé de part et d'autre, mêmes 73 et 211 écarts marqués, mêmes états des 14 contrôles communs (« Monde livré » passe aux contrôles du monde). Mesures qui diffèrent, toutes par la pyramide : balisage 63 → 57 et feux 31 → 26 (6 doublons du Havre), placements 19 → 17 et 9 → 7 (amers en doublon), bâti construit 7 405 → 7 249 et 14 580 → 7 256 (165 et 8 330 doublons écartés), mobilier passé au contrôle du monde, cellules égales au FIDN près, fonds lus au 15 (isobathes jugées sur une maille voisine : 52 au lieu de 50 au Havre, le voisin de Port 2000 répond hors du contour).

## Non recetté, et pourquoi
- seine_estuaire : maître, balisage, obstacles, placements, habillage, bâti, cellule, carte, bouées, marques, journal (étape 4, sans carte : décision du 17/11). base : maître et tout le reste hors cellule, carte et grilles (le monde n'en porte rien d'autre).
- Cellules de bande 4 : relues (GDAL, LNAM), contenu et fonds non comparés, comme à l'édition 3 ; `terrain.glb` (bords, jours, marches, image) : contrôles de `monde.py` ; moteur et Phileas : à leur tour.

## Choix, douteux, non vérifié
- Bâti sans registre : construit si ses faces de toit couvrent au moins la moitié de son emprise ; faîtage au plus haut de ses faces ; une face plus haute doit venir d'un voisin à moins de 0,5 m (140 faces au Havre et à Port 2000). Comptes égaux à ceux de `monde.py` (7 249, 7 256) ; un bâtiment du Havre passe de « couvert » à « moins de 5 m² » (ordre des motifs).
- Doublons : ma règle donne les mêmes écartés que les outils (6 balisage, 4 placements, 8 495 bâtiments) ; la clé de source (`CLE_SOURCE`) recopie la forme de `monde.py`. Le ZH de la base vient de `maree.evaluation.surface`, comme `derives.py` : pas indépendant.
- Fond lu dans la maille qui contient le point (comme `bathy/` d'avant), pas en bilinéaire comme le moteur ; base jugée aux centres de ses mailles de 25 m seulement.
- Mobilier jugé sur les terres des maîtres fins (la base, qui ignore les ports, couvrait 392 défenses).
- La preuve a tourné avant les deux dernières retouches de libellés (correction et mesure des doublons), sans effet sur la détection.
- Question pour ETDEL (défaut proposé) : la règle « carte ≤ fond » vaut-elle aux niveaux 9 et 11 et dans le raccord, où le contrat moyenne à travers la côte ? Défaut : oui, l'écart reste, à corriger dans le contrat des grilles (au 9 et au 11, côté eau à la côte, ou plus faible profondeur) ; le verdict du monde reste NON CONFORME d'ici là.

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_recette.md`, `.claude/agents/monde_recette.md`, `CLAUDE.md` ; `docs/30_monde.md` § 7.5, 7.10.1, 7.11.4, 7.12.1.
- `journal/monde_pyramide_contrat.md` (points 2, 6), `monde_pyramide_tuiles_3d.md`, `_placements_bati.md`, `_racine.md`, `_cellules.md`, `_sol_decor.md`, `_paquet_mentions.md`.
- Monde (58dd90a) : `recette.py`, `preuve.py`, `pyramide.py`, `grilles.py`, `monde.py`, `generer.py`, `paquet.py`, `base_fonds.py`, `maree/evaluation.py`, `config/monde.toml`, fiches et maîtres ; `build/paquet/<zone>/recette/`.
### Documents utiles
- OHI S-57 éd. 3.1 (B.1 § 3.10.1 ; partie 3 § 2.1) ; Khronos glTF 2.0 ; GDAL, pilote S-57 ; PROJ, `lcc` ; carroyage z/x/y (wiki OpenStreetMap, « Slippy map tilenames »).
