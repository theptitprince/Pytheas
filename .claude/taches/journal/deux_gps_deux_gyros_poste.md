<!-- ETDEL © 2026 — rapport de l'étape 2 (poste) de la tâche « deux GPS et deux gyros » -->
# Deux GPS et deux gyros — étape 2, poste (agent interface)

Phileas (dépôt local, départ e30b656) et `Pytheas/bibliotheque/cabines/`. Aucun commit. Contrat commun suivi, avec la
correction du serveur (pas de source « gyro », pas de `lire_source_cap`) : le poste n'envoie que `gyro1`, `gyro2`,
`magnetique`. Non touchés : `poste/poste.gd`, `accueil.gd`, `arguments.gd`, `applications.gd` (chantier ECDIS),
`instructeur/`, `chantiers\`, `docs/`.

## Fichiers

- `reseau/protocole.gd` : apport de l'agent principal vérifié (constantes identiques à `protocole.py`, `_numero_capteur`,
  `lire_noms_instruments` sur disposition, préparation et flux instruments, `EtatPilote.source`, défaut de
  `etat_pilote.source`). Ajout : `EtatNavire.capteurs` (sorte d'affichage « gps », « gyro » → capteur montré par la
  fenêtre ; défaut `gps1`, `gyro1`, donc la vérité aussi) et `EtatNavire.capteur(nom)` (le capteur pour une sorte, le
  nom lui-même sinon).
- `reseau/client_pytheas.gd`, trois endroits groupés : `envoyer_afficheur` contrôlé sur `AFFICHEURS` ;
  `assembler_mesures` pose `en.capteurs` et prend position, vitesses fond, cap et giration du GPS et du gyro de la
  fenêtre ; nouvelle fonction `capteur_fenetre(sorte)`.
- `reseau/nmea.gd` : `CLES` aux noms `gps1`, `gps2`, `gyro1`, `gyro2` ; source `GP0002` → `gps2`, `HE0002` → `gyro2`,
  toute autre source et la forme brute → `gps1`, `gyro1` ; une date par récepteur GPS (RMC, ZDA), comme `nmea.py`.
- `poste/appareils/appareil.gd` : `en_service`, `mesure`, `instrument_en_service` passent par `etat.capteur`. GP-170,
  RD-50, FE-700 (OS DATA), indicateurs montrent donc le GPS et le gyro de la fenêtre ; capteur hors service : GP-170
  noir, tirets ou aiguille au zéro ailleurs, comme avant avec un seul GPS.
- `poste/instruments/instrument_openbridge.gd` : pareil pour les onglets GPS et GYRO/COMPASS (noirs si leur capteur est
  hors service).
- `poste/appareils/appareil_navipilot.gd` : page HDG SOURCE à trois touches `GYRO1`, `GYRO2`, `MAG`, bandeau
  « HDG GYRO1/GYRO2/MAG », ligne ROT prise au gyro de la source (celui de la fenêtre si la source est MAG).
- `poste/conning/onglet_pilote.gd` (AUTOPILOT) : trois boutons `GYRO1`, `GYRO2`, `MAG` (77 px de référence chacun, dans
  le même groupe de 264 px), titre de la rose = libellé de la source ; le repli sur `cap_vrai` ne vaut plus que pour
  la vérité (aucune mesure reçue) : sur le flux instruments, il aurait montré le cap de GYRO 1 pour une source GYRO 2
  absente.
- `poste/instruments/vitrine_instruments.gd` : mesures d'exemple aux clés `gps1`, `gyro1`, variante « hors service »
  qui retire le bon capteur ; `instrument_gps.gd`, `instrument_gyro.gd` : commentaires.
- `Pytheas/bibliotheque/cabines/*.toml` (cinq exemples) : `instruments` aux nouveaux noms (contrat, point 1 : une liste
  écrite ne porte que les nouveaux noms) ; relus par `cabines.lire_configuration` : `gps1, gps2, gyro1, gyro2`, places
  `gps` 1 et `gyro` 1.

## Choix

1. **Traduction en un seul endroit.** Appareils et onglets gardent les codes « gps », « gyro » (sortes d'affichage,
   contrat point 2) ; `EtatNavire.capteur` les traduit vers le capteur de la fenêtre. ECDIS provisoire, prédicteur et
   conning lisent les champs assemblés par le client (`lat`, `cap_vrai`, `vitesse_fond`…), qui viennent désormais du
   GPS et du gyro de la fenêtre : `poste.gd` (`etat_carte_mesure`) n'a pas eu à changer.
2. **Capteur de la fenêtre** : celui de `derniere_affectation` quand la fenêtre est pilotée par le serveur (annonce
   d'écran non « libre ») ; fenêtre libre (ligne de commande, même identifiée au configurateur) : GPS 1, GYRO 1.
3. **NAVIPILOT et AUTOPILOT montrent le cap de la source du pilote**, pas celui du gyro de la fenêtre : le CDU réel
   affiche le cap mesuré par la source choisie (HDG SELECT, notice tableau 2-1). Écart au point 4 du contrat
   (« NAVIPILOT (affichage du cap) ») : **à confirmer par l'agent principal**. Jusqu'à J16 les mesures sont les mêmes ;
   seule change la conduite quand un gyro est hors service.
4. **Libellés** `GYRO1`, `GYRO2`, `MAG` : `docs/recherches/appareils_reels_references.md` § 4 ne donne que la zone
   « HDG SELECT », pas les libellés des sources.
5. **Radar** : rôle encore « à venir » (J20), rien à faire. **Jumelles** (vue 3D, domaine `rendu3d`) : le relèvement
   gyro prend le cap vrai publié, pas un gyro de place ; inchangé, à signaler à l'agent `rendu3d` si on le veut.
6. **Forme canonique** : `protocole.gd` applique `lire_noms_instruments` dans ses lecteurs canoniques, alors que
   `lire_message` (Python) garde les chaînes reçues. Les deux formes diffèrent donc pour un message aux anciens noms
   (jamais envoyé par un serveur 0.31.0, aucune trame d'exemple). Gardé tel quel (l'agent instructeur peut s'y appuyer) ;
   à trancher à la relecture.
7. RD-50, conning et ECDIS montrent plusieurs capteurs : un GPS hors service n'éteint pas tout l'écran (tirets, pas de
   navire propre), comme aujourd'hui avec un seul GPS.

## Vérifications (sorties réelles)

- `"$GODOT_PYTHEAS" --headless --path Phileas --import` : code 0, aucune erreur. `--check-only` sur les 12 scripts
  touchés ou dépendants : 0 erreur.
- `pytest tests/noyau/test_protocole.py tests/noyau/test_depot.py` : `439 passed in 1.21s`
  (`test_constantes_communes_identiques` compris). Suite rapide `pytest -q -m "not lent" -p no:cacheprovider` :
  `2406 passed, 166 deselected, 4 xfailed in 272.16s` (l'échec attendu à l'étape 1 sur les constantes a disparu).
- Trames d'exemple communes relues par `nmea.gd` (script hors projet, mêmes contrôles que
  `test_trame_d_exemple_relue_a_ses_mesures`) : `BILAN 17 trames, 0 en écart` (`gps2_450`, `gyro2_450`, `tous_brut`
  compris).
- Serveur réel (`--scenario essai_eflexer_petits_fonds`, ports libres, `--sans-journaux --sans-nmea`, arrêté par son
  PID 19348), postes sans écran 8 s : conning, gp170, navipilot, rd50, indicateurs, gps, gyro, pilote, ecdis, fe700,
  fa170, ds80, « gp170,navipilot,rd50 », vue_conning, tout_en_un : `SCRIPT ERROR au total : 0`, chaque bilan
  `connecte=true … erreurs=0`.
- Captures (`D:\CLAUDE_CODE\_SIMU\captures\capteurs_doubles\`), serveur réel en préparation (PID 20624, arrêté par son
  PID), poste instructeur simulé : instruments du navire `gps2, gyro2, magnetique, loch, sondeur, anemometre,
  clinometre, ais` (GPS 1 et GYRO 1 hors service), six fenêtres libres placées par `configurateur disposer` puis
  `basculer` en simulation, afficheurs GP-170 allumés, pilote mis sur `gyro2` ; fenêtres 1600 × 900 fermées seules,
  0 SCRIPT ERROR, `erreurs=0` :
  - `gp170_sur_gps2_gps1_hors_service.png` : position, SOG 12,0 kn, COG 090,0°, date et heure : affiche ;
  - `gp170_sur_gps1_hors_service.png` : écran noir, afficheur allumé (voyant vert) : capteur hors service ;
  - `navipilot_sur_gyro2_gyro1_hors_service.png` : « HDG GYRO2 », cap 090.0° ;
  - `autopilot_sur_gyro2_gyro1_hors_service.png` : GYRO1 / GYRO2 (éclairé) / MAG, rose titrée GYRO2 à 090.0° ;
  - `ecdis_sur_gps2_gyro2.png` : navire propre, prédicteur et vecteur ; `ecdis_sur_gps1_gyro1_hors_service.png` :
    carte sans navire propre ;
  - `navipilot_page_hdg_source.png` (rendu hors serveur, page de menu non atteignable sans clic) : touches GYRO1,
    GYRO2 (vidéo inverse), MAG.
  Regardées : rien d'anormal. Les captures du poste instructeur (liste des instruments, choix GPS/Gyro) sont celles de
  l'étape 2 bis (agent instructeur), déjà dans le même dossier.
- Remarque côté serveur : deux réglages `pilote` dans le même pas (`gyro2`, puis `gyro1` hors service) : l'accusé du
  second annonce `gyro1` (état prévu calculé sur le dernier instantané, avant le premier réglage) ; l'état publié
  ensuite est bien `gyro2` (NAVIPILOT). Sans effet sur le poste.

## À essayer par ETDEL

- Configurateur : une place sur GPS 2 / GYRO 2, puis GPS 1 ou GYRO 1 hors service à la préparation : GP-170, onglets
  GPS et GYRO, conning, ECDIS provisoire de cette place et d'une place restée sur 1.
- NAVIPILOT (MENU jusqu'à HDG SOURCE) et AUTOPILOT : GYRO1, GYRO2, MAG au doigt ; source hors service : passage
  refusé, HDG FAIL. Dire si le cap affiché doit être celui de la source (choix 3) ou celui du gyro de la place.

## Pour l'agent principal

- `docs/20_instruments.md` : § 6.8 NAVIPILOT « source HDG GYRO/MAG » → « HDG GYRO1, GYRO2 ou MAG » ; § 6.9 onglet
  AUTOPILOT « source GYRO ou MAG » → « GYRO1, GYRO2 ou MAG » ; § 6.4 Données : « position du GPS ; cap du gyro » → « du
  GPS et du gyro de la place ».
- Choix 3 et 6 à trancher.

## Références

### Documents utilisés
- `.claude/taches/deux_gps_deux_gyros.md` (contrat commun) ; `.claude/taches/journal/deux_gps_deux_gyros_serveur.md`.
- `docs/00_cadre.md` § 4.4, § 4.7 ; `docs/20_instruments.md` § 6.4 à 6.10 ; `docs/50_postes.md` § 11.8, § 11.9, § 11.11.
- `pytheas/commun/PROTOCOLE_RESEAU.md` (0.31.0), `pytheas/commun/nmea.py`, `pytheas/commun/exemples_nmea/`.
- `docs/recherches/appareils_reels_references.md` § 4 (NAVIPILOT 4000, notice 5001916 Rev B, tableau 2-1).

### Documents utiles
- `docs/90_organisation.md` § 14 et § 15 (J16 : capteurs sur mesures, mesures séparées par capteur).
- Scripts d'essai hors projet : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\e2e7763c-28dd-4a3e-ab58-77b6f17ef060\scratchpad\capteurs\`
  (`relire_nmea.gd`, `fumee.py`, `captures.py`, `navipilot_source.gd`).
