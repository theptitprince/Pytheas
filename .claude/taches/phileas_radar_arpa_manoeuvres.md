<!-- ETDEL © 2026 — tâche : essais de l'ARPA de Phileas Radar en manœuvre, cibles, navire porteur, et les deux à la fois (J20, 0.39.0) -->
Tâche (agent interface) : essayer l'ARPA de Phileas Radar quand les cibles manœuvrent, quand le navire porteur (le navire de la cabine) manœuvre, et quand les deux manœuvrent en même temps. Jusqu'ici, cibles et porteur étaient en route droite (rapport `phileas_radar_arpa.md`, limites). Tâche d'**essais** : tu mesures et tu rends compte ; tu ne corriges pas `arpa.gd`, sauf erreur manifeste de code (faute, signe, unité), corrigée et signalée. Un défaut de conception (filtre, porte, détection de manœuvre) se décrit avec ses chiffres et une correction proposée, sourcée ; ETDEL décide. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas\poste\radar\arpa.gd` et `ecran_radar.gd` ; tes rapports `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_arpa.md`, `phileas_radar_bandes.md` et `phileas_radar_arpa_grands_echos.md` (méthode de mesure : vérité lue du flux `etat` par un client de contrôle, pour juger seulement).
- `docs/20_instruments.md` § 6.3.
- Résolution OMI MSC.192(79) § 5.25 (notamment 5.25.4.4 et tableau 3) ; notice BME (`C:\Users\Etienne\AppData\Local\Temp\claude\86682f06058053d9\44e8a65f-cd59-4c5c-b2d5-d7ca0abb6027\scratchpad\ug.txt`, ch. 7). Les scénarios d'essai de la CEI 62388 si une page web ouverte les décrit (lecture seule, aucun téléchargement) ; sinon le noter.
- Format des scénarios : `pytheas/commun/bibliotheque.py` et l'exemple `pytheas/banc_essais/scenarios/essai_radar_trafic.toml` du chantier `radar` ; routes des PNJ : `pytheas/serveur/trafic/cinematique.py` (points, vitesse par point, `rayon` ou `barre`, `fin`).

## Essais voulus
Navire porteur : ferry E-Flexer (`--radar ferry_eflexer`), zone d'essai, mer calme ; échelle 6 NM sauf besoin. Pour chaque essai : vérité contre ARPA, au fil du temps.
1. **Cibles qui manœuvrent, porteur en route droite** : changement de route de 30°, de 90°, giration complète (360°), changement de vitesse (réduction et reprise, par exemple 12 → 4 → 12 nœuds), sur des cibles à 2 à 6 NM, dont une en route de collision.
2. **Porteur qui manœuvre, cibles en route droite** : giration barre 35°, changement de cap de 60° au pilote, stop (machine arrière) ; avec une balise ou une marque fixe acquise et des navires en route droite.
3. **Les deux à la fois** (demande d'ETDEL) : le porteur vire pendant qu'une cible change de route et une autre de vitesse ; et une situation de rencontre où chacun manœuvre.
4. Tout en mode de vitesse **NAV** ; en **LOG-W**, la seule giration barre 35° de l'essai 2 (seul l'écart de source de la vitesse propre change).

Mesures pour chaque cible : pistes perdues ou permutées ; vecteur vrai et relatif (route, vitesse), CPA, TCPA contre la vérité, pendant et après la manœuvre ; **temps pour revenir dans les tolérances du tableau 3** (1 min et 3 min) après la fin de la manœuvre ; faux mouvement d'une cible fixe pendant la giration du porteur (vitesse vraie affichée d'une balise, maximum et durée) ; déclenchement de la mémoire courte (`MEMOIRE_MANOEUVRE`) : quand, combien de fois, à tort ou non. Courbes ou tableaux, et captures aux moments clés.

## Scénarios
Tu es autorisé, pour cette tâche seulement, à **créer** des scénarios d'essai neufs `pytheas\banc_essais\scenarios\essai_radar_manoeuvre_*.toml` dans le chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (aucun fichier existant modifié) ; manœuvres des cibles par les points de leur route ; manœuvres du porteur par les ordres du protocole (barre, pilote, machine) envoyés par ton client de contrôle, à heures fixes, journalisés.

## Contrôles
- Des serveurs d'essai de passes précédentes peuvent encore tourner (chantier `radar`, lancés vers 04 h 30) : ne les arrête pas, ce ne sont pas les tiens ; note la charge du PC si elle fausse tes mesures de temps. Arrête tous les tiens à la fin, par leur PID.
- Lancements réels, serveur du chantier `radar`, fenêtres hors de l'écran d'ETDEL (`--position -6000,-6000`) ; import Godot sans erreur.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\` (`arpa_manoeuvre_*`).

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/` (erreurs manifestes et clés d'essai seulement) ; chantier `radar` : les scénarios neufs ci-dessus. Ni `docs/`, ni autre fichier de Pytheas.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; valeurs sourcées ou `# ESTIME` ; aucune mention de l'outil de développement ; serveurs d'essai sur ports libres, processus arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_arpa_manoeuvres.md`, rendu aussi en réponse, court : essais faits ; résultats chiffrés face au tableau 3 ; défauts constatés avec leur cause probable et la correction proposée (sourcée) ; ce qui n'est pas vérifié ; questions avec leur défaut.
