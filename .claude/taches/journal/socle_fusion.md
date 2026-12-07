# Compte rendu — socle_fusion (socle 0.28.0, étape 1, 15/11/2026)

Les deux branches du socle sont fusionnées au niveau de `main`, dans `chantier/socle` seulement. Pour les deux branches, la suite rapide, le banc, le rejeu au bit près, l'import Godot, les quatre vérificateurs et les lancements réels sont passés. Deux échecs restent, déjà présents avant la fusion (5 tests ; feux de Port 2000 dans `verifier_monde_reseau`). Aucun push, `main` et `chantiers\geo_monde`, `chantiers\monde_phileas` intouchés (main = 8f1ef1f et fb37891, geo_monde = 0ab38c3, monde = 9952545).

## Commits (identité theptitprince, sans mention d'outil)
- Pytheas `chantier/socle` : `ff84822` fusion de `chantier/geo_monde` ; `5c55861` `PROTOCOLE_RESEAU.md` : préfixe `remarquables/` dans `PREFIXES_SECONDAIRES` (déjà dans `protocole.py` depuis 0ab38c3, absent du document).
- Phileas `chantier/socle` : `4298839` fusion de `chantier/monde` ; `3c0e937` les 5 `.uid` des scripts et du shader du monde, que le projet suit pour tous ses fichiers.

## Résolutions, fichier par fichier
- `PROTOCOLE_RESEAU.md` : dans l'historique, les lignes 0.22.0 et 0.25.0 viennent de `main` (« question 90 » retirée ; `poussee` des propulseurs), suivies des lignes 0.27.0 et 0.28.0 du monde. Dans la table `zone`, la ligne `paquet` vient de `main`, suivie de la ligne `plan`. **Numéros non renumérotés** : le document a maintenant **deux lignes « 0.27.0 »** (zone du monde, puis Appareils) et une « 0.28.0 » qui date d'avant la renumérotation. Il reste à les renuméroter à la fusion dans `main`.
- `journaux.py` : `"empreinte": empreinte_zone(chemin_zone), **edition_zone(chemin_zone)`. L'empreinte de la zone du monde vient de geo_monde, l'édition S-57 et l'empreinte du paquet viennent de `main`. Sur une zone du monde, on a `editions {}` et `empreinte_paquet ""`. Lu ligne à ligne : le reste du fichier n'a pas de conflit.
- `rejouer.py` : importe `edition_zone`, `empreinte_fichier` et `empreinte_zone`. Le contrôle d'empreinte du monde et le contrôle d'édition de `main` sont gardés tous les deux.
- `protocole.gd` : rôles `monde`, `balisage`, `tuiles`, `banque`, `PREFIXES_SECONDAIRES` à 6 préfixes (monde), puis `ACTION_LIVREE` et `ACTIONS_PNJ` avec `livree` (main). L'en-tête est celui du monde (il cite `outils/verifier_protocole.gd`).
- `client_pytheas.gd` : préchargement `Horloge` (main) ; `Geo` n'est plus employé. Le GPS de la fenêtre se lit par `en.capteur(...)` (deux GPS, main) et se convertit par `zone.plan_depuis_wgs84` (monde). Les variables `centre_lat` et `centre_lon`, devenues inutiles, sont retirées.
- Fusionnés sans conflit, relus et vérifiés en marche : `protocole.py` et `protocole.gd` (trames relues des deux côtés), `salle.py`, `zone.py`, `bibliotheque.py`, `poste.gd`, `passerelle_3d.gd`. Défaut de forme hérité du monde, non corrigé : dans `_preparer_paquet` de `client_pytheas.gd`, deux conditions `or` sont sur une même ligne (code valide).

