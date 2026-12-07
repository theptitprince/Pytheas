<!-- ETDEL © 2026 — journal de la recette F1 de main : les 11 scénarios livrés en exercice (28/11/2026) -->
# Recette F1 : 11 scénarios en exercice (copie `chantiers\recette`, main a21d6ab)

Méthode : `python -m pytheas.serveur --preparation <scénario> --port-tcp 47950 --port-udp 47951 --enregistrements <scratchpad>\f1\enreg` ; client Python (instructeur sans clé + cabine `tout_en_un` du navire joué, aucun ordre) : `exercice lancer`, `simulation` accélération ×4, `exercice declencher`, 300 s de temps simulé, états UDP relevés. Scripts, sorties et sessions : `scratchpad\f1\` (`client.py`, `lancer.ps1`, `tout.ps1`, `analyse.py`, `sorties\`).

| Scénario | Navires (zone) | Verdict | Constat |
|---|---|---|---|
| essai_chenal_petits_fonds | kvlcc2 (essai) | passé | 4,12 m/s tenu, 1 237 m, aucune alerte, `fige` nul |
| essai_eflexer_petits_fonds | E-Flexer | passé | 6,17 → 6,08 m/s, 1 854 m |
| essai_radar_manoeuvre_cibles | E-Flexer + 4 cibles | passé | 6,17 m/s ; cibles en `route`, 5,14 / 6,17 m/s tenus ; « vitesse » ralentit vers 4 nd après 240 s (6,17 → 4,66 m/s à 284 s), comme prévu |
| essai_radar_manoeuvre_deux | E-Flexer + 3 cibles | passé | `y_vitesse` 7,20 → 5,85 m/s (14 → 6 nd après 240 s), autres tenues |
| essai_radar_manoeuvre_porteur | E-Flexer + 3 | passé | `mouille` immobile (sans route), `croiseur` 5,14, `rattrape` 3,09 m/s |
| essai_radar_trafic | E-Flexer + ferry + chalutier | passé | 5,14 et 2,57 m/s tenus, `route` point 0 sur 300 s (correction de 0ebd324 efficace) ; chalutier statut `peche` |
| le_havre_eflexer_maquette | E-Flexer (manche) | passé | 3,96 → 4,04 m/s, 1 195 m |
| manche_chalutier_maquette | chalutier 20 m | passé | 3,60 m/s constant, 1 082 m |
| manche_eflexer_maquette | E-Flexer | passé | 3,96 → 4,04 m/s ; **×4 non tenu** (voir 1) |
| port_2000_eflexer_eure | E-Flexer à l'arrêt | passé | immobile 300 s (vitesse 0 au scénario), aucune alerte ; **×4 non tenu** (voir 1) |
| port_2000_eflexer_maquette | E-Flexer | passé | 3,94 → 4,07 m/s, 1 196 m |

Sur les 11 : aucun `fige`, aucune alerte (`a_terre` ni autre) dès la première ligne d'état et sur 300 s, aucun navire en contact au départ, aucun motif de préparation, aucun `erreur` ni `refus` reçu, journal du serveur : stderr vide (0 octet ×13 lancements), aucun avertissement ni erreur dans stdout. Trafic : phase `route` sur toutes les lignes, jamais `arret`. Aucun scénario dont la préparation soit invalide (le retiré `essai_eflexer_monde` n'existe plus, 11 fichiers). Accélération employée : ×4 (avant le déclenchement ×1).

## Observations
1. **×4 non tenu sur la zone `manche` chargée (pas de défaut de physique, mesure)** : manche_eflexer_maquette 300 s en 124 s réelles (×2,4), port_2000_eflexer_eure en 215 s (×1,4) ; les neuf autres en 75,0 à 75,2 s. Contrôle à ×1 sur ces deux scénarios, 60 s en 60,1 s : l'horloge tient. Le PC portait en même temps F2 et des chaînes du monde ; durée du pas non relevée. **Le champ `retard` publié ne le montre pas** : maximum 0,019 s sur toutes les séances. Cause : `boucle.py:120` calcule `temps_du - numero_pas × dt` après la boucle de rattrapage du même tour, donc au plus un pas ; `temps_du` (l. 98) avance de (temps réel écoulé × accélération), la dérive de l'accélération réelle sur l'accélération demandée n'apparaît nulle part (ni `retard`, ni `retard_max`), contre la promesse « jamais masqué » de l. 9. À voir par ETDEL : s'il veut une alerte quand l'accélération n'est pas tenue.
2. `essai_radar_manoeuvre_porteur.toml:29-37` : `mouille` (pétrolier, vitesse 0, sans route) garde le statut `route` publié (en route à l'AIS et aux feux), pas `mouille`/`a_quai` ; le scénario ne renseigne pas `statut`. Écart d'AIS, non bloquant.
3. Le poste aux commandes du joué est « vacant » à la fermeture du client (normal) ; « bibliothèque : 0 scénario(s) » au démarrage : les scénarios de `banc_essais\scenarios` ne sont pas dans la bibliothèque du serveur (chargés par chemin).

## Non vérifié
Rendu en cabine ; ordres du joué (aucun donné : navires en route droite) ; capture d'écran (relevé chiffré seulement, pas de capture) ; durée du pas serveur ; contacts avec le fond/quai le long de 300 s à ×1 (les séances sont à ×4, hors manche_eflexer et port_2000_eure rejoués 60 s à ×1, sans alerte).

## PID
Serveurs lancés et arrêtés par `taskkill /PID /T /F` : 25464, 26600, 3220, 24068, 18244, (essai_radar_trafic), (le_havre), 7468, 8860, 24448, 17960, plus deux serveurs de contrôle ×1 (port_2000_eure, manche_eflexer). Plus rien n'écoute sur 47950/47951 ; aucun Godot.

## Références
Utilisés : `recette_finale.md`, `recette_commun.md`, `journal\recette_scenarios.md`, `journal\recette_a1.md`, `PROTOCOLE_RESEAU.md` (preparation, exercice, simulation), `pytheas\serveur\boucle.py`, scénarios `pytheas\banc_essais\scenarios\*.toml`.
Utiles : `docs\50_postes.md` § 9, `docs\00_cadre.md` § 4.8.

## Note de l'orchestrateur recette (28/11/2026) : observation 1, horloge accélérée
Constat : `retard` (`pytheas/serveur/boucle.py:120`) est calculé après la boucle de rattrapage avec le `temps_du` du début du tour (l. 98) : le temps passé à rattraper n'y entre pas, le retard publié reste sous un pas même quand l'horloge glisse (×4 demandé, ×2,4 réel sur `manche`, PC chargé). Contraire à la l. 9 (« jamais masqué »).
Correction proposée, non codée : recalculer le retard contre `time.perf_counter()` relu après le rattrapage (retard = temps dû à cet instant − numero_pas × dt), ou publier l'accélération effective (temps simulé écoulé / temps réel écoulé sur une fenêtre glissante) dans les statistiques.
Décision de l'orchestrateur général (28/11/2026) : pas de modification du cœur de la boucle avant la séance ; mesure propre à ×1 sur `manche` (PC chargé ce soir, PC au repos demain avant le banc) ; si ×1 ne tient pas PC au repos : bloquant.

## Note de l'orchestrateur recette (30/11/2026) : validité des routes non prouvée
Le verdict « tous navires valides en préparation » lisait le `motif` publié au chargement du scénario. Or `preparation_depuis_scenario` (`pytheas/serveur/salle.py` l. 237-275) ne contrôle ni position ni route et publie un `motif` nul : ce verdict ne prouvait rien sur les routes (cause : `journal/scenarios_emprise.md`). Les scénarios radar de la zone `essai` avaient des points à environ 80 km, hors emprise. Contrôle à rejouer sur les 11 scénarios livrés après la correction (`chantier/route_a_terre`, fonction commune appelée au chargement).
