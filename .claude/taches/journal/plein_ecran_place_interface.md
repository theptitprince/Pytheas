# Plein écran choisi par place : agent interface (point 3 du contrat)

## Fichiers
- `Phileas/poste/poste.gd`
  - `_ready` : plus de plein écran d'office pour Phileas Vue. Restent `--plein-ecran`, `--ecran` (plein écran sans bordure sur cet écran, sauf `--fenetre`) et `--fenetre`.
  - `devenir_ecran_de_cabine` : plus de plein écran. La fenêtre reste en fenêtre sur son écran jusqu'à son affectation.
  - `_sur_affectation`, juste après `_couvrir_ecrans` : met la fenêtre en plein écran si `plein_ecran` est vrai, en fenêtre sinon. S'applique en configuration comme en simulation, seulement quand la valeur reçue diffère de la dernière appliquée (`_plein_ecran_place`, nul au départ). Une ligne au journal : `PHILEAS écran <n> : plein écran` ou `PHILEAS écran <n> : en fenêtre`. Sans effet avec `--fenetre`, sur Android ou sur des écrans joints.
  - `_couvrir_ecrans`, retour d'écrans joints à un seul écran : avant, la fenêtre passait en plein écran. Maintenant elle repasse en fenêtre avec bordure, à la taille par défaut du projet (1600 × 900, `project.godot`), centrée sur son écran. `_plein_ecran_place` est remis à nul : le `plein_ecran` de la place se réapplique dans la même affectation.
  - Commentaires d'en-tête et de fonctions qui étaient devenus faux, corrigés (« plein écran d'office »).
- `Phileas/poste/arguments.gd` : commentaire d'en-tête seulement (`--plein-ecran`, `--fenetre`, `--configuration`).

## Choix
- **Première affectation** : la valeur mémorisée part de nul, donc la première affectation reçue s'applique toujours. C'est la place qui décide, même contre `--plein-ecran` ou un F11 fait avant l'affectation. Après, une affectation renvoyée avec la même valeur ne touche pas la fenêtre, donc un F11 tient.
- **F11** ne change pas la valeur mémorisée : seul un changement de la case au configurateur repasse la fenêtre en plein écran ou en fenêtre.
- **Écrans joints** : `_couvrir_ecrans` prime, et la valeur n'est pas mémorisée tant que la fenêtre couvre plusieurs écrans.
- **Fenêtres secondaires de la vue 3D** (`passerelle_3d.gd`) : non touchées. Elles suivent la fenêtre principale à leur ouverture, comme avant.

## Vérifications (sortie réelle)
- `Window.move_to_center` existe en 4.7.2 et la comparaison `bool != null` est admise (petit script `--headless`) : `move_to_center=true`, `true!=null -> true ; false==null -> false`.
- `"$GODOT_PYTHEAS" --headless --path Phileas --import` : code 0, aucune erreur. `--check-only --script poste/poste.gd` : aucune erreur.
- Essai réel (script dans le dossier temporaire de la session, `essai_plein_ecran.py`) :
  - serveur `python -m pytheas.serveur --preparation pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier <temp> --enregistrements <temp>` ;
  - fenêtre `godot --headless --path Phileas -- --serveur 127.0.0.1 --port-tcp <p> --configuration --poste PC-ESSAI-PE --numero 1 --sans-reglages --quitter-apres 60`, sans `--fenetre` ;
  - poste instructeur simulé (clé du serveur, client de `tests/serveur/conftest.py`) qui envoie `configurateur` / `disposer` cinq fois, puis `supprimer_cabine` ;
  - serveur et fenêtre arrêtés par leur handle (PID 7420 et 28992), absents ensuite de `tasklist`.
  - Avec `--scenario`, `disposer` est refusé (« la disposition des cabines est figée pendant que le monde est chargé ») : d'où `--preparation`, comme la fixture `salle_preparation`.
```
disposer conning plein_ecran=False : accuse
disposer conning B plein_ecran=False : accuse
disposer conning B plein_ecran=True : accuse
disposer conning C plein_ecran=True : accuse
disposer conning C plein_ecran=False : accuse
supprimer_cabine : accuse
--- journal de la fenêtre
PHILEAS écran 1 : configuration
PHILEAS écran 1 : en fenêtre
PHILEAS écran 1 : configuration (Essai PE, conning)
PHILEAS écran 1 : configuration (Essai PE, conning B)
PHILEAS écran 1 : configuration (Essai PE, conning B)
PHILEAS écran 1 : plein écran
PHILEAS écran 1 : configuration (Essai PE, conning C)
PHILEAS écran 1 : configuration (Essai PE, conning C)
PHILEAS écran 1 : en fenêtre
PHILEAS écran 1 : configuration
SCRIPT ERROR: 0
```
  - Lecture du journal :
    - la première affectation (sans place) met la fenêtre en fenêtre ;
    - les affectations renvoyées avec la même valeur (changement de nom seul) n'appliquent rien ;
    - faux → vrai donne « plein écran », vrai → faux donne « en fenêtre » ;
    - la suppression de la cabine (valeur fausse, déjà appliquée) n'applique rien.
- Constaté sans chercher plus loin (côté serveur) : quand le dossier `--enregistrements` d'un essai précédent était réutilisé (écran déjà connu dans `cabines/etat.json`), la fenêtre Godot n'a pas journalisé les deux premières affectations attendues. Un client Python annoncé comme écran, lui, les reçoit toutes. Avec un dossier neuf, tout arrive. À regarder par l'agent principal si besoin. Mon changement n'y est pour rien : il ne fait que réagir aux affectations reçues.

## Non vérifié, à essayer par ETDEL
- Sur un vrai écran (non vérifiable sans écran) :
  - Phileas Vue lancé sans option s'ouvre en fenêtre ;
  - un écran de cabine reste en fenêtre jusqu'à son affectation, puis passe en plein écran quand la case est cochée ;
  - F11 tient quand l'instructeur renvoie la configuration sans changer la case.
- Écrans joints puis retour à un seul écran : la fenêtre doit reprendre 1600 × 900, centrée, puis suivre la case. Essai sur plusieurs écrans physiques, jamais fait.

## Pour l'agent principal (hors de ma part)
- `Phileas/poste/applications.gd` l. 5 dit encore « plein écran d'office » pour Phileas Vue : commentaire devenu faux, que la tâche ne m'autorisait pas à toucher.
- `docs/50_postes.md` l. 212 et l. 369 (« plein écran d'office ») à mettre à jour.
- Aucun commit.

## Références
- Documents utilisés : `.claude/taches/plein_ecran_place.md` ; `Phileas/reseau/protocole.gd` (`_canonique_affectation`) ; `Pytheas/tests/serveur/test_instructeur_cabines.py` et `tests/serveur/conftest.py` ; `Pytheas/pytheas/serveur/cabines.py`.
- Documents utiles : `docs/50_postes.md` § 11.11 ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` (message `affectation`).
