<!-- ETDEL © 2026 — rapport L6, points 1 et 2 : portes d'écluse, rejeu sur d3dfc78 et forçage en préparation (27/11/2026, agent validation) -->
# L6, points 1 et 2 (aucun fichier suivi modifié, aucun commit)

## Montage
- Serveur : `chantiers\portes` (Pytheas `chantier/portes`, tête d3dfc78, `git status` vide avant et après), interpréteur `Pytheas\.venv` par `-m`, `PYTHONPATH` = la copie (`pytheas.__file__` vérifié dans la copie). Zone `manche` : copie de `Pytheas\monde\manche` dans `chantiers\portes\monde\manche`, avec `"cabine": true` sur HBF-PORTE-0001 et taille et SHA-256 de `plans_eau.json` corrigés dans le manifeste, dans la copie seulement ; copie effacée à la fin.
- Scénarios hors git (scratchpad), d'après `manche_eflexer_maquette` : E-Flexer à 140 m de l'axe de HBF-PORTE-0001, côté mer, cap grille 67,25° (normale), vitesse nulle ; marée Le Havre, PM à t = 0 (portes ouvertes). Variante : départ à 115 m, 0,5 m/s.
- Poste : copie de `portes_phileas` (345f48e) dans le scratchpad (effacée), avec une séquence d'essai ajoutée à cette copie ; fenêtre hors écran (`--position 6000,3000`), `--rendering-method gl_compatibility`.