## Données (copiées, aucun lien)
- La jonction `monde\essai\paquet` du chantier (posée par `chantier.py`, vers `Pytheas\monde\essai\paquet`) est retirée par `rmdir`, lien seul : la cible reste intacte (4 fichiers, 524 756 octets). Elle est remplacée par une copie.
- Copiés depuis `geo_monde\monde` : `essai_monde`, `le_havre`, `port_2000`, identiques à la source (`diff -r`). Aucun lien sous `chantiers\socle\monde`.
- Tests : copie de `Pytheas\tests` dans `chantiers\socle\tests` (ignoré par git). Dans la copie seulement, deux chemins sont repointés : `PHILEAS` vers `chantiers\socle_phileas` et `docs\40_navires.md`. Le code testé est bien celui du chantier : `pytheas teste : D:\CLAUDE_CODE\_SIMU\chantiers\socle\pytheas\__init__.py`.

## Vérifications (sortie réelle)
- Suite rapide : `5 failed, 2412 passed, 166 deselected, 4 xfailed in 198.27s`. Les mêmes 5 échouent sur le code de `main` : `5 failed, 482 passed` sur les deux fichiers concernés. Il s'agit de 3 trames invalides `navires_radar*` sans `motif` et de 2 tests de `test_machine.py` écrits en avance sur le code (`FENETRE_URGENCE_S` absent). La relecture de `protocole.gd` contre Python passe.
- Banc KVLCC2, lancé depuis le chantier et depuis `Pytheas\` : code 0 des deux côtés. Rapports identiques, sauf les 2 lignes de coût mesuré du pas (166,2 contre 208,7 µs). Écarts déjà consignés : giration tribord A′ −3,1 % et D′ −4,5 %.
- Rejeu, sessions de 30 s enregistrées par le serveur du chantier : `essai_eflexer_petits_fonds` (zone `essai`) et `port_2000_eflexer_maquette` (monde) donnent tous deux « IDENTIQUE au bit près : 31 ligne(s) de trace comparée(s), écart nul ». Le `session.json` du monde porte `empreinte` (89eafb76…), `editions {}` et `empreinte_paquet ""`.
- Godot :
  - Import du chantier : le premier a fini par un **plantage du moteur (139)** après « DONE loading_editor_layout », sans aucune erreur. Le second rend 0, et deux imports neufs d'une copie de l'arbre fusionné rendent 0 et 0 (l'import neuf de `main` rend 0). Je le tiens pour aléatoire, sans l'attribuer à la fusion.
  - `verifier_protocole` : `196 trames valides relues à l'identique, 234 trames invalides refusées, 0 fautes ; conforme`.
  - `verifier_geo` : `42 points ; écarts maximaux : aller 5.8e-11 m … convergence au Havre +1.0940 ° ; conforme`.
  - `verifier_tuiles_monde` : code 0 sur `essai_monde` (9/9 tuiles), `le_havre` (10/10, 32 remarquables) et `port_2000` (48/48, 236 ouvrages, 88 remarquables).
- `verifier_monde_reseau`, poste de `socle_phileas` sur le serveur du chantier :
  - `essai_monde` : conforme (écart WGS84 nul, convergence −3,4644°, 9 tuiles, 17/17 balises, 9 feux conformes).
  - `port_2000` : **ECHEC**, mais position, convergence (+1,0972°), 48 tuiles et 88 remarquables sont conformes. Causes : 2 feux non posés (`PDM-LIGHTS-0052`, `-0062` : « sans cote ni support à modèle ») et 62 feux à 0 échantillon. **Même ECHEC avec les branches avant fusion** (export de geo_monde et monde) : défaut déjà là.
