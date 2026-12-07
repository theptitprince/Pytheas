<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_estuaire_squelette (chantier seine, étape 3) -->
# Seine, estuaire : squelette terre/mer, étape 3 (15/11/2026)

Aucun commit. Modifiés : `config/zones/seine_estuaire.toml` (non suivi), 2 lignes de `outils/monde_socle/telecharger.py`, 1 ligne de `sources/registre.csv` ; écrits : `maitres/seine_estuaire/maitre.gpkg`, `build/apercus/seine_estuaire/`, `Monde/sources/telechargements/ign_bd_ortho/seine_estuaire/`. Scripts : `scratchpad/seine_estuaire/sq/`.

**Limite reculée** (sommets 27 et 30 gardés ; 28 et 29 remplacés par 17 sommets) : sur la route qui borde au Sud la zone portuaire et la zone d'activités de Honfleur (axe relevé sur la BD ORTHO, en travers sur le LiDAR HD : médiane par côté 4,8 à 6,4 m NM, 4,1 m au plus bas dans un fossé), puis la friche jusqu'au sommet 27. **+44,7 ha** (2 093 → 2 137 ha), **39 bâtiments BD TOPO** pris (9,9 ha), aucun coupé (le plus proche à 6,9 m), 4 hangars d'OSM absents de la BD TOPO dedans aussi. Pas de route ni de parcelle entre les deux rangs de hangars du terminal (0,5 à 20 m) : le second rang entre avec le premier. Dalles BD ORTHO : les mêmes 135.
**Niveaux** : site « Le Havre » repris de `port_2000.toml` (zh −4,79, pm95 3,15, nm_ign69 0,585, pbma_nm −4,66, zh_carte −4,96) ; mesures gardées en commentaire. Écarts dans le contour : surface ZH 4,7 à 20,1 cm sous la fiche (18 en médiane), PM95 −0,5 à +3,1 cm ; NM +5,5 cm face à la Balise A, −6,6 cm face à Honfleur ; zh_carte à 0,5 cm à la Balise A ; PBMA −9,5 cm (Balise A), +27 cm (Honfleur).
**BD ORTHO 20 cm** : 135 dalles, 44,9 Mo (HTTP 400 passagers du service, relances de l'outil) ; lignes `SEINE_ESTUAIRE = …` (après `PORT_2000`) et `*[("ign_bd_ortho_seine_estuaire", …)]` (après `ign_bd_ortho_port_2000`) ; registre : `ign_bd_ortho_seine_estuaire`, 135 fichiers, 44 885 932 o.

**Squelette** (107 objets) : LNDARE 33 (152 ha de terre), COALNE 43 (8,3 km), SLCONS_L 30 (5,9 km de contour terre, 22 km de digues en ligne), SLCONS_A 1 ; 15 corrections, 5 ouvrages ajoutés, 22 cotes `[terre_pleins]` de 4,05 à 6,45 m.
- **Rive gauche** : talus d'enrochement continu, SLCONS CATSLC 8 ; OSM y est en crête (mur, route) : pied relevé sur la BD ORTHO à 20 cm (bord côté eau des blocs, texture, profils tous les 10 m), 18 à 30 m au large d'OSM en médiane ; cotes de crête 4,05 à 5,60 m (6,45 sur 44 m). **Quai en Seine** : trois appontements, CATSLC 6, 5,10 / 5,10 / 5,65 m, nom d'après l'adresse OSM (`addr:street`). **Digue Sud de l'Estuaire** : CATSLC 8, nommée, 4,80 m. Plage de sa tête : COALNE à la courbe de la PM95.
- **Rive droite** et îlot : pré salé, COALNE à la courbe de la PM95 (criques en anses étroites) ; crique entière dedans. Îlot du Ratier : perré, CATSLC 8 (OSM : épi), 5,25 m.
- **Pont de Normandie** : pylône Sud et culées à terre ; socle du pylône Nord en eau, ajouté en terre SLCONS (contour relevé sur la BD ORTHO), 4,35 m ; piles du viaduc d'accès Nord sur l'estran, pont et pylônes : étape 7.
- **Fermetures** : avant-port, pied des deux musoirs jusqu'à la limite ; canal de Retour (buse) et ruisseau : aucune eau dans le patch, la terre passe d'un trait.

**Digues submersibles** (cote NM / face à la PM95 ; toutes au-dessus du ZH du monde : couvrent et découvrent, `WATLEV` 4) :
- Digue Basse du Nord (OSM, 10,9 km) : mesurée seulement de 613 400 à 614 200, crête +0,70 (−2,45) ; ailleurs sans LiDAR HD (603 924 à 608 293, 609 674 à 612 350) ou eau du vol. **OSM décalé de 25 à 33 m des blocs** de 609 000 à 612 400 et de 614 000 à 614 850 (BD ORTHO, crête du LiDAR).
- Digue du Ratier (OSM, 6,25 km), d'Ouest en Est : −2,25, −1,95, −1,55, −1,50, −1,30, −1,25, −1,35, −0,75, −0,50 (−5,40 à −3,65).
- Ajoutées par `[[squelette.ouvrages]]` (CATSLC 7, « submersible » dans INFORM) : 0901 prolongement Nord +0,90 (−2,25), 0902 sans cote (crête sous l'eau du vol, −2,4), 0903 −1,50 (−4,65), 0904 prolongement Ratier −0,60 (−3,75), 0905 « Digue du Ratier » (dyke) −0,15 (−3,30).
- Digue Est du pont (OSM) : +0,95 à +1,50 (−2,20 à −1,65).

**Contrôles** : tous `ok` (gabarit, identifiants, géométries, sommets partagés, COALNE/SLCONS, digue et sa terre, cotes de la fiche). Sous la PM95 : 0901, 0903, 0904, 0905 ; sans cote : 0902 et les 4 digues en ligne d'OSM. Terres sans LiDAR HD : 0 % ; les 5,6 % de l'étape 1 sont la Digue Basse du Nord (13,4 ha sur ±10 m de l'axe).

**Ce que l'outil ne sait pas faire pour un fleuve** (rien n'a été modifié) : une digue en ligne n'a ni cote ni correction de la fiche (CATSLC, nom, tracé) ; `man_made=dyke` n'est pas lu ; aucune table ne porte `WATLEV` ; une cote `nan` d'ouvrage fait réécrire le maître à chaque passe. Voie proposée, dans `outils/monde_s57/squelette.py` (une dizaine de lignes) : boucle des digues en ligne, cote par `crete(ligne.buffer(8))` et `corrige()` par voie comme les digues en surface (CATSLC 7, nom, `ligne` de remplacement pour retracer la Digue Basse du Nord), clé `watlev` lue par `corrige()` et `ajouter()`, `dyke` dans `CATSLC`.
**Douteux, non vérifié** : pied = bord des blocs à la marée de la photo (le vrai pied peut être sous l'eau) ; bande de 15 m à la cote de crête sur un talus de 20 à 30 m ; 6,45 m (614 353 à 614 397, marchandises ?) ; pré salé dentelé (alternative : trait OSM) ; nom « Quai en Seine » ; 0901 près d'une eau du vol à +1,4 ; plan du SHOM non ouvert.
**Vues** (`D:\CLAUDE_CODE\_SIMU\captures\monde_seine\`) : `estuaire_squelette_ensemble.png`, `estuaire_squelette_digues.png` (5 secteurs), `estuaire_squelette_honfleur.png`, `estuaire_squelette_pont_est.png` ; aperçus de l'outil `chantiers\seine\build\apercus\seine_estuaire\*.jpg`.

## Références
### Documents utilisés
- `.claude/taches/monde_seine_estuaire_squelette.md`, `.claude/agents/monde_s57.md` ; journaux `monde_seine.md`, `monde_seine_estuaire_fiche_sources.md`, `monde_port_2000_squelette.md`.
- `docs/30_monde.md` : § 7.3.4, 7.4.1, 7.5.1, 7.6.1 à 7.6.3, 7.8.1, question ouverte 11.
- `config/zones/port_2000.toml` (`[niveaux]`, `[[squelette.corrections]]`, `[[plans_eau]]`, `[terre_pleins]`) ; `outils/monde_s57/squelette.py`, `bati.py`, `fonds.py` ; `outils/monde_socle/telecharger.py`, `registre.py`.
- Sources : OSM (02/11/2026) ; IGN LiDAR HD (MNT et MNS à 1 m), BD ORTHO à 20 cm (15/11/2026) et du décor, BD TOPO (bâtiment) ; SHOM RAM 2025 ; surfaces `maree/ZH`, `maree/PM95`.
### Documents utiles
- Cartes du SHOM 6683 et 7420 (pied et cote des digues, nom des quais de Honfleur) ; OHI S-57 éd. 3.1 (SLCONS : CATSLC, WATLEV) ; UOC 4.4.0 ; HAROPA (ouvrages d'endiguement de l'estuaire).

## Relecture de l'agent principal (15/11/2026)
- Rejoué : `python -m outils.monde_s57.squelette seine_estuaire` garde le maître, tous ses contrôles passent ; 107 objets (30 `SLCONS_L`, 1 `SLCONS_A`, 33 `LNDARE_A`, 43 `COALNE_L`) ; sans cote : `SES-SLCONS-0023` à `-0026` et `-0902` ; sous la PM du coefficient 95 : `-0901`, `-0903`, `-0904`, `-0905`. Diff du dépôt : deux lignes dans `outils/monde_socle/telecharger.py`, deux lignes au registre, la fiche et le maître nouveaux ; rien d'autre. 135 dalles de BD ORTHO à 20 cm sur le disque.
- Vues regardées : ensemble, digues, Honfleur. Limite reculée sur la route, aucun bâtiment coupé ; trait de la rive gauche au pied de l'enrochement ; trois appontements du quai.
- **Le gel 1 n'est pas présentable pour les digues** : la digue basse du Nord et la digue du Ratier, lignes d'OSM, sont au maître sans cote, et la vue montre la digue basse du Nord d'OSM à côté des blocs sur plusieurs kilomètres. L'outil ne sait ni coter ni retracer une digue en ligne ; le changement est dans `outils/monde_s57/squelette.py`, hors du périmètre de cette session : à décider par ETDEL.
- Non revérifié : les cotes des digues et des terre-pleins, le pied de l'enrochement secteur par secteur, la vue du pont et de la limite Est.