## Point 1 — rejeu sur d3dfc78
- **La session journalisée de L5 n'existe plus** (effacée à la fin de L5, comme son rapport le dit). Je l'ai reproduite par une session de même nature, jouée sur d3dfc78 par un client TCP Python (instructeur) : même monde, même navire, mêmes gestes. Ce n'est donc pas le rejeu de la session de L5 elle-même.
- Session : 5451 pas (109,0 s de simulation), 9 lignes `portes` (forçages `[0001]` ×4 dont deux jeux de levée, jeu à deux portes `[0001, 0002]`, `[0002]`, levées `[]` ×4), 2 déplacements (0,3 puis 0,5 m/s à 115 m de l'axe), 1 ligne d'ordres ; refus au protocole (id inconnu `HBF-PORTE-9999`, jeu mêlé avec `HBF-PORTE-0009`) consignés en anomalies, sans effet.
- Contacts : à 0,3 m/s le navire repart sans figer (pas de ligne de figeage) ; à 0,5 m/s figeage au pas 3908 (`cause: ouvrage`, « Écluse François Ier, porte aval », vitesse normale 0,457 m/s), u = v = 0 ensuite, position fixe à e = 608 803,67 m.
- Verdict de l'outil (`python -m pytheas.outils.rejouer <session>`) : **« IDENTIQUE au bit près : 111 ligne(s) de trace comparée(s), écart nul (empreintes des états comprises) »**, 5451 pas rejoués en 14,1 s ; la lecture du journal accepte les lignes `portes` (correctif d3dfc78 constaté) ; le figeage est reproduit dans la trace rejouée.
- Session fermée proprement (`exercice arreter`, `arret_serveur`) avant le rejeu.

## Point 2 — forçage en préparation
Serveur lancé par `--preparation <scénario>` ; poste instructeur relié (connecté, 0 erreur) ; exercice en préparation, 10 portes dans `champs.portes`.
- **Pilotage par script** : les clics injectés dans le moteur (`Input.parse_input_event` et `push_input`, motion puis appui et relâchement) n'atteignent pas l'interface d'une fenêtre hors écran (essayé, sans effet). La case « Écluse François Ier, porte aval » est donc actionnée par `button_pressed` (signal `toggled` du panneau : message `environnement` `portes_forcees` id 1 réellement envoyé par le panneau, accusé affiché « Portes forcées réglées sur le serveur. »), et « Lancer l'exercice » puis « Déclencher » par le signal `pressed` du bouton. Aucun clic souris.
- **Poste, en préparation** (`captures\maree_portes\07_forcage_preparation.png`) : case cochée, porte rouge avec la marque de forçage (âme blanche et disque blanc), marée haute (PM 10:00, 7,94 m) ; état « EN PRÉPARATION ». Ensuite Lancer (état `lancé`, case toujours cochée) puis Déclencher : `champs.portes` HBF-PORTE-0001 `ouverte: false`, `forcee: true`, HBF-PORTE-0002 ouverte, non forcée ; captures 07b (après Lancer) et 07c (après Déclencher) à côté.
- **Journal** : le forçage de préparation **n'écrit aucune ligne `portes`** dans `journal_ordres.jsonl` (seulement `ordres` et `declenchement`, pas 0) ; il est dans la copie du scénario de la session, `[environnement] portes_forcees = ["HBF-PORTE-0001"]` (conforme au protocole : « retenu pour l'aperçu et écrit au scénario »), et le rejeu le relit de là (« 1 réglage d'environnement »). Le `serveur.log` porte « portes forcées : HBF-PORTE-0001 » au serveur (console), pas dans le journal de session.
- **Rejeu** : session du poste (650 pas) identique au bit près ; le navire est immobile dans cette session, donc ce rejeu seul ne prouve pas que la porte est forcée. Preuve par un second essai (client TCP, même séquence : forçage, Lancer, Déclencher, navire à 115 m, 0,5 m/s) : figeage `ouvrage`, porte aval, au pas 725 (vitesse normale 0,498 m/s) ; rejeu de 2250 pas **identique au bit près** (46 lignes), navire figé dans la trace rejouée : le forçage retenu en préparation est bien appliqué au rejeu.

## Pas vérifié
- Clic réel à la souris sur la case et sur Lancer (fenêtre hors écran : action par signal).
- Texte « (forcée) » : il ne s'affiche qu'au survol de la porte (`couche_champs.gd` l. 184) ; pas de survol possible sans souris, donc non vu ; seules la couleur rouge et la marque blanche le sont.
- Rejeu de la session exacte de L5 (effacée) ; session reproduite à la place.
- Point 3 non traité (autre agent).

## Nettoyage
Serveurs arrêtés (messages `arret_serveur` ou fin de `--duree`), aucun processus restant ; copie du monde, scénarios, copie Phileas et sessions du scratchpad effacés ; `git status` vide dans `chantiers\portes` et `chantiers\portes_phileas` ; captures 07, 07b et 07c conservées. Le banc de `chantiers\portes_banc` n'a pas été touché.

## Références
Utilisés : `.claude\taches\portes_ecluse_forcage_l6.md` ; `journal\portes_ecluse_forcage_l5.md` ; `pytheas\commun\PROTOCOLE_RESEAU.md` (`environnement`, `preparation`, `exercice`, `deplacer`, `champs`) ; `pytheas\outils\rejouer.py` (usage).
Utiles : `docs\10_physique.md` § 5.8, § 5.10 ; `docs\00_cadre.md` § 4.8.

## Correctif du journal des réglages (27/11/2026)
**Reproduction sur d3dfc78** (serveur du chantier `portes`, zone `manche` par jonction `monde\manche` vers `Pytheas\monde\manche`, retirée ensuite ; scénario `manche_eflexer_maquette` ; client TCP instructeur : vent 8 m/s, forçage `HBF-PORTE-0001`, vent 12 m/s). Journal : seulement la ligne `ordres` du pas 0 et la ligne `portes` ; **aucune ligne `environnement`** pour les deux changements de vent. `anomalies.jsonl` : 2 × `erreur_journaux` (« TypeError : float() argument must be … not 'frozenset' », `journaux.py` l. 972 par `_traiter`). Rejeu : « ÉCART : 7 pas tracé(s) différent(s) sur 8 », premier écart au pas 50 (le vent n'est pas rejoué ; « 1 réglage d'environnement » lu, celui des portes). Le défaut ne dépend pas d'une porte forcée : `portes_forcees` vaut `frozenset()` par défaut et `float(frozenset())` échoue déjà, donc tout réglage de vent, courant, visibilité… était perdu depuis l'ajout du champ.

**Exception muette ?** Pas totalement, mais mal visible. `EcrivainJournaux._traiter` (`journaux.py` l. 513-524) attrape l'exception, écrit une anomalie `erreur_journaux` (`pas` et `heure` à null) et la signale une fois sur la sortie d'erreur du serveur (`_signaler_journaux`, `__main__.py` l. 298). Elle n'est ni dans `serveur.log` (qui ne copie pas la sortie d'erreur), ni dans la console du poste, et `rejouer` ne lit pas `anomalies.jsonl` : le rejeu diverge sans avertir que le journal est incomplet. Défaut à part, non corrigé : le rejeu pourrait refuser ou signaler une session portant une anomalie `erreur_journaux`.

