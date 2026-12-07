<!-- ETDEL © 2026 — compte rendu : écran repris après reconnexion, phase « arret » du trafic, vitesse du dernier point -->
# Écran repris, phase `arret`, vitesse du dernier point (27/11/2026)

Rien n'est commité. Copies : `chantiers\reprise_arret` (`pytheas.__file__` =
`D:\CLAUDE_CODE\_SIMU\chantiers\reprise_arret\pytheas\__init__.py` avec `-m pytest` depuis la racine de la copie) et
`chantiers\reprise_arret_phileas`.

**Attention :** le `.venv` de la copie a Pytheas installé en mode éditable depuis `_SIMU\Pytheas`. Un script lancé par
son chemin (`python script.py`) importe donc `main`, pas la copie. `-m pytest` et `-c` depuis la racine de la copie
importent bien la copie. Les exemples ont été générés avec `PYTHONPATH=.`.

## À lire d'abord : ce qui change de comportement
1. **Vitesse au dernier point avec la fin « continuer »** : quand le dernier point porte une vitesse non nulle
   différente de celle du segment, elle s'applique désormais à partir de ce point. Une vitesse plus lente est prise
   par décélération anticipée, comme aux autres points ; une plus rapide est prise à partir du point. Avant, elle
   était ignorée.
   - Sans vitesse au dernier point, ou avec la vitesse du segment : trajectoire identique au bit près (test).
   - J'ai lu « continuer avec une vitesse non nulle ne change pas de comportement » comme : le navire continue, cap
     tenu. Si l'intention était de garder l'ancienne vitesse, c'est à revoir.
   - Rejeu : une session journalisée qui a une vitesse au dernier point avec « continuer » ne se rejouera plus à
     l'identique.
2. **`discrets["route"]["vitesse"]` après le dernier point d'une route « continuer »** vaut maintenant la vitesse du
   navire au passage (ou celle du point). Avant, il gardait la vitesse du segment. Le mouvement est inchangé, et ce
   champ n'est pas publié. Seul un rejeu qui compare les `discrets` d'un journal antérieur verrait la différence.
3. **Attente au dernier point avec « continuer »** : sans vitesse au point, le navire reste arrêté comme avant, mais
   la phase publiée est `arret` au lieu de `fin`. Avec une vitesse au point, il repart à cette vitesse après
   l'attente ; avant, il restait arrêté.
4. **Reprise refusée** : si le titulaire de l'écran vient d'envoyer, la fenêtre reconnectée reçoit l'affectation
   « /2 ». Sa prochaine `reprise` nommera donc « /2 », et elle reprendra « /2 » même si l'écran de base s'est libéré
   entre-temps. Une reconnexion ultérieure ne la ramènera pas à l'écran de base. Phileas attend
   `DELAI_RECONNEXION` = 2,0 s entre deux essais (`client_pytheas.gd` l. 110). Une fenêtre qui voit la coupure se
   reconnecte donc au plus tôt 2 s après, et sa session morte est alors muette depuis plus de 1 s : la reprise passe.
