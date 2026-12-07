Tâche : suites des corrections de Phileas (poste de conduite et poste instructeur, Godot 4.7.2). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_corrections.md`. Périmètre : `D:\CLAUDE_CODE\_SIMU\Phileas` sauf `socle/geo.gd` et `poste/vue3d/` (une autre session y travaille).

1. `docs/50_postes.md` § 10.2 : le serveur déplace maintenant un navire en pause ou non. Si le poste instructeur (`instructeur/instructeur.gd` vers 1214) refuse ou grise le déplacement hors pause, retire cette garde.
2. Poste instructeur : `disposer`, `charger`, `basculer` sont refusés par le serveur tant que la salle est en cours : le configurateur les grise déjà ; vérifie qu'aucun geste en cours ne part au serveur à l'instant où le monde se charge, ou que le refus est affiché proprement.
3. Options d'essai sans usage : `--exercice-essai` et `--environnement-essai` (lues par `instructeur/instructeur.gd`) ; aides d'essai mortes `point_cible`, `presser`, `cibles_ecran` de `poste/appareils/appareil.gd` et `instrument_openbridge.gd` ; sections « Essais » de `appareil_navipilot.gd` et `appareil_nl95.gd`. Retire ce qui n'a plus d'appelant (cherche-les tous). Garde `--meteo-essai` (cité au § 11.2).
4. `docs/20_instruments.md` § 6.8 : le RD-33 est prévu ; il n'est pas proposé à l'écran d'accueil (`poste/accueil.gd`). Propose-le comme les autres appareils.
5. Onglet Signaux du conning (`conning/onglet_signaux.gd`) : il affiche le navire et la distance du dernier son entendu. Règle 4 de `CLAUDE.md` et § 6 : un poste ne montre que ce que montrerait un vrai navire. Si ce n'est pas une information qu'un vrai navire a, retire-la.

Vérification : `godot --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` sans erreur ; serveur réel sur ports libres (`.venv/Scripts/python.exe -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier <fichier temporaire>` depuis `D:\CLAUDE_CODE\_SIMU\Pytheas`) et Phileas sans écran dans les rôles `conning`, `rd33`, `tout_en_un` et en poste instructeur : 0 « SCRIPT ERROR ».

À la fin, écris ton rapport (fichiers modifiés, vérifications, ce qui reste) dans `.claude/taches/journal/phileas_suites.md`, et rends-le aussi en réponse.
