<!-- ETDEL © 2026 — tâche : Phileas Radar, ARPA sur les grands échos (terre, jetées) (J20, 0.39.0) -->
Tâche (agent interface) : l'ARPA de Phileas Radar doit suivre un écho quelle que soit sa taille, comme un vrai ARPA qui ne distingue pas la terre d'un navire (ETDEL, 15/11/2026 ; `docs/20_instruments.md` question 50). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas\poste\radar\arpa.gd` (en-tête, `_extraire`, `_echo`, constantes `DEMI_ECHO`, `PALIERS_DB`) ; tes rapports `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_arpa.md` et `phileas_radar_cibles_impulsion.md`.
- `docs/20_instruments.md` § 6.3 et question 50.

## Constat
Acquisition au coude d'une jetée d'environ 2 km (zone d'essai) : l'écho déborde la fenêtre d'extraction à tous les paliers de `PALIERS_DB`, `_echo` rend `[false]`, aucun relevé, LOST TARGET après 6 tours. Ce refus d'un écho plus grand que la fenêtre n'a pas de source.

## Ce qui est voulu
1. Plus de refus d'un écho parce qu'il touche le bord de la fenêtre. Relevé = centre pondéré de la partie de l'écho (cases contiguës au-dessus du seuil, nées de la case candidate la plus proche de la prédiction) **comprise dans la porte** autour de la prédiction ; ce qui dépasse la porte est ignoré.
2. Garder ce qui sert aux navires : les paliers de seuil pour isoler un navire dans un fouillis étendu restent utiles (un pic qui ressort au-dessus du fouillis est préféré), mais au dernier palier un écho qui déborde donne quand même un relevé, tronqué à la porte. Ton choix, motivé dans le rapport, tant que le cas navire seul, navire dans le fouillis et navire près d'un quai ne se dégradent pas.
3. Mettre à jour l'en-tête et les commentaires d'`arpa.gd` (la phrase « un écho qui déborde la fenêtre (terre) ne fait pas de relevé » et les commentaires de `DEMI_ECHO` et `PALIERS_DB`), valeurs restantes `# ESTIME` avec leur méthode.

## Contrôles (résultats chiffrés dans le rapport)
- Lancement réel avec le serveur du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (scénario `pytheas\banc_essais\scenarios\essai_radar_trafic.toml`, `--radar ferry_eflexer`), fenêtres hors de l'écran d'ETDEL (`--position -6000,-6000`).
- Acquisition sur un coude ou une pointe de jetée : cible suivie, vecteur après 16 relevés, vitesse vraie relevée (attendue proche de 0 en mode NAV ; écart chiffré) ; acquisition au milieu d'une jetée droite : comportement noté (glissement éventuel, chiffré).
- Non-régression sur les navires du scénario : vitesses et CPA des mêmes cibles qu'à ta passe ARPA précédente, écarts chiffrés ; navire près d'un quai si le scénario le permet.
- Coût d'extraction (`cout_us`) avant et après.
- Import Godot sans erreur ; captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\` (`arpa_terre_*`).

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/arpa.gd`, et `poste/radar/ecran_radar.gd` seulement si nécessaire. Ni Pytheas, ni `docs/`.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; valeurs sourcées ou `# ESTIME` ; aucune mention de l'outil de développement ; processus arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_arpa_grands_echos.md`, rendu aussi en réponse, court : ce qui est fait ; résultats des contrôles ; ce qui n'est pas vérifié ; questions avec leur défaut.
