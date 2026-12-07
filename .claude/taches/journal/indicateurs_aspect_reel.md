<!-- ETDEL © 2026 — journal de la tâche indicateurs_aspect_reel (agent interface) -->
# Indicateurs de barre et de giration, aspect réel : rapport

Le rôle `indicateurs` est redessiné d'après les deux images d'ETDEL du 14/11/2026. Côte à côte avec les images, l'aspect est « comme sur l'image » aux écarts près listés plus bas. Aucun commit.

## Fichiers (`D:\CLAUDE_CODE\_SIMU\Phileas\`)
- `poste/appareils/appareil_indicateurs.gd` : réécrit. Il hérite désormais directement de `appareil.gd` (`const APPAREIL := "indicateurs"`) et non plus du RD-50, dont il n'utilise plus rien.
  - **Retirés** : bandeau tactile (roue, coche, TEST, ▲▼, voyants), titres PORT/STBD RUDDER, règle d'échelle 30/120, échelle de barre selon le navire, clignotement de panne.
- `poste/appareils/appareil_rd50.gd` : `_arc_bord` est revenu à sa version d'avant 7080fc6 (sans `ouverture` ni `pas_fin`). Le fichier est identique octet pour octet à `7080fc6^` (`git diff 7080fc6^` vide) : l'aspect du RD-50 n'a pas changé.
- `appareil_indicateurs.tscn` : inchangé (même script).

