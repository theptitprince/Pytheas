<!-- ETDEL © 2026 — compte rendu : essai réel de la reprise d'écran et de la phase « arret » (relevé, aucune correction) -->
# Reprise d'écran et phase « arret » : essai réel (27/11/2026)

Relevé seulement : `git status` vide dans `chantiers\reprise_arret` (8181601, `pytheas.__file__` vérifié dans la copie,
serveur lancé par `.venv\Scripts\python.exe -m pytheas.serveur`) et `chantiers\reprise_arret_phileas` (e2e0746). Zone
`essai`, ports 47974/47975 seuls, enregistrements, `APPDATA` et `LOCALAPPDATA` au scratchpad (sauf le premier
`godot --import`, lancé sans ces variables : il a pu écrire dans les réglages d'éditeur de Godot). Fenêtres hors écran
(`--position -6000,-6000 --audio-driver Dummy`).
`<tmp>` = `C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad`.

## Résumé
| Essai | Résultat |
|---|---|
| 1a. Même fenêtre, coupure avec câble débranché 1 s | **Conforme** : identifiant d'avant, même numéro, même place, mode simulation, navire repris. |
| 1b. Même fenêtre, coupure vue et reconnexion immédiate | **Non conforme à l'attendu** : « /2 » sans place, définitif, exercice perdu pour cette fenêtre. |
| 1c. Nouveau processus (PC figé puis relancé) | `reprise` ne le couvre pas (confirmé) : « /2 » ; le défaut reste. |
| Garde-fou : deux fenêtres vivantes | **Conforme** : la seconde reste « /2 ». |
| 2. Phase « arrêté » (3 points, 0 au point 2) | **Conforme** pour la phase et l'arrêt ; **le mot est coupé dans la ligne de la liste** (visible seulement dans l'infobulle). |
| 3. Vitesse au dernier point, fin « Garder cap et vitesse » | **Conforme** : 0 → arrêt au point, « arrêté » ; 4 nd → passe le point à 4 nd, cap tenu. |

## 1. Reconnexion d'une cabine

**Méthode (aucun privilège administrateur).**
- Poste instructeur : un client Python du protocole (rôle `instructeur`), non le poste Godot : un seul à la fois, et il ne
  sert qu'au configurateur (`disposer`, `basculer simulation` avant le chargement, `preparation` avec le navire « propre »
  dans la cabine « Essai », `lancer`, `declencher`). Fenêtre de cabine : Godot sur la copie Phileas,
  `--role conning --application instruments --configuration --fenetre --poste PC-ESSAI`, sans `--sans-reglages` (l'identifiant
  d'appareil de `user://appareil.cfg` doit rester le même d'un lancement à l'autre).
- Câble arraché : proxy TCP local (47974 vers le serveur sur TCP 47975 et UDP 47975). Coupure : plus rien ne passe, puis
  RST côté fenêtre, session côté serveur laissée ouverte et muette (comme un câble arraché), refus des connexions pendant le
  « câble débranché ». Le proxy ne touche pas à l'UDP (l'abonnement UDP de la fenêtre s'arrête de lui-même avec sa session,
  `client_pytheas.gd` l. 1395).
- PC figé : `NtSuspendProcess` / `NtResumeProcess` par `ctypes` sur le processus Godot et son lanceur console (marche sans
  droits, NTSTATUS 0). Le processus Godot est l'enfant du `Godot_..._console.exe`.
