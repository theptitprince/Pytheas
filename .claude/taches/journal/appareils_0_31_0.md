# Rapport — appareils_0_31_0 (Phileas, jalon 0.31.0 « Appareils » et libellés de bord en anglais)

Aucun commit. Index git propre (une suppression mise par erreur à l'index par `git rm` a été aussitôt retirée par `git restore --staged`, l'arbre de travail garde la suppression). `socle/geo.gd`, `poste/vue3d/` et Pytheas non touchés.

## Fichiers (Phileas)
- `reseau/protocole.gd` : rôles `ais`, `anemometre`, `magnetique` retirés de FENETRES, FENETRES_ONGLETS, FENETRES_INSTRUMENTS (restent instruments) ; ALARME_AIS_CPA et STATUTS_AIS (français, seul usage : instrument AIS) retirés.
- Supprimés : `poste/instruments/instrument_ais.gd`, `instrument_anemometre.gd`, `poste/conning/onglet_sondeur.gd` (+ .uid).
- `poste/conning/conning_onglets.gd` : titres CONNING, ECHO SOUNDER, AUTOPILOT, LIGHTS, SIGNALS, VIEW, ANCHOR, MOORING ; conning complet et tout-en-un = onglets du § 11.9 seulement ; ECHO SOUNDER = la scène du FE-700 ; fenêtre GYRO / COMPASS (gyro et compas côte à côte, l'un sous l'autre en portrait, chacun son interrupteur).
- `poste/appareils/appareil_fe700.gd` : onglet et FE-700 communs : FWD et AFT au décimètre, NAV (sous transducteur = quille) ou DBS (+ tirants mesurés, DRAFT en lecture seule), seuil 6 m désactivé par défaut (touche ALARM), MUTE ALARM = acquit, non gardés d'une séance à l'autre ; `--seuil-hsq` en donne le défaut ; BOTTOM LOST seulement après une phrase DPT reçue sans écho (sinon buzzer à chaque ouverture, vu à l'essai).
- `poste/appareils/appareil.gd` : écran toujours ouvert de nuit (gradation ni lue ni écrite), NOMS_ECLAIRAGE et regler_eclairage (morts) retirés ; `profondeur()` lit `etat.sondes` dans le flux de vérité (tout-en-un).
- `appareil_fa170.gd` : CPA, TCPA, alerte `ais:cpa`, écran DANGEROUS TARGET LIST, menu USER SETTINGS et étiquette DANGER retirés.
- `appareil_navipilot.gd` : bouton rotatif → touches − et + (1° ou 0,1° avec 1/10°) ; PARAMETER réduit à RUD LIM et OFF HDG.
- `appareil_ds80.gd` (menu), `appareil_nl95.gd` (clés des programmes), `appareil_rd33.gd` (commentaire).
- `navires3d/modele_navire_3d.gd` : feu de manœuvre allumé pendant chaque son, sans interrupteur, même après ALL OFF.
- `poste/conning/onglet_conduite.gd`, `onglet_pilote.gd` (gain et contre-barre retirés), `onglet_feux.gd`, `onglet_signaux.gd`, `onglet_vue.gd`, `onglet_a_venir.gd`, `barre_onglets.gd`, `poste/pupitre.gd`, `poste/instruments/*` (style, gps, loch, clinomètre, compas, vitrine), `poste/manoeuvre.gd` et `indicateur_environnement.gd` (ECDIS provisoire), `carte_2d.gd`, `socle/postes_vue.gd`, `poste/commandes.gd` (`nom_ligne`) : libellés anglais.
- `socle/unites.gd` : `Unites.a_bord` (posé par `poste.gd`) : point décimal, kn, rpm, STBD/PORT dans les fenêtres de cabine ; le poste instructeur reste en français.
- `poste/poste.gd`, `accueil.gd`, `arguments.gd`, `conning.gd`, `instructeur/configurateur/modele_cabine.gd` : rôles retirés des listes, « Gyro et compas », code mort de `seuil_hsq` retiré.

## Libellés traduits (à bord)
- Onglets : Conduite→CONNING, Sondeur→ECHO SOUNDER, Pilote→AUTOPILOT, Feux→LIGHTS, Signaux→SIGNALS, Vue→VIEW, Mouillage→ANCHOR, Amarrage→MOORING (« à venir (jalon) » + texte d'aide → NOT AVAILABLE), Gyro→GYRO / COMPASS, Loch→LOG, Clino→CLINOMETER, Signaux auto→AUTO SIGNALS, Tableau feux→LIGHT PANEL.
- CONNING : VITESSES→SPEED, FOND→SOG, ROUTE FOND→COG, SURFACE→STW, GÎTE→HEEL, LONG.→LONG, nd→kn, ACQUITTER→ACK, MACHINES→ENGINES, LIGNE BÂBORD→PORT, RÉGIME tr/min / RÉG.→RPM, PAS %→PITCH %, CHARGE→LOAD, DRAPEAU→FEATHERED.
- Pupitre (bloc COMMAND) : COMMANDES→COMMAND, PUPITRE→CONTROLS, AFFICHAGE→DISPLAY ONLY, Hors session→OFFLINE, masquer→hide, BARRE/SAFRAN→RUDDER (PORT, STBD), TRANSMETTEUR(S)→TELEGRAPH(S), LEVIERS→LEVERS, Stop/AV/AR→STOP/AHD/AST, MANŒUVRE/COMBINÉ→CONST RPM/COMBINATOR, réel/réelle→act, pas→pitch, tr/min→rpm, DRAPEAU→FEATHER, AIR DE LANCEMENT→STARTING AIR, COMPRESSEURS→COMPRESSORS, PROPULSEUR(S) D'ÉTRAVE→BOW THRUSTER(S), Bd/Td→P/S.
- AUTOPILOT : MANUEL/CAP→HAND/AUTO, ALARME CAP→OFF HDG, ACQUITTER→ACK, GIRATION→ROT, CAP À SUIVRE→SET HDG, ENTRÉE→ENTER, Effacer→CLR, virgule→point (±0.1), BARRE→RUDDER, BÂBORD/TRIBORD→PORT/STBD, RÉELLE→ACTUAL, RÉGLAGES→SETTINGS, Limite de barre→RUDDER LIMIT, Taux limite→RATE LIMIT, Écart d'alarme→OFF HDG, PILOTE/Hors session→AUTOPILOT/OFFLINE.
- LIGHTS : FEUX→LIGHTS, MÂT→MAST, PROGRAMMES→PROGRAMS, MARQUES→SHAPES, ROUTE→NAVIGATION, MOUILLAGE→ANCHOR, MANŒUVRE→MANOEUVRING, SIGNALISATION→SIGNAL, PÊCHE→FISHING ; feux : MAST FWD/AFT, SIDE PORT/STBD, STERN, ANCHOR FWD/AFT, DECK LIGHTS, RED 1, WHITE 2, RED 3, RED 4, MANOEUVRE, FISHING GREEN/RED/WHITE ; programmes : UNDERWAY, ANCHORED, NUC STOPPED, NUC UNDERWAY, RAM UNDERWAY, CBD, AGROUND, ALL OFF, FISHING ; marques : NONE, ANCHORED, NUC, RAM, CBD, AGROUND, FISHING ; Retirer→REMOVE, Amener→LOWER ALL, Sans feux→NO LIGHTS, Hors exercice→STANDBY.
- SIGNALS : SIFFLET→WHISTLE, BREF→SHORT, PROLONGÉ→PROLONGED, HAUT-PARLEUR→SPEAKER, SIGNAUX→SIGNALS ; STBD, PORT, ASTERN, DOUBT, BEND, OVERTAKE STBD, OVERTAKE PORT, AGREE, FOG UNDERWAY, FOG STOPPED, FOG NUC RAM, ANCHORED.
- VIEW : POINT DE VUE→VIEWPOINT, REGARD→LOOK, Site→TILT, Horizon→HORIZON, Droit devant→AHEAD, JUMELLES→BINOCULARS, Td/Bd→STBD/PORT ; postes : WHEELHOUSE, PORT WING, STBD WING, AFT BRIDGE, FCLE PORT/STBD, AFT DECK PORT/STBD.
- Instruments : COMPAS→MAG COMPASS, Cc→HDG, DÉV→DEV, DÉCL→VAR, LOCH→LOG, SURFACE/FOND→WATER/GROUND, nd→kn, CLINOMÈTRE→CLINOMETER, GÎTE→HEEL, ASSIETTE→TRIM, AR/AV→STERN/HEAD, RAZ→RESET, Bd/Td→PORT/STBD, virgule→point.
- DS-80 `ENTREES_MENU` : MOYENNE→AVERAGE, RAZ VOYAGE→TRIP RESET. Appareils : JOUR/CRÉPUSCULE/NUIT retirés (morts) ; le reste était déjà en anglais.
- ECDIS provisoire : MANŒUVRE→MANOEUVRING, PRÉDICTEUR→PREDICTOR, transversales/longitudinale/vitesse fond→TRANSVERSE FWD/AFT, LONGITUDINAL, SOG, Intervalle/Durée→Interval/Time, boutons et infobulles, nd→kn ; répétiteur d'anémomètre APPARENT/TRUE, calme→CALM ; règle : Rlv/Dist→BRG/RNG.
- Restent en français (outil d'essai ou interface de Phileas, laissés exprès) : panneau texte et commandes de la tout-en-un (`conning.gd`, `commandes.gd`, `environnement.gd`, qui reçoivent désormais point décimal, kn, rpm, STBD/PORT par `Unites`), bandeau, accueil, notifications de la passerelle 3D (`passerelle_3d.gd`, hors périmètre), mention « ECDIS provisoire ».

## « À faire 0.31.0 » de docs/20_instruments.md (aucune ligne retirée)
1. Furuno partout : **fait** (onglets OpenBridge AIS et anémomètre retirés, conning complet sans doublon OpenBridge, deux pilotes au choix déjà là, mosaïque non touchée).
2. Sondeur, onglet et FE-700 communs : **fait** (seuil 6 m désactivé par défaut).
3. Compas et gyro sur une même fenêtre : **fait** (rôle `gyro`).
4. Écrans d'appareils ouverts en sombre : **fait**.
5. FA-170 sans CPA, TCPA, `ais:cpa`, liste des dangereuses : **fait**.
6. NAVIPILOT + et − ; gain et contre-barre retirés de la cabine : **fait** (OFF HDG et RADIUS gardés).
7. Pilote sans source du cap : **non fait**, serveur (ci-dessous).
8. Feu de manœuvre avec le sifflet : **fait** côté Phileas (vue 3D, tous navires) ; le bouton MANOEUVRE de LIGHTS reste (listé au § 11.9) mais n'a plus d'effet sur la vue.
9. Libellés de bord en anglais : **fait** (sauf la tout-en-un, outil d'essai).
10. Centrale d'alertes de passerelle : **non fait** : le § 6.10 dit seulement « retenue » ; il faut son contenu (alertes regroupées, priorités, acquittement IEC 62923) et un rôle de fenêtre côté serveur.

## Ce qui demande le serveur ou l'agent principal
- Pilote, source absente : `pilote.py` refuse le mode AUTO et le changement de source quand l'instrument de la source n'est pas en service (ou son afficheur éteint, si « gyro arrêté » veut dire cela : à préciser), et repasse en manuel s'il disparaît en AUTO ; nouveau code `pilote:source` (`protocole.py`, FENETRES_ALARMES « pilote », PROTOCOLE_RESEAU.md) publié dans `etat_pilote`. Phileas : voyant et acquit dans AUTOPILOT et NAVIPILOT une fois le code défini.
- Rôles `ais`, `anemometre`, `magnetique`, code `ais:cpa` : à retirer de `pytheas/commun/protocole.py` et de PROTOCOLE_RESEAU.md (le serveur les accepte encore ; une configuration enregistrée qui les nomme donne une fenêtre sans onglet).
- `feux_navire.py` : docstring « son interrupteur le met en service » à corriger ; `passerelle_3d.gd` (rendu3d) : commentaire « s'il est en service ».
- README de Pytheas : `--seuil-hsq` vaut maintenant le seuil par défaut du sondeur (6 m sans l'option).
- Doutes à trancher dans les consignes : `ais:perdue` (§ 6.10) ne peut plus se déclencher (sur l'appareil réel, perte d'une cible dangereuse) : alerte retirée du FA-170, étiquette LOST gardée ; § 6.8 FE-700 cite DRAFT : gardée en lecture des tirants mesurés ; seuil FE-700 passé de 20 m (notice) à 6 m (consigne).

## Vérification
- `godot --headless --path Phileas --import` : code 0, sans erreur ; `--check-only` sur les 98 scripts : 0 erreur.
- Serveur réel (`essai_eflexer_petits_fonds`, ports libres, arrêté ensuite) ; Phileas sans écran 6 s dans conning, sondeur, pilote, feux, signaux, vue, fa170, fe700, rd50, rd33, ds80, gp170, navipilot, zoellner, gyro, gps, loch, clinometre, « conduite,pilote,sondeur », tout_en_un : 0 « SCRIPT ERROR », connecté, erreurs=0 ; plus de buzzer à l'ouverture.

## Captures (`captures/appareils_0_31_0/`, fenêtre 1600 × 900, fermée seule)
conning_conning, conning_echo_sounder, conning_autopilot, conning_lights, conning_signals, conning_view, conning_anchor, fa170, fe700, navipilot, ds80, rd33, rd50, gp170, zoellner, gyro, gps, loch, clinometre, tout_en_un. Regardées : tout en anglais, appareils de nuit. Défauts vus : échelle de profondeur du FE-700 à 5 m graduée « 0 1 3 4 5 » (arrondi de 2,5, ancien) ; FE-700 juste ouvert : tracé court (écho de quelques secondes) ; AUTOPILOT sans `etat_pilote` reçu : réglages en tirets ; tout-en-un : panneau texte en français mêlé d'unités anglaises.

Non vérifié : appuis réels sur les touches (ALARM, MUTE ALARM, − + du NAVIPILOT, fenêtre DRAFT), feu de manœuvre vu en 3D pendant un son, mode tactile et Android.
