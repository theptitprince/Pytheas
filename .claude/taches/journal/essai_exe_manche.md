<!-- ETDEL © 2026 — compte rendu : essai des exe du dossier d'essai sur le monde manche (23/11/2026) -->
# Essai des exe du dossier d'essai sur `manche` (23/11/2026)
Monde 606a73b8bca2 (paquet.json), Pytheas 0.27.0. Tout hors écran : serveur `Pytheas.exe serveur` (ports 47330/47331, `--enregistrements` au scratchpad), exe Godot en `--headless --quit-after N`. PC chargé (autres sessions). Essais 6 et 8 retirés par le coordinateur (zones du Havre et de Port 2000 supprimées).

| # | Essai | Verdict | Preuve |
|---|---|---|---|
| 1 | `--version`, zones, navires | passé | `Pytheas 0.27.0` ; `monde\` : essai, le_havre, manche, port_2000 ; 18 navires ; scénarios `manche_`, `le_havre_`, `port_2000_eflexer_maquette.toml` dans `_internal\pytheas\banc_essais\scenarios` |
| 2 | Serveur manche + conning | passé | `PRET tcp=47330 udp=47331` : 33 s après le lancement, dont les rendus S-57 (premier lancement : 17 rendus `carte/rendu_s57/*.json` créés, 63,6 Mo, 18 fichiers) ; 2e démarrage (carte déjà rendue) : prêt en moins de 12 s. Conning : `session établie ... scénario manche_eflexer_maquette, navire joué propre`, `état publié : exercice 1, pas 20271, en marche`, aucune erreur. |
| 3 | Vue 3D (`--role vue3d`) | passé hors écran | `index monde / balisage / tuiles/index.json / banque/catalogue.json lus` ; `vue 3D : marée au navire 7.93 m au-dessus du ZH` ; `décor : tuiles affichées par niveau { 9: 4, 11: 20, 13: 19, 15: 29 }, 159 placements, chargés en 11.5 s` (autre passe : `{ 9: 4, 11: 20, 13: 16, 15: 16 }, 155 placements, 8.3 s`). Aucune erreur de script (stderr vide). Rendu réel non vu (headless). |
| 4a | Radar | passé | en veille au départ (conçu ainsi : `emission := false`), il faut `--radar-essai emission=1` : `vidéo reçue à 1.5 NM (impulsion 0.07 µs, TX A, heure 288.40 s)`, `40550 rayons reçus, 0 datagrammes écartés`. Bilan serveur : grille 4297×5587 au pas de 36,27 m en 14,44 s, fenêtre fine 1 construite en 9,5 s au plus, 30,3 ms par lot (1,03 s au plus), 65 instantanés sautés, 0 erreur d'envoi. Le délai exact avant la fenêtre fine n'est pas daté par le journal (vidéo arrivée dans les 60 s). |
| 4b | ECDIS | passé | `carte S-57 ... lue` pour les 17 cellules (XX3BESIN à XX5P2000) ; stderr vide ; `ECDIS buzzer : 3 bips (Alarm)` x3 au départ (alarme attendue ? non vérifié). |
| 5 | Pytheas-Instructeur.exe | passé en partie | session `rôle instructeur` sans clé, 17 cartes S-57 lues, stderr vide. Page Trafic et clics non exercés (aucune interaction possible hors écran). |
| 7 | Nuit | partiel | serveur `--debut 2026-11-23T22:30Z` : démarre, vue chargée sans erreur (155 placements, 8,3 s) ; l'éclairage n'est pas observable hors écran. Rendu compatibilité : tous les exe annoncent déjà `rendu compatibilite (gl_compatibility)` par défaut ; Forward+ non essayé. |

## Erreurs et avertissements de journal
Aucun (tous les stderr vides). Serveur : aucune ligne d'erreur.

## Constats
- **`--navire propre`, pas `eflexer`** : avec `--navire eflexer` la fenêtre ne suit aucun navire (`navire joué ` vide) et le radar n'envoie rien (0 rayon, serveur sans processus radar). Ce n'est pas un défaut, mais l'argument ne dit rien quand le nom est inconnu : aucune erreur, silence total (à signaler à l'interface si on veut un message).
- `Pytheas.exe serveur --scenario <nom>` cherche le nom dans `<enregistrements>\scenarios\` quand `--enregistrements` est donné : avec `--enregistrements` au scratchpad, il faut donner le chemin du `.toml` (`_internal\pytheas\banc_essais\scenarios\...`) : `scénario introuvable : ...\enr\scenarios\manche_eflexer_maquette.toml`.
- Radar : le message demandait 0,75 M, la vidéo reçue est à 1,5 NM (portée automatique ou échelle non prise ; non cherché).
- `--sans-instructeur` n'existe pas sur `serveur` (il n'ouvre aucun poste d'office).

## Écrit dans `_SIMU_ESSAI`
`Pytheas\monde\manche\carte\` (17 rendus S-57 et leurs clés, 63,6 Mo, 18 fichiers), attendu au premier lancement. Rien dans `enregistrements\` (sessions au scratchpad). Les exe Godot ont pu écrire leurs données utilisateur (`%APPDATA%`), pas dans le dossier.

## PID
Lancés : 24068 (sorti seul, erreur d'argument), 29444 (serveur, arrêté par son PID), 6324 (serveur nuit, arrêté), exe Godot : 23596, 26592, 10436, 5908, 32504, 7116, 25336, 27016, 30728, 18172, 20048, 23732 (tous sortis seuls par `--quit-after`, sauf arrêt par PID au besoin). Aucun processus à moi ne reste.

## À voir par ETDEL (impossible hors écran)
Rendu 3D réel (tuiles, balisage, mer), nuit, Forward+, aspect du radar et fenêtre fine, ECDIS dessiné, page Trafic et carte de l'instructeur, cadence.

## Références
**Utilisés** : `Pytheas.exe --help` et `serveur --help` ; `Phileas\poste\arguments.gd` ; `poste\radar\ecran_radar.gd` ; `pytheas\lanceur\__init__.py` ; `Phileas\LISEZMOI.txt` ; scénario `manche_eflexer_maquette.toml` ; journal `phileas_monde_reseau.md`.
**Utiles** : `PROTOCOLE_RESEAU.md` (radar) ; `docs/30_monde.md` § 7.12 ; `docs/50_postes.md`.
