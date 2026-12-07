<!-- ETDEL © 2026 — plan de la tâche monde_base_par_lot_plan (agent monde_s57) -->
# Base reprise d'après les maîtres, par lot : plan (18/11/2026)
Lecture seule de `chantiers\3D` (ca234c9 + toile non commitée) ; `build/monde` non lu ; seuls calculs : scratchpad `base_lot\borne.py` (borne de l'estran rejouée d'après `derives.deriver` l. 233-324, zone par zone), carroyage des fenêtres par `pyramide.tuiles_du_contour`. Aucun lot n'existe dans le code aujourd'hui : la base est une fenêtre (`base.toml`, un maître, un MNT à empreinte, `XX3SEINE`) qui coupe 4 tuiles de 9 (255/174 33 %, 256/174 41 %, 256/175 15 %, 255/175 le reste) ; les trois maîtres sont dans `9/256/174`.

## 1. Borne de l'estran
- **Aujourd'hui** (`derives.py` l. 322-325) : borne = ⌊10 · min(min sur l'eau de ZH − PM95, min sur l'eau de ZH − MNT)⌋ / 10 ; l. 401-407 arrêtent si une DEPARE est plus profonde que le MNT. Lecteurs du DRVAL1 de l'estran : `derives` (l. 324, 405), `recette.carte_fond`, plancher de la toile (`grilles.py` l. 160-175), `base_couture` (estran comparé comme tel).
- **Pourquoi c'est faux avec des terres fines** : le second terme prend toute terre posée sous l'eau de la carte. Une terre de MNT fin sous l'eau OSM de la base (12,2 m, pylône du pont de Normandie) porte H à 17,2 m (129 m contour compris) alors que le marnage de la base vaut 8,19 m (min de ZH − PM95 sur son eau, mesuré). Une maille au-dessus de la PM95 n'est pas un estran : c'est une terre que le trait de côte n'a pas.
- **Règle** (UOC éd. 4.4.0 § 5.4.3 et S-57 App. B.1 annexe A, fig. 6 note (a), tels que les cite `derives` l. 288-289 ; texte non relu ici) : estran DRVAL1 = −H, H = hauteur du trait de côte (PM95, § 7.3.4) au-dessus du ZH, DRVAL2 = 0. Au lieu : base −8,2 ; Le Havre, Port 2000, Seine −8,0 (7,94 m) ; essai −3,5.
- **Mesuré** (`borne.py`) : base, Port 2000, `seine_estuaire`, essai : borne = marée seule. Le Havre −8,5 : 4 mailles sous un `SLCONS_A` en eau, 8,40 m au-dessus du ZH (vers 603 678 / 471 712). Dérivés de `build/derives` : base −8,2, le_havre −8,5 (U5 et U4), port_2000 −8,0 (U5 et U4), essai −3,5 : concordants.
- **Plus petite correction** : l. 324, second terme sur `profondeur[en_eau & ouvrage]` (tableau `ouvrage` de l. 266, `initial=inf`). Borne inchangée partout : **mêmes octets** pour `XX5LEHAV`, `XX4LHAPP`, `XX5P2000`, `XX4P2APP`, `XX3SEINE`, essai. Une terre sans ouvrage sous l'eau s'arrête alors à l. 405 (trait de côte et MNT contradictoires, à corriger au maître) au lieu de fausser la borne. Variante stricte (marée seule) : Le Havre −8,0, `XX5LEHAV` et `XX4LHAPP` rééditées, l. 405 sans les mailles d'ouvrage.
- Nécessaire, pas suffisant : sous R3 sans lot, cette correction transforme la fausse borne en arrêt sur chaque terre fine. Le remède est le trait de côte de la base pris aux maîtres (§ 2).

