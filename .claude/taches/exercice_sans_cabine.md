<!-- ETDEL © 2026 — tâche : préparer un exercice sans cabine, étapes de code (poste instructeur et serveur) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Lis `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, dans `docs/50_postes.md` les § 10.2 et 11.11 et l'« À faire » 0.31.0 (deuxième remarque d'ETDEL du 16/11/2026), puis **l'étude** `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\exercice_sans_cabine_etude.md` en entier : la solution retenue (A) y est décrite, relue et confirmée dans le code par l'orchestrateur.

## Besoin (ETDEL, 16/11/2026)
On prépare d'abord l'exercice, on attribue les cabines ensuite : un navire ajouté sans cabine libre reste un navire joué en attente de cabine, au lieu de partir au trafic ; l'exercice s'enregistre ainsi.

## Solution (A) : une cabine nommée d'office
Aucun champ nouveau, aucun changement de protocole, de `salle.py` ni de format de scénario. Deux étapes sur des fichiers disjoints, chacune à son agent.

### Étape 1 — agent `instructeur`, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur_phileas` (branche `chantier/instructeur`)
Fichier : `instructeur/instructeur.gd` seulement (plus ton essai court, rangé avec les `outils/verifier_*.gd`). Ne touche pas à `instructeur/configurateur/` (un autre agent y travaille dans une autre copie).
- `cabine_libre` (vers l. 1247) : quand toutes les cabines sont prises, rend « Cabine k », k le premier entier ≥ 1 dont le nom n'est ni dans `noms_cabines()` ni porté par un navire de la préparation ; plus jamais `""`.
- `ajouter_navire` (vers l. 1273) : la notification « ajouté au trafic » disparaît ; à la place, quand la cabine est une cabine nommée d'office, « « <nom> » en attente de cabine (<Cabine k>) ».
- `_changer_navire` (vers l. 1402) : donner à un navire une cabine déjà prise **échange** les deux cabines (l'autre navire prend celle du navire choisi) au lieu de l'envoyer au trafic.
- Tri de `noms_cabines()` : « Cabine 10 » ne doit pas passer avant « Cabine 2 » (tri naturel de Godot, une ligne).
- Essai court des fonctions touchées (trois navires ajoutés sur une préparation vide : trois joués, cabines distinctes ; échange ; noms d'office sans collision), en `godot --headless`.

### Étape 2 — agent généraliste, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur` (branche `chantier/instructeur`, Python du `.venv` du chantier)
Fichier : `pytheas/serveur/reseau.py` seulement (plus son test dans `tests/`).
- Le message `cabines` part aussi au poste instructeur quand la préparation change (après `diffuser_salle`, vers l. 1763), pour que la cabine d'attente et son avertissement paraissent dès l'ajout du navire.
- À l'ouverture du poste instructeur (vers l. 933), `cabines` part aussi quand des navires de la préparation ont une cabine, même sans écran ni disposition.
- Rien d'autre : pas de message nouveau, pas de champ nouveau, version du protocole inchangée.
- Un test court à côté de ceux qui éprouvent déjà la diffusion de `cabines` ; puis seulement les tests du fichier ou du dossier concerné (la suite entière est lancée par l'orchestrateur).

## Hors de la tâche
Notification au clic sur Lancer, disposition figée monde chargé, suppression d'une cabine au configurateur (ses navires passent toujours au trafic), tout champ `joue` séparé de la cabine.

## Compte rendu
Court, un fichier par étape dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` (`exercice_sans_cabine_phileas.md` pour l'étape 1, `exercice_sans_cabine_serveur.md` pour l'étape 2) : fichiers et lignes, vérifications et leur résultat exact, défauts pris, ce qui reste douteux ; références à la fin.
