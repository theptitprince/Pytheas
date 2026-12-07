<!-- ETDEL © 2026 — tâche : configurateur des cabines, radar et ECDIS hors de la liste des contenus d'un écran -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Agent : `instructeur` (lis ta définition `_SIMU\.claude\agents\instructeur.md`, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, et dans `docs/50_postes.md` le § 11.11 et l'« À faire » 0.31.0, première remarque d'ETDEL du 16/11/2026).

## Besoin (ETDEL, 16/11/2026)
`Phileas-Radar.exe` et `Phileas-ECDIS.exe` ne savent faire qu'une chose : il n'y a rien à choisir. « ECDIS » et « Radar » sortent de la liste des contenus d'un écran au configurateur ; un écran radar ou ECDIS porte son type d'office, l'instructeur le rattache seulement à une cabine, et le type s'affiche à titre indicatif.

## Ce qui existe déjà (ne pas refaire)
- L'écran annonce déjà son application (message `ecran`, champ `application` : `vue`, `instruments`, `radar`, `ecdis` ; `poste/ecran_configuration.gd`, `poste/applications.gd`) ; le serveur la garde et la publie avec chaque écran (`cabines.py`). **Aucun changement de protocole ni de serveur** : tu ne touches ni à Pytheas, ni à `reseau/`, ni à `poste/`.
- Les rôles `radar` et `ecdis` d'une place restent ceux du protocole : les cabines déjà enregistrées par ETDEL (`enregistrements/cabines/*.toml`) se rechargent sans changement.

## Travail, dans `Phileas/instructeur/configurateur/` seulement
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\configurateur_phileas` (branche `chantier/configurateur`), déjà créée depuis `main` (24b2da3) ; n'écris nulle part ailleurs (ton compte rendu excepté).
1. `modele_cabine.gd` :
   - `CHOIX` (liste proposée) perd `CHOIX_ECDIS` et `CHOIX_RADAR` ; leurs libellés restent pour l'affichage (`texte_roles` rend toujours « ECDIS » ou « Radar » pour une place de ce rôle) ; `choix_de` et `roles_depuis` ne changent jamais le rôle d'une place radar ou ECDIS en autre chose.
   - `roles_par_defaut(ecran)` : `radar` pour l'application `radar`, `ecdis` pour `ecdis` (vue 3D pour `vue`, conning sinon, comme aujourd'hui).
   - `attribuer` (écran déposé sur une place existante, qui garde ses réglages) : si l'écran est radar ou ECDIS, la place prend son rôle ; si la place était radar ou ECDIS et que l'écran est d'une autre application, elle prend `roles_par_defaut(ecran)`. Dans les autres cas, rien ne change.
2. `configurateur.gd` (et `plan_cabine.gd` si besoin) : pour une place radar ou ECDIS, la liste des contenus et les cases d'onglets sont inactives et le type (« Radar », « ECDIS ») est montré à titre indicatif, à l'endroit de la liste ; tout le reste de la place se règle comme avant (nom, position, taille, pose, GPS et gyro, plein écran, son). Attention aux trois usages de `Modele.CHOIX` par rang (`_choix_role`, vers les lignes 700, 932 et 1224) : un rôle hors de la liste ne doit ni planter ni être réécrit.
3. Un essai court des fonctions pures touchées de `modele_cabine.gd` (rôles par défaut selon l'application, dépôt d'un écran radar sur une place de conning, dépôt d'un écran d'instruments sur une place radar, place radar gardée par `choix_de` puis `roles_depuis`), lancé en `godot --headless` ; dis où tu le ranges d'après ce que fait déjà le dépôt.

## Hors de la tâche
Écran d'accueil de Phileas (`poste/accueil.gd`), refus côté serveur d'un rôle qui ne va pas à l'application, radar et ECDIS côte à côte sur un écran, toute retouche du plan ou des autres réglages.

## Vérifications à faire toi-même (courtes)
- `godot --headless --path . --import` dans la copie de travail : aucune erreur de script.
- Ton essai court passe.
Les contrôles longs (poste instructeur réel avec des fenêtres radar et ECDIS hors écran, captures, dossier d'essai) sont faits par l'orchestrateur : ne les lance pas.

## Compte rendu
Court, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\configurateur_radar_ecdis.md` : fichiers touchés et lignes, ce que tu as vérifié et son résultat exact, défauts pris, ce qui reste douteux. Termine-le par une liste de références (documents utilisés, puis utiles).
