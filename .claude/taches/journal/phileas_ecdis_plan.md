<!-- ETDEL © 2026 — rapport : Phileas ECDIS, calculs géographiques par la Zone (agent interface) -->
# Phileas ECDIS : WGS84 ↔ plan par la Zone (rapport de l'agent interface)

Chantier `chantiers\ecdis_phileas`. Rien n'est commité. Serveurs d'essai : `essai` depuis le chantier Pytheas `ecdis` sur le port 61860, `le_havre` et `port_2000` depuis `Pytheas` (main, non modifié) sur les ports 61870 et 61880. Les trois sont arrêtés. Godot a tourné hors de l'écran. Réglages et routes dans le dossier temporaire, donc `ecdis.cfg` et `user://routes` d'ETDEL sont intacts.

## Fichiers et appels remplacés
- Les 31 appels `Geo.plan_depuis_wgs84_f64`, `Geo.wgs84_depuis_plan_f64` et `Geo.convergence(…, centre_lat, centre_lon)` de `poste/ecdis/` passent maintenant par la Zone : `zone.plan_depuis_wgs84`, `zone.wgs84_depuis_plan` et `zone.convergence`.
  - Fichiers : `capteurs_ecdis`, `dangers_ecdis`, `ecran_ecdis`, `historique_ecdis`, `lignes_ecdis`, `recherche_ecdis`, `routes_ecdis`, `veille_ecdis`.
  - `preload` de `geo.gd` retiré de ces fichiers.
- La Zone avait déjà ses conversions en doubles (`PackedFloat64Array`, `reseau/protocole.gd`). Je n'ai rien ajouté au socle. L'estime (DR) reste en doubles.
- Signatures modifiées :
  - `Dangers.regions_route(route, geo, zone, demi)` et `Dangers.couloirs_branches(route, zone)` (avant : `lat0, lon0`). L'essai par assertions construit une `Protocole.Zone` centrée en 46° N, 6° W. Il passe tel quel le jour où la Zone sera toujours en Lambert.
  - `CapteursEcdis._tracer` et `_journal` reçoivent la zone.
