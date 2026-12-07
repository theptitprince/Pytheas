<!-- ETDEL © 2026 — tâche : trafic, route à point hors zone refusée aussi en préparation (défaut 3 de la vérification d'ensemble) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran, ne lance aucun serveur hors des tests.

Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `docs/50_postes.md` les § 9.2 et 10.2 (routes du trafic), et dans `.claude\taches\journal\trafic_verification.md` le constat 3 en entier (preuves, causes, fichiers et lignes relevés dans `main`).

## Défaut (vérification du trafic, 17/11/2026, montrée à ETDEL)
En préparation, une route de trafic dont un point est hors de la zone n'est pas refusée : le navire passe en rouge (motif en infobulle seulement), puis disparaît sans prévenir du scénario enregistré et de l'exercice lancé. En cours d'exercice, la même route est bien refusée, avec son motif.

## Travail, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur` (branche `chantier/instructeur`, Python : `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\.venv\Scripts\python.exe`, jamais `python` nu)
- En préparation, une route dont un point est hors de l'emprise de la zone (ou dont une vitesse est hors de ses bornes) est refusée par le serveur avec le même motif qu'en cours d'exercice ; la route précédente du navire reste. Le contrôle existe déjà pour le direct (`reseau.py`, vers l. 1785-1793 ; `salle.py`) : emploie-le pour la préparation, sans le recopier.
- Fichiers : `pytheas/serveur/reseau.py` et, si le contrôle doit y être partagé, `pytheas/serveur/salle.py` ; un test dans `tests/serveur/` (non suivi par git, déjà copié dans le chantier). La copie porte des commits du jour (diffusion de `cabines`, clé retirée) : ne les défais pas.
- Cherche avant d'écrire tous les chemins par lesquels une route entre en préparation (message `route`, message `preparation` qui porte des routes, scénario chargé) : dis lesquels tu couvres. Un scénario déjà enregistré avec une route hors zone doit toujours se charger (le navire reste signalé invalide, comme aujourd'hui) : on ne refuse que l'ordre de l'instructeur.
- Seulement les tests du trafic, des routes et de la préparation (`-m "not lent"`), pas la suite entière. Pas de `git stash`.

## Hors de la tâche
Tout le côté poste instructeur (messages affichés, liste, champs), les autres constats de la vérification, l'état « à quai ».

## Compte rendu
Court : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_route_hors_zone.md` : fichiers et lignes, chemins couverts, commande et résultat exact des tests (dont la preuve que le test échoue sans le changement, par copie du fichier dans un dossier temporaire), défauts pris ; références à la fin.
