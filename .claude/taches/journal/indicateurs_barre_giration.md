<!-- ETDEL © 2026 — journal de la tâche indicateurs_barre_giration (agent interface) -->
# Indicateurs d'angle de barre et de giration : rapport

Rôle `indicateurs` fait, pas de commit : un cadran à aiguille par safran, la giration au milieu (E-Flexer : PORT RUDDER, RATE OF TURN, STBD RUDDER ; un seul safran : RUDDER, RATE OF TURN). C'est un onglet regroupable comme les autres appareils, proposé à l'écran d'accueil (« Barre et giration ») et au configurateur (« Indicateurs barre et giration »). Il est embarqué dans Phileas Instruments et l'APK : l'export prend toutes les ressources de `poste/appareils/` et le rôle n'est pas dans `ROLES_VUE`.

## Fichiers (`D:\CLAUDE_CODE\_SIMU\Phileas\`)
- **Nouveaux** : `poste/appareils/appareil_indicateurs.gd` (+ `.gd.uid` créé par l'import) et `appareil_indicateurs.tscn`.
- `reseau/protocole.gd` : constante `APPAREIL_INDICATEURS`, ajoutée à `APPAREILS`, `FENETRES` et `FENETRES_ONGLETS`.
- `poste/conning/conning_onglets.gd` : titre d'onglet « RUDDER / ROT ».
- `poste/accueil.gd` : case « Barre et giration ».
- `instructeur/configurateur/modele_cabine.gd` : `ONGLETS_LIBRES` et `LIBELLES_ONGLETS`.
- `poste/appareils/appareil_rd50.gd` : `_arc_bord` est partagé. Deux paramètres facultatifs ont été ajoutés : `ouverture` (60° par défaut ; au-delà de 90°, cadran rond centré) et `pas_fin` (petites graduations, 0 par défaut). Avec les valeurs par défaut, les calculs sont les mêmes qu'avant. La page barre et giration du RD-50 a été capturée et vérifiée : arc de 120°, inchangé. `appareil_rd33.gd` n'a pas été touché (il ne se sert pas de `_arc_bord`).

## Source de l'aspect
- **Piste Sperry abandonnée** : les pages de Sperry Marine renvoient 404 et sa notice n'existe que sur un site tiers, que la règle du § 0 de `appareils_reels_references.md` interdit d'exploiter.
- **Retenu** : les fiches techniques publiques de **Marine Data Systems** (Newport, île de Wight) :
  - **MD77RDI** *Dial Rudder Angle Indicator*, fiche v06r01, 2018 ;
  - **MD77ROT** *Dial Rate of Turn Indicator*, fiche v06r01, 2018.

  Elles donnent le texte, la photo du MD77RDI et le plan coté du MD77ROT. Lues dans les copies d'un distributeur (redimec.com.ar) ; Elcome refuse les accès automatiques. Rien n'est enregistré dans un dépôt. La source est citée en tête du script, sans logo.
- **Ce qui vient des fiches** :
  - façade noire de 144 mm (RAL 9005), cadran de 118 mm, fond noir, graduations blanches rétroéclairées ;
  - barre graduée de 1° en 1°, chiffrée tous les 10°, rouge à bâbord, vert à tribord ;
  - giration graduée de 1 °/min en 1 °/min : 30 °/min mesurés pour une pleine échelle de 35 ;
  - variante MD77ROT120 (0-120 °/min) ;
  - bandeau tactile avec réglage, TEST, voyants et éclairage ▲▼ du fond et de l'aiguille ;
  - gradation à distance (0-24 V), d'où un réglage commun à tous les boîtiers ;
  - aucune valeur en chiffres ;
  - perte des données : aiguille verticale vers le bas, éclairage du cadran clignotant (MD77ROT), voyant rouge clignotant.

## Choix (sans réponse possible)
1. **Zéro en haut**, comme le demande la tâche, sur le modèle du MD77ROT (titre et unité au bas du cadran, sur le bandeau). Le MD77RDI réel a le zéro **en bas**. Sur données perdues, l'aiguille descend donc hors de l'échelle, comme sur le MD77ROT. Sur le MD77RDI elle monte, ce qui ici la mettrait sur le zéro : ce serait faux.
2. **Échelle de barre** : jusqu'à la barre maximale du navire arrondie aux 5° au-dessus. Cela donne 45° pour l'E-Flexer et la Côte d'Opale (comme le MD77RDI), 35° pour les autres. Pleine échelle à ±130° du zéro, relevé sur le plan coté (ESTIME).
3. **Échelle de giration** (ESTIME) : le MD77ROT n'a pas de bouton d'échelle, il existe en deux modèles, donc pas de bouton ici.
   - **0-120 °/min** (MD77ROT120 : graduation de 5 °/min, chiffres tous les 20, non publiés) : navires à deux safrans (ferries, rouliers, qui manœuvrent sans remorqueur) et navires de moins de 200 m de Lpp. Concerne les E-Flexer, ferries, Coraggio, Blandine Delmas, transporteur K, chalutiers et maquettes.
   - **0-30 °/min**, pleine échelle 35 (MD77ROT, minimum de l'OMI, A.526(13)) : grands navires à un safran. Concerne le KVLCC2, le VLCC, le Panamax, l'Elance et le Marco Polo.
4. **Mesures seules** :
   - barre : phrase RSA par safran (`mesures.barre.barres`, dans l'ordre des safrans, la source du RD-50) ;
   - giration : `mesure("gyro", "rot")`.

   Gyro absent ou hors service, ou RSA perdue : aiguille vers le bas et voyant rouge clignotant ; pour la giration, l'éclairage du cadran clignote aussi, de crépuscule et de nuit seulement (de jour, c'est la lumière ambiante qui éclaire le cadran).
5. **Gradation** :
   - roue dentée : jour, crépuscule, nuit (contenu du mode de réglage non publié, ESTIME) ;
   - ▲▼ : luminosité ;
   - un seul réglage pour tous les boîtiers ;
   - à l'ouverture, nuit, comme les autres appareils.

   Les touches ✓ et TEST sont dessinées, sans effet. Il n'y a ni interrupteur ni afficheur : l'appareil est toujours sous tension, comme le NAVIPILOT.
6. **Disposition** : les boîtiers côte à côte sur une console. La façade fait environ 3:1 avec trois cadrans et 2:1 avec deux. Dans une fenêtre large et peu haute, les cadrans prennent toute la hauteur (vérifié à 1920 × 540).
7. **Aiguille rouge**, d'après la photo du MD77RDI. Disque central gris sans logo.

## Vérifications
- `godot --headless --path Phileas --import` : code 0, aucune erreur. `--check-only` sur les 7 scripts touchés : 0 erreur.
- Serveur réel avec la commande de la tâche (`essai_eflexer_petits_fonds.toml`, `--port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier` temporaire). Phileas sans écran 8 s dans les rôles `indicateurs`, `tout_en_un`, `indicateurs,rd50,rd33,mosaique` et `conning` : 0 « SCRIPT ERROR », `connecte=true erreurs=0`.
- Serveurs d'essai sur des scénarios temporaires du scratchpad, effacés depuis :
  - E-Flexer, barre 20° tribord à 12 nœuds ;
  - E-Flexer sans gyro ;
  - porte-conteneurs Elance, barre 20° à 8 nœuds. Le KVLCC2 a été refusé au départ : 13,1 m d'eau pour 20,8 m de tirant d'eau.
- Chaque serveur a été arrêté **par son PID seulement** (`taskkill /PID n /T /F`). Sans /F, Windows refusait d'arrêter l'enfant python. Seuls ce python et son conhost ont été arrêtés. Plus aucun processus d'essai ne tourne.
- **Captures** dans `D:\CLAUDE_CODE\_SIMU\captures\indicateurs\` : fenêtre 1600 × 900 qui se ferme seule (`--capture`, `--quitter-apres`), de nuit (réglage à l'ouverture) :
  - `eflexer_nuit.png` : barre 20° tribord sur les deux safrans, giration d'environ 38 °/min sur l'échelle de 120 ;
  - `un_safran_nuit.png` : Elance, RUDDER à 20° tribord, giration d'environ 8 °/min sur l'échelle de 30 ;
  - `eflexer_sans_gyro_nuit.png` : giration sans données, aiguille vers le bas, cadran éteint dans la phase du clignotement, voyant rouge allumé.

  Captures de contrôle, non gardées : jour, fenêtre de 1920 × 540, RD-50 à la page barre et giration.

## Ce qui n'allait pas sur les captures, corrigé
- PORT et STBD chevauchaient les chiffres 20 (barre) et 40 (giration 120) : placés plus près du centre, au-dessus du disque.
- De jour, le reflet de la vitre de la classe de base couvrait la console en biais : supprimé, chaque boîtier ayant sa propre vitre.
- Le voyant rouge s'éteignait avec l'éclairage du cadran : il clignote maintenant hors du clignotement du cadran.

## Ce qui reste
- **À essayer par ETDEL** :
  - écran de plafond large en fenêtre entière (`--role indicateurs`) ;
  - lecture de nuit et gradation (roue dentée, ▲▼) ;
  - giration de l'E-Flexer en manœuvre de port sur l'échelle de 120 °/min ;
  - le choix « zéro en haut » face au MD77RDI réel (zéro en bas) ;
  - les touches sur tablette (petites, mais zones d'appui de 40 px).
- **À reporter dans les documents** (hors de mon périmètre, pour l'agent principal) :
  - § 6.8 de `docs/20_instruments.md` : rôle `indicateurs` dans la liste d'intégration et un paragraphe de description ;
  - `PROTOCOLE_RESEAU.md` : `indicateurs` dans `APPAREILS`, `FENETRES` et `FENETRES_ONGLETS` (déjà dans `protocole.py`).
- **Questions ouvertes proposées, avec leur défaut** :
  1. Zéro en haut, ou en bas comme le MD77RDI ? Défaut : en haut (demande d'ETDEL).
  2. Règle de l'échelle de giration ? Défaut : 120 °/min pour deux safrans ou Lpp < 200 m, 30 °/min sinon. On pourrait la mettre dans la fiche du navire.
- **Remarque hors tâche** : l'arc ROT du RD-50 a une échelle fixe de ±30 °/min (`ROT_ECHELLE`, ESTIME). L'E-Flexer à 12 nœuds, barre 20°, la dépasse (36,9 °/min lus) et l'aiguille reste en butée.

## Références
### Documents utilisés
- Marine Data Systems Ltd. — *MD77RDI Dial Rudder Angle Indicator*, fiche technique v06r01 (2018) ; *MD77ROT Dial Rate of Turn Indicator*, fiche technique v06r01 (2018) ; marine-data.co.uk (copies lues chez le distributeur Redimec, redimec.com.ar).
- OMI — résolution A.526(13), *Performance standards for rate-of-turn indicators* (échelle linéaire d'au moins ±30 °/min, graduée de 1 en 1).
- `docs/00_cadre.md`, `docs/90_organisation.md`, `docs/20_instruments.md` (§ 6.2, § 6.5, § 6.8), `docs/50_postes.md` (§ 11.8, § 11.9), `docs/recherches/appareils_reels_references.md` (§ 0, § 3, § 4.1).
- Code : `Phileas/poste/appareils/appareil.gd`, `appareil_rd50.gd`, `appareil_rd33.gd`, `reseau/nmea.gd` (RSA), `reseau/protocole.gd`, `poste/conning/conning_onglets.gd`, `poste/applications.gd`, `export_presets.cfg` ; `Pytheas/pytheas/commun/protocole.py` (`APPAREIL_INDICATEURS`), `pytheas/commun/bibliotheque.py` (scénarios), `navires/*/navire.toml` (Lpp, safrans, barre maximale).

### Documents utiles
- Sperry Marine — *Rudder Angle Indicator System*, notice 05014-0128-01 (2017), non publique chez le constructeur.
- IEC 62288 (présentation des informations de navigation) ; ISO 20673 (indicateurs d'angle de barre).
