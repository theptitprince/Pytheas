<!-- ETDEL © 2026 — journal de la tâche monde_base_extension_outils -->
# Base : extension, étape A — outils à plusieurs fenêtres, fiches, téléchargements (agent `monde_socle`, 15/11/2026)

Copie de travail `chantiers\base`, branche `chantier/base` (`0e9caf7`). Rien de commité, aucun `git stash`, aucune fenêtre à l'écran. Ajout de la session principale en cours de tâche (décision d'ETDEL du 15/11/2026) : les trois fenêtres du large A2, B2, D3 entrent dans l'extension ; faites (fiches, bords communs, essais à blanc).

## 1. Outils

| Fichier | Lignes (+/−) | Nature |
| --- | --- | --- |
| `outils/monde_socle/base_terre.py` | 52 / 24 | `--zone` (défaut `base`) ; `fenetre_de` : `[fenetre]` de la fiche, à défaut `[fenetre_demarrage]` ; rectangle à `MARGE_RECTANGLE` = 100 m au moins (redonne celui de la baie de Seine) ; `relecture` : tables `[relecture].apercus/points/profils/patchs` de la fiche, à défaut celles de la baie de Seine écrites dans l'outil (code `BASE`), aucune pour une autre fenêtre ; `terres_de` : fenêtre sans trait de côte = aucune terre (sinon `squelette.terre_mer` s'arrête sur une liste vide) ; tables `LNDARE_A` et `COALNE_L` toujours présentes (vides) ; docstrings. |
| `outils/monde_socle/base_fonds.py` | 54 / 35 | `--zone` ; `[sources].relief` dossier ou liste (`dossiers_relief`) ; fenêtre, aperçus, points, profils, patchs par `base_terre` ; fenêtre sans terre : ni relief ni niveau moyen IGN69 (aucun site des RAM exigé), parts de comblé sans division par zéro, `max(initial=0)` sur les mailles relevées et rabaissées, pas de figure de profils sans profil ; `[mnt].empreinte` : contrôle bloquant, sinon l'empreinte est donnée « à reporter dans la fiche » ; import `squelette` retiré (plus employé). |
| `outils/monde_socle/telecharger.py` | 8 / 1 | ligne `osm_geofabrik_picardie` ; `COINS_BASE` (dalles `[sources].relief_dalles` des fiches `base_*.toml`, une fois chacune) et lignes `ign_rge_alti_base` par centre de dalle, comme Port 2000 ; contrôle ajouté (167 dalles, aucune des 49 de la baie de Seine, noms des fichiers = coins des fiches) ; le contrôle table/registre calcule `pieces` une fois par ligne (il appelait `pieces` pour chaque fichier présent et chaque ligne du jeu : plusieurs minutes avec Port 2000 et les 167 dalles, 4 s maintenant, même résultat). |
| `.gitignore` | 3 / 0 | `/maitres/base*/mnt_maitre.tif` et son commentaire. |
| `config/zones/base.toml` | 3 / 0 | `[mnt].empreinte` du MNT de base. Pas de `[fenetre]` (le défaut suffit). |

Une vingtaine de lignes étaient prévues : il y en a environ 45 de code (le reste : docstrings et commentaires), dont une dizaine pour les fenêtres sans terre demandées en cours de tâche. `git rm --cached maitres/base/mnt_maitre.tif` fait, fichier gardé sur le disque.

## 2. Non-régression de la baie de Seine

`python -m outils.monde_socle.base_terre` puis `base_fonds` (zone par défaut) avec les outils modifiés : tous les contrôles passés, mêmes mesures qu'avant (5 terres, 79 côtes ; 8 sites des RAM ; estran 69,43 km²), MNT 232 s.

| Fichier | Avant | Après |
| --- | --- | --- |
| `maitres/base/maitre.gpkg` | `c077600512a8bade7149dea76a025cd1a010b588f6ba09867a46fd02026a2346` | identique |
| `maitres/base/mnt_maitre.tif` | `af6a04d95599712f3a472080d2a411014a625c287d650e50e2a9f6f1a9bbc29d` | identique, contrôlé par l'outil (« MNT à l'empreinte de la fiche ») |

## 3. Fiches (onze, `config/zones/base_<lieu>.toml`)

