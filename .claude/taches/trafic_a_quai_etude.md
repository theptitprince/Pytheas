<!-- ETDEL © 2026 — tâche : trafic, état « à quai », étude avant de coder (lecture seule) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le et continue. **Lecture seule** : tu ne modifies aucun fichier, hors ton compte rendu ; tu ne lances ni serveur ni fenêtre ; jamais `python` nu.

Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/00_cadre.md` (§ 4.4, § 4.5, § 4.8), `docs/90_organisation.md` (§ 14.1), dans `docs/50_postes.md` le § 9 en entier, le § 10.2 (page « Trafic et routes ») et l'« À faire » 0.31.0 (ligne « Trafic, état « à quai » ») ; dans `docs/10_physique.md` le § 5.10 ; dans `.claude\taches\journal\trafic_verification.md` les constats 6, 12, 13 et 15 ; le début de `.claude\taches\journal\defenses_quais_etude.md` (« Ce qui existe déjà » : faces de quai des zones du monde).

## Décisions d'ETDEL (17/11/2026)
Un navire de trafic posé près d'un quai vient s'y coller et tient sa position.
- Il prend le quai s'il est posé à moins d'**une largeur de navire** de la face.
- Le **bord d'accostage** est celui que donne son cap au moment de la pose (il s'aligne sur la face, du côté où il était le plus près d'être parallèle).
- Il est **collé** à la face du quai (pas de défenses aujourd'hui sur les quais des zones du monde).
- **Feux** selon le RIPAM : aucun feu de navigation pour un navire amarré ; éclairage des ponts allumé la nuit.
- Non tranché, défaut à appliquer et à signaler : aucun mouvement illustratif (roulis, tangage) pour un navire à quai ; AIS « amarré » ; appareillage par une route à heure de départ, le statut repassant alors à « route ».

## Ce que je te demande
Dans `main` de `D:\CLAUDE_CODE\_SIMU\Pytheas` et de `D:\CLAUDE_CODE\_SIMU\Phileas` (ne lis pas `chantiers\`) :
1. **L'existant**, fichier et ligne : statuts du trafic (`STATUTS_TRAFIC`, `feux_navire.STATUTS`, état AIS), comment un navire de trafic subit les contacts (refus « contact au départ » d'`exercice.py`, figeage en cours), ce que le moteur sait des faces de quai d'une zone du monde (`zone.py`, `_quais_monde`) et si elles sont accessibles là où un navire de trafic est posé (préparation, ajout en direct, déplacement), comment les mouvements illustratifs et les feux d'un navire de trafic sont calculés, l'éclairage des ponts des modèles (§ 8.7) et ce que la vue 3D en montre pour un navire de trafic.
2. **Le plus petit changement** qui donne ces décisions. Où se fait l'accostage : au serveur (Python calcule : la position collée est celle du monde) ; à quel moment (pose en préparation, ajout en direct, déplacement) ; ce que devient le navire si le quai ne tient pas toute sa longueur ; comment le contact avec son propre quai cesse de le refuser ou de le figer sans toucher au contact avec un autre navire. Un statut de plus ou un état à part : compare et retiens.
3. **Protocole** : ce qui change (valeur de statut de plus, champ), et si la version doit monter d'après la règle du § 4.4 ; rejeu au bit près.
4. **Poste instructeur** : le plus petit geste (le statut « À quai » choisi dans la liste des statuts avant de poser, ou l'accostage d'office dès qu'on pose à moins d'une largeur d'une face) ; dis ce que tu retiens et ce que cela change pour les gestes d'aujourd'hui.
5. Découpe en étapes petites, chacune avec son agent (§ 14.1), ses fichiers, son essai court, l'ordre, celles qui peuvent tourner ensemble ; le code se fera dans `chantiers\instructeur` (Pytheas) et `chantiers\instructeur_phileas` (Phileas).
6. Les questions qui restent pour ETDEL, chacune avec son défaut.

## Compte rendu
Deux pages au plus : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_a_quai_etude.md`, références à la fin. Ta réponse finale en reprend l'essentiel.
