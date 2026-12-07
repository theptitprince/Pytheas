<!-- ETDEL © 2026 — tâche : retard abandonné après un gel ou à la sortie de pause (décision « A » d'ETDEL, 01/12/2026) -->
# Boucle temps réel : retard abandonné, pas rattrapé (« A »)

Tu tournes sans personne pour te répondre. Lancement à la reprise du 02/12/2026, sur signal de l'orchestrateur général (donné le 01/12 à 22 h 15).

## Décision d'ETDEL (01/12/2026)

Après un gel du PC et à la sortie de pause, le retard est **abandonné et affiché**, pas rattrapé.

## Périmètre

**Pytheas** : copie `D:\CLAUDE_CODE\_SIMU\chantiers\boucle_tour`, branche `chantier/boucle_tour` (1c295d8, sur ca74140). Fichiers :
- `pytheas\serveur\boucle.py` ;
- l'endroit où `etat` est publié (champ `retard` existant : suis-le) ;
- `PROTOCOLE_RESEAU.md` ;
- tests dans `tests\` de la copie.

**Phileas** : `git worktree add D:\CLAUDE_CODE\_SIMU\chantiers\boucle_tour_phileas -b chantier/boucle_tour e7d2762`, depuis `D:\CLAUDE_CODE\_SIMU\Phileas`. Fichiers :
- `reseau\protocole.gd` (lecture du champ, comme `retard` l. 1129 et 3575) ;
- `instructeur\instructeur.gd` (une ligne, là où le retard courant est montré, l. 1095-1105).

**Rien en cabine.**

**Python** : `.venv` de la copie, `-m` depuis sa racine, `pytheas.__file__` vérifié ; jamais `python` nu ; pas de `git stash`. Aucun serveur sur 47300-47302. Pas de suite entière : l'orchestrateur la passe.

## Correction, au plus petit

1. **Sortie de pause** : `temps_du` est rabattu à `numero_pas × dt`. L'écart abandonné est ajouté à un cumul `retard_abandonne`.
2. **Gel** : un saut d'horloge entre deux tours au-delà d'un seuil n'est pas compté en temps dû, et il est ajouté au cumul.
   - Seuil en constante, marqué `# ESTIME` avec sa méthode : par exemple 1 s, soit 10 fois `DUREE_TOUR`, nettement au-delà d'un tour normal ou d'un ralentissement ordinaire.
   - En surcharge ordinaire (tours bornés à 0,1 s), rien n'est abandonné.
3. **Publication** : `retard_abandonne` (s de simulation, cumul depuis le début de l'exercice) est un champ facultatif de `etat`, documenté dans `PROTOCOLE_RESEAU.md`. Un poste qui ne le lit pas ne casse pas, et la version du protocole n'est pas changée (comme `acceleration_effective`).
4. **Affichage** : au poste instructeur, une seule ligne, à côté du retard courant. Texte en français. Visible seulement si le cumul est > 0.
5. **Pas** : aucun pas sauté ni réordonné ; seul le temps dû change. Les commandes sont prises avant chaque pas comme aujourd'hui. Les mesures d'horloge n'entrent pas dans le monde.
6. L'en-tête de `boucle.py` (l. 7-11) est réécrit pour dire le nouveau comportement.

## Preuves

- Horloge factice, comme dans les tests de `tests\noyau` sur la boucle :
  - un saut d'horloge de 30 s ne donne pas de rattrapage : le nombre de pas reste celui d'avant le saut, et le cumul vaut environ 30 s ;
  - une pause prise avec un retard dû, puis la reprise, donne un retard rabattu à 0 et un cumul égal à l'ancien retard ;
  - une surcharge ordinaire donne un cumul nul.
- Rejeu au bit près d'une séance enregistrée : `D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-30_082112_q41`, avec `--sans-trace-fine`, sans rien écrire dans ce dossier. Copier `monde\manche` dans la copie s'il le faut.
- Tests existants de `tests\noyau` sur la boucle, le protocole et la publication de `etat`. Pour chaque lot : passés, échecs, sautés et pourquoi.
- Phileas : `godot --headless --path <copie Phileas> --import`, puis une vérification sans erreur du script de l'instructeur.

## Commit

- Sur `chantier/boucle_tour`, dans les deux dépôts.
- Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`.
- Message en français, sans mention de l'outil ni ligne Co-Authored-By. En-têtes ETDEL gardés.

## Compte rendu

Dans `.claude\taches\journal\boucle_abandon.md`, court :
- SHA Pytheas et Phileas ;
- seuil et sa méthode ;
- chiffres des preuves ;
- tests : passés, échecs, sautés et pourquoi.

## Références
- `.claude\taches\boucle_tour.md`, `.claude\taches\journal\boucle_tour.md`, `journal\boucle_retard.md`
- `docs\00_cadre.md` § 4.8 ; `CLAUDE.md` règles 7 et 8
