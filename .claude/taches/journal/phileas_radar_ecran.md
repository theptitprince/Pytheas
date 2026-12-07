<!-- ETDEL © 2026 — rapport : écran Phileas Radar, première version sans ARPA (J20, 0.39.0) -->
# Écran Phileas Radar, première version (sans ARPA) — rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas`, branche `chantier/radar`, rien de commité. Serveur lancé depuis `chantiers\radar` (lecture seule), arrêté par son PID seulement (`taskkill /PID <lanceur> /T /F`).

## Fichiers
- Nouveaux, `poste/radar/` :
  - `video_radar.gd` : réception UDP dans un fil dédié, une seule fonction `decoder()`, image polaire 2 048 × 1 024 en R8 mise à jour rayon par rayon, masque des lignes neuves ;
  - `ecran_radar.gd` : écran, souris, envoi du message `radar` ;
  - `traitement_radar.gdshaderinc` : STC, FTC, AUTO, gain, 8 niveaux ;
  - `traite.gdshader`, `trainees.gdshader`, `ppi.gdshader`.
- Modifiés, radar seulement :
  - `reseau/protocole.gd` : `REGLAGES_RADAR`, `PORT_VIDEO_DEFAUT`, `radar()` ;
  - `reseau/client_pytheas.gd` : `envoyer_radar()` ;
  - `poste/arguments.gd` : `--port-radar` et `--radar-essai` (essais et captures) ;
  - `poste/poste.gd` : rôle disponible, écran posé sur la carte, mesures transmises, aide F1 réduite ; `role_a_venir` et la couverture « à venir » sont retirés ;
  - `poste/accueil.gd` et `instructeur/configurateur/modele_cabine.gd` : le radar n'est plus « à venir ».

## Choix et sources

### Chaîne d'affichage (GPU)
- L'image brute est retraitée sur la carte graphique, **lignes reçues seulement**, dans deux SubViewports polaires jamais effacées (sauf changement d'échelle ou de présentation) :
  - niveau traité ;
  - instant du dernier écho, sur 24 bits en centisecondes de temps simulé.
- Le PPI convertit le polaire en rond et prend le plus fort des cases couvertes par un pixel (les petits échos restent visibles aux grandes échelles).
- Un réglage changé s'applique au passage de l'antenne, comme sur l'appareil.

