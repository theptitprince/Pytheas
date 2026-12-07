<!-- ETDEL © 2026 — compte rendu : poste instructeur sans clé, étape 2 (Phileas) -->
# Poste instructeur sans clé — étape 2, Phileas (17/11/2026)

Copie de travail `chantiers\instructeur_phileas`, rien commité, aucun serveur, Godot en `--headless`.

## Retiré
- `reseau/protocole.gd` : paramètre `cle` de `bonjour()` et son envoi ; `"cle"` de `_canonique_bonjour` ; trois commentaires (en-tête J6a, `ROLES`, doc de `bonjour`).
- `reseau/client_pytheas.gd` : `var cle` ; argument passé à `Protocole.bonjour` (`_commencer_presentation`) ; deux commentaires.
- `poste/arguments.gd` : `cle_fichier`, option `--cle-fichier` (aide, liste des options à valeur, `match`), fonction `lire_cle` (fin de fichier).
- `instructeur/instructeur.gd` (lignes de la clé seulement) : `client.cle = arguments.lire_cle()` dans `_ready` ; commentaires d'en-tête (clé, fichier, « nouvelle clé », liste des arguments). Le commit du jour (cabines nommées d'office) est intact.

## Usages hors fichiers autorisés
Aucun : recherche `lire_cle|cle-fichier|cle_fichier|client.cle|"cle"` sur `*.gd *.tscn *.bat *.md *.cfg *.json *.ps1 *.py` (hors `.godot`) : plus rien. Aucun `outils/` ne l'emploie. Le seul appelant de `Protocole.bonjour(` est `client_pytheas.gd` (arguments nommés par position, mis à jour).

