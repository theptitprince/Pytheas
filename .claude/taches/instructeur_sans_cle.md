<!-- ETDEL © 2026 — tâche : poste instructeur sans clé, étapes de code (serveur et protocole ; Phileas) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Lis `CLAUDE.md`, `docs/00_cadre.md` (§ 4.2, § 4.4), `docs/90_organisation.md`, dans `docs/50_postes.md` le § 10.2 et l'« À faire » 0.30.0, puis **l'étude** `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\instructeur_sans_cle_etude.md` en entier : elle donne chaque fichier et chaque ligne (relevés dans `main` ; les copies de travail portent en plus deux petits changements du jour, dans `reseau.py` et `instructeur.gd`, loin de la clé : ne les touche pas).

## Besoin (décision d'ETDEL, redite le 16/11/2026)
Le poste instructeur se ferme et se rouvre autant qu'on veut sur un serveur qui tourne, lancé seul, sur tout PC ; **la clé est supprimée** ; un seul poste actif à la fois. Le serveur n'est jamais exposé sur Internet (§ 4.4) : rien ne remplace la clé.

## Solution : on ne fait que retirer
- `_motif_refus_role` ne garde que le refus « un poste instructeur déjà connecté » (le second attend, il réessaie seul toutes les 2 s : rien à écrire). Le « gardien » du lanceur reste (ouverture du poste, Entrée qui le rouvre), sans clé.
- Le champ `cle` du message `bonjour` sort du protocole (schémas Python et GDScript, `PROTOCOLE_RESEAU.md`, exemples ; l'exemple invalide `bonjour_cle_nombre.json` est supprimé). **La version du protocole reste 1** : un champ inconnu est ignoré, une ancienne fenêtre qui envoie encore la clé est admise.

### Étape 1 — serveur et protocole, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur` (branche `chantier/instructeur`, Python du `.venv` du chantier)
Fichiers (liste de l'étude) : `pytheas/serveur/__main__.py`, `poste_instructeur.py`, `reseau.py`, `pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md`, `pytheas/commun/exemples_protocole/`, `pytheas/outils/mesure_charge.py`, commentaires de `pytheas/lanceur/__init__.py`, et les tests de `tests/` qui portent la clé (`tests/serveur/conftest.py`, `test_roles.py` ; `tests/` n'est pas suivi par git : ils sont déjà copiés dans le chantier, modifie-les là).
- Retire tout ce qui porte la clé : option `--cle-fichier`, tirage, fichier, lecture, changement, constantes, champ du protocole. Aucun reste mort, aucune option gardée « pour compatibilité ».
- Essai court : les tests du protocole, des rôles et des sessions (`tests/noyau/test_protocole.py`, `tests/serveur/test_roles.py`, `tests/serveur/test_sessions.py`, `-m "not lent"`), avec un cas « poste fermé puis rouvert sans rien passer » et un cas « second poste refusé tant que le premier est connecté » s'ils n'y sont pas déjà. La suite entière est lancée par l'orchestrateur.
- Ne touche ni aux README, ni à `CHANGELOG.md`, ni à `docs\` (l'orchestrateur s'en charge).

### Étape 2 — Phileas, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur_phileas` (branche `chantier/instructeur`)
Fichiers : `reseau/protocole.gd`, `reseau/client_pytheas.gd`, `poste/arguments.gd`, et les seules lignes de la clé dans `instructeur/instructeur.gd` (autorisé pour cette tâche ; rien d'autre dans ce fichier).
- Retire `client.cle`, `arguments.lire_cle`, l'option `--cle-fichier` et le champ `cle` du schéma de `bonjour`.
- Les exemples du protocole sont lus des deux côtés : ils sont dans Pytheas (étape 1). Dis comment `outils/verifier_protocole.gd` trouve les exemples et lance-le contre ceux de `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur` une fois l'étape 1 rendue ; si elle ne l'est pas encore, lance-le contre `main` et dis ce qui reste à repasser.
- Essai court : import `godot --headless --path . --import` sans erreur de script ; `verifier_protocole.gd` ; les `outils/verifier_*.gd` qui touchent aux arguments ou au client.

## Hors de la tâche
Écran d'accueil du poste instructeur et adresse mémorisée, « le dernier poste ouvert prend la main », tout nouveau mécanisme d'accès, construction du dossier d'essai.

## Compte rendu
Court, un fichier par étape dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` (`instructeur_sans_cle_serveur.md`, `instructeur_sans_cle_phileas.md`) : fichiers et lignes, ce qui a été retiré, vérifications et résultat exact, défauts pris, ce qui reste douteux ; références à la fin.
