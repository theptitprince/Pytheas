<!-- ETDEL © 2026 — tâche : Phileas ECDIS, étape 5 (menu Sensors, outils de navigation, places des fenêtres) -->
Tâche (agent interface), suite des tâches `phileas_ecdis_carte.md`, `_aspect.md`, `_cibles.md`, `_route.md`, `_alertes.md` : même chantier Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis_phileas` (branche `chantier/ecdis`, dernier commit 5292f9b), même périmètre, mêmes règles. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix, chaque question nouvelle avec son défaut.

**Étape 5 : menu Sensors (le navire a maintenant GPS 1 et 2, GYRO 1 et 2), outils de navigation restants du ch. 5, places des fenêtres.** La surimpression radar attend la fusion du chantier radar.

## À lire d'abord
- Tes rapports (`.claude/taches/journal/phileas_ecdis_*.md`) ; `docs/20_instruments.md` § 6.5 (GPS 1 et 2, GYRO 1 et 2, chacun avec ses pannes), § 6.7, § 6.10 ; `docs/00_cadre.md` § 2 principe 2 (l'ECDIS calcule ce que calcule l'appareil réel, sur ce qu'il reçoit : l'estime DR en fait partie).
- Notice `docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`, texte entier dans `C:\Users\Etienne\AppData\Local\Temp\claude\f0c2c333a911f3fa\77df5589-bb44-4c5c-b68f-eace34ca1a26\scratchpad\ug_tout.txt` :
  - ch. 6 Sensor Management, lignes 13050 à 13850 (Sensors Menu, sources de chaque grandeur, Dead Reckoning values) ;
  - ch. 5 Navigation Tools, lignes 10366 à 13050 : Parallel Index Lines, Clearing Lines, Ownship History (Position Sensor Tracks, Event Marks), Man Overboard ;
  - UG 2-11 : place de la fenêtre d'une fonction ouverte depuis le menu ; figure du menu ouvert (UG 2-7).
  Figures : `recadrer.py` comme aux étapes précédentes.
- Code : `reseau/client_pytheas.gd` `capteur_fenetre()` et `reseau/protocole.gd` `EtatNavire.capteur()` (capteur de la place) ; `ecran_ecdis.gd` `_instrument()` et `_absent()`, par où passent toutes les lectures de GPS et de gyro.

## Ce qui est voulu
1. **Menu Sensors** (ch. 6), dans le Main Menu à la place que lui donne la notice : source de chaque grandeur parmi les capteurs que le navire a vraiment (liste des instruments reçue) : Heading (GYRO 1, GYRO 2), Position (GPS 1, GPS 2, DR), COG/SOG, STW, Depth, Set and Drift, ROT, Date and Time, Wind, selon ce que la notice propose et ce que Pytheas mesure. Défaut : les capteurs de la place de la fenêtre (`capteur()`) ; le choix est propre à la fenêtre ECDIS, comme sur l'appareil, et repart du défaut à chaque séance (§ 6.8). `_instrument()` et `_absent()` lisent la source choisie ; libellé de la source à côté de chaque valeur (`GPS1`, `GYR2`…) comme aujourd'hui.
2. **Estime (DR)** d'après la notice : quand la source de position choisie est perdue, ce que fait l'appareil (passage en DR, position et navire en jaune, alertes de la notice) ; DR calculée par l'ECDIS sur le cap et la vitesse mesurés (et la dérive saisie si la notice la prévoit), jamais sur la vérité. Retour à la source quand elle revient, comme la notice le dit.
3. **Position Sensor Tracks et écart des positions** (UG 5-27, ch. 6) : position du second GPS montrée comme la notice ; alerte d'écart entre positions (ou de cap entre gyros) si la notice en a une, avec son libellé, sa priorité et son seuil ; codes `ecdis:<nom>` comme à l'étape 4.
4. **Parallel Index Lines** (UG 5-2 à 5-9) : édition, affichage, jeux nommés gardés dans `user://` comme les routes ; sans Import/Export.
5. **Clearing Lines** (UG 5-11 à 5-18) : édition, surveillance et son alerte d'après la notice ; jeux nommés dans `user://` ; sans Import/Export.
6. **Event Marks** (UG 5-30) sur la trace du navire, et **Man Overboard** (UG 5-41 à 5-44) : marque, données, retour sur la position, comme la notice ; MOB depuis la Lower Toolbar ou l'Upper Toolbar si la notice l'y met.
7. **Places** : fenêtre d'une fonction ouverte depuis le menu en haut à droite (UG 2-11) ; menu ouvert jusqu'au bas de l'écran comme sur la figure.
8. Calculs (DR, écart des positions, distance aux lignes de parallel index et de dégagement, franchissement) dans des fonctions pures, avec un contrôle par assertions.

Laissés de côté (à lister dans les écarts) : Line Of Position, Navigation Marks, Grid, Parallel Cursor, imports et exports, capteur optique OBD.

## Périmètre d'écriture
`poste/ecdis/` ; `reseau/protocole.gd` seulement si un ajout est indispensable (dis-le). Rien dans Pytheas (s'il faut quelque chose au serveur, écris-le comme question), `docs/`, la vue 3D, le chantier radar.

## Vérification
- Import Godot sans erreur ; serveur du chantier Pytheas `ecdis` (`D:\CLAUDE_CODE\_SIMU\chantiers\ecdis`, `.venv\Scripts\python.exe -m pytheas.serveur …`) ; Phileas en rôle `ecdis`, sans fenêtre ouverte sur l'écran d'ETDEL (headless ou capture hors écran comme aux étapes précédentes), 0 « SCRIPT ERROR ».
- Essais chiffrés : GPS 1 mis hors service par le protocole → alerte, bascule sur GPS 2 par le menu, position continue ; les deux hors service → DR jaune, écart DR/vérité après 5 min comparé à ce qu'il doit être (courant de la zone) ; GYRO 1 hors service → GYRO 2 ; place affectée à GPS 2 : défaut GPS 2. Parallel index : distance mesurée à 1 m près ; clearing line franchie → alerte au bon moment.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` : menu Sensors, DR, Parallel Index Lines, Clearing Lines, MOB ; compare-les aux figures de la notice et corrige.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais, ceux de la notice ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_ecdis_capteurs.md`, rendu aussi en réponse, court : fichiers ; choix et sources (UG c-p) ; vérifications (chiffres) ; écarts avec la notice ; questions avec leur défaut ; ce qu'ETDEL doit essayer ; références.
