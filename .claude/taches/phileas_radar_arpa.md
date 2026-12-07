<!-- ETDEL © 2026 — tâche : ARPA de Phileas Radar, sur la vidéo reçue (J20, 0.39.0) -->
Tâche (agent interface) : ARPA de Phileas Radar, le minimum fixé par ETDEL : acquisition manuelle, poursuite, vecteurs, CPA et TCPA, alarme CPA/TCPA. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- Ton rapport précédent `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_ecran.md` et ton code `chantiers\radar_phileas\poste\radar\`.
- `docs/20_instruments.md` § 6.3 (**ARPA sur la vidéo reçue, jamais sur la vérité** ; pertes, permutations et retards réalistes ; une ARPA par écran) et l'À faire 0.39.0 ; `docs/00_cadre.md` § 2 principe 2 (l'ARPA est l'une des exceptions : elle se calcule dans le client).
- `docs/recherches/radar_bridgemaster_e.md` (fiche cible, symboles, alarmes) ; notice Sperry *BridgeMaster E User Guide* 65800010A-6, ch. 5 (vecteurs), ch. 7 (acquisition, fiche cible, symboles d'alarme, limites), ch. 13 (alarmes), en ligne : https://www.bmemarine.com/wp-content/uploads/CD65800010A-6_Rev_A_-_User_Manual.pdf
- `docs/recherches/ressources_libres.md` § 9.5 (pistage : ARPA de Mayara, Apache-2.0, comme référence de méthode ; filterpy) ; OMI MSC.192(79) § 5.26 et suivants (exigences et précision de la poursuite, tableaux de précision à 1 et 3 min) : cherche le texte public et cite-le.

## Ce qui est voulu (notice BME, ARPA)
1. **Acquisition manuelle** : clic gauche sur un écho, échelles de 0,5 NM et plus, pas à moins de 0,25 NM ; numéros de 1 à 60 sans combler les trous avant le maximum ; TRACKS FULL au-delà ; symbole provisoire, puis le vecteur après 16 bons relevés ; clic droit sur une cible : abandon ; toutes abandonnées en veille ; poursuivie à l'estime à moins de 0,25 NM ; abandon d'office au-delà de 40 NM ou après 60 tours sans relevé.
2. **Poursuite sur la vidéo seule** : extraction des relevés à chaque tour depuis la vidéo brute (seuil propre au poursuiteur, indépendant du gain, de la mer et de la pluie de l'écran, comme la notice le dit), fenêtre d'association, filtre de poursuite à vitesse constante (alpha-bêta ou Kalman ; méthode sourcée), pondération par les mesures du navire (cap du gyro, SOG et COG du GPS) pour passer du relatif au vrai. Une cible perdue l'est pour de bon quand l'écho disparaît (LOST TARGET après 6 tours sans relevé) ; deux échos proches peuvent permuter. Jamais d'accès à la position vraie des navires.
3. **Vecteurs** : T ou R (T/R VECTORS de la colonne, clic gauche), durée de 1 à 60 min (défaut 6) ; vecteur orange quand son mode diffère du mouvement (RM(R) dans cette version : vecteurs vrais en orange).
4. **Fiche cible** dans la colonne, à la place réservée : TARGET, RANGE, T BRG, CPA, TCPA, COG, SOG, BCR, BCT ; clic gauche sur une cible suivie : elle passe dans la fiche ; seuils CPA et TCPA réglables depuis la fiche (clic droit), BCR et BCT affichés seulement.
5. **Alarme CPA/TCPA** : symbole rouge sur la cible, clignotant jusqu'à l'acquittement puis fixe tant que la condition dure ; case d'alarme de la colonne (rouge clignotant, ALARMS fixe une fois acquittée, clic gauche pour acquitter) ; LOST TARGET de même. Alarmes du radar locales à la fenêtre pour cette version (non transmises au serveur : question avec défaut).
6. **Hors de cette version** : zones d'acquisition, AIS, TRIAL, positions passées, référence écho, pistes envoyées au serveur et en TTM (§ 6.3, plus tard), BOW CROSS.

## Contrôles chiffrés
- **Précision** comparée aux tableaux de MSC.192(79) (à 1 min et à 3 min : route et vitesse relatives, CPA, TCPA, route et vitesse vraies), sur des scénarios d'essai à cibles de trafic (croisement, rattrapé, route de collision) que tu écris dans un dossier temporaire hors des dépôts, serveur réel avec `--radar` depuis `D:\CLAUDE_CODE\_SIMU\chantiers\radar` ; la vérité ne sert qu'à juger, côté contrôle (positions du flux `etat` du serveur), jamais dans l'ARPA.
- Perte : une cible qui passe derrière une terre est déclarée perdue après 6 tours ; une cible qui ressort n'est pas reprise seule.
- Coût du poursuiteur par tour avec 10 et 60 cibles ; images par seconde inchangées.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\` : cibles acquises avec vecteurs T et R, fiche cible, alarme CPA/TCPA ; regarde-les à côté de `docs/references_visuelles/radar_sperry_bridgemaster_e_pcbme.jpg` et corrige ce qui ne va pas.

## Périmètre d'écriture
Copie de travail Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`) : `poste/radar/` seulement (nouveau `arpa.gd` pour le poursuiteur, écran, shaders). Rien dans Pytheas, `docs/`, les autres parties de Phileas.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais ; valeurs sourcées ou `# ESTIME` avec la méthode ; aucune reprise de code de Bridge Command (GPL) ; Mayara (Apache-2.0) seulement comme méthode, sans recopie ; serveurs d'essai sur ports libres, arrêtés par leur PID seulement ; aucun commit, aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_arpa.md`, rendu aussi en réponse, court : fichiers ; méthode de poursuite et sources ; résultats face aux tableaux de MSC.192(79) ; pertes et permutations observées ; coût ; écarts avec la notice ; questions avec leur défaut ; ce qu'ETDEL doit essayer.
