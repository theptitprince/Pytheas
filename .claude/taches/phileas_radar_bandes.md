<!-- ETDEL © 2026 — tâche : Phileas Radar, TX A / TX B, TUNE et AFC, menu de vitesse, défaut du compas (J20, 0.39.0) -->
Tâche (agent interface) : à l'écran de Phileas Radar, choix de l'émetteur (TX A (X) / TX B (S)), accord TUNE et AFC/MAN, menu des modes de vitesse avec SET AND DRIFT manuel, retour en H UP une minute après un défaut du compas ; puis contrôle en réel des échos avec le navire décentré. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Tes rapports `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_ecran.md` et `phileas_radar_arpa.md`, et le code du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas\poste\radar\`.
- `docs/20_instruments.md` § 6.3 et « À faire » 0.39.0 ; `docs/recherches/radar_bridgemaster_e.md`.
- Notice BridgeMaster E, texte extrait : `C:\Users\Etienne\AppData\Local\Temp\claude\86682f06058053d9\44e8a65f-cd59-4c5c-b2d5-d7ca0abb6027\scratchpad\ug.txt` : UG 3.16 (TUNE, AFC), interswitch, chapitre 4 (UG 4.1 à 4.8 : HDG, défaut du compas, COG, modes de vitesse, MANUAL, SET AND DRIFT), chapitre 15 (pavés).
- Le rapport de l'agent capteurs `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_bandes.md` pour le message `radar` (`emetteur`, `afc`, `accord`) et l'octet 7 de la vidéo (indicateur d'accord), quand il existe. Il travaille en même temps : s'il n'est pas encore là, suis ce contrat, défini par l'agent principal : `emetteur` entier 0 = TX A, 1 = TX B ; `afc` booléen ; `accord` nombre de 0 à 1 ; octet 6 de la vidéo = émetteur, octet 7 = indicateur d'accord de 0 à 255.

## Ce qui est voulu
1. **TX A (X) / TX B (S)** : la case existante bascule l'émetteur comme l'interswitch de la notice ; l'écran envoie `emetteur`, repart sur l'échelle et l'impulsion en cours, vide la vidéo et les traînées comme à un changement de portée ; l'ARPA garde ses pistes si la notice le dit, sinon les abandonne (noter le choix).
2. **TUNE et AFC/MAN** (UG 3.16, image du PCBME : cases TUNE et AFC en bas à gauche) : en AFC, barre d'accord seule ; en MAN, clic sur TUNE puis molette, ou pavé au clic droit, comme les autres valeurs ; la barre montre l'octet 7 de la vidéo.
3. **Vitesse** (UG 4.5 à 4.8) : clic gauche sur le mode (NAV) : menu des modes **NAV** (GPS, vitesse fond), **LOG-W** (loch de la cabine, vitesse surface, deux composantes si le loch les donne), **MANUAL** (0 à 75 kt, molette ou pavé) et **SET AND DRIFT MANUAL** (pavé avec CANCEL, en mode surface seulement). Chaque ligne avec sa valeur, en rouge si la source n'est pas valide ; seules les sources présentes à bord. Étiquette **STW** en mode surface (COG vide), **SOG** en mode fond ou avec un courant saisi (« DRIFT » en orange sous le mode) ; COG en tirets sous 1 kt. Pas d'ECHO REF, de PULSE LOG ni d'AUTO.
4. **L'ARPA suit le mode de vitesse** : vitesse propre fond ou surface, donc vecteurs vrais, COG/SOG ou CSE/STW des cibles (UG 7.20 : libellés de la fiche) et TM rapportés au fond ou à l'eau. Le CPA et le TCPA, relatifs, ne changent pas.
5. **HDG** : rien au clic avec le gyro (cap vrai, UG 4.2). Défaut du compas : cap en rouge et alarme ; en présentation stabilisée, retour en H UP seulement si le défaut dure 1 min (aujourd'hui : tout de suite).
6. **Contrôle des échos en décentré, après les points 1 à 5 et l'anneau corrigé par l'agent capteurs** : refaire tes essais de la passe précédente (glisser, Max View, TM ; 3, 6, 12 NM ; RM(R), RM(T), TM), plus 0,75 et 1,5 NM et 24 NM, et un glisser à la main simulé par tes événements souris. Écho sur son symbole et à la distance du VRM.

## Contrôles (résultats dans le rapport)
- Bascule X → S → X en réel avec le serveur du chantier `radar` (si l'agent capteurs a fini ; sinon hors serveur, à refaire) ; captures X et S.
- Accord MAN désaccordé puis AFC : barre et image ; captures.
- Modes de vitesse : par le scénario `pytheas\banc_essais\scenarios\essai_radar_trafic.toml` (courant nul) et un essai avec du courant, vecteurs vrais du chalutier en NAV et en LOG-W ; écart chiffré.
- Défaut du gyro : N UP gardé 1 min puis H UP.
- Import Godot sans erreur.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`.

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/`, `reseau/protocole.gd` et `reseau/client_pytheas.gd` pour le message `radar` seulement. Ni Pytheas, ni `docs/`. Fenêtres d'essai hors de l'écran d'ETDEL (`--position -6000,-6000`).

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés de l'écran en anglais, comme la notice ; valeurs sourcées (notice) ou `# ESTIME` ; aucune mention de l'outil de développement ; processus arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_bandes.md`, rendu aussi en réponse, court : fichiers ; ce qui est fait point par point ; écarts à la notice ; résultats des contrôles ; ce qui n'est pas vérifié ; questions avec leur défaut.
