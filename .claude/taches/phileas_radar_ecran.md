<!-- ETDEL © 2026 — tâche : écran Phileas Radar, première version sans ARPA (J20, 0.39.0) -->
Tâche (agent interface) : écran radar de Phileas, rôle de fenêtre `radar`, première version **sans ARPA** (l'ARPA est la tâche suivante). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix dans le rapport, et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/00_cadre.md` (§ 2 principes 2 et 4, § 4.3, § 4.7), `docs/90_organisation.md` § 14.
- `docs/20_instruments.md` § 6.3 (client radar) et l'À faire 0.39.0 (**minimum fixé par ETDEL**) ; `docs/50_postes.md` § 11 et § 11.4.
- `docs/recherches/radar_bridgemaster_e.md` (zones, libellés, comportements, couleurs, d'après la notice Sperry) et les images de référence `docs/references_visuelles/radar_sperry_bridgemaster_e_ecran.png` (aspect visé) et `radar_sperry_bridgemaster_e_pcbme.jpg`.
- Protocole : `D:\CLAUDE_CODE\_SIMU\chantiers\radar\pytheas\commun\PROTOCOLE_RESEAU.md`, messages `radar` (§ 5) et « vidéo radar » (§ 7) ; décodage de référence : `chantiers\radar\pytheas\serveur\capteurs\radar\video.py`.
- Phileas : `poste/poste.gd` (rôle radar « à venir » aujourd'hui), `poste/accueil.gd`, `instructeur/configurateur/modele_cabine.gd`, `reseau/protocole.gd`, `reseau/client_pytheas.gd`, `reseau/nmea.gd`, `poste/appareils/appareil.gd` (gradation jour et nuit), `socle/repere.gd`.

## Ce qui est voulu
1. **Rôle `radar` disponible** : plus « à venir » à l'accueil, au configurateur ni dans `poste.gd`. Fenêtre seule (pas d'onglets). Phileas Radar sera son application exportée (le préréglage d'export est fait par l'agent principal) : rien de 3D dans la scène radar.
2. **Réception de la vidéo** : UDP sur le port de la vidéo radar (`--port-radar`, défaut 47302 = `PORT_VIDEO_DEFAUT`), décodage du format du § 7 (une seule fonction de décodage en GDScript, contrôlée contre `video.py` sur des datagrammes réels) ; texture polaire 2 048 × 1 024 (R8) mise à jour rayon par rayon ; un rayon perdu garde celui du tour précédent.
3. **Traitement d'affichage par shader** (§ 6.3, Python ne fait rien de cela) : gain, anti-clutter mer (STC) et pluie (FTC), MAN/AUTO (AUTO : réglage adaptatif simple, méthode notée), traînées SHORT / LONG / OFF aux durées de la notice selon l'échelle (tableau de la note), vidéo sur 8 niveaux à l'écran comme le BME (Ship's Manual p. 1-12). Lois et constantes sourcées ou `# ESTIME` avec la méthode, jamais celles de Bridge Command.
4. **Écran à la manière du BridgeMaster E**, d'après l'image de référence : PPI rond à gauche (échelle de relèvements, ligne de foi, cercles fixes RR), colonne de droite (mouvement RM(R) — seul mode de cette version —, H UP / N UP, HDG, SOG et COG avec leur source, EBL 1, VRM 1, EBL 2, VRM 2, case d'alarme), en haut à gauche RANGE + −, RR, TX, STBY / TRANSMIT, impulsion SP / MP / LP (réglage `impulsion` du message, 0 = automatique), en bas à gauche HL, GAIN, RAIN, SEA, MAN/AUTO ; barres de 0 à 100 % derrière les libellés. Échos jaunes sur fond noir, écritures vertes, EBL et VRM blancs tiretés (notice). Palettes DAY, NIGHT 1, NIGHT 2, NIGHT 3 par BRILL (intensités seules). Libellés en anglais, ceux de la notice ; sans logo ; rien de recopié d'une figure de la notice.
5. **Commande à la souris, comme la boule et les deux touches du BME** : clic gauche choisir ou basculer, clic droit liste ou annuler ; réglage d'une barre : clic sur le libellé, déplacement horizontal de la souris (ou molette), clic pour valider ; EBL et VRM tirés à la souris dans le PPI ; lecture du curseur (distance, relèvement) quand il est dans le PPI.
6. **Émission, échelle, impulsion** : envoyées au serveur par le message `radar` (constantes dans `reseau/protocole.gd`), jamais réglées localement ; en veille, PPI vide et « STANDBY ».
7. **Mesures seules** (§ 2 principe 4) : HDG du gyro, SOG et COG du GPS, comme les autres fenêtres d'instruments (flux et NMEA de la cabine) ; instrument absent : tirets. L'orientation du PPI en H UP vient du gyro ; en N UP, chaque rayon est tourné du cap porté par le rayon.
8. **Hors de cette version** : ARPA, CPA/TCPA et sa case (tâche suivante, place réservée dans la colonne), AIS, TRIAL, AZ, PI, TOOLS, MAPS, NAV, CENTRE et décentrage, C UP, TM et RM(T), EVENT, PM, ENH, TUNE, SYSTEM. Les touches absentes ne sont pas dessinées.

## Périmètre d'écriture
Copie de travail Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`, créée par l'agent principal ; vérifie que tu y es avant d'écrire) : nouveau dossier `poste/radar/` (scène, scripts, shader) ; `poste/poste.gd`, `poste/accueil.gd`, `poste/arguments.gd`, `instructeur/configurateur/modele_cabine.gd`, `reseau/protocole.gd`, `reseau/client_pytheas.gd` pour ce qui concerne le radar seulement. Rien dans Pytheas, `docs/`, la mosaïque, la vue 3D.

## Vérification
- `godot --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas --import` sans erreur.
- Serveur réel depuis `D:\CLAUDE_CODE\_SIMU\chantiers\radar` : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --zone essai --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier <fichier temporaire> --radar ferry_eflexer --radar-video 127.0.0.1:<port>`, arrêté par son PID seulement ; Phileas en rôle `radar` sur ce serveur : 0 « SCRIPT ERROR », images par seconde mesurées.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\` (fenêtre de capture qui se ferme seule, comme pour `captures\indicateurs\`) : 3 NM et 12 NM, DAY et NIGHT 1, gain fort et faible, traînées, EBL et VRM posés, veille ; regarde-les à côté de l'image de référence, dis ce qui ne va pas et corrige.
- Échelle changée depuis l'écran : la vidéo reçue change d'échelle (portée des rayons).

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_ecran.md`, rendu aussi en réponse, court : fichiers ; choix (shader, traînées, AUTO, commande à la souris) et leurs sources ; vérifications et images par seconde ; écarts avec l'image de référence ; questions avec leur défaut ; ce qu'ETDEL doit essayer.
