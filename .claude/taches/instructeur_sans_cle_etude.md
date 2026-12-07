<!-- ETDEL © 2026 — tâche : poste instructeur sans clé, étape 1 : étude avant de coder (lecture seule) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le et continue. **Lecture seule** : tu ne modifies aucun fichier, hors ton compte rendu ; tu ne lances ni serveur ni fenêtre.

Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/00_cadre.md` (§ 4.2, § 4.4 et son « À faire » 0.30.0), `docs/90_organisation.md` (§ 14.1), et dans `docs/50_postes.md` le § 10.2 et l'« À faire » 0.30.0 (« Poste instructeur sans clé secrète »).

## Besoin (ETDEL, redit le 16/11/2026)
Le poste instructeur se ferme et se rouvre autant qu'on veut sur un serveur qui tourne, lancé seul, sur tout PC ; la clé secrète est supprimée ; un seul poste actif à la fois.

## Ce que je te demande
Dans `main` de `D:\CLAUDE_CODE\_SIMU\Pytheas` et de `D:\CLAUDE_CODE\_SIMU\Phileas` (ne lis pas `chantiers\`) :
1. Tout ce qui porte la clé aujourd'hui, fichier et ligne : création et fichier de clé (`--cle-fichier`), `pytheas/serveur/poste_instructeur.py`, `reseau.py`, `__main__.py` du serveur, `pytheas/lanceur/`, `protocole.py` et `PROTOCOLE_RESEAU.md` (message de présentation, rôle `instructeur`), `exemples_protocole/`, `Phileas/reseau/`, `Phileas/instructeur/instructeur.gd`, `installation/` (construction, `.bat`), notices et README, tests.
2. Ce qui se passe aujourd'hui quand on ferme le poste puis qu'on en rouvre un, avec et sans la clé, sur le même PC et depuis un autre ; où cela échoue, s'il y a un échec (un essai réel d'aujourd'hui a rouvert un poste sur le même serveur avec le fichier de clé sans difficulté).
3. **Le plus petit changement** qui supprime la clé : préfère retirer du code à en ajouter. Dis ce que devient « un seul poste actif » sans clé (deuxième poste refusé tant que le premier est connecté, ou le nouveau prend la place : relève ce que fait le code, retiens le plus simple et pose la question à ETDEL avec ce défaut) ; ce que devient une session de poste que le serveur n'a pas encore vue morte (PC figé, câble arraché). Le serveur n'est jamais exposé sur Internet (§ 4.4) : pas de mécanisme de remplacement de la clé.
4. Protocole : la version ne monte que si un message existant ne se relit plus ; dis si le champ de la clé peut devenir facultatif et ignoré, ou s'il doit partir, et ce que cela change pour une fenêtre d'une version précédente.
5. Découpe en étapes petites, chacune avec son agent (§ 14.1), ses fichiers, son essai court, l'ordre, et celles qui peuvent tourner ensemble. Le code se fera dans les copies de travail `chantiers\instructeur` (Pytheas) et `chantiers\instructeur_phileas` (Phileas), qui portent déjà deux petits changements du jour (`reseau.py` : diffusion de `cabines` ; `instructeur.gd` : cabine nommée d'office) : signale tout endroit commun.
6. Les questions qui reviennent à ETDEL, chacune avec son défaut.

## Compte rendu
Deux pages au plus, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\instructeur_sans_cle_etude.md`, références à la fin. Ta réponse finale en reprend l'essentiel.
