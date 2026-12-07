Tâche : jalon 0.30.0 « Instructeur et cabines » de Phileas, hors ce qui attend le monde. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Lis d'abord `.claude/taches/brief_corrections.md`, puis `docs/50_postes.md` (§ 10.2, § 11 en entier et l'« À faire 0.30.0 ») et `docs/20_instruments.md` (§ 6.5 et l'« À faire 0.30.0 »).

Périmètre : `D:\CLAUDE_CODE\_SIMU\Phileas` sauf `socle/geo.gd`, `poste/vue3d/`, `reseau/protocole.gd`, `poste/conning/onglet_pilote.gd` et `poste/appareils/appareil_navipilot.gd` (une autre tâche y aligne les constantes en ce moment ; si tu dois y toucher, décris le changement). Le serveur Pytheas est hors périmètre (une autre tâche y travaille) : si un point demande un changement côté serveur ou protocole, ne le fais pas, décris-le exactement.

À faire : chaque ligne des deux « À faire 0.30.0 », telle qu'elle est écrite, SAUF :
- ce qui attend le monde ou ses cartes : ECDIS provisoire sur S-57, essai réel d'OpenCPN, fichiers de séance ;
- ce qui est dans `poste/vue3d/` (plein écran de la vue 3D, plusieurs vues côte à côte, hauteur d'œil) : décris ce qu'il faudrait ;
- l'APK Android (JDK et SDK absents) ; la mise à l'échelle des pages sur téléphone peut se faire dans le code ;
- les essais que seul ETDEL peut faire (écrans physiques, vrai pointeur, appareil Android, validation de la prise de commande) : liste-les pour lui.
Décisions d'ETDEL à appliquer : une copie de Phileas par fenêtre, une fenêtre peut couvrir plusieurs écrans ; taille physique de l'écran saisie à la main si Windows ne la donne pas, et taille de la fenêtre récupérée aussi ; un seul poste instructeur actif (plus tard peut-être plusieurs écrans et vues) ; modules désactivés au lancement seulement (`--sans-module`) ; poste instructeur et menus propres à Phileas en français, tout ce qui est à bord en anglais.

Corrige aussi l'échelle de profondeur du FE-700 à 5 m, graduée « 0 1 3 4 5 » (`poste/appareils/appareil_fe700.gd`, vu sur `D:\CLAUDE_CODE\_SIMU\captures\appareils_0_31_0\fe700.png`).

Vérification : `godot --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` sans erreur ; serveur réel sur ports libres (depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv/Scripts/python.exe -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier <fichier temporaire>`, et une fois avec `--labo`) ; Phileas sans écran en poste instructeur et dans les rôles touchés : 0 « SCRIPT ERROR ». Captures du poste instructeur et du configurateur avant et après, en fenêtre de capture qui se ferme seule, dans `D:\CLAUDE_CODE\_SIMU\captures\instructeur_0_30_0\` ; regarde-les et dis ce qui ne va pas.

À la fin, écris ton rapport (lignes de l'À faire faites ou non, fichiers, ce qui demande le serveur, essais à faire par ETDEL, captures) dans `.claude/taches/journal/instructeur_0_30_0.md`, et rends-le aussi en réponse.
