<!-- ETDEL © 2026 — rapport : Phileas Radar, TX A / TX B, TUNE et AFC, modes de vitesse, défaut du compas, échos en décentré (J20, 0.39.0) -->
# Phileas Radar : émetteurs, accord, vitesse, compas — rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`), rien de commité ; l'option d'essai `glisser` de la passe précédente est gardée. Serveurs d'essai arrêtés par leur PID, fenêtres à `--position -6000,-6000`.

## Fichiers
- `poste/radar/ecran_radar.gd` : interswitch, TUNE et AFC/MAN, modes de vitesse et menu, SET AND DRIFT, défaut du compas, alarmes COMPASS, NAV SPEED, LOG ERROR, fiche CSE/STW ; clés d'essai `emetteur`, `afc`, `accord`, `vitesse`, `manuelle`, `derive`, `panne_gyro`, `vrm_cible`, et `reglage=t/essai:cle:valeur`.
- `poste/radar/video_radar.gd` : octet 6 (rayons d'un autre émetteur ignorés), octet 7 (indicateur d'accord), `changer_emetteur()`.
- `poste/radar/arpa.gd` : `mesures(cap, vitesse, reference)`, la vitesse propre du mode de vitesse.
- `reseau/protocole.gd` et `reseau/client_pytheas.gd` : `emetteur`, `afc`, `accord` ajoutés au message `radar` (facultatifs, null : inchangé).

## Ce qui est fait
1. **TX** :
   - un clic gauche ouvre la liste de l'interswitch, TX A (X) MASTER et TX B (S) MASTER, l'émetteur en service coché ;
   - la bande n'apparaît qu'après un premier choix de l'émetteur (UG 3.4) ;
   - à la bascule : `emetteur` envoyé, vidéo et traînées effacées, puis l'image repart au premier rayon du nouvel émetteur ;
   - pistes ARPA abandonnées : la notice ne dit rien, choix de l'agent (l'antenne change de place).
2. **TUNE et AFC/MAN** (UG 3.16), sous SEA et MAN comme sur le PCBME :
   - la barre grise montre l'octet 7, en émission seulement ;
   - un clic sur AFC/MAN bascule le mode et l'envoie ;
   - en MAN : clic sur TUNE, puis deux barres jaunes (commande en haut, indicateur en bas), réglées à la souris ou à la molette ; clic gauche pour valider, clic droit pour annuler ; pavé en % au clic droit ;
   - `accord` envoyé au plus toutes les 100 ms ;
   - au départ : AFC, accord à 0,5 (ESTIME).
3. **Vitesse** :
   - un clic sur le mode ouvre le menu : MANUAL, NAV (COG et SOG), LOG-W FWD, (2-Axis)STBD, SET AND DRIFT: MANUAL. Seules les sources présentes à bord y figurent ; une valeur non valide est en rouge ; la ligne survolée est en jaune ;
   - STW en mode eau, la case COG reste vide ; SOG en NAV ou avec une dérive saisie, « DRIFT » orange sous le mode ; COG en tirets sous 1 kt ;
   - en LOG-W sans dérive, la vitesse affichée est la composante avant (UG 4.6) ;
   - MANUAL : de 0 à 75 kt, au clic puis à la molette ou à la souris, ou au pavé ;
   - SET AND DRIFT : SET puis DRIFT au même pavé ; CANCEL les remet en tirets ; choisir NAV les efface.
4. **ARPA** :
   - l'estime et les vecteurs vrais suivent la vitesse du mode ; la fiche dit COG/SOG ou CSE/STW ;
   - à un changement de référence (mode, vitesse MANUAL, dérive, validité), les cibles passent dans le nouveau repère : leur vitesse prend l'écart des vitesses propres, sans saut du mouvement relatif ;
   - le TM et le Max View suivent la route du mode ; le TM est permis avec le loch.
5. **HDG** :
   - rien au clic ;
   - défaut du compas : dernier cap en rouge et alarme COMPASS ; retour en H UP 60 s après le début du défaut (au lieu de 5 s), le TM passant en RM(T) ;
   - les cibles sont abandonnées après 1 min, comme avant (UG 7.10).
6. **Échos en décentré** : fait sur le serveur du chantier `radar`, dans l'état de son rapport (fichiers antérieurs à mes essais). Résultats ci-dessous.

