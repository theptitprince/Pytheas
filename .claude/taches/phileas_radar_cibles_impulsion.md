<!-- ETDEL © 2026 — tâche : Phileas Radar, numéros des cibles (TARGET ID) et commande d'impulsion SP/MP/LP (J20, 0.39.0) -->
Tâche (agent interface) : deux corrections de l'écran de Phileas Radar d'après la notice BridgeMaster E, demandées par ETDEL le 15/11/2026. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_bandes.md` et le code `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas\poste\radar\ecran_radar.gd`.
- Notice BME, texte extrait : `C:\Users\Etienne\AppData\Local\Temp\claude\86682f06058053d9\44e8a65f-cd59-4c5c-b2d5-d7ca0abb6027\scratchpad\ug.txt` : UG 3.6 (« Radar Transmission Pulse Length », vers la ligne 1462), UG 8.4 (« Target IDs », vers la ligne 4341), UG 7.12 (numérotation).

## Ce qui est voulu
1. **TARGET ID** (UG 8.4). Ligne « TARGET ID » au menu TARGET (`LIGNES_CIBLES`, `_clic_menu_cibles`, `_dessiner_menu_cibles`, clic droit dans `_clic_droit`) : clic gauche pour passer d'un choix à l'autre, clic droit pour la liste, comme dans la notice ; choix **OFF** et **NUMBER** seulement (NAME et BOTH attendent le nommage des cibles, non fait : à noter). Défaut NUMBER (`# ESTIME` : la notice ne donne pas le réglage d'usine ; ETDEL attend les numéros dès l'acquisition). Avec NUMBER, numéro écrit à côté du symbole de **chaque** cible du cercle vidéo (en acquisition, suivie, perdue), à la place du numéro écrit seulement pour la cible de la fiche (`_dessiner_cibles`, ligne `_texte(... str(c.numero) ...)`). Le carré de la cible de la fiche reste. Lisible sans chevaucher le vecteur ni le symbole.
2. **Impulsion SP/MP/LP** (UG 3.6).
   - Clic gauche : cycle **SP, MP, LP, MP, SP** (aller et retour), sur les seules impulsions permises à l'échelle (`_impulsion_suivante` boucle aujourd'hui SP → MP → LP → SP).
   - Clic droit : liste des trois impulsions, la courante cochée ; clic gauche sur une impulsion pour la choisir, clic droit pour fermer sans rien changer (comme `_liste_emetteur`).
   - Impulsion non permise à l'échelle choisie dans la liste : message « Invalid Range for Pulse Length » par le mécanisme de message existant de l'écran s'il y en a un (sinon le plus simple, noté), rien ne change.
   - Changement d'échelle : l'impulsion courante est gardée si elle est permise, sans retour automatique (UG 3.6, note) ; vérifier que le code le fait déjà.

## Contrôles (résultats dans le rapport)
- Import Godot sans erreur ; lancement réel avec le serveur du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (scénario `pytheas\banc_essais\scenarios\essai_radar_trafic.toml`, `--radar ferry_eflexer`), fenêtres hors de l'écran d'ETDEL (`--position -6000,-6000`).
- Numéros sur plusieurs cibles acquises, TARGET ID OFF puis NUMBER ; capture.
- Cycle de l'impulsion à 1,5, 3 et 12 NM (séquence obtenue écrite) ; liste au clic droit ; impulsion refusée ; capture.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`.

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/ecran_radar.gd` seulement. Ni Pytheas, ni `docs/`.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés de l'écran en anglais, comme la notice ; valeurs sourcées (notice) ou `# ESTIME` ; aucune mention de l'outil de développement ; processus arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_cibles_impulsion.md`, rendu aussi en réponse, court : ce qui est fait point par point ; écarts à la notice ; résultats des contrôles ; ce qui n'est pas vérifié ; questions avec leur défaut.