- Lancements réels hors écran (`--position -6000,-6000`, `APPDATA` redirigé, `--pause`, radar `--radar propre` sur un port libre). Chaque fois : conning, vue 3D, poste instructeur et radar. Fenêtres fermées seules (`--quitter-apres`). Serveur arrêté par `taskkill /PID <pid> /T` (22144, puis 23804) ; aucun processus resté.
  - `essai` : sonde du protocole `reçu lat 46.0224801 lon -5.9483417 n 2500.00 e 4000.00 … écart 0.0 m`. Les 4 fenêtres : `SCRIPT ERROR = 0 ; ERROR = 0`, bilans `connecte=true … erreurs=0`.
  - `port_2000` : plan Lambert Manche, `reçu lat 49.4701882 lon 0.1004075 n 469875.00 e 603900.00 cap vrai 132.654° (grille 131.560°) ; écart 0.0 m`. Les 4 fenêtres : 0 SCRIPT ERROR. La vue 3D affiche 14 `ERROR` de ressources non libérées à la sortie (« RID … leaked at exit », sur un monde seulement) et 2 avertissements sur les feux non posés.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\socle\`)
`vue3d_port_2000.png`, `instructeur_port_2000.png`, ainsi que `vue3d_essai.png`, `instructeur_essai.png`, `radar_essai.png` et `radar_port_2000.png`. Ce qui ne va pas :
- Carte de l'instructeur sur Port 2000 : pas de carte, déjà connu (`carte_monde.md`). Il manque aussi le carroyage en latitude et longitude et la barre Teintes, Sondes, Balisage… On n'y voit que la grille des sondes, avec des valeurs négatives sur la terre. Les balises portent leur `id_monde` (`PDM-BCNLAT-0003`), pas un nom.
- Vue 3D de Port 2000 : le port se voit au loin dans l'axe et le navire est dans le chenal. Jugement d'aspect laissé à ETDEL ; l'entrée de la darse, annoncée à 650 m, paraît plus loin.
- Radar : STANDBY au départ, HDG et SOG en « --- » (serveur en pause, non creusé). Sur un monde, le radar ne lit ni terre ni ouvrages : `monde_radar` prend `zone.terres`, `decor` et `ouvrages`, qui sont vides.

## Partie C — Lambert Manche seul (inventaire, rien codé)
**Ce qui emploie encore la transverse de Mercator ou une origine locale**
- Pytheas :
  - `geo.py` : `PlanCalcul` et `_coefficients`, environ 120 lignes. `geo_vers_monde`, `monde_vers_geo` et `convergence` en sont indépendants et ne bougent pas ; Monde n'emploie que ces trois-là.
  - `zone.py` : `_charger` construit `PlanCalcul(centre)` ; `[emprise]` de `zone.toml` est relative au centre (±12 km) ; `orientation_deg` des plateaux est en grille locale.
  - `environnement/uniforme.py` : `convergence_navire` passe par les coefficients privés de `PlanCalcul`.
  - `outils/zone_essai.py` (générateur) et `outils/mesure_charge.py` : `PlanCalcul`.
  - `outils/rendu_s57.py` : type seulement. En revanche, `monde\essai\paquet\carte\rendu_s57\XX5ESSAI.json` est dans le plan local et est à re-rendre.
  - Tout le reste passe par `zone.plan`, sans changement de code : `salle.py`, `exercice.py` (ConvergenceZone, NuitZone au centre), `publication.py` (GPS, soleil, lune), `champs.py`, radar (`grille.py`, `processus.py`), `rejouer.py`, trafic, NMEA (WGS84).
- Protocole : `plan: null` vaut transverse de Mercator locale (doc, `protocole.py`, 5 trames `zone_*` à `"plan": null`).
- Phileas :
  - `socle/geo.gd`, partie transverse de Mercator : environ 155 lignes.
  - `protocole.gd` `Zone` : branche `plan_proj.is_empty()`.
  - Appels directs au plan local centré sur `centre` : `instructeur/carte_marine/carte_marine.gd` (lignes 1208, 1209, 1470, 1486, 1495), `environnement/couche_champs.gd:147`, `editeur_zones.gd:127 et 265`, `panneau_environnement.gd:712 et 713`. D'où des latitudes et longitudes fausses sur un monde, aujourd'hui déjà.
  - `poste/radar/ecran_radar.gd:2487` : position du curseur par une transverse de Mercator centrée sur le GPS. C'est un calcul de l'appareil, à remplacer par une navigation plane ; il ne dépend pas du plan du monde.
  - `socle/repere.gd` n'est pas touché : il ne fait que la conversion vers les axes Godot.
- Hors git : les tests (11 fichiers chargent la zone `essai`, valeurs n et e attendues) ; aucun test ne vise `geo` directement.

**Zone `essai` en Lambert Manche**
- Elle est à 46° N 6° O, **hors de l'emprise du Lambert Manche** (48°18' N au plus au Sud) :
  - k − 1 = +1,96·10⁻³ au centre (+1,84 à +2,08·10⁻³ sur l'emprise), soit environ 2 m/km. Dans la Manche, |k − 1| ≤ 1,3·10⁻⁴ (0,12 m/km au Havre). La transverse de Mercator d'aujourd'hui donne 1,8·10⁻⁶ à 12 km.
  - γ = −3,56° au centre, de −3,44° à −3,68° sur l'emprise. En transverse de Mercator : 0 au centre, ±0,11° sur l'emprise.
- Son générateur est `pytheas/outils/zone_essai.py`, qui écrit `zone.toml` depuis des n, e locaux. La cellule `XX5ESSAI.000` sortait de l'atelier retiré en `dfd3536` : sans générateur, elle ne se refait pas.
- Proposé : **garder les positions WGS84 de `zone.toml` à l'identique**. La cellule, les scénarios du banc et les scénarios enregistrés d'ETDEL restent alors valides. La transverse de Mercator ne survit que dans le générateur, déplacée de `geo.py` vers `zone_essai.py`, jusqu'au retrait de la zone (§ 7.16). `zone.py` charge en `PlanMonde` :
  - `[emprise]` est centrée sur la projection Lambert du centre ;
  - `orientation_deg` des plateaux est corrigée de −γ, pour garder l'orientation vraie ;
  - largeurs et rayons sont lus en mètres du plan, soit 0,2 % d'écart.
  - L'autre voie, refaire l'essai en Lambert, déplacerait les objets jusqu'à 750 m à 12 km (rotation de 3,56°) et rendrait la cellule fausse.
- Banc : KVLCC2 J1, J3 et J4 ne chargent aucune zone et restent au bit près. E5-4 (`essai_chenal_petits_fonds`) change (cap grille décalé de 3,56°, k) : à comparer avant et après, sans toucher un coefficient.
- Journaux : une session déjà enregistrée sur `essai` ne se rejoue plus au bit près. Le rejeu le signale déjà par l'empreinte du code, et § 4.8 (phase d'essai) l'admet.
- `rendu_s57 --zone essai` réécrit le paquet partagé de `Pytheas\monde\essai`.

**Effets sur la physique** (à dire à ETDEL, rien réglé)
1. ψ_g = ψ − γ : décalage constant du cap grille (−3,56° à l'essai, +1,09° au Havre). Physiquement neutre si vent, courant, routes et gyro passent tous par γ, ce qui est le cas aujourd'hui. Les traces changent au bit. La variation de γ dans une zone vaut environ 0,0105°/km Est-Ouest au Havre, du même ordre qu'en transverse de Mercator.
2. Échelle : le moteur intègre la vitesse fond directement en coordonnées du plan, sans facteur k. Le navire parcourt donc 1/k de la distance vraie : −0,196 % à l'essai, ±0,013 % dans la Manche. Le GPS rend cet écart et le fond est lu au même point du plan. Appliquer k dans la cinématique (ṅ, ė × k) serait une décision de physique, à demander.

**Étapes livrables proposées**
- C1 Pytheas (principal) :
  - `zone.py` en `PlanMonde` (une quinzaine de lignes) ; `uniforme.py` : chemin transverse de Mercator retiré ; `PlanCalcul` sort de `geo.py` pour `zone_essai.py` (`zone.toml` doit rester identique octet pour octet) ; `mesure_charge.py`.
  - Protocole : `plan` toujours envoyé, poste et serveur vont ensemble, 5 trames à refaire, 1 trame invalide « zone sans plan ».
  - Tests de la zone `essai` à remettre à jour ; `rendu_s57 --zone essai`.
  - Vérifié par le banc (E5-4 avant et après) et par le rejeu.
- C2 Phileas (`interface`, `instructeur`) : partie transverse de Mercator de `geo.gd` retirée, branche de `Zone` retirée, les 9 appels de l'instructeur passent par `Zone` (corrige aussi l'instructeur sur un monde), curseur radar en navigation plane.
- C3 Phileas (`rendu3d`, `interface`) : double précision. `carte_2d.gd` (98 conversions) et, dans `passerelle_3d.gd`, autres navires, sillages, feux et mer passent n et e en float32 : 6 cm de pas au-delà de 524 km (Le Havre : n = 470 km, e = 604 km). Origine flottante au navire.
- C4 consignes (principal) : § 4.7, § 7.16, `PROTOCOLE_RESEAU.md`, ligne « Conventions » de CLAUDE.md.

**Ce qui manque pour qu'une zone finie soit jouable** (d'après le code)
- Carte vide sur un monde : **confirmé**. `_charger_monde` rend `terres=()` et un paquet sans `carte_s57` (zone.py). S'y ajoutent l'instructeur sans latitude ni longitude justes (plan local) et le radar sans terre.
- Une seule zone à la fois : **confirmé**. Exactement une grille sous `bathy/`, erreur sinon (`shortcut:` dans `_charger_monde`). Une zone par exercice : Port 2000 se charge sans Le Havre.
- `plans_eau.json` non lu : **confirmé**. Aucune lecture dans Pytheas ni Phileas, et aucun monde copié ne le livre.
- Feu alterné : **confirmé**. `decor_balisage.gd` lignes 17 et 159 (`shortcut:`, première couleur seulement) ; un seul secteur par feu (ligne 164).
- Un nœud « feu » par modèle : **confirmé**. `find_child("feu")`, ligne 119 : deux feux d'un même support sont posés au même point.
- `--navire propre` : **confirmé, à corriger dans les commandes**. Le serveur cherche le nom du navire dans l'exercice (`reseau.py`, `_choisir_navire`), jamais le modèle. Avec la commande de CLAUDE.md (`--navire eflexer`), la cabine reste en attente sur ces scénarios.

## Non vérifié, choix
- Non vérifié :
  - Suite complète de `main` non relancée : la référence 2407 est reprise de la tâche.
  - Session de rejeu sans ordre de conduite (cap et vitesse du scénario, 1 ordre de lancement).
  - Fenêtres en `--pause` : rien n'a roulé à l'écran.
  - Aspect 3D non jugé ; conning sans capture.
- Choix :
  - Le paquet de l'essai est copié dans le chantier : un `python chantier.py nouveau socle` y trouverait un dossier à la place du lien.
  - `tests\` du chantier est une copie modifiée (deux chemins) : à jeter au retrait du chantier.

## Références
- Documents utilisés : `.claude/taches/socle_fusion.md` ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.7, § 4.8 ; `docs/30_monde.md` § 7.3.1, § 7.12, § 7.13.1, § 7.16 ; `docs/90_organisation.md` § 14 ; tâches et journaux `monde_pytheas_chargeur` (json), `monde_phileas_reseau` (json), `phileas_remarquables_monde`, `carte_monde`, `monde_port_2000_maquette`.
- Documents utiles : `pytheas/commun/PROTOCOLE_RESEAU.md` ; `docs/50_postes.md` ; `docs/10_physique.md` (§ 5.2, cinématique) ; Snyder J. P. (1987), *Map Projections — A Working Manual*, USGS PP 1395, chap. 15.