- Scripts : `<tmp>\rae_lib.py`, `phase_a.py` (cas a1, a2), `phase_b.py` (b1, b3) ; sorties `<tmp>\ra2\res_a1.txt`, `res_a2.txt`,
  `res_b1.txt`, `res_b3.txt` ; journaux serveur et fenêtres `<tmp>\ra2\log\`.

### 1a. Même processus, câble débranché 1 s puis rebranché (fait, attendu, obtenu)
- Fait : exercice en cours (`en_cours`, `declenche=true`, pas 4+), fenêtre placée (« conning », cabine « Essai », simulation).
  Noir 1 s, RST, refus de connexion 1 s, puis passe.
- Attendu : identifiant d'avant (sans « /2 »), même numéro, sa place ; journal « écran … repris … ancienne session coupée ».
- Obtenu : première tentative de la fenêtre immédiate (refusée), la suivante 2 s après (acceptée) : l'instructeur voit
  `('PC-ESSAI#0@1920x1080', numéro 1.0, place 'conning', présent, fenêtre f3)`, aucun « /2 ». Fenêtre : « écran 1 :
  simulation, conning (Essai, conning) » et « navire joué propre » après reconnexion. Serveur : « session 1 (phileas) : écran
  « PC-ESSAI#0@1920x1080 » repris par session 3 (phileas) (fenêtre reconnectée), ancienne session coupée » puis « session 1
  fermée ». Conforme.
- Preuve : `<tmp>\ra2\res_a1.txt` (journaux serveur et fenêtre en fin de fichier).

### 1b. Même processus, reconnexion immédiate (fait, attendu, obtenu)
- Fait : RST côté fenêtre, serveur de nouveau joignable aussitôt, session d'avant laissée ouverte et muette.
- Attendu (rapport `reprise_arret`, § 1 point 4) : la fenêtre ne se reconnecte pas avant 2 s, donc la reprise passe.
- Obtenu : **la fenêtre se reconnecte 0,02 s après la coupure**, l'ancienne session est muette depuis moins de
  `DELAI_REPRISE` (1,5 s) : reprise refusée, affectation « /2 », numéro 2, sans place. Serveur : « écran 2
  « PC-ESSAI#0@1920x1080/2 » ». 5 s plus tard, « abonnement UDP expiré … session coupée » : l'écran de base est absent avec sa place,
  la fenêtre reste « /2 », mode configuration (« PHILEAS écran 2 : configuration »), donc **hors de l'exercice en cours**, jusqu'à
  une nouvelle affectation par l'instructeur. Rien ne la ramène à l'écran de base.
- Cause : `client_pytheas.gd` `_perte` (l. 1356-1358) calcule l'échéance `_debut_essai_ms + 2 s`, `_debut_essai_ms` étant le début de la
  dernière tentative, donc celui de la session établie (ancienne) ; après une longue session, le premier essai suivant est
  immédiat. Le délai de 2 s ne joue qu'entre essais qui échouent (cas 1a).
- Portée : dans 1b, le serveur tient encore l'ancienne session (RST fabriqué par le proxy). Un vrai câble arraché fait échouer le
  premier essai immédiat (pas de route), le suivant vient 2 s après : c'est 1a. Reste le cas où la fenêtre voit la coupure et le
  serveur reste joignable sans que le serveur ait vu partir l'ancienne session (par exemple une remise à zéro par un équipement
  du réseau) : 1b.
- Preuve : `<tmp>\ra2\res_a2.txt`.

### 1c. Nouveau processus (PC figé puis relancé) (fait, attendu, obtenu)
- Fait : fenêtre A placée, exercice en cours ; A suspendue (socket ouverte, rien n'est plus envoyé) ; fenêtre B lancée aussitôt
  (même poste, même appareil, même écran, même résolution).
- Attendu : identifiant d'avant si la reprise couvre ce cas ; sinon à le dire.
- Obtenu : **un processus neuf n'a pas de dernière affectation** (`derniere_affectation` vide, `reprise` vide), la reprise ne couvre donc que la
  reconnexion du même processus. B se connecte 4,1 s après le gel, A n'a pas encore expiré (5 s) : B « /2 », numéro 2, sans place.
  7 s plus tard A a expiré (« abonnement UDP expiré … rien depuis 5 s »), l'écran de base est absent avec sa place et B reste « /2 ».
  Le défaut de l'étude subsiste pour ce cas.
- Variante (b3) : B lancée 7 s après le gel, donc après l'expiration de A : B prend l'écran de base, avec sa place, sans « /2 »
  (comportement d'avant la reprise, `annoncer` sur écran libre). Anomalie notée, non explorée : B a mis 60 s à se connecter dans cet essai.
- Preuve : `<tmp>\ra2\res_b1.txt` (B immédiate), `res_b3.txt` (B après expiration).

### Garde-fou : deux fenêtres vivantes sur le même écran
- b1 : A dégelée 7 s après l'expiration (sa session est fermée par le serveur, elle se reconnecte avec `reprise` = écran de base,
  libre) : A reprend l'écran de base, sa place, la simulation ; B reste « /2 ». Les deux sont vivantes : la seconde reste « /2 ».
- b3 : B tient l'écran de base, vivante ; A dégelée se reconnecte avec `reprise` = écran de base, tenu par B qui émet : refusée,
  A est « /2 » (« PHILEAS écran 2 : configuration »), B garde l'écran de base. Conforme.
- Un proxy sans propagation de la fermeture du serveur a faussé mon premier essai b (A dégelée sans reconnexion) : corrigé dans mes scripts,
  les résultats ci-dessus sont ceux d'après.

## 2 et 3. Poste instructeur Godot (vrai poste, pilote `--script`)
Méthode des pilotes de `journal\trafic_controle.md` : `<tmp>\pilote2.gd` instancie `instructeur.tscn` ; commandes `<tmp>\ra3\cmd\`
(`fait_*.gd`). Serveur : `--preparation` du scénario `essai_eflexer_petits_fonds`, zone `essai`, TCP et UDP 47975. Réglages de la
route au poste : vrais contrôles (clic sur « Tracer », « Vitesse au départ » tapée, point choisi dans la liste, case « Vitesse ensuite »,
saisie, clic « Appliquer »). Placement du navire et des points : par les fonctions que le clic de la carte appelle
(`ajouter_au_point`, `ajouter_point`), pas par clic sur la carte. Trois navires « Blandine Delmas », route à 8 nd, départ à 6 nd, cap
vrai 90°, exercice lancé puis déclenché, ×5 puis ×20 (le premier navire essayé, à n = 97 812, refusé « le milieu à terre » : les noms des
trois navires de l'essai sont décalés d'un cran par rapport à l'ordre prévu).
- Preuve : `<tmp>\ra3\log\poste_t2.log` (lignes `ROUTE`, `SRV`, `SUIVI`, `LIGNE`) ; captures dans
  `D:\CLAUDE_CODE\_SIMU\captures\trafic\reprise_arret\`.

### 2. Phase « arrêté » (navire `_3`)
- Fait : 3 points (800 m entre points), « Vitesse ensuite 0 » au point 2 (rang 1), fin « Garder cap et vitesse ».
- Attendu : il s'arrête au point 2 ; la ligne de la liste dit « arrêté ».
- Obtenu : avant l'arrêt, `u` = 3,99 puis 3,26 m/s avec phase `route`, point 1 (décélération, phase restée `route`) ; à l'arrêt `u` = 0,00 en
  n 93 312,6, e 141 284,2 (le point 2), état publié `{"phase":"arret","point":2}` ; `texte_ligne` = « conteneurs_blandine_delmas_3 — Blandine
  Delmas  ·  arrêté  ·  En route  ·  3 points, garder cap et vitesse ». Stable de h = 1 009 s à h = 2 801 s.
- Écart relevé : **dans la ligne affichée de la liste, le texte est coupé à droite avant « arrêté »** (« … Blandine Delmas · a… ») au
  1600 px comme au 1920 px de large ; la phrase complète n'est lisible que dans l'infobulle de la ligne (capture). Cause : nom et titre
  longs, déjà relevé (défaut 5 du contrôle du 27/11). Le texte du serveur à l'écran est exact, c'est sa lisibilité qui manque.
- Preuve : captures `T2_liste_arrete_navire3.png` (1600 px, ligne coupée), `T2_liste_arrete_1920.png`, `T2_liste_arrete_infobulle.png`
  (infobulle « … arrêté · En route … »), `T2_preparation_route_vitesse_ensuite_0.png` (route, point 2 à 0,0 nd).

### 3a. 0 au dernier point, fin « Garder cap et vitesse » (navire `_1`)
- Fait : 3 points, vitesse 0 au dernier (rang 2), fin par défaut.
- Attendu : arrêt au point, « arrêté ».
- Obtenu : `u` = 0,00 à n 99 312,6, e 142 084,2 (le dernier point), `{"phase":"arret","point":2}`, ligne « … · arrêté · En route · 3 points,
  garder cap et vitesse » ; stable jusqu'à h = 2 801 s. Conforme (même troncature de la ligne qu'en 2).
- Preuve : `T3_liste_arrete_navire1_dernier_point.png`, `poste_t2.log` (`SUIVI`, `LIGNE1`).

### 3b. 4 nd au dernier point, route à 8 nd (navire `_2`)
- Fait : 3 points, « Vitesse ensuite 4 » au dernier (rang 2), fin par défaut.
- Attendu : il passe le point et continue à 4 nd, cap tenu.
- Obtenu : à h = 1 009 s, e = 142 912 (au-delà du dernier point, e 142 084), `u` = 2,06 m/s (4,0 nd), cap 86,5° (celui de la route, inchangé),
  phase `fin`, point 2 ; puis jusqu'à e = 145 189 à 4 nd, cap constant, où il s'est **échoué** (`statut=echoue`, marques `BBB`, « FIGÉ :
  echouage » sur la carte : fond de la zone d'essai, sans rapport avec la route). Conforme pour la vitesse et le cap.
- Preuve : `poste_t2.log` (`SUIVI`, `SRV` final), `T3_navire2_4nd_dernier_point.png`.

## PID (tous arrêtés par PID, ports 47974/47975 libres à la fin ; vérifié par `netstat` et `tasklist`)
- Essai 1, derniers passages : a1 serveur 27024 (lanceur du `.venv`), console 4104, Godot 23296 ; a2 serveur 9356, console 13408, Godot 25016 ;
  b (1er essai, proxy sans propagation) serveur 7556, console 23568, Godot 14608, B console 26612, Godot 392 ; b1 serveur 26808, console 26696,
  Godot 7100, B console 15380, Godot 23136 ; b3 serveur 24428, console 24156, Godot 5948, B console 27752, Godot 23164.
- Essais 2 et 3 : serveur 26664, poste (lanceur) 22396.
- Passages abandonnés avant ceux-là, processus tués par PID : serveur 26012 (option de ligne de commande fausse, sorti seul) ; serveur 6504, console 27912,
  Godot 27704 (délai de lecture de mon client) ; serveur 8260, console 3808, Godot 6504 (même PID de nouveau), pilote 4084 et 7960,
  serveur 22944 (blocage à la fermeture de mon client, corrigé dans mes scripts) ; serveur 11688 et 24236 (port 47975 encore tenu) ; serveur
  13124, console 24808, Godot 11328 (mauvais ordre `basculer`/`lancer`).
- Godot restants dans la liste des tâches non lancés par moi : 28608, 11304, 23516, 9952.

## Non vérifié
- Reconnexion réelle (câble, Wi-Fi, tablette Android) : la coupure est simulée par un proxy local ; le cas du PC figé l'est par suspension du processus.
- Même processus avec une coupure de moins de 1,5 s après un abonnement UDP reçu : couvert par 1b seulement ; la durée exacte pour franchir les
  1,5 s n'est pas mesurée.
- Reprise pendant une vraie conduite (levier, commandes de groupe) : non éprouvée ; la fenêtre n'envoyait pas d'ordres.
- Décélération 8 → 4 nd avant le dernier point (3b) : non échantillonnée (le suivi a commencé après le passage) ; l'état avant et après est relevé.
- Liste du trafic au-delà de 1920 px de large ; navires de zones autres que `essai` ; trafic « boucler », « mouiller » ou « stopper » avec 0 au dernier point.
- Rejeu de la session journalisée (non demandé).
- Le placement du navire et des points passe par les fonctions du panneau, non par un clic sur la carte.
- Le client Python joue le poste instructeur dans l'essai 1 (pas de lecture de l'écran du configurateur Godot).

## Références
Documents utilisés :
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\reprise_arret_essai.md` ; `.claude\taches\journal\reprise_arret.md` ; `.claude\taches\journal\trafic_controle.md` ;
  `.claude\taches\journal\cabine_slash2_point_n_etude.md` ;
