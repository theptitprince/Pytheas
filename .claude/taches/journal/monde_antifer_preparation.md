<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_preparation (agent monde_s57) -->
# Antifer : préparation (agent monde_s57, 15/11/2026)
Lecture et mesures seulement : dépôt, fiches, maîtres et `sources/` intacts (`git status` propre, aucun `build/`), aucun réseau. Scripts et sorties : `C:\Users\Etienne\AppData\Local\Temp\claude\cb254900f26f3844\0ffaa5e7-020a-4b15-a14f-a190a79ece79\scratchpad\antifer\` (`mesures.py` → `mesures.json`, `contours.toml`, `squelette_blanc.py`, `vues.py`). Lambert Manche ; d = distance sur l'axe du chenal depuis le bout de la route recommandée du SHOM (RECTRC FR000003327900003, 604 809 / 490 476), vers le large.
### 1. Le port (sources du disque seules)
- **Digue** : pas de `man_made=breakwater` dans OSM, elle est dans le trait de côte (way/223580024), sans nom ; Pub 114 n° 8708 « Maurice Thieullent », maquette d'ETDEL « Digue d'Antifer » (3 293 m, 21 m, +11,05 IGN69). Mesuré : 14,4 ha, ≈ 3 490 m (Pub 191 : 1 550 + 1 000 + 950 m), tête au feu Q.R 20 m 11 M (SHOM FR000002583400001), MNT LiDAR 0,5 m jusqu'à +12,7 IGN69.
- **Plan d'eau et appontement** : plan d'eau ≈ 371 ha ouvert au SO, 2 496 m de la tête au feu Fl.R.4s du port de service (Pub 191 : exposé de S à O). Appontement : OSM way/156976526 (≈ 510 m vers le S) et way/750782400 (236 m), 4 ducs-d'Albe Fl(2)Bu (SHOM) ; Pub 191 : 2 postes, fonds jusqu'à 28 m ; Pub 114 « Berth 2 », « Berth 3 » ; aucun poste dans OSM ni SHOM Ports.
- **Port de service et terminal** : port de service au S, jetée ≈ 500 m (maquette 605 m, +7,10), feux Fl.R/Fl.G.4s, feu 018°30' Oc.WRG (Pub 114 n° 8736), 5 appontements et 2 pontons OSM. Terminal **au pied de la falaise** : terre-plein +7 à +8 IGN69 (LiDAR 0,5 m), 4 réservoirs-amers du SHOM (94 m, liste des amers d'ETDEL) et 2 petits (BD TOPO) ; rien sur le plateau (+100 à +130 IGN69, RGE ALTI). Une valleuse sans nom aux sources débouche au-dessus de la racine de la digue (fond +27/+35 m), avec un hameau.
- **Chenal** : SHOM « access channel » de d = 0 à 5,6 km, puis « approach channel » jusqu'à 19,5 km, à 127,5°. Aucune cote en vecteur ; Pub 191 : dragué à 24–25 m ; HOMONIM 2015 : 20 à 28 m sous le ZH sur l'axe (0–6 km).
- **Évitage, mouillages, amers** : cercle d'évitage RESARE FR000008799700001 (165 ha, Ø 1 450 m comme la Pub 191) ; le mouillage du SHOM (ACHARE) le plus proche est à 16,0 km. Alignement Oc.4s 113/135 m (BCNSPP FR000002603200001 et -3400001), 433 m, 127,51° vrai mesuré (Pub 114 : 430 m, 127°30'), 1,3 km au S. Vigie « Antifer » (h 41), tour (h 25), mât (h 153), phare d'Antifer Fl.20s 29 M à 1,1 km au N de B.
### 2. Contours (`contours.toml`, sommets et motifs)
Terres communes : limite sur le plateau, valleuse coupée en travers derrière son hameau (à ≈ 0,9 km de la côte), aucun bâti coupé (≥ 23,7 m), descente à la mer sur la plage d'Antifer ; chenal coupé en travers, bande de −1 500 à +1 100 m de l'axe.

| | coupe | surface : eau / terre / ouvrages (ha) | rectangle (km) | tuiles ; MNT 5 m | chenal laissé |
| --- | --- | --- | --- | --- | --- |
| A | d = 1,0 km, A25–A29 | 1 383 : 1 122 / 245 / 16 | x 603–609, y 489–493 | 24 ; 1 200 × 800 | 18,5 km |
| B | d = 3,0 km, A23–A29 | 1 940 : 1 679 / 245 / 16 | x 601–609, y 489–494 | 40 ; 1 600 × 1 000 | 16,5 km |
| C | d = 6,2 km, A19–A29, phare | 3 551 : 3 245 / 290 / 16 | x 598–609, y 489–496 | 77 ; 2 200 × 1 400 | 13,3 km |

Hors patch (2 km d'abords de `navigation`) : alignement (0,66 et 0,9 km de B), phare (1,1 km). Aucun raccord : 16,3 km du patch le_havre, 17,2 km de port_2000. **Je prendrais B** : HOMONIM y atteint la cote draguée (≈ 25 m à d = 3 km), la marche à la coupe reste faible ; 58 vues contre 110 pour C.
### 3. Niveaux
Monde (`maree/`) : au site RAM d'Antifer, ZH −4,556, PM95 +3,237 m NM. Plages : A ZH −4,559/−4,529, PM95 +3,209/+3,279 ; B −4,559/−4,514, +3,198/+3,279 ; C −4,559/−4,473, +3,173/+3,304. Contrôle `shom_ram` 2025 (« Le Havre-Antifer (Terminal pétrolier) ») : NM 4,87, PMVE 8,10, PBMA 0,44 au-dessus du ZH réel, ZH à −4,41 IGN69, d'où nm_ign69 +0,46 (Le Havre +0,585). Le ZH du monde est 0,31 m au-dessus du ZH réel (Le Havre 0,17), la PM95 à +0,01 de la PMVE ; il diffère de celui du pilote (−4,788) de 0,23 m. Pub 191 : MSL 4,87.
### 4. Sources (part de B : contour / terres / eau ; dates et licences du registre)
- **Déjà là** : décor IGN (BD ORTHO 1 m, MNS 2 m, BD TOPO) 80/100/77 % et RGE ALTI 100 % (03/11, LO 2.0) ; OSM 100 % (02/11, ODbL) ; SHOM Balisage (17/06, LO), Épaves (17/02, CC BY-SA), Ports (2021, sans poste), RAM 2025, Réglementation 2021 (chenaux, RECTRC, NAVLNE), histolitt, câbles ; HOMONIM 99 % de l'eau ; LiDAR 0,5 m (11 fenêtres sur Antifer, aucune sur les 4 réservoirs) ; MBTiles d'ETDEL `03-LaHeve-StValery` z12–14 (z14 ≈ 6,2 m/px) et `France1-12` z9–12 à 100 % (`04` : 0 %) ; Pub 114 (n° 8704–8740) et 191 (§ 5.19) ; maquette v3.1 sur 64 % de B (toutes les terres) ; bibliothèque : 9 modèles dans le rectangle de B.
- **À 0 % de B** : LiDAR HD 1 m, BD ORTHO 20 cm, plan du SHOM, Litto3D (ses dalles s'arrêtent à y L93 = 6 940 km).
- **Manque** : LiDAR HD MNT et MNS à 1 m, boîte 604 633–608 750 × 489 281–492 650, une bande, ≈ 2 × 53 Mo (accord permanent), et à 0,5 m sur les 4 réservoirs (≈ 2 Mo par couche) ; BD ORTHO 20 cm, 54 dalles, ≈ 22 Mo, LO 2.0 (**accord requis**) ; plan du SHOM au niveau 10, grille de Port 2000 (vue de 776 × 657 m) : A 42, B 58, C 110 vues, par l'agent principal, **couverture du niveau 10 sur Antifer à vérifier par lui** ; Litto3D, 4 blocs (0485 et 0490 × 6955 et 6960), existence à vérifier, 5 Mo à 1,1 Go chacun d'après les 11 présents (accord requis).
### 5. Inventaire (B ; A sans A23 ni A24 ; C plus A19–A22, le phare, 4 épaves et 2 obstructions)
- **SHOM** : 29 feux ; 6 bouées latérales A23–A29 et le houlographe Fl(4)Y ; 3 balises latérales, 7 spéciales (dont 3 voyants seuls), 4 ducs-d'Albe ; 3 amers et 4 réservoirs-amers.
- **Épaves et désaccords** : épave POSTRENUM 22,3 m dans le cercle d'évitage, obstruction 15,9 m à 200 m de la tête, une sans brassiage. Feux F.Vi (Pub 114 n° 8712 et 8716, OSM) absents du SHOM. Fonds dragués : aucun objet aux sources, mentions à lire sur le plan.
- **BD TOPO et OSM** : contour / rectangle, 121 / 796 bâtiments, 6 / 9 réservoirs, 6 / 9 constructions ponctuelles (antennes de 52, 28 et 12 m). Grues, bras de chargement, ponts et conduites : aucun aux sources. Câbles : 0, le plus proche à 2,1 km.
- **Bibliothèque** : dans B, `capitainerie_antifer`, `tour_controle_antifer`, `feu_digue_antifer`, `feu_approche_antifer` et `pylone_153_saint_jouin`, à 0,0–0,1 m de leur objet du SHOM ; dans le rectangle, le phare, l'église et le château d'eau de Saint-Jouin, le château d'eau 130 ; les deux feux d'alignement, au S du rectangle ; `reservoir_94x24` et `reservoir_94x24_rouge` non positionnés.
### 6. Ce qu'Antifer apporte de neuf
- **Falaise** : MNT à 5 m, trait au pied (côte OSM, COALNE). La limite la franchit deux fois, LiDAR d'un côté et RGE ALTI de l'autre : écart à mesurer aux deux coutures. Estran étroit (galets) : le plan du SHOM prime.
- **Digue sans tag OSM** : outil (voir 7). **Appontement sur pieux** : `squelette` saute `man_made=pier`, `navigation` ne prend que les pontons flottants ; entrée par `[[squelette.ouvrages]]` CATSLC 4, comme les passerelles du Havre (Q2).
- **Chenal long** : hors B, la base porte le chenal à fond naturel, déjà ≥ 25 m. **Fonds de 20 à 28 m** : `releve_carte` s'arrête à « plus de 10 m », le relief vient des sondes, des mentions et de HOMONIM.
- **Le reste** : ni bassin à flot ni ville ; port ouvert sans fermeture nette (2,5 km). Réservoirs à la fois SILTNK_P (SHOM) et SILTNK_A (BD TOPO) ; `terre.modeles` ne lit pas un modèle non positionné. Zéro propre (Q3).
### 7. Les douze étapes (outils lus au commit 7149c69)

| Étape | Outil | À adapter (où) | ETDEL valide | Difficulté |
| --- | --- | --- | --- | --- |
| 1 fiche | `antifer.toml` (code ANT) | fiche seule | contour | faible |
| 2 sources | `telecharger_lidar` ; `monde_socle/telecharger.py` | listes de dalles écrites en dur pour Port 2000 et le Havre (l. 46, 54, 83) : **outil** | téléchargements | faible |
| 3 squelette | `squelette` | **outil** : digue déclarée par la fiche ; arrêt sans ouvrage | gel 1 | moyenne |
| 4 fonds | `releve_carte`, `fonds` | **outil** : `fonds.sources` plante sans Litto3D (`merge([])` : IndexError, l. 211–214) ; teintes à vérifier | gel 2 | forte |
| 5 maquette | `generer`, `donnees_moteur` | rien | essai VLCC | moyenne |
| 6 navigation | `navigation` | **outil** : feux d'alignement cherchés dans `lndmrk` seulement (ici BCNSPP) ; le bout de la voie OSM est le feu arrière (prendre RECTRC) | gel 3 | moyenne |
| 7 terre | `terre`, `bati` | fiche (`hors_patch`, `ajouts`) ; fenêtre LiDAR des réservoirs | gel 4 | moyenne |
| 8 à 12 | outils du pilote | FIDN entre zones (déjà noté) | rendu, OpenCPN | moyenne |

- **Étape 3.** OSM dans B : 2 voies de côte, aucune digue, aucun quai, aucune eau reliée à la mer, une seule terre de 261 ha (digue et jetée comprises). Rejoué en mémoire (`squelette.dessiner`, rien écrit), l'outil **s'arrête l. 360** (liste vide, faute d'ouvrage coté) ; avec une correction `classe = "SLCONS"` sur la digue, il sort 31 tronçons « quai » et 30 bandes : faux. **À demander** : une terre de la fiche promue digue (SLCONS_A et LNDARE_A cotées au q90), et la garde de la l. 360.
- Puis, à la fiche : plages en `pm95`, rive du terre-plein et petits quais sur la BD ORTHO 20 cm, appontement. Gel 1 : contrôles de l'outil, cotes face à la maquette et au LiDAR 0,5 m, pied d'enrochement et de falaise, coutures.
### Questions à ETDEL
1. Contour B, zone à part `antifer` ? Défaut : oui.
2. Appontement en SLCONS CATSLC 4 avec sa terre jumelle, comme les passerelles du Havre ? Défaut : oui.
3. Zéro propre au site RAM d'Antifer (ZH −4,56, PM95 +3,24) ? Défaut : oui.
4. BD ORTHO 20 cm (54 dalles) et Litto3D d'Antifer ? Défaut : BD ORTHO oui ; Litto3D oui s'il existe, sinon `fonds` corrigé.

## Références
**Documents utilisés** : `.claude/taches/monde_antifer_preparation.md`, `monde_antifer.md`, `.claude/agents/monde_s57.md` ; `docs/30_monde.md` § 7.2–7.6, 7.8.1, 7.13.2, 0.32.0, questions ouvertes ; journaux `monde_port_2000_preparation`, `_fiche_sources`, `_squelette`, `_plan_shom` ; `config/zones/port_2000.toml` ; `outils/monde_s57/`, `outils/monde_socle/telecharger.py`, `outils/monde_3d/generer.py`, `maree/` ; sources : OSM, IGN, SHOM, MBTiles et maquette d'ETDEL, NGA Pub 114 et 191, bibliothèque, `registre.csv`.
**Documents utiles** : plan du SHOM au niveau 10 sur Antifer (mentions, ZH du cartouche) ; Instructions nautiques du SHOM ; HAROPA, caractéristiques nautiques d'Antifer.

## Relecture de l'agent principal (15/11/2026)
- Copie de travail propre après la tâche (`git status` vide), aucun `build/`.
- **Rejoué par moi** (`scratchpad\controle\rejeu.py`, grille de 25 m) : contours A, B et C valides, horaires, chacun dans son rectangle ; surfaces 1 383, 1 940 et 3 551 ha ; 24, 40 et 77 tuiles ; ZH et PM95 du monde identiques au compte rendu (B : ZH −4,559 à −4,514, PM95 +3,198 à +3,279) ; 16,3 km du patch du Havre et 17,2 km de celui de Port 2000 ; ligne RAM « Le Havre-Antifer (Terminal pétrolier) » relue (NM 4,87, PMVE 8,10, PBMA 0,44, ZH à −4,41 IGN69).
- **Lu dans le code** (commit 7149c69) : `squelette` ne connaît de digue que `man_made=breakwater` ou `groyne` (l. 14, 77) ; `fonds.sources` appelle `rasterio.merge.merge` sur la liste des dalles Litto3D, vide ici (l. 211–214) ; `navigation` cherche les deux feux de l'alignement dans `lndmrk` seulement (l. 406) ; dalles de la BD ORTHO et blocs Litto3D écrits en dur dans `monde_socle/telecharger.py`.
- **Vues regardées** : les deux, lisibles et légendées ; rangées en `captures\monde_antifer\contours_proposes.png` et `port_sources.png`, envoyées à ETDEL.
- **Non revérifié par moi** : parts de couverture des sources, comptes de l'inventaire, lecture des Pub 114 et 191, longueur de la digue et surface du plan d'eau (zones tracées à la main par l'agent), l'essai à blanc de `squelette`.
- **Décisions demandées à ETDEL** : contour ; zéro du port ; BD ORTHO à 20 cm ; qui fait les changements d'outil (ce chantier n'a pas le droit de toucher `outils/monde_s57/`). Litto3D : je propose de ne pas le télécharger (voir `monde_antifer.md`).