5. **Phase `arret`** : non compatible. Un Phileas antérieur refuse tout l'`etat` qui la porte. Pytheas et Phileas
   partent ensemble (noté dans l'historique du protocole, ligne 0.31.0).

## 1. Écran repris après reconnexion (`ecran.reprise`)
- **Protocole** : champ facultatif `reprise` (chaîne, défaut `""`) au message `ecran`.
- **Phileas** : `client_pytheas.gd` envoie `derniere_affectation.ident`. Cette valeur n'est jamais remise à zéro dans
  le processus : vide au premier lancement, gardée d'une connexion à l'autre.
- **Serveur** (`reseau.py`, `_ecran`), seulement si la session n'a pas encore d'écran (une nouvelle annonce garde son
  écran comme avant). Une autre session qui tient l'écran `reprise` est coupée seulement si toutes ces conditions
  tiennent :
  - même poste ;
  - même appareil, non vide ;
  - rien reçu d'elle depuis plus de `DELAI_REPRISE` = 1 s. Nouveau champ `_Session.recu`, mis à jour à l'ouverture,
    à chaque ligne TCP et à chaque abonnement UDP.

  Elle est alors marquée terminée, son `ecran_ident` est vidé, sa connexion est coupée (`abort`), et le journal le
  note. Ensuite `annoncer(..., actuel=reprise)`, si l'écran est libre : la fenêtre retrouve son identifiant, son
  numéro et sa place. S'il ne l'est pas, rien ne change (« /2 »).
- `cabines.py` : inchangé.
- **Écran libre** (ancienne session déjà expirée) : la fenêtre le reprend aussi. La branche `actuel` d'`annoncer` ne
  vérifie que le poste, pas l'appareil, comme avant.
- **Limite chiffrée** : Phileas renouvelle son abonnement toutes les `PERIODE_ABONNEMENT` = 1,0 s, plus le battement
  de sa boucle. Une fenêtre vivante et muette par ailleurs a donc souvent un dernier message vieux de 1,0 à 1,1 s.
  Le seuil de 1 s ne la protège pas toujours. Il faudrait qu'elle soit nommée par le `reprise` d'une autre fenêtre du
  même appareil : cas rare, mais possible. Le test « vient d'envoyer » envoie un abonnement juste avant pour cette
  raison. Je n'ai pas changé la constante ; à trancher (par exemple 2 × `PERIODE_ABONNEMENT`).

## 2. Phase `arret`
- **Publication seulement** : `etat_public_route(etat, u)` publie `arret` quand toutes ces conditions tiennent :
  - phase `route`, ou `fin` d'une route « continuer » (voir ci-dessous) ;
  - vitesse de segment nulle ;
  - `u == 0`.

  Pendant la décélération, la phase reste `route`. `publication.py` passe `etat.nu[0]`. L'état du calcul ne porte
  jamais `arret`.
- **Écart à la décision, appliqué pour tenir son test** : la décision 2 dit « sur sa route (`route`) ». Pour
  « continuer » avec 0 au dernier point, la phase interne est `fin`. La condition admet donc aussi `fin`, ce qui ne
  est limitée à « continuer » : une route « stopper » ou « mouiller » de vitesse 0 dont le navire atteint le point
  encore en erre reste `fin` (test).
  - Le libellé « arrêté avant le point %d » est faux dans ce seul cas : le navire est **au** dernier point, et le
    libellé affiche son numéro.
- **Phileas** : `PHASES_ROUTE` accepte la valeur. `LIBELLES_PHASE["arret"]` = « arrêté avant le point %d » ; contrôlé :
  `texte_phase({point 2, arret})` donne « arrêté avant le point 3 ». `panneau_pnj.gd` est inchangé (il passe par
  `texte_phase`).
- **Constat, inchangé** : 2 points, 0 au dernier, « boucler » : le navire s'arrête à mi-segment (n = 1500), au début
  du virage de retour vers le point 0, et publie `{point 1, arret}`. L'étude affirmait `point 0` dans son test du
  scratchpad, qui échouait déjà sur le code d'origine ; son tableau donnait bien `point 1`.

## 3. Vitesse du dernier point (`cinematique.py`)
- `_arret_au_point` : le dernier point d'une route « continuer » de vitesse 0 est un point d'arrêt. La mécanique
  d'arrêt existante (profil, urgence, pose au point) s'applique, puis `_terminer`.
- `_en_route`, branche du dernier point sans arrêt : une vitesse plus lente au dernier point est anticipée par
  `_profil`, comme aux autres points.
- Au passage du point (l. 586-589) et dans `_terminer` : `vitesse` = `_vitesse_apres(route, k, u)`, c'est-à-dire la
  vitesse du point, sinon celle du navire.
- Phase `fin` + « continuer » : `_sortie_continuer` (nouvelle fonction) tend vers cette vitesse, cap tenu. Avec la
  vitesse du navire comme cible, le résultat est égal au bit près à l'ancien `_sortie_libre`, qui reste pour un
  navire sans route.
- En-tête du module mis à jour (fins, phase publiée).

## Fichiers et lignes touchés (`git diff -U0`, numéros après modification)
Pytheas (`chantiers\reprise_arret`) :
- `pytheas/commun/protocole.py` :
  - l. 272 : `PHASES_ROUTE` + `"arret"` ;
  - l. 1857-1860 : spécification `ECRAN`, champ `reprise`.
- `pytheas/commun/PROTOCOLE_RESEAU.md` :
  - l. 46 : historique 0.31.0, fin de ligne ;
  - l. 246 : objet `route`, fin `continuer` (vitesse du dernier point) ;
  - l. 1053 : nouvelle ligne `reprise` du tableau `ecran` ;
  - l. 1667 : `etat.navires[].route`, phase `arret` ;
  - l. 1953 : `PHASES_ROUTE` ;
  - l. 2144-2146 : § 11, exemples du 27/11/2026.
- `pytheas/commun/exemples_protocole/` :
  - `ecran.json`, `ecran_fenetre.json`, `ecran_minimal.json` : `"reprise": ""` dans `lu`, 1 ligne chacun ;
  - nouveaux : `ecran_reprise.json`, `etat_route_arret.json`, `invalides/ecran_reprise_nombre.json`.
- `pytheas/serveur/reseau.py` :
  - l. 250 : `DELAI_REPRISE` ;
  - l. 309 : `_Session.recu` ;
  - l. 732-733 : `recu` à l'ouverture ;
  - l. 946 : `recu` à chaque ligne TCP ;
  - l. 1553-1569 : `_ecran` ;
  - l. 1966 : `recu` à l'abonnement UDP.
- `pytheas/serveur/publication.py` : l. 507.
- `pytheas/serveur/trafic/cinematique.py` : l. 74-75, 83-84, 131, 308-316, 333-334, 337-338, 424-432, 467, 491-492,
  515-518, 586, 588-589.
- `pytheas/serveur/cabines.py` : inchangé.

Phileas (`chantiers\reprise_arret_phileas`) :
- `reseau/protocole.gd` : l. 279 (`PHASES_ROUTE`), 2532-2533 (`_canonique_ecran`), 2618-2626 (`ecran()`, argument
  `reprise`) ;
- `reseau/client_pytheas.gd` : l. 350-351 ;
- `instructeur/pnj/route_pnj.gd` : l. 26.

## Tests ajoutés (dans `tests\` de la copie, non suivi par git)
- `tests/serveur/test_reprise_ecran.py` (5 tests, vrai serveur) :
  - sans `reprise`, la fenêtre reste « /2 » : la reprise de l'étude, avec 1,5 s de silence, ce qui prouve qu'un
    Phileas sans le champ se comporte comme avant ;
  - avec `reprise` : identifiant `BASE`, même numéro, place « conning », affectation reçue, ancienne session coupée
    (journal), aucun « /2 » ;
  - un titulaire qui vient d'envoyer n'est pas coupé, et la nouvelle fenêtre reçoit l'affectation « /2 » ;
  - un autre appareil n'est pas coupé ;
  - deux fenêtres vivantes donnent « /2 » après 8 s (le garde-fou de l'étude).
- `tests/scenarios/test_route_arret.py` (14 tests, `pas_cinematique`) :
  - la reprise de `test_phase_vitesse_nulle`, assertions corrigées : `arret` ; `stopper` donne `fin` ; « boucler »
    donne point 1 ;
  - `arret` jamais publié en erre ;
  - « continuer » à 0 : arrêt au point, `arret` publié ;
  - « continuer » à 7 et à 3 nd : continue, cap tenu, vitesse du point ;
  - « stopper » et « mouiller » de vitesse 0 dont le point est atteint en erre : `fin`, pas `arret` ;
  - trois trajectoires « continuer » sans vitesse nouvelle, identiques au bit près à celles relevées sur le code
    d'avant (copie `git archive HEAD` à 176a7cc) : état final et empreinte de toute la trajectoire.

## Résultats
- `test_reprise_ecran.py`, `test_instructeur_cabines.py`, `tests/noyau/test_protocole.py` : 472 passés, 3 sautés. Les
  3 sautés sont les tests GDScript, qui cherchent `chantiers\Phileas`. Rejoués à la main contre
  `reprise_arret_phileas\reseau\protocole.gd` : les 3 passent (lecture, constantes communes identiques).
- `test_route_arret.py` : 14 passés.
- `.venv\Scripts\python.exe -m pytest -m "not lent" -q` : 2472 passés, 81 sautés, 179 désélectionnés, 3 xfail
  (5 min 18 s). Ce passage précède la dernière correction (`arret` limité à « continuer » en phase `fin`) ; après
  elle, `tests/scenarios`, `test_reprise_ecran.py` et `tests/noyau/test_protocole.py` ont été rejoués : 652 passés,
  3 sautés (les tests GDScript).
- Phileas :
  - `--import` : sans erreur ;
  - `outils/verifier_protocole.gd` sur `chantiers\reprise_arret\...\exemples_protocole` : 204 trames valides relues à
    l'identique, 242 invalides refusées, 0 faute, conforme ;
  - lancement headless (`--quit-after 600`) : aucune « SCRIPT ERROR » ni erreur de parse ;
  - `protocole.gd`, `client_pytheas.gd`, `route_pnj.gd` et `panneau_pnj.gd` chargés et compilés par un script hors
    jeu.

## Non fait, non vérifié
- Aucun essai Godot avec fenêtre : ni reconnexion réelle (câble, Wi-Fi), ni affichage de la liste du trafic.
- Seuil de 1 s face au renouvellement de 1,0 s : voir la limite chiffrée au § 1.
- La reprise n'est testée qu'en préparation, sans navire. Non vérifié : un écran placé en simulation, qui tient des
  groupes de commande (rendus par le `finally` de la session coupée).
- Comparaison du poste : le poste enregistré passe par `_texte_sur(..., LONGUEUR_NOM_POSTE)`, pas celui de l'annonce
  (`lu["poste"]`). Un nom que cette fonction modifie (trop long, caractères retirés) ne correspond jamais : la session
  n'est pas coupée et la fenêtre reste « /2 ». Le défaut va dans le sens sûr.
- `CHANGELOG.md` et numéros de version : non touchés (hors de mon périmètre).
- `docs\50_postes.md` (§ 10.2, fin « continuer ») : non mis à jour (hors de mon périmètre). L'infobulle de
  `editeur_route.gd` (« nouvelle vitesse à partir de ce point ») dit maintenant vrai aussi au dernier point.

## Retouches demandées par l'orchestrateur (27/11/2026)
1. **`DELAI_REPRISE` = 1,5 × `PERIODE_ABONNEMENT` (1,5 s) : fait.**
   - `reseau.py` l. 250, avec un commentaire d'une ligne : une fenêtre vivante renouvelle toutes les 1 s (marge sur la
     gigue) ; une fenêtre morte revient après `DELAI_RECONNEXION` = 2 s, donc sa reprise est acceptée.
   - `PROTOCOLE_RESEAU.md` l. 1053 : la valeur est corrigée.
   - Test : `SILENCE` passe à 2,5 s (au-dessus de 1,5 s, sous les 5 s de `DUREE_ABONNEMENT`).
   - Les limites du § 1 et du point 4 de « À lire d'abord » écrites pour 1 s sont caduques : il reste 0,5 s de marge
     de chaque côté.
2. **Libellé « arrêté au point N » : non fait. Impossible sans changer ce que porte le protocole.**
   - Le point publié et le nombre de points ne distinguent pas les deux cas.
   - Route de 3 points, vitesse 0 au point 2 (indice 1), « continuer » : le navire est arrêté au point 2 et publie
     `{point 2, arret}`. L'indice 2 est le dernier, et le navire est bien **avant** lui.
   - Route de 2 points, « continuer » à 0 au dernier : publie `{point 1, arret}`. L'indice 1 est aussi le dernier,
     mais le navire est **au** point.
   - Même forme publiée, positions différentes (tests `test_vitesse_ensuite_nulle_a_l_avant_dernier_point[continuer]`
     et `test_continuer_vitesse_nulle_au_dernier_point_arrete_au_point`).
   - Issues possibles, à décider :
     - (a) Dans ce seul cas, publier `point` = nombre de points (« au-delà du dernier ») ; le poste affiche
       « arrêté au point N » quand `point` ≥ taille de la route. Pas de champ nouveau, mais le sens de `point`
       (« indice du point visé ») change : à écrire dans le protocole.
     - (b) Publier `fin` (« fin de route ») dans ce cas plutôt qu'`arret` : c'est vrai, mais contraire au test fixé
       par la décision 3.
     - (c) Une valeur de phase de plus (par exemple `arret_fin`) : pas un champ nouveau, mais une valeur.
   - Rien n'est codé pour ce point.

Contrôles rejoués après la retouche 1 :
- `tests/scenarios`, `test_reprise_ecran.py`, `tests/noyau/test_protocole.py` : 652 passés, 3 sautés (GDScript,
  chemin `chantiers\Phileas`) ;
- vérificateur des exemples : 204 valides, 242 invalides refusées, 0 faute, conforme ;
- lancement headless de Phileas : aucune SCRIPT ERROR ni erreur de parse.

## Libellé de `arret` (décision de l'orchestrateur, 27/11/2026)
- Libellé neutre, toujours vrai : `LIBELLES_PHASE["arret"]` = « arrêté », sans numéro de point. La route et la
  position du navire sont sur la carte. Les issues (a), (b) et (c) sont écartées.
- Protocole inchangé.
- Fichier touché : `route_pnj.gd` l. 26 ; `texte_phase` gère déjà un libellé sans `%d`.
- `panneau_pnj.gd` inchangé : son exemple de ligne montre « vers le point 2 », qui reste juste.
- Contrôles :
  - `texte_phase({point 2, arret})` donne « arrêté » ;
  - les 4 scripts touchés se compilent ;
  - lancement headless sans SCRIPT ERROR ni erreur de parse.
- Le libellé « arrêté avant le point %d » cité plus haut dans ce rapport est remplacé par celui-ci.

## Reconnexion de Phileas (essai réel, 27/11/2026)
- `client_pytheas.gd` `_perte` (l. 1348-1361) : après la perte d'une session établie, le premier essai attend `DELAI_RECONNEXION` (2 s) depuis la perte. Avant, l'échéance partait du début de la session : retour en 0,02 s, avant `DELAI_REPRISE` (1,5 s), donc « /2 » pour toujours. Les essais suivants sont inchangés.
- Contrôles : `--import`, scripts touchés compilés, lancement headless, sans SCRIPT ERROR ni erreur de parse.

## Références
Documents utilisés :
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` ; `.claude\taches\reprise_arret.md` ;
- `.claude\taches\journal\cabine_slash2_point_n_etude.md` et ses tests du scratchpad ;
- `pytheas\commun\PROTOCOLE_RESEAU.md` (§ 4.1, `ecran`, `etat.navires[].route`, `PHASES_ROUTE`, § 11) ;
- `pytheas\commun\protocole.py`, `pytheas\serveur\reseau.py`, `pytheas\serveur\cabines.py`,
  `pytheas\serveur\trafic\cinematique.py`, `pytheas\serveur\publication.py` ;
- `tests\serveur\conftest.py`, `tests\noyau\test_protocole.py` ;
- Phileas : `reseau\protocole.gd`, `reseau\client_pytheas.gd`, `instructeur\pnj\route_pnj.gd`,
  `instructeur\pnj\panneau_pnj.gd`, `outils\verifier_protocole.gd`.

Documents utiles :
- `docs\00_cadre.md` (§ 4.4 protocole, § 4.8 déterminisme) ;
- `docs\50_postes.md` (§ 9.2 fin de route, § 10.2 trafic) ;
- `Phileas\instructeur\pnj\editeur_route.gd` (l. 163, infobulle de la vitesse au point).
