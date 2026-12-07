<!-- ETDEL © 2026 — tâche : Phileas Radar, tout l'affichage rapporté au point de référence commun (CCRP) (J20, 0.39.0) -->
Tâche (agent interface) : tout l'écran de Phileas Radar est rapporté au point de référence commun (CCRP), comme l'exige la résolution MSC.192(79) § 5.9 et comme le font les radars conformes à la CEI 62388 ; la vidéo, reçue depuis l'antenne, est décalée du bras de levier de l'antenne (ETDEL, 15/11/2026, question 53 de `docs/20_instruments.md`). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_ccrp.md` (compensation dans l'ARPA, `levier`, `relative_antenne`, question 1).
- `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas\poste\radar\ecran_radar.gd` (`_navire_ecran`, `_vers_ecran`, `_polaire`, dessin de la vidéo et des traînées, TM), `video_radar.gd` et les shaders du dossier, `arpa.gd`.
- MSC.192(79) § 5.9 (CCRP : mesures depuis le navire, cercles, EBL, VRM, curseur, données de poursuite rapportées au CCRP ; compensation de l'écart entre l'antenne et le CCRP). La notice BME (2003) ne parle pas de CCRP : c'est un écart voulu à la notice, au profit de la norme.
- CCRP = O, le point dont le poste reçoit position et vitesse (décision d'ETDEL : GNSS en O, question 52).

## Ce qui est voulu
1. **Origine de l'écran au CCRP** : le symbole du navire, la ligne de foi, les cercles de distance, le VRM, l'EBL, le curseur (CURSOR POSITION, TTG, LAT/LON), les index parallèles et les vecteurs du navire partent du CCRP.
2. **Vidéo et traînées décalées** du bras de levier de l'antenne de l'émetteur choisi (`navires[].radars`), tourné selon la présentation (H UP, N UP, cap du rayon) : un écho tombe à sa vraie place par rapport au CCRP, en RM et en TM, pendant les girations. Traînées cohérentes avec ce décalage.
3. **ARPA** : symboles et vecteurs au CCRP (`relative`), la fenêtre d'extraction reste à l'antenne (`relative_antenne`) ; l'acquisition au clic convertit le point cliqué (CCRP) en point relatif à l'antenne.
4. **Mouvement vrai** : la dérive de la vidéo en giration signalée dans ton rapport (jusqu'à 2 × le bras) doit disparaître ; mesure-la avant et après.
5. Sans `radars` (serveur ancien) : bras nul, affichage d'aujourd'hui.
6. En-têtes d'`ecran_radar.gd` et d'`arpa.gd` mis à jour.

## Contrôles (chiffrés dans le rapport, avant / après)
- Lancements réels avec le serveur du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (au moins 95774f4) : `essai_radar_trafic.toml` et `essai_radar_manoeuvre_porteur.toml` (giration barre 35°), en RM(R), RM(T) et TM, H UP et N UP, à 1,5 et 6 NM.
- Un écho fixe (cible stoppée, balise ou pointe de jetée) : écart entre l'écho et sa position vraie rapportée au CCRP (VRM et EBL posés dessus, CURSOR POSITION), en ligne droite et en giration ; écho sous son symbole ARPA.
- Dérive de la vidéo en TM pendant la giration, avant et après.
- Non-régression des chiffres de l'ARPA de ton rapport `phileas_radar_ccrp.md` (ligne droite, giration) à 0,05 nœud près.
- Import Godot sans erreur ; fenêtres hors de l'écran d'ETDEL (`--position -6000,-6000`) ; captures `ccrp_affichage_*` dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`.

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/` seulement. Ni Pytheas, ni `docs/`.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés de l'écran en anglais ; valeurs sourcées ou `# ESTIME` ; aucune mention de l'outil de développement ; processus arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_affichage_ccrp.md`, rendu aussi en réponse, court : ce qui est fait ; résultats avant / après ; écarts à la notice et à la norme ; ce qui n'est pas vérifié ; questions avec leur défaut.