- Calculs « sur la sphère » rendus indépendants du plan :
  - `CalculsEcdis.ecart_positions` (alerte GPS1/GPS2) : distance loxodromique (`Route.loxodromie`) au lieu de l'écart dans le plan. Les paramètres `lat0` et `lon0` sont supprimés.
  - `ecran_ecdis._relevement` (Distance Line, Docking/historique), `_depuis_o` (ERBL : Adjust EBL/VRM, tirer au point) et le relèvement, la distance et le TTG du curseur : loxodromie sur l'ellipsoïde au lieu de la droite du plan plus γ.
  - Déjà géodésiques et indépendants de la zone : routes, virages, XTD, DTG (`Route.loxodromie`, `Route.local` = Mercator à l'échelle vraie au point), schémas SAR (`recherche_ecdis`, `Route.local`).
- Restent dans le plan, par nature de géométrie de carte : PI et Clearing Lines, régions de sécurité et de route. Le Lambert est conforme. Écart d'échelle : k − 1 = −1,2·10⁻⁴ à 49,5° N, sous la résolution affichée.
- Estime : avance en mètres du plan pris pour des mètres sur le fond, soit 0,2 m par mille d'estime au Havre. Repère `shortcut:` dans `capteurs_ecdis.gd`.
- Nouvelle clé d'essai `--ecdis-essai plan` : toutes les 5 s, une ligne `PHILEAS ECDIS plan` donne la position GPS et ses n, e, γ, les quatre coins de la carte (plan, Lat/Lon du curseur, relèvement et distance depuis O) et les points de la route éditée.

## Écarts mesurés
Méthode : les journaux de l'ECDIS sont confrontés à `pytheas.commun.geo` de main (`PlanCalcul(46, −6)` pour `essai`, `geo_vers_monde` et `monde_vers_geo` pour le Lambert). La loxodromie de référence est calculée par pyproj (Mercator ellipsoïdal et arc de méridien). Pire écart sur chaque lancement :

| Zone (plan) | GPS → plan | coins plan → Lat/Lon | route WGS84 → plan | γ (convergence) | DR plan → Lat/Lon | distance depuis O | relèvement depuis O |
|---|---|---|---|---|---|---|---|
| essai (TM locale) | 0,09 mm | 0,09 mm | 0,04 mm | 0 | 0,09 mm | 0,7 mm | 0,00006° |
| le_havre (Lambert Manche) | 0,09 mm | 0,06 mm | 0,06 mm | 0 | 0,08 mm | 3 cm | 0,0007° |
| port_2000 (Lambert Manche) | 0,09 mm | 0,05 mm | 0,05 mm | 0 | — | 2 cm | 0,0003° |

- Les 2 à 3 cm du Lambert viennent du Vector2 en simple précision (n, e ≈ 470 et 600 km : 6 cm au pas). Tout reste sous 1 m.
- γ affiché : 0,04° sur `essai`, 1,08° au Havre, 1,10° à Port 2000. Le Distance Line le confirme : même tracé, 055,4° T sur `essai` contre 056,4° T au Havre.
- DR (perte de GPS1) :
  - le_havre : 0,1 m d'écart avec le GPS de référence après 30 s d'estime ;
  - essai : 0,0 à 0,7 m, c'est le décalage entre la phrase GPS et l'état reçu.
- Cartes S-57 : sur `le_havre` comme sur `port_2000`, main sert la carte (cellules du rôle `carte_s57`). L'ECDIS la montre calée sur le navire : chenal, digues, bouées LH. Le cas « carte non servie » ne s'est pas présenté.
- Contrôles : import Godot sans erreur, 0 « SCRIPT ERROR » sur les cinq lancements. Les assertions de débogage passent (calculs, route, dangers, recherche).
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\plan\` : `essai_1`, `essai_dr`, `le_havre_1`, `le_havre_dr`, `port_2000_1`. On y voit le navire, le cap, les vecteurs, la route de trois points, les ERBL, la Distance Line et le DR (Position Unusable, DR orange).

## Hors du périmètre `poste/ecdis/`
- **`socle/carte_s57/carte_s57.gd`** (mon périmètre d'agent, hors de celui de la tâche) : je l'ai modifié et je le signale.
  - Canevas Lat/Lon, bornes WGS84 de l'écran et convergence des symboles passent maintenant par `_zone`. Ils étaient en TM centrée sur la zone, faux sur une zone Lambert.
  - La carte est partagée avec le poste instructeur ; son comportement ne change pas sur une zone locale.
- **Restent sur la TM de `geo.gd`** (à reprendre avant de retirer cette partie de `geo.gd`) :
  - `poste/radar/ecran_radar.gd:2488` : plan local centré sur le GPS, indépendant de la zone ;
  - `instructeur/environnement/panneau_environnement.gd:712-713`, `editeur_zones.gd:127,265` et `couche_champs.gd:147` : centre de zone ;
  - `Zone.plan_depuis_wgs84`, `wgs84_depuis_plan` et `convergence` eux-mêmes (`reseau/protocole.gd`), quand `plan_proj` est vide.
- **Question (défaut appliqué)** : en N UP, l'ECDIS met le Nord grille en haut et la flèche N montre le Nord vrai incliné de γ. C'est le comportement d'avant. En Lambert, au Havre, le méridien est incliné de 1,08° à l'écran, alors qu'un ECDIS réel met le Nord vrai en haut.
  - Défaut : je garde le Nord grille.
  - Autre choix : faire tourner la carte de +γ au navire en N UP (`_rotation = γ`). Cela touche aussi TM, Pan et les limites TM. À trancher avec ETDEL, puis à porter dans les questions ouvertes de `docs/50_postes.md`.

## Références
Documents utilisés : tâche `.claude/taches/phileas_ecdis_plan.md` ; `docs/00_cadre.md` § 4.7 ; `docs/20_instruments.md` § 6.7 ; `socle/geo.gd`, `reseau/protocole.gd` (classe Zone), `reseau/client_pytheas.gd` ; `Pytheas/pytheas/commun/geo.py` (main) ; notice VisionMaster FT ECDIS-E 65934012 rév. B (UG 8-17, 10-1 à 10-7).
Documents utiles : Snyder J. P. (1987), Map Projections — A Working Manual, USGS PP 1395 (ch. 15, Lambert) ; Karney C. F. F. (2011), Transverse Mercator with an accuracy of a few nanometers, J. Geodesy 85.

## Relecture (agent principal, 15/11/2026)
Aucun défaut bloquant. Corrigé : seuil de la loxodromie presque Est-Ouest porté à 1e-9 (`route_ecdis.gd`). Laissés, gravité faible, connus : l'EBL est tracée droite dans le plan alors que son relèvement est loxodromique (0,1° et 30 m à 10 NM vers l'Est ou l'Ouest, 1 à 2 px) ; coordonnées de plan en Vector2 simple précision (pas de 3 à 6 cm en Lambert, léger tremblement possible à 1:500 sur une zone du monde, déjà là avant). À reprendre si ETDEL les voit.
