Règle ponytail ultra : fais le plus petit changement complet ; réutilise d'abord ce qui existe ; n'ajoute rien qui n'est pas demandé ; conteste toute partie injustifiée avant de la faire ; ton compte rendu finit par ce qui n'a pas été fait ou pas vérifié.
Règles et décisions appliquées à la lettre, sans cas particulier. Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle et note tes choix.

Tu es l'agent `instructeur` de Phileas (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\instructeur.md`). Copie Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\maree_portes_phileas`, branche `chantier/maree_portes` (depuis `main` 614babe). Godot : commande `godot` (4.7.2) ; une fois sur cette copie neuve : `godot --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\maree_portes_phileas --import`.

## But (lot L5, accordé par l'orchestrateur général le 25/11/2026)
Le serveur publie désormais dans le message `champs` (poste instructeur seulement, vérité) un champ facultatif `portes`, absent sans portes :
`portes` : tableau d'objets `{id, nom, ouverte, segment}` ; `id`, `nom` chaînes ; `ouverte` booléen (état dérivé de la porte d'écluse à l'instant) ; `segment` : deux points `[n, e]` du plan de calcul (m, Lambert Manche : n = y, e = x).
1. `reseau/protocole.gd` : miroir de la lecture de `champs.portes`, dans la forme exacte des autres champs facultatifs de `champs` (`zones`, `ports`).
2. Carte du poste instructeur : chaque porte dessinée en trait, **vert ouverte, rouge fermée**, son `nom` au survol, là où la carte dessine déjà les zones d'environnement ou les navires à partir de `champs` (trouve-le ; réutilise la conversion n, e → écran existante). Rien en cabine : c'est une vérité (règle 4).
3. Rien d'autre : pas de case de forçage, pas de feux en vue 3D, pas de légende neuve sauf si la carte en a une pour chaque couche (alors une ligne).

## Preuves
- Essais de Phileas existants pour `protocole.gd` (forme de leurs essais, s'il y en a) : un aller-retour avec `portes` et un sans (inchangé).
- Lancement hors écran ou capture de la carte de l'instructeur avec un message `champs` portant deux portes (une ouverte, une fermée), fabriqué ou d'un serveur ; capture rangée dans `D:\CLAUDE_CODE\_SIMU\captures\maree_portes\`. Aucune cabine ; aucun serveur laissé tournant.

## Limites
Fichiers : `reseau/protocole.gd` et le ou les scripts de la carte du poste instructeur. Ni `main` de Phileas, ni Pytheas. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_portes` de Phileas : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Phileas, travail en cours vers 0.29.0 — poste instructeur : portes d'écluse sur la carte (champs.portes, vert ouverte, rouge fermée) » ; en-tête ETDEL sur tout fichier neuf ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_maree_portes_l5.md`, 15 lignes au plus, terminé par ce qui n'a pas été fait ou vérifié puis les références. Réponse finale : trois lignes, avec le commit et la capture.
