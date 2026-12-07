<!-- ETDEL © 2026 — tâche : liste de contrôle du trafic et du poste instructeur, jouée en essai réel (relevé, aucune correction) -->
Tu tournes sans personne pour te répondre. Tu ne modifies aucun fichier suivi par git : relevé seulement. Écriture permise : ton rapport `.claude\taches\journal\trafic_controle.md`, tes captures dans `_SIMU\captures\trafic\controle_27_11\`, ton scratchpad (pilotes, journaux, enregistrements, APPDATA). Compte rendu court à la fin (défauts, conformes, non éprouvés, PID arrêtés).

## Cadre
Lis `CLAUDE.md`, `docs\00_cadre.md`, `docs\50_postes.md` (§ 9, § 10.1, § 10.2, § 11, « À faire » 0.31.0), puis le relevé précédent `.claude\taches\journal\trafic_verification.md` (17/11/2026, fait AVANT la fusion de `chantier/instructeur`) : tu reprends sa méthode (scripts pilotes `--script` qui appellent les vraies fonctions de la page, clics et touches injectés), ses captures sont dans `captures\trafic\`.

Code essayé : `main` d'aujourd'hui, par les copies de travail (identiques à `main`) :
- serveur : `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur`, lancé depuis ce dossier par `.venv\Scripts\python.exe -m pytheas.serveur …` (jamais `python` ni `py` nus) ; vérifie une fois `pytheas.__file__` (doit être dans la copie). Zones présentes : `essai`, `port_2000`, `le_havre`, `manche`.
- postes : `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur_phileas` ; d'abord une fois `godot --headless --path <copie> --import`.

Hygiène :
- Ports 47970 (TCP) et 47971 (UDP) seulement ; jamais 47300, ni 47330 à 47333.
- `--enregistrements`, `APPDATA`, `LOCALAPPDATA` dans ton scratchpad ; `Pytheas\enregistrements` intact.
- Serveur et poste en deux commandes séparées (serveur en arrière-plan) ; aucune suppression de dossier dans une commande.
- Fenêtres Godot hors écran (`--position -6000,-6000 --audio-driver Dummy`) ; un seul Godot à la fois (le PC est partagé avec d'autres sessions) ; tu arrêtes chaque processus que tu as lancé, par son PID (`taskkill /PID … /T /F`), et tu le notes.
- Pour chaque point : ce que tu as fait, attendu, obtenu, preuve (ligne de journal, capture). Pas de cause supposée sans lecture du code (fichier et ligne).

## Liste de contrôle
A. Corrigé par `chantier/instructeur`, jamais vu à l'écran (relevé du 17/11, points 1 à 5, 8, 9, 11) : capture à chaque fois.
1. Vitesse « 0 » tapée sans Entrée, puis « Placer sur la carte », clic : navire à 0 nd.
2. Même chose pour cap, vitesse au départ, vitesse ensuite, attente (au moins deux de ces champs).
3. Virgule décimale : « 2,5 » → 2,5 nd.
4. Vitesse d'un navire de trafic sans route mise à 0 (préparation, puis exercice en cours) : u = 0 au serveur et vitesse visible au poste.
5. Route avec un point hors zone en préparation : refusée, motif sous l'éditeur, navire resté valide et présent au lancement.
6. « Placer » et « Tracer » exclusifs ; « Placer » reste armé après un ajout réussi ; Échap désarme.
7. Liste du trafic : hauteur, lignes entières, navire choisi visible.
8. Clic simple sur la carte page Trafic : choisit, ne déplace pas ; glissé : déplace (préparation).
B. Mis de côté, à reproduire :
9. Arrêt par « Vitesse ensuite 0 » au dernier point : phase affichée au poste après l'arrêt (le 17/11 : « vers le point N » indéfiniment). Note le message reçu par le poste (champ et valeur).
10. Plantage du poste au passage à la page Trafic : exercice en cours, un navire choisi, au moins 30 allers-retours entre pages avec choix d'un navire différent à chaque fois, sur `port_2000` puis sur `manche` ; garde le journal Godot entier et le code de sortie.
C. Vitesse nulle (ETDEL : « presque impossible à donner ») : depuis le seul poste, sans connaître le code, donne 0 nd à un navire de trafic de toutes les façons qu'offre la page (création, navire choisi, route, point), en préparation et en cours. Compte les gestes et dis lesquels échouent ou trompent.
D. Navire « à quai » : sur `port_2000`, `le_havre` et `manche`, un navire de trafic posé à quai par le poste : statut `a_quai`, écart au quai (5 m au plus, décision d'ETDEL), immobile 10 min à ×20, feux, déplacement ensuite, enregistrement et rechargement.
E. Déroulé : Lancer, Déclencher, pause, ×20, retrait et ajout en direct, route en direct, fins stopper/boucler/disparaître, enregistrer et recharger.
F. Cabine (`--role conning` puis `tout_en_un`, `--navire` = nom du navire joué du scénario) : relève seulement, sans modifier : flèches ▲ ▼ du conning en marche avant et arrière (capture), un navire de trafic vu en AIS et à la vue (feux de nuit). Ces fichiers ne sont pas à nous : un défaut ici se note, rien de plus.
G. Configurateur de cabine : radar et ECDIS absents de la liste des contenus.

Non demandé ici : le lanceur `Pytheas.exe` (construction à part), la cabine reconnectée « /2 » (étudiée à part).

## Rapport
`.claude\taches\journal\trafic_controle.md` : défauts par gravité, gênes, conformes, non éprouvés, PID ; puis Références (documents utilisés, puis utiles).
