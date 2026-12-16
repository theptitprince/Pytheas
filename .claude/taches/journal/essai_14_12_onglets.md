<!-- ETDEL © 2026 — compte rendu : onglets d'une fenêtre Instruments calée au poste instructeur, tri des instruments en double (séance d'essai du 14/12/2026) -->
# Onglets des fenêtres calées et tri des instruments en double

Chantier `onglets` (branche `chantier/onglets`, depuis `main` 88677af). Ni push, ni fusion, ni reconstruction de `_SIMU_ESSAI`.

## A. Les onglets ne suivent pas
Mots d'ETDEL (16/12/2026) : « si on les fixe dans l'instructeur, les onglets ne suivent pas… Le seul moyen d'avoir tous les onglets, c'est de lancer une fenêtre non calée dans la création de cabine, à connecter, et choisir les onglets. »

### Diagnostic (écrit avant la correction)
**Ni la compilation, ni la barre d'onglets.** Même serveur du dépôt, même suite de gestes, poste du dépôt puis `_SIMU_ESSAI\Phileas\Phileas-Instruments.exe` : mêmes lignes, mêmes captures. L'exécutable embarque bien les appareils et les instruments (capture en mosaïque, `--role fe700,gp170,gps,loch,fa170,rd33,ds80,rd50,navipilot,indicateurs,mosaique`).

| Fenêtre Instruments | Avant | Après |
|---|---|---|
| calée, jamais passée en « Simulation », exercice lancé | **grand numéro, aucun onglet** ; « Simulation » alors refusé | ses onglets, tous, dès le lancement |
| calée, passée en « Simulation » en préparation | ses onglets ; suit chaque changement de l'instructeur | inchangé |
| libre (accueil) | choix libre des onglets | inchangé |

Quatre défauts sur le chemin « caler une fenêtre », chacun reproduit par un test avant correction (lignes de 88677af) :

1. **Cause principale.** Un écran placé reste en mode « configuration » (grand numéro) tant que l'instructeur ne clique pas « Simulation » (`Pytheas/pytheas/serveur/cabines.py:254` et `:284`, `Phileas/poste/poste.gd:723`). L'exercice lancé, ce clic est refusé (`Pytheas/pytheas/serveur/reseau.py:263` et `:1608`) : la fenêtre garde son numéro jusqu'à l'arrêt.
   Trace du 14/12 : aucune bascule dans les journaux du poste instructeur de la séance ; Phileas Instruments ouvert sept fois sur ce PC entre 17:12 et 17:18 (six fois l'écran 6, calé ; une fois l'écran 1) et refermé en 7 à 96 s ; le téléphone calé relancé de même. Puis une fenêtre libre à 18:00:31, avec tous les onglets cochés.
2. **Deux fenêtres d'un même moniteur ne se calent pas ensemble** (`cabines.py:341`) : « écran 2 de DESKTOP-AIDAN7D déjà couvert par « vue centre » », refusé trois fois à ETDEL (messages 67 à 69). La règle visait les fenêtres étendues à plusieurs écrans.
3. **Instruments relancé avant la vue prend la place de la vue** (`cabines.py:248`) : vu le 14/12 à 17:16:28, fenêtre refermée 7 s plus tard.
4. **Téléphone lancé dans l'autre sens : autre écran, sans place** (`cabines.py:81`) : le téléphone d'ETDEL était l'écran 3 debout (1116 × 2484) et l'écran 7 couché (2484 × 1116).

Piste écartée : des cases cochées vite et perdues par le retour du serveur. Le retour prend 4 à 7 ms, 11 ms au plus, zone `manche` comprise.

### Correction (côté serveur seulement)
- `reseau.py`, deux endroits : après `salle.lancer` (action « lancer »), tous les écrans placés passent en simulation ; dans `_ecran`, juste après `cabines.annoncer`, un écran placé qui s'annonce pendant l'exercice aussi. La disposition reste figée pendant l'exercice (§ 11.11, question 1, inchangée).
- `cabines.py` : `annoncer` (téléphone tourné ; place de la même application d'abord), `normaliser` (deux fenêtres d'un même écran admises, sauf avec des écrans joints), `application_des_roles` (radar et ECDIS reconnus).
- Consignes : `docs/50_postes.md` § 10 et § 11.11 ; `PROTOCOLE_RESEAU.md` § 3 et § 5.