## Vérifications
- `godot --headless --path . --import` (exe 4.7.2 appelé directement) : sortie 0, aucune ligne d'erreur ni d'analyse.
- `verifier_protocole.gd` : il lit les exemples dans le dossier passé après `--` (`... --script res://outils/verifier_protocole.gd -- <dossier exemples_protocole>`). Étape 1 pas rendue : les exemples des deux dossiers portent encore `"cle"`.
  - contre `Pytheas\...\exemples_protocole` (main) : 186 valides relues, 235 invalides refusées, **12 fautes** ;
  - contre `chantiers\instructeur\...\exemples_protocole` : identique, 12 fautes.
  Les 12 sont exactement : les 11 `bonjour*.json` qui portent `"cle"` (« forme canonique différente », le champ n'est plus conservé) et `invalides/bonjour_cle_nombre.json` (« trame acceptée », champ inconnu ignoré). Aucune autre faute : attendu tant que l'étape 1 n'a pas retiré le champ des exemples et supprimé cet invalide.
- `verifier_cabines_instructeur.gd`, `verifier_tuiles_monde.gd` : ne touchent ni aux arguments ni au client (seul `verifier_protocole.gd` référence le protocole) ; lancés, sans erreur de script (message de ressources en fin de sortie, courant).

## À repasser après l'étape 1
Relancer `verifier_protocole.gd` contre `chantiers\instructeur\pytheas\commun\exemples_protocole` : attendu 0 faute (10 bonjour sans clé, `bonjour_instructeur.json` sans clé, `bonjour_cle_nombre.json` supprimé). Puis l'import.

## Défauts pris / douteux
- Commentaires d'en-tête de `instructeur.gd` reformulés au plus court (« lancée seule (sans clé) ») ; rien d'autre touché.
- `connexion_automatique` reste utilisé ailleurs dans `instructeur.gd` : conservé.
- Les essais n'ont pas lancé de fenêtre : la connexion réelle (poste fermé puis rouvert) reste à l'essai d'ETDEL après fusion avec l'étape 1.

## Essai réel hors écran, sans clé (17/11/2026)
Poste de `chantiers\instructeur_phileas`, serveur de `chantiers\instructeur`, aucune option de clé nulle part. `APPDATA`/`LOCALAPPDATA` redirigés (dossier temporaire `sans_cle`), `--enregistrements` dans ce dossier.
- Serveur (PID 8476) : `.venv\Scripts\python.exe -m pytheas.serveur --preparation --zone essai --port-tcp 47940 --port-udp 47941 --enregistrements <tmp>\enreg --sans-journaux --sans-nmea --duree 1500` (sans `--instructeur`). Arrêté par `taskkill /PID 8476 /T /F` (enfants 3836, 4232) ; vérifié : plus de processus, plus de Godot, ports 47940-47941 libres.
- Postes : exe console de Godot appelé directement, `--path . --position -6000,-6000 --audio-driver Dummy res://instructeur/instructeur.tscn -- --serveur 127.0.0.1 --port-tcp 47940 --port-udp 47941 --capture <png> --capture-apres 6 --quitter-apres 9` (sans script pilote) ; pilotes seulement pour ajouter un navire, tenir une session ou mesurer l'attente (`--script`, mêmes arguments). L'exe console lance un enfant : `taskkill /T`.
- `--cle-fichier` : serveur : « error: unrecognized arguments: --cle-fichier x » (argparse, sortie 2) ; poste : « option ignorée : option inconnue : --cle-fichier » (et « x »), il se connecte quand même (`0_option_cle.png`) : ignorée et dite, non refusée.

1. Serveur seul, poste seul sans rien d'autre que l'adresse et les ports : entre, voyant vert, « EN PRÉPARATION » (`1_poste_seul_entre.png`, zone d'essai, aucun navire). Serveur : « rôle instructeur » ouverte puis « au revoir du client ».
2. Premier passage (pilote) : navire ajouté, « Cabine 1 » (`2a_premier_passage_navire_ajoute.png`). Puis trois réouvertures de suite : toutes entrent (« bilan connecte=true », sessions instructeur ouvertes une à une dans le journal) et `22_reouverture_1.png`, `23_reouverture_2.png`, `24_reouverture_3.png` montrent le navire ajouté sur la carte, « Cabine 1 » et l'avertissement rouge « Cabine 1 : aucun écran de conduite présent ».
3. Second poste pendant que le premier est connecté (pilotes ; A reste 22 s) : `3b_second_poste_refuse.png` : bandeau « Hors ligne — refusé par le serveur : un poste instructeur est déjà connecté à ce serveur : un seul à la fois » et, au centre, « Un seul poste instructeur à la fois : fermer l'autre poste ; celui-ci se connectera dès qu'il sera libre ». Serveur : « connexion n (127.0.0.1:…) refusée : un poste instructeur est déjà connecté à ce serveur : un seul à la fois », un essai toutes les 2 s. Fermeture propre du premier (`quit()`) à 1794932704590 ms, entrée du second à 1794932706173 ms : **1,6 s** (`3b_second_poste_entre.png`).
4. Premier poste tué par `taskkill /PID <pid> /T /F` pendant que le second attend : commande à 1794932949220 ms (heure relevée juste avant la commande), second entré à 1794932950365 ms : **1,2 s au plus** (le TCP local se ferme aussitôt ; serveur : « session 48 fermée : connexion perdue (ConnectionResetError) », puis le second ouvert). Captures du second : `4c_second_poste_refuse.png`, `4c_second_poste_entre.png`.
5. Fenêtre de cabine (`--role conning --navire conteneurs_blandine_delmas_1 --fenetre --sans-reglages`) lancée pendant qu'un poste instructeur est connecté : serveur « rôle cabine, fenêtre conning, navire « conteneurs_blandine_delmas_1 » » ; elle affiche « Exercice en préparation — conteneurs_blandine_delmas_1 (Cabine 1) », bilan connecte=true, aucune erreur (`5_cabine_conning_avec_instructeur.png`).
6. Gardien (`--instructeur`) : **non essayé**. `__main__.py` (`_GardienInstructeur.ouvrir`, 611-620) appelle `commande_instructeur(godot, rendu, adresse, ports)` sans `supplements` et le serveur n'a aucune option qui en passe ; `commande()` de `lanceur/__init__.py` (260-272) ne place que `--path`, `--rendering-method`, la scène et les arguments après `--` : pas de `--position`, donc la fenêtre s'ouvrirait sur l'écran d'ETDEL. Seul contournement : `--godot` vers un script enveloppe qui ajoute `--position` (non fait, hors consigne).
- Défaut de manipulation (sans effet sur les constats) : un premier enchaînement a laissé une chaîne de commandes d'essai concurrente qui a tué mon poste A au mauvais moment ; les mesures 3 et 4 retenues viennent d'enchaînements propres, les captures `4b_*` de cet enchaînement sont supprimées.
- Erreurs : aucune ligne SCRIPT ERROR ni Traceback dans les sorties retenues ; seuls refus du serveur : ceux attendus du second poste. Non montré : gardien et Entrée, poste réel de la fenêtre sans `--capture`, arrêt demandé par le poste (« Arrêter le serveur »).

## Références
Documents utilisés : `.claude/taches/instructeur_sans_cle.md` ; `.claude/taches/journal/instructeur_sans_cle_etude.md` ; `Phileas/outils/verifier_protocole.gd`.
Documents utiles : `docs/00_cadre.md` § 4.4 ; `docs/50_postes.md` § 10.2.