**Autres endroits vérifiés** (grep `asdict`, `astuple`, `fields(`, `__dict__`, `vars(`, `ReglagesEnvironnement(` et `**` sur `pytheas/`) : seul `journaux.py` l. 965 faisait `asdict` de `ReglagesEnvironnement`. `rejouer.py` l. 602 relit `ReglagesEnvironnement(**reglages)` depuis des flottants (les portes viennent du genre `portes`) ; `message_reglages` (protocole), `reglages_effectifs`, `instantane`/`restaurer` (`portes_forcees` immuable, `monde.py` l. 1365 et 1406) et la publication construisent explicitement. Aucun autre défaut de ce genre. Non joué : amorçage par `[environnement] portes_forcees` d'un scénario, mais il suit le même chemin (le champ est retiré).

**Diff** (`pytheas/serveur/journaux.py`, +1) : `champs.pop("portes_forcees", None)   # 0.29.0 : portes forcées journalisées à part (genre « portes »)` après `champs.pop("zones", None)`. **SHA 951918e** sur `chantier/portes` (auteur theptitprince, sans mention d'outil, sans push, versions intactes). Test `tests/environnement/test_portes_forcees.py::test_reglage_journalise_avec_des_portes_forcees` (non versionné) : écrit un réglage avec portes forcées puis vide, vérifie la ligne ; échoue sans le correctif, passe avec.

**Rejeux sur le correctif** (sessions réelles courtes, ~6,5 s de simulation, 8 lignes de trace, `anomalies.jsonl` vide) :
- (a) vent, puis porte, puis vent : journal `environnement` pas 10, `portes` pas 120, `environnement` pas 225 ; « IDENTIQUE au bit près : 8 ligne(s) de trace comparée(s), écart nul (empreintes des états comprises) ».
- (b) porte, puis vent, puis vent : `portes` pas 5, `environnement` pas 110 et 215 ; même verdict, identique au bit près.

**pytest -m "not lent"** (sortie lue en entier) : 2498 passed, 69 skipped, 179 deselected, 3 xfailed en 311,96 s. Serveurs arrêtés (`arret 0`), jonction retirée, `git status` vide, `chantiers\palier` non touché.

## Rejeu : journal incomplet annoncé

`pytheas/outils/rejouer.py`, `controler` : N anomalies `erreur_journaux` dans anomalies.jsonl (déjà lu par `_lire_anomalies`, lignes illisibles et fichier absent déjà tolérés) donnent en tête des avertissements « journal incomplet : N écritures perdues, le rejeu peut diverger » ; le rejeu continue, code de sortie inchangé. Test : `tests/serveur/test_rejeu_journal_incomplet.py` (non versionné ; 2 anomalies + une ligne illisible : annonce 2 ; sans fichier : aucun message). pytest -m "not lent" : 2488 passed, 81 skipped, 179 deselected, 3 xfailed (360 s). Commit : voir git log de chantier/portes.
