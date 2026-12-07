Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.2, § 7.8.1 étape 9, § 7.10, § 7.11.4, § 7.12.1, § 7.13.2). Lis ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`, les journaux `monde_le_havre_passerelles_maitre.md`, `monde_le_havre_production_3d.md`, `monde_le_havre_bati_maitre.md` et `monde_le_havre_bati_3d.md` (avec leurs relectures). Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, HEAD = commit du gel 4 ; du travail non commité s'y trouve, c'est l'état voulu). Aucun commit, aucun push, aucun repère git.

## But
Étape 9 de la recette du Havre : **la recette croisée**, indépendante des contrôles que chaque outil lance sur sa propre sortie. Le maître, la cellule S-57, le monde 3D et les fichiers du moteur disent-ils la même chose ?

## À faire
1. `python -m outils.monde_recette.recette --zone le_havre` : l'outil a été écrit sur la zone d'essai ; fais-le tourner sur Le Havre et étends-le à ce que la zone porte depuis (amers et remarquables posés, bâti collé par tuile, réservoirs, grue, pont tournant dessiné ouvert, passerelles, pontons flottants, feux à secteurs, aides hors du patch, manifeste du monde). Chaque objet du maître se retrouve-t-il, à sa place et à sa cote, dans la cellule (s'il est dans la zone à données), dans la 3D et dans les fichiers du moteur ? Rien n'est-il livré qui ne vienne pas du maître ?
2. `python -m outils.monde_recette.preuve --zone le_havre` : la recette sait-elle échouer ? Une faute par famille de contrôle, injectée dans une copie, détectée.
3. **Journal des écarts** (`build/recette/le_havre/journal_ecarts.csv`) et rapport (`rapport.md`, terminé par ses références). Pour chaque écart : ce que c'est, où il se corrige (maître ou outil qui a produit la sortie, jamais la sortie), sa gravité pour un navire qui manœuvre.
4. **Tu ne corriges rien hors de `outils/monde_recette/`** : les écarts vont à l'agent principal, qui les fait corriger et te relancera.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`, `PYTHONIOENCODING=utf-8`. Tu ne touches qu'à `outils/monde_recette/` ; tout le reste se lit seulement. Aucun téléchargement, aucune fenêtre (pas d'OpenCPN, pas de Godot avec fenêtre, pas de QGIS). Rien n'est inventé : une tolérance a sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; dans les fichiers du dépôt, aucune mention de l'outil de développement ni du travail par agents. Le moins de code possible.

## Compte rendu, 30 lignes au plus
Ce que la recette contrôle maintenant ; la sortie réelle (code, nombre de contrôles, écarts par famille) ; la preuve ; les écarts, du plus grave au moins grave, avec le lieu de leur correction ; ce que la recette ne sait pas contrôler ; ce qui doit entrer dans `docs/30_monde.md`. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_recette.md`, terminé par ses références (documents utilisés, puis documents utiles).
