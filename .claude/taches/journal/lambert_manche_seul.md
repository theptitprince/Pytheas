# Compte rendu — lambert_manche_seul (E2 ; C1 et C2, 15/11/2026)

Le moteur et les postes calculent maintenant dans le seul Lambert Manche. La transverse de Mercator ne reste que dans le générateur `pytheas/outils/zone_essai.py`, qui produit le `zone.toml` de l'essai. Le travail a été réduit en cours de route sur consigne (quotas) ; ce qui n'est pas fait est listé plus bas. Tout est commité, les deux arbres sont propres. Aucun push ; `main`, les dépôts principaux, `Monde\`, `_SIMU_ESSAI`, `docs\` et `CLAUDE.md` ne sont pas touchés.

## Commits (identité theptitprince, sans mention d'outil)
- Pytheas `chantier/socle` : `a09ddf8`.
- Phileas `chantier/socle` : `94142b7`.

## Fichiers et choix
- **`geo.py`** : `PlanCalcul`, `_coefficients` et GRS80 sont retirés. Il reste `PlanMonde`, qui a ses propres `cap_grille` et `cap_vrai`. `geo_vers_monde`, `monde_vers_geo` et `convergence` ne changent pas : sur 206 points de 45,5 à 51,5° N, les valeurs sont **identiques au bit près** avant et après.
- **`zone.py`** : `_charger` utilise `PlanMonde(centre)`.
  - `[emprise]` est décalée de la projection du centre.
  - `orientation_deg` des plateaux est lue comme un cap vrai et ramenée au cap grille (ψ_g = ψ − γ au plateau).
  - Largeurs et rayons sont lus en mètres du plan.
  - `plan` est toujours dans le message.
  - `_bathymetrie_grille` (format `zone.toml` avec grille, sans zone existante) porte un `shortcut:`.
- **`uniforme.py`** : `convergence_navire` = `geo.convergence(e, n)`. Une position non finie donne NaN.
- **`zone_essai.py`** : la transverse de Mercator y est copiée telle quelle (`PlanLocal`). Le `zone.toml` régénéré a des positions identiques octet pour octet. Seuls deux commentaires changent ([centre], [emprise]), parce qu'ils étaient devenus faux. L'empreinte de la zone change donc.
- **`mesure_charge.py`** : départs comptés depuis le centre de la zone. Un défaut corrigé au passage : `math.degrees` était appliqué à des degrés dans le cap de départ.
- **`protocole.py`, `PROTOCOLE_RESEAU.md`, trames** :
  - `zone.plan` est obligatoire.
  - Les 5 trames `zone_*` et les 18 trames invalides de zone portent maintenant `plan`.
  - Nouvelle trame invalide `zone_sans_plan.json`.
  - Ligne 0.28.0 de l'historique : « compatibles sauf un, signalé ».
- **`essais_j5.py` (E5-4)** : l'écart à l'axe se mesure maintenant perpendiculairement au chenal, et non plus par |n|, car l'axe n'est plus sur le Nord grille. La tolérance (< demi-largeur) est la même ; aucun coefficient touché.
- **Autres** :
  - commentaires des scénarios `essai_*petits_fonds`, `bibliotheque.py` (format), README fr/en (convention, Snyder ajouté) ;
  - `CHANGELOG.md`, section « En cours » ;
  - rendu S-57 de l'essai refait (paquet hors git).
- **Phileas** :
  - `socle/geo.gd` : Lambert seul.
  - `Protocole.Zone` : branche Mercator retirée, `convergence_plan` et `du_monde()` ajoutés ; `plan` est obligatoire à la lecture.
  - `carte_marine.gd`, `couche_champs.gd`, `editeur_zones.gd` (porte la `zone` au lieu de `lat0` et `lon0`), `panneau_environnement.gd` : passent par `Zone`.
  - `ecran_radar.gd` : curseur en navigation plane depuis le GPS.
  - `passerelle_3d.gd` et `verifier_monde_reseau.gd` : une zone du monde est reconnue à son rôle `monde`.
  - **`vue3d/geometrie.gd`** : les sommets du terrain sont calés sur 0,5 m avant `triangulate_delaunay`. Sans cela, la vue 3D de l'essai restait figée : la triangulation de Godot 4.7.2 tourne sans fin sur la Côte Est tournée de 3,56° (vu aussi en coordonnées recentrées). Elle se termine en 1,8 s une fois les sommets calés.
- **Tests (hors git, `chantiers\socle\tests`, à reporter dans `Pytheas\tests`)** :
  - `scenarios/conftest.py` : N0 et E0 comptés depuis le centre de l'essai, plus `BASSE_N/E` et `PROPRE_N/E`.
  - `serveur/conftest.py` : `PROPRE_N/E` et `CIBLE_N/E`, tirés du WGS84 des anciens points locaux.
  - `environnement/conftest.py` : `etat` et `carre` comptés depuis le centre ; `au_vrai` tourne vent, courant et rafale de +γ, pour que les essais s'écrivent en directions vraies.
  - `test_courant_eau`, `test_zones_instructeur`, `test_scenario`, `test_trafic_direct`, `test_feux_trafic`, `test_salle_cabine`, `test_trafic_statut`, `test_deroule` : les positions locales sont remplacées par ces repères.
  - `test_4_7_directions…` : γ < 0 sur l'essai, au lieu de > 0.
  - Aucune tolérance élargie.
  - Nouveau fichier `noyau/test_lambert_seul.py` (4 tests).

## Vérifications (sortie réelle)
- **Suite rapide**, code du chantier (`pytheas.__file__` dans `chantiers\socle`) : `2 failed, 2426 passed, 166 deselected, 4 xfailed`. Ce sont les deux de `test_machine.py`. Les lents touchés passent aussi : scénarios et `test_deroule`, `test_trafic_statut`, `test_salle_cabine` donnent `22 passed`.
- **Banc KVLCC2 J1**, chantier contre un export de `main` (e50c5fb) : rapports identiques, sauf la ligne du coût du pas (171,2 contre 159,6 µs).
- **E5-4 avant et après** (même code de mesure, mêmes coefficients) :

| | avant (TM locale) | après (Lambert) |
|---|---|---|
| KVLCC2, cap grille au départ | 89,997° | 93,561° (+3,564° = −γ) |
| KVLCC2, cap vrai au départ / à la fin | 89,960° / 89,983° | 89,960° / 89,984° |
| écart à l'axe maximal | 0,118 m | 0,092 m |
| distance du plan en 10 min | 2 465,22 m | 2 465,22 m |
| distance vraie (géodésique WGS84) | 2 465,22 m | 2 460,39 m (×0,998042 = 1/k) |
| position finale | 45,9999994 −6,0197598 | 45,9999991 −6,0198223 (4,84 m) |
| sonde ; squat ; hauteur sous quille min. ; alertes | 30,00 ; 0,52 ; 8,68 ; aucune | identiques |
| E-Flexer : hauteur sous quille min. ; squat ; sonde | 0,45 ; 0,85 ; 8,04 m | 0,45 ; 0,85 ; 7,74 m |
| E-Flexer : distance vraie ; position finale | 3 556,77 m | 3 550,14 m (écart final 6,63 m) |

  Les verdicts d'E5-4 sont tous conformes, avant comme après.
- **Fonds de l'essai** aux mêmes points WGS84 (grille de 121 × 121 points) :
  - terre identique (0 différence) ;
  - hauteur d'eau : médiane 0, 1,5 % des points à plus de 0,5 m, au plus 2,15 m sur les pentes ;
  - causes : grille naturelle de 50 m rééchantillonnée dans le plan tourné, et échelle de 0,2 %.
- **Rejeu**, sessions neuves, exercice en marche : « IDENTIQUE au bit près » sur `essai` (64 lignes), `le_havre` (63) et `port_2000` (63).
- **Anciennes sessions `essai`** :
  - Deux sessions (5dc405d, 8c9e009) : le rejeu avertit « le code de Pytheas a changé depuis la session », puis « ÉCART dès l'état de départ, n enregistré 2499.995 rejoué 96312.6 », code 1. Le rejeu le signale.
  - Une troisième, de `main`, est refusée pour une autre raison : `alarme` mal formée, sans lien avec cette tâche.
- **Positions** (10 points par zone, serveur réel ; écart en mètres) :

| zone | scénario contre PROJ | WGS84 du serveur | poste (`Zone.wgs84_depuis_plan`) |
|---|---|---|---|
| essai | 2,2e-9 | 2,4e-9 | 2,4e-9 |
| le_havre | 1,3e-9 | 1,4e-9 | 1,4e-9 |
| port_2000 | 1,9e-9 | 1,9e-9 | 1,7e-9 |

- **Godot** :
  - Import : code 0, 0 erreur.
  - `verifier_protocole` : `197 trames valides relues à l'identique, 236 trames invalides refusées, 0 fautes ; conforme`.
  - `verifier_geo` : `42 points … convergence au Havre +1.0940 ° ; conforme`.