| Rapport | Zone | Code | Cellule | Fenêtre | Rectangle (m Lambert Manche) | Marge mini | Extraits OSM (`date_osm`) | Dalles nouvelles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | `base_cherbourg` | BCHE | XX3CHERB | 2°06' O–1°18' O × 49°20'–49°45' N | 444–503 km × 453–501 km | 284 m | basse Normandie (20261102) | 25 |
| B1 | `base_bessin` | BBES | XX3BESIN | 1°18' O–0°24' O × 49°15'–49°45' | 502–569 × 444–501 | 397 | basse Normandie (20261102) | 23 |
| C2 | `base_fecamp` | BFEC | XX3FECAM | 0°24' O–0°30' E × 49°45'–50°15' | 566–633 × 500–558 | 418 | haute Normandie (20261102) | 2 |
| D2 | `base_dieppe` | BDIE | XX3DIEPP | 0°30' E–1°24' E × 49°45'–50°15' | 630–698 × 501–560 | 613 | haute Normandie (20261102) | 22 |
| E2 | `base_somme` | BSOM | XX3SOMME | 1°24' E–2°18' E × 49°45'–50°15' | 694–762 × 503–562 | 122 | haute Normandie, Picardie (20261101) | 42 |
| E3 | `base_boulogne` | BBOU | XX3BOULO | 1°24' E–2°18' E × 50°15'–50°45' | 692–760 × 559–618 | 157 | Picardie, Nord-Pas-de-Calais (20261101) | 49 |
| E4 | `base_calais` | BCAL | XX3CALAI | 1°25' E–2°18' E × 50°45'–51°15' | 691–757 × 614–674 | 674 | Nord-Pas-de-Calais (20261102) | 24 |
| F4 | `base_dunkerque` | BDUN | XX3DUNKE | 2°18' E–2°34' E × 50°45'–51°15' | 753–776 × 617–675 | 430 | Nord-Pas-de-Calais (20261102) | 9 |
| A2 | `base_large_cherbourg` | BLCH | XX3LCHER | 2°06' O–1°18' O × 49°45'–50°15' | 444–503 × 499–556 | 113 | basse Normandie (20261102) | — |
| B2 | `base_large_barfleur` | BLBA | XX3LBARF | 1°18' O–0°24' O × 49°45'–50°15' | 502–568 × 499–557 | 377 | basse Normandie (20261102) | — |
| D3 | `base_large_somme` | BLSO | XX3LSOMM | 0°30' E–1°24' E × 50°15'–50°45' | 629–695 × 557–615 | 110 | haute Normandie, Picardie (20261101) | — |

