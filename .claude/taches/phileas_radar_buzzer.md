<!-- ETDEL © 2026 — tâche : Phileas Radar, buzzer d'alarme et son interrupteur BUZZER (J20, 0.39.0) -->
Tâche (agent interface) : l'écran de Phileas Radar sonne ses alarmes comme la BridgeMaster E, et l'opérateur peut couper ce son (demande d'ETDEL, 15/11/2026). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Notice BME, texte extrait : `C:\Users\Etienne\AppData\Local\Temp\claude\86682f06058053d9\44e8a65f-cd59-4c5c-b2d5-d7ca0abb6027\scratchpad\ug.txt`, chapitre 13 (vers les lignes 8690 à 8830 : états des alarmes, acquittement, « Alarm Facilities », BUZZER).
- `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas\poste\radar\ecran_radar.gd` (case d'alarme, `alarmes`, acquittement) et `poste/conning/sons.gd` (buzzer de la cabine, généré par le code : à réutiliser, pas de second générateur de son).

## Ce qui est voulu
1. **Buzzer** (UG 13) : bip tant qu'il reste une alarme non acquittée de l'écran radar, si BUZZER est sur ON ; il s'arrête à l'acquittement de la dernière. Même son que le buzzer de la cabine (`sons.gd`), sauf raison notée.
2. **Menu d'alarme** (UG 13.3, « Alarm Facilities ») : clic droit sur la case d'alarme : liste des alarmes acquittées (jusqu'à six, par priorité) si elle n'existe pas déjà, et ligne **BUZZER ON/OFF** (clic gauche bascule, clic droit ferme). Défaut ON (`# ESTIME` : la notice ne donne pas le réglage d'usine).
3. **BUZZER OFF coupe tout son de l'écran radar** (ETDEL : alarmes normales, et un réglage qui coupe toute alarme sonore du radar) ; l'alarme visuelle reste normale (clignotement, case d'alarme, acquittement).
4. **Son coupé affiché en permanence** (ETDEL : le mode silencieux doit se voir) : invite permanente « BUZZER OFF » sur la ligne des invites permanentes de la zone d'aide (UG 2, « Permanent prompts », vers la ligne 1185 de la notice), tant que BUZZER est sur OFF. `# ESTIME` : la notice ne dit pas comment l'appareil montre un buzzer coupé.
5. Pas de WATCH ALARM (non demandé ; à noter comme écart).

### Case du curseur (ETDEL, 15/11/2026 ; notice UG 2.7 vers la ligne 1096, UG 9.17 « Cursor Display » vers la ligne 5572, UG 11.5 vers la ligne 8128)
6. **CURSOR POSITION** : quand le curseur est dans le cercle vidéo, la case du bas à droite (`ZONES["curseur"]`, aujourd'hui distance et relèvement seuls) montre, comme l'image de la notice : titre CURSOR POSITION ; distance et relèvement (T ou R) ; **TTG** (min), à la vitesse NAV (SOG du GPS), en tirets sans GPS valide ; **LAT** et **LON** du curseur, calculées depuis la position GPS reçue et la distance et le relèvement (l'appareil calcule sur ses mesures, jamais sur la vérité), en tirets sans position, gyro absent ou défaut de compas (UG 2.7). Agrandir la case si besoin, sans masquer d'autre commande (la notice dit qu'elle remplace les touches du coin).
7. En veille (STBY), distance et relèvement depuis le **centre du cercle vidéo** (UG 2.7).
8. **CURSOR DISP** (BOTH, LAT/LON, RANGE/BRG ; TTG en BOTH seulement ; clic gauche bascule, clic droit liste) dans le menu NAVIGATION s'il existe à l'écran ; sinon BOTH fixe, écart noté. Défaut BOTH (`# ESTIME`).
9. Index parallèles : relèvement inverse entre parenthèses sur la ligne BRG du menu INDEX LINES (UG 11.5), s'il n'y est pas déjà. Pas de relèvement inverse au curseur (la notice ne le donne pas).

## Contrôles (résultats dans le rapport)
- Lancement réel avec le serveur du chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (scénario `pytheas\banc_essais\scenarios\essai_radar_trafic.toml`, `--radar ferry_eflexer`), fenêtres hors de l'écran d'ETDEL (`--position -6000,-6000`) : alarme CPA → bip demandé ; acquittement → bip arrêté ; BUZZER OFF → aucun bip, alarme visuelle inchangée, « BUZZER OFF » affiché ; retour ON → invite effacée, bip repris si une alarme reste non acquittée. Preuve par le journal ou l'état du générateur (le son lui-même ne s'écoute pas en essai).
- Curseur : distance, relèvement, LAT/LON comparés à un point connu (balise de la zone d'essai, position WGS84 de `zone.toml`), écart chiffré ; TTG comparé à distance / SOG ; tirets sans GPS (clé d'essai) ; veille : mesures depuis le centre ; capture `curseur_position.png`.
- Import Godot sans erreur ; capture du menu dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\` (`buzzer_menu.png`).

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/`, et `poste/conning/sons.gd` seulement s'il faut le rendre réutilisable sans changer son comportement dans la cabine. Ni Pytheas, ni `docs/`.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés de l'écran en anglais, comme la notice ; valeurs sourcées ou `# ESTIME` ; aucune mention de l'outil de développement ; processus arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_buzzer.md`, rendu aussi en réponse, court : ce qui est fait ; écarts à la notice ; résultats des contrôles ; ce qui n'est pas vérifié ; questions avec leur défaut.
