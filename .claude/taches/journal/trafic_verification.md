<!-- ETDEL © 2026 — compte rendu : trafic, vérification d'ensemble (relevé, aucune correction) -->
# Trafic : vérification d'ensemble (17/11/2026)

Relevé seulement : aucun fichier suivi par git modifié, aucun commit. Serveur et poste lancés depuis `main`
(`Pytheas` 0.27.0 avec son `.venv`, `Phileas`), hors écran, par scripts pilotes (`--script`) qui appellent les vraies
fonctions de la page (et, pour les gestes, des clics et des touches injectés dans la fenêtre). `<tmp>` = scratchpad
`trafic` : pilotes, journaux (`inst*.log`, `serveur_*.log`), `--enregistrements`, clés, `APPDATA`/`LOCALAPPDATA`.
Captures : `captures\trafic\`. Zones : `essai` (préparation, routes, exercice), `port_2000` (navires à quai).

## Défauts (par gravité pour un exercice)
1. **Vitesse tapée sans Entrée ignorée** (cas d'ETDEL). Fait : « 0 » tapé dans « Vitesse », clic sur « Placer sur la
   carte », clic sur la carte. Attendu : navire à 0 nd. Obtenu : navire créé à 10 nd, le champ affiche toujours « 0 »
   (`inst1c.log` : « texte='0' valeur=10.00 », « ferry_eflexer_2 créé à 10.00 nd » ; capture
   `10_vitesse_0_tapee_sans_entree`). Avec Entrée : 0 nd, correct. Cause : la SpinBox de Godot n'applique son texte qu'à
   Entrée ou à la perte du focus ; boutons, liste et carte ne prennent pas le focus (`panneau_pnj.gd` l. 125, 661 ;
   `poste/carte_2d.gd` l. 252), le champ le garde ; `ajouter_au_point` lit `_vitesse.value` (`panneau_pnj.gd` l. 418).
   Même mécanisme, par lecture du code (non éprouvé), pour tous les champs numériques de la page (cap, cap du navire
   choisi, vitesse au départ, vitesse ensuite, attente). Piste : appliquer la saisie avant l'envoi.
2. **Changer la vitesse d'un navire de trafic sans route est impossible depuis sa page, et le geste tenté est accepté
   sans effet.** Fait : navire choisi, « Vitesse au départ » = 0, « Appliquer ». Obtenu : message `route` null (« sans
   route ») envoyé, accusé, vitesse inchangée, champ revenu à 10, aucun message. Préparation : kvlcc2_1 reste à 5 nd
   (`inst1.log`, capture `05_k1_vitesse0_sans_point`). En cours : ferry_eflexer_2 garde 10 nd (`inst2.log`, h = 594 à
   645 s). Le champ montre la vitesse de route ou 10 nd par défaut, jamais celle du navire. Cause :
   `editeur_route.gd` l. 422 (affichage), l. 247-250 et 306-311 + `route_pnj.gd` l. 76-78 (route sans point → null) ;
   aucun champ vitesse pour le navire choisi (`panneau_pnj.gd` l. 17-19, `_afficher_choisi`) ; `_changer_navire`
   ignore le trafic (`instructeur.gd` l. 1388-1394). Seule issue en cours : page Général, « Déplacer un navire »,
   0 nd, « Appliquer sur place » (u = 0 obtenu, `inst2.log` h = 744 s) ; en préparation : retirer et recréer.
3. **Une route refusable rend le navire invalide en préparation, puis il disparaît en silence.** Fait : point de
   route hors de la zone, « Appliquer ». Attendu (§ 10.2) : refus, motif sous l'éditeur. Obtenu : accusé, pas de
   motif sous l'éditeur, navire en rouge (motif en infobulle seulement) ; absent du scénario enregistré
   (`avec_invalide.toml` sans ferry_eflexer_5) et de l'exercice lancé (« ferry_5 au monde : absent »), infobulle de
   Lancer muette (`inst4.log` ; captures `08_c1_route_hors_zone`, `41_navire_invalide_route`). En cours, la même route
   est refusée (`salle.py` l. 1040-1041). Cause : `reseau.py` l. 1780-1784 (route de préparation passée par
   `lire_preparation` sans le contrôle de refus fait pour l'ajout, l. 1785-1793) ; `salle.py` l. 378-386 (erreur de
   route → motif), l. 449, 619, 781 (seuls les valides sont écrits et construits).

## Gênes d'emploi
4. **Clic simple sur la carte, page Trafic : le navire de trafic choisi est déplacé.** En cours : ferry_eflexer_5 à
   12 nd posé au point cliqué, cap 131°, 0 nd (valeurs du panneau « Déplacer » de la page Général, invisible), puis il
   reprend sa route (`inst4.log`, capture `40_clic_simple_page_trafic_en_cours`). En préparation : ferry_eflexer_2
   déplacé de (89000, 143000) à (88600, 143300). Aucune aide sur la page Trafic. Cause : `instructeur.gd` l. 528
   (`clic_carte` → `placer_navire`), l. 1300-1312 ; `editeur_route.gd` l. 503-505 laisse passer un clic hors point
   sans Tracer.
5. **« Placer » et « Tracer » armés ensemble.** Placement armé (après un refus, comme le veut le § 10.2), autre
   navire choisi, « Tracer » : le premier clic dans l'eau ajoute un navire (ferry_eflexer_4) au lieu d'un point
   (`inst1b.log` ; captures `11_tracer_avec_placement_arme`, `12_clic_trace_apres_refus`). Le motif de l'ajout refusé
   reste affiché pendant l'édition de route (capture 08). Cause : `panneau_pnj.gd` l. 457-463 (placement d'abord),
   l. 320-321 (Placer désarme Tracer, l'inverse non : `editeur_route.gd` l. 293-296).
6. **Navire à quai à 0 nd : possible mais difficile.** Port 2000, porte-conteneurs de 168 m, Quai des Amériques, 3 m
   du quai, cap 264° : préparation, enregistrement, rechargement, lancement, 10 min à ×20 : immobile, jamais figé
   (`inst3.log` ; captures 31 à 33). Quai de l'Atlantique (234,47°) : à 0,5 m avec cap 234° → refusé « contact au
   départ (ouvrage : Quai de l'Atlantique) » ; à 1 m accepté. Cap au degré entier (`panneau_pnj.gd` l. 99, 143), tout
   contact refusé au départ (`exercice.py` l. 673-684), placement par le milieu au clic sans aide ; s'y ajoute le
   défaut 1 (0 non validé → 10 nd vers le quai). Contrôle de départ à chaque heure du 21/06/2026 : aucun échouage à
   quai (marée pendant l'exercice non éprouvée).
7. **Deux vitesses par navire, l'une invisible.** Vitesse de création (vitesse initiale) et vitesse de route ;
   ferry_eflexer_1 créé à 10 nd avec une route à 0 nd part à 10 nd, vire et parcourt ≈ 650 m avant l'arrêt
   (`inst2.log`, h = 0 à 185 s) ; aucune vitesse dans la liste du trafic (`texte_ligne`, `panneau_pnj.gd` l. 522-542).
   Cause : `exercice.py` l. 764, 847-853 (u initial = vitesse du navire).
8. **Virgule décimale refusée en silence** : « 2,5 » + Entrée → champ revenu à la valeur précédente, navire créé à
   0 nd ; « 2.5 » accepté ; affichage « 10.0 nd » au point (`inst1c.log`). SpinBox de Godot sans lecture française
   (`panneau_pnj.gd` l. 666-672, `editeur_route.gd` l. 561-567).
9. **Liste du trafic** : 88 px, quatre lignes visibles, lignes coupées, navire choisi hors de vue, ligne rouge choisie
   illisible sur la surbrillance (captures 08, 41 ; `panneau_pnj.gd` l. 124).
10. **Arrêt par « Vitesse ensuite 0 »** : accepté et tenu, mais la phase reste « vers le point 3 » indéfiniment
    (kvlcc2_1, `inst2.log` dès h = 797 s ; ferry_eflexer_1 « vers le point 1 »).
11. « Placer sur la carte » se désarme à chaque ajout réussi : un clic sur le bouton par navire
    (`panneau_pnj.gd` l. 177-180).

## Questions pour ETDEL
12. **Navire à quai la nuit** : statut « En route », u = 0, feux de mât, de côté et de poupe allumés (`inst5.log`).
    Aucun statut « à quai » ; statut non modifiable en cours sans route (question 15 du document 50). Voulu ?
13. **Mouvements illustratifs à quai** : vent 30 nd, porte-conteneurs à quai dans Port 2000 : tangage jusqu'à 0,44°,
    gîte ±0,03° (`inst3.log`) : mer du large sans abri (§ 9.1 ; `cinematique.py` en-tête). À quai, en voulez-vous ?
    (petit navire par vent fort : non éprouvé.)
14. **Enregistrer pendant l'exercice** enregistre la préparation de départ (navire ajouté en direct absent, navire
    retiré en direct présent, routes en direct perdues) ; « Arrêter » perd aussi ces changements (`inst4.log`). Conforme
    au § 10.1, mais rien ne le dit à l'écran : garder, l'écrire, ou enregistrer la situation en cours ?
15. Placement des navires à quai : tolérance au contact, cap au dixième, aide d'accostage ? (gêne 6)

## Constat sans cause
16. Une fois, le poste s'est fermé seul (code 1, aucun message) en passant à la page Trafic et en choisissant un
    navire, exercice en cours sur port_2000 ; serveur : « session 2 fermée : connexion perdue (ConnectionResetError) »
    à 01:23:33 (`serveur_p2000.log`). Refait à l'identique : pas de plantage. Non reproduit.

## Conformes à l'essai
Ajout refusé (contact, à terre, hors zone, pêche sans feux de pêche) : mode armé gardé, motif durable ; Échap
désarme ; Tracer, poser, glisser, Suppr, Échap ; vitesses de route et de point à 0 admises ; fins stopper, boucler,
disparaître ; Lancer (temps figé), Déclencher, pause, ×20 ; navire à 0 nd immobile (préparation et ajout en direct) ;
route en direct suivie, arrêt au dernier point ; livrée et retrait en direct ; échouage, abordage (navire en route sur
un navire arrêté), contact de quai : figés, statut et marques (BBB, BB) ; Libérer ; enregistrement et rechargement :
cap, vitesse, statut, livrée et routes reviennent.

## Non éprouvé
AIS et feux vus d'une cabine ; départ à une heure, giration rayon ou barre, statut au passage ; route refusée en
direct (lecture du code seulement) ; appui sur défense ; marée pendant un exercice à quai ; zone `le_havre` ; vrai
pointeur (événements injectés) ; silhouette au curseur. L'abordage frontal voulu (ferry_eflexer_6 et 7) n'a pas eu
lieu : caps vrais 090/270 sur la même ligne grille, routes divergentes de la convergence (≈ 3,5° sur la zone essai) :
erreur de l'essai, pas du simulateur.

## PID
Serveurs (`python -m pytheas.serveur --preparation`, `--enregistrements <tmp>\enreg`) : 1908 (essai, ports 47930/31 ;
enfants 7668, 13308) et 20952 (port_2000, ports 47932/33 ; enfants 4200, 19872), arrêtés par `taskkill /PID … /T /F`,
absents ensuite, ports libres. Postes (Godot 4.7.2 console, `--position -6000,-6000 --audio-driver Dummy`), fermés
seuls : 25184, 25876 (erreur de mon pilote), 17440, 12456, 9768, 23980, 26412 (fermeture inexpliquée, constat 16),
5160. `Pytheas\enregistrements` intact ; `git status` de Pytheas et Phileas vide.
Incident hors périmètre : une commande `python` lancée sous PowerShell a appelé le gestionnaire Python de Windows,
qui s'est mis à jour et a installé ou mis à jour Python 3.15.2 (site-packages préservés selon son message). Rien
d'autre n'a été touché.

## Références
Documents utilisés : `docs/00_cadre.md`, `docs/90_organisation.md`, `docs/50_postes.md` (§ 9, § 10.1, § 10.2, À
faire 0.31.0, questions 15 et 19) ; `.claude/taches/trafic_verification.md` ; journaux
`configurateur_radar_ecdis.md`, `exercice_sans_cabine_phileas.md` ; `Phileas/instructeur/instructeur.gd`,
`instructeur/pnj/` ; `Pytheas/pytheas/serveur/salle.py`, `reseau.py`, `scenario/exercice.py`,
`trafic/cinematique.py`.
Documents utiles : `docs/recherches/j10_pnj.md` ; `pytheas/commun/PROTOCOLE_RESEAU.md` (messages pnj, route,
deplacer).
