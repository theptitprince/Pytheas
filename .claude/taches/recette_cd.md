<!-- ETDEL © 2026 — tâche de recette C et D : textes de consignes proposés et liste du ménage -->
Tu tournes sans personne pour te répondre. Lecture seule partout ; une seule écriture : `.claude\taches\journal\recette_cd.md`. Aucune commande qui modifie git, un chantier ou un document.

## C. Propositions de texte (texte exact à insérer et endroit : fichier, §, ligne d'ancrage)
- `docs\10_physique.md` § 5.8 : règle du fond au pied des faces de quai et sa question ouverte, d'après `journal\quai_fond_face.md` (lis-le **en entier**) ; emplacement de la phrase E4-10 au § 5.13 (cherche-la : `grep -l "E4-10" .claude\taches\journal\*`). Vérifie d'abord ce qui est déjà écrit aux § 5.8 et 5.13, pour ne rien proposer en double.
- `docs\50_postes.md` § 10.2 : « clic : choisi ; glissé : déplacé, cap et vitesse gardés » ; limite de la reprise d'écran pour un processus relancé en moins de 5 s (cause et chiffre dans les journaux `reprise_*` et `defauts_instructeur*`, et dans le code de `D:\CLAUDE_CODE\_SIMU\Phileas` si besoin).
- `docs\40_navires.md` vers l. 199 : ce qui y est dit des branches du chalutier, contre l'état réel (`git branch --merged main` dans `Pytheas` et `Phileas` ; au 28/11 : `chantier/chalutier` n'est fusionnée ni dans Pytheas ni dans Phileas, `chantier/plages` non plus côté Pytheas). Texte exact proposé.
- `CLAUDE.md`, commande de la cabine `--navire eflexer` : `--navire propre` est-il le seul nom qui marche sur `main` actuel ? (`Phileas\poste\arguments.gd` et ce qu'en fait le réseau ; `journal\essai_exe_manche.md`). Constat seulement.

## D. Liste du ménage (constat seulement)
- Pour chaque dossier de `D:\CLAUDE_CODE\_SIMU\chantiers\` : dépôt (Pytheas, Phileas, Monde), branche, fusionnée ou non dans `main` du dépôt concerné, fichiers non commités (`git status --short` : nombre et nature), et ce que `python chantier.py retirer` y perdrait (lis `chantier.py`, `_ignores_a_perdre`). N'appelle jamais `retirer`.
- Détaille les fichiers non commités de `geo_monde`, `maree_j12`, `pyramide` (Pytheas) et `monde_phileas` (Phileas) : quoi, si c'est déjà dans `main` sous une autre forme, risque à les perdre.
- `recette` et `recette_phileas` : en service, à ne pas retirer.
- Résultat : un tableau « à retirer sur l'ordre d'ETDEL » / « à garder (pourquoi) ».

Compte rendu court au retour.