## 2. La base par lot
- **Lot** : la fenêtre de la base qui porte le port (aujourd'hui `base`, cellule `XX3SEINE`), pas une tuile de 9 : aucun outil ne connaît la tuile de 9 comme lot, et `grilles` lit une base par zone (empreinte). Recoupage sur les tuiles de 9 : avec la base étendue (choix C2).
- **À l'ajout d'un port** (maître gelé) : dans son contour, la base prend du maître la terre (`LNDARE_A`, et les ouvrages en surface selon C4) et le relief (maille de 25 m = règle `_agreger` de `grilles` sur 5 × 5 mailles de F5 : majorité terre ou eau, moyenne de ce côté) ; hors des contours, maître et MNT de la base au bit. Refaits : maître et MNT de la base (empreinte de la fiche), dérivés de bande 3, `XX3SEINE` (édition + 1), grilles et `terrain.glb` des tuiles de la zone et des 11 et 9 qui lisent la base près du contour, `fonds_25` de la tuile de 9 du lot. Ne bougent pas : les autres fenêtres et leurs cellules, les maîtres et leurs cellules, F5.
- **Ordre** : maîtres gelés → lot (`base_terre`, puis `base_fonds`) → `grilles` → `monde`, `donnees_moteur` → dérivés et cellules (base comprise) → recette → `paquet`. Sans toile, `grilles` ne lit plus les dérivés de la base : le cycle carte → plancher → monde disparaît.
- **Toile** : à retirer si l'étude (E1) montre le lot au moins aussi bon (critères en E1) ; sinon gardée sur le reste. **Base à 25 m du moteur** : `fonds_25` reste le MNT de la base au bit, qui porte alors le maître agrégé dans le contour (le 15 et le 13 y répondent avant lui). **Recette** : `fonds_du_monde` relit le MNT de la base, donc suit le lot sans règle nouvelle ; sans toile, rien à lui porter (aujourd'hui la toile n'y est pas : 110 883 nœuds hors règle).

## 3. Étapes (agent, modèle ; contrôle ; parallèle)
- **E1 Étude chiffrée, scratchpad seul** : lot composé en mémoire (terre des maîtres gelés, MNT agrégé), grilles sans toile, carte de la base rejouée (borne corrigée) ; marche au contour au 15 et au 13 par classe (mer, `LNDARE_A`), carte > fond (maille, moteur), localisation des 39 côtés `LNDARE_A` ; reprendre `journal\raccord_etude\r3lib.py`, `toile.py`. `monde_s57`, Opus. Fait si : tableau lot / toile ; critère d'adoption : au 15 p95 ≤ 0,19 m et > 1 m ≤ 47, au 13 > 1 m ≤ 209, carte > fond 0. Parallèle à E2.
- **E2 Borne de l'estran** (`derives.py` l. 324). `monde_s57`, Sonnet. Fait si : dérivés de le_havre, port_2000, base, essai et leurs cellules aux mêmes SHA-256 qu'avant.
- **E3 Terre du lot** (`outils/monde_socle/base_terre.py`, option `--lot`, `config/zones/base.toml`). `monde_s57`, Opus (topologie). Fait si : contrôles de `base_terre` ; au contour, chaque bout de côte a son pendant à `SEUIL_COTE` (règle de `base_couture`) ; sommets partagés ; mêmes octets à la relance.
- **E4 Relief du lot** (`base_fonds.py` : `terre_de` l. 138, `main` l. 309-345 ; empreinte de la fiche). `monde_s57`, Sonnet, après E3. Fait si : hors contours le MNT au bit ; dans les contours chaque maille = agrégat recalculé ; mêmes SHA-256 à la relance.
- **E5 Grilles** (`grilles.py` : assert l. 112 pour la règle du maître dans les contours ; toile ôtée si E1 l'admet). `monde_3d`, Sonnet, après E4. Fait si : `--controle` passe, `fonds_25` = MNT du lot au bit. Parallèle à E6.
- **E6 Carte de la base** (`derives`, `exporteur`, `[s57]` de `base.toml`, édition 2). `monde_s57`, Sonnet, après E2 et E4. Fait si : 18 « ok » de `derives`, `exporteur.controler`, borne −8,2.
- **E7 Recette** (`recette.py` : carte de la base jugée aussi dans les contours si C5). `monde_recette`, Sonnet, après E5 et E6. Fait si : `recette --monde` sans écart carte/fond, preuve `--monde` relève ses défauts injectés.
- **E8 Production et essai** (`monde`, `donnees_moteur --monde`, `paquet --monde`). `monde_3d`, Sonnet. Fait si : mêmes octets à la relance, verdict CONFORME, maquette grise essayée par ETDEL.
- **E9 Contrat** (§ 7.5.2 « la base ignore les ports », § 7.12.1 eau de la base et toile, questions 27 et 34) : agent principal, après E1 puis après E8.

## 4. Risques, inconnues ; choix d'ETDEL
- **Les 39 côtés `LNDARE_A`** (médiane 10,04 m) : si la terre OSM est hors du contour, le lot ne les ôte pas. Levée : E1 les situe ; sinon contour retouché (validé par ETDEL) ou toile gardée là.
- **PM95** : maîtres à 3,15 m, base à la PM95 du lieu (2,72 à 3,77 m ; 3,17-3,18 vers la Seine) : une terre de maître entre les deux trahit l'assert de `grilles` l. 112. Levée : règle du maître dans les contours (E4, E5).
- **Mailles de 25 m à cheval sur un contour** : marche résiduelle sous la maille, non chiffrée (E1). **Bassins sans maître** restent secs à la PM95 (contrôle PM95, Q2) : le lot n'y change rien. **Durée** : une fenêtre entière refaite par port (dérivés de la base 10 à 13 min, mesure de l'étude du raccord).
- **C1** Lot ou toile seule ? Défaut : E1 d'abord, lot si ses critères passent.
- **C2** Lot = fenêtre existante ou tuile de 9 ? Défaut : fenêtre ; tuiles de 9 avec la base étendue.
- **C3** Borne : mêmes octets (terme d'ouvrage) ou stricte (Le Havre réédité) ? Défaut : mêmes octets ; stricte à l'édition 4 du Havre.
- **C4** Ouvrages en surface des maîtres dans la carte de la base : terre ou `SLCONS` ? Défaut : terre (la base n'a pas d'ouvrage) ; la borne reste celle de la marée (−8,2).
- **C5** Carte de la base dans les contours : jugée (carte ≤ fond) ou non comme aujourd'hui ? Défaut : jugée.
- **C6** `seine_estuaire` (non validé ; 164 des 204 côtés > 1 m au 13 du contrôle PM95) : dans le lot dès maintenant ou après son gel ? Défaut : après son gel.

## 5. Si on n'y va pas
La toile seule (T1b, deux passes) : au 15, médiane 0,04 m, p95 0,19 m, 47 côtés > 1 m dont **39 sur une terre de la base face à l'eau du maître** (médiane 10,04 m) et 8 en mer ; au 13, 209 (164 des 204 du contrôle PM95 sur `seine_estuaire`) ; carte de la base > fond : 0. Restent : la toile à porter dans `fonds_du_monde`, la dépendance des grilles aux dérivés de la base, les bassins secs ; E2 se fait quand même.

## Références
### Documents utilisés
`.claude/taches/monde_base_par_lot_plan.md` ; `CLAUDE.md` ; `docs/30_monde.md` § 7.5.1, 7.5.2, 7.8.1 (étapes 8 à 12), 7.8.2, 7.12.1, questions 27 et 34 ; `docs/90_organisation.md` § 14.1 ; journaux `monde_pyramide_raccord_etude.md`, `monde_pyramide_toile.md`, `monde_pyramide_controle_pm95.md` ; Monde : `outils/monde_s57/derives.py`, `outils/monde_socle/base_fonds.py`, `base_terre.py`, `base_couture.py`, `outils/monde_3d/grilles.py`, `pyramide.py`, `config/zones/base.toml`, `le_havre.toml`, `port_2000.toml`, `config/monde.toml`, `build/derives/*/derives*.gpkg`.
### Documents utiles
OHI S-57 éd. 3.1, App. B.1 (UOC éd. 4.4.0, § 5.4.3, DEPARE et DRVAL1 de l'estran) ; journaux `raccord_etude\` (`r3lib.py`, `toile.py`, `combo.py`) ; shapely, rasterio, numpy.