Chaque fiche : `[zone]`, `[fenetre]`, `[emprise]` (rectangle et contour calculés par `base_terre.fenetre_lambert` et la règle de marge, puis relus et contrôlés par `base_terre.emprise_de` : limite et rectangle « ok » pour les onze), `[echelles] u3 = 180000`, `[s57]` (cellule, édition 1, date 2026-11-15), `[mnt] pas_m = 25` sans empreinte (donnée à la première production), `[sources]` (osm, `date_osm`, relief, `relief_dalles`, large, large_pbma, ram), chaque ligne commentée de sa source. Fenêtres du large : `relief = []`, pas de `relief_dalles`. Dalles : méthode du rapport de préparation (tuiles de 1 km de terre française d'après le MNT de façade, coupées par la fenêtre ; script de mesure hors dépôt) ; 167 au total, F4 à 2°34' E donne les mêmes 9 dalles qu'à 2°33'.

**Bords communs** (sommets de chaque contour posés à moins de 1 cm du bord de l'autre, comparés au centimètre), 24 paires voisines, baie de Seine (C1) comprise :
- bords de parallèle, tous les sommets communs identiques : C1|C2 109, A1|A2 97, B1|B2 109, D2|D3 109, E2|E3 109, E3|E4 107 (E4 commence à 1°25', sommet de densification de E3) ;
- bords de méridien, deux sommets communs identiques : C1|B1, C2|D2, C2|B2, D2|E2, E3|D3, E4|F4, A2|B2 ;
- coins seuls, un sommet commun identique : C1|D2, C1|B2, A1|B2, B1|C2, B1|A2, C2|D3, D2|E3, E2|D3, E3|F4 ;
- **une seule exception, A1|B1** (méridien 1°18' O, 46,3 km communs) : un sommet commun (49°45' N) ; le coin Sud-Est de A1 (49°20' N 1°18' O) n'est pas un sommet de B1, il est posé sur son côté droit à 4,9 mm (méridien droit en Lambert Manche, arrondi au centimètre). Jonction en T, laissée : la rendre exacte demanderait un sommet de plus sur le méridien Ouest de B1, donc du code dans `fenetre_lambert`.

## 4. Fenêtres sans terre (A2, B2, D3) : essais à blanc

Essais par un script hors dépôt qui détourne `MAITRES` et `BUILD` vers `build\essai_blanc` (retiré ensuite ; rien dans `maitres\`).
- `base_fonds` : passe pour B2 et D3 (MNT tout en mer, 0 maille de terre, 100 % MNT de façade, tous les contrôles ; D3 sans aucun site des RAM à 20 km). Empreintes à blanc, pour mémoire : B2 `6bb9da71…cd5c`, D3 `8d41d6d7…f53a`.
- `base_terre` : maître écrit (0 terre, 0 côte, aperçus faits), contrôles du gabarit, des identifiants, des géométries et des limites passés, puis **arrêt dans `outils/monde_s57/maitre_essai.py`, `controler_maitre`, ligne 330** : `np.concatenate` d'une liste vide sur le bord des terres quand le maître n'en a aucune (`ValueError: need at least one array to concatenate`). Hors périmètre : rien modifié. Remède à demander au propriétaire : `contour` vide quand `terres` l'est (une ligne). Contrôle fait sur A2 et B2 et D3.
- Non essayés (dérivés et export) : à la lecture, `derives.py` et `exporteur.py` font des `union_all` de listes éventuellement vides (sans erreur) ; `derives.isobathes` et `exporteur` ligne 431 font des `np.concatenate` de listes qui ne sont vides que sans aucune isobathe ni ligne, pas le cas en mer ouverte. À vérifier au premier passage d'une fenêtre du large.
- Essai à blanc de `base_terre` sur B1 (fenêtre côtière nouvelle) : passe (10 terres, 959,63 km² ; 75 côtes, 142,187 km ; tous les contrôles).

## 5. Téléchargements

`python -m outils.monde_socle.telecharger osm_geofabrik_picardie ign_rge_alti_base`, en arrière-plan, dans une boucle de relance (jusqu'à onze passes) : **une seule passe, aucune coupure**, de 18 h 07 à 18 h 27, « contrôles passés ».
- `osm_geofabrik/picardie-261101.osm.pbf` : 133 419 490 octets ; en-tête du PBF : données du 2026-11-01T21:21:36Z.
- `ign_rge_alti/base/` : **167 dalles** (toutes celles des fiches), 2,672 Go, chacune de 16 000 000 octets, 167 `.hdr`, aucun `.partiel`.

Contrôles :
- part sans donnée : 18,8 % en moyenne, médiane 0 % ; 13 dalles à plus de 90 % sans donnée (bord de côte). Valeurs de bord rééchantillonnées (entre −1000 et −50 m) dans 56 dalles, comme pour la baie de Seine (`LISIERE` de `base_fonds` les écarte) ; aucune valeur au-dessus de 300 m.
- **une dalle toute sans donnée, `400000_6940000`** (49°29'–49°35' N, 1°08'–1°00' O, au large de Saint-Vaast) : retenue par la tuile de 1 km des îles Saint-Marcouf (3 % de terre), à cheval sur la limite de dalle, les îles étant dans la voisine `390000_6940000`. Expliquée, gardée (16 Mo) ; à retirer de `base_bessin.toml` et du disque si la session principale le préfère.
- altitudes (pixel de 5 m, m NGF-IGN69), positions OSM : cap Gris-Nez, hameau (node/1227685685) 43,59 ; Ault, point de vue (node/1839019936) 40,46 ; bois de Cise (node/443767427) 52,57 ; Le Tréport, ruines de l'abbaye Saint-Michel (node/11207312647) 37,25 ; Le Tréport, port (node/1446938717) sans donnée (eau du port) ; Nez de Jobourg, table d'orientation (node/8985899875) 113,74 ; Jobourg, mairie (node/2995714033) 171,16. Plausibles : plateaux de falaise de quelques dizaines de mètres en Picardie et dans le Boulonnais, plateau de la Hague bien plus haut, rien dans l'eau du port.
- trait de côte en baie de Somme (voies `natural=coastline` de 1,45° à 1,75° E, 50,10° à 50,32° N, fusionnées) : sans l'extrait Picardie, 8 bouts libres ; avec lui, une seule ligne, **aucun bout libre**.

## 6. Registre

Deux lignes ajoutées à `sources/registre.csv` (mêmes colonnes et même forme que `ign_rge_alti_baie_de_seine` et `osm_geofabrik_haute_normandie`), puis `python -m outils.monde_socle.registre` : voir le résultat ci-dessous.

- Sortie : « 55 jeux, 14574 fichiers, 19.58 Go ; 4 dossiers hors région ; lignes changées : ign_rge_alti_base (nouveau), osm_geofabrik_picardie (nouveau) » ; `git diff --stat sources/registre.csv` : 2 insertions, aucune autre ligne changée (toutes les empreintes recalculées identiques).
- `ign_rge_alti_base` : 167 fichiers, 2 672 000 000 octets. `osm_geofabrik_picardie` : 1 fichier, 133 419 490 octets, `a17cfd6739f8a235db07cef4c37294b0142c1fffea13e0d51fd8633f93fe0ea3`.
- **Le contrôle final de `registre.py` échoue, le registre étant déjà écrit** : `sources\telechargements` (commun à toutes les copies de travail) contient cinq dossiers d'autres sessions, inscrits dans leurs propres chantiers et pas dans celui-ci : `ign_lidar_hd_antifer`, `ign_lidar_hd_antifer_rectangle`, `ign_lidar_hd_seine_estuaire`, `shom_raster_marine_seine_estuaire_1m`, `shom_raster_marine_seine_estuaire_5m`. Sans rapport avec cette tâche ; se résoudra à la fusion des registres. Rien touché.

`python -m outils.monde_socle.telecharger` (état) après inscription : `osm_geofabrik_picardie` présent (1/1), `ign_rge_alti_base` présent (167/167), « contrôles passés » (table et registre d'accord).

`git status --short` en fin de tâche : `M .gitignore`, `M config/zones/base.toml`, `D  maitres/base/mnt_maitre.tif` (index seulement), `M outils/monde_socle/base_fonds.py`, `base_terre.py`, `telecharger.py`, `M sources/registre.csv`, `?? config/zones/base_*.toml` (onze).

## 7. Choix et doutes

- `date_osm` = 20261101 pour E2, E3 et D3 (Picardie employée), 20261102 ailleurs ; D2 lit la seule haute Normandie, comme au rapport de préparation (son trait de côte va jusqu'au Hourdel). Pour les fenêtres du large, les extraits listés sont ceux de la côte voisine : ils ne servent qu'à constater qu'aucun trait de côte n'est à moins de 1,5 km.
- `[s57].date` = 2026-11-15 (jour de la fiche) : à reporter au jour de la première cellule si elle se fait plus tard.
- Jonction en T de A1|B1 (4,9 mm) laissée.
- Fenêtres du large : `base_terre` s'arrête dans `controler_maitre` (monde_s57) ; changement d'une ligne à demander à son propriétaire avant de les produire.
- La règle des 100 m de marge laisse 110 m (D3) et 113 m (A2) au plus près.
- `base_fonds` sur une fenêtre nouvelle fusionne à chaque bloc les 216 dalles des deux dossiers (rasterio.merge les ouvre toutes) : plus lent que pour la baie de Seine, non mesuré.
- Pas de points connus ni de profils dans les fiches nouvelles : les points relevés ci-dessus pourront y entrer (`[relecture.points]`) si la session principale le veut.

## Références
Documents utilisés : `.claude/taches/monde_base_extension_outils.md` ; `.claude/agents/monde_socle.md` ; journaux `monde_base_extension_preparation.md`, `monde_base_baie_de_seine.md` ; `docs/30_monde.md` § 7.4.3, § 7.5.1, § 7.11 ; `outils/monde_socle/base_terre.py`, `base_fonds.py`, `telecharger.py`, `registre.py` ; `outils/monde_s57/squelette.py`, `maitre_essai.py`, `gabarit.py` (lecture) ; `config/zones/base.toml`, `port_2000.toml`, `config/region_manche.toml` ; index de Geofabrik (lu à la préparation, 15/11/2026) ; WMS de la Géoplateforme de l'IGN.
Documents utiles : `docs/90_organisation.md` § 14.6 ; `outils/monde_s57/derives.py`, `exporteur.py`.
