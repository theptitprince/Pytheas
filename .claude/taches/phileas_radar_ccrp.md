<!-- ETDEL © 2026 — tâche : ARPA de Phileas Radar, mesures rapportées au point de référence (position de l'antenne compensée) (J20, 0.39.0) -->
Tâche (agent interface) : l'ARPA de Phileas Radar compense la position de l'antenne radar par rapport au point dont il reçoit la position et la vitesse (GPS en O), comme l'exige MSC.192(79) § 5.9 (point de référence commun, CCRP). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_arpa_manoeuvres.md` (défaut 1 et ta variante essayée) ; le rapport de l'agent capteurs `journal/radar_antennes_protocole.md` (champ `radars` du message `navires`).
- `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas\poste\radar\arpa.gd`, `ecran_radar.gd`, `reseau/protocole.gd`, `reseau/client_pytheas.gd`.

## Ce qui est voulu
1. Lire `radars` du navire propre dans le message `navires` (lecture canonique dans `protocole.gd`) ; antenne de l'émetteur choisi (TX A = 0, TX B = 1). Sans le champ (serveur ancien) : aucune compensation, comme aujourd'hui, noté.
2. ARPA : estime de l'**antenne** = position et vitesse reçues (GPS, ou eau selon le mode de vitesse) + bras de levier (x, y) tourné par le cap du gyro, et vitesse + r × bras de levier, r tiré du cap du gyro (dérivée des caps des rayons ou des mesures ; méthode notée, lissage `# ESTIME`). Les relevés sont pris depuis l'antenne (vidéo) : positions des cibles rapportées au repère de l'estime sans biais de levier. Positions affichées (fiche, CPA, BCR) rapportées au point de référence du navire comme le fait l'appareil (noter le choix : antenne ou CCRP, UG si la notice en dit quelque chose).
3. Changement d'émetteur : bras de levier de la nouvelle antenne.
4. Mettre à jour l'en-tête d'`arpa.gd`.

## Contrôles (résultats chiffrés dans le rapport, avant / après)
- Lancements réels avec le serveur du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` une fois la tâche `radar_antennes_protocole` faite : scénarios `essai_radar_manoeuvre_porteur.toml` (giration barre 35°, 60° au pilote, stop) et `essai_radar_manoeuvre_deux.toml`, en NAV ; fausse vitesse de la cible stoppée (maximum, durée au-dessus de 0,5 nœud), écarts de route relative, retour dans le tableau 3 ; ligne droite (`essai_radar_trafic.toml`) inchangée à 0,05 nœud près.
- Import Godot sans erreur ; fenêtres hors de l'écran d'ETDEL (`--position -6000,-6000`) ; captures `arpa_ccrp_*` dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`.

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/`, `reseau/protocole.gd` et `reseau/client_pytheas.gd` pour le seul champ `radars`. Ni Pytheas, ni `docs/`. Pas de changement de la détection de manœuvre (défaut 2) : à remesurer seulement.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; valeurs sourcées ou `# ESTIME` ; aucune mention de l'outil de développement ; processus arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_ccrp.md`, rendu aussi en réponse, court : ce qui est fait ; résultats avant / après ; détection de manœuvre remesurée ; ce qui n'est pas vérifié ; questions avec leur défaut.
