Tâche : plein écran choisi par place (demande d'ETDEL du 15/11/2026 : « que les fenêtres de vue 3D ne se lancent pas en plein écran, ou du moins qu'on puisse activer ou non cette option dans la console instructeur lors de la création de cabine »). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Lis d'abord `docs/50_postes.md` § 11.11 (configurateur), puis le code concerné.

## Constat (agent principal)
Aujourd'hui, toute fenêtre de cabine passe en plein écran avant de connaître sa place : Phileas Vue au lancement (`poste.gd`, `_ready` : `application == Applications.VUE and not _arguments.fenetre`) et toute fenêtre qui devient un écran de cabine (`devenir_ecran_de_cabine`). Seule F11 (action `plein_ecran`) en sort. Une fenêtre déplacée sur un autre écran du même PC garde sa place (`cabines.annoncer`, `actuel`).

## Ce qui est voulu (contrat)
1. **Champ de place `plein_ecran`** (booléen, **défaut faux**, choix d'ETDEL du 15/11/2026 : case décochée par défaut) dans `_PLACE` et dans `affectation`, comme `son` et `portrait` ; configuration enregistrée sans ce champ : en fenêtre.
2. **Configurateur** (agent `instructeur`, `Phileas/instructeur/configurateur/`) : case « Plein écran » dans le panneau de la place, près de « Sortie son » et « Sens », pour toutes les places ; `regler_place("plein_ecran", …)`, envoyée par `modele_cabine.pour_envoi`. Infobulle courte (français, poste instructeur). Sans effet visible sur un téléphone ou une tablette (toujours plein écran) et pour une place à écrans joints (la fenêtre couvre ses écrans) : la case reste, ces deux cas sont dits dans l'infobulle.
3. **Fenêtre** (agent `interface`, `Phileas/poste/poste.gd`) : plus de plein écran avant la place (ni au lancement de Phileas Vue, ni dans `devenir_ecran_de_cabine`) : la fenêtre s'ouvre en fenêtre sur son écran ; à chaque affectation (configuration comme simulation), plein écran si `plein_ecran`, sinon en fenêtre, appliqué seulement quand la valeur reçue change (une affectation renvoyée ne défait pas un F11). Inchangés : `--fenetre` (jamais plein écran), `--plein-ecran`, `--ecran` du lanceur, Android (toujours plein écran), écrans joints (`_couvrir_ecrans` prime : revenir d'écrans joints à un seul écran suit `plein_ecran`), F11. Fenêtres secondaires de la vue 3D (`passerelle_3d.gd`) : suivent la fenêtre principale à leur ouverture, comme aujourd'hui.
4. **Serveur et protocole** (agent principal) : `protocole.py` (`_PLACE`, affectation), `cabines.py` (place, affectation, configuration enregistrée, comme `portrait`), `PROTOCOLE_RESEAU.md` (0.31.0), un exemple `exemples_protocole/` avec `plein_ecran = false`, essai dans `tests/serveur/test_instructeur_cabines.py` ; miroir `Phileas/reseau/protocole.gd`. Consignes `docs/50_postes.md`.

## Étapes
- Étape 1 (agent principal) : serveur, protocole, miroir, consignes.
- Étape 2, en même temps, sur des fichiers distincts : agent `interface` (`Phileas/poste/poste.gd` seulement) et agent `instructeur` (`Phileas/instructeur/configurateur/` seulement). Ni `Phileas/reseau/`, ni Pytheas, ni `docs/`.
- Étape 3 : relecture indépendante, corrections.

## Vérification
`"$GODOT_PYTHEAS" --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` sans erreur ; serveur réel sur ports libres (depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv/Scripts/python.exe -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier <fichier temporaire>`), arrêté **par son PID seulement** ; fenêtres sans écran contre lui : 0 « SCRIPT ERROR ». Interface : journal de la fenêtre montrant le mode appliqué à l'affectation (place à `plein_ecran` faux puis vrai). Instructeur : capture du panneau de la place avec la case, dans `D:\CLAUDE_CODE\_SIMU\captures\plein_ecran\` (fenêtre qui se ferme seule, sans prendre la main sur l'écran d'ETDEL) ; regarde-la, dis ce qui ne va pas, corrige.

## Interdits
Pas de commit (l'agent principal committe). Ne touche ni `chantiers\`, ni `Monde\`, ni `pytheas/commun/geo.py`, ni `Phileas/socle/geo.gd`. Ne ferme aucun programme d'ETDEL.

## Rapport
Fichiers, choix, vérifications avec leur sortie réelle, ce qui reste à essayer par ETDEL, dans `.claude/taches/journal/plein_ecran_place_<agent>.md`, rendu aussi en réponse.
