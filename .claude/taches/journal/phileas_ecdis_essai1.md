<!-- ETDEL © 2026 — journal : Phileas ECDIS, corrections après le premier essai d'ETDEL -->
# Phileas ECDIS, premier essai d'ETDEL : corrections (rapport de l'agent interface)

- Chantier `chantiers/ecdis_phileas`, base a1088d2. Aucun commit, aucun téléchargement.
- Godot toujours lancé hors de l'écran ; aucun processus arrêté hormis ceux que j'ai lancés.

## Fichiers (tous dans `poste/ecdis/`)
- `ecran_ecdis.gd` : ERBL, `_input`, ordre des fenêtres, Docking, Pitch et Roll, champs réglés à la boule.
- `routes_ecdis.gd` : champs d'Edit Route ; colonnes de la Route Editor Table.
- `hud_ecdis.gd` : glisser des HUD.
- `alertes_ecdis.gd` : « Unlimited » dans Mute Settings.
- `theme_ecdis.gd` : variation `Releve`.
- Nouveaux :
  - `champ_boule_ecdis.gd` : champ numérique réglé à la boule ;
  - `souris_essai_ecdis.gd` : parcours rejoué par événements d'entrée simulés (clé `--ecdis-essai souris=…`).

## Méthode de vérification
- Chaque parcours passe par `Input.parse_input_event`, le même chemin que la souris réelle : clic, clic droit, glisser, touches, listes déroulantes.
- Serveur : chantier Pytheas `ecdis`, `essai_eflexer_petits_fonds.toml`. Phileas : `--role ecdis --navire propre`, fenêtre hors de l'écran.
- Import Godot : 0 erreur. Environ 40 lancements : 0 « SCRIPT ERROR ».
- Captures : `D:\CLAUDE_CODE\_SIMU\captures\ecdis\essai1\`, préfixées par le numéro du point.

## 1. ERBL
**Causes.**
- Rien n'était cassé dans la mécanique, mais l'ERBL ne marchait pas comme l'appareil :
  - ERBL 1 allumait d'un coup ligne et cercle ;
  - pas de fenêtre ERBL, pas de boutons EBL et VRM séparés ;
  - aucune prise sur la carte : tirer la ligne, le cercle ou l'intersection, la première méthode de UG 10-3 ;
  - Adjust EBL/VRM1 posait l'ERBL sans suivre la boule ;
  - les relevés « Off » ne réagissaient pas.
- Deux défauts réels :
  - **Main Menu ouvert d'un clic sur Show Menu** : le clic suivant hors du menu était avalé. Il le fermait sans rien faire, donc un premier clic sur ERBL 1 restait sans effet.
  - **Réglage d'un relevé** : il ne recevait les mouvements que lorsque le curseur survolait l'écran ECDIS lui-même. Au-dessus d'une fenêtre ou du Main Menu, il s'arrêtait.

**Corrections (UG 10-1 à 10-7).**
- **ERBL 1 et ERBL 2 de la Lower Toolbar** : chacun ouvre sa fenêtre, au-dessus du bouton. ERBL 2 s'empile sur ERBL 1, comme sur la figure UG 10-2.
- **Contenu de chaque fenêtre** :
  - EBLn et VRMn s'allument séparément ;
  - relevés en creux : relèvement avec sa réciproque entre parenthèses, distance, « Off » quand c'est éteint ;
  - bouton T/R.
- **Dessin** :
  - EBL allumé et VRM éteint : petit trait sur la ligne à la distance du VRM ;
  - VRM allumé : cercle.
- **Relevé** : clic, il passe en vert ; la boule à gauche ou à droite règle (molette aussi) ; clic gauche pour accepter, clic droit pour annuler. Vaut aussi pour la durée du T Vector.
- **Sur la carte** : survol de la ligne, du cercle ou de l'intersection (curseur changé), puis glisser jusqu'au relâchement.
- **Adjust EBL/VRM1** : EBL 1 et VRM 1 allumés au point, ils suivent la boule jusqu'au clic ; un clic droit rend l'état d'avant.
- **Clic avec le menu ouvert** : il ferme le menu et agit.
- **Souris** : tout passe d'abord par `_input`. Le réglage tient quoi que survole le curseur.

**Vérification.**
- Relevé : 095,0 → 111,0°, accepté.
- Ligne tirée : 095 → 042°. Cercle tiré : 2,50 → 1,72 NM.
- Adjust EBL/VRM1 suivi puis accepté : 296,2° et 1,78 NM.
- ERBL 2 en R : la ligne reste en place, relevé 355,0° R.
- T Vector réglé puis accepté.
- Captures `1_erbl_*`.

**Non fait** :
- Offset, Drop et Carry Origin, Drop End Point (clic droit sur les boutons EBL et VRM, UG 10-5 et 10-6) ;
- les commandes rotatives du pupitre.

## 2. Ordre des fenêtres flottantes
**Cause.** L'ordre de création décidait seul de l'ordre d'affichage. Cursor, ouverte après Docking, passait dessous.

**Correction.**
- Une fenêtre ouverte, ou cliquée n'importe où (barre de titre ou intérieur), passe au-dessus des autres fenêtres.
- Un HUD cliqué passe au-dessus des autres HUD.
- Le Main Menu ouvert reste au-dessus des fenêtres.
- Les listes déroulantes ne sont jamais déplacées dans l'arbre : une fois l'ordre changé, la première version de la correction refermait le menu contextuel ouvert. C'est corrigé et vérifié.

**Vérification.** Cursor au-dessus de Docking, puis clic dans Docking : Docking passe devant (`2_fenetres_avant`, `2_fenetres_apres`).

## 3. Glisser du HUD et des fenêtres
**Causes.**
- **HUD** : `mouse_exited` remettait la prise à zéro dès que le curseur passait sur une fenêtre. Le relâchement n'était vu que dans la barre de titre.
- **Fenêtres** : le déplacement suivait `relative` et le curseur décrochait contre le bord.

**Correction.**
- Le point pris reste sous le curseur jusqu'au relâchement, où que soit le curseur. Godot laisse la souris au widget tant que le bouton est tenu.
- Le relâchement est vu partout.

**Vérification.**
- HUD True Wind tiré sous la fenêtre Docking : (60, 96) → (499, 231), exactement le déplacement du curseur.
- Docking tirée : (656, 96) → (336, 323).
- Captures `3_hud_glisse` et `3_fenetre_glissee`.

## 4. Docking (UG 12-2 et sa figure)
**Écarts corrigés :**
- titre « SOG » et libellés « Ship P/S », « Ship F/A » dans la fenêtre : désormais « SOG Data », « CCRP P/S », « CCRP F/A », comme la figure, la page et UG 2-7 ;
- source collée à la ligne CCRP P/S : colonne « SOG Source » et nom de la source à droite ;
- valeurs signées (« -0.1 kn »), comme la figure : ◄ ► devant la valeur, ▲ ▼ au-dessus de CCRP F/A ;
- ROT en « 00.0 °/min ».

La page Default garde « Source » et le nom de la source en face de Bow et CCRP P/S (UG 2-7).

**Ce que Pytheas ne mesure pas :**
- Bow P/S et Stern P/S sont les vitesses fond transversales des deux transducteurs du loch Doppler (VBW), pas celles de l'étrave et de l'arrière ;
- CCRP P/S est leur moyenne ;
- aucune autre source de SOG ne vient au Docking : la source affichée est « Log », pas « GPS » comme sur la figure.

**Laissé tel quel :** source du cap « Gyro1 » (nommage de l'étape 5) ; pas de cadre autour des valeurs (passe de style).

**Capture** : `4_docking` (page et fenêtre).

## 5. Edit Route et Route Editor Table (ch. 8)
**Ce qui était codé.** Le code était complet : création au clic droit, déplacement, rayon, onglets, table. Le parcours le prouve : trois points ajoutés au clic droit, onglet WPT, table.

**Ce qui donnait l'impression du contraire :**
- le clic avalé avec le menu ouvert (point 1) : le premier clic droit sur la carte ne montrait pas le menu contextuel ;
- sans route ouverte, les champs montraient des valeurs fictives (0, 0,1 kn) ;
- les champs étaient des SpinBox à flèches, et non les champs de l'appareil.

**Corrections :**
- tous les champs numériques d'Edit Route sont réglés à la boule comme sur l'appareil (UG 8-14, 8-18) : XTD, vitesses, rayon, taux ; unité dans le champ (« 100 m », « 10.0 kn », « 1.00 NM », « 10 °/min ») ; la route se redessine pendant le réglage ;
- champs vides et inactifs quand il n'y a ni route, ni branche, ni virage ;
- Route Editor Table : cases « Waypoint Data » et « Leg Data » (UG 8-26).

**Vérification.**
- Rayon de WPT2 réglé à la boule : 1,00 → 1,16 NM, taux 10 → 8 °/min, virage redessiné, accepté sur place.
- Table limitée aux données des points.
- Captures `5_route_*`.

**Reste non fait** (déjà listé à l'étape 3, sauf mention) :
- clavier déroulant, Query, Ownship, Chart et Offset pour les positions (saisie au clavier) ;
- Great Circle (la liste Rhumb Line n'est qu'une étiquette) ;
- XTD et vitesse propres au virage ;
- MIN/MAX Speed, Reset MIN/MAX Speeds, Leg Type ;
- cellules de la table saisies au clavier, pas à la boule (nouveau) ;
- Print ;
- Action Required à la modification des XTD Limits de l'onglet Route (nouveau) ;
- clavier pour Description et Notes ;
- ETD et ETA modifiables.

## 6. Look-Ahead et silence
**Ce que permet la notice :**
- Safety Checking est une option de configuration du système (UG 4-72, Ship's Manual), pas une commande de l'opérateur : il ne se coupe pas en service. Je ne l'ai donc pas rendu désactivable.
- Ce qui s'en approche (UG 4-75) :
  - Look-Ahead à 0 min ou 0,0 NM ;
  - les alertes de la région sont alors supprimées ;
  - la prudence « Minimal Safety Region » prend leur place.

**Vérification (déjà codé, rejoué)** :
- Main Menu → Charts → Chart Dangers, Distance mise à 0.0 NM au clavier : Minimal Safety Region dans Alerts.
- Silence (UG 7-7, 7-9) : Alerts → Mute Settings → « Mute length unlimited », puis le haut-parleur de l'Upper Toolbar : sourdine permanente, alerte Long Mute Length.

**Corrigé** : avec Unlimited coché, le champ affiche « Unlimited » en lecture seule (UG 7-9), au lieu de « 5 min ».

**Captures** : `6_lookahead_zero`, `6_sourdine_illimitee`, `6_alertes`.

**Pour ETDEL** : Look-Ahead est dans Charts → Chart Dangers ; la sourdine est le haut-parleur à droite de l'indicateur, réglée dans Alerts → Mute Settings.

## 7. Pitch et Roll (page Sea)
**Silhouettes** refaites d'après la figure UG 12-9 : fond gris très clair uni, trait fin blanc antialiasé, horizon violet fixe qui les traverse, inclinées de l'angle mesuré.
- **Pitch** : profil, l'avant à droite. Tableau, pont arrière, pont avant relevé, étrave inclinée, quille, superstructure. L'avant plonge si la valeur est positive.
- **Roll** : coupe vue de l'arrière, murailles droites, bouchains, quille en V, deux ailerons stabilisateurs. Tribord se lève si la valeur est positive.
- Formes relevées à l'œil (ESTIME).

**Clé d'essai** `clino=4:-6` pour les captures : `7_sea_mesure`, `7_sea_incline`.

**Source** :
- clinomètre de Pytheas (`mesure_clinometre`, gîte et assiette de l'état du navire) ;
- phrase NMEA `$IIXDR,A,<pitch>,D,PTCH,A,<roll>,D,ROLL` (`pytheas/commun/nmea.py`), lue par le client de Phileas ;
- Pitch = −assiette, Roll = −gîte.
- Le tangage étant un degré de liberté gelé, Pitch vaut toujours 0,0°.

**Pourquoi « - - - »** : non reproduit. Avec le serveur du chantier et avec celui de `main`, la page montre 0.0° et 0.0°. Les tirets veulent dire :
- **rouges** : clinomètre hors service (absent des instruments de la séance, ou retiré par l'instructeur) ;
- **orange** : en service, mais aucune phrase XDR reçue depuis l'âge maximal d'une mesure.

Il faut la couleur et la configuration de cabine d'ETDEL pour trancher (question 3).

## Questions (avec leur défaut)
1. ERBL 1 et ERBL 2 ouvrent chacun leur fenêtre. La notice dit « both ERBL popup windows ». Défaut : une fenêtre par bouton.
2. Glisser la ligne d'un EBL : elle suit le curseur. La notice parle de « boule à gauche ou à droite ». Défaut : suit le curseur.
3. « - - - » de Pitch et Roll dans l'essai d'ETDEL : rouges ou orange, et dans quelle configuration de cabine ? Défaut : rien de changé dans la source.
4. Superstructure ajoutée au profil Pitch, que la figure n'a pas (demande de l'agent principal). Défaut : gardée.
5. Champs à la boule : 3 px par pas (ESTIME). Défaut : 3 px.

## Pour l'agent principal
- `docs/20_instruments.md` § 6.7 : reporter les questions 1 à 5. Y noter que Safety Checking n'est pas désactivable par l'opérateur (UG 4-72), et que Look-Ahead 0 et la sourdine illimitée sont le moyen prévu.
- `souris_essai_ecdis.gd` est un outil de test (clé `--ecdis-essai` seulement) : à exclure du dépôt publié si la règle « générateurs et outils de test » s'y applique.

## Références
### Documents utilisés
- Tâche `.claude/taches/phileas_ecdis_essai1.md` ; rapports `phileas_ecdis_route.md`, `phileas_ecdis_style.md`.
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B :
  - UG 2-7 ;
  - UG 4-72 à 4-76, 7-7, 7-9 ;
  - UG 8-5 à 8-29 ;
  - UG 10-1 à 10-7 ;
  - UG 12-1 à 12-9.
- `pytheas/commun/nmea.py`, `pytheas/serveur/capteurs/mesures.py` (chantier `ecdis`).

### Documents utiles
- CEI 62288 (présentation des informations de navigation) ; CEI 61174 (ECDIS).

## Corrections après relecture
Chaque point a été vérifié sur le code avant d'être corrigé. Rien de commité ; Godot toujours hors de l'écran.

1. **Régression des fenêtres Parallel Index, Clearing Lines et Ownship History** (champ typé `SpinBox` recevant un
   `ChampBoule`).
   - Retypées en `ChampBoule` dans `lignes_ecdis.gd` et `historique_ecdis.gd`.
   - Passent aussi au même champ, par cohérence de l'écran :
     - Look-Ahead et Added Breadth (`veille_ecdis.gd`) ;
     - Mute Length (`alertes_ecdis.gd`) ;
     - réglages Chart, Display et Limits (`_nombre_regle`).
   - Plus aucun `SpinBox` dans l'ECDIS.
   - Vérifié en ouvrant les 33 fonctions du Main Menu une à une, puis Editor Table, les 3 fenêtres du CID et les
     3 HUD, ERBL 1 et 2, Cursor, Chart Query et Keypad, avec une ligne PI et une Clearing Line posées : 0 « SCRIPT ERROR ».
   - Captures `8_pi`, `8_clearing`.
2. **Tactile.** Pendant un réglage, un appui gauche arme ; glisser en le tenant règle ; le relâchement accepte. Un clic
   simple accepte toujours. Le chemin est le même pour les champs, le T Vector et les relevés ERBL.
   - Vérifié par événements simulés sur Desired Spacing (Ownship History) : tape 1 min, puis appui et glisser à 28 min,
     accepté au relâchement.
   - Capture `8_tactile_glisse`.
3. **Grandes plages.**
   - **Pas accéléré** au-delà de 400 px/s (ESTIME) : gain au carré de la vitesse, borné pour qu'un champ se parcoure en
     environ 300 pas ; 10 au plus pour les relevés de la barre. La valeur brute garde les fractions de pas.
   - **Saisie directe** comme la notice (UG 3-19, Vector Time) : clic droit sur un champ hors réglage, pavé numérique
     (chiffres, point, Back, OK). La disposition des touches est ESTIME : la notice ne la montre pas.
     - Pavé ouvert : le clavier du PC marche aussi (chiffres, point, Retour arrière, Entrée, Échap).
     - Pendant un réglage, un chiffre tapé ouvre le pavé du champ.
     - Le pavé vaut pour le T Vector, les relevés EBL et VRM et tous les champs.
   - Vérifié :
     - T Vector à 12 min au pavé ;
     - Planned Speed à 12,5 kn tapée au clavier puis Entrée, appliquée aux deux branches.
   - Captures `8_pave_tvector`, `9_route_pave`.
   - UG 2-14 à 2-18 ne parlent pas du pavé ; la référence est UG 3-19.
4. **Relevé ERBL** mis à jour à chaque pas du réglage (`_maj_erbl` dans `_regler_de`).
5. **Priorité du clic sur la carte.** Cible AIS, Chart Query et Distance Line passent avant la prise de l'ERBL.
   - Vérifié : Query On, clic sur la ligne EBL, puis glisser dessus : objets interrogés, aucune prise de l'ERBL.
6. **Outil d'essai.** `souris_essai_ecdis.gd` est chargé par `load()` dans la seule branche « souris », dans une variable
   non typée. Il peut être retiré d'une publication sans casser la compilation.
7. **Annulation.**
   - Au début de chaque réglage d'un champ de route, `edition` et `modifiee` sont copiés ; un clic droit les repose s'ils
     ont changé. Le rayon recalculé par ROT et les XTD écrasés par l'onglet Route reviennent donc aussi.
   - Vérifié :
     - avant : branche 1 à 100/100 m, branche 2 à 100/126 m ;
     - pendant le réglage du STBD de l'onglet Route : 223 m sur les deux branches ;
     - après le clic droit : 100/100 et 100/126 rendus.
   - Captures `9_route_xtd_*`.
8. **Pas de survol pendant un réglage.** Show Menu reste fermé quand la boule passe dessus (vérifié, capture
   `8_reglage_sans_survol`).
9. **HUD.** Le glisser exige le bouton gauche tenu.
10. **Mineurs.**
    - `limite_ecart` n'écrit plus `ecdis.cfg` à chaque pas : l'écriture se fait à la fin du réglage ou au pavé. C'est
      le cas de tous les champs de l'écran.
    - Les champs montrent leur valeur dès leur création : Route ETA, Manual 0.0 (capture `8_route_eta`).
    - Le commentaire en double de `_dessiner_erbl` est retiré, la ligne coupée par des tabulations est refaite.
    - Unité collée au degré (« 90.0° »), espacée sinon (« 10 °/min »), comme UG 8-15.

**Vérifications** :
- import Godot : 0 erreur ;
- une vingtaine de lancements en rôle `ecdis` : 0 « SCRIPT ERROR » ;
- parcours rejoués par événements simulés : ERBL, ouverture de toutes les fenêtres, tactile, pavé (boutons et clavier),
  annulation de route, Query avant ERBL.

**Question nouvelle** (défaut) : seuil et gain du pas accéléré, 400 px/s et gain au carré borné à environ 300 pas par
plage (ESTIME), à régler à l'essai d'ETDEL à la boule et au doigt.
