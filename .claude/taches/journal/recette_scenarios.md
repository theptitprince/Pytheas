<!-- ETDEL © 2026 — journal de recette : scénarios livrés (28/11/2026) -->
# Recette des scénarios (copie `chantiers\recette`, ports 47980/47981)

Relevé : `python -m pytheas.serveur --preparation <fichier>`, lecture de `salle.preparation.navires[].motif` (`None` = valide). Un serveur à la fois.

| Scénario | Zone | Navires | Verdict |
|---|---|---|---|
| essai_chenal_petits_fonds | essai | propre (kvlcc2) | valide |
| essai_eflexer_monde | essai_monde | — | **défaut** : `zone introuvable : monde\essai_monde\zone.toml` (exercice impossible à charger) ; zone retirée du monde, scénario obsolète |
| essai_eflexer_petits_fonds | essai | propre | valide |
| essai_radar_manoeuvre_cibles | essai | propre + 4 cibles | valides |
| essai_radar_manoeuvre_deux | essai | propre + 3 | valides |
| essai_radar_manoeuvre_porteur | essai | propre + 3 | valides |
| essai_radar_trafic | essai | propre, ferry, chalutier | valides (après correction ; avant : ferry et chalutier « point tournant n° 1 hors de l'emprise », cf. `recette_a2.md` défaut 3) |
| le_havre_eflexer_maquette | manche | propre | valide |
| manche_chalutier_maquette | manche | propre | valide |
| manche_eflexer_maquette | manche | propre | valide |
| port_2000_eflexer_eure | manche | propre | valide |
| port_2000_eflexer_maquette | manche | propre | valide |

## Correction `essai_radar_trafic.toml` (commit 0ebd324 sur `chantier/recette`)
Cause : emprise de `essai` = ±12 km autour du centre (coordonnées du plan comptées depuis sa projection, `zone.py` l. 551) ; points d'origine à (n +1092, e −62412) m pour le ferry et (+56010, −3132) pour le chalutier.
Avant : ferry point 1 lat 45,9719738 / lon −6,8030204 ; chalutier point 1 lat 46,5002761 / lon −6,0859338.
Après : ferry 45,9707236 / −6,1447658 (9 km sur le cap de départ 270,5°, plan : n −2545, e −11422) ; chalutier 46,0951842 / −6,0850955 (15 km sur le cap 000°, plan : n +10993, e −5921). Positions de départ, caps, vitesses (12, 10, 5 nd), `fin = continuer` inchangés : rapports de route et aspects radar gardés. Méthode en commentaire (`PlanMonde.cap_grille`, distance, `vers_wgs84`).
Preuve : préparation, trois navires valides ; glissé +300 m E de chaque cible admis (aucune erreur, pas de motif) ; exercice 60 s : ferry u 5,14 m/s, e −78 m/15 s, chalutier u 2,57 m/s, route `phase route`, aucun figeage ni erreur. (Le chalutier part à cap 358,9° au lieu de 000° : effet du glissé de 300 m, le point restant fixe ; sans glissé il vise le 000.)

## manche_chalutier_maquette.toml
Préparation puis exercice 120 s : chalutier à u = 3,60 m/s (7 nd) constant, cap 105,1°, 26,6 m N et 105 m E par 30 s, `fige` nul, aucune erreur ni événement. Capture non faite (série de positions).

## Non vérifié
Rendu des scénarios en cabine ; exercice des 10 autres scénarios (préparation seule) ; collision radar réelle du scénario corrigé (CPA non recalculé).

Processus : serveurs lancés par script, tous arrêtés par `taskkill /PID <pid> /T /F` (dont 24392 et 24244).

## Références
Utilisés : `recette_scenarios.md`, `recette_commun.md`, `recette_a2.md`, `docs/50_postes.md` § 9, `PROTOCOLE_RESEAU.md`, `zone.py`.
Utiles : `radar_antennes_protocole.md`, `radar_a_la_demande.md`.

## Note de l'orchestrateur recette (30/11/2026) : validité des routes non prouvée
Le verdict « tous navires valides en préparation » lisait le `motif` publié au chargement du scénario. Or `preparation_depuis_scenario` (`pytheas/serveur/salle.py` l. 237-275) ne contrôle ni position ni route et publie un `motif` nul : ce verdict ne prouvait rien sur les routes (cause : `journal/scenarios_emprise.md`). Les scénarios radar de la zone `essai` avaient des points à environ 80 km, hors emprise. Contrôle à rejouer sur les 11 scénarios livrés après la correction (`chantier/route_a_terre`, fonction commune appelée au chargement).
