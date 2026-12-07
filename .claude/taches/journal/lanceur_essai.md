<!-- ETDEL © 2026 — journal d'essai : lanceur Pytheas.exe et poste instructeur (construction defauts_instructeur) -->
# Essai du lanceur Pytheas.exe (27/11/2026)

## Fait
Construction `chantiers\defauts_instructeur\dist` (Pytheas 0.27.0). `Pytheas.exe --port-tcp 47410 --port-udp 47411` lancé depuis `dist\Pytheas` (console simulée par tube : sortie lue dans un fichier, Entrée envoyée sur l'entrée standard). APPDATA et LOCALAPPDATA au scratchpad. Avant : aucun processus sur 47300 ni 47330-47333 (netstat). Aucun `config_locale.toml` écrit : `--port-tcp/--port-udp` suffisent.

## Attendu (§ 10.2)
Serveur démarré en préparation, poste instructeur ouvert par le serveur, connecté ; fermer le poste n'arrête pas le serveur, Entrée le rouvre ; charger zone et scénario, Lancer, Déclencher ; cabine conning connectée.

## Obtenu
- Serveur : « préparation, zone « manche », 0 navire(s) » ; écoute 0.0.0.0 TCP 47410 / UDP 47411 ; « Cabines : 192.168.1.250 — port 47410 » ; `PRET`. Premier lancement : rendu S-57 de la carte de la zone `manche` (nombreux `XX*.000` → `carte/rendu_s57/*.json`), écrit dans `dist\Pytheas\monde\manche\paquet`, quelques dizaines de secondes ; `enregistrements\` créé avec `.pare_feu_signale`.
- Le poste instructeur s'ouvre **tout seul au démarrage** (« Poste instructeur ouvert par le serveur ») : pas besoin d'Entrée la première fois. Session 1, rôle instructeur, 38 cartes S-57 lues.
- Poste fermé (tué) : console « Poste instructeur fermé : Entrée pour le rouvrir, Ctrl+C pour arrêter le serveur » ; Entrée donnée : poste rouvert, session 2, mêmes cartes. Le serveur n'a pas bougé.
- Poste : zone « Manche (manche) » sélectionnée ; listes Scénario et Navires **vides** ; « Lancer l'exercice » grisé. Pas de scénario à charger ni d'ordre Lancer/Déclencher possible.
- Cabine `Phileas-Instruments.exe -- --serveur 127.0.0.1 --port-tcp 47410 --role conning --fenetre` : session 3 ouverte (rôle cabine, fenêtre conning, écran 1 « instruments, libre »), « Connecté — 127.0.0.1:47410 », bandeau « Exercice en préparation » ; indicateur « En attente des états (UDP)… » (aucun navire, rien à publier ; non tranché). Instruments sans valeur (« ---.-° »).
- Navires : bilan « 0 navire(s) » : `dist\Pytheas\navires\` est vide. Cela empêche : ajouter un navire au poste (liste vide), donc aucun exercice lançable, ni Lancer ni Déclencher, ni cabine avec navire joué. Le lanceur le dit seulement dans la ligne du serveur « 0 navire(s) » (pas d'avertissement explicite) ; la consigne est dans `NOTICE_ZONES_NAVIRES.md` (« Pytheas est livré vide »). Rien copié.
- Pas d'erreur de la console ni de la cabine (stderr vide).

## À signaler
- Pare-feu Windows : boîte « Voulez-vous autoriser … pytheas.exe » apparue à l'écran, devant les fenêtres (visible sur les captures) ; je n'ai pas répondu (réglage de sécurité). Elle est restée ouverte.
- Fenêtres Godot (poste et cabine) ouvertes à l'écran, aucune option du lanceur pour les placer hors écran ; les captures montrent aussi des fenêtres d'autres sessions.
- Doc § 701 : « Entrée dans la console » n'est utile qu'après fermeture du poste ; l'ouverture initiale est automatique.

## Preuves
Console : scratchpad `console.txt`. Captures : `captures\trafic\lanceur\01_instructeur_ouvert.png`, `02_instructeur_rouvert.png`, `03_cabine_conning.png`.

## PID (tous arrêtés par `taskkill /PID … /T /F`, ports libérés, aucun reste)
Premier essai (sortie perdue, relancé) : 21848 (lanceur), 5548 (serveur), 23096 (poste). Essai retenu : lanceur 3976, serveur 26412, poste 28244 puis 22496 (réouverture), cabine 9064.

## Non vérifié
Chargement de scénario, Lancer, Déclencher (aucun navire) ; réception UDP des états par la cabine avec un navire ; vraie console interactive (tube utilisé) ; sortie du lanceur par Ctrl+C ; clic « Arrêter le serveur ».

## Références
### Documents utilisés
- `docs/50_postes.md` (§ 10.2, « À faire » 0.31.0) ; `pytheas/lanceur/__init__.py` ; `dist\Pytheas\NOTICE_ZONES_NAVIRES.md` ; `config_locale.exemple.toml`.
### Documents utiles
- `docs/00_cadre.md`, `docs/90_organisation.md`.
