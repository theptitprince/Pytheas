<!-- ETDEL © 2026 — tâche : Phileas ECDIS, calculs géographiques par la Zone (Lambert Manche du socle 0.28.0) -->
Tâche (agent interface), après le lot B (`phileas_ecdis_essai3b.md`) et la fusion du socle (main Phileas f1c5693, Pytheas 7735535) dans `chantier/ecdis`. Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis_phileas`, périmètre `poste/ecdis/`. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix.

**Contexte** : le socle du monde est dans main : `socle/geo.gd` porte le Lambert Manche ; une zone du monde (`monde\<zone>\`, ex. `le_havre`) arrive avec le champ `plan` du message `zone` ; `client_pytheas.gd` convertit par `zone.plan_depuis_wgs84`. Suite annoncée du socle : la zone `essai` passera elle aussi en Lambert Manche (`plan` toujours envoyé) et **la partie transverse de Mercator de `geo.gd` sera retirée**. Aujourd'hui l'ECDIS appelle partout `Geo.plan_depuis_wgs84_f64(lat, lon, centre_lat, centre_lon)`, `Geo.wgs84_depuis_plan_f64(...)` et `Geo.convergence(..., centre_lat, centre_lon)` (capteurs_ecdis, calculs_ecdis, historique_ecdis, veille_ecdis, ecran_ecdis, recherche_ecdis, dangers_ecdis, et tout autre fichier de `poste/ecdis/`).

## Ce qui est voulu
1. Tout calcul de l'ECDIS entre WGS84 et le plan passe par la `Zone` reçue (`plan_depuis_wgs84` et sa réciproque, convergence γ de la zone), jamais par la transverse de Mercator de `geo.gd` : un seul chemin, qui marche pour `essai` (Mercator aujourd'hui, Lambert demain) et pour une zone du monde (Lambert). Garde la double précision là où elle sert (DR, position estimée, § 6.7) : si la Zone n'a pas de variante f64, ajoute-la à l'endroit le plus juste en disant pourquoi (un changement hors de `poste/ecdis/`, ex. `socle/zone.gd` ou `socle/geo.gd`, se signale dans le rapport, l'agent principal l'intègre).
2. Calculs « sur la sphère » propres à l'appareil (relèvement et distance loxodromiques ou orthodromiques, routes, ERBL, PI, recherche) : ils restent géodésiques (WGS84), pas plans ; vérifie qu'aucun ne dépend de la projection.
3. Vérification sur trois zones : `essai`, `le_havre` (`Pytheas\monde\le_havre\`, scénario `le_havre_eflexer_maquette.toml`) et `port_2000` (`Pytheas\monde\port_2000\`) ; ces zones du monde ne sont pas dans le dossier du chantier Pytheas `ecdis` : lance le serveur d'essai depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` (main, socle compris) avec son `.venv`, sans rien y modifier ; main publie les cartes des zones du monde (rôle `carte_s57`, Lambert Manche) : position du navire, cap, vecteurs, route de trois points, ERBL, DR, curseur Lat/Lon aux coins de l'écran comparés à la position WGS84 publiée (écart < 1 m), convergence γ. Sur `le_havre`, la carte S-57 n'est peut-être pas encore servie (cellules dans `chantiers\3D\build\paquet\le_havre\ecdis\ENC_ROOT\`, pas copiées) : dis ce que l'ECDIS montre alors, sans copier ces fichiers.

## Vérification
Import Godot sans erreur ; lancements `ecdis` sans « SCRIPT ERROR » sur les deux zones ; serveur d'essai du chantier Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis` sur un port libre (pas 47300) ; rien à l'écran d'ETDEL ; captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\plan\`.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_ecdis_plan.md`, rendu aussi en réponse, court : fichiers, appels remplacés, écarts mesurés sur les deux zones, ce qui sort du périmètre.
