<!-- ETDEL © 2026 — tâche : cause du retard de la boucle physique pendant le chargement de la vue 3D (recette F3, défaut 1) -->
Tu tournes sans personne pour te répondre. Mesure et lecture seulement : **rien n'est codé**, aucun fichier suivi modifié, rien commité. Écriture : ton journal `.claude\taches\journal\recette_retard_chargement.md` et un dossier à toi dans le scratchpad (scripts de mesure, greffons, sorties). Lis `.claude\taches\recette_commun.md` (règles ; copies `chantiers\recette` = `main` Pytheas a21d6ab et `chantiers\recette_phileas` = `main` Phileas 21049af ; ports 47970/47971), `journal\recette_f3.md` (défaut 1) et `journal\recette_f1.md` (note sur `boucle.py:120`).

## Constat
Séance F3 (`D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-28_160824_manche_eflexer_maquette\anomalies.jsonl`) : 23 épisodes de retard entre 5 et 167 s simulées, 57,6 s d'horloge, retard max 1,009 s, pendant le chargement du monde par une `vue3d` ; pic de calcul d'un pas 47 ms, construction des états 73 ms au plus ; sans fenêtre 3,5 ms au plus.

## Hypothèses à trancher par mesure
(a) Le thread réseau (asyncio) sert les fichiers du monde (tuiles, banque, `plans_eau.json`, cartes…) pendant le chargement et tient le verrou de l'interpréteur (lecture, SHA, encodage, compression…), retardant le thread de la physique. (b) Simple concurrence CPU avec Godot.

## Mesure
1. Lis comment le serveur sert les fichiers du monde aux postes (grep du service de fichiers dans `pytheas\serveur\` : réseau, publication, protocole « fichier »/« monde »).
2. Serveur réel sur `manche` (`manche_eflexer_maquette`, ×1) avec, côté serveur, une mesure non intrusive : greffon de chronométrage chargé par ton script de lancement (monkeypatch dans un lanceur à toi du scratchpad qui importe le serveur de la copie, sans toucher au dépôt) ou un profileur d'échantillonnage externe s'il est déjà installé (sinon pas d'installation). Relève par pas la durée de `avancer` et l'intervalle entre pas, et la durée de chaque appel du service de fichiers ; liste ceux > 5 ms (nom du fichier, taille, opération).
3. Cas A : un client Python à toi qui demande exactement les mêmes fichiers que la `vue3d` au chargement (relève la liste dans le journal du serveur ou en écoutant une `vue3d` une première fois), sans Godot : isole le serveur. Cas B : une vraie `vue3d` hors écran. Cas C : Godot chargeant le monde sans serveur demandeur concurrent si possible (charge CPU seule), ou Godot contre un serveur sans service de fichiers sollicité.
4. Comparer les retards de la boucle et les durées de pas dans A, B, C ; charge CPU et processus lourds à côté.

## Rendu
Cause (hypothèse retenue, chiffres), appels coupables (fichier:ligne, durée), plus petite correction (description, fichiers, lignes ; non codée). Compte rendu court.