### Précision d'ETDEL (16/12/2026) : « les fenêtres instrument n'affichent pas ce qui a été coché dans instructeur »
Rejoué avec les vraies cases du configurateur (`Phileas/tests/onglets_coches.gd`), un cinquième défaut, au poste instructeur : un écran Instruments placé reçoit « Conning complet » ; la fenêtre montre huit onglets, mais leurs cases sont vides et grisées (`Phileas/instructeur/configurateur/modele_cabine.gd:225` et `configurateur.gd:1236`), et passer à « Onglets au choix » vidait la fenêtre.
Corrigé : « Conning complet » coche ses onglets ; en cocher ou décocher un passe à « Onglets au choix » en gardant les autres. ECHO SOUNDER et AUTOPILOT du conning répondent aux cases du FE-700 et du NAVIPILOT.

| Geste au vrai configurateur (vrai serveur, vraie fenêtre) | Cochés | Affichés |
|---|---|---|
| écran placé, GP-170 et FA-170 ajoutés, mouillage et amarrage retirés, exercice lancé | conduite, feux, signaux, vue, navipilot, fe700, gp170, fa170 | les mêmes |
| exercice arrêté, RD-50 ajouté, feux retirés | conduite, signaux, vue, navipilot, rd50, fe700, gp170, fa170 | les mêmes |

Pendant l'exercice, les cases restent figées (§ 11.11, question 1). « Instruments en service », plus bas dans la même colonne, est autre chose : les capteurs du navire qui marchent, pas les onglets.

### Android
Même projet, même code de poste et même filtre d'export que l'exécutable Instruments (`Pytheas/installation/export_presets.modele.cfg:170` et `:216`) : l'application avait les mêmes défauts 1 et 4. Le remède étant au serveur, l'APK n'est pas à refaire pour A. Non essayé sur un appareil.

### Vérifications de A
- `tests/serveur/test_ecrans_cales.py` : 4 tests, tous en échec avant, tous passés après.
- `tests/serveur` : 197 passés, 1 échec, 0 sauté. L'échec, `test_trafic_statut.py::test_session_statut_change_a_un_point_de_route_rejouee` (« BB » pour « BLB »), est instable et sans lien : rejoué seul 4 fois avec la correction (1 échec) et 4 fois sans (2 échecs) ; déjà noté dans `fusion_navires.md`.
- Vrai serveur et vraies fenêtres, dépôt et exécutable : onglets montrés au lancement.
- Captures : `captures\onglets_instruments\a1_…` (avant), `a2_…` (après).

## B. Tri des instruments en double
Règle d'ETDEL (16/12/2026) : « pour les doublons on garde ceux qui sont des copies des existants Furuno ou Sperry, on supprime les nôtres qui ne copient rien d'existant ».

### Inventaire (écrit avant les suppressions)
« Copie » : l'en-tête du script et `docs/recherches/appareils_reels_references.md` citent la notice ou la fiche de l'appareil réel. « Maison » : dessin OpenBridge ou du projet, sans appareil de référence.

| Rôle (titre à bord) | Fonction | Origine |
|---|---|---|
| `fa170` (FA-170) | AIS | copie, Furuno FA-170 |
| `fe700` (FE-700) | sondeur | copie, Furuno FE-700 |
| `gp170` (GP-170) | GPS | copie, Furuno GP-170 |
| `ds80` (DS-80) | loch Doppler | copie, Furuno DS-80 |
| `rd33` (RD-33) | anémomètre | copie, Furuno RD-33 |
| `rd50` (RD-50) | afficheur multiple (vent, cap, barre, giration, vitesse, fond, position) | copie, Furuno RD-50 |
| `navipilot` (NAVIPILOT) | pilote automatique | copie, Sperry Marine NAVIPILOT 4000 |
| `indicateurs` (RUDDER / ROT) | angle de barre, giration | copie, Marine Data Systems MD77RDI et indicateur Sperry Marine |
| `zoellner` (AUTO SIGNALS) | signaux sonores | copie, Zöllner 10+SGA |
| `nl95` (LIGHT PANEL) | tableau des feux | copie, Glamox / Aqua Signal NL95 ; code gardé, jamais proposé (§ 6.8) |
| `radar`, `ecdis` | radar, ECDIS | applications à part, à la manière du Sperry VisionMaster FT |
| `gps` (GPS) | GPS | **maison** (OpenBridge) |
| `loch` (LOG) | loch Doppler bi-axe | **maison** (OpenBridge) |
| `gyro` (GYRO / COMPASS) | gyrocompas et compas magnétique | maison (OpenBridge) |
| `clinometre` (CLINOMETER) | gîte, assiette | maison (OpenBridge) |
| `pilote` (AUTOPILOT) | pilote automatique | **maison** |
| `sondeur` (ECHO SOUNDER) | sondeur | l'écran du FE-700 lui-même, sous un second nom |
| `conduite`, `conning`, `vue_conning` | conning | pas un appareil : gardé |
| `feux` (LIGHTS), `signaux` (SIGNALS), `vue` (VIEW), `mouillage`, `amarrage` | onglets du conning | maison |

