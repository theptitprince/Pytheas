Tâche (agent instructeur) : échelle du texte du poste instructeur, remarque d'ETDEL du 15/11/2026 : « La fenêtre instructeur... Il va falloir "densifier", les menus prennent beaucoup de place car grosses polices. » Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Lis d'abord `Phileas/socle/echelle_texte.gd`, puis `Phileas/instructeur/instructeur.gd` (`TAILLE_TEXTE`, `echelle_texte`), et la façon dont le poste de conduite règle la sienne (`Phileas/poste/poste.gd`, actions `texte_plus`, `texte_moins`, `texte_ecran` ; `Phileas/entrees/touches.gd`).

## Constat (agent principal)
Le poste instructeur écrit en 12 px logiques, multipliés par l'échelle du texte (`content_scale_factor`), qui vaut par défaut le facteur d'échelle de l'écran (sous Windows : sa densité rapportée à 96 ppp, souvent 125 % ou 150 %). Rien au poste instructeur ne permet de la changer, alors que la cabine a Ctrl + / Ctrl − / Ctrl 0 (crans de 75 % à 200 %, gardés dans user://). Tout grossit ensemble : textes, boutons, marges. Mesure du 15/11/2026 : Godot lit 96 ppp sur les deux écrans d'ETDEL (Windows à 100 %) et le poste instructeur exporté n'a aucun réglage gardé : il est déjà à 100 % ; ETDEL veut pouvoir descendre en dessous (90 %, 80 %, 75 %).

## Ce qui est voulu
1. Au poste instructeur, les mêmes réglages qu'en cabine : Ctrl + (et + du pavé), Ctrl − (et − du pavé) changent l'échelle d'un cran ; Ctrl 0 revient à celle de l'écran ; réglage gardé (`EchelleTexte`, son fichier de réglages, comme en cabine). Reprends l'existant (`EchelleTexte.changer`, `revenir` ou équivalent, `appliquer`), sans nouvelle classe. Les raccourcis ne doivent pas agir pendant la saisie dans un champ de texte (nom de place, écrans joints…) ni gêner les raccourcis déjà pris par le poste instructeur (vérifie-les).
2. Ne change ni `TAILLE_TEXTE` ni les tailles posées à la main : la densité vient de l'échelle choisie par ETDEL.
3. Si l'aide ou une liste des raccourcis du poste instructeur existe, ajoute-les-y.

Périmètre : `Phileas/instructeur/instructeur.gd` (et un fichier de `Phileas/instructeur/` s'il le faut). Ni `Phileas/socle/`, ni `Phileas/poste/`, ni `Phileas/reseau/`, ni Pytheas, ni `docs/`.

## Vérification
`"$GODOT_PYTHEAS" --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` sans erreur ; serveur réel sur ports libres (depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv/Scripts/python.exe -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier <fichier temporaire>`), arrêté **par son PID seulement** ; poste instructeur contre lui (`--cle-fichier`) : 0 « SCRIPT ERROR ». Captures (fenêtre qui se ferme seule, sans prendre la main sur l'écran d'ETDEL, sans écrire dans ses réglages : `--sans-reglages` ou un fichier de réglages d'essai) dans `D:\CLAUDE_CODE\_SIMU\captures\instructeur\` : page « Exercice » et page « Cabines » à 100 % et à 80 % ; regarde-les, dis ce qui déborde ou se coupe, corrige.

## Interdits et rapport
Pas de commit. Ne ferme aucun programme d'ETDEL. Rapport (fichiers, choix, vérifications avec leur sortie réelle, ce qui reste à essayer) dans `.claude/taches/journal/instructeur_echelle_texte.md`, rendu aussi en réponse.