- **Lancements réels hors écran** : `--position -6000,-6000 --resolution 1600x900`, 60 s, `APPDATA` redirigé, serveurs arrêtés par PID. Cinq fenêtres par zone : instructeur, conning, vue 3D, radar en émission.
  - `essai`, `le_havre`, `port_2000` : 0 SCRIPT ERROR, bilans `erreurs=0`, radar à environ 48 500 rayons et 0 écartés.
  - La vue 3D de `port_2000` a 14 ERROR « leaked at exit », déjà connues.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\socle\`, préfixe `e2_`)
`instructeur_{essai,le_havre,port_2000}`, `radar_{essai,le_havre,port_2000}`, `vue3d_{essai,essai_babord,le_havre,port_2000}`, `conning_*`.
- **Regardé** :
  - Carte du Havre : 49°28′–49°30,5′ N, 0°03′–0°07,5′ E. C'est juste.
  - Port 2000 : 49°27′–49°29′ N, 0°05′–0°11′ E.
  - Essai : centre 46°00′ N 6°00′ O. La carte, orientée Nord grille, est tournée de 3,56° : les parallèles sont inclinés et la cellule forme un quadrilatère tourné, ce qui est attendu.
  - Vue 3D de l'essai : l'Île du Large est visible depuis l'aileron bâbord, le décor est là. Vers l'avant, on ne voit que la mer, comme avant.
  - Radar sur l'essai : comme avant. Au Havre : le port sur l'avant, limité à l'emprise (affaire du monde composé, E4).
- **Ce qui ne va pas** : les sondes « 100100 » doublées sur la carte de l'essai, déjà présentes avant.

## Non fait (consigne de réduction), non vérifié
- Non faits :
  - banc complet `--complet` (lancé puis arrêté) ;
  - `verifier_monde_reseau` de nuit (lancé puis arrêté, pas de résultat) ;
  - correction du vérificateur de feux : écrite puis remise dans l'état commité, non commitée.
- Non vérifiés :
  - LAT et LON du curseur radar à l'écran (aucune capture avec la souris) ;
  - aspect des vues 3D du Havre et de Port 2000.
- Données :
  - `chantiers\socle\monde\port_2000` est remplacé par l'édition 2 copiée de `Pytheas\monde\port_2000` ;
  - l'édition 1 est gardée dans le bloc-notes de la session.

## Pour les sessions radar et ECDIS
- `zone.plan` est obligatoire : une trame `zone` sans `plan` est refusée des deux côtés.
- `Protocole.Zone` n'a plus de branche Mercator ; il a `convergence_plan(n, e)` et `du_monde()`.
- `Geo.plan_depuis_wgs84_f64`, `wgs84_depuis_plan_f64`, `convergence(lat, lon, lat0, lon0)` et `cap_grille` n'existent plus.
- Le curseur du radar ne dépend plus de `socle/geo.gd`.
- Côté Python, `geo.PlanCalcul` n'existe plus : `PlanMonde` le remplace partout. Les positions de l'essai sont maintenant vers n ≈ 94 km, e ≈ 138 km.
- Aucun code ajouté ne lit de fichier `.py` à l'exécution ; `empreinte_code` n'est pas touché.

## Références
- Documents utilisés : `.claude/taches/lambert_manche_seul.md`, `monde_compose_plan.md` ; `journal/socle_fusion.md` (partie C), `monde_carte_radar.md`, `socle_renumerotation.md`, `monde_port_2000_feux_diagnostic.md` ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.7, § 4.8, questions ouvertes 6 et 7 ; `docs/30_monde.md` § 7.3, § 7.12.2, § 7.16.
- Documents utiles : `pytheas/commun/PROTOCOLE_RESEAU.md` ; Snyder J. P. (1987), *Map Projections — A Working Manual*, USGS PP 1395 ; Karney C. F. F. (2011), *Transverse Mercator with an accuracy of a few nanometers*, J. Geodesy 85.
