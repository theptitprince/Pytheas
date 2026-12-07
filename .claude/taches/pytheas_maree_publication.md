Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `environnement` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\environnement.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde`, branche `chantier/maree_monde` (tête 70b39e9). Python : `.venv\Scripts\python.exe` de la copie. Commandes git en `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde`.

## Contexte
La tâche précédente (compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_monde.md`, à lire d'abord) fait évaluer par le serveur la marée VE/ME d'une zone du monde (`pytheas/serveur/environnement/maree_monde.py`, `champs.py`). Reste : pour une zone du monde, le message `champs` publie la marée mais `coefficient` est nul, et le message `marees` (courbes des ports au poste instructeur) est vide. La vérité reste au poste instructeur (règle 4 du `CLAUDE.md`).

## À faire
1. `pytheas/serveur/publication_champs.py` : pour une zone dont le fournisseur porte la marée du monde,
   - `champs.coefficient` = coefficient de l'exercice ;
   - `marees` : les ports de `maree/ports.json` dans l'emprise de la zone (ou les plus proches du navire joué, au plus autant qu'aujourd'hui), hauteurs et extrêmes calculés par la marée du monde à la position du port, sur la fenêtre du message, coefficients constants (celui de l'exercice), `port_coefficient` « Brest ».
   - Le champ `zh_ign69` : lis comment Phileas l'emploie (`D:\CLAUDE_CODE\_SIMU\Phileas`, lecture seule) et donne-lui la valeur fidèle (ZH du monde ramené en IGN69 par le module géo, ou ce que le poste attend), sans changer le protocole. Si le protocole devait changer, ne le change pas : dis pourquoi dans le compte rendu.
2. Essais dans `essais_maree\` (non versionné) : messages `champs` et `marees` validés par `pytheas/commun/protocole.py` pour une zone du monde (`PYTHEAS_MAREE_ESSAI=D:\CLAUDE_CODE\_SIMU\chantiers\3D\maree`, monde `monde\manche`), PM du Havre au bon moment ; zone J12 et zone d'essai inchangées.
3. Non-régression : rejeu au bit près de `essai`, `le_havre`, `port_2000`, `manche` (sessions déjà enregistrées ou nouvelles, comme la tâche précédente).

## Fichiers et limites
- Fichier accordé : `pytheas/serveur/publication_champs.py` ; `pytheas/serveur/environnement/` si un accesseur y manque.
- Ni `protocole.py`, ni `PROTOCOLE_RESEAU.md`, ni Phileas. Ni `docs/`. Aucun téléchargement. Pas de cabine.
- N'écris que dans ta copie et le scratchpad. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_monde` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français, commençant par « Pytheas, travail en cours vers 0.29.0 — marée d'un monde au poste instructeur : » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucun outil de test ni donnée dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_publication.md`, 12 lignes au plus, terminé par les références. Réponse finale : trois lignes.
