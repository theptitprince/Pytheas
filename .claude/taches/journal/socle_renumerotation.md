# Compte rendu — socle_renumerotation (socle 0.28.0, étape 2, 15/11/2026)

Les versions apportées par le monde sont renumérotées et le journal des versions est écrit. Le travail est commité dans les deux branches `chantier/socle`. Tout est revérifié : il ne reste que les deux échecs admis de `test_machine.py` et l'échec déjà connu des feux de `port_2000`. Aucun push. `main`, `geo_monde` et `monde_phileas` ne sont pas touchés : Pytheas main = b7688ca, Phileas main = 8047c1f, geo_monde = 0ab38c3, monde = 9952545. `__version__` et `config/version` restent à 0.27.0.

## Commits (identité theptitprince par variables d'environnement, sans mention d'outil)
- Pytheas `chantier/socle` : `593d873`, renumérotation et journal des versions.
- Phileas `chantier/socle` : `f1c5693`, renumérotation.

## Lignes renumérotées (0.28.0 devient 0.29.0, puis 0.27.0 devient 0.28.0)
Le changement ne porte que sur les lignes ajoutées par `git diff main chantier/socle`, ligne par ligne. Les 51 lignes ont été relues une à une. Aucune mention 0.27.0 ni 0.28.0 venue de `main` n'a changé.
- **Pytheas, 21 lignes** :
  - `PROTOCOLE_RESEAU.md` : 7 ;
  - `zone.py` : 7 ;
  - `protocole.py` : 4 ;
  - `essai_eflexer_monde.toml` : 1 ;
  - `exemples_protocole/zone_monde.json` : 1 ;
  - `invalides/zone_plan_sans_proj.json` : 1.
- **Phileas, 30 lignes** :
  - `passerelle_3d.gd` : 11 ;
  - `protocole.gd` : 7 ;
  - `decor_tuiles.gd` : 4 ;
  - `client_pytheas.gd` : 4 ;
  - `verifier_monde_reseau.gd` : 2 ;
  - `verifier_tuiles_monde.gd` : 1 ;
  - `decor_balisage.gd` : 1.
- **Historique de `PROTOCOLE_RESEAU.md`** : les deux lignes du monde, devenues 0.28.0 et 0.29.0, sont déplacées après la ligne « 0.27.0 Appareils », pour suivre l'ordre des numéros. Il n'y a plus qu'une seule ligne 0.27.0.
- **Écart à la tâche, à trancher par la session principale** : dans le code, « 0.27.0 » ne désignait pas le seul module géo. Il désignait toute la zone du monde : champ `plan`, rôles `monde`, `balisage` et `tuiles`, chargeur, tuiles de la vue 3D. « 0.28.0 » désignait la banque, le balisage 3D et les remarquables. J'ai suivi la règle de la tâche, 0.27.0 devient 0.28.0. La zone du monde et les tuiles portent donc 0.28.0, alors que la feuille de route range « Phileas lit le contrat du monde » en 0.29.0.

## Journal des versions
Dans `CHANGELOG.md`, section « En cours », l'en-tête devient « vers 0.28.0, 0.29.0 et 0.31.0 ». Cinq entrées sont ajoutées :
- module géo Lambert Manche ;
- zone livrée par le projet Monde ;
- fichiers du monde publiés aux postes ;
- scénarios de la maquette grise ;
- vue 3D sur une zone du monde (Phileas).

`main` a depuis reçu `2fe122f`, qui touche aussi la section « En cours » de `CHANGELOG.md`, et `b7688ca` (`NOTICE_RADAR.md`), sans aucun code. Un conflit de texte est à prévoir sur `CHANGELOG.md` à la fusion dans `main`.

## Vérifications (sortie réelle)
- **Tests** : `Pytheas\tests` est recopié dans `chantiers\socle\tests`, puis les deux chemins sont repointés : `PHILEAS` vers `chantiers\socle_phileas` et `docs\40_navires.md`. `diff -r` ne montre plus que ces deux lignes. Le code testé est bien celui du chantier : `pytheas teste : D:\CLAUDE_CODE\_SIMU\chantiers\socle\pytheas\__init__.py`.
  - Suite rapide : `2 failed, 2417 passed, 166 deselected, 4 xfailed in 177.67s`. Les deux échecs sont les seuls admis : `test_urgence_sur_levier_glisse_en_quelques_secondes` et `test_mode_manoeuvre_sans_programme_de_charge`, dans `test_machine.py`. Les 3 trames radar de l'étape 1 passent maintenant (motif ajouté par `main`).