## Choix
1. **Cotes et couleurs relevées sur les images** (pixels, rapportés au boîtier DIN de 144 mm de la fiche MD77RDI). Elles sont marquées « mesure sur l'image d'ETDEL » dans le code.
   - **Barre** :
     - zéro en bas, ±45° à ±122,5° du zéro (graduations de 10° tous les 27,2° sur l'image) ;
     - rayon extérieur 56,5 mm ; bande de 0,9 à 1 rayon, rouge (#d6341a) à bâbord, verte (#70ba33) à tribord, rayée de jaune de degré en degré ;
     - traits de 5° et de 10° prolongés vers l'intérieur ;
     - trait du zéro entre les deux bandes ; trait de 45° sur le noir, après la fin de la bande (comme sur l'image) ;
     - chiffres jaunes (#e0e612) à 0,68 rayon ; « Rudder Angle », « Degrees », « PS » rouge, « SB » vert ;
     - aiguille blanche, moyeu gris (#343334, 0,156 rayon), triangle gris en bas à gauche.

     L'effet « rouge vers orange » de l'image vient des rayures jaunes sur le rouge : la bande, elle, est d'un rouge uniforme (relevé). Elle est dessinée ainsi.
   - **Giration** :
     - zéro en haut, ±90 °/min à ±120° du haut. **Mesuré : environ ±120°, pas ±135°** (fin des traits de 90 relevée entre 118 et 123°) ;
     - rayon 52 mm ;
     - traits jaunes de 2 en 2 °/min, longs tous les 10 ; chiffres 30, 60, 90 ;
     - PORT, STBD, RATE OF TURN, °/min ;
     - aiguille jaune effilée, gros moyeu noir (0,45 rayon).

     « Sperry Marine » n'est pas écrit.
2. **Échelles fixes** pour tous les navires, ±45° et ±90 °/min. L'aiguille bute à 5 % au-delà (ESTIME).
3. **Sans signal** (gyro absent ou hors service, RSA absente) : aiguille au zéro, sans voyant. ESTIME, méthode : un équipage de mesure sans courant revient au zéro sous son ressort de rappel, et les images ne montrent aucun voyant.
4. **Triangle gris** : son rôle n'est pas publié, ESTIME. Il sert de touche tactile de gradation, commune à tous les boîtiers (gradation à distance des fiches MD77).
   - Appui court : luminosité un cran plus bas ; après le plus bas, retour à la plus forte.
   - Appui long : jour, crépuscule, nuit.

   La zone d'appui fait au moins 40 px (classe de base). Le cadran de giration n'a pas de commande : c'est un appareil à aiguille sans touche.
5. **Gradation** :
   - graduations, chiffres et aiguilles rétroéclairés, à la luminosité réglée ;
   - tout le cadran suit la lumière ambiante : 1 de jour, 0,7 au crépuscule, 0,45 de nuit (ESTIME) ;
   - de nuit à l'ouverture, comme les autres appareils.
6. **Police** : Bahnschrift de Windows, étroite et grasse (variable, `wdth` 75, `wght` 700), de type DIN comme sur les deux cadrans. Ailleurs, une police étroite du système (Roboto Condensed, sans-serif-condensed…). ESTIME.
7. **Disposition inchangée** : barre bâbord, giration, barre tribord (E-Flexer) ; barre puis giration avec un safran. Les cadrans de barre sont identiques à l'image (plus de titre PORT/STBD RUDDER).
   - Boîtiers carrés jointifs, 4 mm d'écart (ESTIME), sur une console gris foncé pour que les cadres noirs se détachent.
   - Vérifié à 1920 × 540 : les cadrans prennent toute la hauteur, centrés.
8. **Face de giration** : gris très foncé (#2c2a29, ESTIME d'après la photo prise sous vitre). Cadre noir et bord de vitre plus clair.

## Écarts restants avec les images
- **Polices** : celle du Sperry est mi-grasse, aux chiffres plus larges ; ici, la même DIN étroite et grasse partout. Les chiffres de barre sont d'environ 5 à 10 % plus petits que sur l'image.
- **Photo du Sperry** : reflets et biseau de la vitre, étiquette collée en bas à gauche, léger écrasement vertical dû à la prise de vue. Le dessin est un cercle vu de face ; les textes du bas sont placés comme sur la photo.
- **Bande de tribord** : un peu plus jaune-vert que l'image (anticrénelage des rayures jaunes sur le vert).
- **Aiguilles** : sans amortissement. Elles suivent les états à 10/s, sans mouvement propre d'un équipage à aiguille (hors tâche).

## Vérifications
- **Import et analyse** :
  - `"$GODOT_PYTHEAS" --headless --path Phileas --import` : code 0, aucune erreur (refait après la dernière retouche) ;
  - `--check-only` sur `appareil_indicateurs.gd` : 0 erreur.
- **Serveurs réels** : commande de la tâche, `--port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier` temporaire, sur trois scénarios temporaires tirés de `essai_eflexer_petits_fonds.toml` (scratchpad, effacés depuis) :
  - E-Flexer, barre 20° à 12 nœuds ;
  - le même sans gyro (`instruments` sans `gyro`) ;
  - Elance, un safran, barre 20° à 8 nœuds.

  Chacun a été arrêté **par son PID seulement** (`taskkill /PID <lanceur> /T /F` : le lanceur du .venv, son python enfant et son conhost). Plus aucun processus d'essai ne tourne.
- **Phileas sans écran, 8 s** : rôles `indicateurs`, `tout_en_un` et `indicateurs,rd50,rd33,mosaique`, 0 « SCRIPT ERROR », `connecte=true erreurs=0`. Refait sur `indicateurs` et `tout_en_un` après la dernière retouche.
- **Captures** dans `D:\CLAUDE_CODE\_SIMU\captures\indicateurs\` (fenêtre 1600 × 900, qui remplacent les anciennes) :
  - `eflexer_jour.png` : barre 20° tribord sur les deux safrans, giration d'environ 38 °/min. Le jour a été obtenu par une ligne d'essai provisoire (`eclairage = JOUR` à l'ouverture), retirée ensuite ;
  - `eflexer_nuit.png` : la même, de nuit (réglage à l'ouverture), environ 41 °/min ;
  - `un_safran_nuit.png` : Elance, RUDDER 20° tribord, giration d'environ 5 °/min ;
  - `eflexer_sans_gyro_nuit.png` : aiguille de giration au zéro ;
  - `comparaison_reference_jour.png` : images d'ETDEL à gauche, capture de jour à droite.
- **Itérations face aux images** (cinq captures de jour comparées côte à côte, puis agrandies) :
  - chiffres, titres, PS/SB et textes de giration agrandis ; police passée en grasse ;
  - bande de barre amincie (0,87 → 0,9 rayon), rayures affinées ;
  - fin de bande à 44,2° et trait de 45° détaché sur le noir ;
  - traits de giration affinés, longs traits prolongés jusqu'à 0,78 rayon ;
  - aiguille de giration élargie à la base ;
  - cadre de barre noir avec biseau ; triangle agrandi (9 × 7,6 mm) ;
  - console éclaircie pour détacher les cadres noirs.

## Ce qui reste
- **À essayer par ETDEL** : écran de plafond en fenêtre entière (`--role indicateurs`), le triangle (appui court et long), la lecture de nuit.
- **Fichiers modifiés par un autre que moi** dans Phileas, non touchés : `git status` montre aussi `instructeur/configurateur/configurateur.gd` et `reseau/protocole.gd` (action `supprimer_ecran`), hors de cette tâche.
- **À reporter dans les documents** (agent principal ; `docs/` est hors de cette tâche) :
  - § 6.8 de `docs/20_instruments.md`, rôle `indicateurs` : aspect d'après les images d'ETDEL ; échelles fixes ±45° et ±90 °/min ; zéro en bas pour la barre et en haut pour la giration ; aiguille au zéro sans signal ; triangle de gradation ;
  - les deux questions ouvertes proposées par le rapport précédent (zéro en haut ou en bas, règle de l'échelle de giration) sont tranchées par les images d'ETDEL.
- **Questions ouvertes proposées, avec leur défaut** :
  1. Rôle du triangle gris du MD77RDI ? Défaut : gradation commune (court : luminosité ; long : jour, crépuscule, nuit).
  2. Plaque PORT/STBD sous des cadrans de barre identiques ? Défaut : aucune, comme sur l'image.

## Références
### Documents utilisés
- Images d'ETDEL du 14/11/2026 : `captures/indicateurs/reference_barre_etdel.png` (indicateur d'angle de barre de type Marine Data Systems MD77RDI) et `reference_rot_etdel.png` (indicateur de giration Sperry Marine).
- Marine Data Systems Ltd. — *MD77RDI Dial Rudder Angle Indicator*, fiche technique v06r01 (2018) : boîtier DIN de 144 mm, gradation à distance (lue pour le rapport précédent).
- `.claude/taches/indicateurs_aspect_reel.md` ; `.claude/taches/journal/indicateurs_barre_giration.md`.
- `docs/00_cadre.md`, `docs/90_organisation.md`, `docs/20_instruments.md` (§ 6.8), `docs/50_postes.md`.
- Code : `Phileas/poste/appareils/appareil.gd`, `appareil_rd50.gd`, `poste/habillage.gd`, `poste/arguments.gd`, `poste/commandes.gd` (ordre des safrans) ; `Pytheas/pytheas/commun/bibliotheque.py` (scénarios, `instruments`), `pytheas/commun/protocole.py` (`INSTRUMENTS`).

### Documents utiles
- OMI — résolution A.526(13), *Performance standards for rate-of-turn indicators*.
- IEC 62288 (présentation des informations de navigation) ; ISO 20673 (indicateurs d'angle de barre).
