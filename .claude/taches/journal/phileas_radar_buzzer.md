<!-- ETDEL © 2026 — rapport : Phileas Radar, buzzer d'alarme, BUZZER OFF, case du curseur (J20, 0.39.0) -->
# Buzzer, BUZZER OFF, case du curseur — rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`, sur 512b28b). Un seul fichier touché, rien de commité : `poste/radar/ecran_radar.gd` (+150 −12). `sons.gd` est inchangé.

## Fait
- **Buzzer** (UG 13.2) :
  - l'écran radar a son propre nœud `sons.gd`, avec le même bip que la cabine ;
  - `bip` est vrai tant qu'une alarme de l'écran n'est pas acquittée et que BUZZER est sur ON ;
  - le bip est coupé quand l'écran est masqué ;
  - chaque changement va au journal : `PHILEAS radar : alarme <clé>, buzzer marche|arrêt (BUZZER ON|OFF, heure)`.
- **Menu d'alarme** (UG 13.3) :
  - s'ouvre au clic droit sur la case d'alarme et s'affiche sous elle ;
  - ligne BUZZER ON/OFF (jaune au survol) : le clic gauche bascule ;
  - en dessous, jusqu'à 6 alarmes acquittées, par priorité, en rouge ;
  - clic droit n'importe où : le menu se ferme ; clic gauche hors du menu : il se ferme aussi ;
  - défaut ON (`# ESTIME`).
- **BUZZER OFF** : coupe tout son de l'écran (le buzzer est son seul son). L'alarme visuelle ne change pas.
- **Invite permanente « BUZZER OFF »** (`# ESTIME`) en jaune, sur la ligne haute de la zone d'aide (UG 2.9). Les invites temporaires passent sur la ligne basse.
- **CURSOR POSITION** (UG 2.7–2.8) : curseur dans le cercle vidéo, une case de 5 lignes remplace les touches du coin, sans rien masquer d'autre. Elle montre :
  - distance et relèvement T ou R ;
  - TTG = distance / SOG du GPS, `---` sans GPS ;
  - LAT et LON au millième de minute, calculées depuis la position GPS reçue par un plan transverse de Mercator centré sur le GPS (`socle/geo.gd`) ; en tirets sans position, sans gyro ou en défaut de compas.
- **Veille** : distance et relèvement sont pris depuis le centre du cercle vidéo.
- **Index parallèles** : le relèvement inverse était déjà affiché sur la ligne BRG (« T BRG (xxx.x°) »). Rien à faire.
- **Clé d'essai** `panne_gps=<heure>` : met à NAN position, SOG et COG reçues. L'essai `clic_droit` dans le PPI écrit aussi la lecture du curseur au journal.

## Écarts à la notice
- **CURSOR DISP** : réglé sur BOTH, fixe. Il n'y a pas de menu NAV à l'écran.
- **WATCH ALARM** : non fait.
- **Bip** : il dure tant qu'une alarme n'est pas acquittée (13.2), au lieu d'« un bip par alarme nouvelle » (13.3), comme le demande la tâche.
- **Menu d'alarme** : la ligne BUZZER est au-dessus de la liste (`ESTIME`) ; la liste n'indique pas le numéro de la cible.
- **Autres invites permanentes** : OFF LINE et Target display off ne sont pas affichées.
- **LAT/LON** : calculées depuis l'antenne GPS ; l'écart d'antenne n'est pas compensé (CCRP absent, comme dans l'ARPA).
- **Format du TTG** : `%.1f MIN` (`ESTIME`).

## Contrôles
- **Import** : `--import` et `--check-only` de `ecran_radar.gd` sans erreur.
- **Lancements réels** : 4, avec le serveur du chantier `radar` (`essai_radar_trafic.toml`, `--radar ferry_eflexer`). Phileas en `--position -6000,-6000 --audio-driver Dummy`, rien n'a sonné chez ETDEL. 0 SCRIPT ERROR.
- **Buzzer** (journal ; TCPA réglé à 17 min) :

| Heure | Événement | Buzzer |
|---|---|---|
| 60,3 s | alarme CPA cible 1 | marche |
| 90,0 s | acquittement | arrêt |
| 125,0 s | BUZZER OFF | arrêt |
| 254,6 s | nouvelle alarme CPA cible 2 | **arrêt** (alarme rouge clignotante normale) |
| 302,0 s | BUZZER ON | **marche** (alarme toujours non acquittée) |
| 330,0 s | acquittement | arrêt |

  « BUZZER OFF » est affiché tant que BUZZER est sur OFF (capture), puis effacé au retour sur ON.
- **Curseur sur la balise Passe 1** (zone.toml 45,9963967 / −6,0322713), N UP, 6 NM, à 60 s :
  - **Affiché** : 5.06 NM 028.6° T, LAT 45°59.780 N, LON 006°01.936 W.
  - **Écart à la balise** : 7,1 m, dont 6,2 m viennent de ma prévision de la position du navire pour placer le curseur.
  - **Écart à la géodésique pyproj** (GPS reçu + distance et relèvement exacts du curseur) : 1,0 m. La résolution de l'affichage est de 1,85 m.
  - **Relèvement et distance vrais** GPS → balise : 028.58°, 5.067 NM.
- **TTG** : 25.3 min (5.06 NM / 12.0 kn = 25.3), puis 25.6 (5.127 / 12 = 25.6).
- **Sans GPS** (`panne_gps=80`) : `TTG --- MIN`, LAT et LON en tirets.
- **Veille, navire décentré** :
  - même point de l'écran, en émission : 5.13 NM 339.4° depuis le navire, conforme au décentrage (0,3 ; 0,3) donné par la clé d'essai ;
  - en veille : 3.00 NM 000.0° depuis le centre. LAT/LON restent rapportées au navire.
- **Captures** :
  - `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\buzzer_menu.png` : menu ouvert, BUZZER OFF, CPA/TCPA acquittée, invite BUZZER OFF ;
  - `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\curseur_position.png`.

## Non vérifié
- Le son lui-même n'a pas été écouté (pilote audio factice).
- Souris réelle : les essais passent par des clics simulés.
- La balise Passe 1 ne se voit pas sur le PPI à 5 NM (capture).
- `--capture-heure` ne marche pas pour le rôle radar (pas de pose de navire) : les captures ont été prises avec `--capture-apres`.

## Questions (défaut appliqué)
1. **Bip au démarrage** : NAV SPEED (alarme déjà présente avant ce travail) se lève environ 0,6 s au lancement, avant la première phrase GPS. Elle fait donc un bip bref à chaque démarrage. Défaut : laissé tel quel. Sinon : attendre la première mesure GPS avant cette alarme.
2. **Deux buzzers** : en `tout_en_un`, les buzzers du radar et du conning sonnent séparément. Défaut : chacun le sien.
3. **Clé `panne_gps`** : elle n'est pas décrite dans l'en-tête de `poste/arguments.gd`, qui est hors de mon périmètre. Défaut : à ajouter par l'agent principal.

## Références
- Documents utilisés : Sperry BridgeMaster E User Guide 65800010A, ch. 2 (2.7–2.9) et ch. 13 (13.2–13.3) ; tâche `.claude/taches/phileas_radar_buzzer.md` ; `Pytheas/monde/essai/zone.toml`.
- Documents utiles : `docs/20_instruments.md` § 6.3 ; `docs/50_postes.md` § 11.4.
