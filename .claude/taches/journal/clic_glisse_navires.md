<!-- ETDEL © 2026 — compte rendu : clic qui choisit un navire, glissé qui le déplace (préparation) -->
# Clic et glissé sur les navires de la carte (préparation)

Copie `chantiers\instructeur_phileas`, rien committé.

## Fichiers
- `instructeur/prise_navire.gd` (nouveau, couche de la carte) : prise sous le pointeur (segment de coque Lpp, tolérance max(12 px, 0,08 Lpp à l'échelle, ESTIME rapport L/B), le plus proche), seuil 4 px, silhouette fantôme au glissé, envoi au relâchement seul.
- `instructeur/instructeur.gd` : const `PriseNavire` (l. 125) ; couche et chaîne d'intercepteur (l. 337-350, la prise en dernier) ; `placer_navire` réduit au chemin exercice (≈ l. 1330) ; `_prise_active`, `_navires_prenables`, `_choisir_depuis_carte`, `_deposer_navire` (juste dessous) ; deux textes d'aide (l. 669, 1960).
- `outils/verifier_prise_navire.gd` : essai court (19 vérifications).

## Gestes de la carte
- Clic simple hors navire en préparation : plaçait le navire choisi (`clic_carte` → `placer_navire`) ; ne déplace plus rien.
- Clic sur un navire : choisit (nouveau) et affiche sa page (Général si joué, Trafic et routes sinon ; Environnement laissée).
- Glissé sur un navire : nouveau ; part au relâchement via `envoyer_preparation` (mêmes validations serveur).
- Panoramique (glissé de l'eau, droit, milieu), molette, pincement : inchangés, vérifié par l'essai (appui dans l'eau non pris).
- Placement PNJ, traçage, dessin de zone, glissé de point de route, glissé de sommet de zone : inchangés (passent avant la prise ; `_prise_active` les exclut aussi).
- Exercice en cours : `placer_navire` garde son chemin `deplacer_navire`, panneau inchangé ; la prise est inactive.
- Seul appelant de `placer_navire` : le signal `clic_carte` (instructeur.gd l. 525).

## Vérifications
- `godot --headless --import` : 0 erreur. `verifier_prise_navire.gd` : 19 ok, sortie 0. `verifier_cabines_instructeur.gd` : sortie 0 (instructeur.gd se charge).

## Défauts pris / douteux
- Le navire publié ne bouge qu'au relâchement ; pendant le glissé, silhouette fantôme (Carte2D hors périmètre).
- Longueur inconnue (navire non encore publié) : rayon minimal seul. Cap de la préparation pris comme cap grille (écart de convergence négligeable pour la prise).
- Environnement : un clic de navire n'y change pas de page. Non vérifié en réel hors écran (carte vraie, souris réelle, chaîne avec l'éditeur de route et le panneau Environnement).

## Références
`docs/50_postes.md` § 10.2, « À faire » 0.31.0 ; journal `trafic_verification.md` (constats 4, 5).

## Essai réel hors écran (17/11/2026)
Serveur de `chantiers\instructeur` (`.venv\Scripts\python.exe -m pytheas.serveur --preparation --zone essai --port-tcp 47945 --port-udp 47946 --enregistrements <tmp>\enreg --sans-journaux --sans-nmea --duree 900`, lancé en arrière-plan par une commande ; PID 22512, enfant du lanceur 9624), poste de `chantiers\instructeur_phileas` en `--script` (pilote hors dépôt, vrais événements `root.push_input`), `--position -6000,-6000 --audio-driver Dummy --quitter-apres 240`, `APPDATA`/`LOCALAPPDATA` redirigés. Serveur arrêté par `taskkill /PID 22512 /T /F` : PID et port 47945 absents ensuite ; aucun Godot restant. Captures : `captures\clic_glisse\`.
Départ : joués _1 (n 94061,5), _2 (+600 m), trafic _3 (−600 m, 10 nd), même e.
1. Clic sur _2 : choisi = _2, page Général (`1_clic_second_joue.png`, cercle sur la carte ; navires minuscules à l'échelle de 2 M, labels superposés).
2. Page Général, clic sur le trafic : choisi _3, page 1 « Trafic et routes » (`2a_`) ; clic sur _1 : choisi _1, page 0 (`2b_`).
3. Glissé de _1, +500 m E : publié e 138028,6 → 138528,6 (+500,0), n, cap 0, vitesse 0 inchangés ; un seul message (« préparation envoyée id 5 ») entre le début et la fin. `3a_` (pendant) : la silhouette ambre est trop petite à cette échelle pour être lue sur la capture (500 m = 16 px) : le suivi du pointeur n'est pas démontré visuellement ; `3b_` après.
4. Glissé du trafic : un seul message (id 6) ; vitesse 5,144 m/s et cap inchangés ; **e +607,4 m au lieu de +500** : le clic bascule la page Général → Trafic, le panneau change de largeur (carte 951 → 944 px), la carte se recentre et le plan sous le pointeur se décale (~7 px ≈ 107 m à cette échelle). Même effet à l'étape 6 (+107,5 m). Le navire est déposé là où est le pointeur sur la carte telle qu'elle est au relâchement ; pas de correction faite. À trancher : ne changer de page qu'au relâchement si glissé, ou accepter.
5. Clic dans l'eau : aucun navire ne bouge, choisi inchangé, aucun message. Glissé parti de l'eau : rien (centre de la carte identique) ; le panoramique de la carte est au bouton droit ou milieu, le bouton gauche seul émettait `clic_carte` : inchangé par rapport à `main`.
6. Glissé de _2 vers le trafic : déposé à 107 m de lui (décalage ci-dessus), donc pas de contact, aucun refus : **recouvrement non montré**. Mon second essai propre (deux joués, `pilote2.gd`) n'a pas pu partir : lancement du serveur refusé par le système de permissions. Terre non atteinte (zone `essai`). Le refus « contact au départ » apparaît dans le journal via le point 7 (voir ci-dessous) : serveur « refusé : contact au départ (abordage) », affiché par le poste ; navire invalide gardé avec son motif (`_motif_navire`), non construit.
7a. « Placer sur la carte » armé, clic sur _1 : un trafic _4 est ajouté (mode armé prioritaire), pas de choix de _1 ; le serveur refuse _4 (contact au départ avec _1), refus affiché, motif lu (`7a_`). 7b. « Tracer » armé, clic sur le trafic : point de route 0 → 1, choisi inchangé.
8. Exercice lancé (`deplacement_possible` vrai, `_prise_active` faux) : clic sur _1 → « _3 déplacé en n=94061,5 e=138528,5 » (le navire choisi va au point du clic : comportement de `main`), glissé de _2 → « _3 déplacé » au point du relâchement ; aucun message de préparation, rien de la prise.
Erreurs : aucune ligne SCRIPT ERROR ni Traceback ; seul refus du serveur : _4 au point 7a (attendu).
Non montré : silhouette lisible pendant le glissé, contact par recouvrement (point 6), terre.

## Correction : choix et page au relâchement, nouvel essai réel (17/11/2026)
Défaut du premier essai (point 4 : +607,4 m au lieu de +500, la page changeait à l'appui, le panneau changeait de largeur, la carte se recentrait en plein geste). Correction dans `instructeur/prise_navire.gd` : l'appel `choisi` quitte l'appui (ancienne l. 61) et passe au relâchement, après `fini` (l. 69-71) ; position lue par `ecran_vers_plan` avant tout changement de page ; en-tête (l. 5-8) mis à jour. `instructeur.gd` inchangé. Essai court (`outils/verifier_prise_navire.gd`) : le choix recentre la carte (décalage de 30 px), 22 « ok », sortie 0, dont « appui : rien ne change », « clic simple : choisi au relâchement », « position déposée indépendante du recentrage », « choisi après l'envoi » ; import : aucune erreur.
Essai réel : serveur PID 11920 (lanceur 7600), ports 47947/47948, dossier d'enregistrements neuf `enreg3`, deux commandes séparées ; arrêté par `taskkill /PID 11920 /T /F`, absent ensuite, ports libres, aucun Godot. Anciennes captures à la Corbeille. Carte zoomée ×6 (0,1955 px/m). Captures `captures\clic_glisse\` (0, 1, 2a, 2b, 3a, 3b, 4a, 4b, 6a_, 6).
- 1, 2 : clic sur _2 : choisi _2, page 0 ; clic sur le trafic : choisi, page 1 ; clic sur _1 : page 0.
- 3 : _1 +500,0 m E, un message (id 5). 4 depuis « Général » : trafic e 138028,6 → 138528,6, **+500,0**, n, cap et vitesse (5,144) inchangés, un seul message (id 6). Page « Trafic et routes » affichée après.
- 6 : _2 glissé exactement sur _1 : un message (id 7) ; serveur : « contact au départ (abordage : conteneurs_blandine_delmas_2) », en rouge dans la liste, motif en infobulle ; le navire **reste** à sa nouvelle place dans la préparation (n 94061,5 e 138528,6), invalide, non construit donc absent de la carte, aucun retour 5 s plus tard. La notification orange n'affiche pas le motif (visible faux à la lecture).
- Capture du glissé en cours (`4a_`) : le fantôme ambre se lit mais reste court (longueur minimale de 12 px de demi-longueur : la longueur du navire n'est pas retrouvée pour ces noms, la prise est donc au rayon minimal et non à la coque). À vérifier : `client.navires.navire(nom)` pour un navire de la préparation.
- Erreurs : aucune ligne SCRIPT ERROR ni Traceback ; seul refus du serveur : le contact du point 6, attendu.

## Quatre finitions (17/11/2026)
Fichiers : `instructeur/prise_navire.gd` (var `courant`, priorité au navire choisi dans `navire_sous`) ; `instructeur/instructeur.gd` (`prise.courant` ; `_navires_prenables` sans repli sur le modèle ; `_depot` et `_verifier_depot`, appelé dans `_sur_salle`, remis à zéro dans `_sur_erreur` ; `_pose_libre`, appelée par `ajouter_navire`).
1. Longueur : la carte la prend dans `Protocole.Navires` (`_navires.navire(nom).Lpp`), comme `_navires_prenables` : le chemin rendait déjà la longueur (lu : 168,0 m pour les trois navires). Le repli par le modèle (`description.nom == modele`, ne rendait jamais rien) est retiré. Le fantôme à la longueur de la coque : ~25 px sur 33 px, une moitié passe sous les étiquettes de la carte (couche sous le dessus) ; `9_glisse_en_cours_coque.png`.
2. Navire choisi d'abord (clé −10⁶ s'il est sous le pointeur). Réel : n3 posé à 200 m au nord de n1, clic à 105 m de n1 (n3 plus proche) : choisi n1 → reste n1 ; choisi n2 → même clic → n3. Une exécution sur trois a rendu n2 sans changement pour le témoin, sans explication (rejouée avec une attente d'une seconde après le clic : n3). `9_priorite_navire_choisi.png`.
3. Dépôt refusé : le dépôt mémorise la position d'avant ; à la salle publiée portant la position déposée (à 1 m), si le navire a un motif : retour à la position d'avant (second envoi), notification « « nom » : motif ; déplacement annulé ». Réel : _2 glissé sur _1 : ids 4 (dépôt) et 5 (retour), _2 revient à e 138364,6, motifs vides ensuite ; notification lue en entier ; sur la capture `9_depot_refuse_motif_notification.png` le motif est coupé à droite par le bord de la carte (texte long).
4. `_pose_libre` : centre décalé vers l'Est de L (Lpp d'un navire publié du même modèle, sinon 300 m, ESTIME) tant qu'à moins de 2 L d'un navire de la préparation, 21 essais puis le centre. Seul `ajouter_navire` passe par le centre de la carte ; le trafic s'ajoute à un clic de « Placer sur la carte » (point du clic) : non concerné. Réel : trois ajouts de suite sans rien déplacer : e 138028,6, 138364,6, 138700,6 (écarts 336 m = 2 × 168), n identique, tous valides, dessinés (`9_trois_navires_poses.png`). Le premier ajout du modèle n'a pas de longueur publiée : 300 m par défaut ; le suivant : 168.
Essais courts : `verifier_prise_navire.gd` 23 ok, `verifier_cabines_instructeur.gd` 12 ok (pose, dépôt refusé, dépôt accepté) ; import sans erreur.
Serveur : PID 11792 (lanceur 20024), ports 47949/47950, `enreg4` neuf ; arrêté par `taskkill /PID 11792 /T /F`, absent, ports libres, aucun Godot. Aucune ligne SCRIPT ERROR ni Traceback.