### Groupes de doublons
| Fonction | Copie réelle | En double | Décision |
|---|---|---|---|
| GPS | GP-170 | `gps` maison | supprimé |
| Loch | DS-80 | `loch` maison | supprimé |
| Pilote | NAVIPILOT 4000 | rôle `pilote` maison | rôle retiré des listes ; l'onglet AUTOPILOT du conning reste (douteux 1) |
| Sondeur | FE-700 | rôle `sondeur`, même écran | rôle retiré des listes ; l'onglet ECHO SOUNDER du conning reste, c'est le FE-700 |
| Cap | RD-50 (une zone parmi d'autres) | `gyro` maison | gardé (douteux 2) |
| Signaux sonores | Zöllner 10+SGA | `signaux` maison | gardé (douteux 3) |
| Feux | NL95 (jamais proposé) | `feux` maison | gardé (douteux 4) |
| Gîte, assiette | aucune | — | gardé, pas en double |
| Vent | RD-33, RD-50 | — | deux copies réelles : gardées |

### Ce qui est supprimé
- `Phileas/poste/instruments/instrument_gps.gd` et `instrument_loch.gd`, leurs onglets et leurs entrées (accueil, configurateur, protocole, vitrine).
- Rôles de fenêtre `pilote` et `sondeur` : entrées de l'accueil et du configurateur, droits et protocole. `onglet_pilote.gd` reste, pour le conning.
- L'accueil propose à leur place NAVIPILOT 4000, FE-700, GP-170 et DS-80.

Appelants vérifiés avant suppression : `conning_onglets.gd`, `accueil.gd`, `modele_cabine.gd`, `poste.gd`, `protocole.gd`, `vitrine_instruments.gd`, `protocole.py`, `cabines.py`, `mesure_charge.py`, les cinq exemples de cabine et les tests. Les 138 scripts et scènes du poste et de l'instructeur se chargent sans erreur.

**Perdu avec le loch maison** : vitesses transversales avant et arrière et vitesse fond longitudinale en grand. Elles restent à l'onglet CONNING ; le DS-80 ne montre que la vitesse surface longitudinale, comme le vrai.

### Cabines enregistrées
`FENETRES_RETIREES` (`Pytheas/pytheas/commun/protocole.py`) reçoit `gps` → `gp170`, `loch` → `ds80`, `sondeur` → `fe700`, `pilote` → `navipilot`. `Cabines.normaliser` traduit les rôles d'une place à chaque lecture (`etat.json`, configurations `.toml`, archives, message `disposer`), sans doublon. Avant, un rôle déjà retiré (`ais`, `anemometre`) faisait perdre toute la disposition en silence à l'ouverture du serveur : réglé du même coup. Un rôle retiré donné en ligne de commande ou au bonjour reste refusé, avec le nom de l'appareil.
Contrôlé sur une copie de l'`etat.json` d'ETDEL (`vue_conning`, `ecdis` : rien à traduire) et sur les anciens exemples de `docs/essai_etdel/cabines`.

**À savoir** : GP-170, DS-80 et FE-700 sont les unités principales de leur capteur (§ 6.5), et tout appareil est éteint au départ. Une cabine qui avait le GPS maison (un répétiteur) a maintenant le GP-170 : tant qu'il n'est pas allumé, l'ECDIS et le radar n'ont pas de position, comme à bord.

### Laissé à ETDEL (question 64 de `docs/20_instruments.md`)
| Groupe | Recommandation |
|---|---|
| 1. AUTOPILOT (onglet du conning) / NAVIPILOT 4000 | remplacer l'onglet par le NAVIPILOT, comme ECHO SOUNDER est le FE-700. Non fait : c'est le conning, et ETDEL s'en est servi toute la séance |
| 2. GYRO / COMPASS / zone de cap du RD-50 | garder : aucun répétiteur de cap réel n'est copié ; le compas magnétique n'est pas en double |
| 3. SIGNALS / Zöllner | garder : SIGNALS a seul les règles 34 c et 34 e, le réglage du son, et la cloche et le gong y sont prévus |
| 4. LIGHTS / NL95 | garder LIGHTS (décision d'ETDEL, § 11.9) ; le code du NL95, jamais proposé, peut être supprimé sur son accord |

### Vérifications de B
- `tests/serveur/test_ecrans_cales.py` : 6 tests (2 pour B : cabine enregistrée aux rôles retirés, exemples livrés sans rôle retiré) ; `test_roles.py` : quatre rôles retirés de plus, refusés avec leur remplaçant.
- `tests/serveur`, `tests/capteurs`, `tests/noyau`, `tests/scenarios`, `tests/outils` : 1 292 passés, 0 échec, 1 sauté (`test_monde_carte_radar.py` : zone `essai_monde` absente, déjà le cas sur `main`), aucun xfail. Non rejoués : `tests/banc`, `hydro`, `propulsion`, `environnement`, `navires` (physique et fiches, non touchées).
- Vrai serveur, `etat.json` aux anciens rôles (`conduite,pilote,sondeur,gps,loch,gyro,clinometre`), vraie fenêtre calée : `conduite,navipilot,fe700,gp170,ds80,gyro,clinometre`, 0 erreur. Captures `b_*.png`, planche `planche_apres.png` dans `captures\onglets_instruments\`.

## C. Appareils nommés par leur fonction
Demande d'ETDEL (16/12/2026) : « Tu renommeras les instruments Furuno et Sperry avec ce que c'est. » Seuls les libellés changent : identifiants, protocole et cabines enregistrées restent. Aucun modèle n'est changé : le sondeur du projet copie le FE-700 (notice OME-23660-U2), pas le FE-800.

| Identifiant | Fonction | Marque | Modèle | Libellé à bord | Libellé instructeur et accueil |
|---|---|---|---|---|---|
| `fa170` | transpondeur AIS | Furuno | FA-170 | AIS (Furuno FA-170) | AIS (Furuno FA-170) |
| `fe700` | sondeur | Furuno | FE-700 | ECHO SOUNDER (Furuno FE-700) | Sondeur (Furuno FE-700) |
| `gp170` | récepteur GPS | Furuno | GP-170 | GPS (Furuno GP-170) | GPS (Furuno GP-170) |
| `ds80` | loch Doppler | Furuno | DS-80 | SPEED LOG (Furuno DS-80) | Loch (Furuno DS-80) |
| `rd33` | répétiteur d'anémomètre | Furuno | RD-33 | ANEMOMETER (Furuno RD-33) | Anémomètre (Furuno RD-33) |
| `rd50` | afficheur à distance (vent, cap, barre, giration, vitesse, fond, position) | Furuno | RD-50 | REMOTE DISPLAY (Furuno RD-50) | Afficheur à distance (Furuno RD-50) |
| `navipilot` | pilote automatique | Sperry Marine | NAVIPILOT 4000 | AUTOPILOT (Sperry NAVIPILOT 4000) | Pilote automatique (Sperry NAVIPILOT 4000) |
| `indicateurs` | angle de barre et giration | Marine Data Systems (barre), Sperry Marine (giration) | MD77RDI (barre) ; giration : modèle non relevé | RUDDER / ROT | Indicateurs barre et giration |
| `zoellner` | automate de signaux sonores | Zöllner | 10+SGA | AUTO SIGNALS | Automate de signaux |
| `nl95` (jamais proposé) | tableau des feux | Glamox / Aqua Signal | NL95 | LIGHT PANEL | Tableau des feux |

- Libellés en un seul endroit par langue : `Phileas/poste/conning/conning_onglets.gd` (`TITRES_APPAREILS`, anglais) et `Phileas/poste/applications.gd` (`LIBELLES_APPAREILS`, français), lus par l'accueil, le configurateur, la liste des fenêtres du poste instructeur et le titre de la fenêtre. Ces deux dernières montraient « fe700 » et « tout-en-un » pour un appareil.
- `barre_onglets.gd` : titre d'appareil sur deux lignes, en 12 px ; l'onglet s'élargit au plus long titre, la barre passe sur plus de rangées au besoin (17 onglets en 1280 px : trois rangées).
- Configurateur : les cases se rangent à la suite et passent à la ligne, au lieu de trois colonnes.
- Façades des appareils non touchées.
- Vérifié : les 138 scripts et scènes chargés sans erreur ; `onglets_coches.gd` sans défaut ; bout en bout rejoué ; captures `c_*.png` (configurateur, accueil, tous les onglets, fenêtre calée). Aucun fichier Python touché par `ec6b287` ni par C : suites non rejouées en entier.
- `instructeur.gd` : deux lignes de `texte_roles`, hors des zones modifiées par la session du poste instructeur.

## Non vérifié
- Android : lu dans le code seulement. Pour B, l'APK est à refaire, sinon l'ancienne application propose encore les rôles retirés, que le serveur refuse avec le nom de l'appareil.
- Exécutables : non reconstruits ; A demande `Pytheas.exe` et `Pytheas-Instructeur.exe`, B et C aussi `Phileas-Instruments.exe`, `Phileas-Vue.exe` et l'APK.
- Configurateur : ses cases et boutons sont actionnés par script, pas à la souris.
- Deux fenêtres calées en plein écran sur un même moniteur se recouvrent : à ne pas cocher toutes les deux.
- `CHANGELOG.md` : non touché (agent principal).

## Lignes touchées dans un fichier partagé
`Pytheas/pytheas/serveur/reseau.py` : 2 lignes dans `_ecran` après `ident = self.cabines.annoncer(...)` ; 3 lignes dans la branche `ACTION_LANCER` après `salle.lancer` ; commentaires de l'en-tête (trois lignes). `PROTOCOLE_RESEAU.md` : § 3, § 5, § 9 et une ligne de l'historique. `poste/poste.gd` : quatre cas de `texte_role` et un commentaire. `instructeur.gd` : deux lignes de `texte_roles` (C). Rien dans `client_pytheas.gd`.

## Fusion de `main` (a978ddd) dans la branche, 16/12/2026
- Aucun conflit. Bascule au lancement et `application_des_roles`, écrites à l'identique des deux côtés, n'y sont qu'une fois. `texte_roles` (`instructeur.gd`) intact.
- `test_ecrans_cales.py` : à l'arrêt, l'écran placé est en « configuration » (§ 11.11) ; ajoutés : onglets changés à l'arrêt repris au rechargement, rôles retirés (`pilote`, `sondeur`, `gps`, `loch`) repris en `navipilot`, `fe700`, `gp170`, `ds80`.
- Vrai serveur, vraies cases, vraie fenêtre : lancé, arrêté, cases changées, rechargé : onglets affichés identiques aux cases les deux fois, écran d'attente entre les deux, 0 erreur.
- Appareils gardés allumés : rien de la branche n'écrit `afficheurs_allumes` ; `test_reconnexion.py` passe.
- `tests/serveur` : 221 passés, 0 sauté, 0 xfail. Suite rapide (`-m "not lent"`) : 2 828 passés, 1 sauté (zone `essai_monde` absente), 4 xfail (roulis KVLCC2, feu de mouillage du Côte d'Opale, licence du transporteur de voitures, largeur du chalutier), 182 essais lents non joués.
- Godot : `onglets_coches`, `verifier_configurateur_roles`, `verifier_cabines_instructeur`, `verifier_protocole`, `verifier_preparation_poste`, `verifier_prise_navire`, `verifier_trafic_poste`, `verifier_reconnexion` conformes ; 138 scripts et scènes chargés.

## État pour une reprise
Branche `chantier/onglets` commitée, `main` (a978ddd) fusionné : deux commits pour A, un pour B, un pour C. Aucun processus en cours. Reste : fusion, reconstruction du dossier d'essai, réponse d'ETDEL à la question 64 (document 20).

## Références
### Documents utilisés
- `docs/20_instruments.md` § 6.5 et § 6.8 ; `docs/50_postes.md` § 10, § 11.8, § 11.9, § 11.11 ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md`.
- `docs/recherches/appareils_reels_references.md` : notices Furuno, Sperry Marine, Zöllner, NL95.
- Sessions du 14/12/2026 (`_SIMU_ESSAI\Pytheas\enregistrements`, lecture seule) et journaux du poste instructeur du même jour.
### Documents utiles
- `.claude/taches/journal/cabine_slash2_point_n_etude.md`, `fusion_navires.md`, `serveur_suites_2.md`.