- `chantiers\reprise_arret\pytheas\serveur\reseau.py` (`_ecran`, `DELAI_REPRISE`), `pytheas\serveur\cabines.py`, `tests\serveur\conftest.py`, `tests\serveur\test_reprise_ecran.py` ;
- `chantiers\reprise_arret_phileas\reseau\client_pytheas.gd` (`_perte`, `annoncer_ecran`, `derniere_affectation`), `poste\poste.gd`, `poste\ecran_configuration.gd`,
  `poste\arguments.gd`, `instructeur\pnj\panneau_pnj.gd`, `editeur_route.gd`, `route_pnj.gd`.

Documents utiles :
- `docs\00_cadre.md` (§ 4.8) ; `docs\50_postes.md` (§ 10.2, § 11) ; `pytheas\commun\PROTOCOLE_RESEAU.md` (`ecran.reprise`, `etat.navires[].route`).

## Contre-essai (27/11/2026) : Phileas à 2779411 (première reconnexion après `DELAI_RECONNEXION`)
Même méthode (proxy, client Python instructeur, `<tmp>\phase_a.py`), `--import` lancé avec `APPDATA` et `LOCALAPPDATA` au scratchpad ; `git status` vide.
- **Même fenêtre, reconnexion immédiate après session établie 82 s** (cas 1b, `res_c2.txt`) : RST à t = 82,18 s, nouvelle connexion à t = 84,20 s
  (≈ 2,0 s). Obtenu : `('PC-ESSAI#0@1920x1080', numéro 1.0, place 'conning', présent, f3)`, aucun « /2 » ; fenêtre « écran 1 : simulation, conning »,
  « navire joué propre » ; serveur « écran « PC-ESSAI#0@1920x1080 » repris par session 3 (phileas) (fenêtre reconnectée), ancienne session coupée ».
  **Conforme** : le défaut 1b est corrigé.
- **Non-régression, câble débranché 1 s** (cas 1a, `res_c1.txt`) : mêmes résultats (identifiant d'avant, numéro 1, place, simulation, journal « repris … coupée »). **Conforme.**
- Captures : aucune (fenêtres de cabine hors écran, preuves par journaux).
- PID : a2 serveur 26548, console 21668, Godot 25172 ; a1 serveur 23744, console 7688, Godot 22616 ; tous arrêtés, ports 47974/47975 libres.
