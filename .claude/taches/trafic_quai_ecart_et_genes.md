<!-- ETDEL © 2026 — tâche : trafic à quai, écart maximal de 5 m ; page « Trafic et routes », quatre gênes d'emploi -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran. Deux étapes sur deux dépôts, une par agent : n'exécute que la tienne.

Lis `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, dans `docs/50_postes.md` les § 9 et 10.2 et l'« À faire » 0.31.0.

## Étape A — serveur, agent `scenarios`, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur`
Lis `.claude\taches\journal\trafic_a_quai_2.md` (règle d'accostage codée dans `pytheas/serveur/scenario/exercice.py`, fonction `accoster`).
**Décision d'ETDEL (17/11/2026)** : l'écart entre un navire de trafic à quai et la face du quai est de **5 m au plus** ; au-delà, l'accostage est refusé avec son motif, au lieu de poser le navire loin du quai. La distance de prise ne change pas : le navire prend le quai s'il est posé à moins d'une largeur de navire de la face.
- Dans `accoster`, la recherche de l'écart s'arrête à 5 m (constante nommée, commentée « valeur d'ETDEL du 17/11/2026 »), et non plus à B. Rien d'autre ne change (pas de 0,01 m, critères, tolérance de 1 mm, ordre des tests). Le motif du refus dit l'écart maximal.
- Test `tests\scenarios\test_trafic_a_quai.py` (non suivi par git, dans le chantier) : un cas admis sous 5 m (le quai 164 de `port_2000`, 1,4485 m, reste admis), un cas refusé qui était admis au-delà de 5 m (prends un point de la liste du journal, par exemple le Quai Pierre Callet à 27,22 m ou le quai 164 à 24,98 m), écart nul inchangé au bit près sur une face sûre. Repasse `tests/scenarios` et donne le résultat exact, puis refais le décompte des positions tous les 10 m pour le ferry et le chalutier sur les deux zones (essayées, admises, refusées par motif).
- Python : `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\.venv\Scripts\python.exe`, par ce chemin complet, `-m` depuis la racine du chantier (contrôle `pytheas.__file__`) ; jamais `python` ni `py` nus ; pas de `git stash`.
- Compte rendu : section ajoutée à `.claude\taches\journal\trafic_a_quai_2.md`.

## Étape B — poste instructeur, agent `instructeur`, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur_phileas`, dans `instructeur/` seulement
Lis dans `.claude\taches\journal\trafic_verification.md` les constats 5, 8, 9 et 11 (preuves, causes, fichiers et lignes relevés dans `main` ; la copie porte depuis des commits du jour : ne les défais pas) et `.claude\taches\journal\trafic_poste.md`.
**ETDEL a demandé (17/11/2026) la correction de quatre gênes d'emploi de la page « Trafic et routes »** :
1. **« Placer » et « Tracer » armés ensemble** (constat 5) : un seul mode armé à la fois ; armer l'un désarme l'autre.
2. **Virgule décimale refusée** (constat 8) : « 2,5 » tapé dans un champ numérique vaut 2,5, comme « 2.5 » ; à un seul endroit pour tous les champs du poste si c'est possible (le poste applique déjà le texte d'un champ à tout appui de souris, `PosteInstructeur._input`) ; couvre aussi la validation par Entrée.
3. **Liste du trafic trop courte** (constat 9) : elle prend la hauteur disponible de sa colonne (au moins huit lignes visibles à 1 600 × 900, sans faire sortir le reste de la page de l'écran) ; une ligne en rouge (navire invalide) reste lisible quand elle est choisie. Dis ce que tu as mesuré.
4. **« Placer » qui se désarme après chaque navire** (constat 11) : le mode reste armé pour poser plusieurs navires de suite ; il se désarme par un second appui sur son bouton, par la touche Échap, ou quand on arme « Tracer » ; l'état armé se voit sur le bouton, comme aujourd'hui.
Le plus petit changement pour chacun ; avant de modifier une fonction, cherche ses appelants ; dis l'effet sur le clic et le glissé des navires (`prise_navire.gd` : la prise est inactive quand un mode est armé, ce qui doit rester vrai). Essai court complété (`outils/verifier_trafic_poste.gd`), import sans erreur, les trois essais courts existants repassent, Godot en `--headless` par son exe.
Compte rendu : section ajoutée à `.claude\taches\journal\trafic_poste.md`.

## Hors de la tâche
Le constat 10 (état « vers le point N » après un arrêt), le plantage non reproduit, tout le reste. Les essais réels hors écran et la suite entière sont à l'orchestrateur.
