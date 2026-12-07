<!-- ETDEL © 2026 — compte rendu : trafic et poste instructeur, liste de contrôle jouée en essai réel (relevé, aucune correction) -->
# Trafic : contrôle en essai réel (27/11/2026)

Relevé seulement : aucun fichier suivi par git modifié (`git status` vide dans les deux copies), aucun commit. Code essayé : `main` par
les copies `chantiers\defauts_instructeur` (serveur, HEAD 176a7cc, `pytheas.__file__` vérifié dans la copie) et
`chantiers\defauts_instructeur_phileas` (poste, HEAD 3f30e98), version 0.27.0. Serveur : `.venv\Scripts\python.exe -m pytheas.serveur`,
ports 47970/47971 seuls, `--enregistrements`, `APPDATA`, `LOCALAPPDATA` dans le scratchpad. Poste : Godot 4.7.2 console, fenêtre hors écran
(`--position -6000,-6000 --audio-driver Dummy`), un Godot à la fois (les huit autres processus Godot de la machine sont ceux d'autres sessions).

**Méthode.** Un pilote `--script` (SceneTree) instancie la vraie scène (`instructeur.tscn`, ou `poste.tscn` pour la cabine) et exécute des
scripts déposés un à un. Les gestes sont des événements souris et clavier injectés dans la fenêtre (clic sur les contrôles aux coordonnées
réelles, molette, glissé, frappe au clavier de chaque caractère, Ctrl+A) ; quelques actions passent par la vraie fonction du panneau
(`choisir`, `ajouter_au_point`, `_choisir_acceleration`, choix d'une liste déroulante par `select` + signal). Rien n'a été modifié dans le code.
`<tmp>` = `C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad` ; journaux Godot :
`<tmp>\log\poste_*.log` et `.err` ; serveur : `<tmp>\log\serveur_*.log` ; sessions du serveur : `<tmp>\enreg\sessions\` ; pilote :
`<tmp>\pilote.gd` ; scripts : `<tmp>\*.gd`. Captures : `D:\CLAUDE_CODE\_SIMU\captures\trafic\controle_27_11\` (59 fichiers).
Zones : `essai` (A, B, C, E), `port_2000`, `le_havre`, `manche` (D, B10) ; cabine sur `essai` (F).

## Défauts par gravité

### Grave
1. **Un navire posé à quai ne peut pas appareiller : il s'échoue à 6 à 27 m.**
   Fait : navire à quai (statut `a_quai`, immobile, écart ≈ 0 au quai), route d'un point dans le bassin, « Appliquer ».
   Attendu (§ 9.3) : il part, le statut passe à « route ». Obtenu, quatre essais sur trois zones :
   - Port 2000, porte-conteneurs, Quai Joannes Couvert, route sans heure de départ : après 27 m, `statut=echoue`, marques `BBB`, u = 0
     (`poste_b.log`, « QUAI … h=1637 … statut=echoue », capture `D3_apres_appareillage`).
   - Le Havre, E-Flexer (tirant d'eau 6,4 m), quai 41 : route sans heure de départ (h=1169), puis route avec « Départ à 00:08:00 » déjà
     passé (h=560), puis route avec « Départ à 00:02:00 » dans le futur (h=197) : à chaque fois `u` monte (0,43 m/s, statut `route`) puis
     `echoue` à 6 m du point de départ, cap 83,1° (`poste_d.log`, captures `D5_lehavre_appareillage`, `D5_lehavre_appareillage_depart`).
   Cause (journal serveur, `<tmp>\enreg\sessions\2026-11-27_100354_ctrl_lehavre\anomalies.jsonl`) : événement `figeage`, cause `echouage`,
   objet « fond de 0.0 m » : la coque touche une cellule de fond à 0,0 m le long du quai. Lecture du code : `pytheas/serveur/contacts.py`
   l. 195-196 n'exempte du figeage que la cause « ouvrage » pour un navire `discrets["quai"]` ; l'échouage (`_echouage`, l. 252-274,
   `h_min` des cellules sous la coque) reste actif dès que le navire bouge ; `scenario/exercice.py` l. 1159-1161 (`accoster`) mentionne
   déjà « la grille du fond déborde parfois le trait du quai ». Au repos, le navire est recollé à chaque pas (`salle.py` l. 881) : aucun
   figeage. Conséquence : « déplacement ensuite » d'un navire à quai (liste de contrôle D) impossible depuis le poste.
   Non éprouvé : départ en marche arrière, ou perpendiculaire au quai.

### Moyen
2. **Pendant l'exercice, un clic sur la carte (aucun mode armé) téléporte le navire choisi à 0 nd, sur la page Trafic aussi.**
   Fait : exercice en cours, ferry_eflexer_2 choisi (8 nd), trois clics sur la carte (Tracer non armé par erreur de mon pilote). Obtenu :
   trois fois « navire … déplacé (id 20, 21, 22) en n=…, cap 086°, 0,0 nd » ; le navire est posé au point cliqué et arrêté, puis reprend sa
   route (`poste_a.log`, commande 12). Attendu (liste A8) : un clic choisit, ne déplace pas. Conforme en préparation (point 8, plus bas) ;
   en cours c'est le § 10.2 (« déplace le navire choisi, cap et vitesse réglés, 0 nœud par défaut ») mais les valeurs viennent du panneau
   « Déplacer un navire » de la page Général, invisible sur la page Trafic : rien n'avertit. Cause : `instructeur.gd` l. 553
   (`carte.clic_carte.connect(placer_navire)`), l. 1354-1356 et 1452-1461 (`deplacer_navire` lit `_cap_deplacement`, `_vitesse_deplacement`
   remis à 0 par `_initialiser_deplacement`, l. 1472-1478). C'est le défaut 4 du 17/11 : non corrigé en cours d'exercice.
3. **« Vitesse ensuite 0 » : la phase affichée ne dit jamais « arrêté », et au dernier point elle ne fait rien.**
   a) Route de 3 points, « Vitesse ensuite 0 » au point 2 (exercice en cours, ×20) : le navire s'arrête au point 2 (u = 0, h=6563), le poste
   affiche « vers le point 3  ·  En route » à chaque relevé jusqu'à la fin (h=7165) : reproduit (point 9). Message reçu par le poste :
   `etat.navires[].route = {"phase": "route", "point": 2}` (champ `phase` = « route », champ `point` = 2, base 0, affiché 3 ; `statut` « route »
   publié) ; pas de champ « arrêté ». `route_pnj.gd` l. 212-217 (`texte_phase`) ; `cinematique.py` l. 306-307 (forme publiée).
   b) « Vitesse ensuite 0 » au **dernier** point avec la fin par défaut « Garder cap et vitesse » : le navire passe le point et garde 6 nd
   (u = 3,087 m/s à h=1673 à 3115, phase « fin de route · En route ») ; la route envoyée portait bien `vitesse: 0.0` au dernier point
   (`salle.routes`). Voulu par `cinematique.py` l. 74 et § 9.2 (la vitesse est celle du segment qui part du point) ; mais le champ est
   proposé au dernier point et accepté sans avertissement. Avec « Stopper » : arrêt au dernier point, phase « fin de route » (conforme).
4. **Échap ne désarme pas « Placer » tant qu'un champ numérique a le focus (cas normal : on vient de taper la vitesse).**
   Fait : « 5 » tapé dans « Vitesse », clic « Placer », Échap. Obtenu : premier Échap sans effet (`placement=true`), second Échap désarme
   (`poste_a.log`, commande 5, lignes « E1 »). Conséquence rencontrée : un clic sur la carte suivant le premier Échap ajoute un navire
   (ferry/porte-conteneurs ajouté deux fois par ce geste pendant mes essais). Cause probable, non vérifiée dans Godot : le champ en
   édition consomme Échap avant `panneau_pnj.gd` l. 482-485 (`_unhandled_key_input`) et `editeur_route.gd` l. 531-542. Sans champ au
   focus, Échap désarme dès la première pression (point 6).
5. **Liste du trafic : le navire choisi peut être hors de vue, la dernière ligne est coupée, le texte est tronqué à droite** (A7).
   13 navires : liste de 265 px (21 px par ligne), 12 lignes entières puis une ligne coupée ; navire choisi (le 13e, juste ajouté) : `scroll=0`,
   rectangle de la ligne y=256 à 277 pour une liste de 265 : hors de vue (capture `A7_liste_longue_dernier`). Hauteur de base conforme
   (8 lignes de 28 px, 224 px mini). Les lignes dépassent la largeur (342 px : « … — Ferry classe E-Flexer (estimé)  ·  En r… »), infobulle complète.
   Cause : `panneau_pnj.gd` l. 584-585 (`_liste.select(i)` sans `ensure_current_is_visible()`), l. 537-560 (`texte_ligne`).

### Gênes
6. **Deux vitesses par navire** : ferry créé à 3 nd avec une route à 4 nd part à 3 nd (u = 1,543 m/s à h=0) puis monte à la vitesse de route
   (`poste_a.log`, commande 8) ; rien dans la liste en exercice (`texte_ligne` l. 548 : pas de vitesse en cours).
7. **Navire avec route : champ « vitesse du navire » grisé** (`panneau_pnj.gd` l. 634) : pour l'arrêter il faut passer par la route (vitesse
   au départ, ou point) ou « Sans route » puis le champ.
8. **« Appliquer » d'une route sans point envoie « sans route »** en silence : vitesse tapée sans point (premier essai) → message
   « route … envoyée : sans route », vitesse du navire inchangée (`poste_a.log`, commande 10, avant ma correction de pilotage).
9. **À quai, un clic carte hors face refuse le déplacement** (« à quai : aucune face de quai à moins d'une largeur ») : conforme au § 9.3,
   mais le motif n'apparaît que dans la notification, pas sur la page.

## Résultats de la liste de contrôle

### A. Corrigé par `chantier/instructeur`, vu à l'écran
1. **Conforme.** « 0 » tapé dans « Vitesse » sans Entrée, « Placer sur la carte », clic carte : navire créé à 0,0 nd (`poste_a.log` : « ajouté … 0,0 nd »,
   `PREP … v_nd=0.0`), champ à « 0.0 » ; avant le clic le champ valait encore 10. Capture `A1_vitesse0_sans_entree`.
2. **Conforme.** Sans Entrée, puis clic sur un bouton ou une liste : cap du navire choisi (90 → préparation 090°), vitesse du navire choisi (3 → 3,0 nd),
   « Vitesse au départ » de la route (4 → 2,058 m/s), « Vitesse ensuite » au point (0 → `vitesse: 0.0`), « Attente » (2 → 120 s), cap de création
   (280 → navire posé à 280°). Captures `A2_cap_choisi`, `A2_vitesse_choisi`, `A2_route_champs`.
3. **Conforme.** « 2,5 » + Entrée → 2,5 nd ; « 1,5 » puis clic bouton → 1,5 nd.
4. **Conforme.** Préparation : navire sans route à 0 → u = 0 au serveur dès h=0 (`SRV … u=0.0`) ; en cours : 3 nd (u = 1,543, champ 3,0) puis 0 (u = 0,0 en
   4 s, champ « 0.0 », `poste_a.log` commande 9). Capture `A4_vitesse0_en_cours`.
5. **Conforme.** Point à 6 000 m hors de l'emprise (n = 112 062, e = 156 029) : refus « point tournant n° 2 hors de l'emprise de la zone », affiché sous
   l'éditeur (« Refusé : … », `ed._motif_refus.visible=true`), navire valide (`motif=''`), présent et simulé au lancement. Capture `A5_route_hors_zone`.
6. **Conforme** (sauf point 4 ci-dessus) : « Placer » désarme « Tracer » et inversement ; « Placer » reste armé après un ajout réussi
   (A1 : `placement=true` après l'accusé) ; Échap désarme (sans champ au focus).
7. **Partiel** : hauteur de liste conforme, ligne coupée et navire choisi hors de vue au-delà de 12 navires (défaut 5).
8. **Conforme en préparation** : clic simple sur un navire le choisit sans le déplacer ; glissé le déplace une fois (« placé en n=94226,0 e=129441,8 »).
   En cours : défaut 2. Capture `A8_glisse`.

### B. Mis de côté
9. **Reproduit** : défaut 3 a (message : `{"phase":"route","point":2}`).
10. **Non reproduit.** 40 allers-retours Général ↔ Trafic avec un navire choisi différent à chaque passage (exercice en cours ×20, trois navires) sur
    `port_2000` puis sur `manche` : aucun plantage, aucune ligne `ERROR`, poste vivant (`poste_b_fin.log`, `poste_e_fin.log`, `.err` vides d'erreur
    de Godot). Les seuls `ERROR` du journal viennent de mes pilotes (indice de liste hors bornes). Le plantage du 17/11 n'a eu lieu qu'une fois.

### C. Vitesse nulle (gestes comptés, un geste = un clic, une saisie ou une touche)
- **Création, préparation ou en direct** : saisie « 0 » dans « Vitesse » (2 : clic champ + frappe), « Placer sur la carte » (1), clic carte (1) = **4** ; marche
  (point 1). Piège : la valeur reste d'un ajout au suivant (voulu : navires de suite).
- **Navire choisi sans route, préparation** : clic sur la ligne (1), saisie (2), clic ailleurs (1) = **4** ; marche (point 4). **En cours** : idem, déplacé sur place.
- **Route, vitesse au départ à 0** : non éprouvée ici (la saisie sans Entrée est conforme, point 2). **Point, « Vitesse ensuite 0 »** : case (1) + saisie (2) + « Appliquer »
  (1) ; marche au milieu (arrêt tenu), **sans effet au dernier point** en fin par défaut (défaut 3 b), phase muette (défaut 3 a).
- **Trompent** : défauts 2 (un clic en cours arrête le navire), 6 (deux vitesses), 7 (champ grisé avec route), 3.
- **Échouent** : aucun geste n'a été refusé ; ceux de la page Général (« Déplacer un navire ») non rejoués.

### D. Navire « à quai » (porte-conteneurs 168 m sur Port 2000 ; E-Flexer sur Le Havre et Manche ; face du quai lue dans le moteur : `obstacles_zone`)
| Zone | Quai | Posé à | Position obtenue | Statut, écart, repos | Feux jour / nuit |
|---|---|---|---|---|---|
| port_2000 | Quai Joannes Couvert | n 470695,8 e 606047,1, cap 280 | n 470697,8 e 606047,4, cap 280,8 | `a_quai`, écart ≈ 0 (−0,1 m), immobile 762 s (×20) | 0 / 2048 (ponts seuls) |
| le_havre | quai 41 | n 471248,7 e 604548,7, cap 84 | n 471245,61 e 604549,05, cap 84,3 | `a_quai`, −0,1 m, immobile 761 s | 0 / 2048 |
| manche | Quai de l'Atlantique | n 470314,9 e 607816,1, cap 234 | n 470317,33 e 607814,32, cap 234,5 | `a_quai`, 0,0 m, immobile 732 s | 0 / 2048 |
- Écart au quai : ≤ 0,1 m (limite d'ETDEL : 5 m). Feux : « aucun feu de navigation, éclairage des ponts la nuit » (bit « ponts » seul, 2048) : conforme (§ 9.3).
- Porte-conteneurs (9,9 m) sur le quai 41 du Havre : refusé, motif clair « échoué au départ … 9,3 m d'eau pour un tirant d'eau de 9,9 m » : conforme.
- Enregistrement et rechargement : `a_quai`, position et cap de pose reviennent, relance à la même position (les trois zones, `ctrl_direct`, `ctrl_quai`, `ctrl_lehavre`, `ctrl_manche`).
- Marée : zone à marée fixe 0 m (`zone.maree`), états sans `maree` ; marée pendant l'exercice : non éprouvé.
- **Déplacement ensuite : défaut 1.**
Captures : `D1_*`, `D2_*`, `D3_*`, `D4_*`, `lehavre_*`, `manche_*`.

### E. Déroulé
Conformes (essai) : Lancer (temps figé, `declenche=false`, tous les navires présents), Déclencher (`declenche=true`), pause (heure figée 2 s, bouton « Reprendre »), ×5 puis ×20,
retrait d'un navire en direct (disparu de l'état et de la liste), ajout en direct (u = 5,144 m/s à 10 nd), route donnée en direct (suivie : 2 puis 3 points),
« Sans route » en direct, fins : **stopper** (arrêt au dernier point, phase « fin de route »), **boucler** (points 0 → 1 → 2 → 0), **disparaître** (retiré de l'état et de la liste
au dernier point), échouage d'un trafic sur le fond (essai : statut `echoue`, marques `BBB`, ligne rouge « FIGÉ : echouage »), enregistrement et rechargement (cap, vitesse, route
et navire retiré reviennent ; navire ajouté en direct absent, comme prévu au § 10.1). Captures `E1` à `E7`, `B9b_*`.

### F. Cabine (relevé seul ; ces fichiers ne sont pas à nous)
- Conning, marche avant (12 nd) : « ▲ 12.0 kn » sur SOG et STW, « ↑ 12.0 » en LONG ; marche arrière (1,5 nd, levier à −8 %) : « ▼ 1.5 kn », « ↓ 1.5 », COG 180° :
  les flèches sont conformes (`F1_conning_avant`, `F2_arriere_90s`).
- AIS (FA-170, allumé par son bouton) : la cible « CHALUTIER COTIER DE » (nom coupé à 20 caractères) à 0,62 M, relèvement 043,7° (`F4_fa170_allume`, `F4_fa170_disp`).
- Vue 3D de nuit (22:30Z, `--role vue3d --regard 40`) : points blancs visibles à droite, que je ne sais pas identifier à des feux du chalutier sans comparaison (`F5_vue3d_nuit_chalutier`).
- Poste `tout_en_un` : carte avec le chalutier étiqueté (« OUTIL D'ESSAI ») et ▼ sur les vitesses (`F3_tout_en_un_carte`).
- Constat : lancé juste après avoir tué la fenêtre conning du même navire, `tout_en_un` a vu « connexion fermée par le serveur ; nouvel essai toutes les 2 s » puis s'est établi (`poste_h.log`).

### G. Configurateur
Conforme : la liste des rôles d'une place (`ChoixRole`) compte quatre éléments (Vue 3D, Vue et conning, Onglets au choix, Conning complet) ; aucun contrôle, libellé ni liste du configurateur
ne contient « radar » ni « ecdis » (parcours de l'arbre, sans place posée). Capture `G_configurateur_cabines`. Non vérifié : l'élément indicatif Radar/ECDIS d'une place déjà radar ou ECDIS.

## Questions pour ETDEL
- Appareillage à quai (défaut 1) : le fond à 0,0 m le long du quai doit-il échouer un navire qui le quitte ? (le moteur écarte déjà 5 m au plus à l'accostage.)
- En cours d'exercice, un clic sur la carte déplace le navire choisi (§ 10.2) : garder, et l'écrire sur la page Trafic (cap et vitesse du déplacement visibles), ou ne déplacer que sur geste explicite ?
- « Vitesse ensuite » au dernier point d'une route qui se termine par « Garder cap et vitesse » : refuser le champ, ou arrêter le navire ?

## Non éprouvé
Libérer un navire figé (échoué à l'appareillage) ; route refusée en direct (hors zone) ; « Vitesse au départ » de la route à 0 ; page Général « Déplacer un navire » à 0 nd ;
marée pendant un exercice à quai ; petit navire par vent fort à quai ; vrai pointeur matériel (événements injectés) ; silhouette fantôme au curseur ; ajout d'un navire de pêche ;
Lancer avec un navire joué et une cabine réelle (essai fait en scénario) ; configurateur avec une place radar ou ECDIS ; plantage du 17/11 (non reproduit en 80 passages).

## PID
Serveurs (Python, parent = lanceur du `.venv`), tous arrêtés par `taskkill /PID <parent> /T /F`, ports 47970/47971 libres ensuite :
- 4864 → 28384 (zone essai) ; 23776 → 21244 (port_2000) ; 27084 → 25012 (le_havre, 1er essai) ; 15536 → 25260 (le_havre, ferry) ; 20352 → 23308 (manche) ;
  24676 → 8228 (scénario essai_radar_trafic) ; 23720 → 25492 (scénario astern).
Postes (cmd.exe → Godot console → Godot), tous arrêtés par PID de `cmd.exe` : 28416 (premier lancement, pilote avec `Start-Process`), 27500, 8920, 27792, 23048, 24872
(port_2000, puis réutilisé pour la cabine astern), 24620, 25604, 1720, 28560, 13372, 23548, 22988 ; les enfants (consoles et Godot) sont partis avec leurs arbres.
Aucun processus lancé par moi ne reste. Les huit Godot restants dans la liste des tâches (26416, 27540, 7880, 24376, 2764, 12064, 5704, 26616) ne sont pas à moi.
`Pytheas\enregistrements` intact (aucune session n'y a été écrite). `.godot` créé par l'import dans la copie Phileas (ignoré par git).

Incidents : deux commandes `python` nues par mégarde en début de session (`python -` à stdin vide, `python3 --version`, qui répond 3.15.0 : gestionnaire Python de Windows), sans effet constaté ;
un `taskkill /T` de mon premier poste a aussi arrêté deux processus enfants du même arbre (les miens).

## Références
Documents utilisés : `CLAUDE.md`, `docs/00_cadre.md`, `docs/50_postes.md` (§ 9, § 10.1, § 10.2, § 11, « À faire » 0.31.0), `.claude/taches/trafic_controle.md`,
`.claude/taches/journal/trafic_verification.md`, `Phileas/instructeur/instructeur.gd`, `instructeur/pnj/panneau_pnj.gd`, `editeur_route.gd`, `route_pnj.gd`, `prise_navire.gd`,
`poste/carte_2d.gd`, `poste/arguments.gd`, `reseau/protocole.gd`, `Pytheas/pytheas/serveur/trafic/cinematique.py`, `serveur/contacts.py`, `serveur/scenario/exercice.py`, `serveur/salle.py`.
Documents utiles : `docs/90_organisation.md`, `docs/30_monde.md` (couche de séance, marée), `pytheas/commun/PROTOCOLE_RESEAU.md` (messages pnj, route, deplacer).