- **Protocole** : `tests/noyau/test_protocole.py` donne `439 passed`, relecture et constantes de `protocole.gd` de `socle_phileas` comprises.
- **Godot** :
  - Import : code 0, 0 erreur.
  - `verifier_protocole` : `197 trames valides relues à l'identique, 235 trames invalides refusées, 0 fautes ; conforme`.
  - `verifier_geo` : `42 points … convergence au Havre +1.0940 ° ; conforme`.
  - `verifier_tuiles_monde`, code 0 sur les trois zones :
    - `essai_monde` : 9/9 tuiles ;
    - `le_havre` : 10/10 tuiles, 87 ouvrages, 32/32 remarquables ;
    - `port_2000` : 48/48 tuiles, 236 ouvrages, 88/88 remarquables.
  - `verifier_monde_reseau`, serveur lancé de nuit :
    - `essai_monde` : `conforme` (écart 0.0000 m, convergence −3.4644°, 9/9 tuiles, 17/17 balises, 9 feux conformes) ;
    - `port_2000` : `ECHEC`, comme à l'étape 1. Position, convergence (+1.0972°), 48/48 tuiles et 88/88 remarquables sont conformes. L'échec vient de `balisage : 109 objets posés sur 111` (PDM-LIGHTS-0052 et -0062 « sans cote ni support à modèle ») et de 62 feux à 0 échantillon. C'est une affaire de données.
- **Banc KVLCC2** : lancé depuis le chantier et depuis `Pytheas\` (main 295bd95 ; `main` n'a pas changé de code depuis). Code 0 des deux côtés. Les rapports sont identiques, sauf la ligne du coût mesuré du pas (163,5 contre 192,6 µs).
- **Rejeu** des sessions enregistrées par les lancements ci-dessous, exercice en marche :
  - `essai_eflexer_petits_fonds` : `IDENTIQUE au bit près : 69 ligne(s) de trace comparée(s), écart nul`. La session porte `editions {'XX5ESSAI': '1'}` et `empreinte_paquet`.
  - `port_2000_eflexer_maquette` : même résultat, avec 44 réglages d'environnement journalisés. La session porte `empreinte` 89eafb76…, `editions {}` et `empreinte_paquet ""`.
  - Le rejeu avertit « session sans fin » : le serveur a été arrêté par PID avant la fin de sa `--duree`.
- **Lancements réels hors écran** : serveur du chantier sur les ports 47740 (`essai`) et 47750 (`port_2000`), exercice en marche, sessions dans le dossier temporaire. Quatre fenêtres : conning, vue 3D, poste instructeur, et radar en `--application radar --radar-essai emission=1`. Toutes à `--position -6000,-6000`, `--quitter-apres 60`, `APPDATA` redirigé.
  - `essai` :
    - bilans `connecte=true … dernier_pas=3210 à 3270 erreurs=0` ;
    - radar : `48415 rayons reçus, 0 datagrammes écartés` ;
    - 0 SCRIPT ERROR et 0 ERROR dans les 4 fenêtres.
  - `port_2000` :
    - bilans `dernier_pas=3210 à 3295 erreurs=0` ;
    - radar : `48742 rayons reçus, 0 datagrammes écartés` ;
    - 0 SCRIPT ERROR. Dans la vue 3D, 14 ERROR « RID … leaked at exit » à la sortie, comme à l'étape 1.
  - Serveurs arrêtés par `taskkill /PID` (29612, puis 17844). Plus aucun de mes processus ne tourne.

## Ce que le radar voit sur `port_2000` (d'après le code, rien codé)
Seules les **41 balises** de `zone.balises` y sont des échos, comme diffuseurs ponctuels : 22 spéciales, 18 latérales et 1 cardinale. `monde_radar` (`grille.py`) donne `terres 0, batiments 0, amers 0, ouvrages 0` :
- `_charger_monde` rend `terres=()` et ne remplit ni `decor` ni `ouvrages` ;
- le trait de côte et le relief ne sont que dans les tuiles .glb et dans la grille `bathy`, que le radar ne lit pas ;
- `obstacles.json` (2 OBSTRN découvrants) n'est gardé que dans `obstacles_monde`, sans lecteur radar.

Il n'y a donc ni écho de terre, ni quais, ni bâtiments. Le scénario n'a pas de trafic. Non vu à l'écran : il n'y a pas de capture.

## Non vérifié, choix
- Non vérifié :
  - aspect des fenêtres (aucune capture) ;
  - sessions de rejeu sans ordre de conduite (1 ordre de lancement) ;
  - les codes de sortie des fenêtres Godot ne sont pas remontés par `Start-Process` : le jugement repose sur les bilans et les journaux.
- Choix :
  - remplacement limité aux lignes ajoutées, puis relecture ligne à ligne ;
  - lignes de l'historique du protocole déplacées pour garder l'ordre ;
  - sessions d'essai écrites hors de `enregistrements` (qui est un lien vers `Pytheas`) par `--enregistrements`.
- `chantiers\monde_phileas` montre 6 `.import` modifiés sous `addons/godot_ocean_waves`. Ils ne viennent pas de cette tâche : je n'y ai rien lancé.

## Références
- Documents utilisés : `.claude/taches/socle_renumerotation.md` ; `CLAUDE.md` (Jalon en cours) ; `docs/90_organisation.md` § 15 ; `.claude/taches/journal/socle_fusion.md` ; `.claude/taches/journal/radar_a_la_demande.md` ; `pytheas/commun/PROTOCOLE_RESEAU.md` ; `pytheas/serveur/capteurs/radar/grille.py`, `echos.py` ; `pytheas/commun/zone.py` ; `Phileas/poste/arguments.gd`.
- Documents utiles : `docs/00_cadre.md` § 4.7, § 4.8 ; `docs/30_monde.md` § 7.12.1 ; `docs/20_instruments.md` (radar) ; `CHANGELOG.md`.