### Lois et constantes
Tout est commenté dans `traitement_radar.gdshaderinc`.
- **Bruit moyen** : −2,507 dB (−10γ/ln 10, puissance exponentielle). Mesuré sur 400 rayons réels : −2,1 dB.
- **Gain** :
  - seuil de 45 dB (gain 0) à −5 dB (gain 1), dynamique de 30 dB sur 8 niveaux (BME Ship's Manual p. 1-12) — ESTIME ;
  - gain par défaut 0,85 : 1,5 % des cases de bruit allumées en théorie, 1,3 % mesuré. C'est le « léger chatoiement » d'UG 3.13.
- **STC (SEA)** :
  - loi 30·log10(R_stc/R), fouillis en R⁻³ (Skolnik 2001, chap. 7) ;
  - SEA règle R_stc de 0 à 6 NM, plafond de 50 dB — ESTIME ;
  - 8 NM effaçaient les côtes à 3 NM dès SEA 60 %, d'où 6 NM.
- **FTC (RAIN)** : log-FTC (Skolnik, chap. 7). On retranche RAIN × l'excès sur le bruit de la moyenne des cases précédentes, sur 150 m (τ = 1 µs), de 1 à 32 cases — ESTIME.
- **AUTO** :
  - seuil adaptatif CA-CFAR (Finn et Johnson 1968) sur la vidéo logarithmique : 16 cases de référence et 2 de garde de chaque côté, retranchement plafonné à 20 dB pour garder les côtes — ESTIME ;
  - SEA et RAIN sont grisés en AUTO ; le gain est gardé à part en MAN et en AUTO (UG 3.13).
- **Traînées** :
  - SHORT et LONG aux durées du tableau de la note, selon l'échelle, sur le temps simulé : figées en pause ;
  - écho allumé à partir du niveau 2/7 ; traînée qui part du niveau 2/7 et s'éteint linéairement — ESTIME ;
  - libellé « R TRAILS » (mouvement relatif).
- **Cercles fixes** : 0,05 × 5, 0,1 × 5, 0,25 × 3, 0,25 × 6, 0,5 × 6, 1 × 6, 2 × 6, 4 × 6 NM — ESTIME, table usuelle de la CEI 62388, non relue.
- **Impulsions** :
  - SP, MP et LP selon UG 3.6, rangées sur les six du FAR-2127 du serveur — ESTIME ;
  - un changement d'échelle renvoie l'impulsion automatique (0) ;
  - la case affiche le code de l'impulsion réellement reçue dans la vidéo.
- **Couleurs** :
  - mesurées sur les images d'ETDEL : écritures vertes (95, 189, 95), échos jaunes (255, 255, 60), barres grises (128, 128, 128) ;
  - EBL et VRM blancs tiretés ; HDG rouge en défaut (UG 4.2) ;
  - palettes DAY 1,0, NIGHT 1 0,7, NIGHT 2 0,45, NIGHT 3 0,28 — ESTIME.
- **Police** : Consolas grasse — ESTIME.

### Commande à la souris (UG 2.6–2.11)
- **Clics** :
  - clic gauche : choisir ou basculer ;
  - clic droit : annuler un réglage, ou ouvrir la liste de BRILL (DAY, NIGHT 1–3) ;
  - BRILL au clic gauche : NIGHT 1 → 2 → 3 → 1.
- **Barres GAIN, RAIN, SEA** : clic sur le libellé (il passe en jaune), puis souris horizontale (200 unités = 100 %) ou molette (2 %), puis clic pour valider.
- **EBL et VRM** :
  - clic sur le nom : en service ou OFF (défauts 5°/355°, 2,5/4,5 NM) ;
  - clic sur la valeur : la ligne ou le cercle suit le curseur dans le PPI, clic pour valider ;
  - on peut aussi les saisir et les tirer directement dans le PPI (à moins de 6 unités du trait).
- **Autres** : HL tenu masque la ligne de foi et les synthétiques (UG 3.9) ; case survolée encadrée de blanc ; curseur en croix ; lecture distance et relèvement (T avec le gyro, sinon R) dans la case du bas à droite.

### Mesures et présentation
- **Mesures** : HDG du gyro (`cap_vrai`), SOG et COG du GPS (source NAV ; COG effacée sous 1 nœud), pris du flux instruments et NMEA de la cabine ; tirets si l'instrument manque.
- **H UP** : échelle de relèvements relative, avec la ligne de foi sur 000 (comme le PCBME). Les relèvements vrais passent par le gyro.
- **N UP** :
  - refusé sans gyro ; retour en H UP après 5 s sans cap — ESTIME ;
  - chaque rayon est tourné du cap qu'il porte ; la ligne de foi suit ce même cap.

### Émission
- Veille au démarrage.
- L'état complet de l'émetteur est envoyé dès que la fenêtre suit un navire, et à chaque reconnexion.
- En veille : PPI vide et « STANDBY » ; ni cercles ni ligne de foi.

## Vérifications
- **Import et analyse** : `godot --headless --path chantiers\radar_phileas --import` : 0 erreur ; `--check-only` des 8 scripts touchés : 0 erreur ou avertissement.
- **Décodeur** comparé à `video.py` sur 400 datagrammes réels : 0 écart. Champs comparés : en-tête complet, somme des cases, première et dernière case. Un datagramme mal formé est rejeté.
- **Commande à la souris** (événements simulés, sans serveur) : 21 contrôles sur 21 (échelles, émission, barres, annulation, AUTO, EBL et VRM, N UP refusé sans gyro, BRILL, HL, traînées, impulsions).
- **Bout en bout** : clic sur « + » depuis l'écran, la vidéo reçue passe de 6 à 12 NM en 110 ms ; STBY : 0 rayon reçu en 2 s.
- **Lancements réels** : 0 « SCRIPT ERROR » sur environ 20 lancements, `connecte=true erreurs=0`.
  - Images par seconde, vsync coupé, gl_compatibility : 230 à 250 à 1 600 × 900 (minimum 200 sur une seconde), 245 à 1 280 × 1 024.
- **Défaut trouvé et corrigé** :
  - le serveur envoie 82 rayons d'un coup (88 Ko) toutes les 0,1 s, plus que le tampon UDP de Windows ;
  - environ 12 % des rayons étaient perdus, ce qui faisait des secteurs noirs ;
  - un fil de réception dédié corrige cela : 9 831 rayons reçus en 12 s (819/s, tous).
- **Captures** dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\` :
  - `ppi_3nm_day`, `ppi_12nm_day`, `ppi_3nm_night1`, `ppi_12nm_night1` ;
  - `gain_fort_3nm`, `gain_faible_3nm` ;
  - `trainees_long_1_5nm` (75 s) ;
  - `ebl_vrm_6nm`, `nord_haut_6nm`, `veille`, `ecran_1280x1024` ;
  - avec vent de 25 nœuds et pluie 0,5 (scénario temporaire) : `vent_pluie_3nm_sans_reglage`, `vent_pluie_3nm_sea_rain`, `vent_pluie_3nm_auto` ;
  - `comparaison_reference.png` : PCBME à gauche, Phileas à droite.
- **Corrigé après comparaison** :
  - secteurs noirs (rayons perdus) ;
  - chiffres de l'échelle chevauchés par les cases du haut à gauche ;
  - « 6.0 NM » devenu « 6 NM » ;
  - cercles pâles passés en vert plein ; cercle du bord de la vidéo ajouté ;
  - N UP perdu au démarrage, avant la première mesure du gyro ;
  - STC trop profond.

## Écarts avec l'image de référence
- Absents comme prévu par la tâche : touches et cases hors de cette version, et la place de l'ARPA (VECTORS, CPA/TCPA, TARGET) laissée vide dans la colonne. OWN POSITION est aussi absente : elle n'est pas dans la liste.
- Cases à simple filet vert ; le BME a un filet double, en relief.
- Police à chasse fixe du système, plus ronde que celle du BME (bitmap).
- Échos plus lisses et plus vifs que les pixels jaune olive du PCBME : la vidéo est fine et convertie au pixel.
- Graduations en traits ; le PCBME a des points fins.

## Questions (avec leur défaut)
1. **Chauffe de 3 min** à la mise en marche (UG 2.3) et **ACCEPT** avant STBY. Défaut : ni l'une ni l'autre ; bascule directe.
2. **Référence des EBL** : T ou R au choix, comme sur l'appareil ? Défaut : T si le gyro est là au moment de la pose, sinon R, sans bascule.
3. **Rythme d'envoi des rayons** : le serveur pourrait les étaler au lieu d'envoyer des lots de 88 Ko (Wi-Fi, PC lents). Défaut : lots tels quels, fil de réception côté client.
4. **Lois et constantes ESTIME du traitement** (gain, R_STC_MAX 6 NM, FTC 150 m, AUTO 16/2 cases plafonné à 20 dB, palettes) : à régler à l'œil par ETDEL, sur le vrai monde de Le Havre ? Défaut : valeurs actuelles.
5. **Réglages de l'écran gardés** d'une ouverture à l'autre (palette, gain, cercles) ? Défaut : non, valeurs par défaut à chaque ouverture.

## Pour l'agent principal
- **Application Phileas Radar** : `poste/applications.gd` n'est pas dans le périmètre de cette tâche et n'a pas été modifié. Il y faut une application `radar` : fonction d'export `radar`, seul rôle admis `radar`, rôle par défaut `radar`, sans 3D. Sans elle, l'exécutable `radar` se comporte comme le projet complet.
- **Phileas Instruments** propose aussi le rôle radar à l'accueil. Le rôle `radar` n'est pas parmi `ROLES_VUE`, donc il revient à Phileas Instruments.
- **Forme canonique** : la lecture du message `radar` n'est pas ajoutée dans `protocole.gd`, faute de trame d'exemple `pytheas/commun/exemples_protocole/radar.json`. Seul l'envoi est écrit.
- **Documents à mettre à jour** : `docs/50_postes.md` § 11.4 (« la fenêtre dit à venir » n'est plus vrai) ; `docs/20_instruments.md` § 6.3 (traitement d'affichage, choix ci-dessus) ; notice du radar (`--port-radar` côté Phileas) ; constantes du protocole (`radar` n'est plus « à venir »).

## Ce qu'ETDEL doit essayer
- Lancer le serveur avec `--radar ferry_eflexer` (vidéo vers `127.0.0.1:47302`), puis Phileas avec `--role radar --navire propre`, ou le rôle Radar de l'écran d'accueil.
- Gestes à essayer :
  - TRANSMIT, puis RANGE + et − ;
  - GAIN, puis SEA et RAIN par vent fort ;
  - MAN et AUTO ;
  - EBL et VRM, posés et tirés ;
  - HL tenu, H UP et N UP, TRAILS, BRILL.
- Dire ce qui ne va pas dans le réglage des barres et dans l'aspect du fouillis traité.

## Références
### Documents utilisés
- `docs/recherches/radar_bridgemaster_e.md` ; Sperry Marine, *BridgeMaster E Radar User Guide* 65800010A-6 (UG) et *Ship's Manual* 65800010B (p. 1-12, d'après la note).
- Images d'ETDEL : `docs/references_visuelles/radar_sperry_bridgemaster_e_ecran.png`, `radar_sperry_bridgemaster_e_pcbme.jpg`.
- `chantiers\radar\pytheas\commun\PROTOCOLE_RESEAU.md` (§ 5 `radar`, § 7 « vidéo radar ») ; `pytheas/serveur/capteurs/radar/video.py`, `antenne.py` ; `installation/NOTICE_RADAR.md` ; `.claude/taches/journal/radar_provisoire.md`.
- Skolnik M. I., *Introduction to Radar Systems*, 3e éd., 2001, chap. 7 (fouillis de mer, STC, log-FTC).
- Finn H. M., Johnson R. S., *Adaptive detection mode with threshold control as a function of spatially sampled clutter-level estimates*, RCA Review 29, 1968.
- `docs/00_cadre.md`, `docs/90_organisation.md`, `docs/20_instruments.md` (§ 6.3, À faire 0.39.0), `docs/50_postes.md` (§ 11, § 11.4).

### Documents utiles
- CEI 62388 (cercles fixes, présentation) ; OMI MSC.192(79).
- `.claude/taches/radar_fouillis.md` (fouillis côté serveur, en cours en parallèle).