## Écarts à la notice
- **SET AND DRIFT** : se saisit dans tout mode (notice) et ne s'applique qu'en mode eau (tâche).
- **Ce que la notice ne précise pas** (choix de l'agent) :
  - l'estime de l'ARPA en LOG-W prend les deux axes du loch ;
  - priorités des alarmes (ESTIME) : COMPASS > CPA/TCPA > LOST TARGET > NAV SPEED = LOG ERROR > TRACKS FULL > TM RESET ;
  - DRIFT borné à 20 kt (ESTIME).
- **Non faites** : l'alarme MOTION MODE et le message POSITION.
- **Image en N UP pendant la minute de défaut** : elle reste orientée par le cap porté par les rayons (choix d'architecture antérieur), au lieu d'un cap figé.
- **Bandes des émetteurs** : TX A en X, TX B en S, codé en dur ; Phileas ne lit pas `[[radars]]`.

## Résultats des contrôles
- **Import** : `--import` et `--check-only` des 5 scripts, 0 erreur ; 0 SCRIPT ERROR et `erreurs=0` sur 21 lancements réels.
- **Bascule X → S → X** (serveur du chantier `radar`, 12 NM) :
  - nouveaux rayons 0,10 s simulée après l'envoi ;
  - échelle et impulsion gardées (12 NM, 1,2 µs).
  - Captures `tx_b_s_12nm`, `tx_a_x_retour_12nm`.
- **Accord** :
  - MAN à 0,15 : plus d'écho, barre vide (`tune_man_desaccorde_12nm`) ;
  - réglage en deux barres (`tune_man_reglage_12nm`) ;
  - AFC enclenché : échos et barre pleine revenus (`tune_afc_retour_12nm`) ;
  - le clic réel sur AFC passe en MAN (journal du serveur `afc: False`).
- **Vitesse**, scénario à courant de 2 kt au 090 (copie d'`essai_radar_trafic` avec `[environnement]`, hors dépôt), chalutier acquis à 20 s, vecteur vrai à 140 s :
  - NAV : 359,8° / 5,02 kt ;
  - LOG-W (de bout en bout) : 338,1° / 5,41 kt ;
  - écart NAV − LOG-W : (+2,01 ; −0,01) kt, soit le courant à 0,01 kt près ;
  - bascule NAV → LOG-W à 150 s : le vecteur saute en un relevé à 338,0° / 5,41 kt ; le relatif (−1,93 ; −6,97 kt) et le CPA (831 → 832 m) ne bougent pas ;
  - LOG-W avec dérive saisie 090 / 2 kt : 359,7° / 5,01 kt, la valeur en NAV.
  - Captures `vitesse_menu_logw`, `vitesse_logw_stw`, `vitesse_logw_drift`, `vitesse_pave_set`.
  - Le courant nul (`essai_radar_trafic`) n'a pas été repassé en LOG-W : l'écart y est nul par construction.
- **Gyro** (panne simulée à l'entrée de l'écran à 40 s) :
  - N UP gardé, HDG rouge (`compas_defaut_nup`, 73 s) ;
  - journal « défaut du compas depuis 60.0 s, retour en H UP » ; ensuite H UP, COMPASS, cibles abandonnées (`compas_defaut_hup`).
- **Décentré**, navire tiré par glissé souris simulé, Max View et TM, ARPA acquise, VRM posé à la distance de la cible :
  - captures `decentre_echos_glisse_rmr_hup_0_75`, `…_glisse_rmt_nup_1_5`, `…_tm_nup_3_maxview`, `…_maxview_rmr_hup_6`, `…_glisse_rmt_nup_12`, `…_glisse_rmr_hup_24` ;
  - à chaque échelle, l'écho est sous son symbole et sur le VRM ;
  - aucun anneau autour du navire ;
  - à 24 NM décentré, rien au-delà de 24 NM du navire : portée maximale de la vidéo.

## Non vérifié
- Les listes déroulantes TX et le clic sur les lignes du menu de vitesse ailleurs qu'en essai ; la liste TX n'est passée que par la clé d'essai.
- Pavé TUNE et vitesse MANUAL à la souris réelle.
- Captures X et S à 6 NM.
- Une vraie panne de gyro par le serveur : il n'y a pas encore de panne d'instrument, prévue en 0.41.0.

## Questions (avec leur défaut)
1. **Pistes ARPA à la bascule d'émetteur.** Défaut : abandonnées.
2. **Bande des émetteurs à l'écran.** Défaut : A = X, B = S. Autre choix : la lire de la fiche, ce qui changerait l'interface.
3. **Estime de l'ARPA en LOG-W.** Défaut : les deux axes du loch.
4. **SET AND DRIFT saisi en NAV.** Défaut : permis, appliqué seulement en mode eau.
5. **MOTION MODE et POSITION.** Défaut : absentes.
6. **Image en N UP pendant la minute de défaut du compas.** Défaut : orientée par le cap des rayons.
7. **Accord.** Désaccordé à 0,4, l'indicateur est déjà nul et les échos ont disparu (loi du serveur, ±30 MHz, filtre de 3 MHz en LP). La plage du bouton est-elle trop sensible pour le jeu ? Défaut : telle quelle.

## Références
### Documents utilisés
- Sperry, *BridgeMaster E Radar User Guide* 65800010A-6 : 3.3–3.5, 3.16, ch. 4, 7.9–7.10, 7.20, 13.5 et ch. 15.
- `docs/20_instruments.md` § 6.3 et 0.39.0 ; `docs/recherches/radar_bridgemaster_e.md`.
- Rapports `.claude/taches/journal/radar_bandes.md`, `phileas_radar_ecran.md`, `phileas_radar_arpa.md`.
- Image d'ETDEL `docs/references_visuelles/radar_sperry_bridgemaster_e_pcbme.jpg`.

### Documents utiles
- OMI MSC.192(79) § 5.25–5.28 (stabilisation au fond et à l'eau) ; CEI 62388.
