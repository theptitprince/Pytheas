<!-- ETDEL © 2026 — compte rendu : configurateur, radar et ECDIS hors de la liste des contenus -->
Copie de travail `chantiers/configurateur_phileas` (non committé).

## Fichiers
- `instructeur/configurateur/modele_cabine.gd` : `CHOIX` sans radar ni ECDIS ; nouvelle `CHOIX_FIXES`, `est_fixe()` ; `roles_depuis`, `choix_de` les gardent ; `roles_par_defaut` (radar/ecdis d'après l'application) ; `attribuer` (le rôle suit l'application dans les deux sens).
- `instructeur/configurateur/configurateur.gd` : liste = `CHOIX + CHOIX_FIXES`, radar et ECDIS en éléments désactivés (type indicatif) ; liste inactive pour une place radar/ECDIS (onglets déjà inactifs) ; `_roles_depuis_controles` sort sans rien écrire si le rang est hors `CHOIX` ; `select` d'après la liste complète.
- `outils/verifier_configurateur_roles.gd` (+ `.uid`) : essai court, rangé avec les `verifier_*.gd` du dépôt.

## Vérifications
- `--import` : premier lancement (création du cache) code 0xC0000005 en fin d'éditeur, sans erreur de script ; second lancement code 0, aucune ligne ERROR.
- Essai `godot --headless --path . --script res://outils/verifier_configurateur_roles.gd` : « 19 contrôles ; conforme », code 0.
- `configurateur.gd` chargé en headless : `can_instantiate` vrai.
- Non vérifié : le panneau à l'écran (aspect de la liste désactivée), poste instructeur réel.

## Défauts pris
- Type indicatif = liste de rôles désactivée affichant « Radar » / « ECDIS » (pas de nouveau libellé).
- Place radar/ECDIS recevant un écran d'une autre application : seul `roles` change (pose, orientation, bas gardés).
- Place sans rôle recevant un écran radar/ECDIS : prend ce rôle ; recevant un autre écran : inchangée.

## Douteux
- Une place radar/ECDIS devenant « vue 3D » par dépôt garde sa pose (peut être à plat) : `regler_roles` recentre dans ce cas, `attribuer` non.
- `regler_roles("radar", …)` appelé par code reste permis (sans effet de l'interface).

## Références
Utilisés : `.claude/taches/configurateur_radar_ecdis.md`, `docs/50_postes.md` (§ 11.11, 0.31.0). Utiles : `docs/00_cadre.md`, `docs/90_organisation.md`.

## Suite 1 : vue déposée sur une place radar/ECDIS à plat
`modele_cabine.gd` : nouvelle `devenir_vue(disposition, place)` (debout, face à l'œil, bord bas centré sur l'œil) ; appelée par `attribuer` (quand la place devient vue) et par `Configurateur.regler_roles` (qui ne les duplique plus). Essai court : 20 contrôles, conforme (cas « vue sur radar à plat » ajouté ; tolérance d'orientation 1e-6 : Vector2 en float32).

## Suite 2 : essai réel hors écran
- Serveur : `python -m pytheas.serveur --preparation --zone essai --port-tcp 47910 --port-udp 47911 --enregistrements <tmp>\enreg --cle-fichier <tmp>\cle.txt --sans-journaux --sans-nmea --duree 400` depuis `Pytheas` (main), PID 25100 arrêté par `taskkill /PID 25100 /T` (enfants 640, 3692). `APPDATA` et `LOCALAPPDATA` redirigés vers `<tmp>\appdata`. `<tmp>` = scratchpad `essai`. `Pytheas\enregistrements\cabines\etat.json` non touché.
- Fenêtres (Godot 4.7.2 console, `--path` copie de travail, `--position -6000,-6000 --audio-driver Dummy`, `--quitter-apres 100`) : `--configuration --application radar|ecdis|instruments --poste PC_<app>` (PID 1924, 18512, 11232) ; poste instructeur (PID 17908) lancé par un script pilote hors dépôt (`--script <tmp>\pilote.gd` : charge `instructeur.tscn`, appelle `choisir_onglet`, `attribuer_ecran`, `choisir_place`, `basculer("simulation")`, `_capturer`).
- Captures dans `captures\configurateur\` :
  - `1_ecrans_non_attribues.png` : onglet Cabines, trois écrans non attribués (PC_radar, PC_ecdis, PC_instruments), numérotés 1 à 3 ; la ligne d'écran est coupée avant le mot de l'application (« fenêtre 1600×9… »), l'application n'y est pas lisible ; elle l'est une fois l'écran attribué (« … radar », « … ecdis », « … instru… »).
  - `2_place_1_radar.png`, `2_place_2_ecdis.png` : place radar / ECDIS choisie, liste « Rôle » grisée affichant « Radar » / « ECDIS », cases d'onglets grisées, le reste réglable.
  - `2_place_0_conning.png` : place d'instruments, liste active.
  - `3_liste_deroulee_place_instruments.png` : liste déroulée ; « ECDIS » et « Radar » présents mais grisés (non choisissables) ; Vue 3D, Vue et conning, Onglets au choix, Conning complet actifs.
  - `4_simulation.png` : après bascule en simulation, lignes d'écrans « simulation ».
- Lu dans la scène (journal du pilote) : place radar `liste désactivée=true choisi=Radar`, place ECDIS `true / ECDIS`, items `[Vue 3D, Vue et conning, Onglets au choix, Conning complet, ECDIS (désactivé), Radar (désactivé)]`, cases d'onglets actives 0.
- Serveur : trois dispositions acceptées (1, 2 puis 3 places), « 3 écran(s) en mode simulation », aucun refus ni Traceback ; aucun « SCRIPT ERROR » dans les sorties des quatre fenêtres ni du serveur.
- Fenêtres : radar « simulation, radar (Cabine 1, radar) », ECDIS « simulation, ecdis (Cabine 1, ecdis) », instruments « simulation, conning (Cabine 1, conning complet) ».
- Non montré : le contenu réel de la fenêtre radar (pas de capture de ses fenêtres, pas de navire en préparation) ; une liste déroulée n'est capturée que parce que le popup est intégré au viewport.

## Suite 3 : liste sans radar ni ECDIS pour une place ordinaire ; application en tête de la ligne d'écran
- `configurateur.gd` : la liste « Rôle » est construite avec `CHOIX` seul (4 éléments) ; `_rafraichir_place` (l. ~1221-1226) ramène `item_count` à 4 puis, pour une place radar/ECDIS seulement, ajoute son élément et le sélectionne (liste inactive) ; `_roles_depuis_controles` sort si le rang ≥ 4.
- `modele_cabine.gd` : `LIBELLES_APPLICATIONS` (l. 66) ; `texte_ecran` (l. ~333) commence par l'application (« Radar », « ECDIS », « Vue », « Instruments », « Phileas » si vide) puis « écran N · L×H · fenêtre … · pouces · libre » ; l'ancienne fin de ligne (application en minuscules) est retirée. Usages vérifiés : ligne d'un écran attribué (l. 1115), ligne d'un écran libre (l. 1158), panneau de la place (l. 1218) : même texte, même ordre ailleurs, rien d'autre ne le lit.
- Essai court : 23 contrôles, conforme (3 contrôles du texte d'écran ajoutés). Import : aucune erreur.
- Essai réel refait (même méthode ; serveur PID 26400 arrêté par taskkill /T, enfants 18736, 25528 ; fenêtres 25916 radar, 17156 ecdis, 24840 instruments, 15692 instructeur, fermées par --quitter-apres) : anciennes captures mises à la Corbeille, six nouvelles dans `captures\configurateur\` ; items lus : place d'instruments [Vue 3D, Vue et conning, Onglets au choix, Conning complet] ; place radar [4 + Radar], liste inactive ; place ECDIS [4 + ECDIS], liste inactive ; fenêtres en « simulation, radar / ecdis / conning » ; serveur : dispositions de 1, 2, 3 places acceptées, « 3 écran(s) en mode simulation » ; aucun SCRIPT ERROR, refus ni Traceback.
- Douteux : la ligne d'un écran dans le panneau de gauche reste tronquée à droite (« fenêtre 1600×9… », « · f ») ; l'application est maintenant lisible mais la taille de fenêtre est coupée.
